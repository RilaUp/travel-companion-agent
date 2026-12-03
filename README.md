# Travel Companion Agent

English · [简体中文](README.zh-CN.md) · [Releases](https://github.com/RilaUp/travel-companion-agent/releases)

**A trip planner before you leave. A local guide when you arrive.**

Most trip planners give you places to visit. Travel Companion helps you decide **which places belong in the same day, what makes them worth seeing, and what to do if the day changes**. Start with a city, a few dates, or the bookings you already have. The agent asks what will actually change your plan, offers ideas you may not know to ask for, and turns your choices into a phone-friendly travel handbook you keep locally.

## When it helps

| Your situation | What Travel Companion does |
| --- | --- |
| **“I have ten days in Chiba. Should I add another city?”** | Gives you a short orientation and compares a few ways to spend the trip before asking you to pick: historic towns, the coast, or a Tokyo add-on. [See the example conversation](examples/chiba-intake.md). |
| **“I already booked a museum and a show.”** | Plans around those fixed times. Explains why stops go in that order, leaves time for meals and transit, and shows optional stops you can drop without breaking the day. |
| **“I’m already here and it’s raining.”** | Helps you revise the day around your next booking, with a revised route and a fallback. If you also keep a map or calendar, the skill calls out which copies need to change. |
| **“I need my itinerary at the border and my admission tickets later.”** | With the separate [Mobile Travel Wallet](https://github.com/RilaUp/mobile-travel-wallet), use **one private PDF** for both: show the itinerary if an officer asks, then find the original ticket for each visit. The PDF does not replace required entry documents or app-only tickets. |

## What you get in V1

- **A planning conversation and a local guide.** Learn how a city took shape and how its neighborhoods fit together. Then get one story per day: why the route works, what to notice at each stop, and what to skip first. Seasonal events, shows, museums and food stops are options, not automatic additions.
- **A mobile-friendly HTML handbook.** City and daily guides, fixed bookings, optional stops, Google Maps directions links, prioritized preparation, and a feedback export you can bring back to the agent. You choose where the file lives.
- **Optional maps, calendar and tickets.** The skill includes a verified Drive-first workflow for private Google My Maps and a playbook for keeping A/B calendar options separate. Account changes need your authorization and a compatible signed-in browser or tool; the standalone renderer does not sync accounts. Ticket PDF generation uses the separate wallet skill.

V1 is a reusable Agent Skill and a local renderer, not a hosted chatbot, booking service, or background monitor. The renderer checks declared timing and buffers, not real-time transit or opening hours. Directions and other external links need a connection.

## Get started

**Plan a trip in Codex.** Clone or download this repo and open it as a workspace. Send:

> Use $travel-companion. I have ten days in Chiba and might add another city. Give me a short orientation, show me a few directions I may not have considered, and ask only what changes the plan.

Keep one chat per trip; pin it if your client supports pinning. Pinning makes it easier to return but doesn’t start a conversation. In another compatible host, install the entire [travel-companion skill folder](.agents/skills/travel-companion/SKILL.md), not just its Markdown entry point.

**Try the handbook without an agent.** Download the synthetic HTML demo from the [V1 release](https://github.com/RilaUp/travel-companion-agent/releases/tag/v1.0.0) and open it in a browser. To build the same example yourself, run these commands from the repo root with Python 3.10+ and system IANA time-zone data:

```bash
python3 .agents/skills/travel-companion/scripts/travel_companion.py review examples/city-weekend.json
python3 .agents/skills/travel-companion/scripts/travel_companion.py build examples/city-weekend.json --output dist/handbook.html
```

Open `dist/handbook.html`. The demo uses real places with fictional dates, bookings, and day plans. For your own trip, copy the [blank trip template](.agents/skills/travel-companion/assets/trip-template.json) into the ignored `trips/` directory. Never commit actual bookings, tickets, or private map links.

## Help improve it

Start with the [product scope](docs/product.md) or [input format](.agents/skills/travel-companion/references/trip-format.md). Run `python3 -m unittest discover -s tests -v` before proposing a change. In an issue, describe the travel decision that was hardest and use fictional data to reproduce it.

[MIT License](LICENSE)
