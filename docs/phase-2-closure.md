# Phase 2 closure — 12 December 2026

Phase 2 is accepted as a **bounded engineering proof of concept**, not proof of
superior backend expertise or production readiness. Audited source:
`709c2646baa6e223eead643353b858484010669e`; closure branch:
`feature/p2-06-final-acceptance`; integration target: `main`.

**Operating recommendation:** use Normal Codex by default for routine authorized
tasks. Add the expert profile and relevant verified knowledge selectively when
applicable. Mandatory DoR, engineering DoD and deduplicated incident capture remain
required in every mode. This recommendation changes no model, routing, launchd
configuration or default execution flags.

## Task-wise acceptance

| Task | Accepted deliverable and exact evidence |
| --- | --- |
| P2-01 — profile | [`7f4821d`](https://github.com/nishantv-1/expert-ai-agents/commit/7f4821d069d86bd63b0bae650447dfa8f87e78e3): [backend profile](../profiles/backend.md), manual use, DoR/DoD and incident rules. Four profile contract tests pass in the full suite. The retained read-only CLI receipt reports 30.74s, DoR BLOCKED/DoD INCOMPLETE for missing target/criteria; this is appropriate refusal, not demonstrated application expertise. [Issue #8 receipt](https://github.com/nishantv-1/expert-ai-agents/issues/8#issuecomment-7651032522). |
| P2-02 — automatic development | [`2b8b79a`](https://github.com/nishantv-1/expert-ai-agents/commit/2b8b79a9c0b8e8bbabded01fd58035884ccd77d6): opt-in owner-authorized, locally allowlisted fixture execution using existing locking/ledger/recovery/reporting. [Issue #10](https://github.com/nishantv-1/expert-ai-agents/issues/10#issuecomment-7651277363) records 52.57s and seven checks, after an actual DoR rejection. Local task `d7a066176f44de4ac767dc0c778bd5d5e562f732` is now durably [archived and restored/verified](../evidence/p2-06/p2-02-retained/), including logs and Git bundle. [Issue #9 closure](https://github.com/nishantv-1/expert-ai-agents/issues/9#issuecomment-7651339796). |
| P2-03 — actual Books API | [`0c5df99`](https://github.com/nishantv-1/expert-ai-agents/commit/0c5df997ad5d1c1cff8e54d8ed99a86a3c44cf87): clean NestJS/Fastify starter, frozen requirements/tests and automatic task [#12](https://github.com/nishantv-1/expert-ai-agents/issues/12#issuecomment-7651672339). Generated task `896f3c56c8cc08552b970ea603b3f8c89cf7ad63` remains on `feature/p2-03-books-001`, not merged into the starter. Historical CLI 88.69s, total 115.33s, 219,950 input/190,848 cached/4,012 output; no reported human source edits or repair calls. Closure independently rebuilt that exact commit and passed all eight stages: build, strict typecheck, lint, Prettier, 4 unit, 3 integration, 10 HTTP API and 1 structural SOLID case. [Fresh verification](../evidence/p2-06/p2-03-reverification/checks.json), [issue #11](https://github.com/nishantv-1/expert-ai-agents/issues/11#issuecomment-7651973421). |
| P2-04 — comparison | [`a526f5d`](https://github.com/nishantv-1/expert-ai-agents/commit/a526f5d420ec8a371b8a213da2475052261fe3c4): three fresh matched pairs, N/E, E/N, N/E. Both modes 3/3 first-pass/final success; coarse quality tied. Expert median CLI −2.107%, end-to-end +1.764%, input +4.323%. No general advantage established. Six source bundles, raw check logs, usage, two abandoned infrastructure configurations and unknown metrics are preserved. [Report](../evidence/p2-04/report.md), [issue #13](https://github.com/nishantv-1/expert-ai-agents/issues/13#issuecomment-7652664958). |
| P2-05 — verified knowledge reuse | [`709c264`](https://github.com/nishantv-1/expert-ai-agents/commit/709c2646baa6e223eead643353b858484010669e): different capacity-reservation and webhook-coalescing defects. Expert source fix independently verified before freezing `KB-ASYNC-001`; keyword/context/status/expiry/evidence selection demonstrated. Two matched transfer pairs: both modes 2/2 first-pass/final success, quality tied. Expert median end-to-end +19.588%, input +11.788%, output +26.231%; no measured improvement. Selected IDs/citations, actual synchronization changes and independent tests demonstrate traceable application, not causal necessity. [Report](../evidence/p2-05/report.md), [application proof](../evidence/p2-05/learning-application.json), [issue #14](https://github.com/nishantv-1/expert-ai-agents/issues/14#issuecomment-7653144074). |

## Final verification and evidence provenance

- Complete regression: **112 tests passed, no skips, 18.171s**. Python compilation
  and the entire Phase 1-baseline-to-closure `git diff --check` passed.
- [Artifact audit](../evidence/p2-06/artifact-audit.json): **400 checks passed**.
  Verified frozen inputs, historical harness hashes at their recorded commits,
  restored eleven benchmark/learning Git bundles and exact source hashes,
  parsed/log-hashed acceptance counts, locked review hashes, recalculated medians
  and percentages, and checked the canonical KB/evidence links.
- Verified every Phase 2 stage tip is an ancestor of the source and remote main
  initially equals `a64b1cc1e915d60a95082e3538648025a7a6d1c2`. All three original
  product/defect baselines remain unchanged. Generated solutions stay in historical
  task branches/evidence, not `apps/books` or the frozen fixture inputs.
- [Published receipts](../evidence/p2-06/github-evidence.json) were read back from
  issues #8–#14. Historical CLI times/tokens and intervention claims are retained
  execution receipts/reports; closure does not remeasure them or repeat model runs.
  The 112 regressions, integrity checks, restored objects and Books API rerun are
  fresh observations. Profile/quality reviews are not independent human audits.
- No new model calls, packages, framework, infrastructure, product changes or
  expenditure. Existing machine-local tools only. No Phase 3 work.

## Integration and runtime acceptance

Use the existing controls to stop/drain the installed service, verify idle/stopped
and free lock, and snapshot the ledger, retained workspace/history hashes, logs,
pause semantics and installed plist before changing its checkout. Fast-forward the
verified closure into main and push without rewriting history. Preserve every
historical branch and ignored runtime workspace; do not copy development state or
silently enable `--development` in the installed service.

Restore the original running/unpaused operating state with the same interpreter,
PATH and dedicated launchd configuration. Require a fresh Keychain-readiness log,
actual PID/lock ownership, unchanged ledger/workspace/plist hashes, and idle polling
without new claims or duplicate result comments. A PID alone is insufficient.
The **integrated main SHA and post-resume observed acceptance receipt** are published
on [tracking issue #15](https://github.com/nishantv-1/expert-ai-agents/issues/15);
those runtime results are not inferred from pre-integration tests.

## Limits and retained safeguards

- Small synthetic, fixture-only/allowlisted tasks on one trusted Mac. Development
  execution is opt-in and requires machine-local tool configuration; the installed
  login service remains in the Phase 1 fixed-task mode. No generic repository or
  production execution is authorized by this closure.
- Copied dependencies, installed CLI/model availability, Keychain/network access
  and retained local tools remain prerequisites. Logged-in launchd startup and
  caffeinate do not guarantee operation through logout, power loss or forced sleep.
- Readable acceptance tests and architecture-specific seams, tiny samples,
  cache/order/latency and partial single-operator blinding limit comparison. No
  statistical significance or superior-expert claim. P2-05 omitted a profile-only
  control; profile and KB effects cannot be separated.
- Learning is operator-curated verified file knowledge, not weight training or
  autonomous unrestricted ingestion. Normal independently produced essentially
  the same transfer fix; one matched pair's source was byte-identical.
- Coordination and coalescing are single-instance only. An external emission that
  succeeds before journal persistence fails may be repeated on explicit retry;
  there is no distributed or durable exactly-once guarantee.
- Preserve authorization, mandatory DoR/DoD, bounded execution/repairs, uncertain-
  outcome reporting and duplicate prevention. Do not relax engineering evidence
  or incident capture when choosing Normal instead of expert augmentation.

The [Knowledge Base](knowledge-base.md) retains source/transfer fixes and all
resolved manual/bootstrap incidents: authorization/scope races, verification
isolation, missing telemetry, native sandbox/metadata issues, preflight ordering,
Node discovery/realpath recovery and raw-evidence whitespace. Older entries are
stage-time records, not current status declarations. Closure found no material
regression or new runtime defect to invent an incident for.
