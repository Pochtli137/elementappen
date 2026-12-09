# TODO

## State (9 Dec 2026)

- Live on demo data: https://elementappen.vercel.app. A push to `main` deploys.
- Done: responsive UI (sidebar and room grid from 900px), renamed to Elementappen,
  CleverTouch tagline and GitHub link in the app.
- Unverified: the live path against a real CleverTouch account has never run.
  The Settings page and the code screen were not looked at after the UI rebuild.

## Next

### 1. Put the login in Vercel (Kim does this, the password never goes through chat)

- [ ] `vercel env add CT_EMAIL production`
- [ ] `vercel env add CT_PASSWORD production`
- [ ] `vercel env add APP_PIN production` with a long code, not four digits:
      the endpoint has no rate limit and the source is public.
- [ ] Deploy again (`vercel deploy --prod` or any push to `main`).
- [ ] Open the app, enter the code, check that the four rooms show the right names
      and temperatures (`_snapshot()` in `api/heat.py` has only run on demo data).

### 2. Weekly schedule

- [ ] Dump the raw answer from the CleverTouch cloud and look for the weekly program.
      Unknown today whether it is there. The `clevertouch` library has no call for it.
- [ ] If it is there: show the schedule in the app (read only).
- [ ] Find the write call so the schedule can be changed. This is the uncertain part.
      Intended UX: `docs/prototype.html`.

### 3. In the same raw dump

- [x] Touch E3 firmware: V.03.05, read off the panel in a photo (9 Dec 2026). That is the
      minimum the CleverTouch Gen.2 app requires. Whether a newer one exists is unknown.
      The panel's screen has a black damaged patch over part of the menu.
- [x] Radiator model: Yali Digital. The type plate on one radiator reads "YALI D C0509521",
      "a RETTIG product" (photo, 9 Dec 2026). Yali Digital is one of the three models that
      pair with the Touch E3. Only one of the four radiators has been checked.
- [ ] Look for energy use per room.

## Later

- Rate limit on wrong codes in `api/heat.py`.
- Rename the local folder `heating-app` to `elementappen` (between sessions, it moves the memory folder).
