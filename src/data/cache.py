"""Atomic, provenance-preserving local cache for prepared CON-03 arrays."""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
from pathlib import Path
from zipfile import BadZipFile

import numpy as np

from src.contracts.schemas import ObservationStackManifest
from src.data.preprocessing import SatelliteFeatureStack

_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


def _cache_path(stack_id: str, cache_dir: Path) -> Path:
    """Return a deterministic path without using the stack ID as a path."""
    if not _SAFE_ID.fullmatch(stack_id):
        raise ValueError("stack_id must contain 1-128 safe ASCII identifier characters")
    digest = hashlib.sha256(stack_id.encode("utf-8")).hexdigest()
    return cache_dir / f"{digest}.npz"


def _expected_shapes(
    manifest: ObservationStackManifest,
) -> dict[str, tuple[int, int, int]]:
    """Resolve each raster's time axis independently against the common grid."""
    if manifest.grid_shape is None:
        raise ValueError("a raster cache requires a declared grid_shape")
    lengths = {source.source_id: len(source.timestamps) for source in manifest.sources}
    if len(lengths) != len(manifest.sources):
        raise ValueError("duplicate source IDs in cache manifest")
    shapes = {}
    for variable in manifest.variables:
        if variable.name in shapes:
            raise ValueError("duplicate variable names in cache manifest")
        count = lengths.get(variable.source_reference)
        if not count:
            raise ValueError(f"missing source timeline for {variable.name!r}")
        shapes[variable.name] = (count, *manifest.grid_shape)
    return shapes


def _validate_arrays(
    name: str, values: np.ndarray, mask: np.ndarray, expected: tuple[int, int, int]
) -> None:
    """Apply identical grid, timeline and dtype checks on reads and writes."""
    if values.shape != expected or mask.shape != expected:
        raise ValueError(
            f"cache shape mismatch for {name!r}: expected {expected}, got {values.shape} and {mask.shape}"
        )
    if (
        mask.dtype != np.bool_
        or not np.issubdtype(values.dtype, np.number)
        or np.iscomplexobj(values)
    ):
        raise ValueError(f"invalid values or boolean mask for {name!r}")


def write_observation_cache(
    stack: SatelliteFeatureStack,
    *,
    cache_dir: str | Path,
) -> Path:
    """Write arrays, masks, and the CON-03 manifest as one atomic NPZ file.

    The archive uses NumPy's non-pickle array format. A temporary file is
    flushed and atomically replaced into the cache directory so a reader sees
    either the previous complete stack or the new complete stack.

    Args:
        stack: Fully assembled stack with validated metadata.
        cache_dir: Local cache directory, normally an ignored data/cache path.

    Returns:
        Path to the cache archive.

    Raises:
        ValueError: If values or masks disagree with the manifest or have invalid types.
    """
    cache_root = Path(cache_dir)
    cache_root.mkdir(parents=True, exist_ok=True)
    target = _cache_path(stack.manifest.stack_id, cache_root)
    variable_names = tuple(stack.variables)
    if not variable_names or set(variable_names) != set(stack.validity_masks):
        raise ValueError("stack values and masks must contain the same variables")
    shapes = _expected_shapes(stack.manifest)
    if set(variable_names) != set(shapes):
        raise ValueError("stack arrays must match manifest variable names")

    arrays: dict[str, np.ndarray] = {
        "__manifest_json__": np.asarray(stack.manifest.to_json()),
    }
    for index, (name, expected) in enumerate(shapes.items()):
        values = np.asarray(stack.variables[name])
        mask = np.asarray(stack.validity_masks[name])
        _validate_arrays(name, values, mask, expected)
        arrays[f"values_{index}"] = values
        arrays[f"mask_{index}"] = mask

    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".stack-", suffix=".tmp", dir=cache_root
    )
    try:
        with os.fdopen(descriptor, "wb") as stream:
            np.savez_compressed(stream, **arrays)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, target)
    except Exception:
        Path(temporary_name).unlink(missing_ok=True)
        raise
    return target


def read_observation_cache(
    stack_id: str,
    *,
    cache_dir: str | Path,
) -> SatelliteFeatureStack:
    """Load and structurally validate an atomic CON-03 cache archive.

    Args:
        stack_id: Expected stack identifier.
        cache_dir: Local cache directory used for writing.

    Returns:
        Reconstructed arrays, masks, valid fractions, and manifest.

    Raises:
        FileNotFoundError: If no archive exists for ``stack_id``.
        ValueError: If the archive is corrupt or inconsistent with its manifest.
    """
    path = _cache_path(stack_id, Path(cache_dir))
    if not path.is_file():
        raise FileNotFoundError(f"no cached observation stack for {stack_id!r}")

    try:
        with np.load(path, allow_pickle=False) as archive:
            manifest = ObservationStackManifest.from_json(
                str(archive["__manifest_json__"].item())
            )
            if manifest.stack_id != stack_id:
                raise ValueError("cache manifest stack_id does not match request")
            shapes = _expected_shapes(manifest)
            values, masks, fractions = {}, {}, {}
            for index, (name, expected) in enumerate(shapes.items()):
                values[name] = archive[f"values_{index}"]
                masks[name] = archive[f"mask_{index}"]
                _validate_arrays(name, values[name], masks[name], expected)
                fractions[name] = float(np.mean(masks[name]))
    except (BadZipFile, EOFError, KeyError, OSError, ValueError) as exc:
        raise ValueError(
            f"invalid observation cache archive: {path.name}: {exc}"
        ) from exc
    return SatelliteFeatureStack(values, masks, fractions, manifest)
