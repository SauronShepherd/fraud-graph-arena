# Local Genie service

The player-facing query path is intentionally local and deterministic:

```text
player command
    -> bounded parser and safety guard
    -> canonical local intent
    -> local emulator or optional PostgreSQL adapter
    -> GenieResponse
```

`GenieApplicationService` owns splitting, correlation IDs, safety refusals,
operation ordering and response aggregation. Unsupported, quoted or SQL-like
input fails closed before it reaches an executor.

`ExecutionTarget` exposes only `AUTO`, `LOCAL`, `LAKEBASE` and `GENIE`. The
normal gameplay path resolves safe questions through `LocalGenieBackend` and
never requires a hosted service. `LakebaseSqlBackend` is retained as an
optional PostgreSQL-compatible adapter for deployments that explicitly select
it; local tests use fakes or SQLite-backed state.

`render_sql()` produces one canonical, parameterized statement over the logical
views `genie_records`, `genie_relationships` and `genie_publications`. Values
remain named parameters until the final local adapter boundary. Protected truth,
unbounded prompts and unsafe input are never exposed to the player.

Every operation returns status, route, backend, intent, SQL metadata, rows,
provenance, safety flags and bounded query statistics. The ledger records the
request and the resulting receipt without storing raw secrets or unbounded
player input.

The local contract is covered by the Genie service, HTTP, emulator and corpus
tests. No remote provider or container runtime is required to build, test or
play the game.
