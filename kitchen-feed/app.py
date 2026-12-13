"""kitchen-feed: weather + calendars for the kitchen timer's day screens.

Fetches the Open-Meteo forecast and any number of iCal (ICS) calendar links in
the background, then serves:

  /kitchen.json   small JSON the Pico reads (one entry per day)
  /               a text preview of the same thing, for checking in a browser
  /healthz        "ok" while the server is running

Everything is configured with environment variables (see .env.example):

  LATITUDE, LONGITUDE   where the weather is for
  TZ                    e.g. America/New_York
  CAL_<TAG>=<url>       one per calendar; <TAG> is the 1-2 letters shown next to
                        its events on the screen, e.g. CAL_R=webcal://...
  DAYS                  how many days to send, today included (default 7)
  UNITS                 fahrenheit (default) or celsius

The app answers both at / and under /kitchen/, so it works behind
`tailscale serve --set-path /kitchen` whether or not the prefix is stripped.
"""

import datetime as dt
import html
import json
import os
import threading
import time
import traceback
import unicodedata
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events

PREFIX = "/kitchen"
PORT = int(os.environ.get("PORT", "8000"))
TZ = ZoneInfo(os.environ.get("TZ", "America/New_York"))
LAT = os.environ.get("LATITUDE", "")
LON = os.environ.get("LONGITUDE", "")
DAYS = max(1, min(14, int(os.environ.get("DAYS", "7"))))
UNITS = "celsius" if os.environ.get("UNITS", "").lower().startswith("c") else "fahrenheit"
WEATHER_EVERY_S = 30 * 60
CALENDAR_EVERY_S = 15 * 60
RETRY_S = 2 * 60
MAX_EVENTS = 12          # per day; the screen shows 4, the preview shows them all
TITLE_MAX = 40
LATE_NIGHT = dt.timedelta(hours=5)   # events ending before 5 am don't carry into that day
USER_AGENT = "kitchen-feed/1.0"

# CAL_R=..., CAL_A=...  ->  [("R", url), ("A", url)]
CALENDARS = sorted(
    (k[4:].upper()[:2], v.strip().replace("webcal://", "https://", 1))
    for k, v in os.environ.items()
    if k.startswith("CAL_") and len(k) > 4 and v.strip()
)

# WMO weather codes (Open-Meteo) -> short names that fit the 16-character screen
WMO = {
    0: "Clear", 1: "Clear", 2: "Pt cloudy", 3: "Cloudy",
    45: "Fog", 48: "Fog",
    51: "Drizzle", 53: "Drizzle", 55: "Drizzle", 56: "Frz drzl", 57: "Frz drzl",
    61: "Rain", 63: "Rain", 65: "Hvy rain", 66: "Frz rain", 67: "Frz rain",
    71: "Snow", 73: "Snow", 75: "Hvy snow", 77: "Snow",
    80: "Showers", 81: "Showers", 82: "Downpour", 85: "Snow shwr", 86: "Snow shwr",
    95: "T-storms", 96: "T-storms", 99: "T-storms",
}


def log(*args):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *args, flush=True)


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# ---- sources ---------------------------------------------------------------

class Source:
    """One upstream (the weather or a calendar): last good data + when it was tried."""

    def __init__(self, name, every_s):
        self.name = name
        self.every_s = every_s
        self.data = None          # last good result
        self.ok_at = 0.0          # time.time() of the last success
        self.next_at = 0.0        # when to try again
        self.error = None

    def due(self, now):
        return now >= self.next_at

    def run(self, now, fn):
        try:
            self.data = fn()
            self.ok_at = now
            self.error = None
            self.next_at = now + self.every_s
        except Exception as e:                       # keep the last good data
            self.error = "%s: %s" % (type(e).__name__, e)
            self.next_at = now + RETRY_S
            log("%s failed: %s" % (self.name, self.error))

    def status(self, now):
        return {"ok": self.error is None and self.data is not None,
                "age_s": int(now - self.ok_at) if self.ok_at else None,
                "error": self.error}


