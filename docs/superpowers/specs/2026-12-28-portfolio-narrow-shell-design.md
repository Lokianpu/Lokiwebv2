# Portfolio narrow shell and merged profile — design addendum

Date: 2026-12-28
Repo: `LokiWebSite`
Status: Draft for approval
Supersedes: conflicting parts of `2026-12-28-portfolio-redesign-design.md` (layout width, sidebar shell, home sections, profile photo, type scale, and home navigation labels)

## 1. Intent

Narrow and center the whole portfolio inside a single rounded shell, including the sidebar and the scrolling main column, with generous gutters on every screen size. Make the type, photo, and spacing slightly smaller. Merge the old hero and profile sections into one top welcome section called `profile` that leads with the photo, then the name, role, status, socials, and actions, with Quick Facts as a compact row below. Keep the existing dark wine-black palette, burgundy accent, terminal-zine style, fonts, and page flow.

## 2. Decisions made in conversation

| Area | Decision |
|---|---|
| Overall frame | One centered `.site-shell` wraps sidebar, mobile bar, overlay, main, and footer on all three pages. Max width ~70rem, responsive gutters, subtle 1px `--line` border, 16px radius, and faint `--bg-elev` fill. Body background stays `--bg`, so the shell reads as a quiet rounded panel, not a heavy card. |
| Narrow layout | Desktop shell holds a 12rem sidebar plus a 42rem reading column, centered together with a responsive gap. Interior pages use the same 42rem reading column. No separate wider/slimmer column modes. |
| Vertical placement | Top-aligned with breathing room. Sidebar is sticky inside the shell and scrolls internally on short viewports. No vertical centering of the welcome. |
| Home sections | `#profile`, `#about`, `#skills`, `#contacts`. `#hero` is removed. Section labels: `01 — profile`, `02 — short about`, `03 — skills`, `04 — contacts`. |
| Home navigation | Sidebar and overlay `index` group: `profile` (`index.html#profile`), `short about`, `skills`, `contacts`. `profile` is the top anchor; clicking it from any page lands at the top welcome view. Scrollspy tracks the four remaining sections. |
| Welcome composition | `#profile` is the top welcome section. It shows a small faded circular portrait, then the name (`h1`), role, availability status, text social links, and the two actions (`get in touch`, `view projects ↗`). Quick Facts sit in a compact hairline strip beneath, still without the `Experience: N/A` row. |
| Photo | Smaller circular portrait, 190px max on desktop (~140–190px responsive), original photo color, soft radial fade into the shell background. No border, no frame, no corner dots, no background tile. |
| Type scale | About 10–15% smaller overall: base 14px, about 15.5px, hero/name and page titles max 2.4rem, micro-labels 9–10px, section heads 11px, body copy 14px, tags/pills/buttons 10–11px. Same font roles: Geist body/UI, Geist Mono titles/labels/nav/buttons/tags, Source Serif 4 for short-about only. |
| Spacing | Tighter rhythm while keeping clear section separation: section padding `clamp(2.75rem, 6vw, 4.5rem)`, smaller card padding, compact Quick Facts strip, footer aligned to the reading column. |
| Halftone | One subtle masked dot field behind the top-right of the merged `#profile` welcome; none on the photo, Projects, or Tools. |
| Motion and JS | Same fade-up, status pulse, hover transitions, reduced-motion behavior, mobile overlay behavior, and copy-email behavior. Scrollspy and nav labels update for the removed hero anchor. |

## 3. Shell and page structure

Every page contains, in order:

1. Skip link → `#main`.
2. `.site-shell` containing:
   - desktop `aside.sidebar` (inside the shell, not fixed to the viewport edge);
   - `header.mobile-bar`;
   - `div.mobile-menu`;
   - `main#main.page`;
   - `footer.site-footer`.

### Shell behavior

