# Fraud Graph Arena

This repository contains the Fraud Graph Arena implementation built across the cumulative historical FGA-00…FGA-23 branch line. The published article sequence is now contiguous from FGA 00 through FGA 23. The current editorial sequence places panel timing in FGA 16, Academy qualification in FGA 17, local Genie in FGA 18, Databricks Genie in FGA 19, SQLite in FGA 20, observability in FGA 21, release engineering in FGA 22 and the MVP retrospective in FGA 23. The stored Genie qualification uses profile `fga_sdg`; older receipts may retain their historical profile label. Neither receipt is presented as proof that GraphFrames, Zingg or the hidden evaluator executed in a SQL Warehouse.

## Playable result

`launch → choose a path → choose a published case → create/start round → opening comic → investigate → pay for bounded analysis → submit → resolve → restart`

Every production screen is resolved through the versioned screen set, closed registries, semantic action boundary, deterministic machine, route codec, shared lifecycle host and centralized transition effect. The same game engine serves the Academy, Puppy, Adult and Senior package families; package manifests, not per-case branches, define the case-specific content.

The player-safe projection is deliberately separate from protected truth. The route, comic contract, state ownership, persistence boundary, composition root, tests and release receipts are real; the deterministic local adapters are labelled as fallbacks where a cloud engine is not qualified.

## Repository state and maintenance

The consolidated implementation is on `fga-18-genie-databricks` at commit
`e7ea537`. The same commit was pushed to the active branch and fast-forwarded
to the remote default branch `Iteration-02`; historical `FGA-*` and
`archive/*` branches remain immutable snapshots used for iteration history and
traceability. The repository has one main worktree and no temporary worktrees.

Generated outputs are intentionally ignored and disposable. The production
frontend build lives in `apps/web/dist` only after `npm run build`; local
runtime state lives under `.fga`; test results, caches, bytecode and package
build directories can be removed and regenerated. `apps/web/node_modules` and
`.venv` are local dependencies, not source assets, so they are retained when
the workspace is expected to run immediately.

The large `apps/web/public/assets/legacy` tree is versioned game content, not a
build cache: it contains the legacy image/audio catalogue used by the narrative
and release manifests. Do not remove it as part of routine cleanup. The
measured workspace after the 2026-12-06 cleanup was approximately 2.63 GB,
including about 1.46 GB of versioned legacy media and 765 MB of compacted Git
history. The complete cleanup record and the related repository refs are in
[`docs/REPOSITORY_STATE_2026-12-06.md`](docs/REPOSITORY_STATE_2026-12-06.md).

## Case catalogue and qualification boundary

The package catalogue contains fourteen manifests: the empty Academy shell plus thirteen canonical cases distributed across three Academy, three Puppy, four Adult and three Senior packages. The four paths are represented in the catalogue and share one engine. A package is playable only when its own publication and compatibility checks make it available; a path label is not permission to expose protected truth.

The authority boundary is explicit:

- the frontend renders state and sends commands;
- the backend owns path availability, case publication, credits, evidence disclosure and resolution;
- case packages own declarative content, schema, profile, narrative and asset references;
- the evaluator reads protected truth only on the server;
- the Databricks qualifier reads the active public projection and never mutates it.

The final acceptance receipt keeps delivered behaviour, deferred scope and unqualified claims separate.

## What is implemented

