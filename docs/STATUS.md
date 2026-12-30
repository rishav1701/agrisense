# AgriSense Project Status & Progress Checkpoint

> **Current collaboration policy (2026-12-29, DEC-15):** All three contributors may work anywhere in the repository on independent feature branches. [TEAM_WORKFLOW.md](TEAM_WORKFLOW.md) governs present-day branching and review. Earlier named assignments, sign-off requirements and sequential scheduling in dated records are historical, not permission gates. Technical dependencies, scientific evidence, data rights and institutional requirements remain unchanged.

> **Last Updated:** 2026-12-29
> **Current Phase:** **P1 foundation remains formally open; P2 exploratory real-data work and a provisional P4 acquisition are in progress, with review and scientific-validation gates open**
> **Phase P0 Status:** **APPROVED BY THE THREE-MEMBER TEAM (per project-owner confirmation, 2026-10-23); GUIDE SIGN-OFF WAIVED BY PROJECT OWNER FOR P0**
> **Implementation Status:** **The owner-directed Jurala/Kharif 2021 pilot has provisional local Sentinel-1/2 and ERA5-Land caches and a village-isolated exploratory Random Forest fit. Sentinel-2 coverage is sparse, the common grid is unreviewed, no crop-stage calibration or accepted end-to-end handoff exists, and no validated scientific estimates are available.**

---

## 1. Executive Summary

The project owner has directed a bounded pilot: crop-mapping feasibility in the TGRAC-published Priyadarshini Jurala command polygon, Kharif 2021. The AOI and study period are recorded in `config/study_area.geojson`; the feature's `Ayacut_ha` attribute (42,405 ha) and the geometry's approximate 72,630 ha area are unreconciled, so do not report authoritative AOI acreage. The previous TGRAC audit recorded 159 clear, nonblank labels; a fresh public-service query on 2026-11-28 returned 158 usable point records (149 Paddy and nine records across four other raw labels). Preserve that source-version discrepancy. A local exploratory Random Forest fit used 156 feature-complete points, with village-isolated train/validation/test partitions; validation and test support only Paddy, so no multiclass metric is reported. The provisional satellite cache contains five Sentinel-1 dates and 22 Sentinel-2 dates. Sentinel-1 and Sentinel-2 rasters match on an EPSG:32643 20 m grid, but this grid is unreviewed; S2 mean valid fraction is 14.54% over the configured AOI grid and six dates have zero valid pixels. Fifty-seven daily ERA5-Land files are cached at approximately 0.1° scale; only five grid-cell centers fall inside the AOI, and the weather grid is not projected to the satellite grid. The combined manifest is provisional; P3 integration, crop-stage calibration, independent evaluation, and all stress/advisory outputs remain open or deferred. See [`docs/SCIENTIFIC_TASK_UPDATE_2026-11-28.md`](SCIENTIFIC_TASK_UPDATE_2026-11-28.md). P0 is complete; P1 is not formally closed, and no validated scientific output is claimed.

**Build verification (2026-10-31):** Python suite passes (76 tests, including mocked GEE setup); Ruff and isort pass; pip reports no broken requirements. Frontend suite passes (12 tests) and the production Vite build succeeds. Loopback smoke test returned HTTP 200 for API health/readiness and the built dashboard. Readiness reports the configured pilot but accurately states it is not connected to a provider query. Black formatting check did not complete within 30 seconds and remains unverified. These checks establish software behavior only; they do not clear data-access or scientific-validation prerequisites.

**Public evidence-source review (2026-11-28):** Five official PJTAU 2021 bulletins and TGRAC July/August 2021 ISMS reports were inspected; they provide statewide or district/mandal summaries, not a dated Jurala plot-stage series or independent field stress observations for the pilot window. TGRAC's ISMS ground-truthing service schema includes crop stage, condition, sowing date, and GPS accuracy, but its published points are north of and do not overlap the pilot AOI. A TGRAC Rabi 2023 ground-truth query found four crop-stage records in the pilot polygon (three Paddy, one Chillies), but they are from another season and have no separate verified field-observation date. FAIR Forward lists a field-surveyed Telangana dataset with over 12,000 observations from 2022–2024, but its linked ADeX record returned 404 and its six-mandal coverage has not been verified against the AOI. Recomputed Sentinel-2 validity has a median of three valid dates per AOI pixel. These findings quantify data limitations but do not calibrate Kharif 2021 phenology, establish independent validation, or clear the provisional P4 handoff. See [`docs/SCIENTIFIC_TASK_UPDATE_2026-11-28.md`](SCIENTIFIC_TASK_UPDATE_2026-11-28.md), "Public-source research supplement."

The Phase 0 documentation baseline is complete and approved by all three team members, as confirmed by the project owner on 2026-10-23. The project owner waived guide sign-off for Phase 0. Audit remediation corrected source overclaims, units, resolution, ownership, unsupported scientific examples, and advisory semantics. On 2026-10-31, the owner reported all-member approval to proceed and explicitly authorized continuation of all assigned in-scope work, including parallel software-only P2 work where dependencies are met. These approvals do not create missing data, access, provenance, handoffs, or scientific validation evidence.

The project has exactly three members. The project owner approved Phase 0 on 2026-10-23 and previously approved this role mapping and sequential handoff plan: Member A — Peter Livins (weather, water-balance support, geospatial); Member B — Rishav Raj (satellite data, ML, scientific modelling); Member C — Ashwanth C (application, dashboard, integration). The project owner reports that all three members approved the Phase 0 baseline; guide sign-off was waived by the owner for this phase. Individual decisions retain their listed approval requirements. The shared API contract amendment has unanimous member approval.

### Phase 0 Approval Record
- **Three-member team:** Approved, per the project owner’s confirmation on 2026-10-23.
- **Project guide:** No approval will be provided; the project owner waived guide sign-off for the Phase 0 documentation baseline.
- **Phase 0 disposition:** **COMPLETE**.
- **P1/Gate 1 disposition:** **Owner has approved continued assigned work, including software-only P2 tasks where their inputs are ready.** Formal phase completion and live-data/scientific work still require the missing access, handoffs, and evidence listed below.

### Owner Approval to Proceed (reaffirmed 2026-11-26)
- The project owner reports that all three members approved proceeding with remaining project work. Approval-only waits may be cleared, and independent tasks/software-only work may proceed when their inputs are satisfied.
- This authorizes work to start; it does not claim that every task has been reviewed or accepted, close formal institutional gates, amend shared contracts, or supply provider credentials/data rights.
- **P1 GEE access verification (2026-11-28):** Installed `earthengine-api==1.7.53` in the ignored local `.venv`. The project ID is listed in tracked `.env.example`; local OAuth authentication remains on this machine only. `python -m scripts.verify_gee` successfully queried one item from Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated. This verifies authenticated collection metadata access only, not AOI coverage or data quality.
- Keep real-data acquisition and scientific claims gated on access, source terms, handoffs, and suitable independent evaluation. Guide/VTOP reviews remain separate institutional requirements.
- **Owner authorization (2026-11-28):** The project owner authorizes all team members to complete their assigned remaining work and coordinate on dependent tasks. Members must follow ownership boundaries and project instructions, document decisions and blockers, and make no scientific claims without supporting data and validation. Shared-contract changes still require team review. This is owner authorization to proceed, not independent member sign-off, completion of a review, or clearance of data/access/scientific gates.

---

## 2. Deliverables Inventory (Phase P0)

| Deliverable | File Path | Status | Verification Summary |
|:---|:---|:---|:---|
| **Coding Agent Instructions** | [`AGENTS.md`](../AGENTS.md) | **Drafted; audit remediation applied; provisional** | Mandatory scientific integrity rules, file ownership boundaries, and blocker protocols established. |
| **Repository README** | [`README.md`](../README.md) | **Drafted; audit remediation applied; provisional** | Project scope, provisional architecture, document map, and phase warning displayed. |
| **Project Overview** | [`docs/PROJECT_OVERVIEW.md`](PROJECT_OVERVIEW.md) | **Drafted; audit remediation applied; provisional** | Source-grounded problem statement, objectives (O1–O3), features (F1–F8), literature gaps (G1–G5), and scope boundaries. |
| **System Architecture** | [`docs/ARCHITECTURE.md`](ARCHITECTURE.md) | **Drafted; audit remediation applied; provisional** | Provisional architecture, module boundaries, tradeoffs, and directory structure. |
| **Execution Plan** | [`docs/EXECUTION_PLAN.md`](EXECUTION_PLAN.md) | **Drafted; audit remediation applied; provisional** | Phased roadmap (P0–P6), gate criteria, definitions of done, and owner/reviewer roles. |
| **Task Allocation Plan** | [`docs/TASK_ASSIGNMENTS.md`](TASK_ASSIGNMENTS.md) | **Drafted; audit remediation applied; provisional** | Work breakdown for exactly three members (A, B, C), dependency graph, and file ownership matrix. |
| **Data Requirements** | [`docs/DATA_REQUIREMENTS.md`](DATA_REQUIREMENTS.md) | **Drafted; audit remediation applied; provisional** | Data inventory for Sentinel-1, Sentinel-2, ERA5-Land, ground truth, canal vectors, and access checks. |
| **API & Data Contracts** | [`docs/API_CONTRACTS.md`](API_CONTRACTS.md) | **Amended; unanimous member approval recorded** | `CON-01` to `CON-09` revised to remove fabricated examples and unsupported thresholds, clarify units and provenance, and bound water-balance/canal outputs. |
| **Team Workflow** | [`docs/TEAM_WORKFLOW.md`](TEAM_WORKFLOW.md) | **Drafted; audit remediation applied; provisional** | Branching, conventional commits, unanimous contract review protocol, and session recovery steps. |
| **Architectural Decisions** | [`docs/DECISIONS.md`](DECISIONS.md) | **Updated with owner directions and open team decisions** | `DEC-01`–`DEC-13` cover architecture, scope, crop inventory, pilot evidence and conditional canal outputs. |
| **DS-09 AOI Evidence Audit** | [`docs/DS09_AOI_AUDIT.md`](DS09_AOI_AUDIT.md) | **Closed for owner-directed Jurala/Kharif 2021 feasibility scope** | Source snapshot and limits recorded; legal boundary certification and broader reuse not claimed. |
| **Reference Documentation** | [`docs/references/README.md`](references/README.md) | **Drafted; audit remediation applied; provisional** | Source traceability, visually reviewed Mava diagrams, and unresolved technical claims. |
| **Scientific Risk Register** | [`docs/risks/SCIENTIFIC_RISKS.md`](risks/SCIENTIFIC_RISKS.md) | **Drafted; audit remediation applied; provisional** | Scientific and operational risks with mitigation strategies. |
| **Repository Configuration** | [`.gitignore`](../.gitignore), [`.env.example`](../.env.example) | **Complete** | Configured to exclude PDFs, large rasters, cache files, and private credentials. |

---

## 3. Decisions Log Summary

