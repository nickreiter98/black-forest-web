# DRAFT — not yet approved, not yet created as a GitHub issue

Title: New story: freelance focus on AI engineering, forward-deployed engineering and workflow automation (services, EN/DE)

Status: DRAFT. Open questions Q1–Q4 must be answered by the owner before this becomes an issue. Copy in §7 is a proposal and must be confirmed string by string.

---

## Problem

Visitors who need an AI engineer, a forward-deployed engineer (FDE) or a workflow automation builder cannot see, on the first screen, that these three kinds of work are what the freelancer takes on. The current page describes a method (Listen, Prove, Build, Adopt) and packages, but not the three job types a client would search for. Evidence: owner's stated focus for freelance work; the existing services section does not name any of the three.

## Story

As a company looking for an AI engineering, forward-deployed engineering or workflow automation freelancer, I want to see the three job types on the first page with a short description and an example picture of how each one works, so that I can decide in under a minute whether to contact this person.

## Decisions

D1. A new section `focus` is inserted directly after `about` in both `index.html` and `de/index.html`. Reason: the three job types must be visible before the method (`services`) and the packages.
D2. Nav gets one new item after the existing first item: EN label "Focus", DE label "Schwerpunkte", target `#focus`. Reason: the nav is the only other way a visitor can reach the section, and `tests/test_story.py` requires every section except `expertise` to be in the nav.
D3. The section has three cards in a `grid-3` block. Each card has a picture (see §6), a heading, one sentence, and no price. Reason: the existing packages section already handles prices; this section only names the work.
D4. The example pictures are the three SVG files in `docs/freelance-focus/images/`. They are copied, unchanged, to `assets/img/` (the only folder the site serves). The copies keep the same file names. Reason: `docs/` is not served by the site, and `check.py` requires every `src` to exist locally.
D5. No external image, font or script is added. Reason: `check.py` forbids external loads.
D6. The existing `services`, `agencies`, `experience`, `expertise`, `packages` and `contact` sections keep their markup and copy. Reason: scope is one new section and its nav item.

## Open questions

Q1. Does the owner accept the German nav label "Schwerpunkte"? (Proposal: yes.)
Q2. Are the three card headings exactly "AI engineering", "Forward-deployed engineering" and "Workflow automation" in both languages, or does the owner want a different name (for example "FDE")? (Proposal: keep the full names; the abbreviation FDE appears in the sentence.)
Q3. Is the German copy in §7 accepted as written? The factory may not change wording.
Q4. Should the section heading state the freelance context explicitly (for example "freelance")? (Proposal: no, the three headings already say it.)

The story is ready to implement only when Q1–Q4 are answered. Until then this file stays a draft.

## Acceptance criteria

AC-1. Given a visitor opens `index.html` at any width, when the page loads, then the section with id `focus` is the second `<section>` element in document order, directly after the `about` section.
  check: test: tests/test_story.py::test_sections_are_in_story_order

AC-2. Given `index.html`, when the nav is read, then it contains the links in this order with these labels: "About", "Focus", "Services", "Agencies", "Experience", "Packages", "Contact", and the `focus` link targets `#focus`.
  check: test: tests/test_story.py::test_nav_labels_and_targets (the expected NAV lists must be updated to include "Focus" and "Schwerpunkte")

AC-3. Given `de/index.html`, when the nav is read, then the labels are "Über mich", "Schwerpunkte", "Leistungen", "Agenturen", "Erfahrung", "Pakete", "Kontakt" in that order.
  check: test: tests/test_story.py::test_nav_labels_and_targets

AC-4. Given the `focus` section in either language, when it is counted, then it contains exactly three elements with class `card` and each contains exactly one `<img>` element.
  check: test: tests/test_story.py::test_focus_cards_have_one_picture (new test, see §10)

AC-5. Given each `<img>` in the `focus` section, when its `src` is resolved against the page, then the file exists under `assets/img/` and its `alt` attribute equals the exact text in §7 for that language.
  check: test: tests/test_story.py::test_focus_pictures_exist_and_have_alt_text (new test)

