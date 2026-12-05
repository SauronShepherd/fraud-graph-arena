# ADR-FGA10-005 — Optional local GraphFrames and Zingg providers

## Decision

FGA keeps the published-artifact path as the default and prepares, behind the
same FGA-owned contracts, two optional local provider modes:

- `PRECOMPUTED`: the current deterministic path over published artifacts.
- `REAL`: use the configured local GraphFrames or Zingg provider and fail
  explicitly when its local runtime is unavailable.
- `AUTO`: try the real local provider and use the precomputed provider only
  for an unavailable or unsupported provider boundary.

The public game services, economy, review semantics, protected-truth boundary
and response contracts do not depend on Spark, GraphFrames or Zingg types.

## Scope

This increment prepares provider selection and local adapters only. It does
not connect to Databricks, serverless compute, remote warehouses or hosted
provider APIs. It does not tune Spark, introduce Feather or Arrow, add a
reusable Spark-session runtime, change game costs, or change the default
latency profile.

The local GraphFrames adapter creates a local Spark session for a real request,
builds the player-safe vertices and edges, runs the bounded native operations
it supports and normalizes the result into the existing FGA response shape.
Unsupported metrics remain explicit provider boundaries; `AUTO` may fall back
for those boundaries.

The local Zingg adapter deliberately uses a configured runner hook. Zingg's
Python integration is a PySpark program that also relies on the Zingg CLI, so
the version-specific model, field definitions, phases and output layout stay
outside the game service. The runner receives published person records and
returns player-safe candidate rows; FGA owns normalization, KISS/Pareto
ordering and review semantics.

## Configuration

```text
FGA_GRAPHFRAMES_MODE=PRECOMPUTED|REAL|AUTO
FGA_ZINGG_MODE=PRECOMPUTED|REAL|AUTO
FGA_SPARK_MASTER=local[2]
FGA_SPARK_APP_NAME=fraud-graph-arena-local-analytics
FGA_ZINGG_RUNNER=package.module:function
FGA_ZINGG_WORK_DIR=.fga/zingg
```

`REAL` is intended for an explicitly prepared local development environment.
The default remains `PRECOMPUTED`, so a normal game process never imports or
starts either optional provider.

## Acceptance criteria

1. Default tests remain independent of optional provider packages.
2. `REAL` never silently falls back.
3. `AUTO` falls back only at a typed availability/support boundary.
4. Provider output retains `actual_engine_run`, generation mode and framework
   semantics so a real result cannot be confused with a curated artifact.
5. Local tests use only local Python/Spark process boundaries; no Databricks
   test is part of this increment.
