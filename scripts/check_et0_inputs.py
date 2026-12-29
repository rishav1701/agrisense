"""Audit daily ERA5-Land inputs on the downloaded grid without calculating ET0."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from src.data.era5land import BAND_UNITS

from .jurala_weather import WeatherGrid, read_weather_grid

# Inventory of candidate raw inputs only. Mean temperature and precipitation
# are useful context but neither is required by the existing daily ET0 kernel.
CONTEXT = {"temperature_2m", "total_precipitation_sum"}
CANDIDATES = tuple(name for name in BAND_UNITS if name not in CONTEXT)


def daily_issues(
    grid: WeatherGrid, index: int, row: int, column: int
) -> dict[str, str]:
    """Collect source flags for one cached date and cell without modifying data.

    Args:
        grid: Checked weather cache.
        index: Source array index for a present day.
        row: In-area weather row.
        column: In-area weather column.

    Returns:
        A reason per suspect or missing band, including ancillary weather data.
    """
    issues = {}
    values = {}
    for name, unit in BAND_UNITS.items():
        value, reason = grid.sample(name, index, row, column)
        if value is None:
            issues[name] = reason
        elif unit == "K" and value <= 0:
            issues[name] = "Non-positive absolute temperature"
        elif name == "surface_pressure" and value <= 0:
            issues[name] = "Non-positive air pressure"
        elif (
            name in ("total_precipitation_sum", "surface_net_solar_radiation_sum")
            and value < 0
        ):
            issues[name] = "Review negative daily accumulation"
        else:
            values[name] = value
    low, high = values.get("temperature_2m_min"), values.get("temperature_2m_max")
    mean = values.get("temperature_2m")
    if low is not None and high is not None:
        if low > high:
            issues["temperature_2m_min"] = "Daily minimum exceeds maximum"
        elif mean is not None and not low <= mean <= high:
            issues["temperature_2m"] = "Daily mean outside minimum and maximum"
    return issues


def audit_et0_inputs(grid: WeatherGrid) -> dict[str, Any]:
    """Report coverage and source anomalies for each in-area cell and UTC day.

    Args:
        grid: A structurally checked weather cache.

    Returns:
        Counts, locations and reasons for missing or suspect inputs. Separate
        context flags do not reduce the count of complete candidate cell-days.
    """
    manifest = grid.stack.manifest
    source = manifest.sources[0]
    absent_days = [day for day, i in grid.days.items() if i is None]
    flagged = []
    counts: Counter[str] = Counter()
    issues_by_band: Counter[str] = Counter()
    for day, index in grid.days.items():
        if index is None:
            continue
        for row, column in grid.cells:
            issues = daily_issues(grid, index, row, column)
            if issues:
                issues_by_band.update(issues.keys())
                if issues.keys() - CONTEXT:
                    counts["candidate"] += 1
                if CONTEXT.intersection(issues):
                    counts["context"] += 1
                flagged.append(
                    {
                        "timestamp": source.timestamps[index],
                        "row": row,
                        "column": column,
                        "issues": issues,
                    }
                )
    missing = len(absent_days) * len(grid.cells)
    expected = len(grid.days) * len(grid.cells)
    return {
        "scope": "Raw ERA5-Land candidate inputs only. No ET0 calculated or approved.",
        "stack_id": manifest.stack_id,
        "processing_version": manifest.processing_version,
        "collection": source.collection_id,
        "mask_reference": source.quality_mask_reference,
        "time_support": {v.name: v.time_support for v in manifest.variables},
        "native_grid": source.native_grid,
        "native_resolution_m": source.native_resolution_m,
        "download_grid": {
            "crs": manifest.analysis_crs,
            "transform": manifest.grid_transform,
            "shape": manifest.grid_shape,
            "aoi_cells_row_column": grid.cells,
        },
        "interval": {
            "start": manifest.requested_interval.start,
            "end_exclusive": manifest.requested_interval.end,
        },
        "candidate_bands": list(CANDIDATES),
        "context_bands": sorted(CONTEXT),
        "missing_bands": sorted(BAND_UNITS.keys() - grid.stack.variables.keys()),
        "units": {v.name: v.units for v in manifest.variables},
        "missing_utc_days": absent_days,
        "expected_cell_days": expected,
        "absent_cell_days": missing,
        "flagged_candidate_cell_days": counts["candidate"],
        "flagged_context_cell_days": counts["context"],
        "unflagged_candidate_cell_days": expected - missing - counts["candidate"],
        "issues_by_band_on_present_days": dict(issues_by_band),
        "flagged_cells": flagged,
        "limitations": [
            "Complete raw bands do not establish reference-surface net radiation, vapor pressure, 2 m wind speed or an approved day convention.",
            "Signed 10 m wind components and net thermal radiation can be negative. Values are never clipped or filled.",
            *manifest.limitations,
        ],
    }


def main(argv: list[str] | None = None) -> int:
    """Print a JSON report or save it to a new file. Return 1 for candidate gaps or flags."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weather-dir", required=True, type=Path)
    parser.add_argument("--output", type=Path, help="New JSON file (default: stdout)")
    args = parser.parse_args(argv)
    try:
        report = audit_et0_inputs(read_weather_grid(args.weather_dir))
    except (FileNotFoundError, ValueError) as error:
        parser.error(str(error))
    payload = json.dumps(report, indent=2, allow_nan=False)
    if args.output is None:
        print(payload)
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(payload)
    return int(report["unflagged_candidate_cell_days"] < report["expected_cell_days"])


if __name__ == "__main__":
    raise SystemExit(main())
