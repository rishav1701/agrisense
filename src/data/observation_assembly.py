"""Assemble caller-prepared satellite and weather inputs into CON-03."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from src.contracts.schemas import (
    ObservationStackManifest,
    SourceMetadata,
    TimeInterval,
    VariableMetadata,
)
from src.data.preprocessing import (
    SatelliteFeatureStack,
    SatelliteVariableInput,
    assemble_satellite_stack,
)


@dataclass(frozen=True)
class WeatherVariableInput:
    """Caller-prepared weather array with source-specific support metadata."""

    values: NDArray[np.number]
    validity_mask: NDArray[np.bool_]
    timestamps: tuple[str, ...]
    source_id: str
    metadata: VariableMetadata

    def as_assembly_input(self) -> SatelliteVariableInput:
        """Adapt this generic raster input to the shared structural validator."""
        return SatelliteVariableInput(
            values=self.values,
            validity_mask=self.validity_mask,
            timestamps=self.timestamps,
            source_id=self.source_id,
            metadata=self.metadata,
        )


def assemble_observation_stack(
    *,
    stack_id: str,
    satellite_variables: tuple[SatelliteVariableInput, ...],
    weather_variables: tuple[WeatherVariableInput, ...],
    sources: tuple[SourceMetadata, ...],
    requested_interval: TimeInterval,
    analysis_crs: str,
    grid_transform: tuple[float, float, float, float, float, float],
    aoi_geometry: dict[str, Any] | None,
    processing_version: str,
) -> SatelliteFeatureStack:
    """Combine prepared satellite and weather variables on one declared grid.

    Inputs must already use the same analysis grid and provide source-specific
    timestamps, masks, units, provenance, and valid resampling metadata. This
    function performs structural assembly only; it does not acquire data,
    reproject or resample arrays, inspect source georeferencing, or establish
    that a scientific method is appropriate.

    Args:
        stack_id: Stable output identifier.
        satellite_variables: Prepared Sentinel or other satellite variables.
        weather_variables: Prepared weather variables; native support must be
            retained in their metadata even if aligned to the analysis grid.
        sources: Source records referenced by every variable.
        requested_interval: Start-inclusive, end-exclusive product interval.
        analysis_crs: Declared projected analysis CRS.
        grid_transform: Six affine coefficients for the common raster grid.
        aoi_geometry: Verified GeoJSON polygon, or ``None`` with a reason.
        processing_version: Caller-supplied code/configuration version.

    Returns:
        A validated CON-03 stack with separate masks and timestamps per variable.

    Raises:
        ValueError: If either modality is absent or input declarations conflict.
        SchemaValidationError: If contract metadata is invalid.
    """
    if not satellite_variables:
        raise ValueError("at least one satellite variable is required")
    if not weather_variables:
        raise ValueError("at least one weather variable is required")

    adapted_weather = tuple(item.as_assembly_input() for item in weather_variables)
    return assemble_satellite_stack(
        stack_id=stack_id,
        variables=satellite_variables + adapted_weather,
        sources=sources,
        requested_interval=requested_interval,
        analysis_crs=analysis_crs,
        grid_transform=grid_transform,
        aoi_geometry=aoi_geometry,
        processing_version=processing_version,
    )


def validate_observation_manifest(
    manifest: ObservationStackManifest,
    *,
    expected_grid_transform: tuple[float, float, float, float, float, float],
    expected_grid_shape: tuple[int, int],
    expected_analysis_crs: str,
) -> None:
    """Check a manifest against explicitly supplied common-grid declarations.

    This is a metadata consistency check only. It does not open source assets
    or verify that their actual CRS, transform, or registration matches.

    Args:
        manifest: Manifest to check.
        expected_grid_transform: Caller-approved affine transform.
        expected_grid_shape: Caller-approved raster dimensions.
        expected_analysis_crs: Caller-approved analysis CRS identifier.

    Raises:
        ValueError: If declared grid metadata differs from the expected values.
    """
    if manifest.grid_transform != expected_grid_transform:
        raise ValueError("manifest grid transform does not match expected grid")
    if manifest.grid_shape != expected_grid_shape:
        raise ValueError("manifest grid shape does not match expected grid")
    if manifest.analysis_crs != expected_analysis_crs:
        raise ValueError("manifest analysis CRS does not match expected CRS")
