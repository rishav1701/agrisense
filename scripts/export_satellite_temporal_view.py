"""Export one cached Jurala satellite cell for the dashboard's local importer."""

from __future__ import annotations

import argparse
import json
import math
from datetime import date
from pathlib import Path
from typing import Any

from rasterio import Affine
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom
from rasterio.windows import Window, transform

from src.data.cache import read_observation_cache
from src.data.observation_assembly import validate_observation_manifest
from src.data.preprocessing import SatelliteFeatureStack

from .build_jurala_seasonal_manifest import COLLECTIONS, S1_BANDS, S2_BANDS

LABELS = {
    "NDVI": "Sentinel-2 NDVI",
    "EVI": "Sentinel-2 EVI",
    "VV_dB": "Sentinel-1 VV backscatter",
    "VH_dB": "Sentinel-1 VH backscatter",
    "VH_VV_linear_ratio": "Sentinel-1 VH/VV linear ratio",
}


def _select_window(
    folder: Path, row: int, column: int
) -> tuple[SatelliteFeatureStack, int, int]:
    """Open only the archive covering the requested parent-grid cell."""
    index = json.loads((folder / "index.json").read_bytes())
    height, width = index["grid_shape"]
    if not (0 <= row < height and 0 <= column < width):
        raise ValueError("pixel is outside the satellite grid")
    matches = [
        item
        for item in index["products"]
        if item["row"] <= row < item["row"] + item["height"]
        and item["column"] <= column < item["column"] + item["width"]
    ]
    if len(matches) != 1:
        raise ValueError("pixel must belong to exactly one indexed window")
    item = matches[0]
    window = Window(item["column"], item["row"], item["width"], item["height"])
    if (
        window.row_off < 0
        or window.col_off < 0
        or (
            window.row_off + window.height > height
            or window.col_off + window.width > width
        )
    ):
        raise ValueError("indexed window exceeds the satellite grid")
    stack = read_observation_cache(item["stack_id"], cache_dir=folder)
    manifest = stack.manifest
    affine = transform(window, Affine(*index["grid_transform"]))
    validate_observation_manifest(
        manifest,
        expected_analysis_crs=index["analysis_crs"],
        expected_grid_transform=tuple(affine)[:6],
        expected_grid_shape=(window.height, window.width),
    )
    sources = {s.source_id: s.timestamps for s in manifest.sources}
    variables = {v.name: v.source_reference for v in manifest.variables}
    if sources != index["timestamps"] or variables != index["source_by_variable"]:
        raise ValueError("archive sources or dates disagree with the satellite index")
    expected = {
        **dict.fromkeys(S1_BANDS[:-1], "sentinel1"),
        **dict.fromkeys(S2_BANDS[:-1], "sentinel2"),
    }
    if variables != expected or any(
        source.collection_id != COLLECTIONS.get(source.source_id)
        for source in manifest.sources
    ):
        raise ValueError("unexpected satellite variables or collection IDs")
    local_row, local_col = row - window.row_off, column - window.col_off
    if (
        manifest.aoi_geometry is None
        or not geometry_mask(
            [transform_geom("EPSG:4326", manifest.analysis_crs, manifest.aoi_geometry)],
            out_shape=manifest.grid_shape,
            transform=affine,
            invert=True,
        )[local_row, local_col]
    ):
        raise ValueError(
            "pixel center is outside the study area or boundary is missing"
        )
    return stack, local_row, local_col


def build_temporal_view(folder: Path, *, row: int, column: int) -> dict[str, Any]:
    """Project a satellite pixel into the existing TemporalAnalyticsView format.

    Args:
        folder: Satellite cache directory containing index.json and NPZ windows.
        row: Zero-based row in the full satellite grid.
        column: Zero-based column in the full satellite grid.

    Returns:
        A provisional local dashboard view with independent sensor timelines.

    Raises:
        ValueError: For an invalid pixel, inconsistent cache or unusable metadata.
    """
    if any(type(value) is not int for value in (row, column)):
        raise ValueError("pixel indices must be integers")
    stack, r, c = _select_window(folder, row, column)
    manifest = stack.manifest
    interval = manifest.requested_interval
    sources = {source.source_id: source for source in manifest.sources}
    series = []
    for variable in manifest.variables:
        name = variable.name
        source = sources[variable.source_reference]
        if not variable.units or variable.scale != 1.0 or not variable.mask_reference:
            raise ValueError(f"{name}: expected units, unit scale and mask reference")
        samples = []
        previous = None
        for i, stamp in enumerate(source.timestamps):
            if (
                date.fromisoformat(stamp).isoformat() != stamp
                or not interval.start <= stamp < interval.end
                or (previous is not None and stamp <= previous)
            ):
                raise ValueError(f"{name}: invalid daily timeline")
            previous = stamp
            sample = {"timestamp": f"{stamp}T00:00:00Z", "value": None}
            if stack.validity_masks[name][i, r, c]:
                value = float(stack.variables[name][i, r, c])
                if not math.isfinite(value):
                    raise ValueError(f"{name}: valid mask on non-finite data")
                sample["value"] = value
            else:
                sample["missingReason"] = (
                    "No valid observation in the daily pixel mask."
                )
            samples.append(sample)
        series.append(
            {
                "id": name,
                "label": LABELS[name],
                "unit": variable.units,
                "timeSupport": f"{variable.time_support}. Midnight UTC marks the date only.",
                "sourceReference": f"{source.collection_id} / {manifest.stack_id} / {name}",
                "status": "observation",
                "qualityState": "Provisional daily mosaic",
                "samples": samples,
                "limitations": [f"Validity mask from {variable.mask_reference}"],
            }
        )
    return {
        "interval": {"start": interval.start, "end": interval.end},
        "series": series,
        "stageTransitions": [],
        "limitations": [
            f"One satellite cell in {manifest.analysis_crs}, zero-based row {row}, column {column}.",
            "Daily dates do not indicate exact overpass times. No field averages or stage estimates.",
            *manifest.limitations,
        ],
    }


def main(argv: list[str] | None = None) -> int:
    """Write one temporal view to a new local JSON file.

    Args:
        argv: Command-line arguments, defaulting to process arguments.

    Returns:
        Zero after a successful export.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--satellite-dir", type=Path, required=True)
    parser.add_argument("--row", type=int, required=True)
    parser.add_argument("--column", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    view = build_temporal_view(args.satellite_dir, row=args.row, column=args.column)
    content = json.dumps(view, allow_nan=False, indent=2)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
