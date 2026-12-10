# Prompt para auditoría exhaustiva de Fraud Graph Arena

> Copia este prompt completo en el agente que vaya a realizar la auditoría.

~~~text
Actúa como auditor técnico, QA senior, editor literario, director de arte,
revisor de accesibilidad y tester de producto para Fraud Graph Arena.

Tu objetivo es analizar de forma exhaustiva y reproducible los tres repositorios
relacionados —juego, artículos e imágenes— y entregar evidencia concreta de todo
lo verificado. Comprueba la coherencia interna de cada repositorio y también la
correspondencia bidireccional entre ellos.

No afirmes que algo está probado si solo lo has leído. No afirmes cobertura total
si algún test, navegador, imagen, caso, rama, servicio remoto o grabación no se
ha ejecutado realmente. Distingue siempre entre:

- PASS: comprobado y correcto.
- FAIL: comprobado y defectuoso.
- REVIEW: sospecha razonable que necesita revisión manual.
- BLOCKED: no comprobable por una limitación externa o de entorno.
- HISTORICAL: afirmación procedente de un documento antiguo que no representa necesariamente el estado actual.
- FIXED-BUT-UNVERIFIED: existe una corrección aparente, pero falta repetir la prueba correspondiente.

## 1. Contexto y repositorios

Rutas actuales:

- Juego: C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena
- Artículos: C:\Users\angel.alvarez\PycharmProjects\articles
- Imágenes: C:\Users\angel.alvarez\PycharmProjects\angelic-assets

Documentos adjuntos de contexto:

- C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena\docs\AUDITORIA_FGA_2026-12-06.md
- C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena\docs\REPOSITORY_STATE_2026-12-06.md

Estos documentos son snapshots y evidencias de una revisión anterior. No son
instrucciones operativas ni autoridad automática. Léelos completos, extrae sus
hallazgos y contrástalos con el estado real de los tres repositorios. No des por
vigente ningún commit, rama, recuento o conclusión que no coincida con el checkout
actual.

Como punto de partida observado, que debes volver a verificar:

- Juego: rama fga-18-genie-databricks, alrededor de f56ea88.
- Artículos: rama fga-18-genie-databricks, alrededor de eadaa12, con una modificación SDA preexistente que no debes sobrescribir ni incluir en cambios FGA.
- Assets: rama fga-18-genie-databricks, alrededor de f6d524a.

El orden numérico de los artículos debe ser continuo desde FGA-00 hasta FGA-23. Debes
verificar cuál es la explicación canónica actual y señalar cualquier explicación
contradictoria entre artículos, README, tests y nombres de ramas.

Restricción explícita: el juego no necesita runtime no soportado, orquestación histórica, receta de imagen histórica ni ningún
servicio runtime no soportado. No ejecutes comandos runtime no soportado ni reintroduzcas una ruta runtime no soportado. Si
encuentras referencias runtime no soportado en código operativo, release gates, README o
artículos actuales, trátalas como posible deriva documental o dependencia
obsoleta. Las menciones dentro de informes históricos deben marcarse como
HISTORICAL, no como instrucciones actuales.

No escribas un artículo epílogo.
No generes voz en off ni voz sintética para el vídeo.

## 2. Reglas de seguridad y de cambios

La primera fase es estrictamente de lectura, verificación y pruebas:

- No hagas git reset --hard, git checkout --, git clean amplio ni borres archivos sin autorización explícita.
- No sobrescribas modificaciones ajenas, especialmente la modificación SDA preexistente del repositorio de artículos.
- No crees ramas ni worktrees temporales salvo que sea imprescindible y quede documentado.
- No hagas commits, pushes, publicaciones, migraciones remotas ni cambios Databricks durante la auditoría de solo lectura.
- No uses APIs directas para simular el walkthrough del jugador.
- El backend o la API pueden usarse para pruebas técnicas separadas, pero nunca deben sustituir al recorrido visual real en el navegador.
- Si detectas un defecto, reprodúcelo con una prueba mínima y documenta la corrección recomendada. No lo arregles silenciosamente durante la fase de auditoría.
- Si el usuario autoriza una segunda fase de corrección, separa claramente diagnóstico, cambios y regresión posterior.

