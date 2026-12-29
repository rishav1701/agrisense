"""Write estimated crop classes and model-relative uncertainty on a CON-03 grid.

This optional Rasterio adapter uses the existing classifier. It does not select
features, fit models, resample observations or compute evaluation metrics.
"""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import rasterio
from numpy.typing import NDArray
from rasterio import Affine
from rasterio.crs import CRS

from src.contracts.schemas import (
    CropClassificationResult,
    ObservationStackManifest,
    ProbabilityRaster,
)
from src.models.classifier import FittedCropClassifier, predict_crop_raster


def predict_and_export_crop_raster(
    *,
    model: FittedCropClassifier,
    model_id: str,
    model_version: str,
    feature_definition_version: str,
    features: NDArray[np.number],
    feature_names: tuple[str, ...],
    validity_mask: NDArray[np.bool_],
    observations: ObservationStackManifest,
    output_dir: str | Path,
) -> CropClassificationResult:
    """Run the classifier for one prepared grid or window and save its outputs.

    Args:
        model: Fitted classifier with verified training provenance.
        model_id: Identifier of the supplied model.
        model_version: Version of the fitted model.
        feature_definition_version: Version of the upstream feature preparation.
        features: Prepared array in row, column, feature order.
        feature_names: Ordered identifiers of the prepared feature channels.
        validity_mask: Boolean array marking eligible grid cells.
        observations: CON-03 manifest for this exact grid. The caller is
            responsible for geographic alignment and feature derivation.
        output_dir: New local directory for the two GeoTIFFs and manifests.

    Returns:
        The CON-04 result with asset paths relative to the output directory.

    Raises:
        FileExistsError: If the target directory already exists.
        ValueError: For incomplete provenance, invalid registration or
            incompatible classifier inputs.
    """
    target = Path(output_dir)
    if target.exists():
        raise FileExistsError(f"Choose a new classification directory: {target}")
    if not observations.analysis_crs or observations.grid_transform is None:
        raise ValueError("a declared analysis CRS and affine transform are required")
    if features.shape[:2] != observations.grid_shape:
        raise ValueError("feature dimensions disagree with the observation grid")
    affine = Affine(*observations.grid_transform)
    if affine.is_degenerate or not np.isfinite(affine.determinant):
        raise ValueError("the observation grid transform must be invertible")
    crs = CRS.from_user_input(observations.analysis_crs)
    context = model.training_context
    if context.labels_verified is not True:
        raise ValueError("classification export requires verified training labels")
    source_ids = {source.reference_id for source in context.label_sources}
    if len(source_ids) != len(context.label_sources) or any(
        item.label_source_reference not in source_ids for item in model.class_map
    ):
        raise ValueError("class map requires unambiguous training label sources")

    uncertainty = ProbabilityRaster(
        asset_reference="uncertainty.tif",
        calibration_status="uncalibrated",
        limitations=[
            "Band 1 stores maximum class probability. Band 2 stores predictive entropy in nats.",
        ],
    )
    result = CropClassificationResult(
        model_id=model_id,
        model_version=model_version,
        feature_definition_version=feature_definition_version,
        class_raster="classes.tif",
        class_map=list(model.class_map),
        nodata_code=-1,
        training_label_sources=list(context.label_sources),
        split_design=context.split_design,
        probability_raster=uncertainty,
        evaluation_metrics=None,
    )
    prediction = predict_crop_raster(
        model=model,
        features=features,
        feature_names=feature_names,
        validity_mask=validity_mask,
    )
    uncertainty.limitations.extend(prediction.limitations)
    profile = {
        "driver": "GTiff",
        "height": features.shape[0],
        "width": features.shape[1],
        "crs": crs,
        "transform": affine,
        "compress": "deflate",
    }
    tags = {
        "status": "Model estimate without independent evaluation",
        "model_id": result.model_id,
        "model_version": result.model_version,
        "feature_definition_version": feature_definition_version,
        "feature_names": json.dumps(feature_names),
        "stack_id": observations.stack_id,
        "observation_manifest": "observations.json",
        "classification_manifest": "manifest.json",
        "training_aoi": context.aoi_reference,
        "training_season": context.season_reference,
        "label_protocol": context.label_protocol,
        "use_terms_reference": context.use_terms_reference,
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as directory:
        staged = Path(directory) / "result"
        staged.mkdir()
        with rasterio.open(
            staged / result.class_raster,
            "w",
            **profile,
            count=1,
            dtype="int32",
            nodata=result.nodata_code,
        ) as output:
            output.write(prediction.class_ids, 1)
            output.set_band_description(1, "estimated_crop_class_id")
            output.update_tags(**tags)
        with rasterio.open(
            staged / uncertainty.asset_reference,
            "w",
            **profile,
            count=2,
            dtype="float32",
            nodata=np.nan,
        ) as output:
            output.write(prediction.max_class_probability, 1)
            output.write(prediction.predictive_entropy_nats, 2)
            output.descriptions = ("max_class_probability", "predictive_entropy_nats")
            output.set_band_unit(1, "unitless")
            output.set_band_unit(2, "nats")
            output.update_tags(
                **tags, calibration_status=uncertainty.calibration_status
            )
        (staged / "observations.json").write_text(
            observations.to_json(), encoding="utf-8"
        )
        (staged / "manifest.json").write_text(result.to_json(), encoding="utf-8")
        staged.rename(target)
    return result
