#!/usr/bin/env python3
"""Tiny CORS proxy that scrapes live JPS river-level tables from Public InfoBanjir.

Run:  python jps_proxy.py   (listens on 127.0.0.1:8899)
Then open flood.html and it will read from http://127.0.0.1:8899/jps automatically.
"""
import http.server, json, time, urllib.request, re, threading, math, difflib
from concurrent.futures import ThreadPoolExecutor, as_completed

HOST = "127.0.0.1"
PORT = 8899
CACHE_TTL = 300  # 5 minutes

STATES = [
    ("PLS", "Perlis"), ("KDH", "Kedah"), ("PNG", "Pulau Pinang"),
    ("PRK", "Perak"), ("SEL", "Selangor"), ("WLH", "Wilayah Persekutuan Kuala Lumpur"),
    ("PTJ", "Wilayah Persekutuan Putrajaya"), ("NSN", "Negeri Sembilan"),
    ("MLK", "Melaka"), ("JHR", "Johor"), ("PHG", "Pahang"),
    ("TRG", "Terengganu"), ("KEL", "Kelantan"), ("SRK", "Sarawak"),
    ("SAB", "Sabah"), ("WLP", "Wilayah Persekutuan Labuan"),
]

BASE = "https://publicinfobanjir.water.gov.my/index.php/aras-air/data-paras-air/aras-air-data/"
URL_TPL = BASE + "?state={code}&district=ALL&station=ALL&lang=en"

_cache = {"t": 0, "data": None}
_climate_cache = {"t": 0, "data": None}
_climate_lock = threading.Lock()
_climate_refresh_lock = threading.Lock()
_lock = threading.Lock()
_refresh_lock = threading.Lock()


