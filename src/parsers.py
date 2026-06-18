"""Parser wrappers used by the real routed confirmation benchmark."""

from __future__ import annotations

from src.normalize import html_to_text


def extract_with_parser(parser_name: str, html: str, url: str | None = None) -> str:
    parser = parser_name.lower()
    if parser == "trafilatura":
        return _extract_trafilatura(html, url)
    if parser == "trafilatura_fast":
        return _extract_trafilatura_fast(html, url)
    if parser == "readability":
        return _extract_readability(html)
    if parser == "justext":
        return _extract_justext(html)
    raise ValueError(f"Unknown parser: {parser_name}")


def _extract_trafilatura(html: str, url: str | None = None) -> str:
    import trafilatura

    result = trafilatura.extract(html, url=url)
    return result or ""


def _extract_trafilatura_fast(html: str, url: str | None = None) -> str:
    import trafilatura

    try:
        result = trafilatura.extract(html, url=url, fast=True)
    except TypeError:
        result = trafilatura.extract(html, url=url)
    return result or ""


def _extract_readability(html: str) -> str:
    from readability import Document

    summary_html = Document(html).summary()
    return html_to_text(summary_html)


def _extract_justext(html: str) -> str:
    import justext

    paragraphs = justext.justext(html, justext.get_stoplist("English"))
    kept = [p.text for p in paragraphs if not p.is_boilerplate]
    return "\n".join(text for text in kept if text.strip())
