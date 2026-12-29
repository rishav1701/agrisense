# AgriSense Execution Plan (Phases P0 – P6)

> **Current collaboration policy (2026-12-29, DEC-15):** All three contributors may work anywhere in the repository on independent feature branches. [TEAM_WORKFLOW.md](TEAM_WORKFLOW.md) governs present-day branching and review. Earlier named assignments, sign-off requirements and sequential scheduling in dated records are historical, not permission gates. Technical dependencies, scientific evidence, data rights and institutional requirements remain unchanged.

> **P0 Status: COMPLETE — approved by the three-member team per project-owner confirmation (2026-10-23); guide sign-off waived by the project owner for the P0 baseline. P1 entry remains blocked by unresolved inputs and decisions.**

> **Scope direction:** India-first multi-region design and evidence-led first-pilot review approved by the project owner (2026-10-23; `DEC-10`, `DEC-14`). On 2026-10-31, the owner directed Priyadarshini Jurala/Kharif 2021 as a bounded crop-mapping feasibility pilot. Irrigation advice is deferred; independent performance claims and production scientific outputs remain gated by adequate data and validation. Individual task completion does not close a phase gate.
> **Academic Context:** BACSE291 — Innovative Design Project, VIT Vellore (Fall Semester 2026).
> **Team structure:** Rishav, Peter and Ashwanth are shared contributors. The prior P0 approvals remain historical. Anyone may take tasks across modules and work in parallel.
> **Milestones:** Record actual completion evidence in STATUS.md; phase boundaries do not prevent independent implementation.

---

## 1. Roadmap Overview

**Progress policy:** Task completion, workstream readiness, and phase completion are distinct. Per the project owner's 2026-10-31 authorization, software-only P2 implementation and independent work may proceed in parallel, including before downstream real inputs exist, including with clearly labelled synthetic fixtures. Real-data acquisition, scientific fitting, external releases, and claims still require their evidence/access prerequisites and documented handoffs. A phase is complete only when all phase deliverables and its formal exit gate are satisfied and recorded.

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
3. Formulate a realistic task allocation for exactly three members with a flexible shared task backlog and explicit shared-file governance.
4. Document scientific uncertainties, dataset requirements, and collaboration workflows.

### Deliverables
- `AGENTS.md`: Agent behavior rules and scientific integrity constraints.
- `README.md`: Project summary, phase status, navigation.
- `docs/PROJECT_OVERVIEW.md`: Grounded problem statement, objectives (O1–O3), features (F1–F8), gaps (G1–G5).
- `docs/ARCHITECTURE.md`: Scientific backend and responsive browser dashboard architecture, tradeoffs, and DEC-01 approval record.
- `docs/EXECUTION_PLAN.md`: Complete phased roadmap (P0–P6).
- `docs/TASK_ASSIGNMENTS.md`: Work breakdown structure for Members A, B, and C.
- `docs/DATA_REQUIREMENTS.md`: Dataset inventory (S1, S2, ERA5-Land, ground-truth, canal vectors).
- `docs/API_CONTRACTS.md`: Formal data models and schemas (CON-01 to CON-09).
- `docs/TEAM_WORKFLOW.md`: Git branching, PR review, and dispute protocol.
- `docs/DECISIONS.md`: Initial architectural decision records (ADRs).
- `docs/STATUS.md`: Initial checkpoint and blocker inventory.
- `docs/references/README.md`: Documentation of external PDF sources.
- `docs/risks/SCIENTIFIC_RISKS.md`: Comprehensive risk register (RISK-01 to RISK-17).
- `.gitignore` and `.env.example`.

### Roles & Responsibilities
- **Primary Owner:** All members (co-designed with AI architect).
- **Reviewer:** All three human team members. The project owner waived guide sign-off for the P0 baseline.

### Dependencies
- Access to reference documents and repository setup.

### Acceptance Criteria
- All required Phase 0 documents are present; audit remediation updated their cross-references and recorded unresolved decisions and blockers.
- No application or scientific code has been implemented.
- Neither reference PDF is committed to the Git repository.
- Decision records distinguish reported member approval to proceed from decisions and evidence-dependent parameters that remain open.

