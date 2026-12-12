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
import subprocess
import threading
import time
import urllib.error
import urllib.request

REPO = "nishantv-1/expert-ai-agents"
OWNER = "nishantv-1"
API = "https://api.github.com"
LABEL = "p1-02-authorized"
MARKER = "<!-- p1-02-execution:v1 -->"
ROOT = Path(__file__).resolve().parents[1]
PAYLOAD = {
    "repository": REPO,
    "authorization": "P1-02: execute once",
    "task": "write-poc-evidence",
}
EVIDENCE = "ChatGPT → GitHub → Codex: AUTOMATIC PASS\n"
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


def authorized(issue):
    """Fail closed: exact schema, owner, label, repo, open issue, no PRs."""
    if not isinstance(issue, dict):
        return False
    number = issue.get("number")
    try:
        body = json.loads(issue.get("body") or "")
    except (ValueError, TypeError):
        return False
    return (
        type(number) is int and number > 0
        and issue.get("repository_url") == API + "/repos/" + REPO
        and issue.get("html_url") == f"https://github.com/{REPO}/issues/{number}"
        and issue.get("state") == "open" and "pull_request" not in issue
        and issue.get("user", {}).get("login") == OWNER
        and issue.get("author_association") == "OWNER"
        and LABEL in [label.get("name") for label in issue.get("labels", [])]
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
    # No token in argv, stdin, or environment; raw model output is never logged/published.
    environment = {k: v for k, v in os.environ.items()
                   if not any(word in k.upper() for word in ("TOKEN", "SECRET", "PASSWORD", "API_KEY"))}
    command = [codex, "--no-daemon", "--ask-for-approval", "never", "exec", "--ephemeral",
               "--sandbox", "workspace-write", "--color", "never", "-C", str(workspace), prompt]
    process = subprocess.Popen(command, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               env=environment, start_new_session=True, pass_fds=(lock_fd,))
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
    if code != 0:
        raise RunnerError(f"Codex exited with code {code}")
    files = [p.relative_to(workspace).as_posix() for p in workspace.rglob("*")
             if ".git" not in p.relative_to(workspace).parts]
    artifact = workspace / "evidence.txt"
    if files != ["evidence.txt"] or artifact.is_symlink() or artifact.read_bytes() != EVIDENCE.encode():
        raise RunnerError("Artifact verification failed")
    return hashlib.sha256(artifact.read_bytes()).hexdigest()


def report(record):
    body = (f"{MARKER}\nP1-02 status: **{record['status']}**\n\n"
            f"Duration: {record.get('duration_seconds', 0):.2f} seconds.\n\n")
    if record["status"] == "passed":
        body += ("Verification: Codex exit 0; only `evidence.txt` exists outside Git metadata; "
                 "file is not a symlink; exact UTF-8 bytes and trailing newline checked.\n\n"
                 f"```text\n{EVIDENCE}```\nSHA-256: `{record['sha256']}`\n")
    elif record["status"] == "interrupted":
        body += UNCERTAIN_OUTCOME
    else:
        body += record.get("error", "Local execution failed; raw output withheld.")
    return body


def stopping(state_dir, stop_requested=None):
    return (state_dir / "paused").exists() or (stop_requested is not None and stop_requested.is_set())


def poll(github, state_dir, codex, timeout, lock_fd, stop_requested=None):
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
            if record["status"] == "interrupted":
                passed = False
            github.comment(int(key), report(record))
            record["reported"] = True
            save_state(state_dir, state)
    for candidate in github.pages(f"/issues?state=open&labels={LABEL}"):
        if stopping(state_dir, stop_requested):
            break
        if not authorized(candidate) or str(candidate["number"]) in state:
            continue
        number = candidate["number"]
        # Re-fetch immediately before claiming: labels/body may have changed since listing.
        issue = github.request("GET", f"/issues/{number}")
        if not authorized(issue):
            continue
        comments = github.pages(f"/issues/{number}/comments?")
        if any(MARKER in c.get("body", "") and c.get("user", {}).get("login") == OWNER
               for c in comments):
            continue
        if stopping(state_dir, stop_requested):
            break
        record = {"status": "running", "reported": False}
        state[str(number)] = record
        save_state(state_dir, state)  # Durable claim BEFORE publishing or starting Codex.
        started = time.monotonic()
        try:
            github.comment(number, f"{MARKER}\nP1-02 status: **running**\n\n"
                           "Authorization validated. Fixed task; no issue prose executed.")
            record["sha256"] = execute(codex, state_dir / "workspaces" / str(number), timeout, lock_fd)
            record["status"] = "passed"
        except subprocess.TimeoutExpired:
            record.update(status="failed", error="Execution timed out; process group terminated.")
        except RunnerError as error:
            record.update(status="failed", error=str(error))
        except (OSError, subprocess.SubprocessError):
            record.update(status="failed", error="Local execution failed; raw output withheld.")
        record["duration_seconds"] = round(time.monotonic() - started, 2)
        passed = passed and record["status"] == "passed"
        save_state(state_dir, state)
        github.comment(number, report(record))
        record["reported"] = True
        save_state(state_dir, state)
        print(f"Issue #{number}: {record['status']} ({record['duration_seconds']:.2f}s)", flush=True)
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Poll once and exit")
    parser.add_argument("--interval", type=int, default=30, help="Polling interval in seconds")
    parser.add_argument("--timeout", type=int, default=180, help="Codex timeout in seconds")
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
                    passed = poll(github, ROOT / ".poc-state", codex, args.timeout, lock_fd, stop_requested)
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
