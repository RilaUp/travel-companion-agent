# Trip format v1

The input is a traveler-facing JSON projection, not the original booking archive. Start from [the fictional example](../../../../examples/city-weekend.json) in the repository. In a copied skill, see [blank input](../assets/trip-template.json). Keep originals and decision history in a separate private folder. Store source labels without booking numbers or private share URLs.

| Object | Required fields |
| --- | --- |
| Root | `schema: 1`, stable `id`, `title`, `intro`, arrays `cities`, `days`, `tasks` |
| City | `id`, `name`, `lead`, `orientation`, arrays `stories` and `options` |
| Story | `title`, `text`, source `label`, HTTPS `url`, ISO date `checked` |
| Option | `id`, `title`, `fit`, `tradeoff`, source `label`, HTTPS `url` |
| Day | `id`, `date` (YYYY-MM-DD), city's `id` as `city`, IANA `timezone`, `title`, `lead`, `route`, `pace`, `fallback`, array `stops`; optional `resources` with `label` and HTTPS `url` |
| Stop | `id`, `title`, `note`, `status` (booked, confirmed, planned, candidate or needs_check); optional local `start` and `end` (HH:MM). Booked stops require `start` and an `evidence` label. Optional `leg` |
| Leg | Exact `destination` and `mode` (walking, transit, driving or bicycling). Include `origin` only if explicit. To validate a timed connection, set `from_stop` to the preceding active stop, and include origin and non-negative integer `minutes` and `buffer`. |
| Task | `id`, `title`, `priority` (P0/P1/P2), `due` and `note` |

IDs use lowercase ASCII letters, digits and hyphens and begin with a letter. Each ID is unique across this trip. Keep the same ID after an edit so browser state and feedback remain useful. Use one day per date. For a cross-time-zone transfer, preserve each local time with its zone in the notes and omit an incompatible end time. Write active stops in visit order, with optional variants separate and labelled in the notes.

The CLI checks structure, active schedule overlaps, explicitly declared leg time plus arrival buffer, and unresolved stops. Opening hours, real routes, date-specific disruption, comfort and evidence freshness need research in the planning companion. Build retains open warnings visibly so drafts can be discussed.
