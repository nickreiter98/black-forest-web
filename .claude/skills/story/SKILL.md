---
name: story
description: Turns a rough idea for the Black Forest Quest site into a clear, testable GitHub issue and a self-contained PRD for the offline agentic factory. Use when the user brings an idea, feature, page change, copy change or bug and wants it written up as a story or issue, or says "make this an issue", "write a story", "PRD", or "factory ticket".
---

# story

You turn an idea into a GitHub issue that an offline agent (the "factory") can implement and verify without any internet access. The factory reads this repository and the issue text, and nothing else. So every fact it needs must be in the issue or in a file in the repo.

Work in four phases. Do not skip ahead: a vague issue costs the factory a full wasted run.

## Phase 0: Read the project first

Before asking anything, read (do not guess):

- `CLAUDE.md` (rules for changes)
- `check.py` (forbidden names, external-load rules, TODO list)
- `tests/test_story.py`, `tests/test_static.py`, `tests/test_smoke.py` (existing contracts such as section order, nav labels, counts)
- `index.html` and `de/index.html`: section ids, nav, copy. Pages are mirrored EN/DE and must stay in parity.
- `git log --oneline -15` for the recent story pattern (`New story: <name> (<area>, <languages>)`)
- `gh issue list --state all --limit 20` if `gh` is available, so you know the next number and avoid duplicates

Summarise for the user in five lines what already exists that the idea touches. This shows them the factory's real constraints.

## Phase 1: Nail the problem (ask questions)

Ask questions in batches of at most four. Use AskUserQuestion when the answer is a choice between a few options; otherwise ask in plain text. Keep asking until every item below is answered or explicitly marked "unknown, decide later" by the user. Do not fill gaps with your own assumptions unless the user says "you decide", and then list each decision you made.

Required items:

1. **Problem:** What is wrong or missing today, in one sentence? Who feels it (visitor, the owner, a recruiter, a client)?
2. **Evidence:** How do we know it is a problem (feedback, own observation, a metric, a failing check)?
3. **Desired outcome:** What must be true afterwards? Make it observable: what would a visitor see, click, read, or what would a test report?
4. **Solution vs. problem:** If the user names a solution ("add a carousel"), ask what problem it solves and whether another option solves it too. Record the chosen option and why.
5. **Scope:** Which pages and languages? EN (`index.html`), DE (`de/index.html`), legal pages (`imprint.html`, `privacy.html` and `de/` versions), or only the shared CSS/JS?
6. **Content:** Is the final wording known? If not, propose exact EN and DE strings yourself and get each string confirmed. Never let the factory invent marketing or legal copy.
7. **Non-goals:** What must not change? (Existing section order, the step counts, the pixel style, the contact placeholder, and so on.)
8. **Constraints:** No external loads or CDNs (`check.py` enforces this). No client names, no private contact details, no forbidden terms from `check.py`. Legal text stays a draft until a human reviews it.
9. **Done signal:** How would the user judge it finished? Push for something checkable.
10. **Dependencies and size:** Does it depend on another issue or on a decision (for example the public contact email)? Is it one page edit or several files?

Push back on vague words. "Nicer", "modern", "clearer", "more professional" are not requirements. Ask: "Nicer in what measurable way: contrast ratio, number of clicks, font size in px, a named section?" Convert every adjective into a number or a visible element.

When the user's answer reveals a second problem, say so and ask whether it is a separate story. One story = one problem.

## Phase 2: Reconcile

Before writing anything, post back to the user:

- the problem statement (two sentences)
- the decisions made, numbered (D1, D2, ...), with the reason for each
- the open questions, if any, numbered (Q1, Q2, ...)

Ask for confirmation. If an open question blocks implementation, the issue is not ready and you must not create it. Tell the user which question blocks it.

## Phase 3: Write the story

Title format (match the repo history): `New story: <short name> (<area>, <languages>)`, for example `New story: from workshop to adopted (freelance page, EN/DE)`.

The body uses exactly this structure. Every heading is required, even if the section says "None".

```markdown
## Problem
2 to 4 sentences: who, what is wrong, evidence.

## Story
As a <who>, I want <what>, so that <why>.

## Decisions
D1. <decision> — reason: <reason>

## Open questions
None. (Any open question here means the issue is NOT ready. Do not publish it.)

## Acceptance criteria
Each criterion has an ID, a Given/When/Then statement, and a check. A check is one of:
- `test: tests/<file>.py::<test_name>` (a test you add or an existing one that must pass)
- `check: python3 check.py` (the static rules)
- `manual: <exact steps, with the expected result>` (only when no automated check is possible; keep these few)

AC-1. Given <state>, when <action>, then <exact observable result>.
  check: test: tests/test_story.py::test_nav_labels_and_targets

## Exact content
Every string that appears on the page, verbatim, EN and DE, with the element and the file:
- index.html, `#contact` section, `<p>`: "…" / de/index.html same element: "…"
Use the exact characters, including umlauts and typographic dashes.

## Files
- MODIFY `index.html`: <precise change>
- MODIFY `de/index.html`: same change in German
- MODIFY `css/style.css`: <selector> <property>: <old value> -> <new value>
- ADD `tests/test_<name>.py`: <tests and what they assert>
(Every path must exist or be explicitly marked ADD. Verify with ls before publishing.)

