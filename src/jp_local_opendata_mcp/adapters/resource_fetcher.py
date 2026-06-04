"""Safe remote resource byte fetching."""

from __future__ import annotations

import asyncio
import urllib.error
import urllib.request
from dataclasses import dataclass

from ..errors import AdapterError, SafetyError
from ..models import PortalConfig
from ..safety import assert_url_allowed, clamp_bytes

USER_AGENT = "jp-local-opendata-mcp/0.1"


@dataclass
class FetchResult:
    data: bytes
    media_type: str | None
    encoding: str | None
    truncated: bool
    source_url: str


class ResourceFetcher:
    def __init__(self, portal: PortalConfig, timeout_seconds: float = 20.0) -> None:
        self.portal = portal
        self.timeout_seconds = timeout_seconds

    async def fetch_bytes(self, url: str, *, max_bytes: int) -> FetchResult:
        max_bytes = clamp_bytes(max_bytes)
        assert_url_allowed(url, self.portal)
        return await asyncio.to_thread(self._fetch_bytes_sync, url, max_bytes)

    def _fetch_bytes_sync(self, url: str, max_bytes: int) -> FetchResult:
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "text/csv,application/json,application/geo+json,*/*;q=0.5",
                "Range": f"bytes=0-{max_bytes - 1}",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                content_type = response.headers.get("Content-Type", "")
                data = response.read(max_bytes + 1)
        except urllib.error.URLError as exc:
            raise AdapterError(f"Failed to fetch resource bytes: {exc}") from exc

        if len(data) > max_bytes:
            data = data[:max_bytes]
            truncated = True
        else:
            truncated = False
        media_type, encoding = _split_content_type(content_type)
        if media_type and not _is_preview_media_type(media_type):
            raise SafetyError(f"Unsupported media type for preview: {media_type}")
        return FetchResult(
            data=data,
            media_type=media_type,
            encoding=encoding,
            truncated=truncated,
            source_url=url,
        )


def _split_content_type(value: str) -> tuple[str | None, str | None]:
    if not value:
        return None, None
    parts = [part.strip() for part in value.split(";") if part.strip()]
    media_type = parts[0].lower() if parts else None
    encoding = None
    for part in parts[1:]:
        if part.lower().startswith("charset="):
            encoding = part.split("=", 1)[1].strip()
    return media_type, encoding


def _is_preview_media_type(media_type: str) -> bool:
    return any(
        token in media_type
        for token in [
            "text/",
            "json",
            "csv",
            "geo+json",
            "octet-stream",
        ]
    )
