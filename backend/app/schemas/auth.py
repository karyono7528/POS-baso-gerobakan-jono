from typing import Annotated
from datetime import datetime

from pydantic import Field, SecretStr, StringConstraints

from app.schemas.common import APIModel

Username = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Password = Annotated[str, StringConstraints(min_length=12, max_length=128)]


class LoginRequest(APIModel):
    username: Username
    password: SecretStr


class UserSummary(APIModel):
    id: int
    username: str
    peran: str
    aktif: bool


class LoginResponse(APIModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserSummary


class UserCreate(APIModel):
    username: Username
    password: Password
    peran: str = "KASIR"


class UserUpdate(APIModel):
    username: Username | None = None
    password: Password | None = None
    peran: str | None = None
    aktif: bool | None = None


class UserRead(UserSummary):
    dibuat_pada: datetime