- React/TypeScript presentation under `apps/web`;
- FastAPI/Python backend under `src/fraud_graph_arena`;
- modular-monolith boundaries between catalogue, narrative, rounds, case packages, identity resolution, graph analytics, economy, case resolution, observability, persistence and web presentation;
- canonical path IDs, availability and access messages supplied by the catalogue API;
- fourteen versioned case manifests with three Academy, three Puppy, four Adult and three Senior canonical packages plus the empty Academy shell;
- package-driven opening and closing comic sequences with narration, alt text, URL-addressable page position and image fallback;
- bounded graph projection, entity-resolution candidates, graph analysis, credits, immutable submissions and protected evaluator truth;
- an enforced round lifecycle: `CREATED → INTRO_PENDING → ACTIVE`;
- board access blocked until the opening comic is completed or skipped;
- server-authoritative round state with memory and SQLite adapters;
- refresh-safe comic and board recovery from URL plus backend state;
- versioned `/api/v1` health, catalogue, round, opening, workspace, analysis and resolution contracts;
- explicit mapping between domain, API, persistence and presentation models;
- RFC 9457-style `application/problem+json` failures with correlation IDs;
- typed environment configuration and explicit dependency composition;
- a production image that serves the same built React application and API;
- explicit WEB, MAINTENANCE, EVALUATOR and MIGRATE runtime roots;
- a 1600×900 board geometry mapper, semantic board regions, asset hashes and release validation;
- keyboard-reachable unavailable investigation controls with typed semantic action IDs;
- Python, React component, screen-system and Playwright qualification tests;
- versioned declarative screen definitions with schema and graph validation;
- centralized navigation, cancellable screen data loading, semantic actions, lifecycle hooks and transition effects.
- FGA-21 structured observability with request correlation, safe traces, aggregate metrics, frontend error boundaries and declarative instrumentation selection (implemented in the historical FGA-18 test directory);
- separate observability events from player-visible investigation history, with redaction and sync/async behaviour-preservation tests;
- FGA-22 release bindings for frontend, backend, migrations, case packages, graph assets and analytics jobs (implemented in the historical FGA-19 test directory);
- immutable round/package version binding with forward-only SQLite migration and bind-or-freeze compatibility;
- machine-readable release manifests, explicit CI stages and a local promotion/rollback drill that keeps data rollback separate;
- FGA-23 machine-readable MVP acceptance, plan-versus-reality evidence and explicit next-season exclusions (implemented by the historical FGA-20 acceptance scripts);
- FGA-18 local-first Genie routing, deterministic emulator, grouped English corpus and safe SQL contract;
- FGA-19 Databricks Genie polling, attachment normalization, budget/error boundaries and qualification manifest;
- Canonical Model v1 packages, typed registry, registered converters and strict package validation;
- candidate-aware case-version-scoped persistence, typed DDL, active-pointer publication and recovery primitives;
- registry-generated physical targets and least-privilege layer grants for Databricks deployment.

## Install the Python application and tests

```text
python -m pip install -e ".[test]"
```

## Run locally

The canonical local runtime is a single application process, matching the
deployment shape used by a Databricks App. The launcher builds the React
frontend and then starts FastAPI; FastAPI serves both `apps/web/dist` and the
`/api/v1` endpoints.

From the repository root:

```text
$env:PYTHONPATH = "src"
python scripts/run_local.py
```

Open `http://127.0.0.1:8000/`. Stop the application with `Ctrl+C`.

The launcher uses SQLite by default and stores it in `.fga/fga.sqlite3`. To
restart without rebuilding the frontend:

```text
python scripts/run_local.py --skip-build
```

For frontend-only work, `cd apps/web; npm ci; npm run dev` remains available as
an optional hot-reload mode. It is not the canonical way to validate the
complete game.

## Run the verification gates

```text
$env:PYTHONPATH = "src"
python -m pytest -q

cd apps/web
npm run typecheck
npm run test
npm run test:e2e
npm run build

cd ..
python scripts/validate_screen_definitions.py
python scripts/validate_all_canonical_packages.py case-data/canonical/v1 --report .fga/canonical-packages.json
python scripts/qualify_fga20_mvp.py --output reports/iteration-20/fga20-mvp-acceptance-current.json
```

The MVP acceptance receipt runs the Academy scenarios, published-case regression and SQLite restart probe, then cross-checks the release and Databricks receipts. The browser suite covers the complete Academy loop and the public investigation path; the Python suite also retains the historical iteration regressions.

## Run the visual player engine

The first player-engine version opens a separate visible Chrome window and a
visual control panel at `http://127.0.0.1:8787`. The panel is the user-facing
interface: it lets you choose one, several or all independent cases, select the
human profile and speed, and inspect the live movement log:

```text
cd apps/web
npm run test:engine
```

Use the panel's `Play`, `Pause`, `Step` and `Reset` controls. `Step` executes
one movement and shows its case, reason, target and result in the live navigation
bar and timeline; the JSONL event log is stored under `.fga/player-engine/runs`.
The `Fullscreen` control expands the test center to the browser viewport.

The `Media capture` section is optional. `Take screenshot now` saves a PNG
checkpoint immediately; `Screenshot after each movement` saves one after every
engine step. `Record video` records the visible Chrome session as a WebM file
under `.fga/player-engine/media`; the video is finalized when the engine
closes Chrome.

The panel can run several independent cases or the complete 13-case matrix. The
same engine can also be pointed at another environment through its startup
options, but the normal workflow is visual and panel-driven.

```text
npm run test:engine -- --base-url http://127.0.0.1:8010
```

The command only boots the local control service; all case selection and
execution decisions are made in the panel.

