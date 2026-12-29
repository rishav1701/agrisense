"""Synthetic software tests only. No pilot observations or model scores."""

from dataclasses import replace
from typing import Any

import numpy as np
import pytest

from src.contracts.schemas import (
    ClassDefinition,
    CropClassificationResult,
    EvaluationMetric,
    ProvenanceReference,
)
from src.evaluation.metrics import HoldoutSample, evaluate_spatial_holdout


@pytest.fixture
def fold() -> dict[str, Any]:
    """Create a synthetic fold with unordered class IDs and an unpredicted class."""
    result = CropClassificationResult(
        model_id="synthetic",
        model_version="fixture-v1",
        class_raster="synthetic.tif",
        class_map=[ClassDefinition(code, str(code), "codebook") for code in (40, 0, 7)],
        nodata_code=-1,
        feature_definition_version="fixture-features",
        training_label_sources=[ProvenanceReference("train", "Synthetic training")],
        split_design=ProvenanceReference("fold-A", "Synthetic spatial split"),
    )
    pairs = [(40, 40), (40, 40), (40, 0), (0, 40), (0, 0), (7, 0)]
    return {
        "result": result,
        "samples": [
            HoldoutSample(f"test-{i}", f"held-{i % 2}", a, b)
            for i, (a, b) in enumerate(pairs)
        ],
        "development_groups": ["fit", "tune"],
        "reference_source": ProvenanceReference("test", "Synthetic reference"),
        "independence_verified": True,
    }


def test_confusion_order_arithmetic_and_provenance(fold: dict[str, Any]) -> None:
    """Check noncontiguous codes, zero predictions and per-class denominators."""
    before = fold["result"].to_json()
    evaluation = evaluate_spatial_holdout(**fold)
    assert fold["result"].to_json() == before
    assert evaluation.class_ids == (40, 0, 7)
    assert evaluation.confusion_matrix == ((2, 1, 0), (1, 1, 0), (0, 1, 0))
    scores = {item.metric_name: item.value for item in evaluation.metrics}
    assert scores == pytest.approx(
        {
            "overall_accuracy": 1 / 2,
            "cohen_kappa": 1 / 7,
            "macro_f1": 16 / 45,
            "f1_class_40": 2 / 3,
            "f1_class_0": 2 / 5,
            "f1_class_7": 0,
        }
    )
    assert [m.support_count for m in evaluation.metrics] == [6, 6, 6, 3, 2, 1]
    assert evaluation.source == fold["reference_source"]
    assert evaluation.split_design == fold["result"].split_design
    assert all(m.data_source_reference == "test" for m in evaluation.metrics)
    assert all(m.split_reference == "fold-A" for m in evaluation.metrics)
    assert all(isinstance(m, EvaluationMetric) for m in evaluation.metrics)
    attached = replace(fold["result"], evaluation_metrics=list(evaluation.metrics))
    assert CropClassificationResult.from_json(attached.to_json()) == attached


def test_systematic_disagreement_keeps_negative_kappa(fold: dict[str, Any]) -> None:
    """Keep worse-than-chance performance visible for an inverted binary fold."""
    original = fold["result"]
    fold["result"] = replace(original, class_map=original.class_map[:2])
    fold["samples"] = [
        HoldoutSample("one", "held", 0, 40),
        HoldoutSample("two", "held", 40, 0),
    ]
    scores = evaluate_spatial_holdout(**fold).metrics
    assert {m.metric_name: m.value for m in scores}["cohen_kappa"] == -1


def test_source_renaming_does_not_hide_shared_uri(fold: dict[str, Any]) -> None:
    """Reject a reused source location under a distinct reference ID."""
    uri = "urn:synthetic:original-labels"
    fold["result"].training_label_sources[0].uri = uri
    fold["reference_source"].uri = uri
    with pytest.raises(ValueError, match="overlaps training"):
        evaluate_spatial_holdout(**fold)


