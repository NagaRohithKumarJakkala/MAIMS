import logging
from decimal import Decimal
from typing import TypeVar

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import Select, select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db, get_session_factory
from app.models import (
    Category,
    InventoryBalance,
    Product,
    StockMovement,
    Supplier,
    Warehouse,
)
from app.schemas import (
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
    InventoryBalanceRead,
    InventoryPolicyUpdate,
    MovementType,
    ProductCreate,
    ProductRead,
    ProductUpdate,
    StockMovementCreate,
    StockMovementRead,
    SupplierCreate,
    SupplierRead,
    SupplierUpdate,
    WarehouseCreate,
    WarehouseRead,
    WarehouseUpdate,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1")
ModelT = TypeVar("ModelT")
DB_SESSION = Depends(get_db)


def _not_found(resource: str) -> HTTPException:
    return HTTPException(status_code=404, detail=f"{resource} not found.")


def _commit_or_conflict(session: Session, conflict_detail: str) -> None:
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        logger.info("Database constraint conflict: %s", error.orig)
        raise HTTPException(status_code=409, detail=conflict_detail) from error


def _get_or_404(
    session: Session, model: type[ModelT], item_id: int, name: str
) -> ModelT:
    item = session.get(model, item_id)
    if item is None:
        raise _not_found(name)
    return item


def _list_items(
    session: Session,
    statement: Select[tuple[ModelT]],
    limit: int,
    offset: int,
) -> list[ModelT]:
    return list(session.scalars(statement.limit(limit).offset(offset)))


@router.get("/health")
def health_check() -> dict[str, str]:
    try:
        with get_session_factory()() as session:
            session.execute(text("SELECT 1"))
    except (RuntimeError, SQLAlchemyError) as error:
        logger.error("Database health check failed: %s", error)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unavailable.",
        ) from error
    return {"status": "ok", "database": "connected"}


@router.get("/categories", response_model=list[CategoryRead])
def list_categories(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = DB_SESSION,
) -> list[Category]:
    return _list_items(session, select(Category).order_by(Category.id), limit, offset)


@router.post(
    "/categories", response_model=CategoryRead, status_code=status.HTTP_201_CREATED
)
def create_category(data: CategoryCreate, session: Session = DB_SESSION) -> Category:
    category = Category(**data.model_dump())
    session.add(category)
    _commit_or_conflict(session, "A category with this name already exists.")
    session.refresh(category)
    return category


@router.get("/categories/{category_id}", response_model=CategoryRead)
def get_category(category_id: int, session: Session = DB_SESSION) -> Category:
    return _get_or_404(session, Category, category_id, "Category")


@router.patch("/categories/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    data: CategoryUpdate,
    session: Session = DB_SESSION,
) -> Category:
    category = _get_or_404(session, Category, category_id, "Category")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(category, field, value)
    _commit_or_conflict(session, "A category with this name already exists.")
    session.refresh(category)
    return category


@router.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, session: Session = DB_SESSION) -> None:
    category = _get_or_404(session, Category, category_id, "Category")
    session.delete(category)
    _commit_or_conflict(session, "The category could not be deleted.")


@router.get("/products", response_model=list[ProductRead])
def list_products(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = DB_SESSION,
) -> list[Product]:
    return _list_items(session, select(Product).order_by(Product.id), limit, offset)


@router.post(
    "/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED
)
def create_product(data: ProductCreate, session: Session = DB_SESSION) -> Product:
    product = Product(**data.model_dump())
    session.add(product)
    _commit_or_conflict(
        session, "The SKU is already in use or the category does not exist."
    )
    session.refresh(product)
    return product


@router.get("/products/{product_id}", response_model=ProductRead)
def get_product(product_id: int, session: Session = DB_SESSION) -> Product:
    return _get_or_404(session, Product, product_id, "Product")


@router.patch("/products/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int,
    data: ProductUpdate,
    session: Session = DB_SESSION,
) -> Product:
    product = _get_or_404(session, Product, product_id, "Product")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    _commit_or_conflict(
        session, "The SKU is already in use or the category does not exist."
    )
    session.refresh(product)
    return product


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, session: Session = DB_SESSION) -> None:
    product = _get_or_404(session, Product, product_id, "Product")
    session.delete(product)
    _commit_or_conflict(
        session, "The product is referenced by inventory or historical records."
    )


@router.get("/warehouses", response_model=list[WarehouseRead])
def list_warehouses(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = DB_SESSION,
) -> list[Warehouse]:
    return _list_items(session, select(Warehouse).order_by(Warehouse.id), limit, offset)


@router.post(
    "/warehouses", response_model=WarehouseRead, status_code=status.HTTP_201_CREATED
)
def create_warehouse(data: WarehouseCreate, session: Session = DB_SESSION) -> Warehouse:
    warehouse = Warehouse(**data.model_dump())
    session.add(warehouse)
    _commit_or_conflict(session, "A warehouse with this code already exists.")
    session.refresh(warehouse)
    return warehouse


