# Informe final de revisión local de Fraud Graph Arena

> **Nota de vigencia:** este informe es un snapshot histórico de 2026-12-05. Las correcciones y verificaciones posteriores están consolidadas en [FGA_FULL_REVIEW_REPORT_2026-12-06.md](FGA_FULL_REVIEW_REPORT_2026-12-06.md); sus cautelas se conservan aquí como contexto y no como lista de pendientes vigente.

**Fecha:** 2026-12-05 (Europe/Madrid)  
**Alcance:** implementación, ramas visibles, contratos, paquetes de casos, narrativa, imágenes, artículos, tests locales, app Databricks y walkthrough visible.  
**Rama observada:** `fga-18-genie-databricks` (working tree con cambios de esta revisión y cambios previos del usuario).  
**Vídeo/voz:** no realizados; el usuario canceló esa parte.

## Veredicto

El checkout actual queda validado localmente y con los defectos reproducibles de la revisión anterior corregidos. Las suites locales del juego y del repositorio de artículos están verdes. La app Databricks está desplegada, `RUNNING` y con compute `ACTIVE`; la API de Genie responde con SQL, estado terminal y respuesta textual en una prueba directa.

El walkthrough visible llegó correctamente al flujo de autenticación de Databricks, pero no pudo atravesarlo porque la sesión Chrome automatizada no comparte las cookies de la sesión CLI `fga_sdg`. Además, el backend CUA de Codex falló al inicializarse dos veces por un error de ruta del entorno. Por ello, no se presenta como verificado el recorrido visual autenticado completo.

Queda una limitación no bloqueante: la mayoría de imágenes de artículos siguen sirviéndose desde `raw.githubusercontent.com`; se comprobó su carga real, pero no se ha vendorado una copia local de cada imagen.

## Correcciones aplicadas y motivo

| FGA | Ubicación | Problema o mejora | Motivo y resultado |
|---|---|---|---|
| FGA10/FGA12 | `src/fraud_graph_arena/graph_analytics/engine.py` | La proyección pública incluía literalmente `culpability`. | Se sustituyó por lenguaje neutral (`blame`) para no filtrar vocabulario protegido. `tests/iteration_12` vuelve a pasar. |
| FGA12/FGA14/FGA16 | `src/fraud_graph_arena/case_data/graph_investigation.py`, `tests/iteration_14/conftest.py`, `tests/iteration_16/conftest.py` | La salida de nodos/edges podía exponer atributos internos y algunos fixtures no aislaban `Settings`. | Se añadieron proyecciones allowlisted y fixtures deterministas en memoria. Reduce filtraciones y hace reproducibles los tests. |
| FGA15 | `tests/iteration_15/conftest.py` | El fixture de narrativa llamaba a `create_app(settings)` sin definir `settings`. | Se construye `Settings` de test explícitamente. La batería FGA15 queda en 5/5. |
| FGA15 | `scripts/review_fga15_narrative.py` | El revisor comparaba páginas totales con variantes y marcaba falsos negativos. | Se comparan secuencias de transcripciones por variante. El informe narrativo queda regenerado y pasa. |
| FGA19 | `src/fraud_graph_arena/release_engineering/manifest.py`, `contracts/release/fga19-ci-pipeline.json`, `tests/iteration_19/test_release_engineering.py` | El generador omitía `container-build` aunque el validador lo exigía. | La etapa está ahora en la fuente, el contrato y el test. La validación FGA19 pasa con las siete etapas ordenadas. |
| FGA20 | `case-packages/*/manifest.json`, `tests/iteration_20/test_legacy_media.py` | Los manifiestos podían declarar arte genérico de FGA13 mientras el runtime usaba media legacy específica. | Los 13 manifiestos apuntan a sus rutas de apertura/cierre y el test comprueba que cubren las rutas revisadas. |
| FGA20 | `apps/web/public/assets/legacy/cases/T1_OPEN_1.png`, `T2_OPEN_1.png`, `T3_OPEN_1.png`, `config/narrative/legacy-media.v2.json` | Las aperturas T1/T2/T3 tenían texto o pistas que adelantaban la solución. | Se regeneraron imágenes atmosféricas sin texto legible ni resolución explícita y se actualizaron bytes/hash del registro. |
| FGA20 | `README.md`, `scripts/validate_all_canonical_packages.py` | El README omitía el argumento `root`, `--report` y el `PYTHONPATH` necesario. | Se documenta el comando reproducible completo y la preparación del import path. |
| FGA20 | `docs/architecture/FGA_ARCHITECTURE_IMPROVEMENT_PLAN.md` y revisiones asociadas | Había enlaces a archivos históricos ausentes y metadatos con espacios finales. | Se repararon enlaces a rutas existentes o se marcaron como históricos no presentes; se limpió el formato. |
| FGA14 | `apps/web/src/board/CaseSubmissionPanel.tsx` y su test | Una acción pagada podía dejar obsoleta la versión de ronda usada al enviar hipótesis. | Se refresca workspace antes del submit y se envía `expected_round_version` actual. El test cubre la carrera. |
| FGA06/FGA14 | `src/fraud_graph_arena/workspace/graph_service.py`, `case_data/projection_contract.py`, `case_data/graph_investigation.py`, `web/routes/rounds.py` | La defensa del grafo usaba una lista corta de nombres protegidos y una semilla desconocida devolvía un grafo vacío con HTTP 200. | Se centralizó un conjunto estricto para fronteras player-visible, se proyectan solo campos allowlisted, las semillas desconocidas devuelven 404 y la prueba cubre ambos comportamientos. Evita filtraciones por campos nuevos y respuestas ambiguas. |
| FGA22 | `src/fraud_graph_arena/genie/adapters.py` y `tests/iteration_21/test_genie_service.py` | `ExternalGenieBackend` confiaba en el indicador `safety` del proveedor y aceptaba filas sin validar forma, tamaño, columnas protegidas o ámbito de caso. Incluso una respuesta vacía podía exponer el nombre de una columna protegida. | Se añadió un guard local de resultados: valida esquema, límites, nombres, campos protegidos, `case_id`/`case_version` y normaliza estados remotos. Las filas y columnas inseguras se descartan antes de llegar al jugador, aunque el proveedor las marque como seguras. |
| FGA06 | `apps/web/package.json`, `qualification/README.md` | La documentación prescribía `qualification:dev`, `qualification:build`, `qualification:e2e` y `qualification:performance`, pero los scripts npm no existían. | Se añadieron los cuatro entrypoints y se enlazaron con las configuraciones Vite/Playwright existentes para que el laboratorio pueda ejecutarse de forma reproducible. |
| FGA21/FGA22 | `src/lib/publication.ts`, `src/middleware.ts` del repositorio `articles` | Ruta migrada de Bricking News y APIs administrativas no tenían un comportamiento coherente en local. | Se conserva el enlace directo estable y se responde 401 en APIs admin durante desarrollo sin impedir renderizar la pantalla de login. |
| FGA artículos | `src/components/ArticleCatalog.astro`, CSS de auditoría y tests Playwright | Filtros, contraste claro, controles de idioma, tarjetas y expectativas de tests estaban desfasados. | Se alineó el catálogo real, se corrigieron contrastes/visibilidad y se reescribieron los tests al contrato actual. |
| FGA artículos/SDA | `src/components/ArticleDetail.astro` | El cierre SDA 01 apuntaba a `/2.webp` aunque el asset válido era `/2.png`; imágenes Markdown sin alt podían quedar semánticamente vacías. | Se corrigió la extensión y se añadió fallback de alt derivado de caption/título. La auditoría DOM deja 0 `alt` vacíos. |

