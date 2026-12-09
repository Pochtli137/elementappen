"""Small bridge between the web app and the CleverTouch cloud (Touch E3).

GET  /api/heat            -> rooms with current temperature, mode and set points
POST /api/heat {json}     -> change mode or a temperature for one room or all rooms

Settings come from environment variables set in Vercel:
  CT_EMAIL, CT_PASSWORD   CleverTouch account (the same login as the app)
  APP_PIN                 code the web app must send in the X-Pin header
Without CT_EMAIL/CT_PASSWORD the endpoint serves demo data, so the app can be tried first.
"""
from http.server import BaseHTTPRequestHandler
import asyncio, hmac, json, os, copy

MODES = {"Comfort", "Eco", "Frost", "Program", "Boost", "Off"}
TEMPS = {"comfort": (5.5, 30), "eco": (5, 19), "frost": (0.5, 10), "boost": (5, 30)}

DEMO = {"home": "Demo", "demo": True, "rooms": [
    {"zone": "1", "name": "Vardagsrum", "current": 18.1, "heating": False, "mode": "Eco", "temps": {"comfort": 19, "eco": 19, "frost": 7, "boost": 28}},
    {"zone": "2", "name": "Sovrum 1", "current": 19.5, "heating": False, "mode": "Eco", "temps": {"comfort": 19, "eco": 19, "frost": 7, "boost": 28}},
    {"zone": "3", "name": "Sovrum 2", "current": 18.8, "heating": True, "mode": "Eco", "temps": {"comfort": 19, "eco": 19, "frost": 7, "boost": 28}},
    {"zone": "4", "name": "Kök", "current": 19.8, "heating": False, "mode": "Eco", "temps": {"comfort": 19, "eco": 19, "frost": 7, "boost": 28}}]}
_demo_state = copy.deepcopy(DEMO)


def _c(t):
    return None if t is None or t.celsius is None else round(t.celsius * 2) / 2


async def _with_home(fn):
    from clevertouch import Account
    async with Account() as acc:
        await acc.authenticate(os.environ["CT_EMAIL"], os.environ["CT_PASSWORD"])
        homes = await acc.get_homes()
        if not homes:
            raise RuntimeError("No home on this CleverTouch account")
        return await fn(homes[0])


def _radiators(home):
    from clevertouch.devices import Radiator
    return [d for d in home.devices.values() if isinstance(d, Radiator)]


def _snapshot(home):
    rooms = {}
    for r in _radiators(home):
        z = r.zone.id_local
        room = rooms.get(z)
        t = r.temperatures
        if room is None:
            rooms[z] = room = {"zone": z, "name": r.zone.label or r.label, "current": _c(t.get("current")),
                               "heating": r.active, "mode": str(r.heat_mode),
                               "temps": {k: _c(t.get(k)) for k in TEMPS}, "radiators": 0}
        room["radiators"] += 1
        room["heating"] = room["heating"] or r.active
    return {"home": home.info.label, "demo": False, "rooms": sorted(rooms.values(), key=lambda x: str(x["zone"]))}


async def _apply(home, body):
    zone, action = str(body.get("zone", "")), body.get("action")
    targets = [r for r in _radiators(home) if zone == "all" or r.zone.id_local == zone]
    if not targets:
        raise ValueError("Unknown room")
    for r in targets:
        if action == "mode":
            await r.set_heat_mode(body["mode"])
        elif action == "temp":
            await r.set_temperature(body["type"], float(body["value"]), "celsius")
    await home.refresh()
    return _snapshot(home)


def _validate(body):
    if body.get("action") == "mode":
        if body.get("mode") not in MODES:
            raise ValueError("Unknown mode")
    elif body.get("action") == "temp":
        lo_hi = TEMPS.get(body.get("type"))
        v = float(body.get("value", "nan"))
        if not lo_hi or not (lo_hi[0] <= v <= lo_hi[1]):
            raise ValueError("Temperature out of range")
    else:
        raise ValueError("Unknown action")


def _demo_apply(body):
    for room in _demo_state["rooms"]:
        if body["zone"] in ("all", room["zone"]):
            if body["action"] == "mode":
                room["mode"] = body["mode"]
            else:
                room["temps"][body["type"]] = float(body["value"])
    return _demo_state


class handler(BaseHTTPRequestHandler):
    def _send(self, code, data):
        raw = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _authorised(self):
        pin = os.environ.get("APP_PIN", "")
        given = self.headers.get("X-Pin", "")
        if not pin:
            return not os.environ.get("CT_EMAIL")  # demo needs no pin; real data always does
        return hmac.compare_digest(pin.encode(), given.encode())

    def _live(self):
        return bool(os.environ.get("CT_EMAIL") and os.environ.get("CT_PASSWORD"))

    def do_GET(self):
        if not self._authorised():
            return self._send(401, {"error": "Wrong code"})
        try:
            data = asyncio.run(_with_home(lambda h: asyncio.sleep(0, _snapshot(h)))) if self._live() else _demo_state
            self._send(200, data)
        except Exception as exc:  # report, never leak credentials
            self._send(502, {"error": "Could not reach CleverTouch: " + type(exc).__name__})

    def do_POST(self):
        if not self._authorised():
            return self._send(401, {"error": "Wrong code"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(min(n, 10000)) or b"{}")
            _validate(body)
        except (ValueError, KeyError) as exc:
            return self._send(400, {"error": str(exc)})
        try:
            data = asyncio.run(_with_home(lambda h: _apply(h, body))) if self._live() else _demo_apply(body)
            self._send(200, data)
        except ValueError as exc:
            self._send(400, {"error": str(exc)})
        except Exception as exc:
            self._send(502, {"error": "Could not reach CleverTouch: " + type(exc).__name__})
