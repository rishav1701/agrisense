"""Cache raw Earth Engine ERA5-Land daily values for a small AOI."""

from __future__ import annotations

import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.data.gee_auth import initialize_earth_engine
from src.data.sentinel_stac_assets import load_aoi_geometry

COLLECTION = "ECMWF/ERA5_LAND/DAILY_AGGR"
CATALOG = (
    "https://developers.google.com/earth-engine/datasets/catalog/"
    "ECMWF_ERA5_LAND_DAILY_AGGR"
)
BAND_UNITS = {
    "temperature_2m_min": "K",
    "temperature_2m_max": "K",
    "dewpoint_temperature_2m": "K",
    "surface_pressure": "Pa",
    "u_component_of_wind_10m": "m/s",
    "v_component_of_wind_10m": "m/s",
    "surface_solar_radiation_downwards_sum": "J/m^2",
    "total_precipitation_sum": "m",
}


def prepare_daily_cache(
    ee: Any, aoi: dict[str, Any], start: date, end: date
) -> dict[str, Any]:
    """Fetch raw daily collection values and record their source support.

    Args:
        ee: Initialized Earth Engine module.
        aoi: GeoJSON polygon or multipolygon in EPSG:4326.
        start: Inclusive UTC image date.
        end: Exclusive UTC image date.

    Returns:
        Source rows, metadata and sample-completeness diagnostics.

    Raises:
        ValueError: If the requested interval or provider response is invalid.
    """
    if start >= end:
        raise ValueError("Start date must precede the exclusive end date.")
    region = ee.Geometry(aoi, proj="EPSG:4326", geodesic=False)
    collection = (
        ee.ImageCollection(COLLECTION)
        .filterDate(start.isoformat(), end.isoformat())
        .filterBounds(region)
        .select(list(BAND_UNITS))
    )
    if collection.size().getInfo() == 0:
        raise ValueError("No ERA5-Land daily images in the requested interval.")

    projection = collection.first().projection().getInfo()
    table = collection.getRegion(
        geometry=region.bounds(),
        crs=projection["crs"],
        crsTransform=projection["transform"],
    ).getInfo()
    expected_header = ["id", "longitude", "latitude", "time", *BAND_UNITS]
    if not table or table[0] != expected_header or len(table) < 2:
        raise ValueError("Earth Engine returned no rows or unexpected columns.")

    rows = table[1:]
    seen_dates = set()
    for row in rows:
        if len(row) != len(expected_header):
            raise ValueError("Earth Engine returned an invalid image pixel row.")
        time_ms = row[3]
        if type(time_ms) not in (int, float) or not float(time_ms).is_integer():
            raise ValueError("Earth Engine returned an invalid image timestamp.")
        image_date = datetime.fromtimestamp(time_ms / 1000, tz=timezone.utc).date()
        if not start <= image_date < end:
            raise ValueError("An image timestamp falls outside the requested interval.")
        seen_dates.add(image_date)

    day_count = (end - start).days
    expected_dates = {start + timedelta(days=offset) for offset in range(day_count)}
    return {
        "collection": COLLECTION,
        "source_catalog": CATALOG,
        "requested_image_dates_utc": {
            "start": start.isoformat(),
            "end": end.isoformat(),
        },
        "aoi_geometry": aoi,
        "sampling_region": "AOI bounding rectangle",
        "native_projection": projection,
        "candidate_band_units": BAND_UNITS,
        "timestamp_unit": "Unix milliseconds from system:time_start",
        "image_dates_utc": [day.isoformat() for day in sorted(seen_dates)],
        "image_dates_without_rows_utc": [
            day.isoformat() for day in sorted(expected_dates - seen_dates)
        ],
        "null_cells_by_band": {
            band: sum(row[index] is None for row in rows)
            for index, band in enumerate(BAND_UNITS, start=4)
        },
        "negative_cells_by_flow_band": {
            band: sum(row[index] is not None and row[index] < 0 for row in rows)
            for index, band in enumerate(BAND_UNITS, start=4)
            if band.endswith("_sum")
        },
        "attribution": "Copernicus Climate Change Service information via Earth Engine",
        "limitations": [
            "Candidate raw inputs for review on the provider grid. Rectangle samples "
            "do not constitute an AOI average.",
            "Daily flow aggregates use the next day's first hourly step in the source "
            "construction. The original daily image timestamp and values are preserved.",
            "Negative flow values are flagged for review. No clipping, time-zone "
            "conversion, resampling, or ET0 calculation was applied.",
        ],
        "columns": expected_header,
        "rows": rows,
    }


def main() -> int:
    """Read an AOI and save an Earth Engine source cache with its diagnostics."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aoi", required=True, type=Path)
    parser.add_argument("--start-date", required=True, type=date.fromisoformat)
    parser.add_argument("--end-date", required=True, type=date.fromisoformat)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    if args.start_date >= args.end_date:
        parser.error("--start-date must precede the exclusive --end-date")
    if args.output.exists():
        parser.error("--output already exists")
    aoi = load_aoi_geometry(args.aoi)
    result = prepare_daily_cache(
        initialize_earth_engine(), aoi, args.start_date, args.end_date
    )
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        output.write(payload)
    print(f"Saved {len(result['rows'])} native-grid rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