## Evidencia local del juego

| Comprobación | Resultado |
|---|---:|
| Suite Python completa | **3377 passed, 5 skipped** |
| Frontend unit/typecheck (`npm run test:i03`) | **76 passed**; typecheck y JSON de pantallas OK |
| Frontend production build (`npm run build`) | **PASS**; Vite produjo el bundle de producción |
| Frontend E2E (`npm run test:e2e`) | **47 passed** |
| Renderer qualification (`npm run qualification:e2e`) | **11 passed** |
| Renderer performance alias (`npm run qualification:performance`) | **1 passed** |
| Renderer qualification build (`npm run qualification:build`) | **PASS**; Vite produjo los cinco entrypoints del laboratorio |
| Pruebas dirigidas de los nuevos guards y contratos | **43 passed** |
| `python -m compileall -q src tests` | **PASS** |
| `tests/iteration_12/test_case_packages.py` | **7 passed** |
| `tests/iteration_15` | **5 passed** |
| `scripts/review_fga15_narrative.py` | PASS; 14 paquetes/checks válidos |
| `tests/iteration_19` | **9 passed** |
| `validate_fga19_release.py` | PASS; incluye `container-build` |
| `tests/iteration_20/test_legacy_media.py` | **6 passed** |
| `validate_case_packages.py` | PASS; 14 paquetes |
| `validate_all_canonical_packages.py case-data/canonical/v1 --report .fga/canonical-packages-after-fixes.json` | PASS; 13 paquetes |
| `validate_screen_definitions.py` y `validate_board_manifest.py` | PASS |

Se detuvo de forma reversible el contenedor antiguo `fraud-graph-arena-web-1` porque ocupaba el puerto 8000 y resolvía un hostname PostgreSQL de producción no disponible en local. No se eliminó; puede reactivarse con `runtime no soportado start fraud-graph-arena-web-1` si se necesita inspeccionarlo.

## Evidencia de artículos e imágenes

