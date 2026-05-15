"""API key authentication middleware."""

import hashlib
import os
from pathlib import Path

from fastapi import HTTPException, Request
from fastapi.security import APIKeyHeader

_API_KEY_HASH: str | None = None
_API_KEY_PATH = Path.home() / ".memex" / "api_key"


def _load_api_key_hash() -> str:
    global _API_KEY_HASH
    if _API_KEY_HASH:
        return _API_KEY_HASH
    env_key = os.environ.get("MEMEX_API_KEY", "")
    if env_key:
        _API_KEY_HASH = hashlib.sha256(env_key.encode()).hexdigest()
        return _API_KEY_HASH
    if _API_KEY_PATH.exists():
        raw = _API_KEY_PATH.read_text().strip()
        _API_KEY_HASH = hashlib.sha256(raw.encode()).hexdigest()
        return _API_KEY_HASH
    raw = os.urandom(32).hex()
    _API_KEY_HASH = hashlib.sha256(raw.encode()).hexdigest()
    _API_KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    _API_KEY_PATH.write_text(raw, encoding="utf-8")
    _API_KEY_PATH.chmod(0o600)
    return _API_KEY_HASH


def _validate_key(key: str) -> bool:
    if not key:
        return False
    return hashlib.sha256(key.encode()).hexdigest() == _load_api_key_hash()


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(request: Request) -> None:
    key = request.headers.get("X-API-Key", "")
    if not _validate_key(key):
        raise HTTPException(status_code=401, detail={
            "error": {
                "code": "unauthorized",
                "message": "Missing or invalid API key",
                "details": []
            }
        })