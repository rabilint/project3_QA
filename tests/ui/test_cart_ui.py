"""UI tests for Demo Shop Inventory and Cart interactions using Page Object Model."""

from __future__ import annotations

import allure
import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from pages.inventory_page import InventoryPage
from utils.logger import get_logger

logger = get_logger(__name__)


@allure.feature("UI Shopping Cart")
@allure.story("Add and Remove Products")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.ui
@pytest.mark.smoke
def test_cart_add_and_remove_updates_badge_count(
    driver: WebDriver, base_url: str
) -> None:
    """Verify adding two products increments cart badge and removing one decrements it."""
    inventory_page = InventoryPage(driver, base_url).load()

    inventory_page.add_product_to_cart(1)
    inventory_page.add_product_to_cart(2)
    assert inventory_page.get_cart_count() == 2

    inventory_page.remove_product_from_cart(1)
    assert inventory_page.get_cart_count() == 1
    logger.info("Verified cart badge add/remove behavior")


@allure.feature("UI Catalog Sorting")
@allure.story("Sort Products by Price")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "sort_option,is_ascending",
    [
        ("price_asc", True),
        ("price_desc", False),
    ],
)
def test_inventory_sort_by_price_orders_items_correctly(
    driver: WebDriver, base_url: str, sort_option: str, is_ascending: bool
) -> None:
    """Verify sorting dropdown reorders product prices in ascending or descending order."""
    inventory_page = InventoryPage(driver, base_url).load()
    inventory_page.sort_by(sort_option)

    prices = inventory_page.get_item_prices()
    expected = sorted(prices, reverse=not is_ascending)
    assert prices == expected
