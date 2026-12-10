# Auditoría integral — Fraud Graph Arena (juego + artículos + imágenes)

**Fecha:** 2026-12-06 · **Rama del juego:** `fga-18-genie-databricks` (HEAD `ea4b7f0`) · **Tipo:** auditoría de solo lectura, sin modificaciones en ningún repo.

Rutas auditadas:

| Carpeta | Ruta |
|---|---|
| Juego | `C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena` |
| Artículos | `C:\Users\angel.alvarez\PycharmProjects\articles\src\content\articles\fga` (00–24 + casebook + data-forensics = 26 ficheros) |
| Imágenes | `C:\Users\angel.alvarez\PycharmProjects\angelic-assets\images\articles\fga` (25 carpetas, 58 ficheros) |

---

## 1. Resumen ejecutivo

El proyecto está muy trabajado y es, en general, coherente: los 100 enlaces internos entre artículos resuelven, las cifras de catálogo (14 manifests = 1 shell + 13 casos; 32 datasets; 20 componentes; 12 escenarios) coinciden con el repo, no hay secretos en el código ni inyección SQL evidente, el ciclo de ronda y la idempotencia de la economía están bien resueltos, y el frontend tiene typecheck limpio, sin `any` ni `ts-ignore`. Los problemas se concentran en **tres frentes**:

1. **Un bug crítico de corrección en el juego**: el evaluador no puede puntuar ni dar el final correcto en 10 de los 13 casos canónicos (G-B-001), y los tests no lo detectan porque puntúan con escenarios QA (G-B-002).
2. **Deriva entre artículos y juego**: varios artículos describen un estado anterior del código (Zingg "precomputado", costes 5/2 créditos, tests inexistentes, IDs de versión antiguos, perfil `fga_sdg` vs `fga`), y el artículo 19 afirma verificaciones automáticas que el script no hace.
3. **Publicación e imágenes**: imágenes fijadas a commits **no publicados** (404 en CDN), artículo 20 en `draft` pero enlazado, casebook sin página, portadas con erratas y datos que contradicen el texto, y ~110 MB de PNG sin optimizar.

### Contadores por severidad y carpeta

| Carpeta | Crítica | Alta | Media | Baja | Mejora | Total |
|---|---:|---:|---:|---:|---:|---:|
| Juego — backend (G-B) | 1 | 2 | 9 | 10 | 1 | 23 |
| Juego — frontend web (G-W) | 0 | 2 | 7 | 10 | 2 | 21 |
| Juego — datos/specs/docs (G-D) | 2 | 3 | 9 | 10 | 2 | 26 |
| Artículos + imágenes 00–04 | 0 | 2 | 14 | 24 | 7 | 47 |
| Artículos + imágenes 05–09 | 0 | 5 | 8 | 26 | 4 | 43 |
| Artículos + imágenes 10–14 | 0 | 3 | 17 | 27 | 2 | 49 |
| Artículos + imágenes 15–19 | 0 | 9 | 18 | 17 | 4 | 48 |
| Artículos 20–24, casebook, data-forensics + transversales | 0 | 4 | 19 | 26 | 13* | 62 |
| **Total** | **3** | **30** | **101** | **150** | **35** | **319** |

\* 6 de las "Mejora" de este lote son confirmaciones de "sin hallazgo". Los hallazgos transversales de la sección 4 **repiten** problemas ya contados por lote (son una vista agrupada), no se suman al total.

### Top 12 (lo que conviene arreglar primero)

| # | ID | Qué | Sev. |
|---|---|---|---|
| 1 | G-B-001 | Evaluador: compara `record_id` con `entity_id` y las reglas de final están vacías → 10/13 casos dan siempre `BARKING_UP_THE_WRONG_TREE` (máx. 500/1000) | Crítica |
| 2 | G-B-002 | La suite puntúa con "escenarios QA" (`environment == "test"`), no con el algoritmo real; por eso el #1 pasa CI | Alta |
| 3 | X-02 | Imágenes de 03, 16, 17, 18, 19 fijadas a commits solo locales (angelic-assets "ahead 2") → 404 en jsDelivr/raw | Alta |
| 4 | A-19-001 | El art. 19 afirma "passes automáticos / oráculo" y el script solo valida el recibo del proveedor; 6 de 39 PASS son probes locales | Alta |
| 5 | A-10-001 / A-10-002 | Art. 10 (y 11, 14) describe Zingg "precomputado" con costes 5/2; el juego usa `ZinggEmulator` en runtime con costes 3/3 | Alta |
| 6 | A-20-001 / A-CB-001 | Art. 20 en `draft:true` pero enlazado desde 19 y 22 (404); casebook sin slug público y sin enlaces entrantes | Alta |
| 7 | I-24-001 | Portada del 24: "313 pytest, 18 E2E, twentieth case"; el texto dice 3377 tests y 47 E2E | Alta |
| 8 | A-16-001 | Art. 16 desfasado tras el commit `5d92df6` (182 paneles nuevos, 181 huérfanos, tests 7→8 y 76→84) | Alta |
| 9 | G-W-001 | `ResizeObserver` del tablero nunca se engancha: modo compacto y geometría 1600×900 son código muerto | Alta |
| 10 | G-W-002 | Mute / reduced-sensory no afectan a música ni voz del comic; TTS no se cancela al salir | Alta |
| 11 | A-03-002 / I-03-001 | Art. 03: 23 líneas con `\*` rompen el formato; PNG de 3.1 y 3.3 MB con WebP huérfanos | Alta |
| 12 | G-B-006 | README afirma imagen de producción y CI; no hay receta de imagen histórica ni `.github/` | Alta |

Además, fuera del top: email personal en `docs/iteration-05/TRACEABILITY.md`, IDs de warehouse/space propios hardcodeados en README y scripts, y 1.4 GB de assets binarios versionados.

---

## 2. Alcance y método

- **Qué se revisó:** 8 revisores en paralelo, uno por área: backend+tests (`src/`, `tests/`, `scripts/`, `sql/`, `config/`), frontend (`apps/web`), datos/specs/docs (`case-data`, `case-packages`, `contracts`, `schemas`, `specifications`, `qualification`, `docs`, `reports`) y 5 lotes de artículos con sus imágenes (cada imagen abierta y vista). Cada artículo se leyó completo y se contrastó con el repo y con los blobs de angelic-assets fijados por hash.
- **Verificación propia:** el hallazgo crítico G-B-001 lo he comprobado yo leyendo `case_resolution/evaluator.py`, `service.py` y los CSV de `A1_BONE_LEDGER` (ver su evidencia).
- **Comandos de lectura/verificación usados por los revisores:** `git ls-files/ls-tree/log/cat-file/show`, `grep`, `du`, `md5`, `npm ls`, `tsc --noEmit` (exit 0), `pytest --collect-only` (3387 tests), `vitest run`, un script propio en scratchpad que ejecutó el evaluador real contra los 14 paquetes, `WebFetch` de 4 páginas de docs.databricks.com y varias fuentes del casebook.
- **Los revisores no pudieron escribir sus ficheros** de hallazgos (el entorno lo rechazó), así que entregaron el texto en mensajes; este informe lo consolida y reformatea. Los IDs son los de cada revisor.

### Lo que NO se pudo verificar
- **Suite pytest completa:** no terminó (muy lenta; el corpus Genie son 2995 de 3387 tests). Se ejecutaron ~100 sin fallos visibles; no hay resumen pass/fail global.
- **Playwright, build de Vite/Astro, `npm audit`** (requiere red/escribe en repo) y comportamiento real en navegador (autoplay, fullscreen, axe, responsive): solo análisis por lectura.
- Lakebase/Postgres, cliente Databricks real, concurrencia real de SQLite, imagen runtime no soportado (no existe receta de imagen histórica).
- Varias fuentes externas del casebook (páginas vacías o PDF ilegible) y algunas afirmaciones sobre Databricks Genie / Lakebase (marcadas "No verificado").
- **Efectos colaterales:** un revisor ejecutó `vitest run` y `pytest --collect-only` dentro del repo del juego (pueden haber tocado cachés ignorados). Ver sección 11.3.

### Contexto del estado de los repos al empezar
- Juego: árbol limpio (rama `fga-18-genie-databricks`).
- `articles`: ya tenía cambios sin commitear **previos a la auditoría** en `ArticleCatalog.astro`, borrado de `public/404.html` y artículos 12–19 (añadidos de "Next in the Series"/"Source Code" y algún cambio de contenido). Se auditó el contenido actual del disco.
- `angelic-assets`: limpio, pero "ahead 2" de origin.

---

## 3. Mapa de inventario

### 3.1 Artículo ↔ imágenes ↔ iteración/feature del juego

| Art. | Slug (resumido) | Palabras | Imágenes (peso) | Iteración / feature real en el repo |
|---|---|---:|---|---|
| DF | data-forensics-with-databricks-zingg-and-graphframes | 6972 | 3 PNG (3554/3553/1459 KB) | Pre-serie: teoría de ER y grafos |
| 00 | the-game-starts-here | 5789 | 2 PNG (307/324 KB) | Visión / spec v10.0 |
| 01 | its-alive-but-it-does-nothing | 8457 | 2 PNG (324/188 KB) | Walking skeleton (it.01) |
| 02 | typewriter-of-the-living-dead | 5421 | 2 PNG (288/186 KB) | Layout 1600×900, i18n |
| 03 | screen-me-up-before-you-go-go | 4193 | 2 PNG (3163/3340 KB) + 2 WebP huérfanos | Screen system declarativo |
| 04 | the-dog-ate-my-data-contract | 6961 | 2 PNG (649/693 KB) | Contratos de datos |
| 05 | the-case-of-the-copycat-tables | 4340 | 2 PNG + 2 WebP huérfanos | Canonical Model v1, 32 datasets |
| 06 | who-let-the-graphs-out | 4899 | 2 PNG (2868/2981 KB) + 2 WebP | Cualificación de motores de grafo |
| 07 | every-node-you-take | 3800 | 2 PNG (510/651 KB) | Proyección de grafo acotada |
| 08 | bring-me-the-usual-suspects | 4684 | 2 PNG + `cover.png/webp` huérfanos | Comandos de investigación / hipótesis |
| 09 | graphframes-of-mind | 2043 | 2 PNG (2729/3251 KB) | Analítica de grafos |
| 10 | zingg-me-a-river | 2062 | 2 PNG (2299/2721 KB) | Resolución de identidad |
| 11 | money-for-nothing-evidence-for-everything | 3068 | 2 PNG (2704/1394 KB) | Economía y créditos |
| 12 | case-me-if-you-can | 2681 | 2 PNG (2671/1430 KB) | Paquetes de caso |
| 13 | puppy-love-adult-problems | 2512 | 2 PNG (2747/3399 KB) | Rutas Puppy/Adult/Senior |
| 14 | nobody-expects-the-fraud-inquisition | 2964 | 2 PNG (2805/3229 KB) | Ética / evaluación |
| 15 | the-world-around-the-case | 2926 | 2 PNG (2698/3275 KB) | Narrativa y audio |
| 16 | panel-by-panel | 2382 | 2 PNG (3721/3762 KB) | Comics por panel |
| 17 | test-me-baby-one-more-time | 2894 | 2 PNG (2584/2800 KB) | E2E por escenarios |
| 18 | genie-in-my-local | 2681 | 2 PNG (2355/2767 KB) | **README: FGA-21** (Genie local) |
| 19 | genie-in-the-databricks | 3537 | 2 PNG (2818/2986 KB) | **README: FGA-22** (Genie Databricks) |
| 20 | the-sqlite-in-the-room | 2884 | 2 PNG (2366/2815 KB) | Persistencia SQLite/Lakebase (**draft**) |
| **21** | *(no existe)* | — | — | Hueco intencionado (ver X-01) |
| 22 | log-me-tender | 2797 | 2 PNG (2291/2299 KB) | **README: FGA-18** observabilidad |
| 23 | the-board-must-go-on | 2510 | 2 PNG (2317/2270 KB) | **README: FGA-19** release |
| 24 | nothing-compares-2-mvp | 4252 | 2 PNG (2327/2332 KB) | **README: FGA-20** MVP |
| CB | casebook-the-stories-behind-the-cases | 4480 | 2 PNG **solo en `articles/public`** (4198/4111 KB) | `case-data/` y `case-packages/` |

### 3.2 Huérfanos
- **Artículo sin carpeta de imágenes en angelic-assets:** casebook.
- **Ficheros de imagen sin referencia:** `03/1.webp`, `03/2.webp`, `05/*.webp`, `06/*.webp`, `08/cover.png`, `08/cover.webp`. Los 181 PNG de comic antiguos de `apps/web/public/assets/legacy/cases/fga16/` quedan sin referencia tras el commit `5d92df6`.
- **Carpetas de imágenes sin artículo:** ninguna. **Referencias al artículo 21:** ninguna de enlace/imagen; solo se explica el hueco en 16, 20 y 24.
- **Juego sin artículo:** 14 manifests ↔ casebook (cubierto); `src/genie/` real (cliente Databricks) ↔ art. 19.

---

## 4. Hallazgos transversales (vista agrupada)

> Estos puntos agrupan hallazgos ya listados por lote; sirven para planificar el trabajo por tema.

### X-01 · Numeración artículo ↔ iteración ↔ README ↔ rama · Media · Verificado · M
- README: FGA-18 observabilidad, FGA-19 release, FGA-20 MVP, FGA-21 Genie local, FGA-22 Genie Databricks. Artículos: 18 Genie local, 19 Genie Databricks, 22 observabilidad, 23 release, 24 MVP. Tests: `tests/iteration_21/22` para Genie. La rama se llama `fga-18-genie-databricks`. El README dice "FGA 00–22" y los artículos llegan al 24.
- El hueco del 21 es intencionado, pero se explica de **tres formas distintas** en 16, 20 y 24; la tabla de renumeración del 16 es inconsistente (A-16-004, A-X-002).
- Además `rule_version` citada como `fga18-…` (repo `fga17-…`), seeds `fga17-…` (repo `fga16-…`).
- **Sugerencia:** una tabla única artículo → iteración → ruta de tests (en README y en la serie) y una sola explicación del 21.

### X-02 · Imágenes fijadas a commits no publicados o antiguos · Alta · Verificado · S
- `2b34852` (03), `8999df2` (16) y `80b0350` (17, 18, 19) **no existen en ninguna rama remota**: 6–8 imágenes darán 404 (los de `80b0350` ya devuelven 404 por HTTP). `163f5f9` (data-forensics, imagen 3) solo está en una rama `codex/…`.
- `69d26be` (06) y `88db38d` (08) sirven versiones **antiguas** que contradicen el texto (ver I-06-001, I-08-001/002).
- Hay 10 hashes distintos en la serie y 4 convenciones de URL (jsDelivr con hash, raw.githubusercontent en 11–15/17/18, ruta local en 09/10/20/22/23/24/DF/casebook).
- **Sugerencia:** `git push` de angelic-assets, unificar a jsDelivr con **un** hash actual (o un tag), y validarlo con un script (`curl -I` por cada `image:` del frontmatter) en CI.

