"""GeoJSON preview parsing."""

from __future__ import annotations

import json
from typing import Any

from .sniff import schema_from_rows, sniff_encoding


def parse_geojson_preview(
    data: bytes,
    *,
    max_rows: int,
    encoding: str | None = None,
) -> dict[str, Any]:
    detected = sniff_encoding(data, encoding)
    parsed = json.loads(data.decode(detected, errors="replace"))
    features = parsed.get("features", []) if isinstance(parsed, dict) else []
    rows: list[dict[str, Any]] = []
    for feature in features[:max_rows]:
        if not isinstance(feature, dict):
            continue
        properties = feature.get("properties") or {}
        geometry = feature.get("geometry") or {}
        row = dict(properties) if isinstance(properties, dict) else {"properties": properties}
        row["_geometry_type"] = geometry.get("type") if isinstance(geometry, dict) else None
        rows.append(row)
    return {
        "encoding": detected,
        "schema": schema_from_rows(rows),
        "rows": rows,
        "row_count_sampled": len(rows),
        "total_count_estimate": len(features) if isinstance(features, list) else None,
        "geometry_types": sorted(
            {
                row["_geometry_type"]
                for row in rows
                if row.get("_geometry_type")
            }
        ),
    }
