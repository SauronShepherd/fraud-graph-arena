# Fraud Graph Arena — auditoría de documentación vigente

**Fecha:** 2026-12-05
**Estado:** diagnóstico histórico; el seguimiento del 2026-12-06 está incorporado en los documentos de estado y en los repositorios revisados
**Rama revisada:** `FGA-20`
**Commit base observado:** `c31c3ad`
**Alcance:** documentación operativa, arquitectura, contratos, especificaciones, cualificación y README del worktree actual.

## 1. Conclusión ejecutiva

La documentación contiene mucho trabajo valioso, pero actualmente no describe un único sistema ejecutable. Hay cuatro narrativas que se pisan entre sí:

1. **README y evidencias FGA-20:** presentan una aplicación local basada en SQLite y una imagen runtime no soportado que sirve la web completa.
2. **Plan de unificación PostgreSQL:** propone retirar SQLite y usar PostgreSQL/Lakebase como camino durable, pero todavía está redactado como plan.
3. **Estado de ejecución de arquitectura:** afirma que PostgreSQL ya está unificado y que SQLite fue retirado, aunque el código conserva los adapters SQLite y no existe el módulo `storage.migrations` que el documento cita.
4. **Revisión arquitectónica senior:** propone el estado más coherente con la decisión actual: PostgreSQL como estado mutable, Databricks/Genie como capacidad demostrable y runtime no soportado únicamente para PostgreSQL local.

El resultado práctico es peligroso para una charla: una persona puede seguir un documento aparentemente oficial y terminar levantando un perfil inexistente, conectando el backend nativo a un hostname interno de runtime no soportado, ejecutando una aplicación diferente de la descrita por la arquitectura, o confundiendo una cualificación read-only con una integración jugable.

La decisión documental recomendada es:

> `README.md` debe ser el runbook ejecutable de cinco minutos. Un documento de estado actual debe describir el `as-is`. Un documento de arquitectura objetivo debe describir el `to-be`. Las especificaciones normativas y los informes históricos deben conservar autoridad o evidencia, pero nunca funcionar como instrucciones de arranque.

## 2. Evidencia y método

### 2.1 Superficie revisada

- 108 documentos Markdown/texto operativos, de arquitectura, gobierno, cualificación y especificación, excluyendo `reports/**` y los README internos de cada paquete de datos del conteo operativo.
- `README.md`, `.env.example`, `orquestación histórica.yaml`, `orquestación histórica.published.yaml`, `receta de imagen histórica`, `runtime-histórico/runtime.env` y `apps/web/playwright.config.ts`.
- Código de configuración, composición, persistencia, runtime, Genie, cualificación y release.
- Enlaces relativos de los documentos inspeccionados.
- Perfiles y servicios reales de runtime no soportado orquestación histórica.
- Tamaño real del fixture declarativo de Genie.

### 2.2 Comprobaciones reproducidas

| Comprobación | Resultado | Consecuencia documental |
|---|---:|---|
| Enlaces relativos en 108 documentos | 0 enlaces rotos | La navegación es buena; el problema es semántico y operativo. |
| `orquestación histórica config --profiles` | `local-build`, `postgres` | No existe un perfil `sqlite`. |
| `orquestación histórica --profile local-build config --services` | **Falla**: `web` depende de `postgres` no seleccionado | El comando actual del README no es ejecutable por sí solo. |
| `orquestación histórica --profile local-build --profile postgres config --services` | `postgres`, `web` | La combinación de perfiles sí resuelve la dependencia actual. |
| `orquestación histórica --profile sqlite config --services` | Ningún servicio | El workflow SQLite documentado no selecciona `web`. |
| Fixture Genie `english_queries.yaml` | **2.994 casos**, 36.075 líneas | `GENIE_SERVICE.md` contiene una cifra contradictoria de 205 casos. |
| `storage/migrations.py` | No existe | El estado de arquitectura cita un módulo inexistente. |
| Adapters SQLite y `runtime/migrate.py` | Siguen presentes | La afirmación de que SQLite fue retirado es falsa para el worktree actual. |
| `npm run qualification:*` | No existen en `apps/web/package.json` | El README de cualificación documenta comandos que no están registrados. |

