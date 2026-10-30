"""Download amenity=parking areas from the OSM API in tiles -> build/osm_parking.geojson.

Uses the main OSM API rather than Overpass, which was overloaded when this was written.
"""
import json, time, urllib.request, urllib.error, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Study area: Duke's West, Central and East campuses plus nearby Duke-owned land
# (Duke Forest edge to the west, downtown Durham to the east). Same box as fetch_parcels.py.
W, S, E, N = -78.9630, 35.9915, -78.9100, 36.0155
nodes, ways, rels = {}, {}, {}


def fetch(w, s, e, n, depth=0):
    url = f"https://api.openstreetmap.org/api/0.6/map?bbox={w},{s},{e},{n}"
    req = urllib.request.Request(url, headers={"User-Agent": "parking-map/1.0"})
    try:
        data = urllib.request.urlopen(req, timeout=180).read()
    except urllib.error.HTTPError as ex:
        # 400 = too many nodes; split the tile in four
        if ex.code == 400 and depth < 4:
            mx, my = (w + e) / 2, (s + n) / 2
            for b in [(w, s, mx, my), (mx, s, e, my), (w, my, mx, n), (mx, my, e, n)]:
                fetch(*b, depth + 1)
            return
        raise
    for el in ET.fromstring(data):
        tags = {t.get('k'): t.get('v') for t in el.findall('tag')}
        if el.tag == 'node':
            nodes[el.get('id')] = (float(el.get('lon')), float(el.get('lat')), tags)
        elif el.tag == 'way':
            ways[el.get('id')] = ([nd.get('ref') for nd in el.findall('nd')], tags)
        elif el.tag == 'relation':
            rels[el.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in el.findall('member')], tags)
    print(f"tile {w:.4f},{s:.4f} ok ({len(data) // 1024} KB)", flush=True)
    time.sleep(1)


nx, ny = 4, 2
for i in range(nx):
    for j in range(ny):
        fetch(W + (E - W) * i / nx, S + (N - S) * j / ny, W + (E - W) * (i + 1) / nx, S + (N - S) * (j + 1) / ny)


def coords(refs): return [nodes[r][:2] for r in refs if r in nodes]
def props(kind, i, tags): return {"osm_id": f"{kind}/{i}", **tags}


feats = []
for i, (lon, lat, tags) in nodes.items():
    if tags.get('amenity') == 'parking':
        feats.append({"type": "Feature", "properties": props("node", i, tags),
                      "geometry": {"type": "Point", "coordinates": [lon, lat]}})
for i, (refs, tags) in ways.items():
    if tags.get('amenity') == 'parking':
        c = coords(refs)
        geom = ({"type": "Polygon", "coordinates": [c]} if len(c) >= 4 and refs[0] == refs[-1]
                else {"type": "LineString", "coordinates": c})
        feats.append({"type": "Feature", "properties": props("way", i, tags), "geometry": geom})
for i, (mem, tags) in rels.items():
    if tags.get('amenity') == 'parking':
        # outer rings only; inner holes are not cut out
        polys = [[coords(ways[ref][0])] for t, ref, role in mem
                 if t == 'way' and ref in ways and role in ('outer', '') and len(coords(ways[ref][0])) >= 4]
        if polys:
            feats.append({"type": "Feature", "properties": props("relation", i, tags),
                          "geometry": {"type": "MultiPolygon", "coordinates": polys}})

(ROOT / 'build').mkdir(exist_ok=True)
json.dump({"type": "FeatureCollection", "features": feats},
          open(ROOT / 'build/osm_parking.geojson', 'w', encoding='utf-8'))
print(len(feats), "parking features;", Counter(f['geometry']['type'] for f in feats))
