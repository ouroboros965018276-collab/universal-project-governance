---
name: universal-project-governance
description: Use for maintained project changes from intake through final review and audit. Plan, fix, test, resume interrupted work or release code, data, docs and other deliverables. 项目修改、测试、接手恢复与交付审计。Skip read-only Q&A and unrelated one-offs.
license: Apache-2.0
compatibility: Core needs no runtime; optional helpers need Python 3.8+.
metadata:
  version: "{{VERSION}}"
  maturity: "{{MATURITY}}"
---

# Universal Project Governance

## Activate and route

First edit: resolve installed Skill; `scripts/project_tool.py ensure <root>` if available (idempotent; UPG-owned state only). Adopt in place; preserve contracts, binding-listed infrastructure, settings/ledgers; no installation-driven restructuring/migration. Before mutation inventory available/unavailable host capabilities; no vendor/model/tool assumptions, only observed validation claims. No helpers: project/host state, disclose binding/report gaps; never fabricate files or block unrelated authorized work.

{{HOT_PATH}}

{{EXECUTION_GUIDANCE}}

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
