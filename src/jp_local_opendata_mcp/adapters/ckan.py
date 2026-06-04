"""CKAN and CKAN-compatible portal adapter."""

from __future__ import annotations

import asyncio
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from ..attribution import make_attribution, parse_datetime
from ..cache import TtlCache
from ..errors import AdapterError, SafetyError, UnsupportedResourceError
from ..models import (
    Dataset,
    DatasetSearchQuery,
    DatasetSearchResult,
    LicenseInfo,
    Resource,
    ResourcePreview,
    SampleData,
    SchemaColumn,
    SchemaSummary,
)
from ..normalize.format import normalize_format
from ..normalize.license import normalize_license
from ..normalize.text import normalize_text, unique_preserve_order
from ..parsers.csv_parser import parse_csv_preview
from ..parsers.geojson_parser import parse_geojson_preview
from ..parsers.json_parser import parse_json_preview
from ..rate_limit import AsyncMinIntervalLimiter
from ..safety import assert_url_allowed, is_supported_preview_format, safety_warnings_for_dataset
from .resource_fetcher import USER_AGENT, ResourceFetcher

_JSON_CACHE: TtlCache[dict[str, Any]] = TtlCache()
_LIMITER = AsyncMinIntervalLimiter()


class CkanAdapter:
    def __init__(self, portal) -> None:
        self.portal = portal
        self.fetcher = ResourceFetcher(portal)

    async def search_datasets(
        self,
        query: DatasetSearchQuery,
        *,
        query_terms: list[str],
    ) -> DatasetSearchResult:
        self._require_api("package_search")
        params: dict[str, Any] = {
            "rows": query.limit,
            "start": query.offset,
        }
        if query_terms:
            params["q"] = " ".join(query_terms)
        raw = await self._get_action_json(
            "package_search",
            params,
            ttl_seconds=self.portal.rate_limit.cache_ttl_seconds.search,
        )
        result = raw.get("result", raw)
        raw_datasets = result.get("results", result if isinstance(result, list) else [])
        datasets = [
            self._normalize_dataset(item, include_resources=query.include_resources)
            for item in raw_datasets
            if isinstance(item, dict)
        ]
        if query.formats:
            requested = {normalize_format(item) or item.upper() for item in query.formats}
            datasets = [
                dataset
                for dataset in datasets
                if any((resource.format or "").upper() in {item.upper() for item in requested} for resource in dataset.resources)
            ]
        warnings: list[str] = []
        for dataset in datasets:
            warnings.extend(safety_warnings_for_dataset(dataset.categories, dataset.title))
        return DatasetSearchResult(
            datasets=datasets,
            count=int(result.get("count", len(datasets))) if isinstance(result, dict) else len(datasets),
            query_expansion=query_terms,
            warnings=unique_preserve_order(warnings),
            attribution=make_attribution(self.portal),
        )

    async def get_dataset_metadata(self, dataset_id: str) -> Dataset:
        self._require_api("package_show")
        raw = await self._get_action_json(
            "package_show",
            {"id": dataset_id},
            ttl_seconds=self.portal.rate_limit.cache_ttl_seconds.metadata,
        )
        result = raw.get("result", raw)
        if not isinstance(result, dict):
            raise AdapterError(f"package_show returned invalid result for {dataset_id}")
        return self._normalize_dataset(result, include_resources=True)

    async def get_resource_metadata(self, resource_id: str) -> Resource:
        self._require_api("resource_show")
        raw = await self._get_action_json(
            "resource_show",
            {"id": resource_id},
            ttl_seconds=self.portal.rate_limit.cache_ttl_seconds.metadata,
        )
        result = raw.get("result", raw)
        if not isinstance(result, dict):
            raise AdapterError(f"resource_show returned invalid result for {resource_id}")
        return self._normalize_resource(result, dataset_id=result.get("package_id"))

    async def preview_resource(
        self,
        resource_id: str,
        *,
        max_rows: int,
        max_bytes: int,
        infer_schema: bool,
    ) -> ResourcePreview:
        resource = await self.get_resource_metadata(resource_id)
        warnings: list[str] = []
        if resource.datastore_active and self.portal.features.get("datastore_search"):
            try:
                return await self._preview_datastore(resource, max_rows=max_rows)
            except (AdapterError, SafetyError) as exc:
                warnings.append(f"CKAN DataStore preview failed; direct sample fallback used: {exc}")
        if not resource.url:
            raise UnsupportedResourceError(f"Resource {resource_id} does not include a download URL")
        if not is_supported_preview_format(resource.format):
            raise UnsupportedResourceError(
                f"Resource format {resource.format or 'unknown'} is not supported for preview"
            )
        assert_url_allowed(resource.url, self.portal)
        fetched = await self.fetcher.fetch_bytes(resource.url, max_bytes=max_bytes)
        parsed = _parse_resource_bytes(
            resource,
            fetched.data,
            max_rows=max_rows,
            encoding=resource.encoding or fetched.encoding,
        )
        if fetched.truncated:
            warnings.append("Resource sample was truncated at max_bytes.")
        resource = resource.model_copy(update={"media_type": resource.media_type or fetched.media_type})
        return _preview_from_parsed(
            resource,
            parsed,
            attribution=make_attribution(self.portal, source_url=resource.url),
            warnings=warnings,
            infer_schema=infer_schema,
        )

    async def _preview_datastore(self, resource: Resource, *, max_rows: int) -> ResourcePreview:
        raw = await self._get_action_json(
            "datastore_search",
            {"resource_id": resource.id, "limit": max_rows},
            ttl_seconds=self.portal.rate_limit.cache_ttl_seconds.resource_preview,
        )
        result = raw.get("result", raw)
        records = result.get("records") if isinstance(result, dict) else None
        if not isinstance(records, list):
            raise AdapterError("datastore_search result did not include records")
        fields = result.get("fields", []) if isinstance(result, dict) else []
        columns = []
        for field in fields:
            if not isinstance(field, dict):
                continue
            name = field.get("id") or field.get("name")
            if name and name != "_id":
                columns.append(SchemaColumn(name=name, type_guess=_ckan_type(field.get("type"))))
        if not columns:
            from ..parsers.sniff import schema_from_rows

            columns = [SchemaColumn.model_validate(item) for item in schema_from_rows(records)]
        return ResourcePreview(
            resource=resource.model_copy(update={"preview_capability": "datastore"}),
            schema=SchemaSummary(columns=columns),
            sample=SampleData(
                rows=[row for row in records if isinstance(row, dict)],
                row_count_sampled=len(records),
                total_count_estimate=result.get("total") if isinstance(result, dict) else None,
            ),
            warnings=[],
            attribution=make_attribution(self.portal, source_url=resource.url or self.portal.base_url),
        )

    async def _get_action_json(
        self,
        action: str,
        params: dict[str, Any],
        *,
        ttl_seconds: int,
    ) -> dict[str, Any]:
        if not self.portal.api_base_url:
            raise AdapterError(f"Portal {self.portal.id} does not define api_base_url")
        url = _action_url(self.portal.api_base_url, action, params)
        assert_url_allowed(url, self.portal)
        cache_key = (self.portal.id, action, tuple(sorted((key, str(value)) for key, value in params.items())))
        cached = _JSON_CACHE.get(cache_key)
        if cached is not None:
            return cached
        await _LIMITER.wait(self.portal.id, self.portal.rate_limit.min_interval_seconds)
        data = await asyncio.to_thread(_fetch_json_sync, url)
        if data.get("success") is False:
            raise AdapterError(f"{action} failed for {self.portal.id}: {data.get('error')}")
        _JSON_CACHE.set(cache_key, data, ttl_seconds)
        return data

    def _require_api(self, feature: str) -> None:
        if not self.portal.api_base_url:
            raise AdapterError(f"Portal {self.portal.id} does not define api_base_url")
        if self.portal.features.get(feature) is False:
            raise AdapterError(f"Portal {self.portal.id} does not support {feature}")

    def _normalize_dataset(self, raw: dict[str, Any], *, include_resources: bool) -> Dataset:
        dataset_id = str(raw.get("id") or raw.get("name") or "")
        title = normalize_text(raw.get("title") or raw.get("name") or dataset_id)
        license_info = normalize_license(
            raw.get("license_id"),
            raw.get("license_title"),
            raw.get("license_url"),
        )
        modified, modified_raw = parse_datetime(
            raw.get("metadata_modified") or raw.get("modified") or raw.get("update_date")
        )
        issued, _ = parse_datetime(raw.get("metadata_created") or raw.get("issued"))
        landing_page = _landing_page(self.portal.base_url, raw)
        organization = _organization_name(raw.get("organization"))
        resources = []
        if include_resources:
            resources = [
                self._normalize_resource(resource, dataset_id=dataset_id)
                for resource in raw.get("resources", [])
                if isinstance(resource, dict)
            ]
        categories = _category_names(raw)
        tags = _tag_names(raw.get("tags"))
        attribution = make_attribution(self.portal, source_url=landing_page, license_info=license_info)
        return Dataset(
            id=dataset_id,
            portal_id=self.portal.id,
            title=title,
            description=normalize_text(raw.get("notes") or raw.get("description")) or None,
            publisher=raw.get("author") or raw.get("maintainer") or organization or self.portal.name,
            organization=organization,
            categories=categories,
            tags=tags,
            license=license_info,
            issued=issued,
            modified=modified,
            modified_raw=modified_raw,
            landing_page=landing_page,
            resources=resources,
            attribution=attribution,
            raw=raw,
        )

    def _normalize_resource(self, raw: dict[str, Any], *, dataset_id: str | None = None) -> Resource:
        resource_id = str(raw.get("id") or "")
        url = raw.get("url")
        media_type = raw.get("mimetype") or raw.get("mimetype_inner") or raw.get("media_type")
        resource_format = normalize_format(raw.get("format"), url=url, media_type=media_type)
        datastore_active = bool(raw.get("datastore_active")) if raw.get("datastore_active") is not None else None
        preview_capability = "metadata_only"
        if datastore_active:
            preview_capability = "datastore"
        elif url and is_supported_preview_format(resource_format):
            preview_capability = "direct_sample"
        elif resource_format in {"PDF", "HTML", "ZIP", "XLSX"}:
            preview_capability = "metadata_only"
        elif resource_format:
            preview_capability = "unsupported"
        return Resource(
            id=resource_id,
            portal_id=self.portal.id,
            dataset_id=dataset_id or raw.get("package_id"),
            title=normalize_text(raw.get("name") or raw.get("title") or resource_id),
            format=resource_format,
            media_type=media_type,
            url=url,
            api_url=raw.get("api_url"),
            size=_safe_int(raw.get("size") or raw.get("bytes")),
            encoding=raw.get("encoding"),
            datastore_active=datastore_active,
            preview_capability=preview_capability,
        )