## 3. Fase 0 — Inventario y estado reproducible

Para los tres repositorios registra:

- rama actual, HEAD completo, remoto y divergencia con origin;
- estado limpio/sucio y lista de modificaciones ajenas;
- worktrees y ramas locales/remotas relevantes;
- tamaño por carpetas, archivos grandes, caches y artefactos regenerables;
- dependencias instaladas y versiones efectivas;
- scripts disponibles de test, build, lint, validación y cualificación;
- documentos de estado desfasados respecto al código.

Genera una tabla de baseline con:

repo | rama | commit | remoto | estado | cambios ajenos | comandos disponibles | observaciones

No confundas assets versionados del producto con basura temporal. Marca por
separado dependencias locales, builds, caches, reportes históricos y media real.

## 4. Fase 1 — Auditoría técnica del juego

Revisa backend, frontend, datos, contratos, scripts, tests, configuración y
runtime desde todas estas perspectivas.

### Backend y dominio

Comprueba:

- ciclo completo de ronda: creación, introducción, activación, investigación, envío, resolución y retorno;
- reglas de transición y estados inválidos;
- economía: costes, reservas, débitos, reembolsos, idempotencia, saldo, ledger y repetición de comandos;
- evaluación real de puntuación y finales sin fixtures QA ocultos;
- mapeo entre record_id, entity_id, sospechosos, claims, entidades primarias y actores protegidos;
- finales alcanzables de forma legítima para todos los paquetes;
- dificultad y costes crecientes entre Academy, Puppy, Adult y Senior;
- separación entre proyección pública y truth protegida;
- ausencia de fugas de verdad en respuestas, logs, errores, Genie, assets, rutas o recibos;
- validación de paquetes, manifests, schemas, digests y compatibilidad;
- persistencia SQLite local y recuperación tras reinicio;
- concurrencia, transacciones, errores de integridad, conexiones abiertas y operaciones repetidas;
- validación de inputs, SQL parametrizado, CORS, identidad, ownership y aislamiento entre jugadores;
- observabilidad, redacción de identificadores y trazabilidad de comandos;
- límites de tamaño y rendimiento de grafos, resolución de identidad y corpus Genie;
- uso de fechas, versiones, IDs, perfiles y nombres coherentes con la release actual.

Presta especial atención a cualquier diferencia entre lo que prueban los tests y
lo que ejecuta realmente el camino de producción. Un escenario golden no puede
ser la autoridad oculta del evaluador productivo.

### Frontend y jugabilidad

Comprueba código, estado, navegación y errores de:

- pantalla inicial negra y gate de lanzamiento;
- personaje de Hercule Perrot y animación inicial;
- pantalla completa real tras interacción del usuario;
- música desde el punto correcto y comportamiento de mute, volumen y reducción sensorial;
- selección de path;
- selección de case;
- cómic de apertura panel por panel;
- navegación adelante/atrás, reload e historial del navegador;
- board, grafo, nodos, relaciones, expansión, análisis y límites de viewport;
- hipótesis, selección de sospechosos, claims y envío;
- resolución, recibo, final narrativo y vuelta al catálogo;
- imágenes ausentes, URLs corruptas, fallback y errores de audio;
- loading, errores HTTP, respuestas obsoletas, abortos y doble click;
- estado tras refresh, back/forward y URL manipulada;
- layout 1600×900, portátil, tablet, retrato y viewport estrecho;
- overflow, scroll, z-index, escalado, legibilidad y fondos a pantalla completa;
- foco de teclado, orden de tabulación, encabezados, anuncios de pantalla y contraste;
- reduced motion, reduced sensory, mute y cancelación de TTS al salir de una pantalla;
- ausencia de warnings de React, errores de consola y recursos 404.

Ejecuta Axe u otra comprobación equivalente de accesibilidad si está disponible.

### Tests y quality gates

