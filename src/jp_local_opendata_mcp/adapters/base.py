"""Adapter protocol."""

from __future__ import annotations

from typing import Protocol

from ..models import Dataset, DatasetSearchQuery, DatasetSearchResult, Resource, ResourcePreview


class PortalAdapter(Protocol):
    async def search_datasets(
        self,
        query: DatasetSearchQuery,
        *,
        query_terms: list[str],
    ) -> DatasetSearchResult:
        ...

    async def get_dataset_metadata(self, dataset_id: str) -> Dataset:
        ...

    async def get_resource_metadata(self, resource_id: str) -> Resource:
        ...

    async def preview_resource(
        self,
        resource_id: str,
        *,
        max_rows: int,
        max_bytes: int,
        infer_schema: bool,
    ) -> ResourcePreview:
        ...
