#!/usr/bin/env python3
"""Fetch the offline map data for a state pack. Runs in GitHub Actions (weekly
and on manual builds), not on every push. Writes into data/maps/:

  <state>-basemap.pmtiles   OpenStreetMap basemap (Protomaps build), zoom 0-12
  <state>-counties.geojson  County outlines (US Census cartographic boundaries)
  <state>-counties.json     County list: FIPS, name, SAME code, centroid
  <state>-poi.geojson       Hospitals, fire, police, airports, shelters, water

Usage: python scripts/fetch_map_data.py ia [--skip-basemap]
All sources are free and need no account. The pmtiles CLI must be on PATH
for the basemap step.
"""
from __future__ import annotations

import datetime as dt
import io
import json
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import shapefile  # pyshp

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "maps"
UA = {"User-Agent": "iowa-ready-build/1.0 (static site build)"}

STATES = {
    # code: (FIPS, ISO 3166-2, bbox west,south,east,north with a small margin)
    "ia": ("19", "US-IA", (-96.75, 40.30, -90.05, 43.60)),
}

POI_QUERIES = {
    "hospital": ['nwr["amenity"="hospital"]'],
    "fire": ['nwr["amenity"="fire_station"]'],
    "police": ['nwr["amenity"="police"]'],
    "airport": ['nwr["aeroway"="aerodrome"]["access"!="private"]["aerodrome:type"!="private"]'],
    "shelter": ['nwr["social_facility"="shelter"]', 'nwr["emergency"="assembly_point"]'],
    "water": ['nwr["amenity"="drinking_water"]', 'nwr["amenity"="water_point"]',
              'nwr["man_made"="water_tap"]["drinking_water"="yes"]'],
}


def get(url: str, data: bytes | None = None, timeout: int = 300) -> bytes:
    req = urllib.request.Request(url, data=data, headers=UA)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # network hiccups: retry with backoff
            if attempt == 3:
                raise
            print(f"  retry {url}: {e}")
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("unreachable")


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")


def rnd(coords, nd=4):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], nd), round(coords[1], nd)]
    return [rnd(c, nd) for c in coords]


# ------------------------------------------------------------------ counties
def fetch_counties(code: str) -> None:
    fips = STATES[code][0]
    url = None
    year = dt.date.today().year
    for y in range(year, year - 6, -1):  # newest published vintage
        candidate = f"https://www2.census.gov/geo/tiger/GENZ{y}/shp/cb_{y}_us_county_500k.zip"
        try:
            blob = get(candidate)
            url = candidate
            break
        except Exception:
            continue
    if not url:
        raise RuntimeError("no Census county file found")
    print(f"counties: {url}")
    z = zipfile.ZipFile(io.BytesIO(blob))
    base = [n[:-4] for n in z.namelist() if n.endswith(".shp")][0]
    r = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")),
                         shx=io.BytesIO(z.read(base + ".shx")))
    fields = [f[0] for f in r.fields[1:]]
    features, counties = [], []
    for sr in r.iterShapeRecords():
        rec = dict(zip(fields, sr.record))
        if rec["STATEFP"] != fips:
            continue
        geom = sr.shape.__geo_interface__
        geom = {"type": geom["type"], "coordinates": rnd(geom["coordinates"])}
        geoid = rec["GEOID"]
        name = rec["NAME"]
        xs = [p[0] for p in sr.shape.points]
        ys = [p[1] for p in sr.shape.points]
        center = [round((min(xs) + max(xs)) / 2, 4), round((min(ys) + max(ys)) / 2, 4)]
        features.append({"type": "Feature", "properties": {"name": name, "fips": geoid}, "geometry": geom})
        counties.append({"name": name, "fips": geoid, "same": "0" + geoid, "center": center})
    counties.sort(key=lambda c: c["name"])
    write_json(OUT / f"{code}-counties.geojson", {"type": "FeatureCollection", "features": features})
    write_json(OUT / f"{code}-counties.json", {"source": url, "fetched": dt.date.today().isoformat(),
                                               "counties": counties})
    print(f"  {len(counties)} counties")


