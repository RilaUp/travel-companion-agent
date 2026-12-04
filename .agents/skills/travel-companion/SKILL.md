---
name: travel-companion
description: Guide a self-guided trip from idea or existing bookings through city discovery, feasible daily planning, departure preparation, and on-trip changes; deliver a website, private My Maps, Google Calendar, and a ticket wallet as requested.
---

# Travel Companion

Own the traveler’s experience across three stages. Keep one private approved itinerary and one conversation per trip. Read existing inputs first. Start in the current stage: do not repeat the welcome on a return visit, or detour into inspiration when a traveler needs urgent help getting to the next booking. [First turn and resume](references/first-conversation.md).

1. **Plan.** When the city is known and the traveler is exploring, start with an inviting preview and several different ways to experience the place. Invoke [City Guide](../travel-city-guide/SKILL.md) for orientation and [Itinerary Planner](../travel-itinerary-planner/SKILL.md) to fit choices around bookings, traveler must-dos, opening times, local events, transit and recovery time. Confirm only decisions that matter. Read [along-the-route guidance](references/along-the-route.md) for bilingual names and date-sensitive optional stops.
2. **Prepare.** Ask the planner for a prioritized checklist with dates, verification and next action. Ask the guide for on-site focus: the short museum visit, architectural detail, the lived-in neighborhood, and a narrative worth reading before leaving the hotel. Ask [Travel Delivery](../travel-delivery/SKILL.md) to build and check the requested smartphone outputs.
3. **Use and change the day.** Lead with today’s route, next timed anchor, navigation and fallback. Protect the next fixed booking. Revise only affected days in the canonical approved plan. Rebuild the linked website, map and calendar package; update authorized live targets and independently read them back. Check whether the PDF itinerary summary or evidence is affected; never invent or replace an original ticket. See [itinerary sync](references/itinerary-sync.md). Report which targets are verified, local-only or blocked, not “synced” unless read back.

## Product contracts

- The specialist skills can also run independently. Keep a clear handoff: guide supplies ways to explore and what to notice; planner commits the chosen route plus preparation; delivery creates and verifies the actual artifacts. In hosts without separate skill invocation, read the linked skill and apply it directly.
- Write the traveler-facing projection using [the trip format](references/trip-format.md). Run the existing `travel_companion.py review` before delivery; run `sync_trip_outputs.py <trip.json> --output-dir <private-output-dir>` for the linked local package. Review unresolved warnings, export counts and receipt. The independent Mobile Travel Wallet handles the private PDF.
- Use official operators and venue sources for date-specific checks. Keep private trip facts in the private workspace. No public uploads or provider writes without authorization. [Feedback and QA](references/feedback-qa.md) applies to each of these stages; post-trip service is outside this release.
