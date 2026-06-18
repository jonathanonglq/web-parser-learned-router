"""Evaluation metrics for extracted text."""

from __future__ import annotations

from collections import Counter

from src.normalize import html_to_text, tokenize


def token_overlap_count(pred_tokens: list[str], truth_tokens: list[str]) -> int:
    pred_counts = Counter(pred_tokens)
    truth_counts = Counter(truth_tokens)
    return sum((pred_counts & truth_counts).values())


def precision_recall_f1(output_text: str, ground_truth: str) -> dict[str, float | int]:
    output_tokens = tokenize(output_text)
    truth_tokens = tokenize(ground_truth)

    if not output_tokens and not truth_tokens:
        return {
            "precision": 1.0,
            "recall": 1.0,
            "f1": 1.0,
            "overlap_tokens": 0,
            "output_tokens": 0,
            "ground_truth_tokens": 0,
        }
    if not output_tokens or not truth_tokens:
        return {
            "precision": 0.0,
            "recall": 0.0,
            "f1": 0.0,
            "overlap_tokens": 0,
            "output_tokens": len(output_tokens),
            "ground_truth_tokens": len(truth_tokens),
        }

    overlap = token_overlap_count(output_tokens, truth_tokens)
    precision = overlap / len(output_tokens)
    recall = overlap / len(truth_tokens)
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    return {
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "overlap_tokens": overlap,
        "output_tokens": len(output_tokens),
        "ground_truth_tokens": len(truth_tokens),
    }


def html_text_token_count(html: str) -> int:
    return len(tokenize(html_to_text(html)))


def compression_ratio(output_token_count: int, html_token_count: int) -> float:
    if html_token_count == 0:
        return 0.0
    return output_token_count / html_token_count

