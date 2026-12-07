import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.models import Base
from app.schemas import MovementType, StockMovementCreate


def test_core_tables_are_mapped() -> None:
    assert set(Base.metadata.tables) == {
        "categories",
        "products",
        "suppliers",
        "supplier_products",
        "warehouses",
        "inventory_balances",
        "purchase_orders",
        "purchase_order_lines",
        "purchase_order_approvals",
        "stock_movements",
        "audit_events",
    }


def test_openapi_exposes_first_backend_scope() -> None:
    paths = app.openapi()["paths"]
    assert "/api/v1/products" in paths
    assert "/api/v1/inventory" in paths
    assert "/api/v1/stock-movements" in paths
    assert "/api/v1/health" in paths


def test_stock_movement_requires_warehouses_matching_type() -> None:
    with pytest.raises(ValidationError):
        StockMovementCreate(
            product_id=1,
            movement_type=MovementType.TRANSFER,
            source_warehouse_id=1,
            destination_warehouse_id=1,
            quantity=1,
            actor_reference="test-user",
        )


def test_health_check_reports_missing_database_configuration(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)

    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 503
    assert response.json()["detail"] == "Database is unavailable."
