"""Build a reproducible provisional CON-03 manifest from cached real rasters."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import rasterio

CACHE_ROOT = Path("data/cache/satellite-handoff")
OUTPUT_PATH = CACHE_ROOT / "CON03_jurala_kharif2021_provisional_manifest.json"


def _raster_grid(path: Path) -> dict[str, Any]:
    """Return georeferencing and band metadata read from a raster file."""
    with rasterio.open(path) as raster:
        return {
            "crs": raster.crs.to_string() if raster.crs else None,
            "transform": list(raster.transform)[:6],
            "shape": [raster.height, raster.width],
            "bounds": list(raster.bounds),
            "pixel_size": [abs(raster.transform.a), abs(raster.transform.e)],
            "band_count": raster.count,
            "band_descriptions": list(raster.descriptions),
            "dtypes": list(raster.dtypes),
            "nodata": raster.nodata,
        }


def _valid_mask_coverage(paths: list[Path], band_index: int) -> dict[str, Any]:
    """Calculate date-level valid-pixel counts for an explicit mask band."""
    dates = []
    for path in paths:
        with rasterio.open(path) as raster:
            mask_values = raster.read(band_index)
            inside_aoi = np.isfinite(mask_values) & (mask_values >= 0)
            valid = inside_aoi & (mask_values > 0)
            aoi_pixels = int(np.count_nonzero(inside_aoi))
            valid_pixels = int(np.count_nonzero(valid))
            dates.append(
                {
                    "date": path.stem,
                    "valid_pixels": valid_pixels,
                    "aoi_grid_pixels": aoi_pixels,
                    "bounding_grid_pixels": int(valid.size),
                    "valid_fraction": valid_pixels / aoi_pixels if aoi_pixels else 0.0,
                }
            )
    fractions = [item["valid_fraction"] for item in dates]
    return {
        "dates": dates,
        "summary": {
            "date_count": len(dates),
            "valid_fraction_min": min(fractions) if fractions else None,
            "valid_fraction_mean": float(np.mean(fractions)) if fractions else None,
            "valid_fraction_max": max(fractions) if fractions else None,
        },
    }


def main() -> int:
    """Inspect actual source manifests and rasters, then write a local handoff."""
    s1_root = CACHE_ROOT / "sentinel1"
    s2_root = CACHE_ROOT / "sentinel2"
    era_root = CACHE_ROOT / "era5land"
    s1_manifest = json.loads((s1_root / "manifest.json").read_text(encoding="utf-8"))
    s2_manifest = json.loads((s2_root / "manifest.json").read_text(encoding="utf-8"))
    era_manifest = json.loads((era_root / "manifest.json").read_text(encoding="utf-8"))
    s1_paths = sorted((s1_root / "products").glob("2021-*.tif"))
    s2_paths = sorted((s2_root / "products").glob("2021-*.tif"))
    era_paths = sorted(era_root.glob("2021-*.tif"))
    if not (s1_paths and s2_paths and era_paths):
        raise FileNotFoundError("All three source caches must contain dated GeoTIFFs")

    s1_grid = _raster_grid(s1_paths[0])
    s2_grid = _raster_grid(s2_paths[0])
    era_grid = _raster_grid(era_paths[0])
    same_satellite_grid = (
        s1_grid["crs"] == s2_grid["crs"]
        and s1_grid["shape"] == s2_grid["shape"]
        and s1_grid["transform"] == s2_grid["transform"]
    )
    s2_coverage = _valid_mask_coverage(s2_paths, band_index=3)
    s1_coverage = _valid_mask_coverage(s1_paths, band_index=4)
    with rasterio.open(era_paths[0]) as raster:
        era_aoi_pixels = int(np.count_nonzero(raster.read(1) != raster.nodata))
        era_grid_pixels = raster.width * raster.height
    manifest = {
        "contract": "CON-03 provisional observed-data handoff",
        "status": "provisional; not accepted pending P3 integration, reviewer approval, and S2 coverage decision",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "aoi": "config/study_area.geojson",
        "requested_interval": {
            "start_inclusive": "2021-08-27",
            "end_exclusive": "2021-10-23",
        },
        "temporal_convention": "Original UTC acquisition/valid dates retained; no cross-sensor timestamp synchronization, interpolation, or temporal compositing.",
        "sources": [
            {
                "name": "Sentinel-2 L2A SR Harmonized",
                "collection": s2_manifest.get("source"),
                "manifest": "data/cache/satellite-handoff/sentinel2/manifest.json",
                "date_count": len(s2_paths),
                "timestamps": [path.stem for path in s2_paths],
                "grid": s2_grid,
                "features": ["NDVI", "EVI", "valid_observation_mask"],
                "reflectance_scale_applied": s2_manifest.get("reflectance_scale"),
                "quality_mask": {
                    "scl_excluded_classes": s2_manifest.get("scl_excluded_classes"),
                    "also_requires_source_band_mask": True,
                    "coverage": s2_coverage,
                },
                "limitations": [
                    "Source bands B2, B4, B8 and SCL have differing native spacing; index outputs are on the provisional 20 m grid.",
                    "S2 valid fractions are low and vary strongly by date; valid pixels do not form a complete seasonal stack.",
                ],
            },
            {
                "name": "Sentinel-1 GRD",
                "collection": s1_manifest.get("source"),
                "manifest": "data/cache/satellite-handoff/sentinel1/manifest.json",
                "date_count": len(s1_paths),
                "timestamps": [path.stem for path in s1_paths],
                "grid": s1_grid,
                "features": [
                    {"name": "VV_dB", "units": "dB"},
                    {"name": "VH_dB", "units": "dB"},
                    {
                        "name": "VH_VV_linear_ratio",
                        "units": "unitless",
                        "formula": "10**((VH_dB - VV_dB)/10)",
                    },
                    {"name": "valid_observation_mask", "units": "boolean"},
                ],
                "orbit_pass": "DESCENDING",
                "relative_orbit": 165,
                "additional_speckle_filter": "none",
                "coverage": s1_coverage,
                "limitations": [
                    "Five acquisitions only; descending relative orbit 165.",
                    "Speckle-filter choice remains unreviewed; source GRD backscatter is not field moisture.",
                    "A valid-mask fraction of 1.0 is raster support, not proof of field-scale effective resolution.",
                ],
            },
            {
                "name": "ERA5-Land daily aggregates",
                "collection": era_manifest.get("source"),
                "manifest": "data/cache/satellite-handoff/era5land/manifest.json",
                "date_count": len(era_paths),
                "timestamps": [path.stem for path in era_paths],
                "grid": era_grid,
                "source_nominal_pixel_size_m": era_manifest.get(
                    "source_nominal_pixel_size_m"
                ),
                "output_grid": era_manifest.get("download_grid"),
                "variables": era_manifest.get("bands"),
                "aoi_center_pixel_count": era_aoi_pixels,
                "raster_grid_pixel_count": era_grid_pixels,
                "limitations": [
                    "Coarse reanalysis; only grid-cell centers inside the AOI are retained in the local mask.",
                    "Download scale and geographic affine transform are recorded; this output is near, but not exactly on, the source affine grid.",
                    "No ET0, ETc, water balance, or advisory was computed.",
                ],
            },
        ],
        "grid_decisions": {
            "satellite_grid": s2_grid,
            "sentinel1_sentinel2_exact_registration_match": same_satellite_grid,
            "weather_grid": era_grid,
            "weather_reprojection_to_satellite_grid": False,
        },
        "processing": {
            "sentinel2_script": "scripts/acquire_jurala_s2_stack.py",
            "sentinel1_acquisition": "Local Earth Engine acquisition recorded in the Sentinel-1 manifest; no tracked seasonal acquisition script is yet present.",
            "era5land_script": "scripts/acquire_jurala_era5land.py",
            "provenance_builder": "scripts/build_jurala_seasonal_manifest.py",
        },
        "limitations": [
            "This is a source-data inventory and registration check; it is not a reviewed scientific handoff.",
            "The satellite analysis grid is provisional EPSG:32643 at 20 m; common-grid choice has not been reviewed by Member A.",
            "P3 end-to-end contract integration is not present in this workspace.",
            "The configured AOI area attributes remain unreconciled; no authoritative acreage is asserted.",
        ],
    }
    OUTPUT_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(OUTPUT_PATH),
                "S1_dates": len(s1_paths),
                "S2_dates": len(s2_paths),
                "ERA5_daily_records": len(era_paths),
                "satellite_grid_match": same_satellite_grid,
                "S2_valid_fraction_mean": s2_coverage["summary"]["valid_fraction_mean"],
                "ERA5_AOI_center_pixels": era_aoi_pixels,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
