---
name: travel-delivery
description: Deliver an approved trip as a private mobile handbook, Google My Maps, Google Calendar, and a travel-document PDF. Use to build, publish, verify, or revise one or more of these outputs, or to open the traveler’s current day across them.
---

# Travel Delivery

Turn the agreed plan into things the traveler can actually open and use. For the full Travel Companion experience, present the four outputs as one package; let the traveler request any subset or point each to an existing destination. Separate permission to build local files from permission to write to a signed-in account. Do not make a booking, invite anyone, or enable public sharing to make a delivery work.

## One plan, four views

1. **Take the approved plan as the source of truth.** Preserve stable trip, day, stop and option IDs, the itinerary revision, each day's local date and IANA zone, ordered stops, protected bookings, mutually exclusive branches and source confidence. Confirm destination/account and the intended audience for writes; do not re-ask facts already known. Keep the originals and account/provider IDs in a private working record, not in public examples or the handbook input.
2. **Prepare the requested outputs.** Use [the handbook workflow](references/handbook.md), [My Maps workflow](references/maps.md), [Google Calendar workflow](references/calendar.md), and [travel-document PDF workflow](references/pdf.md) independently. Figure out what can be built before asking for a missing access step. Treat a file ready for import, a Drive upload, a calendar preview and an empty map as intermediate states, not a live update.
3. **Connect by travel day.** Use the same local date, stable day ID, order, branch labels and bilingual place names across the views. In the mobile handbook, co-locate that day's Map/Directions, Calendar and ticket entry points where available. Put the corresponding day link on managed calendar events; on a map pin add it only if the linked page remains appropriate for every authorized map viewer. Do not require a Mac-local URL on mobile or expose private ticket links in calendar or map metadata. Use view-only or provider-native private links that the traveler can open; never claim a calendar day deep link works without testing it.
4. **Read back and hand over.** In the private conversation, send the four outputs in one tidy list (or only what was requested); highlight today's route and anything the traveler still needs to do. Record each surface as **verified live**, **verified file**, **ready to import**, **blocked**, or **not needed**, with the verified revision and check time, or a concrete pending step. A local export or simulated check cannot prove a live write or phone access.
5. **When the plan changes, reconcile instead of recreating.** See [change receipts and acceptance](references/reconciliation.md). Reconfirm the canonical change, update the affected day in every relevant authorized output, and preserve unrelated items. If any output fails, leave the rest usable and explicitly flag what is still on the old revision. Do not say the package is in sync until the linked outputs match.

Inputs can be passed by another skill or directly as an approved itinerary. Do not infer approval of unresolved itinerary candidates from a request to generate a preview. For the Travel Companion renderer, see [trip format](../travel-companion/references/trip-format.md); with a standalone installation, use the host's equivalent renderer and verify the same deliverables. This is a workflow, not a background sync service.
