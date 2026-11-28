from datetime import date, datetime, timezone
import os
from unittest.mock import patch

from app.core.config import Settings
from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.schemas.order import OrderCreate
from app.services.orders import normalize_items
from app.services.reports import report_period


def test_argon2_password_hash_round_trip() -> None:
    encoded = hash_password("a-long-test-password")
    assert encoded.startswith("$argon2")
    assert verify_password("a-long-test-password", encoded)
    assert not verify_password("wrong-password", encoded)


def test_jwt_round_trip_and_claims() -> None:
    token = create_access_token("42", "KASIR")
    claims = decode_access_token(token)
    assert claims is not None
    assert claims["sub"] == "42"
    assert claims["peran"] == "KASIR"
    assert decode_access_token("not-a-token") is None


def test_duplicate_order_items_normalize_in_sorted_id_order() -> None:
    assert normalize_items([(8, 1), (3, 2), (8, 4)]) == [(3, 2), (8, 5)]


def test_order_requires_manual_qris_confirmation() -> None:
    try:
        OrderCreate(
            metode_bayar="QRIS",
            items=[{"menu_id": 1, "jumlah": 1}],
        )
    except ValueError as exc:
        assert "Konfirmasi QRIS manual" in str(exc)
    else:
        raise AssertionError("QRIS without manual confirmation must be rejected")


def test_report_period_uses_jakarta_midnight_as_exclusive_bounds() -> None:
    start, end = report_period(date(2026, 11, 28), "Asia/Jakarta")
    assert start == datetime(2026, 11, 27, 17, tzinfo=timezone.utc)
    assert end == datetime(2026, 11, 28, 17, tzinfo=timezone.utc)


def test_comma_separated_cors_origins_parse_from_environment() -> None:
    environment = {
        "DATABASE_URL": "postgresql+psycopg://user:pass@localhost:5432/baso",
        "SECRET_KEY": "test-only-secret-key-that-is-at-least-32-characters",
        "CORS_ORIGINS": "http://localhost:5173, http://localhost:3000",
    }
    with patch.dict(os.environ, environment, clear=False):
        settings = Settings(_env_file=None)
    assert settings.cors_origins == ["http://localhost:5173", "http://localhost:3000"]