AC-6. Given the EN and DE pages, when the `focus` section is compared, then the same three pictures appear in the same order.
  check: test: tests/test_story.py::test_focus_pictures_match_across_languages (new test)

AC-7. Given the whole site, when `check.py` runs, then it exits 0 and reports no broken `src`, no external load and no forbidden name.
  check: python3 check.py

AC-8. Given `index.html` at a 390 px wide viewport, when the page loads, then the page has no horizontal scroll (the `focus` pictures are no wider than their cards; `img { max-width: 100% }` already exists and the new pictures must not override it).
  check: test: tests/test_smoke.py::test_focus_fits_at_390px (new; `page.set_viewport_size({"width": 390, "height": 844})`, then assert `page.evaluate("document.documentElement.scrollWidth") <= 390`)

AC-9. Given the EN and DE pages, when the `focus` section is read, then every string in §7 appears exactly as written, character for character, including umlauts and the ASCII hyphen in "Forward-deployed engineering".
  check: test: tests/test_story.py::test_focus_copy_exact (new test; the test reads the strings from a list in the test file that equals §7)

AC-10. Given the existing tests, when they run after this change, then all previously passing tests still pass, except those whose expected lists were updated for AC-1 and AC-2.
  check: test: uv run pytest

## §7 Exact content

Section markup: see §8 (the factory copies the structure exactly and substitutes the DE strings for the DE page).

EN (index.html, section id `focus`):
- Section heading (h2, id `h-focus`): "Three kinds of work I take on"
- Card 1 picture alt: "Diagram: documents and tickets flow through retrieval and an LLM, with guardrails, an API and an evaluation harness that gates each release"
- Card 1 heading (h3): "AI engineering"
- Card 1 text: "Agents, retrieval-augmented LLM features and evaluation tests, so a drop in quality is caught before users see it."
- Card 2 picture alt: "Diagram: a loop of four stages inside the customer's team: shadow the work, build in their tools, measure on real cases, hand over and train"
- Card 2 heading (h3): "Forward-deployed engineering"
- Card 2 text: "I work inside your team for a fixed period. I learn the real process, build in your tools, and leave a team that runs it without me."
- Card 3 picture alt: "Diagram: a request from email or a form is extracted, checked for confidence, written to the business system, or sent to a human review first"
- Card 3 heading (h3): "Workflow automation"
- Card 3 text: "Emails, forms and documents become structured records in your systems, with a human approval step wherever the stakes are high."

DE (de/index.html, section id `focus`):
- Section heading (h2, id `h-focus`): "Drei Arten von Projekten, die ich übernehme"
- Card 1 picture alt: "Diagramm: Dokumente und Tickets laufen durch Retrieval und ein LLM, mit Guardrails, einer API und einem Evaluierungs-Harness, das jede Freigabe prüft"
- Card 1 heading (h3): "KI-Engineering"
- Card 1 text: "Agenten, retrieval-gestützte LLM-Funktionen und Evaluierungstests, damit ein Qualitätsabfall erkannt wird, bevor Nutzer ihn sehen."
- Card 2 picture alt: "Diagramm: ein Kreislauf aus vier Schritten im Team des Kunden: Arbeit beobachten, in dessen Werkzeugen bauen, an echten Fällen messen, übergeben und schulen"
- Card 2 heading (h3): "Forward-Deployed Engineering"
- Card 2 text: "Ein fester Zeitraum im Team des Kunden: den echten Ablauf verstehen, in den eigenen Werkzeugen bauen und ein Team hinterlassen, das es ohne mich betreibt."
- Card 3 picture alt: "Diagramm: eine Anfrage aus E-Mail oder Formular wird ausgelesen, auf Konfidenz geprüft und entweder ins Zielsystem geschrieben oder zuerst an eine menschliche Prüfung gegeben"
- Card 3 heading (h3): "Workflow-Automatisierung"
- Card 3 text: "E-Mails, Formulare und Dokumente werden in den Systemen zu strukturierten Datensätzen, mit menschlicher Freigabe, wo viel auf dem Spiel steht."

Tone note: this section does not address the reader directly (no "Sie", "Ihr" or "euer"), so the DE copy above stays neutral. The agencies section of the same page uses "euer" in one place; this section must not copy that.

