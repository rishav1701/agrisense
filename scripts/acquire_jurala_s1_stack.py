"""Acquire a provisional single-orbit Sentinel-1 stack for Jurala."""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import ee
import numpy as np
import rasterio
import requests
from rasterio.features import geometry_mask
from rasterio.merge import merge

from src.data.sentinel_stac_assets import load_aoi_geometry

PROJECT_ID = "gen-lang-client-0019009833"
AOI_PATH = Path("config/study_area.geojson")
OUTPUT_ROOT = Path("data/cache/satellite-handoff/sentinel1")
START_DATE = "2021-08-27"
END_DATE = "2021-10-23"  # exclusive
TARGET_CRS = "EPSG:32643"
TARGET_SCALE_M = 20
ORBIT_PASS = "DESCENDING"
RELATIVE_ORBIT = 165
BANDS = ("VV_dB", "VH_dB", "VH_VV_linear_ratio", "valid_observation_mask")


def _projected_bounds(aoi: Any) -> tuple[float, float, float, float]:
    """Return the AOI bounds snapped to the provisional projected grid."""
    ring = (
        aoi.transform(TARGET_CRS, TARGET_SCALE_M)
        .bounds(TARGET_SCALE_M, TARGET_CRS)
        .coordinates()
        .getInfo()[0]
    )
    xs = [point[0] for point in ring]
    ys = [point[1] for point in ring]
    return (
        math.floor(min(xs) / TARGET_SCALE_M) * TARGET_SCALE_M,
        math.floor(min(ys) / TARGET_SCALE_M) * TARGET_SCALE_M,
        math.ceil(max(xs) / TARGET_SCALE_M) * TARGET_SCALE_M,
        math.ceil(max(ys) / TARGET_SCALE_M) * TARGET_SCALE_M,
    )


def _prepare_scene(image: Any) -> Any:
    """Retain calibrated dB bands and add an explicitly linear VH/VV ratio."""
    vv = image.select("VV")
    vh = image.select("VH")
    valid = vv.mask().And(vh.mask())
    ratio = (
        ee.Image.constant(10)
        .pow(vh.subtract(vv).divide(10))
        .rename("VH_VV_linear_ratio")
    )
    return (
        vv.rename("VV_dB")
        .addBands(vh.rename("VH_dB"))
        .addBands(ratio)
        .addBands(valid.rename("valid_observation_mask").uint8())
        .updateMask(valid)
    )


def _download(url: str, path: Path) -> int:
    """Download one Earth Engine tile with bounded transient retries."""
    for attempt in range(5):
        response = requests.get(url, timeout=240)
        if response.status_code not in {429, 500, 502, 503, 504}:
            response.raise_for_status()
            path.write_bytes(response.content)
            return len(response.content)
        if attempt == 4:
            response.raise_for_status()
        time.sleep(2**attempt)
    raise RuntimeError("unreachable retry state")


def _mosaic_tiles(
    tile_paths: list[Path], output_path: Path, aoi_geometry: dict[str, object]
) -> dict[str, Any]:
    """Mosaic quadrants and set cells outside the AOI to nodata."""
    with ExitStack() as stack:
        datasets = [stack.enter_context(rasterio.open(path)) for path in tile_paths]
        crs = datasets[0].crs
        # The first quadrant defines the output pixel spacing.
        resolution = (datasets[0].res[0], datasets[0].res[1])
        arrays, transform = merge(
            datasets,
            bounds=None,
            res=resolution,
            nodata=-9999,
        )
        inside = geometry_mask(
            [aoi_geometry],
            out_shape=(arrays.shape[1], arrays.shape[2]),
            transform=transform,
            invert=True,
            all_touched=False,
        )
        arrays[:, ~inside] = -9999
        profile = {
            "driver": "GTiff",
            "height": arrays.shape[1],
            "width": arrays.shape[2],
            "count": arrays.shape[0],
            "dtype": arrays.dtype,
            "crs": crs,
            "transform": transform,
            "nodata": -9999,
            "compress": "deflate",
            "predictor": 3,
        }
        temporary = output_path.with_name(f"{output_path.stem}.tmp.tif")
        with rasterio.open(temporary, "w", **profile) as destination:
            destination.write(arrays)
            for index, name in enumerate(BANDS, start=1):
                destination.set_band_description(index, name)
            destination.update_tags(
                orbit_pass=ORBIT_PASS,
                relative_orbit=RELATIVE_ORBIT,
                additional_speckle_filter="none",
                ratio_definition="10**((VH_dB - VV_dB)/10)",
            )
        os.replace(temporary, output_path)
        return {
            "crs": crs.to_string() if crs else None,
            "transform": list(transform)[:6],
            "shape": [arrays.shape[1], arrays.shape[2]],
            "aoi_center_pixels": int(np.count_nonzero(inside)),
        }


