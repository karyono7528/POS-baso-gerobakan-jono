from fastapi import APIRouter, status

from app.dependencies.auth import DBSession, OwnerUser
from app.schemas.auth import UserCreate, UserRead, UserUpdate
from app.services.users import create_user, list_users, update_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserRead])
def get_users(_: OwnerUser, db: DBSession) -> list[UserRead]:
    return [UserRead.model_validate(user) for user in list_users(db)]


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def post_user(payload: UserCreate, _: OwnerUser, db: DBSession) -> UserRead:
    user = create_user(
        db, payload.username, payload.password, payload.peran
    )
    return UserRead.model_validate(user)


@router.patch("/{user_id}", response_model=UserRead)
def patch_user(
    user_id: int,
    payload: UserUpdate,
    _: OwnerUser,
    db: DBSession,
) -> UserRead:
    user = update_user(db, user_id, payload.model_dump(exclude_unset=True))
    return UserRead.model_validate(user)
