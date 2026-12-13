# Kitchen timer firmware (MicroPython, Pico 2 W)

The AeroPress brew timer from [`../firmware/`](../firmware/) plus day
screens with the weather and the family calendars from
[`../kitchen-feed/`](../kitchen-feed/).

This folder is a complete copy: upload *either* this folder *or* `../firmware/`
(the timer on its own) to the Pico, not a mix. Both run on the same wiring.

## Using it

```
[Brew] <- turn -> [Today] -> [Tomorrow] -> ... (a week ahead)
```

| Where | Turn | Press | Hold |
|---|---|---|---|
| **A day** (Today is home) | Change day | Screen off | — |
| **Brew** (one click left of Today) | Change page | Start the 3-2-1 / pause / resume | Reset to Ready |
| **Brewing** | Nothing | Pause / resume | Reset |
| **Screen off** | Wakes it | Wakes it | Wakes it |

- If nobody touches the knob, it goes back to Today after 30 s, or after 60 s on
  Brew or after "Enjoy!" (the timer resets itself quietly).
- At night (`NIGHT` in `config.py`, 22:00–06:00 by default) the screen turns off
  after a minute untouched, and turns back on at 06:00.
- Each event line starts with a box showing whose calendar it's from (the tags
  set in `kitchen-feed/.env`). An event on both calendars shows once, with both tags.
- The Pico gets new data every 10 minutes (a few milliseconds on the home
  network), never while brewing or on the Brew page. If the server doesn't
  answer, it tries again after 30 s, then less often, up to every 10 minutes.
  If the data is over 2 hours old the screen says "offline". Brewing works
  without Wi-Fi.

## Setup

1. Copy `config.example.py` to `config.py` and fill in the Wi-Fi name, password
   and `FEED_URL` (the kitchen-feed server's IP address, port 8795). Git
   ignores `config.py`.
2. Upload the "yes" files below to the Pico (Thonny: View → Files, right-click →
   Upload to /). Switching from the timer-only version: upload `main.py`,
   `display.py`, `net.py`, `dash.py` and `config.py`. The others are the same in
   both folders. To switch back, upload `../firmware/main.py` and
   `../firmware/display.py` (the extra files are then unused).
3. If turning clockwise goes back in time, set `REVERSE_KNOB = True` in `config.py`.

## Files

| File | On the Pico? | What it does |
|---|---|---|
| `main.py` | yes | Main loop: pages, knob, timer, sounds, sleep, redraws |
| `timer.py` | yes | State machine (idle, countdown, running, paused, done). No hardware code |
| `recipe.py` | yes | The steps and times, same as `public/app.js` |
| `ui.py` | yes | Draws the brew screens |
| `dash.py` | yes | Draws the day screens (weather + events) |
| `net.py` | yes | Wi-Fi, and fetching `kitchen.json` with a 2 s limit |
| `inputs.py` | yes | Debounced button with short/long press, rotary encoder |
| `sound.py` | yes | Non-blocking beeps and tunes |
| `display.py` | yes | Picks the OLED driver; set `CHIP` to yours |
| `config.py` | yes | Your Wi-Fi and server address (copy from `config.example.py`) |
| `lib/sh1106.py` or `lib/ssd1306.py` | yes, in `/lib` | Display driver: see the Phase 1 build plan |
| `test_timer.py` | no | Tests `timer.py` on a computer: `python3 firmware-kitchen/test_timer.py` |

`main.py` runs at power-up.
