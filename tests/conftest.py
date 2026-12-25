"""Shared fixtures: serve the site from the repo root on a free localhost port."""

from __future__ import annotations

import functools
import http.server
import os
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


@pytest.fixture(scope="session")
def site_root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def site_url(site_root: Path) -> Iterator[str]:
    handler = functools.partial(_QuietHandler, directory=str(site_root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict[str, Any]) -> dict[str, Any]:
    # On the Pi, BFQ_CHROMIUM points at the system Chromium. CI leaves it unset and
    # uses the Playwright-managed browser installed by `playwright install`.
    chromium = os.environ.get("BFQ_CHROMIUM")
    if chromium:
        return {**browser_type_launch_args, "executable_path": chromium}
    return browser_type_launch_args
