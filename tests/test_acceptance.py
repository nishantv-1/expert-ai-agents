import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import poc_runner as runner
from test_poc_runner import FakeGitHub, issue, verified_execution


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.github = FakeGitHub()

    def poll(self):
        return runner.poll(self.github, self.root, "/existing/codex", 1, 0)

    def test_incomplete_payloads_are_rejected_without_claiming_or_echoing_content(self):
        payloads = ["not JSON", json.dumps(runner.PAYLOAD | {"command": "SIMULATED_SECRET"})]
        payloads += [json.dumps({key: value for key, value in runner.PAYLOAD.items() if key != missing})
                     for missing in runner.PAYLOAD]
        for payload in payloads:
            with self.subTest(payload=payload):
                self.github.issue["body"] = payload
                with mock.patch.object(runner, "execute") as execute:
                    self.assertFalse(self.poll())
                    execute.assert_not_called()
                self.assertFalse((self.root / "executions.json").exists())
                self.assertIn("DoR FAIL; DoD NOT RUN", self.github.comments[-1]["body"])
                self.assertNotIn("SIMULATED_SECRET", self.github.comments[-1]["body"])

    def test_unauthorized_or_malformed_metadata_fails_closed(self):
        for changes in [{"user": {"login": "attacker"}}, {"user": None}, {"labels": None},
                        {"labels": [None]}, {"author_association": "CONTRIBUTOR"}, {"state": "closed"}]:
            with self.subTest(changes=changes):
                self.github.issue = issue() | changes
                with mock.patch.object(runner, "execute") as execute:
                    self.assertFalse(self.poll())
                    execute.assert_not_called()
                self.assertFalse((self.root / "executions.json").exists())

    def test_wrong_repository_and_unsafe_numbers_never_receive_comments(self):
        for changes in [{"repository_url": "https://api.github.com/repos/attacker/repo"},
                        {"number": "2/../3"}, {"number": True}, {"pull_request": {}}]:
            with self.subTest(changes=changes):
                self.github.issue = issue() | changes
                with mock.patch.object(runner, "execute") as execute:
                    self.poll()
                    execute.assert_not_called()
                self.assertEqual(self.github.comments, [])

    def test_existing_workspace_rejects_before_claim_and_is_preserved(self):
        workspace = self.root / "workspaces/2"
        workspace.mkdir(parents=True)
        (workspace / "existing").write_text("retain")
        with mock.patch.object(runner, "execute") as execute:
            self.assertFalse(self.poll())
            execute.assert_not_called()
        self.assertEqual((workspace / "existing").read_text(), "retain")
        self.assertFalse((self.root / "executions.json").exists())

    def test_corrected_rejected_issue_can_execute_once(self):
        self.github.issue["body"] = "{}"
        self.assertFalse(self.poll())
        self.assertNotIn(runner.MARKER, self.github.comments[-1]["body"])
        self.github.issue = issue()
        with mock.patch.object(runner, "execute", side_effect=verified_execution) as execute:
            self.assertTrue(self.poll())
            self.poll()
            execute.assert_called_once()
        result = self.github.comments[-1]["body"]
        self.assertIn("DoR PASS; DoD PASS", result)
        self.assertIn("3/3 PASS", result)

    def test_no_success_without_each_mandatory_evidence_field(self):
        workspace = self.root / "workspaces/2"
        evidence = verified_execution(None, workspace, 1, 0)
        record = {"status": "passed", "dor_passed": True, **evidence}
        cases = [{key: value for key, value in record.items() if key != missing}
                 for missing in ("dor_passed", "exit_code", "sha256", "tests")]
        cases += [record | {"exit_code": False}, record | {"exit_code": 7},
                  record | {"tests": runner.DELIVERABLE_TESTS[:-1]}, record | {"sha256": "invented"}]
        for incomplete in cases:
            with self.subTest(record=incomplete):
                self.assertFalse(runner.done(incomplete, workspace))
                report = runner.report(incomplete, workspace)
                self.assertIn("DoD UNVERIFIED", report)
                self.assertNotIn("**passed**", report)
                self.assertNotIn("DoD PASS", report)

    def test_missing_changed_extra_and_symlinked_deliverables_cannot_be_reported_as_success(self):
        for kind in ("missing", "changed", "extra", "symlink"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(dir=self.root) as directory:
                workspace = Path(directory) / "workspace"
                record = {"status": "passed", "dor_passed": True,
                          **verified_execution(None, workspace, 1, 0)}
                artifact = workspace / "evidence.txt"
                if kind in {"missing", "symlink"}:
                    artifact.unlink()
                if kind == "changed":
                    artifact.write_text("false evidence")
                elif kind == "extra":
                    (workspace / "extra").touch()
                elif kind == "symlink":
                    target = self.root / "target"
                    target.write_bytes(runner.EVIDENCE.encode())
                    artifact.symlink_to(target)
                self.assertFalse(runner.done(record, workspace))
                self.assertNotIn("DoD PASS", runner.report(record, workspace))

    def test_fifo_is_rejected_without_blocking_on_read(self):
        workspace = self.root / "workspace"
        workspace.mkdir()
        os.mkfifo(workspace / "evidence.txt")
        code = ("from pathlib import Path\nfrom scripts import poc_runner as r\n"
                f"r.verify_deliverable(Path({str(workspace)!r}))\n")
        result = subprocess.run([sys.executable, "-c", code], cwd=runner.ROOT,
                                capture_output=True, text=True, timeout=5)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Artifact verification failed", result.stderr)

    def test_exit_success_alone_cannot_pass_dod(self):
        with mock.patch.object(runner, "execute", return_value={"exit_code": 0}):
            self.assertFalse(self.poll())
        self.assertEqual(runner.load_state(self.root)["2"]["status"], "failed")
        self.assertIn("DoD FAIL", self.github.comments[-1]["body"])
        self.assertNotIn("**passed**", self.github.comments[-1]["body"])

    def test_legacy_outcome_is_preserved_but_not_republished_as_verified(self):
        legacy = {"status": "passed", "reported": False, "sha256": "legacy-digest"}
        runner.save_state(self.root, {"2": legacy})
        with mock.patch.object(runner, "execute") as execute:
            self.assertFalse(self.poll())
            self.poll()
            execute.assert_not_called()
        saved = runner.load_state(self.root)["2"]
        self.assertEqual(saved, legacy | {"reported": True})
        self.assertIn("DoD UNVERIFIED", self.github.comments[-1]["body"])
        self.assertNotIn("**passed**", self.github.comments[-1]["body"])

    def test_reported_legacy_ledger_is_unchanged(self):
        runner.save_state(self.root, {"2": {"status": "passed", "reported": True, "sha256": "legacy-digest"}})
        before = (self.root / "executions.json").read_bytes()
        with mock.patch.object(runner, "execute") as execute:
            self.poll()
            execute.assert_not_called()
        self.assertEqual((self.root / "executions.json").read_bytes(), before)
        self.assertEqual(self.github.comments, [])

    def test_restart_after_deliverable_loss_reports_uncertainty_without_rerun(self):
        self.github.fail_result = True
        with mock.patch.object(runner, "execute", side_effect=verified_execution) as execute:
            with self.assertRaises(runner.RunnerError):
                self.poll()
            (self.root / "workspaces/2/evidence.txt").unlink()
            self.github.fail_result = False
            self.assertFalse(self.poll())
            execute.assert_called_once()
        self.assertIn("DoD UNVERIFIED", self.github.comments[-1]["body"])
        self.assertNotIn("**passed**", self.github.comments[-1]["body"])


if __name__ == "__main__":
    unittest.main()
