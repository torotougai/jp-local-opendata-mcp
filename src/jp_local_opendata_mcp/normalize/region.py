"""Region matching helpers."""

from __future__ import annotations

from ..models import PortalConfig
from .text import normalize_text


def portal_matches_regions(portal: PortalConfig, regions: list[str]) -> bool:
    if not regions:
        return True
    targets = {
        normalize_text(portal.name),
        normalize_text(portal.jurisdiction.prefecture),
        normalize_text(portal.jurisdiction.municipality),
        normalize_text(portal.jurisdiction.municipality_code),
    }
    targets.discard("")
    for region in regions:
        normalized_region = normalize_text(region)
        if normalized_region in targets:
            return True
        if any(normalized_region and normalized_region in target for target in targets):
            return True
    return False
