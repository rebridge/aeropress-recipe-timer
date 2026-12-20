# main.py: the AeroPress timer. Runs at power-up.
#   press the knob = start / pause / resume (or skip the 3-2-1)
#   hold the knob  = reset to Ready
import time
import display
import ui
from inputs import Button
from sound import Sound
from timer import BrewTimer
from recipe import ULTIMATE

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

snd = Sound(15)      # first, so GP15 is held HIGH (silent) even if the screen fails
time.sleep_ms(500)   # give the screen a moment to power up before talking to it
d = display.make()   # retries for about 5 s before giving up
btn = Button(12)
brew = BrewTimer(ULTIMATE)
shown = None

while True:
    now = time.ticks_ms()

    events = []
    b = btn.poll()
    if b == "short":
        events += brew.press(now)
    elif b == "long":
        events += brew.hold(now)
    events += brew.update(now)
    for e in events:
        if e[0] in SOUNDS:
            snd.play(SOUNDS[e[0]])

    v = brew.view(now)
    k = ui.key(v)
    if k != shown:
        try:
            ui.draw(d, v)
            shown = k
        except OSError:
            pass            # screen didn't answer (loose pin?): try again next loop

    snd.update()
    time.sleep_ms(5)
