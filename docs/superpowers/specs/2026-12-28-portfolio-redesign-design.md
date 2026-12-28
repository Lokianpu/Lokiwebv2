# Portfolio redesign — design

Date: 2026-12-28
Repo: `LokiWebSite` (static site, `master`)
Status: Approved (superseded in part by `2026-12-28-portfolio-narrow-shell-design.md` for shell width, merged profile welcome, portrait treatment, type scale, and home navigation)

## 1. Intent

Rebuild Jansen Talento Almoete's portfolio as a dark, minimal, typography-first site using the `bryl-minimal-design` language with a restrained burgundy accent and a developer-terminal mood. Keep the existing facts and stack (vanilla HTML, CSS, JavaScript; no build step), restructure the content into a lean single-scroll home plus separate Projects and Tools pages, and add a fixed left sidebar with a mobile top bar and full-screen overlay menu.

Why: the current site is a glassmorphism layout with Arial, blue gradient buttons, mixed rounded containers, dead project links, and a placeholder Projects page. It does not present the work or the person with a clear, coherent identity. The new design should feel quiet, precise, and technical, with room to add pages later.

## 2. Goals

- Apply bryl-minimal structure: fixed 14rem left sidebar at ≥1024px, narrow content column, hairline rules, generous vertical rhythm, numbered section labels (`01 — hero`), mono micro-labels, halftone texture in controlled doses.
- Dark-only wine-black theme with burgundy used as an accent, never as a surface wash.
- Developer-terminal mood through typography and small prompts, without turning the site into a fake desktop or terminal emulator.
- One lean home page with five anchored sections: hero, profile, short about, skills, contacts.
- Separate Projects and Tools pages with a shared shell and active sidebar state.
- New Tools page with a styled coming-soon shell and planned gear categories.
- Accessible, keyboard-friendly, responsive, motion-safe, and dependency-light.
- Keep all real content, social links, and email addresses. Fix only typos, grammar, and inconsistent capitalization. Hide `Experience: N/A`.

## 3. Non-goals

- No framework, static-site generator, npm packages, or build step.
- No light theme, theme toggle, or `prefers-color-scheme` switching. Dark only.
- No separate About, Contact, or Profile pages.
- No contact form, backend, analytics, cookies, or CMS.
- No published project entries while Projects stays in its coming-soon state.
- No Geist Pixel font. The chosen stack is Geist, Geist Mono, and Source Serif 4 only.
- No Font Awesome or icon dependency. Social links are text links.
- No invented facts, dates, experience numbers, project descriptions, gear models, or testimonials.

## 4. Constraints

- Existing repo files: `index.html`, `Projects.html`, `STYLE.css`, `scripts.js`, and `img/` (`mypic.jpg` 1080×1080, `background.jpg`, `SS.png.png`, `w1.jpg`, `w2.jpg`). No package manifest.
- Current `index.html` carries an inline navigation script; `scripts.js` holds nav and carousel logic. Carousel markup is commented out, so the carousel JS is dead once the page is rebuilt.
- `STYLE.css` is 1,445 lines of liquid-glass styling. Rewriting it is cleaner than layering overrides.
- Fonts load from Google Fonts with `display=swap`: Geist (400, 500, 600), Geist Mono (400, 500, 600), Source Serif 4 (400, 600, optical size range). No other third-party CSS or JS.
- All links must work when served as static files; content must remain readable if JS fails.
- `img/` assets stay untouched. `background.jpg`, `SS.png.png`, `w1.jpg`, and `w2.jpg` are simply no longer referenced by the active pages.
- Original commented-out project and carousel markup is user work. Preserve it in an inert `<template id="projects-draft">` at the end of `Projects.html`; do not render it and do not delete it.
- New files live in `LokiWebSite/`. This design doc lives in `LokiWebSite/docs/superpowers/specs/`.

## 5. Approaches considered

### A. Terminal zine, hand-built static — chosen

