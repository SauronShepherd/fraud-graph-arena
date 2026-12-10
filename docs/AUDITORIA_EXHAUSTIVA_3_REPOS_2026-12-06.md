# Auditoría exhaustiva de Fraud Graph Arena — 2026-12-06

> **Nota de vigencia (2026-12-08):** este documento es un snapshot histórico.
> Las referencias a `ArticleGraphLab`, `srcDoc`, la galería y el laboratorio de
> cualificación describen una versión anterior y ya no son rutas del proyecto.
> En el runtime actual de `apps/web/src` el único renderer es `GraphViewport`,
> conectado al único engine activo `graph-engine/physics.ts`.

## Cierre ejecutivo

**AUDIT-PASS-WITH-LIMITS.** La corrección solicitada en esta iteración se ha
aplicado únicamente al repositorio FGA. Las pantallas de path y case usan las
láminas legacy proporcionadas, ocupan el viewport sin scroll y tienen hotspots
de teclado/hover con iluminación. El laboratorio del grafo del artículo carga
el HTML ejecutable local de FGA-06, no una recreación distinta. La radio,
typewriter, botones de GraphFrames/Zingg y sus estados honestos siguen visibles
en el board.

El límite principal es deliberado: por petición expresa del propietario no se
ha ejecutado ninguna prueba contra Databricks en esta iteración. Tampoco se
afirma un walkthrough completo de los 13 casos: la grabación existente es una
demostración local del flujo y no sustituye la cobertura E2E de cada caso.

## Alcance e instrucciones

Se distinguieron las instrucciones del documento
`docs/PROMPT_AUDITORIA_EXHAUSTIVA_3_REPOS.md` de la petición posterior del
propietario. El documento exige auditar tres repositorios, pero la autorización
posterior limita las modificaciones a FGA. Por tanto:

- se modificó solo `fraud-graph-arena`;
- se conservaron sin tocar las modificaciones SDA/FGA existentes en `articles`
  y `angelic-assets`;
- no se ejecutó runtime no soportado;
- no se ejecutó Databricks;
- no se hicieron commits, pushes, publicaciones ni migraciones.

Los snapshots `docs/AUDITORIA_FGA_2026-12-06.md` y
`docs/REPOSITORY_STATE_2026-12-06.md` se trataron como contexto histórico, no
como autoridad sobre el checkout actual.

## Baseline reproducible

| Repo | Rama | HEAD | Estado observado | Observación |
|---|---|---|---|---|
| juego | `fga-18-genie-databricks` | `f56ea88174340bc316ef3e8d83cc981f4d35a81f` | sucio | cambios de esta iteración en FGA; prompt y media sin commit |
| artículos | `fga-18-genie-databricks` | `eadaa128d448a9c5e4cf351171bc9d2ca60988ed` | sucio | modificaciones FGA/SDA preexistentes; no tocado |
| assets | `fga-18-genie-databricks` | `f6d524a55abc613683e38ffd657e68e617b13caf` | sucio | renumeración y README preexistentes; no tocado |

Remotos locales observados: `SauronShepherd/fraud-graph-arena`,
`SauronShepherd/articles` y `SauronShepherd/angelic-assets`.

## Cambios realizados en FGA

| Área | Ubicación | Resultado |
|---|---|---|
| Selección de paths | `apps/web/src/pages/PathSelectionPage.tsx:18` y `apps/web/src/styles.css:85-95` | `SELECT_PATH.png` a pantalla completa, sin scroll, hotspots por path, glow en hover/foco |
| Selección de casos | `apps/web/src/pages/CaseSelectionPage.tsx:42-93` | cuatro láminas `SELECT_CASE_*.png`; tres/cuatro hotspots según arte; `ACADEMY_001` queda accesible fuera del arte para no romper el flujo técnico |
| Mensajes | `apps/web/src/styles.css:57` | `Screen ready`, instrucciones auxiliares y paneles de metadatos pasan a solo accesibles; no aparecen como mensajes visuales sobre la lámina |
| Grafo del artículo | histórico | La integración anterior por iframe fue retirada; el juego usa `GraphViewport` directamente |
| Servido local | `apps/web/vite.config.ts:9` | Vite permite el `?raw` del demo local; no necesita red ni Databricks |
| Herramientas | `apps/web/src/board/InvestigationActions.tsx:354-414` | nombres visibles claros, estados `unavailable` y explicación de fallback determinista |
| Radio | `apps/web/src/narrative/AdaptiveRadioControls.tsx:10-56` | carga diferida al pulsar; evita fetch prematuro durante navegación |

## Matriz de pruebas

