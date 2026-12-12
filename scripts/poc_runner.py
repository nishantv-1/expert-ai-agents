#!/usr/bin/env python3
"""Single-workspace, owner-authorized GitHub → Codex execution PoC (stdlib only)."""

import argparse
import contextlib
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import threading
import time
import urllib.error
import urllib.request

if __package__:
    from . import backend_tasks
else:
    import backend_tasks

REPO = "nishantv-1/expert-ai-agents"
OWNER = "nishantv-1"
API = "https://api.github.com"
LABEL = "p1-02-authorized"
MARKER = "<!-- p1-02-execution:v1 -->"
ACCEPTANCE_MARKER = "<!-- p1-06-acceptance:v1 -->"
ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = {
    "repository": REPO,
    "authorization": "P1-02: execute once",
    "task": "write-poc-evidence",
}
EVIDENCE = "ChatGPT → GitHub → Codex: AUTOMATIC PASS\n"
DELIVERABLE_TESTS = ["file inventory", "regular file", "exact UTF-8 bytes"]
MAX_API_RETRIES = 2
TRANSIENT_HTTP_CODES = {408, 429, 500, 502, 503, 504}
UNCERTAIN_OUTCOME = (
    "Execution interrupted before a verified outcome was saved. Task outcome is uncertain; "
    "automatic retry disabled. Manual review required."
)


class RunnerError(Exception):
    """Messages are static and safe to publish; never include subprocess/API output."""


class TransientAPIError(RunnerError):
    """A temporary API failure; a write may have been accepted by GitHub."""