Three hand-built HTML pages, shared token-based `STYLE.css`, shared `scripts.js`. Sparse bryl layout with restrained terminal cues: prompt labels (`~/jansen`), status dot, leading `>` active marker, numbered mono section labels. Burgundy appears only on active items, links/CTA, and focus states.

- Pros: no build step, robust without JS, fast, matches the "full static rebuild" decision.
- Cons: sidebar markup repeats in each HTML file. Adding a future page means copying the shell.

### B. JS-injected shared shell — rejected

Each page holds only content; JS injects the sidebar, mobile bar, and footer.

- Pros: nav edits happen in one place; less duplication as pages grow.
- Cons: navigation depends on JS, risks a blank shell on failure, hurts first paint, and adds abstraction for only three pages.

### C. IDE desktop, hand-built static — rejected

Same static setup as A, but louder terminal styling: faux window chrome, command-line intro, prompt labels on every block, blinking caret, denser monospaced text.

- Pros: more personality.
- Cons: crowds bryl whitespace, raises visual noise, and works against the "at most one loud element per view" restraint.

Framework/generator options (Astro, Eleventy, Next) were ruled out by the full-static choice: extra tooling and deployment changes for three simple pages.

## 6. Decisions made in conversation

| Area | Decision |
|---|---|
| Accent | Burgundy accent on a wine-black base. Active nav marker, text links' hover/focus, primary CTA, selection, and focus ring use burgundy. No burgundy page backgrounds or large panels. |
| Mood | Developer terminal, expressed through mono labels, prompts, status dot, and a leading `>` marker; structure stays bryl-minimal. |
| Build | Approach A: hand-built static pages, shared CSS tokens and shared JS, no framework or build step. |
| Sitemap | Lean home with no separate About page. Home is one scrollable page with five anchors: hero, profile, short about, skills, contacts. Projects and Tools are separate pages. |
| Sidebar | Name wordmark, grouped nav links, minimal social links pinned at the bottom. Nav labels: `hero`, `profile`, `short about`, `skills`, `contacts` (home anchors) and `projects`, `tools` (pages). Future pages get added above socials. |
| Active state | Home uses scrollspy across its five anchors. Projects and Tools highlight their own page link. |
| Mobile nav | Below 1024px: sticky top bar with name and menu button; full-screen overlay menu; bryl-spec behavior. |
| Quick Facts | Polish capitalization/grammar, hide the `Experience: N/A` row. Keep Location, Specialization, Availability, Current Role. Keep both role labels (`Full Stack Developer \| Tech Support` and `Junior Developer`). |
| Projects | Keep the coming-soon state. Do not publish the commented-out project entries. Remove unavailable links; show no dead buttons. |
| Tools | New page with a coming-soon shell and planned categories: laptop, phone, audio, keyboard, mouse, cables. No invented gear models. |
| Contact | Email + Telegram links, plus a copy-email control. No form or backend. |
| Copy edits | Light polish only. Keep facts and voice; fix typos, grammar, and capitalization. The short-about section condenses the four original paragraphs into two without dropping claims. |
| Fonts | Geist for body/UI; Geist Mono for page titles, hero name, section labels, nav, tags, buttons, and micro-labels; Source Serif 4 for short-about paragraphs only. Skip Geist Pixel. Load all three from Google Fonts. |
| Theme | Dark only. No toggle. |
| Texture | Halftone dot field behind the hero, and a narrow dot dissolve on the photo edge in the profile section. No halftone on Projects or Tools. |
| Photo | `img/mypic.jpg` in a rounded 16px frame with hairline border; no circle, no glow. |
| Motion | Subtle bryl motion: 700ms staggered fade-up entrance, 200ms micro-interactions, status dot pulse, 350–420ms hover transitions. All disabled under `prefers-reduced-motion`. |

## 7. Information architecture

