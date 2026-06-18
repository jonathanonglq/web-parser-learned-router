#!/usr/bin/env python
"""Run a real end-to-end confirmation benchmark for the learned HGB router."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import DEFAULT_SEED, OUTPUTS_DIR, PROCESSED_DIR, REPORTS_DIR
from src.features import FEATURE_COLUMNS, extract_features
from src.io_utils import read_parquet, write_csv, write_json, write_parquet
from src.labels import build_labels
from src.metrics import compression_ratio, html_text_token_count, precision_recall_f1
from src.parsers import extract_with_parser
from src.targets import BASELINE_TARGETS


PARSERS = ("trafilatura", "trafilatura_fast", "hgb_best_f1_real_routed")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", default=PROCESSED_DIR / "wcxb_pages.parquet")
    parser.add_argument("--candidate-scores", default=OUTPUTS_DIR / "candidate_scores.parquet")
    parser.add_argument("--output", default=OUTPUTS_DIR / "confirmation_outputs.parquet")
    parser.add_argument("--reports-dir", default=REPORTS_DIR / "confirmation_real_routed")
    parser.add_argument("--num-runs", type=int, default=10)
    parser.add_argument("--split", default="test")
    parser.add_argument("--feature-set", choices=["cheap", "full"], default="cheap")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pages = read_parquet(args.pages)
    pages = pages[pages["split"] == args.split].reset_index(drop=True)
    candidate_scores = read_parquet(args.candidate_scores)
    model = train_hgb_best_f1_router(read_parquet(args.pages), candidate_scores, args.feature_set)

    outputs = run_confirmation(pages, model, args.num_runs, args.feature_set)
    evaluated = evaluate_confirmation(pages, outputs)
    by_run = aggregate_by_run(evaluated)
    results = aggregate_results(by_run)
    decisions = routing_distribution(outputs)
    comparison = compare_to_target(results)

    reports_dir = Path(args.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    write_parquet(outputs, args.output)
    write_csv(evaluated, reports_dir / "page_scores.csv")
    write_csv(by_run, reports_dir / "results_by_run.csv")
    write_csv(results, reports_dir / "results.csv")
    write_csv(decisions, reports_dir / "routing_distribution.csv")
    write_csv(comparison, reports_dir / "target_comparison.csv")
    (reports_dir / "results.md").write_text(results_markdown(results, comparison, decisions), encoding="utf-8")
    write_json(
        reports_dir / "run_metadata.json",
        {
            "run_timestamp": datetime.now(timezone.utc).isoformat(),
            "num_runs": args.num_runs,
            "split": args.split,
            "feature_set": args.feature_set,
            "parsers": list(PARSERS),
            "router": "hgb_best_f1_real_routed",
            "router_training": "trained once on dev before timed runs; training time excluded",
            "baseline_targets": BASELINE_TARGETS,
        },
    )
    print(f"Wrote confirmation reports to {reports_dir}")


def train_hgb_best_f1_router(pages: pd.DataFrame, candidate_scores: pd.DataFrame, feature_set: str) -> HistGradientBoostingClassifier:
    labels = build_labels(candidate_scores, tolerance=0.03)
    dev_pages = pages[pages["split"] == "dev"].copy()
    rows = []
    for page in dev_pages.to_dict(orient="records"):
        rows.append(
            {
                "page_id": page["page_id"],
                **extract_features(page.get("html") or "", page.get("url") or "", feature_set=feature_set),
            }
        )
    features = pd.DataFrame(rows)
    training = features.merge(labels[["page_id", "best_f1_label"]], on="page_id", validate="one_to_one")
    model = HistGradientBoostingClassifier(random_state=DEFAULT_SEED)
    model.fit(training[FEATURE_COLUMNS].to_numpy(), training["best_f1_label"])
    return model


def run_confirmation(
    pages: pd.DataFrame,
    model: HistGradientBoostingClassifier,
    num_runs: int,
    feature_set: str,
) -> pd.DataFrame:
    rows = []
    for run_id in range(1, num_runs + 1):
        print(f"Starting confirmation run {run_id}/{num_runs} over {len(pages)} pages")
        for page in pages.to_dict(orient="records"):
            for parser_name in PARSERS:
                error = None
                output_text = ""
                selected_parser = parser_name
                feature_latency_ms = 0.0
                prediction_latency_ms = 0.0
                parser_latency_ms = 0.0
                start_total = time.perf_counter()
                try:
                    if parser_name == "hgb_best_f1_real_routed":
                        start_features = time.perf_counter()
                        features = extract_features(page.get("html") or "", page.get("url") or "", feature_set=feature_set)
                        feature_latency_ms = (time.perf_counter() - start_features) * 1000
                        feature_values = [[features[column] for column in FEATURE_COLUMNS]]

                        start_prediction = time.perf_counter()
                        selected_parser = str(model.predict(feature_values)[0])
                        prediction_latency_ms = (time.perf_counter() - start_prediction) * 1000

                        start_parser = time.perf_counter()
                        output_text = extract_with_parser(selected_parser, page["html"], page.get("url"))
                        parser_latency_ms = (time.perf_counter() - start_parser) * 1000
                    else:
                        start_parser = time.perf_counter()
                        output_text = extract_with_parser(parser_name, page["html"], page.get("url"))
                        parser_latency_ms = (time.perf_counter() - start_parser) * 1000
                except Exception as exc:
                    error = f"{type(exc).__name__}: {exc}"
                total_latency_ms = (time.perf_counter() - start_total) * 1000
                rows.append(
                    {
                        "run_id": run_id,
                        "page_id": page["page_id"],
                        "split": page["split"],
                        "parser": parser_name,
                        "selected_parser": selected_parser,
                        "url": page.get("url"),
                        "page_type": page.get("page_type"),
                        "output_text": output_text or "",
                        "latency_ms": total_latency_ms,
                        "feature_latency_ms": feature_latency_ms,
                        "prediction_latency_ms": prediction_latency_ms,
                        "parser_latency_ms": parser_latency_ms,
                        "error": error,
                    }
                )
    return pd.DataFrame(rows)


def evaluate_confirmation(pages: pd.DataFrame, outputs: pd.DataFrame) -> pd.DataFrame:
    joined = outputs.merge(
        pages[["page_id", "html", "ground_truth", "domain"]],
        on="page_id",
        how="left",
        validate="many_to_one",
    )
    rows = []
    for row in joined.to_dict(orient="records"):
        scores = precision_recall_f1(row.get("output_text") or "", row.get("ground_truth") or "")
        html_tokens = html_text_token_count(row.get("html") or "")
        output_tokens = int(scores["output_tokens"])
        rows.append(
            {
                **{
                    key: row.get(key)
                    for key in [
                        "run_id",
                        "page_id",
                        "split",
                        "parser",
                        "selected_parser",
                        "url",
                        "domain",
                        "page_type",
                    ]
                },
                **scores,
                "html_text_tokens": html_tokens,
                "compression_ratio": compression_ratio(output_tokens, html_tokens),
                "latency_ms": float(row.get("latency_ms") or 0.0),
                "feature_latency_ms": float(row.get("feature_latency_ms") or 0.0),
                "prediction_latency_ms": float(row.get("prediction_latency_ms") or 0.0),
                "parser_latency_ms": float(row.get("parser_latency_ms") or 0.0),
                "error": row.get("error"),
                "has_error": bool(row.get("error")),
                "is_empty_output": output_tokens == 0,
            }
        )
    return pd.DataFrame(rows)


def aggregate_by_run(evaluated: pd.DataFrame) -> pd.DataFrame:
    return (
        evaluated.groupby(["run_id", "parser", "split"], dropna=False)
        .agg(
            precision=("precision", "mean"),
            recall=("recall", "mean"),
            f1=("f1", "mean"),
            median_latency_ms=("latency_ms", "median"),
            p95_latency_ms=("latency_ms", lambda values: float(values.quantile(0.95))),
            median_feature_latency_ms=("feature_latency_ms", "median"),
            median_prediction_latency_ms=("prediction_latency_ms", "median"),
            median_parser_latency_ms=("parser_latency_ms", "median"),
            error_rate=("has_error", "mean"),
            empty_output_rate=("is_empty_output", "mean"),
            mean_compression_ratio=("compression_ratio", "mean"),
            pages=("page_id", "nunique"),
        )
        .reset_index()
    )


def aggregate_results(by_run: pd.DataFrame) -> pd.DataFrame:
    return (
        by_run.groupby(["parser", "split"], dropna=False)
        .agg(
            precision=("precision", "mean"),
            recall=("recall", "mean"),
            f1_mean=("f1", "mean"),
            f1_std=("f1", "std"),
            median_latency_ms=("median_latency_ms", "mean"),
            median_latency_ms_std=("median_latency_ms", "std"),
            p95_latency_ms=("p95_latency_ms", "mean"),
            median_feature_latency_ms=("median_feature_latency_ms", "mean"),
            median_prediction_latency_ms=("median_prediction_latency_ms", "mean"),
            median_parser_latency_ms=("median_parser_latency_ms", "mean"),
            error_rate=("error_rate", "mean"),
            empty_output_rate=("empty_output_rate", "mean"),
            mean_compression_ratio=("mean_compression_ratio", "mean"),
            runs=("run_id", "nunique"),
            pages=("pages", "max"),
        )
        .reset_index()
    )


def routing_distribution(outputs: pd.DataFrame) -> pd.DataFrame:
    routed = outputs[outputs["parser"] == "hgb_best_f1_real_routed"]
    counts = routed.groupby(["split", "selected_parser"], dropna=False).size().reset_index(name="rows")
    counts["pages"] = counts["rows"] / max(routed["run_id"].nunique(), 1)
    counts["percent"] = counts["rows"] / max(len(routed), 1)
    return counts


def compare_to_target(results: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in results.to_dict(orient="records"):
        target = BASELINE_TARGETS.get(row["split"])
        if not target:
            continue
        f1_delta = float(row["f1_mean"]) - target["f1_mean"]
        latency_delta = float(row["median_latency_ms"]) - target["median_latency_ms"]
        rows.append(
            {
                **row,
                "target_parser": target["parser"],
                "target_f1": target["f1_mean"],
                "target_median_latency_ms": target["median_latency_ms"],
                "f1_delta": f1_delta,
                "median_latency_delta_ms": latency_delta,
                "beats_f1": f1_delta > 0,
                "beats_speed": latency_delta < 0,
                "beats_both": f1_delta > 0 and latency_delta < 0,
            }
        )
    return pd.DataFrame(rows)


def results_markdown(results: pd.DataFrame, comparison: pd.DataFrame, distribution: pd.DataFrame) -> str:
    lines = [
        "# Real Routed Confirmation Results",
        "",
        "HGB is trained once on dev before timed runs. Training time is excluded.",
        "",
        "## Results",
        "",
        "| Parser | Split | F1 | F1 std | Median ms | P95 ms | Parser ms | Feature ms | Prediction ms |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in results.sort_values(["split", "parser"]).to_dict(orient="records"):
        lines.append(
            "| {parser} | {split} | {f1:.4f} | {f1_std:.4f} | {median:.2f} | {p95:.2f} | "
            "{parser_ms:.2f} | {feature_ms:.2f} | {prediction_ms:.4f} |".format(
                parser=row["parser"],
                split=row["split"],
                f1=float(row["f1_mean"]),
                f1_std=0.0 if pd.isna(row.get("f1_std")) else float(row["f1_std"]),
                median=float(row["median_latency_ms"]),
                p95=float(row["p95_latency_ms"]),
                parser_ms=float(row["median_parser_latency_ms"]),
                feature_ms=float(row["median_feature_latency_ms"]),
                prediction_ms=float(row["median_prediction_latency_ms"]),
            )
        )
    lines.extend(
        [
            "",
            "## Target Comparison",
            "",
            "| Parser | Split | F1 delta | Median ms delta | Beats both |",
            "|---|---|---:|---:|---|",
        ]
    )
    for row in comparison.sort_values(["split", "parser"]).to_dict(orient="records"):
        lines.append(
            "| {parser} | {split} | {f1_delta:+.4f} | {latency_delta:+.2f} | {beats_both} |".format(
                parser=row["parser"],
                split=row["split"],
                f1_delta=float(row["f1_delta"]),
                latency_delta=float(row["median_latency_delta_ms"]),
                beats_both="yes" if row["beats_both"] else "no",
            )
        )
    lines.extend(
        [
            "",
            "## HGB Routing Distribution",
            "",
            "| Split | Selected parser | Pages | Percent |",
            "|---|---|---:|---:|",
        ]
    )
    for row in distribution.sort_values(["split", "selected_parser"]).to_dict(orient="records"):
        lines.append(
            "| {split} | {parser} | {pages:.0f} | {percent:.1%} |".format(
                split=row["split"],
                parser=row["selected_parser"],
                pages=float(row["pages"]),
                percent=float(row["percent"]),
            )
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
