"""Fit an exploratory village-isolated Random Forest for the Jurala pilot.

This experiment consumes local TGRAC point labels and provisional Sentinel-1/2
rasters. It writes its model, features, and run manifest only to the ignored
local cache. It does not evaluate accuracy or produce an accepted crop map.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from rasterio.warp import transform

from src.contracts.schemas import ClassDefinition, ProvenanceReference
from src.models.classifier import (
    VerifiedTrainingContext,
    create_random_forest,
    fit_crop_classifier,
    save_crop_classifier,
)

LABEL_PATH = Path("data/cache/satellite-handoff/labels/tgrac_layer8_jurala_2021.json")
S2_ROOT = Path("data/cache/satellite-handoff/sentinel2/products")
S1_ROOT = Path("data/cache/satellite-handoff/sentinel1/products")
OUTPUT_ROOT = Path("data/cache/satellite-handoff/crop-rf-exploratory")
SEED = 2026
VALIDATION_VILLAGES = {"SOLIPURAM", "GUMMADAM"}
TEST_VILLAGES = {"RECHINTALA", "JURIAL"}
SAMPLE_STATUS = "Crop is present and clearly identifiable"


def _english_label(raw_label: str) -> str:
    """Return the source's English label component without altering the raw text."""
    return raw_label.split("|", maxsplit=1)[0].strip()


def _raster_features(
    label_rows: list[dict[str, Any]],
) -> tuple[np.ndarray, list[str], list[int]]:
    """Extract compact seasonal summaries at label GPS points."""
    s2_paths = sorted(S2_ROOT.glob("2021-*.tif"))
    s1_paths = sorted(S1_ROOT.glob("2021-*.tif"))
    if not s2_paths or not s1_paths:
        raise FileNotFoundError(
            "Provisional Sentinel-1 and Sentinel-2 products are required"
        )

    with rasterio.open(s2_paths[0]) as template:
        target_crs = template.crs
    eastings, northings = transform(
        "EPSG:4326",
        target_crs,
        [float(row["longitude"]) for row in label_rows],
        [float(row["latitude"]) for row in label_rows],
    )
    coordinates = list(zip(eastings, northings, strict=True))
    s2_samples: list[list[tuple[float, float]]] = [[] for _ in label_rows]
    s1_samples: list[list[tuple[float, float, float]]] = [[] for _ in label_rows]

    for path in s2_paths:
        with rasterio.open(path) as raster:
            if raster.crs != target_crs:
                raise ValueError(f"Mixed Sentinel-2 CRS in {path}")
            samples = raster.sample(coordinates, indexes=[1, 2, 3])
            for index, sample in enumerate(samples):
                ndvi, evi, valid = (float(value) for value in sample)
                if valid > 0 and np.isfinite(ndvi) and np.isfinite(evi):
                    s2_samples[index].append((ndvi, evi))

    for path in s1_paths:
        with rasterio.open(path) as raster:
            if raster.crs != target_crs:
                raise ValueError(f"Mixed Sentinel-1 CRS in {path}")
            samples = raster.sample(coordinates, indexes=[1, 2, 3, 4])
            for index, sample in enumerate(samples):
                vv, vh, ratio, valid = (float(value) for value in sample)
                if (
                    valid > 0
                    and np.isfinite(vv)
                    and np.isfinite(vh)
                    and np.isfinite(ratio)
                ):
                    s1_samples[index].append((vv, vh, ratio))

    names = [
        "s2_ndvi_median",
        "s2_ndvi_max",
        "s2_evi_median",
        "s2_evi_max",
        "s2_ndvi_first",
        "s2_ndvi_last",
        "s2_ndvi_observation_count",
        "s1_vv_db_median",
        "s1_vh_db_median",
        "s1_vh_vv_linear_ratio_median",
        "s1_vv_db_standard_deviation",
        "s1_vh_db_standard_deviation",
        "s1_observation_count",
    ]
    matrix: list[list[float]] = []
    included: list[int] = []
    for index, (s2_values, s1_values) in enumerate(
        zip(s2_samples, s1_samples, strict=True)
    ):
        if not s2_values or not s1_values:
            continue
        ndvi_values = np.asarray([item[0] for item in s2_values], dtype=np.float64)
        evi_values = np.asarray([item[1] for item in s2_values], dtype=np.float64)
        sar_values = np.asarray(s1_values, dtype=np.float64)
        row = [
            float(np.median(ndvi_values)),
            float(np.max(ndvi_values)),
            float(np.median(evi_values)),
            float(np.max(evi_values)),
            float(ndvi_values[0]),
            float(ndvi_values[-1]),
            float(len(s2_values)),
            float(np.median(sar_values[:, 0])),
            float(np.median(sar_values[:, 1])),
            float(np.median(sar_values[:, 2])),
            float(np.std(sar_values[:, 0])),
            float(np.std(sar_values[:, 1])),
            float(len(s1_values)),
        ]
        matrix.append(row)
        included.append(index)
    return np.asarray(matrix, dtype=np.float64), names, included


