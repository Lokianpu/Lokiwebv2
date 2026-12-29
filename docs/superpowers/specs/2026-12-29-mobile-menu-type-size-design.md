# Mobile menu text size — design

Date: 2026-12-29
Repo: `LokiWebSite`
Status: Approved in conversation; implementation requested

## Intent

Make expanded mobile navigation links less oversized on phones and other narrow screens.

## Approved design

Reduce `.mobile-link` font size from `18px` to `14px` in `STYLE.css`. Keep group labels and the `44px` minimum touch target unchanged. Desktop sidebar styles remain unchanged.

## Approaches

- Reduce only mobile navigation link font size — selected; matches request with one CSS value change.
- Reduce group labels or touch targets too — rejected; labels are already `9.5px`, and smaller targets harm usability.
- Change desktop sidebar type — rejected; request targets the expanded small-screen menu.

## Verification

Run the existing static test suite. Inspect the CSS diff to confirm only `.mobile-link` type size changed; verify mobile menu touch height remains `44px`.

## Files in scope

- `STYLE.css`
- This design document and its implementation plan