La revisión se hizo sobre un worktree con cambios no comprometidos. Las conclusiones describen el estado observado, no una atribución histórica a un commit concreto.

## 3. Jerarquía documental recomendada

| Nivel | Documento | Autoridad | Puede dar instrucciones de ejecución |
|---|---|---|---|
| 1 | `specifications/normative-pair-v10.0/` | Especificación funcional/técnica normativa | No; define obligaciones y alcance. |
| 2 | `docs/governance/NORMATIVE_BASELINE.md` y `config/governance/baseline.json` | Precedencia, integridad y supersesión | No; define qué autoridad gana una contradicción. |
| 3 | `README.md` y runbooks `docs/ops/` | Estado y ejecución del candidato actual | Sí; deben funcionar en checkout limpio. |
| 4 | `docs/architecture/*CURRENT*` | Estado `as-is`, límites y decisiones vigentes | Solo comandos verificados. |
| 5 | `docs/architecture/*PLAN*` o `*REVIEW*` | Propuesta `to-be` y diagnóstico | No presentar propuestas como hechos implementados. |
| 6 | `reports/**`, `docs/iteration-*`, `qualification/**` | Evidencia histórica o laboratorios especializados | Solo con fecha, commit, entorno y alcance. |

## Seguimiento de la revisión 2026-12-06

La auditoría se conserva como fotografía del estado que la originó. En la
revisión posterior se corrigieron el camino HTTP que dependía de fixtures QA,
la validación estructural de paquetes publicados, la limpieza de audio/TTS,
el foco y el `ResizeObserver` del frontend, el codec de rutas y la definición
reproducible del contenedor. La evidencia actual es `pytest -q` con 3396
pasadas y 5 omitidas, 85 pruebas Vitest, 48 pruebas Playwright y build de
artículos con 135 artículos canónicos.

El flujo local no requiere runtime no soportado ni otro servicio de base de datos. El perfil
`fga_sdg` está autenticado; la
cualificación FGA19 SELECT-only quedó bloqueada antes de consultar tablas
porque el warehouse solicitado no existe en ese workspace. Ninguno de esos
límites se presenta como un éxito remoto.

El repositorio ya tiene una buena base de precedencia: `NORMATIVE_BASELINE.md` declara que v10.0 supera al pack modular v9.0. El problema es que README, planes y estados de ejecución no aplican esa separación de forma visible.

## 4. Hallazgos priorizados

### P0 — Un lector no puede seguir con seguridad el camino de ejecución

#### D01. El README documenta dos arquitecturas incompatibles

**Evidencia:**

- El README describe adapters de memoria y SQLite, una migración SQLite y un probe de reinicio SQLite (`README.md:38`, `README.md:54`, `README.md:102`, `README.md:239`).
- El `Settings` actual selecciona PostgreSQL por defecto y utiliza `FGA_DATABASE_URL`.
- `orquestación histórica.yaml` define `web` y `postgres`, con perfiles separados `local-build` y `postgres`.
- El README recomienda `orquestación histórica --profile local-build up --build` (`README.md:104-110`), pero ese perfil aislado falla porque `web` depende de `postgres`.
- El README recomienda `orquestación histórica --profile sqlite up -d --build web` (`README.md:130-137`), pero orquestación histórica no define ese perfil.

**Impacto:** la documentación de entrada no permite distinguir el modo soportado, el modo legado y el modo objetivo. Un asistente de charla puede creer que ha validado PostgreSQL cuando en realidad ha levantado otra composición, o puede ejecutar un comando que no selecciona ningún servicio.

**Corrección recomendada:** elegir un camino principal y escribirlo arriba del README:

```text
orquestación histórica --profile postgres up -d
python -m fraud_graph_arena.runtime
cd apps/web
npm ci
npm run dev
```