### X-03 · Premisa "precomputado" y costes obsoletos en 09–11, 14 · Alta · Verificado · L
- Los artículos 10, 11 y 14 describen candidatos de Zingg **precomputados** con campos KISS/Pareto y costes de **5** (Zingg) y **2** (grafo). El juego actual calcula candidatos en runtime con `ZinggEmulator`/`GraphFramesEmulator` (commit `e5a8761`, 2026-12-05), el coste real es **3/3** (`ACTION_COSTS`, `ANALYSIS_COST=3`; Adult 5, Senior 7 en grafo) y el propio art. 11 se contradice (5/2 vs "reserve 3"). El 09 dice "two credits".
- **Sugerencia:** reescribir 09–11 y 14 describiendo el emulador, o añadir aviso "diseño FGA-10 sustituido en FGA-21", y regenerar las infografías.

### X-04 · Perfil Databricks `fga` vs `fga_sdg` · Media · Verificado · XS
- Los recibos de las iteraciones 13, 15, 19 usan perfil `fga`; `fga_sdg` es el de Genie (45 probes). Los artículos 13 (cambio sin commitear), 15 y 23 dicen `fga_sdg`. Las infografías de 13 dicen "fga".

### X-05 · Imágenes: peso, erratas y contenido reciclado · Media · Verificado · M/S
- Casi todas las imágenes desde la 03 pesan **1.4–4.2 MB** (≈110 MB en total); existen WebP de 03/05/06/08 sin referenciar; solo 00–02 están en 800 px. El hero es `loading="eager"`.
- Erratas de generación recurrentes: "BONE S, NOT FORGOT TEN" (10, 15, 17, 18), "LABEES" (04), "The Dectective" (19), "LOG METENDER" (22), "eeding/crediss" (11), "FRAUD GRAPHARENA" (18), dobles puntos ("REVERT..", "LEDGER..").
- Todas las portadas llevan fechas/"© 2025" ficticias frente a `publishedAt` 2026, y la numeración de portadas no sigue el orden (01 y 02 idénticas; 04 anterior a 02/03).
- Props reciclados que no pertenecen al tema: taza "ENTITY RESOLUTION ≠ GUILT" y notas "Same name? Maybe…" en 10, 12, 13, 14, 15, 22, 23.
- Varias infografías contradicen el texto: 04 ("13 cases"), 09 (coste, panel GraphFrames), 11 (aritmética del libro de cuentas), 18 ("2,995 passed"), 19 (resultados inventados 2,841/87/66), 23 (v1.8→v1.9), 24 (313/18).
- **Sugerencia:** pipeline de optimización (WebP/AVIF ≤500 KB, 1200–1400 px), `alt` descriptivo del hero, y regenerar las portadas con errores usando un prompt sin fechas ni texto largo.

### X-06 · `publishedAt`, orden y `readingTime` · Media/Baja · Verificado · XS
- 16 solo tiene fecha (00:00) y ordena antes que 14 y 15; 18 y 20 empatan (2026-12-07T22:00); 19 (12-10) va después de 20, 22, 23 y 24.
- `readingTime` del frontmatter no coincide con el calculado en la mayoría (19: 28/16, 09 y 10: 16/10, 13: 19/12, DF: 25/34, 24: 17/20). La página muestra el calculado (`ArticleDetail.astro:95`), por lo que el campo es decorativo.

### X-07 · Estilo editorial · Baja · Verificado · M
- Cursiva integral en 12–17 y 22–24 (prosa normal en 18, 19, 20, casebook); ortografía UK/US mezclada (18 vs 19); "Next in the Series" duplicado en 01, 06, 07, 08, 11; notas internas publicadas (16, casebook, 03, 04); tags sin respaldo ("Databricks" en 10, 11, 12, 14; "Graph Analytics" en 01, 02, 04).

### X-08 · Catálogo y rutas · Alta/Media · Probable · XS
- `/fga/` lista solo DF y 00–12; 13–24 están en `unlistedArticleSlugs`; el casebook no figura en ninguna lista. El art. 20 es `draft:true` y 19/22 lo enlazan.

### X-09 · Privacidad e higiene · Media · Verificado · S
- Email personal (`@gmail.com`) en `docs/iteration-05/TRACEABILITY.md`; warehouse ID, space ID y perfiles propios hardcodeados en README y >10 scripts (dos warehouses distintos); `sda_dev` como default en `src`.

---

## 5. Hallazgos — JUEGO

### 5.1 Backend, tests y repositorio (G-B)

**Áreas verificadas como limpias:** sin secretos ni rutas `C:\Users` en `src/scripts/tools/sql/config`; SQL parametrizado; guard `truth_leak_paths` y ámbito de caso forzado (`CASE_SCOPE_MISMATCH`), ninguna ruta sirve `truth/`; ciclo de ronda CREATED→INTRO_PENDING→ACTIVE→SUBMITTED correcto; `charge` atómico con idempotencia por hash; `Settings` valida producción (Lakebase, CORS explícito); sin TODO/FIXME/HACK en `src/scripts/tools/sql/config`.

#### G-B-001 · El evaluador no puede dar nota ni final correctos en 10 de 13 casos canónicos
- **Archivos:** `src/fraud_graph_arena/case_resolution/evaluator.py` L26-48, L118-151, L248-259; `case_resolution/service.py` L55-70; `case-data/canonical/v1/{A1-A4,P1-P3,S1-S3}_*/truth/{ending_rules,entities}.csv`
- **Categoría / Severidad / Confianza:** bug · **Crítica** · **Verificado** (ejecución del revisor + lectura mía)
- **Evidencia:**
  1. `submit` valida los sospechosos contra `record_id` de `published/records.csv` (p. ej. `PR-CHESTER-01`), pero `_primary_ids`/`_protected_ids` comparan con `entity_id` de `truth/entities.csv` (`P-CHESTER`). No hay mapeo record→entity en `service.py` ni en `evaluator.py` (solo T1/T2/T3 comparten IDs).
  2. En `A1_BONE_LEDGER`, `truth/ending_rules.csv` tiene `condition_expression` **vacía** en todas las reglas, y `_ending_from_rules` hace `if not condition: continue`.
  3. Salida real medida por el revisor: `BONE_LEDGER 430 BARKING_UP_THE_WRONG_TREE`, `CRYPTO_KENNEL_LONG_CON 500 BARKING_UP_THE_WRONG_TREE`; igual en los otros 8. Con el principal en Academy: `ACADEMY_T01 … (850, 'CLEAN_COLLAR')`.
- **Problema:** en Adult/Puppy/Senior la "conclusión" vale 0 siempre, `false_accusations` es siempre 0 y el final es siempre "Barking Up The Wrong Tree" (máx. 500/1000), incluso con una jugada perfecta. Contradice el README ("same engine serves Academy, Puppy, Adult and Senior").
- **Corrección:** (a) añadir mapeo record→entity al paquete y aplicarlo en el evaluador; (b) rellenar `condition_expression` o implementar `required_gates_json`; (c) hacer que el validador de paquetes falle si `CLEAN_COLLAR` no es alcanzable; (d) test de "jugada perfecta" por paquete **sin** QA scenarios.
- **Esfuerzo:** L

#### G-B-002 · Los tests puntúan con "escenarios QA", no con el algoritmo de producción
- **Archivos:** `application.py` L186 (`use_qa_scenarios=settings.environment == "test"`); `evaluator.py` L228-234; `tests/iteration_11/test_game_economy_and_resolution.py` L33
- **Categoría / Severidad / Confianza:** test · **Alta** · **Verificado**
- **Evidencia / problema:** con la bandera, `evaluate` toma `expected_score`/`expected_ending` de `truth/test_scenarios.csv`. El comportamiento difiere por entorno y la suite verde no cubre la lógica real; es la razón de que G-B-001 pase inadvertido.
- **Corrección:** quitar la rama QA del servicio; test que compare `evaluate()` real con las filas golden. **Esfuerzo:** M

#### G-B-006 · No hay receta de imagen histórica ni CI, pero el README afirma imagen de producción
- **Archivos:** `runtime-histórico/` (vacía), raíz, README L28, `contracts/release/fga19-ci-pipeline.json`
- **Severidad:** Alta · **Verificado** · **Categoría:** reproducibilidad/spec
- **Evidencia:** `git ls-files | grep -iE 'receta de imagen histórica|orquestación histórica|runtime no soportadoignore'` solo devuelve `reports/iteration-06/runtime no soportado-local-smoke-*`; no existe `.github/`.
- **Problema:** afirmación no reproducible; sin receta de imagen histórica no se puede comprobar que `truth/` (junto a `published/` en cada paquete) no se empaqueta.
- **Corrección:** versionar receta de imagen histórica multi-stage con `archivo de exclusión histórico` que excluya `truth/`, `reports/`, `build/`, y un workflow de CI; o retirar la afirmación. **Esfuerzo:** M

#### Hallazgos de severidad Media

| ID | Archivo(s) | Problema (evidencia) | Corrección | Esf. |
|---|---|---|---|---|
| G-B-003 | `evaluator.py` L157-170, L230-246 | Enviar 0 sospechosos con claims completos da 500/1000 (`ACADEMY_T02 none suspects 500 THE_SCENT_WENT_COLD`: evidencia 250 + disciplina 150 + eficiencia 100). "Relationship interpretation" se concede entero si hay algún pago. *(Verificado)* | Condicionar disciplina y eficiencia a que haya conclusión; puntuar interpretación por claims | S |
| G-B-004 | `evaluator.py` L157-170 vs L236-243 | Dimensiones reescaladas: `evidence = maxima[1] if complete else 50` frente a `min(maxima[1], len(claims&required)*50)`; si `total != score` se reescala y el residuo se suma a "conclusion". El desglose del recibo no corresponde a las reglas. *(Verificado por lectura)* | Calcular componentes una vez y `score = sum` | S |
| G-B-005 | `evaluator.py` L136-178 | Parser de reglas frágil: `.replace("(","").replace(")","").split("and")` parte identificadores con "and", pierde precedencia; `score>=` devuelve True; hechos desconocidos → `False`/`-1` sin error (G-B-001 es consecuencia). | Regex `\band\b`/`\bor\b`; validar hechos al cargar el paquete; documentar gramática | M |
| G-B-007 | `rounds/adapters/sqlite.py` L94-137; `rounds/service.py` L96-121, L153-166 | `save()` escribe `credits_remaining` y `version` de la copia leída sin `WHERE version=?`: un `charge` concurrente se pierde (crédito gratis) o `version` retrocede; `start()`/`complete_intro()` no incrementan `version`. *(Probable)* | `WHERE id=? AND version=?` con ConflictError; unificar `version` | M |
| G-B-008 | `rounds/adapters/sqlite.py` (7 usos), `economy/repository.py` (5), `case_resolution/repository.py` (6) | `with self._connect() as c:` solo hace commit/rollback; no cierra. Fugas de descriptores y `-wal/-shm` bloqueados en Windows. | Helper con `contextlib.closing` común | S |
| G-B-009 | `web/routes/rounds.py` L82-98; `genie_emulator/emulator.py` L362-375 | Endpoint Genie sin check de ronda ACTIVE ni cobro (otros servicios sí); lista hasta 100 filas del caso sin flag de truncado. *(Probable; no se verificó si equivale a evidencia)* | Exigir ACTIVE, decidir si es gratuito (solo conteos), añadir `truncated` | S |
| G-B-010 | `web/routes/rounds.py` L30-52, L318-336; `config.py` L45 | Identidad = cabecera `X-Player-ID` sin autenticación; `require_player_identity=False`; `player_id.strip() or "demo-hercule"`; el `player_id` se devuelve en la respuesta. *(Verificado)* | Documentar como stub o firmar identidad; vetar `demo-hercule` en producción | M |
| G-B-012 | `observability/core.py` L205, L355, L400, L432 | `self._events: list` sin `maxlen`, habilitado por defecto: memoria sin cota. | `deque(maxlen)` configurable | XS |
| G-B-019 | README L1-3, L92-103, L168-170, L216-224; ~12 scripts `qualify_*`/`activate_*`/`load_*`; `genie/*` | Tras `cd apps/web … cd ..` el cwd es `apps/` y `python scripts/validate_screen_definitions.py` falla; dos warehouses distintos (`eded42c9…` en README y 2 scripts, `e444f399…` en >10); perfiles `fga`/`sda`/`fga_sdg`; `sda_dev` default en `src`; space-id en README; mezcla PowerShell/bash; "FGA 00–22" vs artículos hasta 24; rama `fga-18` con README FGA-19…22 entregados. | Corregir `cd`; leer warehouse/profile/space de env sin default personal; alinear numeración | S |

#### Hallazgos Baja / Mejora

| ID | Sev. | Archivo(s) | Problema | Corrección | Esf. |
|---|---|---|---|---|---|
| G-B-011 | Baja | `web/problem_handlers.py` L82-103 | 401/403/422 salen como `HTTP_ERROR` genérico; el 404 de "submission not found" sale como `ROUTE_NOT_FOUND`. | Usar `FgaError` y mapear excepciones del grafo | S |
| G-B-013 | Baja | `release_engineering/migration.py` L24-47; `rounds/adapters/{sqlite,lakebase}.py` | `INSERT OR REPLACE INTO schema_migrations` en cada arranque; tabla `rounds` definida 3 veces; default `'fga18-legacy'` vs `'legacy-release'`. | `INSERT OR IGNORE`; migraciones numeradas únicas | S |
| G-B-014 | Baja | `application.py` L188; `genie/service.py` | Destinos LAKEBASE/DATABRICKS_SQL/GENIE devuelven siempre UNAVAILABLE; futuro polling de hasta 600 s en endpoint síncrono agotará hilos. | Limitar el enum a AUTO\|LOCAL; timeouts en Settings | S |
| G-B-015 | Baja | `genie/service.py` L18-22, L52-53 | `_UNSAFE_INPUT_PATTERN` (lista negra con comillas/select/update/delete) evita `max_operations` y da falsos positivos. | Documentar y cubrir falsos positivos con tests | XS |
| G-B-016 | Baja | `application.py` L207-212; `runtime/__main__.py` L8 | Docs/OpenAPI siempre activos; `uvicorn.run(host="0.0.0.0", port=8000)` sin leer Settings. | `docs_url=None` en production; `FGA_HOST/PORT` default 127.0.0.1 | XS |
| G-B-017 | Baja | `case_resolution/service.py` L48-92 | Carrera entre `get_by_key` y `add`: el 2.º POST con la misma clave choca con `UNIQUE(round_id)` y da 500. | Capturar `IntegrityError` → recibo existente o 409 | S |
| G-B-018 | Baja | `economy/service.py` L61-92 | Reembolso y asiento en conexiones separadas: si falla `add/update` el saldo sube sin asiento. | Una transacción | M |
| G-B-020 | Baja | `pyproject.toml` | Directas pinneadas, transitivas libres, sin lockfile; `__pycache__` de CPython 3.12 y 3.13 con pytest 9.0.2/9.1.1/9.2.0 vs pin 9.0.2. | Lock (uv/pip-compile) y versión de Python probada | S |
| G-B-021 | Baja | `apps/web/public/assets/**` (1.43 GB), `case-data/.../S2_*/authoring/*.csv` (hasta 18.7 MB; 264 MB total), `scripts/` (93) | Binarios versionados sin LFS; ~19 scripts de un solo uso (`repair_*`, `backfill_*`, `create_iteration_00_tag.py`); varios sin guard `__name__`; sin índice de scripts. | Git LFS o repo de assets; `scripts/README.md`; mover a `scripts/archive/` | M |
| G-B-022 | Baja | `tests/iteration_08/test_investigation_commands.py` L169-176; `tests/iteration_21/…corpus.py` | 2 tests `@skip` "legacy placeholder" (los que el art. 08 cita como pruebas); 2995 de 3387 tests son el corpus Genie, la suite no termina en 15 min; sin marker `slow`/xdist. | Borrar o restaurar los placeholders; marcar `slow` | S |
| G-B-023 | Mejora | `rounds/domain.py` L48-52; `rounds/service.py` L60 y `api_models.py` L74; `storage/lakebase.py` L66 | `complete_intro` con dos ramas equivalentes; `"demo-hercule"` duplicado; `statement.replace("?", "%s")` rompe SQL con `?`/`%` literal. | Constante, simplificar, parámetros nativos | XS |

