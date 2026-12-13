# AgriSense Milestone Roadmap (P0–P6)

> **P0 Status: COMPLETE — approved by the three-member team per project-owner confirmation (2026-10-23); guide sign-off waived by the project owner for the P0 baseline. Current milestone progress and blockers are recorded in [project status](STATUS.md).**

> **Scope direction:** India-first multi-region design and evidence-led first-pilot review approved by the project owner (2026-10-23; `DEC-10`, `DEC-14`). On 2026-10-31, the owner directed Priyadarshini Jurala/Kharif 2021 as a bounded crop-mapping feasibility pilot. Irrigation advice is deferred; independent performance claims and production scientific outputs remain gated by adequate data and validation. Deliverable completion does not close a phase gate.
> **Academic Context:** BACSE291 — Innovative Design Project, VIT Vellore (Fall Semester 2026).
> **Shared delivery** — Use the [milestone work breakdown](TASK_ASSIGNMENTS.md) and pick deliverables whose inputs are ready.
> **Mandatory Rule:** Do not advance between phases without formal gate approval recorded in `docs/STATUS.md`.

---

## 1. Roadmap Overview

**Progress policy:** Task completion, workstream readiness, and phase completion are distinct. Per the project owner's 2026-10-31 authorization, software-only P2 implementation and independent work may proceed in parallel where task inputs are satisfied, including with clearly labelled synthetic fixtures. Real-data acquisition, scientific fitting, external releases, and claims still require their evidence/access prerequisites and documented handoffs. A phase is complete only when all phase deliverables and its formal exit gate are satisfied and recorded.

```
┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐     ┌───────┐
│  P0   │ ──► │  P1   │ ──► │  P2   │ ──► │  P3   │ ──► │  P4   │ ──► │  P5   │ ──► │  P6   │
└───────┘     └───────┘     └───────┘     └───────┘     └───────┘     └───────┘     └───────┘
Planning &    Repo Setup    Independent   Integration   Real-Data     Scientific    Demo, Doc
Architecture  & Contracts   Development   & Contracts   End-to-End    Validation    & Review
```

---

## Phase P0: Requirements, Architecture, Risks, and Planning

### Objectives
1. Extract and reconcile all scientific and software requirements from reference materials (`IDP_Review_1_AgriSense (1).pdf` and `mava.pdf`).
2. Establish system architecture, module boundaries, and inter-module contracts.
3. Define milestone deliverables, dependencies, and review requirements.
4. Document scientific uncertainties, dataset requirements, and collaboration workflows.

### Deliverables
- `AGENTS.md`: Agent behavior rules and scientific integrity constraints.
- `README.md`: Project summary, phase status, navigation.
- `docs/PROJECT_OVERVIEW.md`: Grounded problem statement, objectives (O1–O3), features (F1–F8), gaps (G1–G5).
- `docs/ARCHITECTURE.md`: Scientific backend and responsive browser dashboard architecture, tradeoffs, and DEC-01 approval record.
- `docs/EXECUTION_PLAN.md`: Complete phased roadmap (P0–P6).
- `docs/TASK_ASSIGNMENTS.md`: Deliverables and acceptance criteria by milestone.
- `docs/DATA_REQUIREMENTS.md`: Dataset inventory (S1, S2, ERA5-Land, ground-truth, canal vectors).
- `docs/API_CONTRACTS.md`: Formal data models and schemas (CON-01 to CON-09).
- `docs/TEAM_WORKFLOW.md`: Git branching, PR review, and dispute protocol.
- `docs/DECISIONS.md`: Initial architectural decision records (ADRs).
- `docs/STATUS.md`: Initial checkpoint and blocker inventory.
- `docs/references/README.md`: Documentation of external PDF sources.
- `docs/risks/SCIENTIFIC_RISKS.md`: Comprehensive risk register (RISK-01 to RISK-17).
- `.gitignore` and `.env.example`.

### Review

All three human team members. The project owner waived guide sign-off for the P0 baseline.

### Dependencies
- Access to reference documents and repository setup.

### Acceptance Criteria
- All required Phase 0 documents are present; audit remediation updated their cross-references and recorded unresolved decisions and blockers.
- No application or scientific code has been implemented.
- Neither reference PDF is committed to the Git repository.
- Decision records distinguish reported member approval to proceed from decisions and evidence-dependent parameters that remain open.

### P1 Entry Gate Conditions (Preventing Progression from P0 to P1)
- The Phase 0 baseline is approved by all three members per the project owner’s confirmation; guide sign-off is waived by the project owner for this baseline.
- The API contract amendment has unanimous approval from all three members (2026-10-23).
- The project owner reports all-member approval to proceed with remaining work and reviews (2026-10-31), and explicitly authorized continuation of in-scope work. The bounded Jurala/Kharif 2021 pilot is selected; class scope is limited by available labels. GEE access, source reuse limits, and independent validation remain evidence prerequisites for live acquisition/scientific claims, not approval prerequisites for software-only implementation.

