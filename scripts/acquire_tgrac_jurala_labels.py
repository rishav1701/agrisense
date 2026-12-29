"""Acquire the public TGRAC crop labels overlapping the Jurala pilot AOI."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SOURCE_URL = (
    "https://tgrac.telangana.gov.in/arcgis/rest/services/Agri2/"
    "Agriculture2_CropAnalysis_Layers/MapServer/8/query"
)
AOI_PATH = Path("config/study_area.geojson")
OUTPUT_PATH = Path("data/cache/satellite-handoff/labels/tgrac_layer8_jurala_2021.json")
START_DATE = date(2021, 8, 27)
END_DATE = date(2021, 10, 23)  # exclusive
STATUS = "Crop is present and clearly identifiable"


def _ring_contains(point: tuple[float, float], ring: list[list[float]]) -> bool:
    """Return whether a coordinate is inside a GeoJSON ring."""
    x, y = point
    inside = False
    for index, first in enumerate(ring):
        second = ring[(index + 1) % len(ring)]
        if (first[1] > y) != (second[1] > y) and x < (
            (second[0] - first[0]) * (y - first[1]) / (second[1] - first[1]) + first[0]
        ):
            inside = not inside
    return inside


def _polygon_covers(point: tuple[float, float], rings: list[list[list[float]]]) -> bool:
    """Return whether a point is inside a polygon, excluding hole interiors."""
    return (
        bool(rings)
        and _ring_contains(point, rings[0])
        and not any(_ring_contains(point, hole) for hole in rings[1:])
    )


def _geometry_covers(point: tuple[float, float], geometry: dict[str, object]) -> bool:
    """Return whether a point is inside a GeoJSON Polygon or MultiPolygon."""
    geometry_type = geometry["type"]
    coordinates = geometry["coordinates"]
    if geometry_type == "Polygon":
        return _polygon_covers(point, coordinates)
    if geometry_type == "MultiPolygon":
        return any(_polygon_covers(point, polygon) for polygon in coordinates)
    raise ValueError(f"Unsupported AOI geometry: {geometry_type}")


def _query_records() -> list[dict[str, object]]:
    """Fetch only required non-identifying label and location attributes."""
    parameters = urlencode(
        {
            "where": "UPPER(distname) = 'WANAPARTHY'",
            "outFields": (
                "FID,today,distname,mandname,villname,purecrop_n,a_status_1,"
                "a_gpslatit,a_gpslongi"
            ),
            "returnGeometry": "false",
            "resultRecordCount": "1000",
            "f": "json",
        }
    )
    request = Request(
        f"{SOURCE_URL}?{parameters}",
        headers={"User-Agent": "AgriSense-read-only-label-acquisition/1.0"},
    )
    with urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if "error" in payload:
        raise RuntimeError(f"TGRAC query failed: {payload['error']}")
    return payload.get("features", [])


def main() -> int:
    """Write source labels in the study window to the ignored local cache."""
    aoi_document = json.loads(AOI_PATH.read_text(encoding="utf-8"))
    aoi = aoi_document["features"][0]["geometry"]
    selected: list[dict[str, object]] = []
    for feature in _query_records():
        attributes = feature.get("attributes", {})
        raw_label = str(attributes.get("purecrop_n") or "").strip()
        if attributes.get("a_status_1") != STATUS or not raw_label:
            continue
        try:
            longitude = float(attributes["a_gpslongi"])
            latitude = float(attributes["a_gpslatit"])
            timestamp_ms = int(attributes["today"])
        except (KeyError, TypeError, ValueError):
            continue
        if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
            continue
        if longitude == 0 and latitude == 0:
            continue
        observed_date = datetime.fromtimestamp(timestamp_ms / 1000, timezone.utc).date()
        if not START_DATE <= observed_date < END_DATE:
            continue
        if not _geometry_covers((longitude, latitude), aoi):
            continue
        selected.append(
            {
                "source_feature_id": attributes.get("FID"),
                "date": observed_date.isoformat(),
                "mandal": attributes.get("mandname"),
                "village": attributes.get("villname"),
                "raw_label": raw_label,
                "longitude": longitude,
                "latitude": latitude,
            }
        )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(
            {
                "source": SOURCE_URL,
                "source_query": "district WANAPARTHY; selected AOI/date/status filter",
                "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                "study_window": {
                    "start_inclusive": START_DATE.isoformat(),
                    "end_exclusive": END_DATE.isoformat(),
                },
                "source_label_field": "purecrop_n (raw bilingual string retained)",
                "status_field": "a_status_1",
                "location_fields": ["a_gpslatit", "a_gpslongi"],
                "point_filter": "explicit GPS attributes covered by configured AOI",
                "count": len(selected),
                "features": selected,
                "limitations": [
                    "The source does not document GPS positional accuracy.",
                    "Current service contents differ slightly from the prior audited snapshot.",
                    "A crop label is a sampled point label, not a field polygon.",
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(selected)} TGRAC points to {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
