"""download_resource_sample tool."""

from __future__ import annotations

import csv
from io import StringIO
from typing import Any

from ..models import OutputFormat
from ..safety import clamp_bytes, clamp_rows
from .preview_resource import preview_resource


async def download_resource_sample(
    *,
    resource_id: str,
    portal_id: str,
    max_rows: int = 1000,
    max_bytes: int = 5_242_880,
    output_format: OutputFormat = "records",
) -> dict[str, Any]:
    preview = await preview_resource(
        resource_id=resource_id,
        portal_id=portal_id,
        max_rows=clamp_rows(max_rows),
        max_bytes=clamp_bytes(max_bytes),
        infer_schema=True,
    )
    rows = preview.get("sample", {}).get("rows", [])
    base = {
        "resource": preview.get("resource"),
        "row_count_sampled": len(rows),
        "schema": preview.get("schema"),
        "warnings": preview.get("warnings", []),
        "attribution": preview.get("attribution"),
    }
    if output_format == "markdown_table":
        base["markdown_table"] = _markdown_table(rows)
    elif output_format == "csv":
        base["csv"] = _csv_text(rows)
    else:
        base["records"] = rows
    return base


def _markdown_table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return ""
    columns = _columns(rows)
    header = "| " + " | ".join(_escape_md(column) for column in columns) + " |"
    divider = "| " + " | ".join("---" for _ in columns) + " |"
    body = [
        "| " + " | ".join(_escape_md(row.get(column, "")) for column in columns) + " |"
        for row in rows
    ]
    return "\n".join([header, divider, *body])


def _csv_text(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return ""
    output = StringIO()
    columns = _columns(rows)
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def _columns(rows: list[dict[str, Any]]) -> list[str]:
    columns: list[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    return columns


def _escape_md(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")
