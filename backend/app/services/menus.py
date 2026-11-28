from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ApiError
from app.models import Menu, MenuCategory, StockMovement, StockMovementType, User


def normalize_menu_name(name: str) -> str:
    return " ".join(name.split())


def list_menus(db: Session, include_inactive: bool) -> list[Menu]:
    query = select(Menu).order_by(Menu.id)
    if not include_inactive:
        query = query.where(Menu.aktif.is_(True))
    return list(db.scalars(query))


def get_menu(db: Session, menu_id: int) -> Menu:
    menu = db.get(Menu, menu_id)
    if menu is None:
        raise ApiError(404, "MENU_NOT_FOUND", "Menu tidak ditemukan")
    return menu


def create_menu(db: Session, values: dict[str, object]) -> Menu:
    category = _category(str(values["kategori"]))
    menu = Menu(
        nama=normalize_menu_name(str(values["nama"])),
        kategori=category,
        harga=int(values["harga"]),
        stok=0,
        aktif=True,
    )
    db.add(menu)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "MENU_NAME_EXISTS", "Nama menu sudah digunakan") from None
    db.refresh(menu)
    return menu


def update_menu(db: Session, menu_id: int, values: dict[str, object]) -> Menu:
    menu = get_menu(db, menu_id)
    if "nama" in values and values["nama"] is not None:
        menu.nama = normalize_menu_name(str(values["nama"]))
    if "kategori" in values and values["kategori"] is not None:
        menu.kategori = _category(str(values["kategori"]))
    for field in ("harga", "aktif"):
        if field in values and values[field] is not None:
            setattr(menu, field, values[field])
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "MENU_NAME_EXISTS", "Nama menu sudah digunakan") from None
    db.refresh(menu)
    return menu


def set_stock(db: Session, menu_id: int, target: int, actor: User, note: str | None) -> Menu:
    menu = db.scalar(select(Menu).where(Menu.id == menu_id).with_for_update())
    if menu is None:
        raise ApiError(404, "MENU_NOT_FOUND", "Menu tidak ditemukan")
    before = menu.stok
    menu.stok = target
    db.add(
        StockMovement(
            menu_id=menu.id,
            user_id=actor.id,
            jenis=StockMovementType.OPENING_SET,
            perubahan=target - before,
            stok_sebelum=before,
            stok_sesudah=target,
            catatan=note,
        )
    )
    db.commit()
    db.refresh(menu)
    return menu


def list_stock_movements(db: Session, menu_id: int) -> list[StockMovement]:
    if db.scalar(select(Menu.id).where(Menu.id == menu_id)) is None:
        raise ApiError(404, "MENU_NOT_FOUND", "Menu tidak ditemukan")
    return list(
        db.scalars(
            select(StockMovement)
            .where(StockMovement.menu_id == menu_id)
            .order_by(StockMovement.dibuat_pada.desc(), StockMovement.id.desc())
        )
    )


def _category(value: str) -> MenuCategory:
    try:
        return MenuCategory(value)
    except ValueError:
        raise ApiError(422, "INVALID_CATEGORY", "Kategori harus Makanan atau Minuman") from None
