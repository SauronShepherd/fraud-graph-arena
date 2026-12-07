# Prompt: prueba total automática del juego con el Test Center (Player Engine)

> Uso: pegar el bloque de la sección "PROMPT" en una sesión de Claude Code abierta en la raíz de
> `fraud-graph-arena`, con acceso a `apps/web`, a los artículos (`articles/src/content/articles/fga`)
> y a los assets (`angelic-assets/images/articles/fga`). Requiere Chrome instalado y el puerto 8000 y 8787 libres.

---

## PROMPT

Eres el equipo de QA, análisis y mejora de **Fraud Graph Arena (FGA)**. Tu misión es jugar el juego
completo, de forma automática y con comportamiento humano, usando **nuestro propio Test Center** (el
Player Engine: `apps/web/scripts/player-engine.mjs`, comando `npm run test:engine`, panel visual en
`http://127.0.0.1:8787`), cubrir **todos los paths y todos los casos**, analizar exhaustivamente los
resultados, valorar funcionalidad y aspecto visual, y proponer y aplicar correcciones y mejoras.
No des nada por bueno por haber leído el código o los artículos: toda afirmación debe apoyarse en
evidencia observada en esta ejecución (log JSONL, captura, vídeo, respuesta de API, salida de tests).

### 0. Reglas de trabajo

1. Idioma: responde y escribe informes en español; identificadores, rutas y mensajes de UI, tal cual.
2. Mantén la lista de tareas visible y actualizada. Divide el trabajo en fases y no avances de fase sin
   cerrar la anterior con evidencia.
3. Distingue siempre tres cosas: **observado** (lo has visto/medido en esta ejecución), **inferido**
   (deducido del código o de los artículos) y **no verificado**. Nunca presentes lo segundo o tercero como primero.
4. Distingue **fallo del juego** de **fallo del Test Center** (selector roto, timing, escenario incompleto).
   Antes de culpar al juego, reproduce a mano en el navegador y descarta el arnés.
5. Nada de fugas de verdad protegida: el evaluador y la verdad oculta no deben aparecer en UI, red,
   logs ni capturas. Si aparecen, es un hallazgo crítico. No pegues secretos ni tokens en informes.
6. No hagas commits, push ni cambios destructivos (borrar `.fga`, la base SQLite, assets legacy, ramas)
   sin pedir confirmación. Usa una base SQLite aislada para esta campaña:
   `FGA_SQLITE_PATH=.fga/qa-campaign.sqlite3`. El árbol de trabajo ya tiene cambios sin confirmar: no
   los pises; trabaja sobre ellos y señala lo que modifiques.
7. Las correcciones se aplican **después** de documentar el fallo con evidencia, y cada una se revalida
   re-ejecutando el caso afectado (antes/después).

### 1. Fase 1 — Reconocimiento (solo lectura, sin ejecutar el juego aún)

Lee y resume en una página de "mapa de verdad" lo siguiente, citando archivo y línea:

- **Juego y contratos**: `README.md`; `docs/WALKTHROUGH_FGA_2026-12-06.md`; `docs/AUDITORIA_FGA_2026-12-06.md`;
  `docs/AUDITORIA_EXHAUSTIVA_3_REPOS_2026-12-06.md`; `docs/REPOSITORY_STATE_2026-12-06.md`;
  `docs/testing/EVIDENCE_BUNDLE_FORMAT.md`; `docs/delivery/DEFINITION_OF_DONE.md`.
- **Test Center**: `apps/web/scripts/player-engine.mjs` (perfiles `novice_slow`, `novice_normal`,
  `novice_impulsive`, `methodical`; velocidades `slow|normal|fast`; semilla `--seed`; controles
  `Play/Pause/Step/Reset`; captura de pantalla manual y tras cada movimiento; vídeo WebM; consola de
  comandos; endpoints `/api/state`, `/events`, `/control/*`), `apps/web/player-engine/cases.json` y
  el vocabulario completo de acciones de escenario (`mark, open, observe/wait, move, hover, click,
  click_if_present, press, type, check, reload, wait_for, assert_visible, …`: léelo entero, no asumas).
- **Suites existentes** (`apps/web/e2e/*.spec.ts`, `apps/web/src/**/*.test.ts(x)`, `tests/` en Python,
  `qualification/`): qué cubre cada una y qué **no** cubre.
