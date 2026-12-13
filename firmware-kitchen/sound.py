# sound.py: beeps and tunes that never block the main loop
from machine import Pin, PWM
import time

QUIET = 65535   # low-level trigger module: pin held HIGH = silent (use 0 for S/+/− modules)
LOUD = 32768    # 50% duty is loudest for a piezo


class Sound:
    def __init__(self, pin=15):
        self.pwm = PWM(Pin(pin, Pin.OUT, value=1))   # start HIGH so it never squawks
        self.pwm.duty_u16(QUIET)
        self.queue = []     # (freq_hz, ms) pairs; freq 0 = rest
        self.until = 0      # ticks_ms when the current note ends
        self.busy = False

    def play(self, notes):
        self.queue = list(notes)
        self.busy = False   # next update() starts note 1 at once

    def beep(self):
        self.play([(1319, 120)])

    def update(self):
        """Call every loop. Starts the next note when it's time."""
        now = time.ticks_ms()
        if self.busy and time.ticks_diff(now, self.until) < 0:
            return
        if not self.queue:
            if self.busy:
                self.pwm.duty_u16(QUIET)
                self.busy = False
            return
        freq, ms = self.queue.pop(0)
        if freq:
            self.pwm.freq(freq)
            self.pwm.duty_u16(LOUD)
        else:
            self.pwm.duty_u16(QUIET)
        self.until = time.ticks_add(now, ms)
        self.busy = True
