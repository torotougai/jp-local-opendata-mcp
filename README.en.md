# jp-local-opendata-mcp

English | [日本語](README.md)

An MCP server for searching Japanese local government open data, safely previewing resources, and returning source attribution.

- Add CKAN and CKAN-compatible portals with `portals/*.yml`
- Safely preview CSV, JSON, and GeoJSON resources
- Normalize dataset publishers, licenses, update dates, and resource metadata
- Support category search for shelters, AEDs, public facilities, population, waste collection, tourism, and more
- Attach source URLs, retrieval timestamps, and license notes to major results

## About

`jp-local-opendata-mcp` is a read-only MCP server for finding local government open data, inspecting small bounded samples, and keeping attribution attached.

The MVP includes these core portals:

| portal_id | Portal | Type | Notes |
| --- | --- | --- | --- |
| `sendai` | Sendai City / SENDAI Data Dashboard | CKAN | Supports `package_search`, `resource_show`, and Data API |
| `miyagi_dataeye` | Miyagi Prefecture and Municipal Open Data Portal | dataeye | CKAN-compatible API |
| `tokyo` | Tokyo Open Data Catalog | CKAN | CKAN catalog and DataStore-style API |

The repository also includes `bodik` and `yokohama` as community reference portals.

## Non-Goals

- Do not indiscriminately scrape local government websites.
- Do not use this for real-time disaster or medical decisions.
- Do not turn fetched data into a redistribution data lake.
- Do not act as a simple wrapper around e-Stat or Diet minutes APIs.
- Do not let the MCP server assert policy evaluations or political conclusions.

## Install

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Run As MCP

```bash
jp-local-opendata-mcp
```

Example MCP client config:

```json
{
  "mcpServers": {
    "jp-local-opendata": {
      "command": "jp-local-opendata-mcp",
      "args": []
    }
  }
}
```

See [examples/mcp_config.json](examples/mcp_config.json) for a ready-to-copy example.

## Tools

### `list_supported_portals`

Returns configured portal summaries.

```json
{
  "region": "宮城県",
  "status": "core",
  "features": ["package_search", "resource_preview"]
}
```

### `search_datasets`

Searches datasets by keyword, region, category, and resource format.

```json
{
  "query": "避難所",
  "regions": ["仙台市"],
  "categories": ["shelter"],
  "formats": ["CSV", "GeoJSON"],
  "limit": 10,
  "include_resources": true
}
```

`categories` uses `taxonomy/categories.yml` for query expansion. For example, `shelter` expands to Japanese terms such as `避難所`, `指定避難所`, `指定緊急避難場所`, and `避難場所`. The expanded terms are returned in `query_expansion`.

### `get_dataset_metadata`

Returns normalized dataset metadata, resources, attribution, and license notes.

```json
{
  "portal_id": "sendai",
  "dataset_id": "xxxxx"
}
```

### `preview_resource`

Returns a bounded CSV, JSON, or GeoJSON preview with column names, inferred types, sample rows, and count estimates when available.

```json
{
  "portal_id": "sendai",
  "resource_id": "xxxxx",
  "max_rows": 20,
  "max_bytes": 1048576,
  "infer_schema": true
}
```

### `download_resource_sample`

Despite the name, this does not perform a full download in v0.1. It returns a bounded sample in an agent-friendly format.

```json
{
  "portal_id": "tokyo",
  "resource_id": "xxxxx",
  "max_rows": 1000,
  "max_bytes": 5242880,
  "output_format": "markdown_table"
}
```

## Resources

- `opendata://portals`
- `opendata://categories`
- `opendata://portal/{portal_id}`
- `opendata://dataset/{portal_id}/{dataset_id}`

## Prompts

- `find_local_open_data`
- `explain_dataset_schema`
- `compare_local_datasets`
- `prepare_policy_trace_query`

`prepare_policy_trace_query` is a bridge toward the planned v0.2 policy trace workflow. The server does not call an LLM internally. It gives the client-side agent a template for designing search terms.

## Examples

- Find shelter datasets in Sendai and explain the CSV schema.
- List disaster, public facility, and population datasets for Miyagi.
- Find Tokyo AED location datasets and return an agent-friendly table sample.

More examples are available in [examples/queries.md](examples/queries.md).

## Add A Portal

Add a new local open-data portal by creating `portals/{id}.yml`.

```bash
jp-local-opendata-mcp-cli validate-portal portals/sendai.yml
```

See [docs/add-portal.md](docs/add-portal.md) for the full workflow and review checklist.

## Safety

This server is read-only.

- It does not use POST or update APIs.
- It only fetches hosts allowed by `portals/*.yml`.
- It blocks local IPs, private IPs, and metadata services.
- It enforces `max_rows` and `max_bytes`.
- It does not preview PDF, ZIP, or unknown binary bodies.
- It warns users to confirm official sources for disaster and medical data.

See [docs/safety.md](docs/safety.md) for details.

## Development

```bash
python -m unittest discover -s tests
jp-local-opendata-mcp-cli list-portals
jp-local-opendata-mcp-cli smoke-test --portal sendai --query 避難所
```

## Documentation

- [Tool Reference](docs/tool-reference.md)
- [Add A Portal](docs/add-portal.md)
- [Safety](docs/safety.md)
- [Roadmap](docs/roadmap.md)

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for the authoritative license text.

## Source Notes

Initial portal settings are based on official developer or API pages for Sendai Data Dashboard, Miyagi dataeye, Tokyo Open Data Catalog, BODIK ODCS, and Yokohama Open Data Portal. Public portal behavior can change, so run smoke tests before cutting a release.
