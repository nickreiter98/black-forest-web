#!/usr/bin/env python3
"""Checks the site before publishing.

- local href/src targets exist
- no external resources loaded (links with <a> are allowed)
- no employer or client names, no private contact details
- lists every open TODO
Run: python3 check.py   (exit 1 on any failure)
"""

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
FILES = sorted(list(ROOT.glob("*.html")) + list((ROOT / "de").glob("*.html")))
CSS = [ROOT / "css" / "style.css"]
JS = [ROOT / "js" / "scenes.js"]

# Names and details that must never appear on the public site.
FORBIDDEN = [
    r"Exxeta",
    r"Reply",
    r"Goldmarie",
    r"50Hertz",
    r"Accenture",
    r"Senacor",
    r"Karlsruhe",
    r"\bKIT\b",
    r"Friedenstra",
    r"\+49",
    r"\+4917",
    r"17655",
    r"Datamonkeys",
    r"Ventury",
    r"Mistral",
    r"Enpal",
    r"ML6",
    r"nick\.reiter@hotmail",
    r"Machine Learning",
]

failures = []


def fail(msg):
    failures.append(msg)


REF_RE = re.compile(r'(href|src)\s*=\s*"([^"]*)"')

for f in FILES:
    text = f.read_text(encoding="utf-8")
    rel = f.relative_to(ROOT)

    for m in REF_RE.finditer(text):
        attr, target = m.group(1), m.group(2)
        if not target or target.startswith(("#", "mailto:", "data:")):
            continue
        if target.startswith(("http://", "https://")):
            # external links are allowed only as <a href>
            tag_start = text.rfind("<", 0, m.start())
            if not text[tag_start : tag_start + 2].lower() == "<a":
                fail(f"{rel}: external {attr} loaded: {target}")
            continue
        path = target.split("#")[0].split("?")[0]
        if path and not (f.parent / path).exists():
            fail(f"{rel}: broken {attr}: {target}")

    external_asset = r"<script[^>]+src=\"https?:|<link[^>]+href=\"https?:"
    if re.search(external_asset, text):
        fail(f"{rel}: external script or stylesheet")

    for pat in FORBIDDEN:
        for m in re.finditer(pat, text):
            line = text.count("\n", 0, m.start()) + 1
            fail(f"{rel}:{line}: forbidden text matches '{pat}'")

for p in CSS + JS:
    t = p.read_text(encoding="utf-8")
    if re.search(r"url\(\s*['\"]?https?:", t) or re.search(r"@import\s+url\(\s*['\"]?https?:", t):
        fail(f"{p.relative_to(ROOT)}: external url() in CSS")
    for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)", t):
        target = m.group(1)
        if target.startswith(("data:", "http")):
            continue
        if not (p.parent / target).resolve().exists():
            fail(f"{p.relative_to(ROOT)}: broken url(): {target}")

todos = []
for f in FILES + CSS:
    for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if "TODO" in line:
            todos.append(f"{f.relative_to(ROOT)}:{i}: {line.strip()[:110]}")

if failures:
    print("FAILURES:")
    for x in failures:
        print("  -", x)
else:
    print("OK: no broken links, no external loads, no forbidden names.")

print(f"\nOpen TODOs ({len(todos)}):")
for t in todos:
    print("  -", t)

sys.exit(1 if failures else 0)
