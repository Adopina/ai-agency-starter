import jwt
import psycopg
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.core.config import settings

security_scheme = HTTPBearer()


class AuthenticatedUser(BaseModel):
    """Verified user identity and active tenant scope."""

    user_id: str
    email: str | None = None
    org_id: str


async def _verify_org_membership(user_id: str, org_identifier: str) -> None:
    """Verify in Postgres that the authenticated user belongs to the requested org."""
    if not settings.has_configured_database:
        if settings.ENVIRONMENT == "development":
            return
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="DATABASE_URL must be configured in non-development environments.",
        )

    query = """
        SELECT 1
        FROM organization_members om
        JOIN organizations o ON o.id = om.organization_id
        WHERE om.user_id::text = %s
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


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    x_org_id: str = Header(..., alias="X-Org-Id"),
) -> AuthenticatedUser:
    """Validate bearer token and verify organization membership."""
    token = credentials.credentials

    if settings.ENVIRONMENT == "development" and token == "dev-local-token":
        return AuthenticatedUser(
            user_id="00000000-0000-0000-0000-000000000001",
            email="dev@local.test",
            org_id=x_org_id,
        )

    if not settings.SUPABASE_JWT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="SUPABASE_JWT_SECRET is not configured.",
        )

    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            audience="authenticated",
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {exc}",
        ) from exc

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing subject",
        )

    await _verify_org_membership(user_id=user_id, org_identifier=x_org_id)

    return AuthenticatedUser(
        user_id=user_id,
        email=payload.get("email"),
        org_id=x_org_id,
    )


async def get_current_organization(
    user: AuthenticatedUser = Depends(get_current_user),
) -> str:
    """Return the verified organization identifier for the current request."""
    return user.org_id