The local application does not require any external database service. Override
the SQLite file with
`FGA_SQLITE_PATH` when a test or a parallel local session needs an isolated
file.

The Databricks deployment is the only remote persistence path: set
`FGA_ROUND_REPOSITORY=lakebase` and `FGA_LAKEBASE_URL` in that runtime, then
install the optional `lakebase` dependency group.

## Run the observability smoke (article FGA 21; historical implementation FGA-18)

The observability recorder is deliberately local and in-process. It follows one
training action through the HTTP boundary, selected domain methods, SQLite
round/ledger operations and the deterministic analytics result. The smoke also
checks that raw round and player identifiers and protected truth do not appear
in the trace:

```text
python scripts/fga18_observability_smoke.py
python -m pytest -q tests/iteration_18
python scripts/qualify_fga18_observability.py --profile fga_sdg --catalog sda_dev --schema sandbox --warehouse-id eded42c9d0a69b84 --report reports/iteration-18/databricks-fga18-observability-current.json
```

The Databricks command is a read-only public-boundary qualification. It does
not execute the local recorder or a hidden-truth query. The JSON
instrumentation catalogue selects registered instrumentation IDs; it never
contains Python code or executable expressions. Logs, metrics, traces and
game-event history remain separate surfaces.

## Run the release candidate checks (article FGA 22; historical implementation FGA-19)

FGA-19 treats a release as a compatible set of immutable units. The generated
manifest hashes the frontend, Python backend, migration, case-package, graph
asset and analytics boundaries. A round records the release, case package,
rules, scoring, economy, screen and API versions that created it. The next
release may improve the board; it does not silently rewrite that round.

```text
python scripts/generate_fga19_release_manifest.py --output reports/iteration-19/fga19-release-manifest-current.json
python scripts/validate_fga19_release.py --manifest reports/iteration-19/fga19-release-manifest-current.json
python scripts/fga19_release_smoke.py
python -m pytest -q tests/iteration_19
python scripts/qualify_fga19_release.py --profile fga_sdg --catalog sda_dev --schema sandbox --warehouse-id eded42c9d0a69b84 --manifest reports/iteration-19/fga19-release-manifest-current.json --report reports/iteration-19/databricks-fga19-release-current.json
```

The CI contract is in `contracts/release/fga19-ci-pipeline.json`. It names the
blocking stages from lint and unit tests through case validation, end-to-end,
deployment smoke. The release smoke first migrates an old
round database, then rejects a deliberately corrupted digest, promotes a valid
candidate and moves the application pointer back. It does not pretend that an
application pointer rollback restores database state.

The Databricks command uses profile `fga_sdg` only for the read-only public case
boundary in `sda_dev.sandbox`. It does not mutate a publication or query
protected truth. The local release manifest, SQLite
migration and rollback pointer remain local evidence.

## Run the MVP acceptance (article FGA 23; historical implementation FGA-20)

The retrospective turns the preceding receipts into one evidence-backed MVP report:

```text
python scripts/qualify_fga20_mvp.py --output reports/iteration-20/fga20-mvp-acceptance-current.json
python -m pytest -q tests/iteration_20
```

The report runs the Academy scenarios, published-case regression and SQLite
restart probe, then cross-checks the FGA-19 release and Databricks receipts. It
separates delivered behaviour from limited or deferred scope; it does not turn
the local qualification duration into a production latency claim.

## Export the OpenAPI contract

```text
python scripts/export_openapi.py
```

The generated contract is written to `contracts/openapi-v1.json`.

## Boundaries

- **Presentation** renders state and sends commands; it does not own path availability, catalogue or progression rules.
- **Round/game state** owns the selected path, selected case and `CREATED → INTRO_PENDING → ACTIVE` journey.
- **Case content** owns canonical path and spoiler-free Academy metadata.
- **Narrative** owns versioned opening and closing comic sequences, page order, transcript text and alt text.
- **Persistence** implements the round repository port; it does not invent game rules.
- **Analytics** is an application-owned boundary with deterministic local providers; a cloud provider may be qualified separately but cannot gain authority over player state or protected truth.

## Deliberate non-goals

The MVP does not claim collaboration, an external authentication provider, a visual case-authoring UI, community case publication, production-scale operations, a qualified non-admin Databricks authorization test or a cloud GraphFrames/Zingg execution. The graph and identity fallbacks are deterministic and useful for the player contract, but their receipts retain `actual_engine_run=false` when no named external engine ran.

## Release status

