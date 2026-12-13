# main.py: kitchen timer. Runs at power-up.
#
#   Pages:  [Brew] <- turn -> [Today] -> [Tomorrow] -> ... (a week ahead)
#
#   On a day page:   turn = change day, press = screen off
#   On Brew:         press = start / pause / resume (or skip the 3-2-1)
#                    hold  = reset to Ready
#   While brewing:   the knob only controls the brew; turning does nothing
#   Screen off:      any turn or press turns it back on (and does nothing else)
#
#   Left alone, it goes back to Today after 30 s (60 s on Brew or after a brew),
#   and the screen turns itself off at night (see NIGHT in config.py).
import time
import display
import ui
import dash
from inputs import Button, Encoder
from sound import Sound
from timer import BrewTimer, IDLE, DONE
from recipe import ULTIMATE
from net import WiFi, Feed

try:
    import config
except ImportError:
    config = None

STEP = [(1319, 90), (0, 70), (1319, 160)]          # two-note "next step" chime
SOUNDS = {
    "count":  [(880, 60)],
    "start":  STEP,
    "step":   STEP,
    "tick":   [(880, 35)],                            # last 3 s of a step
    "done":   [(784, 140), (988, 140), (1175, 140), (1568, 400)],
    "pause":  [(659, 80)],
    "resume": [(988, 80)],
    "reset":  [(988, 60), (0, 30), (659, 120)],
}

BREW, TODAY = -1, 0              # page numbers; 1 = tomorrow, 2 = the day after, ...
HOME_AFTER_MS = 30_000           # back to Today after this long untouched...
HOME_AFTER_BREW_MS = 60_000      # ...or this long on the Brew page / "Enjoy!"
NIGHT_IDLE_MS = 60_000           # at night, screen off after this long untouched
OFFLINE_AFTER_MS = 2 * 3600_000  # say "offline" when the data is older than this
NIGHT = getattr(config, "NIGHT", (22, 6))
REVERSE = getattr(config, "REVERSE_KNOB", False)

time.sleep_ms(500)   # give the screen a moment to power up before talking to it
d = display.make()
btn = Button(12)
knob = Encoder(10, 11)
snd = Sound(15)
brew = BrewTimer(ULTIMATE)

wifi = feed = None
if config and getattr(config, "WIFI_SSID", "") and getattr(config, "FEED_URL", ""):
    try:
        wifi = WiFi(config.WIFI_SSID, config.WIFI_PASSWORD)
        feed = Feed(config.FEED_URL)
    except Exception as e:
        print("Wi-Fi setup failed:", e)

page = TODAY
asleep = False
last_touch = time.ticks_ms()
last_knob = knob.position()
last_hour = None
shown = None


def at_night(hour):
    if not NIGHT:
        return False
    start, end = NIGHT
    return (hour >= start or hour < end) if start > end else (start <= hour < end)


def screen(on):
    global asleep, shown
    try:
        display.power(d, on)
    except OSError:
        pass
    asleep = not on
    shown = None                  # redraw on wake


def days_info(now):
    """(today's index into feed days, hour) or (None, None) without data."""
    c = feed.clock(now) if feed else None
    if c is None:
        return None, None
    return c[0], c[1] // 3600


def max_page(today):
    if today is None:
        return TODAY
    return max(TODAY, len(feed.data["days"]) - 1 - today)


def draw(now, today):
    global shown
    if page == BREW or brew.state != IDLE:
        v = brew.view(now)
        k = ("brew",) + ui.key(v)
        if k != shown:
            ui.draw(d, v)
            shown = k
        return

    if today is None or today + page >= len(feed.data["days"]):
        if not feed:
            lines = ["No Wi-Fi set up", "(config.py)"]
        elif not wifi.ok():
            lines = ["Connecting", "to Wi-Fi..."]
        elif feed.error:
            lines = ["Can't reach", "the server", feed.error]
        else:
            lines = ["Getting the", "forecast..."]
        k = ("status",) + tuple(lines)
        if k != shown:
            dash.draw_status(d, lines)
            shown = k
        return

    offline = feed.age_ms(now) > OFFLINE_AFTER_MS
    k = ("day", page, today, feed.version, offline)
    if k != shown:
        data = feed.data
        dash.draw_day(d, data["days"][today + page], page, data.get("now_t"),
                      data.get("units", "F"), offline)
        shown = k


while True:
    now = time.ticks_ms()
    today, hour = days_info(now)

    # ---- the knob ---------------------------------------------------------
    b = btn.poll()
    pos = knob.position()
    turn = (last_knob - pos) if REVERSE else (pos - last_knob)
    last_knob = pos
    if b or turn:
        last_touch = now

    events = []
    brewing = brew.state not in (IDLE, DONE)
    if asleep:
        if b or turn:                          # the touch only wakes it
            screen(True)
            page = TODAY
            if feed:
                feed.refresh_if_older(now, 5 * 60_000)
    elif brewing:
        page = BREW
        if b == "short":
            events += brew.press(now)
        elif b == "long":
            events += brew.hold(now)
    else:
        if turn:
            page = min(max(page + turn, BREW), max_page(today))
            if page != BREW and brew.state == DONE:
                brew.reset()                   # quietly back to Ready for next time
        if page == BREW:
            if b == "short":
                events += brew.press(now)
            elif b == "long":
                events += brew.hold(now)
        elif b == "short":
            screen(False)

    # ---- the brew ---------------------------------------------------------
    events += brew.update(now)
    for e in events:
        if e[0] == "done":
            last_touch = now                   # "Enjoy!" stays up a while
        if e[0] in SOUNDS:
            snd.play(SOUNDS[e[0]])
    snd.update()

    # ---- left alone ---------------------------------------------------------
    brewing = brew.state not in (IDLE, DONE)
    idle_ms = time.ticks_diff(now, last_touch)
    if not asleep and not brewing and page != TODAY:
        wait = HOME_AFTER_BREW_MS if page == BREW else HOME_AFTER_MS
        if idle_ms > wait:
            if brew.state == DONE:
                brew.reset()
            page = TODAY
    if hour is not None:
        if not asleep and not brewing and at_night(hour) and idle_ms > NIGHT_IDLE_MS:
            screen(False)
        if asleep and last_hour is not None and hour != last_hour and NIGHT and hour == NIGHT[1]:
            screen(True)                       # good morning
            page = TODAY
        last_hour = hour
    if page > max_page(today):
        page = max_page(today)

    # ---- network (never while brewing or on the Brew page) ---------------------
    if wifi:
        wifi.poll(now)
        feed.poll(now, allowed=wifi.ok() and not brewing and page != BREW)

    # ---- screen -----------------------------------------------------------------
    if not asleep:
        try:
            draw(now, today)
        except OSError:
            shown = None        # screen didn't answer (loose pin?): try again next loop

    time.sleep_ms(5)
