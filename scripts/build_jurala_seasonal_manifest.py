"""Build a reproducible provisional CON-03 manifest from cached real rasters."""

from __future__ import annotations

import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.windows import Window

from src.data.sentinel_stac_assets import load_aoi_geometry

CACHE_ROOT = Path("data/cache/satellite-handoff")
OUTPUT_PATH = CACHE_ROOT / "CON03_jurala_kharif2021_provisional_manifest.json"
AOI_PATH = Path("config/study_area.geojson")
START = date(2021, 8, 27)
END = date(2021, 10, 23)
COLLECTIONS = {
    "sentinel1": "COPERNICUS/S1_GRD",
    "sentinel2": "COPERNICUS/S2_SR_HARMONIZED",
    "era5land": "ECMWF/ERA5_LAND/DAILY_AGGR",
}
S1_BANDS = ("VV_dB", "VH_dB", "VH_VV_linear_ratio", "valid_observation_mask")
S2_BANDS = ("NDVI", "EVI", "valid_observation_mask")


def _inventory(root: Path, sensor: str) -> tuple[dict[str, Any], list[Path]]:
    """Require a one-to-one match between declared dates and local products."""
    folder = root / sensor
    source = json.loads((folder / "manifest.json").read_bytes())
    if source["source"] != COLLECTIONS[sensor]:
        raise ValueError(f"{sensor}: unexpected collection")
    if PurePosixPath(source["aoi"].replace("\\", "/")) != PurePosixPath(
        AOI_PATH.as_posix()
    ):
        raise ValueError(f"{sensor}: unexpected AOI reference")
    period = (
        source["period"]
        if sensor == "sentinel1"
        else [source["period_start_inclusive"], source["period_end_exclusive"]]
    )
    if period != [START.isoformat(), END.isoformat()]:
        raise ValueError(f"{sensor}: incorrect study interval")
    directory = folder if sensor == "era5land" else folder / "products"
    declared = set()
    for record in source["dates"]:
        day = date.fromisoformat(record["date"])
        if (
            not START <= day < END
            or day.isoformat() != record["date"]
            or day in declared
        ):
            raise ValueError(f"{sensor}: duplicate or out-of-interval date {day}")
        if sensor == "era5land":
            stamp = datetime.fromtimestamp(record["timestamp_ms"] / 1000, timezone.utc)
            if stamp.date() != day:
                raise ValueError(f"{sensor}: timestamp disagrees with {day}")
        if sensor != "sentinel2":
            path = record["path" if sensor == "era5land" else "product"]
            if PurePosixPath(path.replace("\\", "/")) != PurePosixPath(
                directory.as_posix(), f"{day}.tif"
            ):
                raise ValueError(f"{sensor}: product path disagrees with {day}")
        declared.add(day)
    if not declared:
        raise ValueError(f"{sensor}: no declared acquisitions")
    expected = {f"{day}.tif" for day in declared}
    actual = {path.name for path in directory.glob("*.tif") if path.is_file()}
    if actual != expected:
        raise ValueError(
            f"{sensor}: missing products {sorted(expected - actual)}, "
            f"undeclared products {sorted(actual - expected)}"
        )
    return source, [directory / name for name in sorted(expected)]


def _raster_grid(path: Path) -> dict[str, Any]:
    """Return georeferencing and band metadata read from a raster file."""
    with rasterio.open(path) as raster:
        # Legacy products lack date tags. When present, the tag must match
        # the declared filename so a renamed mosaic cannot silently pass.
        acquired = raster.tags().get("acquisition_date")
        if acquired is not None and acquired != path.stem:
            raise ValueError(f"{path}: acquisition date tag disagrees with filename")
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


def _check_grid(
    path: Path, grid: dict[str, Any], source: dict[str, Any], record: dict[str, Any]
) -> None:
    """Validate actual registration and expected band order against the producer."""
    if source["source"] == COLLECTIONS["era5land"]:
        bands = tuple(item["name"] for item in source["bands"])
        crs = source["download_crs"]
        declared = source["download_grid"]
    else:
        crs = source["target_crs"]
        if source["source"] == COLLECTIONS["sentinel1"]:
            bands = S1_BANDS
            declared = record["grid"]
            scale = source["scale_m"]
        else:
            bands = S2_BANDS
            declared = {"bounds": source["bounds_projected"]}
            scale = source["target_pixel_size_m"]
        if grid["pixel_size"] != [scale, scale]:
            raise ValueError(f"{path}: unexpected pixel spacing")
    if not crs or grid["crs"] != crs:
        raise ValueError(f"{path}: unexpected or missing CRS")
    fields = (
        ("bounds",)
        if source["source"] == COLLECTIONS["sentinel2"]
        else ("crs", "transform", "shape")
    )
    for key in fields:
        if grid[key] != declared.get(key):
            raise ValueError(f"{path}: {key} disagrees with acquisition grid")
    if tuple(grid["band_descriptions"]) != bands or len(set(bands)) != len(bands):
        raise ValueError(f"{path}: unexpected band order")


