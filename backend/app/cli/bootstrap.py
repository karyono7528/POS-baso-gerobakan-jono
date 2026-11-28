import getpass
import os
import sys

from sqlalchemy import select

from app.core.security import hash_password
from app.db.database import SessionLocal
from app.models import User, UserRole


def main() -> int:
    username = os.environ.get("BOOTSTRAP_OWNER_USERNAME", "").strip()
    if not username:
        username = input("Username pemilik: ").strip()
    if not username or len(username) > 50:
        print("Username wajib 1-50 karakter.", file=sys.stderr)
        return 2
    password = os.environ.get("BOOTSTRAP_OWNER_PASSWORD")
    if not password:
        password = getpass.getpass("Password pemilik (minimal 12 karakter): ")
    if len(password) < 12:
        print("Password harus memiliki minimal 12 karakter.", file=sys.stderr)
        return 2

    with SessionLocal() as db:
        if db.scalar(select(User.id).where(User.username == username)) is not None:
            print("Username sudah digunakan.", file=sys.stderr)
            return 1
        db.add(
            User(
                username=username,
                password_hash=hash_password(password),
                peran=UserRole.PEMILIK,
                aktif=True,
            )
        )
        db.commit()
    print(f"Akun pemilik '{username}' berhasil dibuat.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
