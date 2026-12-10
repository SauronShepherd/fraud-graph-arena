# Fraud Graph Arena — revisión arquitectónica senior

**Fecha:** 2026-12-05
**Alcance:** implementación completa del juego en el estado actual del worktree
**Audiencia:** autor, revisores técnicos y audiencia de PyData Global
**Decisión de contexto:** conservar Databricks, Genie y PostgreSQL como parte demostrable de la arquitectura; usar runtime no soportado únicamente para levantar PostgreSQL localmente. El backend Python y el frontend deben poder ejecutarse directamente en el host.

## 1. Resumen ejecutivo

Fraud Graph Arena tiene una base notablemente ambiciosa para una demo: modular monolith, frontend con máquina de estados, casos declarativos versionados, firewall entre proyección pública y verdad protegida, análisis de grafos acotado, economía con idempotencia, observabilidad y un pipeline de publicación canónica.

El problema principal no es falta de arquitectura, sino **demasiadas arquitecturas parcialmente superpuestas**. El repositorio mezcla:

- un runtime local con SQLite documentado en varios lugares;
- un runtime PostgreSQL seleccionado por defecto en `Settings` y orquestación histórica;
- adaptadores PostgreSQL construidos por herencia de adaptadores SQLite;
- un servicio Genie que existe y tiene endpoint, pero que por defecto solo ejecuta el emulador local;
- Databricks como plataforma real en scripts de cualificación, no como dependencia plenamente cableada al runtime jugable;
- orquestación histórica que construye la aplicación completa, aunque la decisión operativa actual es que runtime no soportado solo gestione PostgreSQL;
- contratos, tests, README y variables de entorno que no describen el mismo modo de ejecución.

La recomendación no es añadir más capas. Es **consolidar las existentes alrededor de cuatro límites explícitos**:

1. **Estado de partida:** PostgreSQL es la fuente de verdad transaccional para rondas, créditos, comandos, análisis y submissions.
2. **Datos canónicos públicos:** Databricks almacena y cualifica la proyección pública versionada; nunca gobierna el estado mutable de la partida ni recibe verdad protegida.
3. **Lenguaje de investigación:** Genie compila una intención cerrada y segura hacia local, PostgreSQL/Lakebase o Databricks; ningún proveedor externo puede devolver datos al jugador sin pasar por un guard de proyección.
4. **Entorno de demo:** runtime no soportado solo ejecuta PostgreSQL; FastAPI y Vite se ejecutan nativamente. La imagen completa queda como artefacto opcional para Databricks Apps o una release reproducible, no como dependencia del flujo diario.

La prioridad de implementación debe ser:

1. hacer que el modo de ejecución elegido arranque de forma determinista;
2. recuperar la credibilidad de la suite de pruebas;
3. cerrar transacciones e idempotencia en PostgreSQL;
4. convertir Genie/Databricks en proveedores reales y verificables, sin contaminar el dominio;
5. optimizar lectura de paquetes y contratos frontend/backend;
6. solo después pulir la experiencia narrativa y la puesta en escena.

## 2. Evidencia y límites de esta revisión

La revisión se realizó sobre el worktree actual, que ya contiene cambios no comprometidos. Por tanto, las conclusiones describen el estado presente y no pretenden atribuir cada modificación a un único commit o autor.

Comprobaciones ejecutadas:

| Comprobación | Resultado | Lectura arquitectónica |
|---|---:|---|
| `python -m compileall -q src scripts` | Pasa | No hay errores sintácticos Python en la superficie compilada. |
| `python -m pytest -q --maxfail=20` | **334 pasa, 5 fallos, 9 errores, 8 skips** | La suite no es una señal de release todavía. Terminó en 894,03 s. |
| `git diff --check` | Sin errores de whitespace; avisos CRLF/LF | Hay ruido de normalización, no un fallo funcional. |
| `npm run typecheck` | Bloqueado | `node_modules` no está instalado y TypeScript no pudo escribir los `.tsbuildinfo` por permisos del entorno. |
| Inventario de datos canónicos | 565 ficheros, 276.677.840 bytes | La lectura de datos merece una política de caché/índices. |
| Inventario Genie | 52 ficheros, 95.280.992 bytes | Es una segunda proyección de tamaño relevante, no un fixture trivial. |

Fallos de la suite observados:

- `tests/iteration_17/test_orquestación histórica_contract.py::test_health_checks_name_the_boundary_they_can_prove`: el contrato espera que `web` no tenga `depends_on`, pero `orquestación histórica.yaml` sí lo declara.
- Tres tests de `tests/governance/test_iteration_00.py`: el validador devuelve código `1` cuando los tests esperan `2`, además de marcar `markdown` como fallido.
- `tests/iteration_14/conftest.py`, `tests/iteration_15/conftest.py` y `tests/iteration_16/conftest.py`: el fixture usa `settings` sin definirlo, produciendo `NameError` en nueve casos.
- `tests/iteration_14/test_ethics_contract.py::test_sqlite_restart_restores_the_nested_ethical_assessment`: el mismo problema de `settings` no definido.

Estos fallos no deben maquillarse con skips. Son indicadores de que el repositorio ha evolucionado por iteraciones sin una limpieza de contratos transversal.

## 3. Mapa actual de arquitectura

### 3.1 Capas que sí están bien encaminadas

