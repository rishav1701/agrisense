# AgriSense Shared Task Backlog & Work Breakdown Structure

> **Current collaboration policy (2026-12-29, DEC-15):** All three contributors may work anywhere in the repository on independent feature branches. The [team workflow](TEAM_WORKFLOW.md) governs current branching and review; earlier named assignments, sign-off requirements and sequential scheduling in dated records are historical, not permission gates. Scientific evidence, data rights, technical dependencies and institutional requirements still apply.

> **Scope:** Priyadarshini Jurala/Kharif 2021 crop-mapping feasibility; irrigation advice and canal aggregation remain deferred (DEC-13/14). P0 baseline was approved by the three-member team per project-owner confirmation (2026-10-23), with guide sign-off waived for P0. This does not establish other institutional or scientific approvals.
> **Academic Project:** BACSE291 — Innovative Design Project, VIT Vellore (Fall 2026). Guide: Dr. Muthuraja S.

## 1. Team contribution model

Rishav Raj, Peter Livins and Ashwanth C may pick any available task. Claim a temporary work item by a branch/draft PR, describe scope and affected paths, and coordinate overlap. Existing contributions and past reviews remain in dated checkpoints and Git history. No permanent domain owner, mandatory named reviewer or approval-only block.

### Rishav Raj’s current work — 2026-12-29

