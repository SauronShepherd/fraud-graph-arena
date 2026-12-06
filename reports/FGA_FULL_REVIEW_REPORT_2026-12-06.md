# FGA — informe consolidado de revisión integral

**Fecha:** 2026-12-06 (Europe/Madrid)  
**Alcance:** juego local, artículos FGA, imágenes 1/2, trazabilidad artículo ↔ implementación, ramas/worktrees y pruebas locales.  
**Exclusión explícita:** no se crea ni se escribe un artículo epílogo. FGA 21 es un hueco histórico intencional; no se fabrica una página ni una imagen para rellenarlo.

## Veredicto

La pasada final no deja hallazgos locales reproducibles abiertos dentro del alcance revisado. Se corrigieron los defectos encontrados, se actualizaron los recibos editoriales y se ejecutaron las suites completas disponibles en los tres repositorios.

La afirmación de “100%” se entiende aquí como cobertura de los gates locales ejecutados. No se convierte en `PASS` la semántica que el proveedor remoto marcó como `REVIEW`, ni se presenta como verificada una capacidad externa que no tiene un oracle automatizado.

## Hallazgos corregidos

| FGA / área | Ubicación | Problema o mejora | Motivo y corrección |
|---|---|---|---|
| FGA 03 | `articles/src/content/articles/fga/03-screen-me-up-before-you-go-go.md` | Referencias activas `.webp` aunque el contrato editorial usa pareja `1.png`/`2.png`. | Se normalizaron frontmatter, cuerpo e integración local; los PNG están presentes en assets. |
| FGA 05 | `articles/src/content/articles/fga/05-the-case-of-the-copycat-tables.md` | Misma inconsistencia de formato en las imágenes publicadas. | Se apuntó a `1.png`/`2.png`; los WebP históricos quedan sin referencias activas. |
| FGA 15–24 | artículos FGA 15, 16, 17, 18, 19, 20, 22, 23 y 24 | Enlaces siguiente/anterior y alguna explicación usaban la numeración anterior tras insertar nuevas iteraciones. | Se alinearon rutas y narrativa con la secuencia actual: FGA 16 es `Panel by Panel`, FGA 17–20 continúan la línea Genie/SQLite, FGA 21 no es artículo vigente y FGA 22–24 cierran observabilidad, release y retrospectiva. |
| FGA 16 | `articles/src/content/articles/fga/16-panel-by-panel.md` | Quedaban referencias a una rama temporal y recibos históricos que parecían actuales. | Se cambiaron a la rama consolidada y se explicó el hueco histórico FGA 21 sin inventar contenido. |
| FGA 17–24 | `angelic-assets/images/articles/fga/17-...` hasta `24-...` | Catorce PNG conservaban dentro de la ilustración el número de la etapa anterior. | Se corrigieron localizadamente los rótulos visibles de las 14 imágenes, conservando composición, personajes, paleta y diagramas. Commit de assets: `80b035069254da9a015782f04f5c7115efab1eae`. |
| FGA 17–19 | frontmatter y láminas Markdown de los artículos | Las referencias CDN seguían fijadas a commits previos, por lo que podían servir arte antiguo. | Se actualizaron al commit de assets que contiene las etiquetas corregidas. |
| FGA 20, 22–24 | `articles/public/images/articles/fga--*/{1,2}.png` | Las copias locales públicas no reflejaban las láminas corregidas de assets. | Se sincronizaron las ocho copias; el Worker local sirve ya el arte actual. |
| FGA 19 | `articles/src/content/articles/fga/19-genie-in-the-databricks.md` | Una frase aún hablaba de cinco revisiones cuando el recibo remoto actual tiene seis. | Se corrigió a seis y se mantuvo la distinción entre evidencia remota y oráculo local. |
| FGA 19/24 | `reports/genie_databricks/qualification-2026-12-06-rerun.json` y artículos correspondientes | El recibo posterior no coincidía con el texto histórico. | Se documenta el rerun real: 45 probes, 39 `PASS`, 6 `REVIEW`, 0 `FAIL`, 0 `BLOCKED`, con los seis IDs nombrados. |
| FGA 00 / gobernanza | `config/governance/owners.yaml` | La copia cualificada del repositorio detectaba `docs/audio/**` y `config/audio/**` sin propietario. | Se añadieron propietarios y revisores explícitos para cerrar el gate de gobernanza. |
| FGA 01 / contrato | `contracts/openapi-v1.json` | El OpenAPI versionado no coincidía con el contrato que exporta la aplicación. | Se regeneró mediante `scripts/export_openapi.py` y el test de paridad quedó verde. |
| FGA 01 | `tests/iteration_01/test_round_journey.py` | La prueba esperaba dos páginas de apertura cuando el contenido authored actual tiene cuatro. | Se ajustó la expectativa al contrato real de cuatro paneles. |
| FGA 20 | `tests/iteration_20/test_legacy_media.py` | La prueba esperaba dos assets SVG antiguos; el runtime actual entrega cuatro PNG de panel. | Se alineó al manifest actual: cuatro imágenes PNG bajo `assets/legacy/cases/fga16/`. |
| FGA 11 | `src/fraud_graph_arena/economy/service.py` | Con un reloj congelado, `REFUND` podía ordenar antes de `CHARGE` en el ledger. | Se garantiza una marca temporal posterior por al menos un microsegundo para conservar causalidad observable. |
| FGA E2E | `apps/web/e2e/screen-history.spec.ts` | El heading esperado pertenecía a una versión anterior de la Academy. | Se actualizó al título authored `The Case of the Empty Evidence Board`. |

