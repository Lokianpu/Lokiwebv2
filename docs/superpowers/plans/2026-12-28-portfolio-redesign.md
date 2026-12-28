# Portfolio Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the static portfolio as a dark, bryl-minimal, developer-terminal site with a burgundy accent, a five-anchor home, a shared sidebar/mobile overlay shell, a coming-soon Projects page, and a new coming-soon Tools page.

**Architecture:** Three hand-built HTML pages (`index.html`, `Projects.html`, `Tools.html`) share one rewritten `STYLE.css` (design tokens + components) and one deferred `scripts.js` (mobile overlay, home scrollspy, copy-email). No framework, no build step, no package installs. Content stays readable without JS.

**Tech Stack:** Vanilla HTML5, CSS (custom properties, grid/flex, media queries, `prefers-reduced-motion`), vanilla JavaScript (ES2020+, no modules), Google Fonts, Python 3 stdlib `unittest` + `html.parser` for checks, Node `node --check`.

**Spec:** `docs/superpowers/specs/2026-12-28-portfolio-redesign-design.md`

## Global Constraints

- Files in `LokiWebSite/`: rewrite `STYLE.css`, `index.html`, `Projects.html`, `scripts.js`; create `Tools.html`; add test-only `tests/test_site.py` (not linked from the site). Leave `img/*` untouched.
- No framework, no static-site generator, no npm/pip installs, no build step.
- External assets: Google Fonts only (`Geist` 400/500/600, `Geist Mono` 400/500/600, `Source Serif 4` `opsz,wght@8..60,400;8..60,600`) with `display=swap`. Remove Font Awesome. No icon library. No inline scripts.
- Dark-only theme. Exact tokens: `--bg: #0f090c`, `--bg-elev: #151014`, `--surface: #1b1418`, `--line: #2e2429`, `--line-strong: #43343c`, `--ink: #f5eef1`, `--muted: #b5a4ac`, `--faint: #927f88`, `--accent: #8f2d45`, `--accent-hover: #a63752`, `--accent-text: #e58aa0`, `--accent-soft: rgba(229, 138, 160, 0.12)`, `--dot: rgba(245, 238, 241, 0.42)`. Burgundy is accent-only (active marker, prompts, link hover/focus, primary CTA, selection, focus ring, status pill). No light theme, no toggle.
- Typography: Geist 15px base for body/UI; Geist Mono for page titles, hero name, section labels, nav, buttons, tags, and all uppercase micro-labels (9–11px, +~0.1em tracking, `--faint`/`--muted`); Source Serif 4 17px/1.75 for short-about paragraphs only, max 42rem. No Geist Pixel, no Arial, no decorative fonts. Page titles lowercase ~3rem desktop / 2.25rem mobile, tracking ~0.04em; hero name `clamp(2rem, 4.5vw, 3rem)` lowercase; section headers small `NN — label` with accent index.
- Layout: sidebar `14rem` fixed at `min-width: 1024px`; mobile top bar + full-screen overlay below 1024px. Content widths: home 56rem, interior pages 48rem, reading measure 42rem. Page padding 1rem mobile, 1.5rem desktop (up to 2.5rem wide). Section rhythm `clamp(3.5rem, 7vw, 5.5rem)`. Radii 16/12/8/6px, pills fully rounded. Hairlines 1px `--line`. Scrollbars 6px, transparent track, `--line-strong` rounded thumb.
- Copy: keep every fact and all links unchanged (`https://github.com/Lokianpu`, Facebook share URL, `https://t.me/loki_look`, `grimconrad07@gmail.com`). Light polish only. Hide `Experience` / `N/A`. Keep both roles: `Full Stack Developer | Tech Support` and `Junior Developer`. No invented claims, projects, gear models, dates, or metrics.
- Pages: home IDs in order `hero`, `profile`, `about`, `skills`, `contacts`, with labels `hero`, `profile`, `short about`, `skills`, `contacts`. Sidebar page links `projects` → `Projects.html`, `tools` → `Tools.html`. Projects and Tools show coming-soon states only. Preserve old draft project markup in inert `<template id="projects-draft" hidden>`.
- Sidebar groups on every page: brand `jansen talento almoete`; `index` group (5 home anchors, `index.html#<id>`); `pages` group (`projects`, `tools`); `socials` at bottom (`github ↗`, `facebook ↗`, `telegram ↗`). Exact order.
- No live `href="#"` (links inside the inert `<template id="projects-draft">` archive are excluded). External `<a>` links use `target="_blank"` and `rel="noopener noreferrer"`. Mailto and Telegram in Contacts; footer repeats socials.
- Accessibility: skip link to `#main`, semantic landmarks, one `h1` per page, visible `:focus-visible` ring `2px solid var(--accent-text)` offset 3px, overlay closes on Escape and returns focus, focus trap in overlay, `aria-expanded`/`aria-controls`, `aria-live="polite"` copy status, `prefers-reduced-motion` disables entrance, pulse, and smooth scroll, `<meta name="color-scheme" content="dark">` plus `color-scheme: dark`.
- Motion: entrance fade-up 12px over 700ms `cubic-bezier(0.16, 1, 0.3, 1)`, 70ms stagger from 50ms, cap ~330ms; micro 200ms; hover 350–420ms; status dot pulse opacity 1→0.25→1 over 1.8s; no blinking caret, typing animation, parallax, or marquee.
- Git: work on branch `feature/portfolio-redesign`; commit after each task with a Conventional Commit message; do not push. Tests must pass before each commit.
- No test dependencies: use Python stdlib only; JS syntax checked with `node --check scripts.js`.

