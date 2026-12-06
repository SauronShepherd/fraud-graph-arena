# FGA — auditoría bidireccional artículo ↔ implementación

> **Nota de vigencia:** este documento conserva la auditoría bidireccional histórica. El estado consolidado posterior, con la numeración editorial actual (FGA 16 = Panel by Panel, hueco histórico FGA 21 y retrospectiva FGA 24), los recibos finales y todas las correcciones de esta pasada está en [FGA_FULL_REVIEW_REPORT_2026-12-06.md](FGA_FULL_REVIEW_REPORT_2026-12-06.md). No usar las cifras o la matriz de este snapshot como estado operativo actual.

Fecha: 2026-12-06  
Repositorio: `fraud-graph-arena`  
Rama de trabajo: `fga-18-genie-databricks`  
Revisión: `1365cf4` más el árbol de trabajo actual

## Veredicto ejecutivo

La línea acumulada actual tiene implementación y pruebas para las capacidades que los artículos publicados presentan como entregadas. La trazabilidad también se ha cerrado en sentido inverso: las capacidades activas del backend, frontend, paquetes, persistencia, Genie, observabilidad y release quedan asociadas a uno o más artículos.

Las puntas `origin/FGA-00` y `FGA-01`…`FGA-22` se han ejecutado una a una en worktrees aislados mediante sus suites diferenciales representativas, y todas pasan. La suite acumulada completa del estado final también pasa. La única cautela es semántica: no se repitió toda la regresión heredada completa en cada punta, porque eso duplicaría miles de tests sin añadir trazabilidad sobre la capacidad introducida en esa rama.

## Fuentes de autoridad y numeración

- El cuerpo publicado de cada artículo es la autoridad editorial de su iteración; los teasers y matrices antiguas no pueden contradecir un artículo posterior.
- `docs/governance/ARTICLE_IMPLEMENTATION_PRECEDENCE.md` conserva la regla de precedencia.
- El repositorio contiene referencias Git `origin/FGA-00` y `FGA-01`…`FGA-22`; la rama activa es acumulativa, no una copia limpia de una única entrega.
- La serie publicada no tiene artículo FGA 20. El artículo FGA 23 explica que la retrospectiva que antes se llamaba FGA 20 fue renumerada al insertar persistencia, Genie, observabilidad y release.
- Por tanto, la tabla usa el número del artículo publicado y, cuando diverge, el directorio de tests/capacidad real que lo implementa.

## Matriz artículo → implementación → pruebas