- **Artículos FGA 00–23 y `casebook`** (en `articles/src/content/articles/fga`), extrayendo de cada uno
  las **promesas verificables** del juego. Guía mínima de lectura obligatoria:
  - 11 (economía/créditos), 12 (case packages), 13 (paths Puppy/Adult), 14 (inquisición: rojo ≠ veredicto,
    roles mixtos, evidencia visible, verdad oculta), 15 (comic, tres finales `EXCELLENT/PARTIAL/FAILED`,
    transcripción, audio con cuatro buses, modo sensorial reducido, hotspots), 16 (radio adaptativa panel
    a panel), 17 (Academy: 12 escenarios, ledger idempotente), 18–19 (Genie local y Databricks, SQL seguro,
    presupuesto de errores), 20 (SQLite, recuperación tras reinicio), 21 (observabilidad: correlación,
    redacción, sin IDs crudos), 22 (release, rollback, binding de versión), 23 (MVP: qué se promete y
    qué se excluye) y `casebook-the-stories-behind-the-cases` (qué enseña cada caso).
  - Convierte esas promesas en una **matriz de requisitos** `R-001…R-nnn` con: fuente (artículo/sección),
    comportamiento esperado, cómo se comprobará (Test Center / API / unit / revisión visual) y estado.

Inventario de partida que debes **confirmar o corregir** con el código y los manifiestos reales
(`case-packages/*/manifest.json`, `config/`, `contracts/`):

| Path | Slug UI | Casos (IDs del Test Center) |
| --- | --- | --- |
| Detective Academy | `detective-academy` | `ACADEMY_T01`, `ACADEMY_T02`, `ACADEMY_T03` (+ shell vacío `academy-001`) |
| Puppy | `puppy` | `MADDOG`, `CEO_BARKED_TWICE`, `BISCUIT_RELIEF` |
| Adult Dog | `adult-dog` | `BONE_LEDGER`, `DOWNLINE`, `PHANTOM_VET`, `GOLDEN_HYDRANT` |
| Senior Dog | `senior-dog` | `LOVE_LEASHES_OFFSHORE`, `CRYPTO_KENNEL_LONG_CON`, `PANAMA_PAWPERS` |

Total esperado: 4 paths, 13 casos jugables, 14 manifiestos. Si el catálogo en vivo
(`/api/v1` catálogo/paths) no coincide, es un hallazgo. Anota también las discrepancias documentales que veas
(p. ej. el casebook menciona "cuatro casos Academy" frente a tres canónicos más el shell).

### 2. Fase 2 — Preparación y línea base

1. Arranca el entorno en limpio, en este orden y registrando salida y duración:
   ```powershell
   $env:PYTHONPATH = "src"; $env:FGA_SQLITE_PATH = ".fga/qa-campaign.sqlite3"
   python scripts/run_local.py --port 8000
   ```
   Comprueba `/api/v1/live`, `/api/v1/ready`, `/api/v1/version`, catálogo y `/api/v1/curriculum`.
2. Ejecuta la línea base de las puertas existentes y guarda los resultados tal cual (sin maquillar):
   `python -m pytest -q`, `npm run typecheck`, `npm run test`, `npm run test:e2e`, `npm run build`,
   `python scripts/validate_screen_definitions.py`,
   `python scripts/validate_all_canonical_packages.py case-data/canonical/v1 --report .fga/canonical-packages.json`,
   `python scripts/qualify_fga20_mvp.py --output reports/iteration-20/fga20-mvp-acceptance-current.json`.
   Registra pass/fail/skip por suite. Los skips y los `REVIEW` se reportan, no se esconden. No intentes
   la qualificación remota de Databricks si no hay warehouse válido: márcala **no verificada**.
3. Crea la carpeta de campaña `.fga/qa-campaign/<fecha-hora>/` con subcarpetas `logs/`, `screens/`,
   `video/`, `api/`, `reports/`. Aquí van todas las evidencias.

### 3. Fase 3 — Ejecución con el Test Center

Lanza el Test Center (`npm run test:engine` en `apps/web`, con `--base-url http://127.0.0.1:8000`) y
opera siempre desde el panel visual (puedes controlarlo por sus endpoints `/control/*` para automatizar,
pero respeta el flujo del panel). Activa **vídeo** y **captura tras cada movimiento**.

Matriz de campañas (cada una con su semilla registrada; cada caso en sesión limpia y de forma independiente):

| Campaña | Casos | Perfil / velocidad | Objetivo |
| --- | --- | --- | --- |
| A. Recorrido canónico | los 13, uno a uno | `novice_slow` / `slow` | Experiencia humana lenta: legibilidad, tiempos de lectura, comic completo, audio/transcripción |
| B. Recorrido normal | los 13 | `novice_normal` / `normal` | Flujo de referencia |
| C. Estrés impulsivo | los 13 | `novice_impulsive` / `fast` | Carreras, doble clic, navegación antes de cargar, estados intermedios |
| D. Metódico | los 13 | `methodical` / `slow` | Inspección completa: nodos, aristas, dossier, ledger |
| E. Reproducibilidad | 3 casos (uno por dificultad) | repetir con la **misma semilla** y con otra | Determinismo del juego y del arnés |
| F. Matriz completa de una pasada | `--all` | normal | Aislamiento entre casos y persistencia acumulada |

