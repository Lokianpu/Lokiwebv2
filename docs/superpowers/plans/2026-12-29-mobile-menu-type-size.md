# Mobile Menu Text Size Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reduce expanded mobile navigation link text from `18px` to `14px`.

**Architecture:** Change the `.mobile-link` font-size in shared `STYLE.css`. Preserve `44px` minimum link height, group-label styling, and desktop sidebar styles.

**Tech Stack:** Vanilla CSS; Python standard-library `unittest` static site tests.

**Spec:** `docs/superpowers/specs/2026-12-29-mobile-menu-type-size-design.md`

## Global Constraints

- Keep mobile link minimum height at `44px`.
- Do not change group labels, desktop sidebar, markup, or dependencies.
- Do not commit, merge, or push.

## Review Focus

- Mobile link text remains exactly `14px`.
- Mobile tap targets remain at least `44px` high.
- Group labels remain unchanged at `9.5px`.
- Desktop sidebar link size remains unchanged at `12px`.
- No markup or unrelated styles change.

---

## Files and responsibilities

- `STYLE.css` — change only `.mobile-link` font size from `18px` to `14px`.
- `tests/test_site.py` — add a focused assertion for the mobile link font size.

### Task 1: Reduce mobile navigation link text

**Files:**
- Modify: `tests/test_site.py`
- Modify: `STYLE.css:561-577`

**Interfaces:**
- Consumes: Existing `.mobile-link` rule and `css_block` test helper.
- Produces: `14px` link text while preserving current touch size and all other navigation styles.

- [x] **Step 1: Add a failing CSS contract test.** Assert `.mobile-link` has `font-size: 14px` and `min-height: 44px`.
- [x] **Step 2: Run the focused test.** Run `python3 tests/test_site.py NavigationIconTests -v`; expected: fail because `.mobile-link` still uses `18px`.
- [x] **Step 3: Change `.mobile-link` font size.** Set `font-size: 14px`; leave `min-height: 44px` unchanged.
- [x] **Step 4: Run the focused test.** Run `python3 tests/test_site.py NavigationIconTests -v`; expected: pass.
- [x] **Step 5: Run the static site tests.** Run `python3 -m unittest discover -s tests -v`. Report the known `test_home_content` capitalization failure; do not change unrelated tests.
- [x] **Step 6: Review the edited blocks.** Confirm only the intended test and `.mobile-link` font size changed; minimum height remains `44px`.
