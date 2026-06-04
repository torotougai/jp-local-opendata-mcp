"""Resource format normalization."""

from __future__ import annotations

from pathlib import PurePosixPath
from urllib.parse import urlparse

FORMAT_ALIASES = {
    "CSV": "CSV",
    "TEXT/CSV": "CSV",
    "TSV": "CSV",
    "JSON": "JSON",
    "APPLICATION/JSON": "JSON",
    "GEOJSON": "GeoJSON",
    "GEO JSON": "GeoJSON",
    "APPLICATION/GEO+JSON": "GeoJSON",
    "XLS": "XLSX",
    "XLSX": "XLSX",
    "EXCEL": "XLSX",
    "PDF": "PDF",
    "HTML": "HTML",
    "ZIP": "ZIP",
}

EXTENSION_FORMATS = {
    ".csv": "CSV",
    ".tsv": "CSV",
    ".json": "JSON",
    ".geojson": "GeoJSON",
    ".xlsx": "XLSX",
    ".xls": "XLSX",
    ".pdf": "PDF",
    ".html": "HTML",
    ".htm": "HTML",
    ".zip": "ZIP",
}


def normalize_format(value: str | None, url: str | None = None, media_type: str | None = None) -> str | None:
    for candidate in [value, media_type]:
        if candidate:
            normalized = FORMAT_ALIASES.get(str(candidate).strip().upper())
            if normalized:
                return normalized
    if url:
        suffix = PurePosixPath(urlparse(url).path).suffix.lower()
        return EXTENSION_FORMATS.get(suffix)
    return None
