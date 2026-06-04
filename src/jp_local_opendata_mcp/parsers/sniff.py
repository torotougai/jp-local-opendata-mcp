"""Encoding and schema sniffing helpers."""

from __future__ import annotations

from datetime import datetime
from typing import Any


def sniff_encoding(data: bytes, declared: str | None = None) -> str:
    if declared:
        return declared
    for encoding in ["utf-8-sig", "utf-8", "cp932", "shift_jis"]:
        try:
            data.decode(encoding)
            return encoding
        except UnicodeDecodeError:
            continue
    try:
        from charset_normalizer import from_bytes

        best = from_bytes(data).best()
        if best and best.encoding:
            return best.encoding
    except ModuleNotFoundError:
        pass
    return "utf-8"


def guess_type(value: Any) -> str:
    if value is None or value == "":
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int) and not isinstance(value, bool):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    text = str(value).strip()
    if text == "":
        return "null"
    if text.lower() in {"true", "false"}:
        return "boolean"
    try:
        int(text.replace(",", ""))
        return "integer"
    except ValueError:
        pass
    try:
        float(text.replace(",", ""))
        return "number"
    except ValueError:
        pass
    for suffix in ["Z", "+00:00", "+09:00"]:
        candidate = text.replace("Z", "+00:00") if suffix == "Z" else text
        try:
            datetime.fromisoformat(candidate)
            return "datetime"
        except ValueError:
            continue
    return "string"


def schema_from_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    columns: list[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    schema: list[dict[str, Any]] = []
    for column in columns:
        values = [row.get(column) for row in rows]
        null_count = sum(1 for value in values if _is_nullish(value))
        non_null = [value for value in values if not _is_nullish(value)]
        type_guess = _dominant_type([guess_type(value) for value in non_null] or ["null"])
        schema.append(
            {
                "name": column,
                "type_guess": type_guess,
                "null_count_in_sample": null_count,
            }
        )
    return schema


def _dominant_type(types: list[str]) -> str:
    priority = ["object", "array", "datetime", "number", "integer", "boolean", "string", "null"]
    counts = {kind: types.count(kind) for kind in set(types)}
    return max(counts, key=lambda kind: (counts[kind], -priority.index(kind) if kind in priority else -99))


def _is_nullish(value: Any) -> bool:
    return value is None or value == ""
