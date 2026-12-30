"""Check provisional Jurala observations together without aligning the grids.

By default, inspect the local inputs and report coverage without writing files.
Use --cache-dir to publish both stacks and their inventory in a new directory.
This step performs no acquisition, inference or scientific validation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import numpy as np

from src.data.cache import write_observation_cache
from src.data.observation_assembly import validate_observation_manifest
from src.data.preprocessing import SatelliteFeatureStack
from src.data.sentinel_stac_assets import load_aoi_geometry

from . import build_jurala_satellite_stack as satellite
from . import build_jurala_seasonal_manifest as season
from . import build_jurala_weather_cache as weather


def _input_snapshot() -> dict[Path, tuple[int, int]]:
    """Detect changes to local inputs between inventory and assembly passes."""
    paths = [season.AOI_PATH]
    for sensor in season.COLLECTIONS:
        folder = season.CACHE_ROOT / sensor
        paths.append(folder / "manifest.json")
        products = folder if sensor == "era5land" else folder / "products"
        paths.extend(products.glob("*.tif"))
    snapshot = {}
    for path in paths:
        stat = path.stat()
        snapshot[path] = (stat.st_size, stat.st_mtime_ns)
    return snapshot


def _check_satellite(
    summary: dict[str, Any], sources: dict[str, dict[str, Any]]
) -> None:
    """Compare the assembled grid, independent timelines and daily mask totals."""
    expected_sources = {}
    expected_counts = {}
    for sensor in satellite.SENSORS:
        source = sources[sensor]
        grid = source["grid"]
        if (
            summary["analysis_crs"] != grid["crs"]
            or summary["grid_shape"] != grid["shape"]
            or list(summary["grid_transform"]) != grid["transform"]
        ):
            raise ValueError(f"{sensor}: satellite grid disagrees with inventory")
        if summary["timestamps"].get(sensor) != source["timestamps"]:
            raise ValueError(f"{sensor}: satellite dates disagree with inventory")
        coverage = source.get("quality_mask", source)["coverage"]
        counts = [item["valid_pixels"] for item in coverage["dates"]]
        for name in grid["band_descriptions"][:-1]:
            expected_sources[name] = sensor
            expected_counts[name] = counts
    if summary["source_by_variable"] != expected_sources:
        raise ValueError("satellite source mapping disagrees with inventory")
    if summary["valid_pixels_by_date"] != expected_counts:
        raise ValueError("satellite mask counts disagree with inventory")


def _check_weather(stack: SatelliteFeatureStack, source: dict[str, Any]) -> None:
    """Compare the weather grid and each variable's support independently."""
    grid = source["grid"]
    manifest = stack.manifest
    validate_observation_manifest(
        manifest,
        expected_grid_transform=tuple(grid["transform"]),
        expected_grid_shape=tuple(grid["shape"]),
        expected_analysis_crs=grid["crs"],
    )
    dates = [stamp[:10] for stamp in manifest.sources[0].timestamps]
    if dates != source["timestamps"]:
        raise ValueError("weather dates disagree with inventory")
    units = {item["name"]: item["units"] for item in source["variables"]}
    if {item.name: item.units for item in manifest.variables} != units or set(
        stack.validity_masks
    ) != set(units):
        raise ValueError("weather variables or units disagree with inventory")
    days = source["coverage"]["dates"]
    for name, mask in stack.validity_masks.items():
        expected = [day["valid_pixels_by_variable"][name] for day in days]
        if np.count_nonzero(mask, axis=(1, 2)).tolist() != expected:
            raise ValueError(f"{name}: weather mask counts disagree with inventory")
    common = np.logical_and.reduce(list(stack.validity_masks.values()))
    if np.count_nonzero(common, axis=(1, 2)).tolist() != [
        day["valid_pixels"] for day in days
    ]:
        raise ValueError("joint weather coverage disagrees with inventory")


def _prepare(window_size: int, output: Path | None) -> dict[str, Any]:
    """Run independent inventory and assembly passes before publishing anything."""
    if window_size <= 0:
        raise ValueError("window size must be positive")
    before = _input_snapshot()
    inventory = season._build_manifest(
        season.CACHE_ROOT, load_aoi_geometry(season.AOI_PATH)
    )
    by_collection = {item["collection"]: item for item in inventory["sources"]}
    sources = {
        name: by_collection[collection]
        for name, collection in season.COLLECTIONS.items()
    }
    stack = weather.build_weather_stack()
    _check_weather(stack, sources["era5land"])
    summary = satellite._assemble(
        window_size, output / "satellite" if output is not None else None
    )
    _check_satellite(summary, sources)
    if before != _input_snapshot():
        raise ValueError("local observation inputs changed during preparation")

    report = {
        "status": "provisional observations on separate grids",
        "satellite_windows": summary["windows"],
        "satellite_shape": summary["grid_shape"],
        "weather_shape": stack.manifest.grid_shape,
        "weather_stack_id": stack.manifest.stack_id,
        "dates_by_source": {key: item["date_count"] for key, item in sources.items()},
        "zero_valid_dates": {
            key: item.get("quality_mask", item)["coverage"]["summary"][
                "zero_valid_dates"
            ]
            for key, item in sources.items()
        },
        "missing_weather_dates": sources["era5land"]["coverage"]["summary"][
            "missing_daily_dates"
        ],
    }
    if output is not None:
        write_observation_cache(stack, cache_dir=output / "weather")
        for name, document in (("inventory", inventory), ("summary", report)):
            (output / f"{name}.json").write_text(
                json.dumps(document, indent=2, allow_nan=False), encoding="utf-8"
            )
    return report


def main(argv: list[str] | None = None) -> int:
    """Check the observation handoff or publish a complete local bundle.

    Args:
        argv: Optional command-line arguments.

    Returns:
        Zero after all comparisons and any requested writes succeed.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window-size", type=int, default=256)
    parser.add_argument("--cache-dir", type=Path, help="New output directory")
    args = parser.parse_args(argv)
    target = args.cache_dir
    if target is None:
        report = _prepare(args.window_size, None)
    else:
        if target.exists():
            raise FileExistsError(f"Choose a new cache directory: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        # Leave room for the 64-character archive names on Windows.
        with TemporaryDirectory(dir=target.parent, prefix="") as directory:
            staged = Path(directory) / "v1"
            report = _prepare(args.window_size, staged)
            staged.rename(target)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