def test_reference_implementation_agrees(fold: dict[str, Any]) -> None:
    """Compare several synthetic confusion matrices to scikit-learn."""
    sk = pytest.importorskip("sklearn.metrics")
    codes = [40, 0, 7]
    rng = np.random.default_rng(7)
    actual = np.repeat(codes, [13, 5, 3])
    for predicted in (actual, np.zeros_like(actual), rng.choice(codes, len(actual))):
        fold["samples"] = (
            HoldoutSample(str(i), "held", a, b)
            for i, (a, b) in enumerate(zip(actual, predicted, strict=True))
        )
        evaluated = evaluate_spatial_holdout(**fold)
        np.testing.assert_array_equal(
            evaluated.confusion_matrix,
            sk.confusion_matrix(actual, predicted, labels=codes),
        )
        expected = [
            sk.accuracy_score(actual, predicted),
            sk.cohen_kappa_score(actual, predicted),
            sk.f1_score(actual, predicted, average="macro"),
            *sk.f1_score(actual, predicted, labels=codes, average=None),
        ]
        assert [item.value for item in evaluated.metrics] == pytest.approx(expected)


@pytest.mark.parametrize(
    ("key", "bad", "error"),
    [
        ("independence_verified", False, "verification"),
        ("independence_verified", "yes", "verification"),
        ("reference_source", None, "provenance"),
        ("reference_source", ProvenanceReference(" Train ", "Alias"), "training"),
        ("reference_source", ProvenanceReference("CODEBOOK", "Alias"), "training"),
        ("development_groups", [], "development groups"),
        ("development_groups", "held-0", "collection"),
        ("development_groups", ["fit", " "], "identifier"),
        ("development_groups", ["fit", " HELD-1 "], "spatial group"),
        ("samples", [], "insufficient reference support"),
    ],
)
def test_reject_insufficient_evidence(
    fold: dict[str, Any], key: str, bad: Any, error: str
) -> None:
    """Require explicit verification and spatially disjoint development groups."""
    fold[key] = bad
    with pytest.raises(ValueError, match=error):
        evaluate_spatial_holdout(**fold)
    assert fold["result"].evaluation_metrics is None


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("sample_id", " Test-1 ", "duplicate"),
        ("sample_id", "", "identifier"),
        ("spatial_group", "  ", "identifier"),
        ("spatial_group", "tune", "overlaps"),
        ("spatial_group", "fit", "overlaps"),
        ("predicted_class_id", -1, "nodata"),
        ("reference_class_id", -1, "nodata"),
        ("predicted_class_id", 9, "unknown"),
        ("reference_class_id", 9, "unknown"),
        ("reference_class_id", False, "integers"),
        ("predicted_class_id", 40.0, "integers"),
    ],
)
def test_never_discard_bad_samples(
    fold: dict[str, Any], field: str, value: Any, error: str
) -> None:
    """An invalid matched pair must stop the entire evaluation."""
    rows = fold["samples"]
    rows[0] = replace(rows[0], **{field: value})
    with pytest.raises(ValueError, match=error):
        evaluate_spatial_holdout(**fold)


def test_missing_reference_class_blocks_all_metrics(fold: dict[str, Any]) -> None:
    """Require true support for every declared class even when predicted."""
    fold["samples"] = fold["samples"][:-1] + [HoldoutSample("extra", "held", 40, 7)]
    with pytest.raises(ValueError, match=r"insufficient reference support.*\[7\]"):
        evaluate_spatial_holdout(**fold)


def test_degenerate_codebook_rejected(fold: dict[str, Any]) -> None:
    """Reject a single class or ambiguity between a class and missing data."""
    original = fold["result"]
    for result in (
        replace(original, class_map=original.class_map[:1]),
        replace(original, nodata_code=0),
    ):
        fold["result"] = result
        with pytest.raises(ValueError, match="multiple classes"):
            evaluate_spatial_holdout(**fold)