| Page | File | Content | Sidebar active |
|---|---|---|---|
| Home / Profile | `index.html` | `#hero`, `#profile`, `#about`, `#skills`, `#contacts` | Scrollspy within home anchor group |
| Projects | `Projects.html` | Page title `projects`, coming-soon state | `projects` |
| Tools | `Tools.html` | Page title `tools`, coming-soon state, planned gear categories | `tools` |

No `About.html` or `Contact.html`.

### Sidebar navigation (all pages, desktop)

```
jansen talento almoete        (brand → index.html)

index
  > hero            index.html#hero
    profile         index.html#profile
    short about     index.html#about
    skills          index.html#skills
    contacts        index.html#contacts
pages
    projects        Projects.html
    tools           Tools.html

socials
    github ↗
    facebook ↗
    telegram ↗
```

- Group labels (`index`, `pages`, `socials`) are uppercase mono micro-labels. Hairline rules separate groups.
- On interior pages, `projects` or `tools` is active; home anchor links are not active.
- The `>` marker is shown only on the active item. Inactive links are muted and shift to ink on hover.
- Same links and order in the mobile overlay. Home anchors close the overlay and scroll; page links navigate.
- Adding a future page: add its link to the `pages` group in all three files and create the new HTML file from the same shell.

## 8. Page specifications

### 8.1 Shared shell

Every page contains, in order:

1. Skip link → `#main`.
2. Desktop sidebar (`aside.sidebar`) with brand, primary nav, social links.
3. Mobile top bar (`header.mobile-bar`) with brand and menu toggle.
4. Mobile overlay menu (`div.mobile-menu`, `role="dialog"`, `aria-modal="true"`, hidden by default).
5. `<main id="main">` with page content.
6. Footer with copyright and minimal social text links.
7. `<script src="scripts.js" defer>`; no inline scripts.

Sidebar stays fixed; main shifts right by the 14rem sidebar width at ≥1024px. Content wrapper is centered inside the remaining viewport, max width 56rem (home), 48rem (interior pages). Horizontal page padding: 1rem mobile, 1.5rem desktop (up to 2.5rem on wide viewports).

### 8.2 Home — `index.html`

Sections appear in this order, each with an anchored `id`, a numbered mono section header, and `scroll-margin-top` for the mobile bar.

#### `#hero` — `01 — hero`

- Prompt line: `~/jansen` (mono, burgundy-tinted).
- Section header `01 — hero`.
- `<h1>` name in Geist Mono, lowercase, wide tracking: `jansen talento almoete` (line break allowed).
- Role line: `Full Stack Developer | Tech Support`.
- Availability status row: slow-pulsing dot + `open for freelance projects and tech support`.
- Actions: primary burgundy button `get in touch` → `#contacts`; quiet mono link/button `view projects ↗` → `Projects.html`.
- Halftone field: absolutely positioned pseudo-element behind content, top-right, radial dot grid on a 9px cell, faded with a radial mask. One field only on this page besides the photo edge.
- No photo in the hero; the photo lives in `#profile`.

#### `#profile` — `02 — profile`

- Two-column desktop layout: photo column (min 220px, max 300px) and facts column; stacks below ~760px.
- Photo: `img/mypic.jpg`, 1:1, `object-fit: cover`, radius 16px, 1px strong hairline. A dot field sits behind/along one bottom corner and dissolves with a mask. `alt="Jansen Talento Almoete"`, explicit `width="1080" height="1080"`, `decoding="async"`.
- Quick Facts as a hairline-divided 2×2 grid (no gaps; 1px dividers on both axes). One column under 560px. Labels uppercase mono 10px; values Geist 15px:
  - LOCATION — Philippines based
  - SPECIALIZATION — Backend, frontend, and tech support
  - AVAILABILITY — Open for freelance projects and tech support
  - CURRENT ROLE — Junior Developer
- No Experience row.

#### `#about` — `03 — short about`

