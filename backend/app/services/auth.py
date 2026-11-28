from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.core.security import create_access_token, verify_password
from app.models import User


def authenticate(db: Session, username: str, password: str) -> tuple[User, str]:
    user = db.scalar(select(User).where(User.username == username))
    if user is None or not user.aktif or not verify_password(password, user.password_hash):
        raise ApiError(401, "INVALID_CREDENTIALS", "Username atau password tidak valid")
    token = create_access_token(str(user.id), str(user.peran))
    return user, token
