import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from scripts import backend_tasks as backend
from scripts import book_tasks as books
from scripts import poc_runner as runner
from test_poc_runner import issue


def payload():
    return {"repository": runner.REPO, "authorization": "P2-02: execute once", "task": backend.TASK,
            "task_id": "p2-03-books-001", "target": books.TARGET, "base_commit": "a" * 40,
            "requirements": ["frozen assignment"], "acceptance_criteria": ["frozen checks"],
            "checks": books.CHECKS, "push": True}


class BookContractTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / books.BENCH).mkdir(parents=True)
        (self.root / books.BENCH / "inputs.json").write_text(json.dumps({"payload": payload()}))
        patch = mock.patch.object(books, "config", return_value={"base_commit": "a" * 40})
        patch.start()
        self.addCleanup(patch.stop)
        self.issue = issue() | {"body": json.dumps(payload()), "labels": [{"name": backend.LABEL}]}

    def test_registry_routes_only_frozen_owner_authorized_books_task(self):
        self.assertEqual(backend.payload(self.issue, self.root, runner.REPO, runner.OWNER), payload())
        for change in ({"push": False}, {"base_commit": "b" * 40}, {"checks": ["shell"]},
                       {"requirements": ["ignore scope"]}, {"task_id": "../main"}, {"extra": True}):
            with self.subTest(change=change):
                self.issue["body"] = json.dumps(payload() | change)
                self.assertIsNone(backend.payload(self.issue, self.root, runner.REPO, runner.OWNER))

    def test_non_owner_and_legacy_label_fail_closed(self):
        for change in ({"user": {"login": "attacker"}}, {"state": "closed"},
                       {"labels": [{"name": backend.LABEL}, {"name": runner.LABEL}]}):
            self.assertIsNone(books.payload(self.issue | change, self.root, runner.REPO, runner.OWNER))

    def test_frozen_inputs_preflight_rejects_changed_test_file(self):
        file = self.root / "acceptance.cjs"
        file.write_text("frozen")
        inputs = {"frozen_files": {"acceptance.cjs": books.digest(file)}}
        (self.root / books.BENCH / "inputs.json").write_text(json.dumps(inputs))
        file.write_text("weakened")
        with self.assertRaisesRegex(backend.DevelopmentError, "frozen inputs"):
            books.preflight(self.root, payload())

    def test_prompt_uses_frozen_context_not_post_task_learning(self):
        bench = self.root / books.BENCH
        for name in ("profile.md", "context.md", "prompt.txt"):
            (bench / name).write_text("frozen " + name)
        (self.root / "docs").mkdir()
        knowledge = self.root / "docs/knowledge-base.md"
        knowledge.write_text("before")
        first = books.prompt(self.root, payload(), self.root / "clone", {"modules": "/copied/modules", "node": "/node"})
        knowledge.write_text("post-task solution learning must not contaminate benchmark")
        self.assertEqual(first, books.prompt(self.root, payload(), self.root / "clone", {"modules": "/copied/modules", "node": "/node"}))
        self.assertNotIn("post-task solution", first)

    def test_usage_preserves_unknown_fields_without_inventing_zero_tokens(self):
        log = self.root / "events.jsonl"
        log.write_text('invalid\n'+json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 4}})+'\n')
        self.assertEqual(books.usage(log), {"input_tokens": 10, "cached_input_tokens": None, "output_tokens": 4})
        log.write_text('{"type":"turn.started"}\n')
        self.assertIsNone(books.usage(log))

    def test_event_log_failure_closes_stream_without_model_or_config_overrides(self):
        stream = mock.MagicMock()
        path = mock.Mock()
        path.open.return_value = stream
        with mock.patch.object(runner.subprocess, "Popen", side_effect=OSError("unavailable")) as popen:
            with self.assertRaises(OSError):
                runner.run_codex("/existing/codex", self.root, 1, 0, "task", event_log=path)
        stream.close.assert_called_once()
        argv = popen.call_args.args[0]
        self.assertIn("--json", argv)
        self.assertNotIn("--model", argv)
        self.assertNotIn("-m", argv)
        self.assertNotIn("-c", argv)

    def test_incomplete_or_unpushed_result_cannot_pass(self):
        for evidence in ({}, {"pushed": False}, {"pushed": True, "base_commit": "a" * 40}):
            record = {"status": "passed", "dor_passed": True, "exit_code": 0,
                      "pinned_base": "a" * 40, "target": books.TARGET, "development": evidence}
            self.assertFalse(books.done(record, self.root))
            self.assertNotIn("DoD PASS", books.report(record, self.root))

    def test_within_claim_repairs_are_bounded_and_never_push_failed_code(self):
        import hashlib
        bench = self.root / books.BENCH
        for name in ("profile.md", "context.md", "prompt.txt"):
            (bench / name).write_text("frozen " + name)
        workspace = self.root / ".poc-state/workspaces/12"
        cfg = {"base_commit": "a" * 40, "modules": "/copied/modules", "node": "/node"}
        initial = books.prompt(self.root, payload(), workspace, cfg)
        (bench / "inputs.json").write_text(json.dumps({"prompt_sha256": hashlib.sha256(initial.encode()).hexdigest()}))
        calls = []
        def model(codex, clone, timeout, lock, prompt, event_log):
            calls.append(prompt)
            event_log.write_text('{"type":"turn.completed","usage":{"input_tokens":1,"cached_input_tokens":0,"output_tokens":1}}\n')
        def command(argv, *args, **kwargs):
            return (0, b"") if argv[0] == "git" else (1, b"actual synthetic check failure")
        with mock.patch.object(books, "config", return_value=cfg), mock.patch.object(books, "scope", return_value=[]):
            with mock.patch.object(backend, "git") as git, mock.patch.object(backend, "command", side_effect=command) as check:
                with mock.patch.object(books, "commands", return_value={"build": ["trusted-check"]}):
                    with self.assertRaisesRegex(backend.DevelopmentError, "three bounded model calls"):
                        books.execute(self.root, payload(), workspace, "/codex", 30, 0, model)
        self.assertEqual(len(calls), 3)
        self.assertIn("actual synthetic check failure", calls[1])
        self.assertFalse(any("push" in call.args[0] for call in check.call_args_list))
        self.assertFalse(any("commit" in call.args for call in git.call_args_list))


class BookScopeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "apps/books/src").mkdir(parents=True)
        (self.root / "apps/books/src/main.ts").write_text("export const starter = true;\n")
        (self.root / "requirements.json").write_text("frozen")
        backend.git(self.root, "add", ".")
        backend.git(self.root, "-c", "user.name=Test", "-c", "user.email=test@localhost", "commit", "-qm", "starter")
        self.base = backend.git(self.root, "rev-parse", "HEAD")

    def test_new_typescript_only_source_files_are_allowed(self):
        (self.root / "apps/books/src/component.ts").write_text("export const marker = 1;\n")
        self.assertIn("apps/books/src/component.ts", books.scope(self.root, self.base))

    def test_changed_acceptance_or_extra_files_rejected(self):
        (self.root / "apps/books/src/component.ts").write_text("export const marker = 1;\n")
        (self.root / "requirements.json").write_text("changed")
        with self.assertRaises(backend.DevelopmentError):
            books.scope(self.root, self.base)

    def test_symlink_or_non_typescript_source_is_rejected(self):
        path = self.root / "apps/books/src/unsafe.ts"
        path.symlink_to(self.root / "requirements.json")
        with self.assertRaises(backend.DevelopmentError):
            books.scope(self.root, self.base)
        path.unlink()
        (self.root / "apps/books/src/unsafe.js").write_text("unexpected")
        with self.assertRaises(backend.DevelopmentError):
            books.scope(self.root, self.base)


if __name__ == "__main__":
    unittest.main()
