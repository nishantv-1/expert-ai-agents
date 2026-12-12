import contextlib
import io
import json
import os
from pathlib import Path
import plistlib
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from scripts import poc_control as control
from scripts import poc_runner as runner
from test_poc_runner import FakeGitHub, issue


class ControlTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for name, value in {"ROOT": self.root, "STATE": self.root / ".poc-state",
                            "PLIST": self.root / "LaunchAgents/agent.plist"}.items():
            patch = mock.patch.object(control, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(control.shutil, "which", return_value="/existing/tools/codex")
        patch.start()
        self.addCleanup(patch.stop)

    def test_start_installs_only_dedicated_agent_with_explicit_paths(self):
        with mock.patch.object(control, "service", return_value=(False, None)):
            with mock.patch.object(control, "launchctl") as launchctl:
                control.start()
        config = plistlib.loads(control.PLIST.read_bytes())
        self.assertTrue(config["RunAtLoad"])
        self.assertEqual(config["KeepAlive"], {"SuccessfulExit": False})
        self.assertEqual(config["WorkingDirectory"], str(self.root))
        self.assertTrue(Path(config["ProgramArguments"][0]).is_absolute())
        self.assertIn("/existing/tools", config["EnvironmentVariables"]["PATH"])
        self.assertEqual(set(config["EnvironmentVariables"]), {"PATH"})
        self.assertNotIn("caffeinate", str(config))
        self.assertIn(mock.call("bootstrap", f"gui/{os.getuid()}", str(control.PLIST)), launchctl.call_args_list)
        self.assertEqual(control.PLIST.stat().st_mode & 0o777, 0o600)

    def test_kickstart_timeout_exceeds_launchd_restart_throttle(self):
        with mock.patch.object(control.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)) as run:
            control.launchctl("kickstart", control.TARGET)
            self.assertEqual(run.call_args.kwargs["timeout"], 45)
            control.launchctl("print", control.TARGET)
            self.assertEqual(run.call_args.kwargs["timeout"], 15)

    def test_start_is_idempotent_for_running_service(self):
        control.PLIST.parent.mkdir(parents=True)
        control.PLIST.write_bytes(plistlib.dumps(control.configuration("/existing/tools/codex"), sort_keys=False))
        with mock.patch.object(control, "service", return_value=(True, 123)):
            with mock.patch.object(control, "launchctl") as launchctl:
                control.start()
        self.assertEqual(launchctl.call_args_list, [mock.call("enable", control.TARGET)])

    def test_stop_persists_pause_before_signaling_and_preserves_ledger(self):
        control.STATE.mkdir()
        runner.save_state(control.STATE, {"2": {"status": "running", "reported": False}})
        before = (control.STATE / "executions.json").read_bytes()
        def signal_service(*args, **kwargs):
            self.assertTrue((control.STATE / "paused").exists())
            self.assertEqual((control.STATE / "executions.json").read_bytes(), before)
            return subprocess.CompletedProcess([], 0)
        with mock.patch.object(control, "service", return_value=(True, 123)):
            with mock.patch.object(control, "launchctl", side_effect=signal_service) as launchctl:
                control.stop()
        launchctl.assert_called_once_with("kill", "SIGTERM", control.TARGET, required=False)

    def test_resume_refuses_to_restart_while_a_task_is_draining(self):
        control.STATE.mkdir()
        (control.STATE / "paused").touch()
        with mock.patch.object(control, "service", return_value=(True, 123)):
            with mock.patch.object(control, "launchctl") as launchctl:
                with self.assertRaisesRegex(runner.RunnerError, "still draining"):
                    control.start()
                launchctl.assert_not_called()
        self.assertTrue((control.STATE / "paused").exists())

    def test_resume_clears_pause_and_kickstarts_stopped_service(self):
        control.STATE.mkdir()
        (control.STATE / "paused").touch()
        control.PLIST.parent.mkdir(parents=True)
        control.PLIST.write_bytes(plistlib.dumps(control.configuration("/existing/tools/codex"), sort_keys=False))
        with mock.patch.object(control, "service", return_value=(True, None)):
            with mock.patch.object(control, "launchctl") as launchctl:
                control.start()
        self.assertFalse((control.STATE / "paused").exists())
        self.assertIn(mock.call("kickstart", control.TARGET), launchctl.call_args_list)
        self.assertNotIn("-k", str(launchctl.call_args_list))

    def test_status_reports_draining_and_ledger_without_credentials(self):
        control.STATE.mkdir()
        (control.STATE / "paused").touch()
        runner.save_state(control.STATE, {"2": {"status": "running", "reported": False}})
        output = io.StringIO()
        with mock.patch.object(control, "service", return_value=(True, 123)):
            with contextlib.redirect_stdout(output):
                control.status()
        status = json.loads(output.getvalue())
        self.assertEqual(status["state"], "stopping")
        self.assertEqual(status["ledger"], {"2": "running"})


class RunnerControlTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_pause_prevents_claim_after_authorization_read(self):
        github = FakeGitHub()
        def read(*args):
            (self.root / "paused").touch()
            return issue()
        github.request = mock.Mock(side_effect=read)
        with mock.patch.object(runner, "execute") as execute:
            runner.poll(github, self.root, "/existing/codex", 1, 0)
        execute.assert_not_called()
        self.assertFalse((self.root / "executions.json").exists())

    def test_paused_start_does_not_access_keychain(self):
        state = self.root / ".poc-state"
        state.mkdir()
        (state / "paused").touch()
        with mock.patch.object(runner, "ROOT", self.root), mock.patch.object(sys, "argv", ["runner", "--once"]):
            with mock.patch.object(runner.subprocess, "check_output", return_value=f"git@github-personal:{runner.REPO}.git".encode()):
                with mock.patch.object(runner.shutil, "which", return_value="/existing/codex"):
                    with mock.patch.object(runner, "keychain_token") as keychain:
                        self.assertEqual(runner.main(), 0)
                        keychain.assert_not_called()

    def test_caffeinate_start_failure_terminates_codex(self):
        executable = self.root / "fake-codex"
        executable.write_text(f"#!{sys.executable}\nimport time\ntime.sleep(30)\n")
        executable.chmod(0o700)
        real_popen = subprocess.Popen
        children = []
        def start(command, **kwargs):
            if command[0] == "/usr/bin/caffeinate":
                raise OSError("simulated failure")
            child = real_popen(command, **kwargs)
            if command[0] == str(executable):
                children.append(child)
            return child
        with runner.workspace_lock(self.root) as lock:
            with mock.patch.object(runner.subprocess, "Popen", side_effect=start):
                with self.assertRaises(OSError):
                    runner.execute(str(executable), self.root / "workspace", 5, lock)
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].returncode, -signal.SIGKILL)

    def test_sigterm_drains_active_task_and_saves_outcome_before_exit(self):
        code = (
            "import sys, time\nfrom pathlib import Path\nsys.path.insert(0, 'tests')\n"
            "from test_poc_runner import FakeGitHub, verified_execution\nfrom scripts import poc_runner as r\n"
            f"r.ROOT = Path({str(self.root)!r})\n"
            "r.subprocess.check_output = lambda *a, **k: b'git@github-personal:nishantv-1/expert-ai-agents.git'\n"
            "r.shutil.which = lambda *a: '/existing/codex'\n"
            "r.keychain_token = lambda: 'SIMULATED_SECRET'\nr.GitHub = lambda token: FakeGitHub()\n"
            "def execute(*args):\n"
            "    (r.ROOT / 'started').touch()\n    time.sleep(1)\n    return verified_execution(*args)\n"
            "r.execute = execute\nsys.argv = ['runner', '--interval', '1']\nsys.exit(r.main())\n"
        )
        process = subprocess.Popen([sys.executable, "-c", code], cwd=runner.ROOT,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 10
            while not (self.root / "started").exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue((self.root / "started").exists())
            process.send_signal(signal.SIGTERM)
            _, stderr = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, stderr)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
        state = runner.load_state(self.root / ".poc-state")["2"]
        self.assertEqual(state["status"], "passed")
        self.assertTrue(state["reported"])
        self.assertTrue(runner.done(state, self.root / ".poc-state/workspaces/2"))


if __name__ == "__main__":
    unittest.main()
