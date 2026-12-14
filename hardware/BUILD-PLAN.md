# Build Plan

How to set up the tools, wire everything up, and organize the code.

## 1. Software setup (one time)

1. **Install Thonny** (https://thonny.org). It's a simple Python editor that talks
   directly to the Pico. You can switch to VS Code + `mpremote` later.
2. **Download MicroPython for the Pico 2 W** from https://micropython.org/download/
   (board: `RPI_PICO2_W`). It's a `.uf2` file.
3. **Flash it:** hold the **BOOTSEL** button on the Pico while plugging in the USB
   cable. It shows up as a USB drive called `RP2350`. Drag the `.uf2` onto it. The
   Pico reboots running MicroPython.
4. In Thonny: *Tools → Options → Interpreter → MicroPython (Raspberry Pi Pico)*. You
   should get a `>>>` prompt that's running **on the Pico**. Try `print("hello")`.

Linux note: if Thonny can't open the port, add yourself to the `dialout` group
(`sudo usermod -aG dialout $USER`) and log out and back in.

**How updating works:** save a file named `main.py` to the Pico and it runs
automatically every time the board powers up. Updating the device means saving a new
`main.py`.

## 2. Electronics ground rules

- **The Pico runs on 3.3 V.** Its pins are **not** 5 V tolerant. Power every module
  from the **3V3(OUT)** pin (physical pin 36), **never from VBUS/VSYS (5 V)**. This is
  the most common way people damage a Pico.
- **Every part shares ground (GND).** Voltage is always measured relative to
  something, so all parts need the same reference point.
- **Unplug USB before rewiring.** It's a good habit even at these low voltages.
- **Breadboard layout:** the long rails along the edges are for power (red = +,
  blue = –). Each short column of 5 holes in the middle is connected together. The
  gap down the middle separates the two sides. Put the Pico across that gap.

## 3. Wiring

Pin numbers: **GP** numbers are what you use in code (`Pin(15)`). **Physical pin**
numbers are the position on the board, counting from pin 1 at the top-left by the USB
port, down the left side (1–20), then up the right side (21–40). Check against the
official pinout: https://pico.raspberrypi.com/pico-2-pinout.

### Power rails

| From | To |
|---|---|
| Pico **3V3(OUT)** (physical 36) | breadboard **+** rail |
| Pico **GND** (physical 38) | breadboard **–** rail |

### OLED display (I2C)

| OLED pin | Pico | Physical pin |
|---|---|---|
| GND | – rail | |
| VCC | + rail (3.3 V) | |
| SDA | **GP4** (I2C0 SDA) | 6 |
| SCL | **GP5** (I2C0 SCL) | 7 |

*What I2C is:* two wires shared by many devices. SDA carries the data and SCL is the
clock that keeps both sides in step. Each device has an address (the OLED is usually
`0x3C`). `i2c.scan()` lists every device it finds, which makes it the first thing to
try when debugging.

### Passive buzzer (3-pin module)

| Buzzer pin | Pico | Physical pin |
|---|---|---|
| GND (–) | – rail | |
| VCC (+) | + rail (3.3 V) | |
| I/O (S) | **GP15** | 20 |

*If you have a bare 2-pin piezo instead:* connect one leg to GP15 through a ~100 Ω
resistor and the other leg to GND.

*What PWM is:* switching the pin on and off very fast. The **frequency** sets the
pitch (e.g. 880 Hz is an A5). The **duty cycle** (how much of each cycle the pin is
on) roughly sets the volume. 50% is loudest.

### Rotary encoder (KY-040)

| Encoder pin | Pico | Physical pin |
|---|---|---|
| GND | – rail | |
| + | + rail (**3.3 V, not 5 V**) | |
| CLK (A) | **GP10** | 14 |
| DT (B) | **GP11** | 15 |
| SW (button) | **GP12** | 16 |

*What a pull-up resistor is:* an input pin that isn't connected to anything "floats"
and reads random values. A pull-up resistor holds it at 3.3 V (reads 1) until the
button connects it to ground (reads 0). So **pressed = 0**, which is backwards from
what you'd expect. The KY-040 has pull-ups on CLK/DT, but often not on SW, so turn on
the Pico's built-in one: `Pin(12, Pin.IN, Pin.PULL_UP)`.

*How the encoder works:* turning the knob makes CLK and DT pulse, slightly out of step
with each other (this is called "quadrature"). Which one changes first tells you the
direction.

### Pin summary

| Function | GP | Physical |
|---|---|---|
| OLED SDA | 4 | 6 |
| OLED SCL | 5 | 7 |
| Encoder CLK | 10 | 14 |
| Encoder DT | 11 | 15 |
| Encoder SW | 12 | 16 |
| Buzzer | 15 | 20 |
| 3.3 V out | — | 36 |
| GND | — | 38 (also 3, 8, 13, 18, 23, 28, 33) |
| Onboard LED | `Pin("LED")` | — |

## 4. Code layout

The code lives in [`firmware/`](../firmware/) in this repo:

```
firmware/
  main.py          # runs on boot: wires everything together, main loop
  recipe.py        # steps + times (mirrors public/app.js RECIPE)
  timer.py         # state machine: idle → countdown → running ⇄ paused → done
  ui.py            # draws screens on the OLED
  sound.py         # beep(), tick(), tune() using PWM
  inputs.py        # button debounce, long-press, encoder
  display.py       # picks the OLED driver (SH1106 or SSD1306)
  lib/sh1106.py    # display driver on the Pico (or ssd1306.py, depending on the OLED)
```

**Design notes**

- **Time comes from `time.ticks_ms()`**, not from counting loop iterations. That's the
  same idea as the web app using `performance.now()`: if the loop runs slowly, the
  time on screen is still right. Use `time.ticks_diff()`, because the counter wraps
  around.
- **The main loop never blocks.** No `sleep(3)` waiting for a beep to finish. Each pass
  through the loop it checks the input, updates the timer, updates sound, and redraws
  only if something changed. This "superloop" pattern is the basic structure of
  embedded code.
- **The timer state machine has no hardware code in it.** `timer.py` doesn't import
  anything from `machine`, so you can unit-test it on your computer with regular
  Python.
- **Shared recipe (later):** move the recipe into `recipe.json` so the web app and
  the firmware read the same file.

## 5. Debugging checklist

| Symptom | Check |
|---|---|
| Pico doesn't show up as a drive / in Thonny | Data cable? Hold BOOTSEL *while* plugging in. Try another USB port. |
| `i2c.scan()` returns `[]` | SDA/SCL swapped? Powered from 3V3? Shared GND? |
| Screen shows garbage | Wrong driver (SH1106 vs SSD1306) |
| Buzzer silent | Passive buzzer needs PWM. Check `duty_u16` isn't 0. |
| Button acts like it's pressed many times | Bounce, so add debounce (ROADMAP step 2) |
| Encoder skips or goes backwards | Swap CLK/DT, or the decoding is reading only one edge |
