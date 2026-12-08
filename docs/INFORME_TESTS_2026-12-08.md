# Informe de tests de Fraud Graph Arena: correcciones y mejoras

Fecha: 2026-12-08 · Alcance: tests unitarios y de integración (Python y Vitest), E2E (Playwright), Test Center
(`apps/web/scripts/player-engine.mjs`), configuración de ejecución y artefactos de prueba.

## 0. Cómo leer este informe

- **Medido** = ejecutado en esta sesión. **Estático** = deducido leyendo código/config, sin ejecutarlo. **No verificado** = no se pudo comprobar.
- **El árbol de trabajo se movió mientras analizaba** (649 → 833 cambios sin confirmar; se borró y se editó un spec E2E durante el análisis;
  HEAD `4bdffe8`). Los resultados son una instantánea de ~10:50–11:30 y pueden no coincidir con lo que haya ahora.
- Los tiempos de `pytest` están **inflados**: hubo contención (una segunda ejecución mía en paralelo y otros procesos de la máquina).
- No ejecuté la suite E2E de Playwright (arrancar el servidor reconstruye `apps/web/dist` y el árbol estaba cambiando) ni nada contra Databricks.

## 1. Resultados medidos

| Puerta | Resultado | Duración | Nota |
| --- | --- | --- | --- |
| `tsc -b` | OK | — | — |
| `node --check scripts/player-engine.mjs` | OK | — | solo sintaxis |
| Vitest (28 archivos) | **94 passed** | 210 s | los tests tardan 7,7 s; entorno 125 s + setup 54 s |
| Pytest (`-n 4 -p no:randomly`) | **3409 passed, 5 skipped, 1 failed, 1 error de recolección** | 28 min 44 s | ver A1 y A2 |
| E2E Playwright | no ejecutado | — | análisis estático (sección 3) |
| Databricks remoto | no verificado | — | sin warehouse válido (art. 23) |

Una primera ejecución con orden aleatorio (`pytest-randomly`) mostró ≥4 fallos en el primer 4 %, frente a 1 fallo en la ejecución de orden fijo.
No pude identificar los primeros porque dejé esa ejecución sin terminar. **No es concluyente**, pero apunta a dependencia de orden o a
interferencia con las ediciones concurrentes del árbol; conviene investigarlo (A5).

## 2. Hallazgos en la infraestructura de pruebas