| Decision ID | Summary | Proposed Recommendation | Status |
|:---|:---|:---|:---|
| **`DEC-01`** | Web Application Architecture | Responsive React + TypeScript frontend and FastAPI candidate stack | **All-member approval to proceed reported 2026-10-31; no separate review artifacts stored** |
| **`DEC-02`** | Satellite Geoprocessing Engine | Google Earth Engine Python API (Server-Side) | **All-member approval to proceed reported; provider access and verification open** |
| **`DEC-03`** | Crop Classification Algorithm | Random Forest baseline; classes/features remain data-dependent | **All-member approval to proceed reported; supported classes/configuration remain data-dependent** |
| **`DEC-04`** | Phenology Curve Tracking | Evaluate documented SciPy time-series methods; parameters unselected | **All-member approval to proceed with evaluation reported; evidence/parameters open** |
| **`DEC-05`** | Moisture-Stress Detection | Evaluate stage-aware indicators; thresholds unapproved | **All-member approval to proceed with research reported; method/thresholds open** |
| **`DEC-06`** | Agro-Meteorological Forcing | ERA5-Land with native-grid/temporal limits preserved | **All-member approval to proceed reported; access, extraction, and conventions open** |
| **`DEC-07`** | Canal Aggregation Method | Conditional local vector descriptive summary | **All-member approval to proceed reported; boundary evidence required** |
| **`DEC-08`** | Intermediate Data Caching | Local ignored cache for initial build | **All-member approval to proceed reported; accepted products required** |
| **`DEC-09`** | Software Testing Fixtures | Clearly labelled synthetic software fixtures only | **Owner-approved integrity rule** |
| **`DEC-10`** | India-first multi-region scope and regional configuration | Shared pipeline with region-specific profiles; no transferability claims without evaluation | **All-member implementation approval to proceed reported; pilot selected under DEC-14** |
| **`DEC-11`** | Initial multi-region AOIs | Initial Punjab/Tamil Nadu evidence comparison, broadened by `DEC-14` | **Initial evidence review approved; Jurala selected for bounded pilot** |
| **`DEC-12`** | Crop catalogue and model class scope | Broad catalogue; initial model limited to verified labels | **All-member approval to proceed reported; classes remain subject to verified labels** |
| **`DEC-13`** | Canal aggregation scope | Conditional descriptive aggregation only with sourced command boundaries | **Deferred from first build under delegated approval (2026-10-29)** |
| **`DEC-14`** | Evidence-led first pilot | Priyadarshini Jurala command, Kharif 2021, for crop-mapping feasibility; irrigation advice deferred | **Owner-directed AOI selection recorded 2026-10-31; limits documented** |

*The project owner reports all three members approved proceeding with remaining work and reviews on 2026-10-31. This is owner-reported delegated approval; individual signatures/review artifacts are not in the workspace. `DEC-11` records the initial candidate-state scope; `DEC-14` expands the evidence review and selects Jurala/Kharif 2021 for bounded feasibility only.*

The source documents propose Streamlit; this repository contains the owner-selected React + TypeScript and FastAPI direction. On 2026-10-29, the user instructed that the other members' approvals be treated as complete. On 2026-10-31, the owner reported that all three members approved proceeding with remaining work and reviews. These are owner-reported approvals; individual signatures and review artifacts are not independently available in this workspace. The later report supersedes earlier checkpoint statements about approval status, but it does not resolve evidence gates.

The project owner reaffirmed on 2026-10-31 that all three members approved proceeding with remaining work and reviews. This closes member-approval-only waits where applicable. It does not satisfy source, data access, AOI, method-input, handoff, or scientific validation requirements.

---

## 4. Current Blockers & Unresolved Questions

### Remaining Scientific Limits (must be respected before claims)
1. **`DS-09`: Pilot AOI — owner-selected polygon; area interpretation requires review**
   - **Selected AOI:** TGRAC I&CAD layer 9 `PRIYADARSHINI JURALA PROJECT`; the current published service snapshot is stored at `config/study_area.geojson`.
   - **Selected period:** Kharif 2021, using the TGRAC SurveyCTO date field window 2021-08-27 through 2021-10-22.
   - **Limit:** TGRAC's historic report corroborates project identity and 42,405 ha ayacut. A planar EPSG:32643 area calculation on the configured polygon gives about 72,891 ha, near the feature's separate `source_Area=72,629.7` value. The difference between these and `Ayacut_ha=42,405` is unresolved. Original geometry creation date and legal cadastral status are not certified; use this as an attributed source polygon, with no authoritative acreage claim, pending Member A/B source review.
2. **`DS-04`: Labels — ACCEPTED FOR LIMITED FEASIBILITY FIT; PERFORMANCE EVALUATION OPEN**
   - **Source:** TGRAC layer 8; 226 survey points intersect the selected AOI, including 159 clear nonblank crop labels (four mandals, 13 villages, 158 unique GPS pairs).
   - **Limit:** 150 labels are two raw Paddy spellings, and only nine records represent four other crops. GPS positional accuracy is undocumented. Keep original labels, use village/mandal group isolation for any exploratory holdout, and make no dependable multiclass performance claim from this sample.
3. **Irrigation advice and validated moisture stress — DEFERRED FROM THIS PILOT**
   - No local independent root-zone moisture, irrigation timing/quantity, or recommendation/outcome observations are available. Do not emit prescriptive amounts/schedules or claim validated stress. Reopen only with a documented field-validation dataset. EOS-04 is an external product comparison option for a later overlapping study period, not local ground truth.
4. **`DS-05`: Canal aggregation — DEFERRED (`DEC-13`)**
   - The selected Jurala polygon defines the pilot AOI only. Canal aggregation remains out of this build; future command summaries require confirmed boundary semantics, topology and area units.

### Open Questions Awaiting Confirmation
- **`Q-01` Role Mapping:** Member assignments were approved with the Phase 0 baseline, per project-owner confirmation.
- **`Q-02` 8-Day Monitoring Window:** `mava.pdf` mentions an 8-day monitoring cycle without justification. Treat it as a proposed reporting interval only; do not call it a forecast or guaranteed sensor cadence.
- **`Q-03` Target Crop Classes:** Maintain a broad, extensible crop catalogue, but confirm each initial model class against traceable labels for the selected AOIs and seasons. Mava's Wheat/Mustard/Fallow diagram remains an example, not an approved class map.

---

## 5. P1 Startup and Region-Dependent Gates

Phase 0 is complete. P1 foundation tasks may begin when their own dependencies are satisfied. This does not close P1 or authorize AOI-specific scientific work. The following remain prerequisites for the dependent activities shown:
1. [x] All three members approved the Phase 0 baseline (reported by the project owner, 2026-10-23); guide sign-off waived by the owner for P0.
2. [x] Pilot polygon/period selected by owner direction: Priyadarshini Jurala, Kharif 2021 (`DS-09`). [ ] Resolve the polygon-area versus `Ayacut_ha` discrepancy before area-based claims. Provisional local Sentinel-1/2 and ERA5-Land data are now cached; current coverage, grid, and quality limits are recorded in `docs/SCIENTIFIC_TASK_UPDATE_2026-11-28.md` and the ignored `data/cache/satellite-handoff/CON03_jurala_kharif2021_provisional_manifest.json`. These caches do not close the reviewed handoff or P3 integration gate.
3. [x] A source-backed label layer is accepted for a limited feasibility fit (`DS-04`): TGRAC SurveyCTO records, filtered to clear nonblank labels within Jurala. [ ] Before any accuracy/performance claim: establish a sufficiently supported grouped evaluation design and class balance; current data do not support dependable multiclass metrics.
4. [x] Canal aggregation is explicitly deferred from the first build under `DEC-13` (2026-10-29 delegated approval); `DS-05` remains open for future canal work.
5. [x] User authorization for the React + TypeScript/FastAPI direction (`DEC-01`) and all-member approval to proceed with remaining work/reviews are reported complete (2026-10-31). Source and scientific method choices must still be supported by their inputs and documented evidence.
6. [x] Earth Engine API and local authentication were configured on this machine; `scripts/verify_gee.py` queried Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated on 2026-11-28. This verifies provider access only, not data acceptance or scientific suitability.
7. [x] ICAR Telangana Kharif advisories and FAO-56 Table 12 are identified as background sources. Crop-stage calibration, local Kc values and soil-storage method inputs remain future gates; irrigation advice is deferred from this pilot.

### AOI-independent P1 work and current handoffs

- `T-P1-SH-001` — Environment/tooling configuration is implemented and passes local software checks; Member A/B manual review approval for the current branch is reported by the project owner on 2026-10-31.
- `T-P1-SH-002` — `CON-01`–`CON-09` schemas are implemented; Member A/B manual review approval for the current branch is reported by the project owner on 2026-10-31. No regional fields were added.
- `T-P1-SH-003` — Browser/API boundary specification is documented and checked against the current implementation; Member A/B manual review approval for the current branch is reported by the project owner on 2026-10-31.
- `T-P1-SC-001` — Synthetic fixture implementation and schema integration pass software validation; Member A/B manual review approval for the current branch is reported by the project owner on 2026-10-31. Fixtures remain software-test-only.
- `T-P1-SC-002` — Source-feasibility inventory is complete; Member A/B manual review approval for the current branch is reported by the project owner on 2026-10-31. Dataset suitability remains unapproved until evidence gates close.
- `T-P1-DE-002` — Member A's regional-source inventory is complete as desk research; Member A/B manual review approval for the current branch is reported by the project owner on 2026-10-31.
- `T-P1-DE-001` — GEE helper is implemented and mocked tests pass. Live verification is unblocked as a task but awaits Member A's authorized project, local package/authentication, and metadata probe.
- AOI-free satellite catalog discovery is implemented as a tested metadata utility; this does not complete Sentinel asset ingestion or AOI-specific work.

---

## 6. Next Recommended Action

Continue assigned P1/P2 software work in parallel under the owner authorization. Member A can complete the GEE setup/probe when the authorized project is configured. Real asset acquisition still needs provider access and reuse checks; scientific fitting/claims need accepted inputs and independent evaluation. Canal aggregation and irrigation advice remain deferred for this pilot.

---

## 7. Data-readiness checkpoint — 2026-10-24

