"""Browser smoke tests: each page loads, runs without errors and stays on the site."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import pytest
from playwright.sync_api import Page

INTERNAL_SCHEMES = ("data:", "blob:")
PAGES = [
    "index.html",
    "imprint.html",
    "privacy.html",
    "de/index.html",
    "de/impressum.html",
    "de/datenschutz.html",
]


def _watch(page: Page, site_url: str) -> tuple[list[str], list[str]]:
    """Record console/page errors and requests that leave the local site."""
    errors: list[str] = []
    external: list[str] = []
    origin = urlparse(site_url).netloc

    def on_console(msg: Any) -> None:
        # Pages without an icon link make browsers request /favicon.ico and log a 404.
        # That is not a script error.
        if msg.type == "error" and "favicon.ico" not in str(msg.location.get("url", "")):
            errors.append(msg.text)

    def on_request(req: Any) -> None:
        url = str(req.url)
        if url.startswith(INTERNAL_SCHEMES):
            return
        if urlparse(url).netloc != origin:
            external.append(url)

    page.on("console", on_console)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", on_request)
    return errors, external


@pytest.mark.parametrize("page_name", PAGES)
def test_page_loads_without_errors_or_external_requests(
    page: Page, site_url: str, page_name: str
) -> None:
    errors, external = _watch(page, site_url)
    response = page.goto(f"{site_url}/{page_name}", wait_until="load")
    assert response is not None
    assert response.ok
    page.wait_for_timeout(500)
    assert errors == [], f"console/page errors on {page_name}: {errors}"
    assert external == [], f"requests left the site on {page_name}: {external}"


@pytest.mark.parametrize("page_name", PAGES)
def test_page_has_a_heading(page: Page, site_url: str, page_name: str) -> None:
    page.goto(f"{site_url}/{page_name}", wait_until="load")
    assert page.locator("h1, h2").count() >= 1