| ID | Sev. | Hallazgo | Evidencia | Corrección propuesta |
| --- | --- | --- | --- | --- |
| A1 | Alta | `pytest` no recolecta `tests/iteration_06/test_closure_validator.py`: importa `scripts.validate_iteration_06_closure`, que no existe en el árbol ni está versionado. Un `pytest` normal termina con error de recolección y `-x` aborta el 1.º. | Medido | Restaurar el script o eliminar/reescribir ese test; añadir un chequeo de que `pytest --collect-only` está limpio. |
| A2 | Alta | `tests/governance/test_iteration_00.py::test_qualified_candidate_and_evidence_only_closure_pass` falla: el chequeo `markdown` encuentra un enlace roto en `docs/architecture/FGA_ARCHITECTURE_IMPROVEMENT_PLAN.md` hacia `config/narrative/legacy-media.v2.json`, sustituido en el árbol por `media-manifest.v3.json` (sin confirmar). | Medido | Actualizar el enlace del plan. Terminar la migración v2→v3 de forma atómica (docs, tests y specs). |
| A3 | Alta | **No hay CI real.** No existe `.github/` ni equivalente. `contracts/release/fga19-ci-pipeline.json` solo declara etapas y su etapa `unit` ejecuta únicamente `tests/iteration_19`. Por eso A1 y A2 existen sin que nada los detecte. | Estático | Añadir un workflow que ejecute: `pytest` completo, `tsc`, vitest, validadores de packages/screens y E2E. Corregir la etapa `unit` del JSON. |
| A4 | Media | Suite Python muy lenta: 28 min con 4 workers. Los 23 tests más lentos suman ≈2.370 s de CPU (inflado). El mayor: `test_all_packages_share_topology` (427 s). Varios validan **todos los packages** por separado (topología, discovery, manifests, narrativa, regresión Academy, corpus). | Medido (duraciones) / inferido (causa) | Cachear la validación de packages en una fixture de sesión; separar marcadores `slow`/`release`. Verificar la hipótesis perfilando antes de refactorizar. |
| A5 | Media | Deriva de entorno: `pyproject.toml` fija `pytest==9.0.2`, pero el entorno tiene 9.1.1 y además `pytest-randomly`, `pytest-xdist`, `pytest-cov` y `pytest-asyncio`, que **no están declarados** en el extra `test`. Hay `.pyc` de Python 3.12 y 3.13. La suite se ejecuta con orden aleatorio solo en esta máquina. | Medido | Declarar o quitar esos plugins; decidir el orden (fijo en CI, aleatorio con semilla registrada en una pasada nocturna). |
| A6 | Media | Vitest tarda 210 s para 7,7 s de tests: `--pool=threads --no-file-parallelism --maxWorkers=1` con jsdom por archivo. Los tests de lógica pura de `screen-system` no necesitan DOM. | Medido / inferido | Probar paralelismo y `// @vitest-environment node` en los archivos sin DOM; medir antes/después. |
| A7 | Media | El test de Node `scripts/json-duplicate-check.node-test.mjs` no lo ejecuta ningún script de `package.json`. `validate:screens` solo hace `JSON.parse`, más débil que el validador Python. | Estático | Añadir `test:node` y encadenarlo en `test:i03`; que `validate:screens` invoque el validador real. |
| A8 | Media | No hay medición de cobertura (sin `[tool.coverage]`, sin cobertura en Vitest) pese a tener `pytest-cov` instalado. | Estático | Activar cobertura informativa primero y fijar umbrales después, por módulo. |
| A9 | Baja | Higiene: 5 tests `@pytest.mark.skip` "legacy placeholder" con cuerpo vacío (`iteration_08` ×3, `iteration_11` ×2); 23 archivos aseveran contra recibos `reports/**` guardados (verifican JSON almacenado, no comportamiento); la organización por `iteration_NN` no coincide con los módulos ni con los números de artículo (`iteration_21` = Genie, artículo 21 = observabilidad). | Estático | Borrar placeholders; separar tests de recibos (marcador `receipt`) de los de comportamiento; reorganizar poco a poco por dominio. |
| A10 | Baja | Artefactos de prueba sueltos en la raíz y sin ignorar: `.fga-playthrough*.sqlite3`, `.fga-playwright.sqlite3`, `.fga-gameplay-captures-2026-12-08/`, `comic-reference-contact.png`. `.fga/player-engine` pesa **1,2 GB** (68 sesiones de media, 78 JSONL) sin política de retención. | Medido | Ignorar esos patrones; añadir limpieza/retención al Test Center. |

## 3. Hallazgos en E2E (estático)

| ID | Sev. | Hallazgo | Corrección propuesta |
| --- | --- | --- | --- |
| B1 | Alta | `all-paths-complete-loop.spec.ts` envuelve el envío en `if (await submit.count())`: si el botón no existe o aún no se pintó, **el test pasa sin enviar nada**. Solo exige `#resolution-title` no vacío. | Hacer obligatoria la presencia del botón (`await expect(submit).toBeVisible()`). |
| B2 | Alta | **Ningún E2E ni test de Vitest comprueba los tres finales** (`EXCELLENT/PARTIAL/FAILED`; `CLEAN_COLLAR`, `THE_SCENT_WENT_COLD`, `CASE_CLOSED_KENNEL_WRECKED`). Solo Python lo cubre (3 archivos). El E2E envía "la primera evidencia" sin investigación real. | Añadir E2E por final (acusación correcta, parcial, incorrecta, vacía) con aserción del código y de la página de cierre. |
| B3 | Alta | Se encontró un defecto real en `legacy-media-human-speed.spec.ts`: el filtro `/\\.(png\|jpe?g\|webp)$/i` (con doble barra) **no coincidía con ninguno de los 114 archivos** de `public/assets/comics`; el test comprobaba cero imágenes y pasaba. El archivo se eliminó durante mi análisis. | Medido | Si se repone en otro spec, usar `/\.(png\|jpe?g\|webp)$/i` y exigir `length > 0` antes de iterar. Es el patrón de "test vacuo" a vigilar. |
| B4 | Media | Valores de contenido fijados en aserciones (`20 visible nodes`, `20:00`, `FIELD FUNDS 9`) acoplan el test al dataset. | Derivarlos del catálogo/API o aislarlos en fixtures. |
| B5 | Media | Texto en **español** en un juego en inglés: el fallback de Genie devuelve "No he podido interpretar…" (`genie/adapters.py:280`, `service.py:64,124`) y el E2E lo aserta. Es un defecto de producto que el test consolida. | Unificar el idioma de los mensajes y actualizar el test. |
| B6 | Media | Duplicación: saltar el cómic con Escape se prueba en 3 specs; la recarga del tablero, en 3. Cada uno crea una ronda. | Consolidar en un spec de navegación. |
| B7 | Media | No hay pruebas visuales: solo `byteLength > 10_000` en una captura. No existen líneas base (`toHaveScreenshot`) aunque la calidad visual es un objetivo explícito. | Añadir capturas de referencia por pantalla/viewport. |
| B8 | Media | `webServer` con `reuseExistingServer: true`, SQLite persistente y servido desde `apps/web/dist`: puede probar un build obsoleto o un estado acumulado. | Paso de build explícito, base temporal por ejecución y chequeo de que `dist` corresponde a `src`. |
| B9 | Baja | axe solo corre en lanzamiento, paths/casos y tablero; no en cómic, resolución ni pantallas de error. `openInvestigationTools` y `openToolSection` (en `current-game.ts`) ignoran su parámetro o son no-ops. | Ampliar axe; eliminar helpers muertos. |

