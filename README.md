# Malaysia Live Flood Map

**A single-file live flood map and terrain viewer for Malaysia — JPS river gauges, nearest-station rainfall, hourly rain, wind, and weather warnings on one page.**

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Single file](https://img.shields.io/badge/page-flood.html-blue)](flood.html)
[![No build step](https://img.shields.io/badge/build-none-blue)](#run-the-page-only-no-local-proxy-needed)
[![Data: JPS / Public Infobanjir](https://img.shields.io/badge/data-JPS%20live-0ea5e9)](#data-sources-and-freshness)

**Open the live dashboard:** <https://moistmalone76.github.io/malaysia-flood-map/flood.html>
· **Source:** <https://github.com/MoistMalone76/malaysia-flood-map>

![Map overview](docs/screenshots/01-map-overview.png)

## What it is

Malaysia Live Flood Map puts Malaysia's river flood situation on one terrain map. For every JPS river gauge it shows the current water level against its Normal / Alert / Warning / Danger thresholds, how much rain has fallen recently, and which rain gauge is nearest — measured, not guessed by district.

It is built for answering three questions at a glance:

1. **Where is flooding happening now?** Alert and Danger gauges are plotted on the map; the sidebar ranks every non-normal gauge first.
2. **Where is it about to happen?** Gauges whose level is still NORMAL but whose rain is already heavy are flagged **RISING RISK** (violet) before the river responds.
3. **How much rain, where?** Each gauge is matched to its nearest rainfall station, with observed daily rain, observed last-hour rain, and a 12-hour hourly rain chart per gauge.

## Features

- **Live JPS river gauges** — water level, indicator (Normal / Alert / Warning / Danger), thresholds, trend, and last-update time for ~900 gauges nationwide. The hosted page refreshes from `data/latest.json`, an hourly Public Infobanjir snapshot committed by GitHub Actions; run the included proxy for live scraped data.
- **Hosted live mode** — because the hourly snapshot is served same-origin from GitHub Pages, the hosted dashboard shows live gauges and nearest-station rain for every visitor with no local server or proxy.
- **Rising-risk flags** — gauges still at NORMAL but with heavy rain (≥11 mm in the last hour or ≥30 mm in 3 hours, from the higher of observed station rain and Open-Meteo hourly rain) get violet markers, a dedicated sidebar section, and a note in the popup — before the level rises.
- **Nearest rain station matching** — every gauge is matched to its nearest JPS rainfall station by distance (haversine). The popup and sidebar show the station name and distance; opening either popup draws a dashed link line between gauge and station on the map.
- **Rain-station map layer** — toggleable layer of ~740 matched rain-station markers, colored by today's rainfall (grey 0 · sky ≤10 · green ≤30 · amber ≤60 · red >60 mm). Clicking a rain marker opens its rainfall details with a "Show matched gauge" button that flies to the matched river gauge.
- **Hourly rain per gauge** — Open-Meteo hourly precipitation at each gauge's coordinates: last-hour, 3 h and 24 h totals in the list, and a 12-hour bar chart with per-hour values in the popup. Batches retry with exponential backoff on rate limits.
- **Forecast rain next 6h / 24h** — the same Open-Meteo request also returns the next day, so each gauge shows the model forecast for the next 6 h and next 24 h. It is labelled as model forecast and shown separately from observed rain in gauge cards and popups.
- **Observed rain from the nearest station** — today's total, last-hour rain (`cum_hourly`), and update time attached from the matched station's own reading (plus a 7-day daily series in proxy mode).
- **Gauge search** — filter all gauges by station name, district, state, or basin; matching gauges (including Normal) are shown on the map. Clicking a card or pressing Enter opens the first result on the map with its popup; Escape clears both search boxes. Press `/` to search and `N` for Near me. Click the Normal/Alert/Warning/Danger count tiles to filter the list.
- **Near me** — one press of "Near me" asks for your location once, lists the 5 nearest gauges with river status, rain and distance in km, and zooms the map to fit those gauges and your location. You can cancel while locating, results update after a refresh, and if location is denied the page shows a clear message while search still works.
- **Wind & rain (Open-Meteo)** — live wind direction/speed/gusts, precipitation, and temperature for 8 Malaysian cities.
- **MET Malaysia warnings** — current weather warnings with validity windows.
- **ARUS basin context (optional live)** — shows the ARUS/MATA public basin context (currently Sungai Langat): freshness, antecedent rain, 15-day p10/p50/p90 rainfall outlook, tide series and context warnings. Because the ARUS API sends no CORS header, the page reads the hourly same-origin `data/arus-context.json` Actions snapshot (with a direct API fallback when reachable). The card is hidden automatically if unavailable and is labelled screening context, not an official forecast. No user setup or download is required.
- **Basemaps** — OpenTopoMap terrain by default (SRTM/Copernicus terrain), with OSM, Esri street, and Esri satellite imagery options.
- **Selangor flood-prone layer** — optional Climaterisk points layer for Selangor (live via the proxy, or from the hourly `data/selangor-flood-prone.geojson` snapshot on the hosted page).
- **Status pill and disclaimer** — the header pill shows Live, Stale, Cached or Historical from the data source and the age of the newest reading; click it for source, latest reading and freshness details. A line under the legend says the page is for screening only and to follow official JPS/MET warnings.
- **MYT times** — the clock, status line, toasts, and gauge popup/card times all use Malaysia time (MYT) and carry the label. The status pill stays visible on phones.
- **Shareable link** — the map view (centre, zoom, basemap, rain and flood-prone layers, selected gauge) is kept in the URL hash. "Copy link" copies it; opening a link or using Back/Forward restores that view, and "Malaysia" resets the map, search and filter.
- **Auto-refresh** — 15 min / 30 min / 1 h (default) / 2 h / manual, with countdown and a manual/paused indicator; the interval and basemap choice are saved, and auto-refresh pauses while a gauge popup is open. Last-good data is cached in `localStorage` so a failed refresh never blanks the page.
- **Phone layout** — the sidebar stacks below the map on narrow screens, map controls move into a modal bottom settings sheet with focus containment, inputs/buttons/map controls meet 44px touch-size guidelines, short landscape screens scroll naturally, and gauge cards are keyboard-accessible buttons.
- **Keyboard & accessibility** — skip link, semantic headings, focus containment in the settings dialog, roving arrow-key navigation in gauge lists, live search announcements, inline proxy validation, reduced-motion support, and text-labelled SVG icons (no emoji).

![Gauge popup with hourly rain chart](docs/screenshots/02-gauge-popup.png)

## How the matching works

1. The proxy scrapes Public Infobanjir's per-state water-level and rainfall tables for all 16 states.
2. Station coordinates come primarily from Public Infobanjir's own `latestreadings.json` (~2,700 stations with coordinates, live), falling back to the data.gov.my flood-warning feed. Scraped rain stations are matched to coordinates by exact name, then station ID, then fuzzy name within the same state.
3. Each river gauge is then attached to its **nearest rainfall station by distance**, and inherits that station's observed rain (today, last hour, 7-day series). Gauges without coordinates fall back to their district's average rainfall.
4. The page adds Open-Meteo **hourly** precipitation at each gauge's coordinates (batched 50 locations per request, with retry-on-429 backoff), shown as 1 h / 3 h / 24 h totals and a 12-hour chart.

In a live test (Selangor + KL): 80 of 110 scraped rain stations matched to coordinates, and 85 of 100 sampled gauges matched to a nearest station, typically 0–2 km away. In the current hourly snapshot, ~925 gauges have coordinates and a nearest station, drawn from ~1,900 rain-station candidates. On the hosted page, the same nearest-station matching runs in the browser over the hourly `latestreadings.json` snapshot.

## Run the page only (no local proxy needed)

Use the hosted copy at
<https://moistmalone76.github.io/malaysia-flood-map/flood.html>, or serve the
repository locally with `python -m http.server 8765` and open
`http://127.0.0.1:8765/flood.html`. No build step or package install is needed;
only internet access for map tiles and APIs.

- River gauges come from `data/latest.json`, a snapshot of Public Infobanjir's
  live feed committed hourly by GitHub Actions (`.github/workflows/update-data.yml`).
  Because the snapshot is served same-origin, the hosted page (and a local HTTP
  server) shows **live** gauges for every visitor — no local proxy required.
  Freshness is hourly (workflow cadence; newest station time is shown in the header).
- If the snapshot is present but old, the page keeps showing it and marks gauges
  **Stale** rather than switching to the old feed. Only if the snapshot is
  missing or empty does it fall back to `api.data.gov.my/flood-warning`, which
  stopped updating on 23 Feb 2024 (**historical**). Last-good data is cached in
  `localStorage` and labeled **Cached** when a refresh fails.
- The optional Selangor flood-prone layer comes from `data/selangor-flood-prone.geojson`,
  an hourly Actions snapshot of Climaterisk's points feed; the local proxy serves it
  live at `/climaterisk` when reachable, otherwise the page uses the snapshot.
- The optional ARUS basin context card comes from `data/arus-context.json`, an
  hourly Actions snapshot of the ARUS/MATA public context API (the upstream API
  has no CORS header for browser fetch); the page tries the direct API as a
  fallback. The card hides cleanly when no snapshot or API is available.
- Wind, rain, warnings, and the hourly rain charts are always live.
- On hosted HTTPS pages, the default `127.0.0.1` proxy URL is skipped
  automatically so visitors don't wait for a failed loopback request; a custom
  proxy URL entered in Settings is still tried.
- Opening `flood.html` directly as a local file (`file://`) cannot fetch the
  same-origin snapshots, so it falls back to the historical feed; run the proxy
  below or use the local HTTP server for live data.

## Run with live JPS river gauges (recommended)

Requirements: **Python 3.10+** — [python.org downloads](https://www.python.org/downloads/) (on Windows, tick "Add python.exe to PATH" during install). No packages to install; the proxy uses only the standard library.

1. Open a terminal in this folder and start the proxy:

   ```bash
   python jps_proxy.py
   ```

   On Windows you can also double-click through PowerShell:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\start_jps_proxy.ps1
   ```

   It listens on `http://127.0.0.1:8899/jps`, scrapes all 16 states from Public Infobanjir (cached 5 minutes), and prints progress per state. Leave it running; `Ctrl+C` stops it.

2. Serve or open the page. Because the page calls the proxy at `127.0.0.1:8899`, serving it over HTTP from the same machine works best:

   ```bash
   python -m http.server 8765
   ```

   Then open `http://127.0.0.1:8765/flood.html` in a browser.

   Opening `flood.html` directly as a file also works in a normal desktop browser — the page reads the proxy URL from the "JPS proxy" field (default `http://127.0.0.1:8899/jps`) and shows gauges as "live" when reachable, otherwise it falls back to the historical feed. (Some in-app preview browsers block the Leaflet CDN under their content-security policy; a real browser tab or the HTTP server above avoids that.)

3. First load takes a little longer: the initial scrape of 16 states plus hourly rain for ~600 gauges runs in batches with rate-limit backoff. After that the page auto-refreshes on its interval (default 1 hour; change it in the Auto-refresh dropdown).

Optional: change the proxy URL in the page if you run `jps_proxy.py` on another host/port. The optional Selangor flood-prone layer is served live by the same proxy at `/climaterisk`, with the bundled `data/selangor-flood-prone.geojson` snapshot as fallback.

## How it works

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full picture: data flow,
what is live vs historical, the matching algorithm, limitations, and what you
need to run it as a single HTML file.

## Project layout

```
malaysia-flood-map/
  flood.html                 the whole page (one file): map, sidebar, charts
  jps_proxy.py               stdlib-only proxy: live JPS scrape + nearest-station matching
  start_jps_proxy.ps1        Windows launcher for the proxy
  data/latest.json           hourly JPS gauge snapshot served same-origin
  data/selangor-flood-prone.geojson  hourly Selangor flood-prone snapshot
  data/arus-context.json     hourly ARUS basin-context snapshot (optional card)
  scripts/update_data.py     fetches and trims the JPS gauge snapshot
  scripts/update_climate.py  fetches and validates the Selangor flood-prone snapshot
  scripts/update_arus.py     fetches and trims the ARUS basin context snapshot
  tests/                     offline unit + dashboard smoke tests
  PRODUCT.md                 product context, users and principles
  DESIGN.md                  design system ("Night-Duty Watchroom")
  .github/workflows/         hourly data snapshots + test CI
  docs/screenshots/          PNG captures of the current UI
  docs/ARCHITECTURE.md       how it works: data flow, live vs historical, limitations
  docs/RELEASE_NOTES_v0.1.0.md  original v0.1.0 release notes
  LICENSE                    MIT
  THIRD_PARTY_NOTICES.md     data/API/tiles credits
  CHANGELOG.md
  README.md                  this file
```

## Data sources and freshness

| Layer | Source | Freshness |
|---|---|---|
| River levels (live mode) | Public Infobanjir (`publicinfobanjir.water.gov.my`), scraped per state by `jps_proxy.py` | Live; refreshed per station roughly hourly, proxy caches 5 min |
| River levels (hosted snapshot) | `data/latest.json` — hourly Actions snapshot of Public Infobanjir `latestreadings.json` | Hourly |
| River levels (fallback) | `api.data.gov.my/flood-warning` | **Historical** — stopped 23 Feb 2024 |
| Station coordinates | Public Infobanjir `latestreadings.json`, fallback data.gov.my feed | Live (latestreadings) |
| Observed rainfall | Public Infobanjir rainfall tables + `latestreadings.json` (`cum_hourly`, `cum_daily`) | Live, per station update time shown in popups |
| Hourly rain | Open-Meteo forecast API (keyless) | Live model precipitation, hourly; next 6 h / 24 h model forecast |
| Wind & temperature | Open-Meteo current weather | Live |
| Weather warnings | MET Malaysia via `api.data.gov.my/weather/warning` | Live |
| ARUS basin context (optional) | ARUS/MATA public API (`arus.mata.ngo/api/v1/context`), served from the `data/arus-context.json` Actions snapshot | Hourly snapshot; direct API fallback |
| Selangor flood-prone points (optional) | Climaterisk (`climaterisk.analitik.my`), served by `jps_proxy.py` or the `data/selangor-flood-prone.geojson` Actions snapshot | Live via proxy; hourly snapshot on the hosted page |
| Map tiles | OpenTopoMap (SRTM/Copernicus), OSM, Esri street, Esri satellite imagery | Static tiles |

## Data and notes

- Gauge counts, levels, and rain totals depend on the live feeds and change hour to hour; screenshots are point-in-time captures.
- The map plots Alert, Warning, Danger, and rising-risk gauges; NORMAL gauges (with or without a rain-station match) appear in the sidebar/search and on the map when a search matches them.
- Rising-risk thresholds (≥11 mm/h or ≥30 mm/3h) follow the JPS rainfall-intensity bands (Light 1–10, Moderate 11–30, Heavy >30 mm/h). They flag rain that warrants watching — they are not a flood forecast.
- Not every scraped rain station has coordinates in either feed, and not every gauge does; those fall back to district-average rain in live mode. Matching is by name/ID/fuzzy-name within state, so a same-locality station may occasionally be matched — distances are shown so you can judge.
- Open-Meteo hourly precipitation is model output at the grid point nearest each gauge, not a measurement at the gauge. Observed station rain (1h/today/daily) is shown alongside it. "Rain next 6h / 24h" is the model forecast for the coming hours, not observed rain.
- "Near me" runs in the browser only: your location is used once to sort gauges by distance and fit the map, and is not sent to any server.
- Open-Meteo's free tier rate-limits bursts (HTTP 429); the page retries with backoff and the hourly values fill in on later refreshes if a batch is throttled.
- Level "trend" and increment are not available from the proxy's HTML scrape; they are present in the hourly `data/latest.json` snapshot and the historical fallback feed.
- Selangor flood-prone points are representative positions from the Climaterisk dataset, not official flood boundaries; the popup shows the confidence and geocoding note for each point.
- Cached data in `localStorage` (gauges, warnings, wind, ARUS context, settings) is per-browser and only used when a refresh fails.
- ARUS basin context is screening information from the ARUS/MATA public context API, not an official forecast or hydraulic simulation; the ARUS API's lack of CORS is why the hosted page uses an hourly same-origin snapshot.

## Tests

The test suite is offline and uses only the Python standard library:

```bash
python -m unittest discover -s tests -v
```

It covers proxy parsing helpers, snapshot trimmers/validators, dashboard
structure, links and control wiring, all three data snapshots, and serving the
page and snapshots over a local HTTP server. GitHub Actions runs it on pushes and pull requests
(`.github/workflows/tests.yml`).

## Security

- Upstream text and numeric fields are escaped before being inserted into HTML, and gauge indicators are restricted to the four known values.
- Leaflet assets are version-pinned and loaded with Subresource Integrity; the page also declares a Content-Security-Policy meta tag and external links use `rel="noopener noreferrer"`.
- Data fetchers validate upstream payloads (non-empty JPS snapshot, valid GeoJSON feature coordinates, finite numbers, ARUS basin context) before committing to `data/`.
- GitHub Actions are pinned to full commit SHAs with least-privilege `permissions`, and Dependabot is configured to keep those pins updated.
- The local proxy binds only to `127.0.0.1`, serves fixed upstream feeds only, serializes refreshes, and returns generic error messages without internal details.

## Troubleshooting

- **Gauges say "historical"** — no live source was reachable. On the hosted page or a local HTTP server, check that `data/latest.json` exists and the hourly `update-data.yml` workflow is succeeding. When opening `flood.html` as a local file or running without a snapshot, start `python jps_proxy.py`, check the "JPS proxy" field points at it, and mind firewall prompts for Python.
- **Flood-prone toggle says "Climate layer unavailable"** — neither the local proxy nor `data/selangor-flood-prone.geojson` was reachable; check the snapshot file or start `python jps_proxy.py`.
- **ARUS Basin Context card is missing** — neither `data/arus-context.json` nor the direct ARUS API was reachable; check the hourly `update-data.yml` workflow or run `python scripts/update_arus.py` while online.
- **Map is blank but the sidebar loaded** — the tile CDN or Leaflet may be blocked (network, or an in-app preview with a restrictive CSP). Use the `python -m http.server 8765` route in a normal browser.
- **Hourly rain missing on some gauges** — Open-Meteo rate-limited those batches; they refill on the next refresh. The observed station rain (1h/today) still shows.
- **Proxy prints "feed fetch failed" / 429 at startup** — data.gov.my rate-limits back-to-back requests; the proxy retries and falls back to `latestreadings.json` coordinates, so the map still works with slightly fewer matched stations.

## License

MIT. See [LICENSE](LICENSE). Copyright 2026 MoistMalone76.

Data, tiles, and APIs are credited in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and remain under their respective terms.