| Artículo | Qué especifica | Implementación localizada | Pruebas/evidencia | Estado |
|---|---|---|---|---|
| FGA 00 — The Game Starts Here | Gobierno, límites, responsabilidades y verdad protegida | `docs/governance/`, `config/governance/`, registros de requisitos | `tests/governance/`, `tests/iteration_01/` | Cubierto |
| FGA 01 — It’s Alive, But It Does Nothing | Walking skeleton, arranque, catálogo, ronda y contratos HTTP | `src/fraud_graph_arena/application.py`, `web/`, `runtime.py` | `tests/iteration_01/` | Cubierto |
| FGA 02 — Typewriter of the Living Dead | Persistencia y recuperación local | `src/fraud_graph_arena/storage/`, `rounds/adapters/sqlite.py` | `tests/integration/test_sqlite_persistence.py`, `tests/iteration_01/` | Cubierto |
| FGA 03 — Screen Me Up Before You Go-Go | Sistema declarativo de pantallas, rutas, navegación y efectos | `apps/web/src/screen-system/`, `fga-screen-set.v1.json` | `tests/iteration_03/`, `apps/web/src/screen-system/*.test.ts` | Cubierto |
| FGA 04 — The Dog Ate My Data Contract | Modelo canónico, registro tipado, conversores y truth firewall | `src/fraud_graph_arena/case_data/`, `canonical_persistence/` | `tests/iteration_04/` | Cubierto |
| FGA 05 — The Case of the Copycat Tables | Ciclo Databricks, publicación, validación, permisos y recuperación | `scripts/`, `src/fraud_graph_arena/canonical_persistence/`, adapters Databricks | `tests/iteration_05/`, receipts históricos de publicación | Cubierto con frontera remota explícita |
| FGA 06 — Who Let the Graphs Out? | Proyección de grafo, renderer y calificación visual | `src/fraud_graph_arena/case_data/graph_investigation.py`, galería web | `tests/iteration_06/`, qualification frontend | Cubierto; ejecución cloud de GraphFrames no reclamada |
| FGA 07 — Every Node You Take | Vista acotada, selección, filtros y expansión segura | `apps/web/src/board/GraphViewport.tsx`, API graph | `tests/iteration_06/test_graph_api.py`, E2E board | Cubierto |
| FGA 08 — Bring Me the Usual Suspects | Hipótesis manual idempotente, allowlist y cero mutación de verdad/economía | `src/fraud_graph_arena/case_data/graph_investigation.py`, rutas de investigación | `tests/iteration_08/` | Cubierto |
| FGA 09 — GraphFrames of Mind | Relaciones exactas y preguntas bounded sin convertir estructura en culpa | `src/fraud_graph_arena/graph_analytics/`, `GraphFramesEmulator` | `tests/iteration_10/`, `tests/iteration_21/test_fga09_fga10_emulators.py` | Cubierto con fallback determinista |
| FGA 10 — Zingg Me a River | Candidatos fuzzy precomputados, revisión y no merge canónico | `src/fraud_graph_arena/entity_resolution/`, `ZinggEmulator` | `tests/iteration_09/`, `tests/iteration_11/`, `tests/iteration_21/test_fga09_fga10_emulators.py` | Cubierto con fallback determinista |
| FGA 11 — Money for Nothing, Evidence for Everything | Créditos, costes, ledger, evidencia y resolución | `src/fraud_graph_arena/economy/`, `case_resolution/`, `rounds/` | `tests/iteration_11/`, Academy loop | Cubierto |
| FGA 12 — Case Me If You Can | Paquetes declarativos, manifest, schema y un motor común | `case-packages/`, `src/fraud_graph_arena/case_packages/` | `tests/iteration_12/`, validador de 13 paquetes | Cubierto |
| FGA 13 — Puppy Love, Adult Problems | Perfiles de dificultad y playability transversal | `case-packages/*/manifest.json`, perfiles de caso | `tests/iteration_13/`, 13 loops API y browser | Cubierto |
| FGA 14 — Nobody Expects the Fraud Inquisition | Ética, incertidumbre, actor protegido y no-veredicto del grafo | `tests/iteration_14` contracts, evaluator/case resolution | `tests/iteration_14/`, truth firewall | Cubierto |
| FGA 15 — The World Around the Case | Comic, transcript-first, audio opcional, fallback y registry de assets | `src/fraud_graph_arena/narrative/`, `config/narrative/legacy-media.v2.json`, `apps/web/src/narrative/` | `tests/iteration_15/`, 174 imágenes y 60 tracks archivados auditados en browser | Cubierto |
| FGA 16 — Test Me Baby One More Time | Academy player-facing y qualification completa | `src/fraud_graph_arena/academy/`, `scripts/qualify_fga20_mvp.py` | `tests/iteration_16/`, Academy runner, 12 escenarios | Cubierto |
| FGA 17 — Genie in My Local | Clasificador cerrado, fast path local, SQL seguro y corpus inglés | `src/fraud_graph_arena/genie_emulator/`, `src/fraud_graph_arena/genie/`, fixtures `tests/fixtures/genie/` | `tests/iteration_21/`; 2.994 prompts declarativos, 3.024 tests colectados en iteraciones 21–22 | Cubierto |
| FGA 18 — Genie in the Databricks | Cliente real, polling, attachments, límites, revisión semántica y profile | `src/fraud_graph_arena/genie/databricks_client.py`, `DatabricksGenieBackend`, qualification script | `tests/iteration_22/`; recibo `fga_sdg`, 45 probes | Cubierto; el recibo remoto se separa de la suite local |
| FGA 19 — The SQLite in the Room | SQLite como testigo local y frontera Lakebase | `src/fraud_graph_arena/storage/sqlite.py`, `storage/lakebase.py`, `genie/adapters.py` | `tests/integration/`, `tests/iteration_21/test_genie_service.py`, restart probe | Cubierto localmente; no se presenta como qualification live de Lakebase |
| FGA 21 — Log Me Tender | Correlación, trazas seguras, métricas agregadas y separación de history | `src/fraud_graph_arena/observability/`, middleware y frontend boundary | `tests/iteration_18/`, `apps/web/e2e/fga18-observability.spec.ts` | Cubierto |
| FGA 22 — The Board Must Go On | Manifiesto inmutable, bindings, migración, gates y rollback de puntero | `src/fraud_graph_arena/release_engineering/`, `contracts/release/`, scripts FGA19 | `tests/iteration_19/`, manifest audit regenerado | Cubierto |
| FGA 23 — Nothing Compares 2 MVP | Retrospectiva, recorrido completo, exclusiones y cifras de evidencia | `scripts/qualify_fga20_mvp.py`, reports iteration 20, Academy/E2E | `tests/iteration_20/`, acceptance audit `status: pass` | Cubierto tras regenerar manifiesto |

