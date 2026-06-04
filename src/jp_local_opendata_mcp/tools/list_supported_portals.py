"""list_supported_portals tool."""

from __future__ import annotations

from typing import Any

from ..models import PortalConfig
from ..normalize.region import portal_matches_regions
from ..settings import load_portal_configs

FEATURE_ALIASES = {
    "datastore": "datastore_search",
    "resource_preview": "resource_show",
}


def list_supported_portals(
    *,
    region: str | None = None,
    status: str = "all",
    features: list[str] | None = None,
) -> dict[str, Any]:
    portals = load_portal_configs()
    filtered = [
        portal
        for portal in portals
        if _matches_status(portal, status)
        and portal_matches_regions(portal, [region] if region else [])
        and _matches_features(portal, features or [])
    ]
    return {"portals": [_portal_summary(portal) for portal in filtered]}


def _matches_status(portal: PortalConfig, status: str) -> bool:
    return status in {"", "all", None} or portal.status == status


def _matches_features(portal: PortalConfig, features: list[str]) -> bool:
    for feature in features:
        key = FEATURE_ALIASES.get(feature, feature)
        if not portal.features.get(key):
            return False
    return True


def _portal_summary(portal: PortalConfig) -> dict[str, Any]:
    return {
        "id": portal.id,
        "name": portal.name,
        "type": portal.type,
        "jurisdiction": portal.jurisdiction.to_public_dict(),
        "features": portal.features,
        "status": portal.status,
        "source": portal.source.to_public_dict() if portal.source else {"url": portal.base_url},
    }
