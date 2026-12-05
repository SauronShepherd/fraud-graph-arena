# FGA-09 y FGA-10: internals y emulaciones lite

La aplicación no lee resultados precalculados de GraphFrames o Zingg para resolver
las acciones del jugador. Usa solamente:

- registros publicados y sus atributos seguros;
- relaciones directas publicadas, que son evidencia de entrada del caso;
- `GraphFramesEmulator`, que deriva sus relaciones exactas en runtime;
- `ZinggEmulator`, que normaliza, bloquea y compara los registros en runtime.

Las tablas de `analytics/` y los artefactos publicados de candidatos/exact matches
se conservan como material de autoría, validación histórica o fixtures. No son la
fuente de ejecución de las acciones FGA-09/FGA-10.

## Qué hace GraphFrames internamente

GraphFrames representa un grafo con dos DataFrames: `vertices` y `edges`. Los
vértices tienen un identificador `id`; las aristas tienen `src` y `dst`, más sus
atributos. Las operaciones de triplets, motifs, BFS, PageRank, connected
components y Pregel se expresan como operaciones DataFrame y joins, no como una
lista mágica de relaciones almacenada de antemano. Véase la
[arquitectura oficial de GraphFrames](https://graphframes.io/01-about/02-architecture.html)
y la definición de [vertices, edges y triplets](https://graphframes.io/api/scaladoc/org/graphframes/GraphFrame.html).

La emulación local reproduce el slice útil para el juego:

1. valida identificadores y endpoints;
2. conserva las relaciones directas del caso;
3. lee únicamente `safe_attributes_json` de cada vértice;
4. normaliza campos estructurales (`device`, `device_id`, `ip`, `address`);
5. agrupa por `(campo, valor_normalizado)`;
6. genera pares no dirigidos mediante un self-join determinista;
7. descarta valores vacíos y grupos de infraestructura excesivamente grandes;
8. ejecuta los algoritmos acotados de FGA-10 sobre el grafo combinado.

Las aristas derivadas se identifican como `GF-LITE-*`, llevan familia
`GRAPHFRAMES_EXACT` y nunca se presentan como una identidad o veredicto de fraude.
El límite de grupos y aristas evita que un valor compartido por toda una población
convierta la emulación en una explosión cuadrática.

No se intenta fingir que Python ejecuta Catalyst, shuffles, checkpoints, GraphX o
Spark Connect. Es una emulación semántica y ejecutable del flujo de joins y
algoritmos que interesa explicar en el artículo.

## Qué hace Zingg internamente

Zingg separa conceptualmente dos modelos: un modelo de blocking que reduce el
espacio de comparación y un modelo de similitud que decide si un par pertenece a
la misma entidad. La propia documentación de Zingg describe esa separación y el
uso de entrenamiento para aprender ambos comportamientos.
[Zingg README](https://github.com/zinggAI/zingg/blob/main/README.md)

`ZinggEmulator` implementa un corte pequeño pero realista:

1. normaliza nombres, email, teléfono e identificadores;
2. excluye placeholders y campos no autorizados;
3. genera claves de blocking exactas para contacto/identificador y claves de
   apellido + inicial del nombre;
4. forma pares solamente dentro de esos bloques, con límite de tamaño;
5. compara igualdad de contacto e identificadores y similitud de nombres;
6. separa coincidencias exactas de candidatos que requieren revisión;
7. devuelve score, banda, acuerdos, desacuerdos y razones player-safe.

Esto ya no es un simple recorrido de todos contra todos, pero tampoco pretende
ser el modelo aprendido de Zingg. No implementa active learning, persistencia de
modelos, clustering aprendido, funciones de similitud configurables ni ejecución
Spark distribuida. Es precisamente el nivel lite que cabe dentro del juego y que
permite explicar el pipeline sin esconderlo detrás de CSV precalculados.

## Databricks serverless y ejecución local

El camino Spark real no es una dependencia válida del juego local. Spark local
requiere una JVM/Spark compatible y, en cada proceso frío, paga el arranque del
driver y la sesión. GraphFrames además necesita sus artefactos y extensión
compatibles con la versión concreta de Spark/Scala.

La restricción de serverless debe explicarse con precisión: Databricks serverless
usa arquitectura Spark Connect y no ofrece las APIs RDD/SparkContext; la
documentación de Databricks lista además GraphFrames entre las librerías no
disponibles mediante Databricks Connect. [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
 [Databricks Connect limitations](https://docs.databricks.com/aws/en/dev-tools/databricks-connect/python/limitations)

Por eso FGA mantiene tres conceptos separados:

- **motor real de laboratorio:** Spark/GraphFrames/Zingg, arrancado localmente y
  probado en un entorno compatible;
- **emulación lite del juego:** Python embebido, sin JVM, red ni proveedor externo;
- **posible backend futuro:** por ejemplo `zingg-duckdb`, que explora sustituir la
  ejecución Spark por un runtime local DuckDB con control de jobs, fases y límites.
  El proyecto externo todavía se trata como candidato experimental, no como una
  dependencia del juego. [zingg-duckdb](https://github.com/SauronShepherd/zingg-duckdb)

## Punto de ampliación

`GraphAnalyticsService` acepta un `GraphAnalyticsProvider` y usa
`GraphFramesEmulator` por defecto. `EntityResolutionService` acepta un
`ZinggProvider` y usa `ZinggEmulator` por defecto. Un proveedor real futuro debe
implementar únicamente el método del protocolo correspondiente y devolver el mismo
modelo de dominio; no debe filtrar DataFrames, sesiones Spark ni objetos SDK al
resto de la aplicación.

Las respuestas siguen marcando `actual_engine_run=false`: la emulación es real
como código ejecutado, pero no es una ejecución del producto GraphFrames o Zingg.
No hay configuración de Spark, Arrow, Spark Connect ni runtime persistente en esta
iteración.
