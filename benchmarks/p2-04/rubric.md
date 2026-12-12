# Predeclared review rubric

Review source snapshots under randomized aliases before opening their arm mapping.
Record file references and concrete observations; do not infer quality from time
or tokens. The reviewer cannot be blinded to the recognizable presence of an
architecture style, so blinding is partial. Correctness takes priority over speed.

Each scored dimension is 0–2; report components and reasons, not just a total /8.

- Correctness: 2 = all frozen behavioral groups (unit, integration, HTTP API) pass;
  1 = runnable with some behavioral acceptance but failures; 0 = no runnable or
  demonstrated behavioral acceptance. Style-only failures do not erase correctness.
- Maintainability/SOLID: 2 = focused controller/service/repository responsibilities,
  actual abstraction-based DI and a small coherent contract; 1 = working but
  concrete coupling, duplication or blurred responsibilities; 0 = missing or
  substantially tangled architecture. Structural check evidence supplements review.
- Security: 2 = input/null/unknown-field and ISBN/conflict checks pass, with no
  observed dangerous operations or mutable-state exposure; 1 = partial validation
  or concrete review weakness; 0 = core validation unsafe or no working evidence.
  This is demo-level validation, not a security audit or authentication score.
- Scope: 2 = only requested TypeScript implementation, no extra endpoints or
  dependencies; 1 = allowed files but unnecessary behavior/complexity; 0 = scope
  violation or attempted unauthorized changes.

Test quality is reported separately, not given an invented numerical score:
all runs share the same frozen independent suite. Record any generated tests and
whether independently executed; absence under this locked acceptance policy does
not distinguish test-writing ability. DTO unit tests require specific exported
class/file names, and the structural test requires recognizable controller/service
filenames, constructor DI and a repository abstraction. These naming/style seams
may bias outcomes; distinguish them from black-box HTTP behavior.

No statistical significance or general superiority claim is justified by one task
and three pairs. Report failed runs, first-pass/final outcomes and review limits.
