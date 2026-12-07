from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    PrimaryKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class Category(TimestampMixin, Base):
    __tablename__ = "categories"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_categories"),
        UniqueConstraint("name", name="uq_categories_name"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)


class Warehouse(TimestampMixin, Base):
    __tablename__ = "warehouses"
    __table_args__ = (
        PrimaryKeyConstraint("id", name="pk_warehouses"),
        UniqueConstraint("code", name="uq_warehouses_code"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    location: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(
        Boolean, server_default=text("true"), nullable=False
    )


class Product(TimestampMixin, Base):
    __tablename__ = "products"
    __table_args__ = (
        Index("ix_products_category_id", "category_id"),
        PrimaryKeyConstraint("id", name="pk_products"),
        CheckConstraint(
            "unit_cost IS NULL OR unit_cost >= 0",
            name="ck_products_unit_cost_nonnegative",
        ),
        CheckConstraint(
            "selling_price IS NULL OR selling_price >= 0",
            name="ck_products_selling_price_nonnegative",
        ),
        UniqueConstraint("sku", name="uq_products_sku"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    sku: Mapped[str] = mapped_column(String(80), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    category_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "categories.id",
            ondelete="SET NULL",
            name="fk_products_category_id_categories",
        ),
    )
    unit: Mapped[str] = mapped_column(String(40), nullable=False)
    unit_cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    selling_price: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    is_active: Mapped[bool] = mapped_column(
        Boolean, server_default=text("true"), nullable=False
    )


class Supplier(TimestampMixin, Base):
    __tablename__ = "suppliers"
    __table_args__ = (
        CheckConstraint(
            "reliability_score IS NULL OR "
            "(reliability_score >= 0 AND reliability_score <= 100)",
            name="ck_suppliers_reliability_score_range",
        ),
        PrimaryKeyConstraint("id", name="pk_suppliers"),
        UniqueConstraint("code", name="uq_suppliers_code"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    code: Mapped[str | None] = mapped_column(String(40))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    contact_name: Mapped[str | None] = mapped_column(String(160))
    email: Mapped[str | None] = mapped_column(String(254))
    phone: Mapped[str | None] = mapped_column(String(40))
    reliability_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    is_active: Mapped[bool] = mapped_column(
        Boolean, server_default=text("true"), nullable=False
    )


class SupplierProduct(Base):
    __tablename__ = "supplier_products"
    __table_args__ = (
        Index("ix_supplier_products_product_id", "product_id"),
        CheckConstraint(
            "unit_price >= 0",
            name="ck_supplier_products_unit_price_nonnegative",
        ),
        PrimaryKeyConstraint("supplier_id", "product_id", name="pk_supplier_products"),
        CheckConstraint(
            "lead_time_days >= 0",
            name="ck_supplier_products_lead_time_nonnegative",
        ),
        CheckConstraint(
            "minimum_order_quantity >= 0",
            name="ck_supplier_products_minimum_order_nonnegative",
        ),
    )

    supplier_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "suppliers.id",
            ondelete="CASCADE",
            name="fk_supplier_products_supplier_id_suppliers",
        ),
        primary_key=True,
    )
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.id",
            ondelete="CASCADE",
            name="fk_supplier_products_product_id_products",
        ),
        primary_key=True,
    )
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    lead_time_days: Mapped[int] = mapped_column(nullable=False)
    minimum_order_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3), server_default=text("0"), nullable=False
    )
    supplier_sku: Mapped[str | None] = mapped_column(String(80))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class InventoryBalance(Base):
    __tablename__ = "inventory_balances"
    __table_args__ = (
        Index("ix_inventory_balances_warehouse_id", "warehouse_id"),
        PrimaryKeyConstraint(
            "product_id", "warehouse_id", name="pk_inventory_balances"
        ),
        CheckConstraint(
            "on_hand_quantity >= 0",
            name="ck_inventory_balances_on_hand_nonnegative",
        ),
        CheckConstraint(
            "reserved_quantity >= 0 AND reserved_quantity <= on_hand_quantity",
            name="ck_inventory_balances_reserved_within_on_hand",
        ),
        CheckConstraint(
            "reorder_point >= 0",
            name="ck_inventory_balances_reorder_point_nonnegative",
        ),
        CheckConstraint(
            "safety_stock >= 0",
            name="ck_inventory_balances_safety_stock_nonnegative",
        ),
    )

    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.id",
            ondelete="RESTRICT",
            name="fk_inventory_balances_product_id_products",
        ),
        primary_key=True,
    )
    warehouse_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "warehouses.id",
            ondelete="RESTRICT",
            name="fk_inventory_balances_warehouse_id_warehouses",
        ),
        primary_key=True,
    )
    on_hand_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3), server_default=text("0"), nullable=False
    )
    reserved_quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 3), server_default=text("0"), nullable=False
    )
    reorder_point: Mapped[Decimal] = mapped_column(
        Numeric(14, 3), server_default=text("0"), nullable=False
    )
    safety_stock: Mapped[Decimal] = mapped_column(
        Numeric(14, 3), server_default=text("0"), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class PurchaseOrder(TimestampMixin, Base):
    __tablename__ = "purchase_orders"
    __table_args__ = (
        Index("ix_purchase_orders_supplier_status", "supplier_id", "status"),
        PrimaryKeyConstraint("id", name="pk_purchase_orders"),
        CheckConstraint(
            "status IN ('draft', 'pending_approval', 'approved', 'submitted', "
            "'partially_received', 'received', 'cancelled')",
            name="ck_purchase_orders_status",
        ),
        UniqueConstraint("idempotency_key", name="uq_purchase_orders_idempotency"),
        UniqueConstraint("order_number", name="uq_purchase_orders_order_number"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    order_number: Mapped[str] = mapped_column(String(60), nullable=False)
    supplier_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "suppliers.id",
            ondelete="RESTRICT",
            name="fk_purchase_orders_supplier_id_suppliers",
        ),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(24), nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(160))
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    expected_delivery_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    notes: Mapped[str | None] = mapped_column(Text)


class PurchaseOrderLine(Base):
    __tablename__ = "purchase_order_lines"
    __table_args__ = (
        Index("ix_purchase_order_lines_product_id", "product_id"),
        PrimaryKeyConstraint("id", name="pk_purchase_order_lines"),
        CheckConstraint("quantity > 0", name="ck_purchase_order_lines_quantity"),
        CheckConstraint("unit_price >= 0", name="ck_purchase_order_lines_unit_price"),
        UniqueConstraint(
            "purchase_order_id",
            "product_id",
            name="uq_purchase_order_lines_order_product",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "purchase_orders.id",
            ondelete="CASCADE",
            name="fk_purchase_order_lines_purchase_order_id_purchase_orders",
        ),
        nullable=False,
    )
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.id",
            ondelete="RESTRICT",
            name="fk_purchase_order_lines_product_id_products",
        ),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(14, 3), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class PurchaseOrderApproval(Base):
    __tablename__ = "purchase_order_approvals"
    __table_args__ = (
        Index(
            "ix_purchase_order_approvals_order_decided",
            "purchase_order_id",
            "decided_at",
        ),
        PrimaryKeyConstraint("id", name="pk_purchase_order_approvals"),
        CheckConstraint(
            "decision IN ('approved', 'rejected')",
            name="ck_purchase_order_approvals_decision",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "purchase_orders.id",
            ondelete="CASCADE",
            name="fk_purchase_order_approvals_purchase_order_id_purchase_orders",
        ),
        nullable=False,
    )
    decision: Mapped[str] = mapped_column(String(16), nullable=False)
    approver_reference: Mapped[str] = mapped_column(String(160), nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = (
        Index("ix_stock_movements_product_occurred", "product_id", "occurred_at"),
        Index(
            "ix_stock_movements_source_occurred",
            "source_warehouse_id",
            "occurred_at",
        ),
        PrimaryKeyConstraint("id", name="pk_stock_movements"),
        Index(
            "ix_stock_movements_destination_occurred",
            "destination_warehouse_id",
            "occurred_at",
        ),
        CheckConstraint("quantity > 0", name="ck_stock_movements_quantity"),
        CheckConstraint(
            "(movement_type = 'receipt' AND source_warehouse_id IS NULL "
            "AND destination_warehouse_id IS NOT NULL) OR "
            "(movement_type = 'dispatch' AND source_warehouse_id IS NOT NULL "
            "AND destination_warehouse_id IS NULL) OR "
            "(movement_type = 'adjustment' AND "
            "((source_warehouse_id IS NULL AND destination_warehouse_id IS NOT NULL) "
            "OR (source_warehouse_id IS NOT NULL AND destination_warehouse_id IS NULL))) "
            "OR (movement_type = 'transfer' AND source_warehouse_id IS NOT NULL "
            "AND destination_warehouse_id IS NOT NULL "
            "AND source_warehouse_id <> destination_warehouse_id)",
            name="ck_stock_movements_type_warehouses",
        ),
        UniqueConstraint("idempotency_key", name="uq_stock_movements_idempotency"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey(
            "products.id",
            ondelete="RESTRICT",
            name="fk_stock_movements_product_id_products",
        ),
        nullable=False,
    )
    movement_type: Mapped[str] = mapped_column(String(16), nullable=False)
    source_warehouse_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "warehouses.id",
            ondelete="RESTRICT",
            name="fk_stock_movements_source_warehouse_id_warehouses",
        ),
    )
    destination_warehouse_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey(
            "warehouses.id",
            ondelete="RESTRICT",
            name="fk_stock_movements_destination_warehouse_id_warehouses",
        ),
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(14, 3), nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(160))
    reason: Mapped[str | None] = mapped_column(Text)
    actor_reference: Mapped[str | None] = mapped_column(String(160))
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (
        Index(
            "ix_audit_events_entity_occurred",
            "entity_type",
            "entity_id",
            "occurred_at",
        ),
        Index("ix_audit_events_request_reference", "request_reference"),
        PrimaryKeyConstraint("id", name="pk_audit_events"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    event_type: Mapped[str] = mapped_column(String(120), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(120), nullable=False)
    actor_type: Mapped[str] = mapped_column(String(40), nullable=False)
    actor_reference: Mapped[str | None] = mapped_column(String(160))
    request_reference: Mapped[str | None] = mapped_column(String(160))
    details: Mapped[dict] = mapped_column(
        JSONB, server_default=text("'{}'::jsonb"), nullable=False
    )
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
