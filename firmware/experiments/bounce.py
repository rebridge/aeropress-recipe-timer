# bounce.py: counts every change it sees, with no debouncing
from machine import Pin

btn = Pin(12, Pin.IN, Pin.PULL_UP)
last = btn.value()
presses = 0

while True:
    v = btn.value()
    if v != last:
        last = v
        if v == 0:            # went low = pressed
            presses += 1
            print("press", presses)