- Added a source/licence register, AOI evidence recommendation, GEE access guide, proposed satellite/weather conventions, proposed team interface sketch, and a detailed work status. These documents do not record team approval, final AOI selection, or task/phase completion.
- A fresh authorized read-only retrieval completed for TGRAC crop layers 10–12 and I&CAD candidate command layers 9–10: all records returned without missing or malformed geometries (2,446 crop points; seven polygons in each I&CAD layer). Derived CSVs and source-preserving JSON are in Git-ignored `data/audits/tgrac/`.
- The fresh I&CAD overlap results reproduce the DS-09 leading candidate: SRSP Stage I 84/46/17 points (147 total). Layer 18 metadata confirms 1,131,404 cadastral polygons; the point-filtered join retrieved 10 parcels with 12 point matches, and the layer is not a command boundary.
- Alternative-data access: official ADeX linked dataset URL returned HTTP 404; DataSuds catalogue currently redirects to an IRD maintenance page. No actual file was acquired from these sources. A separate public Zindi challenge mirror was identified in the follow-up audit; see the new evidence below.
- Follow-up source check: FAIR Forward's linked ADeX ID `583e8f01-160e-4f51-bde5-31dc7f2a5887` returned 404. Its linked Zindi raw `train.csv` is now acquired to Git-ignored `data/audits/external/` (SHA-256 `92ab358eda4416a7510d174db4925c3599678905f4883a3dccfacb228157b989`) and fully counted: 7,888 rows, 20 columns, no nulls or duplicate FarmIDs, basic polygon-ring closure/length checks passed, and crop/category/season/district counts are in `docs/data_audit/crop_catalogue_and_labels.md`. Its CRS, polygon topology, label protocol, AOI overlap and pixel/date match remain open. FAIR Forward describes source data as CC BY 4.0; Zindi challenge rules permit challenge-data use/share under CC-BY-SA 4.0. Retain both provenance statements, attribute the challenge copy, and meet share-alike conditions. `Stressed` is not verified moisture stress.
- The data-readiness workbook was updated with the acquired Zindi audit, NWIC project record and remaining prerequisite actions. It has five rendered sheets and its formula-error scan found none; it marks unresolved items open.
- TGRAC's command-area monitoring page gives program-level boundary methods, but not layer-9/10-specific lineage/version. The downloaded NWIC Command_Area_GeoJSON contains 1,448 features, including 63 marked Telangana and a same-named `Sriramsagar Stage-I (Pochampad)` project feature. NWIC lists `area_ha=880,121.94`, versus TGRAC's `Ayacut_ha=433,249`; the figures are unreconciled. The GeoJSON has projected coordinate values but no declared CRS, so no overlay or AOI selection is made. Portal metadata says “Other (Open)” without specific licence text; authority, CRS and reuse remain open.
- DS-06/DS-07 source identification is now complete for planning: ICAR's Telangana Kharif agro-advisory and FAO-56 Table 12 are recorded in the crop-label inventory. The ICAR reference is not a pilot-specific Rabi calendar, and the FAO values are generic rather than locally calibrated; target-class and method review remain open.
- Software audit tests pass (8/8) and script byte-compilation passes. No Earth Engine account/project authentication was attempted.
- P1 status remains unchanged. AOI, reuse, source QA, team-review and independent moisture/advisory validation gates remain open.
- Rishav started the non-implementation research portion of the first satellite task (`T-P2-DE-002`): Sentinel-2 SR Harmonized scaling/resolution, SCL/QA60 coverage caveats and candidate index definitions are documented in `docs/PROCESSING_CONVENTIONS.md`, alongside Sentinel-1 source facts relevant to the next step. No collection was queried and no AOI-specific processing or implementation began. The `T-P1-SH-002` schema handoff and the documented P1/Gate 0/Gate 1, AOI/access/method prerequisites remain unsatisfied, so satellite build tasks remain gated.
- On the project owner's instruction to start Rishav's software build, added `T-P1-SC-001` synthetic raster/time-series fixture generators under `tests/fixtures/`. These are explicitly test-only and provide no real source IDs, AOI, CRS, observations, model outputs, or validation evidence. This 2026-10-24 note is superseded by the 2026-10-25 schema implementation checkpoint below.
- Rishav workstream status at the 2026-10-24 checkpoint: `T-P1-SC-002` source-inventory research was complete as a feasibility deliverable, pending Member A/C review; fixture implementation awaited schema validation. The later checkpoint below records the schema and test integration. `T-P2-DE-002`, `T-P2-DE-003`, `T-P2-DE-005`, `T-P2-SC-002` through `T-P2-SC-004`, and downstream `T-P4`/`T-P5` work remain gated on the AOI, provider access, accepted data handoffs, source suitability, and scientific method approvals described above.

## Scientific foundation checkpoint — 2026-10-29

- On branch `feat/T-P2-SC-002-scientific-foundation`, added a generic satellite-array assembler for the satellite portion of `CON-03`. It carries per-variable source metadata and irregular timestamps, checks timestamp ordering/window and spatial-array shape agreement, and turns non-finite cells into explicit missing values. It does not fetch, reproject, resample, composite, interpolate, or geospatially validate data.
- Hardened Sentinel-1 dB-to-linear conversion so values that overflow the float32 output representation are marked invalid instead of retaining a true validity flag beside an infinite/NaN derived feature.
- Software-only tests use explicitly synthetic fixtures. These checks verify implementation behavior only; they are not satellite observations, model validation, or scientific performance evidence.
- `T-P2-DE-005` is not fully accepted: it still depends on upstream real Sentinel-1/2 outputs, a verified AOI and provider/data terms, and approved orbit/grid/time conventions. `DS-04`/`DS-09` remain open; no classifier, trained output, or irrigation estimate is claimed.

## Next-stage research checkpoint — 2026-10-29

- Follow-up review of TGRAC's official command-area methodology documents that boundaries may come from project field-office maps, or be demarcated from crop patterns, terrain, satellite interpretation, and drainage when maps are unavailable. The official statement does not establish which path produced I&CAD service layers 9/10, their vintage/authority, validation record, or reuse terms. Updated `docs/DS09_AOI_AUDIT.md`; SRSP Stage I remains an unselected candidate.
- TGRAC describes its agricultural-condition monitoring as mandal-level seasonal monitoring using remote sensing and ancillary context, with ground-truth verification. It does not provide a demonstrated independent root-zone moisture target or irrigation recommendation outcome for this project.
- The next model tasks remain gated: classifier implementation requires an accepted complete CON-03 handoff and verified crop labels (`DS-04`); phenology also requires region-specific crop-calendar evidence (`DS-06`); stress remains downstream of both. No synthetic prediction path was introduced.

## Provider fallback and presentation checkpoint — 2026-10-29

- Generalized the existing metadata-only Sentinel-2 STAC search to allow a caller-selected compatible HTTPS catalog, and added Planetary Computer Sentinel-1 RTC metadata discovery. This is not asset retrieval or ingestion, and RTC products are not assumed interchangeable with the GRD numerical helper. Software tests use mocked STAC responses only.
- Official Planetary Computer documentation says its STAC API is public and most assets can be downloaded anonymously subject to throttling. Its current Sentinel-2 STAC collection record reports `license: proprietary` while linking Copernicus Sentinel terms; reconcile that metadata/terms and verify access capacity before relying on it for actual asset use. No Sentinel pixels were downloaded. ERA5-Land access remains separate and unresolved.
- Added `docs/GATE_REMEDIATION.md`, which maps the current AOI, label, provider, weather, calendar, soil, ownership, and downstream phase gates to evidence and closure actions. No external permission or source confirmation is inferred.
- The existing no-data foundation demo on `main` remains unchanged by this feature branch. It continues to demonstrate readiness, authorized local GeoJSON preview, and structural study-request validation only.
- Added a gated Random Forest software adapter and isolated `requirements-science.txt`; the presentation environment does not install these optional dependencies by default. The adapter enforces caller-declared label provenance and spatially separate train/validation/test blocks, persists trusted local artifacts, checks feature order, and labels maximum class probability as uncalibrated. Tests use synthetic fixtures only. No real labels or imagery were used, and no trained output or metric is available.

## 8. Schema implementation checkpoint — 2026-10-25

- Implemented Python dataclasses and JSON serialization/deserialization for the already-approved `CON-01`–`CON-09` contracts in `src/contracts/schemas.py`. The contract document was not amended and no regional fields were added.
- Added software validation coverage for all nine contracts and strict checks for dates/times, GeoJSON structure and coordinate ranges, units/metadata, ranges, null-with-reason cases, and provenance requirements.
- Updated the synthetic `CON-03` raster manifest to match the schema and added direct schema validation. Fixture values remain artificial software-test inputs only.
- Full test discovery passes: 26 tests; byte-compilation and `git diff --check` pass. This is software validation, not scientific validation. Member C review of `T-P1-SC-001` and reviewer handoff of `T-P1-SH-002` remain pending.
- P1 entry/exit gates and Gate 1 remain open. No pilot AOI, study period, production data access, accepted source/label handoffs, or scientific method approvals were established here. P2 production acquisition/modelling remains gated.

## 9. Rishav Sentinel-2 software checkpoint — 2026-10-25

- Added `src/data/sentinel2.py` with reusable NDVI/EVI raster calculations using the equations documented in `docs/API_CONTRACTS.md` and `docs/PROCESSING_CONVENTIONS.md`.
- The caller must pass reflectance-scaled B02/B04/B08 arrays and an explicit boolean validity mask. The helper does not infer scale, make cloud/shadow decisions, resample bands, download imagery, or impute invalid pixels; zero-denominator and non-finite inputs remain invalid (`NaN`).
- Added four software-only tests. Full discovery passes 30 tests; byte-compilation and `git diff --check` pass. Test arrays are artificial and are not scientific validation.
- This is a general numerical helper, not completion of `T-P2-DE-002`. AOI-specific ingestion, cloud masking, resampling, acquisition, and satellite feature handoff remain gated by the unresolved study area, period, provider access, and processing choices.

## 10. Member A source-inventory checkpoint — 2026-10-27

- Added `docs/data_audit/region_sources.md` for `T-P1-DE-002`, covering weather, administrative boundaries, soil, crop-calendar/advisory, and irrigation/command sources across the Telangana lead candidate and the initial Punjab/Tamil Nadu evidence-review regions.
- Recorded current official source documentation and access/reuse constraints, including IMD data access, ERA5-Land grid/attribution, Survey of India administrative boundaries, TNGIS sharing terms, Soil Health Card limitations, and unresolved TGRAC/NWIC command-boundary provenance/CRS/licensing.
- Inventory is a desk-research deliverable, not source acquisition, AOI approval, or scientific validation. Review by Members B and C remains pending; region-dependent acquisition and water-balance implementation remain gated.

See [`docs/WORK_STATUS.md`](WORK_STATUS.md), [`docs/AOI_DECISION.md`](AOI_DECISION.md), and [`docs/DATA_SOURCES_AND_LICENCES.md`](DATA_SOURCES_AND_LICENCES.md) for details. The AOI evidence and reuse blockers remain open.

## 11. Member A review checkpoint — 2026-10-28