- Reading measure: max 42rem.
- Body only in Source Serif 4, 17px, line-height 1.75.
- Proposed copy (light polish, all original claims kept, condensed from four paragraphs to two; exact wording may be tweaked by builder without adding claims):

> I'm a second-year student pursuing a Bachelor of Science in Information Systems at the University of Camarines Norte. My main interest is frontend development, especially UX and UI design. I combine technical work with creative problem-solving, and I value clean, maintainable code, current tools, clear communication, and collaboration.
>
> I'm also a tech support enthusiast. I enjoy resolving technical issues and helping people with computer maintenance, software installation, and everyday tech problems. I also advise on choosing the right software and tools and on optimizing system performance. If you need tech support, I'm open to helping, and I'm always eager to learn and grow in this field.

#### `#skills` — `04 — skills`

- 2×2 grid (2 columns at tablet, 1 column under 640px), hairline cards with 16px radius and faint `--bg-elev` fill. No interactive hover lift on these static cards.
- Each card: mono index + uppercase category title, then a hairline list of items in Geist 15px, no bullets. Keep all items, fix casing:
  - `01` TECHNOLOGIES — Java, HTML5, CSS3, JavaScript
  - `02` TOOLS & PLATFORMS — Git & GitHub, Visual Studio Code, JetBrains IntelliJ, Figma, Claude AI, OmniRoute
  - `03` TECH SUPPORT SKILLS — Technical Troubleshooting, OS and Software Installation, System Maintenance, Hardware Repair, Tech Consultant
  - `04` SOFT SKILLS — Problem Solving, Team Collaboration, Communication, Quality Output, Project Management, Attention to Detail

#### `#contacts` — `05 — contacts`

- Hairline card or hairline-divided rows containing:
  - Email link `grimconrad07@gmail.com` (`mailto:`), with a `copy email` button (`type="button"`). On success the button reads `copied` for 2s and a `role="status" aria-live="polite"` region announces "Email copied to clipboard." On failure, fallback via a temporary textarea/`execCommand('copy')`; if that fails, announce that copying failed and keep the mailto link usable.
  - Telegram link `t.me/loki_look` (`https://t.me/loki_look`), external with trailing `↗`, `target="_blank"`, `rel="noopener noreferrer"`.
- No form.

### 8.3 Projects — `Projects.html`

- Page prompt `~/jansen/projects`, `<h1>` `projects`, section label `01 — status`.
- Coming-soon state only: a hairline card with a status pill (`in progress`), `coming soon` heading (Geist Mono, lowercase), and line: "Selected work is being written up. Check back soon."
- No project cards, no carousel, no Live/Code buttons.
- Preserve the old commented-out carousel/project markup in `<template id="projects-draft" hidden>` at the end of `<main>`. It is inert and must not render.
- Shared sidebar/footer/mobile menu; `projects` active.

### 8.4 Tools — `Tools.html` (new)

- Page prompt `~/jansen/tools`, `<h1>` `tools`, section label `01 — status`.
- Coming-soon state: hairline card with status pill (`in progress`), `coming soon` heading, and line: "A catalog of the gear and tools I use as a developer is on the way."
- Label `planned categories` followed by tag pills: `laptop`, `phone`, `audio`, `keyboard`, `mouse`, `cables`.
- No product names, models, specs, or images.
- Shared sidebar/footer/mobile menu; `tools` active.

### 8.5 Footer

- Hairline top border; mono 11px faint text.
- Left: `© 2026 Jansen Talento Almoete`.
- Right: social text links `github ↗`, `facebook ↗`, `telegram ↗` (external, `rel="noopener noreferrer"`). Repetition with the sidebar is intentional so mobile and no-JS users can reach socials without opening the overlay.
- On home, footer follows `#contacts`. Interior pages have the same footer.

### 8.6 Social URLs (unchanged)

- GitHub: `https://github.com/Lokianpu`
- Facebook: `https://www.facebook.com/share/1AEnC8ebvX/?mibextid=wwXIfr`
- Telegram: `https://t.me/loki_look`
- Email: `grimconrad07@gmail.com`