def _sha256(path: Path) -> str:
    """Return the SHA-256 digest for an input file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    """Fit a source-traceable exploratory model using fixed village groups."""
    label_document = json.loads(LABEL_PATH.read_text(encoding="utf-8"))
    rows = [
        row
        for row in label_document["features"]
        if row.get("raw_label") and row.get("village") and row.get("mandal")
    ]
    x_all, feature_names, included = _raster_features(rows)
    used_rows = [rows[index] for index in included]
    labels_by_name = [_english_label(str(row["raw_label"])) for row in used_rows]
    class_names = sorted(set(labels_by_name))
    ids = {name: index + 1 for index, name in enumerate(class_names)}
    y = np.asarray([ids[name] for name in labels_by_name], dtype=np.int32)
    groups = np.asarray(
        [f"{row['mandal']}::{row['village']}" for row in used_rows], dtype=object
    )
    partitions = np.asarray(
        [
            "validation"
            if str(row["village"]).upper() in VALIDATION_VILLAGES
            else "test"
            if str(row["village"]).upper() in TEST_VILLAGES
            else "train"
            for row in used_rows
        ],
        dtype=object,
    )

    label_source = ProvenanceReference(
        reference_id="DS-04-TGRAC-L8-2021-LIVE",
        description="TGRAC All Crops Survey CTO Records, layer 8, limited to the Jurala AOI and Kharif 2021 window.",
        uri=label_document["source"],
        attribution="TGRAC Telangana; internal non-commercial academic research with attribution.",
        terms="TGRAC website non-commercial teaching/research/extension use; redistribution not claimed.",
        limitations=[
            "Public point labels are a sample, not field polygons.",
            "GPS positional accuracy is undocumented.",
            "Current service content yielded a slightly different count from the prior audit.",
        ],
    )
    split_source = ProvenanceReference(
        reference_id="SC002-VILLAGE-SPLIT-2026-11-28",
        description="Village-isolated exploratory split; fixed validation/test villages are listed in the run manifest.",
        limitations=[
            "Village isolation is not a guarantee of geographic distance between neighboring villages.",
            "Minority classes are too sparse for independent class-wise evaluation.",
        ],
    )
    class_map = tuple(
        ClassDefinition(
            class_id=ids[name],
            class_name=name,
            label_source_reference=label_source.reference_id,
        )
        for name in class_names
    )
    context = VerifiedTrainingContext(
        labels_verified=True,
        label_sources=(label_source,),
        label_protocol="Use source records marked Crop is present and clearly identifiable; retain raw bilingual label separately; use English component only as model class key.",
        aoi_reference="config/study_area.geojson (TGRAC I&CAD layer 9 published AOI)",
        season_reference="Kharif 2021; TGRAC survey dates 2021-08-27 through 2021-10-22",
        use_terms_reference="Internal, non-commercial academic use with TGRAC attribution; no redistribution claim.",
        split_design=split_source,
    )
    estimator = create_random_forest(
        n_estimators=200,
        max_features="sqrt",
        min_samples_leaf=2,
        random_state=SEED,
        n_jobs=-1,
    )
    estimator.set_params(class_weight="balanced_subsample")
    model = fit_crop_classifier(
        estimator=estimator,
        features=x_all,
        labels=y,
        spatial_groups=groups,
        partitions=partitions,
        class_map=class_map,
        feature_names=tuple(feature_names),
        training_context=context,
    )

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    model_path = OUTPUT_ROOT / "exploratory_random_forest.joblib"
    save_crop_classifier(model=model, path=model_path)
    class_support = {
        partition: dict(
            Counter(
                f"{class_id}:{class_names[class_id - 1]}"
                for class_id, part in zip(y.tolist(), partitions.tolist(), strict=True)
                if part == partition
            )
        )
        for partition in ("train", "validation", "test")
    }
    group_support = {
        partition: sorted(set(groups[partitions == partition].tolist()))
        for partition in ("train", "validation", "test")
    }
    manifest = {
        "task": "T-P2-SC-002 exploratory fit",
        "status": "fit completed; not a production model or validated crop map",
        "label_source": label_document["source"],
        "label_retrieved_at_utc": label_document.get("retrieved_at_utc"),
        "label_input_sha256": _sha256(LABEL_PATH),
        "aoi": "config/study_area.geojson",
        "period": {"start_inclusive": "2021-08-27", "end_exclusive": "2021-10-23"},
        "input_products": {
            "sentinel2_product_count": len(list(S2_ROOT.glob("2021-*.tif"))),
            "sentinel1_product_count": len(list(S1_ROOT.glob("2021-*.tif"))),
            "sentinel2_manifest": "data/cache/satellite-handoff/sentinel2/manifest.json",
            "sentinel1_manifest": "data/cache/satellite-handoff/sentinel1/manifest.json",
        },
        "feature_names": feature_names,
        "feature_method": "Per-label seasonal summaries sampled from each available per-date raster at the explicit GPS coordinate; S2 valid-pixel mask enforced; no gap filling.",
        "resampling": "nearest target-grid pixel sample; EPSG:4326 coordinates transformed to the provisional EPSG:32643 grid",
        "classes": [
            {
                "class_id": ids[name],
                "model_class_name": name,
                "raw_source_label_strings": sorted(
                    {
                        str(row["raw_label"])
                        for row in rows
                        if _english_label(str(row["raw_label"])) == name
                    }
                ),
            }
            for name in class_names
        ],
        "samples": {
            "source_label_records": len(rows),
            "feature_complete_records": int(len(y)),
            "dropped_without_usable_satellite_feature": int(len(rows) - len(y)),
            "class_support_by_partition": class_support,
        },
        "spatial_split": {
            "unit": "mandal::village",
            "validation_villages": sorted(VALIDATION_VILLAGES),
            "test_villages": sorted(TEST_VILLAGES),
            "groups_by_partition": group_support,
            "group_leakage": False,
        },
        "model": {
            "estimator": "sklearn.ensemble.RandomForestClassifier",
            "n_estimators": 200,
            "max_features": "sqrt",
            "min_samples_leaf": 2,
            "class_weight": "balanced_subsample",
            "random_state": SEED,
            "parameters": "exploratory choices only; no tuning evidence",
        },
        "artifact": str(model_path),
        "accuracy_metrics": None,
        "limitations": [
            "Satellite grid and input handoffs remain provisional and have not passed P3 integration/review.",
            "Paddy dominates; four minority classes have nine source records in total.",
            "At least one class is absent from validation and test; no dependable multiclass metric is supported.",
            "Village labels can be spatially clustered and GPS error is undocumented.",
            "The fitted model is for reproducible exploration only and must not be used as a validated crop map.",
        ],
    }
    (OUTPUT_ROOT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest["samples"], ensure_ascii=False, indent=2))
    print(f"Wrote exploratory model and manifest under {OUTPUT_ROOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
