"""UI tests for Demo Shop Login page using Page Object Model."""

from __future__ import annotations

import os

import allure
import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.logger import get_logger

logger = get_logger(__name__)

DEMO_USER = os.getenv("QA_DEMO_USER", "standard_user")
DEMO_LOCKED_USER = os.getenv("QA_DEMO_LOCKED_USER", "locked_user")
DEMO_PASS = os.getenv("QA_DEMO_PASS", "secret_pass")


@allure.feature("UI Authentication")
@allure.story("Valid Login")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.ui
@pytest.mark.smoke
def test_login_valid_credentials_redirects_to_inventory(
    driver: WebDriver, base_url: str
) -> None:
    """Verify a standard user can log in via UI and reach the inventory page."""
    login_page = LoginPage(driver, base_url).load()
    login_page.login(DEMO_USER, DEMO_PASS)

    inventory_page = InventoryPage(driver, base_url)
    assert inventory_page.is_loaded()


@allure.feature("UI Authentication")
@allure.story("Invalid and Locked Login Scenarios")
@allure.severity(allure.severity_level.NORMAL)
@pytest.mark.ui
@pytest.mark.regression
@pytest.mark.parametrize(
    "username,password,expected_error",
    [
        (DEMO_USER, "wrong_pass_value", "Invalid username or password"),
        (DEMO_LOCKED_USER, DEMO_PASS, "User account is locked"),
        ("", DEMO_PASS, "Username and password are required"),
    ],
)
def test_login_invalid_or_locked_shows_error_message(
    driver: WebDriver,
    base_url: str,
    username: str,
    password: str,
    expected_error: str,
) -> None:
    """Verify appropriate error messages are shown on invalid, locked, or empty login."""
    login_page = LoginPage(driver, base_url).load()
    login_page.login(username, password)

    actual_error = login_page.get_error_message()
    logger.info("Verified login error message: '%s'", actual_error)
    assert expected_error in actual_error
