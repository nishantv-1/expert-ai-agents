# P2-05 continuous learning — issue #14

**Verified file-based retrieval and traceable application; no measured advantage.**
The Expert source fix passed first attempt. On the different transfer defect,
Normal and Expert both passed **2/2 first attempt and finally (100%; 0 percentage
points difference)** and tied **8/8** on the coarse review rubric. Expert's median
end-to-end duration was **19.588% higher**, input **11.788% higher**, and output
**26.231% higher**. Normal is sufficient for this example; do not claim learning
improved correctness, quality or efficiency.

## Distinct defects and learning loop

Both exact baselines, requirements, independent tests, instructions and rubric
were frozen at `df66da45dcbc02599107f4ccf80df1d5fecc0cf3`, before either solution.
`inputs.json` preserves their hashes. Each broken baseline's deterministic tests
failed in three pre-solution reproductions while its other groups passed.

- **Source:** a capacity-one reservation service without existing coordination;
  separate customers could both pass asynchronous count and persist. Expert added
  a per-resource promise queue protecting count plus awaited insert, with finally
  release and identity-safe cleanup. The host independently verified the actual
  root cause/diff, capacity winner, unrelated-resource progress and failure retry:
  all 6 behavior cases and 7 engineering stages passed. CLI 55.486s; end-to-end
  64.822s; 87,819 input / 72,832 cached / 14,987 uncached / 1,674 output tokens.
- **Transfer:** a webhook receiver already had a pending-operation map, but awaited
  persisted journal lookup before registering it. Duplicate deliveries escaped
  coalescing; the contract requires shared receipt/failure rather than rejecting
  capacity losers. Fixes moved lookup into a deferred find/emit/save pipeline and
  registered its promise synchronously. This is adaptation, not a renamed source
  queue or source-patch copy. Original fixtures remain broken and frozen; fixes
  exist only in actual run evidence/bundles.

The operator independently reviewed the source fix before capturing the single
canonical `KB-ASYNC-001` in [learning-records.json](../../docs/learning-records.json).
It records context, symptoms, actual cause/resolution, no failed fix attempt,
Node 22.22.3/TS 5.9.3 limits, prevention and hashed verification links. The record
was frozen at `8d1248f` before transfer and remained byte-identical throughout.
Capture/verification is operator-curated; selection and delivery to Expert are
implemented in Python. This is not automatic model-weight training or autonomous
unreviewed knowledge ingestion.

`scripts/knowledge.py` selects by backend component, Node major and at least two
literal task keywords; VERIFIED status, expiry and existing matching evidence
hashes are mandatory. Identical IDs deduplicate; conflicting IDs, irrelevant,
stale, unverified and invalid-link records are excluded. The transfer query matched
six keywords. Only bounded principle/constraints/prevention/provenance cross the
boundary, never executable commands or the source patch. Focused tests cover
selection, exclusion, deduplication, evidence/path safety and freeze gates.

Both Expert runs selected and explicitly cited `KB-ASYNC-001`. Their actual diffs
register the shared operation before scheduled lookup runs, protecting the entire
async interval. Independent tests assert one lookup/emit/save for three overlapping
participants, shared lookup rejection and retry, persisted replay, and independent
collision-safe tenant/event keys. [Application evidence](learning-application.json)
links selected IDs/hashes, summaries, source and check receipts. Citation alone
was not accepted as proof. Normal's actual prompts contain no record or expert
profile; all actual initial prompts are retained. Traceability and implementation
consistency are verified; counterfactual necessity/causal benefit are not.

## Matched execution and actual measurements

Two fresh sequential pairs: Normal/Expert, then Expert/Normal. All used the same
existing gpt-6.1-sol / medium, Codex 0.177.1, Node 22.22.3, copied fingerprinted
tools, 900s task/30s check bounds and maximum one additional model repair. Reused
P2-04 execution, metrics, scope, lock, fresh Git stores/CLI homes and native policy;
only small fixture/check/prompt hooks were added. Source-only writes, read-only
current tests/baseline/tools, blocked prior/source solutions/KB/history and shell
network, and disabled browser/web/apps/plugins/memory/delegation are identical.
Actual native probes ran before each execution; no simultaneous benchmark work.

| Transfer run | CLI wall s | End-to-end s | Overhead s | Input | Cached | Uncached | Output |
|---|---:|---:|---:|---:|---:|---:|---:|
| transfer-normal-1 | 56.060 | 61.860 | 5.800 | 88,215 | 71,936 | 16,279 | 1,926 |
| transfer-expert-1 | 55.656 | 60.966 | 5.310 | 91,929 | 78,720 | 13,209 | 1,785 |
| transfer-expert-2 | 68.530 | 73.782 | 5.252 | 98,101 | 80,640 | 17,461 | 2,344 |
| transfer-normal-2 | 45.840 | 50.817 | 4.977 | 81,777 | 68,992 | 12,785 | 1,345 |

