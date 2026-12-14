# AeroPress Timer — Hardware Edition

A small physical brew timer that sits on the counter: a little screen, a knob/button,
and a buzzer that beeps when it's time for the next step. It's the hardware version of
the web timer in [`../public/`](../public/).

## Why

The web app works well, but a phone on the counter next to a kettle isn't ideal. A
small dedicated device you press once to start is more fun to use.

There's a second reason too. This project is a way to learn hardware and embedded
programming: wiring, basic electronics, and writing code for a microcontroller. I
started in electrical & computer engineering, switched to computer science after the
first class, and never got far into hardware. This is the excuse to pick that back up.

**The goal is both:** a gadget I actually use *and* a real understanding of how it
works, not just copying wiring diagrams.

## Constraints

- **Budget:** ~$20–40 for version 1.
- **Power:** always plugged in over USB. **No battery.** I don't want to think about charging it.
- **No 3D printer.** Version 1 lives on a breadboard. Version 2 goes in an off-the-shelf
  project box (or a case printed by an online service).
- **Updates:** reflash over USB from my computer. Updates over Wi-Fi or Bluetooth
  would be nice but aren't required.
- **Experience:** new to hardware. Comfortable with software.

## What it does (v1)

Same recipe as the web app (James Hoffmann's Ultimate AeroPress, 11 g / 200 g / 3:00):

| Time | Step | What to do |
|---|---|---|
| 0:00 | **Pour** | All 200 g in, quickly |
| 0:10 | **Cap it** | Plunger in ~1 cm to seal |
| 0:15 | **Steep** | Hands off |
| 2:00 | **Swirl** | Gentle swirl |
| 2:10 | **Settle** | Let the bed settle |
| 2:30 | **Press** | Press gently, all the way |
| 3:00 | **Enjoy** | |

- **Idle:** shows "Ready" and 3:00. Press the knob to start.
- **Start:** a 3-2-1 countdown (same as the web app) so I can pick up the kettle.
- **Running:** big step name, a countdown for the current step, a progress bar, and "Next: …".
- **Beeps:** one beep at every step change, soft ticks over the last 3 seconds of each
  step, and a short tune at the end.
- **Controls:** press to start/pause, long-press to reset. Turning the knob will later
  pick a recipe.

## Documents

- [PARTS.md](PARTS.md): what to buy and why each part was chosen
- [BUILD-PLAN.md](BUILD-PLAN.md): software setup, wiring, and pin assignments
- [ROADMAP.md](ROADMAP.md): milestones, each one teaching one concept
- [build-plan-phase1.html](build-plan-phase1.html): interactive Phase 1 build plan (wiring diagrams, wire checklists and code for milestones 1–5, plus a soldering guide for the OLED header), also published at https://claude.ai/artifact/W6GbMrW4cFonQV2qnPxKoa
- [simulator.html](simulator.html): interactive 3D model of the breadboard build
- [../firmware/](../firmware/README.md): the MicroPython firmware

## Decisions so far

| Decision | Choice | Why |
|---|---|---|
| All-in-one kit vs. parts | **Parts on a breadboard** | I want to learn the wiring, not just the code |
| Microcontroller | **Raspberry Pi Pico 2 WH** | Best beginner docs, pins pre-soldered, Wi-Fi/BLE for later |
| Language | **MicroPython** first, maybe C (Pico SDK) later | Quick early wins; C later for deeper embedded learning |
| Display | **1.3" I2C OLED** (128×64, mono) | Only 4 wires, crisp, easy to drive |
| Input | **Rotary encoder with push** (KY-040) | Knob + button in one part |
| Sound | **Passive piezo buzzer** | Pitch set in code, so it can play tones and tunes |
| Power | **USB only** | No batteries, ever |
