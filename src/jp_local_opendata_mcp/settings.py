"""Settings and repository data loading."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .errors import PortalConfigError, PortalNotFoundError
from .models import PortalConfig
from .yaml_loader import load_yaml_file

PACKAGE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_ROOT.parents[1]


def _path_from_env(name: str, fallback: Path) -> Path:
    value = os.getenv(name)
    return Path(value).expanduser().resolve() if value else fallback


def default_portals_dir() -> Path:
    return _path_from_env("JP_LOCAL_OPENDATA_PORTALS_DIR", PROJECT_ROOT / "portals")


def default_taxonomy_dir() -> Path:
    return _path_from_env("JP_LOCAL_OPENDATA_TAXONOMY_DIR", PROJECT_ROOT / "taxonomy")


@lru_cache(maxsize=4)
def load_portal_configs(portals_dir: str | Path | None = None) -> tuple[PortalConfig, ...]:
    directory = Path(portals_dir) if portals_dir else default_portals_dir()
    if not directory.exists():
        raise PortalConfigError(f"Portal config directory does not exist: {directory}")
    portals: list[PortalConfig] = []
    for path in sorted(directory.glob("*.yml")):
        try:
            raw = load_yaml_file(path)
            portals.append(PortalConfig.model_validate(raw))
        except (ValidationError, ValueError, TypeError) as exc:
            raise PortalConfigError(f"Invalid portal config {path}: {exc}") from exc
    if not portals:
        raise PortalConfigError(f"No portal configs found in {directory}")
    ids = [portal.id for portal in portals]
    duplicates = sorted({portal_id for portal_id in ids if ids.count(portal_id) > 1})
    if duplicates:
        raise PortalConfigError(f"Duplicate portal ids: {', '.join(duplicates)}")
    return tuple(portals)


def get_portal(portal_id: str, portals: tuple[PortalConfig, ...] | None = None) -> PortalConfig:
    for portal in portals or load_portal_configs():
        if portal.id == portal_id:
            return portal
    raise PortalNotFoundError(f"Unknown portal_id: {portal_id}")


@lru_cache(maxsize=4)
def load_categories(taxonomy_dir: str | Path | None = None) -> dict[str, Any]:
    directory = Path(taxonomy_dir) if taxonomy_dir else default_taxonomy_dir()
    path = directory / "categories.yml"
    if not path.exists():
        raise PortalConfigError(f"Category taxonomy does not exist: {path}")
    data = load_yaml_file(path)
    if not isinstance(data, dict):
        raise PortalConfigError("Category taxonomy must be a mapping")
    return data


def clear_settings_cache() -> None:
    load_portal_configs.cache_clear()
    load_categories.cache_clear()
