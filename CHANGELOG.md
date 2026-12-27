# Changelog

All notable changes to Malaysia Live Flood Map are recorded here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versioning: [SemVer](https://semver.org/).

## [0.1.0] - 2026-12-27

Initial public release as its own repository (previously developed inside
the malaysia-media-map working folder).

### Added

- Live JPS river gauges via `jps_proxy.py` (Public Infobanjir scrape, 16 states,
  5-minute cache), with historical data.gov.my fallback.
- Nearest rainfall-station matching per gauge using coordinates from Public
  Infobanjir `latestreadings.json` (fallback: data.gov.my feed); observed
  today / last-hour / 7-day rain attached from the matched station.
- Hourly rain per gauge (Open-Meteo): 1h / 3h / 24h totals, 12-hour popup
  chart, batched requests with 429 backoff.
- Rising-risk flags: NORMAL-level gauges with heavy rain (≥11 mm/h or
  ≥30 mm/3h) highlighted on the map and in a dedicated sidebar section.
- Rain-station map layer colored by today's rainfall, with click-to-fly
  linking to the matched gauge, and a dashed gauge↔station link line while
  either popup is open.
- Gauge search (name/district/state/basin) and click-card-to-fly navigation.
- Wind/rain panel (8 cities), MET Malaysia warnings, terrain/OSM/Esri basemaps,
  optional Selangor flood-prone layer, scheduled auto-refresh with cached fallback.
