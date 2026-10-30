"""Embed OSM_Parking_Duke.geojson into scripts/template.html -> parking_map.html."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
t = (ROOT / 'scripts/template.html').read_text(encoding='utf-8')
t = t.replace('__OSM__', (ROOT / 'OSM_Parking_Duke.geojson').read_text(encoding='utf-8'))
(ROOT / 'parking_map.html').write_text(t, encoding='utf-8')
print("wrote parking_map.html")
