"""preview_resource tool."""

from __future__ import annotations

from typing import Any

from ..adapters import adapter_for_portal
from ..safety import clamp_bytes, clamp_rows
from ..settings import get_portal


async def preview_resource(
    *,
    resource_id: str,
    portal_id: str,
    max_rows: int = 20,
    max_bytes: int = 1_048_576,
    infer_schema: bool = True,
) -> dict[str, Any]:
    portal = get_portal(portal_id)
    preview = await adapter_for_portal(portal).preview_resource(
        resource_id,
        max_rows=clamp_rows(max_rows, default=20),
        max_bytes=clamp_bytes(max_bytes, default=1_048_576),
        infer_schema=infer_schema,
    )
    return preview.to_public_dict()
