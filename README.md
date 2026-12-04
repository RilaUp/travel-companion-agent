# Travel Companion Agent

English · [简体中文](README.zh-CN.md) · [Releases](https://github.com/RilaUp/travel-companion-agent/releases)

**Plan a self-guided trip, get ready to leave, and carry the plan with you.**

Travel Companion is for the gap between “I’d like to go” and “I know what I’m doing today.” Give it an idea, fixed dates, or the major stops and tickets you already booked. It helps you decide what to see, builds days you can actually follow, and prepares the things you’ll open on your phone. The goal isn’t another list of top attractions. It’s a trip you understand and can carry out yourself.

## What it does at each stage

1. **Plan the trip.** Get a short city overview first: how the city developed, how neighborhoods fit together, and a few distinct ways to explore everyday life, art, food, or architecture. Pick what appeals to you. The planner protects your must-dos and timed bookings, then fits nearby options around real opening hours, festivals, travel time, meals and rest. It can give you an A/B day with one shared booking, not two clashing plans.
2. **Get ready to leave.** Get a checklist with priorities and due dates for documents, transit apps and payment, airport transfers and what still needs confirmation. The guide goes beyond place names: what to look for in a museum if you have one hour, or which building details help explain the neighborhood’s history. The handbook puts that context next to the day you’ll use it.
3. **Use it on the trip.** Open today’s plan, see the next fixed booking, navigate to the next stop and find the ticket. If rain or a closure changes the day, work with the agent to protect the next booking and revise the affected day. The agent reconciles the authorized outputs by day and tells you which changes it verified, and which are still pending.

## What you take with you

| Output | What you use it for |
| --- | --- |
| **Mobile travel handbook (website)** | City guides, daily route and story, practical preparation, and links to the map, calendar and wallet when those links are available. Build it as a local HTML file; private hosting is a separate choice. |
| **Google Maps / My Maps** | Open navigation for the next leg. In an authorized private My Maps account, see dated stops, options and route order. A map pin isn’t a walking route. |
| **Google Calendar** | See timed anchors alongside your day. Keep alternatives A and B separate and tentative until you choose; keep the common booking once. |
| **One private PDF** | Show the itinerary if asked at the border, then find the original booking evidence and admission ticket for each stop. Generated separately by [Mobile Travel Wallet](https://github.com/RilaUp/mobile-travel-wallet). It doesn’t replace required entry documents or app-only tickets. |

The website, map and calendar use **the same approved day plan**. Each update regenerates the local package from one source; updating online copies requires the right account and authorization. The PDF is reviewed again when its itinerary summary or underlying booking evidence changes.

**Available here:** the planning skills, HTML renderer, daily map package and Calendar ICS export, plus the procedures for live delivery. An authorized agent with a compatible Google Calendar tool and signed-in browser can apply and verify changes; the standalone CLI does **not** write to Google or render ticket PDFs. The project does not book on your behalf or cover post-trip follow-up.

## Try it

**Plan with the agent.** Open this repository in Codex (or install the skill folders in a compatible host), then ask:

> Use $travel-companion. I’ve booked four nights in a city I don’t know. Start with the city and a few ways to explore it. Keep my booked museum fixed, make a departure checklist, and prepare a handbook, map, calendar and ticket wallet for my phone.

One conversation per trip makes it easy to resume. Pinning the chat does not start it. See the [Chiba intake example](examples/chiba-intake.md).

**Try the synthetic demo.** Download and unzip the demo from [Releases](https://github.com/RilaUp/travel-companion-agent/releases/latest), then open `handbook.html`. Or build the same project from the repository root, with Python 3.10+ and IANA time-zone data:

```bash
python3 .agents/skills/travel-companion/scripts/sync_trip_outputs.py examples/city-weekend.json --output-dir dist/demo
```

Open `dist/demo/current/handbook.html` in a browser. The sample uses real places and invented dates and bookings. Try changing one planned stop while keeping its ID, build again, and compare the receipt for the affected day. Keep real trip input under the ignored `trips/` folder. Do not commit traveler data, ticket files, or private map links.

## One companion, specialists you can use separately

- [Travel Companion](.agents/skills/travel-companion/SKILL.md): runs the journey from first idea to on-trip changes.
- [City Guide](.agents/skills/travel-city-guide/SKILL.md): city orientation, neighborhood sketches, architecture, history, museums and on-site reading.
- [Itinerary Planner](.agents/skills/travel-itinerary-planner/SKILL.md): protected anchors, feasible day routes, alternatives and departure checklist.
- [Travel Delivery](.agents/skills/travel-delivery/SKILL.md): website, private My Maps, Calendar and ticket-wallet handoffs with per-output verification.

[Product review and release boundaries](docs/journey-review.md) · [Input format](.agents/skills/travel-companion/references/trip-format.md) · [MIT License](LICENSE)
