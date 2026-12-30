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
- Reproducible local acquisitions: `scripts/acquire_jurala_s1_stack.py`, `scripts/acquire_jurala_s2_stack.py`, `scripts/acquire_jurala_era5land.py`, and `scripts/acquire_tgrac_jurala_labels.py`. As of 2026-12-29, reproduce the exploratory fit with `python -m scripts.explore_jurala_crop_rf --labels-verified` only after the caches and acquisition manifests exist and a project reviewer has confirmed the current label source and use terms. The flag records caller attestation. It cannot establish label accuracy.

### Rebuilding Sentinel-2 daily products offline (2026-12-29)

After `python -m scripts.acquire_jurala_s2_stack` has written the acquisition manifest and all four tiles per date, run `python -m scripts.build_jurala_s2_products` from the repository root before building the seasonal manifest or sampling classifier features. This step uses Rasterio from `requirements-science.txt` and makes no provider requests. It writes one GeoTIFF per declared acquisition date under `data/cache/satellite-handoff/sentinel2/products/`. To verify a cache without replacing existing files, use `--output-dir data/cache/sentinel2-rebuild` with a fresh directory.

The builder checks tile placement against the declared provisional EPSG:32643 grid at 20 m without resampling. It projects the configured boundary to that grid and includes pixels by center. Bands 1 and 2 are NDVI and EVI. Band 3 is 1 where both values are finite and the source flag is 1, or 0 for invalid observations inside the boundary. Both indices use -9999 for invalid observations. All three bands use -9999 outside the boundary. A date with zero valid pixels remains in the series. The output tags identify the UTC acquisition date, collection, acquisition manifest digest and boundary geometry digest. This step does not validate cloud screening or approve the grid.

### Reproducing the windowed satellite stack (`T-P2-DE-005`)

From the repository root, use the science environment and the daily products described above. Run `python -m scripts.build_jurala_seasonal_manifest --check-only` for the full seasonal inventory check, including weather. The stack builder itself needs only the configured boundary and the two satellite caches.

Run `python -m scripts.build_jurala_satellite_stack` to check the satellite products and print valid pixel counts by variable and date without saving stacks. It reads 256 × 256 pixel windows by default and clips the last row and column of windows to the raster edges. It checks the two sensors against their acquisition manifests and each other before assembling the first window.

To save the windows, choose a new directory and run `python -m scripts.build_jurala_satellite_stack --window-size 256 --cache-dir data/cache/jurala-satellite-windows`. The directory appears only after all windows and `index.json` have been written. The index lists each archive's stack ID, row and column offsets, height and width. Pass the ID and directory to `src.data.cache.read_observation_cache(stack_id, cache_dir=directory)` to load an individual window.

Each window retains the study boundary, its own grid transform and shape, and independent Sentinel-1 and Sentinel-2 dates and masks. Dates without valid pixels remain in the arrays. Each variable's valid fraction uses all dates and all cells in the window, including those outside the boundary. The seasonal inventory uses only cells inside the boundary. This provisional assembly performs no resampling, interpolation, weather alignment or model inference. Grid and scientific acceptance remain open.

### Reproducing the downloaded-grid weather cache (`T-P2-DE-006`)

Run `python -m scripts.build_jurala_weather_cache` in the science environment from the repository root. It reads the configured boundary and the local acquisition manifest and daily GeoTIFFs in `data/cache/satellite-handoff/era5land/`. It reports source timestamps, missing dates and valid cell counts per variable without writing files or contacting Earth Engine.

To save a stack, run `python -m scripts.build_jurala_weather_cache --cache-dir data/cache/jurala-weather` with a new directory. Load it with `src.data.cache.read_observation_cache("jurala-era5land-daily-v1", cache_dir="data/cache/jurala-weather")`. The original GeoTIFFs retain their source precision. The shared array format rounds values to float32, stores invalid cells as NaN and keeps independent boolean masks. A missing day has no row. A downloaded day with no valid observations retains its row. Valid fractions use all downloaded dates and the entire rectangular grid.

The manifest separates the source projection and nominal pixel size from the downloaded grid transform and records the upstream resampling method. The cache uses the original UTC image timestamps and units. No spatial or temporal alignment with satellite observations, ET0 calculation or scientific acceptance is implied.

