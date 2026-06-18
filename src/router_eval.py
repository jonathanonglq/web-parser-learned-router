"""Router training, simulation, and reporting helpers."""

from __future__ import annotations

import math
import time

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.config import DEFAULT_SEED
from src.features import FEATURE_COLUMNS


LABEL_POLICIES = {
    "best_f1": "best_f1_label",
    "fastest_acceptable": "fastest_acceptable_label",
}


def evaluate_routers(
    features: pd.DataFrame,
    labels: pd.DataFrame,
    candidate_scores: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    data = features.merge(labels, on=["page_id", "split"], how="inner", validate="one_to_one")
    feature_latency = estimate_feature_latency_ms(features)
    tuned_params, tuning_rows = tune_models(data, candidate_scores, feature_latency)
    result_rows = []
    prediction_rows = []
    importance_rows = []

    for policy_name, label_col in LABEL_POLICIES.items():
        for router_name in ["oracle", "logreg", "hgb", "hgb_tuned", "lgbm_tuned"]:
            params = tuned_params.get((router_name, policy_name))
            predicted = _predict_router(data, router_name, label_col, params)
            routed = _score_predictions(predicted, candidate_scores, policy_name, router_name, feature_latency)
            result_rows.extend(_summarize_router(routed))
            prediction_rows.extend(routed.to_dict(orient="records"))

            if router_name in {"logreg", "hgb", "hgb_tuned", "lgbm_tuned"}:
                importance_rows.extend(_importance_rows(data, router_name, label_col, policy_name, params))

    return (
        pd.DataFrame(result_rows),
        pd.DataFrame(prediction_rows),
        pd.DataFrame(importance_rows),
        pd.DataFrame(tuned_params.values()),
        pd.DataFrame(tuning_rows),
    )


def estimate_feature_latency_ms(features: pd.DataFrame) -> pd.DataFrame:
    columns = ["page_id", "feature_latency_ms"]
    if "feature_latency_ms" in features.columns:
        return features[columns]
    return pd.DataFrame({"page_id": features["page_id"], "feature_latency_ms": 0.0})


def tune_models(
    data: pd.DataFrame,
    candidate_scores: pd.DataFrame,
    feature_latency: pd.DataFrame,
) -> tuple[dict[tuple[str, str], dict[str, object]], list[dict[str, object]]]:
    tuned = {}
    tuning_rows = []
    dev = data[data["split"] == "dev"].copy()
    for router_name, param_grid in [("hgb_tuned", _hgb_param_grid()), ("lgbm_tuned", _lgbm_param_grid())]:
        for policy_name, label_col in LABEL_POLICIES.items():
            train, validation = train_test_split(
                dev,
                test_size=0.25,
                random_state=DEFAULT_SEED,
                stratify=dev[label_col],
            )
            candidates = []
            for params in param_grid:
                model = _build_model(router_name, params)
                model.fit(train[FEATURE_COLUMNS], train[label_col])
                predictions = model.predict(validation[FEATURE_COLUMNS])
                predicted = pd.DataFrame(
                    {
                        "page_id": validation["page_id"].values,
                        "split": validation["split"].values,
                        "oracle_label": validation[label_col].values,
                        "predicted_parser": predictions,
                        "router_prediction_latency_ms": 0.0,
                    }
                )
                routed = _score_predictions(predicted, candidate_scores, policy_name, f"{router_name}_tuning", feature_latency)
                summary = _summarize_router(routed)[0]
                candidates.append(
                    {
                        "router": router_name,
                        "label_policy": policy_name,
                        "selection_split": "dev_validation",
                        **params,
                        "validation_f1_mean": summary["f1_mean"],
                        "validation_median_latency_ms": summary["median_latency_ms"],
                        "validation_label_accuracy": summary["label_accuracy"],
                        "validation_pages": summary["pages"],
                    }
                )
            tuning_rows.extend(candidates)
            best = sorted(
                candidates,
                key=lambda row: (
                    -float(row["validation_f1_mean"]),
                    float(row["validation_median_latency_ms"]),
                    -float(row["validation_label_accuracy"]),
                ),
            )[0]
            tuned[(router_name, policy_name)] = best
    return tuned, tuning_rows


def _hgb_param_grid() -> list[dict[str, float | int]]:
    grid = []
    for max_leaf_nodes in [10, 15, 20]:
        for min_samples_leaf in [50, 75]:
            for l2_regularization in [0.1, 0.5]:
                for max_iter in [80, 150]:
                    grid.append(
                        {
                            "max_leaf_nodes": max_leaf_nodes,
                            "min_samples_leaf": min_samples_leaf,
                            "l2_regularization": l2_regularization,
                            "learning_rate": 0.05,
                            "max_iter": max_iter,
                        }
                    )
    return grid


def _lgbm_param_grid() -> list[dict[str, float | int]]:
    grid = []
    for num_leaves in [7, 15, 31]:
        for min_child_samples in [20, 50, 100]:
            for learning_rate in [0.03, 0.05, 0.1]:
                for n_estimators in [50, 100, 200]:
                    for reg_lambda in [0.0, 0.5, 1.0]:
                        grid.append(
                            {
                                "num_leaves": num_leaves,
                                "min_child_samples": min_child_samples,
                                "learning_rate": learning_rate,
                                "n_estimators": n_estimators,
                                "reg_lambda": reg_lambda,
                            }
                        )
    return grid


def _predict_router(
    data: pd.DataFrame,
    router_name: str,
    label_col: str,
    params: dict[str, object] | None = None,
) -> pd.DataFrame:
    rows = []
    train = data[data["split"] == "dev"].copy()
    test = data[data["split"] == "test"].copy()

    if router_name == "oracle":
        for split_data in [train, test]:
            for row in split_data.to_dict(orient="records"):
                rows.append(
                    {
                        "page_id": row["page_id"],
                        "split": row["split"],
                        "oracle_label": row[label_col],
                        "predicted_parser": row[label_col],
                        "router_prediction_latency_ms": 0.0,
                    }
                )
        return pd.DataFrame(rows)

    model = _build_model(router_name, params)
    model.fit(train[FEATURE_COLUMNS], train[label_col])

    for split_data in [train, test]:
        start = time.perf_counter()
        predictions = model.predict(split_data[FEATURE_COLUMNS])
        latency_ms = (time.perf_counter() - start) * 1000 / max(len(split_data), 1)
        for row, prediction in zip(split_data.to_dict(orient="records"), predictions, strict=True):
            rows.append(
                {
                    "page_id": row["page_id"],
                    "split": row["split"],
                    "oracle_label": row[label_col],
                    "predicted_parser": prediction,
                    "router_prediction_latency_ms": latency_ms,
                }
            )
    return pd.DataFrame(rows)


def _build_model(router_name: str, params: dict[str, object] | None = None) -> Pipeline:
    if router_name == "logreg":
        return Pipeline(
            [
                ("scale", StandardScaler()),
                ("model", LogisticRegression(max_iter=2000, random_state=DEFAULT_SEED)),
            ]
        )
    if router_name == "hgb":
        return _build_hgb_model({})
    if router_name == "hgb_tuned":
        return _build_hgb_model(params or {})
    if router_name == "lgbm_tuned":
        return _build_lgbm_model(params or {})
    raise ValueError(f"Unknown router: {router_name}")


def _build_hgb_model(params: dict[str, object]) -> Pipeline:
    model_params = {
        key: params[key]
        for key in ["max_leaf_nodes", "min_samples_leaf", "l2_regularization", "learning_rate", "max_iter"]
        if key in params
    }
    return Pipeline(
        [
            ("model", HistGradientBoostingClassifier(random_state=DEFAULT_SEED, **model_params)),
        ]
    )


def _build_lgbm_model(params: dict[str, object]) -> Pipeline:
    from lightgbm import LGBMClassifier

    model_params = {
        key: params[key]
        for key in ["num_leaves", "min_child_samples", "learning_rate", "n_estimators", "reg_lambda"]
        if key in params
    }
    return Pipeline(
        [
            (
                "model",
                LGBMClassifier(
                    random_state=DEFAULT_SEED,
                    verbosity=-1,
                    **model_params,
                ),
            ),
        ]
    )


def _score_predictions(
    predictions: pd.DataFrame,
    candidate_scores: pd.DataFrame,
    policy_name: str,
    router_name: str,
    feature_latency: pd.DataFrame,
) -> pd.DataFrame:
    selected = predictions.merge(
        candidate_scores,
        left_on=["page_id", "split", "predicted_parser"],
        right_on=["page_id", "split", "parser"],
        how="left",
        validate="one_to_one",
    ).merge(feature_latency, on="page_id", how="left", validate="many_to_one")
    selected["router"] = router_name
    selected["label_policy"] = policy_name
    selected["routed_latency_ms"] = (
        selected["median_latency_ms"]
        + selected["feature_latency_ms"].fillna(0.0)
        + selected["router_prediction_latency_ms"].fillna(0.0)
    )
    selected["correct_label"] = selected["predicted_parser"] == selected["oracle_label"]
    return selected


def _summarize_router(routed: pd.DataFrame) -> list[dict[str, object]]:
    rows = []
    for split, group in routed.groupby("split", sort=False):
        rows.append(
            {
                "router": routed["router"].iloc[0],
                "label_policy": routed["label_policy"].iloc[0],
                "split": split,
                "precision": group["precision"].mean(),
                "recall": group["recall"].mean(),
                "f1_mean": group["f1"].mean(),
                "median_latency_ms": group["routed_latency_ms"].median(),
                "selected_parser_median_latency_ms": group["median_latency_ms"].median(),
                "feature_median_latency_ms": group["feature_latency_ms"].median(),
                "prediction_median_latency_ms": group["router_prediction_latency_ms"].median(),
                "p95_latency_ms": group["routed_latency_ms"].quantile(0.95),
                "label_accuracy": group["correct_label"].mean(),
                "pages": group["page_id"].nunique(),
            }
        )
    return rows


def _importance_rows(
    data: pd.DataFrame,
    router_name: str,
    label_col: str,
    policy_name: str,
    params: dict[str, object] | None = None,
) -> list[dict[str, object]]:
    train = data[data["split"] == "dev"].copy()
    test = data[data["split"] == "test"].copy()
    model = _build_model(router_name, params)
    model.fit(train[FEATURE_COLUMNS], train[label_col])
    result = permutation_importance(
        model,
        test[FEATURE_COLUMNS],
        test[label_col],
        n_repeats=5,
        random_state=DEFAULT_SEED,
    )
    importances = result.importances_mean
    return [
        {
            "router": router_name,
            "label_policy": policy_name,
            "feature": feature,
            "importance": float(importance) if not math.isnan(float(importance)) else 0.0,
        }
        for feature, importance in zip(FEATURE_COLUMNS, importances, strict=True)
    ]


def routing_distribution(predictions: pd.DataFrame) -> pd.DataFrame:
    counts = (
        predictions.groupby(["router", "label_policy", "split", "predicted_parser"], dropna=False)
        .size()
        .reset_index(name="pages")
    )
    totals = counts.groupby(["router", "label_policy", "split"])["pages"].transform("sum")
    counts["percent"] = counts["pages"] / totals
    return counts


def results_markdown(results: pd.DataFrame, distribution: pd.DataFrame) -> str:
    lines = [
        "# Learned Router Results",
        "",
        "Router latency is simulated as selected-parser median latency plus feature extraction and prediction latency.",
        "",
        "## Router Results",
        "",
        "| Router | Label policy | Split | F1 | Precision | Recall | Median ms | Parser ms | Feature ms | Label accuracy | Pages |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in results.sort_values(["split", "label_policy", "router"]).to_dict(orient="records"):
        lines.append(
            "| {router} | {policy} | {split} | {f1:.4f} | {precision:.4f} | {recall:.4f} | "
            "{median:.2f} | {parser_ms:.2f} | {feature_ms:.2f} | {accuracy:.2%} | {pages:.0f} |".format(
                router=row["router"],
                policy=row["label_policy"],
                split=row["split"],
                f1=_finite(row.get("f1_mean")),
                precision=_finite(row.get("precision")),
                recall=_finite(row.get("recall")),
                median=_finite(row.get("median_latency_ms")),
                parser_ms=_finite(row.get("selected_parser_median_latency_ms")),
                feature_ms=_finite(row.get("feature_median_latency_ms")),
                accuracy=_finite(row.get("label_accuracy")),
                pages=_finite(row.get("pages")),
            )
        )

    lines.extend(
        [
            "",
            "## Routing Distribution",
            "",
            "| Router | Label policy | Split | Parser | Pages | Percent |",
            "|---|---|---|---|---:|---:|",
        ]
    )
    for row in distribution.sort_values(["split", "label_policy", "router", "predicted_parser"]).to_dict(orient="records"):
        lines.append(
            "| {router} | {policy} | {split} | {parser} | {pages:.0f} | {percent:.1%} |".format(
                router=row["router"],
                policy=row["label_policy"],
                split=row["split"],
                parser=row["predicted_parser"],
                pages=_finite(row.get("pages")),
                percent=_finite(row.get("percent")),
            )
        )
    return "\n".join(lines) + "\n"


def _finite(value: object) -> float:
    if value is None:
        return 0.0
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return 0.0
    return 0.0 if math.isnan(numeric) else numeric
