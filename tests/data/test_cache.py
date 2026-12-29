"""Synthetic software tests for CON-03 cache integrity and atomic replacement."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from src.contracts.schemas import TimeInterval
from src.data.cache import read_observation_cache, write_observation_cache
from src.data.preprocessing import SatelliteFeatureStack, assemble_satellite_stack
from tests.data.test_preprocessing import source, variable


@pytest.fixture
def stack() -> SatelliteFeatureStack:
    """Build a synthetic common grid with independent acquisition timelines."""
    a = ("2023-01-01", "2023-01-04")
    b = ("2023-01-02",)
    return assemble_satellite_stack(
        stack_id="synthetic-cache",
        variables=(
            variable("first", "a", a, [[[1, np.nan]], [[2, 3]]]),
            variable("second", "b", b, [[[4, 5]]]),
        ),
        sources=(source("b", list(b)), source("a", list(a))),
        requested_interval=TimeInterval("2023-01-01", "2023-01-05"),
        analysis_crs="EPSG:32644",
        grid_transform=(10, 0, 100, 0, -10, 200),
        aoi_geometry=None,
        processing_version="synthetic-test",
    )


def test_independent_timelines_round_trip(
    tmp_path: Path, stack: SatelliteFeatureStack
) -> None:
    """Preserve provenance, source-specific masks and missing values."""
    write_observation_cache(stack, cache_dir=tmp_path)
    result = read_observation_cache(stack.manifest.stack_id, cache_dir=tmp_path)
    assert result.manifest == stack.manifest
    assert result.valid_data_fraction == {"first": 0.75, "second": 1.0}
    for name in stack.variables:
        np.testing.assert_array_equal(result.variables[name], stack.variables[name])
        np.testing.assert_array_equal(
            result.validity_masks[name], stack.validity_masks[name]
        )


@pytest.mark.parametrize("shape", [(1, 1, 2), (2, 2, 1), (2, 2)])
def test_inconsistent_shapes_rejected_on_both_paths(
    tmp_path: Path, stack: SatelliteFeatureStack, shape: tuple[int, ...]
) -> None:
    """Matching data and mask shapes must still agree with the manifest."""
    path = write_observation_cache(stack, cache_dir=tmp_path)
    original = path.read_bytes()
    data = np.zeros(shape, dtype=np.float32)
    mask = np.ones(shape, dtype=bool)
    invalid = replace(
        stack,
        variables={**stack.variables, "first": data},
        validity_masks={**stack.validity_masks, "first": mask},
    )
    with pytest.raises(ValueError, match="shape mismatch"):
        write_observation_cache(invalid, cache_dir=tmp_path)
    assert path.read_bytes() == original
    with np.load(path, allow_pickle=False) as archive:
        arrays = dict(archive)
    arrays.update(values_0=data, mask_0=mask)
    np.savez(path, **arrays)
    with pytest.raises(ValueError, match="shape mismatch"):
        read_observation_cache(stack.manifest.stack_id, cache_dir=tmp_path)


def test_unresolvable_metadata(tmp_path: Path, stack: SatelliteFeatureStack) -> None:
    """Fail when no unique timeline or regular grid can be determined."""
    stack.manifest.sources[0].source_id = "a"
    with pytest.raises(ValueError, match="duplicate source"):
        write_observation_cache(stack, cache_dir=tmp_path)
    stack.manifest.sources[0].source_id = "other"
    with pytest.raises(ValueError, match="missing source timeline"):
        write_observation_cache(stack, cache_dir=tmp_path)
    stack.manifest.grid_shape = None
    with pytest.raises(ValueError, match="grid_shape"):
        write_observation_cache(stack, cache_dir=tmp_path)


def test_wrong_mask_type_and_truncated_archive(
    tmp_path: Path, stack: SatelliteFeatureStack
) -> None:
    """Reject non-boolean masks and report broken archives as validation errors."""
    invalid = replace(
        stack,
        validity_masks={
            **stack.validity_masks,
            "first": stack.validity_masks["first"].astype(np.uint8),
        },
    )
    with pytest.raises(ValueError, match="boolean mask"):
        write_observation_cache(invalid, cache_dir=tmp_path)
    path = write_observation_cache(stack, cache_dir=tmp_path)
    path.write_bytes(path.read_bytes()[:50])
    with pytest.raises(ValueError, match="invalid observation cache"):
        read_observation_cache(stack.manifest.stack_id, cache_dir=tmp_path)