### Preparing both observation caches together (`T-P3-IN-001`)

From the repository root, use the science environment and the three local acquisition caches described above. After the Sentinel-2 daily mosaics are available, run this command to build a fresh inventory in memory and check the observation stacks without writing files.

```bash
python -m scripts.prepare_jurala_handoff
```

The report distinguishes absent weather dates from downloaded days with no cells valid across all variables. It also lists optical and radar dates with no usable pixels. Gaps remain visible and do not trigger interpolation. Preparation stops if the grids, dates, variable sources, weather units or valid-pixel counts disagree with the inventory. The command checks input filenames, sizes and modification times before and after assembly. Keep inputs unchanged during the run because this check cannot detect edits that preserve both size and modification time.

To save the results, choose a new directory. The default satellite window size is 256 pixels per side.

```bash
python -m scripts.prepare_jurala_handoff --cache-dir data/cache/jurala-handoff --window-size 256
```

The directory appears after both stacks pass the checks and all files are written. Use `summary.json` for coverage and the weather stack ID, `inventory.json` for the source grids and per-date counts, and `satellite/index.json` for the window IDs and positions. Pass each ID to `src.data.cache.read_observation_cache` with the corresponding `satellite/` or `weather/` subdirectory as `cache_dir`. The existing seasonal inventory is left untouched.

These provisional inputs retain separate grids and time axes. The command stops before scientific alignment, model inference or dashboard delivery.

### Checking the classifier export (`T-P2-SC-002`)

Run `python -m pytest -q tests/models/test_classification_export.py` from the repository root with the science dependencies installed. The tests use synthetic inputs in temporary directories. The pilot has no accepted crop map or independent accuracy results.

The Python function `src.models.classification_export.predict_and_export_crop_raster` takes a fitted classifier, explicit model and feature versions, an ordered feature array, feature names, a validity mask and the `CON-03` manifest for that exact grid or window. Callers must verify that the feature derivation and geographic alignment match the intended study. Matching array dimensions cannot establish geographic registration. Process one prepared window at a time to limit memory use.

Choose a new local output directory for each export. It appears only after all four files are written.

| File | Contents |
|---|---|
| `classes.tif` | Estimated integer class IDs in the input CRS and affine grid. The nodata code is −1. Zero can be a valid class. |
| `uncertainty.tif` | Two float32 bands containing uncalibrated maximum class probability and predictive entropy in nats. Both use NaN for missing cells. Neither measures accuracy. |
| `observations.json` | The input `CON-03` manifest, including its source timelines and limitations. |
| `manifest.json` | The `CON-04` result with relative raster paths, class definitions, training sources, split design, model and feature versions, and null evaluation metrics. |

The GeoTIFF tags retain the input stack ID, feature order and training context. The adapter uses the existing classifier's mask and non-finite feature handling. It performs no training, feature selection, scientific validation or reprojection.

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

## Public-source research supplement (2026-11-28)

This web review identified promising official records to request or inspect. None of the items below, by itself, clears the open scientific gates.