def _count_valid(
    path: Path, inside: np.ndarray, *, weather: bool
) -> tuple[int, dict[str, int]]:
    """Count finite unmasked observations in strips, without loading a season."""
    valid_pixels = 0
    band_counts: dict[str, int] = {}
    with rasterio.open(path) as raster:
        for row in range(0, raster.height, 256):
            window = Window(0, row, raster.width, min(256, raster.height - row))
            footprint = inside[window.toslices()]
            data = raster.read(window=window, masked=True)
            usable = np.isfinite(data.data) & ~np.ma.getmaskarray(data)
            if weather:
                for name, band in zip(raster.descriptions, usable, strict=True):
                    band_counts[name] = band_counts.get(name, 0) + int(
                        np.count_nonzero(band & footprint)
                    )
                valid = usable.all(axis=0) & footprint
            else:
                flags = data.data[-1]
                if np.any(usable[-1] & (flags != 0) & (flags != 1)):
                    raise ValueError(f"{path}: non-binary satellite mask")
                valid = usable[-1] & (flags == 1)
                if np.any(valid & ~footprint):
                    raise ValueError(f"{path}: valid satellite pixels outside AOI")
                if np.any(valid & ~usable[:-1].all(axis=0)):
                    raise ValueError(f"{path}: valid flag on missing satellite data")
            valid_pixels += int(np.count_nonzero(valid))
    return valid_pixels, band_counts