- Base (<640px): full-bleed shell; content gutters `clamp(1rem, 5vw, 1.25rem)`; no outer border or radius needed. Mobile bar is sticky at the top.
- ≥640px: shell is centered with a small outer margin and responsive width, `border: 1px solid var(--line)`, `border-radius: 16px`, `background: var(--bg-elev)`, inline padding `clamp(1.25rem, 5vw, 3.5rem)`, vertical padding `clamp(1.5rem, 4vh, 2.5rem)`. It fills at least the viewport height minus its margins.
- ≥1024px: shell uses a two-column grid: `12rem` sidebar and `minmax(0, 42rem)` reading column, centered inside the shell with `column-gap: clamp(1.5rem, 4vw, 3rem)`. Sidebar sits in column 1 and is sticky with its own overflow; `main` is column 2 row 1; footer is column 2 row 2. The mobile bar and overlay are hidden.
- <1024px: single column inside the shell. Mobile bar is sticky within the shell; the full-screen overlay sits under the bar and aligns its content to the same shell gutters. Focus trap, Escape, link-click close, resize close, and focus return behave as before.
- Cards that previously used `--bg-elev` move to `--surface` so they stay distinct from the elevated shell.

### Reading column and footer

- `main.page` and `.site-footer` share the 42rem reading column on all pages.
- Interior page content is no longer wider than home content.
- Footer keeps copyright text and the three social links; footer padding tightens.

## 4. Home page

### 4.1 `#profile` — `01 — profile`

- Order: prompt `~/jansen`, section header `01 — profile`, welcome grid, Quick Facts strip.
- Welcome grid:
  - ≥760px: two columns — faded portrait (`clamp(150px, 18vw, 190px)`) and identity column; gap `clamp(1.5rem, 4vw, 2.5rem)`; vertically centered against the identity block.
  - <760px: single column; portrait first at ~140–160px, then identity. Left-aligned with the content column.
- Identity column:
  - `<h1>` `jansen talento almoete` (lowercase Geist Mono, 500, max 2.4rem, wraps naturally).
  - Role `Full Stack Developer | Tech Support`.
  - Status row with slow pulse dot and `open for freelance projects and tech support`.
  - Social row: `github ↗`, `facebook ↗`, `telegram ↗` (external, `target="_blank"`, `rel="noopener noreferrer"`).
  - Actions: `get in touch` primary button → `#contacts`; `view projects ↗` quiet mono link → `Projects.html`.
- Portrait:
  - `img/mypic.jpg`, 1:1, `object-fit: cover`, original color, explicit `width="1080" height="1080"`, `decoding="async"`, existing alt text.
  - `border: 0`, `border-radius: 50%`, no tile background, no pseudo-element dots.
  - Fade with a radial mask: opaque center and face area, dissolving to transparent well before the image edge so the shell background shows through. No visible hard circular edge.
- Quick Facts:
  - Hairline strip beneath the welcome grid, full reading width, label `quick facts` in mono micro-label.
  - 4 columns at ≥760px, 2 columns at <760px, 1 column under 360px; hairline dividers; compact cell padding.
  - Labels 9–10px uppercase mono; values Geist 13–14px. Same four facts and wording; no Experience row.
- Halftone: one masked dot field behind the top-right of the section, subtle, non-interactive, fading at its edges; must not sit on the portrait.

### 4.2 `#about` — `02 — short about`

- Same two Source Serif 4 paragraphs, 15.5px, line-height 1.7, max width 42rem.
- Copy unchanged from the approved redesign.

### 4.3 `#skills` — `03 — skills`

- Same 2×2 grid (1 column <640px) and same content; cards use `--surface`, tighter padding, item text 14px, titles 10–11px.

### 4.4 `#contacts` — `04 — contacts`

- Same contact card, mailto + copy email + Telegram; rows and copy button tighten, button retains ≥44px height.
- Copy-email success/failure/focus behavior unchanged.

### 4.5 Footer

