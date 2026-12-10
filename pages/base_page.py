"""Base Page Object providing explicit wait wrappers and structured logging."""

from __future__ import annotations

import allure
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.logger import get_logger

logger = get_logger(__name__)


class BasePage:
    """Base class for all Page Objects."""

    def __init__(self, driver: WebDriver, base_url: str, timeout: int = 10) -> None:
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, timeout)

    @allure.step("Open path: {path}")
    def open(self, path: str) -> None:
        target = f"{self.base_url}{path}"
        logger.info("Navigating to %s", target)
        self.driver.get(target)

    def find_visible(self, locator: tuple[str, str]) -> WebElement:
        logger.debug("Waiting for visible element: %s", locator)
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all_visible(self, locator: tuple[str, str]) -> list[WebElement]:
        logger.debug("Waiting for all visible elements: %s", locator)
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def click(self, locator: tuple[str, str]) -> None:
        logger.debug("Clicking element: %s", locator)
        element = self.wait.until(EC.element_to_be_clickable(locator))
        element.click()

    def type_text(self, locator: tuple[str, str], text: str) -> None:
        logger.debug("Typing into element %s", locator)
        element = self.find_visible(locator)
        element.clear()
        if text:
            element.send_keys(text)

    def get_text(self, locator: tuple[str, str]) -> str:
        return self.find_visible(locator).text.strip()

    def wait_for_url_contains(self, fragment: str) -> bool:
        logger.debug("Waiting for URL to contain '%s'", fragment)
        return self.wait.until(EC.url_contains(fragment))
