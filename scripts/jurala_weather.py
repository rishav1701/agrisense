"""Read the provisional Jurala weather cache without altering its grid or dates."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
from rasterio import Affine
from rasterio.features import geometry_mask
from rasterio.warp import transform_geom

from src.data.cache import read_observation_cache
from src.data.era5land import BAND_UNITS
from src.data.preprocessing import SatelliteFeatureStack

from .build_jurala_seasonal_manifest import COLLECTIONS
from .build_jurala_weather_cache import VERSION


@dataclass(frozen=True)
class WeatherGrid:
    """An offline cache with in-boundary cells and a UTC date-to-array index."""

    stack: SatelliteFeatureStack
    cells: tuple[tuple[int, int], ...]
    days: dict[str, int | None]

    def sample(
        self, name: str, index: int | None, row: int, column: int
    ) -> tuple[float | None, str | None]:
        """Return a raw value or a reason for its absence at an in-area cell."""
        if name not in self.stack.variables:
            return None, "Band absent from cache"
        if index is None:
            return None, "UTC day absent from cache"
        if not self.stack.validity_masks[name][index, row, column]:
            return None, "Masked weather cell"
        value = float(self.stack.variables[name][index, row, column])
        if not math.isfinite(value):
            return None, "Non-finite value with a valid mask"
        return value, None


def read_weather_grid(folder: Path) -> WeatherGrid:
    """Check the weather archive and index every day of its requested interval.

    Args:
        folder: Weather directory produced by the Jurala cache builder.

    Returns:
        A grid with missing days indexed as None and zero-based cell coordinates.

    Raises:
        ValueError: For incompatible sources, metadata, dates or grid geometry.
    """
    stack = read_observation_cache(VERSION, cache_dir=folder)
    manifest = stack.manifest
    source = manifest.sources[0]
    if (
        len(manifest.sources) != 1
        or source.source_id != "era5land"
        or source.collection_id != COLLECTIONS["era5land"]
        or not source.native_grid
        or not source.native_resolution_m
        or not source.quality_mask_reference
    ):
        raise ValueError(
            "Expected one ERA5-Land daily source with grid and mask metadata"
        )
    for band in manifest.variables:
        if (
            band.name not in BAND_UNITS
            or band.units != BAND_UNITS[band.name]
            or band.scale != 1.0
            or band.mask_reference != source.quality_mask_reference
            or not band.resampling_method
            or band.time_support != manifest.variables[0].time_support
        ):
            raise ValueError(
                f"{band.name}: incompatible band, units, scale, mask, time or resampling metadata"
            )
    if not (
        manifest.grid_transform and manifest.analysis_crs and manifest.aoi_geometry
    ):
        raise ValueError("Weather grid and study boundary are required")
    affine = Affine(*manifest.grid_transform)
    if affine.is_degenerate:
        raise ValueError("Degenerate weather grid transform")
    inside = geometry_mask(
        [transform_geom("EPSG:4326", manifest.analysis_crs, manifest.aoi_geometry)],
        out_shape=manifest.grid_shape,
        transform=affine,
        invert=True,
        all_touched=False,
    )
    cells = tuple((int(r), int(c)) for r, c in np.argwhere(inside))
    if not cells:
        raise ValueError("No weather cell centers inside the study area")
    interval = manifest.requested_interval
    start, end = date.fromisoformat(interval.start), date.fromisoformat(interval.end)
    days: dict[str, int | None] = {
        (start + timedelta(days=i)).isoformat(): None for i in range((end - start).days)
    }
    previous = ""
    for index, stamp in enumerate(source.timestamps):
        day = datetime.fromisoformat(stamp.replace("Z", "+00:00")).date().isoformat()
        if "T" not in stamp or day not in days or day <= previous:
            raise ValueError(
                "Expected unique, increasing UTC daily timestamps within the interval"
            )
        days[day] = index
        previous = day
    return WeatherGrid(stack, cells, days)