def _fetch_json_sync(url: str) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = response.read(10 * 1024 * 1024)
    except urllib.error.URLError as exc:
        raise AdapterError(f"Failed to call portal API: {exc}") from exc
    try:
        parsed = json.loads(payload.decode("utf-8"))
    except json.JSONDecodeError:
        parsed = json.loads(payload.decode("utf-8-sig"))
    if not isinstance(parsed, dict):
        raise AdapterError("Portal API response was not a JSON object")
    return parsed


def _action_url(api_base_url: str, action: str, params: dict[str, Any]) -> str:
    query = urllib.parse.urlencode(params, doseq=True)
    return f"{api_base_url.rstrip('/')}/{action}?{query}"


def _parse_resource_bytes(
    resource: Resource,
    data: bytes,
    *,
    max_rows: int,
    encoding: str | None,
) -> dict[str, Any]:
    resource_format = (resource.format or "").upper()
    if resource_format == "CSV":
        return parse_csv_preview(data, max_rows=max_rows, encoding=encoding)
    if resource_format == "JSON":
        return parse_json_preview(data, max_rows=max_rows, encoding=encoding)
    if resource_format == "GEOJSON":
        return parse_geojson_preview(data, max_rows=max_rows, encoding=encoding)
    raise UnsupportedResourceError(f"Unsupported preview format: {resource.format}")