## Review Focus

1. **Short mobile viewports (320×568, 375×667):** overlay with 7 links plus socials and builder labels must scroll inside the overlay, keep the close control reachable, and never clip links. Owned by Task 1 (CSS test asserts `.mobile-menu` has `overflow-y: auto` and top bar stays fixed) and Task 4 manual pass.
2. **Short laptop viewports (height ~600px):** fixed sidebar with brand, 7 links, group labels, and socials must scroll internally, not hide socials. Owned by Task 1 (CSS test asserts `.sidebar` has `overflow-y: auto` and pinned socials) and Task 4 manual pass.
3. **Clipboard denied or insecure context:** copy-email must announce failure, keep the mailto link usable, and not throw. Owned by Task 1 (`test_scripts_contract` asserts clipboard call is wrapped in `try`, falls back to `execCommand`, and sets failure status text) and Task 4 manual pass.
4. **Missing or renamed page/anchor target:** every live local href/src and every fragment across all three pages (outside the inert template) must resolve after the shell is copied. Owned by Task 4 (`test_cross_page_internal_links_and_no_dead_hrefs`).
5. **Duplicated IDs / ambiguous active state in the copied shell:** each page must have unique IDs, and each nav set (sidebar and overlay) must have at most one `aria-current` item. Owned by Task 2/Task 3 active-state tests and Task 4 (`test_cross_page_unique_ids`, `test_cross_page_shared_shell_consistency`).

---

### Task 1: Test harness, shared shell, design system, and home page

**Files:**
- Create: `tests/test_site.py`
- Rewrite: `STYLE.css`, `index.html`, `scripts.js`
- Read for reference: `docs/superpowers/specs/2026-12-28-portfolio-redesign-design.md` sections 7–11

**Interfaces:**
- Consumes: spec tokens, copy, and component rules.
- Produces shell classes/IDs reused by Tasks 2–3:
  - `<a class="skip-link" href="#main">skip to content</a>`, `<aside class="sidebar">` containing `<nav class="side-nav" aria-label="Primary">`, `<header class="mobile-bar">`, `<button class="menu-toggle" id="menuToggle" type="button" aria-expanded="false" aria-controls="mobile-menu">`, `<div class="mobile-menu" id="mobile-menu" role="dialog" aria-modal="true" aria-label="Site navigation" hidden>` containing `<nav class="mobile-nav" aria-label="Mobile primary">`, `<main id="main" class="page">`, `<footer class="site-footer">` (socials in `<nav aria-label="Social links">`), `<script src="scripts.js" defer></script>`.
  - Home sections: `<section class="section" id="<id>" aria-labelledby="<id>-title">` with each `<h2 id="<id>-title">`; section IDs in order `hero`, `profile`, `about`, `skills`, `contacts`.
  - Sidebar links: `a.side-link` with `.is-active` and `aria-current`; mobile overlay links: `a.mobile-link`. Group labels: `.group-label`. Social wrappers: `.socials` in both sidebar and overlay (`margin-top: auto` pins them to the bottom of each column).
  - CSS classes for interior pages: `.page-header`, `.page-prompt`, `.page-title`, `.section-head`, `.section-index`, `.empty-state`, `.pill`, `.tag-list`, `.tag`, `.btn`, `.btn-primary`, `.btn-quiet`.
  - JS function names: `initMobileMenu()`, `initScrollSpy()`, `initCopyEmail()` — all called from one `DOMContentLoaded` listener; no ES module syntax.
  - Test helpers in `tests/test_site.py`: `ROOT`, `read(name)`, `parse(name)` returning a page object with `.ids` (live IDs outside templates), `.elements` (list of `(tag, attrs)` excluding inert template content), `.visible_text`, `.links`, `.has_template(template_id)`, and `css()`.

