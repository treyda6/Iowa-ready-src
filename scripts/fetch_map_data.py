#!/usr/bin/env python3
"""Fetch the offline map data for a state pack. Runs in GitHub Actions (weekly
and on manual builds), not on every push. Writes into data/maps/:

  <state>-basemap.pmtiles   OpenStreetMap basemap (Protomaps build), zoom 0-12
  <state>-counties.geojson  County outlines (US Census cartographic boundaries)
  <state>-counties.json     County list: FIPS, name, SAME code, centroid
  <state>-poi.geojson       Points: hospitals, fire, police, water, stores, towers...
  <state>-lines.geojson     Power transmission lines and rail lines (simplified)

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
import urllib.error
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

# Point layers, all fetched in one Overpass request. `core` kinds must come back
# with data or the file is not written (the build then keeps last week's copy).
# Keep the kind ids in step with KINDS in site/js/map.js.
NAMED_PARK = "State Park|County Park|Recreation Area|Wildlife|Preserve|Wetland|Prairie|Marsh"
POI_LAYERS = {
    # Medical and emergency
    "hospital": {"core": True, "name": "Hospital", "q": ['nwr["amenity"="hospital"]']},
    "pharmacy": {"name": "Pharmacy", "q": ['nwr["amenity"="pharmacy"]', 'nwr["healthcare"="pharmacy"]']},
    "fire": {"core": True, "name": "Fire station", "q": ['nwr["amenity"="fire_station"]']},
    "police": {"core": True, "name": "Police", "q": ['nwr["amenity"="police"]']},
    "shelter": {"core": True, "name": "Shelter", "q": ['nwr["social_facility"="shelter"]',
                                                       'nwr["emergency"="assembly_point"]']},
    "airport": {"core": True, "name": "Airfield",
                "q": ['nwr["aeroway"="aerodrome"]["access"!="private"]["aerodrome:type"!="private"]']},
    # Water
    "water": {"core": True, "name": "Drinking water",
              "q": ['nwr["amenity"="drinking_water"]', 'nwr["amenity"="water_point"]',
                    'nwr["man_made"="water_tap"]["drinking_water"="yes"]']},
    "spring": {"name": "Spring", "q": ['nwr["natural"="spring"]']},
    "well": {"name": "Well", "q": ['nwr["man_made"="water_well"]["access"!~"^(private|no)$"]["drinking_water"!="no"]']},
    "boatramp": {"name": "Boat ramp", "q": ['nwr["leisure"="slipway"]']},
    "fishing": {"name": "Fishing access", "q": ['nwr["leisure"="fishing"]["access"!~"^(private|no)$"]']},
    # Supplies
    "grocery": {"name": "Grocery store", "hours": True, "q": ['nwr["shop"~"^(supermarket|grocery|greengrocer)$"]']},
    "convenience": {"name": "Convenience store", "hours": True, "q": ['nwr["shop"="convenience"]']},
    "fuel": {"name": "Fuel", "hours": True, "q": ['nwr["amenity"="fuel"]']},
    "hardware": {"name": "Hardware or farm store", "hours": True,
                 "q": ['nwr["shop"~"^(hardware|doityourself|agrarian|farm)$"]']},
    # Gathering places that are often used as shelters
    "school": {"name": "School", "q": ['nwr["amenity"="school"]']},
    "worship": {"name": "Place of worship", "q": ['nwr["amenity"="place_of_worship"]']},
    "community": {"name": "Community center", "q": ['nwr["amenity"="community_centre"]', 'nwr["amenity"="townhall"]']},
    # Communications and power
    "tower": {"name": "Radio or cell tower",
              "q": ['nwr["man_made"="mast"]["tower:type"!~"^(lighting|observation|cooling|bell_tower|monitoring)$"]',
                    'nwr["man_made"="tower"]["tower:type"="communication"]',
                    'nwr["man_made"="communications_tower"]']},
    "substation": {"name": "Power substation", "q": ['nwr["power"="substation"]']},
    # Outdoors and land
    "campground": {"name": "Campground", "q": ['nwr["tourism"~"^(camp_site|caravan_site)$"]']},
    "publand": {"name": "Public land",
                "q": ['nwr["leisure"="nature_reserve"]["name"]', 'nwr["boundary"="protected_area"]["name"]',
                      'nwr["boundary"="national_park"]["name"]', f'nwr["leisure"="park"]["name"~"{NAMED_PARK}"]',
                      'nwr["landuse"="forest"]["name"~"State Forest"]']},
    "dam": {"name": "Dam", "q": ['nwr["waterway"="dam"]', 'nwr["waterway"="weir"]']},
}

# Line layers, merged into one MultiLineString per kind to keep the file small.
LINE_LAYERS = {
    "powerline": ['way["power"="line"]'],
    "rail": ['way["railway"="rail"]["service"!~"."]["usage"!~"^(industrial|military|test)$"]'],
}
# Public Overpass servers, tried in turn. The main one often answers 502/504 when busy.
OVERPASS = ["https://overpass-api.de/api/interpreter",
            "https://overpass.private.coffee/api/interpreter",
            "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]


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
def overpass(iso: str, layers: dict, out: str) -> dict[str, list[dict]]:
    """Fetch several layers in ONE Overpass request (one request is far kinder to the
    shared servers than one per layer). Before each layer's results the query emits a
    marker element (`make marker kind=...`), so the output can be split back by kind."""
    body = "".join(f'make marker kind="{kind}";out;({"".join(q + "(area.s);" for q in qs)});{out};'
                   for kind, qs in layers.items())
    query = f'[out:json][timeout:600][maxsize:1073741824];area["ISO3166-2"="{iso}"]->.s;{body}'
    data = urllib.parse.urlencode({"data": query}).encode()
    last = None
    for rnd_ in range(2):
        for server in OVERPASS:
            try:
                req = urllib.request.Request(server, data=data, headers=UA)
                with urllib.request.urlopen(req, timeout=900) as r:
                    elements = json.loads(r.read())["elements"]
                break
            except urllib.error.HTTPError as e:
                if e.code == 400:  # a bad query will not get better on another server
                    raise RuntimeError(f"Overpass rejected the query: {e.read()[:800]!r}") from e
                last = e
                print(f"  overpass {server}: {e}")
            except Exception as e:
                last = e
                print(f"  overpass {server}: {e}")
                time.sleep(30 * (rnd_ + 1))
        else:
            continue
        break
    else:
        raise RuntimeError(f"all Overpass servers failed: {last}")
    by_kind: dict[str, list[dict]] = {k: [] for k in layers}
    kind = None
    for el in elements:
        if el.get("type") == "marker":
            kind = el.get("tags", {}).get("kind")
        elif kind in by_kind:
            by_kind[kind].append(el)
    if not any(by_kind.values()):
        raise RuntimeError("Overpass returned no data")
    return by_kind


def fetch_pois(code: str) -> None:
    iso = STATES[code][1]
    results = overpass(iso, {k: layer["q"] for k, layer in POI_LAYERS.items()}, "out center tags")
    features, seen, counts = [], set(), {}
    for kind, layer in POI_LAYERS.items():
        if layer.get("core") and not results[kind]:
            raise RuntimeError(f"no {kind} points came back; refusing to write a partial file")
        for el in results[kind]:
            tags = el.get("tags", {})
            if el["type"] == "node":
                lon, lat = el["lon"], el["lat"]
            elif "center" in el:
                lon, lat = el["center"]["lon"], el["center"]["lat"]
            else:
                continue
            name = tags.get("name") or layer["name"]
            key = (kind, name, round(lon, 3), round(lat, 3))
            if key in seen:  # the same place mapped as a point and an outline
                continue
            seen.add(key)
            props = point_props(kind, layer, tags, name)
            features.append({"type": "Feature", "properties": props,
                             "geometry": {"type": "Point", "coordinates": [round(lon, 5), round(lat, 5)]}})
            counts[kind] = counts.get(kind, 0) + 1
    features.sort(key=lambda f: (f["properties"]["kind"], f["properties"]["name"]))
    write_json(OUT / f"{code}-poi.geojson", {"type": "FeatureCollection", "fetched": dt.date.today().isoformat(),
                                             "features": features})
    print(f"POIs: {counts}")


def point_props(kind: str, layer: dict, tags: dict, name: str) -> dict:
    props = {"kind": kind, "name": name}
    addr = " ".join(x for x in [tags.get("addr:housenumber"), tags.get("addr:street")] if x)
    city = tags.get("addr:city")
    if addr or city:
        props["addr"] = ", ".join(x for x in [addr, city] if x)
    if tags.get("phone") or tags.get("contact:phone"):
        props["phone"] = tags.get("phone") or tags.get("contact:phone")
    if layer.get("hours") and tags.get("opening_hours"):
        props["hours"] = tags["opening_hours"]
    if kind == "hospital" and tags.get("emergency") in ("yes", "no"):
        props["er"] = tags["emergency"]
    if kind == "airport":
        ref = tags.get("faa") or tags.get("iata") or tags.get("icao") or tags.get("ref")
        if ref:
            props["ref"] = ref
    if kind == "fuel":
        extras = [label for tag, label in (("fuel:diesel", "diesel"), ("fuel:propane", "propane"),
                                           ("fuel:lpg", "propane"), ("fuel:kerosene", "kerosene"))
                  if tags.get(tag) == "yes"]
        if extras:
            props["note"] = ", ".join(dict.fromkeys(extras))
    if kind == "tower":
        bits = [tags.get("operator"), tags.get("communication:radio") == "yes" and "radio",
                tags.get("communication:television") == "yes" and "TV",
                tags.get("communication:mobile_phone") == "yes" and "cell",
                tags.get("height") and f"{tags['height']} m tall"]
        bits = [b for b in bits if b]
        if bits:
            props["note"] = ", ".join(bits)
    if kind in ("substation", "dam", "worship", "publand", "campground") and tags.get("operator") \
            and tags.get("operator") != name:
        props["note"] = tags["operator"]
    if kind == "worship" and tags.get("religion") and "note" not in props:
        props["note"] = tags["religion"].replace("_", " ")
    if kind == "dam" and tags.get("waterway") == "weir":
        props["note"] = "Low-head dam or weir: deadly undertow, never boat over it"
    return props


# ------------------------------------------------------------------ lines
def simplify(points: list, tol: float) -> list:
    """Douglas-Peucker on [lon, lat] pairs; tol is in degrees."""
    if len(points) < 3:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = points[a], points[b]
        dx, dy = x2 - x1, y2 - y1
        norm = (dx * dx + dy * dy) ** 0.5 or 1e-12
        best, idx = 0.0, -1
        for i in range(a + 1, b):
            x0, y0 = points[i]
            d = abs(dy * x0 - dx * y0 + x2 * y1 - y2 * x1) / norm
            if d > best:
                best, idx = d, i
        if idx != -1 and best > tol:
            keep[idx] = True
            stack += [(a, idx), (idx, b)]
    return [p for p, k in zip(points, keep) if k]


def fetch_lines(code: str) -> None:
    iso = STATES[code][1]
    try:
        results = overpass(iso, LINE_LAYERS, "out geom")
    except Exception as e:  # lines are a nice-to-have; keep any older file
        print(f"  WARNING: skipped line layers: {e}")
        return
    features = []
    for kind, elements in results.items():
        lines = []
        for el in elements:
            pts = [[round(g["lon"], 4), round(g["lat"], 4)] for g in el.get("geometry", []) if g]
            pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
            pts = simplify(pts, 0.0003)  # about 30 m
            if len(pts) >= 2:
                lines.append(pts)
        features.append({"type": "Feature", "properties": {"kind": kind},
                         "geometry": {"type": "MultiLineString", "coordinates": lines}})
        print(f"lines: {kind}: {len(lines)} segments")
    write_json(OUT / f"{code}-lines.geojson", {"type": "FeatureCollection",
                                               "fetched": dt.date.today().isoformat(), "features": features})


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
    fetch_lines(code)
    if "--skip-basemap" not in sys.argv:
        fetch_basemap(code)
