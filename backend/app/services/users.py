from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.core.security import hash_password
from app.models import User, UserRole


def normalize_username(username: str) -> str:
    return username.strip()


def list_users(db: Session) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))


def create_user(db: Session, username: str, password: str, role: str) -> User:
    try:
        user_role = UserRole(role)
    except ValueError:
        raise ApiError(422, "INVALID_ROLE", "Peran harus PEMILIK atau KASIR") from None
    user = User(
        username=normalize_username(username),
        password_hash=hash_password(password),
        peran=user_role,
        aktif=True,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "USERNAME_EXISTS", "Username sudah digunakan") from None
    db.refresh(user)
    return user


def update_user(db: Session, user_id: int, changes: dict[str, object]) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise ApiError(404, "USER_NOT_FOUND", "Pengguna tidak ditemukan")
    was_active_owner = user.peran == UserRole.PEMILIK and user.aktif
    if "username" in changes and changes["username"] is not None:
        user.username = normalize_username(str(changes["username"]))
    if "password" in changes and changes["password"] is not None:
        user.password_hash = hash_password(str(changes["password"]))
    if "peran" in changes and changes["peran"] is not None:
        try:
            user.peran = UserRole(str(changes["peran"]))
        except ValueError:
            raise ApiError(422, "INVALID_ROLE", "Peran harus PEMILIK atau KASIR") from None
    if "aktif" in changes and changes["aktif"] is not None:
        user.aktif = bool(changes["aktif"])

    if was_active_owner and (user.peran != UserRole.PEMILIK or not user.aktif):
        active_owners = db.scalar(
            select(func.count(User.id)).where(
                User.id != user.id,
                User.peran == UserRole.PEMILIK,
                User.aktif.is_(True),
            )
        )
        if active_owners == 0:
            db.rollback()
            raise ApiError(409, "LAST_OWNER", "Pemilik aktif terakhir tidak dapat dinonaktifkan")
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "USERNAME_EXISTS", "Username sudah digunakan") from None
    db.refresh(user)
    return user
