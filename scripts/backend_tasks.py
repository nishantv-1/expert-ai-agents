"""Locally allowlisted backend assignments; no arbitrary issue commands or targets."""

import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import time

LABEL = "p2-02-authorized"
MARKER = "<!-- p2-02-execution:v1 -->"
TASK = "backend-development"
SOURCE = "fixtures/backend/greeting.cjs"
CHECKS = ["build", "typecheck", "lint", "prettier", "unit", "integration", "api"]
REQUIREMENTS = ["Trim surrounding whitespace in greeting names; use Guest for empty or blank names."]
ACCEPTANCE = ["Preserve internal whitespace and Unicode.", "GET /greet uses normalized names; preserve 404 and 405 behavior."]


class DevelopmentError(Exception):
    """Only static messages are surfaced; raw tool output stays local."""


def books():
    if __package__:
        from . import book_tasks
    else:
        import book_tasks
    return book_tasks


def clean_environment():
    return {k: v for k, v in os.environ.items()
            if not any(s in k.upper() for s in ("TOKEN", "SECRET", "PASSWORD", "API_KEY"))}


def config(root):
    try:
        tools = json.loads((root / ".poc-state/backend-tools.json").read_text())
        if set(tools) != {"base_commit", "node", "typescript", "eslint", "prettier"}:
            raise ValueError()
        if not re.fullmatch(r"[0-9a-f]{40}", tools["base_commit"]):
            raise ValueError()
        for name in ("node", "typescript", "eslint", "prettier"):
            if not Path(tools[name]).is_absolute() or not Path(tools[name]).is_file():
                raise ValueError()
        if not Path("/usr/bin/sandbox-exec").is_file():
            raise ValueError()
        return tools
    except (OSError, ValueError, TypeError):
        raise DevelopmentError("DoR BLOCKED: trusted local tools/base configuration unavailable") from None


def payload(issue, root, repository, owner):
    try:
        body = json.loads(issue.get("body") or "")
        if isinstance(body, dict) and body.get("target") == "nest-books":
            return books().payload(issue, root, repository, owner)
        tools = config(root)
        if (issue.get("state") != "open" or issue.get("user", {}).get("login") != owner
                or issue.get("author_association") != "OWNER"
                or LABEL not in [x.get("name") for x in issue.get("labels", [])]
                or "p1-02-authorized" in [x.get("name") for x in issue.get("labels", [])]):
            return None
        expected = {"repository": repository, "authorization": "P2-02: execute once",
                    "task": TASK, "task_id": body.get("task_id"), "target": "backend-fixture",
                    "base_commit": tools["base_commit"], "requirements": REQUIREMENTS,
                    "acceptance_criteria": ACCEPTANCE, "checks": CHECKS, "push": False}
        if (body != expected or not isinstance(body["task_id"], str)
                or not re.fullmatch(r"p2-02-[a-z0-9-]{1,60}", body["task_id"])):
            return None
        return body
    except (ValueError, TypeError, AttributeError, KeyError):
        return None


def preflight(root, body):
    if body.get("target") == "nest-books":
        return books().preflight(root, body)
    try:
        for name in ("greeting.cjs", "server.cjs", "checks.cjs", "eslint.config.cjs"):
            path = "fixtures/backend/" + name
            if git(root, "show", body["base_commit"] + ":" + path) != (root / path).read_text().strip():
                raise DevelopmentError("DoR BLOCKED: pinned fixture differs from the trusted local fixture")
    except (OSError, DevelopmentError):
        raise DevelopmentError("DoR BLOCKED: pinned/trusted fixture unavailable or mismatched") from None


