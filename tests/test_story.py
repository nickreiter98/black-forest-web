"""The workshop-to-adopted story (issue #6): section order, navigation and names."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

PAGES = ["index.html", "de/index.html"]
SECTIONS = ["about", "services", "agencies", "experience", "expertise", "packages", "contact"]
NAV = {
    "index.html": ["About", "Services", "Agencies", "Experience", "Packages", "Contact"],
    "de/index.html": ["Über mich", "Leistungen", "Agenturen", "Erfahrung", "Pakete", "Kontakt"],
}
EMPLOYERS = ["Exxeta", "Machine Learning Reply", "Goldmarie", "Senacor"]


def _read(root: Path, page: str) -> str:
    return (root / page).read_text(encoding="utf-8")


def _section(text: str, ident: str) -> str:
    match = re.search(rf'<section[^>]*\bid="{ident}".*?</section>', text, re.S)
    assert match, f"no section {ident}"
    return match[0]


@pytest.mark.parametrize("page", PAGES)
def test_sections_are_in_story_order(site_root: Path, page: str) -> None:
    text = _read(site_root, page)
    opening = re.findall(r"<section\b[^>]*>", text)
    assert 'class="hero"' in opening[0]
    assert re.findall(r'\bid="([^"]+)"', " ".join(opening[1:])) == SECTIONS


@pytest.mark.parametrize("page", PAGES)
def test_nav_labels_and_targets(site_root: Path, page: str) -> None:
    match = re.search(r'<nav class="nav".*?</nav>', _read(site_root, page), re.S)
    assert match
    links = re.findall(r'<a href="#([^"]+)">([^<]+)</a>', match[0])
    assert [label for _, label in links] == NAV[page]
    assert [target for target, _ in links] == [s for s in SECTIONS if s != "expertise"]


@pytest.mark.parametrize("page", PAGES)
def test_employer_names_only_in_experience(site_root: Path, page: str) -> None:
    text = _read(site_root, page)
    experience = _section(text, "experience")
    for name in EMPLOYERS:
        assert name in experience
        assert name not in text.replace(experience, "")


@pytest.mark.parametrize("page", PAGES)
def test_step_package_and_tile_counts(site_root: Path, page: str) -> None:
    text = _read(site_root, page)
    assert _section(text, "services").count('class="card step"') == 4
    assert _section(text, "experience").count('class="card step"') == 5
    assert _section(text, "expertise").count('class="card pantry-item"') == 8
    packages = _section(text, "packages")
    assert packages.count("<article") == 3
    assert packages.count('<a href="#contact">') == 3


@pytest.mark.parametrize("page", PAGES)
def test_email_address_is_still_open(site_root: Path, page: str) -> None:
    contact = _section(_read(site_root, page), "contact")
    assert 'href="mailto:"' in contact
    assert "TODO" in contact
