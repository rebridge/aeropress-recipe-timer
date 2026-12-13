# dash.py: the day screens (weather + calendar). 128x64, built-in 8x8 font,
# so 16 characters across.
#
#   Sun Dec 13 Today     <- inverted header
#   Drizzle    62/36F
#   Now 59F  Rain 33%
#   -----------------
#   R 9a Standup         <- tag box = whose calendar, then time and title
#   A 12p Yoga
#   AR 6:30p Dinner w..
#           +2 more

W = 128
CHARS = 16
ROWS = (33, 41, 49, 57)        # y of each event line


def _right(d, s, y, color=1):
    d.text(s, W - len(s) * 8, y, color)


def _center(d, s, y):
    d.text(s, max(0, (W - len(s) * 8) // 2), y, 1)


def _header(d, left, right=""):
    d.fill_rect(0, 0, W, 10, 1)
    d.text(left, 1, 1, 0)
    if right:
        d.text(right, W - len(right) * 8 - 1, 1, 0)


def _event(d, y, tags, when, title):
    x = 0
    if tags:
        w = len(tags) * 8 + 1
        d.fill_rect(0, y, w, 8, 1)
        d.text(tags, 1, y, 0)
        x = w + 3
    s = (when + " " + title) if when else title
    room = (W - x) // 8
    if len(s) > room:
        s = s[:room - 1] + "."
    d.text(s, x, y, 1)


def draw_day(d, day, page, now_t, units, offline):
    """One day. page: 0 = today, 1 = tomorrow, ...  offline: data is old."""
    d.fill(0)
    _header(d, day.get("head", ""), "Today" if page == 0 else ("Tmrw" if page == 1 else ""))

    if "cond" in day:
        temps = "%s/%s%s" % (day.get("hi"), day.get("lo"), units)
        d.text(day["cond"][:CHARS - len(temps) - 1], 0, 12, 1)
        _right(d, temps, 12)
    left = ""
    if offline:
        left = "offline"
    elif page == 0 and now_t is not None:
        left = "Now %s%s" % (now_t, units)
    if left:
        d.text(left, 0, 22, 1)
    if day.get("rain") is not None:
        rain = "Rain %d%%" % day["rain"]
        if len(left) + 1 + len(rain) > CHARS:
            rain = "%d%%" % day["rain"]
        _right(d, rain, 22)
    d.hline(0, 31, W, 1)

    events = day.get("events") or []
    if not events:
        _center(d, "Nothing planned", 45)
    else:
        shown = events if len(events) <= len(ROWS) else events[:len(ROWS) - 1]
        for y, (tags, when, title) in zip(ROWS, shown):
            _event(d, y, tags, when, title)
        if len(shown) < len(events):
            _right(d, "+%d more" % (len(events) - len(shown)), ROWS[-1])
    d.show()


def draw_status(d, lines):
    """Before there's any data: what it's waiting for, and a reminder brew still works."""
    d.fill(0)
    _header(d, "Kitchen")
    y = 16
    for s in lines[:3]:
        _center(d, s[:CHARS], y)
        y += 11
    _center(d, "< turn: brew", 54)
    d.show()
