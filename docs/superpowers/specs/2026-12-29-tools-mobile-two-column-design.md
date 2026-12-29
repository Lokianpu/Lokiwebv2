# Tools mobile card grid — design

Date: 2026-12-29
Repo: `LokiWebSite`
Status: Approved in conversation; implementation requested

## Intent

Make Tools-page product cards smaller on phones and narrow screens by showing two cards per row.

## Approved behavior

- `.gear-grid` uses two equal columns below `640px`, including screens narrower than `420px`.
- `.gear-grid` keeps three columns from `640px` up.
- The text-only `.gear-list` keeps its existing responsive layout.
- Cards keep `minmax(0, 1fr)` sizing to avoid narrow-screen overflow.

## Approaches

- Two card columns on narrow screens; preserve three wide-screen columns — selected; matches request without changing desktop layout.
- Two columns at every width — rejected; unnecessarily changes wide screens.
- Change `.gear-list` with `.gear-grid` — rejected; text groups have a separate layout purpose.

## Verification

Update static CSS contract tests for the base two-column card grid, existing text-list behavior, and three-column wide layout. Run focused Tools tests and the full suite; report known unrelated baseline failures.

## Files in scope

- `STYLE.css`
- `tests/test_site.py`
- This design document and its implementation plan
