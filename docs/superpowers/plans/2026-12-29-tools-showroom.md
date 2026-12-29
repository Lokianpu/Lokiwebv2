# Tools Gear Showroom Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the Tools coming-soon placeholder with a static, responsive gear showroom that stays easy to extend.

**Architecture:** Keep `Tools.html` as semantic static markup and add page-specific styles in shared `STYLE.css`. Copy the four supplied images into `img/` with descriptive names; update the stdlib HTML contract tests. No JavaScript or dependencies.

**Tech Stack:** Vanilla HTML, CSS, Python standard-library `unittest`; supplied JPEG/WebP images.

**Spec:** `docs/superpowers/specs/2026-12-29-tools-showroom-design.md`

## Global Constraints

- Preserve the existing shared shell, active Tools navigation, dark burgundy palette, typography, and footer.
- Keep all photographed gear above the text-only list at every viewport width.
- Show short category descriptions; show item names and supplied specifications only.
- Keep photo cards informational, with no product links or interactive behavior.
- Use no build step, framework, new dependency, or page-specific JavaScript.
- Do not modify the existing `.DS_Store` change or unrelated files.
- Do not commit, merge, or push.

## Review Focus

- **Image path/case errors:** Tests must verify every showroom image path resolves to a file.
- **Incorrect item placement or order:** Tests must verify the three photo sections and the lower text-only groups in order.
- **Missing image alternatives:** Tests must require meaningful non-empty `alt` text for each product image.
- **Future additions breaking the grid:** CSS tests and browser checks must verify auto-fitting cards and no horizontal overflow at narrow widths.
- **Cards becoming links accidentally:** Tests must ensure gear cards remain informational and product links are absent.

---

## Files and responsibilities

- `Tools.html` — replace the placeholder with the page intro, photo sections, and lower text-only gear groups; retain shared shell and status region.
- `STYLE.css` — add reusable, responsive showroom section, card, image-stage, and compact list-group styles.
- `tests/test_site.py` — replace obsolete coming-soon assertions with showroom content, order, asset, link, accessibility, and layout checks.
- `img/` — add four renamed copies of the supplied images; leave attachment sources untouched.

## Existing verification baseline

Before showroom changes, `python3 -m unittest discover -s tests -v` reports 2 unrelated failures:

- `test_home_content`: stale expected specialization text.
- `test_profile_portrait_and_welcome`: expected lowercase `img/mypic.jpg`, while markup uses `img/Mypic.jpg`.

Do not change these unrelated assertions or files. Verify showroom-specific tests separately and report the full-suite baseline accurately.

### Task 1: Specify the static showroom contract

**Files:**
- Modify: `tests/test_site.py`

**Interfaces:**
- Consumes: Existing `parse`, `css_block`, and `local_targets` helpers.
- Produces: Tests that define `.gear-section`, `.gear-grid`, `.gear-card`, `.gear-list`, and `.gear-list-group` behavior for `Tools.html`.

- [ ] **Step 1: Replace obsolete coming-soon assertions.** In `SiteTask3Tests.test_tools_coming_soon_and_categories`, assert that `Tools.html` contains the ordered photo section labels `Desk Setup`, `Everyday Carry`, and `Audio`, with one short description each.
- [ ] **Step 2: Assert photo-card inventory and order.** Assert exactly four `.gear-card` articles; in section order, assert the four `img/` paths from the design spec and visible names: MacBook Air M1; iPhone 13 Pro; The North Face Borealis Classic; Tangzu Wan’er SG2 Red Lion Edition. Assert supplied specs exactly for the MacBook Air (`Rose Gold`, `256GB`) and iPhone (`Silver`, `128GB`); assert no `.gear-spec` element for the backpack or IEM. Assert each image has non-empty descriptive `alt` text and each referenced file exists under `ROOT / src`.
- [ ] **Step 3: Assert lower text-only inventory.** Assert `.gear-list` follows the last `.gear-section` and contains the ordered groups Desk Accessories, Storage, and Personal Essentials. Assert each `.gear-list-group` has a non-empty short description. Assert laptop stand, 256GB external SSD, 32GB USB drive, and photochromic and anti-radiation glasses appear there.
- [ ] **Step 4: Assert static behavior and responsive styles.** Assert photo sections and `.gear-list` contain no anchors without rejecting shared social links; `.gear-grid` uses CSS grid with `repeat(auto-fit, ...)`; image stages preserve a square aspect ratio and images use `object-fit: contain`.
- [ ] **Step 5: Run the focused tests and verify failure.** Run `python3 tests/test_site.py SiteTask3Tests -v`. Expected: the new showroom assertions fail against the current placeholder, while the existing shell/active-state test remains green.

