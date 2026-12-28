#!/usr/bin/env python3
"""Fetch the public ARUS basin context API, trim it to compact screening fields,
and write data/arus-context.json. Run hourly by GitHub Actions so the hosted
(GitHub Pages) dashboard can show the optional ARUS card without a local proxy
(the upstream API currently sends no CORS header for browser fetch).

Usage: python scripts/update_arus.py
"""
import datetime
import json
import math
import os
import sys
import urllib.request

SRC = "https://arus.mata.ngo/api/v1/context"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "arus-context.json")
HEADERS = {"User-Agent": "Mozilla/5.0 (malaysia-flood-map snapshot)", "Accept": "application/json"}


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return v if math.isfinite(v) else None


def _rain_grid_stats(sg):
    """Flatten hourly_mm defensively and return {nx, ny, max_mm, mean_mm}."""
    if not isinstance(sg, dict):
        return None
    summary = {
        "nx": int(_num(sg.get("nx")) or 0),
        "ny": int(_num(sg.get("ny")) or 0),
    }
    vals = []
    stack = [sg.get("hourly_mm")] if sg.get("hourly_mm") is not None else []
    visited = 0
    while stack and visited < 20000:
        v = stack.pop()
        visited += 1
        if isinstance(v, list):
            stack.extend(v)
            continue
        n = _num(v)
        if n is not None and 0 <= n < 1000:
            vals.append(n)
    if vals:
        summary["max_mm"] = round(max(vals), 2)
        summary["mean_mm"] = round(sum(vals) / len(vals), 3)
    return summary


def trim_context(payload):
    """Validate a /api/v1/context response and return a compact snapshot."""
    if not isinstance(payload, dict):
        raise ValueError("ARUS payload is not an object")
    ctx = payload.get("context")
    if not isinstance(ctx, dict):
        raise ValueError("ARUS payload has no context object")
    basin = ctx.get("basin_id")
    if not isinstance(basin, str) or not basin.strip():
        raise ValueError("ARUS context missing basin_id")

    out = {
        "schema_version": 1,
        "fetched_at": datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z"),
        "basin_id": basin.strip()[:80],
        "is_stale": bool(ctx.get("is_stale")),
    }
    for key in ("cycle_iso", "valid_until_iso"):
        v = ctx.get(key)
        if isinstance(v, str) and v.strip():
            out[key] = v.strip()[:64]

    antecedent = _num(ctx.get("antecedent_rain_mm"))
    if antecedent is not None:
        out["antecedent_rain_mm"] = round(antecedent, 3)

    bounds = ctx.get("wgs84_bounds")
    if isinstance(bounds, list) and len(bounds) >= 4:
        nums = [_num(x) for x in bounds[:4]]
        if all(x is not None for x in nums):
            out["wgs84_bounds"] = nums

    observed = ctx.get("observed_gauges")
    if isinstance(observed, list):
        out["observed_count"] = len(observed)
    else:
        count = _num(ctx.get("observed_count"))
        if count is not None:
            out["observed_count"] = max(0, int(count))

    ens = ctx.get("ensemble_15d")
    if isinstance(ens, dict) and isinstance(ens.get("days"), list):
        days = []
        for d in ens["days"][:15]:
            if not isinstance(d, dict):
                continue
            day = d.get("day_iso")
            if not isinstance(day, str) or len(day) < 10:
                continue
            row = {"day_iso": day[:10]}
            has_num = False
            for key in ("p10_mm", "p50_mm", "p90_mm"):
                n = _num(d.get(key))
                if n is not None:
                    row[key] = round(n, 2)
                    has_num = True
            if has_num:
                days.append(row)
        out["ensemble_15d"] = {
            "model": str(ens.get("model") or "")[:60],
            "members": int(_num(ens.get("members")) or 0),
            "days": days,
        }

    tide = ctx.get("hourly_tide_m")
    if isinstance(tide, list):
        vals = [_num(x) for x in tide[-168:]]
        vals = [x for x in vals if x is not None]
        if vals:
            out["hourly_tide_m"] = [round(x, 3) for x in vals]

    grid = _rain_grid_stats(ctx.get("spatial_rain_grid"))
    if grid is not None:
        out["spatial_rain_grid"] = grid

    raw_warnings = ctx.get("warnings")
    warnings = []
    if isinstance(raw_warnings, list):
        for w in raw_warnings[:5]:
            if not isinstance(w, dict):
                continue
            summary = w.get("summary")
            if not isinstance(summary, str) or not summary.strip():
                continue
            issued = w.get("issued_iso") or w.get("issued") or None
            warnings.append({
                "agency": str(w.get("agency") or "ARUS")[:60],
                "level": str(w.get("level") or "Warning")[:30],
                "summary": summary.strip()[:320],
                "issued_iso": str(issued)[:64] if issued else None,
            })
    out["warnings"] = warnings

    has_outlook = bool(out.get("ensemble_15d", {}).get("days"))
    has_grid = out.get("spatial_rain_grid", {}).get("max_mm") is not None
    if not (has_outlook or out.get("hourly_tide_m") or warnings or has_grid):
        raise ValueError("ARUS context has no usable outlook, tide, rain or warnings")
    return out


def fetch_context():
    req = urllib.request.Request(SRC, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode("utf-8")
    return trim_context(json.loads(raw))


def main():
    data = fetch_context()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print("wrote ARUS context snapshot for %s to %s" % (data["basin_id"], OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