La estructura muestra buenas decisiones:

- `rounds`, `economy`, `case_resolution`, `entity_resolution` y `graph_analytics` tienen servicios de aplicación separados.
- Los puertos de repositorio existen en varios módulos.
- `Round` es un value object inmutable y expresa transiciones de estado.
- El frontend tiene `screen-system`, definiciones declarativas, guards, efectos y un coordinador de transiciones.
- La API usa modelos Pydantic explícitos y errores tipo Problem Details.
- Los paquetes de casos evitan ramas por `case_id` dentro del motor.
- La publicación canónica tiene identidad, digest, validación y active pointer.
- La instrumentación está separada de la historia visible del jugador.

Estas decisiones deben conservarse. La mejora recomendada es hacerlas coherentes, no sustituirlas por un framework mayor.

### 3.2 Superposición actual

La composición raíz (`src/fraud_graph_arena/application.py`) decide entre `memory`, `sqlite` y `postgres`, inicializa cinco repositorios durables, crea el servicio Genie y monta los routers. Es correcto que sea el composition root, pero hoy concentra demasiadas decisiones de infraestructura y tiene un árbol condicional repetido para cada repositorio.

`Settings` declara PostgreSQL por defecto en `src/fraud_graph_arena/config.py:41-43`, mientras que `.env.example:4-5` propone SQLite. `orquestación histórica.yaml:6-7` usa PostgreSQL; `orquestación histórica.published.yaml:10-11` usa SQLite; `receta de imagen histórica:18-21` vuelve a fijar PostgreSQL. No existe un único “modo demo” que tenga una semántica inequívoca.

## 4. Hallazgos priorizados

### P0 — Bloqueantes para una demo fiable

#### P0.1. El modo de arranque no es determinista

**Evidencia:**

- `Settings.round_repository` vale `"postgres"` por defecto (`src/fraud_graph_arena/config.py:41`).
- `Settings.database_url` apunta a `localhost:5432` (`src/fraud_graph_arena/config.py:43`).
- `.env.example` declara SQLite (`.env.example:4-5`).
- orquestación histórica usa el hostname interno `postgres` (`orquestación histórica.yaml:6-7`).
- La aplicación se compone con PostgreSQL en `application.py:92-98`.

**Impacto:** `python -m fraud_graph_arena.runtime` puede no arrancar en una máquina limpia; el backend nativo del host no puede resolver el hostname `postgres`; y el README ofrece instrucciones que no representan el mismo entorno que orquestación histórica.

**Implementación recomendada:** declarar tres modos explícitos, no inferidos:

```text
FGA_MODE=demo       # backend y frontend nativos, PostgreSQL en runtime no soportado
FGA_MODE=platform   # lo anterior + Databricks/Genie habilitados
FGA_MODE=test       # memoria o PostgreSQL temporal según marcador
```

La configuración debería resolver `FGA_MODE` a una estructura inmutable:

```python
@dataclass(frozen=True)
class RuntimeProfile:
    state_store: Literal["memory", "postgres"]
    genie_target: Literal["local", "databricks", "external"]
    canonical_source: Literal["filesystem", "databricks"]
    require_identity: bool
```

La aplicación solo debe consumir `RuntimeProfile`; no repetir `if settings.round_repository == ...` para cada repositorio.

#### P0.2. runtime no soportado no refleja la decisión operativa actual

**Evidencia:** `orquestación histórica.yaml` define `web` y `postgres` (`orquestación histórica.yaml:19-59`), `web` depende de `postgres` (`orquestación histórica.yaml:35-37`) y ambos están en perfiles distintos (`local-build` frente a `postgres`). `receta de imagen histórica` construye frontend, instala Python y arranca FastAPI.

**Impacto:** el workflow “runtime no soportado solo para PostgreSQL” no existe realmente; hay que recordar perfiles especiales y existe riesgo de levantar la aplicación con un hostname no resoluble desde el host.

**Mejor diseño:** `orquestación histórica.yaml` debe tener un único servicio `postgres`:

```yaml
services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: fga
      POSTGRES_USER: fga
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?Set a local password}
    ports:
      - "127.0.0.1:55432:5432"
    volumes:
      - fga-postgres-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d $${POSTGRES_DB}"]
```

El backend nativo usa `postgresql://fga:...@127.0.0.1:55432/fga`. El `receta de imagen histórica` puede mantenerse como artefacto opcional de Databricks Apps/release, pero no debe aparecer en el camino principal de la charla.

#### P0.3. El modo producción bloquearía al frontend actual

**Evidencia:** `_identity_required()` devuelve `True` siempre que `environment == "production"` (`src/fraud_graph_arena/web/routes/rounds.py:25-27`). orquestación histórica arranca con `FGA_ENVIRONMENT=production` por defecto (`orquestación histórica.yaml:6`). El cliente React no añade `X-Player-ID` en `apps/web/src/api/client.ts`, aunque la API exige ese header al crear y acceder a una ronda.

**Impacto:** el contenedor de producción puede devolver `401` al flujo de juego de navegador. Además, `X-Player-ID` no es autenticación: cualquier cliente puede falsificarlo.

**Implementación recomendada:** separar tres conceptos:

1. `IdentityContext` proveniente de una autenticación real.
2. `DemoIdentityProvider` explícito para la charla.
3. `AnonymousDemoMode` permitido solo en `FGA_MODE=demo`.

