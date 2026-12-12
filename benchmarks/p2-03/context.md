Frozen pre-task KB context; not authority or post-task learning.

## P2-02 implementation findings — 2026-12-12

- **Resolved fixture defect (deliberate smoke baseline, VERIFIED):** baseline
  `ec10a85b535758b11cc4338009b49920b527a6b3` interpolated raw names, preserving
  surrounding whitespace and omitting Guest for blank input. The independent
  baseline unit command actually failed all three acceptance tests. Codex changed
  only `fixtures/backend/greeting.cjs` to use `name.trim() || "Guest"` through
  [smoke issue #10](https://github.com/nishantv-1/expert-ai-agents/issues/10).
  No failed repair attempts. Retained local task commit:
  `d7a066176f44de4ac767dc0c778bd5d5e562f732` (not pushed or merged).
  [Actual accepted result and exact commands](https://github.com/nishantv-1/expert-ai-agents/issues/10#issuecomment-7651277363):
  **52.57 seconds, seven independent checks passed**, including unit 3,
  integration 1 and API 3. This is fixture acceptance, not product expertise.
- Live DoR [rejected missing criteria](https://github.com/nishantv-1/expert-ai-agents/issues/10#issuecomment-7651261937)
  before any claim/clone. After owner correction, one task executed automatically.
  Repeated two-second polls preserved ledger bytes, commit, source timestamp and
  three comments. The isolated worker stopped gracefully; the main service kept
  PID 37127, its original code, authorization, ledger, credentials and launchd
  configuration. Artifacts are in the separate worktree's ignored `.poc-state/`.
- Validation: **73 Python tests passed** (53 Phase 1, 4 profile, 16 development),
  plus live independent Node syntax, TypeScript strict checkJs/noEmit, ESLint,
  Prettier, unit, integration and API execution. Existing tools were reused:
  Node v22.22.3, TypeScript 5.4.4, ESLint 9.29.0, Prettier 3.9.10. No installation,
  infrastructure, actual backend repository changes or P2-03 work occurred.
- **Cross-mode claim race (review finding, VERIFIED):** an intermediate opt-in
  mode in `scripts/poc_runner.py::poll` scanned legacy and development labels
  with an isolated ledger. Two workers
  could then race for a new legacy task. No production task was affected. Fix:
  exclusive label polling by mode and rejection of dual execution labels. No
  failed runtime attempts; focused dispatch and duplicate tests verify the fix.
- **Nested Git-name inventory bypass (review finding, VERIFIED):** excluding any
  path component named `.git` in `scripts/backend_tasks.py::scope` could hide
  added files in a nested directory. Fix:
  exclude only root Git metadata and compare the full file inventory to the pinned
  tree. No failed runtime attempts; a native scope regression restores unrelated
  files and confirms rejection specifically for nested hidden files.
- **Generated code changing verification inputs (review finding, VERIFIED):**
  writable fixture access during host checks could invalidate evidence. Fix in
  `scripts/backend_tasks.py::verification_sandbox`:
  independent commands use native read-only filesystem isolation, trusted tests
  outside Codex's clone, loopback-only networking and credential-path exclusions.
  Native tests confirm writes outside and inside the fixture are denied; seven
  actual tool/check stages pass, and wrong behavior fails unit acceptance without
  a commit. This remains a trusted fixture smoke test, not hostile-code assurance.
- **Installed sandbox CLI compatibility (VERIFIED):** the attempted
  `codex sandbox macos --help` failed because this installed CLI accepts commands
  directly rather than a `macos` subcommand. Native `/usr/bin/sandbox-exec` now
  isolates independent checks; the existing Codex execution sandbox is unchanged.
  Failed attempt, root cause and fix were verified by the native check pipeline.
  No dependencies, OS configuration or other repository was changed.

## P2-01 backend profile validation — 2026-12-12

- [Backend profile](../profiles/backend.md), with manual usage in [README](../README.md).
  File-based knowledge selection and deduplicated resolved-incident capture are
  instructions, not a new runner, framework or claim of proven backend expertise.
- VERIFIED: four offline profile contract/link checks and all 53 Phase 1
  regressions passed (57 tests total); Python compilation and whitespace checks
  passed. Contract checks validate instructions, not engineering competence.
- Existing Codex CLI/model received the profile through stdin in read-only mode:
  exit 0, **30.74 seconds**, DoR BLOCKED and DoD INCOMPLETE for an endpoint request
  lacking a target backend and acceptance criteria. It selected the profile,
  README and this KB, reported all seven backend engineering checks NOT_RUN,
  and explicitly did not claim proven expertise. No backend application was built.
- Separate worktree preserved the active main runner (same PID), authorization,
  ledger, launchd plist and credentials. No resolved incidents occurred; none are
  invented here. Future resolved incidents must use the capture fields in the
  profile. P2-02 execution work remains out of scope.

## P1-06 DoR and DoD — 2026-12-12

- Reused owner/repository/label/exact-payload authorization, durable claims,
  duplicate prevention and fixed artifact checks. No new task fields or approval
  layer. An unused workspace is now checked before claiming, rather than failing
  execution after a claim has already been consumed.
- **Incomplete tasks were silently skipped:** labelled repository issues now
  receive a static DoR rejection without execution or a ledger claim. Rejection
  uses a separate acceptance marker, so correcting the issue can enable execution.
  Existing comment reconciliation suppresses identical repeated rejection posts.
  Raw issue content is not echoed. Malformed owner/label metadata fails closed.
- **A saved success/hash could be republished without applicable test evidence:**
  new results persist DoR acceptance, exit code, SHA-256 and the three named tests.
  Publication rechecks the deliverable and evidence, including after restart.
  Missing evidence or changed artifacts are reported as uncertain, without rerun.
  Existing reported history remains unchanged; legacy pending results without
  explicit evidence are not republished as verified successes.
- **A FIFO could block artifact verification despite a successful CLI exit:**
  require a regular file before reading. Exact content and its hash now use one
  byte snapshot. A bounded real-process regression proves FIFO rejection without
  waiting on a read.
- Focused verification: all 53 tests passed, including earlier API/recovery/control
  regressions, incomplete/unauthorized issues, correction after rejection, occupied
  workspaces, missing test evidence, lost/changed artifacts, FIFO/symlink rejection,
  legacy ledger preservation and pending-publication recovery.
- Stopped and drained the runner before switching from P1-05. Before live
  verification/resume, both the original ledger and installed LaunchAgent plist
  remained byte-for-byte unchanged. No launchd configuration changes are required.
- Live [issue #6](https://github.com/nishantv-1/expert-ai-agents/issues/6) first
  omitted authorization. The resumed service published
  [DoR FAIL; DoD NOT RUN](https://github.com/nishantv-1/expert-ai-agents/issues/6#issuecomment-7650378526)
  with no ledger claim or workspace created. After the owner corrected the body,
  the same issue executed once and published
  [DoR PASS; DoD PASS; 3/3 applicable tests](https://github.com/nishantv-1/expert-ai-agents/issues/6#issuecomment-7650390320)
  in **17.01 seconds**. Named tests and SHA-256 were saved in the existing ledger.
- A further 35-second polling window left the ledger bytes, artifact timestamp
  and three acceptance/execution comments unchanged. All pre-existing ledger
  records remained equal to the baseline; the installed launchd plist hash was
  unchanged. The runner is resumed with its existing login startup configuration.
