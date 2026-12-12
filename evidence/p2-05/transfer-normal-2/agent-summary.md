Fixed [deliveries.ts](apps/books/src/deliveries.ts).

The frozen baseline passed 5/7 checks: concurrent callers performed separate journal lookups because coalescing began after `find`.

The pending promise now covers the full find/emit/save pipeline and is registered before lookup starts. Cleanup releases successful and failed operations, allowing persisted replay and explicit retries without caching completed receipts. Exports and API signatures remain unchanged.

Supplied formatter and TypeScript compilation passed; all seven supplied checks passed against the edited build. Host verification remains pending. Coalescing applies only within one receiver instance; retries after an emit succeeds but saving fails can emit again.

No knowledge records were supplied.
