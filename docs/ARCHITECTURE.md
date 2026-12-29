# Architecture — how the dashboard works

## Overview

One page, four core data jobs plus two optional layers. `flood.html` is a
single self-contained page (HTML/CSS/JS inline) built on Leaflet. On load and
on every auto-refresh (default hourly) it fetches independent feeds and
renders them onto one map + sidebar:

1. **River gauges** — tried first from the local proxy (`127.0.0.1:8899/jps`);
   if unreachable, from `data/latest.json`, an hourly snapshot of Public
   Infobanjir's `latestreadings.json` committed by GitHub Actions
   (`.github/workflows/update-data.yml`, trimmed by `scripts/update_data.py`
   to 1.3 MB) — this is what makes the hosted GitHub Pages copy live, since
   Public Infobanjir sends no CORS header for direct browser calls; finally
   it falls back to the historical `api.data.gov.my/flood-warning` feed.
2. **Hourly rain per gauge** — Open-Meteo hourly precipitation at each gauge's
   coordinates, in batches of 50 locations, with retry/backoff on HTTP 429.
3. **Wind & weather** — Open-Meteo current conditions for 8 cities.
4. **MET warnings** — `api.data.gov.my/weather/warning`.
5. **Selangor flood-prone points (optional)** — Climaterisk GeoJSON from the
   local proxy (`/climaterisk`) when reachable, else from
   `data/selangor-flood-prone.geojson`, an hourly Actions snapshot (the
   upstream feed sends no CORS header, so the hosted page cannot fetch it
   directly).
6. **ARUS basin context (optional)** — `data/arus-context.json`, an hourly
   Actions snapshot of the public ARUS/MATA context API (`/api/v1/context`)
   trimmed by `scripts/update_arus.py`. The upstream API currently sends no
   CORS header, so the hosted page reads the same-origin snapshot and tries the
   direct API as a fallback; the card hides if neither is available. It is
   screening context, not an official forecast or hydraulic simulation.

Derived in the page/proxy: nearest-rain-station matching, rising-risk flags
(NORMAL level but ≥11 mm/h or ≥30 mm/3h rain, using the higher of observed vs
model rain), rain-station layer colored by today's rain, 12-hour rain charts
in popups, search, and click-card-to-fly. Last-good data is cached in
`localStorage` so a failed refresh shows stale data instead of blanks.

## Data flow

```
Public Infobanjir (per-state HTML tables)
        │  scraped by jps_proxy.py (5-min cache, 16 states in parallel)
        ▼
jps_proxy.py ──► /jps JSON: gauges + nearest-rain-station match + observed rain
        │                ▲ coordinates from latestreadings.json
        │                │ (fallback: data.gov.my flood-warning feed)
        ▼
flood.html ──► Open-Meteo hourly precipitation per gauge (batched, 429 backoff)
        ├────► Open-Meteo current wind/temperature (8 cities)
        ├────► api.data.gov.my MET warnings
        ├────► data/arus-context.json (hourly ARUS/MATA snapshot; direct API fallback)
        └────► Leaflet map: OpenTopoMap / OSM / Esri tiles
```

## How it gets data — and the proxy's role

`jps_proxy.py` (Python stdlib only, no pip installs) exists because Public
Infobanjir has no open CORS API:

- Scrapes per-state water-level and rainfall HTML tables for all 16 states
  (cached 5 minutes).
- Downloads Public Infobanjir's `latestreadings.json` (~2,700 stations **with
  coordinates**) as the primary coordinate source; falls back to the
  data.gov.my feed. The feed is fetched **once** per startup — a second
  immediate request tends to be rate-limited (HTTP 429), with retries.
- Matches scraped rain stations to coordinates (exact name → station ID →
  fuzzy name within the same state).
- Attaches each gauge to its **nearest rainfall station by haversine
  distance**, inheriting that station's observed rain (today, last hour via
  `cum_hourly`, 7-day series). Gauges without coordinates fall back to their
  district's average rainfall.
- Also serves the optional Selangor flood-prone layer at `/climaterisk`.

## What is live vs not

| Data | Live? | Notes |
|---|---|---|
| River levels **with proxy** | Yes | As fresh as each station's own update (~hourly); date badge in the header |
| River levels **hosted snapshot** (`data/latest.json`) | Yes — hourly | GitHub Actions commits a trimmed Public Infobanjir snapshot hourly; page-side nearest-station matching |
| River levels **fallback feed** | No — historical | data.gov.my feed froze 23 Feb 2024 |
| Observed rain (today, last hour) | Yes, with proxy | From the matched station's own reading; district-average fallback |
| Hourly rain 1h/3h/24h + chart | Yes, always | Open-Meteo **model** precipitation, not a measurement at the gauge |
| Wind, temperature, MET warnings | Yes, always | Open-Meteo / data.gov.my, keyless |
| Selangor flood-prone points (optional) | Hourly snapshot / live with proxy | `data/selangor-flood-prone.geojson` snapshot; proxy serves upstream live |
| ARUS basin context (optional) | Hourly snapshot / direct fallback | `data/arus-context.json` snapshot; 15-day p10/p50/p90 outlook, tide, warnings; screening only |
| Level trend/increment | Proxy: no; snapshot/historical: yes | Proxy HTML scrape lacks trend; `latestreadings.json` snapshot and historical feed include it |
| Map tiles | Static | OpenTopoMap/OSM/Esri tiles; terrain doesn't change |

## Limitations

- **Matching is heuristic**: coordinates are matched by name/ID/fuzzy within
  state; in the current hourly snapshot ~740 distinct rain stations and ~925
  gauges are matched — the rest use fallbacks. Distances are shown in popups so you can judge.
- **Rising-risk is a heuristic flag, not a forecast** — heavy rain on a gauge
  still below its normal level.
- **Rate limits**: Open-Meteo's free tier returns 429 under bursts; retries
  with backoff usually recover, but a load can still miss some hourly batches
  (they refill on the next refresh).
- **Upstream freshness varies**: stations update at different times; the
  proxy cache adds up to 5 minutes.
- **Map shows a subset**: Alert/Warning/Danger/rising-risk gauges are plotted by default;
  NORMAL gauges appear when a search matches them or from the sidebar list.
- **Single-page state**: settings/cache live in `localStorage` per browser;
  no accounts, no server-side history/trends database.

## Dependencies

### Page alone (single HTML file)

- Any modern browser + internet. Leaflet 1.9.4 and map tiles load from CDNs;
  data.gov.my and Open-Meteo are called directly (CORS-open, keyless).
- No build step, no server required.
- Caveat: some in-app preview browsers block the Leaflet CDN under their
  content-security policy — use a normal browser tab or
  `python -m http.server`.

### Live gauges

Additionally: Python 3.10+ running `jps_proxy.py` on the same machine
(standard library only), with the page's "JPS proxy" field pointing at it
(default `http://127.0.0.1:8899/jps`).

### GitHub Pages

Works with live gauges as-is: `data/latest.json` and
`data/selangor-flood-prone.geojson` are served same-origin from the repo,
refreshed hourly by `.github/workflows/update-data.yml`. Wind, rain, MET
warnings, and hourly rain are live from the browser. The local proxy is
optional — only needed if you want the 5-minute scrape instead of the hourly
snapshot, or live upstream flood-prone points instead of the snapshot.

### Offline

Nothing works offline except already-cached sidebar data and settings —
tiles, APIs, and the proxy scrape all need internet.
