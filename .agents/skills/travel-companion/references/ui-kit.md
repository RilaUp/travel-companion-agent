# Travel Companion UI kit: lodge editorial

The handbook should read like a travel book, not a grid of bordered widgets. Warm paper and pine ink are shared; spacing, hierarchy and the few semantic surfaces do the grouping. Do not use a new color or border for a state that a component already supports.

| Primitive | Use |
|---|---|
| `tc-handbook` | Body scope and shared palette; load `assets/tc-components.css` once. |
| `tc-title`, `tc-section-title`, `tc-row-title` | Page, section and item titles. Page titles are 32/40px by width; utility text remains legible. |
| `tc-nav` with `tc-nav--site` or `tc-nav--inline` | Real navigation with one underline on the active control. Use aria-current or aria-pressed, never color alone. |
| `tc-list` + `tc-row` | Open lists; only adjacent rows draw a single separator. `tc-selected` is a soft background with a named selection state, not a border. |
| `tc-disclosure` (+ `tc-rule` if a boundary is needed) | Use native details/summary so keyboard toggles work. One chevron at the right, on the same row as the label. |
| `tc-notice`, `tc-notice--warning` | Filled panel for fixed times or a real warning; no competing border. |
| `tc-section`, `tc-surface`, `tc-main` | Unboxed sections by default. Keep surfaces rare. Use one gutter, the shared 8/12/16/24/32 spacing scale and 8/14 radius tokens. |
| `tc-date-grid` | Real date buttons, 4 columns on narrow phones and 8 on desktop. Use aria-pressed for the selected day. |

The renderer embeds the canonical sheet in its self-contained HTML. For a separately built private handbook, copy the same asset with `python3 scripts/sync_ui.py <existing-site-directory>`; `--check` detects drift. Do not patch the copy. Integrations add semantic component classes without changing itinerary IDs, dates, or map/checkbox handlers.

Review 320, 390 and 1440 CSS-pixel viewports. Inspect the city-tabs underline, selected/unselected rows, main-title hierarchy, footer padding, keyboard disclosure and warning colors in screenshots, not only with overflow checks. Compare the real London/Munich private pages locally and use a synthetic generated example publicly. PDFs may reuse the palette and hierarchy at the next export; original provider pages remain untouched.