**Ready for review — `T-P6-AP-004`, dashboard browser checks.** Rishav Raj pushed [browser tests](https://github.com/rishav1701/agrisense/commit/7fe8369afc0b93b5f462f0d0414931e6f4d1fd39) and a [mobile layout fix](https://github.com/rishav1701/agrisense/commit/fd4a186ce52c35a428cb2fe37e96c8ff6d20d3a5) to `feat/T-P6-AP-004-dashboard-browser-tests`. Coordinate edits to `frontend/e2e/`, the Playwright config, frontend package files, `frontend/src/styles.css` and `docs/USER_GUIDE.md` with Rishav until integration. `App.tsx` is unchanged.

**Integrated — `T-P6-AP-004`, clean-clone dashboard verification.** [Merge abf14b7](https://github.com/rishav1701/agrisense/commit/abf14b70081ce595f4a21c21e5771cd070d335fa) brought the smoke test and installation guide into `integration/pilot`.

**Integrated — `T-P2-SC-002`, georeferenced classifier export.** [Merge 5925529](https://github.com/rishav1701/agrisense/commit/59255290c2406d925384b9141ab40fa3b5e16a37) brought the adapter, tests and documentation into `integration/pilot`. This export is no longer an active claim.

**Integrated — `T-P2-AP-003`, satellite pixel export.** [Merge b1bfa02](https://github.com/rishav1701/agrisense/commit/b1bfa0257587fbf14116f63cbff4c4650b1f6f62) brought the exporter, tests and user guide into `integration/pilot`. This export is no longer an active claim.

**Ready for review — `T-P5-SC-007`, spatial holdout metrics software.** Rishav Raj pushed [42891d1](https://github.com/rishav1701/agrisense/commit/42891d1620676b34116393e962d3b6763f5c7043) to `feat/T-P5-SC-007-spatial-holdout-metrics`. Coordinate edits to `src/evaluation/`, `tests/evaluation/test_metrics.py` and `docs/VALIDATION_REPORT.md` with Rishav until integration. No pilot scores were generated.

**Integrated — `T-P3-IN-001`, offline observation handoff.** [Merge e14a5b6](https://github.com/rishav1701/agrisense/commit/e14a5b64319cec3e10be4f791f9d7a63eab09828) brought the preparation command, integration tests and reproduction notes into `integration/pilot`. The offline handoff is no longer an active claim.

**Integrated — `T-P2-DE-006`, weather cache on the downloaded grid.** [Merge 33464a6](https://github.com/rishav1701/agrisense/commit/33464a62daf4b34b885b420a432353367b03fb8e) brought the weather cache, tests and reproduction notes into `integration/pilot`. The cache work is no longer an active claim.

**Integrated — `T-P2-DE-005`, windowed satellite stack assembly.** [Merge 0c653e0](https://github.com/rishav1701/agrisense/commit/0c653e019483da5cedd36380f25c10dabfe9a654) brought the builder, tests and reproduction notes into `integration/pilot`. The windowed assembly work is no longer an active claim.

**Integrated — `T-P4-DE-006`, seasonal cache integrity checks.** [Merge 65c7c77](https://github.com/rishav1701/agrisense/commit/65c7c7761c0bee234bf3fba8909c1c91332335ae) brought the offline checks and regression tests into `integration/pilot`. The cache check is no longer an active claim.

**Integrated — `T-P2-DE-002`, Sentinel-2 daily mosaics.** [Merge 46b8ee0](https://github.com/rishav1701/agrisense/commit/46b8ee03c8812492e2cadffd420efaf3cd262c81) brought the offline builder, tests and reproduction notes into `integration/pilot`. The mosaic work is no longer an active claim.

**Integrated — `T-P2-DE-003`, Sentinel-1 study-area masking.** [Merge 2ef518e](https://github.com/rishav1701/agrisense/commit/2ef518e1a6a76a28ff0fc02996a67069baee76e5) brought the fix and regression tests into `integration/pilot`. The masking work is no longer an active claim.

**Merged software work.** [PR #8](https://github.com/rishav1701/agrisense/pull/8) brought the [PR #7](https://github.com/rishav1701/agrisense/pull/7) cache and chart fixes (`T-P2-DE-006`, `T-P2-AP-003`), satellite coverage summaries (`T-P2-DE-005`), and classifier and phenology optimizations (`T-P2-SC-002`, `T-P2-SC-003`) into `main`. Those edits are no longer active claims. Scientific review and data handoffs remain open.

## 2. Shared paths

| Workstream | Relevant paths |
|---|---|
| Satellite, weather, cache and assembly | `src/data/`, `scripts/`, `tests/data/` |
| Models, evaluation and spatial output | `src/models/`, `src/evaluation/`, `src/spatial/`, associated tests |
| Browser/API/integration | `frontend/`, `src/api/`, `src/dashboard/`, `tests/integration/` |
| Shared interfaces/config/docs | `src/contracts/`, `tests/contracts/`, `config/`, `docs/` |

All are shared. Real data, contracts, compatibility, validation and published claim requirements still apply. A task dependency is an input/output relationship, **not** a permission requirement to start software work. Use explicit fixtures when inputs are unavailable; do not claim scientific readiness. High-impact changes follow the single-peer review process in [TEAM_WORKFLOW.md](TEAM_WORKFLOW.md).

## 3. Detailed Work Breakdown Structure by Phase

### Phase P1: Foundation & Contracts

#### `T-P1-SH-001`: Python Environment & Tooling Configuration
- **Objective:** Establish reproducible environment with pinned dependencies, ruff linting, black formatting, and pytest runner.

- **Relevant files (shared):** `requirements.txt`, `pyproject.toml`, `.gitignore`
- **Inputs:** Architecture specification (`docs/ARCHITECTURE.md`).
- **Outputs:** Functional virtual environment and zero-error test run.
- **Dependencies:** None.
- **Contract Dependencies:** None.
- **Acceptance Criteria:** `pip install -r requirements.txt` succeeds; `pytest` runs without error on Windows and Linux.
- **Testing Requirements:** Test that ruff and black execute cleanly in CI / local terminal.
- **Blockers:** None.
- **Status (updated 2026-10-31):** Dependency pins and pytest/Black/isort/Ruff configuration are implemented. Python 3.12 environment installation succeeded; 46 tests and 9 subtests passed at the recorded checkpoint. The project owner reports all three members approved proceeding with the work and reviews; no separate review artifacts are stored here.

**Start condition:** This foundation task may start as independent setup; completion does not declare P1 or the project phase complete.

#### `T-P1-SH-002`: Data Contract Schemas Implementation
- **Objective:** Translate abstract contracts (`CON-01` to `CON-09`) into strict Python dataclasses/Pydantic schemas with type enforcement and unit metadata.

- **Relevant files (shared):** `src/contracts/schemas.py`, `tests/contracts/test_schemas.py`
- **Inputs:** `docs/API_CONTRACTS.md`.
- **Outputs:** Validated `src/contracts/schemas.py` package.
- **Dependencies:** `T-P1-SH-001`.
- **Contract Dependencies:** `CON-01` through `CON-09`.
- **Acceptance Criteria:** All contract data structures instantiate, validate fields, and serialize/deserialize JSON/GeoJSON cleanly.
- **Testing Requirements:** Schema validation tests with valid and invalid input fixtures.
- **Blockers:** The contract amendment has unanimous approval from all three members (2026-10-23); implementation may proceed; real output runs require applicable technical inputs and decisions.

#### `T-P1-SH-003`: Browser/API Boundary Specification
- **Objective:** Document the proposed browser-to-API request/response boundary after DEC-01 selection, reusing approved scientific output contracts and specifying loading, empty, error, provenance, and uncertainty states.

- **Relevant files (shared):** Proposed API boundary section in `docs/ARCHITECTURE.md`; document proposed schema changes in `docs/API_CONTRACTS.md` and follow DEC-15 before integration.
- **Inputs:** Approved DEC-01 choice and `CON-01` through `CON-09`.
- **Outputs:** Reviewed API boundary specification for `T-P2-AP-002` and `T-P2-AP-003`.
- **Dependencies:** Gate 0; owner-selected DEC-01 with all-member approval to proceed reported 2026-10-31 before framework-specific implementation choices are recorded. The project owner has stated that guide sign-off is unavailable; no guide approval is recorded or assumed.
- **Acceptance Criteria:** Request/response shapes, error/loading/empty/data-quality semantics, provenance, and mapping to approved output contracts are documented; contract compatibility is checked; high-impact changes have one independent peer review before integration.
- **Status:** The boundary specification is documented in `docs/ARCHITECTURE.md` under `T-P1-SH-003` and was checked against the implemented health/readiness/study-area routes and browser states. The project owner reports all-member approval to proceed and manual A/B review of the implementation branch (2026-10-31); no separate review artifacts are represented here.
- **Blockers:** Product routes remain dependent on real producer modules and handoffs. No shared contract was changed.

#### `T-P1-DE-001`: Google Earth Engine Authentication & Project Initializer
- **Objective:** Set up GEE authentication flow, project binding, and connection verification helper.

- **Relevant files (shared):** `src/data/gee_auth.py`, `scripts/verify_gee.py`, `.env.example`
- **Inputs:** Google Cloud Project with Earth Engine API enabled.
- **Outputs:** Module to initialize Earth Engine securely without hardcoded credentials.
- **Dependencies:** `T-P1-SH-001`.
- **Contract Dependencies:** None.
- **Acceptance Criteria:** `verify_gee.py` connects and retrieves a test Earth Engine metadata object.
- **Testing Requirements:** Mocked auth unit test when offline; live smoke test when online.
- **Status (2026-11-28):** `src/data/gee_auth.py` and `scripts/verify_gee.py` are implemented; mocked initializer tests cover explicit/environment project selection and missing configuration. Member C reviewed the helper, probe, and tests: credentials are not embedded or persisted. The project owner supplied the authorized project ID and completed local authentication; live probe returned one-item access for Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated. This closes metadata access verification only; it does not establish AOI coverage, usable pixels, or scientific readiness.
- **Blockers:** Team members must have registered GEE developer accounts and configured local authentication; no credentials may be committed or shared.

#### `T-P1-DE-002`: Candidate-Region Weather, Boundary, and Irrigation Data Inventory
- **Objective:** Identify and compare publicly documented sources for administrative/AOI boundaries, weather, soil, crop calendars, and irrigation/command context in evidence-supported candidate regions. Include the TGRAC candidate review in `DEC-14`; do not assume its boundary vintage, authority, or reuse terms.

- **Relevant files (shared):** `docs/data_audit/region_sources.md`.
- **Dependencies:** None; this is source research and does not require final AOIs.
- **Acceptance Criteria:** Each source records responsible agency, geographic/temporal coverage, spatial support, access status, license/terms, attribution, candidate district/area relevance, and evidence gaps. Administrative boundaries and canal-command boundaries are distinguished. Unknowns remain explicit.
- **Blockers:** None for the inventory; obtaining restricted or missing source data is out of scope until documented.

#### `T-P1-SC-001`: Synthetic Benchmark Fixtures & Baseline Verification
- **Objective:** Build synthetic raster arrays and mock time-series data conforming to `CON-03` for testing models without GEE dependency.

- **Relevant files (shared):** `tests/fixtures/synthetic_raster.py`, `tests/fixtures/synthetic_timeseries.py`
- **Inputs:** `docs/API_CONTRACTS.md` schemas.
- **Outputs:** Generator functions producing synthetic S1, S2, and ERA5-Land numpy tensors.
- **Dependencies:** `T-P1-SH-002`.
- **Contract Dependencies:** `CON-03`.
- **Acceptance Criteria:** Synthetic fixtures pass all contract validation checks; explicitly labeled as synthetic.
- **Testing Requirements:** Ensure synthetic fixtures cannot be mistaken for real observations.
- **Blockers:** None.

**Start condition:** Software may start against existing or proposed shared schemas; integrate when compatible with `T-P1-SH-002`. Fixtures are software-only and must not be described as region-specific observations or validation.

#### `T-P1-SC-002`: Candidate-Region Crop Catalogue and Label Feasibility Inventory
- **Objective:** Build an extensible crop catalogue from traceable public crop sources and assess whether candidate products provide georeferenced labels suitable for training and independent evaluation. Include the retrieved TGRAC candidate evidence in `DEC-14`, while keeping suitability, label semantics, terms, and study-area selection open.

- **Relevant files (shared):** `docs/data_audit/crop_catalogue_and_labels.md`.
- **Dependencies:** None; use public source research and do not assume a final AOI.
- **Acceptance Criteria:** Record dataset/source, crop names and aliases, spatial and temporal support, reference dates/seasons, label meaning, provenance, access/license/attribution, independence limitations, and whether each product is (a) aggregate crop statistics, (b) mapped crop product, or (c) field-level ground truth. Do not label aggregate statistics as model labels; identify viable gaps.
- **Blockers:** None for research; supervised training remains blocked until suitable verified labels and AOIs are selected.

#### `T-P1-SH-004`: Regional Profile and Provenance Specification
- **Status:** Specification completed in `docs/ARCHITECTURE.md`; it references existing contracts without amending them. The project owner reports all-member approval to proceed with implementation/review (2026-10-31); no individual review artifacts are represented here.
- **Objective:** Specify how AOI, crop/season support, region-specific references, profile versioning, and provenance will be represented without embedding regional assumptions in shared modules.

- **Relevant files (shared):** Proposed profile section in `docs/ARCHITECTURE.md`; proposed schema amendments in `docs/API_CONTRACTS.md` after the compatibility and peer-review process before integration.
- **Dependencies:** `T-P1-SH-002`; `DEC-10` scope direction.
- **Acceptance Criteria:** Profile fields, versioning, missing-input behavior, data provenance, region/season identifiers, and separation of generic versus regional parameters are documented; compatibility with `CON-01`–`CON-09` is reviewed; any contract amendment follows the shared-contract PR process.
- **Blockers:** Jurala/Kharif 2021 is selected for the bounded pilot; other AOI profiles remain unselected. Do not invent regional values. The profile specification may proceed without a contract change; future shared-contract amendments follow the shared-contract PR process.

---

### Satellite Learning and Prototype Sequence
Any contributor may proceed with software-only satellite-stage work in parallel with remaining P1 setup, using mocked provider responses and clearly labelled synthetic fixtures. Live data queries, unresolved scientific parameter choices, and scientific claims remain gated on actual access, source checks, and reviewed methods. The recommended technical steps are:
1. `T-P2-DE-002`: inspect Sentinel-2 L2A band/quality-band semantics; implement and test software behavior with mocks. Do not claim AOI coverage until provider access and quality checks are complete.
2. `T-P2-DE-003`: inspect Sentinel-1 GRD VV/VH units and orbit metadata; implement/test general helpers while leaving unresolved orbit/filter choices configurable.
3. `T-P2-DE-005`: continue feature/time-series assembly and handoff-manifest software using synthetic fixtures. A real producer handoff still requires aligned observations, grid, temporal support, missingness, and provenance.
4. Classifier, phenology, and stress software may be developed/tested using synthetic software fixtures. Real fitting, evaluation metrics, and scientific claims remain gated on accepted field labels, independent evaluation design, and reviewed methods.

### Build Session Readiness

**Can begin now:** `T-P1-SC-002` crop-catalogue/label feasibility research and Sentinel-1/2 learning notes. This requires no AOI-specific downloads and does not claim any candidate dataset is suitable ground truth.

**First tracked software build task:** `T-P1-SC-001` using the existing or proposed `T-P1-SH-002` schema; integrate once compatible; use only labelled synthetic fixtures for software behavior.

**Before real satellite processing (`T-P2-DE-002`, `003`, `005`):**
1. Accepted P1 handoffs and approved shared observation contracts.
2. One sourced real irrigation-command pilot AOI selected through `DEC-14`, with verified geometry source, reuse terms, CRS, boundary vintage, and study period. Additional regions are included only if selected for a separate evidence-backed evaluation.
3. Crop/season inventory with source citations; candidate DS-04 labels with geometry/coordinates, label semantics, observation date/season, license, provenance, and an independent spatial/temporal holdout plan. District aggregate tables are insufficient by themselves.
4. Team confirmation of the selected provider (GEE or a documented alternative), working account/access if GEE is selected, and confirmation of data export/storage limits.
5. Reviewed decisions for optical collection/quality masking, SAR orbit/polarization/filtering, temporal compositing, analysis grid/CRS, index definitions, missing-observation handling, and feature-stack metadata. Keep source acquisition times, native resolution, masks and resampling explicit.

**Before supervised Random Forest fitting (`T-P2-SC-002`):** accepted `CON-03` handoff, supported crop-class map backed by verified labels, spatially/temporally isolated training-validation-test design, and approved feature/model configuration. If labels are not available for a candidate state, it cannot contribute supervised training or accuracy claims; report it as a data gap.

### Phase P2: Parallel Module Implementation and Integration

**Region-dependent gate:** A specific AOI, season, supported crop set, and relevant source/method approvals are required before AOI-specific acquisition, scientific calibration, training, or performance claims. Shared contract/schema changes require compatibility tests and one independent human review before integration. Unblocked setup and literature/source review do not satisfy these gates.

#### Workstream 1: Satellite Processing

#### `T-P2-DE-002`: Sentinel-2 Optical Data Ingestion & Cloud Masking
- **Daily mosaic software integrated into `integration/pilot` (2026-12-29, Rishav Raj).** The offline builder reproduced all 22 local float32 NDVI, EVI and validity products from 88 cached quadrants, including six dates without valid observations. See [the verification record](STATUS.md#43-sentinel-2-daily-mosaics--2026-12-29). Grid and cloud-screening review and scientific acceptance remain open.
- **Objective:** Query Sentinel-2 L2A Surface Reflectance, apply cloud/shadow masking via documented quality bands, and calculate selected optical indices (NDVI, EVI, `NDWI_MCF` and/or `NDWI_GAO`).

- **Relevant files (shared):** `src/data/sentinel2.py`, `tests/data/test_sentinel2.py`
- **Inputs:** `CON-01` (Study Area & Temporal Window).
- **Outputs:** Multi-spectral image collection with computed index bands.
- **Dependencies:** `T-P1-DE-001`, after Gate 0 and the shared P1 foundation; AOI and relevant method decisions must be approved.
- **Contract Dependencies:** `CON-01`, `CON-02`.
- **Acceptance Criteria:** Cloud pixels masked out; invalid values replaced with NaN/mask flags; optical indices match mathematical definitions.
- **Testing Requirements:** Unit tests using mocked GEE responses and synthetic raster arrays.
- **Blockers:** The pilot AOI is defined. Full acceptance still requires reviewed source/provider use, pixel-level quality/coverage inspection, and agreed masking/resampling choices; scene-level cloud metadata alone is insufficient.
- **Status (2026-11-26):** Metadata-only Earth Search discovery works with the configured single-feature AOI after fixing `load_aoi_geometry`. The full date interval returned 206 item records overall; an explicit scene-level filter of at most 30% retained 31 records across seven dates. Per-tile extraction retrieved 18 products for those dates (72 fully read assets) into the ignored local cache. A native-grid coverage diagnostic found the valid source masks cover only a partial share of the configured polygon on every date; SCL class counts show that scene-level cloud percentages do not establish AOI pixel quality. No SCL mask, index, mosaic, temporal composite, or common analysis grid has been applied. The configured polygon also has a measured projected area near 72,891 ha, compared with source `source_Area=72,629.7` and `Ayacut_ha=42,405`; these meanings need source/member review before area claims. Full task acceptance remains open pending geometry-area reconciliation, additional/usable observations, a reviewed cloud and grid method, and a complete quality-assessed handoff.

#### `T-P2-DE-003`: Sentinel-1 SAR GRD Ingestion & Preprocessing
- **Objective:** Ingest Sentinel-1 GRD IW backscatter (VV, VH), filter orbit paths, apply speckle filtering, and compute cross-ratio ($VH/VV$).

- **Relevant files (shared):** `src/data/sentinel1.py`, `tests/data/test_sentinel1.py`
- **Inputs:** `CON-01` (Study Area & Temporal Window).
- **Outputs:** SAR image collection with calibrated backscatter and ratio bands.
- **Dependencies:** `T-P1-DE-001`, after Gate 0 and the shared P1 foundation; AOI and relevant method decisions must be approved.
- **Contract Dependencies:** `CON-01`, `CON-02`.
- **Acceptance Criteria:** Correct polarization selection; ratio band properly computed; radar dB values within physical bounds.
- **Testing Requirements:** Unit tests on speckle filter logic and backscatter ratio calculations.
- **Blockers:** Confirm radar orbit preference (ascending vs. descending).
- **Status (2026-11-26):** Public Sentinel-1 RTC metadata discovery returned four items in the selected AOI/date interval. This is catalog availability only; no asset was extracted, multi-date orbit strategy selected, or SAR preprocessing/handoff completed.
- **Masking fix integrated into `integration/pilot` (2026-12-29, Rishav Raj).** The Jurala GRD mosaic transforms the study boundary into the raster CRS and rejects an empty footprint before replacing an output. Fresh and cached grid summaries distinguish AOI pixel centers from valid observations. Five regression tests passed. See [verification details](STATUS.md#42-sentinel-1-masking-fix--2026-12-29). Orbit and filtering decisions and scientific acceptance remain open.

#### `T-P2-DE-005`: Satellite Feature and Time-Series Stack
- **Windowed assembly integrated (2026-12-29, Rishav Raj).** The implementation preserves each sensor's dates and masks on georeferenced windows. All 59 per-variable daily counts matched the provisional inventory. See [status section 45](STATUS.md) for cache checks and limitations. Grid and temporal convention acceptance remain open. Weather alignment and model fitting are separate work.
- **Objective:** Prepare Sentinel-1 and Sentinel-2 features/time series on the approved grid and temporal convention, preserving modality provenance.

- **Relevant files (shared):** `src/data/preprocessing.py` and satellite preprocessing tests
- **Inputs:** Outputs of `T-P2-DE-002` and `T-P2-DE-003`.
- **Outputs:** Satellite portion of `CON-03`, ready for weather/assembly handoff.
- **Dependencies:** `T-P2-DE-002`, `T-P2-DE-003`.
- **Contract Dependencies:** `CON-03`.
- **Acceptance Criteria:** Features preserve common-grid metadata and native/effective resolution; SAR remains complementary to optical; valid-data fractions and provenance are recorded. No 8-day interval is assumed until approved.
- **Testing Requirements:** Verify spatial alignment, CRS consistency, feature calculations, missing-data handling, and temporal metadata.
- **Blockers:** Approved grid/temporal conventions and the pending AOI/orbit decisions.
- **Status (2026-10-29):** Generic `CON-03` satellite-array assembly and software-only checks are implemented on `feat/T-P2-SC-002-scientific-foundation`. It preserves per-variable timestamps and provenance and rejects shape/time mismatches; it does not acquire or align real imagery. Full task acceptance and handoff remain blocked on upstream Sentinel-1/2 outputs and approved AOI/grid/time conventions.
- **Member C review (2026-10-30):** Software boundary review found the generic assembler preserves source references, per-variable timestamps, masks, valid-data fractions, and declared shared-grid metadata. Focused tests pass. It does not independently verify source CRS/transform registration or perform alignment; full producer handoff remains unaccepted pending real imagery and approved grid/time/orbit conventions.

---

#### Workstream 2: Weather and Assembly

#### `T-P2-DE-004`: ERA5-Land Reanalysis Ingestion & ET0 Derivation
- **Objective:** Query daily ERA5-Land meteorological grids (temperature, solar radiation, dewpoint, wind speed, precipitation) and calculate reference evapotranspiration ($ET_0$) via FAO-56 Penman-Monteith.

- **Relevant files (shared):** `src/data/era5land.py`, `tests/data/test_era5land.py`
- **Inputs:** `CON-01` (Study Area & Temporal Window).
- **Outputs:** Daily meteorological raster grid with $ET_0$ (mm/day) and precipitation (mm).
- **Dependencies:** `T-P1-DE-001`.
- **Contract Dependencies:** `CON-01`, `CON-02`.
- **Acceptance Criteria:** ET0 calculations follow the selected documented method and are checked against appropriate reference examples; native ERA5-Land grid identity is preserved and the collection's grid/temporal support is reported.
- **Testing Requirements:** Compare computed $ET_0$ against standard FAO-56 test example data.
- **Blockers:** ERA5-Land query/extraction and a daily gridded output require an approved study AOI/time interval, source-band mapping, and local-day/grid conventions. The pure ET0 calculation kernel is implemented and reference-tested; ingestion and product handoff remain open.

#### `T-P2-DE-006`: ERA5-to-Satellite Assembly and Cache
- **Weather cache integrated (2026-12-29, Rishav Raj).** The provisional stack keeps the downloaded grid, source projection, UTC timestamps, units and independent masks. All 570 daily band arrays matched the input products at float32 precision after a cache round trip. See [status section 46](STATUS.md). Satellite alignment and acceptance of the combined handoff remain open.
- **Objective:** Assemble the completed satellite package with ERA5-Land into approved `CON-03` and implement caching.

- **Relevant files (shared):** `src/data/observation_assembly.py`, `src/data/cache.py`, assembly/cache tests.
- **Inputs:** `T-P2-DE-005` satellite handoff and `T-P2-DE-004` weather outputs.
- **Outputs:** Complete validated `PreprocessedObservation` (`CON-03`) handoff.
- **Dependencies:** `T-P2-DE-004`, `T-P2-DE-005`, approved `CON-03` and temporal/grid decisions.
- **Acceptance Criteria:** ERA5-Land native grid/temporal support remains explicit; alignment is documented; no claim of genuine fine-resolution weather; cache preserves provenance and missingness.
- **Blockers:** Temporal convention, analysis-grid decisions, and storage availability.

#### Workstream 3: Scientific Modelling

#### `T-P2-SC-002`: Random Forest Multi-Temporal Crop Classifier
- **GeoTIFF export integrated (2026-12-29, Rishav Raj).** The adapter writes class estimates and model-relative uncertainty on the declared input grid with `CON-03` and `CON-04` manifests. See [status section 50](STATUS.md) for synthetic checks. Production fitting, real inference and scientific validation remain open.
- **Objective:** Implement the approved Random Forest configuration using sourced labels and seasonal features to generate crop maps on the declared analysis grid and uncertainty outputs.

- **Relevant files (shared):** `src/models/classifier.py`, `tests/models/test_classifier.py`
- **Inputs:** `CON-03` (Preprocessed multi-temporal observation stacks) and Ground-Truth Labels (`DS-04`).
- **Outputs:** `CropClassificationResult` (`CON-04`) with class predictions and uncertainty layers.
- **Dependencies:** `T-P1-SC-001`, complete data handoff `T-P2-DE-006`.
- **Contract Dependencies:** `CON-03`, `CON-04`.
- **Acceptance Criteria:** Train/val/test splits strictly segregated by spatial blocks; produces per-pixel class ID and entropy/confidence score.
- **Class scope:** The crop catalogue may be broad, but this classifier supports only classes with verified, traceable labels for its AOIs and seasons; unavailable classes are not emitted as predictions.
- **Testing Requirements:** Unit test on synthetic arrays; verify model persistence (`joblib`) and inference reproducibility.
- **Blockers:** Sourcing ground-truth labels (`DS-04`) for study area.
- **Status (2026-10-29; review updated 2026-10-31):** Added the gated model adapter and optional scientific dependency set on `feat/T-P2-SC-002-scientific-foundation`. It requires declared label provenance, verified-label attestation, exact train/validation/test partition coverage with spatial groups isolated, and stable feature order. Synthetic-only software checks cover fitting, nodata, uncertainty semantics, and persistence. The project owner reports member approval to proceed with the software work and reviews. No study labels were used; production fit, scientific validation, and `CON-03` handoff remain open.
- **Status (2026-11-28):** Completed a real-label, real-raster exploratory Random Forest fit using 156 feature-complete TGRAC point records and village-isolated train/validation/test groups. All five source classes occur in training, but validation/test support is Paddy-only; no accuracy metric or validated crop map is claimed. The current cache query returned 158 label records versus 159 in the earlier audit. The model manifest is local/ignored. Formal acceptance remains open because the satellite handoff is provisional and class support is inadequate for dependable multiclass claims.

#### `T-P2-SC-003`: Time-Series Phenology Tracker & Inflection Extractor
- **Objective:** Evaluate a documented time-series smoothing and transition-detection method against available crop-specific references. Inflection dates are estimates; do not equate a greenness peak directly with flowering without validation.

- **Relevant files (shared):** `src/models/phenology.py`, `config/crop_calendar.yaml`, `tests/models/test_phenology.py`
- **Inputs:** `CON-03` (NDVI/EVI time series) and `CON-04` (Crop Type).
- **Outputs:** `PhenologyEstimate` (`CON-05`) with growth stage ID, transition dates, and fit confidence.
- **Dependencies:** `T-P1-SC-001`, complete data handoff `T-P2-DE-006`, and `T-P2-SC-002` crop output.
- **Contract Dependencies:** `CON-03`, `CON-04`, `CON-05`.
- **Acceptance Criteria:** Handles irregular observations and gaps; reports uncertainty when observations are sparse; any crop-stage interpretation is validated against a documented crop calendar or independent reference.
- **Testing Requirements:** Unit tests against ideal synthetic double-logistic curves and noisy time series.
- **Blockers:** Region-specific crop calendar calibration (`DS-06`).
- **Status (2026-11-26):** Added a method-neutral software utility that segments irregular series and returns generic local-polynomial slope/peak candidates only. Parameters are caller-supplied; it does not gap-fill, assign crop stages, or report confidence. Synthetic software tests pass. Full task acceptance remains open pending source-data handoff and locally supported crop-stage calibration/validation.
- **Status (2026-11-28):** Five PJTAU 2021 statewide advisories and TGRAC July/August 2021 ISMS summaries were inspected; they do not provide dated Jurala plot-stage observations for the pilot window. TGRAC's ISMS field-point layer has stage and sowing-date fields, but its published extent is north of and disjoint from the pilot AOI. A TGRAC Rabi 2023 query found four stage-labelled records in the pilot polygon, but they are from another season, have no separate verified field-observation date, and do not support Kharif 2021 calibration. TGRAC layer-8 Kharif labels identify crops only. Calibration and stage assignment remain blocked; generic curve candidates must not be reported as crop-stage estimates.

#### `T-P2-SC-004`: Growth-Stage-Aware Moisture-Stress Detector
- **Objective:** Evaluate dynamic, growth-stage-conditioned VCI/NDWI rules as candidate indicators; distinguish vegetation anomalies from confirmed crop-water stress.

- **Relevant files (shared):** `src/models/stress.py`, `tests/models/test_stress.py`
- **Inputs:** `CON-03` (VCI when its baseline exists, selected and named optical index variants, and documented SAR features where available), `CON-05` (Estimated Growth Stage).
- **Outputs:** Candidate `StressIndicator` (`CON-06`) values with an explicit uncertain/insufficient-data state; categories and thresholds depend on the approved method.
- **Dependencies:** `T-P2-SC-003`, complete data handoff `T-P2-DE-006`.
- **Contract Dependencies:** `CON-03`, `CON-05`, `CON-06`.
- **Acceptance Criteria:** Implements only a documented, approved candidate rule; reports uncertain cases and does not present vegetation-index anomalies as confirmed moisture stress without independent evidence.
- **Testing Requirements:** Synthetic scenario tests comparing static VCI vs. dynamic VCI on flowering vs. senescing pixels.
- **Blockers:** No locally accepted stress method, stage-specific thresholds, or independent moisture-stress reference data. Moisture-stress validation is deferred from the selected pilot under `DEC-14`; do not emit a confirmed stress label or advisory.
- **Status (2026-11-28):** Deferred under `DEC-14`; no stress detector outputs or irrigation advice were produced because the stated local reference and approved-method gates remain unmet. The TGRAC August 2021 ISMS district NDWI status is satellite-derived and aggregate, not independent plot-level stress truth. The separate TGRAC ISMS ground-truth point layer has crop-condition and sowing-date fields but no spatial overlap with the pilot AOI.

#### Workstream 4: Water Balance and Canal Geospatial Outputs

#### `T-P2-SC-005`: Crop Evapotranspiration and Water-Balance Engine
- **Objective:** Calculate daily crop evapotranspiration ($ET_c = K_c \times ET_0$) and, only after the water-balance method and inputs are approved, estimate a clearly defined depth balance in mm. Do not label this alone as a field-verified irrigation requirement or canal volume.

- **Relevant files (shared):** `src/models/water_balance.py`, `config/kc_coefficients.yaml`, `tests/models/test_water_balance.py`
- **Inputs:** `CON-03` (ERA5-Land $ET_0$ and Precipitation), `CON-04` (Crop Type), `CON-05` (Growth Stage).
- **Outputs:** `CropEvapotranspirationEstimate` (`CON-07`) and, only when the method and required inputs are approved, `FieldWaterBalanceEstimate` (`CON-08`).
- **Dependencies:** `T-P2-SC-002`, `T-P2-SC-003`, `T-P2-DE-006`, and approved meteorological inputs/methods.
- **Contract Dependencies:** `CON-03`, `CON-04`, `CON-05`, `CON-07`, `CON-08`.
- **Acceptance Criteria:** The selected Kc source and stage mapping are traceable; depth units, assumptions, time window, missing inputs, and limitations are explicit. Quantify uncertainty only with a documented method. Scientific validation is reported separately from software tests.
- **Testing Requirements:** Validate water-balance numerical outputs against FAO-56 manual calculation examples.
- **Blockers:** A sourced and approved water-balance method and required soil/initial-storage inputs (`DS-08`); no regional default is assumed.
- **Status (2026-11-26):** Added a pure `ETc = Kc × ET0` kernel that requires caller-supplied values, input provenance, interval, units, and quality state. It preserves missing inputs as null with reasons and does not select local Kc values or calculate field water balance. Synthetic software tests pass; scientific/task acceptance remains open pending reviewed Kc/ET0 inputs, crop-stage handoff, and approved balance method/soil inputs.

---

#### `T-P2-AP-001`: Canal Command Spatial Polygon Aggregator
- **Objective:** Ingest available canal-command boundary data, compute spatial overlays with approved depth estimates, and summarize zonal depth and area. Do not infer operational release volumes without the required delivery assumptions.

- **Relevant files (shared):** `src/spatial/canal_aggregator.py`, `tests/spatial/test_canal_aggregator.py`
- **Inputs:** Approved field water-balance estimates (`CON-08`) in mm and canal-command polygons (`DS-05`), if available.
- **Outputs:** Approved zonal summary with mapped area and mean depth; area-derived volume may be reported only with explicit assumptions and must not be presented as a gate-release prescription.
- **Dependencies:** `T-P2-SC-005`, sourced canal boundaries (`DS-05`), and approved shared contracts; execute in Stage 4.
- **Contract Dependencies:** `CON-08`, `CON-09`.
- **Acceptance Criteria:** Correct zonal aggregation and unit conversion, with valid-area accounting and documented coverage. Operational releases remain out of scope unless hydraulic and delivery data are available and approved.
- **Testing Requirements:** Spatial geometry tests using synthetic mock polygons and uniform deficit grids.
- **Status:** Deferred from the first build under `DEC-13` (2026-10-29 delegated member approval). Do not acquire or digitize a command boundary for this task until the scope is reopened and `DS-05` is resolved.
- **Blockers:** `DS-05` remains a blocker only if this task is reactivated for a later canal phase.

#### Workstream 5: API and Dashboard

#### `T-P2-AP-002`: Responsive Web Dashboard Base
- **Objective:** Build a professional responsive browser dashboard with an interactive map and toggleable Base Map, Crop Classification, Growth Stage, candidate Indicator, and available Water-Balance / Zonal Summary layers. Frontend framework, mapping library, Python API framework, and chart library require DEC-01 approval.

- **Relevant files (shared):** `frontend/`, `src/api/`, `src/dashboard/`, `tests/dashboard/` (exact paths follow approved DEC-01 architecture)
- **Inputs:** `CON-04`, `CON-05`, `CON-06`, `CON-09` (Mock or cached).
- **Outputs:** Responsive interactive web dashboard; local development URLs are set by the approved frontend/API tooling.
- **Dependencies:** `T-P1-SH-003`, approved DEC-01, plus reviewed preceding-stage outputs.
- **Contract Dependencies:** `CON-04`, `CON-05`, `CON-06`, `CON-09`.
- **Acceptance Criteria:** Adaptive layouts work across phone, tablet, and desktop viewport sizes; map layers and date filters operate through the approved API; loading, empty, error, and data-quality states are clear; displayed estimates include provenance/limitations; no scientific output is fabricated.
- **Testing Requirements:** Browser/component and API integration checks appropriate to the approved stack; exact tools TBD in DEC-01. Use only explicitly labeled synthetic fixtures for software testing.
- **Blockers:** The owner has directed that member approvals be treated as complete for this work. Product-layer, date-filter, chart, and export behavior still depends on real producer outputs and accepted handoffs. Do not populate these interfaces with fabricated estimates.
- **Status (2026-10-29):** A foundation-level local demo now includes API-backed capability status, an AOI GeoJSON preview, and structural date/geometry request validation. This is not completion of interactive scientific map layers or a data-connected dashboard; those remain dependent on real, reviewed producer outputs.
- **Status (2026-10-31):** Added functional zoom-in, zoom-out, and fit-to-boundary controls for the locally uploaded AOI preview. This remains a geometry preview; basemap and producer-backed scientific layers are not connected.
- **Status (2026-11-26):** Reviewed the dashboard copy against the configured pilot and readiness API, and corrected text that implied no pilot had been selected or that observations were already available. Responsive dashboard and API-backed readiness states are present. Interactive scientific layers remain blocked on reviewed producer outputs and handoffs; the current task is not fully accepted as a data-connected map dashboard.

#### `T-P2-AP-003`: Temporal Analytics Charts & Tabular Export Module
- **Satellite pixel export integrated (2026-12-29, Rishav Raj).** The exporter preserves independent sensor dates, units, masks and provenance. The existing dashboard parser and CSV exporter accepted the provisional view. See [status section 49](STATUS.md). Scientific acceptance and live API integration remain open.
- **Objective:** Implement field analytics displaying available NDVI/EVI/SAR trajectories, estimated growth-stage transition markers, and downloadable CSV summary tables. Chart library and browser interaction patterns follow approved DEC-01 architecture.

- **Relevant files (shared):** `frontend/`, `src/dashboard/`, `tests/dashboard/` (exact paths follow approved DEC-01 architecture)
- **Inputs:** `CON-03`, `CON-05`, `CON-08`, `CON-09`.
- **Outputs:** Chart widgets and CSV export buttons.
- **Dependencies:** `T-P2-AP-002`, `T-P1-SH-003`.
- **Contract Dependencies:** `CON-03`, `CON-05`, `CON-08`, `CON-09`.
- **Acceptance Criteria:** Charts expose units, time support, missing-data gaps, and estimate status; table downloads include valid headers, units, and provenance metadata where applicable.
- **Testing Requirements:** Check CSV generation and chart serialization using tools selected with the approved frontend.
- **Blockers:** No producer endpoint or accepted data handoff is connected yet; chart/export integration with real outputs remains gated on upstream products and reviewed handoffs. The current reusable component and empty state satisfy the UI foundation only.
- **Status (2026-10-31):** A provenance-aware chart/export component, empty state, local JSON import, and half-open date-range filtering are implemented. The selected interval filters series, stage transitions, and CSV export. Imported views stay in browser memory; no producer endpoint is connected, no scientific validity is inferred, and no product is bundled. Software tests use explicitly synthetic test-only fixtures.
- **Status (2026-11-26):** Frontend software verification passes (12 tests; production TypeScript/Vite build). The local importer and filtering/export presentation foundation are implemented; producer-backed chart integration and task handoff remain open until reviewed temporal outputs are available.

---

### Phase P3: System Integration & Verification

#### `T-P3-IN-001`: End-to-End Pipeline Wiring & Contract Validation
- **Offline observation handoff integrated (2026-12-29, Rishav Raj).** One command cross-checks the provisional `CON-03` inputs and optionally saves them on separate grids with independent timelines. See [status section 47](STATUS.md) for verification. Scientific alignment, inference and dashboard integration remain open.
- **Objective:** Connect the data pipeline, scientific models and applicable spatial outputs on the integration branch.

- **Relevant files (shared):** `src/pipeline.py`, `tests/integration/test_end_to_end.py`
- **Inputs:** Real or sample GEE outputs.
- **Outputs:** Single-command execution script executing complete AgriSense workflow.
- **Dependencies:** All P2 tasks completed and shared contracts approved.
- **Contract Dependencies:** `CON-01` through `CON-09`.
- **Acceptance Criteria:** Pipeline runs without type errors or schema violations from raw query to dashboard data bindings.
- **Testing Requirements:** Integration test covering data ingestion -> classification -> phenology -> stress -> water balance -> canal aggregation.
- **Blockers:** The required upstream P2 producer modules and accepted CON-03–CON-09 handoffs are not available in this workspace. Implementing an end-to-end runner now would require placeholder behavior or invented outputs. Resolve real module interfaces first; any shared-contract amendment follows the shared-contract PR process.

---

### Phase P4: Real-Data Campaign Execution

#### `T-P4-DE-006`: Seasonal Observation Acquisition for Study Area
- **Cache integrity software integrated into `integration/pilot` (2026-12-29, Rishav Raj).** All 84 local products passed the structural checks. The inventory reports zero-coverage acquisitions separately from missing daily weather records. See [the verification record](STATUS.md#44-seasonal-cache-integrity-checks--2026-12-29). The seasonal handoff still requires P3 integration and independent review of data suitability.
- **Objective:** Ingest and cache seasonal Sentinel-1, Sentinel-2, and ERA5-Land records for the accepted pilot command area, and any additional AOIs explicitly selected for an evidence-backed evaluation; identify coverage gaps by AOI/source.

- **Relevant files (shared):** `data/cache/` (Gitignored), `scripts/download_season.py`
- **Inputs:** Finalized `config/study_area.geojson` and confirmed date range.
- **Outputs:** Cached composite rasters ready for model inference.
- **Dependencies:** `T-P3-IN-001`.
- **Contract Dependencies:** `CON-03`.
- **Acceptance Criteria:** Report actual coverage and gaps separately for each AOI/source; apply approved cloud masking and SAR feature definitions; do not describe incomplete coverage as complete.
- **Testing Requirements:** Integrity check on cached GeoTIFF bounds, CRS, and non-null pixel ratios.
- **Blockers:** GEE export task limits or network timeouts.
- **Status (2026-11-28):** Acquired provisional local data: 5 Sentinel-1 dates, 22 Sentinel-2 dates, and 57 daily ERA5-Land records. S1/S2 rasters match the provisional EPSG:32643/20 m grid; S2 mean valid fraction is 14.54%, with six zero-coverage dates. Across 1,822,254 AOI pixels, the median pixel has three valid S2 dates and 13.04% of pixels have at least five. ERA5 remains on a separate approximately 0.1-degree grid. The combined manifest and acquisition scripts are present, but P3 integration, review of shared conventions, and adequate optical coverage are not complete; the seasonal handoff is not accepted.

#### `T-P4-SC-006`: Real-Data Model Inference & Advisory Generation
- **Objective:** Run Random Forest classifier, phenology extractor, stress detector, and FAO-56 balance across the real seasonal dataset.

- **Relevant files (shared):** `data/outputs/` (Gitignored), `scripts/run_inference.py`
- **Inputs:** Cached seasonal rasters from `T-P4-DE-006`.
- **Outputs:** Real-data crop map on the declared analysis grid, stage estimates, candidate stress indicators, and depth-balance outputs with resolution, provenance, and limitations.
- **Dependencies:** `T-P4-DE-006`.
- **Contract Dependencies:** `CON-04`, `CON-05`, `CON-06`, `CON-07`, `CON-08`.
- **Acceptance Criteria:** Model completes inference without out-of-memory errors; predictions fall within valid physical bounds.
- **Testing Requirements:** Check outputs against bounds justified by the approved method and sourced parameters; do not use unverified numeric ranges as scientific acceptance criteria.
- **Blockers:** Requires cached real seasonal inputs, accepted upstream model implementations, calibrated/sourced parameters, and verified provenance. Scientific acceptance requires actual inference artifacts.
- **Status (2026-11-28):** Not run. The seasonal handoff has not been accepted, P3 integration is absent, phenology is not calibrated, stress is deferred, and ET0/water-balance inputs and methods have not been accepted.

---

### Phase P5: Scientific Validation & Evaluation

#### `T-P5-SC-007`: Classification Metrics, Confusion Matrix & Spatial Hold-Out Evaluation
- **Metrics software ready for review (2026-12-29, Rishav Raj).** The evaluator checks source and spatial group overlap, sample uniqueness and class support for one spatial fold. The calculations passed synthetic checks against hand calculations and scikit-learn. See [status section 48](STATUS.md). Real evaluation remains blocked by the lack of independent labels and an accepted model handoff.
- **Objective:** Compute agreed classification metrics using spatially segregated held-out ground-truth folds; where data support it, separately evaluate held-out seasons and transfer to an unseen region.

- **Relevant files (shared):** `src/evaluation/metrics.py`, `docs/VALIDATION_REPORT.md`
- **Inputs:** `CON-04` real classification outputs and independently sourced, held-out ground truth.
- **Outputs:** Numerical evaluation tables and published validation report.
- **Dependencies:** `T-P4-SC-006`.
- **Contract Dependencies:** `CON-04`.
- **Acceptance Criteria:** Strictly honest metrics; zero spatial leakage; temporal and cross-region splits are explicitly identified and isolated from fitting/tuning. Report transfer failure or insufficient evidence without substituting in-region scores. Do not require every split where verified independent labels are unavailable; document that limitation.
- **Testing Requirements:** Unit tests verifying accuracy calculation mathematics.
- **Blockers:** Size and quality of independent test label dataset.
- **Status (2026-11-28):** `docs/VALIDATION_REPORT.md` records an insufficient-evidence disposition with no numerical metrics. The held-out villages are from the same label collection used in fitting and support only Paddy. Four TGRAC Rabi 2023 stage/crop records overlap the pilot polygon, but they are another season, lack a verified field-observation date and source lineage, and no accepted matching inference stack exists; they do not support an independent evaluation result. FAIR Forward lists a field-surveyed 2022–2024 Telangana dataset as a possible later-season lead, but the linked ADeX record returned 404 and the six-mandal coverage has not been verified against this AOI.

#### `T-P5-SC-008`: False-Alarm Comparison & Uncertainty Analysis
- **Objective:** Compare candidate stage-aware indicators with a documented static baseline within the supported region/season and, only where independent evidence exists, assess stability across regions/seasons; report measured false-alarm changes only when the evaluation design supports them.

- **Relevant files (shared):** `docs/VALIDATION_REPORT.md`, `src/evaluation/uncertainty.py`
- **Inputs:** `CON-06` stress outputs vs. baseline static threshold outputs.
- **Outputs:** Comparative false-alarm results (direction and magnitude only if supported) and uncertainty narrative.
- **Dependencies:** `T-P4-SC-006`.
- **Contract Dependencies:** `CON-06`.
- **Acceptance Criteria:** Explicitly documents uncertain/ambiguous conditions, regional/season limits, and whether cross-region evidence exists. Classification metrics do not stand in for stress or advisory validation.
- **Testing Requirements:** Select an evaluation method appropriate to the available independent reference data and sample size; do not require significance testing without a defensible design.
- **Blockers:** Depends on actual stage-aware and baseline stress outputs plus independent reference evidence and an accepted evaluation design. Scientific acceptance requires the comparison and uncertainty report.
- **Status (2026-11-28):** Deferred / blocked under `DEC-14`; no stress outputs, independent local stress reference, or approved baseline/threshold design exists. The TGRAC August 2021 ISMS report's district-level NDWI status is not an independent stress reference. The separate TGRAC ISMS field-point layer is geographically outside the pilot AOI. No false-alarm or comparative uncertainty result is reported.

---

### Phase P6: Documentation, Demonstration & Academic Presentation

#### `T-P6-AP-004`: Final Dashboard Polishing & Demonstration Packaging
- **Browser checks ready for review (2026-12-29, Rishav Raj).** Desktop and mobile viewport checks passed in Chrome and Edge. Long temporal filenames and identifiers now wrap on narrow screens. See [status section 52](STATUS.md). Final product integration and scientific demonstration packaging remain open.
- **Clean-clone smoke test integrated (2026-12-29, Rishav Raj).** The preview passed the local HTTP check in a fresh Windows clone using isolated Python dependencies and a clean frontend build. See [status section 51](STATUS.md). Final product integration and scientific demonstration packaging remain open.
- **Objective:** Polish UI styling, optimize map rendering speed, package demonstration sample data, and verify clean-clone execution.

- **Relevant files (shared):** `frontend/`, `src/api/`, `docs/USER_GUIDE.md` (React + TypeScript and FastAPI implementation selected under DEC-01).
- **Inputs:** Final integrated system and validation findings.
- **Outputs:** Fully functional, reliable demonstration web application.
- **Dependencies:** Phase P5 completion.
- **Contract Dependencies:** All.
- **Acceptance Criteria:** Dashboard starts from cached inputs and presents only implemented, traceable outputs; measure performance rather than assuming a target.
- **Testing Requirements:** Fresh clone test in an isolated Python virtual environment.
- **Blockers:** Depends on completed integration and Phase P5 validation findings; no final producer-backed outputs or validation report are available yet.

#### `T-P6-SH-003`: Final Academic Slide Deck & IDP Presentation Delivery
- **Objective:** Synthesize project results, literature gap resolution (G1–G5), architecture, and validation metrics into final IDP review presentation.

- **Relevant files (shared):** Presentation slides (external to repo) & final documentation review.
- **Inputs:** All Phase P0–P5 artifacts and evaluation findings.
- **Outputs:** Successful final project defense and university portal submission.
- **Dependencies:** `T-P6-AP-004`, `T-P5-SC-007`.
- **Contract Dependencies:** None.
- **Acceptance Criteria:** Formal approval from Dr. Muthuraja S.
- **Testing Requirements:** Rehearsal demonstration.
- **Blockers:** Depends on the final dashboard and accepted validation results; formal guide approval and university submission cannot be completed from this repository workspace.

---

## 4. Task Dependency Graph

```text
P1 tooling/contracts + provider setup + source and label inventories
      |
      +-- satellite processing (DE-002/003/005) --+
      +-- weather processing (DE-004) -----------+--> observation assembly (DE-006)
      +-- application/dashboard (AP-002/003) [software can start independently]
      |
      +-- classifier (SC-002) -> phenology candidates (SC-003)
      |      Real fitting requires usable inputs and sourced labels.
      +-- stress (SC-004), water balance (SC-005), canal (AP-001):
             deferred/out-of-pilot where evidence or scope is missing.
      |
Integration (IN-001) -> seasonal data and real inference (P4)
      -> supported evaluation (P5) -> stable demo and academic presentation (P6)
```

Parallelize work on branches, then integrate real interfaces when ready. Task criteria and data/evaluation dependencies determine readiness; phase milestones describe actual outcomes, not the order in which people are allowed to code.

## 5. Shared Responsibilities

1. Any contributor may implement; routine PRs require relevant checks and no approval-only waits. Shared contract/scientific-method changes and final release require one independent human peer review before merge.
2. Record scientific methods and uncertainty in DECISIONS.md; retain provenance, source-use terms and independent evaluation requirements.
3. Update STATUS.md or PR descriptions at meaningful checkpoints. Document missing inputs and continue independent work.
4. Combine tested features in `integration/pilot`; promote a stable milestone to main via PR. Scientific and institutional completion must be evidenced separately.
