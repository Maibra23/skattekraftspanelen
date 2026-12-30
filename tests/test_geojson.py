"""The map file: every kommun once, closed borders, and no more detail than needed."""

import json
from pathlib import Path

from scripts.download_geojson import _DECIMALS, _extract_kommun_kod, _lighten

_FILE = Path(__file__).resolve().parents[1] / "data" / "geo" / "kommuner.geojson"


def _rings(coordinates: list) -> list:
    if isinstance(coordinates[0][0], (int, float)):
        return [coordinates]
    return [ring for part in coordinates for ring in _rings(part)]


def test_the_map_file_is_light_and_whole():
    text = _FILE.read_text(encoding="utf-8")
    assert len(text) < 450_000
    features = json.loads(text)["features"]
    assert len({_extract_kommun_kod(f) for f in features}) == len(features) == 290
    for feature in features:
        for ring in _rings(feature["geometry"]["coordinates"]):
            assert ring[0] == ring[-1] and len(ring) >= 4
            assert all(round(v, _DECIMALS) == v for point in ring for v in point)


def test_a_border_keeps_its_shape_and_stays_closed():
    ring = [[15.00001, 60.0], [15.00002, 60.0], [15.1, 60.0], [15.1, 60.12346], [15.00001, 60.0]]
    assert _lighten([ring]) == [[[15.0, 60.0], [15.1, 60.0], [15.1, 60.1235], [15.0, 60.0]]]


def test_a_tiny_island_is_not_rounded_away():
    island = [[15.00001, 60.0], [15.00002, 60.0], [15.00002, 60.00001], [15.00001, 60.0]]
    assert len(_lighten([island])[0]) == 4
