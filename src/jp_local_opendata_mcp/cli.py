"""Small CLI for validation and smoke checks."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .models import PortalConfig
from .settings import clear_settings_cache, load_portal_configs
from .tools.list_supported_portals import list_supported_portals
from .tools.search_datasets import search_datasets
from .yaml_loader import load_yaml_file


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="jp-local-opendata-mcp-cli")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate-portal", help="Validate a portals/*.yml file")
    validate.add_argument("path")

    subparsers.add_parser("list-portals", help="List configured portals")

    smoke = subparsers.add_parser("smoke-test", help="Run a remote search smoke test")
    smoke.add_argument("--portal", required=True)
    smoke.add_argument("--query", required=True)
    smoke.add_argument("--limit", type=int, default=3)

    args = parser.parse_args(argv)
    if args.command == "validate-portal":
        _validate_portal(Path(args.path))
    elif args.command == "list-portals":
        _print_json(list_supported_portals(status="all"))
    elif args.command == "smoke-test":
        _print_json(
            asyncio.run(
                search_datasets(
                    query=args.query,
                    portal_ids=[args.portal],
                    limit=args.limit,
                    include_resources=True,
                )
            )
        )


def _validate_portal(path: Path) -> None:
    try:
        portal = PortalConfig.model_validate(load_yaml_file(path))
    except (ValidationError, ValueError, TypeError) as exc:
        raise SystemExit(f"invalid: {exc}") from exc
    clear_settings_cache()
    _print_json({"ok": True, "portal": portal.to_public_dict()})


def _print_json(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
