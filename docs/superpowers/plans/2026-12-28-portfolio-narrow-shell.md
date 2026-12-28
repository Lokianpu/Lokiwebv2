# Portfolio Narrow Shell Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Narrow and center the whole portfolio inside one rounded shell, merge the old hero and profile into a single top `profile` welcome section with a small softly faded portrait, and reduce the type and spacing scale across all three pages.

**Architecture:** Add a shared `.site-shell` wrapper around sidebar, mobile bar, overlay, main, and footer on all three static pages. On desktop the shell is a centered two-column grid (12rem sticky sidebar + 42rem reading column); below 1024px it is one column with a sticky top bar and full-screen overlay. `scripts.js` drops `hero` from scrollspy; tests are updated first.

**Tech Stack:** Vanilla HTML, CSS, JavaScript; Python stdlib `unittest`; no build step or dependencies.

**Spec:**
- `docs/superpowers/specs/2026-12-28-portfolio-narrow-shell-design.md` (binding for this change)
- `docs/superpowers/specs/2026-12-28-portfolio-redesign-design.md` (base visual system and behavior; addendum supersedes conflicting layout/profile/type parts)

## Global Constraints

- Vanilla HTML/CSS/JS only; no framework, build step, package manifest, or new dependencies.
- Dark-only theme; keep all existing color tokens unchanged.
- Keep copy facts, social URLs, email, Telegram, and coming-soon text unchanged; no invented content or gear.
- Keep `img/*` untouched. Keep `<template id="projects-draft" hidden>` in `Projects.html` untouched.
- Fonts: Geist (body/UI), Geist Mono (titles/name/labels/nav/buttons/tags), Source Serif 4 (short-about only). No Font Awesome or cdnjs.
- `tests/test_site.py` stays at repo root, stdlib only, not linked from the site.
- Preserve mobile overlay behavior, copy-email behavior, skip link, reduced motion, and touch targets: ≥44px mobile, ≥36px desktop sidebar/footer links, copy button ≥44px.
- Work on `feature/portfolio-redesign`; commit locally, do not push.

## Review Focus

- Centered shell with sidebar and main both inside it at 640–1920px; no horizontal overflow at 280px, 320px, 1024px, or 1440px, and no clipped sticky sidebar/bar.
- Portrait fade shows no hard square/circle edge, no border, no background tile, and no halftone dots showing through; face stays legible at 140–190px.
- Mobile overlay at 375×667 and 320×568 stays usable over the sticky bar, still traps focus, closes on Escape/link/resize, and returns focus.
- Removing `hero` leaves scrollspy correct: top = `profile`, bottom = `contacts`; interior pages still highlight `projects`/`tools`; no `#hero` link remains.
- Long name/email at 280px wraps without overflow, and clicking `profile` from any page lands at the top welcome view.

---

### Task 1: Narrow shell, merged profile welcome, reduced scale

**Files:**
- Modify: `tests/test_site.py`
- Modify: `index.html`, `Projects.html`, `Tools.html`
- Modify: `STYLE.css`
- Modify: `scripts.js`

**Interfaces:**
- Consumes: existing `parse`, `css_block`, `css_media_block`, `collapse`, `read`, `css` helpers in `tests/test_site.py`.
- Produces: `.site-shell` wrapper on all pages; home sections `["profile","about","skills","contacts"]`; nav links `profile` → `index.html#profile`, `short about`, `skills`, `contacts`, `projects`, `tools`; `.profile-welcome`, `.profile-photo`, `.profile-identity`, `.profile-role`, `.profile-socials`, `.profile-actions`, `.profile-facts`; scrollspy ids `['profile','about','skills','contacts']`.

- [ ] **Step 1: Update the static tests for the approved contract**