El backend nativo debe recibir explícitamente:

```text
FGA_ROUND_REPOSITORY=postgres
FGA_DATABASE_URL=postgresql://fga:fga-local-only@127.0.0.1:55432/fga
```

Si se conserva la imagen completa como artefacto de Databricks Apps, debe tener una sección separada titulada “release/container workflow”, no mezclarse con el camino local. SQLite debe aparecer únicamente en una sección de legado o de tests, nunca como segunda opción principal.

#### D02. `FGA_ARCHITECTURE_EXECUTION_STATUS.md` afirma un estado que el código no tiene

**Evidencia:**

- El documento afirma que `storage.migrations` crea el esquema operativo completo (`FGA_ARCHITECTURE_EXECUTION_STATUS.md:14`), pero `src/fraud_graph_arena/storage/migrations.py` no existe.
- Afirma que se eliminaron adapters y migración SQLite (`FGA_ARCHITECTURE_EXECUTION_STATUS.md:19`), mientras existen adapters SQLite, `Settings.sqlite_path` y una composición SQLite en `runtime/migrate.py`.
- Afirma que la web se conecta por la red interna de orquestación histórica (`FGA_ARCHITECTURE_EXECUTION_STATUS.md:20-23`), pero el diseño elegido para la charla es runtime no soportado solo para PostgreSQL con FastAPI ejecutándose en el host.
- Afirma que Databricks/Lakebase/Genie no se han llamado ni desplegado (`FGA_ARCHITECTURE_EXECUTION_STATUS.md:5`), cuando la decisión actual es conservarlos como capacidades demostrables; sí es correcto que el runtime local no los cree por defecto.

**Impacto:** es el documento más peligroso porque se presenta como estado de ejecución, no como propuesta. Sus frases inducen a creer que una unificación ya se cerró y ocultan precisamente la deuda que el informe arquitectónico detectó.

**Corrección recomendada:** reescribirlo con una tabla `Implementado / Parcial / Pendiente`, incluyendo:

- PostgreSQL disponible como adapter y default de configuración: **parcial**.
- Migración única y versionada para todo el esquema: **pendiente**.
- SQLite retirado del runtime: **no implementado**.
- orquestación histórica solo PostgreSQL: **pendiente**.
- Genie local deterministicamente disponible: **implementado**.
- Databricks/Genie remoto cableado al runtime jugable: **preparado/parcial**, no probado como camino por defecto.
- Cualificación Databricks read-only: **evidencia separada**, no evidencia de runtime local.

#### D03. `GENIE_SERVICE.md` contiene una contradicción numérica explícita

**Evidencia:** el documento afirma que el fixture contiene 205 prompts y, a continuación, que contiene 2.994 (`docs/architecture/GENIE_SERVICE.md:57-59`). El fixture actual tiene 2.994 entradas `test_id`.

**Impacto:** una cifra contradictoria en el contrato de un corpus de pruebas erosiona la confianza en el resto del documento y puede producir un README o una diapositiva con cobertura falsa.

**Corrección:** conservar solamente la cifra 2.994 y explicar, si se quiere preservar el dato, que `GENIE-EN-0205` es un identificador intermedio, no el tamaño del corpus.

#### D04. El entorno de identidad no está explicado en el runbook

**Evidencia:** orquestación histórica usa `FGA_ENVIRONMENT=production` por defecto. Las rutas de rounds exigen `X-Player-ID` cuando el entorno o la configuración lo requieren, pero el cliente React no lo añade. El README no describe un proveedor de identidad de demo ni el header necesario.

**Impacto:** una aplicación que parece estar correctamente arrancada puede responder `401` al crear o recuperar una partida.

**Corrección:** documentar una sola política de demo: entorno de demo explícito, identidad de demostración claramente etiquetada, `X-Player-ID` solo como selector de demo y ownership/identidad real en el perfil compartido.

### P1 — Documentación conceptualmente válida, pero desincronizada del as-is

