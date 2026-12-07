from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None


class CategoryUpdate(BaseModel):
    name: str = Field(default=None, min_length=1, max_length=120)
    description: str | None = None


class CategoryRead(APIModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class WarehouseCreate(BaseModel):
    code: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=160)
    location: str | None = None
    is_active: bool = True


class WarehouseUpdate(BaseModel):
    code: str = Field(default=None, min_length=1, max_length=40)
    name: str = Field(default=None, min_length=1, max_length=160)
    location: str | None = None
    is_active: bool = None


class WarehouseRead(APIModel):
    id: int
    code: str
    name: str
    location: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    category_id: int | None = None
    unit: str = Field(min_length=1, max_length=40)
    unit_cost: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    selling_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    is_active: bool = True


class ProductUpdate(BaseModel):
    sku: str = Field(default=None, min_length=1, max_length=80)
    name: str = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    category_id: int | None = None
    unit: str = Field(default=None, min_length=1, max_length=40)
    unit_cost: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    selling_price: Decimal | None = Field(
        default=None, ge=0, max_digits=12, decimal_places=2
    )
    is_active: bool = None


class ProductRead(APIModel):
    id: int
    sku: str
    name: str
    description: str | None
    category_id: int | None
    unit: str
    unit_cost: Decimal | None
    selling_price: Decimal | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class SupplierCreate(BaseModel):
    code: str | None = Field(default=None, max_length=40)
    name: str = Field(min_length=1, max_length=200)
    contact_name: str | None = Field(default=None, max_length=160)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    reliability_score: Decimal | None = Field(
        default=None, ge=0, le=100, max_digits=5, decimal_places=2
    )
    is_active: bool = True


class SupplierUpdate(BaseModel):
    code: str | None = Field(default=None, max_length=40)
    name: str = Field(default=None, min_length=1, max_length=200)
    contact_name: str | None = Field(default=None, max_length=160)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=40)
    reliability_score: Decimal | None = Field(
        default=None, ge=0, le=100, max_digits=5, decimal_places=2
    )
    is_active: bool = None


class SupplierRead(APIModel):
    id: int
    code: str | None
    name: str
    contact_name: str | None
    email: str | None
    phone: str | None
    reliability_score: Decimal | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class InventoryBalanceRead(APIModel):
    product_id: int
    warehouse_id: int
    on_hand_quantity: Decimal
    reserved_quantity: Decimal
    reorder_point: Decimal
    safety_stock: Decimal
    updated_at: datetime


class InventoryPolicyUpdate(BaseModel):
    reorder_point: Decimal | None = Field(
        default=None, ge=0, max_digits=14, decimal_places=3
    )
    safety_stock: Decimal | None = Field(
        default=None, ge=0, max_digits=14, decimal_places=3
    )


class MovementType(StrEnum):
    RECEIPT = "receipt"
    DISPATCH = "dispatch"
    ADJUSTMENT = "adjustment"
    TRANSFER = "transfer"


class StockMovementCreate(BaseModel):
    product_id: int = Field(gt=0)
    movement_type: MovementType
    source_warehouse_id: int | None = Field(default=None, gt=0)
    destination_warehouse_id: int | None = Field(default=None, gt=0)
    quantity: Decimal = Field(gt=0, max_digits=14, decimal_places=3)
    idempotency_key: str | None = Field(default=None, max_length=160)
    reason: str | None = None
    actor_reference: str = Field(min_length=1, max_length=160)

    @model_validator(mode="after")
    def validate_warehouses(self) -> "StockMovementCreate":
        source = self.source_warehouse_id
        destination = self.destination_warehouse_id
        if self.movement_type == MovementType.RECEIPT:
            valid = source is None and destination is not None
        elif self.movement_type == MovementType.DISPATCH:
            valid = source is not None and destination is None
        elif self.movement_type == MovementType.ADJUSTMENT:
            valid = (source is None) != (destination is None)
        else:
            valid = (
                source is not None and destination is not None and source != destination
            )
        if not valid:
            raise ValueError("Warehouse fields do not match the movement type.")
        return self


class StockMovementRead(APIModel):
    id: int
    product_id: int
    movement_type: MovementType
    source_warehouse_id: int | None
    destination_warehouse_id: int | None
    quantity: Decimal
    idempotency_key: str | None
    reason: str | None
    actor_reference: str | None
    occurred_at: datetime
