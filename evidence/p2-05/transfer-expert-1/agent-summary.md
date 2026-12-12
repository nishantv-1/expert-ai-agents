Fixed [deliveries.ts](/private/tmp/expert-ai-agents-p2-05/.poc-state/learning/transfer-expert-1/workspace/apps/books/src/deliveries.ts) on `main`; exported APIs remain unchanged.

The frozen baseline passed 5/7 checks. The race occurred because `journal.find` ran before pending ownership was registered. The fix registers a shared promise before adapter work and covers the complete find/emit/save pipeline. Identity-checked cleanup releases it after success or failure, without caching completed receipts.

Verification:

- TypeScript compilation: passed using the required symlink flags.
- Supplied checks against rebuilt edited source: **7/7 passed**.
- Supplied formatter write/check and `git diff --check`: passed.
- Only `deliveries.ts` changed; no commit or push.

Applied **KB-ASYNC-001** to publish ownership synchronously and protect the entire asynchronous pipeline. No KB file was updated because the authorized edit scope permits only source TypeScript.

Limits: coordination remains per receiver instance; no durable or distributed exactly-once guarantee. No lint command is configured, and HTTP checks are inapplicable. Independent host verification remains pending.