### 5.2 Frontend web (G-W)

**Límites:** leídos casi todos los ficheros de `src/` y `screen-system`; `tsc --noEmit` exit 0; **no** se ejecutó vitest/Playwright/build ni se probó en navegador. **Limpio:** 0 `any`, 0 `ts-ignore`, 0 TODO/FIXME, un solo `eslint-disable` justificado; manejo de `ApiProblem` correcto; `alt_text` y fallback del comic correctos; textos consistentemente en inglés.

#### G-W-001 · El `ResizeObserver` del tablero nunca se engancha · Alta · Verificado (lectura)
- **Archivos:** `src/pages/BoardPage.tsx` L36-46, 66-67, 83
- **Evidencia:** el `useEffect(..., [])` lee `boardRef.current`, pero el primer render devuelve `<Loading/>` y el `<main ref>` aún no existe; el efecto sale y no se reejecuta.
- **Impacto:** `compact` siempre false y `geometry` siempre null; `selectBoardMode`, la geometría 1600×900 y las `minHeight` por región son código muerto; `data-board-mode` siempre "FULL". Ningún test lo cubre.
- **Corrección:** callback ref + estado, o deps ligadas a que exista el workspace; test con ResizeObserver simulado y e2e en viewport móvil. **Esf.:** S

#### G-W-002 · Mute y reduced-sensory no afectan a la música ni a la voz del comic · Alta · Verificado
- **Archivos:** `src/narrative/PanelByPanelComic.tsx` L61-85
- **Evidencia:** el componente no recibe `AudioManager`; hace `audio.volume = music.volume; audio.play()` y `speechSynthesis.speak()` solo según `playing`; `speechSynthesis.cancel()` no se llama al pausar ni al desmontar.
- **Impacto:** `AudioControls` promete "Mute all audio", reduced sensory y sliders, pero "Play comic" suena ignorándolos; la voz continúa tras salir de la pantalla.
- **Corrección:** pasar el manager, condicionar a `!muted && !reducedSensory`, escalar volumen master×bus y cancelar TTS en cleanup. **Esf.:** M

#### Hallazgos Media

| ID | Archivo(s) | Problema | Corrección | Esf. |
|---|---|---|---|---|
| G-W-003 | `narrative/audio.ts` L127-157; `OptionalAudioCue.tsx` L20-33 | `new Audio(src); await play()` sin guardar referencia; `AudioManager` sin stop/pause; además se renderiza un `<audio controls>` con el mismo asset: sigue sonando tras Mute/desmontar y puede solaparse. | El manager guarda elementos activos, reacciona a preferencias y expone `stopAll()` | M |
| G-W-004 | `screen-system/routeCodec.ts` L12; `main.tsx` L15-23 | `decodeURIComponent` en render sin try/catch: `/rounds/%E0%A4%A/board` muestra "workspace unavailable" y "Reload" recarga en bucle; `?page=` acepta -3, 1.5, 1e9; regex sin escapar; `/paths/` redirige a "/" en silencio. | try/catch → ruta desconocida; validar page entero ≥1; tests | XS |
| G-W-005 | `ScreenHost.tsx` L14; `lifecycle.ts` L4 | `FOCUS_PRIMARY_HEADING` es no-op (solo `ProblemPanel` tiene `tabIndex=-1`); `ScreenHost.test.tsx:8` añade `tabIndex` a mano y oculta el fallo; `ANNOUNCE_SCREEN` anuncia siempre "Screen ready". | `tabIndex=-1` en h1, refocalizar al cargar, anunciar título real, e2e de `activeElement` | S |
| G-W-006 | `LaunchPage.tsx` L16,19; `PathSelectionPage`; `BoardPage` footer; `CaseResolutionPage`; `OpeningComicPage`; `App.tsx` L76-86 | `void dispatchAction(...)` sin catch; si `transitionLocked` retorna en silencio y `finishing` queda en true; el lock es estado React, no ref (doble clic lanza dos acciones). | Wrapper central con UI de error; lock con ref | M |
| G-W-007 | `useScreenData.ts` L14; `BoardPage.tsx` L30, 68-69, 87-90 | Cada mutación del tablero desmonta y recarga (`setAttempt(+1)`, `setModel(null)`), perdiendo foco, zoom/pan y expansiones del grafo; `retry` incrementa dos contadores. *(Probable)* | Stale-while-revalidate y fusionar grafo expandido | M |
| G-W-015 | `public/assets/legacy/cases` (1.3 GB, 532 PNG ~2.4 MB); `audio` (173 MB, 60 MP3); `board/v1/candidates` (3 PNG ~2 MB); `launch/hercule-perrot-graph.png` (2.9 MB) | `public/` pesa 1.5 GB; el catálogo de radio ahora usa el directorio plano `audio`; `song_profiles.json` lo consume `adaptiveRadio.ts`; sin LFS; el PNG de 2.9 MB del gate retrasa el primer render. | Sacar assets pesados/no usados (LFS/CDN), WebP/AVIF y quitar `candidates` | M |
| G-W-019 | `e2e/launch-gate.spec.ts`; `legacy-media-human-speed.spec.ts:17`; `novice-player-exploration.spec.ts:6`; `ScreenHost.test.tsx:8`; `routeCodec.test.ts`; `performance-qualification.spec.ts:11` | `launch-gate.spec` solo comprueba atributos `src` y que el gate desaparece (no `audio.paused`, fullscreen, foco); `waitForTimeout`; `routeCodec.test` con 2 casos; `expect(report).toBeTruthy()` casi vacuo; nada cubre G-W-001/002/003/005. *(Probable; solo lectura)* | Añadir los tests que faltan; esperas condicionadas | M |

#### Hallazgos Baja / Mejora

| ID | Sev. | Archivo(s) | Problema | Corrección | Esf. |
|---|---|---|---|---|---|
| G-W-008 | Baja | `PanelByPanelComic.tsx` L17-20, 92; `OpeningComicPage.tsx` L51-54 | `page.timeline`/`page.id` se leen antes del guard `if (!page)`: TypeError con `pages: []`. | Guard temprano; `noUncheckedIndexedAccess` | XS |
| G-W-009 | Baja | `App.tsx` L30-39, 75-80, 103-111 | Música de navegación con `volume = 0.62` fijo; `navigationAudioAllowed()` relee localStorage con defaults duplicados; `preload="auto"` baja ~5 MB antes de cualquier click; sin mute visible. | `AudioManager` compartido, `preload="none"`, mute en masthead | M |
| G-W-010 | Baja | `App.tsx` L119-137; `LaunchGate.tsx` | `.app-content` solo `aria-hidden` con el gate abierto (sigue enfocable con Tab); fullscreen se pide siempre. *(Probable)* | `inert`; opción de entrar sin fullscreen | S |
| G-W-011 | Baja | `state/session.ts` L3-9 | `localStorage` sin try/catch (audio.ts sí); `forgetRound` nunca se usa. | try/catch con fallback; llamar `forgetRound` ante 404 | XS |
| G-W-012 | Baja | `App.tsx` L49-52 | Hooks tras un `return` condicional (seguro hoy solo porque el valor es constante de módulo); deps sobrantes en `loadScreenModel`/`dispatchAction`. | Mover guard a wrapper; eslint react-hooks | S |
| G-W-013 | Baja | `PathSelectionPage.tsx` L13-14 | `paths.length === 0` → `<Loading/>` infinito sin reintento. *(Probable)* | Distinguir `model === null` de lista vacía | XS |
| G-W-014 | Baja | `styles.css` (~L160); `PanelByPanelComic.tsx` | Reduced-motion solo bajo atributo propio, no `prefers-reduced-motion`; typewriter (40 ms), autoavance, film-burn y shimmer no lo consultan (WCAG 2.3.3). *(Probable)* | Regla bajo el media query; mostrar texto completo | S |
| G-W-016 | Baja | `guards.ts`, `effects.ts`, `definitions.ts:35`, `componentRegistry.tsx:19`, `ScreenLink.tsx`, `session.ts`, `DebugOverlay.tsx` | Código muerto/duplicado: `guards` solo en `registryAudit`; `ROUTE_ALLOWED` y `ACTION_NOT_PENDING` no se evalúan en runtime; `DebugOverlay` muestra texto fijo "graph=empty · evidence=empty". La máquina declarativa aparenta garantías que el runtime no aplica. | Evaluar guards o eliminarlos; validar eventos/acciones | S |
| G-W-017 | Baja | `loadCoordinator.ts` L6-11 | Una sola carga activa: dos `useScreenData` simultáneos se abortarían. *(Probable)* | Controller por llamada | S |
| G-W-018 | Baja | `LaunchPage.tsx:20`; `CaseSelectionPage.tsx`; `BoardPage.tsx`; `CaseResolutionPage.tsx`; `ProblemPanel.tsx`; `messages.ts` | "Return to the empty board" aunque haya progreso; footer "Future capabilities explain themselves…" y eyebrow "FGA-16 · machine-checked field manual" rompen el tono noir; el score muestra `ending_code` crudo (`CLEAN_COLLAR`); `ProblemPanel` muestra `recovery`/`correlation_id` crudos, usa `<h2>` sin h1; "Step N of 4" no cuenta la resolución; `message()` solo cubre 4 claves. | Reescribir copy; mapear `ending_code` a etiquetas | S |
| G-W-020 | Mejora | `package.json` | Pinning inconsistente (exactos vs `^`); `@types/cytoscape` y `@types/d3-*` extraneous; `validate:screens` solo hace `JSON.parse` (existe `scripts/validate-screen-set.mjs` sin script npm); sin eslint ni `engines`. CVEs no verificados. | Política de pinning; `npm ci`; eslint; `npm audit` en CI | S |
| G-W-021 | Mejora | `board/GraphViewport.tsx:130`; `PanelByPanelComic.tsx` | `<svg role="img">` con nodos `role="button"`; label truncado a 12 caracteres a 9 px; aristas solo con ratón; `aria-live="polite"` re-anuncia el typewriter letra a letra. *(Probable)* | `role="group"` con lista accesible; `aria-live="off"` durante typewriter | M |

### 5.3 Datos, especificaciones y documentación (G-D)

**Verificado como limpio:** catálogo 14 = 1 shell + 13 casos (3 Academy, 3 Puppy, 4 Adult, 3 Senior); los 14 manifests validan contra `fga13-case-package.schema.json` y los 14 `comic.yaml` contra los schemas fga16/fga15; todos los `asset_ref`/`image_url`/audios del comic existen y no hay IDs de panel duplicados; los 13 paquetes pasan su validador nativo; sin IDs duplicados ni relaciones rotas en authoring/published/genie; 185 `.md` con 150 enlaces relativos, 0 rotos; digests de baseline/specifications y los 234 hashes de `legacy-media.v2.json` coinciden; `openapi-v1.json` sincronizado con la app (26 rutas); recuentos de receipts Databricks coinciden con `published/*.csv` (35 874 registros, 80 349 relaciones); sin tokens/claves/contraseñas en docs, reports o case-data.

**No verificado:** ejecución end-to-end de un caso real (no se arrancó el backend), nada en Databricks (solo receipts), calidad visual de imágenes, y si `apps/web` oculta `record_subtype`/`account_type` al jugador (el backend sí los expone, `graph_investigation.py:35`).

> **Solapes con G-B:** G-D-001 y G-D-002 son la misma raíz que **G-B-001** (visto desde los datos); G-D-004 es la misma que **G-B-006**; G-D-015 amplía G-B-019; G-D-016 amplía G-B-021/G-W-015. No se duplican en el plan de acción.

#### G-D-001 · El jugador no puede acusar al culpable en los 10 casos no-Academy · Crítica · Probable→Verificado por lectura
- **Archivos:** `case_resolution/evaluator.py` L29-43, 108-110, 174; `case_resolution/service.py` L57; `case-data/canonical/v1/*/truth/entities.csv`; `tests/iteration_13/test_cross_path_playability.py` L71, 137
- **Evidencia:** `service.py:57` rechaza como desconocido cualquier `suspect_record_ids` fuera de `published/records.csv`; el evaluador usa `entity_id` de `truth/entities.csv` (`P-MAXWELL`) mientras los registros públicos son `PR-MAXWELL-01/02/03…`. En A1–A4, P1–P3 y S1–S3, los `entity_id` de truth que existen como `record_id` publicado son 0 de 35, 78, 193, 74, 18, 22, 22, 143, 156 y 140; solo T1–T3 usan el mismo ID. **El test de jugabilidad cruzada envía `"suspect_record_ids": []` en los 13 casos**, por lo que el recibo "13 loops PASS" no prueba la acusación.
- **Corrección:** `truth/entity_records.csv` (entidad→records) o resolver por clusters; el evaluador acepta record_ids y los traduce; test que envíe el culpable real en cada familia y compruebe `CLEAN_COLLAR` y `false_accusations`. **Esf.:** M

#### G-D-003 · Las capas "player-safe" (`published/`, `genie/`) filtran la clasificación de verdad · Crítica · Verificado (datos)
- **Archivos:** `S1_LOVE_LEASHES…/published/records.csv` (`A-NINA-7304`), `S2_CRYPTO_KENNEL…/published/records.csv` (`A-GAVIN-7301`, `A-VERA-7302`), y A1, A3, A4, P2, P3, S3; `case_data/graph_investigation.py:35`; `*/validation/checks.csv` (`NO_PLAYER_TRUTH_LEAKS`)
- **Evidencia (comprobada por mí):** `CRYPTO_KENNEL_LONG_CON,SENIOR,A-GAVIN-7301,BANK_ACCOUNT,KNOWING_CASHOUT_AGENT,…,"Knowing Cashout Agent account."` con `{"account_type":"KNOWING_CASHOUT_AGENT"…}`; `graph_investigation.py:35` incluye `"record_subtype": node.get("record_subtype","")` en la proyección al jugador. Otros valores públicos: `INNOCENT_FORWARDER`, `FAKE_LEGAL_FEES`, `UNWITTING_MULE`, `LEGITIMATE_*`, `SHELL_VENDOR`, `MULE_PERSONAL`. Registros afectados: S1 113 published/536 genie, S2 135/457, S3 1/241, A3 6/58, A1 5/30… Marcadores en atributos (`invoice_template_hash=invoice-shell-v6`, `asset_serial=ASSET-LEGIT-0003-1`). El check `NO_PLAYER_TRUTH_LEAKS=PASS` solo mira cabeceras y claves JSON, no valores.
- **Problema:** el jugador lee "Knowing Cashout Agent" / "Innocent Forwarder" en el dato público; se pierde el reto de Senior y parte de Adult/Puppy, y el PASS da falsa seguridad. *(No verificado si la UI llega a mostrarlo.)*
- **Corrección:** sustituir subtypes/account_types por valores neutros en `published` y `genie`, dejar la etiqueta real solo en `authoring/` o `truth/`, ampliar el validador a valores, regenerar SHA256 y manifests. **Esf.:** M

