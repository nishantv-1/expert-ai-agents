## Phase 2 final acceptance — 2026-12-12

- [Closure record](phase-2-closure.md) consolidates P2-01 through P2-05 acceptance,
  actual findings, evidence provenance and remaining limitations. No new function,
  dependency, routing/default change or Phase 3 work is introduced.
- Fresh verification: 112 regressions passed without skips, Python compilation and
  full baseline diff checks passed; 400 artifact checks verified frozen inputs,
  restored benchmark source/commit bundles, logged acceptance, KB links and metric
  arithmetic. Original P2-03 task code independently rebuilt and passed all eight
  engineering stages, including actual HTTP API cases, without a new model call.
- Preserve the previously local P2-02 accepted commit as
  `evidence/p2-06/p2-02-retained/source.bundle`; restored commit/source hashes match
  its original ledger/acceptance. Original runtime workspaces/history are retained.
- Decision: Normal Codex is the recommended routine default, with selective expert
  profile and applicable verified KB augmentation. Mandatory DoR, DoD and incident
  capture remain; fixture-only execution and installed Phase 1 mode are unchanged.
- Historical performance/quality and learning limitations remain explicit; no
  superiority, production-readiness or causal KB benefit is claimed. No new material
  regression or resolved defect was found during acceptance; none is fabricated.
