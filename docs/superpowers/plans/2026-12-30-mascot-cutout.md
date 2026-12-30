# Mascot Cutout Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Replace the Home mascot sheet with the supplied red crocodile sprite, preserving animation and producing a clean transparent cutout.

**Architecture:** Remove only near-white pixels connected to each source cell's perimeter, preserving enclosed light character details. Align 12 cells into the existing horizontal RGBA sprite dimensions so current CSS and reduced-motion behavior remain unchanged.

**Tech Stack:** Python standard library, ffmpeg, PNG RGBA.

**Spec:** `docs/superpowers/specs/2026-12-30-mascot-cutout-design.md`

## Global Constraints

- Source is a 1152×864 JPEG arranged as 4 columns × 3 rows of 288×288 cells.
- Output remains `resources/img/mascot-sprite.png`, 2592×280 RGBA, with 12 horizontal 216×280 frames.
- Keep existing `.about-mascot` sizing, position, animation, and reduced-motion behavior unchanged.
- Preserve enclosed white belly, teeth, and eye pixels; do not key all white pixels out.
- Do not commit, merge, or push.
- Add no dependency and keep no image-processing script in the project.

## Review Focus

- White background must become transparent; assert all source-cell corner samples map to alpha 0 in candidate cells.
- White character details must stay opaque; inspect belly and teeth across poses in the preview.
- Poses must not clip at sheet boundaries; inspect each of the 12 poses and verify fixed alignment.
- Sprite contract must remain compatible with existing CSS: verify exact output dimensions and 12-frame width.
- Cutout must have no white fringe against site background; inspect enlarged edges and final Home screenshots.

---

### Task 1: Replace mascot sprite with clean red cutout

**Files:**
- Replace: `resources/img/mascot-sprite.png`
- Inspect, do not modify: `STYLE.css`, `index.html`, `scripts.js`
- Verify: `tests/test_site.py`

**Interfaces:**
- Consumes: source image `/Users/loki/Downloads/Gemini_Generated_Image_058301795d05dde1.jpeg` and current 12-frame CSS sprite contract.
- Produces: transparent 2592×280 PNG; current CSS/JS keep consuming same path and dimensions.

- [x] **Step 1: Generate candidate outside the served asset path**

Use Python standard library with ffmpeg raw pixels. Per 288×288 tile, flood-fill pixels with all RGB channels ≥235 connected to tile edges; set only those pixels transparent. Preserve enclosed white pixels. Find one scale factor from the largest pose bounds that fits every pose within 208×260; use it for all frames. Center at x=108, align feet at y=272, and save 12 horizontal 216×280 cells as a 2592×280 RGBA candidate under this plan's `.superpowers/sdd/` workspace.

- [x] **Step 2: Run candidate self-checks and inspect all poses**

Assert PNG signature, 2592×280 dimensions, RGBA color type, and transparent top-left/top-right output pixels in each cell. Assert source pixel `(144, 180)` from frame 1 stays opaque near-white at candidate pixel `(108, 176)`. Generate a dark-background preview showing all 12 frames; inspect for white halos, missing pixels, and clipping. Do not copy candidate into `resources/img/` unless checks pass.

- [x] **Step 3: Replace `resources/img/mascot-sprite.png`**

Copy the approved candidate to the existing asset path. Do not edit CSS, HTML, or JavaScript.

- [x] **Step 4: Verify site and rendered mascot**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 tests/test_site.py`
Expected: all tests PASS.

Run: `git diff --check`
Expected: no whitespace errors.

Capture Home screenshots at desktop and mobile widths; confirm sprite loads, animation remains aligned, and cutout has no white fringe.
