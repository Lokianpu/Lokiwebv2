# Tools gear showroom — design

Date: 2026-12-29
Repo: `LokiWebSite`
Status: Approved in conversation; implementation requested

## Intent

Replace the Tools page coming-soon placeholder with a static personal gear showroom. Match the reference’s image-card gallery while preserving the existing dark burgundy portfolio shell, typography, spacing, and vanilla HTML/CSS/JavaScript stack. Keep the structure easy to extend as gear is added later.

## Approved content and structure

Start with the intro: “A selection of the gear I use for work, everyday carry, and listening.” Show every item with a photo before the text-only gear list.

### Photo sections

- **Desk Setup** — workstation computer and accessories.
  - MacBook Air M1, Rose Gold, 256GB.
- **Everyday Carry** — devices and bags carried day to day.
  - iPhone 13 Pro, Silver, 128GB.
  - The North Face Borealis Classic.
- **Audio** — personal listening gear.
  - Tangzu Wan’er SG2 Red Lion Edition.

Each photo card shows the supplied product image and item name. Only the MacBook Air and iPhone cards show separate supplied specifications; do not add separate specs to the backpack or IEM cards. Cards are informational and have no outbound links.

### Text-only items, after all photo sections

- **Desk Accessories** — Small accessories for the workspace. Laptop stand.
- **Storage** — Portable file storage. 256GB external SSD and 32GB USB drive.
- **Personal Essentials** — Everyday eyewear. Photochromic and anti-radiation glasses.

Use short descriptions for category headings. Keep item text to names and supplied specifications; do not invent personal-use claims.

## Image assets

Copy supplied images into `img/` with descriptive names:

- `Tangzu-Waner-S.G-II-6-1-3.webp` → `img/tangzu-wan-er-sg2-red-lion.webp`
- `Silver_4_9c0a398c-044d-4fa9-9b5d-8c63fbad2e33.webp` → `img/iphone-13-pro-silver.webp`
- `Apple_new-macbookair-wallpaper-screen_11102020_big.jpg.large_2x.jpg` → `img/macbook-air-m1-rose-gold.jpg`
- `7751989536_03.webp` → `img/north-face-borealis-classic.webp`

Keep source attachments untouched.

## Layout and visual behavior

- Reuse the existing page title, shared shell, active Tools navigation, dark palette, and typography.
- Give each use-based photo group a consistent section heading, short description, and responsive card grid.
- Use a uniform image stage with contained images, matching the reference’s product-card presentation.
- Use repeatable card and list markup. New photo items join an existing section or a new section; new text-only items append to the final grouped list.
- Keep all photo sections above the text-only list at every viewport width.
- Add no JavaScript behavior, backend, dependencies, purchase links, or invented equipment.

## Verification

- Update static tests to assert category order, item names/specifications, image paths, image accessibility text, and text-only list placement.
- Verify all referenced local assets exist and the full static test suite passes.
- Review responsive card behavior and shared site styling in a browser if browser tooling is available.

## Files in scope

- `Tools.html`
- `STYLE.css`
- `tests/test_site.py`
- Four renamed copies under `img/`
- This design document and its implementation plan

Do not change unrelated files or the existing user modification to `.DS_Store`.