| Comprobación | Resultado |
|---|---:|
| `npm run content:validate` | PASS; 133 artículos canónicos |
| `npm run build` | PASS; 283 páginas Astro |
| Pagefind | PASS; 293 páginas, 2 idiomas, 18 566 palabras |
| `npm run test:all -- --reporter=line` contra Worker local | **24 passed** |
| Auditoría de artículos renderizados | 122/122 rutas visitadas; 0 fallos HTTP |
| Alt text después de scripts de accesibilidad | 0 imágenes con alt vacío |
| Imágenes remotas | 351 detectadas; las tres cargas tardías iniciales cargaron con dimensiones válidas al reintentar con 5 s |
| Enlace SDA 01 de cierre | `/2.png` responde; `/2.webp` era el 404 corregido |

La dependencia remota sigue siendo un punto de mejora: un cambio o caída de GitHub puede afectar la experiencia aunque el enlace esté versionado por hash. Para un release autónomo conviene importar los assets mediante un proceso con hash, guardar dimensiones y revisar visualmente cada artículo desde el mismo checkout.

## Databricks y Genie

El perfil solicitado quedó configurado como `fga_sdg` apuntando a `https://dbc-66c0ff61-f366.cloud.databricks.com/`. `databricks current-user me --profile fga_sdg` devuelve `angel.alvarez@sdggroup.com`.

La app desplegada es:

- nombre: `mad-data-lab`
- URL: `https://mad-data-lab-7474643947913626.aws.databricksapps.com`
- estado observado: `RUNNING`
- deployment: `SUCCEEDED` (`01f1f0c9e46516acbc146beaa74627f5`)
- compute: `ACTIVE`
- Genie space: `01f19eb4ac691d2c88e7b18a6da39b3b`
- warehouse: `e444f39962128242`

La consulta directa contra Genie sí llegó a `COMPLETED`: generó SQL sobre `sda_dev.mad_data_lab_public.case_definition` y una respuesta textual de 1 caso. Esto demuestra conectividad, autenticación, ejecución y contrato básico de attachments; no demuestra por sí solo que las 45 respuestas semánticas del corpus sean correctas.

La cualificación exhaustiva terminó con `scripts/run_genie_databricks_qualification.py` y el perfil `fga_sdg`. El receipt está en `reports/genie_databricks/qualification-2026-12-05`: 45/45 casos, **40 PASS**, **0 FAIL**, **5 REVIEW**, **0 BLOCKED**. Los `REVIEW` son `remote-temporal-004`, `remote-null-extreme-004`, `remote-semantics-005`, `remote-ambiguity-001` y `remote-ambiguity-002`; los tres primeros requieren revisión semántica explícita y los dos últimos devolvieron SQL en un caso esperado de aclaración. Esto demuestra el transporte y el contrato remoto, pero no convierte esos cinco resultados en una aprobación semántica automática.

## Walkthrough visible

Se intentó abrir la app con Chrome visible y automatización lenta. La URL respondió, pero redirigió a `accounts.cloud.databricks.com/login` y mostró “Log in / Continue with Google / Continue with Microsoft / Continue with email”. La sesión aislada no tenía cookies de la autenticación CLI. No se introdujeron credenciales ni códigos OTP de forma automatizada.

El backend CUA de Codex tampoco pudo inicializarse: devolvió dos veces `failed to write kernel assets: ... os error 3`. Por tanto, el recorrido autenticado no se debe presentar como completado. El guion reproducible, con el resultado observado por paso y los puntos que requieren sesión humana, está en [FGA_DATABRICKS_WALKTHROUGH_SCRIPT_2026-12-05.md](FGA_DATABRICKS_WALKTHROUGH_SCRIPT_2026-12-05.md).

## Riesgos y mejoras pendientes

1. **Autenticación visual:** abrir Chrome con un perfil ya autenticado o completar manualmente el login/SSO y repetir el guion. No guardar credenciales en el repositorio.
2. **Cualificación remota:** esperar el receipt exhaustivo y revisar casos `REVIEW` con un oráculo SQL/semántico; un HTTP 200 no equivale a corrección.
3. **Assets de artículos:** vendorizar las 351 imágenes remotas detectadas, conservar hash/dimensiones y añadir un gate visual.
4. **Trazabilidad:** reconciliar la nomenclatura histórica `FGA-18`/`FGA-22` entre commits, ramas, archivos de artículos y receipts en una tabla canónica.
5. **Working tree:** separar y confirmar los cambios intencionados antes de promocionar; este informe no hace commit ni borra cambios del usuario.

## Criterio de cierre aplicado

Se iteró sobre backend, frontend, paquetes, narrativa, media, release, artículos e integración Databricks, corrigiendo los hallazgos que eran reproducibles y ejecutando de nuevo las pruebas afectadas y las suites completas locales. No se afirma un cierre absoluto de la parte visual autenticada ni de la semántica remota exhaustiva porque las evidencias disponibles no lo permiten; quedan expresamente marcadas como pendientes y reproducibles en el guion/receipt.
