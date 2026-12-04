---
name: travel-itinerary-planner
description: Co-plan a feasible day-by-day itinerary and departure checklist around booked and traveler-required stops, date-specific local options, and real transfer constraints. Use to compare routes, prepare for departure, or revise affected days after a change.
---

# Travel Itinerary Planner

Turn the traveler's choices into a day they can actually follow. Plan and prepare; hand off approved changes to the delivery workflow rather than implying the website, map, calendar, or PDF has updated.

## 1. Establish the anchors and the choices

- Start from the guide's city orientation and exploration options if available. When the traveler hasn't chosen a direction, give two or three concrete ways to explore and the tradeoff before asking which they prefer. Reuse existing answers, evidence, cities and dates; ask at most three questions that change the next decision. Common dependencies are the travel party's pace and mobility, a non-movable booking, or whether the traveler would rather change bases than backtrack.
- In private state distinguish **booked** (original confirmation; exact entrance, local time and any cutoff), **confirmed** (a traveler must-do, flexible in time unless they say otherwise), **planned** (part of the recommended route), **candidate** (optional or unselected A/B) and **needs_check** (unresolved). Do not downgrade a must-do to fit a candidate. If two fixed commitments conflict, show the conflict, first feasible alternatives, and the decision needed. Never cancel or rebook.
- Work provisionally if dates or exact commitments are unknown. Label the outline, what assumptions matter, and what cannot yet be verified.

## 2. Check feasibility on the actual calendar

- Verify venue/organizer and transport operator information for the date, including public-holiday exceptions, seasonal programmes, timed entry, last admission, queue and transfer requirements. Use original documents for booking facts. Record source, checked date and confidence privately; do not assert seats or availability from an opening-hours page. Mark provisionally timed items and recheck near departure when material.
- Fit the day around a geographic cluster or an explicit reason to cross town. Allow door-to-door movement, check-in, bag drop, meals, waits, rest and accessibility. For each timed anchor, work back from the arrival target and check that the preceding stop can end by `anchor start − transfer − arrival buffer`. Use separate local time zones for each cross-zone leg; consider overnight day rollovers instead of subtracting bare local times.
- Give the user the why of the order, the must-do spine, two or three relevant optional items at most, the first cut if running late, and a bad-weather or low-energy alternative where it changes the outcome. An option needs a real decision window, a time or detour estimate, and the safe point at which to skip it. Use entrances and official local names so the next leg is findable.
- When choosing between A and B, label them mutually exclusive, use stable variant IDs, and put their shared anchor outside the variants. Check each branch independently against the same arrival target and say when to choose it. Until selected, do not stack both in the active route or duplicate the common booking.

## 3. Build the departure checklist from the itinerary

- **P0** could stop the trip, cost an anchor, or leave a material risk unresolved: entry requirements, travel documents, boarding/check-in, tight connections, and critical transfers. **P1** makes the trip easier: weather-appropriate clothing, luggage, payment/connectivity and local transit setup. **P2** is optional.
- Every row has an owner, action, due time or trigger in the relevant local zone, and proof of completion. For the first leg, say what route/payment/ticket app to test, which rules apply, and what to do if the phone or payment method fails. Offer a realistic fallback for an unconfirmed critical transfer. If identity or entry details matter, ask only what changes the official eligibility check. A checklist row does not mean something was booked, paid, or scheduled.
- Example: “P0 · Confirm pickup by 18:00 local the day before departure. Done when the operator confirms pickup spot, time, destination terminal and price; keep the dated public-transport fallback.”

## 4. Hand off a selected plan or a precise change

Maintain, privately, the chosen route and alternatives, original evidence pointers, sources/check times, stable city/day/stop/task IDs, and managed output IDs where available. When a traveler changes a plan:

1. Identify the affected days, next hard anchor, and any adjacent transport or departure task genuinely impacted. Keep unrelated days and external records unchanged.
2. Recheck the affected routes, route options and tasks. Show a short **before → after**, what did not change, why the new route still works, and any pending proof. Ask only for unresolved decisions; distinguish and preserve the user's approval of the proposed revision.
3. Give the delivery workflow the revision ID, affected dates/time zones, old/new managed route/stop/task IDs, active route and alternatives, unchanged anchors, plus which output surfaces need updates. Update website, map and calendar from the same approved revision. If dates, transport, lodging or ticket evidence shown in a private PDF changed, flag the old PDF stale or rebuild it in scope; don't issue a needless rebuild. Provider writes, sharing settings and read-back are owned by the delivery workflow.

### Current Travel Companion handbook projection

For the repo's renderer, use its [trip format](../travel-companion/references/trip-format.md). For a separately installed copy, this skill still works as a planning workflow; the core handoff is the private plan, tasks and revision checklist above. In JSON v1, use stable IDs; each day has one IANA zone and stops in active visit order; booked stops need local start and an evidence label. Attach an explicit origin, `from_stop`, destination, mode, minutes and buffer for checked timed connections. Present alternatives as clearly marked candidate notes, not overlapping active stops; record structured branches in the private plan. For each prep task, put local time and zone/trigger in `due` and pack owner, evidence check and fallback into `note`. Project only safe source labels, not private document keys.

Before delivery, spot-check a hard anchor's timetable math, one optional stop's availability and cutoff, meals/rest, prep deadlines, and scope of any revised output. Show unresolved items rather than declaring the plan complete.
