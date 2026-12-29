"""Offline smoke tests for the single-file dashboard and its hosted snapshot.

These check that flood.html is structurally complete, its local references and
the GitHub data-sources link point somewhere real, data/latest.json is usable
by the page, and the static files serve correctly over a local HTTP server.
No network access is required.
"""
import functools
import http.server
import json
import os
import re
import threading
import unittest
import urllib.request
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HTML_PATH = os.path.join(ROOT, "flood.html")
SNAPSHOT_PATH = os.path.join(ROOT, "data", "latest.json")
CLIMATE_PATH = os.path.join(ROOT, "data", "selangor-flood-prone.geojson")
ARUS_PATH = os.path.join(ROOT, "data", "arus-context.json")
README_PATH = os.path.join(ROOT, "README.md")

DATA_SOURCES_URL = (
    "https://github.com/MoistMalone76/malaysia-flood-map#data-sources-and-freshness"
)

# Element ids the page's JavaScript depends on.
REQUIRED_IDS = {
    "map", "toast", "tbGauges", "tbDanger", "tbDate", "tbClock", "refreshBtn",
    "interval", "countdown", "basemap", "proxyUrl", "climateToggle", "rainToggle",
    "stNormal", "stAlert", "stWarn", "stDanger", "gaugeSearch", "gaugeList",
    "dataDate", "dataSource", "windGrid", "warnList", "statusLine",
    "settingsBtn", "settingsClose", "settingsBackdrop", "settingsPanel",
    "arusCard", "arusFresh", "arusBody", "statusPill", "freshPop", "resetViewBtn",
    "mapSearch", "mapNearBtn", "windUpdated", "dataSourceSummary", "proxyError",
    "autoChip", "autoChipTxt", "tbDateMain", "tbDateAge", "legendRainScale",
    "legendRain", "legendClimate", "nearResults", "searchAnnouncer", "mapFail",
    "gaugeSearch", "nearBtn", "shareBtn", "proxyReset", "mapUnlock", "mapLock",
}

# Trimmed fields the page and snapshot mapper expect on each row.
SNAPSHOT_FIELDS = {
    "station_id", "station_name", "district", "state", "station_type",
    "latitude", "longitude", "clean_water_level", "wl_severity_level",
    "normal", "alert", "warning", "danger", "wl_date_time",
    "cum_hourly", "cum_daily",
}


class _PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.scripts = []
        self.script_tags = []
        self.stylesheets = []
        self.stylesheet_tags = []
        self.metas = []
        self._in_inline_script = False
        self._inline_script_parts = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and "href" in a:
            self.links.append(a)
        if tag == "meta":
            self.metas.append(a)
        if tag == "script":
            self.script_tags.append(a)
            if a.get("src"):
                self.scripts.append(a["src"])
            else:
                self._in_inline_script = True
                self._inline_script_parts = []
        if tag == "link" and a.get("rel") == "stylesheet" and a.get("href"):
            self.stylesheets.append(a["href"])
            self.stylesheet_tags.append(a)

    def handle_data(self, data):
        if self._in_inline_script:
            self._inline_script_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_inline_script:
            self._in_inline_script = False
            self.inline_js = "".join(self._inline_script_parts)


def _load_page():
    with open(HTML_PATH, encoding="utf-8") as fh:
        html = fh.read()
    parser = _PageParser()
    parser.feed(html)
    parser.close()
    inline_js = getattr(parser, "inline_js", "")
    return html, parser, inline_js


