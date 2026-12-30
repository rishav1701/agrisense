"""Synthetic weather archive for software tests only."""

from pathlib import Path

import numpy as np
import pytest

from src.contracts.schemas import (
    ObservationStackManifest,
    SourceMetadata,
    TimeInterval,
    VariableMetadata,
)
from src.data.cache import write_observation_cache
from src.data.era5land import BAND_UNITS
from src.data.preprocessing import SatelliteFeatureStack

weather = pytest.importorskip("scripts.jurala_weather")


@pytest.fixture
def weather_cache(tmp_path: Path) -> Path:
    """Build two synthetic days, two interior cells and one exterior cell."""
    source = SourceMetadata(
        source_id="era5land",
        collection_id=weather.COLLECTIONS["era5land"],
        version="synthetic-test-only",
        timestamps=["2021-08-27T00:00:00.123+00:00", "2021-08-29T00:00:00Z"],
        native_grid="synthetic test grid",
        native_resolution_m=11132,
        quality_mask_reference="synthetic mask",
    )
    manifest = ObservationStackManifest(
        stack_id=weather.VERSION,
        analysis_crs="EPSG:4326",
        grid_transform=(0.1, 0, 75, 0, -0.1, 0.1),
        grid_shape=(1, 3),
        aoi_geometry={
            "type": "Polygon",
            "coordinates": [[[75, 0], [75.2, 0], [75.2, 0.1], [75, 0.1], [75, 0]]],
        },
        sources=[source],
        variables=[
            VariableMetadata(
                name=name,
                units=unit,
                scale=1.0,
                source_reference=source.source_id,
                time_support="Synthetic daily UTC aggregates",
                resampling_method="synthetic test grid",
                mask_reference=source.quality_mask_reference,
            )
            for name, unit in BAND_UNITS.items()
        ],
        requested_interval=TimeInterval("2021-08-27", "2021-08-30"),
        processing_version="synthetic-test-only",
        limitations=["Synthetic software fixture only."],
    )
    samples = {
        "temperature_2m": 280,
        "temperature_2m_min": 279,
        "temperature_2m_max": 281,
        "dewpoint_temperature_2m": 278,
        "surface_pressure": 100000,
        "u_component_of_wind_10m": -2,
        "v_component_of_wind_10m": 0,
        "total_precipitation_sum": 0,
        "surface_net_solar_radiation_sum": 1500000,
        "surface_net_thermal_radiation_sum": -1000000,
    }
    values = {
        name: np.full((2, 1, 3), x, dtype=np.float32) for name, x in samples.items()
    }
    values["total_precipitation_sum"][1, 0, 0] = 0.002
    for array in values.values():
        array[:, :, 2] = np.nan
    masks = {name: np.isfinite(array) for name, array in values.items()}
    masks["temperature_2m_max"][1, 0, 1] = False
    stack = SatelliteFeatureStack(values, masks, {}, manifest)
    write_observation_cache(stack, cache_dir=tmp_path)
    return tmp_path