No usar `environment == production` como sustituto de autenticación. La API debe recibir una dependencia `CurrentPlayer` y responder `401` solo cuando el perfil exige identidad y no existe un proveedor configurado. Añadir una prueba de arranque que falle de forma clara si `FGA_MODE=platform` exige identidad pero no hay autenticación configurada.

#### P0.4. La frontera externa de Genie no valida de nuevo la respuesta

**Evidencia:** `ExternalGenieBackend` convierte directamente `raw.get("rows", ())` y acepta `raw.get("safety", ...)` (`src/fraud_graph_arena/genie/adapters.py:298-333`). La respuesta externa no pasa por la misma validación de columnas, claves protegidas, `case_id`, `case_version`, cardinalidad y tamaño que sí existe para datos canónicos.

**Impacto:** un proveedor remoto mal configurado o comprometido podría devolver `truth`, `culpability`, `ending_code`, claves de respuesta u otra información protegida al jugador. La bandera `player_safe_only` no puede ser una afirmación del proveedor.

**Implementación recomendada:** introducir un `SafeQueryResultGuard` obligatorio después de todo proveedor:

```python
raw = provider.ask(request)
normalized = normalizer.normalize(raw)
guarded = safe_guard.validate(
    normalized,
    case_scope=request.case_scope,
    allowed_schema=GENIE_PUBLIC_SCHEMA,
    max_rows=100,
    max_bytes=256_000,
)
return guarded
```

El guard debe:

- validar que todas las columnas pertenecen al esquema público;
- rechazar claves protegidas y valores sentinel;
- comprobar `case_id` y `case_version` contra la ronda;
- limitar filas, bytes, columnas y longitud de strings;
- descartar SQL del proveedor salvo fingerprint y metadatos controlados;
- convertir cualquier incumplimiento en `GENIE_UNAVAILABLE` o `REFUSED_PROTECTED_DATA`, nunca en una respuesta parcial ambigua;
- registrar un motivo seguro sin guardar la respuesta cruda.

#### P0.5. La suite de regresión no es actualmente una señal de calidad

Los `NameError` por `settings` son defectos de infraestructura de test, no casos de negocio. Los tests de `iteration_14-16` deben definir un fixture local con `tmp_path` y una base aislada. El test de `iteration_17` y el contrato de orquestación histórica deben compartir una única especificación.

La suite debe volver a `0 failed / 0 errors`; un test histórico no debe quedarse deshabilitado con `skip` para ocultar que el modo actual cambió.

### P1 — Corrección, seguridad y mantenibilidad

#### P1.1. La transacción de economía cruza repositorios independientes

**Evidencia:** `EconomyService.reserve()` carga créditos en `RoundService` y después inserta en el ledger (`src/fraud_graph_arena/economy/service.py:48-71`). Si la inserción falla, intenta compensar con un refund. `settle()` vuelve a actualizar ronda/ledger por operaciones separadas (`:74-88`). `CaseResolutionService.submit()` inserta primero el resultado y después cierra la ronda, compensando con delete si el cierre falla (`src/fraud_graph_arena/case_resolution/service.py:36-83`).

**Impacto:** en PostgreSQL, una caída entre dos commits puede dejar crédito descontado sin ledger, ledger sin resultado, submission sin ronda cerrada o refund incompleto. El `RLock` de `EconomyService` solo protege un proceso Python; no protege dos workers, dos contenedores ni una instancia Databricks App escalada.

**Implementación recomendada:** introducir un `UnitOfWork` por request mutante:

```python
with uow.transaction() as tx:
    round = tx.rounds.charge(...)
    tx.ledger.reserve(...)
    result = operation(tx)
    tx.ledger.settle(...)
```

Todos los repositorios reciben la misma conexión/transacción. Añadir:

- `UPDATE rounds ... WHERE id = :id AND version = :expected_version`;
- conflicto explícito cuando `rowcount != 1`;
- claves únicas de idempotencia en base de datos;
- foreign keys a `rounds`;
- una tabla común `idempotency_records` para comandos mutantes;
- pruebas con dos procesos o dos conexiones reales de PostgreSQL.

La compensación sigue siendo útil para llamadas externas, pero no debe sustituir la atomicidad de la escritura local.

#### P1.2. Los adaptadores PostgreSQL heredan de SQLite y traducen SQL por sustitución textual

**Evidencia:** `PostgresRoundRepository` hereda de `SqliteRoundRepository` (`src/fraud_graph_arena/rounds/adapters/postgres.py:7-32`); los repositorios PostgreSQL reutilizan los SQLite; `PostgresConnection.execute()` cambia `?` por `%s` (`src/fraud_graph_arena/storage/database.py:47-64`).

**Problemas:**

- la herencia expresa una relación “es-un” que no es real;
- los cambios de schema de SQLite se pueden filtrar accidentalmente al adapter PostgreSQL;
- `str.replace("?", "%s")` no es un parser SQL y puede modificar literales o comentarios;
- la semántica de transacciones y tipos de ambos motores no es idéntica;
- los repositorios Postgres no tienen una API de conexión compartida explícita.

**Implementación recomendada:** mantener los puertos de dominio y crear adapters hermanos:

