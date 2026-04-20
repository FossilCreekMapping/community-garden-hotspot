#!/usr/bin/env python3
"""
Download OSM tiles for offline use on Raspberry Pi.

Tiles are saved to app/static/tiles/{z}/{x}/{y}.png and served
directly by Flask as static files.

Run once from the project root:
    python scripts/download_tiles.py

Tile count estimate for this garden area:
    zoom 13: ~4    zoom 16: ~25
    zoom 14: ~6    zoom 17: ~81
    zoom 15: ~9    zoom 18: ~225
                   zoom 19: ~625  (~975 tiles total)
"""

import math
import os
import sys
import time
import urllib.request
from pathlib import Path

# Garden center — Woodhaven Living Laboratory, Fort Worth TX
GARDEN_LAT = 32.7728704162493
GARDEN_LON = -97.23415843672882

# 750m buffer around garden center gives comfortable context for a 10-acre (~200m x 200m) plot
BUFFER_KM = 0.75

ZOOM_MIN = 13   # wide context
ZOOM_MAX = 19   # maximum detail OSM provides

TILE_DIR = Path(__file__).parent.parent / 'app' / 'static' / 'tiles'

# OSM tile policy: identify your app and don't hammer the server
USER_AGENT = 'GardenCommons/1.0 offline-tile-cache (+community-garden-rpi)'
DELAY_SEC = 0.5  # polite delay between requests


def lat_lon_to_tile(lat: float, lon: float, zoom: int) -> tuple[int, int]:
    lat_r = math.radians(lat)
    n = 2 ** zoom
    x = int((lon + 180.0) / 360.0 * n)
    y = int((1.0 - math.log(math.tan(lat_r) + 1.0 / math.cos(lat_r)) / math.pi) / 2.0 * n)
    return x, y


def get_tile_range(lat: float, lon: float, buffer_km: float, zoom: int):
    """Return (x_min, x_max, y_min, y_max) tile indices covering the buffered area."""
    lat_delta = buffer_km / 111.0
    lon_delta = buffer_km / (111.0 * math.cos(math.radians(lat)))

    # SW corner → upper tile indices (y increases southward in tile coords)
    x_min, y_max = lat_lon_to_tile(lat - lat_delta, lon - lon_delta, zoom)
    # NE corner
    x_max, y_min = lat_lon_to_tile(lat + lat_delta, lon + lon_delta, zoom)

    return x_min, x_max, y_min, y_max


def download_tile(z: int, x: int, y: int) -> bool:
    """Download a single tile. Returns True if actually fetched, False if already cached."""
    tile_path = TILE_DIR / str(z) / str(x) / f'{y}.png'

    if tile_path.exists():
        return False

    tile_path.parent.mkdir(parents=True, exist_ok=True)

    url = f'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})

    with urllib.request.urlopen(req, timeout=15) as resp:
        tile_path.write_bytes(resp.read())

    return True


def count_tiles() -> int:
    total = 0
    print(f"{'Zoom':>5}  {'X range':>14}  {'Y range':>14}  {'Tiles':>6}")
    print('-' * 48)
    for zoom in range(ZOOM_MIN, ZOOM_MAX + 1):
        x_min, x_max, y_min, y_max = get_tile_range(GARDEN_LAT, GARDEN_LON, BUFFER_KM, zoom)
        count = (x_max - x_min + 1) * (y_max - y_min + 1)
        print(f"  {zoom:>3}  {x_min:>6}–{x_max:<6}  {y_min:>6}–{y_max:<6}  {count:>6}")
        total += count
    print('-' * 48)
    print(f"{'Total':>41}  {total:>6}")
    return total


def main():
    print(f"Garden center: {GARDEN_LAT}, {GARDEN_LON}")
    print(f"Buffer: {BUFFER_KM} km  |  Zooms: {ZOOM_MIN}–{ZOOM_MAX}")
    print(f"Output: {TILE_DIR}\n")

    total = count_tiles()
    already = sum(1 for _ in TILE_DIR.rglob('*.png')) if TILE_DIR.exists() else 0
    print(f"\nAlready cached: {already} tiles")

    answer = input('\nProceed with download? [y/N] ').strip().lower()
    if answer != 'y':
        print('Aborted.')
        sys.exit(0)

    fetched = 0
    skipped = 0
    errors = 0

    for zoom in range(ZOOM_MIN, ZOOM_MAX + 1):
        x_min, x_max, y_min, y_max = get_tile_range(GARDEN_LAT, GARDEN_LON, BUFFER_KM, zoom)
        print(f'\nZoom {zoom}...')
        for x in range(x_min, x_max + 1):
            for y in range(y_min, y_max + 1):
                try:
                    did_fetch = download_tile(zoom, x, y)
                    if did_fetch:
                        fetched += 1
                        print(f'  ✓ {zoom}/{x}/{y}')
                        time.sleep(DELAY_SEC)
                    else:
                        skipped += 1
                except Exception as e:
                    errors += 1
                    print(f'  ✗ {zoom}/{x}/{y}  {e}')

    print(f'\nDone. {fetched} downloaded, {skipped} already cached, {errors} errors.')
    print(f'Tile directory: {TILE_DIR}')


if __name__ == '__main__':
    main()
