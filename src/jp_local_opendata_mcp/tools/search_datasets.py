"""search_datasets tool."""

from __future__ import annotations

import asyncio
from typing import Any

from ..adapters import adapter_for_portal
from ..attribution import make_attribution
from ..errors import OpendataMcpError
from ..models import DatasetSearchQuery
from ..normalize.category import expand_terms
from ..normalize.region import portal_matches_regions
from ..settings import load_categories, load_portal_configs


async def search_datasets(
    *,
    query: str | None = None,
    regions: list[str] | None = None,
    portal_ids: list[str] | None = None,
    categories: list[str] | None = None,
    formats: list[str] | None = None,
    limit: int = 10,
    offset: int = 0,
    include_resources: bool = True,
) -> dict[str, Any]:
    request = DatasetSearchQuery(
        query=query,
        regions=regions or [],
        portal_ids=portal_ids or [],
        categories=categories or [],
        formats=formats or [],
        limit=max(1, min(limit, 50)),
        offset=max(0, offset),
        include_resources=include_resources,
    )
    taxonomy = load_categories()
    query_terms = expand_terms(query, request.categories, taxonomy)
    portals = _select_portals(request)
    if not portals:
        return {
            "datasets": [],
            "count": 0,
            "query_expansion": query_terms,
            "warnings": ["No configured portals matched the requested filters."],
        }

    results = await asyncio.gather(
        *[
            _search_one(portal, request, query_terms=query_terms)
            for portal in portals
        ]
    )
    datasets: list[dict[str, Any]] = []
    warnings: list[str] = []
    count = 0
    for result in results:
        datasets.extend(result["datasets"])
        warnings.extend(result["warnings"])
        count += result["count"]
    return {
        "datasets": datasets[: request.limit],
        "count": count,
        "query_expansion": query_terms,
        "warnings": _unique(warnings),
        "attribution": make_attribution(portals[0]).to_public_dict() if portals else None,
    }


async def _search_one(portal, request: DatasetSearchQuery, *, query_terms: list[str]) -> dict[str, Any]:
    try:
        result = await adapter_for_portal(portal).search_datasets(request, query_terms=query_terms)
        return {
            "datasets": [dataset.to_public_dict() for dataset in result.datasets],
            "count": result.count,
            "warnings": result.warnings,
        }
    except OpendataMcpError as exc:
        return {
            "datasets": [],
            "count": 0,
            "warnings": [f"{portal.id}: {exc}"],
        }


def _select_portals(request: DatasetSearchQuery):
    portals = load_portal_configs()
    if request.portal_ids:
        requested = set(request.portal_ids)
        return [
            portal
            for portal in portals
            if portal.id in requested and portal_matches_regions(portal, request.regions)
        ]
    return [
        portal
        for portal in portals
        if portal.status == "core" and portal_matches_regions(portal, request.regions)
    ]


def _unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        if value and value not in seen:
            seen.add(value)
            result.append(value)
    return result