```text
RoundRepository
├── PostgresRoundRepository
└── SqliteRoundRepository
```

Cada adapter debe usar SQL nativo parametrizado y compartir solo mappers/objetos de dominio. El `UnitOfWork` entrega una `PostgresConnection` o `SqliteConnection` ya abierta; ningún repository crea conexiones por operación.

Si se desea reducir SQL repetido sin introducir ORM, usar un pequeño `RowMapper` y consultas explícitas con columnas nombradas. No usar `SELECT *` en persistencia.

#### P1.3. El schema se declara en cada repositorio y no existe una migración única

Cada repository ejecuta `CREATE TABLE IF NOT EXISTS` durante su construcción (`rounds`, `credit_ledger`, `case_submissions`, `investigation_commands`, `identity_resolution_*`). La migración versionada solo cubre la evolución de `rounds` (`release_engineering/migration.py`).

**Impacto:** el schema efectivo depende del orden de inicialización; no hay una historia única para índices, foreign keys, constraints o cambios de columnas; el path PostgreSQL y el path SQLite pueden divergir silenciosamente.

**Implementación recomendada:**

- migraciones numeradas y transaccionales (`001_initial_game_store.sql`, `002_release_binding.sql`, `003_idempotency.sql`);
- tabla `schema_migrations` única;
- comando `python -m fraud_graph_arena.runtime migrate` que no mezcle creación de tablas con composición web;
- migración PostgreSQL como fuente operativa; SQLite solo si se mantiene un fallback explícito;
- `alembic` o un runner SQL propio pequeño, pero no ambos;
- tests que levantan una base vacía, aplican todas las migraciones y verifican constraints.

#### P1.4. El test llamado PostgreSQL no prueba PostgreSQL

`tests/integration/test_postgres_persistence.py` selecciona `round_repository="sqlite"` y pasa `database_url` con una URL `sqlite:///...` (`tests/integration/test_postgres_persistence.py:16-17`). En consecuencia, el nombre promete una garantía que no existe y, según la configuración actual, puede dejar `sqlite_path` en el valor por defecto.

**Corrección:**

- renombrar a `test_sqlite_persistence.py` si realmente es SQLite;
- crear un test separado `test_postgres_persistence.py` marcado `@pytest.mark.postgres` que use `FGA_TEST_DATABASE_URL` y se ejecute contra el servicio runtime no soportado;
- nunca pasar `database_url` a una configuración cuyo repository sea SQLite;
- usar `tmp_path / "game.sqlite3"` explícitamente para cada test;
- eliminar nombres de jugador como `postgres-integration-*` en tests SQLite.

#### P1.5. La creación de ronda no es idempotente aunque el cliente envía una clave

`createAndStartRound()` envía el header `Idempotency-Key` (`apps/web/src/api/client.ts`), pero `create_round()` no lo lee ni persiste. Un doble click, retry de red o refresh puede crear dos rondas.

**Implementación recomendada:** añadir `Idempotency-Key` al modelo de comando de creación, persistir `(player_id, command, idempotency_key, request_hash, response_json)` y devolver el mismo `RoundResponse` en replay. El header debe validarse con la misma expresión que submissions y análisis.

#### P1.6. El `_save()` del repositorio de rounds no aplica control optimista de versión

La ronda tiene `version`, pero el `UPDATE` del adapter SQLite (`src/fraud_graph_arena/rounds/adapters/sqlite.py:96-143`) actualiza por `id` sin incluir la versión esperada. Un request concurrente puede sobrescribir cambios de otro request.

**Implementación:** todos los comandos mutantes deben declarar `expected_version`; el repository actualiza con `WHERE id = ? AND version = ?` y devuelve un `ConcurrencyConflict` que la API traduce a `409 ROUND_CHANGED`. La UI recarga workspace y vuelve a intentar solo operaciones idempotentes.

#### P1.7. La integración Genie/Databricks no está cableada al modo `platform`

El `Container` crea `GenieApplicationService()` sin backends externos (`src/fraud_graph_arena/application.py:188`). El servicio usa el emulador local por defecto, pero solo utiliza PostgreSQL/Lakebase/Databricks si se inyectan explícitamente (`src/fraud_graph_arena/genie/service.py`). La cualificación Databricks en `scripts/qualify_fga18_observability.py` y `scripts/qualify_fga19_release.py` prueba la frontera pública SELECT-only, pero los reports declaran `actual_engine_run=false`.

**Impacto:** la charla puede sugerir que el jugador está usando Genie/Databricks cuando el juego está resolviendo localmente. Eso es una buena estrategia de resiliencia, pero debe presentarse como tal.

**Implementación recomendada:** crear una `ProviderFactory` explícita:

```python
providers = ProviderFactory(profile).build(
    postgres=postgres_connection,
    databricks=databricks_client,
    genie=genie_client,
)
```

El endpoint debe devolver `execution_mode`, `provider`, `actual_engine_run`, `fallback_reason` y `query_fingerprint`. El modo `platform` debe ser demostrable con una prueba de capability al arrancar; si falla, debe degradar al local con una etiqueta visible: “local fallback — Databricks no disponible”.

#### P1.8. El adapter de persistencia Databricks depende de subprocess y tiene operaciones de escritura mezcladas

