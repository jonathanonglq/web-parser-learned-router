#!/usr/bin/env python
"""Train and evaluate oracle and learned parser routers."""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import FASTEST_ACCEPTABLE_TOLERANCE, OUTPUTS_DIR, PROCESSED_DIR, REPORTS_DIR
from src.features import extract_features
from src.io_utils import read_parquet, write_csv, write_json, write_parquet
from src.labels import build_labels
from src.router_eval import evaluate_routers, results_markdown, routing_distribution
from src.targets import BASELINE_TARGETS


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", default=PROCESSED_DIR / "wcxb_pages.parquet")
    parser.add_argument("--candidate-scores", default=OUTPUTS_DIR / "candidate_scores.parquet")
    parser.add_argument("--features-output", default=OUTPUTS_DIR / "features.parquet")
    parser.add_argument("--labels-output", default=OUTPUTS_DIR / "oracle_labels.parquet")
    parser.add_argument("--reports-dir", default=REPORTS_DIR)
    parser.add_argument("--tolerance", type=float, default=FASTEST_ACCEPTABLE_TOLERANCE)
    parser.add_argument("--feature-set", choices=["cheap", "full"], default="cheap")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pages = read_parquet(args.pages)
    candidate_scores = read_parquet(args.candidate_scores)

    features = build_timed_features(pages, args.feature_set)
    labels = build_labels(candidate_scores, args.tolerance)
    results, predictions, importances, tuning, tuning_grid = evaluate_routers(features, labels, candidate_scores)
    distribution = routing_distribution(predictions)
    comparisons = compare_to_target(results)

    reports_dir = Path(args.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    write_parquet(features, args.features_output)
    write_parquet(labels, args.labels_output)
    write_csv(results, reports_dir / "router_results.csv")
    write_csv(predictions, reports_dir / "router_predictions.csv")
    write_csv(distribution, reports_dir / "routing_distribution.csv")
    write_csv(importances, reports_dir / "feature_importance.csv")
    write_csv(tuning, reports_dir / "model_tuning.csv")
    write_csv(tuning_grid, reports_dir / "model_tuning_grid.csv")
    write_csv(tuning, reports_dir / "hgb_tuning.csv")
    write_csv(tuning_grid, reports_dir / "hgb_tuning_grid.csv")
    write_csv(comparisons, reports_dir / "target_comparison.csv")
    (reports_dir / "router_results.md").write_text(results_markdown(results, distribution), encoding="utf-8")
    write_json(
        reports_dir / "run_metadata.json",
        {
            "run_timestamp": datetime.now(timezone.utc).isoformat(),
            "fastest_acceptable_tolerance": args.tolerance,
            "feature_set": args.feature_set,
            "routers": ["oracle", "logreg", "hgb", "hgb_tuned", "lgbm_tuned"],
            "label_policies": ["best_f1", "fastest_acceptable"],
            "candidate_parsers": sorted(candidate_scores["parser"].unique().tolist()),
            "baseline_targets": BASELINE_TARGETS,
        },
    )
    print(f"Wrote router reports to {reports_dir}")


def build_timed_features(pages: pd.DataFrame, feature_set: str) -> pd.DataFrame:
    rows = []
    for page in pages.to_dict(orient="records"):
        start = time.perf_counter()
        features = extract_features(page.get("html") or "", page.get("url") or "", feature_set=feature_set)
        feature_latency_ms = (time.perf_counter() - start) * 1000
        rows.append(
            {
                "page_id": page["page_id"],
                "split": page["split"],
                "page_type": page.get("page_type"),
                "feature_latency_ms": feature_latency_ms,
                **features,
            }
        )
    return pd.DataFrame(rows)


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


if __name__ == "__main__":
    main()
