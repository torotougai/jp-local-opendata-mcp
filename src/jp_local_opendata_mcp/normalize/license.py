"""License normalization."""

from __future__ import annotations

from .text import normalize_text
from ..models import LicenseInfo

LICENSE_ALIASES = {
    "cc-by": LicenseInfo(id="cc-by", label="CC BY", url="https://creativecommons.org/licenses/by/4.0/"),
    "cc by": LicenseInfo(id="cc-by", label="CC BY", url="https://creativecommons.org/licenses/by/4.0/"),
    "クリエイティブ・コモンズ 表示": LicenseInfo(
        id="cc-by", label="CC BY", url="https://creativecommons.org/licenses/by/4.0/"
    ),
    "cc-by-4.0": LicenseInfo(id="cc-by-4.0", label="CC BY 4.0", url="https://creativecommons.org/licenses/by/4.0/"),
    "odc-by": LicenseInfo(id="odc-by", label="ODC-BY", url="https://opendatacommons.org/licenses/by/"),
}


def normalize_license(
    license_id: str | None = None,
    license_title: str | None = None,
    license_url: str | None = None,
) -> LicenseInfo:
    for candidate in [license_id, license_title]:
        key = normalize_text(candidate).lower()
        if key in LICENSE_ALIASES:
            info = LICENSE_ALIASES[key]
            return info.model_copy(update={"url": license_url or info.url})
    label = license_title or license_id or "unknown"
    return LicenseInfo(id=license_id or "unknown", label=label, url=license_url)
