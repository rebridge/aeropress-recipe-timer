# AeroPress Brew Timer ☕

[![CI](https://github.com/rebridge/aeropress-recipe-timer/actions/workflows/ci.yml/badge.svg)](https://github.com/rebridge/aeropress-recipe-timer/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**▶ Project overview & live demo: [rebridge.github.io/aeropress-recipe-timer](https://rebridge.github.io/aeropress-recipe-timer/)** (or jump straight to the [standalone web timer](https://rebridge.github.io/aeropress-recipe-timer/app/) on a phone and add it to your home screen)

A glanceable brew timer for James Hoffmann's **Ultimate AeroPress** recipe, in two editions:

- **Web app:** a phone-first, installable app in plain HTML/CSS/JS, with no build step and no dependencies. I self-host it on my home server.
- **Hardware edition:** a Raspberry Pi Pico 2 W with a 1.3" OLED, a push knob and a buzzer, running MicroPython firmware that sits on the kitchen counter.

<p align="center">
  <img src="docs/images/idle-dark.png" width="250" alt="Ready screen in the dark theme, with the pre-brew checklist">
  <img src="docs/images/running-light.png" width="250" alt="Brewing in the light theme: the Steep step with 0:58 left">
  <img src="docs/images/running-dark.png" width="250" alt="Brewing in the dark theme: the Press step with 0:25 left">
</p>

## Why I built this

I make an AeroPress most mornings, and a phone propped next to a kettle isn't a great timer. The web app came first.
The hardware edition is my excuse to learn embedded programming. I started college in electrical & computer
engineering, switched to computer science after the first class, and never got far into hardware.
This project takes me from blinking an LED to a working gadget, learning one concept at a time:
GPIO and pull-ups, PWM, I2C, quadrature encoders, and non-blocking main loops.

I build it with AI coding tools (Claude Code), and I use them as a tutor as much as a code generator.
The [hardware roadmap](hardware/ROADMAP.md) makes each milestone teach one idea, and the docs explain *why*
the circuit is wired the way it is, not just *what* to wire.

## The recipe

| Coffee | Water | Temp | Time |
|---|---|---|---|
| 11 g, medium-fine | 200 g | right off the boil | 3:00 |

AeroPress the standard way up (not inverted), on your mug.

| Time | Step | What to do |
|---|---|---|
| 0:00 | **Pour** | All 200 g in, quickly, making sure every ground is wet |
| 0:10 | **Cap it** | Put the plunger in ~1 cm to make a seal so it stops dripping |
| 0:15 | **Steep** | Hands off |
| 2:00 | **Swirl** | Hold the brewer and plunger together and swirl gently |
| 2:10 | **Settle** | Let the coffee bed settle |
| 2:30 | **Press** | Press gently and steadily all the way down |
| 3:00 | **Enjoy** | Add hot water to taste if it's too strong |

## Web app

### Features

- A large ring dial split into colored steps, a big countdown for the current step, and a "what to do now" card
- A 3‑2‑1 countdown before the timer starts so you can pick up the kettle
- Tap a step before you start to begin the clock there (say, plunger already in → tap **Steep**). It skips the 3‑2‑1 countdown and starts right away. Reset (or tapping **Pour**) goes back to a full brew
- A bell sound and vibration at each step change, plus soft ticks over the last 3 seconds (the 🔔 button turns sound off)
- The screen stays awake while you brew (Screen Wake Lock)
- A pre-brew checklist that clears itself after each brew
- Can be added to your home screen and works offline after the first visit
- Dark "espresso bar" theme or light "latte" theme, following your phone's setting. Spacebar starts and pauses on a laptop.

### How it works

- **Time comes from the clock, not a tick counter.** The timer reads `performance.now()` on every frame, so it
  stays accurate even when the phone throttles a background tab. The firmware does the same with `time.ticks_ms()`.
- **The recipe is data.** `RECIPE` at the top of `public/app.js` drives the dial, the step list and the cues;
  change the times there to make your own recipe.
- **Offline-first PWA.** A network-first service worker (`public/sw.js`) serves fresh files when the server is
  reachable and the cached copy when it isn't.
- **Hardened hosting.** A non-root nginx container with a read-only filesystem and all Linux capabilities
  dropped, published on `127.0.0.1` only and reached through Tailscale.

### Hosting

- **Project overview & demo site:** GitHub Pages, deployed by `.github/workflows/pages.yml` on every push to `main` (`site/` at `/`, the live web app at `/app/`, and the interactive hardware tools under `/hardware/`). The narrative sections in `site/index.html` are marked with `YOUR TEXT` comments.
- **My own copy:** a container on my home server, reached over Tailscale (below).

### Run it locally

```bash
python3 -m http.server 8000 -d public   # standalone web app at http://localhost:8000
```

To preview the full GitHub Pages overview site locally (including the embedded web app, screenshots, and hardware tools):

```bash
rm -rf _site && mkdir -p _site/app _site/hardware _site/images
cp -r site/. _site/
cp -r public/. _site/app/
cp hardware/build-plan-phase1.html hardware/simulator.html _site/hardware/
cp docs/images/*.png _site/images/
python3 -m http.server 8000 -d _site    # http://localhost:8000
```

If you change files and want installed copies to refresh right away, bump `CACHE` in `public/sw.js`.

### Self-host it at `/aeropress` behind Tailscale serve

Every asset URL is relative, and the container serves the app at both `/` and `/aeropress/`,
so it works whether or not the proxy strips the prefix.

```bash
git clone https://github.com/rebridge/aeropress-recipe-timer.git
cd aeropress-recipe-timer
docker compose up -d --build
sudo tailscale serve --bg --set-path /aeropress http://127.0.0.1:8787
```

Then open `https://<your-machine>.<tailnet>.ts.net/aeropress/` on your phone and add it to the home screen
(iPhone: Share → Add to Home Screen; Android: ⋮ → Add to Home screen).

- **Update:** `git pull && docker compose up -d --build`
- **Health check:** `curl http://127.0.0.1:8787/healthz`
- **Remove:** `sudo tailscale serve --set-path /aeropress off && docker compose down`

The web server config is in `docker/nginx.conf`. It doesn't cache `index.html` or `sw.js`, so phones pick up new versions right away.

## Hardware edition

<p align="center">
  <img src="docs/images/wiring.png" width="640" alt="Breadboard wiring: Pico 2 W connected to the OLED (GP4/GP5), rotary encoder (GP10-12) and buzzer (GP15)">
</p>

| Part | Choice | Why |
|---|---|---|
| Microcontroller | Raspberry Pi Pico 2 WH | Great beginner docs, pins pre-soldered, Wi-Fi for later |
| Display | 1.3" I2C OLED, 128×64 | Only 4 wires, crisp, easy to drive |
| Input | KY-040 rotary encoder with push | Knob and button in one part |
| Sound | Passive buzzer | Pitch is set in code, so it can play tunes |
| Power | USB only | No batteries, ever |

Press the knob to start, pause and resume; hold it to reset. The firmware mirrors the web app:
the same recipe, a 3‑2‑1 countdown, a beep at every step change, ticks over the last 3 seconds, and a tune at the end.

- [`firmware/`](firmware/README.md): MicroPython. `timer.py` is a state machine with no hardware imports,
  so it is unit-tested on a computer (`python3 firmware/test_timer.py`, run in CI on every push).
  The main loop never blocks: input, timer, sound and display each get a slice of every pass.
- [`hardware/`](hardware/README.md): parts list, wiring and pin assignments, a milestone roadmap,
  an interactive build plan with wiring diagrams and a soldering guide
  ([live](https://rebridge.github.io/aeropress-recipe-timer/hardware/build-plan-phase1.html) · [source](hardware/build-plan-phase1.html)),
  and a 3D simulator of the board
  ([live](https://rebridge.github.io/aeropress-recipe-timer/hardware/simulator.html) · [source](hardware/simulator.html)).

### Spin-off: kitchen dashboard

The same Pico also shows the weather and the family calendars for the week, with the brew timer one click
away. That project lives in [rebridge/kitchen-dashboard-pico](https://github.com/rebridge/kitchen-dashboard-pico).

## Project layout

```
site/        GitHub Pages project overview & demo site (index.html, styles.css, main.js)
public/      the web app (index.html, app.js, styles.css, service worker, icons)
docker/      nginx config for the container
firmware/    MicroPython firmware for the Pico
hardware/    parts, wiring, roadmap, interactive build plan and simulator
docs/images/ screenshots for this README and the overview site
```

## License

[MIT](LICENSE)

---

_Claude was used in the writing of this README and app._
