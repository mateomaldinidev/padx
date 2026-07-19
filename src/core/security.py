from __future__ import annotations

import json
import time
from typing import Any

import httpx
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwk, jwt
from jose.utils import base64url_decode

from src.core.config import Settings
from src.core.exceptions import AdminSinClub, ClubInvalido, TokenInvalido
from src.models.club import Club

bearer_scheme = HTTPBearer(auto_error=False)

# In-memory JWKS cache
_jwks_cache: dict[str, Any] | None = None
_jwks_fetched_at: float = 0
_JWKS_CACHE_TTL = 3600  # 1 hour


async def _fetch_jwks(domain: str) -> dict[str, Any]:
    """Fetch and cache the Auth0 JWKS endpoint."""
    global _jwks_cache, _jwks_fetched_at  # noqa: PLW0603
    now = time.time()
    if _jwks_cache is not None and (now - _jwks_fetched_at) < _JWKS_CACHE_TTL:
        return _jwks_cache

    url = f"https://{domain}/.well-known/jwks.json"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url)
        resp.raise_for_status()
        _jwks_cache = resp.json()
        _jwks_fetched_at = now
    return _jwks_cache


def _get_signing_key(jwks: dict[str, Any], header: dict[str, Any]) -> str:
    """Find the signing key from the JWKS matching the token's kid."""
    if "kid" not in header:
        raise TokenInvalido({"reason": "Token missing 'kid' header"})

    for key in jwks.get("keys", []):
        if key.get("kid") == header["kid"]:
            return jwk.construct(key)
    raise TokenInvalido({"reason": "No matching key found in JWKS"})


async def get_current_admin(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> Club:
    """FastAPI dependency: validates Auth0 JWT and resolves the admin's Club."""
    if credentials is None:
        raise TokenInvalido({"reason": "Authorization header missing"})

    token = credentials.credentials
    settings = Settings()

    if not settings.AUTH0_DOMAIN:
        raise TokenInvalido({"reason": "Auth0 not configured"})

    try:
        # Decode header without verification to get kid
        header = jwt.get_unverified_header(token)

        # Fetch JWKS and get signing key
        jwks = await _fetch_jwks(settings.AUTH0_DOMAIN)
        signing_key = _get_signing_key(jwks, header)

        # Verify and decode the token
        payload: dict[str, Any] = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256"],
            audience=settings.AUTH0_AUDIENCE,
            issuer=settings.AUTH0_ISSUER or f"https://{settings.AUTH0_DOMAIN}/",
        )

    except JWTError as e:
        raise TokenInvalido({"reason": str(e)}) from e

    # Extract admin_user_id from the token sub
    admin_user_id = payload.get("sub")
    if not admin_user_id:
        raise TokenInvalido({"reason": "Token missing 'sub' claim"})

    # Resolve club by admin_user_id
    # Import here to avoid circular dependency
    from sqlalchemy import select

    from src.core.database import _async_session_maker

    if _async_session_maker is None:
        raise RuntimeError("Database not initialized")

    async with _async_session_maker() as session:
        result = await session.execute(
            select(Club).where(Club.admin_user_id == admin_user_id)
        )
        club = result.scalar_one_or_none()

    if club is None:
        raise AdminSinClub()

    # Store club in request.state for downstream use
    request.state.current_club = club
    return club
