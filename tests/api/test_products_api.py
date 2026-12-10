"""API tests for /api/products endpoints."""

from __future__ import annotations

import allure
import pytest
import requests

from utils.logger import get_logger

logger = get_logger(__name__)


@allure.feature("Products API")
@allure.story("Catalog Listing and Filtering")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.api
@pytest.mark.smoke
def test_get_products_default_returns_full_catalog(
    api_session: requests.Session, base_url: str
) -> None:
    """Verify GET /api/products returns all catalog products with expected schema."""
    with allure.step("Send GET /api/products request"):
        logger.info("Requesting full product catalog")
        response = api_session.get(f"{base_url}/api/products", timeout=5)

    with allure.step("Validate status code, headers, and product fields"):
        assert response.status_code == 200
        assert "application/json" in response.headers["Content-Type"]
        items = response.json()
        assert len(items) == 4
        for item in items:
            assert {"id", "name", "category", "price", "stock"}.issubset(item.keys())
            assert item["price"] > 0


@allure.feature("Products API")
@allure.story("Category and Price Range Filtering")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "params,expected_count",
    [
        ({"category": "peripherals"}, 2),
        ({"category": "monitors"}, 1),
        ({"min_price": 45.0, "max_price": 120.0}, 2),
        ({"min_price": 250.0, "max_price": 250.0}, 1),
        ({"category": "nonexistent"}, 0),
    ],
)
def test_get_products_with_filters_returns_matching_items(
    api_session: requests.Session,
    base_url: str,
    params: dict,
    expected_count: int,
) -> None:
    """Verify filtering by category and inclusive price boundaries."""
    with allure.step(f"Query /api/products with params={params}"):
        logger.info("Filtering products with params=%s", params)
        response = api_session.get(f"{base_url}/api/products", params=params, timeout=5)

    with allure.step("Verify filtered product count"):
        assert response.status_code == 200
        data = response.json()
        assert len(data) == expected_count


@allure.feature("Products API")
@allure.story("Invalid Query Parameters & Missing Resource")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.api
@pytest.mark.regression
@pytest.mark.parametrize(
    "params",
    [
        {"min_price": -1},
        {"max_price": -5},
        {"min_price": 150, "max_price": 50},
    ],
)
def test_get_products_invalid_price_bounds_returns_400(
    api_session: requests.Session, base_url: str, params: dict
) -> None:
    """Verify invalid or inverted price filters return HTTP 400."""
    with allure.step(f"Send GET /api/products with invalid params={params}"):
        logger.info("Testing invalid price query params=%s", params)
        response = api_session.get(f"{base_url}/api/products", params=params, timeout=5)

    assert response.status_code == 400
    assert "detail" in response.json()


@allure.feature("Products API")
@allure.story("Single Product Lookup")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.api
def test_get_product_by_nonexistent_id_returns_404(
    api_session: requests.Session, base_url: str
) -> None:
    """Verify requesting a missing product ID returns HTTP 404."""
    with allure.step("Request non-existent product ID 9999"):
        logger.info("Requesting missing product_id=9999")
        response = api_session.get(f"{base_url}/api/products/9999", timeout=5)

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
