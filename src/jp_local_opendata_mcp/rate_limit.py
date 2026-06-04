"""Simple async rate limiter keyed by portal."""

from __future__ import annotations

import asyncio
import time
from collections import defaultdict


class AsyncMinIntervalLimiter:
    def __init__(self) -> None:
        self._last_call: dict[str, float] = defaultdict(float)
        self._locks: dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def wait(self, key: str, min_interval_seconds: float) -> None:
        async with self._locks[key]:
            now = time.monotonic()
            elapsed = now - self._last_call[key]
            wait_for = max(0.0, min_interval_seconds - elapsed)
            if wait_for:
                await asyncio.sleep(wait_for)
            self._last_call[key] = time.monotonic()