#### D05. El plan de arquitectura mezcla findings ya corregidos con findings aún pendientes

`FGA_ARCHITECTURE_IMPROVEMENT_PLAN.md` es útil y contiene una clasificación `Reproducido / Estático / Pendiente`. El seguimiento actualizó los findings que ya tenían corrección verificable:

- F01 describe que producción usa `truth/test_scenarios.csv` como autoridad; la corrección actual eliminó esa ruta del servicio y el evaluador usa las reglas del paquete. Los escenarios dorados siguen siendo fixtures del runner de cualificación, no una fuente de resultado HTTP.
- F11 describe carreras de `ResizeObserver` y expansión como pendientes; la corrección actual ata el observador al elemento montado y mantiene la secuenciación de expansión. El finding se conserva como histórico hasta repetir la prueba de navegador completa.
- F06 queda documentado como alcance explícito: SQLite sigue siendo el MVP local, Lakebase es el camino remoto, no se requiere runtime no soportado para ejecutar el juego y la persistencia multi-worker continúa pendiente.

**Corrección:** añadir a cada finding `As-of commit`, `Estado actual` y `Siguiente prueba`. No cambiar un finding histórico a “resuelto” sin adjuntar la prueba que lo cerró; pero tampoco mantener un riesgo corregido dentro de P0/P1 activo.

#### D06. El plan PostgreSQL no declara con claridad que sigue incompleto

`POSTGRES_UNIFICATION_PLAN.md` es coherente como diseño futuro, pero su criterio “No queda ninguna referencia SQLite...” no distingue entre objetivo y estado. Debe llevar un encabezado explícito:

```text
Status: propuesta activa; no cerrada
Implementación observada: parcial
Bloqueadores: migración única, adapters hermanos, pruebas PostgreSQL reales,
orquestación histórica solo PostgreSQL y eliminación del selector SQLite del camino operativo
```

También debe evitar afirmar que PostgreSQL y Lakebase ya comparten “una única implementación de persistencia”: el código actual tiene adapters distintos y todavía hereda partes desde SQLite.

#### D07. La especificación normativa y el runtime actual no tienen una capa de alcance de demo

El par normativo v10.0 define una arquitectura de producto mucho mayor: roles aislados `WEB`, `MAINTENANCE`, `EVALUATOR` y `MIGRATE`, workflows durables, ownership fuerte, mantenimiento continuo, RLS, proveedores y gates G01–G15. Es correcto que sea la autoridad normativa, pero no es el sistema que se puede presentar hoy como juego pequeño de PyData.

El README y los documentos de arquitectura deben declarar qué invariantes normativas están implementadas, qué slice de demo está habilitado, qué partes son target de producción y qué pruebas son locales, de runtime no soportado o de Databricks.

#### D08. La documentación de cualificación del renderer usaba comandos que no existían

**Estado posterior:** el laboratorio de renderer fue retirado del árbol activo para consolidar el grafo del juego en un único renderer y engine. Los scripts y su documentación asociada ya no forman parte del camino operativo.

**Corrección:** añadir scripts reales al `package.json` o documentar los comandos reales de Vite/Playwright. La primera opción es mejor para la charla y reduce la carga cognitiva.

#### D09. La línea de release está nombrada de forma ambigua

El README dice que el repositorio contiene FGA 00–21, que FGA-20 es el MVP y que FGA-21 añade Genie. La rama observada se llama `FGA-20`, mientras que hay `tests/iteration_21/` y documentos recién creados que describen Genie. Puede ser correcto como trabajo acumulado, pero no existe una ficha única que diga cuál es el candidato entregable.

**Corrección:** añadir una tarjeta de estado con línea candidata, rama, camino jugable, cualificación remota y capacidades no cualificadas. Si la línea oficial pasa a llamarse FGA-21, actualizar rama, índice, reports y README en una única operación de release.

### P2 — Gobierno, ergonomía y mantenimiento documental

#### D10. No existe un índice de documentación actual

