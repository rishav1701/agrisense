# Current Phase Progress and Remaining Work

> **Current collaboration policy (2026-12-29, DEC-15):** All three contributors may work anywhere in the repository on independent feature branches. [TEAM_WORKFLOW.md](TEAM_WORKFLOW.md) governs present-day branching and review. Earlier named assignments, sign-off requirements and sequential scheduling in dated records are historical, not permission gates. Technical dependencies, scientific evidence, data rights and institutional requirements remain unchanged.

> **Reviewed:** 2026-11-28
> **Progress update:** 2026-11-28
> **Phase assessment:** P1 foundation is substantially implemented but not formally closed. P2 module implementation and handoffs are actively in progress under the owner's parallel-work authorization. P3 integration has not started because P2 producer handoffs are incomplete.

## How to read this assessment

This review compares the latest dated status checkpoint, task ownership and acceptance criteria, and the files present in the repository. The checkout is on `main`; no uncommitted changes were reported during the review. A present software module or passing software test is counted as implementation progress only. It does not count as live data access, an accepted producer handoff, scientific validation, or phase-gate approval.

## Current position

The project has completed its P0 documentation baseline. It is currently in **P1/P2 overlap**: several P1 research and software tasks are complete, but live Earth Engine verification remains open; authorized software-only P2 work continues while data access and scientific inputs are resolved. The most advanced P2 work is the Sentinel-2 feasibility extraction/quality review, plus software prototypes for data assembly, classification, phenology, ETc calculation, and the dashboard. Those P2 tasks remain incomplete as end-to-end, evidence-backed products.

**The immediate critical path is:**

1. Member A establishes authorized Earth Engine access and runs the metadata probe; the project also needs explicit source/method decisions and AOI/grid/date conventions for live processing.
2. Member B completes reviewed Sentinel-2 and Sentinel-1 source packages and the satellite handoff (`CON-03` inputs), with the documented coverage and quality limitations addressed.
3. Member A completes ERA5-Land acquisition/method conventions and combines accepted satellite and weather inputs into the full `CON-03` handoff.
4. Member B can then perform only the supported crop fit and phenology work, with the crop-class and evaluation limits documented. Member A's ETc/water-balance work depends on those accepted outputs and approved inputs.
5. Member C connects accepted producer outputs to the dashboard and charts. P3 integration follows only after the required P2 outputs/handoffs are accepted.

## Completed or substantially implemented

| Work | Current evidence | Remaining qualification |
|---|---|---|
| P0 baseline and owner-directed Jurala/Kharif 2021 feasibility scope | Approval and scope recorded in `docs/STATUS.md` and `docs/DECISIONS.md`; AOI configured in `config/study_area.geojson` | AOI area meanings and boundary vintage/legal status remain unresolved; no authoritative acreage claim. |
| P1 environment, schemas, browser/API boundary, regional profile specification | Task notes in `docs/TASK_ASSIGNMENTS.md`; implementations in `src/contracts/`, API, and architecture docs | Full repository Black check was not verified in latest checkpoint; no P1 closure should be inferred from implementation alone. |
| P1 source inventories and software-only synthetic fixtures | `docs/data_audit/region_sources.md`, `docs/data_audit/crop_catalogue_and_labels.md`, `tests/fixtures/` | Inventory/review does not establish provider rights or label suitability for performance validation. |
| Sentinel-2 discovery and pilot extraction | Latest checkpoint records 18 tile-date products across seven dates, fully read assets, and pixel-mask/SCL diagnostics in ignored cache | Incomplete AOI coverage, a mixed-UTM date, no agreed analysis grid or mask/resampling/aggregation rule; no accepted scientific handoff or indices. |
| Software prototypes | GEE helper, Sentinel processing modules, satellite assembler, gated classifier, phenology candidate utility, ETc kernel, API/dashboard and temporal chart/import foundation are present. Member A has now added a cross-source assembly adapter and atomic local CON-03 cache in `src/data/observation_assembly.py` and `src/data/cache.py`. | Prototypes do not imply real-data results; task-specific gates below remain open. |

