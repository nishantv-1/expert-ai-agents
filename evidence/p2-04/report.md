# P2-04 matched benchmark — issue #13

All three fresh matched pairs completed. **Normal and Expert both passed 3/3 on
the first attempt and 3/3 finally (100%; difference 0 percentage points)**. Both
received 8/8 under the predefined demo review rubric; this is a coarse tie, not a
claim of perfect code or a production security audit. This task does not establish
Expert superiority. Keep Normal as the sufficient baseline for this frozen task;
there is no measured correctness/quality reason here to require expert augmentation.

Only the frozen expert profile/context differs between arms. Protocol v3, frozen
before the fresh series at `e41d1b4`, uses the original gpt-6.1-sol / medium,
Codex 0.177.1, Node 22.22.3 and verified 47,743-file dependency fingerprint. Each
run has a new Git store/session/CLI home. The starter is the exact `apps/books`
subtree export from `4f98202e2e293a4610a70183bb8bb08c6cbcc44d`, with ordinary
identical AGENTS instructions; exporting instead of cloning the whole historical
repository prevents solution objects/profile/KB leaking into Normal. The frozen
manifest matches commit `096470bff6a0f8ccb575296d00442e166c8d73f3` byte content.
No generated solution or post-task KB was supplied. Expert gets only the frozen
pre-solution profile and context, via prompt.

The installed CLI's single native permission profile enforces source-only writes,
read-only tests/dependencies, explicit denial of prior worktrees/history/KB and
no shell networking. Web, browser, apps, plugins, memories and delegation are
disabled equally. Actual native probes run before execution. This is an explicitly
recorded matched configuration, not the historical P2-03 sandbox configuration.
No proxy, dependency, purchase, infrastructure or model substitution was added.

Runs were sequential A/B, B/A, A/B; same 900s task limit, 30s per-check bound,
independent suite and maximum one additional model repair with actual diagnostics.
No solution edits, human repair hints or selective solution reruns. The existing
Phase 1 service remained running; no other benchmark/check workload ran in parallel.

## Actual runs

A = Normal Codex; B = Expert Backend Agent. All rows passed every stage on attempt
1, with no additional model repair call. UTC timestamps and exact commits are in
each `result.json`; six verified `source.bundle` files preserve Git history and
commits, alongside source snapshots, diffs and hashed independent logs.

| Run | Pair/arm | CLI wall s | End-to-end s | Overhead s | Input | Cached | Uncached | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R01 | 1/A | 95.397 | 108.738 | 13.341 | 128,940 | 108,160 | 20,780 | 3,574 |
| R02 | 1/B | 105.101 | 122.101 | 17.000 | 120,991 | 105,728 | 15,263 | 4,017 |
| R03 | 2/B | 101.075 | 111.228 | 10.153 | 151,919 | 132,992 | 18,927 | 3,806 |
| R04 | 2/A | 107.363 | 119.985 | 12.622 | 147,084 | 126,464 | 20,620 | 4,010 |
| R05 | 3/A | 124.519 | 137.946 | 13.427 | 145,624 | 134,016 | 11,608 | 4,715 |
| R06 | 3/B | 109.368 | 131.359 | 21.991 | 175,608 | 156,800 | 18,808 | 4,197 |

`model_seconds` measures the **entire Codex CLI call**, including client/network,
tools and formatting, not isolated inference. End-to-end starts immediately before
starter export/init and includes probes, generation, independent checks, scope/Git
commit and source capture. Overhead = end-to-end minus CLI wall. Shared dependency
copy/fingerprint preflight is excluded; its timing is in `manifest.json`.
Post-series review, bundle packaging and report publication are outside this boundary.
The summed fresh run durations are **731.357s (12m 11.357s)**, including 642.823s CLI
wall. Tokens are emitted usage; uncached = input minus cached, with unknowns kept
unknown. No monetary cost is inferred.

## Comparison

Percentages use `(B-A)/A × 100`; negative time/tokens means less for Expert.
Arm medians and median paired percentages are different statistics, both retained.

| Metric | Normal median | Expert median | Difference of medians | Median paired difference |
|---|---:|---:|---:|---:|
| CLI wall seconds | 107.363 | 105.101 | -2.107% | -5.857% |
| End-to-end seconds | 119.985 | 122.101 | +1.764% | -4.775% |
| Overhead seconds | 13.341 | 17.0 | +27.427% | +27.427% |
| Input tokens | 145624 | 151919 | +4.323% | +3.287% |
| Cached input | 126464 | 132992 | +5.162% | +5.162% |
| Uncached input | 20620 | 18808 | -8.788% | -8.210% |
| Output tokens | 4010 | 4017 | +0.175% | -5.087% |
| Source lines (size, not quality) | 258 | 251 | -2.713% | -6.343% |
| Changed TS files | 10 | 10 | +0.000% | -8.333% |