`DatabricksWarehouse` invoca el CLI mediante `subprocess.run()` (`src/fraud_graph_arena/canonical_persistence/databricks_warehouse.py:55-80`), además de ofrecer `insert_candidate`, `cleanup_candidate` y `activate_publication` (`:108-177`).

Para scripts de mantenimiento esto es aceptable. Para el runtime del juego no lo es: dificulta timeouts, pooling, observabilidad, retries, autenticación y pruebas deterministas.

**Separación recomendada:**

- `DatabricksQueryPort`: interfaz read-only para Genie y proyección pública;
- `DatabricksAdminPort`: solo para scripts de publicación, nunca inyectado en el contenedor web;
- adapter de aplicación basado en SDK/SQL connector oficial, no en un proceso hijo;
- CLI conservado como wrapper de operaciones manuales;
- allowlist de tablas y columnas en el compilador, no en strings repartidos por scripts;
- circuit breaker y deadline por request;
- correlación entre `request_id`, `statement_id` y fingerprint, sin registrar tokens ni SQL crudo con literales.

#### P1.9. La respuesta de Genie tiene límites de seguridad y tamaño incompletos

El contrato limita la pregunta, pero no establece límites equivalentes para cada fila, string, columna o respuesta total. El emulador construye primero todas las filas y solo corta a 100 en `_listing()` (`src/fraud_graph_arena/genie_emulator/emulator.py:402-448`).

**Implementación:** imponer límites en el backend antes de materializar la respuesta completa: `max_rows`, `max_columns`, `max_cell_bytes`, `max_response_bytes`, `max_operations`. Para counts, usar agregaciones; para lists, hacer `LIMIT` en el proveedor y volver a truncar en el guard.

#### P1.10. Los paquetes canónicos se releen y parsean repetidamente

`CasePackage.rows()` abre y parsea el CSV en cada llamada (`src/fraud_graph_arena/case_packages/models.py:77-87`); `CasePackage.graph()` vuelve a cargar `published/records.csv` y `published/relationships.csv` (`:89`). Genie puede leer las tablas de cada paquete en `_counts()` y `_listing()`.

**Impacto:** latencia variable, presión de memoria y repetición de I/O en cada request. Con 276 MB de caso-data y casi 95 MB de Genie, el problema será visible en la demo si se hacen varias consultas.

**Implementación recomendada:** `ImmutableCaseReadModel` cacheado por `(package_digest, table, projection)`:

- cargar una vez al inicio o bajo demanda;
- construir índice `record_id -> node` y `record_id -> edges`;
- usar `functools.lru_cache` con límite explícito o un cache administrado;
- conservar CSV como artefacto canónico y generar un índice compacto para el runtime;
- liberar paquetes no usados si la memoria supera un umbral;
- medir `load_ms`, `parse_ms`, `cache_hit` y `rows_read`.

### P2 — Calidad, ergonomía y deuda técnica

#### P2.1. Configuración de frontend y backend duplicada manualmente

`apps/web/src/api/contracts.ts` replica los modelos Pydantic. Esto permite que el backend evolucione sin que TypeScript lo detecte.

**Propuesta:** generar tipos TypeScript desde `/api/v1/openapi.json` en CI y fallar si el artefacto generado difiere. El frontend puede conservar aliases de UX, pero el shape del API debe tener una única fuente.

#### P2.2. No hay un panel frontend para Genie pese a que existe el endpoint

El endpoint `POST /api/v1/rounds/{round_id}/investigations/genie` existe (`src/fraud_graph_arena/web/routes/rounds.py:81-96`) y el OpenAPI contiene modelos, pero el cliente React no expone una operación Genie en `api/client.ts` ni en las acciones del tablero.

**Decisión recomendada para la charla:** añadir un panel “Ask the kennel / Pregunta a Genie” con:

- ejemplos cerrados, no un textarea libre como primera interacción;
- target visible: `LOCAL`, `DATABRICKS_SQL`, `GENIE`;
- badge de ejecución real/fallback;
- resultado con columnas y filas acotadas;
- explicación “esto es evidencia pública, no un veredicto”;
- estado de proveedor y latency/fingerprint.

Si no se quiere invertir en esa pantalla, retirar el endpoint y presentarlo solo como una demo técnica separada. Una capacidad invisible para el jugador no debe aparecer como parte principal del juego.

#### P2.3. Identidad, autorización y sesión están mezcladas

`X-Player-ID` funciona como selector de propietario, no como identidad autenticada. El backend debería tener `AuthorizationPort` o `CurrentPlayer` y el juego debería almacenar un `player_id` derivado, nunca confiar en un header arbitrario como prueba de propiedad.

Para PyData Global basta un `DemoIdentityProvider` explícito y documentado; no hace falta inventar OAuth completo, pero sí evitar llamarlo autenticación.

#### P2.4. Observabilidad en memoria sin política de retención

`ObservabilityRecorder` mantiene eventos y métricas en listas/dicts de proceso. Para la demo es útil, pero el buffer es potencialmente ilimitado y se reinicia al recomponer la aplicación.

**Mejoras:** ring buffer configurable, exportador opcional JSON/OTLP, métricas agregadas por ventana y endpoint de diagnóstico protegido. No persistir comandos crudos ni truth.

#### P2.5. Errores de UX demasiado genéricos

