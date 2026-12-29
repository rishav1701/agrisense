"""Assemble caller-prepared satellite variables into a traceable CON-03 stack.

This module validates array dimensions, timestamps, and declared metadata. It
does not acquire imagery, reproject/resample data, or verify geospatial
registration; those operations must be performed and documented upstream.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from typing import Mapping

import numpy as np
from numpy.typing import NDArray

from src.contracts.schemas import (
    ObservationStackManifest,
    SourceMetadata,
    TimeInterval,
    VariableMetadata,
)

FloatArray = NDArray[np.float32]
BoolArray = NDArray[np.bool_]


@dataclass(frozen=True)
class SatelliteVariableInput:
    """One variable's caller-prepared time series and declared metadata.

    ``values`` and ``validity_mask`` have shape ``(time, row, column)``. Each
    variable may have its own acquisition times; no temporal interpolation or
    forced cross-sensor timestamp matching is performed.
    """

    values: NDArray[np.number]
    validity_mask: BoolArray
    timestamps: tuple[str, ...]
    source_id: str
    metadata: VariableMetadata


@dataclass(frozen=True)
class SatelliteFeatureStack:
    """Satellite arrays, effective masks, and their CON-03 manifest."""

    variables: Mapping[str, FloatArray]
    validity_masks: Mapping[str, BoolArray]
    valid_data_fraction: Mapping[str, float]
    manifest: ObservationStackManifest


@dataclass(frozen=True)
class ObservationCoverage:
    """Software quality summary for one variable on its original time axis.

    Counts are per acquisition timestamp. Outside the selected footprint the
    pixel count is -1, distinct from zero valid observations inside it.
    """

    variable_name: str
    source_id: str
    timestamps: tuple[str, ...]
    footprint_pixels: int
    valid_pixels: NDArray[np.int64]
    valid_fraction: NDArray[np.float64]
    observations_per_pixel: NDArray[np.int64]


def summarize_observation_coverage(
    stack: SatelliteFeatureStack,
    variable_name: str,
    *,
    footprint: BoolArray | None = None,
) -> ObservationCoverage:
    """Count available observations without resampling or combining sensors.

    Args:
        stack: Assembled or cached stack with source-specific validity masks.
        variable_name: Manifest variable whose acquisition support to summarize.
        footprint: Optional boolean selection on the declared grid. The default
            denominator is the entire grid, including unsampled pixels. Supply
            an aligned AOI mask explicitly for AOI-specific fractions.

    Returns:
        Valid pixel counts and fractions per timestamp, including zero-coverage
        dates, and the number of finite, valid observations for each pixel.

    Raises:
        ValueError: If the variable, timeline, grid or selection is inconsistent.
    """
    manifest = stack.manifest
    variables = [item for item in manifest.variables if item.name == variable_name]
    if (
        len(variables) != 1
        or variable_name not in stack.variables
        or variable_name not in stack.validity_masks
    ):
        raise ValueError("expected one declared variable with values and a mask")
    source_id = variables[0].source_reference
    sources = [item for item in manifest.sources if item.source_id == source_id]
    if len(sources) != 1 or not sources[0].timestamps or manifest.grid_shape is None:
        raise ValueError("expected a unique source timeline and declared grid")
    timestamps = tuple(sources[0].timestamps)
    shape = manifest.grid_shape
    values = stack.variables[variable_name]
    mask = stack.validity_masks[variable_name]
    if (
        values.shape != (len(timestamps), *shape)
        or mask.shape != values.shape
        or mask.dtype != np.bool_
    ):
        raise ValueError("variable and mask must match the source timeline and grid")

    pixels = shape[0] * shape[1]
    if footprint is not None:
        if (
            not isinstance(footprint, np.ndarray)
            or footprint.dtype != np.bool_
            or footprint.shape != shape
        ):
            raise ValueError("footprint must be a boolean array matching the grid")
        pixels = int(np.count_nonzero(footprint))
        if pixels == 0:
            raise ValueError("footprint must select at least one pixel")

    # Reuse a single spatial buffer regardless of the number of dates.
    valid = np.empty(shape, dtype=bool)
    by_pixel = np.zeros(shape, dtype=np.int64)
    by_time = np.empty(len(timestamps), dtype=np.int64)
    for index in range(len(timestamps)):
        np.isfinite(values[index], out=valid)
        valid &= mask[index]
        if footprint is not None:
            valid &= footprint
        by_time[index] = np.count_nonzero(valid)
        by_pixel += valid
    if footprint is not None:
        by_pixel[~footprint] = -1
    return ObservationCoverage(
        variable_name=variable_name,
        source_id=source_id,
        timestamps=timestamps,
        footprint_pixels=pixels,
        valid_pixels=by_time,
        valid_fraction=by_time / pixels,
        observations_per_pixel=by_pixel,
    )


def _utc_key(value: str) -> datetime:
    """Parse a contract-compatible date or UTC timestamp for interval checks."""
    try:
        if "T" not in value:
            parsed_date = date.fromisoformat(value)
            if parsed_date.isoformat() != value:
                raise ValueError
            return datetime.combine(parsed_date, time.min, tzinfo=timezone.utc)
        candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ValueError(f"invalid ISO date/timestamp: {value!r}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() != timezone.utc.utcoffset(None):
        raise ValueError(f"timestamp must specify UTC: {value!r}")
    return parsed


def assemble_satellite_stack(
    *,
    stack_id: str,
    variables: tuple[SatelliteVariableInput, ...],
    sources: tuple[SourceMetadata, ...],
    requested_interval: TimeInterval,
    analysis_crs: str,
    grid_transform: tuple[float, float, float, float, float, float],
    aoi_geometry: dict | None,
    processing_version: str,
) -> SatelliteFeatureStack:
    """Validate and assemble aligned satellite variables without resampling.

    The declared CRS, transform and AOI are carried through to CON-03. The
    supplied transform is metadata, not independently checked against arrays
    or source files. ``aoi_geometry=None`` is allowed for AOI-independent
    software work and is explicitly recorded as missing in the manifest.

    Args:
        stack_id: Stable identifier for this processing output.
        variables: Non-empty per-variable data, mask, time and metadata inputs.
        sources: Non-empty source records; each input references one source id.
        requested_interval: Start-inclusive, end-exclusive interval.
        analysis_crs: Declared CRS identifier, for example an EPSG code.
        grid_transform: Six affine coefficients for the common spatial grid.
        aoi_geometry: Verified GeoJSON polygon, or ``None`` when unavailable.
        processing_version: Caller-supplied code/configuration version.

    Returns:
        A stack with invalid/non-finite cells represented by NaN and false mask.

    Raises:
        ValueError: If arrays, times, source references, or grids are inconsistent.
        SchemaValidationError: If contract metadata is structurally invalid.
    """
    if not variables or not sources:
        raise ValueError("at least one variable and one source are required")
    source_map = {source.source_id: source for source in sources}
    if len(source_map) != len(sources):
        raise ValueError("source_id values must be unique")
    if len({item.metadata.name for item in variables}) != len(variables):
        raise ValueError("variable names must be unique")

    start, end = _utc_key(requested_interval.start), _utc_key(requested_interval.end)
    output_values: dict[str, FloatArray] = {}
    output_masks: dict[str, BoolArray] = {}
    spatial_shape: tuple[int, int] | None = None
    variable_metadata: list[VariableMetadata] = []
    valid_data_fraction: dict[str, float] = {}
    referenced_sources: set[str] = set()

    for item in variables:
        if item.source_id not in source_map:
            raise ValueError(f"unknown source_id: {item.source_id}")
        if item.metadata.source_reference != item.source_id:
            raise ValueError("variable source_reference must match its source_id")
        values = np.asarray(item.values)
        mask = item.validity_mask
        if values.ndim != 3 or any(size == 0 for size in values.shape):
            raise ValueError(
                "each variable must have non-empty (time, row, column) data"
            )
        if not np.issubdtype(values.dtype, np.number) or np.iscomplexobj(values):
            raise ValueError("variable values must be real numeric arrays")
        if not isinstance(mask, np.ndarray) or mask.dtype != np.bool_:
            raise ValueError("validity_mask must be a NumPy boolean array")
        if mask.shape != values.shape:
            raise ValueError("validity_mask must match variable data shape")
        if spatial_shape is None:
            spatial_shape = (values.shape[1], values.shape[2])
        elif (values.shape[1], values.shape[2]) != spatial_shape:
            raise ValueError("all variables must use the same declared spatial shape")
        if len(item.timestamps) != values.shape[0]:
            raise ValueError("timestamps count must match the variable time axis")
        if tuple(item.timestamps) != tuple(source_map[item.source_id].timestamps):
            raise ValueError("timestamps must match the referenced source metadata")
        # Variables sharing a source must match its timestamps above. Validate
        # that common timeline only once, without sorting or building a set.
        if item.source_id not in referenced_sources:
            previous = None
            for timestamp in item.timestamps:
                current = _utc_key(timestamp)
                if previous is not None and current <= previous:
                    raise ValueError(
                        "timestamps must be unique and sorted chronologically"
                    )
                if not start <= current < end:
                    raise ValueError(
                        "timestamps must fall within the requested interval"
                    )
                previous = current
            referenced_sources.add(item.source_id)

        with np.errstate(over="ignore", invalid="ignore"):
            copied = values.astype(np.float32, copy=True)
        effective_mask = np.isfinite(copied)
        effective_mask &= mask
        copied[~effective_mask] = np.nan
        output_values[item.metadata.name] = copied
        output_masks[item.metadata.name] = effective_mask
        valid_data_fraction[item.metadata.name] = float(np.mean(effective_mask))
        variable_metadata.append(item.metadata)

    assert spatial_shape is not None
    if referenced_sources != set(source_map):
        raise ValueError("each declared source must be referenced by a variable")
    manifest = ObservationStackManifest(
        stack_id=stack_id,
        analysis_crs=analysis_crs,
        grid_transform=grid_transform,
        grid_shape=spatial_shape,
        aoi_geometry=aoi_geometry,
        sources=list(sources),
        variables=variable_metadata,
        requested_interval=requested_interval,
        processing_version=processing_version,
        limitations=[
            "Assembly validates declared metadata and array shapes; it does not independently verify geospatial registration.",
            "No acquisition, reprojection, resampling, temporal interpolation, or gap filling is performed.",
            "Native/effective resolution and upstream processing must be truthfully supplied in source metadata.",
        ],
        missing_reasons=(
            {"aoi_geometry": "No verified AOI geometry was supplied."}
            if aoi_geometry is None
            else {}
        ),
    )
    return SatelliteFeatureStack(
        output_values, output_masks, valid_data_fraction, manifest
    )
