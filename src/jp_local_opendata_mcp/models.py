"""Shared data contracts returned by tools and adapters."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

PortalStatus = Literal["core", "community", "experimental"]
PortalType = Literal["ckan", "dataeye", "tokyo_api", "static_catalog"]
PreviewCapability = Literal["datastore", "direct_sample", "metadata_only", "unsupported"]
OutputFormat = Literal["records", "markdown_table", "csv"]


class WireModel(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)

    def to_public_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=True, by_alias=True)


class LicenseInfo(WireModel):
    id: str = "unknown"
    label: str = "unknown"
    url: str | None = None


class Attribution(WireModel):
    required: bool = True
    source_name: str
    source_url: str
    retrieved_at: datetime
    license_label: str | None = None
    license_url: str | None = None
    license_note: str | None = None
    rights_note: str | None = None


class Resource(WireModel):
    id: str
    portal_id: str
    dataset_id: str | None = None
    title: str
    format: str | None = None
    media_type: str | None = None
    url: str | None = None
    api_url: str | None = None
    size: int | None = None
    encoding: str | None = None
    datastore_active: bool | None = None
    preview_capability: PreviewCapability = "metadata_only"


class Dataset(WireModel):
    id: str
    portal_id: str
    title: str
    description: str | None = None
    publisher: str | None = None
    organization: str | None = None
    categories: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    license: LicenseInfo | None = None
    issued: datetime | None = None
    modified: datetime | None = None
    modified_raw: str | None = None
    landing_page: str | None = None
    resources: list[Resource] = Field(default_factory=list)
    attribution: Attribution
    raw: dict[str, Any] | None = None


class Jurisdiction(WireModel):
    country: str = "JP"
    level: Literal["country", "prefecture", "city", "ward", "platform", "other"]
    prefecture: str | None = None
    municipality: str | None = None
    municipality_code: str | None = None


class ResourceHosts(WireModel):
    allow: list[str] = Field(default_factory=list)


class CacheTtl(WireModel):
    search: int = 3600
    metadata: int = 21600
    resource_preview: int = 86400


class RateLimitConfig(WireModel):
    min_interval_seconds: float = 1.0
    burst: int = 2
    cache_ttl_seconds: CacheTtl = Field(default_factory=CacheTtl)


class PortalSource(WireModel):
    url: str
    retrieved_at: datetime | None = None


class PortalConfig(WireModel):
    id: str
    name: str
    type: PortalType
    status: PortalStatus
    jurisdiction: Jurisdiction
    base_url: str
    api_base_url: str | None = None
    features: dict[str, bool | str] = Field(default_factory=dict)
    resource_hosts: ResourceHosts = Field(default_factory=ResourceHosts)
    default_license_note: str = "各データセットのライセンスを確認してください。"
    default_rights_note: str | None = None
    rate_limit: RateLimitConfig = Field(default_factory=RateLimitConfig)
    category_hints: dict[str, list[str]] = Field(default_factory=dict)
    source: PortalSource | None = None

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: str) -> str:
        if not value or not all(ch.isalnum() or ch in {"_", "-"} for ch in value):
            raise ValueError("portal id must contain only letters, numbers, '-' and '_'")
        return value

    @property
    def allowed_hosts(self) -> set[str]:
        hosts = set(self.resource_hosts.allow)
        for url in [self.base_url, self.api_base_url]:
            if url:
                from urllib.parse import urlparse

                host = urlparse(url).hostname
                if host:
                    hosts.add(host)
        return hosts


class SchemaColumn(WireModel):
    name: str
    type_guess: Literal["string", "number", "integer", "boolean", "datetime", "object", "array", "null"]
    null_count_in_sample: int = 0


class SchemaSummary(WireModel):
    columns: list[SchemaColumn] = Field(default_factory=list)


class SampleData(WireModel):
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count_sampled: int = 0
    total_count_estimate: int | None = None


class ResourcePreview(WireModel):
    resource: Resource
    schema_: SchemaSummary = Field(default_factory=SchemaSummary, alias="schema")
    sample: SampleData = Field(default_factory=SampleData)
    warnings: list[str] = Field(default_factory=list)
    attribution: Attribution


class DatasetSearchQuery(WireModel):
    query: str | None = None
    regions: list[str] = Field(default_factory=list)
    portal_ids: list[str] = Field(default_factory=list)
    categories: list[str] = Field(default_factory=list)
    formats: list[str] = Field(default_factory=list)
    limit: int = 10
    offset: int = 0
    include_resources: bool = True


class DatasetSearchResult(WireModel):
    datasets: list[Dataset] = Field(default_factory=list)
    count: int = 0
    query_expansion: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    attribution: Attribution | None = None


class PortalListResult(WireModel):
    portals: list[dict[str, Any]] = Field(default_factory=list)
