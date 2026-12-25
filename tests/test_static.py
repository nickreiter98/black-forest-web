"""Static checks: no build step needed, so these read the HTML and CSS directly."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import pytest

PAGES = [
    "index.html",
    "imprint.html",
    "privacy.html",
    "de/index.html",
    "de/impressum.html",
    "de/datenschutz.html",
]
URL_IN_CSS = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")
EXTERNAL = ("http://", "https://", "//")


class _Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.resources: list[tuple[str, str]] = []  # (tag, url) the browser loads
        self.links: list[tuple[str, str]] = []  # (tag, url) navigation links
        self.ids: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"] or "")
        if tag == "script" and a.get("src"):
            self.resources.append((tag, a["src"] or ""))
        if tag == "img" and a.get("src"):
            self.resources.append((tag, a["src"] or ""))
        if tag == "link" and a.get("href"):
            self.resources.append((tag, a["href"] or ""))
        if tag == "a" and a.get("href"):
            self.links.append((tag, a["href"] or ""))


def _parse(root: Path, page: str) -> _Collector:
    collector = _Collector()
    collector.feed((root / page).read_text(encoding="utf-8"))
    return collector


def _is_external(url: str) -> bool:
    return url.startswith(EXTERNAL)


def _local_path(url: str) -> str:
    return urlparse(url).path


@pytest.mark.parametrize("page", PAGES)
def test_loaded_resources_are_local(site_root: Path, page: str) -> None:
    parsed = _parse(site_root, page)
    external = [url for _, url in parsed.resources if _is_external(url)]
    assert external == [], f"{page} loads external resources: {external}"


@pytest.mark.parametrize("page", PAGES)
def test_referenced_local_files_exist(site_root: Path, page: str) -> None:
    parsed = _parse(site_root, page)
    missing = [
        url
        for _, url in parsed.resources
        if not url.startswith("data:")
        and not _is_external(url)
        and not (site_root / page).parent.joinpath(_local_path(url)).resolve().is_file()
    ]
    assert missing == [], f"{page} references missing files: {missing}"


def test_stylesheet_has_no_external_or_missing_urls(site_root: Path) -> None:
    css = (site_root / "css" / "style.css").read_text(encoding="utf-8")
    refs = URL_IN_CSS.findall(css)
    external = [u for u in refs if _is_external(u)]
    missing = [
        u
        for u in refs
        if not u.startswith("data:")
        and not _is_external(u)
        and not (site_root / "css" / _local_path(u)).is_file()
    ]
    assert external == [], f"style.css loads external URLs: {external}"
    assert missing == [], f"style.css references missing files: {missing}"


@pytest.mark.parametrize("page", PAGES)
def test_ids_are_unique(site_root: Path, page: str) -> None:
    parsed = _parse(site_root, page)
    counts: dict[str, int] = {}
    for element_id in parsed.ids:
        counts[element_id] = counts.get(element_id, 0) + 1
    duplicates = sorted(i for i, n in counts.items() if n > 1)
    assert duplicates == [], f"{page} has duplicate ids: {duplicates}"


@pytest.mark.parametrize("page", PAGES)
def test_in_page_anchors_resolve(site_root: Path, page: str) -> None:
    parsed = _parse(site_root, page)
    ids = set(parsed.ids)
    broken = [
        url for _, url in parsed.links if url.startswith("#") and url != "#" and url[1:] not in ids
    ]
    assert broken == [], f"{page} has in-page links that point nowhere: {broken}"


@pytest.mark.parametrize("page", PAGES)
def test_page_declares_language_and_title(site_root: Path, page: str) -> None:
    text = (site_root / page).read_text(encoding="utf-8")
    assert re.search(r"<html[^>]*\blang=\"[a-z]{2}", text), f"{page} has no lang attribute"
    assert re.search(r"<title>\s*\S", text), f"{page} has no title"
