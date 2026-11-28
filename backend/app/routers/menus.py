from fastapi import APIRouter, Query, status

from app.dependencies.auth import CurrentUser, DBSession, OwnerUser
from app.core.errors import ApiError
from app.models import UserRole
from app.schemas.menu import MenuCreate, MenuRead, MenuUpdate, StockMovementRead, StockSetRequest
from app.services.menus import (
    create_menu,
    get_menu,
    list_menus,
    list_stock_movements,
    set_stock,
    update_menu,
)

router = APIRouter(prefix="/menus", tags=["menus"])


@router.get("", response_model=list[MenuRead])
def get_menus(
    user: CurrentUser,
    db: DBSession,
    include_inactive: bool = Query(default=False),
) -> list[MenuRead]:
    if include_inactive and user.peran != UserRole.PEMILIK:
        raise ApiError(403, "FORBIDDEN", "Hanya pemilik yang dapat melihat menu nonaktif")
    return [MenuRead.model_validate(menu) for menu in list_menus(db, include_inactive)]


@router.get("/{menu_id}", response_model=MenuRead)
def get_menu_by_id(menu_id: int, _: CurrentUser, db: DBSession) -> MenuRead:
    return MenuRead.model_validate(get_menu(db, menu_id))


@router.post("", response_model=MenuRead, status_code=status.HTTP_201_CREATED)
def post_menu(payload: MenuCreate, _: OwnerUser, db: DBSession) -> MenuRead:
    menu = create_menu(db, payload.model_dump())
    return MenuRead.model_validate(menu)


@router.patch("/{menu_id}", response_model=MenuRead)
def patch_menu(
    menu_id: int,
    payload: MenuUpdate,
    _: OwnerUser,
    db: DBSession,
) -> MenuRead:
    menu = update_menu(db, menu_id, payload.model_dump(exclude_unset=True))
    return MenuRead.model_validate(menu)


@router.patch("/{menu_id}/stock", response_model=MenuRead)
def patch_stock(
    menu_id: int,
    payload: StockSetRequest,
    owner: OwnerUser,
    db: DBSession,
) -> MenuRead:
    menu = set_stock(db, menu_id, payload.stok, owner, payload.catatan)
    return MenuRead.model_validate(menu)


@router.get("/{menu_id}/stock-movements", response_model=list[StockMovementRead])
def get_stock_movements(menu_id: int, _: OwnerUser, db: DBSession) -> list[StockMovementRead]:
    return [StockMovementRead.model_validate(row) for row in list_stock_movements(db, menu_id)]