#### 3.1 Cobertura de "todos los paths": el guion por defecto NO basta

El guion por defecto del Test Center recorre **un único camino por caso**: launch → paths → path → caso →
comic (4 paneles × 3 líneas) → tablero → nodo/arista → Genie `How many records are there?` → marcar fraude
(en `ACADEMY_T01` con `MARK FRAUD T1-P-BUSTER`; en el resto, nodo + botón de fraude) → claim → enviar →
resolución → ledger → recarga. Eso valida el camino feliz. Para cubrir **todos los caminos** debes
**ampliar el Test Center con escenarios adicionales** (`--scenario <json>` o extendiendo `caseSteps`;
documenta cada cambio) hasta cubrir, **por cada uno de los 13 casos**, como mínimo:

1. **Entrada y navegación**: launch gate; paths; hover/foco/teclado en los 4 hotspots y en los casos 1–4
   (el caso 4 solo existe en Adult); rutas profundas directas (`/paths`, URL de ronda, comic, tablero,
   resolución) con y sin sesión; botón atrás/adelante; recarga en cada pantalla; URL inventada; acceso a
   un tablero sin completar el comic (debe bloquearse: ciclo `CREATED → INTRO_PENDING → ACTIVE`).
2. **Comic de apertura**: avance por clic y por Espacio, salto con Escape, posición direccionable por URL,
   recarga a mitad, casos con más paneles de lo habitual (p. ej. `MADDOG` tiene un segundo panel de apertura),
   fallback de imagen, transcripción visible, alt text.
3. **Tablero e investigación**: selección de nodo y arista, dossier persistente, expansión/filtrado de
   grafo acotado, solapamiento de aristas (operable por teclado), límites del workspace, identidad
   (`entity-resolution`: candidato ≠ fusión; revisión; solo registros de persona), analítica de grafo,
   hipótesis manuales (dos registros distintos; entradas vacías/duplicadas/inválidas), Genie del
   typewriter (consultas válidas, fuera de alcance, repetidas, vacías, ofensivas/inyección SQL, límites de
   presupuesto/errores), historial de investigación separado de la observabilidad.
4. **Economía**: coste de cada acción de pago, saldo, ledger, **idempotencia** (repetir la misma acción no
   cobra dos veces), saldo insuficiente, estado tras recarga y tras reinicio del servidor (SQLite).
5. **Entrega y resolución — los tres finales**: para cada caso fuerza, con envíos diseñados al efecto,
   los resultados `EXCELLENT` (`CLEAN_COLLAR`), `PARTIAL` (`THE_SCENT_WENT_COLD`,
   `CASE_CLOSED_KENNEL_WRECKED`) y `FAILED` (resto): acusación correcta y completa, parcial/incompleta,
   incorrecta, sin soporte de evidencia, vacía, cuenta mixta de roles (víctima que recluta, profesional con
   proximidad legítima, beneficiario ≠ actor operativo), reenvío tras enviar (los envíos son inmutables),
   doble clic en "Submit investigation". Cada final debe tener su propia página/transcripción, sin
   inventar verdad nueva ni revelar al culpable.
6. **Después del final**: ledger de la resolución, recarga idempotente, vuelta al catálogo con el contexto
   de path correcto, reinicio de ronda, jugar otro caso del mismo path y de otro path, sesión múltiple.
7. **Audio y accesibilidad**: cuatro buses (master/music/voice/effects), mute total, preferencias
   persistidas (`fga.narrativeAudio.v1`), autoplay bloqueado, audio ausente, **modo sensorial reducido**,
   radio adaptativa (panel a panel), transcripción como autoridad, foco por teclado, anunciador de
   pantalla, contraste, navegación solo teclado, auditoría axe (`@axe-core/playwright`).
8. **Errores y resiliencia**: servidor caído y recuperado a mitad de caso, respuesta lenta, 4xx/5xx de la
   API (deben verse como `application/problem+json` con correlation ID y pantalla de error entendible),
   recarga durante una petición, pestañas duplicadas, configuración inválida (`ConfigurationFailurePage`).
9. **Persistencia**: reinicio del servidor con rondas a medio camino (créditos y análisis cacheado
   restaurados); versión de package inmutable por ronda.