def _norm_name(s):
    s = (s or "").lower()
    s = re.sub(r"\([^)]*\)", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def fetch_feed_rows():
    """data.gov.my flood-warning rows (stale but has coords). Fetched once: a second
    immediate request tends to be rate-limited (HTTP 429)."""
    for attempt in range(3):
        try:
            req = urllib.request.urlopen("https://api.data.gov.my/flood-warning/?limit=10000", timeout=20)
            data = json.loads(req.read().decode("utf-8"))
            return data if isinstance(data, list) else (data.get("data") or [])
        except Exception as e:
            print("feed fetch failed (attempt %d): %s" % (attempt + 1, e))
            time.sleep(2 * (attempt + 1))
    return []


FEED_ROWS = fetch_feed_rows()


def fetch_coords(rows):
    """Build station-name -> (lat, lon) from the feed rows."""
    mapping = {}
    for r in rows:
        name = _norm_name(r.get("station_name"))
        lat = r.get("latitude"); lon = r.get("longitude")
        if name and lat is not None and lon is not None and name not in mapping:
            mapping[name] = (lat, lon)
    return mapping


COORDS = fetch_coords(FEED_ROWS)


def _id_core(s):
    return re.sub(r"[^0-9]", "", s or "").lstrip("0")


LATEST_URL = "https://publicinfobanjir.water.gov.my/wp-content/themes/enlighten/data/latestreadings.json"


def _f(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    # -9999 sentinel = no data; reject NaN/Infinity so JSON stays valid
    return x if math.isfinite(x) and x >= 0 else None


def fetch_latest_entries():
    """Live Public Infobanjir readings.json: ~2700 stations WITH coords, incl. hourly rain
    (cum_hourly) and daily rain (cum_daily). Far better rain-station coverage than the
    data.gov.my feed, so it is the primary coordinate source; feed is the fallback."""
    entries = []
    for attempt in range(2):
        try:
            req = urllib.request.Request(LATEST_URL, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
            for r in json.loads(raw):
                lat, lon = _f(r.get("latitude")), _f(r.get("longitude"))
                if lat is None or lon is None:
                    continue
                entries.append({
                    "station_id": r.get("station_id"), "station_name": r.get("station_name"),
                    "state": (r.get("state") or "").upper(), "latitude": lat, "longitude": lon,
                    "station_type": r.get("station_type") or "",
                    "cum_hourly": _f(r.get("cum_hourly")), "cum_daily": _f(r.get("cum_daily")),
                    "rf_date_time": r.get("rf_date_time"), "source": "latestreadings",
                })
            return entries
        except Exception as e:
            print("latestreadings fetch failed (attempt %d): %s" % (attempt + 1, e))
            time.sleep(2)
    return entries


LATEST_ENTRIES = fetch_latest_entries()


def fetch_rain_coords(rows):
    """Rain-capable stations keyed for matching: latestreadings first, data.gov.my feed as fallback."""
    by_name, by_id, by_state = {}, {}, {}

    def add(entry):
        name = _norm_name(entry["station_name"])
        if not name or name in by_name:
            return
        by_name[name] = entry
        if _id_core(entry["station_id"]):
            by_id.setdefault(_id_core(entry["station_id"]), entry)
        by_state.setdefault(entry["state"], []).append((name, entry))

    for e in LATEST_ENTRIES:
        if "RF" in e["station_type"]:
            add(e)
    for r in rows:
        if "RF" not in (r.get("station_type") or ""):
            continue
        lat, lon = r.get("latitude"), r.get("longitude")
        if lat is None or lon is None:
            continue
        add({"station_id": r.get("station_id"), "station_name": r.get("station_name"),
             "state": (r.get("state") or "").upper(), "latitude": lat, "longitude": lon,
             "cum_hourly": None, "cum_daily": None, "rf_date_time": None, "source": "data.gov.my"})
    return by_name, by_id, by_state


RAIN_BY_NAME, RAIN_BY_ID, RAIN_BY_STATE = fetch_rain_coords(FEED_ROWS)
print("coords: latestreadings %d stations, rain pool %d (feed %d rows)" % (len(LATEST_ENTRIES), len(RAIN_BY_NAME), len(FEED_ROWS)))

# also let water-level gauges use latestreadings coords where the feed has none
for e in LATEST_ENTRIES:
    COORDS.setdefault(_norm_name(e["station_name"]), (e["latitude"], e["longitude"]))


def match_rain_station(station_id, station_name, state_name):
    """Find coords for a scraped rainfall station: exact name, then ID core, then fuzzy name in-state."""
    name = _norm_name(station_name)
    hit = RAIN_BY_NAME.get(name)
    if hit:
        return hit, "name"
    if _id_core(station_id):
        hit = RAIN_BY_ID.get(_id_core(station_id))
        if hit:
            return hit, "id"
    candidates = RAIN_BY_STATE.get((state_name or "").upper(), [])
    best, best_score = None, 0.85
    for cand_name, entry in candidates:
        score = difflib.SequenceMatcher(None, name, cand_name).ratio()
        if score > best_score:
            best, best_score = entry, score
    if best:
        return best, "fuzzy:%.2f" % best_score
    return None, None


def haversine_km(lat1, lon1, lat2, lon2):
    p = math.pi / 180.0
    a = (math.sin((lat2 - lat1) * p / 2) ** 2
         + math.cos(lat1 * p) * math.cos(lat2 * p) * math.sin((lon2 - lon1) * p / 2) ** 2)
    return 6371.0 * 2 * math.asin(min(1.0, math.sqrt(a)))


def parse_state(code, state_name):
    url = URL_TPL.format(code=code)
    html = urllib.request.urlopen(url, timeout=30).read().decode("utf-8", errors="replace")
    tables = re.findall(r"<table[^>]*>(.*?)</table>", html, re.S)
    out = []
    for t in tables:
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]
            if len(cells) < 12:
                continue
            if not cells[0].isdigit():
                continue
            # cells: No, Station ID, Name, District, Main Basin, Sub Basin, Last Updated, Level, Normal, Alert, Warning, Danger
            try:
                level = float(cells[7])
            except ValueError:
                continue
            thr = {}
            try:
                thr = {"normal": float(cells[8]), "alert": float(cells[9]),
                       "warning": float(cells[10]), "danger": float(cells[11])}
            except ValueError:
                thr = {}
            # derive indicator
            ind = "NORMAL"
            if thr:
                if level >= thr.get("danger", 9e9):
                    ind = "DANGER"
                elif level >= thr.get("warning", 9e9):
                    ind = "WARNING"
                elif level >= thr.get("alert", 9e9):
                    ind = "ALERT"
            name = cells[2]
            lat, lon = None, None
            c = COORDS.get(_norm_name(name))
            if c:
                lat, lon = c
            out.append({
                "station_id": cells[1],
                "station_name": name,
                "district": cells[3],
                "state": state_name,
                "main_basin": cells[4],
                "sub_basin": cells[5],
                "water_level_update_datetime": cells[6],
                "water_level_current": level,
                "water_level_normal_level": thr.get("normal"),
                "water_level_alert_level": thr.get("alert"),
                "water_level_warning_level": thr.get("warning"),
                "water_level_danger_level": thr.get("danger"),
                "water_level_indicator": ind,
                "water_level_trend": "",
                "water_level_increment": 0,
                "rainfall_latest_1hr": None,
                "rainfall_total_today": None,
                "latitude": lat,
                "longitude": lon,
            })
    return out


def parse_rainfall(code, state_name):
    """Scrape per-station daily rainfall from Public InfoBanjir for one state."""
    url = "https://publicinfobanjir.water.gov.my/wp-content/themes/shapely/agency/searchresultrainfall.php?state=%s&district=ALL&station=ALL&loginStatus=0&language=en" % code
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://publicinfobanjir.water.gov.my/hujan/data-hujan/?state=%s&lang=en" % code})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="replace")
    tables = re.findall(r"<table[^>]*>(.*?)</table>", html, re.S)
    out = []
    if not tables:
        return out
    cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tables[0], re.S)]
    # each station row has 13 cells: No, ID, Name, District, Date, 6 daily, today, info
    i = 0
    while i + 13 <= len(cells):
        chunk = cells[i:i+13]
        if chunk[0].isdigit():
            try:
                today = float(chunk[11])
            except (ValueError, IndexError):
                today = None
            daily = []
            for v in chunk[5:12]:
                try:
                    x = float(v)
                    daily.append(None if x == -9999 else x)  # -9999 = upstream no-data sentinel
                except ValueError:
                    daily.append(None)
            ref, how = match_rain_station(chunk[1], chunk[2], state_name)
            out.append({
                "station_id": chunk[1],
                "station_name": chunk[2],
                "district": chunk[3],
                "state": state_name,
                "rainfall_today": today,
                "rainfall_daily": daily,
                "rainfall_updated": chunk[4],
                "latitude": ref["latitude"] if ref else None,
                "longitude": ref["longitude"] if ref else None,
                "coord_match": how,
                "coord_source": ref.get("source") if ref else None,
                "rainfall_cum_hourly": ref.get("cum_hourly") if ref else None,
                "rainfall_rf_time": ref.get("rf_date_time") if ref else None,
            })
            i += 13
        else:
            i += 1
    return out