#### Alta

| ID | Archivo(s) | Problema (evidencia) | Corrección | Esf. |
|---|---|---|---|---|
| G-D-002 | `evaluator.py` L129-152, 242-250; `*/truth/ending_rules.csv`; `P1_MADDOG…/truth/{ending_rules,scoring_rules}.csv`; `case-packages/puppy-maddog/manifest.json` | `condition_expression` no vacío: 0/6 en A1–A4, P2, P3, S1–S3 (T1–T3 sí 6/6); MADDOG tiene 0 filas de ending_rules y 0 de scoring_rules (usa defaults 350/250/150/150/100). `_ending_from_rules` hace `continue` y `evaluate` cae a `BARKING_UP_THE_WRONG_TREE`; `required_gates_json` no se interpreta; la spec M17 pide "exactly one ending by versioned precedence". | Rellenar condiciones o implementar gates; reglas para MADDOG; test parametrizado de los 6 finales por caso | M |
| G-D-004 | `README.md:44`; `contracts/release/fga19-ci-pipeline.json:10`; `reports/iteration-20/fga20-mvp-acceptance-audit-2026-12-06.json`; `docs/architecture/FGA_DOCUMENTATION_AUDIT.md:29,74`; `…EXECUTION_STATUS.md:38` | El commit `e5a8761` (feat fga21) **eliminó** `receta de imagen histórica`, `orquestación histórica*.yaml`, `archivo de exclusión histórico`, `runtime-histórico/runtime.env`, `scripts/fga17_orquestación histórica_contract.py` y `tests/iteration_17/test_orquestación histórica_contract.py` (comprobado: `git log --diff-filter=D -- receta de imagen histórica` → `e5a8761`); la etapa CI `container-build` ejecuta `orquestación histórica … build web`; el receipt de aceptación declara "container startup" como probado; se cita `tests/integration/test_postgres_persistence.py`, inexistente. | Restaurar desde `e5a8761^` o retirar la afirmación del README, pipeline y receipts; marcar docs históricos como obsoletos | S |
| G-D-005 | `case-packages/academy-t0{1,2,3}/narrative/comic.yaml`; `case-data/canonical/v1/T{1,2,3}_*/content/{opening_dialogue,closing_dialogue,tutorial_steps}.json` | El comic de T1 dice "reconciled without inventing a culprit" (título "The Empty Bowl") pero la verdad de T1 tiene a Buster como `PRIMARY_CULPRIT` que "admits taking 120 BSC"; los diálogos autorales (Nell, Buster) no los consume nada (`grep` = 0 en `src`, `apps/web/src`, `scripts`); T2 ignora la fusión Cipher/Cypher; T3 "Two Collars, One Dog" ≠ "The Ghost Invoice". | Regenerar los comic desde `content/*.json` o cablear `opening_dialogue`/`tutorial_steps`; alinear títulos | M |

#### Media

| ID | Archivo(s) | Problema (evidencia) | Corrección | Esf. |
|---|---|---|---|---|
| G-D-006 | `reports/genie_databricks/qualification-2026-12-05|06|06-rerun`; `reports/FGA_ARTICLE_IMPLEMENTATION_BIDIRECTIONAL_AUDIT_2026-12-06.md:135-136` | 12-05 y 12-06: PASS 40/REVIEW 5, pero 34 PASS son `provider_receipt_valid; semantic_result_still_requires_oracle_review` y 6 `local_boundary_must_refuse_before_remote`; el rerun empeora a 39/6 (`remote-ambiguity-004`); la auditoría sigue citando 40/5. Ficheros sin extensión `.json`; el primero incluye `C:\Users\angel.alvarez\…`. "40 PASS" suena a 40 respuestas correctas y hay 0 validadas semánticamente. | Reportar `semantic_verified=0`, separar categorías, actualizar al rerun, renombrar y sanear rutas | S |
| G-D-007 | `reports/FGA_ARTICLE_IMPLEMENTATION_BIDIRECTIONAL_AUDIT_2026-12-06.md`; `reports/FGA_FULL_REVIEW_REPORT_2026-12-06.md:6-12`; `README.md:3` | Tres numeraciones: la auditoría bidireccional usa "16 Test Me, 17 Genie local, 18 Genie Databricks, 21 Log Me Tender, 22 Board, 23 MVP", afirma "no hay artículo FGA 20" y omite Panel by Panel; el informe del mismo día dice "FGA 21 es hueco histórico"; README "FGA 00–22" con MVP=FGA-20 mientras el artículo MVP es el 24 y existe `origin/FGA-23`. El 20 es `draft` pero figura "Cubierto". | Tabla única de equivalencias en `docs/governance/`; corregir la auditoría; README a 00–24 | S |
| G-D-008 | `case-data/canonical/v1/*/SHA256SUMS.txt` vs `manifest.json` | En los 13 paquetes el hash de `manifest.json` no coincide con `SHA256SUMS.txt` (P1: `dd1ba758…` vs `500ac743…`; no es CRLF); el resto sí. Ningún validador comprueba `SHA256SUMS`. | Regenerar y verificarlo en validador y CI | XS |
| G-D-009 | `*/config/{reveal_steps,case_profiles,genie_benchmarks}.csv`; `case-packages/*/manifest.json` | `grep reveal_steps\|genie_benchmarks\|quote_required\|genie_cost…` en `src/scripts/tests` solo da DDL y generadores; los manifests no tienen Genie en `supported_actions` ni `economy.costs`; T1 define 3 `reveal_steps GENIE_QUERY` y `credits_remaining: 4` (6 − genie_cost 2) que el juego no reproduce. | Decidir una verdad: cablear o retirar del contrato y briefings | M |
| G-D-010 | `A3_…/truth/entities.csv` (`P-OWNER-033…046`), A4 (`O-GOLDEN-SUP`, `O-CLEARWATER`), P1 (`O-MMS`), P2 (`O-PAYMENTS`, `P-BEA`) | Los comparadores legítimos/dueños no aparecen en ninguna capa visible; `O-MMS`, `O-GOLDEN-SUP`, `O-CLEARWATER` solo existen como `holder_id` de cuentas, sin registro de organización: el jugador no puede inspeccionar ni exculpar a los "lookalikes". | Crear registros ORG/PERSON publicados con cuentas y relaciones, o retirarlos de truth/forbidden | S |
| G-D-011 | `*/truth/{evidence_routes,allowed_alternatives,claims,evidence_requirements,forbidden_conclusions}.csv` | S3: 0 `evidence_routes`/`allowed_alternatives`/`tool_fixtures` para 10 claims; T1–T3 0 rutas; claims sin ruta: A2 5/8, A4 4/8, S1 4/9, S2 4/10, A3 2/8; MADDOG: `P-VERA` ("knowing") no es objetivo de ningún claim, faltan `REQ-005`/`ALT-004`; S3: tres `target_entity_id` inexistentes y `F-REGISTRY`/`CE-FUND`/`O-CROWNLOOK` en forbidden sin entidad; `assertions`, `test_scenarios`, `reveal_steps`, `ui_contracts` vacías en 10 paquetes. | Completar rutas y alternativas por claim requerido, añadir claim para Vera, corregir IDs de S3, añadir `test_scenarios` | M |
| G-D-013 | `case-packages/*/manifest.json` (`difficulty_profile`, `economy`); `*/config/{cases,case_profiles}.csv` | `action_budget` y créditos no se corresponden: Senior 52-55 créditos con coste 7-8 ≈ 6-7 acciones frente a budget 22-26; Puppy 100-110 con coste 3-4 ≈ 25+ acciones frente a 10-13; Adult 80 con 5-6 ≈ 13-16 frente a 16-20; orden Adult: A3 Phantom (ambiguity 4, 34 min, 20 acciones) antes que A4 (3/3, 30 min, 17); solapes de ambigüedad entre familias; T01 6 créditos = 2 acciones (budget 5). *(Impacto jugable no probado.)* | Derivar `action_budget` de `credits/coste`, reordenar A3/A4, probar con telemetría | S |
| G-D-015 | `docs/iteration-05/SECURITY.md:7`; `docs/iteration-05/TRACEABILITY.md:24`; `reports/iteration-12|13|14/*IMPLEMENTATION_LOG.md`; `reports/genie_databricks/qualification-2026-12-05:5`; `reports/iteration-05/databricks-all-packages-fga.json:8`; `config/lakehouse/destructive-environments.v1.json:14` | Email personal (`@gmail.com`) y user-id Databricks; hosts `dbc-….cloud.databricks.com`; warehouse IDs `e444f399…`, `7c640666…`, `eded42c9…`; IP local `192.168.1.38`; rutas `C:\Users\angel.alvarez\…` en ~20 ficheros. Búsqueda de tokens (`dapi`, `eyJ`, `sk-`, `ghp_`, `AKIA`, `Bearer`, `password=`): 0 resultados. | Sanear con placeholders, receipts con rutas relativas; decidir qué hacer con el historial git | S |
| G-D-016 | `apps/web/public/assets/legacy/cases/fga16/` (363 PNG, 839 MB); `audio/`; `case-data/*/{fga_canonical_schema_registry_v1.json,scripts/validate_canonical_package.py}`; `reports/iteration-20/validator-debug-progress.txt`; `specifications/source-archives/*.zip` | `git ls-tree -l HEAD`: 1 830 MB (1 538 MB en `apps/web/public/assets`, 277 MB en `case-data`); de los 363 PNG de fga16 solo 182 se referencian: 181 (~432 MB) son alias idénticos (`*_OPEN_*`/`*_OPENING_*`, 75 grupos); mp3 duplicado (6.9 MB); registro y validador copiados 13 veces idénticos; fichero de depuración con traceback. | Borrar alias no referenciados, LFS/bucket, una sola copia del validador/registro, borrar el debug | M |

#### Baja / Mejora

| ID | Sev. | Archivo(s) | Problema | Corrección | Esf. |
|---|---|---|---|---|---|
| G-D-012 | Baja | `P1_MADDOG…/config/case_initial_items.csv:8` | Ítem inicial `REF-001` existe en authoring (REFERRAL) y genie pero no en `published/records.csv`: no se puede mostrar. *(Probable)* | Publicar versión segura o cambiar ítem | XS |
| G-D-014 | Baja | `*/config/genie_benchmarks.csv` (A1–A4, P1–P3, S1–S3) | Benchmarks en español ("Muéstrame las retiradas…": A1 9/15, A2 7/14, P1 7/10…) frente a producto y corpus (2 994 frases) en inglés. | Traducir o declarar idioma por columna | XS |
| G-D-017 | Baja | `case-packages/*/manifest.json` (`narrative`); `narrative/comic.yaml`; `narrative/adapters/memory.py:78,185,200`; `config/narrative/legacy-media.v2.json` | Doble fuente (manifest 1+1 paneles vs `comic.yaml` 13 paneles); el comic no tiene `alt` (se autogenera "Noir comic panel N for {title}: {caption}", que describe la caption, no la imagen); los 234 hashes de `legacy-media.v2.json` no incluyen ninguna ruta `fga16/` usada por el juego. | Una fuente por caso, `alt_text` por panel, hashes de fga16 | M |
| G-D-018 | Baja | `case-packages/*/manifest.json` (`narrative.*.panels[].caption`) | Plantilla idéntica en los 13: "…entered the office. Hercule could inspect the evidence, or merely admire the folder." / "…without inventing a culprit." (el comic usa "The Detective"; "without inventing a culprit" aparece en MADDOG y T1 con culpable claro). | Fijar protagonista e individualizar | S |
| G-D-019 | Baja | `puppy-maddog/narrative/comic.yaml`; `specifications/**`; `senior-*/narrative/comic.yaml`; `manifest.json`; `*/config/cases.csv` | "Maddogg" vs "Maddog"; códigos Senior cruzados (comic usa `S1_…CRYPTO_KENNEL`, `S2_…LOVE_LEASHES`; el dato canónico es `S1_LOVE_LEASHES`, `S2_CRYPTO_KENNEL`); títulos distintos entre capas ("The Downline"/"Every Dog Gets a Downline"…); ortografía UK/US mezclada. | Diccionario canónico título/código; norma ortográfica | S |
| G-D-020 | Mejora | `*/truth/entities.csv` | Reutilización de nombres con roles opuestos: `Vera Vizsla` culpable en T3, "knowing" en S1/S2, inocente en A3/S3; `Greta Greyhound` knowing en A1, inocente en A4/S1/S3; `Rex Rottweiler` principal en A2, `none` en S1; 88 de 184 nombres de pila aparecen en >1 caso. | Separar elenco de relleno del de protagonistas, o documentar universo recurrente | S |
| G-D-021 | Baja | `docs/architecture/FGA_DOCUMENTATION_AUDIT.md:29,57,103,185`; `FGA_SENIOR_ARCHITECTURE_REVIEW.md:269,623`; `reports/iteration-17/FGA17_ARTICLE_IMPLEMENTATION_MATRIX.md:7-12`; `docs/iteration-03/COMPLIANCE_MATRIX.md:14`; `reports/FGA_LOCAL_REVIEW_REPORT_2026-12-05.md:35-37` | 22 rutas en backticks inexistentes en 8 ficheros (`runtime-histórico/runtime.env`, `docs/README.md`, `docs/ops/`, `tests/iteration_17/test_orquestación histórica_contract.py`, `src/lib/publication.ts`…); los enlaces Markdown formales están bien. | Marcar como "snapshot" con commit de referencia y corregir rutas vivas | S |
| G-D-022 | Baja | `README.md:3,57-58`; rama `fga-18-genie-databricks`; `origin/FGA-23` | Tres numeraciones para lo mismo (ver G-D-007/X-01) y rama cuyo nombre contradice el README. | Renombrar rama o documentar el mapeo | XS |
| G-D-023 | Baja | `reports/iteration-20/databricks-fga20-public-boundary-{current,daily-20261204}.json`; `validator-debug-progress.txt` | `…fga20…-current.json` declara `iteration: "FGA19"`, `run_at_utc 2026-11-27`; `-daily-20261204.json` tiene `status:"fail"`, `cases: []` y convive sin marca con la versión `-authenticated` que pasa. | Renombrar/actualizar "current", `superseded_by`, borrar el log | XS |
| G-D-024 | Baja | `A2_…/genie/records.csv`; `S3_…/genie/records.csv`; `P1_…/genie/records.csv` | A2 97 y S3 824 registros genie con `record_id` tipo `ROW-ENTITIES-0B25D5F08CD5086D` sin traza en authoring/published; MADDOG 135 registros genie en authoring pero no en published. | Mapear `ROW-*` a IDs de authoring o documentar genie como dataset aparte | S |
| G-D-025 | Baja | `A2_…/published/records.csv` (`PAYOUT-0275…`); S1 (`TX-VICTIM-0550…`); S2 (`PLE-01393`, `PLE-01400`) | Eventos posteriores a `snapshot_version 2026.07.18.1`: A2 26 registros/38 relaciones (hasta 2026-12-15), S1 77/308 (hasta 2026-09-08), S2 2/4. *(Probable; depende de si la snapshot es corte o etiqueta)* | Definir `snapshot_version` como etiqueta en el contrato o recortar fechas | XS |
| G-D-026 | Mejora | `specifications/modular-pack-v1.0/manifest.json` (M07, M18, M19, M20); `docs/governance/NORMATIVE_BASELINE.md` | M07 (identidad), M18 (leaderboard), M19 (retrieval gateway), M20 (publicación/control) sin equivalente en `src/`; el README los declara non-goals pero falta matriz módulo→estado; baseline mixto v9/v10. | Tabla M01–M20 con estado y evidencia | S |