- Shared footer remains; socials remain reachable on mobile without JS. Touch targets keep the accessibility minimums from the original spec.

## 5. Projects and Tools pages

- Same centered shell, sticky desktop sidebar inside the shell, sticky mobile bar, and overlay.
- Page title max 2.4rem; page prompt 11px; heading/copy scale reduced to match home.
- Coming-soon card uses `--surface`, tighter padding, same copy.
- Projects keeps the inert `<template id="projects-draft" hidden>` untouched.
- Tools keeps the planned category pills and label styling fixed earlier.
- Active sidebar/overlay state remains `projects` or `tools`.

## 6. Visual system delta

- Tokens, palette, contrast ratios, fonts, radii, motion, and reduced-motion rules stay as in the original spec.
- New layout tokens: `--shell-max: 70rem`, `--reading-width: 42rem`, `--sidebar-width: 12rem`; shell padding and margins as CSS custom properties or equivalent shared values.
- Type scale:
  - Base body 14px / 1.6.
  - Name and page titles max 2.4rem; minimum name clamp ~1.65rem.
  - Role 13.5–15px; status 11.5px; prompt 11px; section head 11px.
  - Micro/group/fact labels 9–10px; skill titles 10.5px; card `coming soon` heading max 1.6rem.
  - Fact values 13px; skill items 14px; about 15.5px / 1.7; footer 10.5px; tags 10px; pills 9.5px; buttons/nav 11–12px.
- Spacing: section top padding `clamp(2.75rem, 6vw, 4.5rem)`; section-head margin-bottom ~1.15rem; skill/contact/card padding ~1rem; profile grid gap ~2rem; Quick Facts compact; footer top margin matches section rhythm.
- Touch targets remain ≥44px mobile, ≥36px desktop sidebar/footer links, copy button ≥44px.

## 7. Responsive checks

At minimum: 280px foldable cover, 320×568, 375×667, 430×932, 640×800, 768×1024, 1023×768, 1024×768, 1280×800, 1440×900, 1920×1080.

Pass conditions:

- No horizontal overflow or clipped content at any size.
- Shell is centered with symmetric gutters; at ≥1024 sidebar and main are both inside the shell, sidebar is sticky, and main/footer stay in the reading column.
- At <1024 the mobile bar sticks at the top of the shell; overlay opens, scrolls, traps focus, closes on Escape/link/resize, returns focus, and its content aligns to shell gutters.
- Portrait has no border, is circular and smaller (~140–190px), and its edges fade smoothly into `--bg-elev`.
- Fonts loaded: Geist (body/UI), Geist Mono (name, titles, labels, nav, buttons, tags), Source Serif 4 (about only). Computed sizes match the reduced scale.
- Scrollspy activates `profile` at top, then `short about`, `skills`, and `contacts` at bottom; interior pages activate their page link.
- Copy-email and reduced-motion behavior stay intact.

## 8. Files

- `index.html`, `Projects.html`, `Tools.html` — add `.site-shell`, remove the hero link/section, renumber home sections, rebuild the merged `#profile` welcome, update nav labels/links.
- `STYLE.css` — shell layout, reduced scale/spacing, profile portrait and welcome layout, Quick Facts strip, updated responsive rules, touch targets kept.
- `scripts.js` — scrollspy section list drops `hero`; no other behavior change expected.
- `tests/test_site.py` — update nav/section/layout assertions for the narrowed shell, merged profile, removed hero, and reduced scale; add checks for portrait fade/no-border, shell presence on all pages, and scrollspy without hero.
- Docs: original spec gets a status note pointing to this addendum; implementation plan covers the redesign as one task.

## 9. Non-goals

- No light theme, framework, build step, new dependencies, new pages, new copy facts, gear models, or project entries.
- No lightbox or photo interaction.
- No complete rewrite of the existing color system or fonts.
- No change to copy-email semantics, mobile overlay behavior, or inert draft preservation.
