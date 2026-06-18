#!/usr/bin/env python
"""Build per-page candidate parser scores from prior experiment outputs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import (
    OUTPUTS_DIR,
    PROCESSED_DIR,
    SOURCE_PAGES,
    SOURCE_WEB_PARSER_OUTPUTS,
    SOURCE_WEB_PARSER_PLUS_OUTPUTS,
)
from src.io_utils import read_parquet, write_parquet
from src.metrics import compression_ratio, html_text_token_count, precision_recall_f1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pages", default=SOURCE_PAGES)
    parser.add_argument("--web-parser-outputs", default=SOURCE_WEB_PARSER_OUTPUTS)
    parser.add_argument("--web-parser-plus-outputs", default=SOURCE_WEB_PARSER_PLUS_OUTPUTS)
    parser.add_argument("--pages-output", default=PROCESSED_DIR / "wcxb_pages.parquet")
    parser.add_argument("--output", default=OUTPUTS_DIR / "candidate_scores.parquet")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pages = read_parquet(args.pages)
    web_parser_outputs = read_parquet(args.web_parser_outputs)
    plus_outputs = read_parquet(args.web_parser_plus_outputs)

    outputs = pd.concat(
        [
            web_parser_outputs[web_parser_outputs["parser"].isin(["readability", "justext"])],
            plus_outputs[plus_outputs["parser"] == "trafilatura_fast"],
        ],
        ignore_index=True,
    )
    candidate_scores = build_candidate_scores(pages, outputs)

    write_parquet(pages, args.pages_output)
    write_parquet(candidate_scores, args.output)
    print(f"Wrote {len(candidate_scores)} candidate score rows to {args.output}")


def build_candidate_scores(pages: pd.DataFrame, outputs: pd.DataFrame) -> pd.DataFrame:
    page_lookup = pages.set_index("page_id")
    rows = []
    group_cols = ["page_id", "split", "parser"]
    for (page_id, split, parser), group in outputs.groupby(group_cols, sort=False):
        page = page_lookup.loc[page_id]
        first = group.sort_values("run_id").iloc[0]
        output_text = first.get("output_text") or ""
        scores = precision_recall_f1(output_text, page.get("ground_truth") or "")
        html_tokens = html_text_token_count(page.get("html") or "")
        output_tokens = int(scores["output_tokens"])
        rows.append(
            {
                "page_id": page_id,
                "split": split,
                "parser": parser,
                "url": first.get("url"),
                "page_type": first.get("page_type"),
                **scores,
                "html_text_tokens": html_tokens,
                "compression_ratio": compression_ratio(output_tokens, html_tokens),
                "median_latency_ms": float(group["latency_ms"].median()),
                "p95_latency_ms": float(group["latency_ms"].quantile(0.95)),
                "mean_latency_ms": float(group["latency_ms"].mean()),
                "error_rate": float(group["error"].notna().mean()),
                "empty_output": output_tokens == 0,
                "runs": int(group["run_id"].nunique()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