- [ ] **Step 1: Create `tests/test_site.py` with stdlib helpers and the Task 1 failing tests**

Helpers: use `html.parser.HTMLParser`; ignore `handle_data` while inside `<template>`; collect element tags/attrs; normalize whitespace for text checks. No third-party imports.

Add these tests with exact assertions:
- `test_home_shell_and_links`
  - `index.html` has `lang="en"`, `<meta name="color-scheme" content="dark">`, Google Fonts link containing `Geist`, `Geist+Mono`, `Source+Serif+4` and not `Geist+Pixel`; no `font-awesome` or `cdnjs` string.
  - Exactly one `<h1>`; collapsed lowercase text equals `jansen talento almoete`.
  - `main#main` exists; skip link `href="#main"`; script `src="scripts.js"` with `defer`; zero inline `<script>` elements with body text.
  - `.section` IDs in DOM order are `["hero", "profile", "about", "skills", "contacts"]`.
  - Sidebar hrefs + visible labels in order: `index.html#hero`/`hero`, `index.html#profile`/`profile`, `index.html#about`/`short about`, `index.html#skills`/`skills`, `index.html#contacts`/`contacts`, `Projects.html`/`projects`, `Tools.html`/`tools`; socials `github`, `facebook`, `telegram` present with the exact URLs from the spec.
  - `button#menuToggle` has `aria-controls="mobile-menu"` and `aria-expanded="false"`; `#mobile-menu` exists with `hidden`; overlay contains the same 7 hrefs in mobile links plus the 3 socials.
  - No `href="#"` anywhere.
- `test_home_content`
  - Quick fact labels/values: Location/`Philippines based`; Specialization/`Backend, frontend, and tech support`; Availability/`Open for freelance projects and tech support`; Current Role/`Junior Developer`. Visible text contains neither `Experience` nor `N/A`.
  - Hero contains `Full Stack Developer | Tech Support`, `open for freelance projects and tech support`, a `mailto:`-free link to `#contacts` (`href="#contacts"`), and a link to `Projects.html`.
  - `.about-copy` exists with exactly two `<p>` children; text includes `University of Camarines Norte`, `UX and UI design`, and `tech support enthusiast`.
  - Skill categories present: `TECHNOLOGIES`, `TOOLS & PLATFORMS`, `TECH SUPPORT SKILLS`, `SOFT SKILLS`; all items from spec section 8.2 present (spot-check `Java`, `OmniRoute`, `Hardware Repair`, `Attention to Detail`).
  - Contact hrefs: `mailto:grimconrad07@gmail.com`, `https://t.me/loki_look`; copy button `data-copy="grimconrad07@gmail.com"`; an element with `aria-live="polite"` exists.
  - Profile image `src="img/mypic.jpg"`, non-empty alt `Jansen Talento Almoete`, `width="1080"`, `height="1080"`, and `decoding="async"`.
- `test_css_tokens_and_legacy_removed`
  - `STYLE.css` includes every exact token value from Global Constraints, `color-scheme: dark`, `.sidebar { ... overflow-y: auto; ... }` with `.socials { ... margin-top: auto; ... }`, `.mobile-menu { ... overflow-y: auto; ... }`, `.mobile-menu[hidden]` with `display: none`, `.mobile-bar { ... position: fixed; ... }`, `:focus-visible`, `prefers-reduced-motion: reduce`, `1024px`, and `.skip-link` (brace-matched regex checks).
  - Forbidden legacy strings absent: `liquid-glass`, `Arial`, `#4facfe`, `background.jpg`, `font-awesome`, `cdnjs`.