def get_weather():
    q = urllib.parse.urlencode({
        "latitude": LAT, "longitude": LON,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                 "precipitation_probability_max",
        "current": "temperature_2m,weather_code",
        "temperature_unit": UNITS,
        "timezone": str(TZ.key),
        "forecast_days": min(16, DAYS + 1),
    })
    d = json.loads(fetch("https://api.open-meteo.com/v1/forecast?" + q))
    daily = d["daily"]
    days = {}
    for i, date in enumerate(daily["time"]):
        code = daily["weather_code"][i]
        hi, lo = daily["temperature_2m_max"][i], daily["temperature_2m_min"][i]
        rain = daily["precipitation_probability_max"][i]
        days[date] = {
            "cond": WMO.get(code, "?") if code is not None else "?",
            "hi": round(hi) if hi is not None else None,
            "lo": round(lo) if lo is not None else None,
            "rain": round(rain) if rain is not None else None,
        }
    cur = d.get("current") or {}
    now_t = cur.get("temperature_2m")
    return {"days": days, "now_t": round(now_t) if now_t is not None else None}


# The Pico's built-in 8x8 font only has plain ASCII, and MicroPython draws each
# UTF-8 byte as its own glyph, so one curly apostrophe (what an iPhone types for
# ') becomes three blank cells. Titles go out as ASCII: typographic punctuation
# becomes its plain version, accents come off, emoji and the like are dropped.
PLAIN = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'",
    "\u02bc": "'", "\u00b4": "'", "\u201c": '"', "\u201d": '"', "\u201e": '"',
    "\u201f": '"', "\u2033": '"', "\u00ab": '"', "\u00bb": '"', "\u2010": "-",
    "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2015": "-",
    "\u2212": "-", "\u2026": "...", "\u2022": "*", "\u00b7": "-", "\u00d7": "x",
    "\u00a0": " ", "\u2009": " ", "\u202f": " ", "\u200b": "", "\u00df": "ss",
    "\u00e6": "ae", "\u00c6": "AE", "\u00f8": "o", "\u00d8": "O", "\u0153": "oe",
    "\u0152": "OE", "\u0142": "l", "\u0141": "L",
})


def screen_text(s):
    """Text the 8x8 font can draw: printable ASCII only, spaces collapsed."""
    s = unicodedata.normalize("NFKD", s.translate(PLAIN))
    out = []
    for ch in s:
        if " " <= ch <= "~":
            out.append(ch)
        elif ch.isspace():
            out.append(" ")
        elif ch.isalnum():
            out.append("?")                  # a letter we can't show: mark its place
        # else: accents (now separate marks), emoji, symbols: leave out
    return " ".join("".join(out).split())


def to_local(v):
    """An ICS start/end -> (aware local datetime, is_all_day)."""
    if isinstance(v, dt.datetime):
        if v.tzinfo is None:                 # "floating" time: means local time
            return v.replace(tzinfo=TZ), False
        return v.astimezone(TZ), False
    return dt.datetime.combine(v, dt.time(), TZ), True


def get_calendar(url):
    """Every occurrence from yesterday to DAYS+1 days out, recurring ones expanded."""
    cal = icalendar.Calendar.from_ical(fetch(url))
    today = dt.datetime.now(TZ).date()
    start, end = today - dt.timedelta(days=1), today + dt.timedelta(days=DAYS + 1)
    out = []
    for ev in recurring_ical_events.of(cal).between(start, end):
        if str(ev.get("STATUS", "")).upper() == "CANCELLED":
            continue
        s, all_day = to_local(ev.decoded("DTSTART"))
        if "DTEND" in ev:
            e, _ = to_local(ev.decoded("DTEND"))
        elif "DURATION" in ev:
            e = s + ev.decoded("DURATION")
        else:
            e = s + (dt.timedelta(days=1) if all_day else dt.timedelta(0))
        title = screen_text(str(ev.get("SUMMARY", ""))) or "(busy)"
        out.append((s, e, all_day, title[:TITLE_MAX]))
    return out