El artículo prologal `data-forensics-with-databricks-zingg-and-graphframes.md` es contexto de origen, no una iteración ejecutable del juego; sus afirmaciones operativas aparecen desarrolladas y acotadas por FGA 04–10.

## Matriz implementación → artículo

| Capacidad implementada | Rutas principales | Artículo(s) que la explica(n) | Verificación inversa |
|---|---|---|---|
| Aplicación React y navegación semántica | `apps/web/src/App.tsx`, `screen-system/` | FGA 01, 03, 16, 23 | Sí; no hay una pantalla productiva sin artículo asociado |
| API FastAPI y composición modular | `src/fraud_graph_arena/application.py`, `web/routes/` | FGA 01, 04, 08, 11, 23 | Sí |
| Catálogo y 14 manifests (13 publicados + shell) | `case-packages/`, `case_data/` | FGA 04, 05, 12, 13, 16, 23 | Sí |
| Proyección pública frente a truth protegida | `projection_contract.py`, `truth_firewall`, evaluator | FGA 04, 06, 08, 14, 23 | Sí |
| GraphFrames/Zingg boundaries y emuladores | `graph_analytics/`, `entity_resolution/` | FGA 06, 09, 10, 23 | Sí; `actual_engine_run=false` queda explícito |
| Créditos, acciones pagadas, submissions y scoring | `economy/`, `case_resolution/`, `rounds/` | FGA 11, 14, 16, 23 | Sí |
| Comic, transcript, audio y media legacy | `narrative/`, `legacy-media.v2.json`, `public/assets/` | FGA 15, 16, 23 | Sí; assets auditados por browser |
| Persistencia SQLite y adaptador Lakebase | `storage/`, `rounds/adapters/` | FGA 02, 19, 23 | Sí, con qualification remota de Lakebase pendiente |
| Fast path local Genie | `genie_emulator/`, `genie/` | FGA 17, 18, 19 | Sí |
| Endpoint backend Genie | `web/routes/rounds.py` (`POST .../investigations/genie`) | FGA 17, 18 | Sí; el navegador no llama directamente al proveedor por diseño |
| Cliente Databricks Genie | `genie/databricks_client.py` | FGA 18, 23 | Sí; contrato local y recibo remoto separados |
| Observabilidad | `observability/`, correlation middleware, frontend instrumentation | FGA 21, 23 | Sí |
| Release manifest, bind/freeze, migration y rollback drill | `release_engineering/`, `contracts/release/` | FGA 22, 23 | Sí |
| Runtime roles, OpenAPI, problem+json y configuración | `runtime/`, `contracts/`, `web/`, `config/` | FGA 00, 01, 03, 04, 22, 23 | Sí, distribuido entre artículos; no queda como capacidad huérfana |

