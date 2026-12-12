# Knowledge Base

## P1-04 restart recovery — 2026-12-12

- **API outage blocked recovery of later interrupted claims:** recovery previously
  changed one record and then attempted publication before examining the next.
  All `running` records are now durably changed to `interrupted` before the first
  API call, including records with an inconsistent `reported=True` flag.
- **Unknown outcomes were not explicit and recovery returned success:** an
  interrupted task now reports that its outcome is uncertain and requires manual
  review. Recovering an unreported interruption returns failure for `--once`.
  Existing artifacts do not imply success; only a saved verified outcome does.
  Every existing claim continues to prevent re-execution.
- **Temporary API failures had no bounded retry policy:** transient HTTP statuses,
  connection failures and timeouts now receive at most two retries per operation
  (three attempts total), with 1/2-second delays. Permanent errors fail immediately.
  A later poll can retry pending publication with a fresh API budget; no task is
  automatically retried. No new ledger, schema version or dependency is needed.
- **Accepted status writes could be duplicated after losing their response:**
  publication checks for an exact owner-authored comment before each POST, including
  on restart. If that read fails, the runner stops publication rather than blindly
  repeating the write. Read visibility delays can still duplicate a status comment;
  this is not a distributed exactly-once delivery guarantee.
- Verification: `python3 -m unittest discover -s tests -v` — 30 tests passed,
  retaining all P1-02 regressions. A real local Python process exits abruptly after
  creating evidence but before saving the outcome; a fresh poll reports uncertainty
  and never calls execution. Additional tests cover saved verified outcomes, two
  interrupted records during an outage, bounded API retries, permanent errors,
  lost POST responses, reporting outages and credential-safe failures. GitHub is
  simulated in these focused regressions; no new live Codex task is required.

## P1-02 implementation — 2026-12-12

- **Duplicate execution after result publication fails:** persist the claim before
  starting Codex and persist the outcome before posting. On restart, retry only
  publication; never re-execute an existing claim. Covered by automated tests.
- **Timeout leaves subprocess descendants running:** terminating only the Codex
  parent can leave tools writing after timeout. Use a new process session and kill
  its process group on timeout, interruption and normal completion. A real child
  process test confirms no delayed file is written after the timeout.
  Explicit `--no-daemon` keeps execution local to the managed process session;
  a shared background server would undermine process-group timeout cleanup.
- **API exception cleanup could emit sensitive error text:** the initial tests
  exposed a Python resource warning containing a simulated secret in an HTTP error.
  Explicitly close HTTP errors and publish only their numeric status. Raw API and
  Codex output is never logged. Tests cover Keychain failures, API failures and
  redirects.
- **Whitespace verification of an untracked new file:** `git diff --check` alone
  omits untracked files, while `git diff --no-index` can return 1 for ordinary
  differences. Stage the intended files and use `git diff --cached --check` before
  committing (resolved during the earlier manual integration check).

## Live P1-02 verification — 2026-12-12

- Final authorized task: [issue #4](https://github.com/nishantv-1/expert-ai-agents/issues/4).
  Created with the owner identity, authorization label and exact fixed JSON payload.
- The actual installed Codex CLI ran non-interactively using its existing model
  configuration. No setup/authentication checks were repeated.
- Result with explicit `--no-daemon`: **passed**, **10.87 seconds** from the durable claim through initial
  status publication, workspace initialization, CLI execution and verification.
- Python independently checked exit code 0, the sole artifact `evidence.txt`,
  absence of a symlink, exact UTF-8 content and trailing newline. SHA-256:
  `3f85195befb144d55e5d77326b1d8d30eba6a715e7ae89ff7827b52fc4a7e5a8`.
- [Published result and evidence](https://github.com/nishantv-1/expert-ai-agents/issues/4#issuecomment-7649898637).
  Both running and passed comments were read back from GitHub.
- A second real poll left the ledger bytes, artifact modification time and comment
  count (two) unchanged: no duplicate execution or status publication.
- The earlier live [issue #3](https://github.com/nishantv-1/expert-ai-agents/issues/3#issuecomment-7649869420)
  also passed in 11.70 seconds and passed the same duplicate-poll checks. A fresh
  issue was used to validate `--no-daemon` without replaying a completed claim.
  GitHub's list endpoint initially omitted newly created issue #4; the next poll
  discovered it normally, so no execution or authorization logic was bypassed.
- Automated validation: `python3 -m unittest discover -s tests -v` — 18 tests.
  Tests include real local process locking, CLI fixture execution and descendant
  termination, plus simulated API outages, revoked authorization and crash recovery.
- Runtime ledger and generated workspace remain local in ignored `.poc-state/`;
  no credentials or raw CLI logs are retained in repository artifacts.
