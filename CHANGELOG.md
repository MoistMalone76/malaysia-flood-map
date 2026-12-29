# Changelog

All notable changes to Malaysia Live Flood Map are recorded here.
Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Added

- Dashboard UX overhaul ("Night-Duty Watchroom" dark instruments):
  clickable status pill with a freshness popover (source, latest reading, age,
  detail), filterable Normal/Alert/Warning/Danger stat tiles, "Malaysia" map
  reset, map search that filters markers (including Normal gauges), Enter to
  open the first result and Escape to clear both search boxes, `/` and `N`
  keyboard shortcuts, and persisted interval/basemap preferences.
- Near-me cancel button, queued location check when gauges are still loading,
  refreshed near results after data updates, and clearer location messages.
- Inline proxy URL validation/error text, wind update timestamp, text-labelled
  SVG icons replacing emoji, semantic `h2` card headings, skip link, and
  `prefers-reduced-motion` support.
- Product/design docs (`PRODUCT.md`, `DESIGN.md`); local `.impeccable/`
  runtime artifacts are ignored.
- Hosted live mode: `data/latest.json` hourly GitHub Actions snapshot of
  Public Infobanjir `latestreadings.json` with page-side mapping and
  nearest-rain-station matching, so GitHub Pages shows live gauges with no
  local proxy.
- Selangor flood-prone layer snapshot (`data/selangor-flood-prone.geojson`,
  refreshed by `scripts/update_climate.py` in the hourly workflow) with a
  same-origin fallback in the dashboard, so the hosted toggle works without
  the local proxy.
- Offline smoke tests for the dashboard page, data snapshots, local static
  serving, and test CI workflow.
- Data Source & Freshness dashboard heading link to the README section.
- Optional **ARUS Basin Context** card with provenance/freshness, 15-day
  p10/p50/p90 rainfall outlook, tide sparkline, and context warnings, backed
  by the hourly same-origin `data/arus-context.json` snapshot (with direct
  public ARUS/MATA API fallback where CORS permits). Cached and hidden
  automatically when unavailable; consumes API data only (no ARUS runtime
  dependency).

### Security

- Escape all upstream fields rendered into HTML and whitelist gauge
  indicators, closing XSS paths in map popups, gauge cards, rain popups, and
  hourly-rain charts.
- Add Subresource Integrity to Leaflet CSS/JS, a Content-Security-Policy meta
  tag, and `rel="noopener noreferrer"` on external links.
- Validate upstream snapshots (non-empty JPS payload, finite numbers, valid
  GeoJSON coordinates) before committing.
- Pin GitHub Actions to full commit SHAs, add Dependabot config, keep
  least-privilege workflow permissions, and harden the local proxy (serialized
  refreshes, generic errors, security headers, no NaN/Infinity in JSON).

### Fixed

- Dead or partial controls: map reset view, freshness popover, auto-refresh
  chip/countdown manual/paused states, rain/climate legend visibility,
  map-search marker filtering, and missing wind update time.
- Gauge list ordering (Danger/Warning/Alert before rising-risk), rising-risk
  cap with refine note, debounced search announcements, focus restoration
  after refresh, and date-badge spans no longer overwritten on update.
- History/state handling: URL hash push/replace on popup open/close and map
  moves, Back/Forward hash restoration, and clean gauge-to-gauge popup
  switching without stale markers or duplicate history noise.
- Climate layer load race when toggled off quickly; stale near-me results and
  focus loss after refresh; popup close/refresh state cleanup.
- Mobile topbar wrapping with visible Refresh/Copy link/Settings labels and
  44px touch targets; proxy validation error styling and longer copy-failure
  toast.
- Fetch timeouts for upstream requests, HTML escaping of upstream text,
  handling of Error-severity/`-9999` rows in snapshots, and an auto-refresh
  countdown race.
- Mobile layout: replace the fixed `calc(100vh - 92px)` app height with a
  dynamic viewport flex layout, remove clipped/nested sidebar scrolling, and
  use `viewport-fit=cover` with safe-area padding.
- Mobile usability: collapse map controls into a bottom settings sheet,
  enlarge touch targets and inputs (16px inputs to prevent iOS zoom), wrap
  long station/warning text, and convert gauge cards to accessible buttons.
- Parse both `DD/MM/YYYY` and ISO gauge timestamps, select the newest gauge by
  timestamp, and keep cached gauge snapshots labeled `Cached` instead of
  `Historical`.
- Recalculate cached ARUS age at render time, shape-check cached payloads,
  add fetch timeouts to JPS snapshots/fallback and hourly-rain requests, and
  skip the default loopback proxy attempt on hosted HTTPS pages.
- Harden data workflow and scripts: retry Public Infobanjir fetches, keep
  ARUS/Selangor updates independent of a JPS failure, rebase before snapshot
  push, store only ARUS observed-gauge counts, and verify the launcher only
  stops an existing `jps_proxy.py` process.
- Mobile: compact topbar at ≤420px, readable ARUS charts/day list, 44px map
  controls/popup close buttons, `vh`/`dvh` fallbacks, scrollable landscape
  layout, and modal settings-sheet semantics with focus containment.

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