In `tests/test_site.py`:
- Set `NAV_LINKS` to `index.html#profile` / `profile`, `index.html#about` / `short about`, `index.html#skills` / `skills`, `index.html#contacts` / `contacts`, `Projects.html` / `projects`, `Tools.html` / `tools`.
- Set `HOME_SECTIONS = ["profile", "about", "skills", "contacts"]`.
- Replace `test_css_tokens_desktop_width_beside_sidebar` with `test_narrow_centered_shell_layout` asserting:
  - tokens `--sidebar-width: 12rem;`, `--reading-width: 42rem;`, `--shell-max: 70rem;` exist;
  - `.site-shell` has `max-width: var(--shell-max)` and `margin-inline: auto`;
  - `.page` and `.site-footer` have `max-width: var(--reading-width)`;
  - in the `min-width: 1024px` media block, `.site-shell` has `grid-template-columns: var(--sidebar-width) minmax(0, var(--reading-width))`, `.sidebar` has `position: sticky`, `grid-column: 1`, `grid-row: 1 / span 2`, `.page` and `.site-footer` have `grid-column: 2`, and desktop `.page` has no `margin-left: max(`;
  - `.mobile-bar` uses `position: sticky`;
  - `.sidebar` keeps `overflow-y: auto`, `.socials` keeps `margin-top: auto`, `.mobile-menu` keeps `overflow-y: auto`.
- Replace the hero block in `test_home_content` with profile assertions: `#profile` is the first section; its h2 text is `01 — profile`; it holds the page h1, role `Full Stack Developer | Tech Support`, status text, links `#contacts`, `Projects.html`, GitHub, Facebook, Telegram, and the `img/mypic.jpg` image with existing alt/width/height/decoding; other section h2s are `02 — short about`, `03 — skills`, `04 — contacts`; `hero` is not in `page.ids`.
- Add `test_profile_portrait_and_welcome`:
  - `index.html` contains no `hero` id; `profile.find_all("img")` has one `img/mypic.jpg`.
  - CSS `.profile-photo img` has `border: 0`, `border-radius: 50%`, `mask-image: radial-gradient`, `-webkit-mask-image: radial-gradient`, and no `border: 1px`; CSS has no `.profile-photo::before`.
  - CSS `.profile-photo` width uses `clamp(140px`; `min-width: 760px` media has `.profile-welcome` with a `190px` column max.
- Add `test_reduced_type_scale`: `body` `font-size: 14px`; `.about-copy` `font-size: 15.5px` and `line-height: 1.7`; `.section-head` `font-size: 11px`; `.group-label, .mono-label` rule `font-size: 9.5px`; `#profile h1` and `.page-title` font-size `clamp(...2.4rem)`; `.profile-role` font-size `clamp(...0.95rem)`.
- In `test_cross_page_shared_shell_consistency`, assert each page has exactly one `div.site-shell`, and it contains the sidebar, mobile bar, overlay, `main#main`, and footer; assert `#hero` is absent from every page's raw HTML.
- In `test_scripts_contract`, keep the `HOME_SECTIONS` loop (now four ids) and assert no quoted `hero` id remains in `scripts.js`.

- [ ] **Step 2: Run the tests and confirm they fail**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -v`
Expected: failures for missing `.site-shell`, missing `#profile`, old nav labels, old CSS width/size rules.

- [ ] **Step 3: Add the shell wrapper and update navigation in all three HTML files**

Wrap the sidebar, mobile bar, mobile menu, main, and footer in `<div class="site-shell">…</div>` after the skip link on `index.html`, `Projects.html`, and `Tools.html`. Add the closing `</div>` before `<script src="scripts.js" defer></script>`.

In sidebar and mobile overlay navigation on all pages, replace the five-link home group with four links in this order:
- `profile` → `index.html#profile`
- `short about` → `index.html#about`
- `skills` → `index.html#skills`
- `contacts` → `index.html#contacts`

Keep group labels `index`, `pages`, `socials`, the `pages` links, social links, and interior active states. On `index.html`, put `is-active` on the `profile` sidebar and overlay links.

