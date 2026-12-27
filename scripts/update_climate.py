#!/usr/bin/env python3
"""Fetch the Selangor flood-prone points GeoJSON, validate it, and write
data/selangor-flood-prone.geojson. Run hourly by GitHub Actions so the hosted
(GitHub Pages) copy of the map can show the optional climate layer without a
local proxy (and without relying on the upstream site's missing CORS header).

Usage: python scripts/update_climate.py
"""
import json, math, os, sys, urllib.request

SRC = "https://climaterisk.analitik.my/data/selangor-flood-2026-v2/points.geojson"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "selangor-flood-prone.geojson")
HEADERS = {"User-Agent": "Mozilla/5.0", "Referer": "https://climaterisk.analitik.my/"}


def validate_geojson(data):
    """Require a non-empty FeatureCollection with Point geometries."""
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        raise ValueError("not a GeoJSON FeatureCollection")
    features = data.get("features")
    if not isinstance(features, list) or not features:
        raise ValueError("GeoJSON has no features")
    def is_coord(v):
        return (isinstance(v, (int, float)) and not isinstance(v, bool)
                and math.isfinite(v))

    for feature in features:
        geom = feature.get("geometry") if isinstance(feature, dict) else None
        coords = geom.get("coordinates") if isinstance(geom, dict) else None
        if not isinstance(coords, list) or len(coords) < 2:
            raise ValueError("feature without numeric point coordinates")
        lon, lat = coords[0], coords[1]
        if not (is_coord(lon) and is_coord(lat)
                and -180 <= lon <= 180 and -90 <= lat <= 90):
            raise ValueError("feature with invalid point coordinates")
    return data


def fetch_geojson():
    req = urllib.request.Request(SRC, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode("utf-8")
    return validate_geojson(json.loads(raw))


def main():
    data = fetch_geojson()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print("wrote %d flood-prone points to %s" % (len(data["features"]), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