class TestDashboardStructure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html, cls.parser, cls.inline_js = _load_page()

    def test_required_ids_exist_and_are_unique(self):
        counts = {}
        for i in self.parser.ids:
            counts[i] = counts.get(i, 0) + 1
        missing = sorted(REQUIRED_IDS - set(counts))
        duplicates = sorted(k for k, v in counts.items() if v > 1)
        self.assertEqual(missing, [], f"missing element ids: {missing}")
        self.assertEqual(duplicates, [], f"duplicate element ids: {duplicates}")

    def test_core_sections_and_controls_are_present(self):
        for text in (
            "Malaysia Live Flood Map",
            "River Gauges (JPS)",
            "Wind &amp; Rain (Open-Meteo)",
            "MET Malaysia Warnings",
            "Data Source &amp; Freshness",
            "ARUS Basin Context",
        ):
            self.assertIn(text, self.html)

    def test_leaflet_and_scripts_are_pinned_and_inline_js_is_complete(self):
        self.assertTrue(any("leaflet@1.9.4" in s for s in self.parser.scripts))
        self.assertTrue(any("leaflet@1.9.4" in s for s in self.parser.stylesheets))
        for token in ("fetchGauges", "fetchWarnings", "fetchHourlyRain", "renderGauges",
                      "setBasemap", "refreshAll();", "data/latest.json",
                      "/climaterisk", "data/selangor-flood-prone.geojson",
                      "function esc(", "function indOf(",
                      "function fetchArus(", "function normalizeArus(",
                      "https://arus.mata.ngo/api/v1/context"):
            self.assertIn(token, self.inline_js, f"inline JS missing {token!r}")

    def test_external_assets_have_sri_and_csp_is_declared(self):
        leaflet_js = next(
            s for s in self.parser.script_tags
            if "leaflet@1.9.4" in (s.get("src") or "")
        )
        leaflet_css = next(
            s for s in self.parser.stylesheet_tags
            if "leaflet@1.9.4" in (s.get("href") or "")
        )
        for tag in (leaflet_js, leaflet_css):
            self.assertTrue((tag.get("integrity") or "").startswith("sha256-"))
            self.assertIn("crossorigin", tag)
        csp = next(
            (m.get("content") or "") for m in self.parser.metas
            if (m.get("http-equiv") or "").lower() == "content-security-policy"
        )
        for directive in ("default-src 'self'", "script-src", "object-src 'none'",
                          "base-uri 'self'", "form-action 'none'"):
            self.assertIn(directive, csp)

    def test_indicator_is_sanitised_and_values_are_escaped_in_html(self):
        self.assertIn("class=\"gauge ${ind}\"", self.html)
        self.assertNotIn("class=\"gauge ${g.water_level_indicator", self.html)
        self.assertIn("esc(g.water_level_current)", self.html)
        self.assertIn("esc(r.distance_km)", self.html)

    def test_mobile_layout_regressions_are_fixed(self):
        self.assertIn("viewport-fit=cover", self.html)
        self.assertIn("100dvh", self.html)
        self.assertNotIn("calc(100vh - 92px)", self.html)
        # Mobile settings sheet replaces the overflowing inline control bar.
        self.assertIn('id="settingsBtn"', self.html)
        self.assertIn('aria-controls="settingsPanel"', self.html)
        self.assertIn("body.settings-open .settings-panel", self.html)
        # Phone header: one row, icon-only buttons, compact legend, hidden explainer.
        for rule in (
            ".topbar-inner{padding:calc(6px + env(safe-area-inset-top)) 10px 6px;gap:6px;flex-wrap:nowrap}",
            ".tb-stats{margin-left:auto;flex:0 1 auto;flex-wrap:nowrap;justify-content:flex-end;gap:6px;min-width:0}",
            ".tb-stats .btn{width:44px;min-width:44px;height:44px;min-height:44px;padding:0;gap:0;font-size:.9rem}",
            ".tb-stats .btn-label{display:none}",
            ".legend-bar{padding:4px 10px 6px;gap:4px 8px;font-size:.62rem}",
            ".legend-extra,.legend-long{display:none}",
            ".disclaimer{font-size:.62rem}",
            "  .phone-count{display:none}",
            ".legend-items .legend-layer{display:none}",
        ):
            self.assertIn(rule, self.html, f"missing compact mobile header rule: {rule!r}")
        self.assertNotIn(".tb-stats .btn-label{display:inline}", self.html)
        # Touch-friendly sizes, single scrolling pane, and wrapping text.
        self.assertIn("min-height:44px", self.html)
        self.assertIn("font-size:16px", self.html)
        self.assertIn("overflow-wrap:anywhere", self.html)
        self.assertIn("  .gauge-list,.warn-list{max-height:none;overflow:visible}", self.html)
        # Mobile topbar/landscape/touch targets and modal settings semantics.
        self.assertIn("@media(max-width:420px)", self.html)
        self.assertIn("orientation:landscape", self.html)
        self.assertIn("leaflet-control-zoom a{width:44px", self.html)
        self.assertIn('role="dialog" aria-label="Map settings"', self.html)
        self.assertIn("document.body.classList.contains('settings-open')", self.html)
        # Gauge cards are real buttons for keyboard/touch accessibility.
        self.assertIn('<button type="button" class="gauge ${ind}"', self.html)
        self.assertNotIn('<div class="gauge ${ind}"', self.html)

    def test_mobile_page_scroll_rules_are_present(self):
        # On narrow screens the whole page must scroll, not only the side panel.
        for rule in (
            "html{height:auto;overflow-x:hidden}",
            "body{height:auto;min-height:100vh;min-height:100dvh;overflow:visible}",
            ".app{grid-template-columns:1fr;grid-template-rows:minmax(220px,42vh) auto;"
            "grid-template-rows:minmax(220px,42dvh) auto;height:auto;flex:1 0 auto;"
            "min-height:0;overflow:visible}",
            ".side{max-height:none;min-height:0;overflow:visible;",
            ".local-card{position:static}",
        ):
            self.assertIn(rule, self.html, f"missing mobile scroll rule: {rule!r}")
        # Short landscape keeps an auto second row so the page can still scroll.
        self.assertIn(
            ".app{grid-template-rows:45vh minmax(320px,auto);"
            "grid-template-rows:45dvh minmax(320px,auto)}",
            self.html,
        )
        # The mobile header scrolls away and the map lets swipes scroll the page
        # until the user taps the overlay to use the map.
        self.assertIn(".topbar{position:static;backdrop-filter:none;background:var(--bg)}", self.html)
        self.assertIn(".map-unlock{display:flex;position:absolute;inset:0;z-index:900;", self.html)
        self.assertIn(".map-wrap.map-active .map-unlock{display:none}", self.html)
        self.assertIn(".map-wrap.map-active .map-lock{display:inline-flex;", self.html)
        for token in (
            "if(!map.scrollWheelZoom) return;",
            "scrollWheelZoom:{disable(){},enable(){}}",
            "map.scrollWheelZoom.disable();",
            "map.scrollWheelZoom.enable();",
            "classList.add('map-active')",
            "if(mapUnlock) mapUnlock.addEventListener('click'",
            "function lockMap(){ if(mapWrap) mapWrap.classList.remove('map-active'); }",
            "if(mapLock) mapLock.addEventListener('click', lockMap);",
            "!mapWrap.contains(e.target)) lockMap();",
        ):
            self.assertIn(token, self.inline_js, f"inline JS missing mobile map scroll rule: {token!r}")

    def test_unknown_and_stale_gauge_rules_are_present(self):
        # Stale readings and feed errors must render as UNKNOWN, never as a severity.
        for token in (
            "const STALE_READING_MS = 24*3600*1000;",
            "function flagStaleReadings(list){",
            "g.reading_stale = !Number.isFinite(newest) || !Number.isFinite(t) || (newest - t) > STALE_READING_MS;",
            "if(g && g.reading_stale) return 'UNKNOWN';",
            "return (Object.prototype.hasOwnProperty.call(IND_COLOR,v) && v!=='UNKNOWN') ? v : 'UNKNOWN';",
            "if(v==='ERROR') return 'UNKNOWN';",
            "gauges=flagStaleReadings(d.map(normalizeGauge));",
            "gauges=flagStaleReadings(c.d);",
            "gauges=flagStaleReadings(cg.d);",
            "gauges.forEach(g=>counts[indOf(g)]++);",
            "if(indOf(g)!=='NORMAL') return false;",
            "Unknown or stale readings \u2014 not current",
            "Stale reading \u2014 not current conditions",
        ):
            self.assertIn(token, self.inline_js, f"inline JS missing stale/unknown rule: {token!r}")
        # Counts must use indOf(), not the raw indicator from the feed.
        self.assertNotIn("counts[g.water_level_indicator", self.inline_js)

    def test_overhaul_controls_are_wired_and_accessible(self):
        # Previously dead controls now have listeners and state handlers.
        for token in (
            "function updateAutoChip(",
            "function renderFreshPop(",
            "function setFreshOpen(",
            "function renderGaugeLayer(",
            "function syncStatButtons(",
            "function refreshNearResults(",
            "function applyHashFromLocation(",
            "function clearSearch(",
            "function openFirstResult(",
            "function proxyError(",
            "$('statusPill').addEventListener('click'",
            "$('freshPop').addEventListener('click'",
            "resetViewBtn.addEventListener('click'",
            "window.addEventListener('popstate',applyHashFromLocation)",
            "window.addEventListener('hashchange',applyHashFromLocation)",
            "if(pendingLocate && gauges.length){ pendingLocate=false; locateMe(); }",
        ):
            self.assertIn(token, self.inline_js, f"inline JS missing wiring: {token!r}")
        # Header freshness popover and stat-tile filters are real, labelled controls.
        self.assertIn('aria-controls="freshPop"', self.html)
        self.assertIn('id="freshPop" role="dialog" aria-label="Data freshness details"', self.html)
        self.assertIn('aria-expanded="false"', self.html)
        self.assertIn('class="stat normal" data-filter="NORMAL" aria-pressed="false"', self.html)
        self.assertIn('class="stat danger" data-filter="DANGER" aria-pressed="false"', self.html)
        self.assertIn("aria-pressed", self.inline_js)
        # Headings skip from h1 to h2 (no h3), and decorative icons are not emoji.
        self.assertNotIn("<h3", self.html)
        self.assertNotIn("📍", self.html)
        self.assertNotIn("📊", self.html)
        self.assertIn("prefers-reduced-motion", self.html)
        self.assertIn("min-height:44px", self.html)
        # Search/filter state, history, climate race, ARUS/source summaries and dates.
        for token in (
            "gaugeFilter",
            "switchingGauge",
            "climateReq",
            "tbDateMain",
            "tbDateAge",
            "dataSourceSummary",
            "windUpdatedAt",
            "nearCancel",
            "clearTimeout(annTimer)",
            "history.pushState",
            "history.replaceState",
        ):
            self.assertIn(token, self.inline_js, f"inline JS missing state token: {token!r}")

    def test_dates_status_pill_and_optional_layers_handle_failure(self):
        # JPS proxy uses DD/MM/YYYY; snapshot uses ISO. Both must parse and sort numerically.
        self.assertIn("function normDateTime(", self.inline_js)
        self.assertIn("function mytNaive(", self.inline_js)
        self.assertIn("Number.isFinite(x.t)).sort((a,b)=>a.t-b.t)", self.inline_js)
        # Cached gauges keep their source instead of being mislabeled historical.
        self.assertIn("source:gaugeSource", self.inline_js)
        self.assertIn("Cached gauge snapshot", self.inline_js)
        # Hosted pages skip the default loopback proxy; fetches always have timeouts.
        self.assertIn("function effectiveProxyUrl(", self.inline_js)
        self.assertIn("HOSTED_PAGE", self.inline_js)
        self.assertIn("fetchTimeout(15000)", self.inline_js)
        # Cached ARUS age is recalculated at render time; caches are shape-checked.
        self.assertIn("const ageSeconds=Number.isFinite(cycleMs)", self.inline_js)
        self.assertIn("Array.isArray(carus.d.ensemble)", self.inline_js)

    def test_arus_context_is_optional_live_and_escaped(self):
        self.assertIn('fetchTimeout(8000)', self.inline_js)
        self.assertIn("esc(w.summary)", self.inline_js)
        self.assertIn("esc(w.agency)", self.inline_js)
        self.assertIn("spatial_rain_grid.hourly_mm", self.inline_js)
        self.assertIn("data/arus-context.json", self.inline_js)
        self.assertIn("https://arus.mata.ngo/api/v1/context", self.inline_js)
        self.assertIn("else $('arusCard').hidden=true", self.inline_js)
        self.assertIn("lsSet('arus'", self.inline_js)

    def test_data_sources_dashboard_link_points_to_readme_section(self):
        matches = [a for a in self.parser.links if a.get("href") == DATA_SOURCES_URL]
        self.assertEqual(len(matches), 1, "expected exactly one data-sources README link")
        link = matches[0]
        self.assertEqual(link.get("target"), "_blank")
        self.assertIn("noopener", (link.get("rel") or "").split())

        with open(README_PATH, encoding="utf-8") as fh:
            readme = fh.read()
        self.assertRegex(readme, r"(?m)^## Data sources and freshness\s*$")

    def test_relative_assets_referenced_by_page_exist(self):
        # Local scripts/stylesheets/images in flood.html must exist on disk.
        html = self.html
        for attr, value in re.findall(r'\b(src|href)="([^"]+)"', html):
            if value.startswith(("http://", "https://", "data:", "#", "mailto:")):
                continue
            self.assertTrue(
                os.path.isfile(os.path.join(ROOT, value)),
                f"missing local asset referenced by {attr}: {value}",
            )
        self.assertIn("data/latest.json", html + self.inline_js)


class TestHostedSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(SNAPSHOT_PATH, encoding="utf-8") as fh:
            cls.rows = json.load(fh)

    def test_snapshot_is_non_empty_list_of_dicts(self):
        self.assertIsInstance(self.rows, list)
        self.assertGreater(len(self.rows), 0)
        self.assertTrue(all(isinstance(r, dict) for r in self.rows))

    def test_snapshot_rows_have_fields_needed_by_page(self):
        sample = self.rows[:50]
        for row in sample:
            missing = SNAPSHOT_FIELDS - set(row)
            self.assertEqual(missing, set(), f"row missing fields: {missing}")
            lat, lon = row.get("latitude"), row.get("longitude")
            self.assertIsInstance(lat, (int, float))
            self.assertIsInstance(lon, (int, float))
            self.assertTrue(-90 <= lat <= 90)
            self.assertTrue(-180 <= lon <= 180)

    def test_snapshot_contains_river_gauges_and_rain_stations(self):
        def has_level(r):
            v = r.get("clean_water_level")
            return r.get("latitude") is not None and isinstance(v, (int, float))

        rain_pool = [
            r for r in self.rows
            if isinstance(r.get("latitude"), (int, float))
            and "RF" in (r.get("station_type") or "")
            and (r.get("cum_daily") is not None or r.get("cum_hourly") is not None)
        ]
        self.assertTrue(any(has_level(r) for r in self.rows), "no usable river gauge rows")
        self.assertGreater(len(rain_pool), 0, "no rain-station pool rows for matching")


class TestFloodProneSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(CLIMATE_PATH, encoding="utf-8") as fh:
            cls.data = json.load(fh)

    def test_snapshot_is_non_empty_feature_collection(self):
        self.assertIsInstance(self.data, dict)
        self.assertEqual(self.data.get("type"), "FeatureCollection")
        self.assertIsInstance(self.data.get("features"), list)
        self.assertGreater(len(self.data["features"]), 0)

    def test_features_have_point_coordinates_and_popup_fields(self):
        for feature in self.data["features"]:
            coords = feature["geometry"]["coordinates"]
            self.assertEqual(len(coords), 2)
            lon, lat = coords
            self.assertTrue(100 < lon < 103, lon)
            self.assertTrue(2 < lat < 4, lat)
            props = feature["properties"]
            for key in ("original_location", "district", "category",
                        "geocode_confidence", "geocode_notes"):
                self.assertIn(key, props)


class TestArusSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ARUS_PATH, encoding="utf-8") as fh:
            cls.data = json.load(fh)

    def test_snapshot_has_basin_freshness_and_outlook(self):
        self.assertIsInstance(self.data, dict)
        self.assertEqual(self.data.get("basin_id"), "sungai-langat")
        self.assertTrue(self.data.get("cycle_iso"))
        self.assertTrue(self.data.get("fetched_at", "").endswith("Z"))
        days = self.data.get("ensemble_15d", {}).get("days", [])
        self.assertGreater(len(days), 0)
        for day in days:
            for key in ("day_iso", "p10_mm", "p50_mm", "p90_mm"):
                self.assertIn(key, day)
        self.assertIsInstance(self.data.get("hourly_tide_m"), list)
        self.assertGreater(len(self.data["hourly_tide_m"]), 0)

    def test_snapshot_is_compact(self):
        self.assertLess(os.path.getsize(ARUS_PATH), 100_000)
        grid = self.data.get("spatial_rain_grid", {})
        self.assertNotIn("hourly_mm", grid)
        self.assertIn("max_mm", grid)


