# Tools Mobile Two-Column Grid Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show two Tools product cards per row on narrow screens, with three columns on wide screens.

**Architecture:** Set `.gear-grid` to two equal columns by default and keep its existing three-column override at `640px`. Split `.gear-grid` out of shared media rules so `.gear-list` keeps its current responsive layout.

**Tech Stack:** Vanilla CSS; Python standard-library `unittest` static site tests.

**Spec:** `docs/superpowers/specs/2026-12-29-tools-mobile-two-column-design.md`

## Global Constraints

- Keep two `.gear-grid` columns below `640px` and three at `640px` and wider.
- Preserve `.gear-list` layout, card markup, and assets.
- Add no dependencies or JavaScript.
- Do not use Git or GitHub operations.

## Review Focus

- At narrow widths below `420px`, cards still render in two columns.
- Cards do not overflow because columns use `minmax(0, 1fr)`.
- `.gear-list` retains one column by default and two at `420px`.
- Wide `.gear-grid` and `.gear-list` retain three columns at `640px`.
- No markup or product content changes.

---

## Files and responsibilities

- `tests/test_site.py` — update Tools layout contract assertions.
- `STYLE.css` — set narrow `.gear-grid` to two columns and preserve separate text-list rules.

### Task 1: Set the Tools card grid to two columns on narrow screens

**Files:**
- Modify: `tests/test_site.py`
- Modify: `STYLE.css:1342-1346, 1726-1731, 1772-1775`

**Interfaces:**
- Consumes: Existing `.gear-grid`, `.gear-list`, `css_block`, and `css_media_block`.
- Produces: Two-column `.gear-grid` below `640px`, three-column `.gear-grid` at `640px` and wider, unchanged `.gear-list` breakpoints.

- [x] **Step 1: Update the CSS contract test.** Assert base `.gear-grid` uses `repeat(2, minmax(0, 1fr))`; base `.gear-list` remains one column; the `420px` rule makes only `.gear-list` two columns; the `640px` rule keeps both grids at three columns.
- [x] **Step 2: Run focused Tools tests.** Run `python3 tests/test_site.py SiteTask3Tests -v`; expected: fail because base `.gear-grid` currently has one column and `420px` rule groups it with `.gear-list`.
- [x] **Step 3: Update the grid rules.** Make `.gear-grid` two columns by default. Remove `.gear-grid` from the `420px` shared rule. Keep `.gear-grid` and `.gear-list` three-column rules at `640px`.
- [x] **Step 4: Run focused Tools tests.** Run `python3 tests/test_site.py SiteTask3Tests -v`; expected: pass.
- [x] **Step 5: Run the full suite.** Run `python3 -m unittest discover -s tests -v`. Report known unrelated `test_home_content` capitalization failure; do not change unrelated tests.
- [x] **Step 6: Review the edited blocks.** Confirm only test assertions and the intended `.gear-grid`/`.gear-list` CSS selectors changed.
