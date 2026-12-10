"""Page Object for the Demo Shop login page."""

from __future__ import annotations

import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.logger import get_logger

logger = get_logger(__name__)


class LoginPage(BasePage):
    """Encapsulates interactions with /login."""

    USERNAME_INPUT = (By.CSS_SELECTOR, '[data-test="username"]')
    PASSWORD_INPUT = (By.CSS_SELECTOR, '[data-test="password"]')
    LOGIN_BUTTON = (By.CSS_SELECTOR, '[data-test="login-button"]')
    ERROR_MESSAGE = (By.CSS_SELECTOR, '[data-test="error-message"]')

    @allure.step("Open Login page")
    def load(self) -> "LoginPage":
        self.open("/login")
        return self

    @allure.step("Login as user: {username}")
    def login(self, username: str, password: str) -> None:
        logger.info("Submitting login form for username='%s'", username)
        self.type_text(self.USERNAME_INPUT, username)
        self.type_text(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)

    @allure.step("Read login error message")
    def get_error_message(self) -> str:
        message = self.get_text(self.ERROR_MESSAGE)
        logger.info("Displayed login error: %s", message)
        return message