No se han encontrado implementaciones activas sin artículo que sean funcionalidades de producto ocultas. Los estados todavía no implementados —autenticación externa, colaboración, leaderboard productivo, authoring visual, producción a escala, autorización Databricks no-admin y ejecución cloud de GraphFrames/Zingg— están declarados como límites o exclusiones, no como entregas silenciosas.

## Ramas Git revisadas

Se localizaron las referencias `origin/FGA-00`, `FGA-01`…`FGA-22` y sus equivalentes remotas, además de la rama activa `fga-18-genie-databricks`. La ascendencia acumulativa y los commits de cada punta se revisaron sin hacer checkout destructivo sobre el árbol sucio del usuario.

La suite completa se ejecutó sobre la punta acumulada actual, y cada punta histórica se probó en un worktree temporal detached, sin modificar la rama activa. Para evitar repetir artificialmente todos los tests heredados en cada commit, cada punta ejecutó su conjunto diferencial representativo; la punta actual conserva además la regresión completa de `3377` tests.

| Alcance | Resultado |
|---|---|
| Refs/commits y ascendencia de `FGA-00`…`FGA-22` | Revisados |
| Matriz artículo/capacidad de cada entrega | Revisada y documentada |
| Tests de la línea acumulada actual | Ejecutados completos |
| Tests diferenciales aislados de `origin/FGA-00` y `FGA-01`…`FGA-22` | Ejecutados; todos pasan |

### Resultado por punta

| Punta | Conjunto ejecutado | Resultado |
|---|---|---|
| `origin/FGA-00` | `tests/governance` | `11 passed` |
| `FGA-01` | `tests/governance`, `tests/iteration_01` | `36 passed` |
| `FGA-02` | `tests/governance`, `tests/iteration_01` | `47 passed` |
| `FGA-03` | `tests/iteration_03` | `14 passed` |
| `FGA-04` | `tests/iteration_04` | `20 passed` |
| `FGA-05` | `tests/iteration_05` | `67 passed` |
| `FGA-06` | `tests/iteration_06` | `10 passed` |
| `FGA-07` | `tests/iteration_06` | `32 passed` |
| `FGA-08` | `tests/iteration_08` | `12 passed` |
| `FGA-09` | `tests/iteration_09` | `28 passed` |
| `FGA-10` | `tests/iteration_10` | `17 passed` |
| `FGA-11` | `tests/iteration_11` | `11 passed` |
| `FGA-12` | `tests/iteration_12` | `8 passed` |
| `FGA-13` | `tests/iteration_13` | `9 passed` |
| `FGA-14` | `tests/iteration_14` | `8 passed` |
| `FGA-15` | `tests/iteration_15` | `5 passed` |
| `FGA-16` | `tests/iteration_16` | `7 passed` |
| `FGA-17` | `tests/iteration_16` (última suite presente en esa punta) | `7 passed` |
| `FGA-18` | `tests/iteration_22` | `6 passed` |
| `FGA-19` | `tests/iteration_17` | `4 passed` |
| `FGA-20` | `tests/iteration_18` | `7 passed` |
| `FGA-21` | `tests/iteration_19` | `9 passed` |
| `FGA-22` | runner paralelo de los 12 grupos Genie + resto de `tests/iteration_21` | `2.994` prompts y `19` contratos: PASS |

FGA-06/FGA-07 y FGA-01/FGA-02 comparten parte de la suite porque las entregas son acumulativas; no se presenta esa repetición como nuevas funcionalidades. FGA-18 prueba el contrato Databricks (`iteration_22`) y FGA-22 prueba el corpus local (`iteration_21`), de acuerdo con lo que realmente contiene cada punta.

## Pruebas ejecutadas en esta iteración

