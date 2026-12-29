"""Prepare provisional Jurala ERA5-Land arrays on the downloaded weather grid.

The default run only reports coverage. No provider calls, satellite alignment,
time interpolation, unit conversions or ET0 calculations are performed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom

from src.contracts.schemas import SourceMetadata, TimeInterval, VariableMetadata
from src.data.cache import write_observation_cache
from src.data.observation_assembly import WeatherVariableInput
from src.data.preprocessing import SatelliteFeatureStack, assemble_satellite_stack
from src.data.sentinel_stac_assets import load_aoi_geometry

from . import build_jurala_seasonal_manifest as season

VERSION = "jurala-era5land-daily-v1"


def _missing_dates(timestamps: list[str]) -> list[str]:
    """List absent UTC days without adding rows to the source timeline."""
    present = {stamp[:10] for stamp in timestamps}
    days = (season.END - season.START).days
    expected = {(season.START + timedelta(days=i)).isoformat() for i in range(days)}
    return sorted(expected - present)


def build_weather_stack() -> SatelliteFeatureStack:
    """Read chronological weather bands and preserve per-band validity.

    Returns:
        A provisional weather-only stack using the shared CON-03 array format.

    Raises:
        ValueError: If the daily inventory, registration or masks disagree,
            or valid values would be lost in the shared float32 format.
    """
    manifest, paths = season._inventory(season.CACHE_ROOT, "era5land")
    geometry = load_aoi_geometry(season.AOI_PATH)
    grid = season._raster_grid(paths[0])
    records = {item["date"]: item for item in manifest["dates"]}
    season._check_grid(paths[0], grid, manifest, records[paths[0].stem])
    download = manifest["download_grid"]
    projection = manifest["source_projection"]
    if not projection.get("crs") or len(projection.get("transform", [])) != 6:
        raise ValueError("missing native weather grid")
    timestamps = [
        datetime.fromtimestamp(
            records[path.stem]["timestamp_ms"] / 1000, timezone.utc
        ).isoformat(timespec="milliseconds")
        for path in paths
    ]
    source = SourceMetadata(
        source_id="era5land",
        collection_id=manifest["source"],
        version=None,
        timestamps=timestamps,
        native_grid=json.dumps(projection, sort_keys=True),
        native_resolution_m=manifest["source_nominal_pixel_size_m"],
        quality_mask_reference="era5land/<date>.tif per-band masks and AOI pixel centers",
        missing_reasons={"version": "The acquisition did not pin a provider release."},
    )
    inside = geometry_mask(
        [transform_geom("EPSG:4326", grid["crs"], geometry)],
        out_shape=tuple(grid["shape"]),
        transform=rasterio.Affine(*grid["transform"]),
        invert=True,
        all_touched=False,
    )
    if not inside.any() or int(inside.sum()) != download["aoi_center_pixels"]:
        raise ValueError("AOI pixel count disagrees with acquisition")
    data = np.empty((len(paths), grid["band_count"], *inside.shape), dtype=np.float64)
    for index, path in enumerate(paths):
        if index:
            current = season._raster_grid(path)
            season._check_grid(path, current, manifest, records[path.stem])
            if current != grid:
                raise ValueError(f"{path}: inconsistent weather raster metadata")
        with rasterio.open(path) as raster:
            day = raster.read(masked=True, out_dtype="float64").filled(np.nan)
        if np.isfinite(day[:, ~inside]).any():
            raise ValueError(f"{path}: unmasked weather value outside AOI")
        data[index] = day

    variables = []
    for band, values in zip(manifest["bands"], data.swapaxes(0, 1), strict=True):
        variable = WeatherVariableInput(
            values=values,
            validity_mask=np.isfinite(values),
            timestamps=tuple(timestamps),
            source_id=source.source_id,
            metadata=VariableMetadata(
                name=band["name"],
                units=band["units"],
                scale=1.0,
                source_reference=source.source_id,
                time_support=manifest["timestamps"] + ". " + manifest["aggregation"],
                resampling_method=download["resampling"],
                mask_reference=source.quality_mask_reference,
            ),
        )
        variables.append(variable.as_assembly_input())
    stack = assemble_satellite_stack(
        stack_id=VERSION,
        variables=tuple(variables),
        sources=(source,),
        requested_interval=TimeInterval(
            season.START.isoformat(), season.END.isoformat()
        ),
        analysis_crs=grid["crs"],
        grid_transform=tuple(grid["transform"]),
        aoi_geometry=geometry,
        processing_version=VERSION,
    )
    for item in variables:
        if not np.array_equal(
            stack.validity_masks[item.metadata.name], item.validity_mask
        ):
            raise ValueError(
                f"{item.metadata.name}: valid data lost in float32 conversion"
            )
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    stack.manifest.limitations.extend(
        [
            *manifest["limitations"],
            manifest["citation"],
            f"era5land/manifest.json SHA-256 of sorted JSON: {digest}",
            "Provisional weather-only cache on the downloaded grid. No satellite alignment.",
            "Values are stored as float32. Valid fractions include exterior grid cells.",
            f"Missing daily dates (no rows inserted): {_missing_dates(timestamps)}",
        ]
    )
    return stack


def main(argv: list[str] | None = None) -> int:
    """Report weather coverage and optionally publish a new cache.

    Args:
        argv: Command-line arguments, defaulting to process arguments.

    Returns:
        Zero after successful assembly.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, help="New weather cache directory")
    target = parser.parse_args(argv).cache_dir
    if target is not None and target.exists():
        raise FileExistsError(f"Choose a new cache directory: {target}")
    stack = build_weather_stack()
    summary = {
        "status": "provisional weather-only cache",
        "stack_id": stack.manifest.stack_id,
        "crs": stack.manifest.analysis_crs,
        "grid_shape": stack.manifest.grid_shape,
        "timestamps": stack.manifest.sources[0].timestamps,
        "missing_daily_dates": _missing_dates(stack.manifest.sources[0].timestamps),
        "valid_pixels_by_date": {
            name: np.count_nonzero(mask, axis=(1, 2)).tolist()
            for name, mask in stack.validity_masks.items()
        },
        "limitations": stack.manifest.limitations,
    }
    if target is not None:
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as directory:
            staged = Path(directory) / "weather"
            path = write_observation_cache(stack, cache_dir=staged)
            staged.rename(target)
            summary["archive"] = str(target / path.name)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