Los documentos nuevos de arquitectura aparecen junto a ADRs FGA05, informes de iteraciones y especificaciones normativas sin una página de entrada. El lector debe inferir qué abrir por el nombre del archivo.

**Corrección:** crear `docs/README.md` o `docs/architecture/README.md` con el estado, uso y autoridad de cada documento.

#### D11. Los documentos históricos no llevan una advertencia visible

`docs/iteration-*`, `reports/*`, `qualification/*` y el pack modular son útiles, pero un lector nuevo puede interpretarlos como comandos actuales. El baseline ya conserva precedencia, pero no hay una convención visual uniforme.

**Corrección:** añadir a los documentos históricos un bloque con `Historical / evidence document`, commit, entorno, alcance y enlace al runbook actual. No reescribir su contenido ni sus digests.

#### D12. Los comandos no tienen verificación automática contra el repositorio

Los enlaces están sanos, pero no existe un gate documental que compruebe que los perfiles orquestación histórica, comandos npm, scripts Python y variables de entorno documentados existen y son compatibles. Tampoco se verifican automáticamente las cifras de fixtures y catálogos.

**Corrección recomendada:** añadir `scripts/validate_documentation.py` y ejecutarlo dentro del gate `contracts` de release.

## 5. Estado por documento

| Documento | Clasificación | Estado | Acción |
|---|---|---|---|
| `README.md` | Entrada y runbook | P0 desactualizado operacionalmente | Reescribir arranque, identidad, PostgreSQL y perfiles. |
| `FGA_ARCHITECTURE_EXECUTION_STATUS.md` | Estado actual | P0 no confiable | Actualizar como tabla implementado/parcial/pendiente o marcar superseded. |
| `FGA_ARCHITECTURE_IMPROVEMENT_PLAN.md` | Auditoría y plan | P1 útil, findings desincronizados | Añadir commit de referencia y cierre de hallazgos. |
| `FGA_SENIOR_ARCHITECTURE_REVIEW.md` | Diagnóstico y target | Vigente como propuesta | Enlazarlo desde un índice y marcar `current`/`target`. |
| `GENIE_SERVICE.md` | Contrato técnico | P0 por 205/2.994; P1 por guard externo | Corregir cifra y separar garantía implementada de mejora propuesta. |
| `POSTGRES_UNIFICATION_PLAN.md` | Plan de migración | Vigente, no cerrado | Añadir estado explícito y bloqueadores. |
| `docs/architecture/adr/*` | Decisiones FGA05 | Histórico decisional | Añadir status/supersesión sin convertirlos en runbook. |
| `docs/governance/*`, `docs/delivery/*`, `docs/testing/*` | Gobierno transversal | Conceptualmente vigente | Vincular gates teóricos con comandos existentes. |
| `specifications/normative-pair-v10.0/*` | Autoridad normativa | Vigente | No editar para resolver divergencias de implementación. |
| `specifications/modular-pack-v1.0/*` | Descomposición histórica | Subordinado a v10.0 | Mantener para trazabilidad, rotular como histórico. |
| `specifications/build-plan/*` | Plan normativo de construcción | Target, no inventario actual | Cambiar el status para no decir “complete implementation” sin evidencia. |
| `qualification/*` | Laboratorio histórico de renderer | Retirado del árbol activo | No forma parte del camino operativo actual. |

## 6. Arquitectura documental recomendada

La documentación activa debería quedar reducida a esta ruta de lectura:

```text
README.md
  ├─ docs/README.md                         índice y autoridad
  ├─ docs/ops/LOCAL_POSTGRES_RUNBOOK.md     cinco minutos
  ├─ docs/ops/DATABRICKS_QUALIFICATION.md   smoke read-only
  ├─ docs/architecture/FGA_CURRENT_STATE.md as-is comprobable
  ├─ docs/architecture/FGA_TARGET.md        to-be y patrones
  ├─ docs/architecture/GENIE_SERVICE.md     contrato seguro
  └─ docs/history/                           iteraciones y reports
```

