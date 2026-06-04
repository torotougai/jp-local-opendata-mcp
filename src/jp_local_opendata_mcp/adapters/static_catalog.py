"""Static catalog placeholder for future metadata-only sources."""

from __future__ import annotations

from ..errors import AdapterError
from .ckan import CkanAdapter


class StaticCatalogAdapter(CkanAdapter):
    async def search_datasets(self, *args, **kwargs):
        raise AdapterError("static_catalog adapter is planned for v0.2")