- `test_scripts_contract`
  - `scripts.js` contains function names `initMobileMenu`, `initScrollSpy`, `initCopyEmail`, the five home section IDs, `Escape`, `aria-expanded`, `navigator.clipboard.writeText`, `execCommand`, `Tab`, `resize`, `inert`, and `textContent` (for button/status updates).
  - Clipboard call sits inside a `try` block; a failure branch sets status text containing `Copy failed`.
  - Legacy identifiers `carousel`, `prevSlide`, `nextSlide`, `navToggle` are absent.

- [ ] **Step 2: Run Task 1 tests to confirm they fail**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k home -v`
Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k css_tokens -v`
Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k scripts_contract -v`
Expected: FAIL — old pages lack the new shell; old CSS has legacy tokens; old JS has carousel/nav code.

- [ ] **Step 3: Rewrite `STYLE.css` — tokens, base, shell, and home styles**

Implement spec sections 9 and 10 in one stylesheet (no `@import`; fonts come from HTML `<link>`):
- Base: dark-only token block, `color-scheme: dark`, body Geist 15px/1.6 `--ink` on `--bg`, selection colors, 6px scrollbar, `:focus-visible` ring, reduced-motion override, `html { scroll-behavior: smooth; }`, reset.
- Typography: mono micro-label utility (10–11px, uppercase, +0.1em tracking), `.page-title` (lowercase ~3rem desktop / 2.25rem mobile, tracking ~0.04em, Geist Mono 500), `.section-head`/`.section-index` (`NN — label`), `.about-copy` Source Serif 4 17px/1.75 max 42rem, link underline 25% opacity / 2px offset → full on hover, external arrow spacing.
- Shell: `.skip-link` (visually hidden until focus), `.sidebar` fixed 14rem flex column with 1px right hairline, `overflow-y: auto`, brand block, group labels, `.side-link` 36px min-height with leading `>` only when `.is-active`/`aria-current`, `.socials` pinned bottom via `margin-top: auto`. `.page` wrapper with `margin-left: 14rem` at ≥1024px, max-width 56rem centered, padding as spec. `.mobile-bar` fixed top, 64px, 90% bg + blur, hairline bottom; `.mobile-menu` fixed under bar, solid `--bg`, flex column, `overflow-y: auto`, links ≥44px with Geist Mono ~20px, `.mobile-menu[hidden] { display: none; }`. Hide `.mobile-bar` ≥1024px; hide `.sidebar` <1024px. `.site-footer` hairline top, mono 11px, flex wrap.
- Home: hero with prompt `~/jansen`, status row + pulsing `.status-dot` (1.8s), actions, top-right masked halftone pseudo-element (9px dot grid, radial mask, inside clipped hero). Profile two-column grid with photo radius 16px + strong hairline + corner dot field masked; facts 2×2 hairline grid (1px dividers both axes, no gaps; 1 col <560px). Short about/Skills (2×2 cards, 1 col <640px, 16px radius, faint `--bg-elev` fill, hairline list rows, no hover lift)/Contacts card with rows, copy button and status. Entrance keyframes + stagger custom property, capped ~330ms.
- Interior classes for Tasks 2–3: `.page-header`, `.page-prompt`, `.page-title`, `.empty-state` (hairline card, 16px radius, `--bg-elev`), `.pill` (fully rounded, mono 9–11px uppercase; accent variant for `in progress`), `.tag-list`/`.tag` (pill outline), `.btn-primary` (burgundy fill, ink/background text, radius 8px, min-height 44px, hover `--accent-hover`), `.btn-quiet`.
- No glassmorphism, no Arial, no gradient blue buttons, no references to `img/background.jpg`, no glow.

- [ ] **Step 4: Rewrite `index.html` with the shared shell and five anchored sections**

Build `<head>` (charset, viewport, title `Jansen Talento Almoete | Portfolio`, description, `color-scheme` meta, Google Fonts preconnect + stylesheet, `STYLE.css`), skip link, sidebar, mobile bar, overlay, `<main id="main" class="page">`, footer, deferred script. Use exact spec copy from section 8.2 (including the two-paragraph `.about-copy` draft), exact facts, exact skills, exact social/contact URLs. Sidebar + overlay share the same 7 links and 3 socials; footer repeats `© 2026 Jansen Talento Almoete` and socials. Section headers use `01 — hero` through `05 — contacts`; each `<section>` has `aria-labelledby` pointing at its `<h2>` ID (`hero-title` … `contacts-title`). No `aria-current` hardcoded on home (JS sets it); `hero` gets active state on load. Do not include any page-specific inline script.

- [ ] **Step 5: Rewrite `scripts.js` with the three initializers**

Implement spec section 10:
- `initMobileMenu()`: toggle `aria-expanded`, `hidden`, body `overflow: hidden`, label Open/Close, focus first mobile link, optional `inert` on page content, Escape closes + restores focus, Tab/Shift+Tab focus trap across toggle + visible overlay links, close on overlay link click, close on resize to `≥1024px`.
- `initScrollSpy()`: return early when no home section links exist; rAF-throttled scroll handler or `IntersectionObserver`; set `.is-active` + `aria-current="location"` on matching `.side-link[href$="#<id>"]` and `.mobile-link[href$="#<id>"]`; remove from others; default and top state `hero`; bottom state `contacts`.
- `initCopyEmail()`: find `[data-copy]`; click handler wraps `navigator.clipboard.writeText(value)` in `try`; on rejection/absence use hidden textarea + `document.execCommand('copy')`; compare returned boolean; success sets button text `copied` for 2s + status `Email copied to clipboard.`; failure sets status `Copy failed. Email: grimconrad07@gmail.com`; restore button text and guard repeated clicks.
- Initialize all three from one `DOMContentLoaded` listener; no carousel/slide code, no inline event attributes.

- [ ] **Step 6: Run Task 1 tests and syntax check**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k home -v`
Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k css_tokens -v`
Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k scripts_contract -v`
Run: `node --check scripts.js`
Expected: all PASS; `node --check` exits 0 with no output.