# ---- building the feed -------------------------------------------------------

def clock(t):
    """9:00 -> "9a", 18:30 -> "6:30p", 12:00 -> "12p" (short, for a 16-char screen)."""
    h = t.hour % 12 or 12
    m = "" if t.minute == 0 else ":%02d" % t.minute
    return "%d%s%s" % (h, m, "a" if t.hour < 12 else "p")


def events_for(day, cals):
    """[[tags, time, title], ...] for one date: all-day first, then by time."""
    d0 = dt.datetime.combine(day, dt.time(), TZ)
    d1 = d0 + dt.timedelta(days=1)
    found = {}   # (sort key, time, title) -> set of tags, so shared events show once
    for tag, occ in cals:
        for s, e, all_day, title in occ:
            hits = (s < d1 and e > d0) if e > s else (d0 <= s < d1)
            if not hits:
                continue
            if not all_day and s < d0 and e <= d0 + LATE_NIGHT:
                continue                     # last night's late event, not today's
            if all_day or s < d0:            # all-day, or carried over from yesterday
                key = ("0", "", title)
            else:
                key = ("1" + s.strftime("%H%M"), clock(s), title)
            found.setdefault(key, set()).add(tag)
    rows = [["".join(sorted(tags)), k[1], k[2]] for k, tags in sorted(found.items())]
    return rows[:MAX_EVENTS]


class Feed:
    def __init__(self):
        self.weather = Source("weather", WEATHER_EVERY_S)
        self.cals = [(tag, Source("calendar " + tag, CALENDAR_EVERY_S), url)
                     for tag, url in CALENDARS]

    def refresh(self):
        now = time.time()
        if LAT and LON and self.weather.due(now):
            self.weather.run(now, get_weather)
        for _tag, src, url in self.cals:
            if src.due(now):
                src.run(now, lambda u=url: get_calendar(u))

    def loop(self):
        while True:
            try:
                self.refresh()
            except Exception:
                traceback.print_exc()
            time.sleep(20)

    def build(self):
        now = time.time()
        local = dt.datetime.now(TZ)
        today = local.date()
        w = self.weather.data or {"days": {}, "now_t": None}
        cals = [(tag, src.data or []) for tag, src, _ in self.cals]
        days = []
        for i in range(DAYS):
            day = today + dt.timedelta(days=i)
            entry = {"date": day.isoformat(),
                     "head": "%s %s %d" % (day.strftime("%a"), day.strftime("%b"), day.day)}
            entry.update(w["days"].get(day.isoformat(), {}))
            entry["events"] = events_for(day, cals)
            days.append(entry)
        sources = ([self.weather] if LAT and LON else []) + [c[1] for c in self.cals]
        problems = [s.name for s in sources if s.error is not None or s.data is None]
        return {
            "v": 1,
            "date": today.isoformat(),
            # seconds since local midnight: the Pico uses it to know the time of day
            # and when "today" rolls over, without needing its own clock or timezone.
            "now_s": local.hour * 3600 + local.minute * 60 + local.second,
            "now_t": w["now_t"],
            "units": "F" if UNITS == "fahrenheit" else "C",
            "updated": local.strftime("%H:%M"),
            "problems": problems,
            "days": days,
            "sources": {s.name: s.status(now) for s in sources},
        }


FEED = Feed()


# ---- HTTP ------------------------------------------------------------------------

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<title>Kitchen feed</title>
<style>
:root {{ --bg:#f4f4f6; --card:#fff; --ink:#1b1b1f; --mute:#6b6b75; --line:#e2e2e8; --bad:#b3261e; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#111214; --card:#1b1c20; --ink:#ececf1; --mute:#9a9aa5; --line:#2c2d33; --bad:#ff8a80; }}
}}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.4 system-ui, sans-serif;
  padding: max(16px, env(safe-area-inset-top)) 16px max(16px, env(safe-area-inset-bottom)); }}