- [ ] **Step 4: Rebuild the home `#profile` welcome section in `index.html`**

Replace both `#hero` and the old `#profile` with one first section:

```html
<section class="section" id="profile" aria-labelledby="profile-title">
  <p class="profile-prompt">~/jansen</p>
  <h2 class="section-head" id="profile-title"><span class="section-index">01</span> — profile</h2>
  <div class="profile-welcome">
    <figure class="profile-photo">
      <img src="img/mypic.jpg" alt="Jansen Talento Almoete" width="1080" height="1080" decoding="async">
    </figure>
    <div class="profile-identity">
      <h1>jansen talento almoete</h1>
      <p class="profile-role">Full Stack Developer | Tech Support</p>
      <p class="status"><span class="status-dot" aria-hidden="true"></span>open for freelance projects and tech support</p>
      <ul class="profile-socials" aria-label="Profile social links">
        <li><a href="https://github.com/Lokianpu" target="_blank" rel="noopener noreferrer">github <span aria-hidden="true">↗</span></a></li>
        <li><a href="https://www.facebook.com/share/1AEnC8ebvX/?mibextid=wwXIfr" target="_blank" rel="noopener noreferrer">facebook <span aria-hidden="true">↗</span></a></li>
        <li><a href="https://t.me/loki_look" target="_blank" rel="noopener noreferrer">telegram <span aria-hidden="true">↗</span></a></li>
      </ul>
      <div class="profile-actions">
        <a class="btn btn-primary" href="#contacts">get in touch</a>
        <a class="btn-quiet" href="Projects.html">view projects <span aria-hidden="true">↗</span></a>
      </div>
    </div>
  </div>
  <div class="profile-facts">
    <h3 class="group-label">quick facts</h3>
    <dl class="facts"><!-- same four fact rows as before, no Experience row --></dl>
  </div>
</section>
```

Renumber existing home section headers to `02 — short about`, `03 — skills`, `04 — contacts`; keep their content, IDs (`about`, `skills`, `contacts`), and `aria-labelledby` values unchanged.

- [ ] **Step 5: Update scrollspy in `scripts.js`**

Change `initScrollSpy()` ids to `['profile', 'about', 'skills', 'contacts']`. Do not change mobile menu or copy-email logic.

- [ ] **Step 6: Update `STYLE.css` for shell, profile, scale, and spacing**

Use these exact values and selectors:

- Tokens: `--sidebar-width: 12rem; --reading-width: 42rem; --shell-max: 70rem; --shell-pad-x: clamp(1rem, 4vw, 3.5rem); --shell-pad-y: clamp(1.5rem, 4vh, 2.5rem);` Keep palette, fonts, radii, motion tokens unchanged.
- Base `body`: `font-size: 14px; line-height: 1.6`.
- `.site-shell`: `width: 100%; max-width: var(--shell-max); margin-inline: auto; background: var(--bg-elev); padding: 0 var(--shell-pad-x) 1.5rem;`.
- ≥640px `.site-shell`: `width: min(calc(100% - 2rem), var(--shell-max)); margin: 1rem auto; padding: var(--shell-pad-y) var(--shell-pad-x) 1.75rem; border: var(--hairline); border-radius: var(--radius-card); min-height: calc(100dvh - 2rem);`.
- `.page`: `width: 100%; max-width: var(--reading-width); margin-inline: auto; padding: 1.75rem 0 0;` (no inline padding; shell supplies gutters).
- `.site-footer`: `width: 100%; max-width: var(--reading-width); margin: clamp(2.75rem, 6vw, 4.5rem) auto 0; padding: 1.25rem 0 0.5rem; font-size: 10.5px;` keep flex layout, hairline top, social links, min-heights (36px desktop, 44px <1024px).
- `.mobile-bar`: `position: sticky; top: 0;`; full shell-width strip via `margin: 0 calc(-1 * var(--shell-pad-x)); padding: 0 var(--shell-pad-x);`; keep 64px height, blur, border, 44px brand/toggle. Remove fixed full-viewport rules.
- `.mobile-menu`: `position: fixed; inset: 0;` below the bar (`z-index: 45`); padding-top `calc(var(--mobile-bar-height) + 1.25rem)`; shell gutters via `var(--shell-pad-x)`; direct children `width: 100%; max-width: var(--reading-width); margin-inline: auto;`. Keep hidden rule, scroll, focus styling. Keep overlay socials ≥44px.
- ≥1024px: `.sidebar` becomes visible grid item: `grid-column: 1; grid-row: 1 / span 2; position: sticky; top: var(--shell-pad-y); align-self: start; height: calc(100dvh - 2 * var(--shell-pad-y)); max-height: calc(100dvh - 2 * var(--shell-pad-y)); overflow-y: auto; padding: 0 1.25rem 0 0; border-right: var(--hairline); background: transparent;` (no fixed positioning, no viewport-edge width). `.site-shell` is `display: grid; grid-template-columns: var(--sidebar-width) minmax(0, var(--reading-width)); justify-content: center; column-gap: clamp(1.5rem, 4vw, 3rem); align-items: start;`. `.page` is `grid-column: 2; grid-row: 1; max-width: none; margin: 0; padding: 0;`. `.site-footer` is `grid-column: 2; grid-row: 2; max-width: none; margin: clamp(2.75rem, 6vw, 4.5rem) 0 0; padding: 1.25rem 0 1rem;`. Hide `.mobile-bar` and `.mobile-menu`. Remove desktop `.page:has(.page-header)` / `body:has(.page-header)` width rules.
- Sidebar alignment: brand, group labels, nav links, and social links left-align at `1rem` inside the column; keep 36px link/social/brand targets, active `>` marker, group hairline before `pages`, socials pinned bottom with top hairline.
- Profile: replace `.profile-grid` with `.profile-welcome` (`display: grid; grid-template-columns: 1fr; gap: 1.25rem; align-items: center; justify-items: start;`); ≥760px `.profile-welcome { grid-template-columns: clamp(150px, 18vw, 190px) minmax(0, 1fr); gap: clamp(1.5rem, 4vw, 2.5rem); }`.
- `.profile-photo`: `position: relative; width: clamp(140px, 38vw, 160px); max-width: none; padding: 0; margin: 0;`; ≥760px `width: 100%; max-width: 190px;`. Delete `.profile-photo::before`.
- `.profile-photo img`: `width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border: 0; border-radius: 50%; background: transparent; -webkit-mask-image: radial-gradient(circle closest-side at 50% 45%, #000 0%, #000 62%, transparent 100%); mask-image: radial-gradient(circle closest-side at 50% 45%, #000 0%, #000 62%, transparent 100%);`.
- `.profile-identity`: flex column, `min-width: 0; align-items: flex-start;`. `#profile h1`: Geist Mono 500 lowercase, `font-size: clamp(1.65rem, 3.6vw, 2.4rem)`, line-height 1.08, letter-spacing 0.04em, margin-top 0.35rem. `.profile-role`: mono, `font-size: clamp(0.84rem, 1.5vw, 0.95rem)`, line-height 1.45, muted, margin-top 0.8rem. `.status`: margin-top 0.8rem, font-size 11.5px. `.profile-socials`: inline flex list, wrap, gap 0.25rem 1rem, margin-top 0.9rem; links mono 11px muted, no underline, min-height 36px. `.profile-actions`: flex wrap, gap 0.65rem 1rem, margin-top 0.9rem.
- `#profile` halftone: keep one masked dot field top-right behind content (`width: min(24rem, 58%); height: 78%; right: -0.5rem; top: -0.5rem; background-size: 8px 8px;`, radial mask at `82% 12%`), never behind the portrait. No dots on photo or interior pages.
- `.profile-facts`: margin-top 1.5rem; label margin-bottom 0.45rem. `.facts`: 1 column base, 2 columns at ≥360px, 4 columns at ≥760px; hairline grid; `.fact` padding `0.7rem 0.8rem 0.75rem`; `.fact-label` 9.5px; `.fact-value` Geist 13px line-height 1.4.
- Type scale: group/mono/fact/contact labels 9.5px; prompts 11px; `.section-head` 11px; `.page-title` `clamp(1.75rem, 3.2vw, 2.4rem)`; remove the 3rem page-title override; `.profile-prompt` replaces `.hero-prompt`; `.btn`/`.btn-quiet` font-size 11px, `.btn` padding `0 1rem`, both min-height 44px; `.about-copy` 15.5px / 1.7, `p + p` margin-top 1.15em; skill title 10.5px, skill list item 14px with 0.55rem padding, skill card padding `1rem 1rem 0.15rem`, gap 0.85rem; contact row padding 0.95rem 1rem, ≥560px columns `5.5rem minmax(0, 1fr)` gap 0.85rem; contact value link 13px; copy button 10.5px / min-width 7.5rem / min-height 44px; copy status 10.5px; empty state padding `clamp(1.25rem, 4vw, 1.75rem)`, background `var(--surface)`, h2 max 1.6rem, paragraph 14px, pill 9.5px, tag 10px / min-height 28px.
- Cards: `.skill-card`, `.contact-card`, `.empty-state` use `background: var(--surface)` instead of `var(--bg-elev)` so they contrast with the shell.
- Section rhythm: `.section` padding-top `clamp(2.75rem, 6vw, 4.5rem)`; `.section-head` margin-bottom 1.15rem; `.page-header` margin-bottom `clamp(1.75rem, 4vw, 2.5rem)`, gap 0.45rem. `.page > .section:first-child` still has no top padding.
- Mobile overlay links: 18px (down from 20px), 44px targets; mobile socials 13px, 44px targets.
- Remove all `.hero-*`, `.profile-grid`, `.profile-photo::before`, and `#hero` rules. Update animation stagger variables to `#profile: 0ms`, `#about: 70ms`, `#skills: 140ms`, `#contacts: 210ms`; footer 210ms; keep reduced-motion overrides.

