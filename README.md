# Duke: a Parking Lot in the Forest

An interactive [Leaflet](https://leafletjs.com/) map of parking at Duke University in Durham, NC, on OpenStreetMap tiles, and a scrolling story page built around it.

The story page (`index.html`) works like a story map: a parallax forest-to-parking-lot opening, an introduction with key figures, a multiple-choice question comparing Duke's parking area with Vatican City, the Magic Kingdom and the Durham Downtown Loop (answer: all of the above), the full-width map, and a call for less car dependence and better ways to commute to campus. It honors `prefers-reduced-motion` and `prefers-color-scheme`.

The map shows 121 Duke-related parking areas from OpenStreetMap, with their total area in the sidebar. An area is included if at least one of these is true:

- its center falls on a parcel owned by Duke University, Duke University Health System or Washington Duke Inn LLC, per Durham County property records
- its center is inside Duke's campus boundary in OpenStreetMap
- its OpenStreetMap `operator` tag names Duke

Click an area to see its OSM tags and which of these tests it passed.

The sidebar also notes that Duke Parking & Transportation manages almost 27,000 parking spaces ([IPI, 2018](https://www.masstransitmag.com/management/press-release/12415606/international-parking-institute-ipi-duke-university-parking-and-transportation-services-named-2018-parking-organization-of-the-year)), and compares the mapped total with three reference areas:

| Reference | Area | Source |
|---|---|---|
| Vatican City | 121 acres | Commonly cited figure; older sources give 0.44 km² (about 109 acres) |
| Disney World's Magic Kingdom | 107 acres | Commonly cited figure for the park itself |
| Inside the Durham Downtown Loop | 62 acres | Measured from OSM street centerlines (Morgan, Great Jones, Ramseur and Roxboro streets); perimeter about 1.3 miles |

The ratios are computed in the page from the total area, so they update when the map is rebuilt. The reference areas are set in `COMPARE` in `scripts/template.html` and in `REF` in `scripts/story_template.html`.

## View it

**Live story: <https://davidbradway.github.io/duke-a-parking-lot-in-the-forest/>**
(standalone map: <https://davidbradway.github.io/duke-a-parking-lot-in-the-forest/parking_map.html>)

Or open `index.html` or `parking_map.html` in a browser. All data is embedded in the pages, so no server is needed; an internet connection is needed for Leaflet and the map tiles.

The GitHub Actions workflow in `.github/workflows/pages.yml` publishes both pages to GitHub Pages on every push to `main`.

## Files

| File | What it is |
|---|---|
| `index.html` | The scrolling story page, with the parking areas embedded |
| `parking_map.html` | The standalone map, with the parking areas embedded |
| `OSM_Parking_Duke.geojson` | The 121 Duke-related OSM parking areas, with their OSM tags and a `duke_reasons` list |
| `scripts/` | Scripts that rebuild both files above |

## Rebuilding

The scripts need Python 3.9+ and nothing beyond the standard library. Run them from the repository root, in order:

```sh
python scripts/osm_fetch.py      # OSM API                  -> build/osm_parking.geojson
python scripts/fetch_parcels.py  # Durham County parcels    -> build/duke_parcels.geojson
python scripts/fetch_campus.py   # Nominatim                -> build/duke_campus.geojson
python scripts/filter_duke.py    # build/*.geojson          -> OSM_Parking_Duke.geojson
python scripts/build_map.py      # scripts/*template.html   -> parking_map.html, index.html
```

`build/` holds intermediate downloads and is not committed. Running the downloads again pulls current data, so the results may differ from the committed files.

The OSM and parcel downloads cover a fixed box (−78.9630 to −78.9100 longitude, 35.9915 to 36.0155 latitude): Duke's West, Central and East campuses plus nearby Duke-owned land, from the edge of Duke Forest to downtown Durham.

Known limitations:

- For the few parking areas mapped in OSM as multipolygons, only outer edges are drawn; holes are not cut out.
- The ownership and campus tests use each area's center point, so an area straddling a boundary counts only if its center is inside.
- Leased lots are not covered; leases do not appear in public property records.
- The total area counts each area's footprint once; if two areas overlap in OSM, the overlap is counted twice.

## Data sources and licenses

- **OpenStreetMap**: parking areas, campus boundary and map tiles. © OpenStreetMap contributors, available under the [Open Database License](https://www.openstreetmap.org/copyright). `OSM_Parking_Duke.geojson` is a derived database and is also under the ODbL.
- **Durham County Tax Administration**: [parcel ownership records](https://services2.arcgis.com/G5vR3cOjh6g2Ed8E/ArcGIS/rest/services/Parcels_NEW/FeatureServer), used only to filter OSM areas. No parcel data is published here.

The code in this repository is under the [MIT License](LICENSE). The license does not cover the data.
