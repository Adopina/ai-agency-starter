import jwt
from fastapi import Depends, HTTPException, Header, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from app.core.config import settings

security_scheme = HTTPBearer()

class AuthenticatedUser(BaseModel):
    user_id: str
    email: str | None = None
    org_id: str

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    x_org_id: str = Header(..., alias="X-Org-Id"),
) -> AuthenticatedUser:
    token = credentials.credentials

    # Local dev bypass when testing without Supabase Auth users
    if token == "dev-local-token":
        return AuthenticatedUser(
            user_id="00000000-0000-0000-0000-000000000001",
            email="dev@local.test",
            org_id=x_org_id,
        )

    try:
        payload = jwt.decode(
            token,
            settings.SUPABASE_JWT_SECRET,
            algorithms=["HS256"],
            audience="authenticated",
        )
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token: missing subject",
            )
        return AuthenticatedUser(
            user_id=user_id,
            email=payload.get("email"),
            org_id=x_org_id,
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation failed: {exc}",
        )

async def get_current_organization(
    user: AuthenticatedUser = Depends(get_current_user),
) -> str:
    return user.org_id