h1 {{ font-size:1.3rem; margin:0 0 4px; }}
.sub {{ color:var(--mute); margin:0 0 16px; font-size:.9rem; }}
.bad {{ color:var(--bad); }}
.grid {{ display:grid; gap:12px; grid-template-columns:repeat(auto-fill, minmax(260px, 1fr)); }}
.day {{ background:var(--card); border:1px solid var(--line); border-radius:12px; padding:12px 14px; }}
.day h2 {{ font-size:1rem; margin:0 0 2px; }}
.wx {{ color:var(--mute); margin:0 0 8px; }}
ul {{ list-style:none; margin:0; padding:0; }}
li {{ padding:3px 0; border-top:1px solid var(--line); display:flex; gap:8px; }}
.tag {{ font:600 .75rem ui-monospace, monospace; background:var(--ink); color:var(--card);
  border-radius:4px; padding:1px 5px; align-self:center; }}
.t {{ color:var(--mute); min-width:3.2em; }}
.none {{ color:var(--mute); }}
a {{ color:inherit; }}
</style></head><body>
<h1>Kitchen feed</h1>
<p class="sub">Updated {updated} · <a href="kitchen.json">kitchen.json</a>{problems}</p>
<div class="grid">{days}</div>
</body></html>"""


def render_page(f):
    cards = []
    for i, d in enumerate(f["days"]):
        label = "Today · " if i == 0 else ("Tomorrow · " if i == 1 else "")
        wx = ""
        if "cond" in d:
            wx = "%s · %s/%s°%s · rain %s%%" % (d["cond"], d["hi"], d["lo"], f["units"], d["rain"])
            if i == 0 and f["now_t"] is not None:
                wx = "Now %s°%s · %s" % (f["now_t"], f["units"], wx)
        rows = "".join(
            '<li><span class="tag">%s</span><span class="t">%s</span><span>%s</span></li>'
            % (html.escape(tags), html.escape(t or "all day"), html.escape(title))
            for tags, t, title in d["events"]
        ) or '<li class="none">Nothing planned</li>'
        cards.append('<section class="day"><h2>%s%s</h2><p class="wx">%s</p><ul>%s</ul></section>'
                     % (label, html.escape(d["head"]), html.escape(wx), rows))
    problems = ""
    if f["problems"]:
        problems = ' · <span class="bad">trouble: %s</span>' % html.escape(", ".join(f["problems"]))
    return PAGE.format(updated=f["updated"], problems=problems, days="".join(cards))


class Handler(BaseHTTPRequestHandler):
    server_version = "kitchen-feed"

    def _send(self, code, body, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path == PREFIX:                                  # /kitchen -> /kitchen/
            return self._send(301, b"", "text/plain", {"Location": PREFIX + "/"})
        if path.startswith(PREFIX + "/"):
            path = path[len(PREFIX):]
        if path == "/healthz":
            return self._send(200, b"ok\n", "text/plain")
        if path == "/kitchen.json":
            body = json.dumps(FEED.build(), separators=(",", ":")).encode()
            return self._send(200, body, "application/json")
        if path in ("/", "/index.html"):
            return self._send(200, render_page(FEED.build()).encode(), "text/html; charset=utf-8")
        return self._send(404, b"not found\n", "text/plain")

    do_HEAD = do_GET

    def log_message(self, fmt, *args):
        pass                                                # keep the logs quiet


def main():
    if not (LAT and LON):
        log("LATITUDE/LONGITUDE not set: no weather")
    log("calendars: %s" % (", ".join(t for t, _ in CALENDARS) or "none"))
    FEED.refresh()                       # first fetch before serving, so data is ready
    threading.Thread(target=FEED.loop, daemon=True).start()
    log("listening on :%d" % PORT)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