- Refreshed the `T-P1-DE-002` candidate-region source inventory with official-source details on ERA5-Land daily-band semantics and known accumulated-variable issues, IMD data-supply conditions, SoI boundary product scale, Soil Health Card scope, TGRAC/NWIC command-source limitations, TNGIS terms, and Earth Engine project requirements.
- Member A reviewed `T-P1-SH-002`: no blocking mismatch was found between the implemented schemas and approved `CON-01`–`CON-09` meanings. This is not final handoff acceptance; Member B review and Member C acceptance remain pending. Schema checks do not validate source truth, topology, reuse rights or scientific methods.
- Member A reviewed Rishav's `T-P1-SC-002` crop/label feasibility inventory: no blocking omission for the research deliverable. Candidate labels and products remain unapproved for training or validation; provider terms/lineage, CRS/topology, AOI/time match and independent evaluation suitability remain open. Member C's technical review is recorded in the 2026-10-30 checkpoint below.
- GEE remains owner-preferred under `DEC-02`; delegated approval to proceed does not supply a registered project or account. No authentication was attempted. Preserve local-only credentials and defer `T-P1-DE-001` verification until the required project/account access is available.
- `T-P1-DE-002` is complete as a desk-research inventory and Member A review checkpoint only. At this checkpoint, Member B/C reviews, pilot AOI selection, boundary authority/reuse verification, study period and P1 gates remained open.

## 12. Owner-authorized foundation work — 2026-10-29

- The user authorized approval steps on behalf of all members and requested implementation plus verification. This is recorded as delegated authorization, not as direct member-side acceptance. No shared API contract was changed.
- Completed the previously open `T-P1-SH-001` tooling setup: pinned runtime/development dependencies, added pytest/Black/isort/Ruff configuration, and documented virtual environment setup in the README. The ignored `.venv` was installed successfully using Python 3.12; NumPy is pinned to 2.2.6 to retain Python 3.10 compatibility.
- Tightened the FastAPI study-area request so dates remain strings and a boolean cannot be coerced into `buffer_meters`. Added five API software checks covering readiness semantics, valid structural requests, invalid date order, unclosed rings, and strict numeric handling.
- Hardened browser-side GeoJSON intake: Polygon/MultiPolygon and single-feature FeatureCollection inputs are checked for closed rings, finite longitude/latitude bounds, and coordinate shape before preview. Multiple-feature collections are rejected because the UI does not silently combine unrelated geometries. Date intervals are checked before submission.
- Researched current Copernicus Data Space STAC documentation and implemented `src/data/copernicus_stac.py` as metadata-only Sentinel-2 L2A discovery. It validates CON-01 geometry/date inputs, enforces the exclusive end date locally, follows same-origin pagination only, supports the documented scene cloud-cover query, and does not download imagery or claim clear-pixel coverage. The official catalog currently documents the `/v1/` endpoint and `sentinel-2-l2a` collection. See [`docs/PROCESSING_CONVENTIONS.md`](PROCESSING_CONVENTIONS.md).
- Added five explicitly mocked STAC software tests. Full Python software discovery passes: 46 tests (plus 9 subtests); Ruff, isort, per-file Black checks, frontend `npm run build` (TypeScript and Vite production build), and `git diff --check` all pass. A local HTTP smoke test could not reach loopback sockets under the execution sandbox, so route behavior was verified by direct unit calls rather than a live browser/API session.
- Scope remains foundation/prototype work. No STAC query was made for a study AOI, no imagery was downloaded, and no scientific output or validation evidence was created. `T-P2-DE-002` is not complete; AOI, source QA, reuse, GEE account/access, cloud-mask method, and team review gates remain open.
- Member-side verification: not independently performed by other team members in this session. Automated software checks are reported separately and do not substitute for reviewer acceptance.

## 13. P2 Sentinel-1 source research continuation — 2026-10-29

- Continued the non-implementation research portion of `T-P2-DE-003` against the official Earth Engine Sentinel-1 guide and catalog. Documented the available acquisition metadata and the catalog's start/stop semantics for relative-orbit metadata in `docs/PROCESSING_CONVENTIONS.md`.
- No orbit/pass strategy, relative-orbit filter, speckle filter, AOI, or date range was selected. No Earth Engine query or scene acquisition was run. The existing pure-array backscatter and linear-power ratio helper remains software-only; this research does not complete Sentinel-1 ingestion.
- `T-P2-DE-003` production implementation remains gated on the verified AOI/period, P1 handoffs and Gate 0/Gate 1, provider project access, and reviewed processing choices. The user’s delegated member approval does not supply those missing inputs or source access.

## 14. Gate audit continuation — 2026-10-29

- `DEC-13`: canal aggregation is explicitly deferred from the first build under the user's delegated member approval. `DS-05` remains open only for a later canal phase; no TGRAC/NWIC geometry reuse is authorized by this scope decision.
- `DS-04`: official FAIR Forward documentation describes the source dataset as WRMS field visits and farmer surveys from 2022–2024 and lists CC BY 4.0; the Zindi challenge rules explicitly allow challenge-copy research/education use and sharing under CC-BY-SA 4.0. A 2025 paper using the source reports more than 10,608 source records and says its satellite-training selection retained 601 parcels after metadata-completeness, spatial-boundary-accuracy, and satellite-availability filters. This corroborates source context and shows filtering is material; it does not validate the separate 7,888-row mirror copy's individual labels or positional accuracy. Its WKT coordinate range looks geographically plausible for Telangana, but there is no declared CRS, so no CRS assignment or spatial match was made.
- Earth Engine access preflight found no repository `.env`, configured `GEE_PROJECT_ID`, local Earth Engine auth store, or `gcloud` executable. No authentication was attempted and no credentials were accessed. Provider access therefore remains unavailable in this environment.
- `DS-09` remains open: no boundary source with verified authority, vintage, CRS/topology and reuse terms was found. No final AOI or study interval was selected. These are external evidence/access blockers, not member-approval blockers, so the prior universal approval cannot clear them.

## 15. STAC pagination and catalog-access follow-up — 2026-10-29

- Fixed a pagination cycle check in `src/data/copernicus_stac.py`: STAC POST pages can reuse the `/search` URL while advancing through a body cursor, so cycle detection now keys on URL, method, and canonical request body. Added tests for advancing and repeated POST cursors.
- Improved failure reporting when the catalog endpoint returns non-JSON content. A live metadata-only request reached the endpoint but received HTTP 200 `text/html` with a gateway “Request Rejected” page; therefore this attempt produced no item count or catalog evidence. No imagery/assets were downloaded.
- AOI remains unselected. Nizam Sagar is a smaller candidate than SRSP Stage I, but its 40 intersecting labels are mostly Paddy (36) and do not establish a defensible multi-class crop model; the current gateway response also prevented a fresh scene-availability comparison. Do not replace the SRSP evidence ranking or claim either command verified based on this request.
- Software verification after these changes: full pytest suite, targeted Ruff/isort checks, and `git diff --check` pass. A repository-wide Ruff scan still reports two existing findings in `scripts/agrisense_tgrac_audit.py`, which is outside this task's ownership. Member-side review remains pending; automated checks are not member approval.

## 16. Dashboard demo foundation — 2026-10-29

- The user instructed that required approvals from the other members be considered complete for continued implementation. Record this as owner-reported delegated team authorization; no separate member review messages or signatures were collected in this session.
- The STAC/API feature branch was fast-forward merged into local `main` at `dc2b4be`. Demo-stage work is proceeding on `feat/T-P2-AP-002-demo-dashboard`.
- The dashboard now reads `/api/readiness` to distinguish implemented software helpers from connected source data. A local demo can preview an authorized user-provided GeoJSON and validate request structure. Quick-start instructions are in the README.
- Demo scope is software foundation only: no bundled synthetic geography, connected imagery/weather, crop classification, phenology, stress, or water-balance estimates. The map is a geometry preview, not a basemap or data layer. `DS-04`/`DS-09`, scientific method, source rights, provider access, and actual observation gates remain open; the user’s approval does not satisfy those evidence requirements.
- `T-P2-AP-002` is partially implemented to a demoable foundation level; interactive scientific layers and time-series charts await actual reviewed producer outputs. This is not scientific validation or production readiness.
- Added the Starlette-supported `httpx2` test-client dependency to the pinned development requirements after in-sandbox TestClient requests stalled on local socket restrictions. Outside the restricted sandbox, in-process checks confirmed `/`, `/api/readiness`, `/docs`, and structural study-area validation return 200, with acquisition explicitly not accepted. Full pytest and the frontend production build pass.

## 17. Demo hardening and repository verification — 2026-10-29

- Disabled unfinished Observations, Crop Insights, and Water Balance navigation; disabled map controls that have no backing map layer; and linked Help to the local API docs. The interface now distinguishes “software only,” “not implemented,” and API loading/offline states instead of implying these sources are connected.
- Added the pinned Starlette TestClient dependency required by the installed Starlette release; the dependency is test/development-only through `requirements.txt`.
- Resolved the two pre-existing repository Ruff findings in the TGRAC audit script: sorted its imports and removed an unused local identifier list. No audit logic or scientific output changed.
- Demo verification: the production frontend builds; `/`, `/api/readiness`, `/docs`, and the study-area structural-validation endpoint return HTTP 200 using an in-process client; validation explicitly returns `accepted_for_acquisition: false`. These checks are software verification only.
- The user directed that member approvals be considered complete; this remains recorded as owner-reported delegated authorization. No direct member-side verification artifacts were supplied. Real-data, AOI, licensing, scientific-validation, and operational-advice gates remain open.

## 18. Public Sentinel-1/2 extraction implementation — 2026-10-29

- Added `src/data/sentinel_stac_assets.py` and `scripts/acquire_sentinel2_aoi.py` for public Earth Search Sentinel-2 L2A searches and COG extraction from an explicitly supplied GeoJSON polygon. It selects the lowest scene-cloud-cover item (latest acquisition breaks ties), crops to the AOI window, applies the polygon pixel mask, and retains each source grid and scale/offset metadata. SCL stays at 20 m; B02/B04/B08 stay at 10 m. No resampling, index generation, or model output is included.
- Added `src/data/sentinel1_rtc.py` and `scripts/acquire_sentinel1_rtc_aoi.py` for Planetary Computer Sentinel-1 RTC STAC discovery, anonymous SAS signing, and VV/VH COG window extraction. It records orbit and pass metadata, retains native grid and values, and never stores the signed URL.
- Confirmed the public Earth Search catalog returns six Sentinel-2 products and the Planetary Computer catalog offers Sentinel-1 RTC with CC-BY-4.0. Actual real-data extraction succeeded: Sentinel-2 B02/B04/B08 at 10 m plus SCL at 20 m on 2023-02-17; Sentinel-1 RTC VV/VH at 10 m on 2023-02-20. The 10 m products each have 11,666 valid AOI pixels; the 20 m SCL has 2,924. The 10 m S1/S2 windows happened to share the exact EPSG:32644 transform and 113 × 108 dimensions; the pipeline does not assume future scene grids will match. Data and manifests are local under ignored `data/cache/`; no satellite raster is committed.
- The pilot remains unselected. SRSP Stage I is only the region used for a technical window, not an approved AOI. TGRAC/I&CAD boundary and field labels still need provider-confirmed lineage and reuse terms; ground-label dates and positional accuracy remain unresolved. `DS-09` and `DS-04` therefore stay open, as do scientific calibration and validation claims.
- Earth Search's Sentinel-2 STAC metadata calls the license `proprietary` but links to the Copernicus Sentinel legal notice, which permits lawful reuse and adaptation with attribution. This metadata inconsistency is documented in `docs/DS09_AOI_AUDIT.md`; generated manifests preserve the terms link and attribution.
- Planetary Computer Sentinel-1 RTC asset metadata omits a unit field, while Microsoft's AI4G guidance identifies gamma0 power. The raw values and gamma0-power interpretation are recorded; no dB features are generated. Amazon Earth Search Sentinel-1 GRD was not selected for raster processing because the live COG metadata lacked a georeferenced CRS. A reviewed provider/orbit/time-series method decision remains open for production.
- Verification completed: 66 Python tests pass; Ruff passes; isort and Black checks pass for the changed Python files; `git diff --check` is recorded after the final changes. Live public Sentinel-1/2 COG reads and manifests succeeded. These are software/acquisition checks, not scientific validation or member-side review. Team review is not independently recorded in this workspace.

