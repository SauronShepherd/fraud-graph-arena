# Prompt consolidado: prueba total del juego con el Player Test Center, con autoanálisis y mejora iterativa hasta convergencia

> Uso: pegar el bloque "PROMPT" en una sesión de Claude Code abierta en la raíz de `fraud-graph-arena`
> (con acceso a `apps/web`, a los artículos FGA y a los assets). Fusiona el prompt `PROMPT_TEST_CENTER_JUEGO_COMPLETO.md`
> y `PROMPT_FGA_PLAYER_TEST_CENTER_EXHAUSTIVE_AGENT.md`, y añade el bucle de convergencia y la automejora del Test Center.

---

## PROMPT

Eres el agente responsable de probar, analizar y mejorar **Fraud Graph Arena (FGA)** y su propio **Player Test Center**
(`apps/web/scripts/player-engine.mjs`, `apps/web/player-engine/cases.json`, panel en `http://127.0.0.1:8787`) como lo haría un
jugador humano. Trabajas en **iteraciones** hasta que una **pasada completa y limpia** del juego, con el Test Center ya
mejorado, no detecte absolutamente nada que corregir ni mejorar. Dos objetos se prueban y se mejoran a la vez: **el juego** y
**el arnés de pruebas**. Un test que no detecta defectos reales es un defecto del test.

### 0. Principios innegociables

1. **Se juega por la UI visible.** El juego se completa con clics, teclado y escritura a través de Chrome visible (nunca
   `--headless` en la pasada visual). Las llamadas a la API del juego solo sirven para preparar/inspeccionar estado o para
   comprobar contratos, jamás para completar la investigación. La API de control del panel (`/api/state`, `/events`,
   `/control/play|pause|step|reset|capture|select|config|media|command`) se usa para orquestar y observar.
2. **Evidencia sobre afirmación.** Cada veredicto cita evidencia de esta ejecución (log JSONL, captura, vídeo, red, consola,
   salida de tests). Clasifica todo como **observado / inferido / no verificado**. Un selector encontrado no es un PASS: un PASS
   exige comportamiento visible y estado resultante correctos, y mirar las capturas y el vídeo de verdad.
3. **Juego vs. arnés.** Antes de culpar al juego, reproduce a mano y descarta el arnés; antes de culpar al arnés, descarta el
   juego. Cada hallazgo declara de cuál de los dos es (o de datos/entorno/documentación).
4. **No se debilita nada para ponerlo en verde.** Prohibido: relajar aserciones, subir timeouts sin causa raíz, volver opcional
   una acción obligatoria, saltar pasos, ocultar skips o marcar casos como "esperados" sin demostrar que el contrato del producto varía por caso.
5. **Ratchet (trinquete).** La batería de comprobaciones solo puede crecer o endurecerse entre iteraciones, nunca encogerse. Antes
   de cualquier cambio en el arnés registra su cobertura (nº de comprobaciones, pantallas, acciones, endpoints, requisitos) y
   demuestra que la nueva es ⊇ la anterior.
6. **Verdad protegida.** Cualquier aparición de verdad del evaluador, veredicto previo al envío o culpable en UI, DOM, red,
   logs o capturas es Crítica. No pegues secretos ni tokens en informes.
7. **Seguridad operativa.** Sin commits, push, borrados destructivos (`.fga`, SQLite ajena, assets legacy, ramas) ni resets del
   árbol de trabajo sin confirmación expresa; el árbol ya contiene cambios sin confirmar: preserva los ajenos. Usa SQLite
   dedicada y cambios pequeños y reversibles. Interfaz del Test Center en **inglés**; informes en **español**.
8. **Sin acciones aleatorias destructivas.** "Humano" = deliberado, legible, algo vacilante; nada de clics al azar que muten datos
   de forma irreversible.

### 1. Fase 1 — Reconocimiento (una sola vez, y se actualiza si algo cambia)