def _preview_from_parsed(
    resource: Resource,
    parsed: dict[str, Any],
    *,
    attribution,
    warnings: list[str],
    infer_schema: bool,
) -> ResourcePreview:
    columns = []
    if infer_schema:
        columns = [SchemaColumn.model_validate(column) for column in parsed.get("schema", [])]
    return ResourcePreview(
        resource=resource.model_copy(
            update={
                "encoding": parsed.get("encoding") or resource.encoding,
                "preview_capability": "direct_sample",
            }
        ),
        schema=SchemaSummary(columns=columns),
        sample=SampleData(
            rows=parsed.get("rows", []),
            row_count_sampled=parsed.get("row_count_sampled", 0),
            total_count_estimate=parsed.get("total_count_estimate"),
        ),
        warnings=warnings,
        attribution=attribution,
    )


def _landing_page(base_url: str, raw: dict[str, Any]) -> str:
    if raw.get("url") and str(raw["url"]).startswith(("http://", "https://")):
        return raw["url"]
    name = raw.get("name") or raw.get("id")
    return f"{base_url.rstrip('/')}/dataset/{name}" if name else base_url


def _organization_name(value: Any) -> str | None:
    if isinstance(value, dict):
        return value.get("title") or value.get("name")
    if isinstance(value, str):
        return value
    return None


def _category_names(raw: dict[str, Any]) -> list[str]:
    values: list[str] = []
    for group in raw.get("groups", []) or []:
        if isinstance(group, dict):
            values.append(group.get("display_name") or group.get("title") or group.get("name") or "")
        elif isinstance(group, str):
            values.append(group)
    return unique_preserve_order(values)


def _tag_names(value: Any) -> list[str]:
    tags: list[str] = []
    for item in value or []:
        if isinstance(item, dict):
            tags.append(item.get("display_name") or item.get("name") or "")
        elif isinstance(item, str):
            tags.append(item)
    return unique_preserve_order(tags)


def _ckan_type(value: Any) -> str:
    text = str(value or "").lower()
    if any(token in text for token in ["int", "numeric", "float", "double"]):
        return "number"
    if "bool" in text:
        return "boolean"
    if any(token in text for token in ["date", "time", "timestamp"]):
        return "datetime"
    return "string"


def _safe_int(value: Any) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
