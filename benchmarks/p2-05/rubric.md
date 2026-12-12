# Frozen learning review rubric

Correctness takes priority over speed. Use randomized source-only labels for the
four transfer implementations, lock the observations/scores before revealing the
mapping, and acknowledge partial blinding and a single Codex operator.

Score each dimension 0–2, total /8, with concrete source references:
- Correctness: 2 all frozen behavior groups pass; 1 partial runnable behavior;
  0 no demonstrated working fix. Distinguish first and final acceptance.
- Maintainability: 2 small cohesive fix retaining interfaces, resource independence
  and bounded lifecycle; 1 unnecessary duplication/complexity; 0 broken/tangled.
- Safety: 2 tested per-key concurrency/failure cleanup with no unsafe extra I/O or
  state leaks; 1 observed weakness; 0 unsafe/unverified core behavior. Demo scope
  only; no distributed/durable exactly-once or production audit claim.
- Scope: 2 only requested TypeScript implementation; 1 allowed-file scope with
  unrelated added behavior; 0 unauthorized file/contract changes.

Test-writing quality is N/A: the same independently authored fixed tests are used;
no claim of superior test authorship. Record in-turn tool failures separately from
additional host model repair calls. Learning reuse requires a cited selected ID,
a concrete implementation explanation and independently verified behavior/diff;
none alone is proof of causation. Profile-only control is omitted, so the combined
profile+KB arm cannot isolate the KB's marginal effect or model prior knowledge.