- [ ] **Step 7: Commit Task 1**

```bash
git add STYLE.css index.html scripts.js tests/test_site.py
git commit -m "feat: redesign portfolio shell and home page"
```

---

### Task 2: Projects page

**Files:**
- Modify: `Projects.html`, `tests/test_site.py`

**Interfaces:**
- Consumes: Task 1 shell markup/classes (sidebar, mobile bar/overlay, footer, `.page-header`, `.page-title`, `.section-head`, `.empty-state`, `.pill`, `.site-footer`) and `scripts.js`.
- Produces: `Projects.html` with `aria-current="page"` and `.is-active` on the `projects` sidebar/mobile links; renders only the coming-soon card; old draft markup stored inside `<template id="projects-draft" hidden>`.

- [ ] **Step 1: Add failing Projects tests to `tests/test_site.py`**

- `test_projects_coming_soon_and_draft_preserved`
  - Page has `h1` text `projects`; visible text contains `coming soon` and `Selected work is being written up. Check back soon.`; an `.empty-state` element and a status pill reading `in progress` exist.
  - Visible text (outside templates) does not contain `Percky`, `MoniStock`, `Live Demo`, `Code`, or `Team MoniStock`.
  - `<template id="projects-draft"` exists; its raw HTML contains `The Percky's Website`, `MoniStock`, `Team MoniStock`, and the old `project-card` markup.
  - No live `href="#"` (outside the template); zero live `.project-card` or `.carousel` elements outside the template.
- `test_projects_shell_and_active_state`
  - Same 7 sidebar hrefs/labels in order and same 3 socials; mobile overlay present.
  - `.side-link` and `.mobile-link` for `Projects.html` carry `aria-current="page"` and `.is-active`; no home anchor link or `Tools.html` link carries `aria-current`.

