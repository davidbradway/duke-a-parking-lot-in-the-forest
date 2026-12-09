"""Embed OSM_Parking_Duke.geojson into the page templates.

scripts/template.html       -> parking_map.html  (standalone map)
scripts/story_template.html -> index.html        (scrolling story page)
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
osm = (ROOT / 'OSM_Parking_Duke.geojson').read_text(encoding='utf-8')
for src, dst in [('scripts/template.html', 'parking_map.html'),
                 ('scripts/story_template.html', 'index.html')]:
    t = (ROOT / src).read_text(encoding='utf-8').replace('__OSM__', osm)
    (ROOT / dst).write_text(t, encoding='utf-8')
    print(f"wrote {dst}")
