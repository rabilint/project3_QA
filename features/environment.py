"""Behave environment hooks for starting/stopping the local Demo Shop SUT."""

from __future__ import annotations

import socket
import threading

import requests
import uvicorn

from app.server import app
from utils.logger import get_logger

logger = get_logger(__name__)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def before_all(context) -> None:
    """Start Demo Shop FastAPI server once before all behave scenarios."""
    port = _find_free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    session = requests.Session()
    session.trust_env = False
    wait_event = threading.Event()
    for _ in range(50):
        try:
            resp = session.get(f"{base_url}/api/health", timeout=1)
            if resp.status_code == 200:
                break
        except requests.RequestException:
            pass
        wait_event.wait(0.1)
    else:
        session.close()
        raise RuntimeError(f"SUT failed to start on {base_url}")

    context.base_url = base_url
    context.session = session
    context._server = server
    context._thread = thread
    logger.info("Behave SUT started at %s", base_url)


def after_all(context) -> None:
    """Stop Demo Shop server and close HTTP session."""
    if hasattr(context, "session"):
        context.session.close()
    if hasattr(context, "_server"):
        context._server.should_exit = True
    if hasattr(context, "_thread"):
        context._thread.join(timeout=5)
    logger.info("Behave SUT stopped")
