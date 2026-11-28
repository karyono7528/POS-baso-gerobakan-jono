from fastapi import APIRouter

from app.dependencies.auth import CurrentUser, DBSession
from app.schemas.auth import LoginRequest, LoginResponse, UserSummary
from app.services.auth import authenticate
from app.core.config import get_settings

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: DBSession) -> LoginResponse:
    user, token = authenticate(db, payload.username, payload.password.get_secret_value())
    return LoginResponse(
        access_token=token,
        expires_in=get_settings().access_token_expire_minutes * 60,
        user=UserSummary.model_validate(user),
    )


@router.get("/me", response_model=UserSummary)
def me(user: CurrentUser) -> UserSummary:
    return UserSummary.model_validate(user)


@router.post("/logout", status_code=204)
def logout(_: CurrentUser) -> None:
    return None
