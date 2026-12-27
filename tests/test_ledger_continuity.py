"""Only first opt-in may initialize a missing field-report ledger."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from registration_fixture import change, task_contract
from test_completion_outcomes import ROOT, report, tool, write


class LedgerContinuityTests(unittest.TestCase):
    def setUp(self):
        runtime = tool.load_json(ROOT / "universal-project-governance/policy-index.json")
        index = patch.object(tool, "index", return_value=runtime)
        index.start()
        self.addCleanup(index.stop)
        directory = tempfile.TemporaryDirectory(prefix="ledger-continuity-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.binding = self.root / ".governance/upg.json"
        self.ledger = self.root / ".governance/field-reports.json"

    def begin(self):
        start = dict(workflow_id="continuity", change=change(), task_contract=task_contract())
        tool.begin_workflow(self.root, write(self.root / "start.json", start))
        return write(self.root / "finish.json", report(start, root=self.root))

    def test_first_opt_in_after_unreported_completion_preserves_sequence(self):
        self.assertFalse(tool.ensure(self.root)["field_test_reporting"])
        completed = tool.finish_workflow(self.root, self.begin())
        self.assertFalse(self.ledger.exists())
        tool.ensure(self.root, field_test_reporting=True)
        self.assertEqual(tool.load_json(self.ledger), tool.ledger_default(next_sequence=completed["sequence"] + 1))
        self.assertTrue(tool.status(self.root)["ok"])

    def test_repeated_adoption_never_rewrites_unchanged_files(self):
        for reporting in (False, True):
            tool.ensure(self.root, field_test_reporting=reporting)
            with patch.object(tool, "write_json_atomic", side_effect=AssertionError("unnecessary rewrite")):
                tool.ensure(self.root)

    def test_invalid_history_fails_closed_without_reordering_or_truncating(self):
        tool.ensure(self.root, field_test_reporting=True)
        for rows in ([None], [{"sequence": True}], [{"sequence": 1}] * 2,
                     [{"sequence": 2}, {"sequence": 1}]):
            with self.subTest(rows=rows):
                write(self.ledger, dict(tool.ledger_default(next_sequence=3), reports=rows))
                before = self.binding.read_bytes(), self.ledger.read_bytes()
                self.assertEqual(tool.status(self.root)["reason"], "field-report-ledger-invalid")
                with self.assertRaisesRegex(ValueError, "invalid ledger sequence"):
                    tool.ensure(self.root)
                self.assertEqual(before, (self.binding.read_bytes(), self.ledger.read_bytes()))

    def test_lost_empty_ledger_blocks_ensure_even_on_repeated_opt_in(self):
        tool.ensure(self.root, field_test_reporting=True)
        self.assertEqual(tool.load_json(self.ledger), tool.ledger_default())
        self.ledger.unlink()
        for schema in (2, 1):
            write(self.binding, dict(tool.load_json(self.binding), schema_version=schema))
            before = self.binding.read_bytes()
            for setting in (None, True):
                with self.subTest(schema=schema, setting=setting):
                    with self.assertRaisesRegex(ValueError, "field-report-ledger-missing"):
                        tool.ensure(self.root, field_test_reporting=setting)
                    self.assertEqual(self.binding.read_bytes(), before)
                    self.assertFalse(self.ledger.exists())

    def test_lost_unreconciled_entry_requires_original_ledger_before_replay(self):
        tool.ensure(self.root, field_test_reporting=True)
        finish = self.begin()
        with patch.object(tool, "_reconcile_completion", side_effect=OSError("binding interrupted")):
            with self.assertRaisesRegex(OSError, "binding interrupted"):
                tool.finish_workflow(self.root, finish)
        before = self.binding.read_bytes()
        original = self.ledger.read_bytes()
        self.ledger.unlink()
        for action, path in ((tool.begin_workflow, self.root / "start.json"),
                             (tool.finish_workflow, finish), (tool.record_report, finish)):
            with self.subTest(action=action.__name__):
                with self.assertRaisesRegex(ValueError, "field-report-ledger-missing"):
                    action(self.root, path)
                self.assertEqual(self.binding.read_bytes(), before)
                self.assertFalse(self.ledger.exists())
                self.assertEqual(tool.status(self.root)["reason"], "field-report-ledger-missing")

        self.ledger.write_bytes(original)
        self.assertEqual(tool.status(self.root)["reason"], "checkpoint-unreconciled")
        self.assertTrue(tool.finish_workflow(self.root, finish)["idempotent"])
        self.assertTrue(tool.status(self.root)["ok"])
        self.assertEqual(self.ledger.read_bytes(), original)
