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


# ---------- pixel scenes (issue #4): more detail, same viewBox, same palette ----------

# viewBox -> (name, preserveAspectRatio, element count before issue #4)
SCENES: dict[str, tuple[str, str | None, int]] = {
    "0 0 1440 560": ("hero", "xMidYMax slice", 34),
    "0 0 600 400": ("farmhouse", None, 14),
    "0 0 1440 300": ("contact", "xMidYMax slice", 7),
}
# Every colour used on the site before issue #4 (index.html and style.css).
PALETTE = {
    "#0f2418",
    "#1a1a14",
    "#1f4232",
    "#24513d",
    "#2a1c10",
    "#2c3e6b",
    "#2e5a48",
    "#3b2317",
    "#3f6b5c",
    "#6b3d24",
    "#6b4423",
    "#7a1f2b",
    "#8a5a2b",
    "#b3122d",
    "#bfe0d6",
    "#dfe9e4",
    "#e03a3a",
    "#f2b84b",
    "#f2c9a0",
    "#f3e6c4",
    "#f6d38a",
    "#fbf4e4",
    "#fff3c4",
    "#fff8e8",
}
# aria-label, role and aria-hidden attributes in index.html, in document order.
ARIA_ATTRS = [
    'aria-hidden="true"',
    'aria-label="Nick Reiter, home"',
    'aria-hidden="true"',
    'aria-label="Main"',
    'aria-label="Language"',
    'aria-hidden="true"',
    'role="img"',
    'aria-label="A farmhouse window looking out on the forest"',
    'aria-hidden="true"',
    'aria-hidden="true"',
    'aria-hidden="true"',
    'role="list"',
    'role="listitem"',
    'role="listitem"',
    'role="listitem"',
    'role="listitem"',
    'role="listitem"',
    'aria-hidden="true"',
    'aria-hidden="true"',
]
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


class _Scene:
    def __init__(self, par: str | None) -> None:
        self.par = par
        self.elements = 0
        self.colours: set[str] = set()


class _SceneCollector(HTMLParser):
    """Counts the drawn elements and colours inside each scene SVG (no nested svg in scenes)."""

    def __init__(self) -> None:
        super().__init__()
        self.scenes: dict[str, _Scene] = {}
        self._open: _Scene | None = None
        self._name: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        if tag == "svg" and a.get("viewbox") in SCENES:
            self._name, _, _ = SCENES[a["viewbox"]]
            self._open = self.scenes[self._name] = _Scene(a.get("preserveaspectratio"))
            return
        if self._open is None:
            return
        self._open.elements += 1
        for key in ("fill", "stroke", "color", "stop-color"):
            if key in a:
                self._open.colours.add(a[key].lower())

    def handle_endtag(self, tag: str) -> None:
        if tag == "svg":
            self._open = None


def _scenes(root: Path) -> dict[str, _Scene]:
    collector = _SceneCollector()
    collector.feed((root / "index.html").read_text(encoding="utf-8"))
    return collector.scenes


def test_scenes_are_all_present(site_root: Path) -> None:
    scenes = _scenes(site_root)
    assert sorted(scenes) == sorted(name for name, _, _ in SCENES.values())


def test_scene_viewbox_and_aspect_ratio_unchanged(site_root: Path) -> None:
    scenes = _scenes(site_root)
    for name, par, _ in SCENES.values():
        assert scenes[name].par == par, f"{name} preserveAspectRatio changed"


def test_scenes_have_more_detail_than_before(site_root: Path) -> None:
    scenes = _scenes(site_root)
    for name, _, before in SCENES.values():
        assert scenes[name].elements > before * 1.5, (
            f"{name} has {scenes[name].elements} elements, was {before}"
        )


def test_scene_colours_come_from_existing_palette(site_root: Path) -> None:
    scenes = _scenes(site_root)
    for name, _, _ in SCENES.values():
        extra = scenes[name].colours - PALETTE
        assert extra == set(), f"{name} uses colours outside the palette: {sorted(extra)}"


def test_no_new_colours_in_page_or_stylesheet(site_root: Path) -> None:
    html = (site_root / "index.html").read_text(encoding="utf-8")
    css = (site_root / "css" / "style.css").read_text(encoding="utf-8")
    for text, label in ((html, "index.html"), (css, "style.css")):
        extra = {c.lower() for c in HEX.findall(text)} - PALETTE
        assert extra == set(), f"{label} uses colours outside the palette: {sorted(extra)}"


def test_aria_and_role_attributes_unchanged(site_root: Path) -> None:
    text = (site_root / "index.html").read_text(encoding="utf-8")
    found = re.findall(r'(?:aria-label|role|aria-hidden)="[^"]*"', text)
    assert found == ARIA_ATTRS


def test_scene_animation_hooks_kept(site_root: Path) -> None:
    text = (site_root / "index.html").read_text(encoding="utf-8")
    assert 'class="fog"' in text
    assert 'class="fog slow"' in text
    assert text.count('class="firefly"') == 5
