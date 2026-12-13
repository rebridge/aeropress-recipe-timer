# sound.py: beeps and tunes that never block the main loop
#
# The buzzer module is low-level trigger: I/O HIGH = silent, LOW = current
# through the coil. Between notes the pin is a plain GPIO held HIGH with the PWM
# switched off, so nothing on GP15 is switching at all. (Parking the PWM at
# duty 65535 instead can still leave a one-count LOW blip every cycle on some
# MicroPython builds, and the coil hears that as a faint buzz.)
from machine import Pin, PWM
import time

LOUD = 32768    # 50% duty is loudest for a piezo


class Sound:
    def __init__(self, pin=15):
        self.pin_no = pin
        self.pwm = None
        self._quiet()
        self.queue = []     # (freq_hz, ms) pairs; freq 0 = rest
        self.until = 0      # ticks_ms when the current note ends
        self.busy = False

    def _quiet(self):
        """PWM off, pin driven steadily HIGH."""
        if self.pwm:
            self.pwm.duty_u16(65535)    # end the note on HIGH...
            self.pwm.deinit()           # ...then stop the PWM slice
            self.pwm = None
        Pin(self.pin_no, Pin.OUT, value=1)   # hand the pin back to plain GPIO

    def _tone(self, freq):
        if not self.pwm:
            self.pwm = PWM(Pin(self.pin_no))
        self.pwm.freq(freq)
        self.pwm.duty_u16(LOUD)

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
                self._quiet()
                self.busy = False
            return
        freq, ms = self.queue.pop(0)
        if freq:
            self._tone(freq)
        else:
            self._quiet()
        self.until = time.ticks_add(now, ms)
        self.busy = True
