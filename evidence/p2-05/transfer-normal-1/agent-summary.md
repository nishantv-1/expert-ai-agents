Fixed [deliveries.ts](apps/books/src/deliveries.ts).

- Frozen baseline: 5/7 checks passed; duplicate lookups and shared lookup failures failed.
- Cause: coalescing began after `journal.find`, allowing overlapping callers to start separate pipelines.
- Change: register one promise before invoking adapters; share find/emit/save and release pending state after success or failure. Existing collision-safe keys and exported APIs remain unchanged.
- Verification: formatter, TypeScript `--noEmit`, diff checks, and all seven supplied checks passed using in-memory compilation. Independent host rebuild remains pending.

Guarantees apply within one receiver instance. A retry after emit succeeds but save fails may emit again; there is no durable exactly-once guarantee.

Knowledge records: none supplied.
