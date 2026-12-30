# Mascot Cutout Design

## Intent
Replace Home's current green mascot animation with the supplied red 12-pose crocodile sheet, keeping its current placement and 2-second animation.

## Goals
- Remove only white background connected to each frame edge; retain enclosed white belly, teeth, and eye details.
- Align all 12 poses into the current 2592×280 horizontal transparent sprite contract (12 cells, 216×280 each).
- Keep existing `.about-mascot` sizing, position, animation, and reduced-motion behavior unchanged.
- Save a lossless RGBA PNG at `resources/img/mascot-sprite.png`.

## Non-goals
- Do not change mascot placement, size, timing, page copy, or animation logic.
- Do not use global white-threshold removal; it would erase white character details.
- Do not add a dependency or keep a processing script in the project.

## Approaches
- **Edge-connected background flood fill (selected):** remove near-white background per 288×288 source cell while preserving enclosed whites; align into the existing horizontal strip. Fits the provided sprite and current CSS contract.
- Global color-key threshold: simpler, but would punch holes in the white belly, teeth, and highlights.
- Static single-pose cutout: simplest, but discards the supplied animation frames and current mascot behavior.

## Design
Use the supplied JPEG's 4×3 grid of 288×288 cells. For each cell, flood-fill pixels with all RGB channels ≥235 from its perimeter to transparent alpha, preserve enclosed near-white character pixels, then find one shared scale factor that fits the largest pose within 208×260. Center each pose at x=108 and align feet at y=272 in a 216×280 cell. Assemble the 12 cells left-to-right and write one transparent PNG. Verify clean edges and retained white details in a dark-background preview; keep CSS and JS unchanged.

## Verification
Check output PNG dimensions and RGBA alpha. Confirm each cell has transparent background while enclosed belly pixels remain opaque. Run the existing static site tests, inspect the sprite preview and responsive Home screenshots, and run `git diff --check`.