---

## Phase P1: Repository Foundation, Shared Contracts, Environments, and Quality Gates

Independent foundation tasks may start when their own inputs are satisfied; pilot AOI and data prerequisites gate AOI-specific acquisition and scientific modelling, not environment setup. Add `T-P1-SH-004` to specify regional profile/provenance handling. Any shared-contract changes still require unanimous approval.

### Objectives
1. Configure local virtual environments, Python dependency definitions (`requirements.txt`), and developer linting/formatting hooks (`black`, `ruff`, `isort`, `pytest`); frontend tooling follows the owner-selected DEC-01 stack. This Python setup may begin independently of pilot AOI selection.
2. Implement contract schemas in Python (`src/contracts/schemas.py`) using Pydantic or dataclasses to enforce inter-module interfaces.
3. Establish directory structure and mock data fixtures for unit and interface testing.
4. Set up GEE project credentials and verify cloud connectivity.

### Deliverables
- `requirements.txt` with pinned stable dependencies.
- `pyproject.toml` or configuration files for `black`, `ruff`, and `isort`.
- Provisional directory skeleton for approved backend/scientific modules and tests; frontend/API directories follow DEC-01.
- Python implementation of data contracts in `src/contracts/schemas.py`.
- Reviewed browser/API boundary specification (`T-P1-SH-003`) under DEC-01.
- Mock fixture generator in `tests/fixtures/` producing synthetic data adhering strictly to `CON-01` through `CON-09`.
- Verified GEE connection script (`scripts/verify_gee.py`).

### P1 deliverable dependencies
1. `T-P1-SH-001` environment/tooling.
2. `T-P1-SH-002` schemas, with the required shared schema review.
3. `T-P1-SH-003` browser/API boundary under owner-selected DEC-01 and reported all-member approval to proceed.
4. `T-P1-DE-001` GEE setup.
5. `T-P1-SC-001` explicitly synthetic software fixtures.
6. `T-P1-SH-004` regional profile/provenance specification after shared schemas are accepted.
7. The team can independently complete `T-P1-DE-002` and `T-P1-SC-002` source inventories in separate source-inventory files; these inform but do not finalize AOIs or prove label suitability.

The handoff order remains sequential within each dependent data workstream. Owner authorization allows independent software-only P2 implementation to proceed before formal P1 closure where inputs are satisfied. No live provider query or scientific result is authorized by synthetic tests.

### Review

All members must review and sign off on `src/contracts/schemas.py`.

### Dependencies
- Approval of Phase P0 deliverables.

### Testing and Validation Requirements
- CI / test command `pytest tests/` runs and validates mock data against Pydantic contract schemas.
- Linting checks (`ruff check .`, `black --check .`) pass with zero errors.
- Test fixtures verified as purely synthetic (no fabricated scientific data).

### Definition of Done
- Complete repository scaffold exists.
- All three members can successfully clone, install requirements, and execute `pytest` locally.
- GEE authentication verified for members executing data pipelines.

### Gate Conditions (Preventing Progression to P2)
- Any member cannot run the agreed software checks.
- Required P1 task handoffs and evidence prerequisites remain incomplete; owner-reported member approval does not substitute for missing artifacts.
- Shared contracts have not been unanimously approved.
- All-member approval to proceed with DEC-01 and remaining implementation is reported by the project owner (2026-10-31). This does not supply missing environment access or complete downstream handoffs. Guide sign-off is unavailable per project-owner statement and is not recorded as obtained.
- The bounded Jurala pilot is selected; broader AOIs and multiclass targets remain unsupported.
- Ground-label suitability is restricted to feasibility. Irrigation advice and canal aggregation are deferred; software work may continue, but synthetic fixtures cannot support scientific performance claims.

---

## Phase P2: Module Implementation and Handoffs

### Objectives
1. Implement modules against the approved interfaces. Independent software work can proceed in parallel when inputs are ready.
2. Review the Sentinel-1/2 and weather packages before accepting the merged `CON-03` data stack.
3. Use accepted observations and suitable labels for the crop-mapping workflow. Follow the documented scientific prerequisites for additional products.
4. Connect the API and dashboard to accepted producer outputs under the approved browser/API boundary.

### Deliverables

- Sentinel-1/2 and satellite time-series package (`T-P2-DE-002`, `T-P2-DE-003`, `T-P2-DE-005`).
- ERA5-Land products and complete observation assembly (`T-P2-DE-004`, `T-P2-DE-006`).
- Classifier, phenology and stress modules (`T-P2-SC-002`–`T-P2-SC-004`), subject to scope and scientific prerequisites.
- Water balance and canal summaries (`T-P2-SC-005`, `T-P2-AP-001`) when the relevant scope, methods, and data are approved.
- Responsive dashboard, temporal charts, and exports (`T-P2-AP-002`, `T-P2-AP-003`), with producer-backed functionality after reviewed handoffs.