def keychain_token():
    try:
        result = subprocess.run(
            ["/usr/bin/security", "find-generic-password", "-s",
             "expert-ai-agents-github", "-a", OWNER, "-w"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10,
            check=True,
        )
        token = result.stdout.decode().strip()
        if not token or any(c.isspace() for c in token):
            raise RunnerError("Invalid Keychain credential")
        return token
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise RunnerError("Keychain credential unavailable") from None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RunnerError("GitHub redirect refused")


class GitHub:
    def __init__(self, token):
        self._token = token
        self._opener = urllib.request.build_opener(NoRedirect)

    def request(self, method, path, data=None):
        # Callers supply only fixed paths and validated integer IDs, never issue URLs.
        request = urllib.request.Request(
            API + "/repos/" + REPO + path,
            data=None if data is None else json.dumps(data).encode(),
            method=method,
            headers={"Authorization": "Bearer " + self._token,
                     "Accept": "application/vnd.github+json",
                     "X-GitHub-Api-Version": "2022-11-28",
                     "Content-Type": "application/json", "User-Agent": "p1-02-poc"},
        )
        for attempt in range(MAX_API_RETRIES + 1):
            try:
                with self._opener.open(request, timeout=20) as response:
                    return json.load(response)
            except urllib.error.HTTPError as error:
                error.close()
                if error.code not in TRANSIENT_HTTP_CODES:
                    raise RunnerError(f"GitHub HTTP {error.code}") from None
                failure = f"GitHub HTTP {error.code}"
            except (OSError, http.client.HTTPException):
                failure = "GitHub request failed"
            except ValueError:
                # A malformed write response also leaves its acceptance uncertain.
                error_type = RunnerError if method == "GET" else TransientAPIError
                raise error_type("Invalid GitHub response") from None
            # Only reads are safe to repeat here. Comment writes reconcile first.
            if method != "GET" or attempt == MAX_API_RETRIES:
                raise TransientAPIError(failure) from None
            time.sleep(2 ** attempt)

    def pages(self, path):
        for page in range(1, 101):
            batch = self.request("GET", f"{path}&per_page=100&page={page}")
            if not isinstance(batch, list):
                raise RunnerError("Unexpected GitHub response")
            yield from batch
            if len(batch) < 100:
                return
        raise RunnerError("GitHub pagination limit reached")

    def comment(self, number, body):
        for attempt in range(MAX_API_RETRIES + 1):
            # Covers lost POST responses and a crash before reported=True was saved.
            # A failed read must propagate: never blindly retry an uncertain write.
            for comment in self.pages(f"/issues/{number}/comments?"):
                if (comment.get("body") == body
                        and comment.get("user", {}).get("login") == OWNER):
                    return comment
            try:
                return self.request("POST", f"/issues/{number}/comments", {"body": body})
            except TransientAPIError:
                if attempt == MAX_API_RETRIES:
                    raise
                time.sleep(2 ** attempt)


def repository_issue(issue):
    if not isinstance(issue, dict):
        return False
    number = issue.get("number")
    return (type(number) is int and number > 0
            and issue.get("repository_url") == API + "/repos/" + REPO
            and issue.get("html_url") == f"https://github.com/{REPO}/issues/{number}"
            and "pull_request" not in issue)


def authorized(issue):
    """Fail closed: exact schema, owner, label, repo, open issue, no PRs."""
    if not repository_issue(issue):
        return False
    try:
        body = json.loads(issue.get("body") or "")
    except (ValueError, TypeError):
        return False
    return (
        issue.get("state") == "open"
        and isinstance(issue.get("user"), dict)
        and issue["user"].get("login") == OWNER
        and issue.get("author_association") == "OWNER"
        and isinstance(issue.get("labels"), list)
        and LABEL in [label.get("name") for label in issue["labels"] if isinstance(label, dict)]
        and body == PAYLOAD
    )


@contextlib.contextmanager
def workspace_lock(state_dir):
    state_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (state_dir / "runner.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RunnerError("Another runner is active") from None
        yield lock.fileno()


def load_state(state_dir):
    path = state_dir / "executions.json"
    if not path.exists():
        return {}
    try:
        state = json.loads(path.read_text())
        if not isinstance(state, dict):
            raise ValueError()
        for key, record in state.items():
            if not key.isdecimal() or not isinstance(record, dict):
                raise ValueError()
            if record.get("status") not in {"running", "passed", "failed", "interrupted"}:
                raise ValueError()
        return state
    except (ValueError, OSError):
        raise RunnerError("Execution state unreadable; refusing to execute") from None


def save_state(state_dir, state):
    path = state_dir / "executions.tmp"
    with path.open("w") as stream:
        json.dump(state, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    path.replace(state_dir / "executions.json")
    directory = os.open(state_dir, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def execute(codex, workspace, timeout, lock_fd):
    workspace.mkdir(parents=True)  # An existing workspace is never reused.
    subprocess.run(["git", "init", "--quiet", str(workspace)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    prompt = (
        "This is the authorized P1-02 fixed smoke test. Create only evidence.txt "
        "in the working directory with exactly this UTF-8 content (one trailing newline):\n"
        + EVIDENCE + "Do not modify any other files, use network services, read credentials, "
        "commit, push, or spawn agents. Finish after writing the file."
    )
    run_codex(codex, workspace, timeout, lock_fd, prompt)
    return {"exit_code": 0, **verify_deliverable(workspace)}


def run_codex(codex, workspace, timeout, lock_fd, prompt, event_log=None, extra_args=(),
              execution_home=None, permission_profile=None):
    # No token in argv, stdin, or environment; raw model output is never logged/published.
    environment = {k: v for k, v in os.environ.items()
                   if not any(word in k.upper() for word in ("TOKEN", "SECRET", "PASSWORD", "API_KEY"))}
    if execution_home is not None:
        environment['CODEX_HOME'] = str(execution_home)
        environment['TMPDIR'] = str(execution_home / 'tmp')
    command = [codex, "--no-daemon", "--ask-for-approval", "never", "exec", "--ephemeral",
               "--sandbox", "workspace-write", "--color", "never", "-C", str(workspace), prompt]
    if permission_profile is not None:
        # Legacy --sandbox would override the named policy, including read denial.
        command[6:8] = ['-c', 'default_permissions=' + json.dumps(permission_profile)]
    command[-1:-1] = list(extra_args)
    stream = None
    if event_log is not None:
        command.insert(-1, "--json")
        stream = event_log.open("wb")
        event_log.chmod(0o600)
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL,
                                   stdout=stream if stream is not None else subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL,
                                   env=environment, start_new_session=True, pass_fds=(lock_fd,),
                                   **({"cwd": workspace} if execution_home is not None else {}))
    except BaseException:
        if stream is not None:
            stream.close()
        raise
    awake = None
    try:
        awake = subprocess.Popen(
            ["/usr/bin/caffeinate", "-i", "-w", str(process.pid)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env=environment,
        )
        code = process.wait(timeout=timeout)
    finally:
        # Also clean up background descendants after a normal exit; never leave
        # a writer running after releasing the single-workspace lock.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        if awake is not None:
            if awake.poll() is None:
                awake.terminate()
            try:
                awake.wait(timeout=5)
            except subprocess.TimeoutExpired:
                awake.kill()
                awake.wait()
        if stream is not None:
            stream.close()
    if code != 0:
        raise RunnerError(f"Codex exited with code {code}")


def verify_deliverable(workspace):
    """The fixed PoC's applicable tests; no issue-supplied test commands."""
    files = [p.relative_to(workspace).as_posix() for p in workspace.rglob("*")
             if ".git" not in p.relative_to(workspace).parts]
    artifact = workspace / "evidence.txt"
    if files != ["evidence.txt"] or not stat.S_ISREG(artifact.lstat().st_mode):
        raise RunnerError("Artifact verification failed")
    content = artifact.read_bytes()
    if content != EVIDENCE.encode():
        raise RunnerError("Artifact verification failed")
    return {"sha256": hashlib.sha256(content).hexdigest(), "tests": list(DELIVERABLE_TESTS)}


def done(record, workspace):
    if record.get("task_type") == backend_tasks.TASK:
        return backend_tasks.done(record, workspace)
    if (record.get("dor_passed") is not True or type(record.get("exit_code")) is not int
            or record["exit_code"] != 0 or record.get("tests") != DELIVERABLE_TESTS):
        return False
    try:
        return record.get("sha256") == verify_deliverable(workspace)["sha256"]
    except (OSError, RunnerError):
        return False


def report(record, workspace):
    if record.get("task_type") == backend_tasks.TASK:
        return backend_tasks.report(record, workspace)
    verified = record["status"] == "passed" and done(record, workspace)
    status = "uncertain" if record["status"] == "passed" and not verified else record["status"]
    body = (f"{MARKER}\nP1-02 status: **{status}**\n\n"
            f"Duration: {record.get('duration_seconds', 0):.2f} seconds.\n\n")
    if verified:
        body += ("Acceptance: DoR PASS; DoD PASS. Applicable tests: 3/3 PASS "
                 "(file inventory, regular file, exact UTF-8 bytes).\n\n"
                 "Verification: Codex exit 0; only `evidence.txt` exists outside Git metadata; "
                 "file is not a symlink; exact UTF-8 bytes and trailing newline checked.\n\n"
                 f"```text\n{EVIDENCE}```\nSHA-256: `{record['sha256']}`\n")
    elif status == "uncertain":
        body += ("Acceptance: DoD UNVERIFIED; deliverable or execution/test evidence missing or changed. "
                 "No success claimed; automatic retry disabled. Manual review required.")
    elif status == "interrupted":
        body += "Acceptance: DoD UNVERIFIED; no success claimed. " + UNCERTAIN_OUTCOME
    else:
        body += "Acceptance: DoD FAIL. " + record.get("error", "Local execution failed; raw output withheld.")
    return body


def stopping(state_dir, stop_requested=None):
    return (state_dir / "paused").exists() or (stop_requested is not None and stop_requested.is_set())


def poll(github, state_dir, codex, timeout, lock_fd, stop_requested=None, development=False):
    state = load_state(state_dir)
    passed = True
    # Persist ALL interrupted claims before the first API call can fail.
    recovered = False
    for record in state.values():
        if record["status"] == "running":
            record.update(status="interrupted", reported=False)
            recovered = True
    if recovered:
        save_state(state_dir, state)
    # Recover reporting after a crash/API outage without ever re-executing a task.
    for key, record in state.items():
        if not record.get("reported"):
            workspace = state_dir / "workspaces" / key
            if record["status"] == "interrupted" or (record["status"] == "passed" and not done(record, workspace)):
                passed = False
            github.comment(int(key), report(record, workspace))
            record["reported"] = True
            save_state(state_dir, state)
    label = backend_tasks.LABEL if development else LABEL
    for candidate in github.pages(f"/issues?state=open&labels={label}"):
        is_development = development
        if stopping(state_dir, stop_requested):
            break
        if not repository_issue(candidate) or str(candidate["number"]) in state:
            continue
        number = candidate["number"]
        # Re-fetch immediately before claiming: labels/body may have changed since listing.
        issue = github.request("GET", f"/issues/{number}")
        if not repository_issue(issue) or issue["number"] != number:
            continue
        body = None
        rejection = None
        try:
            if is_development:
                body = backend_tasks.payload(issue, ROOT, REPO, OWNER)
                if body:
                    backend_tasks.preflight(ROOT, body)
        except backend_tasks.DevelopmentError as error:
            body = None
            rejection = str(error)
        if (is_development and not body) or (not is_development and not authorized(issue)):
            if is_development:
                github.comment(number, f"{ACCEPTANCE_MARKER}\n"
                               + (rejection or "DoR FAIL: owner authorization and the locally approved development payload required.")
                               + " DoD NOT RUN. No task executed.")
            else:
                github.comment(number, f"{ACCEPTANCE_MARKER}\nAcceptance: DoR FAIL; DoD NOT RUN. "
                               "Owner authorization, an open issue, the authorization label and "
                               "the exact fixed task JSON are required. No task executed.")
            passed = False
            continue
        if is_development and any(r.get("task_id") == body["task_id"] for r in state.values()):
            github.comment(number, f"{ACCEPTANCE_MARKER}\nDoR FAIL; task ID already claimed; no execution.")
            passed = False
            continue
        comments = github.pages(f"/issues/{number}/comments?")
        marker = backend_tasks.MARKER if is_development else MARKER
        if any(marker in c.get("body", "") and c.get("user", {}).get("login") == OWNER
               for c in comments):
            continue
        workspace = state_dir / "workspaces" / str(number)
        if workspace.exists() or workspace.is_symlink():
            github.comment(number, f"{ACCEPTANCE_MARKER}\nAcceptance: DoR FAIL; DoD NOT RUN. "
                           "Task workspace already exists; automatic reuse is forbidden. No task executed.")
            passed = False
            continue
        if stopping(state_dir, stop_requested):
            break
        record = {"status": "running", "reported": False, "dor_passed": True}
        if is_development:
            record.update(task_type=backend_tasks.TASK, task_id=body["task_id"], pinned_base=body["base_commit"], target=body["target"])
        state[str(number)] = record
        save_state(state_dir, state)  # Durable claim BEFORE publishing or starting Codex.
        started = time.monotonic()
        try:
            github.comment(number, f"{marker}\n{'P2-02' if is_development else 'P1-02'} status: **running**\n\n"
                           + ("Acceptance: DoR PASS; DoD PENDING. Locally approved task scope only." if is_development
                              else "Acceptance: DoR PASS; DoD PENDING. Fixed task; no issue prose executed."))
            if is_development:
                fresh = github.request("GET", f"/issues/{number}")
                if (not repository_issue(fresh) or fresh["number"] != number
                        or backend_tasks.payload(fresh, ROOT, REPO, OWNER) != body):
                    raise RunnerError("Authorization changed before development execution")
                result = backend_tasks.execute(ROOT, body, workspace, codex, timeout, lock_fd, run_codex)
                evidence = {"exit_code": 0, "development": result}
            else:
                evidence = execute(codex, workspace, timeout, lock_fd)
            if not isinstance(evidence, dict):
                raise RunnerError("DoD failed: execution evidence missing")
            record.update({key: evidence.get(key) for key in
                           (("exit_code", "development") if is_development else ("exit_code", "sha256", "tests"))})
            if not done(record, workspace):
                raise RunnerError("DoD failed: deliverable or applicable test evidence missing")
            record["status"] = "passed"
        except subprocess.TimeoutExpired:
            record.update(status="failed", error="Execution timed out; process group terminated.")
        except (RunnerError, backend_tasks.DevelopmentError) as error:
            record.update(status="failed", error=str(error))
        except (OSError, subprocess.SubprocessError):
            record.update(status="failed", error="Local execution failed; raw output withheld.")
        record["duration_seconds"] = round(time.monotonic() - started, 2)
        passed = passed and record["status"] == "passed"
        save_state(state_dir, state)
        if record["status"] == "passed" and not done(record, workspace):
            passed = False
        github.comment(number, report(record, state_dir / "workspaces" / str(number)))
        record["reported"] = True
        save_state(state_dir, state)
        print(f"Issue #{number}: result published ({record['duration_seconds']:.2f}s)", flush=True)
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Poll once and exit")
    parser.add_argument("--interval", type=int, default=30, help="Polling interval in seconds")
    parser.add_argument("--timeout", type=int, default=180, help="Codex timeout in seconds")
    parser.add_argument("--development", action="store_true", help="Opt in to the locally allowlisted backend fixture")
    args = parser.parse_args()
    if args.interval < 1 or args.timeout < 1:
        parser.error("interval and timeout must be positive")
    stop_requested = threading.Event()
    previous_handlers = {sig: signal.signal(sig, lambda *_: stop_requested.set())
                         for sig in (signal.SIGTERM, signal.SIGINT)}
    try:
        # Fixed root and origin: no flags permitting another repo or state location.
        remote = subprocess.check_output(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                                         stderr=subprocess.DEVNULL, timeout=10).decode().strip()
        if remote not in {f"git@github-personal:{REPO}.git", f"git@github.com:{REPO}.git",
                          f"https://github.com/{REPO}.git"}:
            raise RunnerError("Repository origin is not authorized")
        codex = shutil.which("codex")
        if not codex:
            raise RunnerError("Existing Codex executable not found")
        with workspace_lock(ROOT / ".poc-state") as lock_fd:
            if stopping(ROOT / ".poc-state", stop_requested):
                print("Runner paused; execution ledger retained", flush=True)
                return 0
            github = GitHub(keychain_token())
            print("Runner ready: Keychain credential loaded", flush=True)
            while not stopping(ROOT / ".poc-state", stop_requested):
                try:
                    passed = poll(github, ROOT / ".poc-state", codex, args.timeout, lock_fd, stop_requested, args.development)
                except RunnerError as error:
                    print(str(error), flush=True)
                    if args.once:
                        return 1
                if args.once:
                    return 0 if passed else 1
                stop_requested.wait(args.interval)
            print("Runner stopped safely; execution ledger retained", flush=True)
            return 0
    except RunnerError as error:
        print(str(error), flush=True)
        return 1
    except (OSError, subprocess.SubprocessError):
        print("Local runner failure; raw output withheld", flush=True)
        return 1
    except KeyboardInterrupt:
        return 130
    finally:
        for sig, handler in previous_handlers.items():
            signal.signal(sig, handler)


if __name__ == "__main__":
    raise SystemExit(main())
