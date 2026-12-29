# Use self-hosted navigation SVGs — design

Date: 2026-12-29
Status: Approved; implementation complete

## Intent

Make all nine existing self-hosted navigation SVG files power the current navigation and menu icons across all five pages.

## Design

Replace repeated inline navigation/menu SVG markup with aria-hidden icon placeholders carrying the existing `data-icon` names. Add CSS mask references to the matching files under `resources/icons/`. Use `currentColor` as each mask's fill so existing default, hover, and active icon colors remain intact.

Keep icon dimensions and layout unchanged. Keep icons available without JavaScript. Keep the SVG files self-hosted and unchanged.

## Approaches

- CSS masks referencing local SVG files — selected by user; preserves `currentColor`, active/hover states, and no-JavaScript behavior.
- External `<img>` references — rejected because external SVG images do not inherit surrounding `currentColor` reliably.
- JavaScript SVG injection — rejected because it adds runtime dependence and fails the site's no-JavaScript constraint.

## Scope

- Update navigation/menu icon markup in `index.html`, `Projects.html`, `Resources.html`, `Stack.html`, and `Tools.html`.
- Update icon rules in `STYLE.css`.
- Update static contract tests in `tests/test_site.py` to verify all nine local SVG paths are wired and icon accessibility/layout contracts remain.
- Do not change tech icons, photos, fonts, logo, or page content.
- Do not use Git or GitHub operations.

## Verification

Run focused navigation and accessibility contract tests, then the full unittest suite. Report the existing `test_home_content` capitalization mismatch if it remains. Browser visual verification requires Chrome DevTools MCP, which is not configured.
