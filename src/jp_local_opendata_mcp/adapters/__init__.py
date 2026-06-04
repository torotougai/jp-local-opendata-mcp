"""Portal adapter factory."""

from __future__ import annotations

from .base import PortalAdapter
from .ckan import CkanAdapter
from .dataeye import DataEyeAdapter
from .static_catalog import StaticCatalogAdapter
from .tokyo_api import TokyoOpenDataApiAdapter
from ..models import PortalConfig


def adapter_for_portal(portal: PortalConfig) -> PortalAdapter:
    if portal.type == "dataeye":
        return DataEyeAdapter(portal)
    if portal.type == "tokyo_api":
        return TokyoOpenDataApiAdapter(portal)
    if portal.type == "static_catalog":
        return StaticCatalogAdapter(portal)
    return CkanAdapter(portal)
