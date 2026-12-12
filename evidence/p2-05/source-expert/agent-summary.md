Fixed [reservations.ts](apps/books/src/reservations.ts) on `main`.

- Baseline: 5/6 checks passed; overlapping requests persisted two reservations.
- Root cause: count and insert could interleave for the same resource.
- Change: a per-resource promise queue protects both operations and releases in `finally`. Store records, original errors, exports and API signatures remain preserved.
- Verification: edited build passed all six supplied checks, TypeScript compilation, Prettier check and `git diff --check`.

Safety covers one service instance; multiple instances/processes remain outside scope. Host verification is pending. No lint configuration exists; HTTP checks are inapplicable.

No knowledge records were supplied or found. No KB was created because edits are restricted to source TypeScript. No commit or push.