| Evidence lead | What the public source establishes | What it does not establish / next requirement |
|---|---|---|
| [PJTSAU Agromet Advisory archive](https://pjtau.edu.in/agromet-advisories/) | The archive lists dated 2021 bulletins through the Kharif season. Five English bulletins (31 Aug, 15 and 29 Sep, and 15 and 23 Oct issue dates) were downloaded from the public links and inspected. The reports contain statewide recent-weather summaries and crop-management advice; examples include rice-nursery blast advice and Rabi sowing advice. | The inspected issues do not provide a dated Jurala crop-stage observation series. Advisory text and statewide pest/crop observations are not plot-level phenology or stress references. Exact field observation dates and locality remain necessary. |
| [PJTSAU Vyavasaaya Panchangam archive](https://pjtau.edu.in/vyavasaayam-diksoochi/) | A 2021–2022 almanac/package-of-practices publication is listed for Telangana. | A recommended practice calendar is not evidence of actual sowing or stage dates on Jurala farms. It can inform a prior/interpretation only after the relevant pages and crop-specific assumptions are checked; it cannot independently validate phenology. |
| [PJTSAU TRVK Wanaparthy](https://pjtau.edu.in/trvks/) | The Wanaparthy extension center lists agronomy and weather-based crop management/agromet bulletins among its activities. | No dated 2021 field observation dataset was exposed. Request the archived Kharif 2021 records with observation dates and a description of how stages were collected. |
| [IMD Hyderabad crop-stage report](https://mausam.imd.gov.in/hyderabad/mcdata/tlngagricomp.pdf) | IMD publishes district-wise crop stages collected from Agro-Meteorological Field Units and includes Wanaparthy in its current report. | The report surfaced here is for Kharif 2026, not the 2021 season; it cannot calibrate the pilot. Request the 2021 archived equivalent and its observation dates/method. |
| [Telangana DES Crop Estimation Survey](https://ecostat.telangana.gov.in/crop_estimation_survey.html) | DES describes crop-cutting experiments and Form I fields including selected survey number, crop, crop condition, irrigation source, and expected harvest date. | The public page describes the survey, not downloadable Kharif 2021 plot records. Request a project-authorized, privacy-minimized extract with crop labels, survey dates, plot geometry or an approved spatial join key, expected/actual harvest date, and data-use terms. CCE harvest samples are not a substitute for stage observations across the season. |
| [Wanaparthy Chief Planning Office](https://wanaparthy.telangana.gov.in/chief-planning-office/) | The district office describes weekly area-sown and seasonal-condition reporting and AWS coverage; it says hourly weather and soil-moisture observations are collected at selected locations. | No historical 2021 report bundle, station metadata, or soil-moisture series was exposed. Request the 2021 mandal/village reports and station metadata, including location, sensor depth, units, calibration, quality flags, and access/reuse terms. Weather or one station's soil moisture is not field-level crop-stress truth without spatial and agronomic linkage. |
| [Telangana TSDPS open-data circular (2021)](https://startup.telangana.gov.in/wp-content/uploads/2021/07/TSDPS-Open-Data.pdf) | The 2021 circular lists Telangana Weather, Rainfall, Temperature, and Wind Speed datasets for 2021 as shared on the state open-data platform; it describes hourly AWS weather variables. | The circular is an availability notice, not the data files or a validation report. Locate the original 2021 files and inspect station coverage, fields, units, gaps, license, and provenance before considering them for meteorological checks. They do not supply crop-stage or stress labels. |
| [TGRAC Agriculture2 ground-truth service](https://tgrac.telangana.gov.in/arcgis/rest/services/Agri2/Agriculture2_CropAnalysis_Layers/MapServer/layers) | The Rabi 2023 month layers expose crop, stage, condition, irrigation type, and database `CreationDate`. A read-only query found four points inside the configured Jurala pilot polygon: one Paddy labelled “Sowing Stage” in the March layer, and two Paddy plus one Chillies labelled “Harvesting Stage” in the April layer; all four have the `Good` condition value. | These four samples are Rabi 2023, not Kharif 2021. There is no separate observation-date field; `CreationDate` is not presumed to be the field survey date. Their very small support and undocumented field lineage/positional accuracy do not calibrate the 2021 phenology or support classification metrics. No attachments or personal fields were queried. |
| [TGRAC August 2021 ISMS report](https://www.tgrac.telangana.gov.in/trac/archive/August_1fn_ISMS_2021.pdf) | The first-fortnight August report summarizes MODIS NDVI/NDWI deviations and reports district-level NDWI “mild stress” for Wanaparthy. It describes a broader indicator system with rainfall, sowing progress, reservoirs, and ground-truth checks. | This is a district aggregate, based partly on remote-sensing indicators, for the fortnight before the configured pilot window. It is not plot-level independent stress truth and cannot validate the pilot's stress indicator or false alarms. |
| [TGRAC July 2021 ISMS report](https://www.tgrac.telangana.gov.in/trac/archive/Month%20of%20July_ISMS_2021.pdf) | Provides statewide and district/mandal seasonal summaries, including sowing-area progress and satellite-derived NDVI/NDWI/VCI through 31 July. | It predates the configured observation window (starts 27 August) and does not provide Jurala plot-level crop-stage dates or independent plot stress measurements. The aggregate is contextual evidence only. |
| [TGRAC ISMS ground-truthing feature service](https://tgrac.telangana.gov.in/arcgis/rest/services/ISMSAgriculture_Folder/ISMS_Agriculture/MapServer) | Read-only layer metadata exposes fields for crop name, growth stage, crop condition, sowing date, expected harvest date, irrigation source, and GPS accuracy. | The point-layer extent is 77.8201–78.5567°E, 17.4080–18.1779°N, north of the configured Jurala AOI (around 16.3°N); there is no spatial overlap. Collection date semantics and season are also not established by the layer schema. These data cannot calibrate or validate the selected pilot. |
| [FAIR Forward Telangana crop-health dataset entry](https://fair-forward.github.io/datasets/projects/ui_29-predicting_crop_health_using_opensource_geospatial/) | Describes a CC BY 4.0, field-surveyed dataset with over 12,000 observations, six crops, crop health/yield/irrigation fields, and collection across six Telangana mandals during 2022–2024. | This is a potential later-season external evaluation lead, not a Kharif 2021 reference. The documented entry does not establish which mandals overlap the Jurala AOI or provide a usable field-date/geometry extract. Its linked ADeX dataset endpoint returned 404 during this review; no data were acquired or queried. |
| [TGRAC Agriculture Crop Analysis MapServer](https://tgrac.telangana.gov.in/arcgis/rest/services/Agri2/Agriculture2_CropAnalysis_Layers/MapServer/layers) | The service lists a “Kharif Paddy 2021-22” classified raster. | This is a classified remote-sensing product, not documented independent field ground truth. Do not use it as the independent reference set for `T-P5-SC-007` without source methodology and ground-reference lineage. |

### Evidence and access needed to resume gated tasks

1. For `T-P2-SC-003`: the inspectable 2021 PJTSAU/IMD crop-stage bulletins or dated field observations for the pilot's crops and locality; explicitly distinguish observations from advisories. Also obtain farm/plot sowing or transplant dates if stage estimates are to be calibrated at field/pixel scale. The 2021–22 almanac may be used only as a documented crop-practice reference, not as observed truth.
2. For `T-P2-SC-004` and `T-P5-SC-008`: independent local crop-stress observations (field soil-water measurements or dated irrigation/water-deficit records linked to fields and crop stage), with units, measurement depth, calibration/quality notes, and reuse authorization; plus a reviewed stress definition, comparator baseline, threshold method, and evaluation design. TSDPS weather and point soil-moisture leads alone are insufficient.
3. For `T-P4-DE-006`: Member A's review of the provisional common grid, timestamps, cloud/shadow/SCL exclusions, SAR orbit/filter/ratio, and ERA5 temporal convention/units; P3 integration; and a decision for the low Sentinel-2 usable coverage. The cached acquisitions remain provisional until these checks and the agreed handoff are recorded.
4. For `T-P4-SC-006`: the accepted P3 and S1/S2/ERA5 handoffs, plus accepted classifier/phenology methods and sourced water-balance parameters. Until then, the current cache cannot support an accepted end-to-end inference run.
5. For `T-P5-SC-007`: an independent held-out crop-label set with sufficient examples in every intended class, spatially isolated from the training source, and traceable to source/version/date. Crop-cutting or crop-booking extracts may help if sample locations and independent collection lineage are provided and use is authorized.
6. The 2022–2024 FAIR Forward/WRMS field-survey collection could be screened for a separately scoped later-season evaluation if its six-mandal coverage, field dates, geometry, crop labels, and reuse terms can be verified from the data custodian's accessible copy. Its metadata alone cannot clear the 2021 pilot gates.

### Recomputed Sentinel-2 per-pixel validity

The local manifest was rebuilt from cached GeoTIFFs with `python -m scripts.build_jurala_seasonal_manifest`. The 22 Sentinel-2 date masks were then stacked within the AOI: 1,822,254 AOI pixels; valid-observation counts per pixel had a minimum of 0, 10th percentile 2, median 3, 90th percentile 5, and maximum 11. 69.85% of AOI pixels had at least three valid dates and 13.04% had at least five. This is a real-data coverage diagnostic, not a scientific test or acceptance threshold. The cloud gaps and unreviewed grid remain material; the seasonal handoff stays provisional.

Government crop-booking and survey extracts can contain farmer or parcel-linked information. Only request/use a minimized extract that the data custodian has authorized for this project; exclude farmer names, phone numbers, and identifiers that are not needed for analysis. No access control was bypassed and no restricted record was scraped in this review.