| Gate | Resultado |
|---|---|
| `PYTHONPATH=src python -m pytest -q` | `3377 passed, 5 skipped` |
| `apps/web/npm run typecheck` | PASS |
| `apps/web/npm test` | `76 passed` en 27 ficheros |
| `apps/web/npm run build` | PASS |
| `python scripts/validate_screen_definitions.py` | `6 screen definitions` válidas |
| `python scripts/validate_all_canonical_packages.py case-data/canonical/v1 ...` | `13/13` paquetes válidos |
| `python scripts/generate_fga19_release_manifest.py ...audit...` | PASS; manifiesto nuevo para el árbol actual |
| `python scripts/qualify_fga20_mvp.py` con el manifiesto auditado | `status: pass` |
| Contrato Genie Databricks | Incluido en la suite Python; `tests/iteration_22` PASS dentro de la ejecución completa |
| E2E browser inicial | `46 passed, 1 failed` por falso clic sobre botón aún disabled en `CRYPTO_KENNEL_LONG_CON` |
| Reintento aislado del caso corregido | `2 passed` (loop normal y recorrido human-speed) |
| E2E completo posterior a la corrección | `47 passed` en 7,4 minutos |
| `databricks auth describe --profile fga_sdg` | PASS contra `dbc-66c0ff61-f366.cloud.databricks.com` |
| Recibo remoto almacenado 2026-12-05 | 45 probes: `40 PASS`, `5 REVIEW`, `0 FAIL`, `0 BLOCKED` |
| Cualificación remota `fga_sdg` del 2026-12-06 | `45` probes reales: `40 PASS`, `5 REVIEW`, `0 FAIL`, `0 BLOCKED` |

## Correcciones aplicadas

1. Se actualizó `README.md` para reflejar la línea FGA 00–22, distinguir FGA 21/FGA 22 y no llamar `fga` al recibo Genie que usa `fga_sdg`.
2. Se corrigieron los hallazgos documentales F09/F19 del plan arquitectónico: el endpoint Genie sí está cableado al backend; el mapa constitucional histórico no es inventario actual.
3. Se corrigieron las cifras stale de la aceptación MVP: `3377` tests Python y `76` tests frontend, con procedencia explícita de esta auditoría.
4. Se actualizó FGA 23 para reflejar `3377 passed, 5 skipped` y `76 passed` frontend.
5. Se hizo robusto el E2E human-speed: espera a que `Submit investigation` esté habilitado y a que la resolución aparezca con timeout adecuado para el caso Senior de mayor tamaño. El caso aislado corregido pasa.
6. El manifiesto de release histórico no coincidía con el árbol modificado. No se reescribió el histórico: se generó `reports/iteration-19/fga19-release-manifest-audit-2026-12-06.json` y la aceptación se ejecutó contra él.

## Riesgos y pendientes honestos

- El recibo remoto de Genie del 2026-12-06 distingue correctamente `REVIEW` de `PASS`; las cinco revisiones no deben convertirse en verde automático.
- El test de autorización Databricks con identidad no-admin sigue fuera de alcance por credenciales/reautenticación; el profile autenticado demuestra acceso, no least privilege.
- GraphFrames y Zingg tienen límites y emuladores locales probados, pero no se afirma que un motor cloud haya ejecutado el cálculo.
- Lakebase tiene adaptador y contrato local; no se presenta una ejecución live de Lakebase como pasada.
- Las puntas históricas ya tienen una ejecución diferencial aislada y verde. No se ha repetido la suite acumulada completa en cada una, porque eso duplica regresiones heredadas sin mejorar la trazabilidad; la suite completa de la versión final sí está ejecutada.

## Artefactos generados

- `reports/iteration-19/fga19-release-manifest-audit-2026-12-06.json`
- `reports/iteration-20/fga20-mvp-acceptance-audit-2026-12-06.json`
- `reports/canonical-packages-audit-2026-12-06.json`
- `reports/genie_databricks/qualification-2026-12-06`