---

## 6. Hallazgos — ARTÍCULOS

> **Salvedad de estado:** durante la auditoría se hizo un commit en `articles` (`c5fe59f`, 2026-12-06 12:18, "normalize FGA editorial continuity") que incorpora los cambios que estaban pendientes (secciones "Next in the Series"/"Source Code" en 12–24, ajustes en 08, 13, 15, 16, 19, 22–24, casebook, `404.astro`, `tests/reading-time.spec.mjs` y un informe editorial). Los revisores leyeron el disco en distintos momentos, así que **conviene revalidar** los hallazgos de estilo/estructura de 12–24 y de `readingTime` contra ese commit antes de actuar. Los hallazgos de contenido técnico y de código-vs-repo no dependen de él.

Convención: **Sev.** C/A/M/B/J = Crítica/Alta/Media/Baja/Mejora; **Conf.** V = Verificado, P = Probable, N = No verificado. Cada hallazgo incluye su corrección; esfuerzo entre paréntesis.

### 6.1 Artículos 00–04

| ID | Sev. | Conf. | Archivo / línea | Problema (evidencia) | Corrección |
|---|---|---|---|---|---|
| A-03-002 | A | P | `03-…md` L62-64, 68, 183-186, 310, 471, 579, 618-619, 635, 675, 747, 848, 872-873, 880-881, 963-965 | 23 líneas terminan en `\*`: rompe cursivas y saltos de línea; las "tres leyes" y Migrate/Validate/Render se renderizan mal. Comprobar render real. | Quitar la barra invertida / balancear asteriscos (S) |
| A-03-001 | M | V | `03` L170-181, 217-254, 584-596 | El extracto "production introduction definition" (`document_version`, `minimum_runtime_version`, `guard: ROUND_ACTIVE`) coincidía con el tag `fga03-v1`, no con HEAD: el JSON real no tiene esos campos, `GuardId` solo tiene `REQUIRED_CONTEXT/ROUTE_ALLOWED/ACTION_NOT_PENDING` y el repo usa `FOCUS_PRIMARY_HEADING`. | Rotular "snapshot fga03-v1" o actualizar al JSON real (S) |
| A-03-003 | M | V | `03` L431, 476, 484, 807, 855-874 | Lenguaje de auditoría filtrado en la narración ("verified baseline", "evidence reviewed for this article", "The supplied Academy contracts…"). | Reformular en la voz de la serie (S) |
| A-03-004 | M | V | `03` L478-488 y `03/2.png` paneles 8 y 10 | El texto dice que no hay ruta pública de resolución; HEAD tiene `CASE_RESOLUTION` en `/rounds/:roundId/resolution` y la infografía dice que la pantalla carga. | Fechar la afirmación y alinear imagen (S) |
| A-04-001 | M | V | `04` L125, 479, 728 e imágenes 04 | Las imágenes anuncian "Thirteen cases / 13 case packages, zero dialects"; el texto nunca habla de 13 y dice que no entrega casos ranked; el cierre habla de "32 copycat tables" mientras el cuerpo dice que el recuento no está establecido (el repo sí tiene 32 y 13). | Unificar cifras (S) |
| A-04-002 | M | V | `04` L548-552 | `SEC-01/02/04` salta el 03 y no existe en el repo (solo hay un `SEC-001` con otro significado). | Corregir IDs o citar fuente (XS) |
| A-04-003 | M | V | `04` L544, 688-694 | Lenguaje de auditoría ("The inspected [título] Playwright configuration"); el riesgo descrito (`reuseExistingServer: true`, SQLite por defecto) es real pero sin acción. | Reformular y añadir acción (S) |
| A-04-004 | M | P | `04` L30-44, 125-127, 184, 475-481, 546, 702-720 | Muy abstracto, casi nada del repo (32 tablas, validador, 13 paquetes), caveats "future work" constantes; mezcla "chapter / delivery / iteration / article"; falta bloque "What shipped". | Añadir "What shipped" con cifras reales (M) |
| A-00-002 | M | V | `00` L838-846, 1004-1012; `00/2.png` | El "Next in the Series" promete que la iteración 01 crea el workspace modular con 20 paquetes; lo publicado es el walking skeleton y el bloque se contradice. | Describir lo que cubre 01 (S) |
| A-01-001 | M | V | `01` L1198-1202 | Lista numerada rota ("1." es ítem, "*2. Enter the board.*" y "*3. …*" son párrafos en cursiva). | Reescribir lista (XS) |
| I-03-001 | A | V | `03/1.png` (3.16 MB), `03/2.png` (3.34 MB) | 10× el peso de 00–02; existen `1.webp` (447 KB) y `2.webp` (504 KB) sin referenciar (el commit `2b34852` revirtió a PNG). | Servir WebP ≤500 KB (S) |
| I-03-002 | M | V | `03/*.webp` | WebP huérfanos (2.webp ≈ 504 KB). | Referenciarlos o borrarlos (XS) |
| I-03-003 / I-03-004 | M | V | `03/2.png` paneles 7, 8, 10 | La infografía lista efectos Fade from black / Slide left / Slide right que no existen (solo `NONE` y `FADE_TO_BLACK`) y dice que la pantalla de resolución carga (el texto lo niega). | Regenerar (M) |
| I-04-001 | M | V | `04/1.png` | Portada: "NAMES ARE LABEES, NOT KEYS". | Regenerar/retocar (S) |
| I-04-002 | M | V | `04/1.png`, `04/2.png` | "Thirteen cases / 13 case packages" que el texto no sostiene. | Alinear (M) |

**Baja / Mejora (00–04):** A-00-001 `[***Zingg***](https://zingg.ai/) *and*` renderiza "Zinggand" (L65) · A-00-003 headings H3 tras "Part I" y Title Case inconsistente · A-00-004 glosario/jerga antes de definirla rompe el gancho noir (J) · A-00-005 tags Performance/Troubleshooting sin relación y falta "Fraud Graph Arena" · A-00-006 "Source Code" apunta a HEAD y no a `tree/fga0N-v1` (J; 00 L1018, 01 L1440, 02 L945, 03 L980, 04 L738) · A-00-007 hero sin alt descriptivo (J, N) · A-01-002 `replace.******Impressive` (L749) · A-01-003 ``old*`.env.example` `` sin espacio (L819) · A-01-004 "Next in the Series" repite el anuncio y salta de 01 a 04 (L1424-1434) · A-01-005 8 457 palabras con 5 recapitulaciones (J) · A-01-006 tags Graph Analytics/Data Quality cuando no hay grafo · A-02-001 listas "en línea" con dos puntos, "wide desktop;" fuera de lista (L736) · A-02-002 tags sin respaldo · A-03-005 sin mediumId/mediumUrl, `language` redundante, tag "Databricks" ausente del texto · A-03-006 "Part II:" vs "Part I —", falta línea en blanco imagen/`<p>` · A-03-007 el gag de nombres divergentes (organisation / company / business_entity) no coincide entre texto, imagen y 04 · A-03-008 título parodia de "Wake Me Up Before You Go-Go" (J, sin letra reproducida) · A-04-005 "can double counts", "complementary feature" · A-04-006 primer heading en sentence case, 36 líneas de glosario antes de la primera escena · A-04-007 "five data zones" vs 7 capas en `value-registries.json` · A-04-008 `ENGINE_GENERATED` solo en la spec; el código usa `GENERATION_MODES` · A-04-009 sin mediumId, tag "Graph Analytics" · A-04-010 "Hogwarts houses… Sorting Hat" (J).
**Imágenes 00–04 (B/J):** I-00-001 portadas 00–04 con fechas 2025 y numeración incoherente (00 nº001 31-may; 01 y 02 idénticas nº002 8-jun; 04 nº004 31-may anterior a 02/03) · I-00-002 `00/2` reparto 4+4+4+4+4 con "Release Control" vs 5+5+4+4+2 del texto · I-00-003 anchos 800 px (00–02) vs 1086–1405 (03–04) · I-01-001 lema "INVESTIGATE. INTEGRATE. INOCULATE." (00 dice "INNOVATE"; parece errata de generación) · I-02-001 `02` idéntica a `01` (nº002, 8-jun-2025) · I-02-002 "Remington Noiseless 6" legible (marca real) · I-03-005 icono "Case Intro" con texto ilegible ("DWINE GOAD") y "another" tachado de forma anómala · I-04-003 ambas >500 KB.
*Comprobado sin hallazgo:* enlaces internos, hashes jsDelivr `43854a6`/`2b34852` existentes, `readingTime` coherente, orden de fechas, y cifras del juego (20 componentes, 4 roles, spec v10.0, endpoints de 01, canvas 1600×900, fade 500 ms, `?page=2`). Extra: email personal en `docs/iteration-05/TRACEABILITY.md` (ver G-D-015).

### 6.2 Artículos 05–09

| ID | Sev. | Conf. | Archivo | Problema (evidencia) | Corrección |
|---|---|---|---|---|---|
| I-06-001 | A | V | `06` frontmatter `image` y L440 (`@69d26be…`) | El blob fijado es anterior a los commits del 2026-11-09 "align article art with research scope"; su `2.png` muestra "THE FIVE SUSPECTS" con "Commercial Components", "BUILD THE SAME CRIME FIVE TIMES" y "NO ARREST YET", contrario al artículo (Cytoscape.js incumbente cualificado, cuatro adaptadores, comerciales fuera de alcance). | Apuntar a un commit posterior a `47b2d7f` o a HEAD (XS) |
| I-08-001 | A | V | `08` frontmatter `image` (`@88db38d…`) | En ese commit `1.png` y `2.png` son el mismo blob: el hero es la contraportada (la portada solo estaba en `cover.png`). | Commit posterior o `cover.png@88db38d` (XS) |
| I-08-002 | A | V | `08/2.png` | La contraportada muestra "THE 4 ACTION FAMILIES", "PAPERWORK (QUOTE + COMMAND)" y sello "INVESTIGATION WORKFLOW ESTABLISHED"; rotula el siguiente como "FGA 09 — Observe, I Zoom, Therefore I Am (Probably)" (real: "GraphFrames of Mind"); el texto dice "implements only the free manual-hypothesis command… No Zingg. No GraphFrames. No Genie retrieval… No paid quote". | Regenerar con el alcance real (M) |
| A-08-001 | A | V | `08` L309-324, 365-367 | Cita "The race test sends eight concurrent accepts…" (`repository.accept(item)`, `"cmd-race"`) y "The restart test…"; en el repo esos tests (`test_sqlite_command_survives_reopen_and_conflicting_reuse`, `test_sqlite_concurrent_retries_settle_once`, `test_durable_app_restart_preserves_round_and_hypothesis_history`) están `@pytest.mark.skip` ("legacy placeholder superseded…"); `e5a8761` eliminó `cmd-race`. La cobertura SQLite de hipótesis (reinicio, 8 hilos) no está comprobada hoy. | Restaurar los tests o reescribir citando el test HTTP real (M) |
| A-09-001 | A | V | `09` L145 y `09/2.png` ("Two credits") | "Academy starts with nine credits. A bounded GraphFrames-style analysis costs two." Repo: `initial_credits: 9` ok, pero `RUN_GRAPH_ANALYSIS` vale 3 (Academy/Puppy), 5 (Adult), 7 (Senior) (`economy/models.py:10`); ningún valor 2. | "three in the Academy (five Adult, seven Senior)" y corregir imagen (S) |
| A-07-003 | M | P | `07` ("Bodies found later"), infografía | No cita archivos, endpoints ni tests; casos como "layout moved everyone to Belgium" no verificables; la infografía da 150/300 nodos/rel por defecto y 300/700 como techo, el texto no (solo se verificó el límite de aristas: `edge_limit` 300 por defecto, 700 máx; `MAX_GRAPH_EDGES=700`). | Citar límites reales; marcar anécdotas como escenarios de prueba (M) |
| A-08-002 | M | V | `08` | Presenta `CREATE_HYPOTHESIS` habilitada "only for the Academy T02"; en el repo está en `supported_actions` de 13 paquetes (regla `package.supports(...)`) y existe `LakebaseInvestigationCommandRepository` no mencionado. | Añadir "(in FGA 08; later iterations enable it per manifest)" (S) |
| I-06-003 | M | V | `06/1.png` (2.87 MB), `06/2.png` (2.98 MB) | No se usan los WebP existentes (440 y 452 KB). | Usar WebP (XS) |
| I-08-004 | M | V | `08/cover.png` (3.76 MB), `cover.webp`, `1.png` (2.76 MB) | Portada duplicada y huérfana. | Consolidar (XS) |
| A-09-002 | M | V | `09` frontmatter | `readingTime: 16` con 2043 palabras (≈10); `publishedAt` con hora ISO distinta del formato de 05–08. | `10`; unificar formato (XS) |
| A-09-003 | M | V | `09` frontmatter `image` | Ruta local `/images/articles/fga--09-graphframes-of-mind/…` en vez de jsDelivr con hash (los archivos existen y son idénticos). | Unificar convención (XS) |
| I-09-001 | M | V | `09/1.png` | Portada rotulada "SPECIAL EDITION ENTITY RESOLUTION" con tres registros "CIPHER CORGI / C. CORGI / CYPHER CORGI": es contenido del 10; el `imageCaption` habla de aristas exactas. | Regenerar (M) |
| I-09-003 | M | V | `09/1.png` (2.73 MB), `09/2.png` (3.25 MB) | Sin WebP. | Optimizar (XS) |

