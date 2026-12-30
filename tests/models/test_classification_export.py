"""Synthetic software checks for classification GeoTIFFs and CON-04 metadata."""

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from src.contracts.schemas import CropClassificationResult, ObservationStackManifest
from src.data.preprocessing import SatelliteFeatureStack
from src.models.classifier import (
    create_random_forest,
    load_crop_classifier,
    predict_crop_raster,
    save_crop_classifier,
)
from tests.data import test_cache
from tests.models.test_classifier import fit_test_model

rasterio = pytest.importorskip("rasterio")
export = pytest.importorskip("src.models.classification_export")
synthetic_stack = test_cache.stack


@pytest.fixture
def inputs(tmp_path: Path, synthetic_stack: SatelliteFeatureStack) -> dict[str, Any]:
    """Prepare a synthetic grid with a valid zero ID, a mask and a missing value."""
    model = fit_test_model()
    return {
        "model": model,
        "model_id": "synthetic-classifier",
        "model_version": "test-v1",
        "feature_definition_version": "test-features-v2",
        "feature_names": model.feature_names,
        "features": np.array(
            [[[0.1, 1], [0.9, 1], [0.5, np.nan]], [[0.7, 2], [0.4, 1], [0.8, 3]]],
            dtype=np.float32,
        ),
        "validity_mask": np.array([[True, True, True], [False, True, True]]),
        "observations": replace(synthetic_stack.manifest, grid_shape=(2, 3)),
        "output_dir": tmp_path / "map",
    }


def test_round_trip(inputs: dict[str, Any]) -> None:
    """Compare both exports with independent calls to the existing predictor."""
    expected = predict_crop_raster(
        model=inputs["model"],
        features=inputs["features"],
        feature_names=inputs["feature_names"],
        validity_mask=inputs["validity_mask"],
    )
    result = export.predict_and_export_crop_raster(**inputs)
    folder = inputs["output_dir"]
    observed = inputs["observations"]
    assert (
        ObservationStackManifest.from_json(
            (folder / "observations.json").read_text(encoding="utf-8")
        )
        == observed
    )
    assert (
        CropClassificationResult.from_json(
            (folder / "manifest.json").read_text(encoding="utf-8")
        )
        == result
    )
    assert result.evaluation_metrics is None
    assert result.class_map == list(expected.class_map)
    context = inputs["model"].training_context
    assert result.training_label_sources == list(context.label_sources)
    assert result.split_design == context.split_design
    assert result.probability_raster.calibration_status == "uncalibrated"
    assert set(expected.limitations) <= set(result.probability_raster.limitations)
    with (
        rasterio.open(folder / result.class_raster) as classes,
        rasterio.open(
            folder / result.probability_raster.asset_reference
        ) as uncertainty,
    ):
        for raster in (classes, uncertainty):
            assert raster.shape == observed.grid_shape
            assert raster.crs.to_string() == observed.analysis_crs
            assert tuple(raster.transform)[:6] == observed.grid_transform
            assert raster.tags()["stack_id"] == observed.stack_id
            assert raster.tags()["model_id"] == result.model_id
            assert raster.tags()["model_version"] == result.model_version
            assert (
                raster.tags()["feature_definition_version"]
                == result.feature_definition_version
            )
            assert json.loads(raster.tags()["feature_names"]) == list(
                inputs["feature_names"]
            )
            assert raster.tags()["training_season"] == context.season_reference
            for i in raster.indexes:
                np.testing.assert_array_equal(
                    raster.read_masks(i) > 0, expected.valid_mask
                )
        assert classes.nodata == -1 and classes.dtypes == ("int32",)
        assert classes.read(1, masked=True)[0, 0] == 0
        np.testing.assert_array_equal(classes.read(1), expected.class_ids)
        assert uncertainty.tags()["calibration_status"] == "uncalibrated"
        assert uncertainty.descriptions == (
            "max_class_probability",
            "predictive_entropy_nats",
        )
        assert uncertainty.units == ("unitless", "nats")
        assert np.isnan(uncertainty.nodata)
        np.testing.assert_array_equal(
            uncertainty.read(1), expected.max_class_probability
        )
        np.testing.assert_array_equal(
            uncertainty.read(2), expected.predictive_entropy_nats
        )


