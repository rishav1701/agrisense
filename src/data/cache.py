"""Atomic, provenance-preserving local cache for prepared CON-03 arrays."""

from __future__ import annotations

import hashlib
import os
import re
import tempfile
from pathlib import Path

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
        ValueError: If values and masks do not cover the same variables.
    """
    cache_root = Path(cache_dir)
    cache_root.mkdir(parents=True, exist_ok=True)
    target = _cache_path(stack.manifest.stack_id, cache_root)
    variable_names = tuple(stack.variables)
    if not variable_names or set(variable_names) != set(stack.validity_masks):
        raise ValueError("stack values and masks must contain the same variables")
    if set(variable_names) != {item.name for item in stack.manifest.variables}:
        raise ValueError("stack arrays must match manifest variable names")

    arrays: dict[str, np.ndarray] = {
        "__manifest_json__": np.asarray(stack.manifest.to_json()),
    }
    for index, name in enumerate(item.name for item in stack.manifest.variables):
        values = np.asarray(stack.variables[name])
        mask = np.asarray(stack.validity_masks[name])
        if (
            values.shape != mask.shape
            or mask.dtype != np.bool_
            or not np.issubdtype(values.dtype, np.number)
            or np.iscomplexobj(values)
        ):
            raise ValueError(f"invalid values or boolean mask for {name!r}")
        arrays[f"values_{index}"] = values
        arrays[f"mask_{index}"] = mask

    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{target.stem}.", suffix=".tmp", dir=cache_root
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
            names = [item.name for item in manifest.variables]
            values = {
                name: np.asarray(archive[f"values_{index}"]).copy()
                for index, name in enumerate(names)
            }
            masks = {
                name: np.asarray(archive[f"mask_{index}"]).copy()
                for index, name in enumerate(names)
            }
    except (KeyError, OSError, ValueError) as exc:
        raise ValueError(f"invalid observation cache archive: {path.name}") from exc

    fractions: dict[str, float] = {}
    for name in names:
        if values[name].shape != masks[name].shape or masks[name].dtype != np.bool_:
            raise ValueError(f"cached data/mask mismatch for {name!r}")
        if values[name].ndim != 3:
            raise ValueError(f"cached variable {name!r} is not time-row-column data")
        fractions[name] = float(np.mean(masks[name]))
    return SatelliteFeatureStack(values, masks, fractions, manifest)