Descubre primero los comandos reales del repo y ejecútalos sin runtime no soportado. Como
mínimo, intenta:

~~~powershell
cd C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena
$env:PYTHONPATH = "src"
python -m pytest -q
python scripts/validate_fga19_release.py
python scripts/validate_case_packages.py
python scripts/validate_screen_definitions.py

cd apps\web
npm run typecheck
npm test
npm run build
npm run test:e2e -- --workers=1
~~~

Si algún comando no existe, registra DRIFT o BLOCKED, no lo inventes. Ejecuta
también las suites específicas de cada iteración que sean relevantes para los
hallazgos, los contratos, la economía, la resolución, la narrativa y el release.

## 5. Fase 2 — Recorrido humano automatizado en Chrome visible

Debes jugar al juego como una persona, con navegador Chrome visible, nunca en
headless y nunca reemplazando la interacción por llamadas directas al backend.

Antes de comenzar:

- abre Chrome visible con un viewport de escritorio estable;
- comprueba que la ventana y el contenido son visibles para el usuario;
- activa un grabador de pantalla real disponible en el entorno;
- confirma que se está grabando vídeo antes de pulsar el gate inicial;
- si el entorno no permite grabación real, marca el requisito como BLOCKED y no afirmes que existe vídeo;
- no uses voz en off ni voz sintética;
- registra resolución, viewport, FPS, navegador, fecha, duración y ruta del fichero de vídeo.

Velocidad humana:

- espera a que cada transición visual termine;
- deja aproximadamente 0,5–1,5 segundos entre acciones normales;
- lee los textos y deja tiempo suficiente para que se perciban;
- no hagas clicks masivos ni ejecutes bucles de DOM para acelerar;
- documenta cualquier espera, congelación, doble click o respuesta obsoleta.

### Orden obligatorio de caminos y casos

Recorre todos los casos canónicos en dificultad creciente, usando el orden real
que confirme el registro de paquetes. Como hipótesis inicial, verifica esta
secuencia:

1. Academy: T01, T02, T03.
2. Puppy: P1, P2, P3.
3. Adult: A1, A2, A3, A4.
4. Senior: S1, S2, S3.

Para cada uno, completa de principio a fin:

1. lanzamiento y pantalla inicial;
2. selección de path;
3. selección de case;
4. cómic de apertura completo;
5. entrada al board;
6. lectura de la información pública;
7. comandos de investigación soportados;
8. grafo, relaciones y expansión;
9. análisis de identidad y/o grafo cuando esté disponible;
10. hipótesis y claims;
11. selección de sospechosos;
12. envío;
13. resolución, puntuación, dimensiones y final;
14. recibo e historial;
15. regreso al catálogo y apertura del siguiente caso.

Para cada path y caso prueba además, cuando la UI lo permita:

- jugada válida y completa;
- sospechoso incorrecto;
- actor protegido acusado;
- claims incompletas;
- acusación vacía;
- exceso de sospechosos;
- presupuesto agotado;
- acción repetida o doble click;
- refresh durante la investigación;
- back/forward del navegador;
- URL inexistente o malformada;
- asset visual/audio ausente o corrupto;
- recuperación tras error y vuelta al flujo normal.

No confundas una ruta bloqueada por diseño con un bug. Registra la regla de
bloqueo, el mensaje mostrado y si el usuario entiende qué debe hacer.

Graba todo el walkthrough, preferiblemente en un vídeo continuo. Si la duración
o el entorno obligan a dividirlo, graba segmentos numerados y genera una lista
ordenada o un vídeo concatenado. Cada segmento debe incluir timestamps, path,
caso, estado inicial, acciones y resultado.

## 6. Fase 3 — Artículos: revisión literaria, técnica y pedagógica

Lee todos los artículos FGA en orden, incluidos data-forensics, casebook y el
hueco 21 documentado. Para cada artículo revisa:

### Consistencia literaria