The MVP release line records the player journey, fourteen package manifests, bounded public projections, SQLite recovery, release binding, native startup checks, observability and the read-only Databricks boundary. It remains an MVP: the receipts prove the qualified slice, not universal scale, player delight or production authorization.

The skeleton walked into class. It learned to investigate, and it kept the unanswered questions in the report.
# Genie in My Local

El proyecto incluye un emulador determinista y un fast path de bajo riesgo para probar en local las preguntas sencillas que usan la superficie segura de Genie, sin LLM, red ni credenciales externas. Lee únicamente los fixtures `genie/` de los casos publicados con proyección canónica. Las preguntas complejas quedan como `LIVE_GENIE_REQUIRED` para una futura integración, sin añadir un proveedor concreto al núcleo local.

```powershell
$env:PYTHONPATH = "src"
python scripts/run_genie_emulator.py "How many published records and relationships are available for each case_id and case_version?"
```

Admite conteos y listados básicos de `records`, `relationships` y casos, con filtros `case_id` y `case_version`, en español o inglés. `classify()` devuelve `LOCAL_FAST_PATH` cuando la orden encaja en la gramática cerrada, `LIVE_GENIE_REQUIRED` cuando necesita una integración futura y `REFUSED_PROTECTED_DATA` cuando intenta pedir verdad protegida. El emulador solo expone la proyección segura del jugador; en ningún caso se consulta una tabla `truth/`.

La batería declarativa tiene un manifiesto en [`tests/fixtures/genie/english_queries.yaml`](tests/fixtures/genie/english_queries.yaml) y un fichero YAML independiente por grupo en [`tests/fixtures/genie/prompts`](tests/fixtures/genie/prompts). Contiene 2.994 frases inglesas distintas, con `test_id`, descripción, prompt y una lista `expected_sql`; una lista vacía representa una orden que debe rechazarse o continuar hacia una integración futura sin producir SQL. Las descripciones de grupo viven en el manifiesto, no se repiten dentro de cada prompt. El corpus aplica KISS y Pareto: muchas variaciones de las intenciones frecuentes, una gramática cerrada y casos negativos explícitos, en lugar de intentar entender cualquier frase. Los targets locales y la futura ruta Databricks comparten exactamente el mismo SQL canónico sobre las vistas lógicas `genie_records`, `genie_relationships` y `genie_publications`; los adaptadores traducen parámetros y namespace solo en el último instante.

Se puede ejecutar un grupo de forma aislada con `--genie-group count_records` o paralelizar los doce grupos con `python scripts/run_genie_corpus_groups.py --workers 4`. El runner usa procesos pytest independientes y no añade una dependencia de paralelización al runtime.

## Genie service boundary

El servicio común está en `fraud_graph_arena.genie`. Todas las consultas pasan primero por el emulador local y comparten el contrato `fga-genie-contract-v1`. Las intenciones seguras pueden ejecutarse mediante fixtures locales o renderizarse como el mismo SQL canónico para Lakebase y Databricks SQL. Una integración externa es un puerto opcional inyectable y no se configura ni se contacta en el runtime local por defecto; `DatabricksGenieBackend` queda preparado para Genie real y el SQL propietario que devuelva solo se expone si puede normalizarse a una intención canónica.

El endpoint jugable es `POST /api/v1/rounds/{round_id}/investigations/genie`. Acepta una orden, un destino (`AUTO`, `LOCAL`, `LAKEBASE`, `DATABRICKS_SQL` o `GENIE`) y hasta ocho operaciones explícitas en una petición. La trazabilidad registra la decisión local, las llamadas externas que sí se hagan, el SQL generado y enviado, y las estadísticas de filas, columnas, tamaño y latencia, aplicando la política de redacción existente. La arquitectura detallada está en [`docs/architecture/GENIE_SERVICE.md`](docs/architecture/GENIE_SERVICE.md).

## Run the remote Genie qualification

The remote battery uses the separately authenticated `fga_sdg` profile and a
player-safe Genie space. It writes a receipt that keeps transport success,
semantic review and blocked provider cases distinct:

```text
databricks auth describe --profile fga_sdg
$env:PYTHONPATH = "src"
python scripts/run_genie_databricks_qualification.py --profile fga_sdg --space-id 01f19eb4ac691d2c88e7b18a6da39b3b --manifest tests/fixtures/genie/databricks_exhaustive.yaml --output reports/genie_databricks/qualification-YYYY-MM-DD
```

The browser never receives the Databricks token and never calls Genie
directly. The endpoint and qualification runner are backend boundaries; the
stored receipt is not a substitute for the local contract tests.