### Dependencies
- Successful completion of Phase P1, required upstream handoffs, and frozen `src/contracts/schemas.py`; DEC-01 approval to proceed is reported complete.

### Testing and Validation Requirements
- Every non-trivial module needs unit tests for its defined behavior; software coverage is not scientific validation.
- No cross-module imports during P2 except through `src/contracts/schemas.py`. No downstream stage begins before its named inputs are handed off and reviewed.
- Offline software tests should not require live GEE/network access; data acquisition checks are separate smoke tests.

### Definition of Done
- Each deliverable passes its defined acceptance criteria and tests, with review recorded. Deliverable completion does not complete a phase.
- Each module consumes and produces valid contract objects.

### Gate Conditions (Preventing Progression to P3)
- Every required P2 task and sequential handoff has met its acceptance criteria and is reviewed.
- Unit tests failing on any individual workstream.
- Unapproved alterations made to shared contract files.
- Persistent blocker on ground-truth label acquisition or study area definition.

---

## Phase P3: Integration and Contract Verification

### Objectives
1. Connect module outputs to downstream module inputs on feature integration branches.
2. Verify that accepted observation outputs feed the scientific models.
3. Verify that accepted scientific outputs feed the Python API, responsive dashboard, and any in-scope spatial summaries.
4. Resolve edge cases, coordinate transformations, missing pixel handling, and NaN propagation.

### Deliverables
- Integration test suite in `tests/integration/` validating end-to-end data pipelines on sample AOIs.
- Integrated `src/` modules functioning together on local runtime.
- Working prototype dashboard displaying sample/cached pipeline runs.
- Integration verification report in `docs/STATUS.md`.

### Review

Full team joint review.

### Dependencies
- Acceptance of the P2 deliverables required by the approved pilot scope.

### Testing and Validation Requirements
- End-to-end pipeline execution from permitted cached inputs to the approved pilot dashboard outputs. Verify additional products when they are in scope.
- Contract validation on every inter-module data exchange.
- Zero silent failure or uncaught NaN / divide-by-zero errors in scientific calculations.

### Definition of Done
- All individual workstreams merged into `main` via approved PRs.
- `pytest tests/integration/` passes consistently across all three member environments.

### Gate Conditions (Preventing Progression to P4)
- Schema mismatch between module interfaces.
- Memory overflow or timeout when processing multi-temporal sample tiles.

---

## Phase P4: Real-Data End-to-End Processing

### Objectives
1. Execute the integrated pipeline on actual satellite and weather observations for the designated study area.
2. Ingest real Sentinel-1, Sentinel-2, and ERA5-Land observations across an active crop season.
3. Execute Random Forest classification and generate a map on the approved analysis grid, documenting effective sensor resolution and validation limits.
4. Execute temporal phenology extraction, candidate stage-aware indicator analysis, and FAO-56 ETc / water-balance estimates under the approved method.
5. Ingest official or digitized canal boundaries if available and produce zonal summaries of estimated depth; report area-derived volume only with explicit assumptions, never as an unsupported gate-release prescription.

### Deliverables
- Preprocessed real-data composites stored in local cache or GEE assets.
- Real-data crop classification map GeoTIFF with analysis-grid spacing and effective-resolution caveats.
- Multi-temporal phenological inflection rasters and growth stage classifications.
- Candidate vegetation/stress indicator maps with quality states and documented senescence handling.
- Canal-boundary summaries of estimated depth (mm) and, if approved and supported, area-derived volume with assumptions; no gate-release prescription.
- Responsive browser dashboard displaying available observations, estimates, candidate indicators, and their limitations; production views remain gated by upstream products and evidence.

### Review

All members.

### Dependencies
- Confirmed study area boundary (`config/study_area.geojson`).
- Confirmed ground-truth training set for target crops.
- A sourced and accepted command boundary for any future canal aggregation (`DEC-13`).

### Testing and Validation Requirements
- Verification of spatial alignment (CRS, pixel grid, bounds) across S1, S2, and ERA5-Land.
- Verification that cloud masking correctly flags invalid optical pixels.
- Verification of available Sentinel-1 acquisitions and quality flags across the study interval; report SAR gaps separately from optical cloud gaps.

### Definition of Done
- Complete end-to-end pipeline run executed without crashes on real seasonal data.
- Outputs rendered in the approved browser dashboard with functional map layer toggling and clear data-quality states.

### Gate Conditions (Preventing Progression to P5)
- Complete failure of GEE export quotas or inability to acquire imagery for target season.
- Inability to acquire ground-truth training data (triggering RISK-01 mitigation protocols).

