# Elementappen: an unofficial web app for CleverTouch radiators (LVI/Purmo, Touch E3)

Live demo: https://elementappen.vercel.app. Not made by or affiliated with Purmo Group.

A small web app you can add to your phone's home screen. It talks to the same
CleverTouch cloud as the official app, through the open-source `clevertouch`
library (MIT, github.com/hemphen/clevertouch).

What it can do: show every room with its temperature, switch a room's mode
(Follow schedule, Home, Eco, Boost, Frost protection, Off), change Home/Eco/Frost
temperatures for one room or all rooms, and switch the whole flat to Eco or to the
schedule with one tap. What it cannot do yet: edit the weekly program itself.

## Put it online (about 10 minutes, free Vercel account)

1. Install the Vercel command line tool: `npm i -g vercel`
2. In this folder run: `vercel deploy --prod`
   (answer the questions; the defaults are fine). You get an address such as
   `https://elementappen.vercel.app`. Open it: it runs on demo data.
3. In the Vercel dashboard, open the project, Settings > Environment Variables, and add:
   - `CT_EMAIL`: your CleverTouch login email
   - `CT_PASSWORD`: your CleverTouch password (mark it Sensitive)
   - `APP_PIN`: a code of your choice; the app asks for it once per phone
4. Run `vercel deploy --prod` again so the new settings take effect.
5. On your phone, open the address, enter the code, then Share > Add to Home Screen.

Anyone who knows the address AND the code can change your heating, so pick a code
that is not 1234. To stop the app, delete the environment variables or the project.

## Files

- `api/heat.py`: the bridge to the CleverTouch cloud (GET reads rooms, POST changes them)
- `public/index.html`: the app itself
- `requirements.txt`, `vercel.json`: settings for Vercel
