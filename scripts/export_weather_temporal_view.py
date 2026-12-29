"""Export a single ERA5-Land grid cell for local dashboard charts and CSV."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from rasterio import Affine

from .check_et0_inputs import daily_issues
from .jurala_weather import WeatherGrid, read_weather_grid

# Display units only. No time shifts, spatial alignment or FAO-56 derivations.
# Each entry gives the chart title, unit, multiplier and offset.
DISPLAY = {
    "temperature_2m": ("Mean air temperature at 2 m", "°C", 1, -273.15),
    "temperature_2m_min": ("Minimum air temperature at 2 m", "°C", 1, -273.15),
    "temperature_2m_max": ("Maximum air temperature at 2 m", "°C", 1, -273.15),
    "total_precipitation_sum": ("Daily total precipitation", "mm", 1000, 0),
    "u_component_of_wind_10m": ("Eastward wind at 10 m", "m/s", 1, 0),
    "v_component_of_wind_10m": ("Northward wind at 10 m", "m/s", 1, 0),
    "surface_net_solar_radiation_sum": ("Daily net solar radiation", "MJ/m²", 1e-6, 0),
    "surface_net_thermal_radiation_sum": (
        "Daily net thermal radiation",
        "MJ/m²",
        1e-6,
        0,
    ),
    "dewpoint_temperature_2m": ("Dew point at 2 m", "°C", 1, -273.15),
    "surface_pressure": ("Surface pressure", "kPa", 0.001, 0),
}


def build_temporal_view(grid: WeatherGrid, *, row: int, column: int) -> dict[str, Any]:
    """Prepare one provisional reanalysis series per available weather band.

    Args:
        grid: Checked weather archive on its downloaded grid.
        row: Zero-based weather row.
        column: Zero-based weather column.

    Returns:
        A TemporalAnalyticsView preserving source times and explicit daily gaps.
    """
    if (
        type(row) is not int
        or type(column) is not int
        or (row, column) not in grid.cells
    ):
        raise ValueError(
            "Choose a weather cell inside the study area using --list-cells"
        )
    manifest = grid.stack.manifest
    source = manifest.sources[0]
    interval = manifest.requested_interval
    bands = {band.name: band for band in manifest.variables}
    flags = {
        day: daily_issues(grid, index, row, column)
        for day, index in grid.days.items()
        if index is not None
    }
    series = []
    for name, (label, unit, factor, offset) in DISPLAY.items():
        if name not in bands:
            continue
        band = bands[name]
        samples = []
        warnings = []
        for day, index in grid.days.items():
            stamp = (
                source.timestamps[index].replace("+00:00", "Z")
                if index is not None
                else f"{day}T00:00:00Z"
            )
            value, reason = grid.sample(name, index, row, column)
            if value is None:
                samples.append(
                    {"timestamp": stamp, "value": None, "missingReason": reason}
                )
            else:
                samples.append({"timestamp": stamp, "value": value * factor + offset})
                if name in flags[day]:
                    warnings.append(f"{day} — {flags[day][name]}")
        series.append(
            {
                "id": name,
                "label": label,
                "unit": unit,
                "timeSupport": band.time_support,
                "sourceReference": f"{source.collection_id} / {manifest.stack_id} / {name}",
                "status": "estimate",
                "qualityState": "Provisional ERA5-Land reanalysis"
                + (" · Review flagged values" if warnings else ""),
                "samples": samples,
                "limitations": [
                    f"Source unit {band.units}. Display value = source × {factor} + ({offset}).",
                    f"Mask from {band.mask_reference}. Resampled using {band.resampling_method}.",
                    *warnings,
                ],
            }
        )
    x, y = Affine(*manifest.grid_transform) * (column + 0.5, row + 0.5)
    limits = [
        f"Weather grid row {row}, column {column} (zero-based). Center ({x:.10g}, {y:.10g}) in {manifest.analysis_crs}.",
        f"ERA5-Land nominal spacing is {source.native_resolution_m:g} m. The estimates represent a coarse grid cell.",
        "Times follow the source UTC aggregates. Midnight on an absent day marks a gap only.",
        "Wind components are signed at 10 m. Total precipitation includes all forms of precipitation.",
        *manifest.limitations,
    ]
    absent = sorted(DISPLAY.keys() - bands.keys())
    if absent:
        limits.append("Unavailable weather bands: " + ", ".join(absent))
    return {
        "interval": {"start": interval.start, "end": interval.end},
        "series": series,
        "stageTransitions": [],
        "limitations": limits,
    }


def main(argv: list[str] | None = None) -> int:
    """List available weather cell centers or write one new local JSON view."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weather-dir", type=Path, required=True)
    parser.add_argument("--list-cells", action="store_true")
    parser.add_argument("--row", type=int)
    parser.add_argument("--column", type=int)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    selection = (args.row, args.column, args.output)
    if args.list_cells and any(v is not None for v in selection):
        parser.error("--list-cells cannot be combined with an export")
    if not args.list_cells and None in selection:
        parser.error("provide --row, --column and --output or use --list-cells")
    try:
        grid = read_weather_grid(args.weather_dir)
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))
    if args.list_cells:
        manifest = grid.stack.manifest
        affine = Affine(*manifest.grid_transform)
        print(
            json.dumps(
                {
                    "crs": manifest.analysis_crs,
                    "cells": [
                        {
                            "row": r,
                            "column": c,
                            "center_xy": affine * (c + 0.5, r + 0.5),
                        }
                        for r, c in grid.cells
                    ],
                },
                indent=2,
                allow_nan=False,
            )
        )
        return 0
    try:
        view = build_temporal_view(grid, row=args.row, column=args.column)
    except ValueError as error:
        parser.error(str(error))
    payload = json.dumps(view, indent=2, allow_nan=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