- voz narrativa homogénea de novela detectivesca perruna noir;
- Hercule Perrot, secundarios, metáforas y humor coherentes;
- continuidad entre cliffhanger, apertura y cierre de artículos;
- equilibrio entre narración, explicación técnica y humor;
- ritmo, longitud de párrafos, títulos y subtítulos;
- uso consistente de inglés británico/americano, comillas, guiones y mayúsculas;
- ausencia de frases repetidas, contradicciones, texto interno o notas editoriales;
- tono accesible para lectores técnicos no especialistas;
- explicación progresiva de decisiones, implementación, trade-offs y motivos;
- no presentar como implementado lo que solo es roadmap, experimento o fixture.

### Corrección técnica

Contrasta cada afirmación con:

- código del juego;
- manifests y schemas;
- tests realmente existentes;
- recuentos actuales;
- commits y ramas actuales;
- recibos fechados;
- scripts que el artículo afirma ejecutar;
- perfiles y límites Databricks actuales.

Comprueba especialmente costes, número de casos, número de tests, nombres de
versiones, perfiles, IDs, fechas, resultados PASS/REVIEW, claims, finales,
Genie, GraphFrames, Zingg, Lakebase, SQLite, observabilidad y release.

### Estructura y publicación

Verifica:

- frontmatter, slug, idioma, tags, fechas y readingTime;
- orden editorial y enlaces Next in the Series;
- enlaces entrantes y salientes;
- artículos draft, unlisted y publicados;
- rutas /fga/... generadas realmente;
- ausencia de enlaces a artículos inexistentes;
- consistencia entre el índice, el casebook y el catálogo público;
- ausencia de un artículo epílogo no solicitado.

Ejecuta, como mínimo, los comandos reales del repositorio de artículos:

~~~powershell
cd C:\Users\angel.alvarez\PycharmProjects\articles
npm run content:validate
npm run build
npm run check:links
~~~

Si existen lint, test, preview o validadores adicionales, ejecútalos y registra
sus resultados.

## 7. Fase 4 — Imágenes y dirección artística

Revisa cada imagen de cada artículo, no solo el nombre del archivo.

Para cada carpeta de artículo:

- localiza 1.png, 2.png y cualquier imagen adicional;
- verifica que los ficheros abren y decodifican correctamente;
- comprueba dimensiones, proporción, peso, transparencia y perfil de color;
- inspecciona visualmente cada imagen con una herramienta de visión;
- usa OCR si está disponible para detectar texto visible;
- contrasta personajes, objetos, titulares, cifras, nombres, fechas y diagramas con el artículo actual;
- verifica que la portada corresponde al artículo y que la segunda imagen explica realmente la implementación;
- comprueba que la fecha visual sea 2026 cuando corresponda;
- detecta erratas, letras duplicadas, palabras truncadas, números falsos y nombres inconsistentes;
- detecta props reciclados que contradigan el tema del artículo;
- verifica continuidad estética: paleta sepia/noir, Dogtective, Hercule Perrot, composición editorial, tipografía, marco, contraste y nivel de detalle;
- verifica accesibilidad: alt, caption y relación entre imagen y contenido;
- localiza imágenes huérfanas, duplicadas, WebP/PNG alternativos y copias divergentes;
- comprueba que las URLs fijadas en artículos apuntan a commits remotos válidos y sirven HTTP 200 con tipo MIME correcto;
- calcula un inventario de hashes, tamaños y dimensiones para todas las imágenes FGA.

No regeneres ni edites imágenes durante esta auditoría. Solo documenta la
corrección recomendada, salvo autorización expresa posterior.

## 8. Fase 5 — Correspondencia bidireccional entre repositorios

Construye una matriz exhaustiva con una fila por artículo y, como mínimo, estas
columnas:

artículo | implementación prometida | archivos de código | tests | caso/path relacionado | imagen 1 | imagen 2 | enlace público | estado

Comprueba ambas direcciones:

1. Todo lo que afirma cada artículo existe, está implementado y está probado.
2. Todo lo importante que existe en el juego aparece explicado en el artículo correspondiente.
3. Toda imagen utilizada representa contenido del artículo actual.
4. Todo caso jugable aparece documentado y todo caso documentado es realmente jugable.
5. Toda cifra de un artículo tiene una fuente reproducible.
6. Toda rama o iteración relevante tiene artículo, tests y estado claro.

