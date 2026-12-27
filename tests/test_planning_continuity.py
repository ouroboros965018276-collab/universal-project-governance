"""Exercise the packaged planner as a read-only client of the project lifecycle."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from registration_fixture import change, task_contract
from test_completion_outcomes import report, write


SCRIPTS = Path(__file__).resolve().parents[1] / "universal-project-governance/scripts"


class PlanningContinuityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="upg-plan-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.binding = self.root / ".governance/upg.json"

    def invoke(self, script, *args, error=False):
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *map(str, args)],
                                capture_output=True, text=True, encoding="utf-8")
        if error:
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(result.stdout, "")
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def plan(self, *args, error=False):
        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        result = self.invoke("plan_governance.py", "--project-root", self.root, "--json", *args, error=error)
        self.assertEqual(before, snapshot())
        return result

    def test_unbound_idle_active_and_resumed_work(self):
        self.assertEqual(self.plan()["report"], "none")
        self.assertFalse(self.binding.parent.exists())
        self.invoke("project_tool.py", "ensure", self.root)
        idle = self.plan()
        self.assertEqual(idle["handoff"], "not-required")
        self.assertFalse(any(c.startswith("Operational ") for c in idle["required_closures"]))

        start = dict(workflow_id="private-fixture-id", change=change(), task_contract=task_contract())
        self.invoke("project_tool.py", "begin", self.root, "--input", write(self.root / "start.json", start))
        active = self.plan()
        self.assertTrue(any(c.startswith("Operational tracked_state:") for c in active["required_closures"]))
        self.assertNotIn("recovery", active)
        self.assertNotIn(start["workflow_id"], json.dumps(active))
        for status in ("partial", "blocked"):
            with self.subTest(status=status):
                outcome = report(start, status, self.root)
                outcome.update(checkpoint_id=status, handoff="created")
                self.invoke("project_tool.py", "finish", self.root, "--input", write(self.root / "step.json", outcome))
                resumed = self.plan("--signal", "resume") if status == "blocked" else self.plan()
                self.assertEqual(resumed["recovery"]["triggers"], ["resume"])
                self.assertEqual(resumed["handoff"], "required")
                self.assertEqual(resumed["scope_guard"], "local-only")
                self.assertEqual(resumed["field_report_obligation"], "not-required")
                for group in ("tracked_state", "recovery_tools"):
                    self.assertEqual(sum(c.startswith("Operational " + group + ":")
                                         for c in resumed["required_closures"]), 1)

    def test_recovery_rechecks_prior_proofs_without_changing_or_reassigning_work(self):
        self.invoke("project_tool.py", "ensure", self.root)
        start = dict(workflow_id="prior", change=change(), task_contract=task_contract())
        self.invoke("project_tool.py", "begin", self.root, "--input", write(self.root / "start.json", start))
        source = self.root / "runtime.py"
        source.write_bytes(b"original")
        step = report(start, "partial", self.root)
        step.update(checkpoint_id="checked", handoff="created")
        step["task_progress"]["results"] = report(start, "complete", self.root)["task_progress"]["results"]
        self.invoke("project_tool.py", "finish", self.root, "--input", write(self.root / "step.json", step))
        for raw in (b"original", b"changed", None, b"original"):
            if raw is None:
                source.unlink()
            else:
                source.write_bytes(raw)
            state = self.invoke("project_tool.py", "status", self.root)
            self.assertTrue(state["ok"])
            changed = raw != b"original"
            self.assertEqual(state["progress_evidence"], "recheck-required" if changed else "references-current")
            plan = self.plan()
            self.assertEqual("stale-evidence" in plan["recovery"]["triggers"], changed)
            self.assertIn("resume", plan["recovery"]["triggers"])
            self.assertNotIn(source.name, json.dumps(plan))

    def test_review_and_state_drift_allow_recovery_but_not_normal_completion(self):
        self.invoke("project_tool.py", "ensure", self.root, "--field-test-reporting")
        original = json.loads(self.binding.read_bytes())
        # Simulate durable post-crash states without publishing a completion in this fixture.
        for reason, fields in (
            ("current-state-drift", dict(current_state=dict(path="missing.json", sha256="0" * 64))),
            ("completion-review-pending", dict(completion_review_pending=dict(
                event_id="historical", workflow_id="previous", paths=["private-file"], git_owned_paths=[]))),
        ):
            with self.subTest(reason=reason):
                write(self.binding, dict(original, **fields))
                plan = self.plan("--signal", "stale-evidence") if reason == "completion-review-pending" else self.plan()
                self.assertIn(reason, " ".join(plan["warnings"]))
                self.assertEqual(plan["recovery"]["triggers"], ["stale-evidence"])
                self.assertTrue(any("read-only recovery" in c for c in plan["recovery"]["constraints"]))
                self.assertEqual(plan["handoff"], "required")
                self.assertEqual(plan["field_report_obligation"], "required-before-completion")
                self.assertNotIn("private-file", json.dumps(plan))
        write(self.binding, dict(original, managed_by="unrelated-owner"))
        self.plan(error=True)

    def test_unreconciled_publication_takes_priority_over_stale_reference(self):
        self.invoke("project_tool.py", "ensure", self.root, "--field-test-reporting")
        binding = json.loads(self.binding.read_bytes())
        binding["current_state"] = dict(path="missing.json", sha256="0" * 64)
        write(self.binding, binding)
        ledger = self.binding.parent / "field-reports.json"
        write(ledger, dict(json.loads(ledger.read_bytes()), next_sequence=2,
                          reports=[dict(status="complete", sequence=1)]))
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "project_tool.py"), "status",
                                 str(self.root)], capture_output=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        status = json.loads(result.stdout)
        self.assertEqual(status["reason"], "checkpoint-unreconciled")
        self.assertEqual(len(status["errors"]), 2)
        self.plan(error=True)

    def test_duplicate_or_invalid_input_cannot_downgrade_a_plan(self):
        path = self.root / "context.json"
        for raw in (
            '{"operation":"security","operation":"edit","domains":["code"]}',
            '{"operation":"edit","domains":["code"],"risk":{"security":2,"security":0}}',
            '{"operation":"edit","domains":["code"],"field_test_reporting":0}',
            '{"operation":"edit","domains":["code"],"risk":{"scope":' + "9" * 400 + '}}',
        ):
            with self.subTest(raw=raw):
                path.write_text(raw, encoding="utf-8-sig")
                self.plan("--context", path, error=True)
        write(path, {"operation": "edit", "domains": ["code"]})
        for args in (("--risk", "security=2", "--risk", "security=0"),
                     ("--operation", "security", "--operation", "docs"),
                     ("--context", path, "--context", path),
                     ("--project-root", self.root), ("--audit", "--audit")):
            with self.subTest(args=args):
                self.plan(*args, error=True)
        plan = self.plan("--domain", "docs", "--domain", "code", "--risk", "scope=1", "--risk", "security=2")
        self.assertEqual(plan["risk_score"], 5)
        self.assertEqual(plan["change_mode"], "structural")

    def test_project_hints_cannot_emit_headings_or_invalid_unicode(self):
        path = self.root / "hints.json"
        write(path, dict(operation="edit", domains=["code"], signals=["a\n## fabricated"],
                         profiles=["非标准", "\ud800"]))
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "plan_governance.py"),
                                 "--context", str(path)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(b"fabricated", result.stdout)
        self.assertEqual(result.stdout.count(b"[unrecognized identifier]"), 2)
        legacy = subprocess.run([sys.executable, "-B", str(SCRIPTS / "plan_governance.py"),
                                 "--context", str(path)], env=dict(os.environ, PYTHONIOENCODING="cp1252"),
                                capture_output=True)
        self.assertEqual(legacy.returncode, 0, legacy.stderr)
        self.assertIn(br"\u975e\u6807\u51c6", legacy.stdout)
        self.assertTrue(any("非标准" in w for w in self.plan("--context", path)["warnings"]))

    def test_unknown_signal_is_visible_without_implying_a_known_policy(self):
        plan = self.plan("--signal", "secret-boundary")
        self.assertTrue(any("unknown" in w and "secret-boundary" in w for w in plan["warnings"]))
        self.assertNotIn("SECURITY_ASSURANCE", plan["active_rules"])
        self.assertIn("SECURITY_ASSURANCE", self.plan("--signal", "secret_boundary")["active_rules"])


if __name__ == "__main__":
    unittest.main()
