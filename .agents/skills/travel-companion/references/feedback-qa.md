# Feedback and QA

Use a private record of the affected city/day, feedback, reason, change, and acceptance check. Distinguish durable preferences (for example, lead with a short city story) from local facts (an entrance closes on this trip). A guest's complaint is evidence to inspect. Validate the source, change the relevant instruction or implementation, rebuild affected views and compare old and new. Ask the traveler to arbitrate only meaningful taste or trip tradeoffs.

| Role | Acceptance check |
| --- | --- |
| Traveler | I can pick from local options without knowing the city. I can read today's order, find the first anchor and open the next leg from my phone. |
| Product owner | A new trip produces the same workflow. Every phase has a next decision and a deliverable. Limits, approvals and data ownership are clear. |
| Engineer | IDs survive changes. Public inputs are invented. The build uses a consistent data contract. Date, local time, branch logic and errors remain visible. |
| QA | Verify at a phone and desktop width, keyboard flow, long copy, map links, stale evidence labels, sticky progress, skipped candidates and empty states. Independently compare confirmed anchors to source evidence. |

Before handing off a changed opening, replay the new-trip, partial-trip, and returning-trip cases in [first conversation and resume](first-conversation.md). Save user feedback as a general rule, a scoped traveler preference, or a trip-only correction; do not put private examples in the public project. Add a synthetic regression case for general behavior and compare the next output against it before delivery.

A same-day update should show the affected departure, what stays booked, the newly safe route or unresolved blocker, and the task to handle now. Re-open affected links and verify the next meeting place. After the trip, collect what fit, what felt rushed, and what would help the next traveler, and update instructions only for generalizable patterns.

If claiming offline readiness, open the actual output on the intended device, disconnect and reopen, confirm what still works, then document which actions require a network. A generated local file alone does not verify this scenario.