Componentes como `InvestigationActions` capturan cualquier error y muestran un texto fijo. Se pierde `problem.code`, `recovery`, `correlation_id` y, por tanto, la posibilidad de enseñar al jugador qué ocurrió.

**Mejoras:** mapear códigos conocidos a mensajes de juego, mostrar un correlation id corto para soporte y reservar el catch-all para fallos desconocidos. No revelar stack traces.

#### P2.6. `project_root()` depende de cwd o de una variable de entorno

`src/fraud_graph_arena/paths.py` busca contratos en `FGA_PROJECT_ROOT`, en el source checkout o en el cwd. Esto funciona en el repo y en el receta de imagen histórica porque fija `/app`, pero un wheel instalado en otra ruta puede fallar.

**Propuesta:** empaquetar un `runtime-assets` versionado o hacer obligatorio `FGA_PROJECT_ROOT` en deployments. Añadir un `startup_diagnostics` que liste las rutas encontradas y falle con un mensaje operativo, no con un `FileNotFoundError` profundo.

#### P2.7. Scripts y documentos de iteraciones anteriores funcionan como una segunda plataforma

El repositorio contiene muchos scripts de cualificación, importación, recreación y reportes históricos. Son valiosos como evidencia, pero no todos deben parecer parte del camino de arranque.

**Propuesta:** separar claramente:

```text
scripts/runtime/       # necesarios para ejecutar o verificar la demo
scripts/ops/            # publicación Databricks, destructive operations, recovery
scripts/archive/        # evidencia histórica no ejecutable por defecto
```

No borrar evidencia histórica; marcarla como `historical` y añadir un índice de comandos soportados.

## 5. Arquitectura objetivo recomendada

```text
                         ┌──────────────────────────────┐
                         │ React/Vite en el host          │
                         │ UI + screen state + UX         │
                         └──────────────┬───────────────┘
                                        │ HTTP/OpenAPI
                         ┌──────────────▼───────────────┐
                         │ FastAPI modular monolith       │
                         │ composition root               │
                         └───────┬───────────┬───────────┘
                                 │           │
                 ┌───────────────▼───┐   ┌──▼────────────────────┐
                 │ Application/domain │   │ Provider gateways      │
                 │ rounds, economy,   │   │ Genie, Databricks,     │
                 │ graph, resolution  │   │ local fallback          │
                 └───────────────┬────┘   └───────────┬────────────┘
                                 │                    │
                    ┌────────────▼─────────┐  ┌─────▼───────────────┐
                    │ PostgreSQL en runtime no soportado │  │ Databricks/Lakebase  │
                    │ mutable game state   │  │ public canonical data│
                    └──────────────────────┘  └──────────────────────┘
```

### 5.1 Responsabilidades

| Área | Autoridad | No debe hacer |
|---|---|---|
| React | Renderizar y enviar comandos | Decidir créditos, publicación, verdad o propietario |
| API | Validar input, auth context, orchestration | Leer directamente tablas de proveedor desde routers |
| Dominio | Reglas de ronda, economía, scoring y ética | Conocer psycopg, Databricks o HTTP |
| PostgreSQL | Estado mutable e idempotencia | Ser fuente canónica de la proyección pública |
| Databricks | Datos canónicos públicos, cualificación, analytics demostrable | Cerrar rondas o acceder a truth desde el jugador |
| Genie gateway | Compilar intención segura y normalizar resultados | Devolver directamente el payload de un proveedor |
| Case packages | Contenido versionado y proyección autorizada | Contener reglas ocultas que el frontend pueda descargar |
| Evaluator | Verdad protegida y scoring | Exponer columnas o archivos de truth |

## 6. Patrones de diseño que conviene aplicar

### 6.1 Ports and Adapters / Hexagonal Architecture

Ya existe parcialmente. Formalizar los puertos:

```text
domain/ports.py
  RoundStore
  EconomyStore
  SubmissionStore
  InvestigationStore
  CaseReadModel
  QueryProvider
  IdentityProvider
  Clock
  IdGenerator
  UnitOfWork
```

El dominio solo importa esos protocolos. PostgreSQL, SQLite, local filesystem, Databricks y Genie implementan adapters hermanos.

### 6.2 Unit of Work

Es la mejora de mayor valor técnico. La transacción de una acción de jugador debe abarcar round snapshot, ledger, resultado e idempotency record. Implementar primero para PostgreSQL y después un adapter SQLite de compatibilidad.

### 6.3 State Machine

La ronda ya tiene estados claros. Llevar las transiciones a una tabla/objeto que también describa comandos permitidos:

```text
CREATED       -> START
INTRO_PENDING -> COMPLETE_INTRO
ACTIVE        -> INVESTIGATE | SUBMIT
SUBMITTED     -> VIEW_CLOSING
```

La API debe preguntar a la policy qué comando está permitido, no repetir checks de estado en cada router.

### 6.4 Strategy + Factory para proveedores

`GenieApplicationService` debe recibir una `QueryProvider` elegida por `ProviderFactory`. La strategy decide si ejecuta local, SQL Databricks o Genie real. La policy de fallback debe estar en configuración, no en un `if` implícito.

### 6.5 Anti-Corruption Layer

La traducción entre la intención FGA y el dialecto/response de Databricks debe vivir en `providers/databricks`. El dominio nunca debe importar `DatabricksWarehouse`, `psycopg`, `databricks-sdk` ni nombres de tablas físicas.

