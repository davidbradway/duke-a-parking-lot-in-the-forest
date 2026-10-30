"""Download Duke's campus boundary (OSM relation 7407432) via Nominatim -> build/duke_campus.geojson."""
import json, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
url = "https://nominatim.openstreetmap.org/lookup?osm_ids=R7407432&format=jsonv2&polygon_geojson=1"
req = urllib.request.Request(url, headers={"User-Agent": "parking-map/1.0"})
geom = json.load(urllib.request.urlopen(req, timeout=60))[0]["geojson"]

(ROOT / 'build').mkdir(exist_ok=True)
json.dump(geom, open(ROOT / 'build/duke_campus.geojson', 'w'))
print("campus boundary:", geom["type"])
