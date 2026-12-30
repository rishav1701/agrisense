# Validation Report

**Checkpoint:** 2026-11-28 — Jurala, Kharif 2021  
**Disposition:** Evidence inventory only; no scientific performance claim.

## Classification evaluation (`T-P5-SC-007`)

No accuracy, confusion matrix, precision, recall, F1, or other performance metric is reported. The current model fit uses TGRAC layer-8 point labels; the held-out village partitions are from the same source collection and cannot be represented as an independently sourced evaluation dataset.

The current public query returned 158 clear, nonblank crop-label records in the configured AOI and date window. Two records lacked a usable S2 feature sample, leaving 156 feature-complete samples. The spatially isolated fit used whole-village groups:

| Partition | Samples | Supported classes |
|---|---:|---|
| Train | 112 | Paddy 103; Blackgram 3; Groundnut 1; Maize / Corn / Sweet Corn 4; Sugarcane 1 |
| Validation | 11 | Paddy 11 |
| Test | 33 | Paddy 33 |

This support is insufficient to evaluate the intended multiclass classifier: four minority classes have only nine source records in total and occur only in training. The old audit snapshot records 159 labels; the current service query returned 158, so the source-version difference remains to be reconciled. The labels also lack documented GPS positional accuracy.

`T-P5-SC-007` therefore has an **insufficient-evidence disposition**, not a numerical evaluation. The fit remains exploratory and is not a validated crop map. The trained model and its complete provenance are stored locally at `data/cache/satellite-handoff/crop-rf-exploratory/` and are Git-ignored.

A read-only query of TGRAC's separate Rabi 2023 month layers found four crop-stage/crop-label records in the pilot polygon (three Paddy, one Chillies). They are not used for a metric: they are from another season, the layer has no separate field-observation date (`CreationDate` is database metadata), their source lineage and positional accuracy are undocumented, and no accepted Rabi 2023 inference stack exists. This is a lead for a future cross-season check if its observation-date semantics and data-use terms are confirmed, not an independent validation result.

### Spatial holdout software checks (2026-12-29)

The Jurala classification evaluation remains **insufficient evidence**. No pilot data were scored. The [software tests](../tests/evaluation/test_metrics.py) use synthetic examples only. Run `python -m pytest -q tests/evaluation/test_metrics.py` with the science dependencies installed to include the comparison against scikit-learn.

The [evaluator](../src/evaluation/metrics.py) implements the classification measures listed in the [execution plan](EXECUTION_PLAN.md) and [project overview](PROJECT_OVERVIEW.md). It accepts one reviewed spatial fold at a time, with one matched prediction per reference sample. The caller must provide the independent source, a `CON-04` result whose split design describes the fold, and all spatial groups used for fitting, tuning or model selection. Group IDs must use the same geographic definitions across partitions.

The software rejects overlapping development groups, reused training source IDs or exact source URIs, duplicate sample IDs, nodata, unknown classes and missing reference support for any declared class. An invalid pair stops scoring for the fold. Any exclusion or coverage decision needs separate review. The caller's independence declaration and these checks cannot establish actual source lineage, positional accuracy, adequate sample size or geographic separation.

The confusion matrix follows the declared class order, with reference classes in rows and predicted classes in columns. Overall accuracy, unweighted Cohen's kappa and macro F1 use the whole fold's support count. Per-class F1 uses the reference row count for support. Each metric carries its source and split references. The evaluator leaves the original result unchanged. Held-out seasons and unseen regions require separate evidence and cannot be inferred from this spatial check.

## Stress comparison and uncertainty (`T-P5-SC-008`)

No false-alarm comparison or measured uncertainty analysis is reported. The pilot has no independent local moisture-stress or irrigation reference, no accepted stress method or thresholds, and no accepted stress output. `DEC-14` defers moisture-stress validation and irrigation advice for this pilot. Crop-classification holdouts are not a substitute for stress evidence.

The TGRAC August 2021 ISMS report identifies district-level MODIS NDWI “mild stress” for Wanaparthy during the first fortnight of August. The report's regional, remote-sensing-derived aggregate predates the configured pilot interval and is not independent plot-level stress truth; it is not used for validation.

## Input quality relevant to later validation

- Sentinel-2: 22 per-date products on a provisional 20 m EPSG:32643 grid. Mean valid fraction is 0.1454 of AOI grid pixels; six dates have zero valid pixels. Across 1,822,254 AOI pixels, median valid-date count is 3; 13.04% of pixels have at least five valid dates. These gaps limit seasonal feature support.
- Sentinel-1: five per-date products, all descending relative orbit 165, with no added speckle filter. They complement optical observations and do not replace their gaps.
- ERA5-Land: 57 daily records on a coarse approximately 0.1° grid. The weather grid is separate from the satellite grid, and no ET0 or crop-water output was calculated.
- The P3 pipeline integration and reviewer acceptance of the source handoff have not occurred. No real-data inference campaign was run.

See [`SCIENTIFIC_TASK_UPDATE_2026-11-28.md`](SCIENTIFIC_TASK_UPDATE_2026-11-28.md) for provenance, scripts, and remaining dependencies.