### P1 Entry Gate Conditions (Preventing Progression from P0 to P1)
- The Phase 0 baseline is approved by all three members per the project owner’s confirmation; guide sign-off is waived by the project owner for this baseline.
- Role-to-name mapping and the sequential allocation plan are approved as part of the Phase 0 baseline.
- The API contract amendment has unanimous approval from all three members (2026-10-23).
- The project owner reports all-member approval to proceed with remaining work and reviews (2026-10-31), and explicitly authorized continuation of assigned work. The bounded Jurala/Kharif 2021 pilot is selected; class scope is limited by available labels. GEE access, source reuse limits, and independent validation remain evidence prerequisites for live acquisition/scientific claims, not approval prerequisites for software-only implementation.

---

## Phase P1: Repository Foundation, Shared Contracts, Environments, and Quality Gates

Independent foundation tasks may start when their own inputs are satisfied; pilot AOI and data prerequisites gate AOI-specific acquisition and scientific modelling, not environment setup. Add `T-P1-SH-004` to specify regional profile/provenance handling. Shared-contract changes require one independent human peer review and compatibility tests before integration.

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

### Parallel P1 tasks
- Tooling, schemas/API boundary, provider setup, synthetic fixtures, regional profiles and source inventories can be picked up by any contributor. Consult actual input dependencies and use labelled fixtures if necessary.
- Real input handoffs record provenance, access, quality and contract checks. No live provider query or scientific result is authorized by synthetic tests.

### Roles & Responsibilities
- Any contributor may implement; high-impact changes follow DEC-15 review and compatibility checks.

### Dependencies
- Approval of Phase P0 deliverables.

### Testing and Validation Requirements
- CI / test command `pytest tests/` runs and validates mock data against Pydantic contract schemas.
- Linting checks (`ruff check .`, `black --check .`) pass with zero errors.
- Test fixtures verified as purely synthetic (no fabricated scientific data).

### Definition of Done
- Complete repository scaffold exists.
- A clean clone can install requirements and execute `pytest` locally; record reproducibility evidence.
- GEE authentication verified for members executing data pipelines.

### Gate Conditions (Preventing Progression to P2)
- The integrated software checks cannot run reproducibly.
- Required P1 task handoffs and evidence prerequisites remain incomplete; owner-reported member approval does not substitute for missing artifacts.
- Shared contracts fail compatibility tests or required peer review for changed schemas.
- All-member approval to proceed with DEC-01 and remaining implementation is reported by the project owner (2026-10-31). This does not supply missing environment access or complete downstream handoffs. Guide sign-off is unavailable per project-owner statement and is not recorded as obtained.
- The bounded Jurala pilot is selected; broader AOIs and multiclass targets remain unsupported.
- Ground-label suitability is restricted to feasibility. Irrigation advice and canal aggregation are deferred; software work may continue, but synthetic fixtures cannot support scientific performance claims.

---

## Phase P2: Parallel Implementation Workstreams

### Objectives
1. Develop modules independently on feature branches, using labelled fixtures where real inputs are not yet available.
2. Prepare Sentinel-1/2 and weather products and align them into the observation stack.
3. Develop supported classifier and phenology software; real fitting and calibration need suitable data and evidence. Stress, irrigation and canal work remain deferred within this pilot.
4. Build API/dashboard interfaces in parallel, then connect actual producer products with accurate quality states.

### Deliverables
- `T-P2-DE-002`, `003`, `005`: satellite package.
- `T-P2-DE-004`, `006`: weather and observation assembly.
- `T-P2-SC-002`, `003`: classification and phenology; `004`, `005` are evidence/scope-dependent.
- `T-P2-AP-002`, `003`: dashboard, maps, charts and exports; `AP-001` deferred by DEC-13.
- `T-P3-IN-001`: progressive integration on the shared integration branch.

