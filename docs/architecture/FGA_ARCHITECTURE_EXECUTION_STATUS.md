# Estado de ejecución del plan de arquitectura

## Alcance de esta iteración

Esta iteración ejecuta únicamente el plan local. Databricks, Lakebase y Genie
remoto quedan preparados como destinos futuros, pero no se han llamado ni
desplegado.

## Cambios aplicados

- PostgreSQL es el backend durable por defecto y se configura con
  `FGA_DATABASE_URL`.
- `storage.Database` concentra conexiones, transacciones y readiness.
- `storage.migrations` crea el esquema operativo completo en una única entrada.
- Rondas, economía, submissions, comandos e identidad usan adaptadores
  PostgreSQL que reciben la misma frontera `Database`.
- Los dobles de memoria se mantienen únicamente para pruebas unitarias y
  recorridos rápidos sin persistencia.
- Se eliminaron los adaptadores SQLite de producción y la migración SQLite.
- Compose arranca PostgreSQL antes de la web y la web se conecta por la red
  interna. El puerto de PostgreSQL no se publica por defecto porque el host
  Windows bloquea los puertos locales usados; la web se publica en `8000`.
- La imagen Docker instala `psycopg`, compila la SPA y arranca con PostgreSQL.
- El manifest de release referencia la migración PostgreSQL real.

## Evidencia local

- `python -m compileall -q src scripts`: correcto.
- `docker compose --profile postgres up -d --build web`: correcto.
- PostgreSQL Docker: `healthy`.
- `GET /api/v1/health/ready`: `ready`.
- Creación de `ACADEMY_T02` mediante la API con el contenedor PostgreSQL:
  correcta.
- `npm run typecheck`: correcto.
- `npm run build`: correcto.
- `scripts/fga18_observability_smoke.py`: `pass`.
- `scripts/fga19_release_smoke.py`: `pass`.
- `tests/integration/test_postgres_persistence.py` dentro de la red Docker:
  3 pasadas; cubre recomposición, replay idempotente, concurrencia con una
  sola carga y compensación de recibo cuando falla el cierre de la ronda.
- Colección completa: 351 pruebas descubiertas.
- Regresión local seleccionada inicial: 79 pasadas y 9 omitidas; las omitidas
  son probes de reinicio/concurrencia que requieren ejecutar el test runner
  dentro de la red Docker.
- Regresión local posterior de releases, Genie local y contratos de iteración
  20/21: 31 pasadas y 3 omitidas.
- Regresión backend local seleccionada ampliada: 105 pasadas y 9 omitidas.
- Batería local global (excluyendo Databricks e integración Docker) alcanzó 233
  pasadas y 6 omitidas antes de un fallo de contrato de T03; tras corregir el
  intérprete de finales, T03 y la regresión de Genie local pasan de nuevo.
- Regresión posterior de paquetes y Genie: 9 pasadas.
- Suite web Vitest: 27 archivos y 76 pruebas pasadas.
- `npm run typecheck` y `npm run build`: correctos.
- La protección del tablero frente a respuestas obsoletas de expansiones se
  verificó mediante typecheck, build y la suite web.
- Playwright local: 7 pruebas visuales del tablero y del walking skeleton
  pasadas en escritorio, portátil y retrato, incluyendo zoom, reduced motion,
  arte decorativo ausente, grafo poblado y refresh.
- Recorrido local completo de juego: 13/13 casos de Academy, Puppy, Adult Dog
  y Senior Dog abiertos, jugados y cerrados desde el navegador.
- Se corrigió el hallazgo de carreras de expansión del tablero (F11): cada
  solicitud tiene un `AbortController` y una secuencia; una respuesta vieja no
  puede reemplazar el grafo vigente y las solicitudes se cancelan al cambiar
  de ronda o desmontar la pantalla.
- El evaluador ya no consulta `truth/test_scenarios.csv` en producción: los
  escenarios dorados se habilitan únicamente al construir el servicio con
  `environment=test`, mientras que el runtime productivo usa el cálculo del
  envío. La migración completa a un intérprete de `ending_rules.csv` sigue
  pendiente.
- F05 queda corregido en la composición: el proveedor mantiene la proyección
  publicada completa como universo autorizado y aplica el límite solo en la
  proyección inicial del workspace; `expand` puede alcanzar vecinos publicados
  que no cabían en la primera ventana, sin acceder a truth ni a datos no
  publicados.
- Graph Analytics conserva ese universo autorizado, pero aplica su propio
  límite de salida de 700 aristas y marca el resultado como parcial con el
  recuento omitido antes de serializar la respuesta HTTP.
- F03 queda cubierto en la frontera HTTP local: producción exige `X-Player-ID`
  al crear y acceder a una partida, y una dependencia común verifica que el
  principal sea propietario antes de cualquier lectura o mutación por
  `round_id`. La regresión de aislamiento entre Alice y Bob pasa.
- `compileall` y `git diff --check`: correctos.
- La batería completa aún no se declara verde: contiene pruebas históricas
  lentas y recorridos que requieren aislar/ordenar el entorno.

## Pendiente antes de declarar cerrado el plan

- Añadir al probe Docker la inyección de fallo entre escrituras y rollback
  transaccional explícito; los escenarios de reinicio, idempotencia y
  concurrencia ya pasan.
- Sustituir completamente las pruebas históricas omitidas por esos tests de
  integración, sin perder cobertura.
- Recorrer los 13 paquetes y los flujos visuales locales con Playwright contra
  el artefacto web y una base aislada.
- Completar F01 con la cobertura de todas las expresiones futuras que puedan
  aparecer en `ending_rules.csv`; el intérprete actual cubre el vocabulario de
  los 13 paquetes y la dependencia directa de escenarios QA en producción ya
  está retirada.
- Ampliar la matriz de regresión de expansión para cubrir cada familia de
  dificultad y conectar `X-Player-ID` con el proveedor de identidad real del
  despliegue cuando se configure.
- Completar la autorización transversal de partidas y la evaluación basada en
  reglas/evidencia, que son cambios de producto independientes de PostgreSQL.
- No se ha ejecutado ninguna comprobación remota en Databricks por decisión de
  alcance de esta iteración.