class TestStaticServingSmoke(unittest.TestCase):
    """Serve the repo like GitHub Pages and fetch the page and its snapshot."""

    @classmethod
    def setUpClass(cls):
        class QuietHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args, **kwargs):
                pass

        handler = functools.partial(QuietHandler, directory=ROOT)
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def _get(self, path):
        with urllib.request.urlopen(self.base + path, timeout=10) as resp:
            return resp.status, resp.read()

    def test_dashboard_page_is_served(self):
        status, body = self._get("/flood.html")
        self.assertEqual(status, 200)
        self.assertIn(b"Malaysia Live Flood Map", body)
        self.assertIn(DATA_SOURCES_URL.encode(), body)

    def test_snapshot_is_served_as_json_array(self):
        status, body = self._get("/data/latest.json")
        self.assertEqual(status, 200)
        self.assertIsInstance(json.loads(body.decode("utf-8")), list)

    def test_flood_prone_snapshot_is_served_as_geojson(self):
        status, body = self._get("/data/selangor-flood-prone.geojson")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data.get("type"), "FeatureCollection")
        self.assertGreater(len(data.get("features", [])), 0)

    def test_arus_snapshot_is_served_as_json(self):
        status, body = self._get("/data/arus-context.json")
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data.get("basin_id"), "sungai-langat")


if __name__ == "__main__":
    unittest.main()
