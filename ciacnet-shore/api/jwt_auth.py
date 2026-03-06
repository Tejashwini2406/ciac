"""JWT authentication helper for CIAC-Net.

Provides a simple JWT-based auth system for the API. In production,
replace with a full OAuth2 or third-party auth system.
"""
import os
from datetime import datetime, timedelta
from typing import Optional

import jwt
from fastapi import Header, HTTPException


SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "demo-secret-change-me")
ALGORITHM = "HS256"
DEMO_MODE = os.environ.get("DEMO_MODE", "true").lower() == "true"


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


def require_auth(authorization: Optional[str] = Header(default=None)):
    """Dependency to check JWT in Authorization header.
    
    In DEMO_MODE, this is a no-op for convenience. Set DEMO_MODE=false to enforce.
    """
    if DEMO_MODE:
        return {"user": "demo"}

    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    token = parts[1]
    return verify_token(token)