# ------------------------------------------------------------------ POIs
def fetch_pois(code: str) -> None:
    iso = STATES[code][1]
    parts = []
    for kind, qs in POI_QUERIES.items():
        for q in qs:
            parts.append(f'{q}(area.s);')
    query = f'[out:json][timeout:180];area["ISO3166-2"="{iso}"]->.s;({"".join(parts)});out center tags;'
    blob = get("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": query}).encode())
    elements = json.loads(blob)["elements"]
    features, seen = [], set()
    for el in elements:
        tags = el.get("tags", {})
        kind = classify(tags)
        if not kind:
            continue
        if el["type"] == "node":
            lon, lat = el["lon"], el["lat"]
        elif "center" in el:
            lon, lat = el["center"]["lon"], el["center"]["lat"]
        else:
            continue
        key = (kind, round(lon, 3), round(lat, 3))
        if key in seen:
            continue
        seen.add(key)
        props = {"kind": kind, "name": tags.get("name") or default_name(kind)}
        addr = " ".join(x for x in [tags.get("addr:housenumber"), tags.get("addr:street")] if x)
        city = tags.get("addr:city")
        if addr or city:
            props["addr"] = ", ".join(x for x in [addr, city] if x)
        if tags.get("phone") or tags.get("contact:phone"):
            props["phone"] = tags.get("phone") or tags.get("contact:phone")
        if kind == "hospital" and tags.get("emergency") in ("yes", "no"):
            props["er"] = tags["emergency"]
        if kind == "airport":
            ref = tags.get("faa") or tags.get("iata") or tags.get("icao") or tags.get("ref")
            if ref:
                props["ref"] = ref
        features.append({"type": "Feature", "properties": props,
                         "geometry": {"type": "Point", "coordinates": [round(lon, 5), round(lat, 5)]}})
    features.sort(key=lambda f: (f["properties"]["kind"], f["properties"]["name"]))
    write_json(OUT / f"{code}-poi.geojson", {"type": "FeatureCollection",
                                             "fetched": dt.date.today().isoformat(), "features": features})
    counts = {}
    for f in features:
        counts[f["properties"]["kind"]] = counts.get(f["properties"]["kind"], 0) + 1
    print(f"POIs: {counts}")


def classify(t: dict) -> str | None:
    if t.get("amenity") == "hospital":
        return "hospital"
    if t.get("amenity") == "fire_station":
        return "fire"
    if t.get("amenity") == "police":
        return "police"
    if t.get("aeroway") == "aerodrome":
        return "airport"
    if t.get("social_facility") == "shelter" or t.get("emergency") == "assembly_point":
        return "shelter"
    if t.get("amenity") in ("drinking_water", "water_point") or t.get("man_made") == "water_tap":
        return "water"
    return None


def default_name(kind: str) -> str:
    return {"hospital": "Hospital", "fire": "Fire station", "police": "Police", "airport": "Airfield",
            "shelter": "Shelter", "water": "Drinking water"}[kind]


# ------------------------------------------------------------------ basemap
def latest_protomaps_build() -> str:
    today = dt.date.today()
    for back in range(0, 21):
        day = (today - dt.timedelta(days=back)).strftime("%Y%m%d")
        url = f"https://build.protomaps.com/{day}.pmtiles"
        req = urllib.request.Request(url, method="HEAD", headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                if r.status == 200:
                    return url
        except Exception:
            continue
    raise RuntimeError("no Protomaps build found in the last 3 weeks")


def fetch_basemap(code: str, maxzoom: int = 12) -> None:
    w, s, e, n = STATES[code][2]
    url = latest_protomaps_build()
    out = OUT / f"{code}-basemap.pmtiles"
    print(f"basemap: extracting {url} -> {out.name} (z0-{maxzoom})")
    subprocess.run(["pmtiles", "extract", url, str(out), f"--bbox={w},{s},{e},{n}",
                    f"--maxzoom={maxzoom}", "--download-threads=4"], check=True)
    meta = {"source": url, "fetched": dt.date.today().isoformat(), "maxzoom": maxzoom,
            "bytes": out.stat().st_size}
    write_json(OUT / f"{code}-basemap.json", meta)
    print(f"  {meta['bytes'] / 1048576:.1f} MB")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    code = args[0] if args else "ia"
    OUT.mkdir(parents=True, exist_ok=True)
    fetch_counties(code)
    fetch_pois(code)
    if "--skip-basemap" not in sys.argv:
        fetch_basemap(code)
