"""Lightweight in-memory sliding-window rate limiter."""

import time
from collections import defaultdict, deque

from fastapi import HTTPException, status


class SlidingWindowRateLimiter:
    """Thread-safe/async-safe per-process sliding window limiter for a single uvicorn worker."""

    def __init__(self, limit_per_minute: int = 600) -> None:
        self.limit_per_minute = max(1, limit_per_minute)
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        """Raise 429 Too Many Requests if caller exceeds configured per-minute quota."""
        now = time.monotonic()
        cutoff = now - 60.0
        bucket = self._buckets[key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= self.limit_per_minute:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Ingestion rate limit exceeded. Slow down or batch telemetry events.",
            )
        bucket.append(now)


rate_limiter = SlidingWindowRateLimiter()
