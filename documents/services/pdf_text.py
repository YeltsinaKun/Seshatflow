"""Shared cached PDF text extraction."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader

# In-memory cache keyed by (resolved_path, mtime_ns)
_PDF_TEXT_CACHE: dict[tuple[str, int], str] = {}
_PDF_PAGE_TEXTS_CACHE: dict[tuple[str, int], list[str]] = {}

SO_GIAO_NHAN_RE = re.compile(r"giao\s*nhan\s*:\s*(\d{10})", re.IGNORECASE)


def _normalize_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    plain = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return plain.replace("Đ", "D").replace("đ", "d").lower()


def read_pdf_text(pdf_path: Path) -> str:
    """Return full text of a PDF, cached by (path, mtime_ns)."""
    resolved = str(pdf_path.resolve())
    mtime_ns = pdf_path.stat().st_mtime_ns
    cache_key = (resolved, mtime_ns)
    cached = _PDF_TEXT_CACHE.get(cache_key)
    if cached is not None:
        return cached

    parts: list[str] = []
    try:
        reader = PdfReader(resolved)
    except Exception:
        _PDF_TEXT_CACHE[cache_key] = ""
        return ""

    for page in reader.pages:
        text = page.extract_text() or ""
        if text:
            parts.append(text)

    text = "\n".join(parts)
    _PDF_TEXT_CACHE[cache_key] = text
    return text


def read_pdf_page_texts(pdf_path: Path) -> list[str]:
    """Return list of page text (0-based index), cached by (path, mtime_ns)."""
    resolved = str(pdf_path.resolve())
    mtime_ns = pdf_path.stat().st_mtime_ns
    cache_key = (resolved, mtime_ns)
    cached = _PDF_PAGE_TEXTS_CACHE.get(cache_key)
    if cached is not None:
        return cached

    parts: list[str] = []
    try:
        reader = PdfReader(resolved)
    except Exception:
        _PDF_PAGE_TEXTS_CACHE[cache_key] = []
        return []

    for page in reader.pages:
        parts.append(page.extract_text() or "")

    _PDF_PAGE_TEXTS_CACHE[cache_key] = parts
    return parts


def delivery_from_bb_text(text: str) -> str | None:
    match = SO_GIAO_NHAN_RE.search(_normalize_text(text))
    if not match:
        return None
    return match.group(1)


def clear_pdf_text_cache() -> None:
    """Clear in-memory PDF text cache (useful for tests)."""
    _PDF_TEXT_CACHE.clear()