### 6.6 Repository + Data Mapper

Conservar repositories, pero separar:

- SQL y conexión;
- mapeo row ↔ domain;
- política de idempotencia;
- transacción.

No usar herencia SQLite→Postgres para compartir implementación.

### 6.7 Policy / Specification

Crear objetos para:

- `RoundAccessPolicy`;
- `SafeProjectionPolicy`;
- `QueryCapabilityPolicy`;
- `EvidenceSubmissionPolicy`;
- `IdentityPolicy`.

Así se puede demostrar la regla detectivesca (“una similitud no es una acusación”) como policy testeable y no como texto disperso en UI.

### 6.8 Outbox solo para integración externa

No hace falta Kafka ni microservicios. Si una publicación Databricks o una telemetría externa debe dispararse tras un cambio local, guardar un outbox transaccional en PostgreSQL y procesarlo con un pequeño worker de maintenance. Para la demo puede permanecer síncrono, pero la frontera queda correcta.

## 7. Diseño de persistencia recomendado

### 7.1 Tablas operativas mínimas

```text
rounds
round_id, player_id, case_id, case_version, status, version, credits_remaining, binding...

idempotency_records
scope, owner_id, key, request_hash, status, response_json, created_at

economy_entries
entry_id, round_id, idempotency_record_id, type, amount, balance_after, status...

investigation_commands
command_id, round_id, idempotency_record_id, payload_json, result_json...

entity_resolution_runs
analysis_id, round_id, idempotency_record_id, result_json...

submissions
submission_id, round_id, idempotency_record_id, payload_json, score_json...

outbox_events
event_id, aggregate_id, type, payload_json, status, attempts, next_attempt_at...
```

### 7.2 Constraints imprescindibles

- `FOREIGN KEY` desde todas las entidades de partida hacia `rounds`.
- `UNIQUE(round_id, scope, idempotency_key)`.
- `CHECK(credits_remaining >= 0)`.
- `CHECK(version >= 1)`.
- `UNIQUE(case_id, case_version, release_id)` en bindings si aplica.
- índices por `round_id`, `created_at`, `status` y claves de replay.
- `TIMESTAMPTZ` UTC en PostgreSQL.
- JSON solo para payloads versionados; no esconder columnas de consulta frecuente dentro de JSON.

### 7.3 Pool y health

Usar un pool pequeño de psycopg creado en el composition root. El healthcheck debe tener dos endpoints:

- `/health/live`: proceso HTTP vivo, sin tocar PostgreSQL;
- `/health/ready`: configuración válida, migraciones al día y conexión PostgreSQL disponible.

El endpoint ready debe indicar `state_store=postgres`, `schema_version`, `databricks_capability` y `genie_mode` sin incluir secretos.

## 8. Diseño de Genie y Databricks para la charla

La demo debe ser honesta y visualmente interesante. Recomiendo tres escenas:

1. **Local fast path:** una pregunta cerrada se resuelve sin red para demostrar seguridad y resiliencia.
2. **Databricks SQL:** la misma intención produce el mismo plan read-only y se ejecuta en la proyección pública.
3. **Genie real:** una pregunta abierta se envía al proveedor, pero la respuesta pasa por el mismo guard y se marca con `actual_engine_run=true` solo si ocurrió realmente.

El contrato común debe mostrar:

```json
{
  "status": "COMPLETED",
  "execution_mode": "DATABRICKS_SQL",
  "actual_engine_run": true,
  "case_scope": {"case_id": "...", "case_version": "..."},
  "safe_schema": "fga-genie-public-v1",
  "rows": [],
  "safety": {"truth_tables_queried": false, "player_safe_only": true},
  "fallback_reason": null,
  "query_fingerprint": "..."
}
```

La UI debe hacer visible la diferencia entre:

- “el modelo entendió la pregunta”;
- “Databricks ejecutó una consulta”;
- “Genie resolvió una pregunta abierta”;
- “el juego evaluó una acusación”.

Son cuatro cosas distintas y esa distinción es precisamente el valor didáctico de la charla.

## 9. Plan de implementación por fases

### Fase 0 — estabilización y contrato de ejecución

1. Arreglar fixtures `settings` de iterations 14–16.
2. Separar tests SQLite y PostgreSQL.
3. Crear `.env.demo.example`, `.env.platform.example` y `.env.test.example`.
4. Reescribir orquestación histórica para PostgreSQL únicamente.
5. Hacer que `python -m fraud_graph_arena.runtime` use un modo explícito.
6. Regenerar OpenAPI y revisar la etapa `container-build` para que quede como comprobación de release/Databricks Apps, no como requisito del flujo local con runtime no soportado solo para PostgreSQL.
7. Conseguir `0 failed / 0 errors` en Python.

### Fase 1 — persistencia transaccional

1. Introducir pool y `UnitOfWork`.
2. Mover schema a migraciones únicas.
3. Añadir FK, constraints, índices y optimistic locking.
4. Convertir economía, submission e investigación a un commit por comando.
5. Probar replay concurrente con varias conexiones PostgreSQL.

### Fase 2 — frontera de proveedores