def test_saved_forest_reproduces_geotiffs(
    inputs: dict[str, Any], tmp_path: Path
) -> None:
    """Use the optional scikit-learn estimator with synthetic software fixtures."""
    pytest.importorskip("sklearn")
    forest = create_random_forest(
        n_estimators=5, max_features=2, min_samples_leaf=1, random_state=17, n_jobs=1
    )
    model = fit_test_model(estimator=forest)
    inputs["model"] = model
    original = export.predict_and_export_crop_raster(**inputs)
    path = tmp_path / "fixture.joblib"
    save_crop_classifier(model=model, path=path)
    inputs["model"] = load_crop_classifier(path=path)
    first_dir = inputs["output_dir"]
    inputs["output_dir"] = tmp_path / "second"
    restored = export.predict_and_export_crop_raster(**inputs)
    assert original == restored
    for name in (original.class_raster, original.probability_raster.asset_reference):
        with (
            rasterio.open(first_dir / name) as first,
            rasterio.open(inputs["output_dir"] / name) as second,
        ):
            np.testing.assert_array_equal(first.read(), second.read())
            np.testing.assert_array_equal(first.read_masks(), second.read_masks())


def test_no_valid_pixels(inputs: dict[str, Any]) -> None:
    """Keep a wholly missing window empty in all bands."""
    inputs["validity_mask"][:] = False
    result = export.predict_and_export_crop_raster(**inputs)
    for name in (result.class_raster, result.probability_raster.asset_reference):
        with rasterio.open(inputs["output_dir"] / name) as raster:
            assert raster.read(masked=True).count() == 0


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("crs", "analysis CRS"),
        ("transform", "affine transform"),
        ("singular", "invertible"),
        ("shape", "dimensions"),
        ("unverified", "verified training"),
        ("labels", "label sources"),
        ("features", "feature names"),
        ("version", "model_version"),
    ],
)
def test_invalid_export_rejected(
    inputs: dict[str, Any], case: str, message: str
) -> None:
    """Require a usable grid, compatible inputs and traceable training metadata."""
    grid = inputs["observations"]
    if case == "crs":
        grid.analysis_crs = None
    elif case == "transform":
        grid.grid_transform = None
    elif case == "singular":
        grid.grid_transform = (10, 20, 100, 5, 10, 200)
    elif case == "shape":
        grid.grid_shape = (3, 2)
    elif case in ("unverified", "labels"):
        model = inputs["model"]
        changes = (
            {"labels_verified": False}
            if case == "unverified"
            else {"label_sources": ()}
        )
        inputs["model"] = replace(
            model, training_context=replace(model.training_context, **changes)
        )
    elif case == "features":
        inputs["feature_names"] = inputs["feature_names"][::-1]
    else:
        inputs["model_version"] = ""
    with pytest.raises(ValueError, match=message):
        export.predict_and_export_crop_raster(**inputs)
    assert not inputs["output_dir"].exists()


def test_no_overwrite(inputs: dict[str, Any]) -> None:
    """Never replace an existing result directory."""
    folder = inputs["output_dir"]
    folder.mkdir()
    prior = folder / "classes.tif"
    prior.write_bytes(b"synthetic previous output")
    with pytest.raises(FileExistsError):
        export.predict_and_export_crop_raster(**inputs)
    assert prior.read_bytes() == b"synthetic previous output"


def test_failed_publication(
    inputs: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A late write failure must not leave a partial product or temporary files."""

    def fail_manifest(self: CropClassificationResult) -> str:
        raise OSError("simulated write failure")

    monkeypatch.setattr(CropClassificationResult, "to_json", fail_manifest)
    with pytest.raises(OSError, match="simulated write failure"):
        export.predict_and_export_crop_raster(**inputs)
    assert not list(inputs["output_dir"].parent.iterdir())