## 19. Member C temporal analytics foundation — 2026-10-30

- Added a reusable temporal analytics view that accepts caller-supplied series and growth-stage transition metadata, plots each series on its own labeled scale, preserves missing observations as visual gaps, and exposes quality, time support, source references, and limitations.
- Added long-form CSV export with units, half-open interval, data status, quality state, missing-value reasons, stage method/version, provenance references, and limitations. Text fields are escaped and protected against spreadsheet formula interpretation while numeric values remain numeric.
- Added an explicit empty state because no reviewed temporal product endpoint or producer handoff is connected. The UI creates no sample observations or model estimates. Software tests use artificial values only and are labeled as software-test fixtures.
- Verification after installing the locked frontend dependencies: all 8 frontend software tests pass and the production TypeScript/Vite build succeeds. A clean temporary Windows/Python 3.11 environment installed both `requirements.txt` and the optional `requirements-science.txt`; all 66 Python tests, Ruff, and isort pass. The repository-local ignored `.venv` was not usable for the dependency upgrade because Windows denied replacement of an in-use package file; the clean verification environment avoided changing that environment.
- The component is a presentation foundation for `T-P2-AP-003`, not a completed data-connected chart/export handoff. Actual producer outputs, source QA, AOI, and scientific validation remain gated.

## 20. Member C review and handoff checkpoint — 2026-10-30

- Reviewed `T-P1-DE-002` against its source-inventory criteria. The report distinguishes administrative boundaries from command areas, weather grids from station observations, soil-fertility records from hydraulic parameters, and advisories from observed crop calendars. It documents coverage/support, access and reuse cautions, regional relevance, and unresolved evidence. No blocking omission was found for the desk-research deliverable; source, AOI, license, and scientific-readiness questions remain open.
- Reviewed `T-P1-SC-002` against its label-inventory criteria. The report records source identity, class counts/meaning, spatial and temporal limitations, provenance and license discrepancies, label independence concerns, and follow-up evidence needed. No blocking omission was found for a feasibility inventory. No candidate source is thereby approved as training or validation truth.
- These entries record Member C's technical review, not individual approvals by Members A/B. The project owner's delegated approval instruction is recorded separately and does not clear scientific evidence gates.
- `T-P2-AP-003` has a reusable, provenance-aware temporal chart/export component and tested empty state, but the accepted producer endpoint/handoff required for real-data integration does not exist in the current workspace. Assignment blockers now state this dependency explicitly. `T-P3-IN-001` cannot be completed until upstream P2 products and handoffs are available; P4/P5/P6 reviewer/coordinator work remains downstream of those products.
- No shared API contract or scientific decision was changed. No AOI, product data, model output, or validation claim was introduced.

## 21. Member A/B weather calculation foundation — 2026-10-30

- Implemented the pure daily FAO-56 Penman-Monteith ET0 kernel in `src/data/era5land.py` using explicit normalized inputs: temperature extrema, actual vapor pressure, net radiation, 2 m wind speed, atmospheric pressure, and optional soil heat flux. It does not query ERA5-Land, derive radiation, convert wind height, or create gridded products.
- Added software tests in `tests/data/test_era5land.py`. The FAO-56 Bangkok Example 17 reproduces 5.72 mm/day within rounding, and invalid inputs are rejected. These are numerical software checks, not regional weather evidence or scientific validation.
- Updated `T-P2-DE-004` to distinguish the completed calculation kernel from the still-open ERA5-Land acquisition and product handoff. Full acceptance remains gated on a selected AOI/time window and approved source-band, daily aggregation, and grid conventions.
- Verification: focused tests pass (7); Ruff lint, isort, Ruff formatting, byte-compilation, and `git diff --check` pass. The Black check did not return within 40 seconds in the temporary verification environment; its result remains unverified.

## 22. Regional profile specification — 2026-10-30

- Completed the documentation scope of `T-P1-SH-004` in `docs/ARCHITECTURE.md`: versioned profile identity/status, region and season scope, AOI/source references, crop support, grid/method/parameter provenance, immutable approved revisions, missing-input behavior, and product traceability.
- Added a compatibility review mapping the profile to `CON-01`–`CON-09`. No API contract was amended, no AOI or regional parameter was selected, and no data-use or scientific approval is implied.
- Updated `docs/TASK_ASSIGNMENTS.md` to record the completed specification and retain the unresolved AOI/values and future unanimous-contract-change requirements.

## 23. Browser/API boundary review — 2026-10-30

- Checked the `T-P1-SH-003` boundary specification against `src/api/main.py` and the browser implementation. The documented health, readiness, and structural AOI-validation routes align with the implementation; liveness is not treated as provider readiness, and validation does not claim acquisition or approval.
- Confirmed that the current browser distinguishes API loading/error and no-product empty states; the architecture defines data-quality as a separate product state for future producer-backed responses. Product endpoints remain future work until producer modules and accepted outputs exist.
- Recorded the user's delegated approval instruction as authorization to treat member approval steps as complete. This is not represented as individual review signatures. No API contract changed.

## 24. Member C continuation approval — 2026-10-30

- The project owner reports that all three members approved and gave a green light to continue and complete Member C's assigned work. This authorizes progress on Member C's work scope and delegated review steps; individual signatures or separate member approval artifacts are not stored in this repository.
- This approval does not supply upstream producer handoffs, provider credentials, AOI/source-use approval, scientific evidence, or validation results. Shared-contract amendments still require an explicit unanimous approval record for the specific proposed change.

## 25. Satellite stack software review — 2026-10-30

- Completed Member C's software-boundary review for `T-P2-DE-005`. The generic assembler carries source references, variable timestamps, masks, valid-data fractions, and declared common-grid metadata; its documented limits correctly state that it does not validate actual raster registration or perform reprojection/resampling.
- Focused verification passed: `tests/data/test_preprocessing.py` (3 tests and 3 subtests). This supports the software helper only. Full satellite handoff remains blocked on real Sentinel-1/2 outputs and approved AOI, CRS/grid, temporal, and orbit conventions.
- Updated downstream Member C task blockers to reflect the absent real inference/comparison outputs and P5 validation report; also corrected the P6 file-ownership path to match the selected React/FastAPI stack.

## 26. Owner approval reaffirmed — 2026-10-31

- The project owner reaffirmed approval for all current Member C work and authorized committing and pushing the reviewed changes on this feature branch. This is owner-reported authorization; no new shared contract or scientific decision was introduced.
- Upstream producer handoffs, provider credentials, AOI/source-use evidence, scientific validation, and formal guide approval remain separate project requirements.

## 27. Temporal product import integration — 2026-10-31

- Connected the temporal analytics page to a local JSON file import for producer-projected time-series views. Files are parsed and checked for interval dates, ordered UTC timestamps, units, quality, source references, missing-value reasons, and limitations before display.
- The file remains in browser memory; no upload, persistence, synthetic product data, or API product endpoint was added. Structural validation does not establish scientific correctness or data-use rights. CSV export remains available for a validated loaded view.
- Added `docs/USER_GUIDE.md` with the local run flow and expected temporal product fields, and linked it from the README.
- Enabled map zoom-in, zoom-out, and fit-to-boundary controls for a user-supplied AOI preview. This does not add a basemap or product layer.
- Verification: all 10 frontend tests pass; TypeScript/Vite production build succeeds; `git diff --check` passes. Real producer outputs and automated server-side integration remain unavailable.

## 28. Member approval and implementation review report — 2026-10-31

- The project owner reports that all three members approved proceeding with remaining work/reviews and that Members A and B manually reviewed the implementation branch. Member approval to proceed and the reported branch review are recorded as complete; the repository does not contain separate signatures or review artifacts.
- This approval closes member-approval-only waits for current work. It does not complete task handoffs or evidence gates. Gate 1 and production tasks remain open for AOI selection and boundary provenance/reuse, provider access, verified labels, source-aligned conventions, and scientific method/evaluation evidence.
- The implementation branch was fast-forwarded to `main` after software checks passed; the latest implementation is pushed to `origin/main`.
- Software checks pass for the current implementation: Python (73 tests, 12 subtests), frontend (12 tests and production build), Ruff, isort, and `git diff --check`. The frontend date filter now applies a half-open interval to chart records, stage transitions, and CSV export.
- Manual review approval clears the reported A/B code-review sign-offs for the implementation branch. Gate 1 remains open because its independent AOI/source-use, provider access, verified-label, and scientific-method prerequisites remain unresolved; P3 integration cannot run without the upstream product handoffs.

## 29. Member A GEE setup implementation — 2026-10-31

- Implemented `src/data/gee_auth.py` with explicit or `EE_PROJECT_ID` project selection and local SDK authentication; no credential paths or tokens are read from or written to source files.
- Added `scripts/verify_gee.py` to probe metadata access for Sentinel-1 GRD, Sentinel-2 SR Harmonized, and ERA5-Land Daily Aggregated, and mocked software tests for configuration/initialization behavior. This does not authenticate or establish live project access.
- Updated `docs/GEE_SETUP.md` to point at the implemented helper and script. `T-P1-DE-001` remains open for live setup/probe; Member C's source review is recorded in the 2026-11-26 checkpoint below. `T-P1-DE-002` source inventory remains complete as a desk-research handoff; reviewer approvals already recorded in the project checkpoint are not re-entered as new individual signatures.
- Member A's scientific decision approvals are not blanket-set by this implementation. In particular, no new ET0 source-band/daily-grid convention or soil-storage method is approved without the required Member B concurrence and source evidence. No AOI, scientific data product, or validation result was created.
- Verification attempt: `py -3.12 -m pytest tests/data/test_gee_auth.py -q` and Ruff could not start because the Windows Python launcher targets a Python 3.13 WindowsApps executable that returns Access Denied; `python`/`python3` are not on PATH. `git diff --check` completed without reported whitespace errors. The new tests remain unexecuted in this environment.

## 30. Current software review and remaining handoffs — 2026-11-26