@router.get("/warehouses/{warehouse_id}", response_model=WarehouseRead)
def get_warehouse(warehouse_id: int, session: Session = DB_SESSION) -> Warehouse:
    return _get_or_404(session, Warehouse, warehouse_id, "Warehouse")


@router.patch("/warehouses/{warehouse_id}", response_model=WarehouseRead)
def update_warehouse(
    warehouse_id: int,
    data: WarehouseUpdate,
    session: Session = DB_SESSION,
) -> Warehouse:
    warehouse = _get_or_404(session, Warehouse, warehouse_id, "Warehouse")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(warehouse, field, value)
    _commit_or_conflict(session, "A warehouse with this code already exists.")
    session.refresh(warehouse)
    return warehouse


@router.delete("/warehouses/{warehouse_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_warehouse(warehouse_id: int, session: Session = DB_SESSION) -> None:
    warehouse = _get_or_404(session, Warehouse, warehouse_id, "Warehouse")
    session.delete(warehouse)
    _commit_or_conflict(
        session, "The warehouse is referenced by inventory or stock history."
    )


@router.get("/suppliers", response_model=list[SupplierRead])
def list_suppliers(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = DB_SESSION,
) -> list[Supplier]:
    return _list_items(session, select(Supplier).order_by(Supplier.id), limit, offset)


@router.post(
    "/suppliers", response_model=SupplierRead, status_code=status.HTTP_201_CREATED
)
def create_supplier(data: SupplierCreate, session: Session = DB_SESSION) -> Supplier:
    supplier = Supplier(**data.model_dump())
    session.add(supplier)
    _commit_or_conflict(session, "A supplier with this code already exists.")
    session.refresh(supplier)
    return supplier


@router.get("/suppliers/{supplier_id}", response_model=SupplierRead)
def get_supplier(supplier_id: int, session: Session = DB_SESSION) -> Supplier:
    return _get_or_404(session, Supplier, supplier_id, "Supplier")


@router.patch("/suppliers/{supplier_id}", response_model=SupplierRead)
def update_supplier(
    supplier_id: int,
    data: SupplierUpdate,
    session: Session = DB_SESSION,
) -> Supplier:
    supplier = _get_or_404(session, Supplier, supplier_id, "Supplier")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(supplier, field, value)
    _commit_or_conflict(session, "A supplier with this code already exists.")
    session.refresh(supplier)
    return supplier


@router.delete("/suppliers/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier(supplier_id: int, session: Session = DB_SESSION) -> None:
    supplier = _get_or_404(session, Supplier, supplier_id, "Supplier")
    session.delete(supplier)
    _commit_or_conflict(
        session, "The supplier is referenced by supplier terms or purchase orders."
    )


@router.get("/inventory", response_model=list[InventoryBalanceRead])
def list_inventory(
    product_id: int | None = Query(default=None, gt=0),
    warehouse_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = DB_SESSION,
) -> list[InventoryBalance]:
    statement = select(InventoryBalance)
    if product_id is not None:
        statement = statement.where(InventoryBalance.product_id == product_id)
    if warehouse_id is not None:
        statement = statement.where(InventoryBalance.warehouse_id == warehouse_id)
    statement = statement.order_by(
        InventoryBalance.product_id, InventoryBalance.warehouse_id
    )
    return _list_items(session, statement, limit, offset)


@router.patch(
    "/inventory/{product_id}/{warehouse_id}",
    response_model=InventoryBalanceRead,
)
def update_inventory_policy(
    product_id: int,
    warehouse_id: int,
    data: InventoryPolicyUpdate,
    session: Session = DB_SESSION,
) -> InventoryBalance:
    changes = data.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(
            status_code=422, detail="Provide at least one policy field."
        )
    _get_or_404(session, Product, product_id, "Product")
    warehouse = _get_or_404(session, Warehouse, warehouse_id, "Warehouse")
    if not warehouse.is_active:
        raise HTTPException(status_code=409, detail="Warehouse is inactive.")

    insert_statement = pg_insert(InventoryBalance).values(
        product_id=product_id,
        warehouse_id=warehouse_id,
        **changes,
    )
    update_values = {**changes, "updated_at": text("now()")}
    statement = insert_statement.on_conflict_do_update(
        index_elements=[InventoryBalance.product_id, InventoryBalance.warehouse_id],
        set_=update_values,
    )
    session.execute(statement)
    _commit_or_conflict(session, "Inventory policy could not be updated.")
    return session.get(InventoryBalance, (product_id, warehouse_id))


def _movement_matches(existing: StockMovement, data: StockMovementCreate) -> bool:
    return (
        existing.product_id == data.product_id
        and existing.movement_type == data.movement_type.value
        and existing.source_warehouse_id == data.source_warehouse_id
        and existing.destination_warehouse_id == data.destination_warehouse_id
        and existing.quantity == data.quantity
        and existing.reason == data.reason
        and existing.actor_reference == data.actor_reference
    )


def _ensure_active_references(session: Session, data: StockMovementCreate) -> None:
    product = session.get(Product, data.product_id)
    if product is None or not product.is_active:
        raise _not_found("Active product")
    warehouse_ids = {
        warehouse_id
        for warehouse_id in (data.source_warehouse_id, data.destination_warehouse_id)
        if warehouse_id is not None
    }
    warehouses = session.scalars(
        select(Warehouse).where(
            Warehouse.id.in_(warehouse_ids), Warehouse.is_active.is_(True)
        )
    ).all()
    if len(warehouses) != len(warehouse_ids):
        raise _not_found("Active warehouse")


def _apply_stock_delta(
    balance: InventoryBalance, delta: Decimal, *, is_decrease: bool
) -> None:
    if is_decrease:
        available = balance.on_hand_quantity - balance.reserved_quantity
        if delta > available:
            raise HTTPException(
                status_code=409,
                detail="Movement exceeds available unreserved stock.",
            )
        balance.on_hand_quantity -= delta
    else:
        balance.on_hand_quantity += delta


@router.post(
    "/stock-movements",
    response_model=StockMovementRead,
    status_code=status.HTTP_201_CREATED,
)
def create_stock_movement(
    data: StockMovementCreate,
    response: Response,
    session: Session = DB_SESSION,
) -> StockMovement:
    if data.idempotency_key:
        existing = session.scalar(
            select(StockMovement).where(
                StockMovement.idempotency_key == data.idempotency_key
            )
        )
        if existing is not None:
            if not _movement_matches(existing, data):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key was already used for a different movement.",
                )
            response.status_code = status.HTTP_200_OK
            return existing

    _ensure_active_references(session, data)
    movement_type = data.movement_type
    source_id = data.source_warehouse_id
    destination_id = data.destination_warehouse_id

    balance_ids = sorted(
        {
            warehouse_id
            for warehouse_id in (source_id, destination_id)
            if warehouse_id is not None
        }
    )
    session.execute(
        pg_insert(InventoryBalance)
        .values(
            [
                {"product_id": data.product_id, "warehouse_id": warehouse_id}
                for warehouse_id in balance_ids
            ]
        )
        .on_conflict_do_nothing(
            index_elements=[
                InventoryBalance.product_id,
                InventoryBalance.warehouse_id,
            ]
        )
    )
    balances = session.scalars(
        select(InventoryBalance)
        .where(
            InventoryBalance.product_id == data.product_id,
            InventoryBalance.warehouse_id.in_(balance_ids),
        )
        .order_by(InventoryBalance.warehouse_id)
        .with_for_update()
    ).all()
    balances_by_warehouse = {balance.warehouse_id: balance for balance in balances}

    if movement_type in (MovementType.DISPATCH, MovementType.TRANSFER) or (
        movement_type == MovementType.ADJUSTMENT and source_id is not None
    ):
        source_balance = balances_by_warehouse[source_id]
        _apply_stock_delta(source_balance, data.quantity, is_decrease=True)

    if destination_id is not None:
        destination_balance = balances_by_warehouse[destination_id]
        _apply_stock_delta(destination_balance, data.quantity, is_decrease=False)

    movement = StockMovement(
        product_id=data.product_id,
        movement_type=movement_type.value,
        source_warehouse_id=source_id,
        destination_warehouse_id=destination_id,
        quantity=data.quantity,
        idempotency_key=data.idempotency_key,
        reason=data.reason,
        actor_reference=data.actor_reference,
    )
    session.add(movement)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if data.idempotency_key:
            existing = session.scalar(
                select(StockMovement).where(
                    StockMovement.idempotency_key == data.idempotency_key
                )
            )
            if existing is not None and _movement_matches(existing, data):
                response.status_code = status.HTTP_200_OK
                return existing
        logger.info("Stock movement constraint conflict: %s", error.orig)
        raise HTTPException(
            status_code=409,
            detail="Stock movement conflicts with current database state.",
        ) from error
    session.refresh(movement)
    return movement


@router.get("/stock-movements", response_model=list[StockMovementRead])
def list_stock_movements(
    product_id: int | None = Query(default=None, gt=0),
    warehouse_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = DB_SESSION,
) -> list[StockMovement]:
    statement = select(StockMovement)
    if product_id is not None:
        statement = statement.where(StockMovement.product_id == product_id)
    if warehouse_id is not None:
        statement = statement.where(
            (StockMovement.source_warehouse_id == warehouse_id)
            | (StockMovement.destination_warehouse_id == warehouse_id)
        )
    statement = statement.order_by(StockMovement.occurred_at.desc(), StockMovement.id)
    return _list_items(session, statement, limit, offset)
