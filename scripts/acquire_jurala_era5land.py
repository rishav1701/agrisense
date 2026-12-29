"""Acquire daily ERA5-Land inputs for the Jurala Kharif 2021 pilot.

The downloaded GeoTIFFs remain in the ignored local data cache. This script
preserves the variables in their source units and does not derive ET0, ETc,
soil moisture, crop stress, or irrigation advice.
"""

from __future__ import annotations

import json
import os
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import ee
import numpy as np
import rasterio
import requests
from rasterio.features import geometry_mask

from src.data.sentinel_stac_assets import load_aoi_geometry

PROJECT_ID = "gen-lang-client-0019009833"
AOI_PATH = Path("config/study_area.geojson")
OUTPUT_ROOT = Path("data/cache/satellite-handoff/era5land")
START_DATE = date(2021, 8, 27)
END_DATE = date(2021, 10, 23)  # exclusive
COLLECTION_ID = "ECMWF/ERA5_LAND/DAILY_AGGR"
NOMINAL_SCALE_M = 11_132
BANDS = (
    "temperature_2m",
    "temperature_2m_min",
    "temperature_2m_max",
    "dewpoint_temperature_2m",
    "surface_pressure",
    "u_component_of_wind_10m",
    "v_component_of_wind_10m",
    "total_precipitation_sum",
    "surface_net_solar_radiation_sum",
    "surface_net_thermal_radiation_sum",
)
BAND_UNITS = {
    "temperature_2m": "K",
    "temperature_2m_min": "K",
    "temperature_2m_max": "K",
    "dewpoint_temperature_2m": "K",
    "surface_pressure": "Pa",
    "u_component_of_wind_10m": "m s-1",
    "v_component_of_wind_10m": "m s-1",
    "total_precipitation_sum": "m water equivalent per daily accumulation",
    "surface_net_solar_radiation_sum": "J m-2 per daily accumulation",
    "surface_net_thermal_radiation_sum": "J m-2 per daily accumulation",
}
BAND_DESCRIPTIONS = tuple(BAND_UNITS)


def _download(url: str, destination: Path) -> int:
    """Download a small Earth Engine GeoTIFF with bounded transient retries."""
    for attempt in range(5):
        response = requests.get(url, timeout=180)
        if response.status_code not in {429, 500, 502, 503, 504}:
            response.raise_for_status()
            destination.write_bytes(response.content)
            return len(response.content)
        if attempt == 4:
            response.raise_for_status()
        time.sleep(2**attempt)
    raise RuntimeError("unreachable retry state")


def _apply_aoi_mask(path: Path, geometry: dict[str, object]) -> dict[str, object]:
    """Mask pixels whose centers lie outside the AOI and record actual grid info."""
    temporary_path = path.with_name(f"{path.stem}.masked.tif")
    with rasterio.open(path) as source:
        values = source.read()
        inside = geometry_mask(
            [geometry],
            out_shape=(source.height, source.width),
            transform=source.transform,
            invert=True,
            all_touched=False,
        )
        values[:, ~inside] = -9999
        profile = source.profile.copy()
        profile.update(nodata=-9999)
        grid = {
            "crs": source.crs.to_string() if source.crs else None,
            "transform": list(source.transform)[:6],
            "shape": [source.height, source.width],
            "aoi_center_pixels": int(np.count_nonzero(inside)),
            "bbox_pixels": int(inside.size),
            "pixel_spacing_degrees": [abs(source.transform.a), abs(source.transform.e)],
            "resampling": "Earth Engine default nearest-neighbor at requested nominal scale",
        }
    with rasterio.open(temporary_path, "w", **profile) as destination:
        destination.write(values)
        for index, name in enumerate(BAND_DESCRIPTIONS, start=1):
            destination.set_band_description(index, name)
        destination.update_tags(
            aoi_mask="pixel centers outside configured AOI set to nodata",
            source_collection=COLLECTION_ID,
        )
    os.replace(temporary_path, path)
    return grid


def main() -> int:
    """Download one multiband daily image per UTC day and write provenance."""
    ee.Initialize(project=PROJECT_ID)
    aoi_geojson = load_aoi_geometry(AOI_PATH)
    aoi = ee.Geometry(aoi_geojson)
    collection = ee.ImageCollection(COLLECTION_ID)
    first = ee.Image(collection.first())
    projection = first.select("temperature_2m").projection().getInfo()
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUTPUT_ROOT / "manifest.json"
    manifest: dict[str, Any] = {
        "source": COLLECTION_ID,
        "source_catalog": "https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR",
        "aoi": str(AOI_PATH),
        "period_start_inclusive": START_DATE.isoformat(),
        "period_end_exclusive": END_DATE.isoformat(),
        "timestamps": "UTC daily aggregate image timestamps",
        "source_nominal_pixel_size_m": NOMINAL_SCALE_M,
        "source_projection": projection,
        "download_crs": "EPSG:4326",
        "download_scale_m": NOMINAL_SCALE_M,
        "bands": [{"name": name, "units": BAND_UNITS[name]} for name in BANDS],
        "aggregation": "Daily source aggregates; no temporal resampling or gap filling",
        "limitations": [
            "ERA5-Land is a coarse meteorological reanalysis; resampling does not add local detail.",
            "This download script does not derive FAO-56 ET0 or water-balance estimates.",
            "P4 remains provisional until P3 integration and the shared product handoff are reviewed.",
        ],
        "citation": "Muñoz Sabater, J. (2019), ERA5-Land, Copernicus Climate Change Service (C3S), doi:10.24381/cds.68d2bb30",
        "dates": [],
    }
    day = START_DATE
    while day < END_DATE:
        next_day = day + timedelta(days=1)
        image = (
            ee.Image(
                collection.filterDate(day.isoformat(), next_day.isoformat()).first()
            )
            .select(list(BANDS))
            .clip(aoi)
        )
        output_path = OUTPUT_ROOT / f"{day.isoformat()}.tif"
        if output_path.exists() and output_path.stat().st_size > 1024:
            size = output_path.stat().st_size
        else:
            url = image.getDownloadURL(
                {
                    "name": f"jurala_era5land_{day.isoformat()}",
                    "region": aoi,
                    "crs": "EPSG:4326",
                    "scale": NOMINAL_SCALE_M,
                    "format": "GEO_TIFF",
                    "filePerBand": False,
                }
            )
            size = _download(url, output_path)
        manifest["dates"].append(
            {
                "date": day.isoformat(),
                "timestamp_ms": image.get("system:time_start").getInfo(),
                "path": str(output_path),
                "bytes": size,
            }
        )
        manifest["download_grid"] = _apply_aoi_mask(output_path, aoi_geojson)
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"{day.isoformat()}: {size} bytes", flush=True)
        day = next_day
    manifest["status"] = "provisional acquisition; pending integration and review"
    manifest["retrieved_at_utc"] = datetime.now(timezone.utc).isoformat()
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