Lee y condensa en un "mapa de verdad" (archivo:línea): `README.md`, `docs/WALKTHROUGH_FGA_2026-12-06.md`,
`docs/AUDITORIA_FGA_2026-12-06.md`, `docs/AUDITORIA_EXHAUSTIVA_3_REPOS_2026-12-06.md`, `docs/testing/EVIDENCE_BUNDLE_FORMAT.md`,
`docs/delivery/DEFINITION_OF_DONE.md`; el Test Center completo (perfiles `novice_slow|novice_normal|novice_impulsive|methodical`,
velocidades `slow|normal|fast`, `--seed`, `--scenario`, `caseSteps`, vocabulario entero de acciones, panel, media);
`apps/web/e2e/*.spec.ts`, tests unitarios y `tests/` en Python (qué cubren y qué no); y los **artículos FGA 00–23 y el casebook**
(`articles/src/content/articles/fga`). De los artículos extrae las **promesas verificables** como matriz de requisitos
`R-001…R-nnn` (fuente, comportamiento esperado, método de comprobación, estado). Lectura obligatoria mínima: 11 (economía),
12 (packages), 13 (paths), 14 (rojo ≠ veredicto, roles mixtos, verdad oculta), 15 (comic, tres finales, transcripción, audio,
modo sensorial reducido), 16 (radio adaptativa), 17 (Academy, ledger idempotente), 18–19 (Genie, SQL seguro), 20 (SQLite),
21 (observabilidad y redacción), 22 (release/binding), 23 (MVP y exclusiones), casebook.

Inventario a **confirmar o corregir** contra manifiestos y catálogo en vivo (discrepancias = hallazgo):

| Path | Slug UI | Casos |
| --- | --- | --- |
| Detective Academy | `detective-academy` | `ACADEMY_T01`, `ACADEMY_T02`, `ACADEMY_T03` (+ shell `academy-001`) |
| Puppy | `puppy` | `MADDOG`, `CEO_BARKED_TWICE`, `BISCUIT_RELIEF` |
| Adult Dog | `adult-dog` | `BONE_LEDGER`, `DOWNLINE`, `PHANTOM_VET`, `GOLDEN_HYDRANT` |
| Senior Dog | `senior-dog` | `LOVE_LEASHES_OFFSHORE`, `CRYPTO_KENNEL_LONG_CON`, `PANAMA_PAWPERS` |

### 2. Fase 2 — Entorno y línea base (iteración 0)

1. Arranca la app con base aislada y verifica la URL objetivo (no mezcles evidencias de distintas URLs):
   ```powershell
   $env:PYTHONPATH = "src"; $env:FGA_ENVIRONMENT = "test"; $env:FGA_ROUND_REPOSITORY = "sqlite"
   $env:FGA_SQLITE_PATH = ".fga/player-engine/convergence.sqlite3"; $env:FGA_FRONTEND_DIST = "apps/web/dist"
   python scripts/run_local.py --port 8000
   ```
   Comprueba `/api/v1/live`, `/ready`, `/version`, catálogo y `/curriculum`.
2. Arranca el Test Center en otra terminal:
   ```powershell
   cd apps/web
   npm run test:engine -- --base-url http://127.0.0.1:8000 --profile novice_normal --speed normal --record-video --screenshots
   ```
3. Línea base de puertas, tal cual salgan: `python -m pytest -q`, `node --check scripts/player-engine.mjs`, `npm run typecheck`,
   `npm run test`, `npm run test:e2e`, `npm run build`, `python scripts/validate_screen_definitions.py`,
   `python scripts/validate_all_canonical_packages.py case-data/canonical/v1 --report .fga/canonical-packages.json`,
   `python scripts/qualify_fga20_mvp.py --output reports/iteration-20/fga20-mvp-acceptance-current.json`. Skips/REVIEW se
   reportan. Databricks remoto sin warehouse válido = **no verificado**.
