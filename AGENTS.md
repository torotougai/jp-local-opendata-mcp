# AGENTS.md

Guidance for AI coding agents working in this repository.

## Project Intent

`jp-local-opendata-mcp` is a read-only MCP server for Japanese local government open data. It helps agents search datasets, inspect small safe previews, and keep source attribution attached.

## Non-Negotiable Rules

- Do not add write/update/delete API behavior.
- Do not scrape arbitrary websites.
- Do not fetch resource URLs unless the host is allowed in `portals/*.yml`.
- Do not disable SSRF checks in `safety.py`.
- Do not remove attribution from Tool outputs.
- Do not infer licenses. Use `unknown` when metadata is unclear.
- Do not add disaster or medical advice logic. Add warnings that official confirmation is required.

## Implementation Preferences

- Put portal-specific facts in `portals/*.yml`, not in Python code.
- Put category and synonym behavior in `taxonomy/categories.yml`.
- Keep adapters small and focused on portal API differences.
- Keep parsers bounded by `max_rows` and `max_bytes`.
- Add tests for every parser or normalization change.

## Useful Commands

```bash
python -m unittest discover -s tests
jp-local-opendata-mcp-cli validate-portal portals/sendai.yml
jp-local-opendata-mcp-cli list-portals
```

## Release Standard

A v0.1 release should demonstrate:

- `list_supported_portals` works
- `search_datasets` works for core portals
- `get_dataset_metadata` works for core portals
- `preview_resource` works for CSV, JSON, and GeoJSON samples
- `download_resource_sample` obeys `max_rows` and `max_bytes`
- docs explain how to add a portal