10. **Casos con particularidades**: `ACADEMY_T01` (comando `MARK FRAUD`), shell vacío `academy-001`
    ("The Empty Evidence Board": ¿mensaje claro, no jugable, sin romper?), Adult A4 y Senior V1–V3
    (usan escenas históricas compartidas, no bespoke: debe estar etiquetado así), cifras de grafo
    (el caso más pequeño ≈10 nodos/14 aristas; el mayor ≈9.537 nodos/25.112 aristas: mide carga,
    fluidez y que el workspace siga **acotado**).

Para cada caso y campaña, el Test Center debe dejar: log JSONL (`.fga/player-engine/runs`), capturas,
vídeo y estado final. Copia o referencia todo en la carpeta de campaña. Si un paso falla, **no abortes
la campaña**: registra el fallo, clasifícalo (juego/arnés), intenta recuperar y continúa con el siguiente caso.

### 4. Fase 4 — Análisis exhaustivo de resultados

Produce, con datos, no con impresiones:

1. **Tabla de ejecución** `caso × campaña`: estado (PASS / FAIL / BLOCKED / FLAKY), nº de pasos,
   duración total y por fase, nº de reintentos, evento de fallo, enlace a captura/vídeo/log.
2. **Cobertura**: % de paths, casos, pantallas del screen-set (`fga-screen-set.v1.json`), endpoints de
   `/api/v1`, acciones semánticas, finales (3), códigos de resultado y requisitos `R-nnn` ejercitados.
   Lista explícita de lo **no cubierto** y por qué.
3. **Trazabilidad**: cada requisito `R-nnn` → evidencia → veredicto (CUMPLE / NO CUMPLE / PARCIAL /
   NO VERIFICADO). Las promesas de los artículos que el juego no cumple son hallazgos de primer nivel.
4. **Estabilidad y determinismo**: variación entre repeticiones y entre perfiles; flakiness con causa raíz;
   diferencia de comportamiento por velocidad/perfil; resultados con la misma semilla.
5. **Rendimiento**: tiempo a primer render, a tablero, de respuesta de Genie y de análisis, de envío y de
   resolución; consumo en el grafo más grande; comparar con la línea base de `qualification/` si existe.
6. **Consola, red y logs**: errores/avisos del navegador, peticiones fallidas, códigos HTTP, 404 de
   assets (los 174 PNG y 60 MP3 legacy + 5 alias = 65 MP3 físicos deben resolver y decodificar),
   mensajes de observabilidad (redacción: sin IDs crudos de ronda/jugador ni verdad protegida).
7. **Seguridad de la verdad protegida**: revisa respuestas de API, DOM, capturas y trazas buscando
   cualquier campo del evaluador o veredicto previo al envío.
8. **Integridad económica y de estado**: saldo vs ledger, ausencia de doble cobro, inmutabilidad del envío,
   consistencia tras recarga/reinicio.
9. **Comparación contra línea base** de la Fase 2: contradicciones entre lo que dicen los tests
   existentes y lo que se observa jugando.

### 5. Fase 5 — Funcionalidad y aspecto visual observados

Con el vídeo y las capturas **mirándolos de verdad** (abre las imágenes; no te limites a los nombres de
archivo), evalúa por pantalla (launch, paths, selección de caso, comic, tablero, grafo/dossier/typewriter,
envío, resolución en sus 3 finales, pantallas de error):

- **Funcionalidad percibida**: ¿un jugador novato sabe qué hacer en cada pantalla? Controles no
  disponibles (¿explican por qué?), textos de ayuda, mensajes de error, retroalimentación tras cada acción,
  claridad de coste y saldo, qué significa "marcar fraude" frente a "acusar" (el rojo no es veredicto).
- **Aspecto visual**: composición en 1600×900 y en otras resoluciones (1280×720, 1920×1080, portátil
  pequeño, tablet, móvil si aplica); ausencia de scroll no deseado (el tablero debe encajar en el
  viewport); solapes, recortes, desbordes de texto, imágenes rotas o estiradas, contraste, tamaño de
  fuente, alineación, coherencia tipográfica y de color entre paths, legibilidad del grafo (etiquetas,
  aristas solapadas, nodos amontonados), estados hover/foco/deshabilitado/cargando/vacío, transiciones y
  animaciones (¿suaves, bloqueantes, mareantes?), coherencia de personaje y narrativa (Hercule Perrot,
  tono) y de las escenas compartidas frente a las específicas.
- **Narrativa**: comic y transcripciones coherentes con el caso; los finales no inventan verdad; el
  tono se ajusta a la dificultad del path; correspondencia con el casebook (estructura histórica, no
  identidad real: ningún caso presenta a una persona o institución real como sospechoso jugable).
