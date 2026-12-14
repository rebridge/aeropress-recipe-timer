# AeroPress Brew Timer ☕

A glanceable, phone-first brew timer for James Hoffmann's **Ultimate AeroPress** recipe,
with a bit of café atmosphere. Plain HTML/CSS/JS — no build step, no dependencies.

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

## Features

- A large ring dial split into colored steps, a big countdown for the current step, and a "what to do now" card
- A 3‑2‑1 countdown before the timer starts so you can pick up the kettle
- Tap a step before you start to begin the clock there (say, plunger already in → tap **Steep**). It skips the 3‑2‑1 countdown and starts right away. Reset (or tapping **Pour**) goes back to a full brew
- A bell sound and vibration at each step change, plus soft ticks over the last 3 seconds (the 🔔 button turns sound off)
- The screen stays awake while you brew (Screen Wake Lock — needs HTTPS, which Tailscale serve provides)
- A pre-brew checklist that clears itself after each brew
- The timer runs off the clock, not a tick counter, so it stays accurate if the phone throttles the tab
- Can be added to your home screen and works offline after the first visit
- Dark "espresso bar" theme or light "latte" theme, following your phone's setting. Spacebar starts and pauses on a laptop.

## Hosting at `/aeropress` behind Tailscale serve

The app runs in a small, non-root nginx container. It is published on `127.0.0.1:8787` only, so Tailscale is the only way in.
Every asset URL is relative, and the container serves the app at both `/` and `/aeropress/`.
That means it works whether or not the proxy strips the prefix.

```bash
git clone https://github.com/rebridge/aeropress-recipe-timer.git
cd aeropress-recipe-timer
docker compose up -d --build
sudo tailscale serve --bg --set-path /aeropress http://127.0.0.1:8787
tailscale serve status
```

Then open `https://<your-machine>.<tailnet>.ts.net/aeropress/` on your phone.

- **Update:** `git pull && docker compose up -d --build`
- **Health check:** `curl http://127.0.0.1:8787/healthz` (Docker also reports it in `docker ps`)
- **Change the port:** edit the `127.0.0.1:8787` line in `compose.yaml` and the `tailscale serve` target to match
- **Remove:** `sudo tailscale serve --set-path /aeropress off && docker compose down`

The container runs read-only with all Linux capabilities dropped. The web server config is `docker/nginx.conf`.
It doesn't cache `index.html` and `sw.js`, so phones pick up new versions right away.

### Add to home screen

- **iPhone:** in Safari, tap Share → Add to Home Screen.
- **Android:** in Chrome, tap ⋮ → Add to Home screen.

It opens full-screen like an app.

## Local development

```bash
python3 -m http.server 8000 -d public   # http://localhost:8000, no Docker needed
```

The recipe is a data table at the top of `public/app.js` (`RECIPE`). Edit the step times and text there to tweak it or add your own.
If you change files and want installed copies to refresh right away, bump `CACHE` in `public/sw.js`.
The service worker fetches from the network first, so normal reloads already pick up changes.

## Hardware edition (in progress)

A physical version of this timer (Raspberry Pi Pico, small OLED screen, knob, and buzzer):
the build docs are in [`hardware/`](hardware/README.md), and the MicroPython firmware is in [`firmware/`](firmware/README.md).

The kitchen dashboard (this timer plus weather and calendar screens on the same Pico)
has moved to [rebridge/kitchen-dashboard-pico](https://github.com/rebridge/kitchen-dashboard-pico).

---

_Claude was used in the writing of this README and app._