| Pair | B−A CLI seconds (%) | B−A end-to-end seconds (%) | Input % | Cached % | Uncached % | Output % |
|---|---:|---:|---:|---:|---:|---:|
| 1 | +9.704 (+10.172%) | +13.363 (+12.289%) | -6.165% | -2.249% | -26.550% | +12.395% |
| 2 | -6.288 (-5.857%) | -8.757 (-7.298%) | +3.287% | +5.162% | -8.210% | -5.087% |
| 3 | -15.151 (-12.168%) | -6.587 (-4.775%) | +20.590% | +17.001% | +62.026% | -10.986% |

The timing direction changes by pair. Median CLI time is 2.107% lower for Expert,
but median end-to-end time is 1.764% higher; the median paired end-to-end change is
−4.775%. These small, variable observations do not justify a general speed claim.

## Quality and verification

All **48 engineering stages** passed: build, strict typecheck, ESLint, Prettier,
unit (4/run), integration (3/run), real HTTP API (10/run), structural SOLID (1/run).
That is 102 behavioral checks plus 6 structural checks. DoR frozen inputs, tools,
config and scope were verified; DoD was accepted only after all checks, source
scope and clean source commits. `verification.json` audits the retained hashes.

Source-only labels S1–S6 were randomized, scores written and hashed before revealing
`review-mapping.json`. Each scores correctness/maintainability/security/scope
2/2/2/2, with concrete file-based reasons in `review-scores-locked.json`: thin
controllers, actual abstract repository DI, focused services, defensive storage
copies, DTO null/type/checksum handling and no unrelated features. Blinding is
partial: one Codex operator built the harness and reviewed code; recognizable
styles and known passing acceptance remain. This is not independent human review.
Test quality is **N/A**, because the same fixed independent suite was used and no
run generated additional tests; test-writing ability is not established. DTO file/
class seams and the structural test's constructor/repository naming assumptions
may favor particular styles; black-box HTTP results are reported separately.

Additional model repairs: **0 in both arms**. In-turn failed shell commands: Normal
0, Expert 1. R06 autonomously recovered a Node/Prettier ancestor-metadata error
with preserve-symlink flags within its initial call; no human hint or new model
call. See `tool-audit.json`. Bootstrap/diagnosis interventions occurred outside the
matched series and are explicitly retained below; measured human solution edits
and repair hints are zero.

`python3 -m unittest discover -s tests -v`: **96 passed** in 15.570s (existing 84
plus 12 focused benchmark tests), before generation with the exact measured
harness. Native permission probes passed for every run. A real second benchmark
invocation was refused with exit 1 and unchanged model-event hashes. Main, Phase 1
runner/control/ledger and launchd hashes stayed unchanged; status confirmed running,
unpaused, PID 37127, issues 3–7 still passed. Credentials were not copied into
artifacts; raw model events remain private and are not committed.

## Retained failures and limits

Two whole earlier configurations were abandoned and retained, rather than mixing
or silently replacing their results:

- `startup-failure/`: CLI home canonicalization blocked before model events;
  0.078s CLI / 0.493s end-to-end; token usage unknown, not assumed zero.
- `nested-sandbox-failure/`: model completed but shell execution was unavailable;
  20.449s CLI / 20.915s end-to-end; 47,280 input / 38,528 cached / 8,752 uncached /
  433 output. Starter unchanged; engineering stages not run. No generated solution
  was manually repaired. Native reproduction and discarded-alternative diagnostics
  are in `native-blocker.json`; v3 started all three fresh matched pairs.

Resolved incidents are recorded in [the KB](../../docs/knowledge-base.md): probe
working directory, ancestor metadata, nested sandbox/explicit read denial and
R06 formatter recovery. These entries were excluded from all measured inputs.

Limitations: one small task, three pairs, coarse rubric, partial reviewer blinding,
readable acceptance tests/architecture seams, uncontrolled provider cache/scheduling
and background idle Phase 1 service. Cache was not reset; the failed earlier model
call may also have warmed shared prefixes. Only order was alternated, not randomized
beyond that mandated order. No statistical significance, general superiority,
production readiness or cost advantage is claimed. Historical P2-03 is not a fresh
sample: its 88.69s CLI / 115.33s total / 219,950 input / 190,848 cached / 4,012
output and different three-call policy are context only, not included in statistics.

Reproduction: retain the same frozen starter/dependencies, existing authenticated
CLI and configuration, then use a separate clean worktree/state with
`python3 -m scripts.benchmark`. Existing evidence/state intentionally prevents rerun;
never clear an interrupted execution to replay it. No main merge or P2-05 work.
