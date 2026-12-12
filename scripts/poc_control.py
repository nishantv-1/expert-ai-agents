#!/usr/bin/env python3
"""Install/control only this repository's dedicated macOS login agent."""

import argparse
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys

if __package__:
    from .poc_runner import ROOT, RunnerError, load_state
else:
    from poc_runner import ROOT, RunnerError, load_state

LABEL = "com.nishantv.expert-ai-agents"
STATE = ROOT / ".poc-state"
PLIST = Path.home() / "Library" / "LaunchAgents" / (LABEL + ".plist")
TARGET = f"gui/{os.getuid()}/{LABEL}"


def launchctl(*args, required=True):
    # kickstart may wait for this agent's 30-second restart throttle.
    timeout = 45 if args[0] == "kickstart" else 15
    result = subprocess.run(["/bin/launchctl", *args], capture_output=True, text=True, timeout=timeout)
    if required and result.returncode:
        raise RunnerError("launchctl operation failed; check the dedicated service with status")
    return result


def service():
    result = launchctl("print", TARGET, required=False)
    pid = re.search(r"^\s*pid = (\d+)$", result.stdout, re.MULTILINE)
    return result.returncode == 0, int(pid.group(1)) if pid else None


def configuration(codex):
    return {
        "Label": LABEL,
        "ProgramArguments": [str(Path(sys.executable).resolve()), "-u", str(ROOT / "scripts/poc_runner.py")],
        "WorkingDirectory": str(ROOT),
        "EnvironmentVariables": {"PATH": ":".join([
            str(Path(codex).parent), str(Path(sys.executable).resolve().parent),
            "/usr/bin", "/bin", "/usr/sbin", "/sbin"])},
        "RunAtLoad": True,
        "KeepAlive": {"SuccessfulExit": False},
        "ThrottleInterval": 30,
        "ExitTimeOut": 900,
        "StandardOutPath": str(STATE / "runner.log"),
        "StandardErrorPath": str(STATE / "runner-error.log"),
    }


def start():
    codex = shutil.which("codex")
    if not codex:
        raise RunnerError("Existing Codex executable not found")
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    loaded, pid = service()
    if pid and (STATE / "paused").exists():
        raise RunnerError("Stop is still draining; resume after status shows stopped")
    content = plistlib.dumps(configuration(codex), sort_keys=False)
    # Keep the exact installable configuration reviewable inside this repository.
    preview = STATE / (LABEL + ".plist")
    preview.write_bytes(content)
    changed = not PLIST.exists() or PLIST.read_bytes() != content
    if changed and pid:
        raise RunnerError("Configuration changed; stop the runner before starting again")
    if changed and loaded:
        launchctl("bootout", TARGET)
        loaded = False
    PLIST.parent.mkdir(parents=True, exist_ok=True)
    if changed:
        temporary = PLIST.with_suffix(".plist.tmp")
        temporary.write_bytes(content)
        temporary.chmod(0o600)
        temporary.replace(PLIST)
    (STATE / "paused").unlink(missing_ok=True)
    launchctl("enable", TARGET)
    if loaded:
        if not pid:
            launchctl("kickstart", TARGET)  # Never -k: do not kill an active task.
    else:
        launchctl("bootstrap", f"gui/{os.getuid()}", str(PLIST))
    print("Startup enabled; runner start requested (check status and runner.log)")


def stop():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (STATE / "paused").open("w") as stream:
        stream.flush()
        os.fsync(stream.fileno())
    directory = os.open(STATE, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    _, pid = service()
    if pid:
        result = launchctl("kill", "SIGTERM", TARGET, required=False)
        if result.returncode and service()[1]:
            raise RunnerError("Pause saved; signal failed. Runner will stop after its current poll")
    print("Pause saved; any claimed task will finish before exit. Use status to check.")


def status():
    loaded, pid = service()
    paused = (STATE / "paused").exists()
    ledger = load_state(STATE)
    print(json.dumps({
        "service": LABEL, "installed": PLIST.exists(), "loaded": loaded,
        "state": "stopping" if paused and pid else "running" if pid else "stopped",
        "paused": paused, "pid": pid,
        "ledger": {key: record["status"] for key, record in ledger.items()},
        "log": str(STATE / "runner.log"),
    }, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("start", "stop", "resume", "status"))
    args = parser.parse_args()
    try:
        {"start": start, "resume": start, "stop": stop, "status": status}[args.command]()
        return 0
    except RunnerError as error:
        print(str(error))
        return 1
    except (OSError, subprocess.SubprocessError, ValueError):
        print("Control operation failed; execution ledger retained")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