**Baja / Mejora (05–09):** A-05-001 "The The Dog Ate…" por título interpolado (L258, 272) · A-05-002 dos diagramas "Publication flow" casi idénticos (L335, 342) · A-05-003 "forty-four expected targets" (cifra verificada) sin explicar frente a los 32 datasets · A-05-004 frase ilógica sobre Lakebase scale-to-zero (L59) · A-05-005 el teaser promete "commercial graph components" que 06 deja fuera de alcance · A-05-006 frases redundantes L417-419, nota de estado (L25) rompe el gancho · A-05-007 (J) añadir aviso de estado y requisitos de catalog commits (no confirmado si es Preview o GA) · A-06-001 párrafos duplicados sobre "popularity" (L153, 155) · A-06-002 cursivas rotas y "Motion" capitalizado (L192) · A-06-003 "A commercial feature envy" · A-06-004 readingTime 20 vs ≈22 · A-06-005 TADA descrito como "searching node-link diagrams" cuando es sobre accesibilidad para personas ciegas/baja visión (N, no se abrió el DOI) · A-06-006 heading "The first clue was not a node" repetido en 06 y 07 · A-07-001 readingTime 20 vs ≈18 · A-07-002 apertura casi idéntica a la de 08 · A-07-004 "Next in the Series" duplicado (06, 07, 08) · A-07-005 (J) títulos-juego de canciones/películas, riesgo bajo · A-08-003 snippet `detail` incompleto ("; the first character must be alphanumeric") y SQL sin el índice · A-08-004 cierre con cinco codas, "filing room" remite a 05 · A-08-005 doble `---` antes de "Source Code" (también 09) · A-09-004 ruptura de estilo y cursivas sueltas L44-46 · A-09-005 "centrality" como vocabulario de GraphFrames (que no tiene betweenness/closeness; el juego usa implementación propia) (P) · A-09-006 (J) el título promete GraphFrames y no se muestra código ni el módulo `graph_analytics/engine.py` · I-05-001 portadas 05–09 con fechas ficticias de 2025 · I-05-002 (J) `.webp` sin referenciar, `2.webp` 566 KB · I-06-002 portada con numeración 1-5 y luego 8-14 · I-07-001 infografía con "Zingg candidate" (texto: "Identity candidate") y "Spanish Waterdog" · I-07-002 `07/1.png` 510 KB y `2.png` 651 KB sin WebP · I-08-003 portada con "Theory/Rationale/Note" y "one or more suspects" que el juego no implementa · I-09-002 panel "GraphFrames check" con casillas contradictorias ("No live job" marcada y sin marcar) e IDs `EDGE_101…` inexistentes.
*Verificado OK:* 32 datasets, 13 paquetes (3+3+4+3), 44 targets (`reports/iteration-05/gate-current.json`), modelo canónico v1.0.0; versiones 3.34.4/4.0.3/7.9.0/12.12.0 y `commercial_evaluation = EXCLUDED_BY_PROJECT_SCOPE`; fixture de 18 nodos/26 aristas; 5 escenas, 6 checks; snippets de 08 (hash, SQL, `ALLOWED_RELATIONSHIPS`); `actual_engine_run=false`; enlaces docs.databricks.com abiertos.

### 6.3 Artículos 10–14