- [ ] **Step 7: Run tests and syntax check**

Run: `python3 -m unittest discover -s tests -p 'test_site.py' -v`
Expected: all tests pass. Fix root causes; do not weaken assertions.

Run: `node --check scripts.js`
Expected: exit 0.

- [ ] **Step 8: Browser verification pass**

Serve `LokiWebSite/` with `python3 -m http.server 8765 --bind 127.0.0.1`, then verify in headless Chromium:
- zero horizontal overflow at 280×653, 320×568, 375×667, 430×932, 640×800, 768×1024, 1023×768, 1024×768, 1280×800, 1440×900, 1920×1080;
- at ≥1024 the sidebar and main both sit inside the rounded shell, sidebar is sticky, main is ~42rem or less and centered in its column, and no content escapes the shell; at <1024 the mobile bar is sticky inside the shell and overlay content aligns to shell gutters;
- at 1440×900 the portrait is ≤190px, has `border: 0`, circular soft fade (`mask-image` computed), no `.profile-photo::before`, and no halftone dots visible over the face; name ≤2.4rem, body 14px, about 15.5px, all three fonts loaded;
- scrollspy shows `profile` at top, `short about` mid-page, `contacts` at bottom; Projects/Tools active states still correct;
- overlay at 375×667 and 320×568 opens, scrolls, traps focus, closes on Escape/link/resize, restores focus;
- copy-email success/focus/failure still work; reduced motion still disables animation and smooth scroll;
- zero console errors and zero failed local requests.

Stop the server when done.

- [ ] **Step 9: Commit**

```bash
git add index.html Projects.html Tools.html STYLE.css scripts.js tests/test_site.py
git commit -m "feat: narrow centered shell and merge profile welcome"
```