## Files

- MODIFY `index.html`: insert the `focus` section (§8) between the closing `</section>` of `about` and the opening `<section ... id="services">`; add the nav link `<a href="#focus">Focus</a>` as the second item of `<nav class="nav">`.
- MODIFY `de/index.html`: same section in German (§7 DE) with the same structure; nav link `<a href="#focus">Schwerpunkte</a>` as the second item.
- ADD `assets/img/ai-engineering.svg`, `assets/img/forward-deployed.svg`, `assets/img/workflow-automation.svg`: byte-identical copies of the files in `docs/freelance-focus/images/`. Use `cp`, then `cmp` to verify.
- MODIFY `tests/test_story.py`: update `SECTIONS` (insert "focus" after "about"), update `NAV` for both pages (see §10), add the new tests listed in §10.
- MODIFY `tests/test_smoke.py`: add the 390 px width assertion from AC-8.
- NO change to `css/style.css` unless a picture needs a rule; the existing `img { display:block; max-width:100% }` is sufficient. If a rule is added, it must use existing tokens and state the reason in the commit message.
- NO change to `check.py`, `imprint.html`, `privacy.html`, `de/impressum.html`, `de/datenschutz.html`.

## Non-goals

- No change to the wording, order or markup of `services`, `agencies`, `experience`, `expertise`, `packages`, `contact`.
- No prices, no client names, no project case studies in this section.
- No new font, script, stylesheet or external image.
- No change to the `hero` text.
- No new pages.

## Definition of done

From the repository root, with no network access:

- `uv sync --locked`
- `uv run ruff check .` exits 0
- `uv run ruff format --check .` exits 0
- `uv run mypy` exits 0
- `uv run pytest` exits 0 (all tests, including the new ones)
- `python3 check.py` exits 0
- `cmp docs/freelance-focus/images/ai-engineering.svg assets/img/ai-engineering.svg` and the same for the other two files exit 0

## §6 Picture reference

Three original illustrations, drawn for this site, no third-party material:

| File | Shows | Used in card |
|---|---|---|
| `docs/freelance-focus/images/ai-engineering.svg` | Sources → retrieval → LLM with tools → guardrails → API/UI, with an evaluation harness feeding back into the LLM and gating releases | 1 (AI engineering) |
| `docs/freelance-focus/images/forward-deployed.svg` | Four-stage loop: shadow the work, build in their tools, measure on real cases, hand over and train; bar: embedded for a fixed period | 2 (Forward-deployed engineering) |
| `docs/freelance-focus/images/workflow-automation.svg` | Trigger (email/form) → extract fields → confidence check → yes: write to system; no: human review → write; error path: retry 3 times, then alert | 3 (Workflow automation) |

Each SVG has a `<title>` and `<desc>`. The `alt` text in §7 is the accessible name; do not copy the SVG `<desc>` into the page.

## §8 Section markup (EN; the factory writes the DE version with the DE strings from §7)

```html
<section class="section alt" id="focus" aria-labelledby="h-focus">
  <div class="wrap">
    <h2 id="h-focus">Three kinds of work I take on</h2>
    <div class="grid-3 block">
      <article class="card">
        <img src="assets/img/ai-engineering.svg" alt="Diagram: documents and tickets flow through retrieval and an LLM, with guardrails, an API and an evaluation harness that gates each release" width="800" height="400" loading="lazy">
        <h3>AI engineering</h3>
        <p>Agents, retrieval-augmented LLM features and evaluation tests, so a drop in quality is caught before users see it.</p>
      </article>
      <article class="card">
        <img src="assets/img/forward-deployed.svg" alt="Diagram: a loop of four stages inside the customer's team: shadow the work, build in their tools, measure on real cases, hand over and train" width="800" height="400" loading="lazy">
        <h3>Forward-deployed engineering</h3>
        <p>I work inside your team for a fixed period. I learn the real process, build in your tools, and leave a team that runs it without me.</p>
      </article>
      <article class="card">
        <img src="assets/img/workflow-automation.svg" alt="Diagram: a request from email or a form is extracted, checked for confidence, written to the business system, or sent to a human review first" width="800" height="400" loading="lazy">
        <h3>Workflow automation</h3>
        <p>Emails, forms and documents become structured records in your systems, with a human approval step wherever the stakes are high.</p>
      </article>
    </div>
  </div>
</section>
```

