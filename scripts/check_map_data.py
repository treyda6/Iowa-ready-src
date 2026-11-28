#!/usr/bin/env python3
"""Sanity-check data/maps before a build. For every state pack present: the basemap must
contain the vector layers the map style uses, and the point and county files must not be
empty. A state whose files look broken is removed (the build then shows it as not
available) rather than failing the deploy, except the default state, which must be good.
Also prints a size report and fails if the map data would push the site past GitHub
Pages' 1 GB limit or any file past GitHub's 100 MB limit.
Usage: python scripts/check_map_data.py"""
import gzip
import json
import struct
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "maps"
CONFIG = yaml.safe_load((ROOT / "content" / "map_states.yml").read_text(encoding="utf-8"))
NEEDED_LAYERS = {"earth", "water", "landuse", "roads", "boundaries", "places"}
BUDGET = 900 * 1048576     # all map data; leaves room for the rest of the site under 1 GB
MAX_FILE = 99 * 1048576


def pmtiles_metadata(path: Path) -> dict:
    with path.open("rb") as f:
        header = f.read(127)
        if header[:7] != b"PMTiles" or header[7] != 3:
            raise ValueError(f"{path.name}: not a PMTiles v3 file")
        meta_offset, meta_length = struct.unpack_from("<QQ", header, 24)
        compression = header[97]
        f.seek(meta_offset)
        raw = f.read(meta_length)
    if compression == 2:
        raw = gzip.decompress(raw)
    return json.loads(raw)


def check_state(code: str) -> list[str]:
    problems = []
    basemap = DATA / f"{code}-basemap.pmtiles"
    if basemap.exists():
        try:
            layers = {layer["id"] for layer in pmtiles_metadata(basemap).get("vector_layers", [])}
            missing = NEEDED_LAYERS - layers
            if missing:
                problems.append(f"basemap is missing layers {sorted(missing)}")
        except Exception as e:
            problems.append(f"basemap unreadable: {e}")
    poi = DATA / f"{code}-poi.json"
    if poi.exists():
        n = len(json.loads(poi.read_text())["points"])
        if n < (100 if code == CONFIG["default"] else 20):
            problems.append(f"only {n} points of interest")
    counties = DATA / f"{code}-counties.geojson"
    if counties.exists():
        if not json.loads(counties.read_text())["features"]:
            problems.append("county file is empty")
    return problems


def main() -> None:
    if not DATA.exists():
        print("no map data; the map page will say so")
        return
    # Files from the old Iowa-only layout
    for old in DATA.glob("*-poi.geojson"):
        old.unlink()
    default = CONFIG["default"]
    total, rows = 0, []
    for code, s in CONFIG["states"].items():
        files = sorted(DATA.glob(f"{code}-*"))
        if not files:
            continue
        problems = check_state(code)
        if problems:
            if code == default:
                raise SystemExit(f"{code}: {'; '.join(problems)}; refusing to publish")
            print(f"WARNING {code}: {'; '.join(problems)}; leaving this state out")
            for f in files:
                f.unlink()
            continue
        size = sum(f.stat().st_size for f in files)
        total += size
        meta = DATA / f"{code}-basemap.json"
        zoom = json.loads(meta.read_text()).get("maxzoom") if meta.exists() else "-"
        rows.append((code, s["name"], size, zoom))
        for f in files:
            if f.stat().st_size > MAX_FILE:
                raise SystemExit(f"{f.name} is {f.stat().st_size / 1048576:.0f} MB; GitHub refuses files over 100 MB")
    for f in DATA.glob("us-*"):
        total += f.stat().st_size
    print(f"{'state':24} {'MB':>7}  zoom")
    for code, name, size, zoom in sorted(rows, key=lambda r: -r[2]):
        print(f"{code} {name:21} {size / 1048576:7.1f}  {zoom}")
    print(f"{len(rows)} states, {total / 1048576:.0f} MB of map data")
    if not any(r[0] == default for r in rows):
        print(f"WARNING: no map data for the default state {default}")
    # Over budget: drop street maps from the largest non-default states (their points,
    # lines and counties stay) so the deploy still goes out, and say so loudly.
    for code, name, size, zoom in sorted(rows, key=lambda r: -r[2]):
        if total <= BUDGET:
            break
        basemap = DATA / f"{code}-basemap.pmtiles"
        if code == default or not basemap.exists():
            continue
        total -= basemap.stat().st_size
        basemap.unlink()
        (DATA / f"{code}-basemap.json").unlink(missing_ok=True)
        print(f"WARNING: over the {BUDGET / 1048576:.0f} MB budget; dropped the street map for {name}. "
              "Lower `zoom` for the largest states in content/map_states.yml.")
    if total > BUDGET:
        raise SystemExit(f"map data is {total / 1048576:.0f} MB, over the budget even without extra street maps")

if __name__ == "__main__":
    main()
