"""Cheap pre-parser HTML features for learned routing."""

from __future__ import annotations

import re
from urllib.parse import urlparse

import pandas as pd
from bs4 import BeautifulSoup

from src.normalize import html_to_text, tokenize


FEATURE_COLUMNS = [
    "html_bytes",
    "visible_text_chars",
    "visible_text_tokens",
    "text_to_html_ratio",
    "unique_token_ratio",
    "link_count",
    "link_text_tokens",
    "link_density",
    "paragraph_count",
    "avg_paragraph_tokens",
    "max_paragraph_tokens",
    "heading_count",
    "list_count",
    "table_count",
    "form_count",
    "nav_count",
    "header_count",
    "footer_count",
    "script_count",
    "style_count",
    "script_style_ratio",
    "url_length",
    "url_path_depth",
    "url_has_query",
]

_TAG_RE = re.compile(r"<[^>]+>")
_SCRIPT_STYLE_RE = re.compile(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", re.IGNORECASE | re.DOTALL)
_ANCHOR_RE = re.compile(r"<a\b[^>]*>(.*?)</a>", re.IGNORECASE | re.DOTALL)
_PARAGRAPH_RE = re.compile(r"<p\b[^>]*>(.*?)</p>", re.IGNORECASE | re.DOTALL)


def build_feature_table(pages: pd.DataFrame, feature_set: str = "cheap") -> pd.DataFrame:
    rows = []
    for page in pages.to_dict(orient="records"):
        features = extract_features(page.get("html") or "", page.get("url") or "", feature_set=feature_set)
        rows.append(
            {
                "page_id": page["page_id"],
                "split": page["split"],
                "page_type": page.get("page_type"),
                **features,
            }
        )
    return pd.DataFrame(rows)


def extract_features(html: str, url: str = "", feature_set: str = "cheap") -> dict[str, float | int]:
    if feature_set == "cheap":
        return extract_cheap_features(html, url)
    if feature_set == "full":
        return extract_full_features(html, url)
    raise ValueError(f"Unknown feature set: {feature_set}")


def extract_cheap_features(html: str, url: str = "") -> dict[str, float | int]:
    html = html or ""
    html_lower = html.lower()
    html_bytes = len(html.encode("utf-8"))
    text_html = _SCRIPT_STYLE_RE.sub(" ", html)
    visible_text = _TAG_RE.sub(" ", text_html)
    visible_tokens = tokenize(visible_text)
    token_count = len(visible_tokens)

    anchor_texts = [_TAG_RE.sub(" ", match) for match in _ANCHOR_RE.findall(html)]
    link_text_tokens = sum(len(tokenize(text)) for text in anchor_texts)
    paragraph_lengths = [len(tokenize(_TAG_RE.sub(" ", text))) for text in _PARAGRAPH_RE.findall(html)]
    paragraph_lengths = [length for length in paragraph_lengths if length]

    link_count = html_lower.count("<a")
    script_count = html_lower.count("<script")
    style_count = html_lower.count("<style")
    total_tag_count = max(html_lower.count("<"), 1)

    parsed_url = urlparse(url or "")
    path_parts = [part for part in parsed_url.path.split("/") if part]

    return {
        "html_bytes": html_bytes,
        "visible_text_chars": len(visible_text),
        "visible_text_tokens": token_count,
        "text_to_html_ratio": len(visible_text) / max(html_bytes, 1),
        "unique_token_ratio": len(set(visible_tokens)) / max(token_count, 1),
        "link_count": link_count,
        "link_text_tokens": link_text_tokens,
        "link_density": link_text_tokens / max(token_count, 1),
        "paragraph_count": len(paragraph_lengths),
        "avg_paragraph_tokens": sum(paragraph_lengths) / max(len(paragraph_lengths), 1),
        "max_paragraph_tokens": max(paragraph_lengths) if paragraph_lengths else 0,
        "heading_count": sum(html_lower.count(f"<h{level}") for level in range(1, 7)),
        "list_count": html_lower.count("<ul") + html_lower.count("<ol") + html_lower.count("<li"),
        "table_count": html_lower.count("<table"),
        "form_count": html_lower.count("<form"),
        "nav_count": html_lower.count("<nav"),
        "header_count": html_lower.count("<header"),
        "footer_count": html_lower.count("<footer"),
        "script_count": script_count,
        "style_count": style_count,
        "script_style_ratio": (script_count + style_count) / total_tag_count,
        "url_length": len(url or ""),
        "url_path_depth": len(path_parts),
        "url_has_query": int(bool(parsed_url.query)),
    }


def extract_full_features(html: str, url: str = "") -> dict[str, float | int]:
    soup = BeautifulSoup(html or "", "lxml")
    visible_text = html_to_text(html)
    visible_tokens = tokenize(visible_text)
    token_count = len(visible_tokens)
    html_bytes = len((html or "").encode("utf-8"))

    links = soup.find_all("a")
    link_text_tokens = sum(len(tokenize(link.get_text(" ", strip=True))) for link in links)

    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    paragraph_lengths = [len(tokenize(text)) for text in paragraphs if text]

    parsed_url = urlparse(url or "")
    path_parts = [part for part in parsed_url.path.split("/") if part]
    script_style_count = len(soup.find_all("script")) + len(soup.find_all("style"))

    return {
        "html_bytes": html_bytes,
        "visible_text_chars": len(visible_text),
        "visible_text_tokens": token_count,
        "text_to_html_ratio": len(visible_text) / max(html_bytes, 1),
        "unique_token_ratio": len(set(visible_tokens)) / max(token_count, 1),
        "link_count": len(links),
        "link_text_tokens": link_text_tokens,
        "link_density": link_text_tokens / max(token_count, 1),
        "paragraph_count": len(paragraph_lengths),
        "avg_paragraph_tokens": sum(paragraph_lengths) / max(len(paragraph_lengths), 1),
        "max_paragraph_tokens": max(paragraph_lengths) if paragraph_lengths else 0,
        "heading_count": len(soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])),
        "list_count": len(soup.find_all(["ul", "ol", "li"])),
        "table_count": len(soup.find_all("table")),
        "form_count": len(soup.find_all("form")),
        "nav_count": len(soup.find_all("nav")),
        "header_count": len(soup.find_all("header")),
        "footer_count": len(soup.find_all("footer")),
        "script_count": len(soup.find_all("script")),
        "style_count": len(soup.find_all("style")),
        "script_style_ratio": script_style_count / max(len(soup.find_all()), 1),
        "url_length": len(url or ""),
        "url_path_depth": len(path_parts),
        "url_has_query": int(bool(parsed_url.query)),
    }


def feature_importance_table(model: object) -> pd.DataFrame:
    if hasattr(model, "feature_importances_"):
        return pd.DataFrame({"feature": FEATURE_COLUMNS, "importance": model.feature_importances_}).sort_values(
            "importance",
            ascending=False,
        )
    if hasattr(model, "coef_"):
        coefficients = getattr(model, "coef_")
        importance = abs(coefficients).mean(axis=0)
        return pd.DataFrame({"feature": FEATURE_COLUMNS, "importance": importance}).sort_values(
            "importance",
            ascending=False,
        )
    return pd.DataFrame({"feature": FEATURE_COLUMNS, "importance": [0.0 for _ in FEATURE_COLUMNS]})
