"""Text normalization helpers."""

from __future__ import annotations

import html
import re

from bs4 import BeautifulSoup


_WHITESPACE_RE = re.compile(r"\s+")
_TOKEN_RE = re.compile(r"\b\w+(?:['-]\w+)?\b", re.UNICODE)


def normalize_text(text: str | None) -> str:
    """Normalize text for benchmark comparison without aggressive NLP cleanup."""
    if not text:
        return ""
    text = html.unescape(str(text))
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = _WHITESPACE_RE.sub(" ", text)
    return text.strip().lower()


def tokenize(text: str | None) -> list[str]:
    """Tokenize normalized text into word-like tokens."""
    return _TOKEN_RE.findall(normalize_text(text))


def html_to_text(html_text: str | None) -> str:
    """Strip HTML into visible text for compression-ratio calculations."""
    if not html_text:
        return ""
    soup = BeautifulSoup(str(html_text), "lxml")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)

