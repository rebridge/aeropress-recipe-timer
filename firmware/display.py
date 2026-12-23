# display.py: the one place that knows which OLED you have
from machine import Pin, I2C
import framebuf
import time

CHIP = "SH1106"   # or "SSD1306"
ROTATE = 180        # SH1106 only: 180 if the picture is upside down
I2C_HZ = 100_000  # slower = more forgiving of unsoldered pins; 400_000 once soldered


def make(tries=20):
    """Start the screen, retrying while it doesn't answer (pins held by hand?)."""
    for n in range(tries):
        try:
            return _make()
        except OSError:
            if n == tries - 1:
                raise
            print("OLED not answering, retrying...")
            time.sleep_ms(250)


def _make():
    i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=I2C_HZ)
    if CHIP == "SH1106":
        import sh1106
        d = sh1106.SH1106_I2C(128, 64, i2c, addr=0x3C, rotate=ROTATE)
        d.sleep(False)
    else:
        import ssd1306
        d = ssd1306.SSD1306_I2C(128, 64, i2c)
    return d


_glyph = framebuf.FrameBuffer(bytearray(8), 8, 8, framebuf.MONO_HLSB)


def big(d, s, x, y, scale=4):
    """Built-in 8x8 font, scaled up: 4x makes 32 px digits."""
    for ch in s:
        _glyph.fill(0)
        _glyph.text(ch, 0, 0, 1)
        for row in range(8):
            for col in range(8):
                if _glyph.pixel(col, row):
                    d.fill_rect(x + col * scale, y + row * scale, scale, scale, 1)
        x += 8 * scale
