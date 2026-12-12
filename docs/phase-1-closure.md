# Phase 1 closure — 2026-12-12

Phase 1 delivers a bounded GitHub → Codex execution proof of concept on one
trusted Mac. The integration source is `feature/p1-06-dor-dod`; the target is
`main`. Closure changes documentation only. Runner functionality, dependencies,
task authorization and the dedicated launchd configuration are unchanged.

## Deliverables and acceptance evidence

| Deliverable | Delivered behavior and evidence |
| --- | --- |
| Manual communication smoke test | ChatGPT request → GitHub issue → local Codex change → pushed commit. [Issue #1](https://github.com/nishantv-1/expert-ai-agents/issues/1), [artifact](../integration-check.md), [commit a51b6e6](https://github.com/nishantv-1/expert-ai-agents/commit/a51b6e6d5f97fc8e11ef3c83ee46fbdea9f3393e). |
| P1-01 — GitHub authentication | Existing macOS Keychain credential supports GitHub API access. [Issue #2 authentication evidence](https://github.com/nishantv-1/expert-ai-agents/issues/2#issuecomment-7649787782). SSH pushes and non-interactive CLI execution are also established prerequisites, exercised by the subsequent work. |
| P1-02 — automatic execution | Standard-library Python polls explicitly authorized issues, runs the installed Codex CLI/model non-interactively in a fresh workspace and publishes independently verified evidence. [Issue #4](https://github.com/nishantv-1/expert-ai-agents/issues/4#issuecomment-7649898637): **10.87 seconds**, with a repeated poll confirming no second execution. Earlier [issue #3](https://github.com/nishantv-1/expert-ai-agents/issues/3#issuecomment-7649869420): **11.70 seconds**. |
| P1-03 — duplicate prevention and result reporting | Implemented together with P1-02, with no separate branch: [commit 1400b29](https://github.com/nishantv-1/expert-ai-agents/commit/1400b298c0cdf80452dd1cd9f83688a4d4cfa475), [issue #4 verification](https://github.com/nishantv-1/expert-ai-agents/issues/4#issuecomment-7649915974). Local locking, durable claims and published status/evidence prevent duplicate/concurrent execution and report outcomes. Strengthened through P1-04, P1-05 and P1-06. |
| P1-04 — restart recovery | Existing ledger detects interrupted outcomes, prevents reruns and retains pending publication. Transient API operations retry at most twice; comment reconciliation handles lost responses. Real local process-crash and API-failure regressions establish recovery without re-execution. |
| P1-05 — automatic startup and controls | Dedicated user LaunchAgent, active-task-only caffeinate, start/stop/resume/status and a persistent pause. [Issue #5](https://github.com/nishantv-1/expert-ai-agents/issues/5#issuecomment-7650101625): **13.55 seconds**. On-Mac verification observed the sleep assertion, stopped during execution, preserved the reported result, reloaded while paused and resumed without duplicates. |
| P1-06 — DoR and DoD | Reuses existing authorization; rejects incomplete tasks without claims; requires an unused workspace, saved DoR acceptance, CLI exit 0 and named deliverable checks. [Issue #6 rejection](https://github.com/nishantv-1/expert-ai-agents/issues/6#issuecomment-7650378526), then [acceptance](https://github.com/nishantv-1/expert-ai-agents/issues/6#issuecomment-7650390320): **17.01 seconds, 3/3 checks passed**, with no duplicate execution after correction. |
| P1-07 — automatic ChatGPT result review | One-time scheduled review PoC, **12 December 2026, 4:43 PM IST**; reference `Automation_c65f137fd80881919e9ef2c20a1c0dec`. ChatGPT reported successful automatic review of issue #6 and commit `bbe8a9c41c43fe681241212fa206322f50eb62a7`, without manual result submission. Evidence is in the ChatGPT conversation **“01 — ChatGPT & Codex Integration”**, supplied by the owner; see the provenance note below. |
| P1-08 — final end-to-end acceptance | [GitHub issue #7](https://github.com/nishantv-1/expert-ai-agents/issues/7), [running status](https://github.com/nishantv-1/expert-ai-agents/issues/7#issuecomment-7650596230), [accepted result](https://github.com/nishantv-1/expert-ai-agents/issues/7#issuecomment-7650599174): **12.72 seconds, DoR PASS, DoD PASS, 3/3 checks passed**. Closure read back GitHub evidence and the ledger and independently rechecked the retained artifact. |

The shared P1-02/P1-03 implementation also validates the exact repository, owner,
label and payload; uses a fixed prompt without executing issue prose; keeps the
Keychain token out of logs, files and the child environment; bounds execution;
cleans up process groups; and sanitizes errors.

**Evidence provenance:** P1-01 through P1-06 and P1-08 have repository, GitHub,
retained artifact and/or regression evidence linked here and in the Knowledge
Base. P1-07 is **ChatGPT-reported review evidence**, identified by the owner in
the conversation above. Closure does not independently inspect that conversation
or claim an independently verified review run. The review was scheduled, not an
instant GitHub event-triggered review, and did not independently execute tests.
It is distinct from the final 53-test regression run performed in this workspace.
No schedule is created, changed or repeated during closure.

P1-08's three applicable checks are the exact file inventory outside Git metadata,
a regular `evidence.txt` file, and exact UTF-8 bytes with a trailing newline.
Its saved CLI exit code is 0. The verified deliverable is:

```text
ChatGPT → GitHub → Codex: AUTOMATIC PASS
```

SHA-256: `3f85195befb144d55e5d77326b1d8d30eba6a715e7ae89ff7827b52fc4a7e5a8`.
The three task checks are distinct from the runner's 53 automated regression tests.
No new acceptance task is executed during closure.

## Final verification and integration

- Safely stopped/drained the existing runner before integration; confirmed no
  launchd runner PID and a retained pause marker.
- `python3 -m unittest discover -s tests -v`: **53 tests passed**. Coverage includes
  authorization, DoR/DoD rejection, deliverable checks, duplicate/concurrent
  execution prevention, restart recovery, bounded retries, credential-safe errors,
  SIGTERM draining and launchd control behavior.
- Python compilation and `git diff --check` passed. Existing ledger, retained
  task artifacts and installed LaunchAgent plist hashes were unchanged after tests.
- Integration procedure: fast-forward the verified source into `main` without
  rewriting history and push. Resume after the verified code is on `main`; check
  a fresh Keychain-readiness log entry and actual lock ownership, not a PID alone.
  Recheck preservation and idle polling after resume. The final completion report
  records the pushed SHA and observed runtime result.
- The Keychain item is only read through the existing credential path. No
  credential, Keychain configuration or launchd plist is written by this closure.
  Runtime snapshots remain in ignored `.poc-state/`, not Git history.

## Knowledge Base and operations

The [Knowledge Base](knowledge-base.md) records resolved defects and detailed
acceptance evidence for [P1-02](knowledge-base.md#p1-02-implementation--2026-12-12),
[P1-04](knowledge-base.md#p1-04-restart-recovery--2026-12-12),
[P1-05](knowledge-base.md#p1-05-automatic-startup-and-controls--2026-12-12) and
[P1-06](knowledge-base.md#p1-06-dor-and-dod--2026-12-12).
These cover publication failures, orphaned descendants, unsafe error output,
restart uncertainty, native kickstart throttling, startup readiness races and
unverified or blocking artifacts.

[README](../README.md) contains the authorization payload and control commands:
`python3 scripts/poc_control.py start`, `stop`, `resume`, or `status`.
Stop before switching branches or refreshing installed executable paths. Preserve
`.poc-state/executions.json`, retained workspaces, issue markers and
`~/Library/LaunchAgents/com.nishantv.expert-ai-agents.plist`.
Keychain service: `expert-ai-agents-github`; account: `nishantv-1`.

## Known limitations

- Only the fixed evidence-writing task is authorized. No arbitrary coding tasks,
  expert agents, new controller, dependency, dashboard or database is included.
- One trusted Mac/workspace; no distributed atomic claims. Losing both the local
  ledger and issue markers removes duplicate protection. The sandbox/fixed prompt
  is not a general hostile-code isolation boundary.
- Interrupted or unverifiable outcomes need manual review. Tasks are not
  automatically retried; API retries are bounded per operation, and later polls
  may retry pending publication with a fresh API budget.
- GitHub read visibility delays may duplicate status comments. Authorization is
  a pre-execution snapshot, not continuous revocation. A PID alone does not prove
  Keychain/API readiness. Login startup was tested through native load/reload,
  without forcing logout/login.
- Login Keychain availability, network access and installed Python/Codex paths
  remain runtime requirements. Caffeinate prevents idle sleep only while Codex is
  active; it cannot override a closed lid, forced sleep, logout or power loss.
- Logs are not automatically rotated. Polling is capped at 10,000 items per query.
  Graceful stop is asynchronous and can wait for the active task plus API calls.
- P1-07 is a one-time scheduled, ChatGPT-reported review, not instant GitHub
  event-triggered review. It performed no independent test execution and does not
  replace the repository's regression and deliverable checks.
