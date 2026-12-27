---
name: universal-project-governance
description: Use for maintained project changes from intake through final review and audit. Plan, fix, test, resume interrupted work or release code, data, docs and other deliverables. 项目修改、测试、接手恢复与交付审计。Skip read-only Q&A and unrelated one-offs.
license: Apache-2.0
compatibility: Core needs no runtime; optional helpers need Python 3.8+.
metadata:
  version: "3.0.0"
  maturity: "engineering-release"
---

# Universal Project Governance

## Activate and route

First edit: resolve installed Skill; `scripts/project_tool.py ensure <root>` if available (idempotent; UPG-owned state only). Adopt in place; preserve contracts, binding-listed infrastructure, settings/ledgers; no installation-driven restructuring/migration. Before mutation inventory available/unavailable host capabilities; no vendor/model/tool assumptions, only observed validation claims. No helpers: project/host state, disclose binding/report gaps; never fabricate files or block unrelated authorized work.

1. **ONE_CURRENT_TRUTH** — Reuse one canonical source of truth; update or remove obsolete normative state instead of creating parallel truth.
2. **PROPORTIONAL_CLEANUP** — Every project change gets cleanup proportional to its affected neighborhood; remove replaced, duplicate, temporary, or stale residue when safe.
3. **EVIDENCE_BEFORE_CLAIM** — Deletion, migration, compatibility, validation, and debt/completion claims require evidence appropriate to the claim.
4. **NO_FABRICATION** — Unknown facts stay unknown; never invent history, timestamps, ownership, rationale, validation, deployment state, or consumer intent.
5. **NO_UNMANAGED_DEBT** — Safely fixable in-scope debt is fixed; externally blocked debt becomes a bounded exception with risk and removal/review condition.
6. **VALIDATE_AFFECTED** — Run the smallest sufficient checks that establish the affected behavior, cleanup, truth, and contract claims.
7. **HANDOFF_IF_UNFINISHED** — If work crosses an agent/session boundary or remains unfinished, persist current handoff state when possible; if interruption prevented handoff, the next actor reconstructs from project truth and observable work state without inventing intent.
8. **STRUCTURAL_INTEGRATION** — Except for truly local low-risk edits, integrate at the smallest responsible canonical layer and remove superseded patch paths; structural mode never authorizes unrelated redesign, API change, migration, or cleanup outside task scope.

**decision_relevance** — Use the user's language. Keep project content useful for current use, maintenance, validation or takeover. Give the needed outcome, evidence and limits once. Fit technical detail and reasons to need; omit process recitals, rigid style rules and extra model polishing.

**complete_change** — Before changes, frame the user's outcome, scope/retained contracts, observable acceptance, current facts and material unknowns; choose the next proportionate check. Local low-risk work may be one short unit. Advance through verifiable units; check actual results before dependents and revise affected remaining work when evidence changes, preserving intent and original start facts. Keep contracts/safety/error handling; resolve affected consumers/tests and obsolete paths. Use current bytes/revisions and the tool's edit semantics; a fragment cannot replace a whole file. Change edge/error returns/exceptions only for the authorized goal. Minimize needless work, not diff size; reserve final validation/handoff budget and check every explicit task obligation before finishing. Priority: user intent; correctness/safety/truth; contracts/structure; maintainability/readability; cost.

**evidence_fidelity** — Before every normal modifying completion, including local/report-none work, reconcile all touched paths across stages, deletions, reversions and late edits. Review final changes and affected consumers for correctness, contracts and failure behavior. Separately audit validation against final bytes, scope, duplicates, stale docs and residue. Resolve findings, rerun affected checks and review after edits, or keep work unfinished. Record both conclusions, evidence and limits in existing final/VCS or required state. Tracked completion requires completion_review covering changed_files with current hashes (null for deletion), both passes and no open findings. Preserve identifiers, domains, quantities, references, negation and limits. Distinguish planned, failed, inconclusive and observed results.

**task_scoped_reading** — Honor required reads; discover existing paths/anchors via indexes or bounded search before batching. Writable paths may be planned additions; listings/links alone are not read obligations. Trace implementations/contracts/consumers/tests; expand for dependencies, failures, stale/conflicting evidence or coverage gaps. Defer unrelated material. Recover interrupted/stale/contradictory state from project evidence. Indexes/labels/read budgets never prove coverage; unknowns stay unknown.

Keep Skill loaded. With verified Python 3.8+ run `scripts/plan_governance.py --project-root <root> --operation edit --domain code` (adapt operation/domain or use `--context <context.json>`). Check warnings, match active work to the request and recover before writing. Follow mode, scope, closure, evidence, reporting and handoff. Windows: resolve `py -3` or its executable. Without helpers use `policy-index.json` operations/domains/signals, dependencies and risk/report rules. Unknown profiles retain universal rules. Base risk on observations and leave missing facts unassessed.

Batch independent checks. After-state hashes: verified actual-byte receipts or still-current reads. Reread stale/missing evidence, later edits, failed checks or required inspection; cached bytes require matching source/tool/context identities.

## State when needed

New tracked tasks: begin with task_contract; advance existing outcomes with task_progress, current evidence and an explicit remaining next action. Replan against original scope/acceptance; old starts are never retrospectively rewritten. Helpers validate record consistency, not semantic truth. Apply selected operational blocks once. No helpers: select when policy_ids intersects active rules OR report_levels contains resolved report OR (on_field_reporting AND existing field reporting). Also select tracked_state for non-trivial/tracked/cross-session work; correct missed triggers.

Preserve reporting settings: field reporting defaults off; explicit temporary owner opt-in only (`project_tool install --field-test-reporting`). On: one bounded ledger, no permanent per-task reports. Both modes: `none` final/VCS evidence; `change-note` needed compact note; `engineering` `.governance/execution/latest.json`; `audit` frozen record.

## Verify and finish

Finish only when task acceptance/current required units, evidence_fidelity review/audit, selected obligations, integrity, binding and active reporting hold. Tracked new completion: `scripts/completion_review.py <root> --workflow <id> [--path <file>]` collects known scope plus explicit paths (repeatable), identities only; add actual review/audit evidence as `completion_review` for `project_tool finish`. Check finish/status; pending recovery or blocked Git is unfinished. Preserve historical records and unfinished checkpoints. State blockers; local review cannot establish project-wide debt clearance.

Installation/receipts/matching behavior/tests prove neither historical loading nor causal benefit; missing activation receipts stay unknown. Prospectively measure matched baseline/attention-control/UPG actual token/time/tool costs and cross-agent handoffs.

Ordinary work must not edit installed Skill files or canonical governance source. Run `scripts/validate_integrity.py <skill-root>`; failure suspends authority. Explicitly authorized evolution needs external canonical source, new version/candidate, regeneration, complexity/static checks, tests, installation validation and audit.

Explicit uninstall: project state first via repository CLI or `scripts/project_tool.py remove <root> --yes`, then host Skills CLI. Respect project truth/specialized Skills; reuse canonical structures, no filename-driven parallel documents. One definition per rule; compiler absorbs complexity.