def scrape_all():
    all_rows = []
    rain_stations = []  # scraped rainfall stations that have coordinates
    rain_lists = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        wl_futures = {ex.submit(parse_state, code, name): (code, name) for code, name in STATES}
        rain_futures = {ex.submit(parse_rainfall, code, name): (code, name) for code, name in STATES}
        for fut in as_completed(wl_futures):
            code, name = wl_futures[fut]
            try:
                rows = fut.result()
                all_rows.extend(rows)
                print("scraped", code, name, len(rows))
            except Exception as e:
                print("scrape failed", code, name, e)
        for fut in as_completed(rain_futures):
            code, name = rain_futures[fut]
            try:
                rows = fut.result()
                for r in rows:
                    rain_lists.setdefault((name, r["district"]), []).append(r["rainfall_today"])
                    if r.get("latitude") is not None and r.get("rainfall_today") is not None:
                        rain_stations.append(r)
                print("rain", code, name, len(rows))
            except Exception as e:
                print("rain scrape failed", code, name, e)
    # fallback: district-average today rainfall, used only when no nearest station can be matched
    rain_map = {}
    for key, vals in rain_lists.items():
        vals = [v for v in vals if v is not None]
        if vals:
            rain_map[key] = round(sum(vals) / len(vals), 1)
    # attach rainfall to each gauge from its nearest rainfall station (observed, by distance)
    matched = 0
    for g in all_rows:
        g["nearest_rain_station"] = None
        g["rainfall_daily"] = None
        g["rainfall_updated"] = None
        if g.get("latitude") is not None and rain_stations:
            best, best_km = None, None
            for r in rain_stations:
                km = haversine_km(g["latitude"], g["longitude"], r["latitude"], r["longitude"])
                if best_km is None or km < best_km:
                    best, best_km = r, km
            if best is not None and best_km <= 100:  # cap: don't attach a far-away station's rain
                matched += 1
                g["rainfall_total_today"] = best["rainfall_today"]
                if best.get("rainfall_cum_hourly") is not None:
                    g["rainfall_latest_1hr"] = best["rainfall_cum_hourly"]
                    g["rainfall_1hr_time"] = best.get("rainfall_rf_time")
                g["rainfall_daily"] = best.get("rainfall_daily")
                g["rainfall_updated"] = best.get("rainfall_updated")
                g["nearest_rain_station"] = {
                    "station_id": best["station_id"],
                    "station_name": best["station_name"],
                    "district": best["district"],
                    "distance_km": round(best_km, 1),
                    "latitude": best["latitude"],
                    "longitude": best["longitude"],
                }
                continue
        key = (g["state"], g["district"])
        if key in rain_map:
            g["rainfall_total_today"] = rain_map[key]
    print("rain: %d stations with coords, %d/%d gauges matched to nearest" % (len(rain_stations), matched, len(all_rows)))
    return all_rows


