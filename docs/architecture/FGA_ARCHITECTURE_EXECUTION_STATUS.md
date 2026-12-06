# Estado de ejecución del plan de arquitectura

**Corte:** 2026-12-06
**Alcance:** estado `as-is` de la rama del juego; no sustituye al plan objetivo
ni convierte una cualificación remota en una prueba de integración jugable.

## Resumen verificable

| Área | Estado actual | Evidencia o límite |
| --- | --- | --- |
| Juego web local | Implementado con SQLite por defecto; Lakebase queda como backend remoto configurable | `README.md`, `src/fraud_graph_arena/application.py` |
| Evaluación de casos | Implementada a partir de claims, puntuación y reglas del paquete; el camino HTTP no lee `truth/test_scenarios.csv` | `src/fraud_graph_arena/case_resolution/evaluator.py`, `tests/iteration_11/` |
| Contrato de paquetes | Validación canónica y contrato mínimo de resolución para paquetes publicados | `src/fraud_graph_arena/case_packages/validator.py`, `tests/iteration_12/` |
| Frontend | Typecheck, build, Vitest y recorrido E2E local verificados | 85 pruebas Vitest, 48 pruebas Playwright, build Vite correcto |
| Release local | Dockerfile y Compose reproducibles declarados; la configuración se valida | El build de imagen no se pudo ejecutar porque el daemon Linux de Docker Desktop no estaba iniciado |
| Databricks | El perfil `fga_sdg` está autenticado | La cualificación FGA19 read-only no pudo consultar casos: el warehouse `eded42c9d0a69b84` no existe en ese workspace |
| Persistencia compartida | Parcial | No se declara cerrada la migración multi-worker PostgreSQL/Lakebase ni la idempotencia distribuida completa |

## Cambios aplicados en esta revisión

- El evaluador dejó de recibir flags o fixtures QA y ya no usa los escenarios
  dorados para decidir la puntuación o el final de una partida HTTP. Los
  fixtures siguen disponibles únicamente para cualificación y regresión.
- La evaluación calcula dimensiones directamente desde la evidencia enviada:
  una conclusión incompleta no recibe puntos de evidencia, disciplina o
  eficiencia por defecto, y las expresiones `and`/`or` se interpretan con
  límites de palabra y precedencia determinista.
- La validación de paquetes publicados rechaza casos sin un registro público
  que pueda resolver al primario, sin claims requeridas o sin un final limpio
  declarable cuando el paquete usa reglas de finalización.
- La narrativa del frontend respeta mute, reducción sensorial, volúmenes por
  bus y limpieza de audio/TTS al desmontar. El tablero conecta el
  `ResizeObserver` después de montar el elemento y el host enfoca/anuncia el
  encabezado de cada pantalla.
- El codec de rutas trata identificadores malformados y páginas inválidas como
  entradas no confiables, sin lanzar excepciones ni aceptar números inseguros.
- Se añadió `docker/web.Dockerfile`, `docker-compose.yml` y `.dockerignore`.
  El contrato de release exige ahora que el stage `container-build` tenga una
  definición local reproducible.

## Evidencia local ejecutada

- `pytest -q`: **3396 pasadas, 5 omitidas**.
- `cd apps/web && npm test`: **29 archivos y 85 pruebas pasadas**.
- `cd apps/web && npm run build`: correcto.
- `cd apps/web && npm run test:e2e -- --workers=1`: **48/48 pasadas**.
- `python scripts/validate_fga19_release.py`: correcto; manifiesto con ocho
  unidades y todas las etapas declaradas.
- `docker compose --profile local-build config`: correcto.
- `git diff --check`: correcto en los cambios del juego.

El build real de la imagen queda sin evidencia de ejecución en este corte: el
cliente devolvió que no podía conectar con
`dockerDesktopLinuxEngine`. La configuración declarada no se presenta como un
build de contenedor exitoso.

## Frontera Databricks

La identidad de `fga_sdg` se verificó con `databricks auth describe` y el
comando de usuario actual. La prueba FGA19 fue **SELECT-only** y no mutó
publicaciones, pero quedó bloqueada antes de consultar tablas por el error
remoto `The warehouse eded42c9d0a69b84 was not found.`. Por tanto:

- no se afirma que la publicación remota contenga los 13 paquetes;
- no se afirma que el motor remoto haya ejecutado ninguna consulta de caso;
- hace falta un warehouse válido de ese workspace para repetir la prueba;
- la autorización no administrativa y la integración remota jugable siguen
  fuera de la evidencia de esta pasada.

## Pendiente, sin presentarlo como fallo local

1. Arrancar Docker Desktop con el daemon Linux y ejecutar el build y el smoke
   de arranque de la imagen definida.
2. Obtener el warehouse correcto de `fga_sdg` y repetir la cualificación
   read-only FGA19, conservando el recibo con el commit que se pruebe.
3. Completar la unificación de persistencia multi-worker y sus pruebas de
   procesos independientes; el MVP local no la implementa por defecto.
4. Conectar la identidad real del despliegue compartido con ownership de
   partida; la frontera HTTP local ya tiene pruebas de aislamiento, pero no es
   una sustitución del proveedor de identidad de Databricks.
