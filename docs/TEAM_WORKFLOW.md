# Team Workflow — AgriSense

> **Current policy — DEC-15 (2026-12-29).** The project owner directed a shared contribution model replacing fixed file ownership, sequential member scheduling and mandatory unanimous approvals. Earlier dated records retain their historical meaning. This is a workflow decision, not a claim that other members have signed it or that scientific gates are closed.

## 1. Task ID Convention

Use existing IDs in [TASK_ASSIGNMENTS.md](TASK_ASSIGNMENTS.md): `T-P<phase>-<module>-<number>`. Modules: DE (data engineering), SC (scientific models), AP (application), SH (shared), IN (integration). Rishav, Peter and Ashwanth are equal contributors for project development; no permanent module owner, named gatekeeper or exclusive file boundary. A task's temporary assignee is its current contributor, not an owner. Use its GitHub issue, branch or draft PR to announce what you are doing and note overlapping files.

## 2. Branch Naming Convention

| Branch | Purpose |
|---|---|
| `main` | Stable, reproducible project milestones; no direct feature commits |
| `integration/pilot` | Shared working pilot integration branch |
| `feat/<task-id>-description` | Independent feature branch |
| `fix/<task-id>-description` | Bug fix |
| `docs/<description>` | Documentation |
| `integration/<milestone>` | Optional temporary integration spike |

Start new feature work from the integration branch. Each person may have multiple focused branches; never share a feature branch without coordinating. For existing branches, preserve all commits, update from the latest integration branch before merging, and resolve conflicts carefully. Do not force-push or delete another person's branch. The governance-only PR may target main to establish this policy before feature integration.

```bash
git fetch origin
git switch -c feat/T-P2-DE-005-satellite-quality origin/integration/pilot
# Edit, test, commit.
git push -u origin HEAD
# Open a PR targeting integration/pilot when ready.
```

To refresh an existing branch, run `git fetch origin`, then merge `origin/integration/pilot` into that feature branch, reviewing any conflicts. Do not rebase shared history or blindly accept one side.

## 3. Commit Guidelines

Use focused commits, e.g. `feat(data): add valid-date summary`, with task IDs in PRs. Keep code, tests and relevant docs together. Never commit credentials, local environment files, reference PDFs, downloaded rasters, private field data, model artifacts or other ignored caches. Preserve experimental work in its own branch and label provisional outputs.

## 4. Pull Request and Review Rules

- Anyone can start, test and push in-scope work without asking another contributor.
- Open a draft PR early when overlapping changes or interfaces need visibility; no approval is required to start implementation.
- Routine implementation, bug fixes and documentation may merge into integration after the contributor reviews their own diff, verifies relevant tests, resolves conflicts, and records affected modules, known limits and evidence. Another peer review is welcome, not mandatory. If repository protection requires more, follow it; this document does not change GitHub permissions.
- Changes to shared schemas/API behavior, scientific methods/thresholds, destructive changes and the final integration-to-main PR require **one independent human peer review** before merge, plus relevant evidence/compatibility tests. Any qualified teammate may review; no fixed reviewer, unanimous vote or pre-implementation sign-off. An independent reviewer must not be the change's author; AI checks are not a human review.
- For a blocked review, continue independent branches or ask another teammate. Resolve factual objections; do not treat silence as scientific acceptance. If disagreement persists, record the tradeoff and let the project owner decide scope/priorities; evidence and provider terms remain non-negotiable.

### PR checklist

- [ ] Task, scope and changed interfaces described.
- [ ] Merged current integration changes without losing work; conflicts resolved.
- [ ] Relevant tests/lint/build or documented verification results; no knowingly broken integration.
- [ ] Data provenance, masks, missingness, units and limitations retained where relevant; synthetic fixtures clearly marked.
- [ ] One independent human review for high-impact changes or final main merge; not required for routine work.
- [ ] No secrets, copied restricted data or generated cache artifacts.

## 5. Shared Task and File Access

