# Elementappen

A simple web app (phone-first) to control Kim's LVI/Purmo electric radiators, which sit behind a
Touch E3 hub and the CleverTouch cloud. It replaces the official "CleverTouch Gen.2" app, which is
hard to understand. Goal: an app Kim understands and can use. Not a product, not for sale.

## How it works
- `api/heat.py`: Vercel Python function. Uses the open-source `clevertouch` library (PyPI, MIT,
  github.com/hemphen/clevertouch) to log in to the CleverTouch cloud (e3.lvi.eu).
  - GET  /api/heat -> {home, demo, rooms:[{zone, name, current, heating, mode, temps:{comfort,eco,frost,boost}}]}
  - POST /api/heat {zone:"<id>"|"all", action:"mode", mode:"Comfort|Eco|Frost|Program|Boost|Off"}
  - POST /api/heat {zone, action:"temp", type:"comfort|eco|frost|boost", value:<celsius>}
  - Env vars: CT_EMAIL, CT_PASSWORD (CleverTouch login), APP_PIN (sent by the app as X-Pin).
    Without CT_EMAIL/CT_PASSWORD it serves demo data and needs no pin.
- `public/index.html`: the whole front end, vanilla JS, no build step. Plain-language modes:
  Program = "Follow schedule", Comfort = "Home", Eco = "Eco", Boost, Frost = "Frost protection", Off.
- `docs/prototype.html`: the earlier clickable prototype (fake data) with a weekly schedule editor.
- `devserver.py`: local test server with demo data: `python3 devserver.py` -> http://127.0.0.1:8765

## Status
- Current state and next steps live in `TODO.md`.
- Tested only against demo data. The live path (real CleverTouch account) has NOT been run yet.
  First real run: check `_snapshot()` field mapping (zone labels, temps in tenths of F converted to C).
- Deployed 9 Dec 2026 on demo data: https://elementappen.vercel.app (Vercel project `elementappen`,
  connected to the GitHub repo: a push to `main` deploys to production).
  Repo: github.com/Pochtli137/elementappen (public; the local folder is still `heating-app`). Commits use the GitHub noreply address.
- Next: add CT_EMAIL, CT_PASSWORD, APP_PIN with `vercel env add <NAME> production`, then deploy again.
- The pin has no rate limit and the source is public: use a long code, not four digits.
- Missing: editing the weekly program (the library has no call for it). The schedule lives in the
  Touch E3; an editor would need the program endpoints reverse-engineered from e3.lvi.eu.

## Known facts about Kim's setup (from app screenshots, 9 Dec 2026)
- Four rooms: Vardagsrum, Sovrum 1, Sovrum 2, Kök. All on Eco.
- Comfort, Eco and Program temperatures were all 19°C, so neither schedule nor Eco saved anything.

## Ideas, in order
1. Deploy and verify against the real account.
2. Weekly program read/edit (see docs/prototype.html for the intended UX).
3. Energy use per room (the Touch E3 reports it; check what the API returns).
