# Roadmap

Each milestone teaches **one** new idea and ends with something that visibly works.
Don't skip ahead: when something breaks, you want only one new thing that could be
the cause.

Legend: ⬜ not started · 🟨 in progress · ✅ done

## Phase 0 — Prep (while parts ship)

- ⬜ Read PARTS.md, order parts, run the compatibility checklist
- ⬜ Install Thonny, download MicroPython for `RPI_PICO2_W`
- ⬜ Skim the Pico 2 pinout and the "Getting started with MicroPython" guide from Raspberry Pi
- ⬜ Draft `firmware/timer.py` (the state machine) and test it on the computer, no hardware needed

## Phase 1 — Learn the pieces (breadboard)

| # | Milestone | You'll learn | Done when |
|---|---|---|---|
| 1 | ⬜ **Blink** the onboard LED | Flashing MicroPython, the REPL, `main.py` running at boot | LED blinks once per second, even after unplugging and replugging |
| 2 | ⬜ **Button** (encoder push, GP12) | GPIO input, pull-up resistors, active-low, debouncing | Pressing toggles the LED exactly once per press |
| 3 | ⬜ **Beep** (buzzer, GP15) | PWM, frequency → pitch, duty → volume, non-blocking timing | Button press plays a beep. Play a 3-note tune. |
| 4 | ⬜ **Screen** (OLED, GP4/5) | I2C, device addresses, `i2c.scan()`, framebuffers | "Hello AeroPress" on screen. Large digits for a time. |
| 5 | ⬜ **Knob** (encoder, GP10/11) | Quadrature encoding, interrupts (IRQ) vs. polling | Turning changes a number on screen, both directions, no skipped clicks |

## Phase 2 — Build the timer (v1)

| # | Milestone | Done when |
|---|---|---|
| 6 | ⬜ **Port the recipe + state machine** from `public/app.js` | Timer runs 3:00 with correct step changes (printed to REPL) |
| 7 | ⬜ **Screens**: Ready / 3-2-1 / Running / Paused / Enjoy | Step name, step countdown, progress bar, "Next: …" |
| 8 | ⬜ **Sounds**: step-change beep, last-3-second ticks, done tune | Can brew without looking at the screen |
| 9 | ⬜ **Controls**: press = start/pause, long-press = reset | Feels right while holding a kettle |
| 10 | ⬜ **Brew a real coffee with it** ☕ | Use it a week. Write down anything annoying. |

**v1 is done here.** It's a working gadget on a breadboard.

## Phase 3 — Polish (pick what sounds fun)

- ⬜ **Multiple recipes**: turn the knob on the Ready screen to choose
- ⬜ **Shared `recipe.json`** used by both the web app and the firmware
- ⬜ **Screen dimming / sleep** after idle (OLEDs can burn in)
- ⬜ **Volume / mute** setting (long-press the knob on Ready?)
- ⬜ **Updates over Wi-Fi** (the Pico 2 W has Wi-Fi), or a "sync recipes from the web app" feature

## Phase 4 — Make it permanent (v2)

| # | Milestone | You'll learn |
|---|---|---|
| ⬜ | Learn to **solder** on a cheap practice kit first (tools in [PARTS.md](PARTS.md#v2-soldering)) | Soldering technique, flux, inspecting joints |
| ⬜ | Move the circuit onto a **protoboard** | Planning a layout, soldering a real circuit |
| ⬜ | Mount it in a **project box**: drill holes for the knob, USB, and buzzer (options in [PARTS.md](PARTS.md#enclosure-v2)) | Mechanical layout, fitting things together |
| ⬜ | Optional: **round GC9A01 color display** | SPI (faster than I2C, more wires), color graphics, memory limits |

## Phase 5 — Go deeper (optional, the "ECE" path)

- ⬜ **Rewrite the firmware in C** with the official Pico SDK. Compare code size,
  startup time, and how much the MicroPython runtime was handling for you.
- ⬜ **Design a custom PCB** in KiCad: schematic → board layout → order from JLCPCB
- ⬜ Learn to use a **multimeter**, maybe a cheap logic analyzer (~$10) to actually
  *see* I2C and PWM signals (see [PARTS.md](PARTS.md#later-seeing-the-signals-phase-5))

## Notes / log

Write down what worked, what broke, and what you learned at each step.

- 2026-12-07: Project started. Chose the Pico 2 WH + I2C OLED + KY-040 + passive buzzer,
  breadboard first, USB power only.
