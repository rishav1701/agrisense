"""Fit an exploratory village-isolated Random Forest for the Jurala pilot.

This experiment consumes local TGRAC point labels and provisional Sentinel-1/2
rasters. It writes its model, features, and run manifest only to the ignored
local cache. It does not evaluate accuracy or produce an accepted crop map.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from rasterio.enums import MaskFlags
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
START_DATE = date(2021, 8, 27)
END_DATE = date(2021, 10, 23)
STUDY_WINDOW = {
    "start_inclusive": START_DATE.isoformat(),
    "end_exclusive": END_DATE.isoformat(),
}


def _season_products(root: Path) -> list[Path]:
    """Select only the dated products declared by the sensor's acquisition run."""
    manifest = json.loads((root.parent / "manifest.json").read_text(encoding="utf-8"))
    dates = sorted(date.fromisoformat(entry["date"]) for entry in manifest["dates"])
    if not dates or len(set(dates)) != len(dates):
        raise ValueError(f"Missing or duplicate acquisition dates for {root}")
    if dates[0] < START_DATE or dates[-1] >= END_DATE:
        raise ValueError(f"Acquisition outside the Jurala study window for {root}")
    paths = [root / f"{day.isoformat()}.tif" for day in dates]
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"Missing declared satellite product: {path}")
    return paths


def _english_label(raw_label: str) -> str:
    """Return the source's English label component without altering the raw text."""
    return raw_label.split("|", maxsplit=1)[0].strip()


def _sample_series(
    paths: list[Path],
    grid: tuple[rasterio.crs.CRS, rasterio.Affine, tuple[int, int]],
    coordinates: list[tuple[float, float]],
    bands: tuple[str, ...],
) -> list[list[np.ndarray]]:
    """Collect valid observations in acquisition order for each point."""
    series: list[list[np.ndarray]] = [[] for _ in coordinates]
    for path in paths:
        with rasterio.open(path) as raster:
            if (raster.crs, raster.transform, raster.shape) != grid:
                raise ValueError(f"Mixed satellite grid in {path}")
            if raster.descriptions != bands:
                raise ValueError(f"Unexpected satellite band order in {path}")
            # For nodata-only products compare the sampled values in one array.
            # Read explicit dataset masks when present, including sidecar masks.
            masked = any(
                MaskFlags.per_dataset in flags or MaskFlags.alpha in flags
                for flags in raster.mask_flag_enums
            )
            samples = list(raster.sample(coordinates, masked=masked))
            if masked:
                values = np.ma.vstack(samples).astype(np.float64).filled(np.nan)
            else:
                values = np.asarray(samples, dtype=np.float64)
            valid = np.isfinite(values).all(axis=1) & (values[:, -1] > 0)
            for column, nodata in enumerate(raster.nodatavals):
                if nodata is not None:
                    valid &= values[:, column] != nodata
            for index in np.flatnonzero(valid):
                series[index].append(values[index, :-1])
    return series


def _raster_features(
    label_rows: list[dict[str, Any]],
    s2_paths: list[Path],
    s1_paths: list[Path],
) -> tuple[np.ndarray, list[str], list[int]]:
    """Extract compact seasonal summaries at label GPS points."""
    if not s2_paths or not s1_paths:
        raise FileNotFoundError(
            "Provisional Sentinel-1 and Sentinel-2 products are required"
        )

    with rasterio.open(s2_paths[0]) as template:
        target_crs = template.crs
        grid = (target_crs, template.transform, template.shape)
        if target_crs != rasterio.crs.CRS.from_epsg(32643):
            raise ValueError("Expected the provisional Jurala grid in EPSG:32643")
    eastings, northings = transform(
        "EPSG:4326",
        target_crs,
        [float(row["longitude"]) for row in label_rows],
        [float(row["latitude"]) for row in label_rows],
    )
    coordinates = list(zip(eastings, northings, strict=True))
    s2_samples = _sample_series(
        s2_paths, grid, coordinates, ("NDVI", "EVI", "valid_observation_mask")
    )
    s1_samples = _sample_series(
        s1_paths,
        grid,
        coordinates,
        ("VV_dB", "VH_dB", "VH_VV_linear_ratio", "valid_observation_mask"),
    )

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
        optical = np.asarray(s2_values, dtype=np.float64)
        medians = np.median(optical, axis=0)
        maxima = optical.max(axis=0)
        sar_values = np.asarray(s1_values, dtype=np.float64)
        row = [
            medians[0],
            maxima[0],
            medians[1],
            maxima[1],
            optical[0, 0],
            optical[-1, 0],
            float(len(s2_values)),
            *np.median(sar_values, axis=0),
            *np.std(sar_values[:, :2], axis=0),
            float(len(s1_values)),
        ]
        matrix.append(row)
        included.append(index)
    return np.asarray(matrix, dtype=np.float64), names, included


def main(argv: list[str] | None = None) -> int:
    """Fit an exploratory model after the caller attests to label review.

    Args:
        argv: CLI arguments, defaulting to the process arguments.

    Returns:
        Zero on successful completion.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--labels-verified",
        action="store_true",
        required=True,
        help="Confirm a project reviewer verified the current label source and use terms.",
    )
    args = parser.parse_args(argv)
    label_bytes = LABEL_PATH.read_bytes()
    label_document = json.loads(label_bytes)
    if label_document.get("study_window") != STUDY_WINDOW:
        raise ValueError("Label study window does not match the Jurala pilot")
    rows = [
        row
        for row in label_document["features"]
        if _english_label(row.get("raw_label") or "")
        and (row.get("village") or "").strip()
        and (row.get("mandal") or "").strip()
    ]
    if not rows or any(
        not START_DATE <= date.fromisoformat(row["date"]) < END_DATE for row in rows
    ):
        raise ValueError("Expected usable labels within the Jurala study window")
    s2_paths = _season_products(S2_ROOT)
    s1_paths = _season_products(S1_ROOT)
    x_all, feature_names, included = _raster_features(rows, s2_paths, s1_paths)
    if not included:
        raise ValueError("No labels have usable features from both sensors")
    used_rows = [rows[index] for index in included]
    labels_by_name = [_english_label(str(row["raw_label"])) for row in used_rows]
    class_names = sorted(set(labels_by_name))
    ids = {name: index + 1 for index, name in enumerate(class_names)}
    y = np.asarray([ids[name] for name in labels_by_name], dtype=np.int32)
    held_out = {village: "validation" for village in VALIDATION_VILLAGES}
    held_out.update({village: "test" for village in TEST_VILLAGES})
    villages = [row["village"].strip().upper() for row in used_rows]
    groups = np.asarray(
        [
            f"{row['mandal'].strip().upper()}::{village}"
            for row, village in zip(used_rows, villages, strict=True)
        ],
        dtype=object,
    )
    partitions = np.asarray(
        [held_out.get(village, "train") for village in villages], dtype=object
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
        labels_verified=args.labels_verified,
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
        "label_input_sha256": hashlib.sha256(label_bytes).hexdigest(),
        "aoi": "config/study_area.geojson",
        "period": STUDY_WINDOW,
        "input_products": {
            "sentinel2_product_count": len(s2_paths),
            "sentinel1_product_count": len(s1_paths),
            "sentinel2_dates": [path.stem for path in s2_paths],
            "sentinel1_dates": [path.stem for path in s1_paths],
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
            "Class support may be sparse or absent in held-out villages. See class_support_by_partition before interpreting the fit.",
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