| Prueba | Comando/medio | Resultado | Estado |
|---|---|---|---|
| Suite backend FGA | `python -m pytest -q` | `3395 passed, 5 skipped` | PASS, ejecutada antes de esta iteración UI |
| Release gate | `python scripts/validate_fga19_release.py` | PASS | PASS |
| Case packages | `python scripts/validate_case_packages.py` | PASS | PASS |
| Screen definitions | `python scripts/validate_screen_definitions.py` | PASS | PASS |
| TypeScript frontend | `cd apps/web; npm run typecheck` | exit 0 | PASS |
| Tests frontend | `cd apps/web; npm test` | `29 passed, 87 passed` | PASS |
| Build frontend | `cd apps/web; npm run build` | Vite, 74 módulos transformados, exit 0 | PASS |
| Diff whitespace | `git diff --check` | sin salida, exit 0 | PASS |
| Selección visual local | navegador visible en `http://127.0.0.1:4173` | paths + Academy/Puppy/Adult/Senior; `scrollHeight == clientHeight` | PASS |
| Foco/hover | navegador visible | hotspot Puppy iluminado con borde, halo y elevación | PASS |
| Databricks | no ejecutado | alcance local solicitado por el propietario | BLOCKED/OUT-OF-SCOPE |
| E2E completo de 13 casos | no repetido en esta pasada | la grabación no cubre todos los casos | REVIEW |

## Correspondencia artículo ↔ implementación

| Feature | Evidencia actual | Estado |
|---|---|---|
| FGA-06, demo node-link | histórico | La demo fue retirada del runtime y no existe una segunda implementación cargada |
| Grafo live del board | `apps/web/src/board/GraphViewport.tsx`, fixture/caso según API | PASS local |
| GraphFrames | `InvestigationActions.tsx`, recibo distingue runtime real de fallback | PASS de UI; runtime remoto no probado |
| Zingg | `InvestigationActions.tsx`, botón y explicación de candidatos | PASS de UI; runtime remoto no probado |
| Radio adaptativa | `AdaptiveRadioControls.tsx` + `AudioControls.tsx` | PASS local en suite; revisión auditiva completa REVIEW |
| Láminas de selección | `apps/web/public/assets/legacy/selection/SELECT_*.png` | PASS visual local |

La discrepancia histórica de recuentos del artículo FGA-06 queda fuera del
runtime actual: se retiraron la galería y sus fixtures para evitar una segunda
fuente de verdad del grafo. El juego consume exclusivamente la proyección de
caso y la presentación de `GraphViewport`.

## Hallazgos

| ID | Repo | Categoría | Severidad | Ubicación | Evidencia | Impacto | Recomendación | Estado |
|---|---|---|---|---|---|---|---|---|
| FGA-UI-001 | juego | UX/layout | P1 | `PathSelectionPage.tsx`, `CaseSelectionPage.tsx`, `styles.css` | bandas y mensajes visibles reproducidos en viewport estrecho | la lámina no parecía una pantalla completa | usar `object-fit: contain`, ocultar mensajes visuales y fijar `overflow:hidden` | FIXED + VERIFIED |
| FGA-UI-002 | juego | correspondencia visual | P1 | `CaseSelectionPage.tsx` | Academy trae un caso técnico adicional que no está dibujado en la lámina | cuarta tarjeta fantasma o hotspot desalineado | mantenerlo accesible fuera del arte y mapear T1–T3 a las áreas visibles | FIXED + VERIFIED |
| FGA-GRAPH-001 | juego/artículo | consistencia | P1 | snapshot histórico de FGA-06 | La antigua galería y su discrepancia fueron retiradas para dejar una única fuente de verdad | usar la proyección publicada y `GraphViewport` como fuente operativa | CLOSED |
| FGA-REMOTE-001 | juego | entorno | P2 | alcance de esta ejecución | Databricks no se probó por petición explícita | no hay evidencia remota nueva | ejecutar una revisión read-only separada solo cuando se autorice | BLOCKED/OUT-OF-SCOPE |
| FGA-E2E-001 | juego | cobertura | P2 | walkthrough actual | no se completaron 13 casos de principio a fin en esta pasada | no permite afirmar cobertura de resolución por caso | repetir walkthrough humano completo y registrar cada caso | REVIEW |

## Cobertura no ejecutada

No se afirma cobertura total de todos los casos, finales, errores de red,
fullscreen, audio real, Axe, Chrome externo, tablet/retrato ni Databricks en
esta iteración. Las validaciones visuales realizadas fueron locales y visibles;
la suite técnica no sustituye un recorrido humano completo. El cómic inmersivo
añade regresiones específicas para revelar el texto con click/tecla y saltar con
Escape.

## Criterio de cierre

Se cierra como **AUDIT-PASS-WITH-LIMITS**: no queda un fallo local reproducible
en las pantallas modificadas, la suite web pasa y el arte/gráfico solicitado
está conectado. Quedan como siguiente paso seguro la decisión editorial sobre
18/26 frente a 34/66 y un walkthrough E2E completo cuando se quiera ampliar la
cobertura más allá de la petición local actual.
