import pandas as pd

from src.labels import build_labels


def test_build_labels_picks_best_and_fastest_acceptable():
    candidate_scores = pd.DataFrame(
        [
            {"page_id": "p1", "split": "dev", "parser": "slow_best", "f1": 0.90, "median_latency_ms": 30.0},
            {"page_id": "p1", "split": "dev", "parser": "fast_close", "f1": 0.88, "median_latency_ms": 10.0},
            {"page_id": "p1", "split": "dev", "parser": "fast_bad", "f1": 0.70, "median_latency_ms": 5.0},
        ]
    )

    labels = build_labels(candidate_scores, tolerance=0.03)

    assert labels.loc[0, "best_f1_label"] == "slow_best"
    assert labels.loc[0, "fastest_acceptable_label"] == "fast_close"
