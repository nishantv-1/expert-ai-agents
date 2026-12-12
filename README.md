# Expert AI Agents

See the [Phase 1 closure record](docs/phase-1-closure.md) for deliverables,
acceptance evidence, final verification and known limitations, including P1-07
scheduled review and P1-08 issue #7 acceptance (12.72 seconds, 3/3 checks passed).

P1-02 is a minimal automatic GitHub → Codex task execution proof of concept.
It uses Python 3's standard library, the installed Codex CLI and its existing
model/authentication configuration, and the existing macOS Keychain credential.

Run from this repository:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/poc_runner.py --once
# Or stay in the foreground and poll every 30 seconds:
python3 scripts/poc_runner.py --interval 30 --timeout 180
```

P1-05 provides native macOS login startup and four controls:

```sh
python3 scripts/poc_control.py start
python3 scripts/poc_control.py stop
python3 scripts/poc_control.py resume
python3 scripts/poc_control.py status
```

`start` installs/enables only
`~/Library/LaunchAgents/com.nishantv.expert-ai-agents.plist` and starts the existing
runner. `RunAtLoad` starts it at user login; launchd restarts failed processes with
a 30-second throttle. It uses absolute Python/script paths and a dedicated PATH
containing the installed Codex executable, with its existing model configuration.
No credentials are stored in the plist. The exact generated plist is also available
for inspection inside ignored `.poc-state/`. The launchd keys are described in
[Apple's plist reference](https://github.com/apple-oss-distributions/launchd/blob/main/man/launchd.plist.5).

`stop` saves `.poc-state/paused` before signaling the runner. It stops accepting
new tasks and lets an already claimed task finish, verify, save its result and
attempt publication before exiting. This is asynchronous: use `status` to see
`stopping` become `stopped`. It can take the task timeout plus API calls to drain.
The ledger is never deleted. The pause persists across login and a manual
invocation of the runner also respects it. `resume` clears the pause and starts
polling; it refuses while a previous stop is still draining. `start` also resumes
a stopped runner and is idempotent while it is already running. Neither command
uses a force-restart. Stop before switching branches or updating the installed
Python/Codex executable, then run `start` to refresh paths.
An immediate resume can wait for launchd's 30-second restart throttle; the control
allows 45 seconds for kickstart. Startup acknowledgement precedes Python's lock
acquisition and Keychain readiness; consult the safe readiness log after startup.

Caffeinate (`-i -w <Codex PID>`) prevents idle system sleep only while Codex is
executing. It is released on completion, failure or timeout, and follows Codex's
exit even if the runner crashes. Idle polling does not hold an assertion. This
does not override a closed laptop lid, forced sleep, logout or power loss; forced
termination still uses P1-04's uncertain-outcome recovery without re-execution.
SIGTERM/SIGINT request a graceful drain; the `stop` command also persists the pause.

`status` reports launchd's loaded state, PID, pause state and ledger statuses;
a PID indicates a process, not API health. Safe logs are in
`.poc-state/runner.log` and `.poc-state/runner-error.log`. The readiness line confirms
Keychain retrieval. The service runs as the logged-in user and needs their login
Keychain unlocked. Logs are local and not automatically rotated in this PoC.

To authorize a task, `nishantv-1` must create an open **issue** in
`nishantv-1/expert-ai-agents`, apply the `p1-02-authorized` label, and set the
entire issue body to this JSON (no Markdown fence or additional keys):

```json
{
  "repository": "nishantv-1/expert-ai-agents",
  "authorization": "P1-02: execute once",
  "task": "write-poc-evidence"
}
```

Only this fixed task is supported. Titles, free-form instructions, comments,
commands, file paths, branches and model selections from issues never enter the
Codex prompt. The runner checks the issue creator, owner association, repository,
label and exact payload, then re-fetches authorization immediately before claiming.

P1-06 enforces the current PoC's Definition of Ready (DoR) using those same checks
and the existing duplicate/claim checks. It also requires an unused task workspace.
No new authorization, issue fields or approval step are needed: the fixed task
already defines its scope, deliverable and applicable tests. Incomplete or
unauthorized labelled issues in this repository receive `DoR FAIL; DoD NOT RUN`,
without execution, a ledger claim or echoed issue content. The rejection comment
does not consume authorization; the owner may correct the issue for a later poll.
Invalid repository references and pull requests are skipped without comments.

Definition of Done (DoD) requires saved DoR acceptance, Codex exit code 0 and all
three deliverable tests: only `evidence.txt` outside Git metadata, a regular file
(not a symlink or FIFO), and exact UTF-8 bytes including the trailing newline.
The exit code, named passing tests and SHA-256 are saved in the existing ledger.
The same tests recheck the deliverable before publishing `DoD PASS; 3/3 PASS`,
including when recovering pending publication. A missing/changed deliverable or
incomplete evidence produces `DoD UNVERIFIED` and manual review, never a new
execution. Existing reported ledger entries remain untouched; a legacy pending
success lacking the new test evidence is reported as uncertain without rewriting
its historical status. These fixed file checks are the applicable task tests;
the PoC does not run user-selected commands or generate source-code changes.

Keychain service is `expert-ai-agents-github`, account `nishantv-1`. The credential
is held in memory for HTTPS requests; it is never put in command arguments, files,
logs, comments or the Codex environment. Redirects are refused. Raw API error
bodies and Codex output are withheld.

Each task runs non-interactively with the shared daemon and approvals disabled.
It uses the `workspace-write` sandbox in a new empty Git workspace at
`.poc-state/workspaces/<issue-number>/`.
It writes only `evidence.txt`. Python verifies exact bytes, absence of symlinks,
the file inventory and successful CLI exit before posting the result and SHA-256
to the issue. The main working tree is not used for generated changes. The runner
never commits, pushes, merges or closes issues automatically.

`.poc-state/` is ignored by Git. Its fsynced atomic execution ledger is written
**before** execution; a process lock prevents concurrent local runners and is
inherited by Codex so a runner crash cannot immediately unlock a live execution.
Timeouts and interruption kill the command process group. An unfinished claim is
reported as interrupted on restart and never automatically retried. P1-04 saves
all interrupted claims before making API calls and explicitly reports the outcome
as uncertain, requiring manual review. An existing artifact alone is not proof of
successful execution. A poll recovering an unreported interruption exits nonzero
with `--once`. Saved verified outcomes are preserved and reported without rerunning
Codex. Owner-authored status markers also suppress repeats if the local ledger is lost.

Transient API failures (HTTP 408, 429, 500, 502, 503, 504, connection failures and
timeouts) receive at most **two retries per operation**, after 1 and 2 seconds.
Permanent errors such as 401/403/404 are not retried within the operation. Each
read is bounded to three attempts; each status publication is bounded to three
POST attempts, with independently bounded reads checking for an exact
owner-authored copy before each POST. This also reconciles a lost write response
or a crash before `reported=True` was saved. If reconciliation fails, no POST is
attempted. Unpublished results stay in the existing ledger; a later poll/restart
can try publication again with a fresh API retry budget, never re-executing Codex.

Limits: one trusted Mac/workspace, not a distributed scheduler. Preserve the
ledger and issue markers; deleting both removes duplicate protection. A crash
after posting but before saving is reconciled against owner-authored comments.
GitHub read visibility delays can still duplicate a status comment; execution is
never repeated while the ledger is retained. Authorization is a snapshot, not continuous
revocation. No arbitrary coding tasks, untrusted repository code, automatic
task retries, remote atomic claims, dependencies or dashboards. Sandbox and
fixed prompts are not a general adversarial-code isolation boundary. Polling
supports up to 10,000 issues/comments per query, then fails closed. API operations
have a 20-second timeout; Keychain and Git initialization have 10-second timeouts.
`--timeout` bounds Codex itself; reported duration also includes initial status
publication and local setup. `--once` exits nonzero for task or runner failures.

See [the Knowledge Base](docs/knowledge-base.md) for resolved defects and live
verification evidence. The earlier manual smoke test is in `integration-check.md`.

P2-01 adds a [backend instruction profile](profiles/backend.md) for manual use
with the existing Codex CLI/model. It is not a claim of proven backend expertise,
a new CLI configuration profile, or an extension of the Phase 1 task runner.
From this repository/worktree, this read-only bootstrap checks a deliberately
incomplete task without modifying another repository or starting P2-02:

```sh
python3 - <<'PY' | codex --no-daemon --ask-for-approval never exec --ephemeral --sandbox read-only -C "$PWD" -
from pathlib import Path
print(Path("profiles/backend.md").read_text())
print("\nAuthorized task: Assess readiness of 'Implement an endpoint.' No target backend or acceptance criteria are supplied. Do not implement, modify files, use external services or delegate. Report missing requirements, selected knowledge paths, applicable checks and verification limits.")
PY
```

Offline profile checks: `python3 -m unittest discover -s tests -p 'test_backend_profile.py' -v`.
This checks the instruction contract and links; it does not prove engineering
skill or replace real build/typecheck/lint/Prettier/unit/integration/API evidence.
