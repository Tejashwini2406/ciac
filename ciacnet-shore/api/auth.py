"""Simple demo authentication helper.

This provides a tiny API-key based check for demo endpoints. For production,
replace with a full JWT/OAuth2 system.
"""
import os
from fastapi import Header, HTTPException


def require_api_key(x_api_key: str | None = Header(default=None)):
    """Require an API key supplied in the `x-api-key` header.

    The demo key is read from environment `DEMO_API_KEY`. If not set,
    the check is a no-op (for developer convenience).
    """
    demo_key = os.environ.get("DEMO_API_KEY")
    if not demo_key:
        return True
    if x_api_key != demo_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return True
