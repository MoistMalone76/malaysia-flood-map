# Malaysia Live Flood Map v0.1.0

First public release of the single-file live flood map and terrain viewer for Malaysia.

> Historical release notes. The hosted page now uses an hourly `data/latest.json`
> snapshot for live gauges and a `data/selangor-flood-prone.geojson` snapshot for
> the optional Selangor layer; see the [current README](../README.md) for details.

## Highlights

- **Live JPS river gauges** (~620 nationwide) scraped from Public Infobanjir by the included stdlib-only Python proxy, with a historical data.gov.my fallback when the proxy is off.
- **Nearest rain-station matching** — each gauge inherits observed rainfall (today, last hour, 7-day series) from its nearest rainfall station, matched using coordinates from Public Infobanjir's `latestreadings.json`.
- **Hourly rain per gauge** — Open-Meteo hourly precipitation as 1h/3h/24h totals plus a 12-hour popup chart, with retry-on-429 backoff.
- **Rising-risk flags** — NORMAL-level gauges with heavy rain (≥11 mm/h or ≥30 mm/3h) highlighted on the map and in the sidebar before river levels respond.
- **Rain-station layer** colored by today's rainfall, click-to-fly linking to matched gauges, and a dashed gauge↔station link line in popups.
- Gauge search, click-card-to-fly, MET Malaysia warnings, wind panel, terrain basemap, and scheduled auto-refresh.

## Install

No build step. Requirements: a browser, plus Python 3.10+ only for the live-gauges proxy.

```bash
python jps_proxy.py                      # terminal 1: live proxy on 127.0.0.1:8899
python -m http.server 8765               # terminal 2: serve the page
# open http://127.0.0.1:8765/flood.html
```

On Windows, `start_jps_proxy.ps1` launches the proxy. Opening `flood.html` directly also works (historical gauges without the proxy). A hosted demo is at https://moistmalone76.github.io/malaysia-flood-map/flood.html — as of v0.1.0 it showed live weather/warnings with historical gauges; the current hosted page uses the hourly snapshot for live gauges (see the [current README](../README.md)).

## Assets

- Source code (this repository): `flood.html`, `jps_proxy.py`, `start_jps_proxy.ps1`
- GitHub auto-generated source archives (zip/tar.gz) attached below

## Known limits

- Not every rain station or gauge has coordinates in the source feeds; unmatched gauges fall back to district-average rain in live mode.
- Open-Meteo hourly precipitation is model output at the nearest grid point, not a measurement at the gauge (observed station rain is shown alongside).
- Live levels depend on Public Infobanjir station update times (roughly hourly per station).

See [CHANGELOG.md](../CHANGELOG.md) and the [README](../README.md) for details.