- [ ] **Step 2: Run Projects tests to confirm they fail**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k projects -v`
Expected: FAIL — old page has the coming-soon heading but no shared shell, no `projects-draft` template, and live/dead link structure differs.

- [ ] **Step 3: Rewrite `Projects.html`**

Use the Task 1 shell. `<head>` title `Projects | Jansen Talento Almoete`; no Font Awesome. Main: page prompt `~/jansen/projects`; `<h1 class="page-title">projects</h1>`; section header `01 — status`; `.empty-state` with `.pill` `in progress`, `<h2>coming soon</h2>`, paragraph `Selected work is being written up. Check back soon.`; no project cards, carousel, or buttons. Set `aria-current="page"` + `.is-active` on both sidebar and overlay `projects` links. Append `<template id="projects-draft" hidden>` containing a clean copy of the old draft content (carousel slides: The Percky's Website, Progress, Team MoniStock; project cards: Percky's Website and MoniStock with their original descriptions/tech spans) — inert and never rendered. Keep the same footer and deferred script.

- [ ] **Step 4: Run Projects tests**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k projects -v`
Expected: PASS.

- [ ] **Step 5: Commit Task 2**

```bash
git add Projects.html tests/test_site.py
git commit -m "feat: redesign projects page with coming-soon state"
```

---

### Task 3: Tools page

**Files:**
- Create: `Tools.html`
- Modify: `tests/test_site.py`

**Interfaces:**
- Consumes: Task 1 shell/CSS and `scripts.js`; same active-state contract as Task 2.
- Produces: `Tools.html` with sidebar/mobile `tools` links marked `aria-current="page"` + `.is-active`; coming-soon card with the six planned category tags.

- [ ] **Step 1: Add failing Tools tests to `tests/test_site.py`**

- `test_tools_coming_soon_and_categories`
  - `Tools.html` exists; `h1` text `tools`; visible text contains `coming soon`, `A catalog of the gear and tools I use as a developer is on the way.`, and `.empty-state` + `.pill` `in progress`.
  - Visible text lists exactly the six category tags in order: `laptop`, `phone`, `audio`, `keyboard`, `mouse`, `cables` (collect `.tag` elements).
  - Visible text does not contain `MacBook`, `iPhone`, `ThinkPad`, `Keychron`, or price symbols `$`.
  - No `href="#"`.
- `test_tools_shell_and_active_state`
  - Same 7 sidebar hrefs/labels in order, same 3 socials, mobile overlay present.
  - `.side-link` and `.mobile-link` for `Tools.html` carry `aria-current="page"` + `.is-active`; no other nav item carries `aria-current`.

- [ ] **Step 2: Run Tools tests to confirm they fail**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k tools -v`
Expected: FAIL — `Tools.html` missing.

- [ ] **Step 3: Create `Tools.html`**

Mirror `Projects.html` shell. `<head>` title `Tools | Jansen Talento Almoete`; no Font Awesome. Main: page prompt `~/jansen/tools`; `<h1 class="page-title">tools</h1>`; section header `01 — status`; `.empty-state` with `.pill` `in progress`, `<h2>coming soon</h2>`, paragraph `A catalog of the gear and tools I use as a developer is on the way.`; mono label `planned categories`; `.tag-list` with six `.tag` spans: `laptop`, `phone`, `audio`, `keyboard`, `mouse`, `cables`. Mark `tools` active in sidebar and overlay. No product names, models, images, or purchase links.

- [ ] **Step 4: Run Tools tests**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k tools -v`
Expected: PASS.

- [ ] **Step 5: Commit Task 3**

```bash
git add Tools.html tests/test_site.py
git commit -m "feat: add tools page with coming-soon catalog"
```

---

### Task 4: Cross-page contract, accessibility checks, and full verification

**Files:**
- Modify: `tests/test_site.py`; polish `STYLE.css`, `index.html`, `Projects.html`, `Tools.html`, or `scripts.js` only where a check fails.

**Interfaces:**
- Consumes: all three pages, `STYLE.css`, `scripts.js`, Task 1 test helpers.
- Produces: full cross-page test coverage and a verified, committed final state.

- [ ] **Step 1: Add failing/passing cross-page tests to `tests/test_site.py`**

- `test_cross_page_internal_links_and_no_dead_hrefs`
  - For each page, ignoring inert template content, every live local `href`/`src` (not `http(s):`, `mailto:`, `tel:`, `#`) resolves to an existing file under `ROOT`; a `#fragment` exists in the target page's live IDs (empty path targets current page).
  - No live `href="#"`; every external `<a>` link (not `<link>` font/preconnect resources) has `target="_blank"` and `rel` containing both `noopener` and `noreferrer`.