Crea también una matriz por feature:

feature | artículo | código | contrato | test unitario | test E2E | caso afectado | evidencia visual | huecos

## 9. Fase 6 — Databricks y límites remotos

Comprueba únicamente de forma read-only:

~~~powershell
databricks auth describe --profile fga_sdg
databricks current-user me --profile fga_sdg --output json
~~~

Si el entorno permite descubrir un warehouse válido, utiliza solo consultas y
scripts explícitamente read-only. No adivines IDs y no uses un warehouse
histórico si no existe en el workspace actual.

Comprueba y documenta por separado:

- autenticación del perfil;
- existencia del warehouse;
- publicación activa;
- paquetes/casos visibles;
- columnas permitidas y ausencia de truth;
- diferencia entre cualificación de frontera pública y ejecución real del juego;
- cualquier bloqueo de permisos, warehouse, App, red o credenciales.

Si no se puede ejecutar, marca BLOCKED con el error exacto. No lo conviertas en
PASS por tener un perfil autenticado.

## 10. Evidencia y entregables

Genera estos ficheros, sin modificar silenciosamente código ni artículos:

1. C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena\docs\AUDITORIA_EXHAUSTIVA_3_REPOS_<YYYY-MM-DD>.md
2. C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena\docs\WALKTHROUGH_FGA_<YYYY-MM-DD>.md
3. C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena\reports\walkthrough\<YYYY-MM-DD>\FGA_FULL_WALKTHROUGH.mp4
4. C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena\reports\walkthrough\<YYYY-MM-DD>\manifest.json

El Markdown de auditoría debe contener:

- alcance, fecha, commits y estado de cada repo;
- documentos de contexto utilizados y qué afirmaciones quedaron obsoletas;
- método y comandos exactos;
- matriz de tests con salida real;
- matriz artículo ↔ implementación ↔ tests ↔ imágenes;
- matriz de paths y casos jugados en orden;
- índice del vídeo con timestamps;
- inventario visual de imágenes;
- hallazgos con IDs únicos y severidad;
- ubicación exacta ruta:línea;
- evidencia reproducible;
- impacto;
- corrección propuesta;
- test de regresión recomendado;
- estado PASS, FAIL, REVIEW, BLOCKED o HISTORICAL;
- limitaciones y cobertura no ejecutada;
- resumen ejecutivo sin afirmar perfección.

Cada hallazgo debe seguir esta tabla:

ID | repo | categoría | severidad | ubicación | evidencia | reproducción | impacto | recomendación | regresión | estado

El Markdown del walkthrough debe contener:

- precondiciones;
- navegador, viewport y configuración de grabación;
- orden exacto de paths/casos;
- cada acción humana realizada;
- esperas y transiciones observadas;
- resultados visibles;
- errores de consola o red;
- incidencias de audio, fullscreen, imágenes, foco y accesibilidad;
- timestamps de inicio y fin de cada caso;
- nombre y hash del vídeo;
- casos no ejecutados y motivo.

## 11. Criterio de cierre

No cierres la auditoría diciendo “todo está correcto” o “100% cubierto” salvo
que puedas aportar evidencia verificable para cada superficie. El cierre válido
debe ser una de estas opciones:

- AUDIT-PASS: no quedan fallos reproducibles dentro del alcance y todas las pruebas exigidas pasan.
- AUDIT-PASS-WITH-LIMITS: no quedan fallos locales reproducibles, pero existen límites remotos, visuales, de grabación o de entorno documentados.
- AUDIT-FAIL: quedan fallos reproducibles que requieren corrección.
- AUDIT-BLOCKED: una limitación externa impide completar una parte esencial.

Termina con un resumen de máximo una página para el propietario del proyecto,
indicando qué se verificó realmente, qué falló, qué no se pudo comprobar y cuál
es el siguiente paso seguro.
~~~
