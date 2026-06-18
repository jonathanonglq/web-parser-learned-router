"""Small IO helpers for benchmark scripts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def ensure_parent(path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def write_json(path: str | Path, data: dict[str, Any]) -> None:
    target = ensure_parent(path)
    target.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def read_parquet(path: str | Path) -> pd.DataFrame:
    return pd.read_parquet(path)


def write_parquet(df: pd.DataFrame, path: str | Path) -> None:
    target = ensure_parent(path)
    df.to_parquet(target, index=False)


def write_csv(df: pd.DataFrame, path: str | Path) -> None:
    target = ensure_parent(path)
    df.to_csv(target, index=False)