## Remaining work in the active P1/P2 phase, by member

### Weather, water balance, geospatial workstream (historical checkpoint)

#### `T-P1-DE-001` — GEE setup and live probe (Done)

Installed `earthengine-api` 1.7.53 into the workspace-local `.venv` and ran `scripts/verify_gee.py` using the shared project ID in `.env.example` and local authentication. Metadata access succeeded for Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated. This verifies authenticated collection metadata access only; it does not verify AOI coverage or scientific suitability. Credentials remain local.

#### Member A source/method review for handoffs (Partial; Member B concurrence pending)

Reviewed the existing AOI audit, processing conventions, Sentinel-2 quality/coverage checkpoint, and official ERA5-Land catalog semantics. Added the catalog's daily aggregate timestamp and accumulated-band caveat to `docs/PROCESSING_CONVENTIONS.md`. No grid/CRS, Sentinel mask, source-use or ET₀ band/day decision was unilaterally selected. AOI area interpretation remains unresolved, and Member B's concurrence on shared satellite conventions is not recorded.

#### `T-P2-DE-004` — ERA5-Land ingestion and ET₀ product (ET₀ kernel (Done); ingestion blocked)

The pure FAO-56 calculation kernel in `src/data/era5land.py` remains available. No ERA5-Land data has been acquired; this workspace lacks GEE access and CDS account/license acceptance. Required band mapping, accumulation handling, local-day/time convention, grid/output method, and Member B review remain unresolved, so no daily ET₀ raster/product or weather handoff was created. A live product cannot be marked done without these prerequisites.

#### `T-P2-DE-006` — Multi-source assembly and cache (Software scaffold (Done); full handoff blocked)

Added `src/data/observation_assembly.py` to assemble caller-prepared satellite and weather variables through `CON-03` validation and check explicitly declared common-grid metadata. Added `src/data/cache.py` to write/read arrays, masks and manifest as one atomic, non-pickle NPZ cache. The code does not reproject, resample or verify actual source georegistration. Full task acceptance is still blocked on Member B's accepted satellite package, Member A's ERA5 product, and reviewed grid/time conventions; no production cache/handoff exists.

#### `T-P2-SC-005` — ETc and field water balance (ETc kernel (Done); scientific inputs blocked)

The existing `src/models/water_balance.py` computes ETc only from caller-supplied sourced Kc and ET₀. No local Kc/stage mapping, ET₀ product, crop-stage handoff, soil/initial-storage inputs, effective-rainfall method, or field-balance method is approved/available. Member B review and upstream products are required before scientific estimates. Irrigation advice stays out of scope under `DEC-14`.

#### `T-P2-AP-001` — Canal aggregator (Deferred; unchanged)

Canal aggregation remains deferred under `DEC-13`; no boundary acquisition or aggregator work is in the selected pilot. Reopen only through the project's scope/decision process.

### Satellite, ML, scientific modelling workstream (historical checkpoint)

1. **Complete `T-P2-DE-002` Sentinel-2 handoff:** resolve multi-tile coverage and the mixed-UTM date; agree a common analysis grid, cloud/shadow/SCL exclusions, resampling and temporal aggregation with Member A; inspect resulting per-pixel validity; then calculate the selected indices and provide reproducible manifests/provenance. The existing 18 products and diagnostics show partial coverage and substantial quality concerns; they are not a complete seasonal stack.
2. **Complete `T-P2-DE-003` Sentinel-1 ingestion/handoff:** verify source/product semantics, units, acquisition metadata and coverage for the selected AOI/period; keep orbit/filter choices explicit and reviewed; produce the documented SAR package only after the shared grid/time conventions are settled. Modules and catalog/RTC discovery helpers exist, but no accepted Sentinel-1 handoff is documented.
3. **Complete `T-P2-DE-005` satellite stack handoff:** consume accepted S1/S2 products and document aligned grid, variable timestamps, native/effective resolution, masks, valid fractions and provenance. The generic assembler is software-only and does not validate actual raster registration or perform reprojection.
4. **Prepare `T-P2-SC-002` crop feasibility fitting, gated by accepted inputs:** define supported classes from traceable labels, preserve source label strings/aliases, use spatially or village/mandal-isolated evaluation, and report per-class support and uncertainty. Current 159 clear labels are strongly Paddy-dominated (150 Paddy records and only nine across four other raw labels); no dependable multiclass accuracy claim is supported. The classifier adapter is gated software, not a production fit.
5. **Advance `T-P2-SC-003` from generic candidates to calibrated estimates only with evidence:** identify source-backed local crop-stage references/calendar, use accepted time series, select/justify parameters, and validate estimates independently. Current code returns generic peaks/slopes and does not assign crop stages or confidence.
6. **Keep `T-P2-SC-004` deferred:** no local independent stress reference or approved thresholds/method exist, and moisture-stress validation/advice are deferred by `DEC-14`. Do not emit confirmed stress or irrigation recommendations in this pilot.