- Reviewed `T-P1-DE-001`'s `src/data/gee_auth.py`, `scripts/verify_gee.py`, and mocked tests against the task and credential-handling requirements. The helper passes only the configured project ID to the SDK initializer; the probe checks metadata access for the three configured collections. No credentials are embedded or persisted. This review covers software behavior, not live authorization or provider access.
- The GEE helper's mocked tests pass within the full Python suite. Live `T-P1-DE-001` acceptance remains open until Member A configures an authorized Cloud project and local authentication and runs the metadata probe.
- Verified the repository: Python suite passes (76 tests and 12 subtests); frontend suite passes (12 tests); `npm run build` succeeds. Ruff and isort pass for `src/`, `tests/`, and `scripts/`; Black passes for the touched Python script. A Black check over the whole repository exceeded the available run window, so full-repository Black status remains unverified. No scientific data or performance claims were produced.
- Corrected dashboard and user-guide copy to state that the Jurala/Kharif 2021 pilot is documented but is not loaded as an active browser/API query. This avoids conflating the configured pilot with connected data.
- Member C's dashboard and temporal analytics software foundations are implemented. Their producer-backed acceptance, `T-P3-IN-001`, later acquisition/inference/validation tasks, and final demo packaging remain incomplete until upstream owners provide real data, reviewed handoffs, and validation evidence. Irrigation advice and canal aggregation remain deferred from this pilot.

## 31. Owner authorization reaffirmed and branch audit — 2026-11-26

- The project owner reports that all team members approved proceeding with the remaining work. This clears approval-only waits; it does not constitute individual signed review records or satisfy data-access, source-use, handoff, scientific-validation, or formal institutional requirements.
- Refreshed remote tracking with `git fetch --prune origin`. `origin` currently contains only `main`; all previously tracked remote feature branches have been removed upstream. Every local feature-branch tip is an ancestor of `main`, including the local temporal-analytics review commit. No unmerged branch work was found. Local branches remain available as historical references.
- At audit time the checkout was `main`, aligned with `origin/main`. The phenology/Sentinel and ETc software branches have since been reviewed, pushed, and integrated into `main`; real-data and scientific acceptance gates remain open.

## 32. Phenology software-only candidate extraction — 2026-11-26

- Added `src/models/phenology.py` for irregular vegetation-index series. It requires explicit window, polynomial order, local support, maximum gap, and slope-floor inputs; it segments missing/long-gap intervals and emits only generic vegetation-index peak and slope candidates.
- The utility does not fill gaps, assign crop stages, produce confidence values, or claim phenology accuracy. Synthetic tests verify feature behavior and input/gap handling only; no study observations were used.
- `T-P2-SC-003` remains incomplete pending source-backed crop-stage definitions, study data, and independent validation. Published crop phenology work uses locally optimized settings and reference observations; no such threshold transfer to Jurala is assumed. `T-P2-SC-004` stress validation remains deferred under `DEC-14`.
- The software prototype was developed and pushed on `feat/T-P2-SC-003-phenology-candidates` and is now integrated into `main`; task acceptance remains open pending evidence and validation.

## 33. Public Sentinel catalog screen and AOI loader repair — 2026-11-26

- Fixed `load_aoi_geometry` to accept a GeoJSON `FeatureCollection` only when it contains exactly one feature, matching the configured pilot file and avoiding silent geometry unions. Added regression coverage for the configured AOI and multi-feature rejection.
- Queried public catalogs for the configured Jurala AOI and the selected survey-date interval (2021-08-27 inclusive through 2021-10-22 exclusive). Earth Search returned 206 Sentinel-2 L2A item records across 22 distinct acquisition dates; 31 item records had scene-level cloud metadata below 30%. Planetary Computer returned four Sentinel-1 RTC items.
- The first Sentinel-2 AOI extraction attempt selected the least-cloudy matching granule but stopped at the full-coverage check: its B02 tile does not cover the whole command area. No raster outputs were written. Multi-granule handling and a common-grid decision are needed before acquiring an AOI-complete series.
- Catalog counts remain metadata only: records overlap across tiles/product versions, and scene-level cloud percentage does not establish pixel-level AOI coverage. No masks were inspected and no scientific feature suitability is inferred.
- Verification after the software changes: Python suite passes (89 tests and 12 subtests); Ruff, isort, Ruff formatting checks for touched files, and `git diff --check` pass. A targeted Black check did not complete in the execution window; Black status for the new files remains unverified.

## 34. Multi-tile extraction software path — 2026-11-26

- Added a one-date CLI that selects one least-cloudy product per MGRS tile and writes separate native-grid AOI clips. Partial clips are explicitly marked and the parent manifest states that total AOI coverage is not assessed and no mosaic is created.
- Earth Search's observed item IDs encode the tile in a strict, validated format; the selector falls back to this format only when the STAC tile property is absent, and rejects unrecognized provider IDs. Focused software tests pass (15 tests); Ruff, formatting, isort, and `git diff --check` pass.
- At this checkpoint no live multi-tile output had been completed; see the following checkpoint for owner-authorized acquisition results. Do not treat the software tests as satellite validation.
- `T-P2-DE-002` remained incomplete pending asset acquisition, per-pixel quality checks, AOI-area review, and a reviewed common-grid decision.

## 35. Authorized Sentinel-2 acquisition and coverage review — 2026-11-26

