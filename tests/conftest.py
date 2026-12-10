"""Shared pytest fixtures for local FastAPI SUT, requests session, and Selenium WebDriver."""

from __future__ import annotations

from collections.abc import Generator
import os
import socket
import threading

import allure
import pytest
import requests
import uvicorn
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options

from app.server import app
from utils.logger import get_logger

logger = get_logger(__name__)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture(scope="session")
def base_url() -> Generator[str, None, None]:
    """Start the FastAPI Demo Shop SUT in a background thread for the test session."""
    port = _find_free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}"
    wait_event = threading.Event()
    health_session = requests.Session()
    health_session.trust_env = False
    for _ in range(50):
        try:
            resp = health_session.get(f"{url}/api/health", timeout=1)
            if resp.status_code == 200:
                break
        except requests.RequestException:
            pass
        wait_event.wait(0.1)
    else:
        health_session.close()
        raise RuntimeError(f"Demo Shop SUT failed to start on {url}")
    health_session.close()

    logger.info("Demo Shop SUT started at %s", url)
    yield url

    server.should_exit = True
    thread.join(timeout=5)
    logger.info("Demo Shop SUT stopped")


@pytest.fixture(scope="session")
def api_session() -> Generator[requests.Session, None, None]:
    """Provide a reusable requests.Session for API tests."""
    with requests.Session() as session:
        session.trust_env = False
        session.headers.update({"Accept": "application/json"})
        yield session


@pytest.fixture(scope="function")
def driver(request: pytest.FixtureRequest) -> Generator[webdriver.Chrome, None, None]:
    """Create an isolated headless Chrome WebDriver per UI test."""
    for var in ("NO_PROXY", "no_proxy"):
        existing = os.environ.get(var, "")
        parts = [p.strip() for p in existing.split(",") if p.strip()]
        for host in ("127.0.0.1", "localhost"):
            if host not in parts:
                parts.append(host)
        os.environ[var] = ",".join(parts)

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-proxy-server")
    options.add_argument("--window-size=1920,1080")

    web_driver = webdriver.Chrome(options=options)
    logger.info("Initialized headless Chrome WebDriver for %s", request.node.name)
    yield web_driver

    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed:
        try:
            png = web_driver.get_screenshot_as_png()
            allure.attach(
                png,
                name=f"failure_{request.node.name}",
                attachment_type=allure.attachment_type.PNG,
            )
            logger.error("Attached failure screenshot for %s", request.node.name)
        except (WebDriverException, OSError) as exc:  # pragma: no cover
            logger.warning("Failed to capture failure screenshot: %s", exc)

    web_driver.quit()
    logger.info("Closed Chrome WebDriver for %s", request.node.name)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Attach test phase outcome onto the pytest item for screenshot capture on failure."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
