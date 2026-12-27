"""Previously observed inputs can change without a Git checkpoint or a new proof."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from registration_fixture import change, reviewed_report, task_contract, task_progress
from test_completion_outcomes import report, tool, write
import completion_review as review


class ReviewContinuityTests(unittest.TestCase):
    def setUp(self):
        package = Path(__file__).resolve().parents[1] / "universal-project-governance"
        index = json.loads((package / "policy-index.json").read_bytes())
        for stub in (patch.object(tool, "index", return_value=index), patch.dict(sys.modules, project_tool=tool)):
            stub.start()
            self.addCleanup(stub.stop)
        self.start = dict(workflow_id="proof-scope", change=change(), task_contract=task_contract())

    def begin(self, reporting=False):
        temporary = tempfile.TemporaryDirectory(prefix="review-continuity-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "input.txt"
        self.source.write_bytes(b"first")
        (self.root / "reference.txt").write_bytes(b"read only")
        tool.ensure(self.root, field_test_reporting=reporting)
        self.gov = self.root / ".governance"
        tool.begin_workflow(self.root, write(self.gov / "begin.json", self.start))

    def outcome(self, checkpoint=None, *, evidence="input.txt", edits=()):
        value = report(self.start, "partial" if checkpoint else "complete", root=self.root)
        value["changed_files"] = list(edits)
        progress = task_progress(self.start["task_contract"], "complete", self.root, [evidence])
        if checkpoint:
            value["checkpoint_id"] = checkpoint
            progress["next_action"] = "check completion"
        value["task_progress"] = progress
        return reviewed_report(value, self.root)

    def finish(self, payload):
        return tool.finish_workflow(self.root, write(self.gov / "finish.json", payload))

    def scope(self):
        return review.review_input(self.root, [], self.start["workflow_id"])["files"]

    def durable(self):
        return {p.name: p.read_bytes() for p in self.gov.glob("*.json")
                if p.name in {"upg.json", "field-reports.json"}}

    def test_refreshed_proof_cannot_hide_an_edit_or_commit_its_omission(self):
        for reporting in (False, True):
            with self.subTest(reporting=reporting):
                self.begin(reporting)
                self.finish(self.outcome("inspect"))
                self.assertTrue(tool.begin_workflow(self.root, self.gov / "begin.json")["idempotent"])
                self.assertEqual(self.scope(), [])
                self.source.write_bytes(b"second")
                before = self.durable()
                self.assertEqual([item["path"] for item in self.scope()], ["input.txt"])
                with self.assertRaisesRegex(ValueError, "earlier stage"):
                    self.finish(self.outcome())
                self.assertEqual(self.durable(), before)
                self.finish(self.outcome(edits=["input.txt"]))
                self.assertIsNone(tool.status(self.root)["active_workflow"])

    def test_removed_acceptance_proof_survives_skipped_stage_and_missing_file_transitions(self):
        for deleted in (False, True):
            with self.subTest(deleted=deleted):
                self.begin()
                if not deleted:
                    self.source.unlink()
                first = self.outcome("initial", evidence="reference.txt")
                first["task_progress"]["acceptance"] = self.outcome("initial")["task_progress"]["acceptance"]
                self.finish(first)
                self.finish(self.outcome("next", evidence="reference.txt"))
                if deleted:
                    self.source.unlink()
                else:
                    self.source.write_bytes(b"appeared")
                observed = self.scope()
                self.assertEqual([row["path"] for row in observed], ["input.txt"])
                self.assertEqual(observed[0]["sha256"] is None, deleted)
                with self.assertRaisesRegex(ValueError, "earlier stage"):
                    self.finish(self.outcome(evidence="reference.txt"))
                self.finish(self.outcome(evidence="reference.txt", edits=["input.txt"]))

    def test_two_different_observed_identities_require_review_even_after_revert(self):
        self.begin()
        self.finish(self.outcome("first"))
        self.source.write_bytes(b"second")
        self.finish(self.outcome("second"))
        self.source.write_bytes(b"first")
        self.assertEqual([row["path"] for row in self.scope()], ["input.txt"])
        with self.assertRaisesRegex(ValueError, "earlier stage"):
            self.finish(self.outcome())

    def test_crash_replay_preserves_published_identity_instead_of_recapturing_new_bytes(self):
        self.begin(True)
        stage = self.outcome("observed")
        with patch.object(tool, "_reconcile_completion", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.finish(stage)
        self.source.write_bytes(b"after crash")
        self.assertTrue(self.finish(stage)["idempotent"])
        self.assertEqual([row["path"] for row in self.scope()], ["input.txt"])
        self.finish(self.outcome(edits=["input.txt"]))
        self.assertEqual(tool.status(self.root)["report_count"], 2)

    def test_completion_crash_does_not_drop_changed_proof_from_recovery(self):
        self.begin(True)
        value = self.outcome()
        with patch.object(tool, "_reconcile_completion", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.finish(value)
        self.source.write_bytes(b"after crash")
        result = self.finish(value)
        self.assertFalse(result["completed"])
        self.assertEqual(result["completion_review_pending"]["paths"], ["input.txt"])
        self.assertEqual(result["completion_review_pending"]["git_owned_paths"], [])

    def test_legacy_progress_is_used_and_unsafe_replacements_are_not_reviewed(self):
        self.begin()
        self.finish(self.outcome("first"))
        binding = tool.load_json(self.gov / "upg.json")
        binding["active_workflow"].pop("review_sources")
        write(self.gov / "upg.json", binding)
        self.source.write_bytes(b"second")
        self.assertEqual([row["path"] for row in self.scope()], ["input.txt"])
        self.source.unlink()
        self.source.mkdir()
        before = self.durable()
        with self.assertRaisesRegex(ValueError, "regular file"):
            self.finish(self.outcome(evidence="reference.txt"))
        self.assertEqual(self.durable(), before)

    def test_git_and_ignored_read_dependencies_do_not_gain_ownership(self):
        self.begin()
        stage = self.outcome("first")
        active = dict(self.start)
        review.retain_scope(active, stage, track_evidence=False)
        self.assertNotIn("review_sources", active)
        active["last_outcome"] = stage
        self.source.write_bytes(b"ignored file changed")
        binding = dict(active_workflow=active, git_checkpoint={"enabled": True})
        with patch.object(review, "_observed_git_changes", return_value={"owned.txt"}):
            self.assertEqual(review.review_scope(self.root, binding, active), (set(), set(), {"owned.txt"}))

    def test_prior_sources_cannot_be_injected_or_replaced_with_invalid_metadata(self):
        self.begin()
        with self.assertRaisesRegex(ValueError, "tool-owned"):
            tool.begin_workflow(self.root, write(self.gov / "forged.json", dict(self.start, review_sources=[])))
        self.finish(self.outcome("first"))
        binding = tool.load_json(self.gov / "upg.json")
        binding["active_workflow"]["review_sources"] = ["not an identity"]
        write(self.gov / "upg.json", binding)
        before = self.durable()
        with self.assertRaisesRegex(ValueError, "invalid retained review sources"):
            self.finish(self.outcome())
        self.assertEqual(self.durable(), before)