`model_seconds` is full CLI wall time (client, network, reasoning, tools), not pure
inference. End-to-end follows P2-04: export/init through probes, model, independent
checks, source commit/capture; shared dependency preflight, KB curation and later
review/report/bundle packaging are excluded. Overhead = end-to-end minus CLI.
Actual transfer durations sum to **247.425s**; source plus transfer **312.247s**.
Tokens are emitted usage; uncached = input minus cached, unknowns never zeroed.
No monetary cost is inferred; existing allowance only, no purchases/new services.

Percentages are `(Expert−Normal)/Normal × 100`; positive time/tokens means more.
With two values, arm medians are their mean; median paired percentages differ.

| Metric | Normal median | Expert median | Median difference % | Median paired % |
|---|---:|---:|---:|---:|
| CLI seconds | 50.95 | 62.093 | +21.870 | +24.389 |
| End-to-end seconds | 56.3385 | 67.374 | +19.588 | +21.873 |
| Overhead seconds | 5.3885 | 5.281 | -1.995 | -1.462 |
| Input | 84996.0 | 95015.0 | +11.788 | +12.086 |
| Cached | 70464.0 | 79680.0 | +13.079 | +13.157 |
| Uncached | 14532.0 | 15335.0 | +5.526 | +8.857 |
| Output | 1635.5 | 2064.5 | +26.231 | +33.477 |
| TS lines (size, not quality) | 47.5 | 47.5 | +0.000 | +0.000 |

| Pair | CLI delta s (%) | End-to-end delta s (%) | Input % | Cached % | Uncached % | Output % |
|---|---:|---:|---:|---:|---:|---:|
| 1 | -0.404 (-0.721) | -0.894 (-1.445) | +4.210 | +9.431 | -18.859 | -7.321 |
| 2 | +22.690 (+49.498) | +22.965 (+45.192) | +19.962 | +16.883 | +36.574 | +74.275 |

## Quality, verification and limits

All **35 engineering stages** passed: build, strict typecheck, ESLint, Prettier,
unit, integration, deterministic concurrency. Total independent behavior cases:
6 source + 7×4 transfer = **34**. HTTP tests are inapplicable to these isolated
constructor-injected backend modules; SOLID/cohesion is source-reviewed, not a
claim of running the historical Books structural/API suite.

Four shuffled source-only aliases were scored and hashed before revealing their
mapping. All scored correctness/maintainability/safety/scope **2/2/2/2**. Concrete
reasons and partial-blinding limits are in `review-scores-locked.json`: small
shared-pipeline fixes, stable exports, key independence and failure cleanup. Two
transfer outputs are byte-identical; the other differences are comments/defensive
cleanup. Fixed independent test-writing quality is N/A. This coarse demo rubric
is not production/security certification or an external human quality audit.

No failed solution samples, additional model repair calls, human source edits or
human repair hints. Expected broken-baseline commands exited nonzero in all five
runs and are retained as reproduction, not counted as repairs. Expert transfer 2
also had one unexpected TypeScript CLI realpath failure, recovered with symlink
flags in the same initial turn. Its time/tokens remain included. All operator
bootstrap incidents and that recurrence are documented in [the KB](../../docs/knowledge-base.md):
preflight sequencing, nonexistent-artifact assertion, restricted Node discovery,
raw TAP diagnostic whitespace and the existing Node entrypoint-resolution entry.
No bootstrap error consumed a model call; no code sample was selectively rerun.

`python3 -m unittest discover -s tests -v`: **112 passed in 16.532s** (96 existing,
16 focused). Source and target original tests/hashes remain frozen. All five exact
source commits are retained as verified Git bundles with source, diffs, check logs,
actual prompts and retrieval receipts. A real duplicate invocation was refused
with no new model events. Main and Phase 1 script/ledger/launchd hashes are unchanged;
service running/unpaused, PID 37127, issues 3–7 still passed. Credentials and raw
sensitive model events are not published; existing credentials were not copied.

Limits: one principle/two distinct fixtures, only two transfer pairs, readable
acceptance tests, provider cache/order/latency, single operator/partial blinding.
The operator knew the target requirements while curating generic source learning;
no target solution existed then, but this is potential curation bias. No profile-only
control was run to conserve allowance, so profile and KB effects cannot be separated.
Normal found essentially the same fix. No significance, general superiority or
causal efficiency gain is established. Guarantees are single-instance only; emit
success followed by journal-save failure can emit again on explicit retry.

Reproduce from frozen inputs with retained tools and fresh isolated state using
`scripts/learning.py`; existing/uncertain IDs deliberately refuse replay. Verification
and KB freeze must precede transfer. No new dependency/framework/infrastructure,
other-repository changes, main merge or P2-06 work.
