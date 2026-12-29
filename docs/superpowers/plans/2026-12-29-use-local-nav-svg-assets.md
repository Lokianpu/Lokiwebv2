# Use Self-Hosted Navigation SVGs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make all nine self-hosted navigation SVG files power the current menu and navigation icons.

**Architecture:** Replace repeated inline SVG markup with aria-hidden `span` placeholders. Use CSS masks that reference each local SVG and paint with `currentColor`, preserving existing sizes, active/hover colors, and no-JavaScript behavior.

**Tech Stack:** Vanilla HTML/CSS; Python standard-library `unittest` static-site tests.

**Spec:** `docs/superpowers/specs/2026-12-29-use-local-nav-svg-assets-design.md`

## Global Constraints

- Use all nine local SVG files: `menu.svg`, `profile.svg`, `short about.svg`, `stack.svg`, `skills.svg`, `contact.svg`, `projects.svg`, `tools.svg`, and `resources.svg`.
- Preserve 16px sidebar icons, 18px mobile navigation icons, and 20px menu icon.
- Preserve `currentColor`, active/hover states, and no-JavaScript rendering.
- Do not change tech icons, photos, fonts, logo, or page content.
- Do not use Git or GitHub operations.

## Review Focus

- All nine assets have local CSS mask references.
- All five pages use mask-backed placeholders for their sidebar and mobile menu icons.
- Menu icon remains decorative and menu button remains icon-only with its accessible label.
- Sidebar and mobile icons preserve existing dimensions and inherited colors.
- Tech icons remain ordinary self-hosted `<img>` assets and stay unchanged.

---

## Files and responsibilities

- `tests/test_site.py` — assert icon placeholders, local asset references, accessibility, and layout contracts.
- `STYLE.css` — define common mask rendering and map all nine `data-icon` values to local SVG paths.
- `index.html`, `Projects.html`, `Resources.html`, `Stack.html`, `Tools.html` — replace repeated inline navigation/menu SVG markup with placeholders.

### Task 1: Wire local SVG masks into navigation icons

**Files:**
- Modify: `tests/test_site.py`
- Modify: `STYLE.css`
- Modify: all five HTML pages listed above

**Interfaces:**
- Consumes: Existing `.nav-icon`, `.menu-icon`, `data-icon` values, page markup, and test parser.
- Produces: `span.nav-icon` / `span.menu-icon` placeholders; CSS mask references for every local navigation SVG.

- [x] **Step 1: Write failing contract assertions.** Update `NavigationIconTests` to expect aria-hidden `span` placeholders, verify all nine local SVG paths appear in CSS mask declarations, and retain icon dimension and icon-only button assertions.
- [x] **Step 2: Run focused tests.** Run `python3 tests/test_site.py NavigationIconTests -v`; expected: fail because markup still uses inline SVG and CSS does not reference local assets.
- [x] **Step 3: Replace navigation/menu SVG markup.** In all five pages, replace each matching inline SVG with an aria-hidden span retaining its existing class and `data-icon` value.
- [x] **Step 4: Add CSS masks.** Map each `data-icon` value to its matching `resources/icons/` file. Apply mask sizing/repeat/position and `background-color: currentColor`; keep existing width and height rules.
- [x] **Step 5: Run focused tests.** Run `python3 tests/test_site.py NavigationIconTests -v`; expected: pass.
- [x] **Step 6: Run full tests.** Run `python3 -m unittest discover -s tests -v`. Report the known `test_home_content` capitalization mismatch if it remains.
- [x] **Step 7: Review scope.** Confirm markup changes only affect navigation/menu icons; all nine local paths are referenced; no Git/GitHub operations occurred.