def _inspect_source(
    paths: list[Path], source: dict[str, Any], geometry: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Check every acquisition on its own grid and retain dates with zero support."""
    grid = _raster_grid(paths[0])
    records = {record["date"]: record for record in source["dates"]}
    _check_grid(paths[0], grid, source, records[paths[0].stem])
    inside = geometry_mask(
        [transform_geom("EPSG:4326", grid["crs"], geometry)],
        out_shape=tuple(grid["shape"]),
        transform=rasterio.Affine(*grid["transform"]),
        invert=True,
        all_touched=False,
    )
    aoi_pixels = int(np.count_nonzero(inside))
    if not aoi_pixels:
        raise ValueError(f"{paths[0]}: AOI contains no pixel centers")
    weather = source["source"] == COLLECTIONS["era5land"]
    dates = []
    for path in paths:
        if path != paths[0]:
            current = _raster_grid(path)
            _check_grid(path, current, source, records[path.stem])
            if current != grid:
                raise ValueError(f"{path}: inconsistent raster grid or band metadata")
        valid_pixels, by_band = _count_valid(path, inside, weather=weather)
        entry = {
            "date": path.stem,
            "valid_pixels": valid_pixels,
            "aoi_grid_pixels": aoi_pixels,
            "bounding_grid_pixels": int(inside.size),
            "valid_fraction": valid_pixels / aoi_pixels,
        }
        if weather:
            entry["valid_pixels_by_variable"] = by_band
        dates.append(entry)
    fractions = [item["valid_fraction"] for item in dates]
    coverage = {
        "dates": dates,
        "summary": {
            "date_count": len(dates),
            "zero_valid_dates": [
                item["date"] for item in dates if not item["valid_pixels"]
            ],
            "valid_fraction_min": min(fractions),
            "valid_fraction_mean": float(np.mean(fractions)),
            "valid_fraction_max": max(fractions),
        },
    }
    if weather:
        expected = {
            (START + timedelta(days=offset)).isoformat()
            for offset in range((END - START).days)
        }
        coverage["summary"]["missing_daily_dates"] = sorted(expected - records.keys())
    return grid, coverage


def _build_manifest(root: Path, geometry: dict[str, Any]) -> dict[str, Any]:
    """Inspect local products without modifying the previous inventory."""
    s1_manifest, s1_paths = _inventory(root, "sentinel1")
    s2_manifest, s2_paths = _inventory(root, "sentinel2")
    era_manifest, era_paths = _inventory(root, "era5land")
    s1_grid, s1_coverage = _inspect_source(s1_paths, s1_manifest, geometry)
    s2_grid, s2_coverage = _inspect_source(s2_paths, s2_manifest, geometry)
    era_grid, era_coverage = _inspect_source(era_paths, era_manifest, geometry)
    same_satellite_grid = (
        s1_grid["crs"] == s2_grid["crs"]
        and s1_grid["shape"] == s2_grid["shape"]
        and s1_grid["transform"] == s2_grid["transform"]
    )
    if not same_satellite_grid:
        raise ValueError("Sentinel-1 and Sentinel-2 grids do not match")
    orbit = s1_manifest["filter_choices"]
    return {
        "contract": "CON-03 provisional observed-data handoff",
        "status": "provisional; not accepted pending P3 integration, reviewer approval, and S2 coverage decision",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "aoi": "config/study_area.geojson",
        "requested_interval": {
            "start_inclusive": START.isoformat(),
            "end_exclusive": END.isoformat(),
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
                    "S2 coverage is reported separately per acquisition. Cloud-screening suitability remains unreviewed.",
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
                "orbit_pass": orbit["orbit_pass"],
                "relative_orbit": orbit["relative_orbit"],
                "additional_speckle_filter": orbit["additional_speckle_filter"],
                "coverage": s1_coverage,
                "limitations": [
                    "Acquisition support is limited to the recorded orbit filters and available dates.",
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
                "aoi_center_pixel_count": era_coverage["dates"][0]["aoi_grid_pixels"],
                "raster_grid_pixel_count": era_coverage["dates"][0][
                    "bounding_grid_pixels"
                ],
                "coverage": era_coverage,
                "limitations": [
                    "Daily coverage requires all listed variables to be finite and unmasked at a cell. Per-variable counts are also recorded.",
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
            "sentinel2_mosaics": "scripts/build_jurala_s2_products.py",
            "sentinel1_acquisition": "scripts/acquire_jurala_s1_stack.py",
            "era5land_script": "scripts/acquire_jurala_era5land.py",
            "provenance_builder": "scripts/build_jurala_seasonal_manifest.py",
        },
        "limitations": [
            "This is a source-data inventory and registration check; it is not a reviewed scientific handoff.",
            "The satellite grid remains provisional. Matching raster metadata does not establish physical alignment or scientific suitability.",
            "P3 end-to-end contract integration is not present in this workspace.",
            "The configured AOI area attributes remain unreconciled; no authoritative acreage is asserted.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    """Check local acquisition products and optionally publish the inventory.

    Args:
        argv: Arguments to parse, defaulting to the process arguments.

    Returns:
        Zero after the structural checks succeed. Coverage gaps are reported.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Report coverage without writing the inventory.",
    )
    args = parser.parse_args(argv)
    manifest = _build_manifest(CACHE_ROOT, load_aoi_geometry(AOI_PATH))
    if not args.check_only:
        with TemporaryDirectory(dir=OUTPUT_PATH.parent) as tmp:
            staged = Path(tmp) / "inventory.json"
            staged.write_text(
                json.dumps(manifest, indent=2, allow_nan=False), encoding="utf-8"
            )
            staged.replace(OUTPUT_PATH)
    s2, s1, era = manifest["sources"]
    s2_summary = s2["quality_mask"]["coverage"]["summary"]
    print(
        json.dumps(
            {
                "output": None if args.check_only else str(OUTPUT_PATH),
                "S1_dates": s1["date_count"],
                "S2_dates": s2["date_count"],
                "ERA5_daily_records": era["date_count"],
                "satellite_grid_match": manifest["grid_decisions"][
                    "sentinel1_sentinel2_exact_registration_match"
                ],
                "S2_valid_fraction_mean": s2_summary["valid_fraction_mean"],
                "S2_zero_valid_dates": s2_summary["zero_valid_dates"],
                "S1_zero_valid_dates": s1["coverage"]["summary"]["zero_valid_dates"],
                "ERA5_AOI_center_pixels": era["aoi_center_pixel_count"],
                "ERA5_missing_daily_dates": era["coverage"]["summary"][
                    "missing_daily_dates"
                ],
                "ERA5_zero_valid_dates": era["coverage"]["summary"]["zero_valid_dates"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
