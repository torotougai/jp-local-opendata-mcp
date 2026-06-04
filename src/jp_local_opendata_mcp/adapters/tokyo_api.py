"""Experimental Tokyo adapter.

Tokyo's catalog is CKAN-backed, while the metropolitan API catalog is a separate
surface. For v0.1 this adapter intentionally behaves like CKAN and keeps Tokyo's
custom API work behind an experimental class.
"""

from __future__ import annotations

from .ckan import CkanAdapter


class TokyoOpenDataApiAdapter(CkanAdapter):
    pass
