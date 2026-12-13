# test_timer.py: run on your computer (not the Pico): python3 firmware-kitchen/test_timer.py
from recipe import ULTIMATE
from timer import BrewTimer


def run(t, start, stop, step=10):
    """Call update() every `step` ms; return [(ms_since_start, event), ...]."""
    out = []
    for now in range(start, stop, step):
        for e in t.update(now):
            out.append((now - start, e))
    return out


def test_full_brew():
    t = BrewTimer(ULTIMATE)
    assert t.press(1000) == [("count", 3)]
    ev = run(t, 1000, 1000 + 3000 + 181_000)
    names = [e for _, e in ev]
    assert names[:3] == [("count", 2), ("count", 1), ("start",)], names[:3]
    assert ev[2][0] == 3000                                    # starts exactly after 3 s
    steps = [(ms - 3000, e[1]) for ms, e in ev if e[0] == "step"]
    assert steps == [(10_000, 1), (15_000, 2), (120_000, 3), (130_000, 4), (150_000, 5)], steps
    ticks = [(ms - 3000) // 1000 for ms, e in ev if e[0] == "tick"]
    # last 3 s of every step 10 s or longer (Cap it is only 5 s: no ticks)
    assert ticks == [7, 8, 9, 117, 118, 119, 127, 128, 129, 147, 148, 149, 177, 178, 179], ticks
    assert ev[-1] == (183_000, ("done",)), ev[-1]
    assert t.state == "done"


def test_view_while_running():
    t = BrewTimer(ULTIMATE)
    t.press(0)
    t.press(500)                                               # skip the countdown
    v = t.view(500 + 5_000)
    assert (v["name"], v["left_s"], v["pour_g"]) == ("Pour", 5, 100), v
    v = t.view(500 + 60_400)
    assert (v["name"], v["left_s"], v["next"]) == ("Steep", 60, "Swirl"), v
    assert "pour_g" not in v
    v = t.view(500 + 179_000)
    assert (v["name"], v["left_s"], v["next"]) == ("Press", 1, "Enjoy"), v


def test_pause_resume_keeps_time():
    t = BrewTimer(ULTIMATE)
    t.press(0)
    t.press(0)                                                 # start now
    assert t.press(20_000) == [("pause",)]
    assert t.elapsed(90_000) == 20_000                         # frozen while paused
    assert t.press(90_000) == [("resume",)]
    assert t.elapsed(95_000) == 25_000


def test_hold_resets_and_done_restarts():
    t = BrewTimer(ULTIMATE)
    assert t.hold(0) == []                                     # already idle
    t.press(0)
    assert t.hold(1_000) == [("reset",)] and t.state == "idle"
    t.press(0)
    t.press(0)
    t.update(200_000)
    assert t.state == "done"
    assert t.press(201_000) == [("count", 3)] and t.state == "countdown"


for name, fn in list(globals().items()):
    if name.startswith("test_"):
        fn()
        print("ok ", name)