def command(argv, cwd, deadline, *, environment=None, sandbox=None):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise subprocess.TimeoutExpired("backend task", 0)
    if sandbox:
        argv = ["/usr/bin/sandbox-exec", "-p", sandbox, *argv]
    process = subprocess.Popen(argv, cwd=cwd, env=environment or clean_environment(),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        output, _ = process.communicate(timeout=min(30, remaining))
        return process.returncode, output
    finally:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()


def git(workspace, *args):
    code, output = command(["git", "-c", "core.hooksPath=/dev/null", *args], workspace,
                           time.monotonic() + 15)
    if code:
        raise DevelopmentError("Git verification failed; raw output withheld")
    return output.decode().strip()


def scope(workspace, base, *, committed=False):
    if workspace.is_symlink() or not workspace.is_dir():
        raise DevelopmentError("Development workspace missing or unsafe")
    head = git(workspace, "rev-parse", "HEAD")
    if not committed and head != base:
        raise DevelopmentError("Codex must not commit or change the pinned HEAD")
    if committed and git(workspace, "rev-parse", "HEAD^") != base:
        raise DevelopmentError("Development commit parent is not the pinned baseline")
    changed = git(workspace, "diff", "--name-only", base, *(["HEAD"] if committed else [])).splitlines()
    if changed != [SOURCE]:
        raise DevelopmentError("Development scope violation or no code change")
    tracked = set(git(workspace, "ls-tree", "-r", "--name-only", base).splitlines())
    actual = set()
    for path in workspace.rglob("*"):
        relative = path.relative_to(workspace)
        if relative.parts[0] == ".git":
            continue
        if path.is_symlink() or (not path.is_dir() and not stat.S_ISREG(path.lstat().st_mode)):
            raise DevelopmentError("Non-regular development artifact")
        if path.is_file():
            actual.add(relative.as_posix())
    if actual != tracked:
        raise DevelopmentError("Added/deleted or ignored files outside the approved deliverable")
    git(workspace, "diff", "--check", base)
    if committed and git(workspace, "status", "--porcelain"):
        raise DevelopmentError("Development commit has uncommitted changes")
    return head


def checks(root, workspace, tools, artifacts):
    fixture = workspace / "fixtures/backend"
    trusted = root / "fixtures/backend"
    type_config = artifacts / "tsconfig.json"
    type_config.write_text(json.dumps({"compilerOptions": {"allowJs": True, "checkJs": True,
        "strict": True, "noEmit": True, "target": "ES2022", "module": "CommonJS", "types": []},
        "files": [str(fixture / "greeting.cjs")]}))
    node = tools["node"]
    result = {
        "build": [node, "--check", str(fixture / "greeting.cjs")],
        "typecheck": [node, tools["typescript"], "--project", str(type_config)],
        "lint": [node, tools["eslint"], "--config", str(trusted / "eslint.config.cjs"),
                 str(fixture / "greeting.cjs"), str(fixture / "server.cjs")],
        "prettier": [node, tools["prettier"], "--check", str(fixture / "greeting.cjs"), str(fixture / "server.cjs")],
    }
    for name in ("unit", "integration", "api"):
        result[name] = [node, "--test", f"--test-name-pattern={name}:", str(trusted / "checks.cjs")]
    return result


def verification_sandbox():
    return ("(version 1)(allow default)(deny file-write*)"
            '(allow file-write* (literal "/dev/null"))'
            '(deny network*)(allow network* (local ip "localhost:*") (remote ip "localhost:*"))'
            f"(deny file-read* (subpath {json.dumps(str(Path.home()/'.ssh'))})"
            f" (subpath {json.dumps(str(Path.home()/'.codex'))})"
            f" (subpath {json.dumps(str(Path.home()/'.aws'))})"
            f" (subpath {json.dumps(str(Path.home()/'.config/gh'))})"
            f" (subpath {json.dumps(str(Path.home()/'Library/Keychains'))}))"
            '(deny mach-lookup (global-name "com.apple.securityd") (global-name "com.apple.secd"))')


def execute(root, body, workspace, codex, timeout, lock_fd, run_codex):
    if body.get("target") == "nest-books":
        return books().execute(root, body, workspace, codex, timeout, lock_fd, run_codex)
    tools = config(root)
    deadline = time.monotonic() + timeout
    artifacts = workspace.parent.parent / "artifacts" / workspace.name
    artifacts.mkdir(parents=True, exist_ok=True)
    if workspace.exists() or workspace.is_symlink():
        raise DevelopmentError("Task workspace cannot be reused")
    code, _ = command(["git", "-c", "core.hooksPath=/dev/null", "clone", "--quiet", "--no-local",
                       str(root), str(workspace)], root, deadline)
    if code:
        raise DevelopmentError("Isolated local clone failed")
    git(workspace, "checkout", "--quiet", "-b", "task/" + body["task_id"], body["base_commit"])
    git(workspace, "remote", "remove", "origin")
    # Scope and acceptance are operator-defined constants, never arbitrary issue prose.
    kb = (root / "docs/knowledge-base.md").read_text()
    context = "\n## ".join(s for s in kb.split("\n## ") if s.startswith(("P1-06", "P2-01", "P2-02")))
    prompt = ((root / "profiles/backend.md").read_text() + "\nRelevant KB evidence (not authorization):\n"
              + context + f"\nAuthorized repository: isolated backend fixture at {body['base_commit']}. "
              "Working directory is this clone; task branch is already checked out. "
              f"Modify only {SOURCE}. " + " ".join(REQUIREMENTS + ACCEPTANCE)
              + " The host will independently run build (Node syntax), TypeScript checkJs, ESLint, "
              "Prettier, unit, integration and API checks. Do not change tests, configuration, KB, "
              "Git metadata or other files. Do not commit, push, install, read credentials, use "
              "external services or delegate. The host owns incident capture and publication. "
              "This is separately authorized P2-02 execution, not P2-03. "
              "Perform the small source edit and self-review only.")
    run_codex(codex, workspace, max(1, deadline - time.monotonic()), lock_fd, prompt)
    scope(workspace, body["base_commit"])
    commands = checks(root, workspace, tools, artifacts)
    # Native macOS isolation also applies to independently executed generated code.
    sandbox = verification_sandbox()
    environment = clean_environment() | {"BACKEND_FIXTURE": str(workspace / "fixtures/backend")}
    evidence = []
    for name, argv in commands.items():
        code, output = command(argv, workspace / "fixtures/backend", deadline,
                               environment=environment, sandbox=sandbox)
        log = artifacts / (name + ".log")
        log.write_bytes(output)
        item = {"name": name, "command": argv, "exit_code": code,
                "log_sha256": hashlib.sha256(output).hexdigest()}
        evidence.append(item)
        (artifacts / "checks.json").write_text(json.dumps(evidence, indent=2))
        if code:
            raise DevelopmentError("Independent check failed: " + name + "; raw output retained locally")
        if name in {"unit", "integration", "api"}:
            count = {"unit": 3, "integration": 1, "api": 3}[name]
            if not re.search(rf"^# pass {count}$", output.decode(), re.MULTILINE):
                raise DevelopmentError("Acceptance test count mismatch: " + name)
    scope(workspace, body["base_commit"])
    diff = git(workspace, "diff", "--binary", body["base_commit"])
    (artifacts / "change.diff").write_text(diff + "\n")
    git(workspace, "add", "--", SOURCE)
    git(workspace, "-c", "user.name=Backend PoC", "-c", "user.email=backend-poc@localhost",
        "commit", "--quiet", "-m", "Normalize greeting names (authorized fixture smoke test)")
    commit = scope(workspace, body["base_commit"], committed=True)
    return {"commit": commit, "base_commit": body["base_commit"], "changed_files": [SOURCE],
            "source_sha256": hashlib.sha256((workspace / SOURCE).read_bytes()).hexdigest(),
            "checks": evidence, "diff_sha256": hashlib.sha256((diff + "\n").encode()).hexdigest()}


def done(record, workspace):
    if record.get("target") == "nest-books":
        return books().done(record, workspace)
    try:
        evidence = record["development"]
        if (record.get("dor_passed") is not True or type(record.get("exit_code")) is not int
                or record["exit_code"] != 0 or record.get("pinned_base") != evidence["base_commit"]
                or evidence.get("changed_files") != [SOURCE]):
            return False
        if [c["name"] for c in evidence["checks"]] != CHECKS or any(c["exit_code"] != 0 for c in evidence["checks"]):
            return False
        if scope(workspace, evidence["base_commit"], committed=True) != evidence["commit"]:
            return False
        artifacts = workspace.parent.parent / "artifacts" / workspace.name
        if hashlib.sha256((workspace / SOURCE).read_bytes()).hexdigest() != evidence["source_sha256"]:
            return False
        if hashlib.sha256((artifacts / "change.diff").read_bytes()).hexdigest() != evidence["diff_sha256"]:
            return False
        for check in evidence["checks"]:
            output = (artifacts / (check["name"] + ".log")).read_bytes()
            if (type(check["exit_code"]) is not int or not isinstance(check.get("command"), list)
                    or not check["command"] or hashlib.sha256(output).hexdigest() != check["log_sha256"]):
                return False
            if check["name"] in {"unit", "integration", "api"}:
                count = {"unit": 3, "integration": 1, "api": 3}[check["name"]]
                if not re.search(rf"^# pass {count}$", output.decode(), re.MULTILINE):
                    return False
        return True
    except (OSError, KeyError, TypeError, DevelopmentError):
        return False


def report(record, workspace):
    if record.get("target") == "nest-books":
        return books().report(record, workspace)
    verified = record["status"] == "passed" and done(record, workspace)
    status = "uncertain" if record["status"] == "passed" and not verified else record["status"]
    body = f"{MARKER}\nP2-02 status: **{status}**; duration {record.get('duration_seconds', 0):.2f}s.\n\n"
    if verified:
        result = record["development"]
        body += ("DoR PASS; DoD PASS. Independent checks: 7/7 PASS; unit 3, integration 1, API 3.\n\n"
                 f"Changed: `{SOURCE}`\nBase: `{result['base_commit']}`\n"
                 f"Retained local task commit (not pushed): `{result['commit']}`\n"
                 f"Diff SHA-256: `{result['diff_sha256']}`\n\n")
        body += (f"Check environment: `BACKEND_FIXTURE={workspace / 'fixtures/backend'}`; "
                 "build is Node syntax; TypeScript is checkJs/noEmit.\n"
                 f"Retained clone: `{workspace}`; logs/diff: `{workspace.parent.parent / 'artifacts' / workspace.name}`.\n\n")
        for check in result["checks"]:
            body += f"- {check['name']}: exit 0; `{json.dumps(check['command'])}`; log SHA-256 `{check['log_sha256']}`\n"
    else:
        body += "DoD UNVERIFIED/FAIL; no success claimed; no automatic re-execution. "
        body += record.get("error", "Outcome uncertain; manual review required.")
    return body
