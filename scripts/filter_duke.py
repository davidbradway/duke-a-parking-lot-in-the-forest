"""Keep OSM parking areas that are Duke-owned, on campus, or Duke-operated.

Reads build/*.geojson -> OSM_Parking_Duke.geojson.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def polys(g):
    if g["type"] == "Polygon": return [g["coordinates"]]
    if g["type"] == "MultiPolygon": return g["coordinates"]
    return []


def in_ring(pt, ring):
    x, y = pt; inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def in_geom(pt, g):
    return any(in_ring(pt, p[0]) and not any(in_ring(pt, h) for h in p[1:]) for p in polys(g))


def centroid(g):
    # centroid of the largest outer ring
    best = None
    for p in polys(g):
        r = p[0]; a = cx = cy = 0
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            c = x1 * y2 - x2 * y1; a += c; cx += (x1 + x2) * c; cy += (y1 + y2) * c
        if a and (best is None or abs(a) > best[0]):
            best = (abs(a), (cx / (3 * a), cy / (3 * a)))
    return best[1]


parcels = json.load(open(ROOT / 'build/duke_parcels.geojson'))["features"]
campus = json.load(open(ROOT / 'build/duke_campus.geojson'))
areas = json.load(open(ROOT / 'build/osm_parking.geojson', encoding='utf-8'))["features"]

kept = []; why = Counter()
for f in areas:
    g = f["geometry"]; c = centroid(g); p = f["properties"]; r = []
    own = next((q["properties"]["PROPERTY_OWNER"] for q in parcels
                if q["geometry"] and in_geom(c, q["geometry"])), None)
    if own: r.append("Owned: " + own.title())
    if in_geom(c, campus): r.append("Inside campus boundary")
    if "duke" in p.get("operator", "").lower(): r.append("Operator: " + p["operator"])
    if r:
        p["duke_reasons"] = r; kept.append(f)
        for x in r: why[x.split(":")[0]] += 1

json.dump({"type": "FeatureCollection", "features": kept},
          open(ROOT / 'OSM_Parking_Duke.geojson', 'w', encoding='utf-8'))
print(f"kept {len(kept)} of {len(areas)}", why)