Notes for the factory:
- The `<article class="card">` elements are used, not `<div>`, to match the packages section. Tests that count `<article` inside `#packages` are unaffected because they only read the packages section.
- `loading="lazy"` is allowed; it is a browser attribute and loads nothing from the internet.
- The EN section copies the EN strings in §7; the DE page uses the DE strings in §7 and the DE heading.

## §9 Design (for the web-designer skill's hand-off)

- Section background: `alt` class (existing `--mist` / `--parchment` background pattern from the current `about` section; the factory must check which background `alt` uses in `css/style.css` and not add a colour).
- Cards: existing `.card` class; no new card style.
- Picture: full card width, height from the SVG's 2:1 ratio (`width="800" height="400"`), no border, no radius.
- Heading and text: existing `h3` and `p` styles.
- Mobile (960 px and 640 px breakpoints): existing `grid-3` collapses; the factory must verify by reading the existing `@media` rules and not add new breakpoints.
- Contrast: the new section uses only existing tokens already used elsewhere on the page (`--ink` on `--paper` or `--parchment`); no new text colour.
- Reduced motion: no animation in this section.

## §10 Test plan

| AC | Test (file::name) | Assertion |
|---|---|---|
| AC-1 | tests/test_story.py::test_sections_are_in_story_order | SECTIONS = ["about", "focus", "services", "agencies", "experience", "expertise", "packages", "contact"] for both pages |
| AC-2 | tests/test_story.py::test_nav_labels_and_targets | NAV["index.html"] = ["About", "Focus", "Services", "Agencies", "Experience", "Packages", "Contact"] |
| AC-3 | tests/test_story.py::test_nav_labels_and_targets | NAV["de/index.html"] = ["Über mich", "Schwerpunkte", "Leistungen", "Agenturen", "Erfahrung", "Pakete", "Kontakt"] |
| AC-4 | tests/test_story.py::test_focus_cards_have_one_picture (new) | in section `focus`: `card` count == 3; each card has exactly one `<img`; `_section(text, "focus").count('class="card"') == 3` |
| AC-5 | tests/test_story.py::test_focus_pictures_exist_and_have_alt_text (new) | each `img src` resolves to an existing file under the repo root; each `alt` equals the §7 string for its language |
| AC-6 | tests/test_story.py::test_focus_pictures_match_across_languages (new) | the list of `src` values in `focus` is identical for `index.html` and `de/index.html` |
| AC-7 | check.py | exit code 0 |
| AC-8 | tests/test_smoke.py::test_focus_fits_at_390px (new) | viewport 390×844; `document.documentElement.scrollWidth <= 390` |
| AC-9 | tests/test_story.py::test_focus_copy_exact (new) | the test contains the §7 strings as literals; for each page, each string is `in` the section text |
| AC-10 | uv run pytest | all pass |

Test names: the factory must use these names exactly.

## §11 Decisions and reasons

Repeat of D1–D6 above. The reasons are in the decision list.

## §12 Rollback

Revert the merge commit of the factory branch `factory/<issue-number>`. Do not revert `docs/freelance-focus/` on its own: it is the source for the copies in `assets/img/`. Legal pages must not be touched by this change.

## §13 Glossary

- Forward-deployed engineer (FDE): an engineer who works inside the customer's team for a period, builds in their tools and hands over the result.
- Retrieval-augmented generation (RAG, "retrieval-gestützte LLM-Funktionen" in German): the model answers using documents found by search at request time.
- Evaluation harness: a fixed set of test cases with expected results and metrics, run on every change.
- Guardrails: checks on the model's output (schema, policy) before it reaches a user or a system.
- Human review: a queue where a person approves or corrects an extracted record before it is written.
- Section `focus`: the new section described in this issue.

---

§7 (copy) and §8 (markup) are the only text the factory copies verbatim. Everything else is specification.
