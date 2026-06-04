"""CSV preview parsing."""

from __future__ import annotations

import csv
from io import StringIO
from typing import Any

from .sniff import schema_from_rows, sniff_encoding


def parse_csv_preview(
    data: bytes,
    *,
    max_rows: int,
    encoding: str | None = None,
) -> dict[str, Any]:
    detected = sniff_encoding(data, encoding)
    text = data.decode(detected, errors="replace")
    sample_text = text[:8192]
    try:
        dialect = csv.Sniffer().sniff(sample_text)
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(StringIO(text), dialect=dialect)
    rows: list[dict[str, Any]] = []
    for index, row in enumerate(reader):
        if index >= max_rows:
            break
        rows.append(dict(row))
    total_estimate = max(0, text.count("\n") - 1)
    return {
        "encoding": detected,
        "schema": schema_from_rows(rows),
        "rows": rows,
        "row_count_sampled": len(rows),
        "total_count_estimate": total_estimate if total_estimate else None,
    }
