"""get_dataset_metadata tool."""

from __future__ import annotations

from typing import Any

from ..adapters import adapter_for_portal
from ..settings import get_portal


async def get_dataset_metadata(*, dataset_id: str, portal_id: str) -> dict[str, Any]:
    portal = get_portal(portal_id)
    dataset = await adapter_for_portal(portal).get_dataset_metadata(dataset_id)
    warnings: list[str] = []
    if not dataset.attribution.source_url:
        warnings.append("Dataset attribution did not include a source URL.")
    if not dataset.license or dataset.license.id == "unknown":
        warnings.append("Dataset license is unknown; verify the license on the source portal.")
    return {
        "dataset": dataset.to_public_dict(),
        "attribution": dataset.attribution.to_public_dict(),
        "warnings": warnings,
    }
