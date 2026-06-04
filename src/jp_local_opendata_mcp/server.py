"""MCP server entry point."""

from __future__ import annotations

import json
from typing import Any

from .settings import get_portal, load_categories
from .tools.download_resource_sample import download_resource_sample as download_resource_sample_impl
from .tools.get_dataset_metadata import get_dataset_metadata as get_dataset_metadata_impl
from .tools.list_supported_portals import list_supported_portals as list_supported_portals_impl
from .tools.preview_resource import preview_resource as preview_resource_impl
from .tools.search_datasets import search_datasets as search_datasets_impl


def create_server():
    try:
        from mcp.server.fastmcp import FastMCP
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "The 'mcp' package is required to run the MCP server. "
            "Install the project with `pip install -e .`."
        ) from exc

    mcp = FastMCP("jp-local-opendata-mcp")

    @mcp.tool()
    def list_supported_portals(
        region: str | None = None,
        status: str = "all",
        features: list[str] | None = None,
    ) -> dict[str, Any]:
        """Return configured Japanese local open-data portals."""
        return list_supported_portals_impl(region=region, status=status, features=features)

    @mcp.tool()
    async def search_datasets(
        query: str | None = None,
        regions: list[str] | None = None,
        portal_ids: list[str] | None = None,
        categories: list[str] | None = None,
        formats: list[str] | None = None,
        limit: int = 10,
        offset: int = 0,
        include_resources: bool = True,
    ) -> dict[str, Any]:
        """Search datasets by keyword, region, category, portal, and resource format."""
        return await search_datasets_impl(
            query=query,
            regions=regions,
            portal_ids=portal_ids,
            categories=categories,
            formats=formats,
            limit=limit,
            offset=offset,
            include_resources=include_resources,
        )

    @mcp.tool()
    async def get_dataset_metadata(dataset_id: str, portal_id: str) -> dict[str, Any]:
        """Return normalized dataset metadata with attribution and license notes."""
        return await get_dataset_metadata_impl(dataset_id=dataset_id, portal_id=portal_id)

    @mcp.tool()
    async def preview_resource(
        resource_id: str,
        portal_id: str,
        max_rows: int = 20,
        max_bytes: int = 1_048_576,
        infer_schema: bool = True,
    ) -> dict[str, Any]:
        """Preview a CSV, JSON, or GeoJSON resource within max_rows and max_bytes."""
        return await preview_resource_impl(
            resource_id=resource_id,
            portal_id=portal_id,
            max_rows=max_rows,
            max_bytes=max_bytes,
            infer_schema=infer_schema,
        )

    @mcp.tool()
    async def download_resource_sample(
        resource_id: str,
        portal_id: str,
        max_rows: int = 1000,
        max_bytes: int = 5_242_880,
        output_format: str = "records",
    ) -> dict[str, Any]:
        """Return a bounded resource sample as records, markdown_table, or csv."""
        return await download_resource_sample_impl(
            resource_id=resource_id,
            portal_id=portal_id,
            max_rows=max_rows,
            max_bytes=max_bytes,
            output_format=output_format,  # type: ignore[arg-type]
        )

    @mcp.resource("opendata://portals")
    def resource_portals() -> str:
        """Configured portal summaries."""
        return _json(list_supported_portals_impl(status="all"))

    @mcp.resource("opendata://categories")
    def resource_categories() -> str:
        """Category taxonomy used for query expansion."""
        return _json(load_categories())

    @mcp.resource("opendata://portal/{portal_id}")
    def resource_portal(portal_id: str) -> str:
        """One portal configuration summary."""
        return _json(get_portal(portal_id).to_public_dict())

    @mcp.resource("opendata://dataset/{portal_id}/{dataset_id}")
    async def resource_dataset(portal_id: str, dataset_id: str) -> str:
        """One dataset metadata record."""
        return _json(await get_dataset_metadata_impl(dataset_id=dataset_id, portal_id=portal_id))

    @mcp.prompt()
    def find_local_open_data(topic: str, region: str = "", preferred_format: str = "") -> str:
        return (
            "自治体オープンデータを調査してください。\n"
            f"- 調査テーマ: {topic}\n"
            f"- 地域: {region or '未指定'}\n"
            f"- 希望形式: {preferred_format or 'CSV/JSON/GeoJSONを優先'}\n"
            "search_datasetsで候補を探し、get_dataset_metadataで出典とライセンスを確認し、"
            "必要ならpreview_resourceで少量サンプルを確認してください。"
        )

    @mcp.prompt()
    def explain_dataset_schema(portal_id: str, dataset_id: str, resource_id: str = "") -> str:
        return (
            "データセットの構造を説明してください。\n"
            f"- portal_id: {portal_id}\n"
            f"- dataset_id: {dataset_id}\n"
            f"- resource_id: {resource_id or 'metadataのresourcesから選択'}\n"
            "出典、ライセンス、更新日、列名、型推定、注意点を分けて説明してください。"
        )

    @mcp.prompt()
    def compare_local_datasets(topic: str, regions: str) -> str:
        return (
            "複数自治体のオープンデータを比較してください。\n"
            f"- テーマ: {topic}\n"
            f"- 地域: {regions}\n"
            "同じカテゴリでも列名・更新日・ライセンス・粒度が違う可能性を明示してください。"
        )

    @mcp.prompt()
    def prepare_policy_trace_query(dataset_title: str, categories: str = "", columns: str = "") -> str:
        return (
            "将来のpolicy trace向けに、国会会議録検索キーワード候補を作ってください。\n"
            f"- データセット名: {dataset_title}\n"
            f"- カテゴリ: {categories}\n"
            f"- 列名: {columns}\n"
            "MCPサーバー内部で政策判断はしません。検索語候補、除外語、確認すべき制度名を分けてください。"
        )

    return mcp


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def main() -> None:
    create_server().run()


if __name__ == "__main__":
    main()