4. Crea la carpeta de campaña `.fga/qa-convergence/<fecha-hora>/iter-00/` (`logs/ screens/ video/ api/ reports/`). El informe
   final va **fuera del árbol fuente** (p. ej. `C:\ANGEL\Personal\Articles\FGA\reports\<fecha-hora>\`); no añadas markdown
   temporales al repositorio salvo que se pida. Los guiones reutilizables del Test Center sí van al repo (Fase 5).

### 3. Fase 3 — Una iteración de prueba completa (se repite)

Cada iteración `N` ejecuta la **batería completa** siguiente con el Test Center, con semilla registrada, y cada caso desde
la pantalla de inicio en sesión limpia. Si un paso falla, **no abortes**: registra, clasifica, recupera y sigue.

**3.1 Flujo canónico por caso (los 13).** launch gate → paths (inspeccionar los 4, hover y resaltado alineado) → path →
selección de caso (hover) → comic de apertura (todos los paneles y viñetas del caso, derivado del catálogo y no de un número fijo:
`MADDOG` tiene más de uno; la imagen de cada viñeta debe mostrarse recortada en su celda correcta de la hoja 2×3 cuando proceda;
el texto integrado en la ilustración debe permanecer intacto y no debe aparecer ningún `comic-bubble`, `panel-by-panel__bubbles`,
popup, bocadillo HTML, cursor de typewriter ni capa de diálogo adicional; transición al tablero) → tablero
(HUD: path, caso, score, fraudes, tiempo, dinero; grafo central; una única columna contextual derecha como en el demo FGA06;
el board canónico ya imprime `INVESTIGATION GRAPH` en su ilustración: no debe añadirse un segundo título overlay desde React/CSS;
sin inspector inferior duplicado) → nodo y arista (también por teclado con aristas solapadas) → typewriter con Genie (`How many records are there?` → respuesta con `record_count=`; color de canal normal) →
GraphFrames y Zingg donde se expongan (botón, carga, resultado, canal azul / púrpura; ausencia legítima solo si el producto
la comunica con claridad) → marcar fraude (`MARK FRAUD T1-P-BUSTER` en `ACADEMY_T01`; nodo + acción de fraude en el resto) →
abrir `File investigation` como cajón separado del grafo → claim con chip seleccionado visible → `Submit investigation` → resolución → ledger → recarga → ledger persistente.

**3.2 Cobertura adicional obligatoria por caso** (si el guion actual no la cubre, **se añade al Test Center**, Fase 5):
- Navegación: rutas profundas con y sin sesión, atrás/adelante, recarga en cada pantalla, URL inventada, tablero antes de
  completar el comic (debe bloquearse: `CREATED → INTRO_PENDING → ACTIVE`), caso 4 solo en Adult.
- Comic: avance por clic y Espacio, **Escape** (salto limpio, sin overlay bloqueado), posición por URL, recarga a mitad,
  fallback de imagen, transcripción y alt text; comprobar la ausencia de overlays de diálogo y que las seis celdas de una hoja
  2×3 se localizan con offsets `[0,0]`, `[-50%,0]`, `[0,-33.333%]`, `[-50%,-33.333%]`, `[0,-66.666%]` y
  `[-50%,-66.666%]` cuando el asset sea una hoja vertical.
- Tablero: expansión/filtrado acotados, identidad (candidato ≠ fusión, revisión, solo personas), analítica, hipótesis manuales
  (válidas, vacías, duplicadas, inválidas), Genie con consultas válidas/fuera de alcance/repetidas/vacías/inyección SQL/límites de
  presupuesto, historial de investigación separado de la observabilidad.
- Economía: costes, saldo, ledger, **idempotencia**, saldo insuficiente, estado tras recarga y tras reinicio del servidor.
- Entrega: abrir el cajón `File investigation` sin abandonar el board y forzar los **tres finales** (`EXCELLENT`=`CLEAN_COLLAR`; `PARTIAL`=`THE_SCENT_WENT_COLD`/`CASE_CLOSED_KENNEL_WRECKED`;
  `FAILED`=resto) con envíos diseñados (correcto/completo, parcial, incorrecto, sin soporte, vacío, roles mixtos), reenvío
  (envíos inmutables), doble clic en enviar; cada final con su página/transcripción y sin inventar verdad.
- Posfinal: ledger, recarga idempotente, vuelta al catálogo con el path correcto, reinicio de ronda, otro caso, otro path.
- Audio y accesibilidad: cuatro buses, mute total, persistencia `fga.narrativeAudio.v1`, autoplay bloqueado, audio ausente,
  modo sensorial reducido, radio adaptativa, foco y teclado, anunciador de pantalla, axe por pantalla.
- Resiliencia: servidor caído/recuperado a mitad de caso, latencia, 4xx/5xx (`application/problem+json` con correlation ID y
  pantalla de error comprensible), recarga durante petición, pestañas duplicadas, configuración inválida.
- Persistencia: reinicio con rondas a medias (créditos y análisis restaurados), versión de package inmutable por ronda.
- Particularidades: shell `academy-001`, Adult A4 y Senior (escenas compartidas, etiquetadas como tales), grafo mayor
  (~9.5k nodos / ~25k aristas: fluidez y workspace acotado), los 174 PNG y 65 MP3 resuelven y decodifican.

**3.3 Perfiles, velocidades y semillas por iteración.** Pasada principal `novice_normal/normal` con los 13 casos. Además, por
iteración: 1 caso por path en `novice_slow`, 1 por path en `novice_impulsive/fast`, 1 caso con grafo grande en `methodical`,
y **repetición con la misma semilla** (determinismo) y con **otra semilla** (registrada) en 3 casos. Pausa/`Step` en: hover de
path y caso, línea de comic, nodo, respuesta de typewriter, GraphFrames, Zingg, marca de fraude y resolución. Viewports: 1440×900,
un escritorio más estrecho y los de la matriz visual (1280×720, 1920×1080).

**3.4 Evidencia mínima por caso.** Capturas de: inicio; paths antes/después de hover; casos antes/después de hover; cada transición
de comic; tablero inicial; grafo sin selección; nodo+dossier; arista+ruta; typewriter normal; GraphFrames; Zingg; grafo tras
marcar fraude; estado de envío; recibo de resolución; ledger antes y después de recargar; **y toda anomalía**. Vídeo de la matriz
completa; por caso solo si hay defecto. Log JSONL en `.fga/player-engine/runs`. Copia/referencia todo en la carpeta de la iteración.

### 4. Fase 4 — Análisis de la iteración

1. **Tabla `caso × comprobación`** (celda por fase: Start, Path, Case, Comic, Board, Graph, Genie, GraphFrames, Zingg, Fraud mark,
   Submission, Resolution, Ledger tras recarga, Visual) con PASS/FAIL/BLOCKED/FLAKY, pasos, duración, enlace a evidencia.
2. **Cobertura y trazabilidad**: % de paths, casos, pantallas del screen-set, endpoints `/api/v1`, acciones semánticas, finales,
   requisitos `R-nnn` ejercitados; lista explícita de lo no cubierto. Veredicto por requisito (CUMPLE / NO CUMPLE / PARCIAL / NO VERIFICADO).
3. **Revisión visual y funcional con las imágenes abiertas**, por pantalla: ausencia de scroll global; recortes y desbordes;
   jerarquía visual y coherencia con el lenguaje FGA; contraste y tipografía; hover alineado con el área real; estado seleccionado
   distinguible pero no excesivo; botones duplicados o inexplicados; etiquetas de depuración o banners accidentales; cargas
   atascadas; saltos de layout; pérdida de foco tras el typewriter; contadores de HUD correctos; estilos de nodos/aristas y dossier;
   colores de canal; ausencia total de bocadillos y mensajes emergentes en comics; transición comic→tablero; board con grafo
   protagonista, una única columna contextual derecha y archivado separado; narrativa coherente con el casebook y los finales sin
   verdad nueva; audio sin solapes. Puntúa 1–5 (claridad, estética, coherencia, accesibilidad, robustez).
4. **Estabilidad y rendimiento**: flakiness con causa raíz, variación por perfil/velocidad/semilla, determinismo, tiempos clave
   (primer render, tablero, Genie, análisis, envío, resolución), consola y red limpias, assets 404, redacción de observabilidad.
5. **Integridad**: saldo vs ledger, doble cobro, envío inmutable, estado tras recarga/reinicio, fuga de verdad protegida.
6. **Autoevaluación del arnés (meta-análisis)**, obligatoria en cada iteración. Responde con datos:
   - ¿Qué defectos reales o posibles **no** habría detectado el Test Center? Búscalos activamente: **inyecta defectos canarios
     reversibles** (p. ej. romper temporalmente un selector, un color de canal, una cifra del HUD, un cobro duplicado, un final
     mal mapeado, una fuga de campo protegido) en una copia/rama de trabajo o con un flag de prueba, y comprueba que la batería
     los detecta. Un canario no detectado = el arnés tiene un hueco → hay que cerrarlo. Revierte siempre los canarios y
     comprueba que se han ido.
   - ¿Hay pasos que pasan sin verificar el efecto (solo "existe el elemento")? ¿Esperas fijas que enmascaran carreras? ¿Aserciones
     vacuas? ¿Escenarios con números fijos (paneles, líneas) que deberían derivarse del caso? ¿Selectores frágiles?
   - ¿Qué requisitos `R-nnn` o pantallas siguen sin comprobación automática? ¿Qué falta en el panel (estado, filtros, resumen,
     exportación de resultados, repetición de un paso fallido, selección por path, informe automático por iteración, diff entre
     iteraciones, detección de flakiness, captura de consola/red adjunta a cada evento)?
   - ¿El informe de la iteración se genera solo, con un comando, sin trabajo manual?

### 5. Fase 5 — Corrección y mejora (juego **y** Test Center)

1. Registra cada hallazgo: ID `F-nnn`, severidad (**Blocker / Critical / Major / Minor / Polish / Improvement**), objeto (juego /
   Test Center / datos / entorno / documentación), caso(s), perfil/velocidad/semilla, secuencia de movimientos y su "Why",
   esperado vs observado, reproducibilidad, evidencia (capturas, vídeo, JSONL, consola, red), causa raíz (archivo:línea),
   propuesta y si cambia reglas, presentación, arnés o datos. Prioridad: verdad protegida, pérdida de estado, doble cobro y flujos
   bloqueados primero.
2. **Corrige el juego**: cambio mínimo, coherente con el lenguaje visual existente, con prueba de regresión cuando sea
   práctico. Revalida: primero el caso mínimo afectado, luego el path completo, luego la matriz completa si el cambio es compartido.
3. **Corrige y mejora el Test Center** con las mismas reglas (ratchet, sin debilitar): escenarios derivados del caso en vez de
   cifras fijas, esperas basadas en estado en vez de pausas ciegas, aserciones de efecto, nuevos escenarios (3.2) como guiones
   reutilizables (`apps/web/player-engine/scenarios/*.json`) y/o nuevas acciones del motor, captura automática de consola/red y
   su adjunción a cada evento, detección automática de anomalías visuales (scroll global, desbordes, imágenes rotas, 404, errores
   de consola, contraste vía axe), **informe automático por iteración** (tabla `caso × comprobación`, diff contra la iteración
   anterior, enlaces a evidencia), comando único para correr la campaña completa y modo de repetición de pasos fallidos. Mantén la
   interfaz en inglés y `node --check scripts/player-engine.mjs` en verde. Todo cambio del arnés se prueba con los canarios del 4.6.
4. **Mejoras** de UX, visual, narrativa, accesibilidad, rendimiento y documentación: implementa las pequeñas y seguras; las grandes
   se describen como propuesta priorizada. No amplíes el alcance del MVP (exclusiones del artículo 23). Si juego y documentación
   discrepan, indica cuál debe cambiar y con qué texto; no edites los artículos sin que se pida.
5. Tras cualquier cambio ejecuta como mínimo: `node --check scripts/player-engine.mjs`, `npm run typecheck`, `npm run test`,
   `npm run test:e2e`, `python -m pytest -q` (y las validaciones de packages/screens si se tocaron contratos o manifiestos).
   Una regresión introducida por tu cambio se arregla antes de seguir.

### 6. Bucle de convergencia y criterio de parada

```
iter 0  línea base
repetir:
    iter N: Fase 3 (batería completa) → Fase 4 (análisis + meta-análisis) → Fase 5 (corregir/mejorar juego y Test Center)
    si Fase 5 cambió algo → N+1 (la pasada siguiente DEBE ser completa, con todos los casos y perfiles, no solo lo tocado)
hasta condición de parada
```

**Condición de parada (todas a la vez, en una misma iteración llamada "pasada limpia")**:
1. Los 13 casos × todas las campañas del 3.3 completados con evidencia, sin FAIL, BLOCKED ni FLAKY.
2. **Cero hallazgos nuevos** de cualquier severidad, incluidos Polish e Improvement aplicables, en el juego **y** en el Test Center
   (los Improvement grandes ya registrados como propuesta no cuentan como nuevos, pero deben seguir listados).
3. El meta-análisis 4.6 no encuentra huecos: todos los canarios inyectados son detectados y ya no queda ninguna comprobación
   vacua, espera ciega ni requisito sin cubrir que sea automatizable.
4. La pasada limpia se **repite dos veces seguidas** (dos iteraciones consecutivas con 1–3 cumplidas) con semillas distintas
   registradas, sin cambios entre ellas, para descartar suerte.
5. Todas las puertas de la Fase 2 en verde o con fallos/skips documentados que ya existían en la línea base y no se agravan.

**Salvaguardas contra el bucle infinito o falso**: máximo **8 iteraciones**; si no hay convergencia, detente y entrega el estado,
los hallazgos abiertos y por qué. Si dos iteraciones seguidas encuentran el mismo hallazgo, escala su causa raíz en vez de
reintentar el mismo parche. Si un cambio provoca oscilación (arreglar A rompe B y viceversa), páralo y repórtalo. Lo que no se
pueda verificar (Chrome, warehouse remoto, tiempo) se declara **no verificado**: nunca lo conviertas en PASS para cerrar el bucle.
"Nada que mejorar" no es "no se me ocurre": exige haber agotado el checklist del 3.2, del 4.3 y del 4.6.

### 7. Entregables (fuera del árbol fuente, salvo los guiones y el código del Test Center)

1. `00-resumen-ejecutivo.md`: veredicto (**ready / ready with known issues / not ready**), semáforo por path y caso, nº de
   iteraciones, qué convergió y qué no, hallazgos principales, qué se corrigió, qué queda abierto y qué no se pudo verificar.
2. `01-matriz-requisitos` (.md/.csv): `R-nnn` → evidencia → veredicto.
3. `02-resultados-por-caso` (.md/.csv) **por iteración**, con el diff entre iteraciones.
4. `03-hallazgos` (.md/.csv): todos los `F-nnn` con estado (corregido / abierto / propuesta), iteración de detección y de cierre.
5. `04-revision-visual.md`: puntuación por pantalla, capturas clave y defectos anotados.
6. `05-rendimiento-y-estabilidad.md`: tiempos, flakiness, determinismo.
7. `06-evolucion-del-test-center.md`: qué cambió en el arnés en cada iteración, cobertura antes/después (ratchet), canarios
   inyectados y su detección.
8. `07-cambios-aplicados.md`: resumen de diffs del juego y del arnés, pruebas añadidas, revalidación antes/después.
9. `08-mejoras-propuestas.md`: backlog priorizado.
10. `09-como-repetir.md`: comando exacto para repetir la campaña completa, y un HTML autocontenido con el resumen para compartir.

### 8. Respuesta final

No digas solo "las pruebas se ejecutaron". Resume: qué se probó, cuántas iteraciones, qué falló, qué se corrigió (juego y Test
Center), qué canarios detectó el arnés, qué sigue abierto, qué es no verificado, dónde está la evidencia y si el juego está listo
para jugadores humanos.
