import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from threading import Barrier
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.database import get_db
from app import models  # noqa: F401
from app.main import app
from app.core.security import hash_password
from app.core.errors import ApiError
from app.models import Menu, Order, OrderItem, User, UserRole
from app.schemas.order import OrderCreate
from app.services.orders import create_order


@pytest.fixture()
def client():
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url or not database_url.startswith("postgresql+psycopg://"):
        pytest.skip("Set TEST_DATABASE_URL to a disposable PostgreSQL test database")
    if not database_url.rsplit("/", 1)[-1].split("?", 1)[0].endswith("_test"):
        pytest.fail("TEST_DATABASE_URL database name must end with _test")
    test_engine = create_engine(database_url, pool_pre_ping=True)
    try:
        with test_engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
    except SQLAlchemyError:
        test_engine.dispose()
        pytest.skip("Configured PostgreSQL test database is unavailable")
    Base.metadata.drop_all(test_engine)
    Base.metadata.create_all(test_engine)
    TestingSession = sessionmaker(bind=test_engine, expire_on_commit=False)
    with TestingSession() as session:
        session.add_all(
            [
                User(
                    username="owner-test",
                    password_hash=hash_password("owner-password-test"),
                    peran=UserRole.PEMILIK,
                    aktif=True,
                ),
                User(
                    username="cashier-test",
                    password_hash=hash_password("cashier-password-test"),
                    peran=UserRole.KASIR,
                    aktif=True,
                ),
            ]
        )
        session.commit()

    def override_get_db():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(test_engine)
    test_engine.dispose()


def test_health_endpoint_returns_database_readiness():
    response = TestClient(app).get("/health")
    assert response.status_code in (200, 503)
    assert "database" in response.json()


def test_auth_required_without_token(client):
    response = client.get("/api/v1/menus")
    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHENTICATED"


def _login(client, username, password):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_menu_stock_order_idempotency_and_rbac(client):
    owner_headers = _login(client, "owner-test", "owner-password-test")
    cashier_headers = _login(client, "cashier-test", "cashier-password-test")

    created = client.post(
        "/api/v1/menus",
        headers=owner_headers,
        json={"nama": " Baso   Urat ", "kategori": "Makanan", "harga": 10_000},
    )
    assert created.status_code == 201
    menu = created.json()
    assert menu["nama"] == "Baso Urat"
    menu_id = menu["id"]
    duplicate_name = client.post(
        "/api/v1/menus",
        headers=owner_headers,
        json={"nama": "baso urat", "kategori": "Makanan", "harga": 10_000},
    )
    assert duplicate_name.status_code == 409

    stock = client.patch(
        f"/api/v1/menus/{menu_id}/stock",
        headers=owner_headers,
        json={"stok": 5, "catatan": "stok pagi"},
    )
    assert stock.status_code == 200
    assert stock.json()["stok"] == 5
    assert client.get(
        "/api/v1/reports/daily?tanggal=2026-11-28",
        headers=cashier_headers,
    ).status_code == 403
    assert client.patch(
        f"/api/v1/menus/{menu_id}",
        headers=cashier_headers,
        json={"harga": 1},
    ).status_code == 403

    order_payload = {
        "metode_bayar": "TUNAI",
        "uang_diterima": 35_000,
        "items": [
            {"menu_id": menu_id, "jumlah": 2},
            {"menu_id": menu_id, "jumlah": 1},
        ],
    }
    headers = {**cashier_headers, "Idempotency-Key": "order-test-unique-key"}
    first = client.post("/api/v1/orders", headers=headers, json=order_payload)
    assert first.status_code == 201
    body = first.json()
    assert body["total_harga"] == 30_000
    assert body["kembalian"] == 5_000
    assert len(body["items"]) == 1
    assert body["items"][0]["jumlah"] == 3

    retry = client.post("/api/v1/orders", headers=headers, json=order_payload)
    assert retry.status_code == 200
    assert retry.json()["order_id"] == body["order_id"]
    assert client.get("/api/v1/menus", headers=owner_headers).json()[0]["stok"] == 2

    changed_payload = {
        **order_payload,
        "uang_diterima": 40_000,
    }
    conflict = client.post("/api/v1/orders", headers=headers, json=changed_payload)
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"
    report_day = datetime.now(ZoneInfo("Asia/Jakarta")).date().isoformat()
    report = client.get(
        f"/api/v1/reports/daily?tanggal={report_day}",
        headers=owner_headers,
    )
    assert report.status_code == 200
    assert report.json()["jumlah_transaksi_lunas"] == 1
    assert report.json()["total_omzet"] == 30_000