No hace falta mover todos los archivos inmediatamente. Basta con que el índice los clasifique y que el README no enlace directamente a un documento histórico como si fuera el camino actual.

## 7. Secuencia óptima de corrección

### Fase 0 — hacer ejecutable la documentación principal

1. Corregir README para el flujo runtime no soportado-only-PostgreSQL.
2. Decidir si el backend local usa PostgreSQL por puerto publicado o si se mantiene el contenedor `web`; no documentar ambos como camino principal.
3. Eliminar del README el comando `--profile sqlite` o etiquetarlo como legado/test.
4. Documentar identidad de demo y `X-Player-ID`.
5. Corregir la cifra de Genie a 2.994.

### Fase 1 — sincronizar el estado técnico

1. Reescribir `FGA_ARCHITECTURE_EXECUTION_STATUS.md` como tabla implementado/parcial/pendiente.
2. Actualizar F01, F06 y F11 del plan de arquitectura con el commit que realmente los valida.
3. Marcar `POSTGRES_UNIFICATION_PLAN.md` como plan no cerrado.
4. Añadir el índice documental.

### Fase 2 — automatizar la coherencia

1. Implementar `scripts/validate_documentation.py`.
2. Validar enlaces, perfiles orquestación histórica, comandos npm, scripts Python y variables de entorno.
3. Validar cifras declaradas de fixtures, catálogos y casos contra inventarios generados.
4. Ejecutar el validador en el gate `contracts` de release.

### Fase 3 — limpiar el archivo histórico

1. Añadir banners de histórico/evidencia sin cambiar su contenido.
2. Enlazar cada report con commit, entorno y alcance.
3. Separar visualmente especificación normativa, plan, estado, runbook y evidencia.

## 8. Criterios de aceptación documental

La documentación puede considerarse coherente cuando:

- un checkout limpio tiene un único quickstart que funciona;
- ningún comando documentado usa un perfil orquestación histórica inexistente;
- ningún `npm run` documentado falta en `package.json`;
- el README y `.env.example` describen el mismo backend y los mismos puertos;
- el estado actual no afirma módulos que no existen;
- las cifras de Genie y catálogo se generan o verifican desde sus fuentes;
- los documentos de plan incluyen estado, commit de referencia y condición de cierre;
- los reports históricos están fechados y no se presentan como runbooks;
- la cualificación Databricks indica exactamente si es read-only, real, fallback o no ejecutada;
- la documentación diferencia PostgreSQL local, Lakebase futuro, SQL Warehouse, Genie real y emulador local;
- el README explica qué parte de la arquitectura es didáctica para PyData y qué parte no está cualificada como producción.

## 9. Veredicto final

La documentación no necesita más volumen. Necesita una operación de consolidación:

1. actualizar el README;
2. corregir el estado de arquitectura;
3. hacer explícita la autoridad documental;
4. etiquetar planes y evidencia histórica;
5. automatizar las comprobaciones que hoy solo se pueden descubrir leyendo manualmente.

La mejor historia para la charla es clara y honesta: **PostgreSQL mantiene el estado mutable; runtime no soportado solo lo levanta; FastAPI y Vite se ejecutan localmente; Databricks publica y cualifica la proyección pública; Genie añade una frontera de consulta gobernada; y el emulador local garantiza una demo reproducible**. La documentación actual contiene todos esos elementos, pero todavía no los presenta como una única historia ejecutable.

## 10. Registro de revisión

- Se revisó la documentación operativa, arquitectónica, normativa, de gobierno, testing y cualificación.
- Se verificaron 108 documentos y sus enlaces relativos.
- Se contrastaron comandos documentados con `orquestación histórica.yaml`, `package.json`, scripts y módulos existentes.
- Se comprobó el comportamiento de selección de perfiles orquestación histórica sin arrancar ni modificar servicios.
- Se verificó el tamaño real del corpus Genie.
- No se modificaron documentos existentes; este archivo es el entregable de la auditoría.