## 9. Visual system

### 9.1 Color tokens (dark only)

| Token | Value | Role |
|---|---|---|
| `--bg` | `#0f090c` | Wine-black page background |
| `--bg-elev` | `#151014` | Faint card fill / elevated surface |
| `--surface` | `#1b1418` | Subtle fill (hover, cards) |
| `--line` | `#2e2429` | 1px hairlines and borders |
| `--line-strong` | `#43343c` | Stronger borders, scrollbar thumb, input-like frames |
| `--ink` | `#f5eef1` | Primary text |
| `--muted` | `#b5a4ac` | Secondary text |
| `--faint` | `#927f88` | Tertiary text / labels (lowest text tone allowed) |
| `--accent` | `#8f2d45` | Burgundy fill: primary CTA, selection background |
| `--accent-hover` | `#a63752` | Primary CTA hover |
| `--accent-text` | `#e58aa0` | Burgundy-tinted text: active marker, link hover, focus ring, prompt |
| `--accent-soft` | `rgba(229, 138, 160, 0.12)` | Rare subtle tint if needed |
| `--dot` | `rgba(245, 238, 241, 0.42)` | Halftone dots |

- No text lighter than `--faint` for anything that must be read.
- Measured contrast ratios: `--ink`/`--bg` 17.27:1, `--muted`/`--bg` 8.33:1, `--faint`/`--bg` 5.27:1, `--accent-text`/`--bg` 7.96:1, `--ink`/`--accent` 6.99:1, `--ink`/`--accent-hover` 5.59:1, `--faint`/`--surface` 4.84:1. All readable text passes 4.5:1.
- Selection: background `--accent`, color `--ink`.
- Focus ring: 2px solid `--accent-text`, 3px offset. Non-text contrast against `--bg` is 7.96:1.
- One loud element per view: the burgundy primary CTA on home; the accent status pill on interior pages. Everything else stays quiet.

### 9.2 Typography

Google Fonts request:

```
https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap
```

Fallbacks: `system-ui, sans-serif`; `ui-monospace, SFMono-Regular, Menlo, monospace`; `Georgia, serif`. Preconnect to `fonts.googleapis.com` and `fonts.gstatic.com` (crossorigin).

| Role | Font | Use | Rules |
|---|---|---|---|
| Body / UI | Geist | Paragraphs outside About, fact values, skill items, card body, buttons optional | 15px base, line-height 1.6, ink. Small text 13px. |
| Technical / labels | Geist Mono | Nav links, prompts, micro-labels, fact labels, tags, pills, buttons, footer, page titles, hero name, section headers | 9–11px uppercase micro-labels with ~+0.1em tracking, faint/muted. Page titles and hero name lowercase, weight 500–600, letter-spacing ~0.04em, line-height 1. |
| Display | Geist Mono (same family) | Page titles (`projects`, `tools`), hero name, numbered section headers (`01 — hero`) | Page titles ~3rem desktop / 2.25rem mobile. Hero name `clamp(2rem, 4.5vw, 3rem)`. Section headers small (12–13px) with accent index. |
| Long-form | Source Serif 4 | Short-about paragraphs only | 17px (1.0625rem), line-height 1.75, max 42rem, near-ink color. |

- No Geist Pixel, no decorative serif headings, no Arial.
- Links are underlined at 25% opacity, 2px offset, full opacity on hover. External links get trailing `↗`.
- Micro-label register is the signature: timestamps/status, tags, section markers, fact labels, footer text.

### 9.3 Spacing, radii, borders, shadows

