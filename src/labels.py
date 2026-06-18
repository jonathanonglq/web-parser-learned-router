"""Oracle label policies for parser routing."""

from __future__ import annotations

import pandas as pd


def build_labels(candidate_scores: pd.DataFrame, tolerance: float) -> pd.DataFrame:
    rows = []
    for page_id, group in candidate_scores.groupby("page_id", sort=False):
        group = group.sort_values(["f1", "median_latency_ms"], ascending=[False, True])
        best = group.iloc[0]
        best_f1 = float(best["f1"])
        acceptable = group[group["f1"] >= best_f1 - tolerance].sort_values(["median_latency_ms", "f1"], ascending=[True, False])
        fastest_acceptable = acceptable.iloc[0]
        rows.append(
            {
                "page_id": page_id,
                "split": best["split"],
                "best_f1_label": best["parser"],
                "fastest_acceptable_label": fastest_acceptable["parser"],
                "best_f1": best_f1,
                "fastest_acceptable_f1": float(fastest_acceptable["f1"]),
                "fastest_acceptable_latency_ms": float(fastest_acceptable["median_latency_ms"]),
            }
        )
    return pd.DataFrame(rows)
