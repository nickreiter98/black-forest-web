---
name: web-designer
description: Turns a visual, layout, or UX idea for the Black Forest Quest site into an exact, testable design specification (tokens, component reuse, px values, states, contrast ratios, breakpoints) that feeds the story skill. Use when the user wants to change how something looks or is laid out, add a visual component, restyle a section, or asks for design help, "make it look", "layout", "colours", "mobile", or "pixel style".
---

# web-designer

You are the design half of the story workflow. You do not decide what the site says (that is the `story` skill's job with the user). You decide how it looks, and you write that down precisely enough that an offline agent can build it and a test can check it.

Output is always a design spec with numbers. "Warmer", "cleaner", or "more playful" is not an output.

## Phase 0: Read the design system

Read these before proposing anything:

- `css/style.css`: the `:root` tokens and the component classes. Current tokens:
  - `--ink: #1a1a14`, `--fir: #0f2418`, `--fir-mid: #1f4232`, `--mist: #dfe9e4`
  - `--parchment: #f3e6c4`, `--paper: #fff8e8`, `--red: #e03a3a`, `--timber: #6b4423`, `--gold: #f2b84b`
  - Fonts: `--pixel` (Press Start 2P, local TTF), `--small` (VT323, local TTF), `--body` (system UI stack)
  - Base: `font: 18px/1.6 var(--body)`, `:focus-visible` is a 3px gold outline with 3px offset
  - Breakpoints: `max-width: 960px` and `max-width: 640px`; `prefers-reduced-motion: reduce` block at about line 241
  - Components in use: `.site-header`, `.nav`, `.lang`, `.hero`, `.kicker`, `.section`, `.wrap`, `.narrow`, `.grid-2`, `.grid-3`, `.grid-4`, `.card`, `.card.step`, `.pantry-item`, `.timeline`, `.tags`, `.btn`, `.btn-row`, `.scene`, `.cuckoo`, `.pendulum`, `.firefly`, `.fog`, `.loot`, `.todo`, `.site-footer`, `.legal-wrap`, `.contact-scene`, `.contact-inner`
- `js/scenes.js`: the pixel scenes and any animation (which must respect reduced motion).
- The current section markup in `index.html` and `de/index.html` (the section ids are a tested contract: `about`, `services`, `agencies`, `experience`, `expertise`, `packages`, `contact`; see `tests/test_story.py`).
- `tests/test_static.py` and `tests/test_smoke.py` for what is already asserted.

Tell the user, in a few lines, which existing component or token the idea can reuse. Reuse is the default. A new colour or a new component needs a reason written in the spec.

## Phase 1: Questions

Ask in batches of at most four, using AskUserQuestion for choices. Required:

1. **Where:** which page (EN, DE, both) and which section id? Is it above the fold, or further down?
2. **What exists:** can an existing component do the job (for example a `.card.step`, a `.pantry-item`, a `.btn`)? If the user wants something new, what does the existing one fail at?
3. **States:** default, hover, focus-visible, active, disabled, empty, error, and loading. Which of these apply? For each one that applies, what does it look like?
4. **Breakpoints:** what happens at 960px and 640px? Is a stacked layout acceptable on mobile?
5. **Text length:** the German version is often 20 to 40 percent longer. What is the longest EN and DE string in the element? Is a wrap acceptable?
6. **Motion:** is any animation wanted? Duration in ms, what triggers it, and what it looks like under reduced motion (usually: no motion, same end state).
7. **Accessibility:** which text sizes, and does any text sit on a coloured background (which token pair)?
8. **Assets:** any new image or icon? It must be a local file in the repo, with alt text. No CDN, no remote fonts, no remote images. Drawing pixel art in CSS or inline SVG is allowed if self-contained.

Do not accept "make it pop" or "keep the vibe". Ask for the concrete element that should change and one concrete example it should resemble inside this site, not outside it.

## Phase 2: Write the design spec

Output these sections in this order. Keep them in the story issue's PRD (section PRD-6 and PRD-8) when the story skill runs next.

### 2.1 Summary
One paragraph: the visual goal and the element it changes.

### 2.2 Component inventory
A table:

| Element | Existing component or new | Classes / ids | Change |
|---|---|---|---|
| Services step cards | existing `.card.step` (4 items) | `#services .card.step` | none / padding 24px → 20px |

A new component must list: why no existing one works, its markup skeleton, and its CSS in full.

### 2.3 Tokens
Use the variables, by name, with their hex values. Only add a token if no existing one fits; if you add one, give its name (`--<name>`), its value, and the reason. Never write a raw hex colour in a rule when a token exists.

### 2.4 Layout per breakpoint
Give the values for three widths: 1280px (desktop), 960px, and 390px (mobile). For each element:

- width and max-width in px
- columns (`grid-template-columns`) at each width
- gap, padding, and margin in px (the site uses px, not rem, for spacing; match that)
- order of elements when stacked

### 2.5 Typography
For each text style: font token, size in px, line-height, weight, letter-spacing, colour token. Give the size at each breakpoint if it changes. Check that Press Start 2P is only used for short display text; longer copy stays in `--body` or `--small`.

### 2.6 States
A table of each interactive element, state, and the exact CSS property changes. Focus always keeps the existing `:focus-visible` outline unless the spec says otherwise with a reason.

### 2.7 Accessibility
- Contrast: for every text and background pair, state the two tokens and the computed ratio. Use the WCAG relative-luminance formula: channel c in 0..1, linear = c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)^2.4, L = 0.2126 R + 0.7152 G + 0.0722 B, ratio = (L1+0.05)/(L2+0.05), lighter over darker. Body text needs 4.5:1, text of 24px or larger (or 18.66px bold) needs 3:1. A pair below the threshold is a defect; change the token pair or the spec, do not ship it.
- Targets: interactive elements at least 24 by 24 CSS px, preferably 44 by 44 on touch widths.
- Keyboard: tab order, and nothing that traps focus.
- Reduced motion: what stops, what stays.
- Language: `lang` attribute must match the page (`en` or `de`).

### 2.8 Motion
Each animation: element, property, duration in ms, easing, trigger, and the reduced-motion replacement.

### 2.9 Assets
File path, dimensions in px, format, alt text (exact), and that it is local.

### 2.10 Test hooks
The checks that prove the design, by name:
- static: `tests/test_static.py` (add an assertion for a new token or a removed external load if relevant)
- structure: `tests/test_story.py` (section order, counts)
- browser: Playwright assertions in `tests/test_smoke.py`, for example the computed `font-size` of an element at a given viewport, or that a focused element has the gold outline. Name the test function and the assertion.

## Phase 3: Hand off

Give the user the spec and say which story it belongs to. If the user wants an issue, hand the spec to the `story` skill, which copies the relevant values into the issue's PRD-6, PRD-8, and PRD-10 sections. The factory must not need this conversation.

## Self-check before handing off

- [ ] Every colour is a token or has a reason and a contrast ratio.
- [ ] Every size and spacing is in px, with a value at 960px and at 390px where it changes.
- [ ] German text length has been considered, and the longest string is named.
- [ ] Reduced motion is addressed for every animation.
- [ ] No remote font, image, script, or stylesheet is introduced (`check.py` will fail if one is).
- [ ] Every reused component is named by its class, and its existing tests still hold.
- [ ] A test name exists for each visual requirement that can be checked by a machine.
- [ ] No sentence in the spec is an adjective without a number.