- Sidebar width: `14rem` (224px).
- Content widths: home 56rem, reading measure 42rem, interior pages 48rem.
- Section rhythm: 3.5rem minimum between sections; home sections use `clamp(3.5rem, 7vw, 5.5rem)`.
- Component gaps: 0.75rem inside; 0.75–1.5rem between grid cards.
- Radii ladder: cards 16px; nested/medium cards 12px; buttons and small elements 8px; minimal elements 6px; photo 16px; pills fully rounded.
- Borders: 1px `--line` everywhere; `--line-strong` for emphasis and scrollbar thumb.
- Shadows: dark mode relies on borders. No glassmorphism, no glow, no big colored shadows. Only the mobile overlay/menu panel may use a soft low-alpha shadow if needed for separation.
- Scrollbars: 6px, transparent track, `--line-strong` rounded thumb.

### 9.4 Halftone texture

- Dot construction: `radial-gradient(circle, var(--dot) 1px, transparent 1.4px)` on a 9px cell.
- Hero: one masked field top-right behind content, fading to transparent at the edges. No abrupt box edge.
- Profile photo: dot field along one bottom corner, using a linear/radial mask to dissolve; sits behind the photo edge.
- No halftone on Projects or Tools. Do not add it to cards, footer, or sidebar.

### 9.5 Motion

- Entrance: sections/header/content fade up from 12px over 700ms `cubic-bezier(0.16, 1, 0.3, 1)`, staggered ~70ms starting at 50ms, capped ~330ms. Home order: hero, profile, about, skills, contacts. Interior: header, card.
- Micro-interactions (color, opacity, small transforms): 200ms.
- Hover transitions: ~350ms for shadows/borders, ~420ms for transforms on interactive elements.
- Status dot: opacity 1 → 0.25 → 1 over 1.8s infinite. No blinking caret.
- No parallax, typing animation, marquee, or scroll-jank.
- `@media (prefers-reduced-motion: reduce)`: no entrance animation, no pulse, no smooth scroll, transitions reduced to near-zero.

## 10. Interaction and JavaScript (`scripts.js`)

All pages load one deferred external script. Delete dead carousel/nav code from the old file; remove the inline script from `index.html`.

1. **Mobile overlay**
   - Toggle: `aria-expanded`, `aria-controls="mobile-menu"`, label switches "Open navigation menu" / "Close navigation menu".
   - Open: show overlay, lock body scroll (`overflow: hidden`), focus first link or close button, set `inert` on main/footer/sidebar if supported, toggle icon to close state.
   - Close: Escape, toggle click, overlay link click. Restore focus to toggle. Remove scroll lock and inert.
   - Focus trap: Tab/Shift+Tab cycle within visible top-bar toggle + overlay links. Hidden overlay uses `hidden` attribute and `aria-hidden="true"` is unnecessary when `hidden` is used.
   - Overlay is only operable below 1024px. On resize to ≥1024px while open, close and restore state.
   - Focus styles visible on dark overlay.

2. **Scrollspy (home only)**
   - Observe `#hero`, `#profile`, `#about`, `#skills`, `#contacts`; update `aria-current="location"` and `.is-active` on matching home anchor links.
   - Works with reduced motion. On load at top, `hero` is active. At page bottom, `contacts` becomes active. Uses `requestAnimationFrame`-throttled scroll or `IntersectionObserver`.
   - Sidebar and overlay copies stay in sync.

3. **Copy email**
   - `navigator.clipboard.writeText` when available and secure; otherwise/on failure use a temporary textarea + `document.execCommand('copy')`.
   - Success: button text `copied` for 2s, `aria-live` status "Email copied to clipboard."
   - Failure: status "Copy failed. Email: grimconrad07@gmail.com"; mailto link remains usable.
   - No layout shift when button text changes.

4. **Scroll behavior**
   - CSS `scroll-behavior: smooth` with `scroll-margin-top` on sections; disabled under reduced motion.
   - No JS scroll hijacking; anchor links remain native so they work without JS.

5. **No JS**
   - Page content, sidebar links, footer links, and mailto/Telegram links work. Only overlay open/close, copy, and scrollspy enhancement are inactive.