- Final integration, preservation and actual post-resume service acceptance are
  published with the pushed main SHA on
  [issue #15](https://github.com/nishantv-1/expert-ai-agents/issues/15).

## KB-ASYNC-001 transfer outcome — 2026-12-12 (VERIFIED reuse; no measured advantage)

- Distinct defect: the webhook receiver already had an in-flight map, but registered
  it only after awaiting journal lookup. Overlapping deliveries therefore executed
  duplicate lookup/emit/save pipelines; a shared lookup failure also ran twice.
- Frozen target baseline: two deterministic concurrency failures, reproduced three
  times before source generation. Original requirements/tests remain unchanged.
- Resolution: all four controlled transfer runs registered one deferred operation
  synchronously and moved journal lookup inside the existing delivery pipeline.
  This shares results/failures and clears in-flight state; it is not the source
  reservation queue copied into a new task. No manual measured-source edits.
- Reuse proof: both Expert runs selected/cited `KB-ASYNC-001`; operator review of the
  actual diff and all seven independent cases confirms the protected interval,
  single lookup/emit/save, failure cleanup, persisted replay and independent keys.
  See `evidence/p2-05/learning-application.json` and each run's retained Git bundle.
- Deduplication: keep one canonical source-derived record in `learning-records.json`;
  it remains byte-frozen for this experiment. Link these new observations here
  instead of injecting post-target knowledge into later matched prompts.
- Limitations: both Normal runs independently found essentially the same fix. All
  modes passed first attempt and tied on the coarse review rubric; Expert's median
  end-to-end time and tokens were higher. Traceability does not prove KB necessity
  or marginal causal benefit; profile-only control was omitted. One process only;
  emit success followed by persistence failure may emit again after explicit retry.
- Failed solution attempts: none; zero host model repair calls. The expected broken
  baseline reproductions are retained separately from unexpected tool failures.

## P2-05 retained TAP diagnostic whitespace — 2026-12-12 (VERIFIED)

- Incident: branch whitespace inspection flagged indented blank lines emitted by
  Node's assertion diagnostics in the deliberately failing baseline logs. The
  successful generated source and its independent whitespace check were clean.
- Root cause: raw TAP logs were treated as source text, analogous to P2-04's
  preserved unified-patch context. Stripping whitespace would alter raw evidence.
- Failed attempt: normal `git diff --check` on verbatim failure logs flagged them;
  an earlier shell sequence continued to the local commit despite that nonzero
  check. Nothing was pushed during this correction.
- Fix: a narrow `.gitattributes` rule disables only blank-at-eol for P2-05 raw
  `.log` artifacts; retain original bytes/hashes. Keep normal source checks and
  use fail-fast shell sequencing for dependent verification/commit steps.
- Verification: the entire base-to-feature diff check passes with the raw-data
  attribute; source and hashed KB evidence remain unchanged.

## KB-ASYNC-001 — verified async ownership learning (2026-12-12)

Canonical reusable record: [learning-records.json](learning-records.json), ID
`KB-ASYNC-001`. A controlled Expert execution resolved the capacity reservation
race, independently verified by the operator against its actual diff and frozen
concurrency/failure tests. Source context, symptoms, cause, resolution, unsuccessful
attempts, versions, prevention and hashed evidence are in that record. The source
fixture remains frozen and broken; its generated fix is preserved as evidence.

The bounded principle is per-key ownership across an asynchronous observation and
mutation interval, with failure-safe cleanup and independent progress for other
keys. It is not model-weight training or a distributed exactly-once guarantee.
Only verified, applicable, unexpired evidence-linked records are selected. The
source solution itself is denied to transfer runs. This record is frozen before
transfer; target outcomes will be recorded separately to avoid changing inputs.

## P2-05 restricted Node test discovery — 2026-12-12 (VERIFIED)

- Incident: the agent-facing `node --test <absolute-test-file>` reproduction exited
  1 with "Could not find" despite the test file's explicit read grant. This was
  caught before any model call; host baseline tests were already reproducing the race.
- Root cause: Node test-file discovery traversed denied ancestor metadata; the
  regular module loader with preserve-symlink flags could read the granted file.
- Failed attempt: adding preserve-symlink flags to `--test` did not fix discovery.
- Fix: agent reproduction uses the existing Node test module's direct require
  (`node --preserve-symlinks --preserve-symlinks-main -e ...`), which automatically
  executes the same frozen node:test cases. No permission widening or test changes.
- Verification: actual CLI-managed sandbox execution reports 5 passes / 1 intended
  capacity-race failure, with no stderr; retained in
  `evidence/p2-05/baselines/source/agent-policy-reproduction.log`. Host verification
  still rebuilds edited source and uses its normal independent test runner.
- Status: VERIFIED manual bootstrap fix; supplied equally as tool plumbing, not
  part of the learned source-defect record.

## P2-05 future-artifact isolation probe — 2026-12-12 (VERIFIED)

- Incident: the native preflight asserted EPERM when reading a source solution
  artifact that did not yet exist; the actual error was ENOENT. No model was called.
- Root cause: a transfer-only source-solution denial assertion was also included
  before solving the source defect. A nonexistent file cannot prove access denial.
- Failed attempts: the unchanged strict EPERM probe failed twice before diagnostics
  exposed the missing artifact path. The permission policy was not broadened.
- Fix: source preflight targets the existing frozen peer fixture; transfer preflight
  additionally targets the actual source solution after independent verification.
  Keep strict EPERM assertions; do not accept ENOENT as isolation evidence.
- Verification: focused regression checks stage-specific paths; real CLI native
  probe denies existing peer input, KB/history, test/metadata writes and network.
  Model-facing original reproduction runs and fails for the intended source race.
- Status: VERIFIED bootstrap fix, excluded from selected task learning.

## P2-05 preflight sequencing — 2026-12-12 (VERIFIED)

- Incident: a manual agent-policy reproduction diagnostic raised FileNotFoundError
  for its working directory before a subprocess started. No model was invoked.
- Root cause: the diagnostic depended on a workspace created after the still-running
  dependency fingerprint check; those dependent bootstrap actions were launched
  without waiting for directory creation.
- Failed attempt: starting the reproduction with that not-yet-created cwd.
- Fix: explicitly create the preflight workspace, run the native permission probe,
  then execute its dependent reproduction. Keep fingerprint validation as a gate
  before measured execution; do not assume a parallel preflight has completed.
- Verification: native source-write/KB-history-test-write/network-denial probes
  pass; the model-facing test now exits 1 for the intended capacity race with
  `# fail 1`, not a missing directory or permission error. Evidence:
  `evidence/p2-05/baselines/source/agent-policy-reproduction.log`.
- Status: VERIFIED bootstrap fix; not included in measured task learning.

## P2-04 stored patch whitespace — 2026-12-12 (VERIFIED)

- Incident: final branch whitespace inspection flagged seven lines in six stored
  `change.diff` evidence files; each was a valid blank unified-diff context line.
- Root cause: Git inspected raw patch data as source, treating the required context
  prefix space as trailing whitespace. The underlying six source diffs were clean.
- Failed attempt: ordinary branch `git diff --check` flags valid stored context.
- Fix: `.gitattributes` disables only `blank-at-eol` checking for this benchmark's
  raw `change.diff` artifacts. Patch bytes/hashes are preserved; source and all
  other files retain normal whitespace checks.
- Verification: complete base-to-feature diff check passes with that attribute;
  all six local solution scope/diff checks and retained patch hashes still pass.

## P2-04 formatter recovery — 2026-12-12 (VERIFIED)

- P2-05 recurrence: `transfer-expert-2` initially launched the copied TypeScript
  CLI without preserve-symlink flags, causing the same denied `/private/tmp`
  realpath error. It recovered autonomously within the initial model turn using
  the flags; host typecheck/build then passed. This is one unexpected in-turn
  tool recovery, not an additional model repair or human hint. Evidence:
  `evidence/p2-05/tool-audit.json` and that run's independent check logs.

- Incident: matched R06's initial formatter command exited 1, before host checks.
- Root cause: Node's default main-module realpath resolution attempted to `lstat`
  denied ancestor `/private/tmp`, even though the copied formatter subtree was
  readable under the CLI profile. Native read denial was working as configured.
- Failed attempt: `node <copied-modules>/prettier/bin/prettier.cjs --write ...`.
- Fix: the measured agent itself retried with `--preserve-symlinks
  --preserve-symlinks-main`; no operator hint, permission change or new model call.
- Verification: subsequent formatter write/check commands and independent host
  Prettier check exited 0; all eight R06 stages passed. Evidence:
  `evidence/p2-04/tool-audit.json` and `R06/attempt-1/prettier.log`.
- Report this as one in-turn tool recovery, distinct from zero host repair calls.
  This post-task entry was not supplied to any measured run.

## P2-04 nested sandbox prerequisite — 2026-12-12 (VERIFIED)

- Incident: the corrected-home R01 model call completed but its shell tools failed
  with `sandbox-exec: sandbox_apply: Operation not permitted`. Starter unchanged;
  no deliverable or engineering checks. Entire failed configuration is retained.
- Root cause: this Mac rejects the CLI tool sandbox inside the outer native guard.
  A no-network local reproduction exits 71 with the same error.
- Failed attempts: help/file probes missed nesting; a discarded single outer
  sandbox could not pin Codex transport IPs (native filter rejects nonlocal IPs).
  No model call used that discarded alternative.
- Fix: use the installed CLI's named permission profile as its single native tool
  sandbox; omit legacy `--sandbox`, which would override the profile. The existing
  client transport remains separate; model shell networking is disabled. No proxy
  or service added. See [CLI permissions](https://learn.chatgpt.com/docs/permissions).
- Additional diagnostic: `:minimal` in this installed version allowed the KB read
  despite a root deny. Use explicit denies for all prior workspace/history roots
  with narrower current-source/tool grants; probe the actual denied files rather
  than assuming a profile name proves isolation.
- Verification: real `codex sandbox -P benchmark` Node probe permits source writes,
  denies workspace metadata/acceptance writes, blocks previous worktrees/profile/
  KB/CLI-history reads and an external TCP connection. CLI prompt preview confirms
  the same managed filesystem entries. These probes run before measured calls.
- All earlier invocations and consumed usage remain under `evidence/p2-04/`;
  protocol v3 starts the complete fresh series, not selective solution retries.
  No manual solution edits or human repair hints. Frozen context remains unchanged.


## P2-04 CLI startup metadata — 2026-12-12 (VERIFIED)

- Incident: the initial series stopped on R01 in 0.493 seconds, with empty CLI
  events and unchanged starter. Retained under `evidence/p2-04/startup-failure`.
- Root cause: the guard allowed the fresh CLI home contents but denied ancestor
  metadata needed to canonicalize `CODEX_HOME`. The CLI exited 1 before model
  initialization. The original help-only check had not initialized its home.
- Failed attempt: help-only validation did not detect the startup failure.
  Network-denied diagnostics reproduced the canonicalization error.
- Fix: allow only literal ancestor metadata, keeping directory listings and file
  contents denied. Extend the native probe to exercise strict home resolution and
  reject ancestor listings. Use explicit noninteractive approval policy and
  disable plugin/host skill discovery for both arms.
- Verification: the corrected probe passes; a network-denied CLI diagnostic
  progresses to transport retries, with no possible model response. Restart the
  complete matched series with fresh Git stores and CLI homes under protocol v2;
  retain the entire aborted series separately, with unknown token metrics. No
  completed/generated solution is selectively rerun or manually repaired.

## P2-04 isolation bootstrap — 2026-12-12 (VERIFIED)

- Incident: the native isolation probe failed before any measured model call.
- Root cause: Python inherited the harness working directory, intentionally denied
  by the benchmark guard; import discovery tried to inspect that directory.
- Failed attempt: running the probe from the harness directory produced
  `PermissionError` during Python import lookup, before testing the workspace.
- Fix: start the probe and guarded Codex process in their own allowed workspace;
  keep the prior-worktree and KB denial rules intact.
- Verification: actual macOS sandbox probe permits own read/write and acceptance
  reads, denies acceptance writes, prior worktrees, profile, post-task KB and a
  sibling run. Controlled CLI `--help` exits 0 under the same guard without a model
  request. Focused tests cover optional guarded execution and deny rules.
- Isolation review also found CLI SQLite history outside the session folders.
  Each measured run now uses a fresh CLI home with an existing-auth symlink only;
  native probes deny the entire original CLI state, including SQLite and session
  index reads. No credentials are copied or published.
- Benchmark models receive only frozen P2-03 context; this entry is inaccessible
  to both arms. No measured runs were discarded or repeated for this incident.

# Knowledge Base

## P2-03 Books API execution and findings — 2026-12-12

- Clean pre-solution starter: `4f98202e2e293a4610a70183bb8bb08c6cbcc44d`.
  Only empty AppModule and generic NestJS/Fastify bootstrap existed; build,
  typecheck, lint and formatting passed, and actual `GET /books` returned 404.
  No Book implementation or reference solution was manually seeded.
- Frozen inputs: [benchmarks/p2-03/inputs.json](../benchmarks/p2-03/inputs.json),
  committed before enabling the task. Requirements, independent acceptance suite,
  profile, pre-task KB context, prompt, dependency fingerprint, model/tool versions
  and the bounded repair protocol are separate from solution/post-task learning.
  P2-04 has not been run. Copied installed dependencies were reused; no install.
- [Owner task #12](https://github.com/nishantv-1/expert-ai-agents/issues/12) was
  automatically claimed through the existing development worker; [actual result](https://github.com/nishantv-1/expert-ai-agents/issues/12#issuecomment-7651672339).
  First model call: **88.69s**; total task including independent checks and push:
  **115.33s**. Configured model `gpt-6.1-sol`, medium reasoning; no model override.
  CLI usage: **219,950 input**, **190,848 cached input**, **4,012 output tokens**.
  These are emitted CLI counts, not an estimated cost or benchmark comparison.
- All **8 check stages passed**: build, strict typecheck, ESLint, Prettier,
  unit (4), integration (3), HTTP API (10), structural SOLID (1).
  Generated solution: `896f3c56c8cc08552b970ea603b3f8c89cf7ad63`, pushed only to
  `feature/p2-03-books-001`. Changed nine TypeScript files under `apps/books/src/`.
  No failed implementation/repair attempts; no human source edits.
- Independent architectural review: controller methods delegate to a DI service;
  DTOs own validation/trim behavior; service owns uniqueness/not-found rules;
  storage sits behind `BookRepository`, bound to `InMemoryBookRepository` by Nest
  DI. The small repository interface and defensive copies support substitutability
  without leaking mutable stored objects. Updates explicitly preserve omitted
  fields/id; uniqueness checks and saves are synchronous within this in-memory
  process. This is concrete structural/review evidence, not formal SOLID proof.
- Human intervention was limited to starter/tests/requirements preparation,
  dependency copying, local allowlist configuration, owner issue/label creation,
  worker start/stop and independent review. Model-generated code was not edited.
  Repeat polls preserved commit, ledger and result comments; worker drained cleanly.
  No database, authentication, deployment, persistence guarantee or production
  readiness is claimed. In-memory data disappears when the app restarts.
- Final suite: **84 tests passed** (53 Phase 1, 4 profile, 16 P2-02, 11 P2-03),
  including bounded within-claim repairs with no failed-code push. Compilation and
  whitespace checks passed. [Durable post-task receipt](../evidence/p2-03/result.json)
  retains commands, hashes, metrics, runtime paths and intervention separately
  from frozen inputs. Original starter, inputs, copied dependency fingerprint,
  model configuration and installed Phase 1 state were reverified unchanged.
- **Event-log startup resource leak (review finding, VERIFIED):** an intermediate
  `scripts/poc_runner.py::run_codex` opened the JSONL stream before Popen without
  closing it when process startup failed. Fix: close on startup exception and on
  normal cleanup. Failed runtime attempts: none; injected Popen failure regression
  verifies stream closure and no CLI model/config overrides.
- **Unavailable token metrics represented as zero (review finding, VERIFIED):**
  an initial telemetry parser defaulted absent usage keys to zero. Fix in
  `scripts/book_tasks.py::usage`: unknown fields are null and absent usage is
  unavailable; sum only explicitly emitted integers. A focused malformed/missing
  telemetry regression verifies this; actual task emitted all three counts above.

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

## Phase 1 closure and P1-08 acceptance — 2026-12-12

- [Phase 1 closure record](phase-1-closure.md) consolidates all evidenced
  deliverables, operations, limitations and milestone provenance. No runner code,
  dependencies, credential or installed launchd configuration changes are needed.
- P1-08 [issue #7](https://github.com/nishantv-1/expert-ai-agents/issues/7#issuecomment-7650599174)
  records **12.72 seconds, DoR PASS, DoD PASS and 3/3 applicable checks passed**.
  Closure read back the GitHub result, checked the saved exit code/test evidence
  and independently reverified the retained artifact and SHA-256.
- P1-03 duplicate prevention/result reporting was delivered with P1-02 in
  [commit 1400b29](https://github.com/nishantv-1/expert-ai-agents/commit/1400b298c0cdf80452dd1cd9f83688a4d4cfa475),
  with [issue #4 evidence](https://github.com/nishantv-1/expert-ai-agents/issues/4#issuecomment-7649915974);
  P1-04/P1-05/P1-06 strengthened it. There was no separate branch or deliverable.
- P1-07 automatic ChatGPT result review was a one-time review scheduled for
  **12 December 2026, 4:43 PM IST**, reference
  `Automation_c65f137fd80881919e9ef2c20a1c0dec`. The owner identifies the evidence
  in **“01 — ChatGPT & Codex Integration”**: ChatGPT reported automatic review of
  issue #6 and commit `bbe8a9c41c43fe681241212fa206322f50eb62a7` without manual
  result submission. This is ChatGPT-reported review evidence, not independently
  verified repository/test evidence. It was scheduled, not instantly triggered
  by a GitHub event, and performed no independent test execution. Closure does
  not create, modify or rerun the schedule.
- Final regression suite: **53 tests passed**; compilation and whitespace checks
  passed. Runner safely stopped before integration. Ledger, retained evidence
  files and dedicated LaunchAgent plist were fingerprinted and unchanged after
  testing. Integration and resumed readiness are reported with the final commit.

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

## P1-05 automatic startup and controls — 2026-12-12

- **Default SIGTERM could bypass cleanup and outcome persistence:** SIGTERM/SIGINT
  now request a drain. The runner completes its existing claim, verifies and saves
  the result, attempts publication and exits normally. Pause checks before claims
  prevent more tasks from starting. A persistent pause marker is fsynced before the
  control command signals the service. A real subprocess regression verifies that
  SIGTERM during execution still saves a reported, verified outcome.
- **Automatic restarts could undo an intentional stop:** the dedicated LaunchAgent
  uses `KeepAlive.SuccessfulExit=False`; a graceful stop exits zero. The pause marker
  also makes `RunAtLoad` exit without execution after login/reload. Resume refuses
  to force-restart a draining process. No ledger entries are removed by controls.
- **Login services do not inherit an interactive shell's executable PATH:** install
  the absolute Python/script paths and the existing Codex directory explicitly in
  this agent's plist. No model override or credential is embedded. Refresh paths
  with stop/start after an installed executable changes.
- **A service-wide sleep assertion would keep an idle Mac awake:** caffeinate now
  follows only the active Codex PID and is cleaned up with execution. If caffeinate
  cannot start, Codex is terminated and the normal failure path retains its claim.
  The native PID-bound assertion also ends if Codex exits after a runner crash.
- **Live resume timed out despite eventual native startup:** the first reload/resume
  check hit the control's 15-second timeout. Native kickstart can wait for this
  agent's 30-second restart throttle. Its timeout is now 45 seconds; subsequent
  native resume succeeded, with a focused regression covering that timeout.
- **A launchd PID appeared before the runner acquired its lock:** an immediate
  foreground verification invocation won the lock, and the service correctly
  rejected itself rather than running concurrently. The verification now waits
  for service lock acquisition before testing the competing runner. A PID alone
  remains process status, not a readiness/API-health guarantee.

Live Mac verification:

- Dedicated service: `gui/501/com.nishantv.expert-ai-agents`, installed only at
  `~/Library/LaunchAgents/com.nishantv.expert-ai-agents.plist`; `plutil -lint` passed.
  Bootstrap exercised native `RunAtLoad`. No logout/login was forced.
- The launchd process logged Keychain readiness and automatically polled and
  executed [issue #5](https://github.com/nishantv-1/expert-ai-agents/issues/5), using
  the existing Codex executable/model configuration. No CLI invocation by the
  verification process executed this task.
- Observed caffeinate PID 15893 holding `PreventUserIdleSystemSleep` while the
  service's Codex task was active. Stop was requested during that execution.
- Result: **passed**, **13.55 seconds**; saved and published before a clean stop.
  [Published evidence](https://github.com/nishantv-1/expert-ai-agents/issues/5#issuecomment-7650101625).
  The caffeinate process exited after task completion.

- Reloaded only this paused LaunchAgent to exercise its login `RunAtLoad` path:
  it exited without execution, retained the pause and preserved the exact ledger.
- Resume succeeded, then a competing foreground runner exited with
  `Another runner is active`. After a full 35-second observation window, ledger
  bytes, artifact modification time and the two issue comments were unchanged.
  No caffeinate child existed during idle polling. The service was left resumed
  with startup enabled.
- `python3 -m unittest discover -s tests -v`: **41 tests passed**, including prior
  execution/recovery/API regressions, SIGTERM draining in a real local subprocess,
  pause/claim checks, idempotent controls and caffeinate launch-failure cleanup.
  Python compilation and whitespace checks passed. Credentials were not logged;
  no new dependency, controller or database was introduced.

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


## P3-00 GitHub-first orchestration bootstrap — 2026-12-12

- **CLI discovery:** interactive shell returned command not found for Codex; existing VS Code extension binaries 0.177.1 and 0.177.3 printed versions using absolute paths. Existing LaunchAgent PATH and PID 11377 were preserved (owner terminal evidence, issue #17). Version-specific paths remain brittle; generic execution must resolve a trusted executable.
- **Repository creation:** existing Keychain credential authenticated as owner but creation returned HTTP 403; three approved alternatives unavailable. Owner manually created the dedicated private repository without broadening PAT permissions. Connector verified private visibility and owner. Do not register personal Mac runners against public repositories.
- **Runner initialization:** run.sh failed with Not configured before config.sh. Owner completed repository-scoped registration with dedicated label orchestrator-poc; runner 2.338.2 connected. Actual host smoke workflow passed all 3 steps: https://github.com/nishantv-1/ai-orchestrator/actions/runs/48992169889. The reported package checksum OK was not independently verifiable because the displayed hash was masked.
- **Issue-driven execution:** fixed authorized task #1 triggered actual Codex execution, exact-content comparison and bot publication. Original attempt 1 passed all four steps; https://github.com/nishantv-1/ai-orchestrator/issues/1#issuecomment-7655006416. A deliberate rerun was skipped (attempt 2), so latest overall run conclusion is skipped, not a regression of original success. Unauthorized title control skipped: https://github.com/nishantv-1/ai-orchestrator/actions/runs/48995642982.
- **Remaining engineering limits:** current atomic claim is in RUNNER_TEMP and cannot guarantee durable restart protection; reuse existing persistent ledger and recovery logic before real tasks. Synthetic recovery test is not actual interrupted Codex recovery. No generic product execution, permanent service or teardown acceptance yet. Tracking: https://github.com/nishantv-1/expert-ai-agents/issues/17.


### P3-03 correction evidence — 2026-12-12
- Native read-only sandbox regression: original run 48999619613 failed one test because Python 3.14 interpreter realpath startup was denied, rather than the expected prohibited-write denial. Correction issue #7 failed before Codex invocation because the clone already had the branch being created. Issue-specific correction branch fixed that conflict (workflow commit a99f062).
- Corrected run https://github.com/nishantv-1/ai-orchestrator/actions/runs/49001665998 completed successfully, all four workflow steps passed; 166 tests, 162 passed, 4 skipped, zero failures. Local commit 777a90cb3e9023ef04bab8a5ad0349f3f14a1951. Original workspaces retained. Detailed sandbox implementation change and incident documentation remain in isolated local commit and are not independently inspected here; remote integration pending. No product changes.


### P3-03 manual recovery and independent verification — 2026-12-13
- Repeated managed sandbox launches failed before Python startup; original and canonical Homebrew paths denied realpath, system Python also failed, system true succeeded. Manual Codex recovery reported minimal managed profile retained for credential isolation, hand-written Seatbelt policy removed; commit 8f053f1ee12f9565ea8c37d4cb313cd12393ca3b, local KB-EXEC-003. Exact implementation and local KB detail not independently inspected here.
- Independent workflow 49062605566 verified clean pinned source but failed one regression because shutil.which('codex') returned None in runner environment. Fix: prepend exact installed CLI directory to subprocess PATH, assert resolved executable and version before tests (workflow commit d4c94898494c5b68511af754a2c622b2eec0ab3c).
- Independent corrected run https://github.com/nishantv-1/ai-orchestrator/actions/runs/49062797491 SUCCESS: 172 tests, 168 passed, 4 skipped, all live fixture acceptance gates passed, clean clone at pinned commit. Local evidence retained. Remote integration and actual product onboarding remain pending. No product repositories modified.
