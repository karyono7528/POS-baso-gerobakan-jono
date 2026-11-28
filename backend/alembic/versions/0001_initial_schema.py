"""Create POS users, menus, orders, items, and stock audit tables."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("peran", sa.String(length=20), nullable=False),
        sa.Column("aktif", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("peran IN ('PEMILIK', 'KASIR')", name="ck_users_peran_valid"),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("username", name="uq_users_username"),
    )
    op.create_table(
        "menus",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("nama", sa.String(length=100), nullable=False),
        sa.Column("kategori", sa.String(length=30), nullable=False),
        sa.Column("harga", sa.Integer(), nullable=False),
        sa.Column("stok", sa.Integer(), server_default="0", nullable=False),
        sa.Column("aktif", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("diperbarui_pada", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("harga >= 0", name="ck_menus_harga_nonnegative"),
        sa.CheckConstraint("stok >= 0", name="ck_menus_stok_nonnegative"),
        sa.CheckConstraint("kategori IN ('Makanan', 'Minuman')", name="ck_menus_kategori_valid"),
        sa.PrimaryKeyConstraint("id", name="pk_menus"),
    )
    op.create_index(
        "uq_menus_normalized_nama",
        "menus",
        [
            sa.text(
                "lower(regexp_replace(btrim(nama), '[[:space:]]+', ' ', 'g'))"
            )
        ],
        unique=True,
    )
    op.create_table(
        "orders",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("nomor_transaksi", sa.String(length=40), nullable=False),
        sa.Column("kasir_id", sa.BigInteger(), nullable=False),
        sa.Column("nama_pelanggan", sa.String(length=100), nullable=False),
        sa.Column("metode_bayar", sa.String(length=20), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("total_harga", sa.Integer(), nullable=False),
        sa.Column("uang_diterima", sa.Integer(), nullable=True),
        sa.Column("kembalian", sa.Integer(), server_default="0", nullable=False),
        sa.Column("idempotency_key", sa.String(length=100), nullable=False),
        sa.Column("request_fingerprint", sa.String(length=64), nullable=False),
        sa.Column("waktu_transaksi", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("total_harga >= 0", name="ck_orders_total_nonnegative"),
        sa.CheckConstraint("kembalian >= 0", name="ck_orders_kembalian_nonnegative"),
        sa.CheckConstraint("metode_bayar IN ('TUNAI', 'QRIS')", name="ck_orders_metode_bayar_valid"),
        sa.CheckConstraint("status IN ('LUNAS', 'BATAL')", name="ck_orders_status_valid"),
        sa.CheckConstraint(
            "uang_diterima IS NULL OR uang_diterima >= 0",
            name="ck_orders_uang_diterima_nonnegative",
        ),
        sa.CheckConstraint(
            "(metode_bayar = 'TUNAI' AND uang_diterima IS NOT NULL AND uang_diterima >= total_harga) "
            "OR (metode_bayar = 'QRIS' AND uang_diterima IS NULL AND kembalian = 0)",
            name="ck_orders_payment_values_consistent",
        ),
        sa.ForeignKeyConstraint(["kasir_id"], ["users.id"], name="fk_orders_kasir_id_users"),
        sa.PrimaryKeyConstraint("id", name="pk_orders"),
        sa.UniqueConstraint("nomor_transaksi", name="uq_orders_nomor_transaksi"),
        sa.UniqueConstraint("idempotency_key", name="uq_orders_idempotency_key"),
    )
    op.create_index("ix_orders_waktu_transaksi", "orders", ["waktu_transaksi"])
    op.create_table(
        "order_items",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("order_id", sa.BigInteger(), nullable=False),
        sa.Column("menu_id", sa.BigInteger(), nullable=False),
        sa.Column("nama_menu_snapshot", sa.String(length=100), nullable=False),
        sa.Column("jumlah", sa.Integer(), nullable=False),
        sa.Column("harga_satuan", sa.Integer(), nullable=False),
        sa.Column("subtotal", sa.Integer(), nullable=False),
        sa.CheckConstraint("jumlah > 0", name="ck_order_items_jumlah_positive"),
        sa.CheckConstraint("harga_satuan >= 0", name="ck_order_items_harga_nonnegative"),
        sa.CheckConstraint("subtotal >= 0", name="ck_order_items_subtotal_nonnegative"),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], name="fk_order_items_order_id_orders"),
        sa.ForeignKeyConstraint(["menu_id"], ["menus.id"], name="fk_order_items_menu_id_menus"),
        sa.PrimaryKeyConstraint("id", name="pk_order_items"),
    )
    op.create_index("ix_order_items_order_id", "order_items", ["order_id"])
    op.create_index("ix_order_items_menu_id", "order_items", ["menu_id"])
    op.create_table(
        "stock_movements",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("menu_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("order_id", sa.BigInteger(), nullable=True),
        sa.Column("jenis", sa.String(length=20), nullable=False),
        sa.Column("perubahan", sa.Integer(), nullable=False),
        sa.Column("stok_sebelum", sa.Integer(), nullable=False),
        sa.Column("stok_sesudah", sa.Integer(), nullable=False),
        sa.Column("catatan", sa.Text(), nullable=True),
        sa.Column("dibuat_pada", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("stok_sebelum >= 0", name="ck_stock_movements_stok_sebelum_nonnegative"),
        sa.CheckConstraint("stok_sesudah >= 0", name="ck_stock_movements_stok_sesudah_nonnegative"),
        sa.CheckConstraint(
            "jenis IN ('OPENING_SET', 'SALE', 'ADJUSTMENT')",
            name="ck_stock_movements_jenis_valid",
        ),
        sa.CheckConstraint(
            "stok_sesudah = stok_sebelum + perubahan",
            name="ck_stock_movements_movement_consistent",
        ),
        sa.CheckConstraint(
            "(jenis = 'SALE' AND perubahan < 0 AND order_id IS NOT NULL) "
            "OR (jenis <> 'SALE' AND order_id IS NULL)",
            name="ck_stock_movements_sale_reference_consistent",
        ),
        sa.ForeignKeyConstraint(["menu_id"], ["menus.id"], name="fk_stock_movements_menu_id_menus"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_stock_movements_user_id_users"),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], name="fk_stock_movements_order_id_orders"),
        sa.PrimaryKeyConstraint("id", name="pk_stock_movements"),
    )
    op.create_index(
        "ix_stock_movements_menu_id_dibuat_pada",
        "stock_movements",
        ["menu_id", "dibuat_pada"],
    )
    op.create_index("ix_stock_movements_order_id", "stock_movements", ["order_id"])


def downgrade() -> None:
    op.drop_table("stock_movements")
    op.drop_index("ix_order_items_menu_id", table_name="order_items")
    op.drop_index("ix_order_items_order_id", table_name="order_items")
    op.drop_table("order_items")
    op.drop_index("ix_orders_waktu_transaksi", table_name="orders")
    op.drop_table("orders")
    op.drop_index("uq_menus_normalized_nama", table_name="menus")
    op.drop_table("menus")
    op.drop_table("users")
