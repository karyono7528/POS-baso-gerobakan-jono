from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.core.security import decode_access_token
from app.db.database import get_db
from app.models import User, UserRole

bearer_scheme = HTTPBearer(auto_error=False)
DBSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: DBSession,
) -> User:
    if credentials is None:
        raise ApiError(401, "UNAUTHENTICATED", "Autentikasi diperlukan")
    claims = decode_access_token(credentials.credentials)
    if claims is None:
        raise ApiError(401, "INVALID_TOKEN", "Token tidak valid atau kedaluwarsa")
    try:
        user_id = int(claims["sub"])
    except (KeyError, TypeError, ValueError):
        raise ApiError(401, "INVALID_TOKEN", "Token tidak valid atau kedaluwarsa") from None
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None or not user.aktif or claims.get("peran") != user.peran:
        raise ApiError(401, "INVALID_TOKEN", "Token tidak valid atau kedaluwarsa")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_owner(user: CurrentUser) -> User:
    if user.peran != UserRole.PEMILIK:
        raise ApiError(403, "FORBIDDEN", "Akses hanya untuk pemilik")
    return user


OwnerUser = Annotated[User, Depends(require_owner)]