1. Crear `ProviderFactory` y capability report.
2. Separar `DatabricksQueryPort` de `DatabricksAdminPort`.
3. Sustituir subprocess en runtime por adapter SDK/connector; conservar CLI en `scripts/ops`.
4. Implementar `SafeQueryResultGuard` para toda respuesta Genie/SQL.
5. Añadir pruebas de respuesta maliciosa, truth leakage, scope mismatch, truncation y timeout.

### Fase 3 — rendimiento de datos

1. Cachear manifests y proyecciones inmutables por digest.
2. Generar índice de grafo público para el runtime.
3. Limitar lecturas Genie antes de materializar filas.
4. Medir cold start, warm start, cache hit, p95 de workspace y p95 de query.

### Fase 4 — experiencia de charla

1. Añadir panel Genie al tablero.
2. Mostrar proveedor y fallback.
3. Añadir una vista de “architecture receipt” con round binding, query fingerprint y safety contract.
4. Preparar tres comandos de demo reproducibles: local, Databricks SQL y Genie.
5. Ensayar la recuperación cuando Databricks no está disponible.

### Fase 5 — release y documentación

1. Generar tipos TS desde OpenAPI.
2. Ejecutar backend, frontend y PostgreSQL con comandos documentados.
3. Validar `orquestación histórica config`, migraciones y healthchecks en CI.
4. Ejecutar E2E contra el modo demo y una smoke read-only contra Databricks.
5. Etiquetar reports históricos como evidencia, no como comandos de runtime.

## 10. Criterios de aceptación

La arquitectura debe considerarse lista para la charla solo cuando se cumpla todo lo siguiente:

- `pytest` termina con cero fallos y cero errores; los skips están justificados y marcados.
- `orquestación histórica up -d postgres` deja PostgreSQL healthy sin construir la aplicación.
- FastAPI arranca en el host con el `.env.demo` y conecta a `127.0.0.1:55432`.
- El frontend abre una ronda sin duplicarla cuando se repite el request.
- Dos requests concurrentes con la misma idempotency key generan un solo cargo y un solo resultado.
- Un conflicto de versión devuelve `409` y no sobreescribe la partida.
- El smoke test de Databricks distingue `actual_engine_run=true` de fallback local.
- Una respuesta Genie que contiene una clave de truth es rechazada por el guard, incluso si el proveedor declara `player_safe_only=true`.
- El endpoint de readiness expone el modo activo y las capacidades sin secretos.
- El README describe exactamente el mismo flujo que orquestación histórica, `.env` y Playwright.
- OpenAPI y tipos TypeScript son generados desde la misma fuente.
- La demo puede continuar localmente y explica visualmente el fallback si Databricks o Genie no están disponibles.

## 11. Orden de prioridad final

| Prioridad | Acción | Motivo |
|---|---|---|
| P0 | Alinear modos, orquestación histórica, `.env` y arranque | Sin esto la demo puede no iniciar. |
| P0 | Reparar fixtures y contrato de tests | Sin suite fiable no se puede afirmar robustez. |
| P0 | Guard de respuestas Genie | Es frontera de seguridad y de credibilidad pública. |
| P1 | Unit of Work + optimistic locking | Evita corrupción de créditos y submissions. |
| P1 | Separar adapters PostgreSQL/SQLite y migraciones | Reduce deuda estructural y hace explicable la arquitectura. |
| P1 | Conectar de verdad el modo Databricks | Evita que la charla prometa una integración que solo existe en scripts. |
| P1 | Cache/índices de case-data | Hace la experiencia fluida y controla memoria. |
| P2 | Generar tipos, panel Genie y UX de errores | Mejora la demostración después de asegurar el núcleo. |
| P2 | Ordenar scripts históricos y añadir lint/type checks | Reduce carga cognitiva y mantenimiento posterior. |

## 12. Conclusión

La mejor versión de Fraud Graph Arena no es un juego completamente local ni un sistema distribuido de producción. Es un **laboratorio ejecutable de arquitectura de datos y seguridad aplicada al análisis de fraude**:

- PostgreSQL demuestra estado mutable e idempotencia.
- Databricks demuestra publicación canónica, proyección pública y SQL analítico.
- Genie demuestra lenguaje natural gobernado.
- El fallback local demuestra resiliencia y permite que la charla no dependa de la red.
- El juego detectivesco da un contexto memorable para explicar por qué la separación entre evidencia pública, hipótesis y verdad protegida importa.

Para conseguirlo no hace falta añadir microservicios, Kafka, Kubernetes ni un ORM pesado. Hace falta eliminar la ambigüedad entre los caminos existentes, hacer transaccional el núcleo mutable, validar todas las respuestas externas y automatizar la evidencia que ya se quiere contar en la charla.

## 13. Registro de revisión iterativa

Se revisaron las siguientes perspectivas sobre el estado actual: arranque y configuración, persistencia, transacciones, contratos API, Genie/Databricks, seguridad de proyecciones, rendimiento de case-data, frontend, runtime no soportado/operación, pruebas y release engineering.

El informe se redactó como propuesta arquitectónica, sin modificar la implementación funcional durante esta revisión. La suite completa sí se ejecutó y sus resultados están consignados arriba. No se pudo completar la comprobación frontend porque el entorno no tenía `node_modules` y TypeScript no pudo escribir sus artefactos incrementales. No se seleccionó un modelo inferior para una segunda revisión porque este entorno no expone selección/delegación de modelos.
