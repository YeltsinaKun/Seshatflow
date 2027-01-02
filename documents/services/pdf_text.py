"""Shared cached PDF text extraction."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from django.utils.translation import gettext as _
from pypdf import PdfReader

# In-memory cache keyed by (resolved_path, mtime_ns)
_PDF_TEXT_CACHE: dict[tuple[str, int], tuple[str, list[int]]] = {}
_PDF_PAGE_TEXTS_CACHE: dict[tuple[str, int], tuple[list[str], list[int]]] = {}

# Sentinel in error_pages meaning the whole file could not be opened.
_FILE_OPEN_ERROR = -1

SO_GIAO_NHAN_RE = re.compile(r"giao\s*nhan\s*:\s*(\d{10})", re.IGNORECASE)


def _normalize_text(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    plain = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return plain.replace("Đ", "D").replace("đ", "d").lower()


def _build_file_error(file_name: str, error_pages: list[int]) -> str:
    """Build a user-facing warning string for a file's read errors."""
    pages = sorted(p for p in error_pages if p > 0)
    if _FILE_OPEN_ERROR in error_pages:
        return _("Không đọc được file: %(name)s") % {"name": file_name}
    if pages:
        pages_str = ", ".join(str(p) for p in pages)
        return _("Lỗi đọc trang %(pages)s trong file: %(name)s") % {
            "pages": pages_str,
            "name": file_name,
        }
    return ""


def pdf_error_messages(file_name: str, error_pages: list[int]) -> list[str]:
    """Return user-facing warning strings for a file's read errors."""
    if not error_pages:
        return []
    msg = _build_file_error(file_name, error_pages)
    return [msg] if msg else []


def read_pdf_text(pdf_path: Path) -> tuple[str, list[int]]:
    """Return (full_text, error_pages).

    error_pages lists 1-based page numbers that failed extract_text (kept in order,
    error pages count as empty text). -1 means the whole file could not be opened.
    Cached by (path, mtime_ns).
    """
    resolved = str(pdf_path.resolve())
    mtime_ns = pdf_path.stat().st_mtime_ns
    cache_key = (resolved, mtime_ns)
    cached = _PDF_TEXT_CACHE.get(cache_key)
    if cached is not None:
        return cached

    try:
        reader = PdfReader(resolved)
    except Exception:
        result = ("", [_FILE_OPEN_ERROR])
        _PDF_TEXT_CACHE[cache_key] = result
        return result

    parts: list[str] = []
    error_pages: list[int] = []
    for idx, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
            error_pages.append(idx)
        if text:
            parts.append(text)

    text = "\n".join(parts)
    result = (text, error_pages)
    _PDF_TEXT_CACHE[cache_key] = result
    return result


def read_pdf_page_texts(pdf_path: Path) -> tuple[list[str], list[int]]:
    """Return (page_texts, error_pages).

    page_texts is 0-based per page; error pages are "". error_pages lists 1-based
    page numbers that failed extract_text. -1 means the whole file could not be opened.
    Cached by (path, mtime_ns).
    """
    resolved = str(pdf_path.resolve())
    mtime_ns = pdf_path.stat().st_mtime_ns
    cache_key = (resolved, mtime_ns)
    cached = _PDF_PAGE_TEXTS_CACHE.get(cache_key)
    if cached is not None:
        return cached

    try:
        reader = PdfReader(resolved)
    except Exception:
        result = ([], [_FILE_OPEN_ERROR])
        _PDF_PAGE_TEXTS_CACHE[cache_key] = result
        return result

    parts: list[str] = []
    error_pages: list[int] = []
    for idx, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
            error_pages.append(idx)
        parts.append(text)

    result = (parts, error_pages)
    _PDF_PAGE_TEXTS_CACHE[cache_key] = result
    return result


def delivery_from_bb_text(text: str) -> str | None:
    match = SO_GIAO_NHAN_RE.search(_normalize_text(text))
    if not match:
        return None
    return match.group(1)


def clear_pdf_text_cache() -> None:
    """Clear in-memory PDF text cache (useful for tests)."""
    _PDF_TEXT_CACHE.clear()
    _PDF_PAGE_TEXTS_CACHE.clear()
