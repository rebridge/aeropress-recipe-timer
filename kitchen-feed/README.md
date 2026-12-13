# kitchen-feed

The weather and the family calendars as one small JSON file, for the kitchen
timer's day screens ([`../firmware-kitchen/`](../firmware-kitchen/)). It runs on the home
server and fetches in the background:

- the [Open-Meteo](https://open-meteo.com/) forecast (no API key needed), every 30 min
- each calendar's iCal link, every 15 min (repeating events are expanded)

| Path | What |
|---|---|
| `/kitchen.json` | What the Pico reads: one entry per day, about 1–3 KB |
| `/` | A readable preview of the same data, for checking it in a browser |
| `/healthz` | `ok` while it's running (used by the Docker health check) |

It answers both at `/` and under `/kitchen/`.

**Network:** the Pico can't join the tailnet, so unlike the other home apps
this one is also published on the server's **home network** address (port
8795). `tailscale serve` gives it a tailnet URL too, for the dashboard tile and
the preview page.

## Configure

```sh
cp .env.example .env     # git ignores .env
chmod 600 .env
```

Fill in `LAN_IP`, `LATITUDE`/`LONGITUDE` and one `CAL_<tag>=` line per
calendar. The tag (1–2 letters) is shown in a box next to that calendar's
events on the screen. More calendars later = more `CAL_` lines.

**iCloud calendar link:** on an iPhone, open Calendar → Calendars → ⓘ next to the
calendar → turn on **Public Calendar** → Share Link → Copy. Paste the
`webcal://` link as-is. Anyone who has a link can read that calendar, so keep
the links in `.env` only.

## Deploy (on the server)

```sh
cd ~/projects/aeropress-recipe-timer/kitchen-feed
sudo docker compose up -d --build
sudo tailscale serve --bg --set-path /kitchen http://127.0.0.1:8795
```

Check it:

```sh
curl -s http://<LAN_IP>:8795/healthz                 # ok
curl -s http://<LAN_IP>:8795/kitchen.json | head -c 400
sudo docker compose logs --tail 20                   # fetch errors show here
```

The preview is at `https://<server>.<tailnet>.ts.net/kitchen/`.

## Update

```sh
git pull
sudo docker compose up -d --build
```

After editing `.env`, run `sudo docker compose up -d` (no rebuild needed).

## Remove

```sh
sudo docker compose down
sudo tailscale serve --set-path /kitchen off
```

## Run without Docker (for development)

```sh
pip install -r requirements.txt
set -a; . ./.env; set +a; PORT=8796 python3 app.py
```

---
Claude was used in the writing of this README.