All three members may edit any tracked source, test, configuration or documentation on their own branches. Select tasks by readiness, interest and capacity, not by role. Coordinate overlapping edits using draft PRs and small commits. See the shared task backlog for technical dependencies and acceptance criteria. Prior role mapping is retained in dated historical records for attribution only.

## 6. Shared Contract Approval Process

Existing `CON-01`–`CON-09` contracts remain the default. Any contributor may implement a proposal on a branch. Before integrating a change to a shared contract, document the schema/version, compatibility or migration path, affected producers/consumers, tests, and one independent peer review. Prefer additive changes; version breaking changes and update producers/consumers together. No all-member approval. See [API_CONTRACTS.md](API_CONTRACTS.md). No contract or scientific method is changed by DEC-15 itself.

## 7. Testing Requirements

Run relevant Python and frontend checks locally; use CI results when configured. Full clean-clone integration verification is required before main release. Exercise valid/invalid schemas, data alignment, missing values, API errors and UI states. Offline unit tests may use labeled synthetic fixtures; they establish software behavior only. Real data acquisition and scientific validation are separate checks. Do not silently ignore failures or claim an unrun test passed.

## 8. Integration Checkpoints

Feature branches run in parallel. Merge ready pieces into `integration/pilot` in small, testable PRs once their code/interface is compatible. Use a documented handoff package (artifact references, version, shape, units, CRS/grid, timestamps, masks, coverage, provenance, quality limits and reproducibility commands) as actual inputs become available. Downstream implementation may use schema-conforming labelled fixtures while waiting; real inference waits for real reviewed inputs. Test after each integration. At a milestone, open **one** integration-to-main PR, run the end-to-end flow and one independent review, and merge only when stable; do not wait for every unrelated/deferred task or all members' approval. Retain existing branches and history. Academic submission and scientific validation remain distinct from a software milestone.

## 9. Conflict Resolution

Use GitHub PR conversations for conflicting changes and design questions; prefer short syncs only when necessary. A merge conflict is a technical problem, not a member approval request. Compare both contributions and preserve their intent. Escalate genuine scope/priority disagreements to the project owner. Record decisions objectively in DECISIONS.md. Unresolved scientific uncertainty stays visible, not voted away.

## 10. Environment and Secret Management

Follow README and [GEE_SETUP.md](GEE_SETUP.md). Use local `.env` and individual authorized GEE access; add only safe placeholders to `.env.example`. Never share secrets in code, PRs or chat. Confirm access/terms before acquiring or exporting data. Keep data and model caches ignored and use manifests, checksums and reproducible scripts rather than committing private/raw products.

## 11. Working with AI Coding Agents

Agents follow [AGENTS.md](../AGENTS.md), the relevant task, contracts and status. A human contributor remains responsible for their changes; agents cannot provide independent human approval, consent from teammates, or scientific evidence. Document uncertainties. Don't ask for approval merely to edit another module.

## 12. Recovery from Interrupted Sessions

Check branch and working-tree status before changing anything; read the relevant task and commit history, pull or merge the current integration branch when safe, then continue. Record meaningful outcomes, test results, completed work, actual blockers and next steps in PR descriptions/status. Never erase uncommitted work or claim a phase completed without evidence.

## 13. Communication Guidelines

No daily sign-off or mandatory sequential handoff ceremony. Claim tasks visibly, update draft PRs on overlap, flag technical/evidence blockers and coordinate merge conflicts. Keep historical contribution attribution, but use current assignees and reviewer availability rather than fixed role labels.

## 14. Coordinating Shared Interfaces

Any contributor can create a module or interface proposal. Keep existing contracts until coordinated updates are tested and reviewed under Section 6; software-only consumers can be built in parallel. Record evidence and scope, not artificial approval checkpoints.

## Quick Reference Card

| Activity | Requirement |
|---|---|
| Start work | Any contributor; separate branch |
| Routine merge into integration | Diff/checklist + relevant tests |
| Shared contract/scientific-method or destructive change | One independent human review + evidence |
| Final main merge | Integration PR + end-to-end checks + one independent human review |
| Scientific claims | Real authorized evidence, independent validation where required |
| Academic submission | Actual institutional requirements |
