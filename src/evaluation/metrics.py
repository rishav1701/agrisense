"""Compute CON-04 metrics for one independently reviewed spatial holdout.

The caller supplies paired observations and predictions. This module cannot
establish source independence, correct geolocation or sample suitability.
It does not fit a model, choose a split or publish results.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from numbers import Integral

from src.contracts.schemas import (
    CropClassificationResult,
    EvaluationMetric,
    ProvenanceReference,
)


@dataclass(frozen=True)
class HoldoutSample:
    """One matched observation and prediction with a unique reference ID."""

    sample_id: str
    spatial_group: str
    reference_class_id: int
    predicted_class_id: int


@dataclass(frozen=True)
class SpatialEvaluation:
    """One fold in class-map order, with reference rows and prediction columns."""

    model_id: str
    model_version: str
    class_raster: str
    source: ProvenanceReference
    split_design: ProvenanceReference
    class_ids: tuple[int, ...]
    confusion_matrix: tuple[tuple[int, ...], ...]
    metrics: tuple[EvaluationMetric, ...]


def _identifier(value: str) -> str:
    """Normalize identifiers for duplicate and overlap checks."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("expected a non-empty identifier")
    return value.strip().casefold()


def _class_index(value: int, indices: dict[int, int], nodata: int) -> int:
    """Reject invalid pairs instead of silently excluding difficult samples."""
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError("class IDs must be integers")
    if value == nodata:
        raise ValueError("nodata requires an explicit coverage review")
    if value not in indices:
        raise ValueError("unknown class ID")
    return indices[value]


def evaluate_spatial_holdout(
    *,
    result: CropClassificationResult,
    samples: Iterable[HoldoutSample],
    development_groups: Iterable[str],
    reference_source: ProvenanceReference,
    independence_verified: bool,
) -> SpatialEvaluation:
    """Score one spatial fold with one vote per matched reference sample.

    Args:
        result: CON-04 output whose split design describes this fold.
        samples: Matched held-out observations and predictions from that raster.
        development_groups: All groups used for fitting, tuning or model
            selection, using the same block identifiers as the held-out samples.
        reference_source: Provenance for the independent reference labels.
        independence_verified: Explicit caller attestation of reviewed label
            lineage, independence and isolation from model development.

    Returns:
        The confusion matrix, overall accuracy, unweighted Cohen's kappa,
        macro F1 and per-class F1. Class support counts use reference rows.
        The original classification result remains unchanged.

    Raises:
        ValueError: If provenance, separation or multiclass support is missing,
            or any sample is duplicated, unknown or nodata.
    """
    if independence_verified is not True:
        raise ValueError("independent holdout verification is required")
    if not isinstance(reference_source, ProvenanceReference):
        raise ValueError("reference source provenance is required")
    training_sources = {
        _identifier(item.reference_id) for item in result.training_label_sources
    }
    training_sources.update(
        _identifier(item.label_source_reference) for item in result.class_map
    )
    same_uri = reference_source.uri is not None and any(
        item.uri is not None and item.uri.strip() == reference_source.uri.strip()
        for item in result.training_label_sources
    )
    if same_uri or _identifier(reference_source.reference_id) in training_sources:
        raise ValueError("reference source overlaps training labels")
    if isinstance(development_groups, (str, bytes)):
        raise ValueError("provide a collection of development groups")
    excluded = {_identifier(group) for group in development_groups}
    if not excluded:
        raise ValueError("development groups are required to check spatial isolation")

    ids = tuple(item.class_id for item in result.class_map)
    indices = {code: i for i, code in enumerate(ids)}
    if len(ids) < 2 or result.nodata_code in indices:
        raise ValueError("need multiple classes distinct from the nodata code")
    matrix = [[0] * len(ids) for _ in ids]
    seen = set()
    for sample in samples:
        if _identifier(sample.spatial_group) in excluded:
            raise ValueError("spatial group overlaps model development")
        key = _identifier(sample.sample_id)
        if key in seen:
            raise ValueError("duplicate holdout sample")
        seen.add(key)
        row = _class_index(sample.reference_class_id, indices, result.nodata_code)
        col = _class_index(sample.predicted_class_id, indices, result.nodata_code)
        matrix[row][col] += 1

    support = [sum(row) for row in matrix]
    missing = [code for code, count in zip(ids, support, strict=True) if not count]
    if missing:
        raise ValueError(f"insufficient reference support for class IDs {missing}")
    predicted = [sum(column) for column in zip(*matrix, strict=True)]
    total = sum(support)
    hits = sum(row[i] for i, row in enumerate(matrix))
    # Keep marginal products as integer counts until the final kappa division.
    expected = sum(a * b for a, b in zip(support, predicted, strict=True))
    kappa = (total * hits - expected) / (total * total - expected)
    f1 = [2 * row[i] / (support[i] + predicted[i]) for i, row in enumerate(matrix)]

    def metric(name: str, value: float, count: int) -> EvaluationMetric:
        return EvaluationMetric(
            metric_name=name,
            value=value,
            data_source_reference=reference_source.reference_id,
            support_count=count,
            split_reference=result.split_design.reference_id,
        )

    return SpatialEvaluation(
        model_id=result.model_id,
        model_version=result.model_version,
        class_raster=result.class_raster,
        source=reference_source,
        split_design=result.split_design,
        class_ids=ids,
        confusion_matrix=tuple(tuple(row) for row in matrix),
        metrics=(
            metric("overall_accuracy", hits / total, total),
            metric("cohen_kappa", kappa, total),
            metric("macro_f1", sum(f1) / len(ids), total),
            *(
                metric(f"f1_class_{code}", f1[i], support[i])
                for i, code in enumerate(ids)
            ),
        ),
    )
