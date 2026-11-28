#!/usr/bin/env python3
"""Sanity-check data/maps before a build: the basemap must contain the vector
layers the map style uses, and the point and county files must not be empty.
Usage: python scripts/check_map_data.py ia"""
import gzip
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEEDED_LAYERS = {"earth", "water", "landuse", "roads", "boundaries", "places"}


def pmtiles_metadata(path: Path) -> dict:
    with path.open("rb") as f:
        header = f.read(127)
        if header[:7] != b"PMTiles" or header[7] != 3:
            raise SystemExit(f"{path.name}: not a PMTiles v3 file")
        meta_offset, meta_length = struct.unpack_from("<QQ", header, 24)
        compression = header[97]
        f.seek(meta_offset)
        raw = f.read(meta_length)
    if compression == 2:
        raw = gzip.decompress(raw)
    return json.loads(raw)


def main(code: str) -> None:
    d = ROOT / "data" / "maps"
    if not d.exists():
        print("no map data; the map page will say so")
        return
    basemap = d / f"{code}-basemap.pmtiles"
    if basemap.exists():
        meta = pmtiles_metadata(basemap)
        layers = {layer["id"] for layer in meta.get("vector_layers", [])}
        print(f"basemap layers: {sorted(layers)}  ({basemap.stat().st_size / 1048576:.1f} MB)")
        missing = NEEDED_LAYERS - layers
        if missing:
            raise SystemExit(f"basemap is missing layers the style needs: {sorted(missing)}")
    poi = d / f"{code}-poi.geojson"
    if poi.exists():
        n = len(json.loads(poi.read_text())["features"])
        print(f"points of interest: {n}")
        if n < 100:
            raise SystemExit("suspiciously few points of interest; refusing to publish")
    counties = d / f"{code}-counties.geojson"
    if counties.exists():
        n = len(json.loads(counties.read_text())["features"])
        print(f"counties: {n}")
        if n < 10:
            raise SystemExit("county file looks incomplete")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "ia")
