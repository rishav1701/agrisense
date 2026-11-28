# Scientific Task Update — 2026-11-28

This checkpoint records the work advanced for `T-P2-SC-002` through `T-P5-SC-008` on the Jurala/Kharif 2021 pilot. It distinguishes completed exploratory work from accepted production handoffs. Large rasters, source-point coordinates, fitted model artifacts, and run manifests remain under Git-ignored `data/cache/`.

## Task disposition

| Task | Current disposition | Evidence / remaining gate |
|---|---|---|
| `T-P2-SC-002` | **Exploratory Random Forest fit completed; formal task acceptance remains open.** | Fresh TGRAC layer-8 query returned 158 clear points; 156 had usable satellite features. A 200-tree RF fit used explicit seasonal S1/S2 summary features and whole-village partitions. Training support: Paddy 103, Blackgram 3, Groundnut 1, Maize / Corn / Sweet Corn 4, Sugarcane 1. Validation support: 11 Paddy only. Test support: 33 Paddy only. No metric or validated map was generated. See the local model manifest `data/cache/satellite-handoff/crop-rf-exploratory/manifest.json` and reproduction script `scripts/explore_jurala_crop_rf.py`.
| `T-P2-SC-003` | **Not calibrated.** | The TGRAC layer-8 records provide crop labels, not observed crop-stage dates. The public TGRAC August 2021 ISMS bulletin gives district-level sowing-area aggregates, not Jurala field-stage dates. The IMD crop-history portal describes simulated “what-if” crop timelines, not independent observed stages. No source-backed Jurala/Kharif 2021 crop-stage observations or sowing/transplanting dates were found. The existing phenology module remains a generic candidate extractor; no candidate was relabeled as a crop stage.
| `T-P2-SC-004` | **Deferred under `DEC-14`.** | No local independent stress reference or approved stage-aware rule/threshold exists. No stress output or irrigation advice was produced.
| `T-P4-DE-006` | **Acquisition advanced; seasonal handoff remains provisional and incomplete.** | Cache has 5 S1 acquisition dates, 22 S2 dates, and 57 daily ERA5-Land records. S1 and S2 outputs match exactly on the provisional EPSG:32643, 20 m affine grid. S2 mean valid fraction is 14.54%; six dates have zero valid pixels and only three reach 50%. S1 products use descending relative orbit 165, VV/VH in dB, no added speckle filter, and a documented linear VH/VV ratio. ERA5 remains at its own approximately 0.1° grid; five cell centers fall inside the AOI. P3 integration and reviewer approval are still missing.
| `T-P4-SC-006` | **Not run.** | The required accepted seasonal input handoff and P3 integration are absent. The classifier is exploratory only; crop-stage calibration is missing, stress detection is deferred, and ET0/water balance were not computed. Running full real-data inference now would turn provisional/insufficient inputs into an output the task defines as downstream of accepted data.
| `T-P5-SC-007` | **Insufficient evidence documented; no numerical evaluation.** | The village-held-out records are still from the same TGRAC source collection used for model fitting, so they are not an independently sourced evaluation dataset. The held-out villages contain Paddy only; minority-class recall/precision cannot be evaluated. The task explicitly permits reporting insufficient evidence where independent labels are unavailable.
| `T-P5-SC-008` | **Deferred / blocked.** | There is no accepted stress output, local independent stress reference, approved baseline/threshold, or evaluation design. Classification holdouts cannot substitute for stress ground truth.

## Data and processing record

- Study interval: `[2021-08-27, 2021-10-23)` using UTC dates.
- Sentinel-2 source: `COPERNICUS/S2_SR_HARMONIZED`; reflectance scale `0.0001`; outputs contain NDVI, EVI, and a valid-observation band. SCL classes `0, 1, 3, 7, 8, 9, 10, 11` and source masks are excluded. Products are per-acquisition-date mosaics with no temporal gap filling.
- Sentinel-1 source: `COPERNICUS/S1_GRD`; IW mode, VV and VH, descending relative orbit 165. Source backscatter is in dB; the derived `VH_VV_linear_ratio` is `10**((VH_dB - VV_dB)/10)`. No additional speckle filter was applied. Only five dates were found in the chosen orbit/date screen.
- ERA5-Land source: `ECMWF/ERA5_LAND/DAILY_AGGR`; daily UTC source records for temperature, dew point, pressure, 10 m wind components, precipitation, and net solar/thermal radiation. Source units and actual downloaded grid are in the local manifest. The raster is nearest-neighbor sampled at a requested nominal 11,132 m scale in EPSG:4326; it is not made equivalent to the satellite grid. No ET0 is computed.
- The machine-readable product inventory, grid transforms, time axes, masks, coverage fractions, source references, and limitations are in the ignored local file `data/cache/satellite-handoff/CON03_jurala_kharif2021_provisional_manifest.json`. Rebuild it with `python -m scripts.build_jurala_seasonal_manifest`.
- Reproducible local acquisitions: `scripts/acquire_jurala_s1_stack.py`, `scripts/acquire_jurala_s2_stack.py`, `scripts/acquire_jurala_era5land.py`, and `scripts/acquire_tgrac_jurala_labels.py`. Reproduce the exploratory fit with `python -m scripts.explore_jurala_crop_rf` after the ignored caches exist.

## Remaining evidence and coordination needed

1. Member A review of the EPSG:32643/20 m satellite grid, S1 orbit/filter and ratio convention, ERA5 daily temporal convention and variable units, and the suitability of the SCL mask. No shared contract or scientific method is treated as approved by this checkpoint.
2. P3 end-to-end integration and contract validation (`T-P3-IN-001`) with the owning integration member before P4 inference acceptance.
3. Better S2 valid-pixel coverage for the selected period, or a documented decision that the available support is inadequate for this pilot.
4. Locally observed crop-stage / sowing-date references for Kharif 2021 to calibrate and independently check phenology.
5. A larger independent, spatially separated crop-label set with meaningful support for each intended class before multiclass evaluation claims.
6. To reopen stress work: local independent soil-water or irrigation observations plus an approved stress method, baseline, stage rules, and thresholds. Stress and irrigation advice remain out of scope until those exist.

No downloaded data or model artifacts are committed. Python syntax compilation passed for the five new scripts; no test suite or scientific accuracy evaluation was run for this checkpoint.

## Official source references checked

- [TGRAC All Crops Survey CTO Records, layer 8](https://tgrac.telangana.gov.in/arcgis/rest/services/Agri2/Agriculture2_CropAnalysis_Layers/MapServer/8) supplies the current crop-point source used for the exploratory fit.
- [TGRAC August 2021 ISMS bulletin](https://tgrac.telangana.gov.in/trac/archive/August_1fn_ISMS_2021.pdf) reports district-wide sowing-area summaries; it does not provide the local observed stage dates needed for calibration.
- [IMD Mausam SANKALP crop-history portal](https://mausamsankalp.imd.gov.in/crophistory) offers simulated timelines for selected crop, block, year, and sowing date. Those modeled timelines are not treated as independent crop-stage observations.
- [Earth Engine Sentinel-1 GRD catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S1_GRD), [Sentinel-2 SR Harmonized catalog](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED), and [ERA5-Land Daily Aggregated catalog](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR) were used to check product semantics, scales, units, and temporal source descriptions.