### Application and integration workstream (historical checkpoint)

1. **Maintain P1/API and product-state behavior:** existing schemas, boundary docs, readiness/API and dashboard foundations are in place. Keep empty/loading/error/data-quality states accurate while no producer-backed product endpoint/handoff exists.
2. **Finish `T-P2-AP-002` and `T-P2-AP-003` against accepted producer outputs:** connect the approved API/data handoffs to map layers, date filters, temporal charts and CSV exports; display units, provenance, coverage, uncertainty and limitations; complete the task's responsive and integration acceptance when real reviewed outputs are available. Current dashboard is a responsive foundation with AOI preview and local JSON import/export, not a data-connected scientific dashboard.
3. **Coordinate—but do not unilaterally change—shared contracts:** under DEC-15 any schema/API contract amendment requires compatibility checks and one independent peer review before integration. No contract amendment is required merely to continue the documented software work.
4. **Own the P3 start gate:** `T-P3-IN-001` begins after all required P2 outputs and handoffs are accepted. It is not currently ready; no end-to-end producer-to-dashboard pipeline is documented.

## Cross-member gates and explicit exclusions

- **AOI/source evidence:** resolve or clearly bound the discrepancy between `Ayacut_ha=42,405`, source area around 72,630 ha, and measured polygon area around 72,891 ha before making area-based claims. Keep the owner-selected AOI intact unless the owner changes scope.
- **Data rights and access:** confirm provider/source terms and authorized access for the intended use. Public catalog discovery and owner authorization to query do not themselves constitute a data license or scientific acceptance.
- **P1/P2 handoffs:** record reviewer acceptance at each producer handoff, including reproducible input references, method/version, CRS/grid/time support, masks/coverage, missingness, provenance, and limitations.
- **Evaluation:** define a supportable grouped evaluation split before fitting; the available label distribution and positional uncertainty limit what can be concluded. Software tests are not scientific validation.
- **Deferred from this pilot:** irrigation advice and validated stress outputs (`DEC-14`); canal aggregation (`DEC-13`). Do not put these on the active completion checklist unless scope is reopened.
- **Downstream phases:** P3 integration, P4/P5 evaluation/validation and P6 demo/release work remain downstream. They should not be marked complete from the current prototype/UI work.

## Phase exit view

The team can describe the project as **P1 foundation substantially complete, with live P1 access setup still open; P2 software/prototype work in progress, with real producer handoffs and scientific acceptance incomplete**. The next phase boundary is not met until required P2 data products, model outputs within the bounded pilot scope, reviewer handoffs, and integration inputs are available. No scientific model performance or irrigation outcome is established by the current repository evidence.

## Sources reviewed

- `docs/STATUS.md` (latest dated checkpoint: 2026-11-26)
- `docs/TASK_ASSIGNMENTS.md` (owners, task criteria, dependencies, status)
- `docs/API_CONTRACTS.md` (`CON-01`–`CON-09` output and provenance semantics)
- `docs/DECISIONS.md` (`DEC-13` canal deferral; `DEC-14` bounded pilot and irrigation deferral)
- Repository inventory under `src/`, `scripts/`, `tests/`, `frontend/`, `config/`, and `docs/data_audit/`
