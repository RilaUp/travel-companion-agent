# Product scope and roadmap

For the current product acceptance by trip stage, see [journey review](journey-review.md).

**Promise.** A traveler can start with an incomplete idea, make choices with an informed local guide, and carry the result through departure and the trip. Each reply or page should clarify the next decision or action.

The primary user plans independently and wants help seeing what they would otherwise miss. A trip has more than a list of attractions. It has fixed commitments, preferences, usable geography, a daily story, things to prepare, and choices that can change.

## Ownership

| Capability | How to deliver it |
| --- | --- |
| Interview, active discovery and private continuity | Own. Save known facts, preferences, source confidence, next decision and accepted changes. Ask narrowly and offer examples first. |
| Place interpretation, route explanation and product voice | Own. Maintain an original editorial reference and fixtures. Use museum interpretation and content design as optional inputs. |
| Writing and UI review | Reuse proven guidance for clear labels, responsive hierarchy, focus and accessibility. Keep the product's style, status model and QA original. |
| Scheduling and feasibility | Own the protected anchors, branch logic, buffers, effort budget and affected-leg review. Reuse operator, venue and route-provider information as evidence. |
| Preparation and replan | Own prioritization, user-controlled fallback and changed-item summaries. Use calendar or reminder tools only when explicitly authorized. |
| Map, official sources and documents | Reuse Google Maps URLs and public primary sources. Treat authorized My Maps and calendar writes as optional adapters with stable IDs and readback. The separate Mobile Travel Wallet handles private document output. |
| Feedback and quality | Own the loop from traveler observation through a testable change. Keep traveler, product, engineering and QA review distinct for significant releases. |

## Release gates

| Priority | Capability and current boundary | Acceptance |
| --- | --- | --- |
| Available | Interactive planning in a skill host, structured public demo, daily and city guide, checklist, feedback export, map deep links and deterministic timing checks. | A fresh workspace can run the demo and bring a second destination into the same workflow. See the Chiba intake scenario and suite. |
| P0 | Portable private plan state. The current CLI reads a JSON projection and the agent updates it. | Record interview answers, confirmed anchors, choices, dismissals and change history in one durable schema. Resume after a new session without re-asking or losing decisions. Preserve browser and external identifiers. |
| P0 | Real route feasibility. The current CLI checks declared times and buffers. | Validate cross-time-zone transfers and date-specific service, openings and access, separate mutually exclusive branches in data, and exercise a missed-train or closure scenario with a protected anchor. |
| P1 | In-trip access beyond a local file, and interruption recovery. | On actual iOS and Android devices, open the day view before leaving, disconnect and reopen it, check directions fallback and confirm recovery after cache removal. Make notification delivery, missed delivery and timezone behaviour observable. |
| P1 | Opt-in provider updates. The current release generates per-day links, a map manifest and city CSVs, and Calendar ICS from one itinerary. Live reconciliation is assisted, not automatic. | Preview before calendar, reminder or map writes. Update stable IDs without duplicates, read back changes, handle failures and show the last verified time. |
| P1 | End-to-end evaluations and discovery quality. | Dry-run first replies, multi-city tradeoffs, revised routes and data privacy on varied cases. Include seasonal uncertainty, accessibility, a disruption and a user rejecting the first recommendation. |
| Later | Commercial booking or managed assistance. | Add only when the ownership, provider permissions, payment and cancellation flow and real-world support are defined. |

## Success measures to instrument in a later release

- First conversation produces a destination choice the traveler can make and asks only questions that change it.
- A traveler can find the next hard anchor and open the next leg from the phone without extra explanation.
- Every critical estimated connection has an owner and an evidence check or a visible unresolved status.
- A plan update preserves fixed bookings and updates only the relevant day, prep and navigation.
