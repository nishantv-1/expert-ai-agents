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

P2-02 adds an opt-in `--development` mode to the same runner. Use it only from a
separate worktree with its own `.poc-state/`; leave the installed Phase 1 service
on main. Default mode and the legacy payload/label are unchanged. Development
mode polls only `p2-02-authorized`, never legacy issues. Issue #9 is implementation
tracking and must not be labelled as an executable task.

The P2-02 payload below permits only this repository's `backend-fixture`
and the normalization task below. Configure existing absolute tool paths in ignored
`.poc-state/backend-tools.json`; missing tools/base/fixture fail DoR as BLOCKED.
No package installation, other repository scripts, or issue-supplied commands run:

```json
{
  "base_commit": "ec10a85b535758b11cc4338009b49920b527a6b3",
  "node": "/absolute/path/to/existing/node",
  "typescript": "/absolute/path/to/existing/typescript/bin/tsc",
  "eslint": "/absolute/path/to/existing/eslint/bin/eslint.js",
  "prettier": "/absolute/path/to/existing/prettier/bin/prettier.cjs"
}
```

An open owner-created issue with only the `p2-02-authorized` execution label must
contain exactly this JSON shape. Choose a unique task ID; all other values are
locally approved constants. Extra fields, other targets, commands, criteria or
push requests are rejected. The pinned base must equal the locally approved base.

```json
{
  "repository": "nishantv-1/expert-ai-agents",
  "authorization": "P2-02: execute once",
  "task": "backend-development",
  "task_id": "p2-02-greeting-smoke-001",
  "target": "backend-fixture",
  "base_commit": "ec10a85b535758b11cc4338009b49920b527a6b3",
  "requirements": ["Trim surrounding whitespace in greeting names; use Guest for empty or blank names."],
  "acceptance_criteria": ["Preserve internal whitespace and Unicode.", "GET /greet uses normalized names; preserve 404 and 405 behavior."],
  "checks": ["build", "typecheck", "lint", "prettier", "unit", "integration", "api"],
  "push": false
}
```

Run `python3 scripts/poc_runner.py --development --once --timeout 180` or omit
`--once` to poll. Existing lock, pause/drain, ledger, API retries and publication
recovery apply. Authorization is checked before claim and again before Codex.
Stop the foreground worker with SIGTERM/SIGINT and let its claim drain; do not
invoke the installed service's launchd control commands from this worktree.
Issue number and task ID both prevent repeats in the same ledger; owner-authored
execution markers suppress repeats after local state loss. There is no remote
atomic claim across concurrent development workers: run one per preserved state.

The runner clones the locally trusted repository at the pinned baseline, removes
its remote, loads the P2-01 profile plus relevant KB sections, and permits only
`fixtures/backend/greeting.cjs` to change. Trusted tests/configuration stay outside
the model's writable clone. The initial fixture intentionally lacks normalization;
the acceptance checks fail on that baseline until code is developed.

Independent checks are Node syntax (the applicable build check for plain JS),
TypeScript strict `checkJs`/noEmit, ESLint, Prettier check, 3 unit tests, 1 HTTP
integration test and 3 API tests. Native macOS sandboxing denies writes and
external networking during checks; loopback is allowed for ephemeral HTTP tests.
All seven checks, a scoped diff, a clean retained local commit and hashed logs
are required for DoD PASS. Missing or changed evidence on restart reports
uncertainty without executing again. The task timeout covers Codex/check work;
local Git operations have separate 15-second bounds. Raw tool/model output is not
published. Retained clones, diffs and check logs are under `.poc-state/`.

No task commit is pushed, merged or deployed. Only an explicitly requested
implementation feature branch is pushed manually. The fixture uses Node core and
existing tools, not NestJS/PostgreSQL infrastructure; this is not proof of general
backend expertise, hostile-code isolation, P2-03 development or production safety.
Focused tests: `python3 -m unittest discover -s tests -p 'test_backend_tasks.py' -v`.
Native fixture tests require the local tool configuration and macOS; absent tools
skip those test cases, but block real execution rather than simulating success.

P2-03 adds the separately frozen `nest-books` assignment using the same owner
authorization, `p2-02-authorized` label and `--development` worker. Tracking issue
#11 must not receive an execution label. The exact authorized task payload is
preserved in `benchmarks/p2-03/inputs.json` and the separate executable issue.
It pins the original clean starter, requirements, tests, profile/context and model
metadata; those inputs are not updated with solution code or post-task KB learning.

Use a separate worktree and ignored `.poc-state/book-tools.json` with exactly
`base_commit`, an existing absolute `node` executable and `modules` pointing to
the retained copied packages under that worktree's `.poc-state/`. No installation
is performed. The frozen environment manifest records versions and an aggregate
dependency fingerprint. Missing packages or altered frozen/model inputs block DoR.

Worker command: `python3 scripts/poc_runner.py --development --interval 2 --timeout 900`.
Only `apps/books/src/**/*.ts` is agent-writable; trusted tests/config are outside
the writable clone. Actual compilation writes only to host-controlled build
artifacts. Independent commands then run strict typecheck, ESLint, Prettier,
4 DTO unit tests, 3 integration tests, 10 HTTP API tests and 1 structural SOLID
check. Structural evidence is supplemented by an independent code review, not
claimed as a formal proof of SOLID.

The frozen protocol permits at most three model calls within one claim, with
actual failed-check diagnostics for repairs. It never retries a terminal or
interrupted task. Per-attempt JSONL, actual token usage when available, model and
total durations, checks, diffs and input hashes remain under isolated `.poc-state/`.
Raw model/tool output is not published. Only a fully verified solution is committed
and pushed to the fixed `feature/<task_id>` branch when the frozen owner payload
has `push: true`; no main merge or deployment. In-memory storage loses all data on
restart; authentication and production operation are deliberately out of scope.
Preserving these inputs is preparation for future P2-04, not a benchmark run.
