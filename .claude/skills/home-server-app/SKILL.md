---
name: home-server-app
description: Conventions for building web apps the user self-hosts on their home server behind Tailscale serve. Use when creating or deploying any new app meant for their home server or tailnet.
---

# Home server app conventions

## Hosting
- **Access:** only through Tailscale, at `https://<machine>.<tailnet>.ts.net/<app>/`. Tailscale provides the HTTPS.
- **One path per app:** each app gets its own path (e.g. `/aeropress`) on the shared tailnet hostname, never a separate public port:
  `sudo tailscale serve --bg --set-path /<app> http://127.0.0.1:<port>`
- **Not yet tested:** whether Tailscale strips the `/<app>` prefix before proxying. Make the app work either way.

## Containerization (required)
- **Files:** each repo ships a `Dockerfile`, a `compose.yaml` and a `.dockerignore`, and deploys with `docker compose up -d --build`.
- **Port binding:** bind to localhost only, `127.0.0.1:<port>:<container-port>`. Pick a host port that isn't already in use (see the port table below) and add the app to the table.
- **Hardening:** run as non-root, with `read_only: true`, `tmpfs: [/tmp]`, `cap_drop: [ALL]`, `no-new-privileges:true` and `restart: unless-stopped`.
- **Health check:** add a `HEALTHCHECK` that hits a `/healthz` endpoint.
- **Static sites:** use `nginxinc/nginx-unprivileged:<pinned>-alpine`, which listens on 8080.

## Sub-path safety
- **Relative URLs:** use relative asset URLs everywhere (`styles.css`, not `/styles.css`). Fetch and API calls must be relative too.
- **Both paths:** the server answers at both `/` and `/<app>/`. In nginx that means `location /<app>/ { alias ...; }`.
- **Trailing-slash redirect:** set `absolute_redirect off;` and make it relative (`return 301 /<app>/;`). An absolute redirect would bounce to `http://` behind Tailscale's HTTPS.
- **Client-side fallback:** if the page loads without a trailing slash, append one in a script.
- **No caching:** send `Cache-Control: no-cache` for `index.html` and `sw.js`.

## App style
- **Mobile first:** the user mostly uses these apps on their phone. Big tap targets and safe-area padding.
- **Minimal stack:** plain HTML/CSS/JS with no build step unless the app truly needs one.
- **Installable:** include a PWA manifest (`start_url`/`scope` = `./`), icons, and a network-first service worker.
- **Themes:** support light and dark via `prefers-color-scheme`.

## Deliverables
- **README:** includes the deploy commands (clone, `compose up`, `tailscale serve`), plus update and remove commands.
- **Testing:** build and run the container, `curl` both `/<app>/` and `/` for status codes and content types, and run a Playwright pass at phone size.
- **Attribution:** end READMEs and other docs with "Claude was used in the writing of this README."

## Port registry
| App | Host port | Path |
|---|---|---|
| aeropress-recipe-timer | 8787 | /aeropress |
| kitchen-feed (dell; also on the LAN IP for the Pico) | 8795 | /kitchen |

---
_Claude was used in the writing of this skill._
