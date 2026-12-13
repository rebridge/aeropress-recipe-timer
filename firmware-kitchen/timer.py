# timer.py: the brew state machine.
#
#   idle --press--> countdown (3, 2, 1) --> running <--press--> paused
#                                              |
#                                              v
#   (hold the knob anywhere = reset)          done --press--> countdown
#
# No hardware imports, so it also runs with regular Python on your computer:
#   python3 firmware-kitchen/test_timer.py
# Time is passed in as `now` (time.ticks_ms() on the Pico), and every method
# returns a list of events like ("step", 2) that main.py turns into sounds.

try:
    from time import ticks_diff, ticks_add      # MicroPython: wrap-safe
except ImportError:                              # regular Python
    def ticks_diff(a, b):
        return a - b

    def ticks_add(a, b):
        return a + b

IDLE = "idle"
COUNTDOWN = "countdown"
RUNNING = "running"
PAUSED = "paused"
DONE = "done"

COUNTDOWN_S = 3
TICK_MIN_STEP_S = 10   # tick the last 3 s only of steps at least this long (like the web app)


class BrewTimer:
    def __init__(self, recipe):
        self.recipe = recipe
        self.steps = recipe["steps"]
        self.total_ms = self.steps[-1][2] * 1000
        self.marks = [st[1] * 1000 for st in self.steps[1:]]   # step boundaries
        self.reset()

    # ---- inputs ----------------------------------------------------------
    def reset(self):
        self.state = IDLE
        self.t0 = 0          # ticks_ms when elapsed was 0 (moved forward on resume)
        self.frozen = 0      # elapsed ms while paused or done
        self.cd_start = 0    # ticks_ms when the countdown began
        self.count = 0       # 3, 2, 1 during the countdown
        self.step = -1
        self.last_sec = -1
        return [("reset",)]

    def press(self, now):
        """Short press of the knob."""
        if self.state in (IDLE, DONE):
            self.reset()
            self.state = COUNTDOWN
            self.cd_start = now
            self.count = COUNTDOWN_S
            return [("count", self.count)]
        if self.state == COUNTDOWN:
            return self._start(now)              # skip the rest of the countdown
        if self.state == RUNNING:
            self.frozen = self.elapsed(now)
            self.state = PAUSED
            return [("pause",)]
        self.t0 = ticks_add(now, -self.frozen)   # PAUSED: carry on where we left off
        self.state = RUNNING
        return [("resume",)]

    def hold(self, now):
        """Long press of the knob: back to Ready."""
        return [] if self.state == IDLE else self.reset()

    # ---- the clock ---------------------------------------------------------
    def update(self, now):
        """Call every loop. Returns the events that happened since last time."""
        if self.state == COUNTDOWN:
            gone = ticks_diff(now, self.cd_start)
            if gone >= COUNTDOWN_S * 1000:
                return self._start(ticks_add(self.cd_start, COUNTDOWN_S * 1000))
            n = COUNTDOWN_S - gone // 1000
            if n != self.count:
                self.count = n
                return [("count", n)]
            return []
        if self.state != RUNNING:
            return []

        e = self.elapsed(now)
        if e >= self.total_ms:
            self.state = DONE
            self.frozen = self.total_ms
            return [("done",)]

        events = []
        i = self.step_at(e)
        if i != self.step:
            self.step = i
            events.append(("step", i))
        sec = e // 1000
        if sec != self.last_sec:
            self.last_sec = sec
            _, start, end, _ = self.steps[i]
            left = end * 1000 - e
            if 200 < left <= 3000 and end - start >= TICK_MIN_STEP_S:
                events.append(("tick",))
        return events

    def _start(self, t0):
        self.state = RUNNING
        self.t0 = t0
        self.step = 0
        self.last_sec = 0
        return [("start",)]

    # ---- reading it ----------------------------------------------------------
    def elapsed(self, now):
        if self.state == RUNNING:
            return ticks_diff(now, self.t0)
        if self.state in (PAUSED, DONE):
            return self.frozen
        return 0

    def step_at(self, e):
        for i, st in enumerate(self.steps):
            if e < st[2] * 1000:
                return i
        return len(self.steps) - 1

    def view(self, now):
        """Everything the screen needs, as plain values."""
        e = min(self.elapsed(now), self.total_ms)
        r = self.recipe
        v = {"state": self.state, "elapsed": e, "total": self.total_ms,
             "count": self.count, "marks": self.marks,
             "dose": r.get("dose"), "water": r.get("water")}
        if self.state in (RUNNING, PAUSED):
            i = self.step_at(e)
            name, start, end, hint = self.steps[i]
            v["step"] = i
            v["name"] = name
            v["left_s"] = (end * 1000 - e + 999) // 1000      # round up, like the web app
            v["hint"] = hint
            v["next"] = self.steps[i + 1][0] if i + 1 < len(self.steps) else "Enjoy"
            if i == r.get("pour") and r.get("water"):
                w = r["water"]
                g = round((e - start * 1000) / ((end - start) * 1000) * w / 5) * 5
                v["pour_g"] = min(w, g)
        return v
