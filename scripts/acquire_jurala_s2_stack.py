"""Download a tiled, provisional Sentinel-2 stack for the Jurala pilot.

The output is a diagnostic cache, not an accepted scientific handoff. It uses
EPSG:32643 at 20 m, per-UTC-date mosaics, SR scale 0.0001, and an SCL/source
mask. Each date is split into four rectangles to stay within download limits.
"""

from __future__ import annotations

import json
import math
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import ee
import requests

from src.data.sentinel_stac_assets import load_aoi_geometry

PROJECT_ID = "gen-lang-client-0019009833"
AOI_PATH = Path("config/study_area.geojson")
OUTPUT_ROOT = Path("data/cache/satellite-handoff/sentinel2")
START_DATE = "2021-08-27"
END_DATE = "2021-10-23"  # exclusive
TARGET_CRS = "EPSG:32643"
TARGET_SCALE_M = 20
EXCLUDED_SCL = [0, 1, 3, 7, 8, 9, 10, 11]


def _prepare_scene(image: Any) -> Any:
    """Scale reflectance and calculate masked NDVI/EVI plus validity."""
    scl = image.select("SCL")
    reflectance = image.select(["B2", "B4", "B8"]).multiply(0.0001)
    source_valid = image.select(["B2", "B4", "B8"]).mask().reduce(ee.Reducer.min())
    valid = scl.remap(EXCLUDED_SCL, [0] * len(EXCLUDED_SCL), 1).eq(1)
    valid = valid.And(source_valid)
    ndvi = reflectance.normalizedDifference(["B8", "B4"]).rename("NDVI")
    evi = reflectance.expression(
        "2.5 * ((n - r) / (n + 6 * r - 7.5 * b + 1))",
        {
            "n": reflectance.select("B8"),
            "r": reflectance.select("B4"),
            "b": reflectance.select("B2"),
        },
    ).rename("EVI")
    return ndvi.addBands(evi).addBands(valid.rename("valid").uint8()).updateMask(valid)


def _projected_bounds(aoi: Any) -> tuple[float, float, float, float]:
    """Return projected bounds snapped outward to the target pixel grid."""
    ring = aoi.transform(TARGET_CRS, TARGET_SCALE_M).bounds(
        TARGET_SCALE_M, TARGET_CRS
    ).coordinates().getInfo()[0]
    xs = [point[0] for point in ring]
    ys = [point[1] for point in ring]
    return (
        math.floor(min(xs) / TARGET_SCALE_M) * TARGET_SCALE_M,
        math.floor(min(ys) / TARGET_SCALE_M) * TARGET_SCALE_M,
        math.ceil(max(xs) / TARGET_SCALE_M) * TARGET_SCALE_M,
        math.ceil(max(ys) / TARGET_SCALE_M) * TARGET_SCALE_M,
    )


def main() -> int:
    """Acquire all scene dates as four masked GeoTIFF quadrants each."""
    ee.Initialize(project=PROJECT_ID)
    aoi = ee.Geometry(load_aoi_geometry(AOI_PATH))
    bounds = _projected_bounds(aoi)
    x0, y0, x1, y1 = bounds
    xm = math.floor(((x0 + x1) / 2) / TARGET_SCALE_M) * TARGET_SCALE_M
    ym = math.floor(((y0 + y1) / 2) / TARGET_SCALE_M) * TARGET_SCALE_M
    geographic_bounds = aoi.bounds(20).coordinates().getInfo()[0]
    xs = [point[0] for point in geographic_bounds]
    ys = [point[1] for point in geographic_bounds]
    query_geometry = ee.Geometry.Rectangle([min(xs), min(ys), max(xs), max(ys)])
    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(query_geometry)
        .filterDate(START_DATE, END_DATE)
    )
    timestamps = collection.aggregate_array("system:time_start").getInfo()
    dates = sorted(
        {
            datetime.fromtimestamp(ms / 1000, timezone.utc).date().isoformat()
            for ms in timestamps
        }
    )
    manifest: dict[str, Any] = {
        "source": "COPERNICUS/S2_SR_HARMONIZED",
        "aoi": str(AOI_PATH),
        "period_start_inclusive": START_DATE,
        "period_end_exclusive": END_DATE,
        "target_crs": TARGET_CRS,
        "target_pixel_size_m": TARGET_SCALE_M,
        "reflectance_scale": 0.0001,
        "scl_excluded_classes": EXCLUDED_SCL,
        "temporal_aggregation": "Mosaic by UTC acquisition date; no temporal compositing",
        "status": "provisional diagnostic cache; not an accepted handoff",
        "bounds_projected": bounds,
        "dates": [],
    }
    for day in dates:
        daily = collection.filterDate(day, ee.Date(day).advance(1, "day"))
        image = daily.map(_prepare_scene).mosaic().reproject(
            crs=TARGET_CRS, scale=TARGET_SCALE_M
        )
        output_dir = OUTPUT_ROOT / day
        output_dir.mkdir(parents=True, exist_ok=True)
        quadrants = [
            ("NW", x0, ym, xm, y1),
            ("NE", xm, ym, x1, y1),
            ("SW", x0, y0, xm, ym),
            ("SE", xm, y0, x1, ym),
        ]
        output_files = []
        for name, left, bottom, right, top in quadrants:
            output_path = output_dir / f"{name}.tif"
            if output_path.exists() and output_path.stat().st_size > 2048:
                output_files.append({"tile": name, "path": str(output_path)})
                continue
            region = ee.Geometry.Rectangle(
                [left, bottom, right, top], proj=TARGET_CRS, geodesic=False
            )
            url = image.getDownloadURL(
                {
                    "name": f"jurala_s2_{day}_{name}",
                    "region": region,
                    "crs": TARGET_CRS,
                    "scale": TARGET_SCALE_M,
                    "format": "GEO_TIFF",
                }
            )
            response = None
            for attempt in range(5):
                response = requests.get(url, timeout=240)
                if response.status_code not in {429, 500, 502, 503, 504}:
                    break
                time.sleep(2**attempt)
            assert response is not None
            response.raise_for_status()
            output_path.write_bytes(response.content)
            output_files.append(
                {"tile": name, "path": str(output_path), "bytes": len(response.content)}
            )
            print(f"{day} {name}: {len(response.content)} bytes", flush=True)
        manifest["dates"].append(
            {
                "date": day,
                "granule_count": daily.size().getInfo(),
                "mgrs_tiles": daily.aggregate_array("MGRS_TILE").getInfo(),
                "scene_cloud_pct": daily.aggregate_array(
                    "CLOUDY_PIXEL_PERCENTAGE"
                ).getInfo(),
                "files": output_files,
            }
        )
    manifest_path = OUTPUT_ROOT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
