# Third-party notices

Malaysia Live Flood Map is MIT-licensed (see `LICENSE`), but it displays data,
tiles, and libraries from third parties under their own terms:

| Component | Use | Terms / attribution |
|---|---|---|
| Leaflet 1.9.4 | Interactive map | BSD 2-clause — © 2010–2023 Vladimir Agafonkin, Leaflet contributors |
| OpenTopoMap tiles | Default terrain basemap | © OpenStreetMap contributors, SRTM; tiles CC BY-SA — opentopomap.org |
| OpenStreetMap tiles | Fallback basemap | © OpenStreetMap contributors, ODbL |
| Esri World Street Map tiles | Fallback basemap | © Esri, Maxar, Earthstar Geographics |
| Public Infobanjir (JPS / DID Malaysia) | Live river levels, rainfall tables, station coordinates (`latestreadings.json`) | Malaysian government open data via publicinfobanjir.water.gov.my |
| data.gov.my APIs | Fallback gauges (`flood-warning`), MET warnings (`weather/warning`), station coordinates | Malaysia open data portal (api.data.gov.my) |
| Open-Meteo APIs | Hourly precipitation, current wind/temperature | CC BY 4.0 — open-meteo.com |
| Climaterisk point layer (optional) | Selangor flood-prone points via the proxy or hourly snapshot | climaterisk.analitik.my |
| ARUS / MATA public context API (optional) | Basin context, 15-day ensemble outlook, tide and warnings via `arus.mata.ngo/api/v1/context` / hourly snapshot | ARUS project by Farhan Syah / MATA — github.com/farhan-syah/arus (Apache-2.0; API data only, no ARUS code bundled) |

Map attributions are also shown in the map corner at runtime, as required by
the tile providers.

If you are a rights holder and want anything changed or removed, open an issue.
