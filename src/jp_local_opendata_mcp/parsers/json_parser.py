"""JSON preview parsing."""

from __future__ import annotations

import json
from typing import Any

from .sniff import schema_from_rows, sniff_encoding


def parse_json_preview(
    data: bytes,
    *,
    max_rows: int,
    encoding: str | None = None,
) -> dict[str, Any]:
    detected = sniff_encoding(data, encoding)
    parsed = json.loads(data.decode(detected, errors="replace"))
    rows = _rows_from_json(parsed, max_rows=max_rows)
    return {
        "encoding": detected,
        "schema": schema_from_rows(rows),
        "rows": rows,
        "row_count_sampled": len(rows),
        "total_count_estimate": _count_json_records(parsed),
    }


def _rows_from_json(value: Any, *, max_rows: int) -> list[dict[str, Any]]:
    if isinstance(value, list):
        return [_object_row(item) for item in value[:max_rows]]
    if isinstance(value, dict):
        for key in ["records", "results", "items", "data"]:
            nested = value.get(key)
            if isinstance(nested, list):
                return [_object_row(item) for item in nested[:max_rows]]
        return [_object_row(value)]
    return [{"value": value}]


def _object_row(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {"value": value}


def _count_json_records(value: Any) -> int | None:
    if isinstance(value, list):
        return len(value)
    if isinstance(value, dict):
        for key in ["records", "results", "items", "data"]:
            nested = value.get(key)
            if isinstance(nested, list):
                return len(nested)
    return None