## 11. Accessibility and quality bar

- Semantic landmarks: `aside`/`nav` for sidebar navigation, `header` for mobile bar, `main`, `footer`; one `h1` per page; sections with `aria-labelledby` pointing at their `h2`.
- Skip link visible on focus, moves focus to `#main`.
- Keyboard: every interactive element reachable; visible `:focus-visible`; overlay traps focus and closes on Escape; no keyboard trap elsewhere.
- Touch targets: ≥44px on mobile overlay top bar; ≥36px desktop sidebar links; copy button ≥44px height.
- Contrast: palette ratios above; never use `--faint` for large blocks of must-read text; labels only.
- Motion: honor reduced-motion for everything.
- Color scheme declared: `<meta name="color-scheme" content="dark">` and `color-scheme: dark` on `:root`.
- Icon-only controls: the menu toggle is a labelled button with visible text (`menu` / `close`) or a clear accessible name; social links are text, not icon-only.
- Images: profile photo has descriptive alt; halftone is CSS background, ignored by assistive tech.
- HTML: valid, one `lang="en"`, unique IDs, no nested interactive elements, no dead `href="#"`.
- External links: `target="_blank"` + `rel="noopener noreferrer"` only on truly external destinations.

## 12. Files and implementation order

1. `LokiWebSite/STYLE.css` — rewrite from scratch: font imports via HTML `<link>`, tokens, reset, typography, layout, sidebar, mobile bar/overlay, home sections, interior pages, cards, facts, skills, contacts, footer, motion, responsive, reduced-motion.
2. `LokiWebSite/index.html` — new shell, sections, copy, fonts, meta.
3. `LokiWebSite/Projects.html` — new shell, coming-soon state, inert `<template id="projects-draft">`.
4. `LokiWebSite/Tools.html` — new file, new shell, coming-soon state and planned categories.
5. `LokiWebSite/scripts.js` — shared overlay, scrollspy, copy-email; remove carousel and old nav code.
6. Verify (see section 13).

Unchanged: `LokiWebSite/img/*`. Remove the Font Awesome `<link>` from all pages. No other files change. No commits or pushes of site code until the user approves and implementation is verified.

## 13. Verification

- Serve `LokiWebSite/` locally with `python3 -m http.server` and open all three pages; zero console errors and zero failed local requests.
- Check `node --check scripts.js`.
- Check every link: seven sidebar links from each page, copy button, mailto, Telegram, GitHub, Facebook, footer links, skip link. No `href="#"`.
- Keyboard pass: tab order, skip link, overlay open/close, Escape, focus return, overlay focus trap, scrollspy updates, copy-button announcement.
- Responsive pass at 375px, 768px, 1023px, 1024px, 1440px: no horizontal overflow, sidebar appears at 1024px, mobile top bar clears section headings when jumping to anchors, overlay menu fits short viewports and scrolls if needed.
- Reduced-motion pass: no entrance transforms, pulse, or smooth scrolling.
- Visual checks: fonts actually loaded (Geist, Geist Mono, Source Serif 4); only hero and photo halftone visible; burgundy confined to accent roles; Projects/Tools show coming-soon only; page titles and section labels in Geist Mono; About paragraphs in Source Serif 4.
- Contrast spot-check with the token values above.
- Verify `img/` files still exist and the draft project markup is present only in the inert template.

## 14. Calls left to the builder

- Exact CSS custom-property names beyond the tokens listed, and exact mask shapes/opacity for the two halftone fields, as long as edges dissolve and the photo stays legible.
- Exact stagger structure in CSS and whether footer enters with the last stagger.
- Exact focus-trap implementation details and `inert` fallback behavior.
- Minor wording tweaks to the proposed short-about, hero prompt, and coming-soon lines that do not add claims.
- Exact responsive type clamps within the stated ranges.
- Whether the footer socials wrap on narrow screens; they must remain readable and tappable.