### Roles & Responsibilities
- All contributors can claim any task. No exclusive owner or named reviewer; use the workflow's review/check requirements.

### Dependencies
- Real output runs depend on relevant P1 inputs and compatible contracts; software development may continue in parallel.

### Testing and Validation Requirements
- Every non-trivial module needs unit tests for its defined behavior; software coverage is not scientific validation.
- Use explicit module interfaces; downstream software can be tested with labelled fixtures before producer data exists. Actual output runs require real compatible inputs.
- Offline software tests should not require live GEE/network access; data acquisition checks are separate smoke tests.

### Definition of Done
- Each integrated branch passes its defined acceptance criteria and relevant tests; record evidence and required peer review for high-impact changes. Individual task completion does not complete a phase.
- Each module consumes and produces valid contract objects.

### Gate Conditions (Preventing Progression to P3)
- Required inputs for the intended integration milestone meet documented acceptance criteria. Deferred/unrelated work does not prevent a bounded milestone.
- Unit tests failing on any individual workstream.
- Incompatible or unreviewed high-impact contract changes.
- Persistent blocker on ground-truth label acquisition or study area definition.

---

## Phase P3: Integration and Contract Verification

### Objectives
1. Connect module outputs to downstream module inputs on feature integration branches.
2. Verify that accepted data outputs feed the scientific models.
3. Verify that supported scientific outputs feed into the Python API and responsive browser dashboard; include spatial outputs only within scope.
4. Resolve edge cases, coordinate transformations, missing pixel handling, and NaN propagation.

### Deliverables
- Integration test suite in `tests/integration/` validating end-to-end data pipelines on sample AOIs.
- Integrated `src/` modules functioning together on local runtime.
- Working prototype dashboard displaying sample/cached pipeline runs.
- Integration verification report in `docs/STATUS.md`.

### Roles & Responsibilities
- Shared contributor model; anyone may take tasks. Follow DEC-15 checks and peer review for high-impact changes; actual academic review requirements remain.

### Dependencies
- Completion of all P2 workstreams.

### Testing and Validation Requirements
- End-to-end pipeline execution from cached sample input rasters to final canal-aggregated tables and Folium map layers.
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

### Roles & Responsibilities
- Shared contributor model; any contributor may process data, run supported models or integrate the dashboard. Record real evidence and limitations.

### Dependencies
- Confirmed study area boundary (`config/study_area.geojson`).
- Confirmed ground-truth training set for target crops.
- Acquired canal boundary shapefile (`data/canals/`).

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

### Roles & Responsibilities
- Shared contributor model; anyone may take tasks. Follow DEC-15 checks and peer review for high-impact changes; actual academic review requirements remain.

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

### Roles & Responsibilities
- Shared contributor model; anyone may take tasks. Follow DEC-15 checks and peer review for high-impact changes; actual academic review requirements remain.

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

| Gate | Target Milestone | Evidence / review | Blocker Criteria |
|:---|:---|:---|:---|
| **Gate 0** | Phase P0 -> P1 | Documented milestone evidence | P0 baseline approval is historically recorded; phase remains open until the P1 deliverables are accepted. Independent P1 tasks may begin when their own dependencies are satisfied. |
| **Gate 1** | Phase P1 -> P2 | Documented milestone evidence | Unstable environment, broken tests, unapproved contract schemas |
| **Gate 2** | Phase P2 -> P3 | Relevant tests and compatible inputs | Unit test failures, contract violations, unresolved integration failures |
| **Gate 3** | Phase P3 -> P4 | Documented milestone evidence | Broken pipeline integration, coordinate misalignment, memory exhaustion |
| **Gate 4** | Phase P4 -> P5 | Scientific evidence; academic review as required | Inability to run on real data, missing study area or ground-truth |
| **Gate 5** | Phase P5 -> P6 | Scientific evidence; academic review as required | Unsupported claims, missing independent validation, unresolved uncertainty, or unaddressed false alarms |
| **Gate 6** | Final Submission | Guide & Review Panel| Broken demonstration, missing documentation, non-reproducible code |
