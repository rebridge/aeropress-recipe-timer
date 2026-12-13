# Firmware (MicroPython, Pico 2 W)

The AeroPress timer from ROADMAP.md Phase 2. Press the knob to start, pause and
resume; hold it to reset.

This is the timer on its own. [`../firmware-kitchen/`](../firmware-kitchen/) is the
same timer plus weather and calendar screens; upload one folder or the other.

## Files

| File | On the Pico? | What it does |
|---|---|---|
| `main.py` | yes | Main loop: reads the knob, runs the timer, plays sounds, redraws |
| `timer.py` | yes | State machine (idle, countdown, running, paused, done). No hardware code |
| `recipe.py` | yes | The steps and times, same as `public/app.js` |
| `ui.py` | yes | Draws each screen |
| `inputs.py` | yes | Debounced button with short/long press, rotary encoder |
| `sound.py` | yes | Non-blocking beeps and tunes |
| `display.py` | yes | Picks the OLED driver; set `CHIP` to yours |
| `lib/sh1106.py` or `lib/ssd1306.py` | yes, in `/lib` | Display driver, not in this repo: see the Phase 1 build plan |
| `test_timer.py` | no | Tests `timer.py` on a computer: `python3 firmware/test_timer.py` |

Copy every "yes" file to the Pico with Thonny (View → Files, right-click →
Upload to /). `main.py` runs at power-up.
