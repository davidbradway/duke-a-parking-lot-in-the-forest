"""Download Duke-owned parcels from Durham County's parcel service -> build/duke_parcels.geojson."""
import json, urllib.request, urllib.parse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://services2.arcgis.com/G5vR3cOjh6g2Ed8E/ArcGIS/rest/services/Parcels_NEW/FeatureServer/0/query"
OWNERS = ["DUKE UNIVERSITY", "DUKE UNIVERSITY HEALTH SYSTEM INC", "WASHINGTON DUKE INN LLC"]

feats, off = [], 0
while True:
    q = {"where": "PROPERTY_OWNER IN (%s)" % ",".join("'%s'" % o for o in OWNERS),
         "geometry": "-78.9630,35.9915,-78.9100,36.0155",  # same study area as osm_fetch.py "geometryType": "esriGeometryEnvelope", "inSR": "4326",
         "spatialRel": "esriSpatialRelIntersects", "outFields": "PROPERTY_OWNER,PIN,LOCATION_ADDR", "outSR": "4326",
         "resultOffset": off, "resultRecordCount": 1000, "f": "geojson"}
    d = json.load(urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(q), timeout=120))
    feats += d["features"]
    if len(d["features"]) < 1000:
        break
    off += 1000

(ROOT / 'build').mkdir(exist_ok=True)
json.dump({"type": "FeatureCollection", "features": feats}, open(ROOT / 'build/duke_parcels.geojson', 'w'))
print(len(feats), "parcels", Counter(f["properties"]["PROPERTY_OWNER"] for f in feats))
