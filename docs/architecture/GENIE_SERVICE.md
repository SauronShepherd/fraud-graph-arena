# Genie service boundary

The game exposes one provider-neutral application service:

```text
player command
    -> GenieRequest
    -> deterministic local classifier
    -> canonical intent
    -> local fixture or canonical SQL (Lakebase/Databricks SQL)
    -> GenieResponse
```

`GenieApplicationService` is the routing policy. It always applies the local
classifier first. Protected or SQL-like input is rejected locally; a safe
intent may be sent to the explicitly selected Lakebase or Genie provider.
Unsupported questions can use the generic injected `ExternalGenieBackend` or
`DatabricksGenieBackend` only when an integration supplies one; the local
container does not create that connection. Protected truth and SQL-like input
fail closed.

## Contract

The public contract is `fga-genie-contract-v1` and contains one normalized
operation result per command. It includes status, route, backend, canonical
intent, optional SQL, columns, rows, safety, provenance, normalized errors and
basic response statistics. Provider-specific SDK objects are not part of this
contract.

The local parser supports a deliberately small closed grammar: count or list
cases, records and relationships, with optional `case_id` and `case_version`
filters. Explicit separators allow multiple commands in one request. The
conjunction in “records and relationships” remains one compound count, while
“count records and list relationships” becomes two operations.

## SQL targets

`render_sql()` returns one canonical SQL text for `LOCAL`, `LAKEBASE`,
`DATABRICKS_SQL` and `GENIE`. It uses the logical governed views
`genie_records`, `genie_relationships` and `genie_publications`, plus named
parameters such as `:case_id`. It never interpolates a catalog, schema or case
value into the public statement, so the SQL and its fingerprint remain stable
across supported targets.

Lakebase translates `:name` to psycopg's `%(name)s` markers only
at the driver boundary. Their namespace is a connection/session concern, not
part of the public SQL contract. When the web container uses the Lakebase
repository, the same Lakebase connection boundary is injected into
`LakebaseSqlBackend`; SQLite and memory modes remain self-contained.

## GraphFrames and Zingg-style modes

The player-facing GraphFrames and Zingg labels are extensible investigation
contracts, not promises to load or execute those third-party engines. The
current providers are deterministic local emulators and expose
`actual_engine_run=false`. The dedicated investigation panel uses the same
semantics for bounded graph analysis and identity candidates. Future providers
can replace those ports without changing the typewriter or player contract.

## Declarative local corpus

The source of truth for the English SQL contract tests is the manifest
`tests/fixtures/genie/english_queries.yaml` plus one YAML file per semantic
group under `tests/fixtures/genie/prompts/`. Each case has exactly four fields:
`test_id`, `description`, `prompt` and `expected_sql`. Group descriptions live
in the manifest, so the case description identifies only the behavior under
test. `expected_sql` is a list so an explicit multi-operation prompt can
describe more than one statement, and it is empty for unsupported, protected
or unsafe input. The generic loader discovers every group; it does not contain
a second prompt list in Python. The fixture contains 2,994 distinct English
prompts across twelve groups: broad coverage of high-frequency wording around
a small safe grammar, not an LLM-shaped grammar with unbounded interpretations.
That is the Pareto choice: spend test volume on the paths that matter and keep
the parser KISS.

The default pytest run executes every group in one process. A selective run is
available for focused work:

```text
python -m pytest -q tests/iteration_21/test_genie_english_corpus.py --genie-group count_records
```

For local or CI parallelism, the standard-library runner starts one pytest
process per group and limits concurrency explicitly:

```text
python scripts/run_genie_corpus_groups.py --workers 4
```

This keeps the ordinary test command simple while making group-level sharding
reproducible when the full corpus is the bottleneck.

The parametrized suite checks the local classifier, local-first routing,
canonical SQL text, multi-operation ordering, fail-closed behavior and the
absence of physical or engine-specific names. It is intentionally local and
does not contact any external provider or Databricks workspace.

## Databricks and real Genie extension point

The contract is ready for optional Databricks qualification without making
Databricks a prerequisite for gameplay. The game query path is Lakebase when
that repository is selected. `DatabricksSqlBackend` and
`DatabricksWarehouseExecutor` accept an injected warehouse transport, while
`DatabricksGenieBackend` accepts an injected `GenieProviderClient`. Both
adapters normalize results to the same `GenieResponse`; neither opens a
connection by itself. Local tests use only fakes and the canonical renderer,
so remote qualification remains a separate, explicitly requested activity.

## Observability

The service emits structured events through the existing privacy-safe recorder:

- `genie.request.received`
- `genie.route.decided`
- `genie.request.sent`
- `genie.response.received`
- `genie.sql.generated`
- `genie.sql.submitted`
- `genie.sql.response.received`
- `genie.response.completed`
- `genie.request.failed`

Events carry request and operation correlation, backend, route, SQL fingerprint,
dialect, duration, row/column counts and response size. Commands and SQL
parameters are not logged as raw values; generated SQL is parameterized and
the recorder applies the existing redaction policy. Provider SQL is represented
by a fingerprint unless it can be normalized to the canonical contract.

## HTTP entry point

```text
POST /api/v1/rounds/{round_id}/investigations/genie
```

Example body:

```json
{
  "question": "How many records are available?",
  "target": "AUTO",
  "max_operations": 8
}
```

The selected round supplies the case scope. `AUTO` uses the local fast path and
only falls back to an injected generic provider for unsupported, non-protected
commands. The extension point is deliberately provider-neutral: adding a
future transport does not change `GenieRequest`, `GenieResponse` or the
canonical SQL contract.