- **Audio**: mezcla, solapamientos, repeticiones, silencios, sincronía con la transcripción.
- **Accesibilidad**: resultados de axe por pantalla, teclado, lectores de pantalla, reducción sensorial.

Puntúa cada pantalla (1–5) en: claridad, estética, coherencia, accesibilidad y robustez, con la captura
como prueba. Marca los defectos con capturas anotadas (región y problema).

### 6. Fase 6 — Corrección y mejora

1. Registra **cada hallazgo** con: ID (`F-001…`), severidad (Crítica / Alta / Media / Baja / Mejora),
   categoría (funcional, visual, narrativa, accesibilidad, rendimiento, seguridad, datos, arnés,
   documentación), caso(s) y campaña(s) afectados, pasos para reproducir, resultado esperado vs observado,
   evidencia, causa raíz (con archivo:línea cuando la tengas) y propuesta.
2. Prioriza por impacto en el jugador y riesgo. Los fallos de seguridad/verdad protegida, pérdida de
   estado, doble cobro y bloqueos del flujo principal van primero.
3. Para los **fallos del juego** de severidad Crítica/Alta/Media con corrección acotada y clara: aplica el
   cambio mínimo, añade o ajusta una prueba de regresión (unit/e2e/Test Center) y **revalida** re-ejecutando
   el caso afectado más una muestra de al menos un caso por path. Documenta antes/después.
4. Para los **fallos del Test Center**: corrige el arnés (selectores, esperas, escenarios), y añade los
   escenarios de la Fase 3.1 al repositorio como guiones reutilizables (p. ej. `apps/web/player-engine/scenarios/*.json`),
   de modo que la campaña completa sea repetible con un solo comando.
5. Las **mejoras** (UX, visual, narrativa, rendimiento, documentación, observabilidad) se proponen con
   impacto esperado y esfuerzo; implementa solo las pequeñas y seguras. Las grandes, no: déjalas
   descritas como propuesta. No amplíes el alcance del MVP (la lista de exclusiones del artículo 23 se
   respeta: sin multijugador, sin hints con IA, sin editor de casos, etc.).
6. Reconcilia la documentación: si el juego y los artículos/README discrepan, indica cuál debe cambiar y
   propón el texto exacto. No edites los artículos sin que se te pida.
7. Si algún cambio toca contratos, packages o manifiestos de release, vuelve a correr las validaciones
   de la Fase 2 (validación de packages, screen definitions, pytest, typecheck, unit, e2e) y repórtalas.

### 7. Entregables

Todos en `.fga/qa-campaign/<fecha-hora>/reports/` (más un resumen en `docs/` si procede):

1. `00-resumen-ejecutivo.md`: veredicto global, semáforo por path y por caso, 10 hallazgos principales,
   qué se corrigió, qué queda abierto, qué **no** se pudo verificar y por qué.
2. `01-matriz-requisitos.md` y `.csv`: requisitos, evidencia y veredicto.
3. `02-resultados-por-caso.md` y `.csv`: la tabla `caso × campaña` con métricas.
4. `03-hallazgos.md` y `.csv`: todos los `F-nnn` con evidencias y estado (corregido/abierto/propuesto).
5. `04-revision-visual.md`: puntuación por pantalla, capturas clave y defectos anotados.
6. `05-rendimiento-y-estabilidad.md`: tiempos, flakiness, determinismo.
7. `06-cambios-aplicados.md`: diff resumido, pruebas añadidas, revalidación antes/después.
8. `07-mejoras-propuestas.md`: backlog priorizado.
9. `08-como-repetir.md`: comando(s) exactos para repetir la campaña completa.
10. Un **informe HTML autocontenido** (o un artifact publicado) con el resumen, las tablas y las capturas
    más relevantes, para poder compartirlo.

### 8. Criterio de finalización

Has terminado solo cuando: (a) los 13 casos se han ejecutado en todas las campañas aplicables y cada
resultado tiene evidencia enlazada; (b) los 3 finales se han provocado en cada caso o se justifica por
qué no es posible; (c) cada requisito `R-nnn` tiene veredicto; (d) todos los hallazgos Críticos/Altos
están corregidos y revalidados o explícitamente aceptados como abiertos con motivo; (e) las suites
existentes se han re-ejecutado tras tus cambios y comparas contra la línea base; (f) el resumen distingue
con honestidad lo observado de lo no verificado. Si algo bloquea (servidor, Chrome, warehouse remoto,
tiempo), dilo explícitamente y entrega lo que sí se pudo completar.
