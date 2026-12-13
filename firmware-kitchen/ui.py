# ui.py: draws each screen on the 128x64 OLED. Text is the built-in 8x8 font;
# display.big() scales it up for the big numbers.
import display

W = 128


def mmss(sec):
    return "%d:%02d" % (sec // 60, sec % 60)


def center(d, s, y):
    d.text(s, max(0, (W - len(s) * 8) // 2), y, 1)


def big_center(d, s, y, scale):
    display.big(d, s, max(0, (W - len(s) * 8 * scale) // 2), y, scale)


def key(v):
    """Changes whenever the picture would change, so main.py redraws only then."""
    return (v["state"], v["count"], v.get("step"), v.get("left_s"),
            v["elapsed"] // 1000, v.get("pour_g"))


def bar(d, v, y):
    d.rect(0, y, W, 6, 1)
    d.fill_rect(1, y + 1, (W - 2) * v["elapsed"] // v["total"], 4, 1)
    for m in v["marks"]:                       # little notches where steps change
        d.vline(1 + (W - 2) * m // v["total"], y - 2, 2, 1)


def draw(d, v):
    d.fill(0)
    st = v["state"]

    if st == "idle":
        center(d, "AeroPress %dg" % v["dose"], 0)
        big_center(d, mmss(v["total"] // 1000), 14, 4)
        center(d, "Press to start", 54)

    elif st == "countdown":
        center(d, "Grab the kettle", 0)
        big_center(d, str(v["count"]), 14, 4)
        center(d, "Press: go now", 54)

    elif st in ("running", "paused"):
        display.big(d, v["name"], 0, 0, 2)                     # step name, 16 px
        t = mmss(v["elapsed"] // 1000)
        d.text(t, W - len(t) * 8, 4, 1)                         # total time, top right
        big_center(d, mmss(v["left_s"]), 19, 3)                 # this step's countdown
        bar(d, v, 46)
        if st == "paused":
            line = "PAUSED - press"
        elif "pour_g" in v:
            line = "Pour to ~%d g" % v["pour_g"]
        else:
            line = "Next: " + v["next"]
        center(d, line, 56)

    else:  # done
        big_center(d, "Enjoy!", 4, 2)
        center(d, "Brewed in " + mmss(v["total"] // 1000), 30)
        center(d, "Press to brew", 54)

    d.show()
