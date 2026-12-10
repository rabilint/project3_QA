"""Page Object for the Demo Shop inventory page."""

from __future__ import annotations

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage
from utils.logger import get_logger

logger = get_logger(__name__)


class InventoryPage(BasePage):
    """Encapsulates interactions with /inventory."""

    TITLE = (By.CSS_SELECTOR, '[data-test="inventory-title"]')
    INVENTORY_ITEMS = (By.CSS_SELECTOR, '[data-test="inventory-item"]')
    ITEM_PRICES = (By.CSS_SELECTOR, '[data-test="item-price"]')
    CART_BADGE = (By.CSS_SELECTOR, '[data-test="cart-badge"]')
    SORT_SELECT = (By.CSS_SELECTOR, '[data-test="sort-select"]')

    @allure.step("Open Inventory page")
    def load(self) -> "InventoryPage":
        self.open("/inventory")
        self.find_all_visible(self.INVENTORY_ITEMS)
        return self

    @allure.step("Wait until Inventory page is loaded")
    def is_loaded(self) -> bool:
        self.wait_for_url_contains("/inventory")
        title = self.get_text(self.TITLE)
        self.find_all_visible(self.INVENTORY_ITEMS)
        logger.info("Inventory page loaded with title='%s'", title)
        return title == "Products"

    @allure.step("Add product ID {product_id} to cart")
    def add_product_to_cart(self, product_id: int) -> None:
        logger.info("Adding product_id=%s to cart", product_id)
        locator = (By.CSS_SELECTOR, f'[data-test="add-to-cart-{product_id}"]')
        self.click(locator)

    @allure.step("Remove product ID {product_id} from cart")
    def remove_product_from_cart(self, product_id: int) -> None:
        logger.info("Removing product_id=%s from cart", product_id)
        locator = (By.CSS_SELECTOR, f'[data-test="remove-{product_id}"]')
        self.click(locator)

    @allure.step("Get cart badge count")
    def get_cart_count(self) -> int:
        count = int(self.get_text(self.CART_BADGE))
        logger.info("Current cart badge count: %s", count)
        return count

    @allure.step("Sort inventory by option: {value}")
    def sort_by(self, value: str) -> None:
        logger.info("Sorting inventory with option='%s'", value)
        select_el = self.find_visible(self.SORT_SELECT)
        Select(select_el).select_by_value(value)

    @allure.step("Collect displayed item prices")
    def get_item_prices(self) -> list[float]:
        elements = self.find_all_visible(self.ITEM_PRICES)
        prices = [float(el.get_attribute("data-price") or "0") for el in elements]
        logger.info("Displayed prices: %s", prices)
        return prices
