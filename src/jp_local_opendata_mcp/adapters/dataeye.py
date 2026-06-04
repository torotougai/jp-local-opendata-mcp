"""dataeye adapter.

The dataeye portal exposes CKAN-compatible API paths under ``/ckan_api``.
The generic CKAN adapter already handles that shape when ``api_base_url`` is set
accordingly, so this class exists as a narrow extension point.
"""

from __future__ import annotations

from .ckan import CkanAdapter


class DataEyeAdapter(CkanAdapter):
    pass
