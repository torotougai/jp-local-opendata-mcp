"""Small in-memory TTL cache."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Generic, Hashable, TypeVar

T = TypeVar("T")


@dataclass
class _Entry(Generic[T]):
    value: T
    expires_at: float


class TtlCache(Generic[T]):
    def __init__(self) -> None:
        self._entries: dict[Hashable, _Entry[T]] = {}

    def get(self, key: Hashable) -> T | None:
        entry = self._entries.get(key)
        if not entry:
            return None
        if entry.expires_at < time.monotonic():
            self._entries.pop(key, None)
            return None
        return entry.value

    def set(self, key: Hashable, value: T, ttl_seconds: int | float) -> None:
        self._entries[key] = _Entry(value=value, expires_at=time.monotonic() + ttl_seconds)

    def clear(self) -> None:
        self._entries.clear()
