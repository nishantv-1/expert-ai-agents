# Expert AI Agents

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
task retries, remote atomic claims, launchd, dependencies or dashboards. Sandbox and
fixed prompts are not a general adversarial-code isolation boundary. Polling
supports up to 10,000 issues/comments per query, then fails closed. API operations
have a 20-second timeout; Keychain and Git initialization have 10-second timeouts.
`--timeout` bounds Codex itself; reported duration also includes initial status
publication and local setup. `--once` exits nonzero for task or runner failures.

See [the Knowledge Base](docs/knowledge-base.md) for resolved defects and live
verification evidence. The earlier manual smoke test is in `integration-check.md`.
