import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://baso:change-me@localhost:5432/baso_jono_test",
)
os.environ.setdefault("SECRET_KEY", "test-only-secret-key-that-is-at-least-32-characters")
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("APP_DEBUG", "false")
os.environ.setdefault("TIMEZONE", "Asia/Jakarta")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