## Artículos y continuidad editorial

- Artículos canónicos revisados: FGA 00–20 y FGA 22–24, más el prólogo de contexto.
- FGA 20 continúa correctamente como borrador; no se cambió su estado de publicación.
- FGA 21 no tiene archivo actual por decisión de numeración histórica; los enlaces saltan de 20 a 22 de forma explicada.
- La voz narrativa mantiene la novela detectivesca perruna noir: Hercule Perrot, expediente/caso, humor seco y explicación incremental de cada decisión técnica.
- Los informes específicos quedan actualizados en [FGA_EDITORIAL_CONTINUITY_REVIEW_2026-12-05.md](../../articles/reports/FGA_EDITORIAL_CONTINUITY_REVIEW_2026-12-05.md) y [FGA_IMAGE_STYLE_REVIEW_2026-12-06.md](../../articles/reports/FGA_IMAGE_STYLE_REVIEW_2026-12-06.md).

## Imágenes

- 24 artículos FGA actuales tienen pareja `1.png` + `2.png`; no se creó arte ficticio para FGA 21.
- Auditoría de referencias: 51 referencias de imagen, 0 ausentes y 0 parejas incompletas.
- El prólogo conserva `3.png` como asset histórico fuera del contrato explícito 1/2; no se considera pendiente de esta pasada.
- Las imágenes corregidas se inspeccionaron visualmente tras la edición y conservan la dirección sepia Dogtective, la composición de expediente y la relación temática con cada artículo.

## Pruebas ejecutadas

| Superficie | Recibo final |
|---|---|
| Python juego completo | `3382 passed, 5 skipped` — `python -m pytest -q` |
| Frontend unitario | 29 archivos, 84 tests; typecheck, build y `validate:screens` verdes |
| Frontend E2E | `47 passed` |
| Comic FGA 16 | 14 casos, 182 ocurrencias esperadas, 182 IDs únicos y 182 assets referenciados/servidos; PASS |
| Contenido de artículos | `npm run content:validate` → 135 artículos canónicos validados |
| Enlaces de artículos | `npm run check:links` → 130 URLs same-origin, 0 fallos |
| Build del sitio | 282 páginas, Pagefind 292 HTML y 18.296 palabras indexadas |
| Playwright artículos + Worker local | `npm run test:all` contra `wrangler dev --local` en `127.0.0.1:4322` → `24 passed` |
| Databricks Genie | 45 probes con profile `fga_sdg`: 39 `PASS`, 6 `REVIEW`, 0 `FAIL`, 0 `BLOCKED` |

Los seis casos remotos en `REVIEW` son: `remote-temporal-004`, `remote-null-extreme-004`, `remote-semantics-005`, `remote-ambiguity-001`, `remote-ambiguity-002` y `remote-ambiguity-004`. Permanecen correctamente como revisión semántica o aclaración esperada; convertirlos artificialmente en `PASS` sería falsear la evidencia.

## Ramas, worktrees y límites

- Los tres repositorios (`fraud-graph-arena`, `articles`, `angelic-assets`) quedaron en la rama consolidada `fga-18-genie-databricks`.
- La lista final de worktrees contiene únicamente el checkout principal de cada repositorio; no quedan worktrees temporales de esta revisión.
- No se eliminaron ramas remotas `origin/FGA-*` ni ramas ajenas sin una orden explícita de borrar referencias remotas; conservarlas no deja código pendiente en el checkout consolidado.
- Se preservó sin tocar el cambio ajeno del usuario en `articles/src/content/articles/sda/06-detecting-primary-keys-foreign-keys-and-join-relationships.md`.
- Se eliminaron los tres SQLite temporales generados por Playwright del repo del juego.

## Cierre

El estado local queda cerrado para el alcance solicitado: hallazgos reproducibles corregidos, artículos y arte sincronizados, implementación y tests verdes, y trazabilidad documentada. No se ha escrito el artículo epílogo. La única frontera que sigue marcada no-verde es la semántica remota `REVIEW`, de forma deliberada y visible en lugar de ocultarla bajo un porcentaje de cobertura engañoso.
