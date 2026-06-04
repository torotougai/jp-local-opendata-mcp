"""Attribution helpers."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone
from typing import Any

from .models import Attribution, LicenseInfo, PortalConfig

JST = timezone(timedelta(hours=9), name="JST")


def now_jst() -> datetime:
    return datetime.now(tz=JST)


def parse_datetime(value: Any) -> tuple[datetime | None, str | None]:
    if not value:
        return None, None
    raw = str(value)
    normalized = raw.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None, raw
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=JST)
    return parsed.astimezone(JST), raw


def make_attribution(
    portal: PortalConfig,
    *,
    source_url: str | None = None,
    license_info: LicenseInfo | None = None,
    retrieved_at: datetime | None = None,
) -> Attribution:
    return Attribution(
        source_name=portal.name,
        source_url=source_url or portal.base_url,
        retrieved_at=retrieved_at or now_jst(),
        license_label=license_info.label if license_info else None,
        license_url=license_info.url if license_info else None,
        license_note=portal.default_license_note,
        rights_note=portal.default_rights_note,
    )


def utc_to_jst(value: datetime) -> datetime:
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(JST)