def test_qris_and_insufficient_stock_leave_consistent_state(client):
    owner_headers = _login(client, "owner-test", "owner-password-test")
    cashier_headers = _login(client, "cashier-test", "cashier-password-test")
    menu = client.post(
        "/api/v1/menus",
        headers=owner_headers,
        json={"nama": "Es Teh", "kategori": "Minuman", "harga": 5_000},
    ).json()
    client.patch(
        f"/api/v1/menus/{menu['id']}/stock",
        headers=owner_headers,
        json={"stok": 1},
    )
    qris = client.post(
        "/api/v1/orders",
        headers={**cashier_headers, "Idempotency-Key": "qris-test-key-unique"},
        json={
            "metode_bayar": "QRIS",
            "konfirmasi_qris_manual": True,
            "items": [{"menu_id": menu["id"], "jumlah": 1}],
        },
    )
    assert qris.status_code == 201
    assert qris.json()["uang_diterima"] is None
    assert qris.json()["kembalian"] == 0

    insufficient = client.post(
        "/api/v1/orders",
        headers={**cashier_headers, "Idempotency-Key": "stock-test-key-unique"},
        json={
            "metode_bayar": "TUNAI",
            "uang_diterima": 10_000,
            "items": [{"menu_id": menu["id"], "jumlah": 1}],
        },
    )
    assert insufficient.status_code == 409
    assert insufficient.json()["code"] == "INSUFFICIENT_STOCK"
    assert client.get("/api/v1/menus", headers=owner_headers).json()[0]["stok"] == 0


def test_order_with_one_unavailable_item_does_not_change_other_stock(client):
    owner_headers = _login(client, "owner-test", "owner-password-test")
    cashier_headers = _login(client, "cashier-test", "cashier-password-test")
    first = client.post(
        "/api/v1/menus",
        headers=owner_headers,
        json={"nama": "Menu tersedia", "kategori": "Makanan", "harga": 4_000},
    ).json()
    second = client.post(
        "/api/v1/menus",
        headers=owner_headers,
        json={"nama": "Menu kosong", "kategori": "Minuman", "harga": 3_000},
    ).json()
    client.patch(
        f"/api/v1/menus/{first['id']}/stock",
        headers=owner_headers,
        json={"stok": 4},
    )

    failed = client.post(
        "/api/v1/orders",
        headers={**cashier_headers, "Idempotency-Key": "rollback-test-key-unique"},
        json={
            "metode_bayar": "TUNAI",
            "uang_diterima": 20_000,
            "items": [
                {"menu_id": first["id"], "jumlah": 2},
                {"menu_id": second["id"], "jumlah": 1},
            ],
        },
    )
    assert failed.status_code == 409
    menus = {menu["id"]: menu for menu in client.get("/api/v1/menus", headers=owner_headers).json()}
    assert menus[first["id"]]["stok"] == 4
    assert menus[second["id"]]["stok"] == 0


def test_concurrent_orders_cannot_sell_the_last_unit_twice(client):
    owner_headers = _login(client, "owner-test", "owner-password-test")
    menu = client.post(
        "/api/v1/menus",
        headers=owner_headers,
        json={"nama": "Stok terakhir", "kategori": "Makanan", "harga": 7_000},
    ).json()
    client.patch(
        f"/api/v1/menus/{menu['id']}/stock",
        headers=owner_headers,
        json={"stok": 1},
    )
    database_url = os.environ["TEST_DATABASE_URL"]
    concurrent_engine = create_engine(database_url, pool_size=4)
    ConcurrentSession = sessionmaker(bind=concurrent_engine, expire_on_commit=False)
    gate = Barrier(2)

    def buy(key: str) -> int:
        with ConcurrentSession() as session:
            cashier = session.scalar(select(User).where(User.username == "cashier-test"))
            assert cashier is not None
            payload = OrderCreate(
                metode_bayar="TUNAI",
                uang_diterima=7_000,
                items=[{"menu_id": menu["id"], "jumlah": 1}],
            )
            gate.wait(timeout=10)
            try:
                order, created = create_order(session, cashier, key, payload)
                assert created
                return 201
            except ApiError as exc:
                return exc.status_code

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(buy, ["concurrent-key-one", "concurrent-key-two"]))
        assert sorted(results) == [201, 409]
        with ConcurrentSession() as session:
            persisted_menu = session.get(Menu, menu["id"])
            assert persisted_menu is not None
            assert persisted_menu.stok == 0
            order_count = session.scalar(
                select(func.count(Order.id))
                .join(OrderItem, OrderItem.order_id == Order.id)
                .where(OrderItem.menu_id == menu["id"])
            )
            assert order_count == 1
    finally:
        concurrent_engine.dispose()
