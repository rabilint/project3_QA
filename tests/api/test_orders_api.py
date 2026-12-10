"""API tests for /api/orders designed using EP, BVA, and Decision Table techniques."""

from __future__ import annotations

import allure
import pytest
import requests

from utils.logger import get_logger

logger = get_logger(__name__)


@allure.feature("Orders API")
@allure.story("Order Creation with Quantity BVA and Promo Decision Table")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.api
@pytest.mark.smoke
@pytest.mark.parametrize(
    "product_id,quantity,promo_code,expected_status,expected_total",
    [
        # Valid quantity boundaries (min=1, max=99) without promo
        (3, 1, None, 201, 30.0),
        (3, 99, None, 201, 2970.0),
        # Promo SAVE10 (10% off regardless of subtotal)
        (2, 2, "SAVE10", 201, 81.0),
        # Promo SAVE20 (20% off only when subtotal >= 100.00)
        (1, 1, "SAVE20", 201, 96.0),
        (3, 3, "SAVE20", 400, None),  # subtotal 90 < 100 -> rejected
        # Invalid promo code
        (1, 1, "EXPIRED50", 400, None),
        # Quantity BVA outside [1, 99]
        (1, 0, None, 422, None),
        (1, 100, None, 422, None),
        # Non-existent product
        (999, 1, None, 404, None),
    ],
)
def test_create_order_quantity_and_promo_rules(
    api_session: requests.Session,
    base_url: str,
    product_id: int,
    quantity: int,
    promo_code: str | None,
    expected_status: int,
    expected_total: float | None,
) -> None:
    """Verify order creation across EP, BVA quantity bounds, and promo code decision rules."""
    payload = {"product_id": product_id, "quantity": quantity, "promo_code": promo_code}

    with allure.step(f"POST /api/orders with payload={payload}"):
        logger.info("Creating order with payload=%s", payload)
        response = api_session.post(f"{base_url}/api/orders", json=payload, timeout=5)

    with allure.step(f"Assert status={expected_status} and business total"):
        assert response.status_code == expected_status
        body = response.json()
        if expected_status == 201:
            assert body["status"] == "created"
            assert body["order_id"].startswith("ORD-")
            assert body["total"] == expected_total
        else:
            assert "detail" in body
