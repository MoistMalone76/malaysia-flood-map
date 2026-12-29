# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary users are residents in Malaysia checking flood risk near them — typically during or after heavy rain, on a phone or desktop browser. Their job is to answer at a glance: is flooding happening near me now, is it about to happen, and how much rain has fallen nearby?

## Product Purpose

Malaysia Live Flood Map puts the live river flood situation for Malaysia on one terrain map: JPS river gauges with water level against Normal / Alert / Warning / Danger thresholds, the nearest rainfall station for each gauge, hourly rain, wind, and MET Malaysia weather warnings.

Success means a resident can open the page and quickly judge local risk — where Alert or Danger gauges are now, which still-Normal gauges are already under heavy rain (RISING RISK), and how much rain has actually been measured nearby — without needing to interpret raw official tables themselves.

## Positioning

Measured rain and early risk, not just official gauges on a map. Each river gauge is matched to its nearest observed rainfall station by distance, with the station name and distance shown so the match can be judged. Gauges whose level is still NORMAL but whose rain is already heavy are flagged RISING RISK (violet) before the river responds. Observed station rain, Open-Meteo hourly model rain, and forecast rain are distinct inputs in the current product.

## Operating Context

- Visitors open the hosted page (GitHub Pages) or a locally served copy; no account or setup is required of visitors.
- All displayed times are Malaysia time (MYT) and labelled as such.
- Typical use is intermittent checking during rain events: glance at the map/sidebar ranking, use search or "Near me" for local gauges, and open a gauge popup for thresholds, trend, and rain detail.
- Explicitly undecided in interview: whether the current phone-first, touch/keyboard-usable layout is an immutable accessibility constraint for future work. It is existing product behaviour (see Accessibility & Inclusion), not a confirmed required standard.

## Capabilities and Constraints

Confirmed constraint (interview):

- Single-file, no build step: the page is `flood.html`, hostable anywhere with no package install for visitors. The optional local proxy (`jps_proxy.py`) uses only the Python standard library.

Current capabilities (repository evidence, README.md):

- ~900 JPS river gauges nationwide with level, Normal/Alert/Warning/Danger indicator, thresholds, trend, and last-update time; hosted mode reads the hourly same-origin `data/latest.json` snapshot, optionally live via the local proxy.
- Nearest-observation matching: each gauge inherits observed rain (today, last hour) from its nearest JPS rainfall station, with a toggleable rain-station layer (~740 matched stations).
- Hourly Open-Meteo precipitation per gauge (1 h / 3 h / 24 h totals, 12-hour chart) plus labelled next-6h / next-24h model forecast.
- RISING RISK flags for NORMAL gauges with heavy rain (current thresholds: ≥11 mm in the last hour or ≥30 mm in 3 hours).
- MET Malaysia warnings, wind/temperature for Malaysian cities, optional ARUS basin context and Selangor flood-prone layers (each hidden automatically when unavailable), four basemaps including OpenTopoMap terrain by default.
- Search by station/district/state/basin, "Near me" (browser-only location, not sent to a server), shareable URL-hash views, auto-refresh with last-good `localStorage` cache.

Explicitly undecided (offered in interview, not selected — do not treat as confirmed immutable constraints, and do not silently drop without asking):

- Presenting the product as screening-only with a direction to follow official JPS/MET warnings, and always showing honest Live/Stale/Historical/Cached freshness with MYT times.
- Always keeping observed station rain and Open-Meteo model/forecast rain visibly separate and labelled.

Note: the first two items above are current behaviour in the shipped page and README; their status as durable constraints for future design work is open.

## Brand Commitments

- Name: "Malaysia Live Flood Map" (page title: "Malaysia Live Flood Map & Terrain").
- Voice in the product is factual and measured: readings, thresholds, distances, and update times are shown so visitors can judge for themselves; forecast values are labelled as model forecast.

## Evidence on Hand

- `README.md` — product description, features, data sources and freshness, limitations, and run instructions.
- `docs/ARCHITECTURE.md` — data flow, matching algorithm, live vs historical modes, limitations.
- `docs/screenshots/01-map-overview.png`, `docs/screenshots/02-gauge-popup.png` — point-in-time captures of the current UI.
- `data/latest.json`, `data/selangor-flood-prone.geojson`, `data/arus-context.json` — hourly same-origin snapshots used by the hosted page.
- `THIRD_PARTY_NOTICES.md` — data, tile, and API credits and terms.
- Absences not to fabricate: no official JPS/MET endorsement or forecast capability is claimed by the product, and there are no testimonials or case studies on hand.

## Product Principles

1. Answer for the resident nearby first: now, about to happen, and how much rain — in one glance.
2. Measured over guessed: show the actual nearest observing station, its distance, and its reading time rather than a district-level impression.
3. Signal early, honestly: flag heavy-rain / still-NORMAL gauges before levels rise, and label model forecast, stale, and historical data as what they are.
4. Zero-setup access: one self-contained page a visitor can open, share by link, and use on a phone without installing anything.

## Accessibility & Inclusion

No required accessibility standard has been established for this product. Existing behaviour recorded in the README: sidebar stacks below the map on narrow screens, settings move into a modal bottom sheet with focus containment, touch-size targets, keyboard-accessible gauge cards, and visible focus outlines. Whether a formal standard (e.g. WCAG level) is required is undecided.