## 4. Hallazgos en pruebas unitarias (Vitest)

| ID | Sev. | Hallazgo | Corrección propuesta |
| --- | --- | --- | --- |
| C1 | Media | **Ninguna de las 7 páginas** (`Launch`, `PathSelection`, `CaseSelection`, `OpeningComic`, `Board`, `CaseResolution`, `ConfigurationFailure`) tiene test de componente; `api/graph.ts` y `ProblemPanel` tampoco. Los tests de `screen-system` son de 4–32 líneas, casi todos de camino feliz. | Tests de componente para las páginas con mocks de API; casos negativos en `guards`, `effects`, `routeCodec`. |
| C2 | Baja | `session.test.ts` depende del estado compartido de `localStorage` y aserta `length === 1` sin limpiar antes. | `beforeEach` que limpie el almacenamiento. |

## 5. Hallazgos en el Test Center (`player-engine.mjs`, 885 líneas)

| ID | Sev. | Hallazgo | Evidencia | Corrección propuesta |
| --- | --- | --- | --- | --- |
| D1 | Alta | **No observa el navegador.** Sin listeners de `pageerror`, `console`, `requestfailed` ni respuestas ≥400; sin axe; sin comprobación de scroll/desbordes ni de imágenes decodificadas. Una pasada puede ser "verde" con errores de consola, assets 404 o maquetación rota. | Estático (búsqueda sin coincidencias) | Registrar eventos del navegador en cada paso y fallar/marcar anomalías; añadir chequeos de scroll global, imágenes rotas y axe por pantalla. |
| D2 | Alta | **Aserciones débiles.** `assert_visible` usa `isVisible()`, que no espera ni reintenta (carrera). Solo comprueba presencia: no valida el valor de `record_count`, el contador de fraudes, los colores de canal, la burbuja única, la revelación carácter a carácter ni el tipo de final. `find_expandable_node` traga errores con `catch { continue }`. | Estático | Usar `expect(...).toBeVisible()` con auto-espera; añadir acciones `assert_text`, `assert_count`, `assert_attribute`; reportar los saltos como `SKIPPED` y no como `passed`. |
| D3 | Alta | **Política de fallos y salida.** El primer fallo detiene toda la ejecución multi-caso (en la matriz de 13, un fallo en el caso 1 deja 12 sin probar). No hay resultado por caso, ni resumen final, ni código de salida, ni modo no interactivo (el proceso no termina al completar). No sirve en CI ni para un agente que itere. | Estático | Continuar al siguiente caso tras un fallo (aislando sesión), emitir `results.json` con estado por caso y salir con código ≠ 0 si hay fallos; modo `--run-to-completion`. |
| D4 | Media | Un único camino feliz por caso, con datos fijos: `MARK FRAUD T1-P-BUSTER`, nodo `A-CROWN-2100` (con un campo `graphNodeIndex: 162` sin uso), marca el "primer nodo visible" y no el culpable real. Nunca provoca ni verifica los finales. La semilla solo afecta a los retardos, no a las decisiones: el determinismo es de tiempos. | Estático | Escenarios declarativos por caso y por final (en `player-engine/scenarios/`), con culpable/evidencia tomados del paquete de pruebas, no del código del motor. |
| D5 | Media | **Condición de carrera** en `reset()`: llama a `pause()` pero no espera al paso en curso; `runStep` incrementa `index` al terminar, tras el reinicio, y deja el índice desfasado. `configureMedia` reinicia el navegador y crea un perfil temporal (`mkdtempSync`) que nunca se borra. | Inferido del código | Esperar al paso en curso (o cancelarlo) antes de reiniciar; borrar el perfil temporal al cerrar. |
| D6 | Media | **Seguridad local.** El panel (`127.0.0.1:8787`) no valida `Origin`/`Host` ni usa token, y parsea el cuerpo como JSON sea cual sea el `Content-Type`. Una página abierta en el navegador del usuario puede enviar `POST /control/command` como petición "simple" (sin preflight) y mandar `open`/`type` al Chrome del motor. El impacto queda limitado al perfil aislado del motor, pero existe. | Estático | Exigir cabecera/token propio, validar `Host`/`Origin`, exigir `Content-Type: application/json`. |
| D7 | Baja | Cada evento difunde el snapshot con hasta 500 eventos (crecimiento cuadrático en una matriz de 13 casos). El HTML/CSS del panel está incrustado como cadenas en el `.mjs` (≈100 líneas), difícil de mantener y de probar. | Estático | Enviar deltas; extraer el panel a archivos estáticos. |
| D8 | Media | **El motor no tiene tests.** Nada comprueba que `cases.json` coincida con el catálogo en vivo, que cada acción de un escenario exista, ni que los escenarios sean válidos. Riesgo de deriva silenciosa. | Estático | `node --test` sobre el motor: validación de `cases.json` contra `/api/v1`, de acciones soportadas y de escenarios. |
| D9 | Baja | Cada arranque crea carpeta de media y JSONL aunque no se ejecute nada: 1,2 GB acumulados sin retención. | Medido | Crear al primer uso; `--keep-last N`; comprimir/borrar vídeos de ejecuciones verdes. |