---

## Phase P5: Scientific Validation, Uncertainty Analysis, and Evaluation

### Objectives
1. Rigorously evaluate model outputs against empirical ground data and scientific benchmarks.
2. Compute classification metrics: Overall Accuracy, Cohen's Kappa, Macro-F1, and per-class Confusion Matrices with spatial cross-validation.
3. Compare the stage-aware candidate indicator with a documented static baseline where independent evidence supports evaluation; report whether false alarms decrease, increase, or remain uncertain.
4. Perform sensitivity and uncertainty analysis on FAO-56 irrigation deficit estimates ($ET_c = K_c \times ET_0$).
5. Document all assumptions, biases, and methodological limitations.
6. Where suitable independent labels exist, separately evaluate transfer to unseen regions and across seasons. A single-area spatial holdout is not evidence of cross-region transfer. If evidence is unavailable, report the gap rather than inventing or substituting metrics.

### Deliverables
- `docs/VALIDATION_REPORT.md`: Comprehensive evaluation findings.
- Confusion matrices, error tables, and metric summaries.
- Comparative analysis of static and stage-aware indicators, including false-alarm results only when the evaluation labels and design support them.
- Uncertainty bounds report documenting ERA5-Land downscaling limitations and $K_c$ parameter sensitivity.
- Evaluator scripts in `src/evaluation/metrics.py`.

### Review

Project Guide (Dr. Muthuraja S).

### Dependencies
- Successful completion of Phase P4 real-data execution.
- Independent ground-truth test partition (spatially segregated).

### Testing and Validation Requirements
- Quantitative validation must use held-out test data strictly isolated from training folds (no spatial data leakage).
- Cross-region and cross-season results must use data held out from fitting, feature selection, and tuning; report each evaluation domain separately.
- All scientific claims must cite source data and methodology.
- Software tests must remain strictly separated from scientific validation analyses.

### Definition of Done
- All performance metrics calculated honestly from verified data without fabrication.
- Comprehensive validation report finalized and reviewed by the project guide.

### Gate Conditions (Preventing Progression to P6)
- Scientific claims contradicted by evaluation data.
- Unsubstantiated claims of high accuracy or "measured soil moisture" present in project text.

---

## Phase P6: Deployment, Documentation, Demonstration, and Academic Presentation

### Objectives
1. Finalize the responsive browser dashboard for academic presentation and guide review, using the owner-selected framework in DEC-01.
2. Complete all technical documentation, user guides, and reproducibility instructions.
3. Prepare presentation slide deck and demonstration script highlighting the 3-in-1 pipeline USP.
4. Conduct final code audit, dependency cleanup, and repository archiving.

### Deliverables
- Polished responsive web dashboard with intuitive UI controls, field-level drilldown, and canal summary exports.
- `docs/USER_GUIDE.md`: Step-by-step instructions for operating the dashboard.
- Final academic presentation slide deck (PDF/PPT) covering IDP Review requirements.
- Final project report linking literature gaps (G1–G5) to implemented features (F1–F8).
- Demonstration video or walkthrough script.
- Clean Git history on `main` with all release tags applied.

### Review

Project Guide & External Review Panel.

### Dependencies
- Completion of Phase P5 scientific validation.

### Testing and Validation Requirements
- Clean-clone check: A fresh clone can run the dashboard using the documented setup steps; record setup issues without imposing an unsupported time target.
- All dashboard interactive widgets (date sliders, layer selectors, export buttons) function without unhandled exceptions.

### Definition of Done
- System successfully demonstrated to Project Guide (Dr. Muthuraja S).
- Final review deliverables submitted and approved on university portal (VTOP).

---

## Phase Gate Summary Matrix

| Gate | Target Milestone | Approvers | Blocker Criteria |
|:---|:---|:---|:---|
| **Gate 0** | Phase P0 -> P1 | All 3 Members | P0 baseline approval is recorded. Independent P1 tasks may begin when their dependencies are satisfied. |
| **Gate 1** | Phase P1 -> P2 | All 3 Members | Unstable environment, broken tests, unapproved contract schemas |
| **Gate 2** | Phase P2 -> P3 | All 3 Members | Unit test failures, contract violations, unmerged rogue code |
| **Gate 3** | Phase P3 -> P4 | All 3 Members | Broken pipeline integration, coordinate misalignment, memory exhaustion |
| **Gate 4** | Phase P4 -> P5 | Project Guide & Team | Inability to run on real data, missing study area or ground-truth |
| **Gate 5** | Phase P5 -> P6 | Project Guide & Team | Unsupported claims, missing independent validation, unresolved uncertainty, or unaddressed false alarms |
| **Gate 6** | Final Submission | Guide & Review Panel| Broken demonstration, missing documentation, non-reproducible code |
