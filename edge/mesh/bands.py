"""Classify JMA wdist polygons at the same 5 km cell centres as the apps."""
from collections import defaultdict
from math import ceil, isfinite

# These codes are part of the JMX1 wire format. Only covered rain/snow
# cells outside every positive band can use 0. Unknown is always '-'.
LEVELS = {
    "wm": {"Clear": "1", "Cloudy": "2", "Rain": "3", "Rain/snow": "4", "Snow": "5"},
    "r3": {"1<=mm<5": "1", "5<=mm<10": "2", "10<=mm<15": "3", "15<=mm<20": "4", "20<=mm": "5"},
    "s3": {"1<=cm<3": "1", "3<=cm<6": "2", "6<=cm": "3"},
}


def _polygon(rings, grid):
    # A JMA level can contain disjoint rings, islands and holes in one
    # Polygon. Use even-odd scanlines through the cell centres, never corners.
    crossings = defaultdict(list)
    for ring in rings:
        if len(ring) < 3:
            raise ValueError("short polygon ring")
        for i, (x1, y1) in enumerate(ring):
            x2, y2 = ring[i - 1]
            if not (isfinite(x1) and isfinite(y1) and -180 <= x1 <= 360 and -90 <= y1 <= 90):
                raise ValueError("invalid polygon coordinate")
            if y1 == y2:
                continue
            lo = max(400, ceil(min(y1, y2) * 20 - .5))
            hi = min(940, ceil(max(y1, y2) * 20 - .5))
            for row in range(lo, hi):
                lon = x1 + ((row + .5) / 20 - y1) * (x2 - x1) / (y2 - y1)
                crossings[row].append(ceil(lon * 16 - .5))
    cells = set()
    for row, edges in crossings.items():
        if len(edges) % 2:
            raise ValueError("unpaired polygon edge")
        edges.sort()
        for left, right in zip(edges[::2], edges[1::2]):
            start = row * 10000 + max(left, 1952)
            end = row * 10000 + min(right, 2480)
            cells.update(range(start, end))
    return cells & grid


def _levels(data, grid):
    if data.get("type") != "FeatureCollection" or data.get("notes") == "NoData":
        raise ValueError("missing layer")
    result = {}
    for feature in data["features"]:
        level = feature["properties"]["level"]
        geo = feature["geometry"]
        if geo["type"] not in ("Polygon", "MultiPolygon") or not isinstance(geo["coordinates"], list):
            raise ValueError("unrecognized geometry")
        polygons = [geo["coordinates"]] if geo["type"] == "Polygon" else geo["coordinates"]
        if level == "NoData" and not any(polygons):
            raise ValueError("empty coverage mask")
        cells = result.setdefault(level, set())
        for polygon in polygons:
            cells.update(_polygon(polygon, grid))
    return result


def classify(layer, data, mask, grid):
    parts = _levels(data, grid)
    expected = LEVELS[layer]
    missing = parts.pop("NoData")
    if parts.keys() != expected.keys() or _levels(mask, grid) != {"NoData": missing}:
        raise ValueError("incomplete classes or inconsistent coverage")
    output = {}
    for level, cells in parts.items():
        for cell in cells:
            if cell in missing:
                continue
            if cell in output:
                raise ValueError("overlapping classes")
            output[cell] = expected[level]
    if layer != "wm":
        for cell in grid - missing - output.keys():
            output[cell] = "0"
    return output
