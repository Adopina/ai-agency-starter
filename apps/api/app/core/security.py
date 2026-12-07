import hmac
import uuid

import jwt
import psycopg
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.core.config import settings

security_scheme = HTTPBearer(auto_error=False)
DEV_USER_ID = "00000000-0000-0000-0000-000000000001"


class AuthenticatedUser(BaseModel):
    """Verified user identity and canonical organization scope."""

    user_id: str
    email: str | None = None
    org_id: str


async def _verify_org_membership(user_id: str, org_identifier: str) -> str:
    """Return the canonical organization UUID after verifying membership."""
    if not settings.has_configured_database:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Organization membership verification is unavailable.",
        )

    query = """
        SELECT o.id::text
        FROM organization_members AS om
        JOIN organizations AS o ON o.id = om.organization_id
        WHERE om.user_id = %s::uuid
          AND (o.id::text = %s OR o.slug = %s)
        LIMIT 1
    """
    try:
        async with await psycopg.AsyncConnection.connect(settings.DATABASE_URL) as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (user_id, org_identifier, org_identifier))
                row = await cur.fetchone()
    except psycopg.Error as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to verify organization membership.",
        ) from exc

    if row is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a member of the requested organization.",
        )
    return str(row[0])


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_scheme),
    x_org_id: str = Header(..., alias="X-Org-Id", min_length=1, max_length=128),
) -> AuthenticatedUser:
    """Validate the bearer token and resolve an authorized organization."""
    if not x_org_id.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Org-Id must not be empty.",
        )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    if (
        settings.ENVIRONMENT.lower() == "development"
        and settings.ALLOW_DEV_AUTH_BYPASS
        and settings.DEV_AUTH_TOKEN
        and hmac.compare_digest(token, settings.DEV_AUTH_TOKEN)
    ):
        # The local bypass is deliberately explicit and must never be enabled in production.
        if not settings.DEV_AUTH_ORG_ID:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="DEV_AUTH_ORG_ID must be configured for local development bypass.",
            )
        if not hmac.compare_digest(x_org_id, settings.DEV_AUTH_ORG_ID):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="The requested organization is not the configured development organization.",
            )
        if settings.has_configured_database:
            canonical_org_id = await _verify_org_membership(DEV_USER_ID, x_org_id)
        else:
            # No database means this mode is a local-only mock and must not be used with real data.
            canonical_org_id = settings.DEV_AUTH_ORG_ID
        return AuthenticatedUser(
            user_id=DEV_USER_ID,
            email="dev@local.test",
            org_id=canonical_org_id,
        )

    if not settings.SUPABASE_JWT_SECRET or not settings.SUPABASE_URL:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Supabase authentication is not configured.",
        )

    issuer = f"{settings.SUPABASE_URL.rstrip('/')}/auth/v1"
    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            audience="authenticated",
            issuer=issuer,
            options={"require": ["exp", "iat", "sub", "aud", "iss"]},
        )
        user_id = str(uuid.UUID(str(payload["sub"])))
    except (jwt.PyJWTError, ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token validation failed.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    canonical_org_id = await _verify_org_membership(user_id, x_org_id)
    email = payload.get("email")
    return AuthenticatedUser(
        user_id=user_id,
        email=email if isinstance(email, str) else None,
        org_id=canonical_org_id,
    )


async def get_current_organization(
    user: AuthenticatedUser = Depends(get_current_user),
) -> str:
    """Return the verified canonical organization UUID."""
    return user.org_id