## 6. Deriva documental

- `README.md` (línea 71) cita "pruebas de qualification de Playwright", cuyos specs, configs y scripts npm se han eliminado en el árbol de trabajo.
- Las cifras de los artículos y el README (85 pruebas de frontend, 48 E2E, 3396 Python) ya no coinciden con lo medido (94 en Vitest; Python 3409 + 5 skipped + 1 failed + 1 error). Las cifras deberían salir de un recibo generado, no de texto escrito a mano.

## 7. Qué está bien (conservar)

- Corpus de Genie de 2.994 prompts: declarativo y rápido; marcadores y `--strict-config/--strict-markers` activos.
- Chequeo `markdown` del test de gobernanza: **ha detectado una regresión real** (A2).
- E2E con axe en pantallas clave, E2E de rutas malformadas/recarga, y el Test Center con registro JSONL, capturas y vídeo.
- Tipado limpio (`tsc`) y pruebas de contratos de API/persistencia sólidas en Python.

## 8. Plan de acción priorizado

1. **Desbloquear la puerta** (A1, A2): arreglar el test de iteration_06 y el enlace roto; cerrar la migración del manifiesto de medios v2→v3.
2. **Crear CI real** (A3) con pytest completo, tsc, vitest, validadores y E2E; corregir la etapa `unit` del JSON.
3. **Hacer que el Test Center detecte y reporte** (D1–D3): errores de consola/red, aserciones con auto-espera, continuar tras fallo, `results.json` y código de salida.
4. **Cerrar huecos de cobertura** (B1, B2, C1, D8): envío obligatorio, tres finales por UI, tests de páginas, tests del propio motor.
5. **Rapidez y orden** (A4–A6): cachear la validación de packages, paralelizar Vitest, fijar plugins y orden.
6. **Higiene** (A7–A10, B4–B9, D4–D9, sección 6).

Antes de dar por buena cualquier corrección, repetir la pasada completa, porque el árbol de trabajo seguía cambiando durante este análisis.
