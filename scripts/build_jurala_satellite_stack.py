"""Stream provisional Jurala satellite stacks from local daily GeoTIFFs.

Each window retains independent optical and radar acquisition dates. The default
run reports coverage without writing files. No weather alignment, resampling,
gap filling, inference or scientific acceptance is performed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.windows import Window

from src.contracts.schemas import SourceMetadata, TimeInterval, VariableMetadata
from src.data.cache import write_observation_cache
from src.data.preprocessing import (
    SatelliteFeatureStack,
    SatelliteVariableInput,
    assemble_satellite_stack,
)
from src.data.sentinel_stac_assets import load_aoi_geometry

from . import build_jurala_seasonal_manifest as season

VERSION = "jurala-satellite-windows-v1"
SENSORS = ("sentinel1", "sentinel2")


def _source(sensor: str, paths: list[Path]) -> SourceMetadata:
    """Keep product dates distinct from native grid and version information."""
    return SourceMetadata(
        source_id=sensor,
        collection_id=season.COLLECTIONS[sensor],
        version=None,
        timestamps=[path.stem for path in paths],
        native_grid=None,
        native_resolution_m=None,
        quality_mask_reference=f"{sensor}/products/<date>.tif#valid_observation_mask",
        missing_reasons={
            "version": "The acquisition manifest does not pin a provider release.",
            "native_grid": "Daily mosaics record the output grid only.",
            "native_resolution_m": (
                "Native SAR resolution is not specified by the cached grid."
                if sensor == "sentinel1"
                else "B2, B4 and B8 have 10 m source spacing and SCL has 20 m spacing."
            ),
        },
    )


def _read_series(
    source: SourceMetadata,
    rasters: list[rasterio.io.DatasetReader],
    window: Window,
    footprint: np.ndarray,
) -> list[SatelliteVariableInput]:
    """Read one sensor's time series, checking flags before masking values."""
    names = rasters[0].descriptions[:-1]
    values = np.empty((len(names), len(rasters), *footprint.shape), dtype=np.float32)
    valid = np.empty((len(rasters), *footprint.shape), dtype=bool)
    for index, raster in enumerate(rasters):
        data = raster.read(window=window, masked=True, out_dtype="float32").filled(
            np.nan
        )
        flags = data[-1]
        if np.any(np.isfinite(flags) & (flags != 0) & (flags != 1)):
            raise ValueError(f"{raster.name}: non-binary satellite mask")
        observed = flags == 1
        if np.any(observed & ~footprint):
            raise ValueError(f"{raster.name}: valid satellite pixels outside AOI")
        if np.any(observed & ~np.isfinite(data[:-1]).all(axis=0)):
            raise ValueError(f"{raster.name}: valid flag on missing satellite data")
        valid[index] = observed
        values[:, index] = data[:-1]
    return [
        SatelliteVariableInput(
            values=band,
            validity_mask=valid,
            timestamps=tuple(source.timestamps),
            source_id=source.source_id,
            metadata=VariableMetadata(
                name=name,
                units="dB" if name in ("VV_dB", "VH_dB") else "unitless",
                scale=1.0,
                source_reference=source.source_id,
                time_support="One mosaic per available UTC acquisition date",
                resampling_method="No resampling during window assembly",
                mask_reference=source.quality_mask_reference,
            ),
        )
        for name, band in zip(names, values, strict=True)
    ]