### Task 2: Add images and implement the showroom

**Files:**
- Modify: `Tools.html`
- Modify: `STYLE.css`
- Add: `img/tangzu-wan-er-sg2-red-lion.webp`
- Add: `img/iphone-13-pro-silver.webp`
- Add: `img/macbook-air-m1-rose-gold.jpg`
- Add: `img/north-face-borealis-classic.webp`
- Test: `tests/test_site.py`

**Interfaces:**
- Consumes: The content, filenames, and markup contract from Task 1.
- Produces: A working static Tools showroom using reusable card and text-list markup.

- [ ] **Step 1: Copy and rename the supplied images.** Copy from `/Users/loki/Documents/update web/tools/` without changing the source files:
  - `Tangzu-Waner-S.G-II-6-1-3.webp` → `img/tangzu-wan-er-sg2-red-lion.webp`
  - `Silver_4_9c0a398c-044d-4fa9-9b5d-8c63fbad2e33.webp` → `img/iphone-13-pro-silver.webp`
  - `Apple_new-macbookair-wallpaper-screen_11102020_big.jpg.large_2x.jpg` → `img/macbook-air-m1-rose-gold.jpg`
  - `7751989536_03.webp` → `img/north-face-borealis-classic.webp`
- [ ] **Step 2: Replace the placeholder markup.** Preserve `Tools.html` metadata, skip link, shared shell, active navigation, footer, and `aria-live` status region. Use page intro `A selection of the gear I use for work, everyday carry, and listening.` Build photo sections in order: `Desk Setup` — `Workstation computer and accessories.` with MacBook Air M1 (`Rose Gold`, `256GB`); `Everyday Carry` — `Devices and bags carried day to day.` with iPhone 13 Pro (`Silver`, `128GB`) and The North Face Borealis Classic; `Audio` — `Personal listening gear.` with Tangzu Wan’er SG2 Red Lion Edition. Use the exact image paths from Step 1, informative `alt` text, and separate `.gear-spec` only for MacBook/iPhone. Use `<article class="gear-card">` for non-clickable cards. After every photo section, add `.gear-list` groups: `Desk Accessories` — `Small accessories for the workspace.` — Laptop stand; `Storage` — `Portable file storage.` — 256GB external SSD and 32GB USB drive; `Personal Essentials` — `Everyday eyewear.` — Photochromic and anti-radiation glasses. Show item names and supplied specifications only.
- [ ] **Step 3: Add reusable styles.** Match existing tokens and typography. Style `.gear-card` panels with uniform `.gear-image-stage` squares, contained `.gear-card img` product imagery, subtle borders, and compact `.gear-name`/`.gear-spec` text. Use `.gear-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 12rem), 1fr)); }` so future cards flow without fixed counts or narrow-screen overflow. Style `.gear-list-group` descriptions and items as compact, readable lists.
- [ ] **Step 4: Run showroom tests.** Run `python3 tests/test_site.py SiteTask3Tests -v`. Expected: all Tools tests pass.
- [ ] **Step 5: Run the full suite.** Run `python3 -m unittest discover -s tests -v`. Expected: all showroom and unaffected tests pass; the 2 recorded baseline failures may remain. Do not fix or hide those failures in this change.
- [ ] **Step 6: Verify local asset references and page behavior.** Confirm all four renamed assets exist, `git status --short` shows only intended showroom files plus the pre-existing `.DS_Store`, and run browser checks at narrow/mobile, tablet, and desktop widths if browser tooling is available. Confirm no horizontal overflow and photo sections stay above the text-only list.