def main() -> int:
    """Acquire scene dates, reusing existing local tiles and products."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force-download",
        action="store_true",
        help="Redownload all quadrants even when local files already exist.",
    )
    args = parser.parse_args()
    ee.Initialize(project=PROJECT_ID)
    aoi_geojson = load_aoi_geometry(AOI_PATH)
    aoi = ee.Geometry(aoi_geojson)
    x0, y0, x1, y1 = _projected_bounds(aoi)
    xm = math.floor(((x0 + x1) / 2) / TARGET_SCALE_M) * TARGET_SCALE_M
    ym = math.floor(((y0 + y1) / 2) / TARGET_SCALE_M) * TARGET_SCALE_M
    collection = (
        ee.ImageCollection("COPERNICUS/S1_GRD")
        .filterBounds(aoi)
        .filterDate(START_DATE, END_DATE)
        .filter(ee.Filter.eq("instrumentMode", "IW"))
        .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VV"))
        .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH"))
        .filter(ee.Filter.eq("orbitProperties_pass", ORBIT_PASS))
        .filter(ee.Filter.eq("relativeOrbitNumber_start", RELATIVE_ORBIT))
    )
    timestamps = collection.aggregate_array("system:time_start").getInfo()
    dates = sorted(
        {
            datetime.fromtimestamp(value / 1000, timezone.utc).date().isoformat()
            for value in timestamps
        }
    )
    manifest: dict[str, Any] = {
        "source": "COPERNICUS/S1_GRD",
        "source_catalog": "https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S1_GRD",
        "aoi": str(AOI_PATH),
        "period": [START_DATE, END_DATE],
        "target_crs": TARGET_CRS,
        "scale_m": TARGET_SCALE_M,
        "filter_choices": {
            "instrument_mode": "IW",
            "polarizations": ["VV", "VH"],
            "orbit_pass": ORBIT_PASS,
            "relative_orbit": RELATIVE_ORBIT,
            "additional_speckle_filter": "none",
        },
        "band_semantics": [
            {"name": "VV_dB", "source_band": "VV", "units": "dB"},
            {"name": "VH_dB", "source_band": "VH", "units": "dB"},
            {
                "name": "VH_VV_linear_ratio",
                "units": "unitless",
                "formula": "10**((VH_dB - VV_dB)/10)",
            },
            {"name": "valid_observation_mask", "units": "boolean"},
        ],
        "temporal_aggregation": "No temporal compositing; one UTC acquisition-date record per date.",
        "status": "provisional diagnostic package; requires reviewer and common-grid approval",
        "dates": [],
    }
    quadrants = [
        ("NW", x0, ym, xm, y1),
        ("NE", xm, ym, x1, y1),
        ("SW", x0, y0, xm, ym),
        ("SE", xm, y0, x1, ym),
    ]
    for day in dates:
        daily = collection.filterDate(day, ee.Date(day).advance(1, "day"))
        image = (
            daily.map(_prepare_scene)
            .mosaic()
            .reproject(crs=TARGET_CRS, scale=TARGET_SCALE_M)
        )
        output_dir = OUTPUT_ROOT / day
        output_dir.mkdir(parents=True, exist_ok=True)
        tile_files = []
        for name, left, bottom, right, top in quadrants:
            tile_path = output_dir / f"{name}.tif"
            if (
                args.force_download
                or not tile_path.exists()
                or tile_path.stat().st_size <= 2048
            ):
                region = ee.Geometry.Rectangle(
                    [left, bottom, right, top], proj=TARGET_CRS, geodesic=False
                )
                url = image.getDownloadURL(
                    {
                        "name": f"jurala_s1_{day}_{name}",
                        "region": region,
                        "crs": TARGET_CRS,
                        "scale": TARGET_SCALE_M,
                        "format": "GEO_TIFF",
                    }
                )
                size = _download(url, tile_path)
            else:
                size = tile_path.stat().st_size
            tile_files.append({"tile": name, "path": str(tile_path), "bytes": size})

        product_path = OUTPUT_ROOT / "products" / f"{day}.tif"
        product_path.parent.mkdir(parents=True, exist_ok=True)
        grid = None
        if args.force_download or not product_path.exists():
            grid = _mosaic_tiles(
                [output_dir / f"{name}.tif" for name, *_ in quadrants],
                product_path,
                aoi_geojson,
            )
        with rasterio.open(product_path) as product:
            if grid is None:
                grid = {
                    "crs": product.crs.to_string() if product.crs else None,
                    "transform": list(product.transform)[:6],
                    "shape": [product.height, product.width],
                    "aoi_center_pixels": int(np.count_nonzero(product.read(4) > 0)),
                }
        manifest["dates"].append(
            {
                "date": day,
                "scene_count": daily.size().getInfo(),
                "system_index": daily.aggregate_array("system:index").getInfo(),
                "acquisition_time_ms": daily.aggregate_array(
                    "system:time_start"
                ).getInfo(),
                "passes": daily.aggregate_array("orbitProperties_pass").getInfo(),
                "relative_orbits": daily.aggregate_array(
                    "relativeOrbitNumber_start"
                ).getInfo(),
                "instrument_modes": daily.aggregate_array("instrumentMode").getInfo(),
                "polarizations": daily.aggregate_array(
                    "transmitterReceiverPolarisation"
                ).getInfo(),
                "grid": grid,
                "tiles": tile_files,
                "product": str(product_path),
            }
        )
        print(f"{day}: {len(tile_files)} local tiles; {product_path}", flush=True)
    manifest["retrieved_at_utc"] = datetime.now(timezone.utc).isoformat()
    manifest_path = OUTPUT_ROOT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