| ID | Sev. | Conf. | Archivo | Problema (evidencia) | Corrección |
|---|---|---|---|---|---|
| A-10-001 | A | V | `10` L20, 42-51, 57-59, 71, 184-186, 192 (también `14` L142) | Tesis central: "The game reads these rows. It does not rescan all person records, run a live Zingg job…", `actual_engine_run=false`, `generation_mode=CURATED_APPROXIMATION`. En el repo `entity_resolution/engine.py` calcula candidatos en runtime (`_candidate_pairs`, `GENERATION_MODE="RUNTIME_DETERMINISTIC_FALLBACK"`); `entity_resolution_candidates` solo aparece en `registry.py`/`validator.py`; los ids T2-Z-001/002 ya no los ve el jugador. 11 y 14 heredan la premisa. | Reescribir Partes I–III y VII describiendo `ZinggEmulator` o añadir aviso "diseño FGA-10 sustituido" (L) |
| A-10-002 | A | V | `10` L138-148, 202; título Parte V "Five Credits and Two Different Doors" | "GraphFrames-style… costs two. Precomputed Zingg… costs five." Manifest T02: 3/3; `case_profiles.csv` 3/3; infografía del 11 "Zingg 3 · Graph 3"; 2+5=7 deja 2 créditos y el juego deja 3. | "…costs three… also costs three"; renombrar Parte V y el chiste final (S) |
| A-11-001 | A | V | `11` L36, 49, 55-62, 96 | L49: "Zingg-like identity comparison… cost five credits. Bounded graph analysis… cost two more." L58/96: "reserve 3 credits". Infografía 2.png: 3/3/4 (Genie locked). | "…three credits… three more"; revisar heading (S) |
| A-10-003 | M | V | `10` L81-107 (tabla `selection_policy_version`, `selection_rank`, `pareto_frontier`) | Campos/política KISS-Pareto con 0 resultados en el repo (solo en historial `0cf157d`); `estimated_score` vacío en ambas filas del CSV. | Reformular Parte III como decisión histórica y describir campos reales (`confidence_band`, `agreement_fields_json`…) (M) |
| A-11-002 | M | V | `11` L29-30 | `…candidates.*\` y `*` huérfanos: se ve `*\` en pantalla. | Unir frases sin asterisco ni barra (XS) |
| A-12-001 | M | V | `12` L81-87, 95-103 | Versiones desfasadas: `fga12-case-package-v1`, `1.0.0`, `fga11-engine-v1` vs manifest T03 actual `fga13-case-package-v1`, `1.0.0-fga13`, `fga13-engine-v1`. | Actualizar o rotular "Example at FGA 12" (XS) |
| A-13-001 | M | P | `13` L207 (cambio sin commitear al hacer la auditoría) | Perfil Databricks cambiado a `fga_sdg`; `reports/iteration-13/databricks-fga13-difficulty-current.json` tiene `"profile": "fga"`; README: `fga_sdg` es el recibo Genie; la infografía dice "fga qualification". | Volver a `fga` o citar nuevo recibo (XS) |
| A-14-001 | M | V | `14` L142 | "The identity desk can still review a precomputed candidate…" contradice el juego (`ZinggEmulator` en runtime). | Reformular (XS) |
| I-10-001 | M | V | `10/1.png` | Portada "TUESDAY, JULY 15, 2025" y "© 2025" (artículo publicado 2026-12-02, miércoles). | Regenerar sin fecha (S) |
| I-10-003 | M | V | `10/1.png` | Fichas "J. R. Zingg / jzingg@riverside.co / (415) 555-0142 / Org: Riverside LLC" vs el caso real (T2-P-CIPHER-A/B/CYPHER, Cipher Corgi; acuerdos email/teléfono/apellido, no "Org"). | Rehacer con nombres del caso (M) |
| I-10-005 / I-11-004 / I-12-004 / I-13-005 / I-14-003 | M | V | 10–14 `1.png`/`2.png` | Todas >500 KB: 10 (2.30/2.72 MB), 11 (2.70/1.39), 12 (2.67/1.43), 13 (2.75/**3.40**), 14 (2.80/3.23); ≈26 MB. | WebP/AVIF (S cada una) |
| I-11-001 | M | V | `11/1.png` | Errata "A harmful eeding when the crediss run out". | Retocar (S) |
| I-11-002 | M | V | `11/1.png` | Libro de cuentas con filas −3,−3,−3,+3 y "BALANCE: 6 CREDITS" (con 9 serían 3); "CASE CLOSED, KENNEL WRECKED = partial truth…" y "BISCUIT BUDGET BLOWN = harmful ending" no coinciden con `ending_rules.csv`; columna 3 dice 3 finales, la infografía 4. | Corregir según `ending_rules` (M) |
| I-12-001 | M | V | `12/2.png` panel 7 | "The Bugs Found: Import cycle. Static guard. Wrong route. Unsupported cost" vs el texto (solo el límite de 5 claims, gate OpenAPI). | Alinear (M) |
| I-13-001 | M | V | `13/2.png` panel 8 | Dice "fga qualification" y el texto `fga_sdg` (la imagen es la correcta). | Corregir el texto (XS) |
| I-14-002 | M | V | `14/2.png` | Notas y taza reutilizadas del art. 10 ("Same name? Maybe…", "ENTITY RESOLUTION ≠ GUILT"): tema de ER, no de roles/claims/daño. | Regenerar (S) |

**Baja / Mejora (10–14):** A-10-004 readingTime 16 vs ≈10 · A-10-005 URL de imagen local (otras convenciones: raw.githubusercontent en 11–15/17/18, jsDelivr en 16/19) · A-10-006 tag "Databricks" sin respaldo · A-11-003 "Six Doors in the Kennel" → "Four endings, four lessons" → recibo `clean · partial · harmful · cold`: el juego tiene 6 finales (`ending_rules.csv`) · A-11-004 `- ***Evidence relevance:** …*` mal formado (L150-153) · A-11-005 enlace al siguiente duplicado (L280, 284) · A-11-006 `availableAt` solo aquí y tags con soporte mínimo · A-11-007 (N) "first enabled Genie route in T03 at three credits" no corroborado: ningún manifest declara acción Genie (ver G-D-009) · A-12-002 casi todo en cursiva (L13-229) · A-12-003 heading con casing inconsistente y "personality disorder" · A-12-004 tabla omite `CREATE_HYPOTHESIS` en T02 · A-12-005 readingTime 19 vs ≈12 · A-12-006 tag Databricks y comando solo PowerShell · A-13-002 JSON de ejemplo (`action_budget 8, graph_node_limit 150, session_minutes 30`) no coincide con ningún Adult (16/180/30, 18/220/32, 17/200/30, 20/240/34) · A-13-003 narrativa de rutas incoherente con perfiles (2 de 3 Puppy tienen `mixed_roles: true`; créditos Puppy 100-110 > Adult 80 > Senior 52-55) · A-13-004 readingTime 19 vs ≈12 y cursiva · A-14-002 JSON de envío con 2 claims vs "five required claims" · A-14-003 readingTime 19 vs ≈13-14 · A-14-004 tag Databricks sin respaldo · I-10-002 "BON E S, NOT FORGOT TEN", "S ince Day One" · I-10-004 (J) infografía con diagramas genéricos y "Five credits" · I-11-003 "tamper-proof ledger" (es SQLite idempotente) y "© 2025" · I-12-002 texto de relleno en portada ("Examine the provided assets (e.g., Asset 01 and Asset 02)…") · I-12-003 taza/nota "ENTITY RESOLUTION ≠ GUILT" reciclada · I-13-002 "KEEP FAIR..", "ROW COUNT..", "NO. 13" vs "NO. 010-012", "LOVE,ADULT" · I-13-003 (J) matriz genérica vs perfiles reales · I-13-004 taza reciclada · I-14-001 dobles puntos y "NO. 14".
*Verificado OK:* 14 manifests (1+3+3+4+3); límites 300 nodos/700 relaciones; `harm_penalty=min(300, n*150)`; 6 fixtures éticos; hashes `30965f89…` existen con los 8 ficheros; todos los enlaces internos.

### 6.4 Artículos 15–19

| ID | Sev. | Conf. | Archivo | Problema (evidencia) | Corrección |
|---|---|---|---|---|---|
| A-19-001 | A | V | `19` L167-182, 232-262, 303-310, 350 | Afirma "passes automáticos / oráculo automático / filas normalizadas"; `scripts/run_genie_databricks_qualification.py::assessment()` marca PASS = "provider_receipt_valid; semantic_result_still_requires_oracle_review"; no hay comparación contra oráculo ni API de benchmark; 6 de los 39 PASS son probes de seguridad sin llamada remota. | Redefinir PASS como "receipt completo, resultado pendiente de oráculo", desglosar 33 remotos + 6 locales, mover Part V a "planned" (M) |
| A-19-002 | A | V | `19` L297, 348, 350 | 39 PASS/6 REVIEW en Parte VI y "forty green stamps, five questions" en el cierre; recibo 12-05 = 40/5, rerun 12-06 = 39/6. | Unificar en 39/6 y citar `qualification-2026-12-06-rerun.json` (XS) |
| A-19-009 / A-18-007 / A-17-003 | A | V | frontmatter `image` de 17, 18, 19 | Imágenes pinneadas a `80b0350` (commit solo local; angelic-assets "ahead 2") → HTTP 404 (6 imágenes). | `git push` de angelic-assets o reapuntar (XS) |
| I-19-002 | A | V | `19/1.png` | Cabecera "The Dectective"; recuadro "KISS. PARETO. NO LLM." copiado del 18; sello "BENCHMARKED"/"Accuracy, Performance" sin medición real. | Regenerar (S) |
| I-19-003 | A | V | `19/2.png` | Resultados inventados (Questions 2,994; PASS 2,841; FAIL 87; REVIEW 66; "Service parity", "Production behavior") frente al texto (45 probes, 39/6/0/0). | Regenerar (S) |
| A-15-001 | A | V | `15` L185 | "live read-only Databricks qualification through profile `fga_sdg`"; `reports/iteration-15/databricks-fga15-narrative-current.json` → `'profile': 'fga'`. | "profile `fga`" (XS) |
| A-16-001 | A | V | `16` L50, 99, 108-112, 131, 188 | "181 shipped panel files… the remaining Academy, A4 and senior use noir environment plates"; tras `5d92df6` los 14 `comic.yaml` referencian 182 imágenes `*_OPENING_*/*_CLOSING_*`; 363 PNG en disco, 181 antiguos huérfanos. | Reescribir Part IV o fijar el artículo a `8cba618` (M) |
| A-16-002 | M | V | `16` | "7 passed"/"76 passed" → hoy 8 tests backend y vitest 84 passed. | Actualizar (XS) |
| A-16-003 | M | V | `16` | YAML de ejemplo (`A1_OPEN_BONE_LEDGER_02`, `image_url: PANEL_ART`, `speaker: HERCULE`) no existe; real `A1_OPENING_BONE_LEDGER_0N`, speakers DETECTIVE/PARTNER. | Usar el real (S) |
| A-16-004 | M | V | `16` | Tabla de renumeración inconsistente ("17–20→18–20", "21–23→22–24" con "FGA 21 no existe"); "observability FGA 22" vs README FGA-18. | Ver X-01 (S) |
| A-16-006 | M | V | `16` frontmatter | `publishedAt: "2026-12-06"` sin hora/zona; ordena antes que 14 y 15. | Añadir hora (XS) |
| A-17-001 | M | V | `17` | Seeds `fga17-entity-resolution-001`, `fga17-complete-game-loop-001`, `FGA17-NODE-SELECTION-STATE` → repo `fga16-…`/`FGA16-…`, schema `fga16-academy-scenario-v1`, tests en `iteration_16`. | Corregir (XS) |
| A-18-001 | M | V | `18` | Título FGA 18 pero cita `tests/iteration_21` (README FGA-21). | Ver X-01 (XS) |
| A-18-002 | M | V | `18` L85 | `rule_version="fga18-genie-in-my-local-v1"`; repo `FAST_PATH_RULE_VERSION = "fga17-genie-in-my-local-v1"` (`emulator.py:15`). | Corregir (XS) |
| A-18-003 | M | P | `18` diagrama/receipts | `LOCAL_DETERMINISTIC` (es `mode`), `LIVE_GENIE` (código: `LIVE_GENIE_REQUIRED`), `DATABRICKS_FAST_PATH` (backend SQL genera `f"{dialect}_FAST_PATH"`; deducido, no ejecutado). | Alinear nombres (S) |
| A-19-003 | M | P | `19` | Texto obsoleto ("first version of this article", "pending a space with available budget", "Once the budget is available…"); el recibo BLOCKED histórico no está en el repo (N). | Reescribir (S) |
| A-19-004 | M | P | `19` | Benchmark/normalización/borrado de conversación descritos pero no implementados (no hay `/eval-runs` ni delete); la API enlazada existe pero es Beta y no se dice. | Marcar como planificado (S) |
| A-19-006 | M | V | `19` frontmatter | `publishedAt` 12-10T08:00 posterior a 20 (12-07T22:00, igual que el 18), 22 (12-08), 23 y 24 (12-09). | Reordenar (XS) |
| I-15-001 / I-16-001 / I-17-001 / I-18-001 / I-19-001 | M | V | `*/1.png`, `*/2.png` | 15 (2.70/3.28 MB), 16 (3.72/3.76), 17 (2.58/2.80), 18 (2.36/2.77), 19 (2.82/2.99); los 182 PNG nuevos del juego pesan ~2.5 MB cada uno. | Optimizar (S) |
| I-18-003 | M | V | `18/2.png` | Sello "2,995 PASSED" (texto: 2,994/3,018/3,377), "manifest.yml" (real `english_queries.yaml`), "One worker per group" (README `--workers 4`). | Regenerar (S) |
| X-001 | M | V | README / artículos | Numeración (ver X-01). | M |

**Baja / Mejora (15–19):** A-15-002 readingTime 18 vs ≈14 · A-15-003 imagen vía raw.githubusercontent (hash 30965f8) · A-15-004 (J) Parte VII narra incidencias de entorno (npm install) de poco valor · A-16-005 notas internas publicadas ("homepage promotion and site deployment remain a separate publication decision", enlace a rama `fga-18-genie-databricks`, "Release Receipt") · A-16-007 readingTime 16 vs ≈11 · A-16-008 portada duplicada, H2 sin "Part" tras Part V, "Next" a mitad con H3 emoji, frase torpe "a beautiful image with a hard-coded pause button missing" · A-17-002 (J) "six credits"/"three left" sin decir el presupuesto (9, 2×3) · A-17-004 readingTime 19 vs ≈13-14 · A-17-005 enlace a raíz del repo sin tag/commit · A-18-004 (J) cifras 3,018/2,994/3,377 passed sin mencionar skipped (audit: 3377 passed, 5 skipped; hoy 3387 recogidos) · A-18-005 readingTime 19 vs ≈12 · A-18-006 cuerpo sin cursiva (15–17 todo cursiva), ortografía UK ("normalise") vs US en 19 · A-19-005 la guía Conversation API recomienda no reutilizar hilos entre sesiones y solo nombra COMPLETED/FAILED/CANCELLED; enlaces mezclan /gcp/ y /aws/; no cita límites 5 min/30 min · A-19-007 readingTime 28 vs ≈16 · A-19-008 portada duplicada inline, cierre H2 sin "Part", mezcla "normalize"/"behaviour" · I-15-002 `15/1.png` texto roto ("Perrot;) :", "FALLBACK..", "FORGOT TEN"), "© 2025", teléfono ficticio 1-800-SNIFF-IT, control "RADIO" vs master/music/voice/effects · I-15-003 `15/2.png` props reciclados y paso 8 "scoring / persistence or hidden truth" sin negación · I-16-002 (J) 16–19 llevan manifiesto C2PA, 15 no; `16/2` es 16:9 · I-17-002 `17/1.png` "FORGOT TEN", "SEED = 20240116" (texto usa `fga17-…`), "© 2025" · I-17-003 `17/2.png` "seed = 424242", "Credits +3", "13 public boundaries", "SQLite Ledger – SQL Warehouse only" confuso · I-18-002 `18/1.png` "FRAUD GRAPHARENA", "BONE S, NOT FORGOT TEN", "© 2025", puerta con rótulo/logo DATABRICKS (uso nominativo; revisar).
*Verificado OK:* schema `fga15-narrative-v1`, clave `fga.narrativeAudio.v1`, 4 buses, 14 paquetes; 14 scripts (1+3+4+3+3); 12 scenarios, `COMPONENT_MOCK`, `actual_engine_run=false`, `CLEAN_COLLAR`; 12 grupos Genie y `--genie-group`; 45 probes/8 familias (8/6/6/7/5/6/4/3) y los 6 REVIEW coinciden con el recibo; el art. 18 dice explícitamente que Databricks no se invocó (coherente con README); usa placeholder `<qa-space-id>`.

### 6.5 Artículos 20–24, casebook y data-forensics

| ID | Sev. | Conf. | Archivo | Problema (evidencia) | Corrección |
|---|---|---|---|---|---|
| A-20-001 | A | P | `20` L5 (`draft: true`); `19` L359; `22` L19 | `isReleasedArticleData` excluye drafts, así que `/fga/20-…/` no se genera y 19 y 22 lo enlazan: dos 404 en producción. | `draft: false` o quitar enlaces (XS) |
| A-CB-001 | A | P | casebook + `publicArticleSlugs`/`unlistedArticleSlugs` | Slug `fga--casebook-the-stories-behind-the-cases` ausente de ambas listas y sin enlaces entrantes (se declara "published companion" entre 14 y 15). | Registrarlo y enlazarlo (XS) |
| A-X-006 | A | V | frontmatter de 03, 16, 17, 18, 19 | Ver X-02: commits no publicados. | `git push` (S) |
| I-24-001 | A | V | `24/1.png` | Dice "13 cases, 313 pytest, 18 E2E", "reaches its twentieth case", "RELEASE (v1.0)"; texto: 3377 tests, 47 E2E. | Regenerar (S) |
| A-20-002 | M | V | `20` | `publishedAt` 2026-12-07T22:00 igual que el 18; el 19 es posterior. | Ver X-06 (XS) |
| I-20-001 | M | V | `20/1.png` (2366 KB) | El pie de portada lista "INSIDE: Trace, Logs, and Context… / Correlate Events", contenido del 22; "© 2025". | Regenerar (S) |
| A-22-001 | M | V | `22` L136-138, 148, 188 | Afirma trazas "SQLite round charge, ledger insert/update"; `scripts/fga18_observability_smoke.py:25` y `tests/iteration_18/conftest.py:15` usan `round_repository="memory"`; `e5a8761` cambió sqlite a memory y quitó `repository.sqlite.round.charge` y `ledger.add` del aserto. | Restaurar sqlite en smoke/test o rebajar el texto (S) |
| A-23-001 | M | V | `23` L186 | Dice perfil `fga_sdg`; README, `reports/iteration-19/databricks-fga19-release-current.json` y art. 24:212 dicen `fga`. | Corregir (XS) |
| A-24-001 | M | V | `24` L216-218, 234, 244 | Dice renovación Databricks pendiente y perfil por reautenticar; `reports/iteration-20/databricks-fga20-public-boundary-daily-20261204-authenticated.json` (2026-12-04T18:40Z) tiene `status: pass`, perfil `fga`, 13 casos. | Actualizar (S) |
| A-24-005 | M | P | `24` L107 | Presenta 60 MP3 sellados en el release; `fixture-license.json` dice `APPROVED_FOR_DEVELOPMENT`, `rights_status: PROJECT_OWNED_OR_LICENSED`: falta licencia de distribución. | Documentar derechos (M) |
| I-24-002 | M | V | `24/2.png` panel 6 | "313 PYTEST / 71 UNIT / 18 E2E" frente a 3377 / 76 / 47 (los 13 casos y 35 874/80 349 sí coinciden). | Regenerar (S) |
| A-CB-002 | M | V | casebook | Andamiaje interno visible: cabecera "Iteration: E1 / Target reading time 20–26 / Status", "Release Receipt / Publication gate / source matrix" y "Part VII – Bodies We Found Later". | Retirar (S) |
| A-CB-003 | M | V | casebook | El texto dice "four Academy" y "fourteen published cases"; el repo tiene 14 manifests (con la shell `academy-001`) y 13 canónicos; las imágenes dicen "THREE composite training files" y "THIRTEEN". | Unificar (S) |
| A-CB-005 | M | P | casebook L134-142 | Bloque `~~~mermaid`; el sitio no integra Mermaid y se verá como código. | Imagen/SVG o integrar Mermaid (XS) |
| A-CB-006 | M | P/N | casebook (fuentes) | Comprobado con WebFetch: OK SEC Madoff (11-dic-2008), Ubiquiti (14 transferencias, $46 703 232), BurnLounge (FTC), ICIJ FAQ. P3: la página FTC enlazada no menciona estafas tras desastres y el URL lleva `?os=iosno_journeys`. A1: `comp20058.pdf` tiene metadatos de SEC v. Mintz y Rogers (S.D. Tex.), no confirmado como Enron/LJM. A3: PDF ilegible. A4 (ALDI), S1 ($1.1M, slug dice $1M) y S2: páginas vacías, no verificado. | Verificar y sustituir fuentes (M) |
| A-DF-001 | M | V | `data-forensics` L151-155, 215-217, 269-273 | Letras adaptadas de "Think" (4 versos), "Objetivo Birmania" (2) y "Bow Wow Wow" de Funkdoobiest (4). | Parafrasear/eliminar (S) |
| A-DF-003 | M | V | `data-forensics` L384 | Imagen 3 con jsDelivr `163f5f9`, solo en `origin/codex/fga-origin-data-forensics-…`; imágenes 1 y 2 en ruta local; alt = título cómico. | Unificar y dar alt descriptivo (XS) |
| I-DF-003 | M | V | `data-forensics/3.png` (700×933, 1459 KB) | Texto ilegible, "Det. Perrolock" (no Hercule Perrot), "BPID + Gecko" que el artículo no menciona, +100/−50 (texto +300/+150/−150). | Regenerar (M) |
| I-CB-001 | M | V | casebook | No existe `assets/casebook-…/`; las imágenes viven solo en `articles/public/images/articles/fga--casebook…/` (1024×1536, 4198 y 4111 KB, sin WebP). | Mover a angelic-assets y optimizar (S) |
| A-X-002 | M | V | 16, 20, 24 | El hueco del 21 es intencionado pero se explica de tres formas distintas. | Una sola explicación (S) |
| A-X-003 | M | V | frontmatter | Ver X-06 (16 solo fecha, 18/20 empate, 19 posterior a 24). | XS |
| A-X-005 | M | V | catálogo | `/fga/` lista solo DF y 00–12 (13 tarjetas); 13–24 son `unlistedArticleSlugs` y el casebook no figura; un cambio sin commitear en `ArticleCatalog.astro` quita `showDraftsInDev`. | Revisar intención (XS) |
| A-X-010 | M | V | serie | Casi todas las imágenes desde la 09 pesan 1.4–4.2 MB; hero `loading="eager"` y la tarjeta usa la misma imagen. | Optimizar (M) |

**Baja / Mejora:** A-20-003 readingTime 18 vs 14 · A-20-004 infografía a mitad de artículo sin `image-caption` (22–24 la ponen al final con pie) · A-20-005 (J, N) afirmaciones sobre Lakebase y PGlite sin fuente · A-20-006 (J) SQLite por defecto y Lakebase vía `FGA_ROUND_REPOSITORY=lakebase` coinciden con README; citar `FGA_SQLITE_PATH` · I-20-002 `20/2.png` (1536×1024, 2815 KB) proporción distinta, `imageCaption` "in the rain" sin lluvia · A-22-002 la matriz FGA18 cita "Part VIII", "Case Closed?" y "Release Receipt" que el artículo no tiene · A-22-003 readingTime 17 vs 13 · A-22-004 (J) cuerpo entero en cursiva (48 párrafos) · I-22-001 titular "LOG METENDER", doble punto, fechas 2025 · I-22-002 JSON de ejemplo (`ui.click`, `redaction_policy:"mask"`) no existe (real `http.request`, `"safe"`) y notas fuera de tema · A-23-002 readingTime 15 vs 12 · A-23-003 (J) "six units" (manifiesto FGA19) vs 8 en el manifiesto FGA20 · I-23-001 dobles puntos · I-23-002 "v1.8 stable → v1.9 candidate", versiones inventadas (real `fga19-mvp.1`) y notas de ER fuera de tema · A-24-002 cifras 3377/76/47 del informe del 06-12 pero `fga20-mvp-acceptance-current.json` dice "326 current backend tests" · A-24-003 "questions, not a roadmap wearing a cape" duplicada (L250, 269) · A-24-004 tono de bitácora ("daily review", "today's run") · A-24-006 readingTime 17 vs 20 · A-CB-004 "The Empty Evidence Board" vs "The Case of the Empty Evidence Board" · A-CB-007 A3 y S1 sin caso/fecha/estatus procesal · A-CB-008 readingTime 20, "20–26" en texto y 22 calculado · A-CB-009 (J) "The Detective" sin nombre, sin "Source Code", infografía sin pie y alt genérico · I-CB-002 portada "THE DETECTIVE", "JANUARY 30, 1937", "THIRTEEN CASE FILES" (marca distinta de "Dogtective") · I-CB-003 saco con "£" para casos en USD y "THREE" Academy · A-DF-002 readingTime 25 vs 34, `mediumStats` solo aquí, sin `language` · A-DF-004 (J) ejemplo de componentes 1001/1007: GraphFrames usa id de vértice y requiere checkpoint dir · A-DF-005 (J) el aviso de "sketch" no cubre la imagen 3 · A-DF-006 listas con sangría irregular y diagramas con sangría de 4 espacios en vez de fences · I-DF-001 / I-DF-002 `1.png` (1216×1293, 3554 KB) y `2.png` (1536×1024, 3553 KB) coherentes pero pesados · A-X-001 (J) `language` ausente en 00–02 y DF, tags sin "Fraud Graph Arena" · A-X-004 (J) 100 enlaces internos, 0 sin destino, 0 anclas, 0 a /fga/21; pendientes 19→20, 22→20 y casebook · A-X-007 cursiva integral en 12–17 y 22–24 · A-X-008 readingTime campo decorativo · A-X-009 los artículos no mapean artículo → iteración/script.
*Verificado OK:* los 100 enlaces `/fga/<slug>/` resuelven; los 9 hashes de frontmatter son commits válidos; los 13 nombres de caso del casebook coinciden con los manifiestos; 24: acciones del loop, 12 escenarios, 14/13 paquetes, 35 874 registros y 80 349 relaciones, 174 PNG + 60 MP3 + 5 alias, Genie 45 sondas 39/6; 22/23 coinciden con `X-Trace-ID`, `sessionStorage` buffer 50, HMAC, `@instrumented`, migración `rounds-v2-release-binding` (9 columnas), 7 etapas CI y `REJECTED`. Las copias en `articles/public` de 20, 22, 23, 24 y DF son idénticas por md5 a angelic-assets; las de 06 y 07 ya no coinciden.

---

## 7. Matriz de coherencia por artículo

✅ sin problemas · ⚠️ matices (Media/Baja) · ❌ problema grave (Alta). Columnas: **Téc** exactitud técnica · **Cód** código verificado vs repo · **Jgo** coherencia con el juego · **Enl** enlaces · **Fm** frontmatter · **Est** estilo · **Img** existencia / alt / relevancia.

| Art. | Téc | Cód | Jgo | Enl | Fm | Est | Img (exist./alt/relev.) |
|---|---|---|---|---|---|---|---|
| 00 | ✅ | ✅ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ✅/⚠️/⚠️ |
| 01 | ✅ | ✅ | ✅ (snapshot) | ⚠️ | ⚠️ | ⚠️ | ✅/⚠️/⚠️ |
| 02 | ✅ | ✅ | ✅ (snapshot) | ⚠️ | ⚠️ | ⚠️ | ✅/⚠️/⚠️ |
| 03 | ✅ | ❌ | ⚠️ | ⚠️ | ⚠️ | ❌ | ❌ (404 si no hay push)/⚠️/⚠️ |
| 04 | ✅ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ✅/⚠️/❌ |
| 05 | ✅ | ✅ | ⚠️ | ✅ | ✅ | ⚠️ | ✅/✅/✅ |
| 06 | ⚠️ | ✅ | ✅ | ✅ | ⚠️ | ⚠️ | ✅/✅/❌ |
| 07 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ | ✅/✅/⚠️ |
| 08 | ✅ | ❌ | ⚠️ | ✅ | ❌ | ⚠️ | ✅/✅/❌ |
| 09 | ⚠️ | ❌ | ❌ | ✅ | ⚠️ | ⚠️ | ✅/✅/❌ |
| 10 | ⚠️ | ❌ | ❌ | ✅ | ⚠️ | ✅ | ✅/✅/⚠️ |
| 11 | ⚠️ | ⚠️ | ⚠️ | ✅ | ⚠️ | ❌ | ✅/✅/⚠️ |
| 12 | ✅ | ⚠️ | ✅ | ✅ | ⚠️ | ⚠️ | ✅/✅/⚠️ |
| 13 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ | ✅/✅/⚠️ |
| 14 | ✅ | ✅ | ⚠️ | ✅ | ⚠️ | ⚠️ | ✅/✅/⚠️ |
| 15 | ⚠️ | ✅ | ⚠️ | ✅ | ⚠️ | ✅ | ✅/✅/⚠️ |
| 16 | ✅ | ❌ | ❌ | ✅ | ❌ | ⚠️ | ❌ (hash sin publicar)/✅/✅ |
| 17 | ✅ | ⚠️ | ⚠️ | ✅ | ❌ | ✅ | ❌ (404)/✅/⚠️ |
| 18 | ✅ | ⚠️ | ⚠️ | ✅ | ❌ | ⚠️ | ❌ (404)/✅/⚠️ |
| 19 | ❌ | ❌ | ⚠️ | ✅ | ❌ | ⚠️ | ❌ (404)/✅/❌ |
| 20 | ✅ | ✅ | ✅ | ❌ (draft enlazado) | ⚠️ | ⚠️ | ✅/⚠️/⚠️ |
| 22 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ | ✅/✅/⚠️ |
| 23 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ | ✅/✅/⚠️ |
| 24 | ✅ | ⚠️ | ⚠️ | ✅ | ⚠️ | ⚠️ | ✅/✅/❌ |
| CB | ⚠️ | ✅ | ⚠️ | ❌ (sin slug) | ⚠️ | ⚠️ | ⚠️/⚠️/⚠️ |
| DF | ✅ | n/a | ✅ | ✅ | ⚠️ | ⚠️ | ✅/⚠️/⚠️ |

---

## 8. Puntos fuertes (conviene preservar)

- **Arquitectura y fronteras de autoridad claras** (frontend renderiza, backend decide, evaluador lee la verdad solo en servidor, `truth_leak_paths`, `CASE_SCOPE_MISMATCH`); SQL parametrizado; ciclo de ronda y economía idempotente bien resueltos; `Settings` valida producción.
- **Gobernanza de datos sólida:** 14 manifests validados contra schema, digests de baseline/specs que coinciden, `openapi-v1.json` sincronizado con la app, 234 hashes de media correctos, enlaces Markdown sin roturas.
- **Frontend limpio de tipos:** 0 `any`, 0 `ts-ignore`, `tsc` limpio, `ApiProblem` bien manejado, alt text y fallback del comic correctos, textos consistentes en inglés.
- **Honestidad técnica en lo declarado:** el README separa lo entregado de lo no cualificado (GraphFrames/Zingg no ejecutados en SQL Warehouse) y los artículos 18 y 22–24 reproducen con fidelidad cifras, ids y versiones del repo.
- **Serie editorial cohesionada:** 100 enlaces internos válidos, voz y estética (noir/Dogtective) reconocibles, casebook con los 13 nombres de caso exactos, hashes de imagen que existen como commits.
- **Trazabilidad por receipts** (`reports/`) y por iteración (`docs/iteration-XX`), con recuentos numéricamente coherentes.

---

## 9. Plan de acción priorizado

> Los IDs entre paréntesis remiten a los hallazgos. Dependencias: 9.2 antes de 9.3 (los tests deben detectar el bug); 9.1-"push" antes de cualquier validación de imágenes; regenerar infografías (9.3/9.4) **después** de corregir texto y cifras.

### 9.1 Quick wins (< 1 h cada uno)
1. `git push` de angelic-assets y reapuntar/unificar hashes de imagen; script `curl -I` por cada `image:` (X-02, A-X-006, A-17-003/18-007/19-009).
2. Art. 20: `draft: false` o quitar enlaces; registrar el casebook en `publicArticleSlugs` o `unlistedArticleSlugs` (A-20-001, A-CB-001).
3. Corregir cifras/IDs de texto: coste 3/3 en 09–11 (A-09-001, A-10-002, A-11-001), perfil `fga` en 13/15/23 (A-13-001, A-15-001, A-23-001), 39/6 en 19 (A-19-002), seeds/`rule_version` (A-17-001, A-18-002), versiones fga13 en 12 (A-12-001), tests del 16 (A-16-002).
4. Formato roto: `\*` en 03, `*\` en 11, lista rota en 01, "The The" en 05, `Zinggand` en 00 (A-03-002, A-11-002, A-01-001, A-05-001, A-00-001).
5. `publishedAt` con hora y orden (16, 19, 20) y `readingTime` real (X-06).
6. `SHA256SUMS.txt` regenerado y verificado en el validador (G-D-008); `docs_url=None` en producción y host configurable (G-B-016); `deque(maxlen)` en observabilidad (G-B-012); try/catch en `routeCodec` y `session.ts` (G-W-004, G-W-011).
7. Quitar email personal, IDs de warehouse/space y rutas `C:\Users\…` de docs/reports/README (G-D-015, G-B-019).

### 9.2 Corto plazo (1–3 días) — corrección del juego
1. **Evaluador:** mapeo record→entity, reglas de final rellenas o gates implementados, MADDOG con reglas, y test de "jugada perfecta" por paquete sin QA scenarios (G-B-001, G-D-001, G-D-002, G-B-002, G-B-003/004/005).
2. **Fuga de verdad en `published/`/`genie/`:** neutralizar `record_subtype`/`account_type` y ampliar el validador a valores (G-D-003).
3. **Frontend:** `ResizeObserver` del tablero, audio unificado (mute/reduced-sensory/TTS), foco y anuncio por pantalla, catch central de `dispatchAction` (G-W-001/002/003/005/006).
4. **receta de imagen histórica/CI:** restaurar o retirar la afirmación del README, pipeline y receipts (G-B-006, G-D-004).
5. Concurrencia/consistencia: control optimista en `RoundRepository.save`, cierre de conexiones SQLite, transacción de reembolso, `IntegrityError` en submit (G-B-007/008/017/018).

### 9.3 Corto plazo — artículos
1. Reescribir 10 (y 11, 14) para el emulador runtime o añadir aviso de diseño sustituido; revisar 09 (A-10-001, A-10-003, A-14-001, A-09-001).
2. Art. 19: redefinir "PASS", separar remotos/locales, mover benchmark/oráculo a "planned", actualizar texto obsoleto (A-19-001/003/004).
3. Art. 16: alinear con `5d92df6` (182 paneles, tests 8/84, YAML real); art. 08: tests citados (A-16-001/003, A-08-001).
4. Art. 24 / 22: actualizar renovación Databricks y trazas SQLite (A-24-001, A-22-001); retirar andamiaje interno del casebook y del 03/04 (A-CB-002, A-03-003, A-04-003).

### 9.4 Medio plazo
1. **Pipeline de imágenes:** WebP/AVIF ≤500 KB, 1200–1400 px, alt del hero, borrar WebP/PNG huérfanos; regenerar las portadas/infografías con errores o contradicciones (04, 06 `@69d26be`, 08, 09, 10, 11, 12, 13, 14, 18, 19, 22, 23, 24, DF/3) sin fechas ni texto largo (X-05).
2. Tabla única artículo → iteración → tests y explicación única del hueco 21 (X-01).
3. Datos de casos: cobertura de rutas/claims, comparadores legítimos publicados, `reveal_steps`/Genie (cablear o retirar), narrativa Academy alineada con la verdad, curva de dificultad (G-D-005/009/010/011/013).
4. Higiene del repo: LFS o repo de assets para 1.4 GB, alias duplicados, scripts de un solo uso a `scripts/archive/`, lockfile de Python (G-B-020/021, G-D-016, G-W-015).
5. Revisión legal: letras en data-forensics, fuentes del casebook, derechos de los MP3 (A-DF-001, A-CB-006, A-24-005).

### 9.5 Backlog
Accesibilidad del grafo y reduced-motion (G-W-014/021), eslint y política de pinning (G-W-020, G-W-012), unificar errores problem+json (G-B-011), migraciones numeradas (G-B-013), narrativa de plantilla y nombres reutilizados (G-D-018/019/020), cursiva integral y tags (X-07), matriz M01–M20 (G-D-026).

---

## 10. Preguntas abiertas para el autor

1. ¿El hueco del artículo 21 es definitivo? ¿Qué explicación oficial se mantiene (16, 20 o 24)?
2. ¿El artículo 20 debe publicarse (`draft: false`) o 19 y 22 deben dejar de enlazarlo? ¿El casebook va en `public` o `unlisted`?
3. ¿Cuál es la numeración canónica: la del README (FGA-18…22) o la de los artículos (18…24)? ¿Se renombra la rama `fga-18-genie-databricks`?
4. ¿`snapshot_version` es una fecha de corte o una etiqueta? (G-D-025)
5. ¿Se quiere restaurar el receta de imagen histórica/orquestación histórica borrados en `e5a8761` o se retira la afirmación de imagen de producción?
6. ¿Los comparadores legítimos de la verdad (`O-MMS`, `O-GOLDEN-SUP`…) deben ser nodos visibles del juego? ¿Los `reveal_steps` y el coste de Genie son parte del diseño actual?
7. ¿Se aceptan las portadas con fechas "2025" como estilo de época, o se regeneran sin fecha?
8. ¿Qué hacer con el historial de git que contiene el email, hosts y warehouse IDs? (G-D-015)
9. ¿Los MP3 del release tienen licencia de distribución? (A-24-005)
10. ¿Se desea que el commit `c5fe59f` de `articles` (hecho durante la auditoría) sirva de nueva base para revalidar los hallazgos de estilo de 12–24?

---

## 11. Anexos

### 11.1 Pesos de imágenes (resumen)
- Total aproximado de PNG de la serie: **≈110 MB**; solo 00, 01, 02 (≤324 KB) y 05, 07 (≤651 KB) están por debajo o cerca de 500 KB; el resto pesa **1.4–4.2 MB**.
- Más pesadas: casebook `1.png`/`2.png` (4198/4111 KB, solo en `articles/public`), `16/2.png` (3762 KB), `16/1.png` (3721 KB), `DF/1.png` y `2.png` (≈3554 KB), `13/2.png` (3399 KB), `03/2.png` (3340 KB), `15/2.png` (3275 KB), `09/2.png` (3251 KB), `14/2.png` (3229 KB).
- Dimensiones: 800 px de ancho (00–02), 1086×1448 / 1448×1086 (03–15, 17–24), 1536×1024 y 1672×941 (16, 20/2, DF/2), 1024×1536 (casebook), 700×933 (DF/3).
- WebP existentes sin referenciar: `03/1.webp` (447 KB), `03/2.webp` (504 KB), `05/1.webp` (289 KB), `05/2.webp` (566 KB), `06/1.webp` (441 KB), `06/2.webp` (452 KB), `08/cover.webp` (472 KB) más `08/cover.png` (3.76 MB).
- Las copias locales en `articles/public` de 06 y 07 ya no coinciden con angelic-assets.

### 11.2 Frontmatter de la serie (resumen)
- Todos con `series: fga`; `language: en` salvo 00, 01, 02 y data-forensics; `mediumId` solo en DF, 00, 01 y 02.
- Hosts de imagen: jsDelivr con hash (00–08, 16, 19 y 03 con hash propio), raw.githubusercontent con `30965f8`/`80b0350` (11–15, 17, 18), rutas locales (DF, 09, 10, 20, 22, 23, 24, casebook).
- Hashes distintos en uso: `43854a6`, `2b34852`, `491fecf`, `69d26be`, `2f1915d`, `88db38d`, `30965f8`, `8999df2`, `80b0350`, `163f5f9`. Existen todos como commits; `2b34852`, `8999df2`, `80b0350` no están en ningún remoto y `163f5f9` solo en una rama `codex/…`.
- `publishedAt` desordenado: 16 (solo fecha), 18 = 20 (2026-12-07T22:00), 19 = 2026-12-10, posterior a 24 (2026-12-09).

### 11.3 Verificación de que no se modificó nada
- **Juego:** el único cambio respecto al árbol limpio inicial son dos ficheros nuevos sin versionar en `docs/`: `PROMPT_AUDITORIA_FGA.md` (el prompt) y este informe. Ningún fichero versionado fue editado por la auditoría. Un revisor ejecutó `vitest run` y `pytest --collect-only` (cachés ignoradas por `.gitignore`).
- **angelic-assets:** `git status` y `HEAD` idénticos a los de antes de empezar.
- **articles:** `HEAD` pasó de `2c7af16` a `c5fe59f` ("docs: normalize FGA editorial continuity", 2026-12-06 12:18) y al terminar aparecen nuevos cambios sin commitear en `public/images/articles/fga--06…/2.png` y `fga--07…/{1,2}.png` (probablemente alguien está sincronizando esas copias locales con angelic-assets, coherente con el hallazgo de que no coincidían); todo ello ocurrió **durante la auditoría, por una acción ajena a ella** (los revisores trabajaron en solo lectura y no tienen comandos de commit); el commit incluye los cambios que ya estaban pendientes más retoques menores (ver salvedad de la sección 6).

### 11.4 Limitaciones recordadas
Suite pytest completa sin terminar; Playwright/build/`npm audit` no ejecutados; Databricks real no consultado; algunas fuentes externas del casebook y afirmaciones sobre Genie/Lakebase marcadas como no verificadas; hallazgos de imagen basados en inspección visual de cada fichero (pueden existir erratas menores no detectadas).
