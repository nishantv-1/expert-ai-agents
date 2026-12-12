Fixed [deliveries.ts](/private/tmp/expert-ai-agents-p2-05/.poc-state/learning/transfer-expert-2/workspace/apps/books/src/deliveries.ts) on `main`.

The frozen baseline passed 5/7 checks. Pending work was registered after awaiting the journal lookup, allowing overlapping callers to run separate pipelines.

The fix registers a deferred promise synchronously and shares the entire find/emit/save pipeline. Cleanup runs on success or rejection; completed calls replay the journal. Exports, signatures, and collision-safe tenant/event keys remain unchanged.

Verification:

- All seven supplied checks passed against source compiled in memory.
- TypeScript `--noEmit`, Prettier check, and `git diff --check` passed.
- Only the authorized source file changed; no commit or push.

KB-ASYNC-001 informed synchronous ownership publication and cleanup across the full asynchronous interval. No KB file was updated because edits are restricted to source TypeScript.

The host’s independent rebuild remains pending. No lint script is supplied; HTTP checks are inapplicable. Coalescing applies within one receiver instance; a retry after an external side effect succeeds but persistence fails can emit again.
