#!/usr/bin/env python3
"""Fetch the offline map data for the state packs listed in content/map_states.yml.
Runs in GitHub Actions (weekly, or on a manual run), never on every push. Writes into
data/maps/:

  us-states.geojson        Outline of every state, shown at low zoom so you can pick one
  <st>-counties.geojson    County outlines (US Census cartographic boundaries)
  <st>-counties.json       County list (FIPS, name, SAME code, centroid) and the state's bbox
  <st>-poi.json            Points: hospitals, fire, police, water, stores, towers... (compact)
  <st>-lines.geojson       Power transmission lines and rail lines (simplified)
  <st>-basemap.pmtiles     OpenStreetMap basemap (Protomaps build), zoom 0-<zoom>
  <st>-basemap.json        Basemap source, date, zoom and size

Usage: python scripts/fetch_map_data.py [all | ia ne mn ...] [--skip-basemap] [--skip-osm]

Points and lines come from Geofabrik's daily state extracts of OpenStreetMap, filtered
with osmium (`osmium-tool` and the `osmium` Python package), so the build never queries
the shared Overpass servers. A state that fails keeps its previous files, and the run
carries on with the next state; the exit code is 1 if any state failed.
All sources are free and need no account. The pmtiles CLI must be on PATH for basemaps.
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import io
import json
import re
import shutil
import subprocess
import sys
import time
import traceback
import urllib.request
import zipfile
from pathlib import Path

import shapefile  # pyshp
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "maps"
RAW = ROOT / "data" / "raw"   # downloaded extracts; deleted after each state
UA = {"User-Agent": "iowa-ready-build/2.0 (static site build)"}
CONFIG = yaml.safe_load((ROOT / "content" / "map_states.yml").read_text(encoding="utf-8"))
STATES: dict[str, dict] = CONFIG["states"]
GEOFABRIK = "https://download.geofabrik.de/north-america/us/{}-latest.osm.pbf"
MAX_FILE = 95 * 1048576   # GitHub refuses files over 100 MB, so no single file may pass this

# Point layers. Filters use Overpass syntax (`nwr` = any element, `way` = ways only) and
# are evaluated here against the OSM extract. `core` kinds must come back with data or the
# state's point file is not written (the build then keeps last week's copy).
# Keep the kind ids in step with KINDS in site/js/map.js.
NAMED_PARK = "State Park|County Park|Recreation Area|Wildlife|Preserve|Wetland|Prairie|Marsh"
POI_LAYERS = {
    # Medical and emergency
    "hospital": {"core": True, "name": "Hospital", "q": ['nwr["amenity"="hospital"]']},
    "pharmacy": {"name": "Pharmacy", "q": ['nwr["amenity"="pharmacy"]', 'nwr["healthcare"="pharmacy"]']},
    "fire": {"core": True, "name": "Fire station", "q": ['nwr["amenity"="fire_station"]']},
    "police": {"name": "Police", "q": ['nwr["amenity"="police"]']},
    "shelter": {"name": "Shelter", "q": ['nwr["social_facility"="shelter"]',
                                         'nwr["emergency"="assembly_point"]']},
    "airport": {"name": "Airfield",
                "q": ['nwr["aeroway"="aerodrome"]["access"!="private"]["aerodrome:type"!="private"]']},
    # Water
    "water": {"name": "Drinking water",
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


# ------------------------------------------------------------------ helpers
def get(url: str, timeout: int = 300) -> bytes:
    req = urllib.request.Request(url, headers=UA)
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


def download(url: str, dest: Path) -> None:
    """Stream a large file to disk, with retries."""
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=600) as r, dest.open("wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            return
        except Exception as e:
            if attempt == 3:
                raise
            print(f"  retry {url}: {e}")
            time.sleep(20 * (attempt + 1))


def write_json(path: Path, data) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def rnd(coords, nd=4):
    if isinstance(coords[0], (int, float)):
        return [round(coords[0], nd), round(coords[1], nd)]
    return [rnd(c, nd) for c in coords]


def census_zip(name: str) -> tuple[str, zipfile.ZipFile]:
    """Newest published vintage of a Census cartographic boundary file."""
    year = dt.date.today().year
    for y in range(year, year - 6, -1):
        url = f"https://www2.census.gov/geo/tiger/GENZ{y}/shp/cb_{y}_us_{name}.zip"
        try:
            return url, zipfile.ZipFile(io.BytesIO(get(url)))
        except Exception:
            continue
    raise RuntimeError(f"no Census {name} file found")


def shp_records(z: zipfile.ZipFile):
    base = [n[:-4] for n in z.namelist() if n.endswith(".shp")][0]
    r = shapefile.Reader(shp=io.BytesIO(z.read(base + ".shp")), dbf=io.BytesIO(z.read(base + ".dbf")),
                         shx=io.BytesIO(z.read(base + ".shx")))
    fields = [f[0] for f in r.fields[1:]]
    for sr in r.iterShapeRecords():
        yield dict(zip(fields, sr.record)), sr.shape


# ------------------------------------------------------------------ counties and outlines
def fetch_boundaries(codes: list[str]) -> None:
    url, z = census_zip("county_500k")
    print(f"counties: {url}")
    by_fips = {s["fips"]: c for c, s in STATES.items() if c in codes}
    features = {c: [] for c in by_fips.values()}
    counties = {c: [] for c in by_fips.values()}
    bbox = {c: [180.0, 90.0, -180.0, -90.0] for c in by_fips.values()}
    for rec, shape in shp_records(z):
        code = by_fips.get(rec["STATEFP"])
        if not code:
            continue
        geom = shape.__geo_interface__
        geom = {"type": geom["type"], "coordinates": rnd(geom["coordinates"])}
        geoid, name = rec["GEOID"], rec["NAME"]
        # Alaska's Aleutians cross the 180th meridian; keep the box on the western side.
        xs = [p[0] for p in shape.points if p[0] < 0] or [p[0] for p in shape.points]
        ys = [p[1] for p in shape.points]
        center = [round((min(xs) + max(xs)) / 2, 4), round((min(ys) + max(ys)) / 2, 4)]
        b = bbox[code]
        bbox[code] = [min(b[0], min(xs)), min(b[1], min(ys)), max(b[2], max(xs)), max(b[3], max(ys))]
        features[code].append({"type": "Feature", "properties": {"name": name, "fips": geoid}, "geometry": geom})
        counties[code].append({"name": name, "fips": geoid, "same": "0" + geoid, "center": center})
    for code in by_fips.values():
        if not counties[code]:
            print(f"  WARNING: {code}: no counties in the Census file")
            continue
        counties[code].sort(key=lambda c: c["name"])
        w, s, e, n = bbox[code]
        box = [round(max(-180, w - 0.1), 3), round(s - 0.1, 3), round(min(180, e + 0.1), 3), round(n + 0.1, 3)]
        write_json(OUT / f"{code}-counties.geojson", {"type": "FeatureCollection", "features": features[code]})
        write_json(OUT / f"{code}-counties.json", {"source": url, "fetched": dt.date.today().isoformat(),
                                                   "bbox": box, "counties": counties[code]})
    print(f"  {sum(len(v) for v in counties.values())} counties in {len(codes)} states")

    url, z = census_zip("state_20m")
    by_fips = {s["fips"]: c for c, s in STATES.items()}
    out = []
    for rec, shape in shp_records(z):
        code = by_fips.get(rec["STATEFP"])
        if not code:
            continue
        geom = shape.__geo_interface__
        out.append({"type": "Feature", "properties": {"code": code, "name": STATES[code]["name"]},
                    "geometry": {"type": geom["type"], "coordinates": rnd(geom["coordinates"], 3)}})
    write_json(OUT / "us-states.geojson", {"type": "FeatureCollection", "source": url, "features": out})
    print(f"state outlines: {len(out)}")


def state_bbox(code: str) -> list[float]:
    return json.loads((OUT / f"{code}-counties.json").read_text())["bbox"]


# ------------------------------------------------------------------ OSM filters
COND = re.compile(r'\["([^"]+)"(?:(=|!=|~|!~)"([^"]*)")?\]')


def parse_query(q: str) -> tuple[str, list[tuple[str, str, str]]]:
    kind = q[:q.index("[")]
    if kind not in ("nwr", "way"):
        raise ValueError(f"unsupported element type in {q}")
    conds = COND.findall(q)
    if "".join(f'["{k}"' + (f'{op}"{v}"' if op else "") + "]" for k, op, v in conds) != q[len(kind):]:
        raise ValueError(f"could not parse filter {q}")
    return kind, [(k, op, re.compile(v) if "~" in op else v) for k, op, v in conds]


def matches(tags: dict, conds) -> bool:
    for k, op, v in conds:
        val = tags.get(k)
        if op == "":
            ok = val is not None
        elif op == "=":
            ok = val == v
        elif op == "!=":
            ok = val != v
        elif op == "~":
            ok = val is not None and v.search(val) is not None
        else:  # !~
            ok = val is None or v.search(val) is None
        if not ok:
            return False
    return True


POI_FILTERS = {k: [parse_query(q) for q in layer["q"]] for k, layer in POI_LAYERS.items()}
LINE_FILTERS = {k: [parse_query(q) for q in qs] for k, qs in LINE_LAYERS.items()}


def osmium_expressions() -> list[str]:
    """A loose pre-filter for `osmium tags-filter`: the first key (=value) of each filter.
    The exact filters are applied afterwards in Python."""
    exprs = set()
    for filters in list(POI_FILTERS.values()) + list(LINE_FILTERS.values()):
        for kind, conds in filters:
            t = "nwr" if kind == "nwr" else "w"
            eq = [(k, v) for k, op, v in conds if op == "="]
            alts = [(k, m.group(1).replace("|", ",")) for k, op, v in conds
                    if op == "~" and (m := re.fullmatch(r"\^\(([\w|]+)\)\$", v.pattern))]
            if eq:
                exprs.add(f"{t}/{eq[0][0]}={eq[0][1]}")
            elif alts:
                exprs.add(f"{t}/{alts[0][0]}={alts[0][1]}")
            else:
                exprs.add(f"{t}/{conds[0][0]}")
    return sorted(exprs)


# ------------------------------------------------------------------ points and lines
def fetch_osm(code: str) -> None:
    import osmium  # only the data job needs it

    RAW.mkdir(parents=True, exist_ok=True)
    url = GEOFABRIK.format(STATES[code]["geofabrik"])
    raw, small = RAW / f"{code}.osm.pbf", RAW / f"{code}-filtered.osm.pbf"
    t0 = time.time()
    download(url, raw)
    print(f"  {code}: downloaded {raw.stat().st_size / 1048576:.0f} MB in {time.time() - t0:.0f}s")
    exprs = RAW / "filters.txt"
    exprs.write_text("\n".join(osmium_expressions()) + "\n")
    subprocess.run(["osmium", "tags-filter", str(raw), "-e", str(exprs), "-o", str(small), "-O",
                    "--no-progress"], check=True)
    raw.unlink()

    pois: dict[str, list] = {k: [] for k in POI_LAYERS}
    lines: dict[str, list] = {k: [] for k in LINE_LAYERS}

    def poi(tags: dict, typ: str, lon: float, lat: float) -> None:
        for kind, filters in POI_FILTERS.items():
            if any((f == "nwr" or typ == "way") and matches(tags, c) for f, c in filters):
                pois[kind].append((tags, lon, lat))

    class Handler(osmium.SimpleHandler):
        def node(self, n):
            if len(n.tags) and n.location.valid():
                poi({t.k: t.v for t in n.tags}, "node", n.location.lon, n.location.lat)

        def way(self, w):
            if not len(w.tags):
                return
            tags = {t.k: t.v for t in w.tags}
            pts = [(nd.location.lon, nd.location.lat) for nd in w.nodes if nd.location.valid()]
            if not pts:
                return
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            poi(tags, "way", (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
            for kind, filters in LINE_FILTERS.items():
                if any(matches(tags, c) for _, c in filters):
                    lines[kind].append([[round(x, 4), round(y, 4)] for x, y in pts])

        def area(self, a):
            if a.from_way() or not len(a.tags):  # closed ways were handled in way()
                return
            xs, ys = [], []
            for ring in a.outer_rings():
                for nd in ring:
                    if nd.location.valid():
                        xs.append(nd.location.lon)
                        ys.append(nd.location.lat)
            if xs:
                poi({t.k: t.v for t in a.tags}, "relation", (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)

    Handler().apply_file(str(small), locations=True)
    small.unlink()
    write_pois(code, pois, url)
    write_lines(code, lines, url)
    print(f"  {code}: points and lines done in {time.time() - t0:.0f}s")


def write_pois(code: str, results: dict, url: str) -> None:
    """Compact point file: {"kinds": [...], "points": [[kind index, lon, lat, name, extras?], ...]}.
    `name` is null when the place has no name (the map shows the layer name instead)."""
    kinds = list(POI_LAYERS)
    rows, seen, counts = [], set(), {}
    for kind, layer in POI_LAYERS.items():
        if layer.get("core") and not results[kind]:
            raise RuntimeError(f"{code}: no {kind} points; refusing to write a partial file")
        for tags, lon, lat in results[kind]:
            name = tags.get("name")
            key = (kind, name or "", round(lon, 3), round(lat, 3))
            if key in seen:  # the same place mapped as a point and an outline
                continue
            seen.add(key)
            row = [kinds.index(kind), round(lon, 5), round(lat, 5), name]
            extra = point_props(kind, tags, name or layer["name"])
            if extra:
                row.append(extra)
            rows.append(row)
            counts[kind] = counts.get(kind, 0) + 1
    rows.sort(key=lambda r: (r[0], r[3] or ""))
    write_json(OUT / f"{code}-poi.json", {"source": url, "fetched": dt.date.today().isoformat(),
                                          "kinds": kinds, "points": rows})
    print(f"  {code}: {len(rows)} points: {counts}")


def point_props(kind: str, tags: dict, name: str) -> dict:
    props = {}
    addr = " ".join(x for x in [tags.get("addr:housenumber"), tags.get("addr:street")] if x)
    city = tags.get("addr:city")
    if addr or city:
        props["addr"] = ", ".join(x for x in [addr, city] if x)
    if tags.get("phone") or tags.get("contact:phone"):
        props["phone"] = tags.get("phone") or tags.get("contact:phone")
    if POI_LAYERS[kind].get("hours") and tags.get("opening_hours"):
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


def write_lines(code: str, results: dict, url: str) -> None:
    features = []
    for kind, raw_lines in results.items():
        out = []
        for pts in raw_lines:
            pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
            pts = simplify(pts, 0.0003)  # about 30 m
            if len(pts) >= 2:
                out.append(pts)
        features.append({"type": "Feature", "properties": {"kind": kind},
                         "geometry": {"type": "MultiLineString", "coordinates": out}})
        print(f"  {code}: lines: {kind}: {len(out)} segments")
    write_json(OUT / f"{code}-lines.geojson", {"type": "FeatureCollection", "source": url,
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


def fetch_basemap(code: str, url: str) -> None:
    w, s, e, n = state_bbox(code)
    zoom = STATES[code].get("zoom", CONFIG["zoom"])
    out = OUT / f"{code}-basemap.pmtiles"
    tmp = OUT / f"{code}-basemap.pmtiles.tmp"
    while True:
        t0 = time.time()
        subprocess.run(["pmtiles", "extract", url, str(tmp), f"--bbox={w},{s},{e},{n}",
                        f"--maxzoom={zoom}", "--download-threads=4"], check=True,
                       stdout=subprocess.DEVNULL)
        size = tmp.stat().st_size
        print(f"  {code}: basemap z0-{zoom}: {size / 1048576:.1f} MB in {time.time() - t0:.0f}s")
        if size <= MAX_FILE or zoom <= 8:
            break
        zoom -= 1  # too big for one file on GitHub: drop a zoom level and try again
    tmp.replace(out)
    write_json(OUT / f"{code}-basemap.json", {"source": url, "fetched": dt.date.today().isoformat(),
                                              "maxzoom": zoom, "bytes": size})


# ------------------------------------------------------------------ main
def main(argv: list[str]) -> int:
    args = [a.lower() for a in argv if not a.startswith("--")]
    codes = list(STATES) if not args or args == ["all"] else args
    unknown = [c for c in codes if c not in STATES]
    if unknown:
        print(f"unknown state codes: {unknown}")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    failed: dict[str, list[str]] = {}

    def fail(code: str, step: str) -> None:
        traceback.print_exc()
        failed.setdefault(code, []).append(step)

    try:
        fetch_boundaries(codes)
    except Exception:
        fail("all", "counties")
    ready = [c for c in codes if (OUT / f"{c}-counties.json").exists()]

    pool, jobs = None, {}
    if "--skip-basemap" not in argv:
        try:
            url = latest_protomaps_build()
            print(f"basemap source: {url}")
            pool = cf.ThreadPoolExecutor(max_workers=3)
            jobs = {pool.submit(fetch_basemap, c, url): c for c in ready}
        except Exception:
            fail("all", "basemap")
    if "--skip-osm" not in argv:
        for code in ready:
            print(f"osm: {code}")
            try:
                fetch_osm(code)
            except Exception:
                fail(code, "points")
    for job in cf.as_completed(jobs):
        try:
            job.result()
        except Exception:
            fail(jobs[job], "basemap")
    if pool:
        pool.shutdown()
    shutil.rmtree(RAW, ignore_errors=True)
    if failed:
        print("FAILED (previous files kept): " + ", ".join(f"{c}: {'/'.join(s)}" for c, s in failed.items()))
        return 1
    print("all states fetched")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
