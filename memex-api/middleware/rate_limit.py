"""Rate limiting middleware using in-memory sliding window."""

import time
from collections import defaultdict
from fastapi import HTTPException, Request


_window_secs = 60
_limit_default = 120
_limit_write = 30
_limit_search = 60


_request_times: dict[str, list[float]] = defaultdict(list)


def _clean_window(key: str) -> None:
    now = time.time()
    cutoff = now - _window_secs
    _request_times[key] = [t for t in _request_times[key] if t > cutoff]


def _check_limit(key: str, limit: int) -> int:
    _clean_window(key)
    remaining = limit - len(_request_times[key])
    return max(0, remaining)


def _record(key: str) -> None:
    _request_times[key].append(time.time())


def _reset_time(key: str) -> float:
    _clean_window(key)
    if _request_times[key]:
        return _request_times[key][0] + _window_secs
    return time.time() + _window_secs


async def rate_limit_middleware(request: Request, call_next):
    from .auth import _load_api_key_hash
    key = _load_api_key_hash()
    path = request.url.path

    if path == "/health":
        return await call_next(request)

    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        limit = _limit_write
    elif "/search" in path:
        limit = _limit_search
    else:
        limit = _limit_default

    remaining = _check_limit(key, limit)
    if remaining <= 0:
        reset_at = _reset_time(key)
        raise HTTPException(
            status_code=429,
            detail={
                "error": {
                    "code": "rate_limit_exceeded",
                    "message": "Rate limit exceeded",
                    "details": []
                }
            },
            headers={
                "Retry-After": str(int(reset_at - time.time())),
                "X-RateLimit-Limit": str(limit),
                "X-RateLimit-Remaining": "0",
                "X-RateLimit-Reset": str(int(reset_at)),
            }
        )

    _record(key)
    reset_at = _reset_time(key)

    response = await call_next(request)
    response.headers["X-RateLimit-Limit"] = str(limit)
    response.headers["X-RateLimit-Remaining"] = str(_check_limit(key, limit))
    response.headers["X-RateLimit-Reset"] = str(int(reset_at))
    return response