"""Safety checks for remote resource access."""

from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

from .errors import SafetyError
from .models import PortalConfig

DEFAULT_MAX_ROWS = 1000
DEFAULT_MAX_BYTES = 5 * 1024 * 1024
ABSOLUTE_MAX_BYTES = 10 * 1024 * 1024
SUPPORTED_PREVIEW_FORMATS = {"CSV", "JSON", "GEOJSON"}


def clamp_rows(max_rows: int | None, default: int = DEFAULT_MAX_ROWS) -> int:
    value = default if max_rows is None else int(max_rows)
    if value < 1:
        raise SafetyError("max_rows must be at least 1")
    return min(value, DEFAULT_MAX_ROWS)


def clamp_bytes(max_bytes: int | None, default: int = DEFAULT_MAX_BYTES) -> int:
    value = default if max_bytes is None else int(max_bytes)
    if value < 1:
        raise SafetyError("max_bytes must be at least 1")
    return min(value, ABSOLUTE_MAX_BYTES)


def assert_url_allowed(url: str, portal: PortalConfig) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"https", "http"}:
        raise SafetyError(f"Unsupported URL scheme: {parsed.scheme}")
    host = parsed.hostname
    if not host:
        raise SafetyError("URL must include a hostname")
    if _is_blocked_host(host):
        raise SafetyError(f"Blocked private or local host: {host}")
    allowed_hosts = portal.allowed_hosts
    if host not in allowed_hosts:
        raise SafetyError(
            f"Host {host!r} is not in portal allowlist for {portal.id}: "
            f"{', '.join(sorted(allowed_hosts))}"
        )


def is_supported_preview_format(value: str | None) -> bool:
    return (value or "").upper() in SUPPORTED_PREVIEW_FORMATS


def safety_warnings_for_dataset(categories: list[str], title: str | None = None) -> list[str]:
    haystack = " ".join(categories + ([title] if title else []))
    warnings: list[str] = []
    if any(word in haystack for word in ["防災", "災害", "避難", "disaster", "shelter"]):
        warnings.append("防災・避難関連データは最新性を公式サイトで確認してください。")
    if any(word in haystack for word in ["医療", "AED", "health", "hospital"]):
        warnings.append("医療関連データは現地利用前に公式情報を確認してください。")
    return warnings


def _is_blocked_host(host: str) -> bool:
    lowered = host.lower().strip(".")
    if lowered in {"localhost", "metadata.google.internal"}:
        return True
    if lowered.endswith(".local"):
        return True
    try:
        address = ipaddress.ip_address(lowered)
    except ValueError:
        return False
    return (
        address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_multicast
        or address.is_reserved
        or address.is_unspecified
    )
