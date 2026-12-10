"""Behave step definitions for Demo Shop order and promo scenarios."""

from __future__ import annotations

from behave import given, then, when

from utils.logger import get_logger

logger = get_logger(__name__)


@given("the Demo Shop API is running")
def step_api_is_running(context) -> None:
    resp = context.session.get(f"{context.base_url}/api/health", timeout=5)
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    logger.info("Confirmed Demo Shop API health at %s", context.base_url)


@when('I submit an order for product {product_id:d} with quantity {quantity:d} and promo "{promo}"')
def step_submit_order(context, product_id: int, quantity: int, promo: str) -> None:
    promo_value = None if promo == "NONE" else promo
    payload = {
        "product_id": product_id,
        "quantity": quantity,
        "promo_code": promo_value,
    }
    logger.info("Submitting BDD order payload=%s", payload)
    context.response = context.session.post(
        f"{context.base_url}/api/orders",
        json=payload,
        timeout=5,
    )


@then("the response status code should be {expected_status:d}")
def step_verify_status(context, expected_status: int) -> None:
    actual = context.response.status_code
    logger.info("Verifying status code: expected=%s, actual=%s", expected_status, actual)
    assert actual == expected_status, f"Expected {expected_status}, got {actual}: {context.response.text}"


@then('the order total should match "{expected_total}"')
def step_verify_total(context, expected_total: str) -> None:
    if expected_total == "N/A":
        assert "detail" in context.response.json()
        return
    actual_total = context.response.json()["total"]
    assert actual_total == float(expected_total), (
        f"Expected total {expected_total}, got {actual_total}"
    )