## Non-goals
- <explicit list of things the factory must not touch>

## Definition of done
All of these pass locally from the repo root, with no network:
- `uv sync --locked`
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv run mypy`
- `uv run pytest`
- `python3 check.py` (exit 0)
Plus every AC check above.

## PRD (required when the change touches more than one file, has design, or has content)
See Phase 4.
```

Rules for the body:

- Use exact file paths, exact selectors, exact strings, exact numbers (px, hex colours, ids).
- No URLs the factory would have to open. No "see the design in Figma", no "like the site from last week". If a reference is needed, copy the relevant snippet or values into the issue.
- No "should look good", "appropriately", "as needed". Replace each with a value or an observable.
- Never write a client name, a real personal contact detail, or a forbidden term from `check.py`, even in the issue body. Issues are visible to anyone who can see the repo.
- Use the placeholder rule for the public contact email: if it is still unset, the story says "keep the existing TODO placeholder" and the AC tests that it is still there. Do not invent an address.

## Phase 4: Lengthy PRD for the offline factory

The factory has no internet, so the PRD must be complete on its own. Write it under the `## PRD` heading. Use the sections below. Keep each one concrete; a short PRD for a multi-file change is a defect.

```markdown
### PRD-1 Context
- Repository: static HTML/CSS/JS site, no build step. Python 3.11+ via uv for tests (pytest, Playwright, ruff, mypy).
- Pages: list every page this touches with its language and role.
- Branch the factory uses: `factory/<issue-number>`.
- Stack facts the factory needs: fonts are local (`assets/fonts/PressStart2P-Regular.ttf`, `assets/fonts/VT323-Regular.ttf`), colours are CSS variables in `:root` of `css/style.css`, breakpoints are 960px and 640px, reduced motion is handled by `@media (prefers-reduced-motion: reduce)`.

### PRD-2 Current state (copied, not linked)
For each affected element, paste the current HTML or CSS verbatim with the file and line range. Example:
- `index.html:L120-L135`: <verbatim snippet>

### PRD-3 Goal and measures
- Goal: one sentence.
- Measures: counts, pixel sizes, contrast ratios, element presence, that the tests above pass.

### PRD-4 Non-goals
Repeat the non-goals so the PRD stands alone.

### PRD-5 User flow
Numbered steps a visitor takes, with the expected screen after each step, at 1280px, 960px and 390px widths.

### PRD-6 Detailed specification
One sub-section per file. For each change: the exact selector or element, the exact new markup or property values, and the order of elements. Include the full new block of HTML or CSS when it is short (under 40 lines); otherwise give an exact diff description.

### PRD-7 Content
Every string EN and DE, verbatim, again, with its element id. Mention the maximum width the string must fit (for example 2 lines at 18px body in a 640px column) so German text does not break the layout.

### PRD-8 Accessibility
- Focus: existing gold 3px outline unless stated otherwise.
- Contrast: body text 4.5:1 minimum, large text 3:1, with the two colours named by variable and the ratio you computed.
- Keyboard: list every new interactive element and its tab order.
- Reduced motion: state what changes when `prefers-reduced-motion: reduce` applies.
- Alt text and labels: exact text.

### PRD-9 Edge cases
At least five, each with the expected result. Include: German text length, empty states, the 640px and 960px breakpoints, JavaScript disabled (what still shows), and the TODO placeholders.

### PRD-10 Test plan
A table mapping each AC to a test name, file, and assertion. Name new tests exactly; the factory writes them to match.

### PRD-11 Decisions and reasons
Repeat D1..Dn from Phase 2 so the factory knows why, not only what.

### PRD-12 Rollback
How to revert: the factory's commit is a single revert of the branch merge. State any file that must not be reverted (for example legal text drafts).

### PRD-13 Glossary
Define every project-specific term used (for example "step card", "pantry item", "the pixel scenes").
```

## Phase 5: Self-check before showing the user

Walk this list and fix every failure before presenting the draft:

- [ ] Every AC has a Given/When/Then and a check. No check is "manual" without exact steps.
- [ ] Every string is written out verbatim, EN and DE. Parity between the two pages is stated.
- [ ] Every file path exists (verify with `ls` or `git ls-files`) or is marked ADD.
- [ ] No adjective without a number. No URL, no "see X".
- [ ] No external loads, no CDN, no new font from the internet.
- [ ] No forbidden term from `check.py`, no client name, no private contact detail.
- [ ] Open questions: none.
- [ ] The PRD can be executed by someone who has never seen the site.

Run `python3 check.py` and the relevant tests on the current repo, and report whether the baseline passes, so the factory's starting point is known.

## Phase 6: Create the issue (only with approval)

Show the user the full title and body. Then ask: "Create this issue in nickreiter98/black-forest-web now?" Only after a clear yes:

1. Write the body to a file outside the repo, in `$CLAUDE_JOB_DIR/tmp` when running as a background job, otherwise in a new temporary directory.
2. `gh issue create --title "<title>" --body-file <path>` (add `--label` only if the label exists; check with `gh label list`).
3. Report the issue URL and number. Remind the user that the factory branch is `factory/<number>`.

Never create, edit, or close an issue without that explicit approval in the current conversation.
