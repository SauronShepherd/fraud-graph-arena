# Fraud Graph Arena

This repository is the historical `FGA-12` snapshot of Fraud Graph Arena. The code, tests and receipts in this checkout are authoritative only for this milestone. The complete package-driven MVP is maintained on `FGA-20`; later release claims must not be back-projected here.

## Playable result

This branch's playable surface is milestone-specific. Reproduce it from the code, tests and receipts in this checkout; later FGA packages and the final cross-path release claims do not apply here.

The current full-game result is documented on FGA-20, not by this historical branch.

## Why this snapshot is separate

Each FGA branch freezes one point in the series. Catalogue availability, narrative scope, package count and Databricks receipts must be read from this branch's own contracts and reports. A later branch may extend the same modules without making that later capability part of this snapshot.

## What is implemented

> The inventory below describes code present in this checkout. Run the listed tests and inspect the branch receipts before attributing a later FGA capability to this snapshot.

- React/TypeScript presentation under `apps/web`;
- FastAPI/Python backend under `src/fraud_graph_arena`;
- modular-monolith boundaries between catalogue, narrative, round/game state, persistence adapters, analytics boundary and web presentation;
- canonical path IDs, availability and access messages supplied by the catalogue API;
- case and catalogue content available at this milestone, governed by this branch's contracts and tests;
- a generic opening/closing comic-sequence domain contract;
- two accessible opening comic pages with narration, alt text, URL-addressable page position and image fallback;
- narrative and closing-sequence scope available at this milestone;
- an enforced round lifecycle: `CREATED → INTRO_PENDING → ACTIVE`;
- board access blocked until the opening comic is completed or skipped;
- server-authoritative round state with memory and SQLite adapters;
- refresh-safe comic and board recovery from URL plus backend state;
- versioned `/api/v1` health, catalogue, round, opening and workspace contracts;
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
- Canonical Model v1 packages, typed registry, registered converters and strict package validation;
- candidate-aware case-version-scoped persistence, typed DDL, active-pointer publication and recovery primitives;
- registry-generated physical targets and least-privilege layer grants for Databricks deployment.

## Install the Python application and tests

```text
python -m pip install -e ".[test]"
```

## Run the backend

```text
python -m fraud_graph_arena.runtime
```

The API is available under `http://127.0.0.1:8000/api/v1`.

## Run the frontend

```text
cd apps/web
npm ci
npm run dev
```

Vite proxies `/api` to the backend on port `8000`.

## Run the tests

```text
python -m pytest -v

cd apps/web
npm run typecheck
npm run test
npm run test:e2e

python scripts/validate_screen_definitions.py
python scripts/run_iteration_03_gate.py --report reports/iteration-03/gate.json
```

The Playwright tests define the UI scope for this historical snapshot. Later branch capabilities are not inferred from this checkout.

## Run the Iteration 01 gate

After Python and frontend dependencies are installed:

```text
python scripts/run_iteration_01_gate.py --report reports/iteration-01/gate.json
```

The gate runs Python tests, frontend typechecking, component tests and Playwright. The iteration is not formally closed until every reported check has status `passed`.

## Run the production-equivalent image

```text
docker compose up --build
```

Open `http://127.0.0.1:8000`. The final image contains the built frontend and backend and stores rounds in the `fga-data` volume.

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
- **Analytics** has a port but no implementation or authority in I01.

## Deliberate non-goals

There is no real ranked case content or player-facing evaluator behaviour. The graph gallery remains a safe presentation/interaction lab and does not authorize investigation or mutate canonical evidence. The `fga` Databricks evidence covers the current sandbox qualification, while the administrator identity cannot prove non-admin denial.

## Release status

The current FGA-06 release line is qualified locally and tagged through the release evidence workflow. Strict delivery status remains 24/25 in-scope obligations (96%) because the historical FGA05 immutable closure cannot be reconstructed from the current identity; Astra is not claimed because no local target or registered tooling exists.

Iteration 01 proves architectural continuity without spending any real-case spoilers.

The skeleton walks into class. It still solves nothing.