- `test_cross_page_shared_shell_consistency`
  - All three pages have identical sidebar link hrefs/labels/order, identical overlay link hrefs/labels/order, the same 3 social URLs in sidebar/mobile/footer, skip link `#main`, `main#main`, one `h1`, `lang="en"`, `color-scheme` meta, Google Fonts link (3 families, no Pixel, no Font Awesome), and `<script src="scripts.js" defer>`.
- `test_cross_page_unique_ids`
  - No duplicate `id` values among live elements on any page (IDs inside `<template>` are ignored).
- `test_accessibility_contract`
  - Each page has `aria-label` on sidebar (`Primary`) and mobile (`Mobile primary`) primary nav and on the footer social nav, `aria-controls`/`aria-expanded` on the menu toggle, `aria-modal="true"` + `role="dialog"` + `aria-label="Site navigation"` on the overlay, and at least one `aria-live="polite"` region.
  - Home sections each have `aria-labelledby` resolving to the section's `<h2>` ID; footer contains `© 2026 Jansen Talento Almoete`.
  - `STYLE.css` contains `outline`/`:focus-visible`, `prefers-reduced-motion: reduce`, `scroll-behavior: smooth` (and auto in reduced-motion block), and `scroll-margin-top`.
  - JS wraps clipboard call with try/catch and has Tab focus trap, Escape close, and resize close.

- [ ] **Step 2: Run the new cross-page tests; fix root causes until green**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k cross_page -v`
Run: `python3 -m unittest discover -s tests -p 'test_site.py' -k accessibility -v`
Expected: PASS after fixes. If a fragment, duplicate ID, active state, or external rel is wrong, fix it in the HTML/JS source, not by weakening the test.

- [ ] **Step 3: Run the full automated suite and static server smoke test**

Run:
```bash
python3 -m unittest discover -s tests -p 'test_site.py' -v
node --check scripts.js
python3 -m http.server 8000 --bind 127.0.0.1
```
In a second shell:
```bash
for p in index.html Projects.html Tools.html STYLE.css scripts.js; do
  curl -s -o /dev/null -w "$p %{http_code}\n" "http://127.0.0.1:8000/$p"
done
```
Expected: all tests PASS; `node --check` exits 0; every URL returns `200`; server stops after the smoke test.

- [ ] **Step 4: Manual browser pass (human-visible checks the unit tests cannot render)**

Open `http://127.0.0.1:8000/index.html` in a real browser and check:
- At 375px, 768px, 1023px: sidebar hidden, top bar visible, overlay opens via button, closes via Escape/toggle/link, Tab cycles inside overlay, background does not scroll; at 1024px and 1440px: fixed sidebar visible, content not overlapped.
- At 320×568 and 1440×600: overlay/sidebar scroll internally; close toggle and socials remain reachable.
- Anchor jumps clear the mobile bar; scrollspy highlights `hero` at top and `contacts` at bottom; Projects/Tools highlight their own link.
- Copy email under normal permission shows `copied` + status message; test with clipboard blocked/insecure fallback and confirm failure message plus usable mailto. (If browser automation is unavailable, record this as "manual browser pass pending" in the final report rather than claiming it passed.)
- Reduced-motion emulation stops entrance animation, pulse, and smooth scrolling.
- Fonts are Geist/Geist Mono/Source Serif 4 (About paragraphs serif only); burgundy appears only as accent; halftone only in hero and photo edge; no horizontal scrollbar at 320px.
- Spot-check the token contrast ratios from spec section 9.1 (ink/bg 17.27:1, muted/bg 8.33:1, faint/bg 5.27:1, accent-text/bg 7.96:1, ink/accent 6.99:1) against the computed styles in the browser.

- [ ] **Step 5: Commit final tests/fixes**

```bash
git add tests/test_site.py STYLE.css index.html Projects.html Tools.html scripts.js
git commit -m "test: verify portfolio redesign contracts"
```
(If no production file changed in this task, commit only `tests/test_site.py`.)

---

## Verification summary

- Automated: `python3 -m unittest discover -s tests -p 'test_site.py' -v` (all green), `node --check scripts.js` (exit 0), local HTTP 200 for all five files.
- Manual: responsive/keyboard/clipboard/reduced-motion checklist from Task 4 Step 4; report anything not actually run.
- Final report must state what was skipped or not browser-tested and any residual risk.
