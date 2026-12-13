# inputs.py: the knob's push button and its rotation.
from machine import Pin
import time

LONG_MS = 800   # hold this long for a "long" press


class Button:
    def __init__(self, pin, debounce_ms=30, long_ms=LONG_MS):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.debounce = debounce_ms
        self.long_ms = long_ms
        self.stable = self.pin.value()   # last trusted reading (0 = pressed)
        self.raw = self.stable           # last raw reading
        self.changed = time.ticks_ms()   # when raw last changed
        self.down_at = self.changed      # when the current press began
        self.long_done = self.stable == 0  # held at boot: don't fire a long press

    def _settle(self, now):
        """Debounce. Returns the new stable value when it changes, else None."""
        v = self.pin.value()
        if v != self.raw:                # still bouncing: restart the clock
            self.raw = v
            self.changed = now
            return None
        if v != self.stable and time.ticks_diff(now, self.changed) >= self.debounce:
            self.stable = v
            return v
        return None

    def pressed(self):
        """True once per press, the moment it goes down (milestone 2 style)."""
        return self._settle(time.ticks_ms()) == 0

    def poll(self):
        """"short" when a quick press is released, "long" once while held. Else None.
        Use either poll() or pressed() on one button, not both."""
        now = time.ticks_ms()
        v = self._settle(now)
        if v == 0:                       # just went down
            self.down_at = now
            self.long_done = False
        elif v == 1:                     # just came up
            return None if self.long_done else "short"
        elif self.stable == 0 and not self.long_done and \
                time.ticks_diff(now, self.down_at) >= self.long_ms:
            self.long_done = True
            return "long"
        return None


# index = (old_state << 2) | new_state  ->  -1, 0 or +1
_STEP = (0, -1, 1, 0,  1, 0, 0, -1,  -1, 0, 0, 1,  0, 1, -1, 0)


class Encoder:
    def __init__(self, clk=10, dt=11, per_click=4):
        self.a = Pin(clk, Pin.IN, Pin.PULL_UP)
        self.b = Pin(dt, Pin.IN, Pin.PULL_UP)
        self.per_click = per_click       # 2 if your knob counts every other click
        self.count = 0
        self.state = (self.a.value() << 1) | self.b.value()
        for p in (self.a, self.b):
            p.irq(self._irq, Pin.IRQ_RISING | Pin.IRQ_FALLING)

    def _irq(self, _pin):
        new = (self.a.value() << 1) | self.b.value()
        self.count += _STEP[(self.state << 2) | new]
        self.state = new

    def position(self):
        return self.count // self.per_click