def _cached(cache, lock):
    with lock:
        if cache["data"] is not None and (time.time() - cache["t"]) < CACHE_TTL:
            return cache["data"]
    return None


def get_data():
    cached = _cached(_cache, _lock)
    if cached is not None:
        return cached
    # Serialize refreshes so concurrent requests can't stampede upstream scrapes.
    with _refresh_lock:
        cached = _cached(_cache, _lock)
        if cached is not None:
            return cached
        data = scrape_all()
        with _lock:
            _cache["data"] = data
            _cache["t"] = time.time()
        return data

CLIMATE_URL = "https://climaterisk.analitik.my/data/selangor-flood-2026-v2/points.geojson"

def get_climate():
    cached = _cached(_climate_cache, _climate_lock)
    if cached is not None:
        return cached
    with _climate_refresh_lock:
        cached = _cached(_climate_cache, _climate_lock)
        if cached is not None:
            return cached
        req = urllib.request.Request(CLIMATE_URL, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://climaterisk.analitik.my/"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
        data = json.loads(raw)
        if not isinstance(data, dict) or not isinstance(data.get("features"), list):
            raise ValueError("upstream climate payload is not a FeatureCollection")
        with _climate_lock:
            _climate_cache["data"] = data
            _climate_cache["t"] = time.time()
        return data


class Handler(http.server.BaseHTTPRequestHandler):
    def _send_error_text(self, msg):
        # Never echo exception details (paths/URLs) to the browser.
        body = msg.encode("utf-8")
        self.send_response(500)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _send_ok(self, data, content_type):
        body = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/climaterisk":
            try:
                self._send_ok(get_climate(), "application/geo+json; charset=utf-8")
            except Exception as e:
                print("climate error:", e)
                self._send_error_text("upstream climate layer unavailable")
            return
        if path == "/jps":
            try:
                self._send_ok(get_data(), "application/json; charset=utf-8")
            except Exception as e:
                print("jps error:", e)
                self._send_error_text("upstream JPS feed unavailable")
            return
        body = b"not found"
        self.send_response(404)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("JPS proxy listening on http://%s:%d/jps" % (HOST, PORT))
    print("Scraping %d states from Public InfoBanjir..." % len(STATES))
    http.server.ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