def iter_satellite_windows(
    window_size: int = 256,
) -> Iterator[tuple[Window, SatelliteFeatureStack]]:
    """Yield georeferenced satellite-only windows from the Jurala cache.

    Args:
        window_size: Maximum number of rows and columns per window.

    Yields:
        The parent-grid window and its provisional CON-03 satellite stack.
        Edge windows are clipped. All dates and empty windows are retained.

    Raises:
        ValueError: If window size, registration, dates, bands or masks are invalid.
    """
    if (
        isinstance(window_size, bool)
        or not isinstance(window_size, int)
        or window_size <= 0
    ):
        raise ValueError("window_size must be a positive integer")
    geometry = load_aoi_geometry(season.AOI_PATH)
    with ExitStack() as resources:
        series = []
        reference = None
        notes = [
            "Provisional satellite-only stack. Grid and source suitability remain unreviewed.",
            "AOI geometry describes the study area. The window transform and shape define this subset.",
            "Valid fractions use the entire window including exterior cells. No weather variables are included.",
        ]
        for sensor in SENSORS:
            manifest, paths = season._inventory(season.CACHE_ROOT, sensor)
            records = {item["date"]: item for item in manifest["dates"]}
            rasters = []
            for path in paths:
                grid = season._raster_grid(path)
                season._check_grid(path, grid, manifest, records[path.stem])
                raster = resources.enter_context(rasterio.open(path))
                if reference is None:
                    reference = raster
                if (raster.crs, raster.transform, raster.shape) != (
                    reference.crs,
                    reference.transform,
                    reference.shape,
                ):
                    raise ValueError(f"{path}: inconsistent satellite registration")
                rasters.append(raster)
            series.append((_source(sensor, paths), rasters))
            digest = hashlib.sha256(
                json.dumps(manifest, sort_keys=True).encode()
            ).hexdigest()
            notes.append(f"{sensor}/manifest.json SHA-256 of sorted JSON: {digest}")
            if sensor == "sentinel1":
                notes.append(
                    f"Radar filters: {json.dumps(manifest['filter_choices'], sort_keys=True)}"
                )
            else:
                notes.append(
                    f"Upstream reflectance scale {manifest.get('reflectance_scale')}, excluded SCL classes {manifest.get('scl_excluded_classes')}."
                )

        assert reference is not None
        inside = geometry_mask(
            [transform_geom("EPSG:4326", reference.crs, geometry)],
            out_shape=reference.shape,
            transform=reference.transform,
            invert=True,
            all_touched=False,
        )
        if not inside.any():
            raise ValueError("AOI contains no satellite pixel centers")
        for row in range(0, reference.height, window_size):
            for col in range(0, reference.width, window_size):
                width = min(window_size, reference.width - col)
                height = min(window_size, reference.height - row)
                window = Window(col, row, width, height)
                footprint = inside[window.toslices()]
                inputs = tuple(
                    item
                    for source, rasters in series
                    for item in _read_series(source, rasters, window, footprint)
                )
                stack = assemble_satellite_stack(
                    stack_id=f"{VERSION}-r{row}-c{col}-h{height}-w{width}",
                    variables=inputs,
                    sources=tuple(source for source, _ in series),
                    requested_interval=TimeInterval(
                        season.START.isoformat(), season.END.isoformat()
                    ),
                    analysis_crs=reference.crs.to_string(),
                    grid_transform=tuple(reference.window_transform(window))[:6],
                    aoi_geometry=geometry,
                    processing_version=VERSION,
                )
                del inputs
                stack.manifest.limitations.extend(notes)
                yield window, stack


def _assemble(window_size: int, destination: Path | None) -> dict[str, Any]:
    """Stream windows, total valid observations by date and optionally cache them."""
    totals = {}
    entries = []
    summary: dict[str, Any] = {}
    height = width = 0
    for window, stack in iter_satellite_windows(window_size):
        if not summary:
            summary = {
                "status": "provisional satellite-only assembly",
                "windows": 0,
                "analysis_crs": stack.manifest.analysis_crs,
                "grid_transform": stack.manifest.grid_transform,
                "timestamps": {
                    item.source_id: item.timestamps for item in stack.manifest.sources
                },
                "source_by_variable": {
                    item.name: item.source_reference
                    for item in stack.manifest.variables
                },
            }
        summary["windows"] += 1
        height = max(height, window.row_off + window.height)
        width = max(width, window.col_off + window.width)
        for name, mask in stack.validity_masks.items():
            counts = np.count_nonzero(mask, axis=(1, 2))
            if name not in totals:
                totals[name] = np.zeros_like(counts)
            totals[name] += counts
        if destination is not None:
            path = write_observation_cache(stack, cache_dir=destination)
            entries.append(
                {
                    "stack_id": stack.manifest.stack_id,
                    "file": path.name,
                    "row": window.row_off,
                    "column": window.col_off,
                    "height": window.height,
                    "width": window.width,
                }
            )
    summary["grid_shape"] = [height, width]
    summary["valid_pixels_by_date"] = {
        key: values.tolist() for key, values in totals.items()
    }
    if destination is not None:
        (destination / "index.json").write_text(
            json.dumps({**summary, "products": entries}, indent=2), encoding="utf-8"
        )
    return summary


def main(argv: list[str] | None = None) -> int:
    """Check the stack in memory or publish a complete new window cache.

    Args:
        argv: Command-line arguments, defaulting to process arguments.

    Returns:
        Zero after successful assembly.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window-size", type=int, default=256)
    parser.add_argument(
        "--cache-dir",
        type=Path,
        help="New directory for window archives and index.json",
    )
    args = parser.parse_args(argv)
    target = args.cache_dir
    if target is None:
        summary = _assemble(args.window_size, None)
    else:
        if target.exists():
            raise FileExistsError(f"Choose a new cache directory: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as directory:
            staged = Path(directory) / "windows"
            summary = _assemble(args.window_size, staged)
            staged.rename(target)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
