# Genie sobre Lakebase

## Objetivo

Lakebase es la fuente de verdad operacional y Genie es la interfaz de lenguaje natural. El Typewriter usa dos rutas:

```text
gramática cerrada → API del juego → LakebaseSqlBackend → fga_genie.genie_*
lenguaje abierto → API del juego → Genie Agent → Unity Catalog → Lakebase registrado → SQL Warehouse serverless
```

GraphFrames y Zingg son perfiles de interfaz configurables; no se ejecutan sus librerías.

## Preparación de Lakebase

Ejecutar [fga_genie_read_model_v1.sql](../../sql/lakebase/fga_genie_read_model_v1.sql) en una base separada del esquema de rondas y economía. El loader debe escribir únicamente la proyección publicada y segura, y activar una publicación por caso y versión en una transacción.

El registro en Unity Catalog debe exponer solo:

- `fga_genie.fraud_case_records`
- `fga_genie.fraud_relationships`
- `fga_genie.fraud_record_attributes`

No se deben adjuntar a Genie las tablas base ni las vistas internas `genie_*`.

## Unity Catalog y Genie Agent

Registrar el proyecto/branch Lakebase en Unity Catalog como catálogo de solo lectura y utilizar un SQL Warehouse serverless. Crear un Genie Agent con las tres vistas semánticas, comentarios de columnas, relaciones y consultas de ejemplo.

El Agent debe incluir instrucciones para:

- responder solo sobre registros y relaciones publicados;
- conservar `case_id` y `case_version` en cada consulta;
- no revelar SQL, claves de respuesta, culpables ni datos de evaluación;
- limitar resultados y pedir aclaración ante ambigüedad.

## Configuración del backend

Para desarrollo puede seguir usándose el perfil CLI:

```text
FGA_DATABRICKS_GENIE_PROFILE=fga
FGA_DATABRICKS_GENIE_SPACE_ID=<agent-id>
```

Para producción se recomienda OAuth M2M, sin credenciales en el frontend:

```text
FGA_DATABRICKS_GENIE_HOST=https://<workspace-host>
FGA_DATABRICKS_GENIE_SPACE_ID=<agent-id>
FGA_DATABRICKS_GENIE_CLIENT_ID=<service-principal-client-id>
FGA_DATABRICKS_GENIE_CLIENT_SECRET=<secret-store-reference>
FGA_DATABRICKS_GENIE_ALLOWED_TABLES=["<catalog>.fga_genie.fraud_case_records","<catalog>.fga_genie.fraud_relationships","<catalog>.fga_genie.fraud_record_attributes"]
```

El cliente HTTP usa OAuth client credentials y mantiene el token solo en memoria. Si no hay configuración HTTP completa, el backend no habilita Genie remoto.

## Defensas del backend

- La gramática local resuelve consultas cerradas sin LLM ni warehouse.
- Las consultas abiertas tienen timeout acotado y se pueden cancelar desde el Typewriter.
- Se exige `Idempotency-Key` por petición y se conserva la reserva económica.
- El SQL adjunto se acepta solo si es `SELECT`/`WITH`, no contiene DML, usa tablas permitidas y conserva el ámbito de caso/versión.
- Las filas, columnas y explicaciones se validan antes de llegar al jugador.
- Los saldos devueltos por el servidor actualizan el HUD; el cliente no es la fuente de verdad.

## Cualificación

Antes de habilitar el Agent en producción:

```powershell
python scripts/run_genie_databricks_qualification.py --profile fga --space-id <agent-id> --limit 45
```

El resultado debe revisarse por familias, incluidos prompts protegidos, inyección, otro caso, SQL solicitado, ausencia de `LIMIT`, timeout y warehouse no disponible. El repositorio no puede verificar el warehouse, el catálogo ni los permisos externos sin credenciales de Databricks.
