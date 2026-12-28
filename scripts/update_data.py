#!/usr/bin/env python3
"""Fetch Public Infobanjir latestreadings.json, trim it to the fields flood.html
needs, and write data/latest.json (compact, numeric). Run hourly by GitHub Actions
so the hosted (GitHub Pages) copy of the map has live data without a local proxy.

Usage: python scripts/update_data.py
"""
import json, math, os, sys, time, urllib.request

SRC = "https://publicinfobanjir.water.gov.my/wp-content/themes/enlighten/data/latestreadings.json"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "latest.json")
FIELDS = ["station_id", "station_name", "district", "state", "station_type",
          "latitude", "longitude", "main_basin", "sub_basin",
          "clean_water_level", "wl_severity_level", "normal", "alert", "warning",
          "danger", "trend", "wl_diff", "wl_date_time",
          "cum_hourly", "cum_daily", "rf_3hr", "rf_date_time"]
NUMERIC = {"latitude", "longitude", "clean_water_level", "normal", "alert",
           "warning", "danger", "wl_diff", "cum_hourly", "cum_daily", "rf_3hr"}


def num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(x) or x == -9999:
        return None
    return round(x, 4)


def validate_rows(rows):
    """Reject a malformed or empty upstream payload instead of committing it."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("upstream latestreadings is empty or not a list")
    return rows


def trim_rows(rows):
    """Keep only stations with coordinates and the FIELDS the page needs,
    converting numeric strings to floats (upstream -9999 sentinel -> None)."""
    out = []
    for r in rows:
        if not isinstance(r, dict) or not r.get("latitude") or not r.get("longitude"):
            continue
        row = {}
        for f in FIELDS:
            row[f] = num(r.get(f)) if f in NUMERIC else (r.get(f) or None)
        out.append(row)
    return out


def fetch_raw(retries=3):
    """Fetch the upstream JSON with small retries for transient network/HTTP errors."""
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(SRC, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            last = e
            if attempt + 1 < retries:
                time.sleep(2 * (attempt + 1))
    raise last


def main():
    raw = fetch_raw()
    out = trim_rows(validate_rows(json.loads(raw)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, separators=(",", ":"), ensure_ascii=False)
    print("wrote %d stations to %s" % (len(out), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