- The owner explicitly authorized sending the configured Jurala polygon to Earth Search. Metadata screening of the full Kharif 2021 date interval returned 206 Sentinel-2 item records overall; the explicit scene-level filter `eo:cloud_cover <= 30%` retained 31 records across seven dates. One least-cloudy item per intersecting tile was extracted for each date: 18 tile-date products across `43PGT`, `43PHT`, `43QGU`, `43QHU`, and `44PKC`.
- The 18 products contain B02/B04/B08 source bands at 10 m and SCL at 20 m: 72 assets, 280,456,458 bytes. Every asset was fully read with Rasterio; shapes and per-band valid-mask counts match its manifest. Files and manifests are in ignored `data/cache/jurala_sentinel2_2021_pilot/` and are not committed.
- A diagnostic union of congruent native 10 m masks (without resampling) found valid source-mask pixel-center coverage of the configured polygon of 0.83% (2021-09-18), 0.46% (2021-10-03), 0.16% (2021-10-08), 9.14% (2021-10-13), 8.93% (2021-10-18), and 46.31% (2021-10-20). The 2021-10-05 date was not combined because selected tiles span EPSG:32643 and EPSG:32644. These are spatial data-mask coverage diagnostics, not cloud-free coverage or a scientific quality score. They show that the retrieved date set does not provide complete AOI coverage.
- Pixel-level SCL review demonstrates why scene cloud metadata is insufficient: on 2021-10-13, tile `43PGT` had 6.09% scene cloud metadata, while 5,966 of 6,685 masked AOI SCL cells were code 10 (`THIN_CIRRUS`) under the 2021 ESA product specification. No SCL exclusion rule was applied and no vegetation indices were computed. See [ESA Sentinel-2 Product Specification Document, issue 14.6](https://sentinels.copernicus.eu/documents/247904/685211/Sentinel-2-Products-Specification-Document.pdf/fb1fc4dc-12ca-4674-8f78-b06efa871ab9).
- Area review found the configured polygon has a planar area of about 72,891 ha in EPSG:32643; the source feature also carries `source_Area=72,629.7` and `Ayacut_ha=42,405`. The distinction is not resolved by the historic report, which supports the ayacut figure, not the geometry's full area. Keep `DEC-14`'s owner-selected polygon intact, but withhold authoritative area claims and request source-owner/member review before a scientific handoff.
- `T-P2-DE-002` is still incomplete: only seven dates pass the product cloud metadata filter in the study window, total valid source-mask coverage is partial, one date mixes UTM zones, and no agreed analysis grid, cloud/SCL rule, resampling, temporal aggregation, or independent suitability review has been completed. Sentinel-1, weather, model evaluation, producer handoffs, and downstream integration remain open.

## 36. Parameter-driven crop-ET software kernel — 2026-11-26

- Added `src/models/water_balance.py` to compute `ETc = Kc × ET0` from caller-supplied interval inputs. It requires provenance for supplied coefficients and ET0, preserves compatible depth units, and reports missing Kc/ET0/precipitation fields with reasons.
- The kernel does not choose local coefficients, stage mappings, effective rainfall, soil storage, or a field water-balance method. Test values are explicitly synthetic software fixtures and do not constitute agronomic evidence.
- Verification passes at implementation checkpoint: focused ETc tests (6), full Python suite (82 tests and 12 subtests), Ruff, isort, and Ruff formatting. The change was developed and pushed on `feat/T-P2-SC-005-etc-kernel` and is now integrated into `main`; full task acceptance remains open pending source-backed inputs and method/handoff decisions.

## 37. Member A assembly/cache software scaffold — 2026-11-28

- Added `src/data/observation_assembly.py` for caller-prepared satellite and weather variables to be structurally assembled as `CON-03`, with declared common-grid consistency checks. It does not acquire, reproject, resample, or verify source georegistration.
- Added `src/data/cache.py` for atomic local NPZ storage of variables, masks, and the validated manifest without pickle. The output remains an unpopulated software scaffold until accepted producer inputs and common-grid/time conventions are available.
- Updated `docs/PROCESSING_CONVENTIONS.md` with official Earth Engine ERA5-Land daily aggregate timestamp and accumulated-band quality caveats. This documents source semantics but does not select the pilot's UTC/local-day convention, band mapping, or ET₀ calculation inputs; Member B review remains required.
- Python compile checks for the edited/new Member A modules completed, and the final `git diff --check` passed after removing trailing whitespace in the progress-plan update. No live data product or scientific result was generated.

## 38. Cache and dashboard regression fixes — 2026-12-29

- `T-P2-DE-006` checks each cached variable and boolean mask against its source timestamp count and the shared grid on both write and read. Invalid replacements leave the previous archive intact. The checks validate structure only and cannot verify geographic alignment.
- `T-P2-AP-003` computes chart bounds without passing entire arrays to JavaScript functions. Dense traces limit overlapping tooltip markers while keeping the full line, missing-data breaks and CSV samples.
- The fixes passed 107 Python tests and 12 subtests, 14 frontend tests including a synthetic 200,001-sample chart with a gap, and the production build. No field data or scientific methods changed.

## 39. Raster and time-series software review — 2026-12-29

- `T-P2-SC-002` now predicts in windows of at most 65,536 pixels. A synthetic software test on a 1,024 × 1,024 × 13 float32 array with a two-class stub measured 135.1 MiB before and 18.5 MiB after in peak allocations traced by Python during prediction. The measurement excludes the input array and does not measure process memory or scientific performance. Seeded synthetic Random Forest checks matched the previous IDs, probabilities, entropy and masks exactly.
- The exploratory loader uses the acquisition manifests, validates dates, grids, band order and nodata, and requires explicit label review attestation. A read-only comparison against `d299586` on the provisional Jurala cache preserved all 156 included rows, 13 feature columns and their values. No new fit, data acquisition or validation was performed on the pilot.
- `T-P2-DE-005` checks each shared source timeline once and keeps independent masks. `T-P2-SC-003` uses moving window boundaries on sorted dates with unchanged regression inputs and thresholds.
- Python passed 117 tests and 12 subtests. The dashboard passed 12 tests and the production build. Scientific review and the existing handoff gates remain open.

## 40. Satellite coverage software checkpoint — 2026-12-29

- On `rishav`, `T-P2-DE-005` adds `summarize_observation_coverage(stack, variable_name, footprint=...)`. Each source keeps its own acquisition timestamps. The helper returns valid pixel counts and fractions at each timestamp and a raster of valid observation counts. It includes zero-coverage dates and never interpolates.
- The default denominator is the full grid. An explicit boolean footprint restricts coverage to selected pixels. A count of -1 marks pixels outside that footprint, while zero marks selected pixels with no valid observations. Callers must check alignment of the footprint.
- The combined branch passed 125 Python tests, 15 subtests, 14 dashboard tests and the production build. Synthetic software checks cover independent sensor times, missing values, zero-coverage dates, footprint exclusions and metadata mismatches. The common grid, source suitability and real-data handoff remain under review.

## 41. Sentinel-1 mosaic issue identified — 2026-12-29

- Rishav Raj claimed the `T-P2-DE-003` masking fix in [the shared backlog](TASK_ASSIGNMENTS.md). The current `_mosaic_tiles` path in `scripts/acquire_jurala_s1_stack.py` uses an EPSG:4326 geometry directly against a projected grid.
- A read-only check used `config/study_area.geojson` and the grid metadata of `data/cache/satellite-handoff/sentinel1/products/2021-08-29.tif` (EPSG:32643). Rasterio's pixel-center mask selected zero cells with the original coordinates and 1,822,254 after transforming the geometry to the raster CRS. This checks the masking code only. It does not establish the validity of cached observations. No products were regenerated.

## 42. Sentinel-1 masking fix — 2026-12-29

- Rishav Raj pushed the `T-P2-DE-003` masking fix to [`fix/T-P2-DE-003-jurala-aoi-mask`](https://github.com/rishav1701/agrisense/commit/f9d53a39ff966e9fc0de624354943ec23055683f). Integration is pending. The script projects the EPSG:4326 boundary into the actual raster CRS, preserves the pixel-center inclusion rule and rejects a disjoint footprint before replacing a product. Both paths count `aoi_center_pixels` geometrically and `valid_pixels` from finite, positive, unmasked band 4 flags within that footprint.
- Temporary mosaics rebuilt from the four local tiles for each of the five dates in `data/cache/satellite-handoff/sentinel1/manifest.json` matched the grid and all four bands of the corresponding cached products at float32 precision. Each selected 1,822,254 pixel centers using `config/study_area.geojson`. No live acquisition or cache replacement occurred. This verifies software reproducibility only.
- The full run passed 130 Python tests and 15 subtests, including five new synthetic regression tests, plus 14 frontend tests and the production build. Rasterio emitted 21 pending-deprecation warnings. Ruff passed across source, scripts and tests. Black and isort passed on both changed Python files.
- **Integration update.** Commit `2ef518e` merged the masking fix into `integration/pilot`. The merged tree passed the same suites and build. The code remains outside `main` pending milestone review.

## 43. Sentinel-2 daily mosaics — 2026-12-29

- `T-P2-DE-002` is ready for review for the offline mosaic step on [the feature branch](https://github.com/rishav1701/agrisense/commit/c8138daefd456a2bdb183bdf26ba07d87f6f5a83). The builder uses only declared dates and four aligned quadrants per date. It preserves the source cloud screening, projects the boundary and distinguishes invalid observations inside the AOI from exterior nodata.
- A temporary rebuild used the 88 local tiles listed by `data/cache/satellite-handoff/sentinel2/manifest.json` and the boundary in `config/study_area.geojson`. All 22 dates matched the corresponding files under `sentinel2/products/` in CRS, affine transform, dimensions, nodata, band definitions, data types and every NDVI, EVI and validity value. Six dates had zero valid observations. Existing products were left untouched. Reproducibility does not establish the quality of the observations or the suitability of this grid.
- The feature branch passed 142 Python tests and 15 subtests, 14 frontend tests, the production build, Ruff, and Black and isort checks on the new files. Rasterio emitted 85 pending-deprecation warnings. Twelve synthetic tests cover metadata, alignment, masks, missing inputs, invalid flags and protection of existing outputs.
- **Integration update.** [Merge 46b8ee0](https://github.com/rishav1701/agrisense/commit/46b8ee03c8812492e2cadffd420efaf3cd262c81) brought the builder into `integration/pilot`. The merged tree passed the same test suites and production build. Milestone review for `main` remains open.

## 44. Seasonal cache integrity checks — 2026-12-29

- The offline checks for `T-P4-DE-006` are ready for review in [`84a92a7`](https://github.com/rishav1701/agrisense/commit/84a92a725a61d78b9a81d685db74b633035379b0). On that branch, run `python -m scripts.build_jurala_seasonal_manifest --check-only` to inspect the cache without writing an inventory. Omitting the flag replaces the provisional JSON only after the checks and serialization succeed.
- The read-only run compared all products under `data/cache/satellite-handoff/` with the three acquisition manifests and the configured boundary. It checked the 5 Sentinel-1, 22 Sentinel-2 and 57 ERA5-Land grids, dates and bands. Six Sentinel-2 dates had no valid pixels and the mean valid fraction across dates was 14.54%. All expected daily weather files were present. The ERA5-Land footprint contained five cell centers on its separate grid. No provider requests were made and the previous inventory checksum was unchanged.
- Coverage uses pixel centers within the projected boundary. Satellite support requires a positive validity flag and usable feature bands. Weather coverage counts cells with finite, unmasked values for every listed variable and records each variable's count separately. File consistency cannot establish field accuracy, independent validation or approval of the handoff.
- The branch passed 159 Python tests and 15 subtests, including 17 new synthetic cache tests, plus 14 frontend tests and the production build. Ruff passed, as did Black and isort on the changed files. The existing 85 Rasterio pending-deprecation warnings remain.
- **Integration update.** [Merge 65c7c77](https://github.com/rishav1701/agrisense/commit/65c7c7761c0bee234bf3fba8909c1c91332335ae) brought the seasonal checks into `integration/pilot`. The merged tree passed the same suites and production build. Scientific acceptance remains open.

## 45. Windowed satellite assembly — 2026-12-29

- Rishav Raj's [implementation 24414cc](https://github.com/rishav1701/agrisense/commit/24414ccdc2016a3fdb3241953e3313e599cd2357) for `T-P2-DE-005` is ready for review on `feat/T-P2-DE-005-windowed-satellite-stack`. Run `python -m scripts.build_jurala_satellite_stack` on that branch for a read-only summary. Adding `--cache-dir` with a new directory saves the stacks and an index after successful assembly.
- The local Jurala run covered 117 windows of up to 256 × 256 cells on the provisional 2,161 × 3,085 grid in EPSG:32643. The timestamps and all 59 valid-pixel counts matched `data/cache/satellite-handoff/CON03_jurala_kharif2021_provisional_manifest.json` across two optical variables on 22 dates and three radar variables on five dates. Six optical dates had no valid observations and remained in the arrays. A temporary cache round trip preserved the first window's values, masks and manifest.
- All 170 Python tests and 15 subtests passed, including 11 new synthetic checks. Pytest reported 159 Rasterio pending-deprecation warnings, including 74 from the new tests. Ruff, Black and isort checks passed, along with 14 frontend tests and the production build.
- These checks cover software behavior and consistency with the existing inventory. The common grid, time convention and suitability for crop mapping still need review. The builder performs no weather alignment, gap filling or inference.
- **Integration update.** [Merge 0c653e0](https://github.com/rishav1701/agrisense/commit/0c653e019483da5cedd36380f25c10dabfe9a654) brought the windowed satellite builder to `integration/pilot`. The merged tree passed the same tests, checks and production build.

## 46. ERA5-Land weather cache — 2026-12-29

- Rishav Raj's [implementation 1872af0](https://github.com/rishav1701/agrisense/commit/1872af005394a6a0c6e57b6223a011d1ad3834c2) for `T-P2-DE-006` is ready for review on `feat/T-P2-DE-006-weather-grid-cache`. Run `python -m scripts.build_jurala_weather_cache` there for a read-only summary. Use `--cache-dir` with a new directory to save the weather stack.
- A temporary export and reload preserved the source projection and downloaded transform. The 57 UTC timestamps, 10 variables' units, masks and all 570 daily band arrays matched the local `data/cache/satellite-handoff/era5land/` manifest and GeoTIFFs after conversion to the shared float32 format. Each variable had five valid cells per day on the 5 × 6 EPSG:4326 download grid. No days were missing. The original GeoTIFFs remain unchanged.
- All 179 Python tests and 15 subtests passed with 159 existing Rasterio pending-deprecation warnings. Nine new synthetic checks cover missing days, masks, registration, metadata, numeric overflow and safe publication. Ruff, Black, isort, 14 frontend tests and the production build passed.
- This verifies software consistency only. The source and downloaded grids differ. The cache preserves coarse weather support without satellite alignment, gap filling or ET0 calculation. The analysis grid, time convention and combined `CON-03` handoff still need review.
- **Integration update.** [Merge 33464a6](https://github.com/rishav1701/agrisense/commit/33464a62daf4b34b885b420a432353367b03fb8e) brought the weather cache into `integration/pilot`. The merged tree passed the same tests, checks and production build.

## 47. Offline Jurala observation handoff — 2026-12-29

- Rishav Raj's [implementation a2669f8](https://github.com/rishav1701/agrisense/commit/a2669f88202e958748f09a1458cac6801afeec48) covers the observation preparation stage of `T-P3-IN-001` on `feat/T-P3-IN-001-jurala-handoff`. Run `python -m scripts.prepare_jurala_handoff` on that branch to compare the satellite windows and weather stack against a freshly computed inventory. Add `--cache-dir` with a new destination to save both caches, the inventory and a coverage summary together.
- The read-only run left the previous inventory checksum unchanged. The local season contained 5 Sentinel-1 dates, 22 Sentinel-2 dates and 57 ERA5-Land days. Six optical dates had zero usable pixels. No weather dates were missing. A temporary export and reload covered every satellite grid cell exactly once across 117 windows. Mask counts matched for 59 satellite and 570 weather variable-date combinations.
- All 190 Python tests and 15 subtests passed, including 11 new synthetic integration checks. Pytest reported 185 Rasterio pending-deprecation warnings. Ruff, Black, isort, 14 frontend tests and the production build passed.
- This stage verifies consistency of the local observations. Weather remains on its downloaded 5 × 6 grid, separate from the 2,161 × 3,085 satellite grid. Scientific review of the grid and time conventions, accepted model inputs, inference and dashboard delivery remain outstanding.
- **Integration update.** [Merge e14a5b6](https://github.com/rishav1701/agrisense/commit/e14a5b64319cec3e10be4f791f9d7a63eab09828) brought offline observation preparation to `integration/pilot`. The merged tree passed the same tests, checks and production build.

## 48. Spatial holdout evaluation software — 2026-12-29

- Rishav Raj's [implementation 42891d1](https://github.com/rishav1701/agrisense/commit/42891d1620676b34116393e962d3b6763f5c7043) for `T-P5-SC-007` is ready for review on `feat/T-P5-SC-007-spatial-holdout-metrics`. It computes the confusion matrix, overall accuracy, unweighted Cohen's kappa, macro F1 and per-class F1 for a single verified spatial fold. It uses existing `CON-04` records and preserves the original classification result.
- All 217 Python tests and 15 subtests passed with 185 existing Rasterio pending-deprecation warnings. The 27 new synthetic checks include hand calculations, comparisons with scikit-learn and rejection of overlapping sources or development groups, duplicate samples, nodata and missing class support. Ruff, Black, isort, 14 frontend tests and the production build passed.
- The pilot retains its insufficient-evidence status. No real samples were scored. The software checks declared identifiers and requires a caller attestation. Reviewers still need to establish independent provenance, geographic separation, adequate class support and an accepted model handoff before scientific evaluation. Cross-season and cross-region transfer remain unevaluated.
- Independent review of the scoring and sample eligibility rules is pending. The metrics code remains on its feature branch while work proceeds on the separate `T-P2-AP-003` satellite export.

## 49. Local satellite time series for the dashboard — 2026-12-29

- Rishav Raj's [implementation 573091a](https://github.com/rishav1701/agrisense/commit/573091a0f3e74f1326b64140f1edc98238885dba) for `T-P2-AP-003` is ready for review on `feat/T-P2-AP-003-satellite-temporal-export`. The command reads one indexed satellite window and writes a new JSON view for the existing temporal importer. The branch's user guide describes the local workflow.
- A software check used the center of the provisional Jurala grid at row 1080 and column 1542, indexed from zero. All 59 variable-date entries matched the daily GeoTIFF values or masks. Each radar series retained five valid dates. Each optical series retained two valid dates and 20 explicit gaps. The dashboard parser, chart model and CSV serializer handled the view, including all 59 CSV records. A repeat export produced identical JSON. Generated data stayed local.
- All 208 Python tests on this branch and 15 subtests passed, including 18 new synthetic checks. Pytest reported 255 Rasterio pending-deprecation warnings. Ruff, Black, isort, 14 frontend tests and the production build passed. The 27 spatial evaluation tests remain on the separate metrics branch.
- The view shows one provisional cell. Midnight UTC marks a mosaic date only. No field aggregation, interpolation, crop inference, stage estimation or live API integration was performed.
- **Integration update.** [Merge b1bfa02](https://github.com/rishav1701/agrisense/commit/b1bfa0257587fbf14116f63cbff4c4650b1f6f62) brought the local satellite exporter to `integration/pilot`. The merged tree passed the same test suites, checks and production build.

## 50. Georeferenced classifier export — 2026-12-29

- Rishav Raj's [implementation bd22e40](https://github.com/rishav1701/agrisense/commit/bd22e4087f2ed565081112cd468eaac9fc478f89) for `T-P2-SC-002` is ready for review on `feat/T-P2-SC-002-classification-geotiff`. It uses the existing classifier and writes an estimated class GeoTIFF, a separate maximum probability and entropy GeoTIFF, the input observation manifest and a `CON-04` result with null evaluation metrics. The shared schemas and classifier method are unchanged.
- Synthetic round trips checked CRS, affine transform, nodata masks, valid class zero, uncertainty values, training provenance and split metadata. Reloading a saved scikit-learn Random Forest reproduced all three bands and masks. Failure tests checked invalid inputs, no-overwrite behavior and cleanup after an interrupted export.
- All 221 Python tests on this branch and 15 subtests passed, including 13 new software checks. Pytest reported 255 existing Rasterio pending-deprecation warnings. Ruff, Black, isort, 14 frontend tests and the production build passed.
- No pilot inference or scientific evaluation was run. The caller must provide correctly registered features. Maximum class probability remains uncalibrated. The independent review of the separate spatial metrics branch is still pending.
- **Integration update.** [Merge 5925529](https://github.com/rishav1701/agrisense/commit/59255290c2406d925384b9141ab40fa3b5e16a37) brought the georeferenced classifier export into `integration/pilot`. The merged tree passed the same test suites, checks and production build.

## 51. Clean-clone dashboard verification — 2026-12-29

- Rishav Raj's [implementation f527e95](https://github.com/rishav1701/agrisense/commit/f527e95ab9b5a29f1093c1b93206b688f849f6c5) for `T-P6-AP-004` is ready for review on `feat/T-P6-AP-004-dashboard-smoke-test`. The user guide now includes Python setup and the command `python -m scripts.check_dashboard` to run after the frontend build.
- A fresh local Windows clone of that commit had no `.venv`, `frontend/node_modules`, `frontend/dist` or `data/cache`. A new Python 3.12.14 environment installed `requirements-app.txt` and passed `pip check`. With Node.js 22.19.0 and npm 10.9.3, a clean install and production build succeeded. The temporary checkout was removed after verification.
- The loopback server returned the dashboard HTML, JavaScript and CSS with the expected content types. The health check passed and readiness reported `foundation`. A synthetic study-area request passed structural validation with acquisition disabled. An empty interval returned HTTP 422. This checks HTTP delivery. Browser rendering and interaction, scientific validation and final demonstration packaging remain separate.
- The project environment passed 232 Python tests and 15 subtests, including 11 new smoke-test checks. Pytest reported 255 existing Rasterio pending-deprecation warnings. Ruff, Black, isort, 14 frontend tests and the production build passed.
- **Integration update.** [Merge abf14b7](https://github.com/rishav1701/agrisense/commit/abf14b70081ce595f4a21c21e5771cd070d335fa) brought the clean-clone smoke test into `integration/pilot`. The merged tree passed the same checks, tests and production build.

## 52. Dashboard browser checks and mobile layout — 2026-12-29

- Rishav Raj's [Playwright suite](https://github.com/rishav1701/agrisense/commit/7fe8369afc0b93b5f462f0d0414931e6f4d1fd39) and [responsive layout fix](https://github.com/rishav1701/agrisense/commit/fd4a186ce52c35a428cb2fe37e96c8ff6d20d3a5) for `T-P6-AP-004` are ready for review on `feat/T-P6-AP-004-dashboard-browser-tests`. Run `npm.cmd --prefix frontend run test:browser` after following the browser setup in that branch's user guide.
- Four workflows passed at desktop and emulated mobile sizes in each of headless Edge and Chrome. They covered synthetic boundary upload and zoom, local API validation, temporal imports, date filtering, CSV downloads, recovery after invalid inputs and long identifiers. The narrow-screen test reproduced 762 pixels of content at a 320-pixel viewport. Wrapping the filename, series heading and limitations eliminated the horizontal page overflow.
- All 232 Python tests, 15 subtests and 14 frontend unit tests passed. The production build and lint checks passed. The existing 255 Rasterio pending-deprecation warnings remain. The browser tests used synthetic software fixtures. Physical mobile devices and scientific products were outside this check.

## 53. Weather dashboard export and ET₀ input checks

- On `feat/T-P2-AP-003-weather-dashboard-T-P2-DE-004-et0-checks`, the [weather preview and audit commands](USER_GUIDE.md#preview-weather-and-check-et₀-inputs) read the existing weather cache offline. The changes are local to the feature branch.
- `T-P2-AP-003` exports one in-area weather cell to the dashboard importer. The charts and CSV share the selected variable and date range. They preserve source timestamps, explicit gaps, quality warnings, display conversions and coarse-grid limitations.
- `T-P2-DE-004` checks the raw candidate bands across all in-area cells. It separates missing days, masked values, inconsistent temperatures, non-finite values and suspect accumulations. Mean temperature and precipitation flags are reported separately. No ET₀ method or shared contract changed.
- Software verification passed 68 targeted Python tests and 14 frontend unit tests, the production build, Ruff, Black and isort. The Python run emitted 101 warnings. The weather integration used labelled synthetic fixtures, including an export through the dashboard parser, date and variable filters, chart model and CSV serializer. The real Jurala cache was unavailable locally. Scientific review, derivation of normalized ET₀ inputs and validation remain open.

## 54. Dashboard readiness-state hardening (historical branch, integrated 2026-12-30) — 2026-11-28

- Hardened the browser's readiness handling: the UI now distinguishes loading, API-offline, readiness-unavailable, and reported software-capability states. A failed or malformed readiness response no longer leaves source rows displaying "Checking API" indefinitely.
- This changes only application status presentation. It does not imply that providers or observations are connected, and producer-backed map/chart integration remains dependent on compatible producer handoffs.
- Original branch verification (2026-11-28): Python suite passes (101 tests and 12 subtests); frontend suite passes (12 tests); TypeScript/Vite production build succeeds; Ruff and `git diff --check` pass.

## 55. Earlier weather acquisition work integrated — 2026-12-30

- Preserved the December 13 branch's native-grid ERA5-Land JSON acquisition helper and mocked tests, GEE guide, and source daily-aggregation clarification. The optional JSON path is separate from the existing GeoTIFF-based offline handoff, and no live acquisition or ET0 computation was run for this merge.
- The older milestone/ownership wording is superseded by DEC-15 and the more recent checkpoints, retained in Git history. No later status or governance rules were reverted.

## 56. Consolidated branch verification — 2026-12-30

- Pulled the current pilot integration and combined the four diverged feature heads (spatial holdout metrics, desktop/mobile dashboard tests, readiness-state hardening, and earlier raw native-grid weather export). Retained DEC-15 and current checkpoints when resolving obsolete documentation conflicts. No feature branch, committed history, or source cache was removed. The old weather acquisition path received mocked software checks only.
- Windows verification: 278 Python tests and 15 subtests passed (260 pending-deprecation warnings, mostly Rasterio/Affine); the successful rerun used a fresh ignored project-local pytest temporary directory after default temporary-directory setup errors. All 14 frontend unit tests, the production build, and 10 Chromium/Edge desktop/mobile browser checks passed, including a new malformed-readiness/recovery regression. Ruff, pip check, Git diff checks, and the loopback dashboard/API smoke test passed. No live provider request was performed.
- Rebuilt a separate ignored weather cache from the existing 57 daily ERA5-Land products without acquiring or changing source data. Offline ET0 input audit: 285 expected cell-days, 285 unflagged candidate cell-days, zero absent, candidate-flagged or context-flagged cell-days, missing UTC days or missing bands. This checks candidate inputs at their coarse source grid; no ET0, crop accuracy, phenology, moisture stress, water balance or irrigation advice was computed or validated. Grid/time convention and independent labels remain open.
