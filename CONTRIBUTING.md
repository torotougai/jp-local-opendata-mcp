# Contributing

Thanks for helping make local open data easier for agents to use safely.

## Development Setup

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
python -m unittest discover -s tests
```

## Contribution Types

- Add or update a portal config in `portals/*.yml`
- Improve CKAN/dataeye normalization
- Improve CSV/JSON/GeoJSON preview safety
- Add tests or fixtures
- Improve documentation

## Portal PRs

For portal additions, please include:

- Official portal URL
- Official API/developer documentation URL
- License or terms URL
- Sample search query
- One sample dataset id
- One sample resource id if preview is possible

See [docs/add-portal.md](docs/add-portal.md).

## Code Style

- Keep the MCP server read-only.
- Do not add broad web scraping.
- Do not bypass `resource_hosts.allow`.
- Keep attribution in every user-facing data result.
- Add tests for normalization or parser changes.

## Commit Scope

Keep portal config changes separate from adapter behavior changes when possible. That makes review much easier.
