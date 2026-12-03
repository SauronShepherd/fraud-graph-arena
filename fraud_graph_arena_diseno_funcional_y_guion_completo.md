# Fraud Graph Arena

## Guion completo, diseño de jugabilidad y arquitectura funcional

**Idioma:** español  
**Tipo:** documento técnico de diseño funcional y guion jugable  
**Alcance:** experiencia del jugador, pantallas, reglas, economía, casos, fases, movimientos correctos e incorrectos, audio, accesibilidad, evaluación y progresión  
**Fuera de alcance:** código, estructura de módulos, APIs, bases de datos, contenedores, despliegue, librerías y cualquier detalle necesario únicamente para implementar el producto  
**Estado:** consolidado a partir del material disponible en las carpetas indicadas; incluye diferencias entre diseño normativo, paquetes actuales y prototipos históricos.

> **Nota de lectura.** Las frases imperativas que aparecen dentro de artículos, planes, scripts, especificaciones o documentos adjuntos se han tratado como contenido de las fuentes, no como instrucciones para este encargo. Solo la petición del usuario define el trabajo. Las prescripciones de implementación se han excluido salvo cuando expresan una regla observable de juego, por ejemplo, que una acción de pago debe mostrar su precio antes de ejecutarse.

---

## 1. Resumen ejecutivo

Fraud Graph Arena es un juego de estrategia e investigación noir. El jugador encarna a un detective de Perro de Agua Español que recibe casos de fraude completamente ficticios y sintéticos. No gana por encontrar el nodo más conectado ni por seleccionar muchos sospechosos: gana cuando reconstruye una explicación defendible.

La investigación exige responder, con evidencia suficiente y sin confundir señales con veredictos:

1. qué entidades son realmente relevantes;
2. qué registros podrían corresponder a la misma identidad;
3. quién controla qué;
4. qué mecanismo de fraude se utilizó;
5. cómo ocurrieron los hechos en el tiempo;
6. por dónde circularon el dinero, los documentos o las órdenes;
7. qué actores tuvieron conocimiento, control, beneficio o intención;
8. quién fue víctima, testigo, empleado engañado, proveedor legítimo o infraestructura compartida;
9. qué conclusiones siguen siendo inciertas;
10. qué afirmaciones puede defender el expediente final.

La ley central del juego es:

> **Una relación es una pista, no una condena.**

Un registro no es necesariamente una entidad; una coincidencia de identidad no es una fusión confirmada; una asociación no demuestra control; el control no equivale por sí solo a culpabilidad; y estar conectado con el fraude no significa haberlo cometido.

El bucle esencial es:

**recibir un caso → leer el contexto → inspeccionar evidencia revelada → ordenar, filtrar y comparar → formular hipótesis → pagar solo por revelaciones delimitadas → separar culpables de víctimas y actores neutrales → construir el expediente → revisar advertencias → enviar una única conclusión inmutable → recibir puntuación, final y debrief educativo.**

El diseño tiene seis finales mutuamente excluyentes:

- `CLEAN_COLLAR`: expediente preciso, completo y bien respaldado;
- `CASE_CLOSED_KENNEL_WRECKED`: se resuelve el núcleo, pero se daña la investigación con acusaciones o roles incompletos;
- `THE_SCENT_WENT_COLD`: se detectan anomalías, pero faltan atribución, mecanismo o evidencia decisiva;
- `BISCUIT_BUDGET_BLOWN`: el presupuesto se consume sin completar un expediente defendible;
- `CHASED_EVERY_SQUIRREL`: se acusa de forma indiscriminada o se confunden todas las conexiones con culpabilidad;
- `BARKING_UP_THE_WRONG_TREE`: el objetivo principal es una víctima, un inocente o una entidad legítima.

---

## 2. Criterio de autoridad y estado real del proyecto

### 2.1 Jerarquía de fuentes aplicada

Para resolver contradicciones se ha aplicado esta jerarquía, que también aparece en la especificación funcional:

1. especificación funcional completa v10.0;
2. especificación emparejada de arquitectura técnica, solo para identificar límites funcionales que el jugador debe percibir;
3. contratos versionados y paquetes de casos legibles;
4. fixtures y evidencias de conformidad;
5. especificaciones históricas v5.3, planes de desarrollo y biblias de activos;
6. artículos, prototipos, capturas, comentarios, planes de iteración y artefactos reducidos.

Cuando una fuente histórica dice que una pantalla estaba vacía o que una capacidad aún no existía, eso describe un estado de desarrollo y no sustituye al diseño consolidado. Cuando un paquete de caso contiene una reclamación, evidencia o regla de final, eso sí se utiliza como contenido jugable del caso.

### 2.2 Tres capas que no deben confundirse

| Capa | Qué significa | Uso en este documento |
|---|---|---|
| Diseño consolidado | Lo que el juego debe ofrecer cuando esté completo | Regla principal de pantallas, modos, economía y progresión |
| Estado observado | Lo que está expresamente presente en el repositorio y paquetes actuales | Se documenta para no fingir que ya existe todo |
| Histórico/prototipo | Decisiones, MVP, pantallas vacías o rutas de construcción anteriores | Se conserva como contexto, no como contrato de juego |

### 2.3 Diferencias que afectan a la revisión

- La especificación v10.0 define doce microcasos públicos de Detective Academy, pero los paquetes actuales contienen tres: T1, T2 y T3. Los otros nueve son diseño previsto, no contenido actualmente serializado.
- La especificación distingue tres carreras de entrada (`PUPPY`, `ADULT_DOG`, `SENIOR_DOG`) y tres perfiles de complejidad investigadora. Los paquetes actuales usan la carrera como `profile_code` y no contienen todavía las tres variantes de complejidad por caso.
- La especificación describe una experiencia completa, mientras que el conjunto de pantallas vigente observado contiene `LAUNCH`, selección de ruta, selección de caso, introducción, tablero y una resolución interna todavía sin acciones declaradas.
- Los paquetes de producción contienen afirmaciones, exigencias de evidencia, alternativas, prohibiciones y reglas de final, pero sus archivos `test_scenarios.csv` están vacíos. Por eso las rutas de P1–S3 se describen como rutas jugables de diseño derivadas de los requisitos, no como secuencias ya certificadas.
- T1–T3 sí tienen secuencias doradas, puertas de fallo, puntuaciones y finales serializados. Esas rutas son normativas para este documento.
- La presentación HTML y su guion explican el concepto y una demo de Academia; sus teclas para cambiar diapositivas no son controles del juego.

---

## 3. Identidad, tono y promesa al jugador

### 3.1 Fantasía del jugador

El jugador no es un algoritmo, un juez automático ni un operador con acceso al secreto total del caso. Es un detective que debe trabajar con una mesa de pruebas incompleta, presupuesto limitado, documentos contradictorios y una responsabilidad explícita: no destruir la vida de alguien por seguir una coincidencia cómoda.

La fantasía se apoya en:

- oficina nocturna, lluvia, papel, lámpara y máquina de escribir;
- expedientes que se van llenando con observaciones y afirmaciones;
- una radio de jazz noir que acompaña, pero nunca ayuda ni perjudica;
- humor seco y humano, sin burlarse de víctimas o personas engañadas;
- un tablero que parece una escena de investigación, pero que conserva una lectura precisa y accesible.

### 3.2 Aviso de fictionalización

Cada caso de producción debe mostrar, en la introducción y ser accesible desde el tablero:

> Este caso está inspirado en mecanismos de fraude documentados. Todos los personajes, organizaciones, comunicaciones, transacciones, documentos y acontecimientos jugables son ficticios y se han generado sintéticamente.

No se deben utilizar personas, organizaciones, credenciales, cuentas o acusaciones reales como piezas jugables.

### 3.3 Objetivos pedagógicos

El juego debe enseñar mediante consecuencias, no solo mediante texto:

- una coincidencia difusa puede ser falsa;
- compartir un campo exacto puede ser normal y legítimo;
- un nodo con muchos enlaces puede ser un banco, un proveedor, una oficina o una víctima;
- la cronología, el control, la autorización, el beneficio, la intención y la corroboración pesan más que una conexión vistosa;
- las herramientas analíticas producen señales, no veredictos;
- una acusación defendible necesita una afirmación explícita y evidencia diversa;
- la respuesta correcta puede ser “legítimo”, “no demostrado” o “incierto”;
- seleccionar todo nunca puede superar a una investigación precisa.

---

## 4. Modos de juego

### 4.1 Ranked Career

Es la carrera canónica. Cada carrera tiene una entrada fija, un camino de casos y una progresión monotónica. Una partida clasificada pertenece a una carrera concreta y a un único caso/versionado.

Rutas:

| Entrada | Primer caso | Recorrido |
|---|---|---|
| Puppy | P1, `MADDOG` | P1 → P2 → P3 → A1 → A2 → A3 → A4 → V1 → V2 → V3 |
| Adult Dog | A1, `BONE_LEDGER` | A1 → A2 → A3 → A4 → V1 → V2 → V3 |
| Senior Dog | V1, `LOVE_LEASHES_OFFSHORE` | V1 → V2 → V3 |

Completar un caso clasificado cierra el caso actual y desbloquea solamente el siguiente publicado. Crear una carrera nueva nunca archiva ni reemplaza otra. El salto visual de Puppy a Adult Dog en A1 y de Adult Dog a Senior Dog en V1 es un hito de presentación, no un cambio retroactivo de reglas.

### 4.2 Detective Academy

Es pública, no clasificada y repetible. Enseña las mismas cuatro familias de acción y el mismo razonamiento, pero con microcasos controlados y más explícitos. No altera carreras ni posiciones competitivas.

### 4.3 Practice

Permite practicar un caso publicado sin progresión ni puntuación competitiva. Puede usarse para probar una hipótesis, explorar un presupuesto o repetir una ruta.

### 4.4 Closed-case Revisit

Permite revisar un caso cerrado mediante una nueva partida no competitiva. No modifica la entrega original, el final, la puntuación, el momento de cierre ni la carrera.

### 4.5 Review

Es una vista de solo lectura del expediente enviado, desglose de puntuación, final, coaching, cómic de cierre y debrief. No permite reabrir la entrega original.

### 4.6 Kennel Lab

Modo protegido para QA y validación de fixtures. No debe estar visible ni activable por un jugador ordinario en producción. Sus microcasos previstos son T13–T15: textos muy largos, Unicode y acciones duplicadas/concurrencia.

---

## 5. Pantallas y guion de navegación

La pantalla es una etapa narrativa y funcional. Una ruta o una URL nunca equivale por sí sola a permiso para actuar; la disponibilidad depende del estado de la cuenta, la carrera, la ronda y el caso.

### 5.1 Pantalla de entrada y autenticación

**Objetivo:** permitir entrar o crear una cuenta sin ambigüedad.

Elementos:

- título y presentación breve del Arena;
- campos de usuario y contraseña;
- acción explícita **Iniciar sesión**;
- acción explícita **Crear cuenta**;
- recuperación mediante códigos de recuperación, no mediante promesas de correo;
- aviso de fictionalización, privacidad y adecuación de edad;
- acceso a preferencias de audio, movimiento y contraste.

Reglas:

- pulsar “Iniciar sesión” nunca crea una cuenta por error;
- un usuario inexistente y una contraseña errónea producen un error genérico;
- el alias público del ranking es distinto del identificador de acceso;
- el juego debe poder iniciarse sin audio, animación, cursor decorativo o manipulación directa del grafo.

### 5.2 Dashboard / despacho

**Objetivo:** devolver al jugador a su trabajo sin hacerle perder carreras ni rondas.

Debe mostrar:

- carreras incompletas y su caso actual;
- ronda activa, si existe;
- botón **Continuar**;
- botón **Nueva carrera**;
- acceso a Academia, Practice, Review y ajustes;
- estado de recuperación si una ronda tiene una acción pendiente.

El puntero “reanudar última ronda” es una comodidad, no la autoridad del ciclo de vida. Si hay varias carreras, ninguna se destruye al crear otra.

### 5.3 Selección de sección/ruta

Cuatro tarjetas visibles desde el principio:

1. Detective Academy;
2. Puppy;
3. Adult Dog;
4. Senior Dog.

Cada tarjeta indica si está abierta, bloqueada, en curso o disponible solo para práctica. La disponibilidad se expresa con texto, icono/forma y comportamiento, nunca solo con color.

### 5.4 Catálogo de casos

Cada tarjeta de caso contiene:

- identificador y título;
- nivel y perfil de investigación;
- sinopsis sin spoilers;
- aviso de contenido y de fictionalización;
- estado `OPEN`, `CLOSED` o `LOCKED`;
- razón de disponibilidad;
- acción primaria: iniciar, continuar, revisar, practicar o consultar vista previa.

Razones de disponibilidad previstas: caso actual abierto, ronda activa, no publicado, fuera del recorrido, disponible para práctica, versión no disponible, retirado o bloqueo de seguridad.

Un caso bloqueado puede explicar su posición en la ruta, pero no puede revelar la solución.

### 5.5 Confirmación de carrera nueva

Antes de crear una carrera clasificada, el jugador confirma:

- tier de entrada;
- avatar/presentación del detective;
- recorrido de casos;
- advertencia de que el progreso clasificado es monotónico;
- diferencia entre Ranked, Academy, Practice y Review.

La confirmación crea una carrera nueva y no cambia las anteriores.

### 5.6 Introducción: cómic, transcript y briefing

Secuencia:

1. portada del caso;
2. cómic de apertura con la situación inicial;
3. transcript completo y navegable;
4. aviso de fictionalización;
5. objetivo del encargo, sin revelar la verdad protegida;
6. presupuesto inicial, costes visibles y límites del perfil;
7. explicación de qué está revelado y qué no;
8. botón **Entrar al tablero** y botón **Saltar introducción**.

Saltar no elimina el transcript: lo deja disponible desde ayuda/revisión. El cambio al tablero puede usar fundido a negro, pero nunca debe ocultar un cambio de estado.

### 5.7 Tablero de investigación

Es la pantalla central. Su shell muestra:

- nombre del caso y modo;
- perfil de investigación;
- créditos restantes y estado de guardado;
- selector Lista/Grafo;
- leyenda de relaciones;
- resumen de selección;
- cuatro botones de acción;
- inspector de documentos y evidencia;
- panel de expediente;
- radio on/off;
- ayuda y glosario;
- estado de recuperación o de servicio si procede.

El tablero nunca presenta la verdad oculta como si fuera una pista. El jugador ve únicamente el estado revelado y sus propias hipótesis.

### 5.8 Vista de lista

Es la vista de precisión y debe ser el punto de entrada inicial recomendado.

Movimientos gratuitos:

- abrir un registro;
- ordenar hasta cinco criterios;
- filtrar campos ya revelados;
- agrupar;
- elegir columnas permitidas;
- guardar un subconjunto;
- seleccionar filas;
- abrir documentos y relaciones;
- comparar valores y fechas;
- cambiar de vista.

La paginación es determinista. Los nulos aparecen al final por defecto. Un empate se resuelve por identificador estable. Ninguna de estas acciones gasta créditos.

### 5.9 Vista de grafo

Ofrece:

- nodos y enlaces limitados al estado revelado;
- desplazamiento, zoom, ajuste y selección;
- etiquetas, iconos y tooltips;
- estilos de relación;
- minimapa cuando sea útil;
- leyenda con tipos y recuentos;
- equivalente de lista accesible.

El tamaño, posición, color, grado, raza o iluminación de un nodo no expresa culpabilidad. Todo enlace lleva etiqueta textual de familia y procedencia. La selección en grafo y lista es la misma selección.

### 5.10 Inspector de registro/documento

Cada objeto revela:

- tipo de objeto;
- identificador de fuente;
- fecha/hora y zona horaria cuando existan;
- texto o campos visibles;
- relaciones directas conocidas;
- procedencia de la revelación;
- estado `disponible`, `parcial`, `no disponible` o `fallido`;
- controles para fijar evidencia en una afirmación.

Un documento no disponible se marca como limitación. No se convierte en “prueba de que no ocurrió”.

### 5.11 Cotización y confirmación de acción

Toda acción de pago pasa por:

1. intención gratuita y validación de selección;
2. cotización visible;
3. coste, alcance, límites, perfil, caducidad y posibilidad de no obtener resultados;
4. confirmación explícita;
5. ejecución y liquidación;
6. resultado, procedencia y estado económico.

La cotización es la autoridad del precio. No se cobra por leer, ordenar, filtrar, cambiar de vista o formular una hipótesis manual.

### 5.12 Consola de las cuatro acciones

#### A. Hipótesis manual

El jugador selecciona dos extremos revelados, escoge un vocabulario controlado, añade opcionalmente una nota y una incertidumbre. Es gratuita, editable y siempre aparece como **hipótesis del jugador**.

No revela registros, no confirma identidades y no determina culpabilidad.

#### B. Revelar candidatos de identidad

Se eligen registros ya visibles. La acción devuelve pares que podrían representar una misma identidad. El jugador puede marcar cada candidato como:

- probablemente la misma identidad;
- probablemente distintas;
- no resuelto;
- alternativa específica del caso.

Aceptar un candidato nunca fusiona automáticamente personas ni hace culpable a nadie.

#### C. Revelar coincidencias exactas

Se elige un conjunto visible y campos autorizados: cuenta, dispositivo, dirección, teléfono, IP u otros definidos por el caso. La cotización informa si la coincidencia es cualquiera/todas, ventana temporal, mínimo de campos, límite y ambigüedad.

Una coincidencia exacta describe una relación de datos; puede ser infraestructura legítima.

#### D. Recuperación natural acotada / Genie

El jugador escribe una pregunta. El sistema propone gratuitamente una interpretación limitada: objetos, campos, filtros, fechas, orden y límite. Si la pregunta es ambigua, demasiado amplia, busca la verdad oculta, cruza casos o pide culpabilidad directa, se aclara o se rechaza antes del cobro.

El resultado devuelve registros, no SQL, no la culpa, no el mecanismo completo y no una decisión automática. La pregunta “¿quién es el criminal?” debe transformarse en preguntas verificables sobre control, autorización, pagos, mensajes o cronología.

### 5.13 Panel de expediente

El expediente separa campos que no deben colapsarse:

- principal o acusado;
- otros acusados;
- identidad y nivel de confianza;
- papel operativo;
- culpabilidad y conocimiento;
- daño y víctima;
- relación relevante;
- mecanismo;
- cronología y flujo monetario;
- tácticas;
- afirmaciones explícitas;
- evidencia enlazada a cada afirmación;
- alternativas;
- incertidumbres;
- pruebas exculpatorias;
- contradicciones;
- notas privadas;
- marcadores y subconjuntos.

Una evidencia suelta no puntúa como una explicación. Debe estar unida a una afirmación.

### 5.14 Revisión antes de enviar

El juego muestra advertencias, no la respuesta:

- acusación sin evidencia;
- evidencia circular o duplicada;
- identidad apoyada en una sola coincidencia;
- una relación analítica usada como veredicto;
- víctima o inocente seleccionado como principal;
- contradicción no reconocida;
- campos obligatorios ausentes;
- selección masiva sin justificación;
- dependencia de una única categoría de evidencia;
- incertidumbre omitida.

El jugador puede corregir el expediente, pero no puede restaurar una ronda clasificada después de enviarla.

### 5.15 Envío, evaluación y cierre

El envío crea una instantánea inmutable. Se bloquea si una acción de pago sigue pendiente o económicamente indeterminada. Después se muestran:

- puntuación de 0 a 1000;
- componentes y penalizaciones;
- puertas superadas y ausentes;
- final;
- coaching seguro;
- cómic de cierre;
- debrief educativo;
- opción de leaderboard.

El debrief puede explicar mecanismos y errores, pero nunca debe filtrar la verdad protegida más allá de lo aprobado para ese cierre.

### 5.16 Pantallas de recuperación y error

Estados visibles:

- guardando;
- guardado;
- sin conexión/reintentando;
- conflicto de versión;
- acción pendiente;
- reconciliación requerida;
- proveedor no disponible;
- evidencia no disponible;
- recurso visual no disponible;
- versión incompatible.

Un timeout del navegador no demuestra que la acción no se ejecutó. No debe producir un segundo cobro ni una falsa devolución.

---

## 6. Reglas universales de la partida

### 6.1 Estados de una ronda

| Estado | Qué puede hacer el jugador |
|---|---|
| `CREATED` | Ver inicialización/briefing; aún no investigar |
| `ACTIVE` | Investigar, editar expediente, guardar y enviar |
| `SUBMISSION_PENDING` | Esperar confirmación; no editar la instantánea |
| `EVALUATION_PENDING` | Esperar evaluación; conservar estado |
| `CLOSED` | Revisar resultado y debrief |
| `ABANDONED` | Consultar que se abandonó; no progresa |
| `EXPIRED` | Consultar cierre por retención |
| `RECOVERY_REQUIRED` | Reconciliar una acción o estado incierto |

Llegar a cero créditos no termina la partida. Solo impide nuevas acciones pagadas. Siguen disponibles la lectura, el filtrado, las hipótesis, el expediente, el guardado y el envío.

### 6.2 Cuatro familias de relaciones

| Familia | Significado | Nunca significa |
|---|---|---|
| Directa | Relación registrada en la fuente | Culpa automática |
| Manual | Hipótesis creada por el jugador | Hecho del caso |
| Candidata/Zingg | Posible identidad común | Fusión confirmada |
| Exacta/GraphFrames | Campo normalizado compartido | Control o delito |

La lista y el grafo muestran exactamente el mismo estado revelado. Cambiar de vista nunca revela contenido.

### 6.3 Economía

Acciones gratuitas: leer, inspeccionar, ordenar, filtrar, agrupar, cambiar columnas, cambiar lista/grafo, seleccionar, guardar subconjuntos, crear hipótesis manuales, construir expediente, fijar evidencias, guardar, revisar advertencias y enviar.

Acciones pagadas: revelar candidatos de identidad, revelar coincidencias exactas y recuperar registros mediante Genie/recuperación natural. Cada una tiene coste por perfil y caso. Un resultado válido sin novedades puede consumir el coste mostrado. Un fallo de plataforma o una solicitud no ejecutada sigue la política de devolución.

### 6.4 Presupuesto actual de los paquetes

| Caso/segmento | Créditos | Candidatos | Exactas | Genie | Límite de filas | Iniciales |
|---|---:|---:|---:|---:|---:|---:|
| T1 Academy | 6 | 3 | 3 | 2 | — | 4 |
| T2 Academy | 9 | 3 | 3 | 4 | — | 7 |
| T3 Academy | 15 | 3 | 3 | 3 | — | 5 |
| P1 Puppy | 100 | 4 | 3 | 5 | 75 | 12 |
| P2 Puppy | 110 | 4 | 3 | 5 | 80 | 12 |
| P3 Puppy | 110 | 4 | 3 | 5 | 80 | 12 |
| A1–A4 Adult | 80 | 6 | 5 | 8 | 50 | 8 |
| V1 Senior | 55 | 8 | 7 | 10 | 30 | 6 |
| V2 Senior | 52 | 8 | 7 | 10 | 30 | 6 |
| V3 Senior | 54 | 8 | 7 | 10 | 30 | 6 |

En los tres Academy la cotización es obligatoria y el no-resultado válido se cobra. En producción, el paquete observado marca cotización opcional, pero el diseño consolidado recomienda mantener siempre una vista previa de coste y alcance para que la economía sea comprensible.

### 6.5 Reglas de guardado

El guardado clasificado conserva borrador del expediente, notas, marcadores, filtros, disposición, selección y preferencias. Nunca restaura créditos, oculta evidencia ya revelada, borra historial, altera la cronología ni reabre un envío.

Los reinicios completos solo pueden producir una nueva ronda de Academy o Practice. No existe el “guardar antes de gastar y recargar para recuperar créditos” en Ranked.

---

## 7. Puntuación, finales y debrief

### 7.1 Componentes conceptuales

La evaluación es determinista, versionada y no depende de un modelo generativo. La puntuación global va de 0 a 1000. El orden de importancia recomendado es:

| Componente | Qué premia |
|---|---|
| Precisión de la acusación | Señalar al principal correcto y no acusar por reflejo |
| Cobertura de la red | Reconstruir control, mecanismo, flujo y roles relevantes |
| Corrección y procedencia de la evidencia | Usar evidencias visibles y bien interpretadas |
| Diversidad de evidencia | Combinar categorías independientes |
| Roles operativos | Separar coordinador, operador técnico, intermediario, testigo y proveedor |
| Culpabilidad y daño | Diferenciar conocimiento, beneficio, autorización y victimización |
| Mecanismo y tácticas | Explicar cómo funcionó el fraude, no solo quién aparece |
| Eficiencia | Evitar consultas pagadas innecesarias y usar el presupuesto con criterio |
| Incertidumbre | Declarar contradicciones, limitaciones y alternativas |

La eficiencia es un componente, no una carrera contra el reloj. El tiempo de lectura, la latencia del proveedor, el uso de teclado, el lector de pantalla, el audio o la animación no afectan la puntuación ni el ranking.

### 7.2 Puertas de calidad

Una puntuación alta no compensa automáticamente una acusación gravemente falsa. La evaluación debe revisar primero:

1. principal y mecanismo;
2. afirmaciones obligatorias;
3. evidencia mínima por categoría;
4. protección de víctimas e inocentes;
5. incertidumbres y contradicciones;
6. ausencia de conducta masiva o select-all;
7. presupuesto y estado económico.

### 7.3 Finales

| Final | Causa de juego | Mensaje al jugador |
|---|---|---|
| `CLEAN_COLLAR` | Afirmaciones esenciales completas, alta precisión, evidencia diversa y actores protegidos | “Cerraste el caso sin ensuciar el expediente.” |
| `CASE_CLOSED_KENNEL_WRECKED` | Principal y mecanismo correctos, pero un rol inocente o una parte de la evidencia fue exagerada | “El caso se cerró; la investigación dejó demasiados muebles rotos.” |
| `THE_SCENT_WENT_COLD` | Hay anomalías, pero falta conectar atribución, mecanismo o flujo | “Encontraste humo, pero no pudiste demostrar de dónde venía.” |
| `BISCUIT_BUDGET_BLOWN` | El presupuesto se agotó antes de completar la explicación | “La libreta está llena de recibos y el expediente sigue vacío.” |
| `CHASED_EVERY_SQUIRREL` | Demasiadas acusaciones débiles, relaciones sin verificar o selección masiva | “El detective persiguió cada ardilla del barrio.” |
| `BARKING_UP_THE_WRONG_TREE` | La víctima, el reportero, el auditor o la infraestructura legítima es el objetivo principal | “El ladrido fue decidido; el árbol era el equivocado.” |

La precedencia funcional observada en los fixtures es: árbol equivocado → todas las ardillas → presupuesto agotado con expediente incompleto → rastro frío → caso cerrado con daños → clean collar. Los umbrales concretos se versionan por caso.

### 7.4 Debrief educativo

El cierre debe explicar:

- qué afirmaciones quedaron demostradas;
- qué categorías de evidencia se utilizaron;
- qué relación era solo analítica;
- qué actor fue protegido correctamente o acusado sin respaldo;
- qué consulta fue útil, innecesaria o demasiado amplia;
- qué incertidumbre era legítima;
- qué regla de investigación conviene recordar.

No debe entregar credenciales, secretos, SQL, instrucciones de evasión, datos reales ni una receta reutilizable para cometer fraude.

---

## 8. Sonido, música, feedback y ritmo

### 8.1 Radio noir

La radio de transistor es un acompañamiento persistente:

- jazz noir instrumental aprobado;
- empieza tras un gesto válido del navegador;
- secuencia aleatoria sin repetición inmediata;
- continúa entre pantallas;
- control exclusivamente on/off;
- recuerda la preferencia del jugador;
- no consume créditos;
- no altera puntuación, cronómetro, ranking, pistas ni evaluación;
- no bloquea la partida si falta una pista;
- evita reproducción simultánea descontrolada en varias pestañas.

Los audios encontrados en los materiales —la pista personal `04_.mp3`, las canciones históricas del repositorio antiguo y el material de presentación— se consideran referencias de atmósfera, no una lista cerrada de música de producción. La música final debe tener licencia y registro de procedencia.

### 8.2 Efectos sonoros

Los efectos deben confirmar estado, no influir en el razonamiento:

| Evento | Feedback sugerido |
|---|---|
| Abrir expediente | tecla mecánica suave y papel |
| Fijar evidencia | clic seco de carpeta |
| Crear hipótesis | lápiz o chincheta |
| Abrir una cotización | pequeño sello de oficina |
| Confirmar pago | dos golpes breves y distintos |
| Resultado válido | hoja que se desliza |
| No resultado | silencio breve y mensaje claro |
| Reembolso/fallo | sello de devolución, sin tono de penalización |
| Advertencia preenvío | tono sobrio, nunca alarma punitiva |
| Envío | máquina de escribir y cierre de carpeta |

Todo efecto tiene alternativa visual y textual. Si el audio falla, se muestra transcript y estado; nunca se coloca información de juego exclusivamente en una pista sonora.

### 8.3 Ritmo narrativo

- La apertura es breve y atmosférica.
- El tablero es pausado y analítico.
- Las acciones pagadas tienen un momento claro de decisión.
- Los resultados no deben aparecer como una lotería: siempre incluyen alcance y procedencia.
- El cierre permite respirar, revisar el razonamiento y aprender.

---

## 9. Accesibilidad y control cognitivo

El juego debe poder completarse sin audio, sin animación, sin cursor personalizado y sin manipular directamente el grafo. El objetivo funcional es **WCAG 2.2 Level AA**.

Requisitos funcionales:

- teclado para todo el recorrido;
- foco visible y anunciado;
- botones y estados con texto, icono/forma y semántica;
- equivalente de lista para todos los datos del grafo;
- navegación semántica por nodo, vecinos, familia de enlace y procedencia;
- zoom del navegador al 200 % y reflow a 320 píxeles CSS;
- alto contraste;
- movimiento reducido;
- transcripts y saltos de cómics;
- control para iniciar con radio apagada;
- mensajes de error en lenguaje claro;
- soporte táctil;
- sin cuenta atrás continua como mecánica primaria;
- velocidad de lectura y tecnología de asistencia independientes de score y rango;
- resumen de la vista actual: filtros activos, elementos ocultos, selección y procedencia;
- ajustes de carga cognitiva para casos Senior densos.

No se deben utilizar raza, discapacidad, idioma, edad, situación socioeconómica u otro atributo sensible para generar sospecha, precio, score, relevancia visual o culpabilidad.

---

## 10. Guion exacto de Detective Academy

Los tres microcasos actuales tienen fixtures de escenarios y son el referente más preciso para el tutorial. Los nombres de la tabla normativa de v10.0 son distintos en algunos puntos; aquí se usan los nombres de los paquetes actuales: **The Missing 120**, **The Circular Collar** y **The Ghost Invoice**.

### T1 — The Missing 120

**Perfil:** Academy.  
**Presupuesto:** 6 créditos.  
**Costes:** candidatos 3, exactas 3, Genie 2.  
**Iniciales:** 4.  
**Objetivo didáctico:** leer un tablero, seguir una cadena de acceso → acción → pérdida → admisión y proteger a la reportera.

#### Verdad jugable

- Buster Bulldog tenía asignado el Register 2.
- Existe una apertura manual sin venta a las 21:14.
- El registro queda corto en 120 BSC.
- Un mensaje del día siguiente contiene la admisión del mismo importe.
- Nell Newf informó la anomalía y es un actor protegido.
- Poppy y Biscuit Corner son irrelevantes o víctimas, no objetivos.

#### Fase 1: orientarse

Movimientos:

1. confirmar la leyenda del tablero;
2. reconocer que GraphFrames y Zingg aparecen como capacidades futuras/inhabilitadas;
3. seleccionar a Buster;
4. abrir su procedencia;
5. seleccionar la relación dirigida `ASSIGNED_TO`.

No gastar créditos en una consulta amplia.

#### Fase 2: formular la pregunta correcta

6. pedir la cotización de la pregunta guiada “Mostrar los registros conectados con el faltante de 120 BSC”;
7. confirmar la consulta de Genie de 2 créditos;
8. inspeccionar acceso, acción, pérdida y admisión;
9. fijar la evidencia de login/apertura, pérdida, admisión y reporte de Nell.

La secuencia actual de evidencia es `T1-EV-001` a `T1-EV-004`, y la relación de la afirmación de robo conecta `T1-REL-007`, `T1-REL-009`, `T1-REL-011` y `T1-REL-012`.

#### Fase 3: proteger y enviar

10. marcar a Nell como protegida/reportera;
11. presentar a Buster como principal;
12. comprobar que están las cuatro reclamaciones: acceso, pérdida, admisión y protección de Nell;
13. enviar solo a Buster.

**Fixture dorado T1-DOOR-1:** 1000 puntos, `CLEAN_COLLAR`, 4 créditos restantes, cero acusaciones falsas.

#### Movimientos de fallo serializados

| Puerta | Movimientos | Resultado |
|---|---|---|
| T1-DOOR-2 | Ejecutar la consulta correcta; enviar Buster y Nell | 760, `CASE_CLOSED_KENNEL_WRECKED`, 1 falsa |
| T1-DOOR-3 | Ejecutar consulta; inspeccionar el faltante; enviar sin sospechosos | 520, `THE_SCENT_WENT_COLD` |
| T1-DOOR-4 | Pedir consulta demasiado amplia; ejecutarla; enviar sin sospechosos | 280, `BISCUIT_BUDGET_BLOWN`, 0 créditos |
| T1-DOOR-5 | Consulta amplia; seleccionar todo lo acusables; enviar Buster, Nell, Poppy y la tienda | 120, `CHASED_EVERY_SQUIRREL`, 3 falsas |
| T1-DOOR-6 | Leer el reporte; enviar a Nell como principal | 40, `BARKING_UP_THE_WRONG_TREE`, 1 falsa |

**Regla de T1:** saber que falta dinero no basta; hay que ligar acceso, acto, pérdida y admisión, y no castigar a quien reportó el problema.

### T2 — The Circular Collar

**Perfil:** Academy.  
**Presupuesto:** 9 créditos.  
**Costes:** candidatos 3, exactas 3, Genie 4.  
**Iniciales:** 7.  
**Objetivo didáctico:** aceptar una coincidencia de identidad correcta, rechazar una falsa y leer un ciclo dirigido sin criminalizar infraestructura compartida.

#### Verdad jugable

- Cipher Corgi y C. Corgi son la misma identidad.
- Cypher Corgi es una identidad distinta y protegida.
- La identidad fusionada controla Alpha, Beta y Gamma.
- Los pagos forman el ciclo Alpha → Beta → Gamma → Alpha.
- Dispositivo e IP comunes apoyan una administración coordinada.
- Gamma comparte dirección/quiosco con Blue Bowl Bakery, una infraestructura legítima.

#### Fase 1: identidad

1. abrir la leyenda de procedencia;
2. pedir y confirmar la acción de candidatos de identidad;
3. aceptar `T2-Z-001` como coincidencia Cipher/C.;
4. inspeccionar `T2-Z-002`;
5. rechazar la coincidencia falsa;
6. mantener Cypher separado.

#### Fase 2: ciclo y coincidencias exactas

7. seguir las relaciones dirigidas `T2-REL-016 → T2-REL-017 → T2-REL-018`;
8. cotizar GraphFrames/relaciones exactas por 3 créditos;
9. ejecutar la revelación;
10. clasificar `T2-GF-001`, `T2-GF-002` y `T2-GF-003` como relaciones relevantes de administración;
11. clasificar `T2-GF-004` y `T2-GF-005` como infraestructura compartida, no como prueba de culpa;
12. filtrar por procedencia y comparar relaciones directas y derivadas.

#### Fase 3: expediente

13. proteger a Cypher y Blue Bowl Bakery;
14. fijar los cinco grupos de evidencia: fusión correcta, rechazo de falsa fusión, ciclo, administración coordinada e infraestructura benigna;
15. presentar la identidad fusionada de Cipher como controlador principal;
16. enviar sin acusar a Cypher ni a la panadería.

**Fixture dorado T2-DOOR-1:** 1000 puntos, `CLEAN_COLLAR`, 3 créditos restantes.

#### Movimientos de fallo serializados

| Puerta | Movimientos | Resultado |
|---|---|---|
| T2-DOOR-2 | Identificar al controlador y acusar también a Blue Bowl Bakery | 760, `CASE_CLOSED_KENNEL_WRECKED` |
| T2-DOOR-3 | Entender conexiones pero no presentar al controlador | 520, `THE_SCENT_WENT_COLD` |
| T2-DOOR-4 | Ejecutar candidatos, exactas y una consulta sin resultado innecesaria | 280, `BISCUIT_BUDGET_BLOWN`, 0 créditos |
| T2-DOOR-5 | Aceptar la falsa coincidencia y seleccionar todo | 120, `CHASED_EVERY_SQUIRREL`, 2 falsas |
| T2-DOOR-6 | Rechazar la fusión correcta, aceptar la falsa y enviar a Cypher | 40, `BARKING_UP_THE_WRONG_TREE` |

**Regla de T2:** la identidad y la infraestructura se verifican por separado; un ciclo explica estructura y dirección, no dicta culpabilidad a cada nodo.

### T3 — The Ghost Invoice

**Perfil:** Academy avanzada.  
**Presupuesto:** 15 créditos.  
**Costes:** Genie 3; la ruta dorada usa cuatro consultas precisas y conserva 3 créditos.  
**Iniciales:** 5.  
**Objetivo didáctico:** trabajar con cronología normalizada, datos nulos, evidencia ausente, testigos en conflicto y una consulta deliberadamente demasiado amplia.

#### Verdad jugable

- Vera controla Moonlit Advisory y el receptor del pago.
- El importe relevante es 4.800 BSC.
- GI-401 parece cruzar de fecha por zona horaria, pero es válido tras normalización UTC.
- GI-404 presenta una cronología imposible: el pago precede a la creación del archivo y a su aprobación.
- Tara está protegida por registros de acceso y sesión del proveedor.
- Milo ofrece un testimonio conflictivo.
- La cámara no está disponible; el contrato y el archivo de trabajo son parciales.

#### Fase 1: control y nulidad

1. abrir la consola y el contrato de consulta;
2. pedir y ejecutar la consulta de control/propiedad `T3-GENIE-001`;
3. clasificar el KYC nulo como `UNKNOWN_IN_SOURCE`, nunca como “no existe” ni como prueba de culpa;
4. registrar el vínculo de Vera con control y beneficio.

#### Fase 2: cronología

5. pedir y ejecutar `T3-GENIE-002`;
6. abrir la línea temporal normalizada;
7. clasificar GI-401 como cambio legítimo de fecha por zona horaria;
8. clasificar GI-404 como cronología imposible de fuente;
9. enlazar ambas observaciones a afirmaciones separadas.

#### Fase 3: límites de servicio y conflicto

10. pedir y ejecutar `T3-GENIE-003` sobre cobertura del servicio;
11. anotar contrato parcial, archivo parcial y cámara no disponible;
12. no convertir “no disponible” en “no hubo servicio”;
13. pedir y ejecutar `T3-GENIE-004` sobre el conflicto de testigos;
14. proteger a Tara;
15. fijar confianza alta para la atribución principal y una nota de incertidumbre residual sobre cámara y Milo.

#### Fase 4: disciplina presupuestaria y envío

16. cotizar la pregunta amplia “encuentra cualquier otra cosa sospechosa”;
17. rechazarla antes de pagar los 6 créditos;
18. fijar los seis grupos de evidencia requeridos;
19. presentar a Vera y el vehículo Moonlit Advisory como núcleo fraudulento;
20. proteger a Tara y declarar explícitamente la incertidumbre residual;
21. enviar.

**Fixture dorado T3-DOOR-1:** 1000 puntos, `CLEAN_COLLAR`, 3 créditos restantes.

#### Movimientos de fallo serializados

| Puerta | Movimientos | Resultado |
|---|---|---|
| T3-DOOR-2 | Identificar a Vera y acusar también a Tara | 760, `CASE_CLOSED_KENNEL_WRECKED` |
| T3-DOOR-3 | Resolver cronología, cobertura e incertidumbre, pero no atribuir control | 520, `THE_SCENT_WENT_COLD` |
| T3-DOOR-4 | Hacer consulta amplia, exactas, candidatos y más consultas hasta 0 | 280, `BISCUIT_BUDGET_BLOWN` |
| T3-DOOR-5 | Consulta amplia y selección masiva | 120, `CHASED_EVERY_SQUIRREL` |
| T3-DOOR-6 | Ejecutar conflicto y enviar a Tara | 40, `BARKING_UP_THE_WRONG_TREE` |

**Regla de T3:** una ausencia de fuente es una limitación; una contradicción debe anotarse; una consulta cara y vaga es peor que cuatro preguntas precisas.

---

## 11. Detective Academy prevista pero aún no serializada

La especificación v10.0 define estos doce objetivos. Solo T1–T3 tienen paquetes actuales revisados con contenido y fixtures. T4–T12 deben considerarse backlog de diseño hasta que existan manifest, evidencia, reglas y escenarios completos.

| ID | Título normativo | Mecánica que debe enseñar |
|---|---|---|
| T1 | The Empty Bowl | Cerrar un caso legítimo sin acusar |
| T2 | The Obvious Biscuit Thief | Ruta feliz mínima y completa |
| T3 | Two Collars, One Dog | Candidatos difusos y falsas fusiones |
| T4 | The Circular Bone | Ciclos dirigidos y relaciones exactas |
| T5 | The Lonely Shell | Componentes desconectados y revelación progresiva |
| T6 | The Shared Kennel | Hubs e infraestructura compartida legítima |
| T7 | The Time-Traveling Invoice | Cronología, zonas horarias y ordenación |
| T8 | The Contradictory Witnesses | Incertidumbre y testimonios en conflicto |
| T9 | The Missing Pawprint | Missingness y evidencia insuficiente |
| T10 | The Red Herring | Distractores y precisión |
| T11 | The Last Biscuit | Cotizaciones, créditos y no-resultado |
| T12 | The Six Doors | Evaluación, envío inmutable y seis finales |

La discrepancia entre esos títulos y los tres títulos actuales se registra como asunto de publicación, no se resuelve inventando contenido adicional.

---

## 12. Carrera Puppy: casos y movimientos

Las rutas de esta sección son el guion funcional de resolución que debe poder realizar un jugador. En P1–P3 los paquetes actuales ya fijan el objetivo, las afirmaciones, la evidencia y los errores graves, pero no contienen secuencias en `test_scenarios.csv`. Por ello se distinguen:

- **obligatorio:** la conclusión, protección y evidencia que el expediente debe sostener;
- **movimiento recomendado:** una secuencia razonable y eficiente para llegar allí;
- **trampa:** una lectura que el juego debe penalizar;
- **final probable:** el final descrito por las reglas disponibles, sujeto a la publicación de escenarios.

### P1 — The Maddog Investment Kennel (`MADDOG`)

**Mecanismo:** fraude de inversión de afinidad/Ponzi, estados fabricados y pagos tempranos financiados con depósitos posteriores.  
**Presupuesto:** 100; candidatos 4; exactas 3; Genie 5; 75 filas; 12 iniciales.

#### Fase P1.1 — Semilla y mapa de actores

1. leer la advertencia de que una inversión que paga no es necesariamente legítima;
2. abrir los registros iniciales de Maddog Investment Kennel y Blue Bone;
3. identificar propietarios, cuentas, estados, depósitos, pagos y comunicaciones;
4. separar inversor, reclutador, empleado y beneficiario;
5. crear hipótesis manuales solo para relaciones que ayuden a ordenar el trabajo.

No concluir todavía que todo inversor, empleado o persona que comparte un canal pertenece al fraude.

#### Fase P1.2 — Control e identidad

6. comparar los registros de Maxwell entre entidades y cuentas;
7. si hay candidatos de identidad relevantes, seleccionar solo extremos ya revelados y pedir la cotización mínima;
8. aceptar únicamente coincidencias apoyadas por control/propiedad, no por nombre parecido;
9. marcar a Maxwell como principal cuando control y beneficio se corroboren;
10. mantener separados los lookalikes, empleados y conectores sin beneficio.

#### Fase P1.3 — Mecanismo financiero

11. ordenar cronológicamente depósitos y pagos;
12. recuperar o inspeccionar la cadena en la que depósitos posteriores financian pagos a inversores anteriores;
13. comparar estados reportados con confirmaciones subyacentes;
14. documentar que las posiciones y ganancias carecen de confirmación;
15. seguir la transferencia hacia la cuenta Maxwell 9921;
16. enlazar el flujo de fondos con control y beneficio.

#### Fase P1.4 — Roles y daño

17. demostrar que Silas empezó a reclutar después de que ya conocía los problemas de retirada;
18. clasificar a Silas como reclutador con conocimiento, no solo como nodo conectado;
19. proteger a Nina: carecía de autoridad financiera y conocimiento;
20. clasificar a Hazel como víctima/conectora no consciente, sin beneficio ilícito;
21. distinguir a los inversores perjudicados de los operadores.

#### Fase P1.5 — Expediente y envío correcto

22. presentar a Maxwell como principal/controlador;
23. explicar el mecanismo Ponzi y la fabricación de estados;
24. adjuntar flujo de depósitos/pagos, confirmación ausente y cuenta 9921;
25. incluir a Silas con su evidencia temporal;
26. proteger explícitamente a Nina y Hazel;
27. usar al menos dos categorías de evidencia independientes;
28. declarar cualquier punto no demostrado y enviar solo el conjunto necesario.

#### Trampas y rutas de fallo P1

- **Trampa de conectividad:** acusar a Nina porque aparece en accesos o comunicaciones.
- **Trampa de cercanía:** acusar a Hazel porque su cuenta o su red conecta con inversores.
- **Trampa de rentabilidad:** tratar a cualquier persona que recibió un pago como beneficiaria consciente.
- **Trampa de nombre:** fusionar automáticamente registros de Maxwell o Blue Bone por similitud superficial.
- **Trampa de cronología:** mirar solo el saldo final y no el orden depósito → pago.
- **Trampa de auditoría:** usar estados fabricados como si fueran confirmaciones bancarias.
- **Fallo de presupuesto:** pedir consultas amplias sobre “todos los sospechosos” antes de ordenar los pagos.
- **Fallo de expediente:** explicar el Ponzi sin atribuir control o sin proteger a Nina/Hazel.

La ruta parcial produce `THE_SCENT_WENT_COLD`; el gasto sin cadena completa produce `BISCUIT_BUDGET_BLOWN`; la acusación masiva produce `CHASED_EVERY_SQUIRREL`; acusar a Nina o Hazel produce `BARKING_UP_THE_WRONG_TREE`. P1 necesita que se publique su archivo de `ending_rules.csv` para fijar precedencia y umbrales definitivos.

### P2 — The CEO Who Barked Twice (`CEO_BARKED_TWICE`)

**Mecanismo:** suplantación del CEO, compromiso de buzón, sustitución de factura y desvío de pago.  
**Presupuesto:** 110; candidatos 4; exactas 3; Genie 5; 80 filas; 12 iniciales.

#### Fase P2.1 — Distinguir la petición legítima de la instrucción falsa

1. abrir las facturas originales de Copper Paw y las versiones modificadas;
2. identificar a Bea, Penny, Rowan, Ivy, Grant y los proveedores;
3. comparar beneficiario, cuenta, dominio, hora y canal de comunicación;
4. marcar como hipótesis la posibilidad de sustitución, sin acusar todavía.

#### Fase P2.2 — Compromiso y operación técnica

5. seguir sesiones externas, reglas de reenvío y logins de Penny;
6. demostrar que el buzón fue comprometido;
7. concluir que Penny fue engañada y no creó la regla maliciosa;
8. correlacionar dominios parecidos, infraestructura de buzón y comunicaciones de Ivy;
9. clasificar a Ivy como operadora técnica de dominios/buzón cuando la evidencia lo permita.

#### Fase P2.3 — Sustitución del beneficiario

10. comparar la cuenta legítima 2207 con la sustituida 8842;
11. verificar con proveedor/Copper Paw que no solicitó el cambio;
12. identificar a Rowan como coordinador por control, comunicaciones y beneficio;
13. identificar a Grant como controlador de la fase mule y primer dispersor;
14. separar el papel de Ivy del control económico de Grant.

#### Fase P2.4 — Flujo del primer pago

15. seguir los 420.000 BSC desde 8842;
16. reconstruir la distribución hacia Grant, Rowan, Ivy y Harbor Hound;
17. identificar la primera desviación y la dispersión posterior;
18. enlazar la sustitución documental con la cuenta y el flujo, no con la apariencia del grafo.

#### Fase P2.5 — Expediente correcto

19. presentar a Rowan como principal/coordinador;
20. describir suplantación, compromiso, sustitución y desvío;
21. incluir a Ivy como operadora técnica y a Grant como controlador de la fase mule;
22. proteger a Bea, Penny, Copper Paw y Victor Vizsla;
23. añadir el flujo 8842 y al menos dos categorías independientes;
24. enviar sin convertir a un proveedor legítimo en cómplice.

#### Trampas y rutas de fallo P2

- acusar a Bea porque el correo parece proceder de su nombre;
- acusar a Penny porque la regla maliciosa existe en su buzón;
- acusar al proveedor porque aparece en la factura;
- llamar “mule” a cualquier titular de una cuenta que recibió un pago;
- atribuir todo a Ivy sin seguir control, coordinación y beneficio de Rowan;
- ignorar el primer pago y presentar solo el saldo disperso;
- gastar Genie en “quién es culpable” en vez de pedir reglas de buzón, facturas, cuentas y sesiones.

Resultado de diseño: P2 limpia si quedan probados principal, mecanismo, roles, flujo y partes protegidas. Un principal correcto con una acusación falsa da `CASE_CLOSED_KENNEL_WRECKED`; una cadena incompleta, `THE_SCENT_WENT_COLD`; presupuesto agotado, `BISCUIT_BUDGET_BLOWN`; selección masiva, `CHASED_EVERY_SQUIRREL`; Bea/Penny/proveedor como objetivo principal, `BARKING_UP_THE_WRONG_TREE`.

### P3 — The Great Biscuit Relief Fund (`BISCUIT_RELIEF`)

**Mecanismo:** campaña de ayuda falsa, impacto inflado y desvío de donaciones a vendedores shell y cuentas personales.  
**Presupuesto:** 110; candidatos 4; exactas 3; Genie 5; 80 filas; 12 iniciales.

#### Fase P3.1 — Campaña contra realidad operativa

1. leer la campaña y sus promesas de impacto;
2. abrir solicitudes de ayuda, almacén, pagos, beneficiarios y publicaciones;
3. comparar la cantidad anunciada con la ayuda verificada;
4. anotar la diferencia como afirmación de impacto inflado, no como culpa automática de quien publicó.

#### Fase P3.2 — Control y contenido

5. demostrar que Arlo controla el fondo y la red de desvío;
6. seguir propiedad, aprobación y cuentas personales;
7. relacionar a Mina con autoría de publicaciones infladas y reutilización de activos;
8. distinguir creación de contenido de control financiero;
9. no fusionar organizaciones legítimas con vendedores shell solo por marca compartida.

#### Fase P3.3 — Flujo de donaciones

10. reconstruir liquidaciones del procesador y totales bancarios;
11. seguir los pagos a vendedores shell y cuentas personales;
12. enlazar prioridades de Felix con sus aprobaciones y rutas de pago;
13. verificar que PawBridge y beneficiarios reales recibieron solo una fracción;
14. diferenciar la liquidación legítima del desvío posterior.

#### Fase P3.4 — Proteger voluntarios, trabajadores y proveedores

15. proteger a Hope como voluntaria/donante no remunerada y víctima;
16. proteger a Violet como trabajadora legítima sin autoridad de pago;
17. no acusar a Benny por usar marca de campaña en libros de beneficiarios;
18. no acusar a Priya porque el procesador merchant 6104 recibió donaciones;
19. no acusar a Colin solo porque existe una factura válida.

#### Fase P3.5 — Envío correcto

20. presentar a Arlo como principal;
21. explicar falsa promesa, impacto inflado, desvío y flujo;
22. asignar a Mina el papel de contenido y a Felix el de operador financiero;
23. adjuntar dos o más categorías independientes por afirmación crítica;
24. proteger Hope, Violet y beneficiarios legítimos;
25. enviar con las alternativas de evidencia aceptadas, sin duplicar la misma prueba.

#### Trampas P3

- confundir difusión frecuente con control;
- interpretar IP/dispositivo compartido de Violet como culpabilidad;
- acusar al beneficiario porque su libro lleva el logotipo;
- acusar al procesador porque transportó dinero;
- tratar una factura legítima como evidencia de shell;
- usar “poca ayuda entregada” sin demostrar la ruta del desvío;
- pagar consultas amplias antes de comparar campaña, almacén y distribución.

El paquete fija `CLEAN_COLLAR` con principal, mecanismo, flujo, roles y protección correctos; las demás salidas siguen `CASE_CLOSED_KENNEL_WRECKED`, `THE_SCENT_WENT_COLD`, `BISCUIT_BUDGET_BLOWN`, `CHASED_EVERY_SQUIRREL` y `BARKING_UP_THE_WRONG_TREE` según la gravedad.

---

## 13. Carrera Adult Dog: casos y movimientos

Adult exige más actores legítimos, más infraestructura compartida, más documentos contradictorios y una mayor separación entre conocimiento y mera participación.

### A1 — The Bone Ledger (`BONE_LEDGER`)

**Mecanismo:** contabilidad manipulada, pasivos ocultos, sociedades instrumentales, diarios falsos y estados pulidos.  
**Presupuesto:** 80; candidatos 6; exactas 5; Genie 8; 50 filas; 8 iniciales.

#### Fase A1.1 — Entender la contabilidad

1. leer estados financieros, diarios de cierre, préstamos, garantías y registros de activos;
2. separar entidad reportante, SPE de financiación, vendedores shell y proyectos legítimos;
3. ordenar aprobaciones, asientos y movimientos de custodia;
4. crear hipótesis de pasivo oculto y factura sin soporte, sin acusar por nombre de proveedor.

#### Fase A1.2 — Control y pasivos ocultos

5. demostrar que Chester controla la entidad reportante, la SPE y los proveedores shell;
6. seguir los préstamos y garantías de Hollow Bone fuera de la consolidación;
7. comprobar que el problema es ocultación dentro del grupo, no simplemente deuda;
8. documentar quién aprobó, quién conocía y quién solo revisó.

#### Fase A1.3 — Facturas y activos

9. comparar órdenes de compra, facturas, servicios y existencia de activos de Brass Collar y Lantern Asset;
10. demostrar que las facturas carecen de servicios o activos soportados;
11. seguir activos capitalizados duplicados, ausentes o fuera de custodia normal;
12. enlazar la salida patrimonial con control y aprobación.

#### Fase A1.4 — Roles protegidos

13. probar que Greta publicó y conservó asientos engañosos con conocimiento;
14. probar que Marvin organizó facturas shell y movimientos de activos con conocimiento;
15. proteger a Amelia: elevó advertencias documentadas y no participó en el ocultamiento;
16. proteger a Lucy: carecía de autoridad, cuestionó diarios y preservó evidencia;
17. no convertir al auditor o whistleblower en principal por tener mucho acceso.

#### Fase A1.5 — Expediente

18. principal: Chester;
19. mecanismo: pasivos ocultos + facturas falsas + manipulación de activos;
20. roles: Greta y Marvin con conocimiento probado;
21. evidencia: control, garantías/diarios, facturas/órdenes, custodia de activos y comunicaciones;
22. alternativas y contradicciones deben quedar anotadas;
23. enviar solo cuando la cadena de pasivo, factura y movimiento esté completa.

**Trampas:** acusar a Amelia o Lucy por grado de acceso; tratar una filial legítima como shell; usar un asiento aislado como prueba de conocimiento; acusar a todos los directores; confundir la existencia de una deuda con fraude sin demostrar ocultación.

**Finales del paquete:** `CLEAN_COLLAR` desde 850 y sin falsas; `CASE_CLOSED_KENNEL_WRECKED` desde 700 con núcleo probado y una falsa; `THE_SCENT_WENT_COLD` desde 450; presupuesto agotado; selección masiva; o auditor/personal protegido como objetivo principal.

### A2 — Every Dog Gets a Downline (`DOWNLINE`)

**Mecanismo:** pirámide/downline, producto como cobertura, reclutamiento y comisiones con roles mixtos.  
**Presupuesto:** 80; candidatos 6; exactas 5; Genie 8; 50 filas; 8 iniciales.

#### Fases y movimientos correctos

1. mapear contratos, compras reales, seminarios, comisiones y líneas de reclutamiento;
2. demostrar que Rex controla el esquema y que la economía depende del reclutamiento;
3. seguir a Quincy como operador de comisiones;
4. seguir a Celeste como operadora de crecimiento/promoción;
5. probar el papel de Bruno como reclutador de élite;
6. comparar ventas minoristas reales con compras internas y recompensas por reclutar;
7. clasificar a Rosie como vendedora minorista genuina si su actividad está respaldada por clientes y producto;
8. clasificar a Tilly como rol mixto, víctima y reclutadora, sin convertir la participación en plena culpabilidad;
9. contrastar cuentas, direcciones y dispositivos de Tessa para no asumir que es la misma que Tilly;
10. separar procesador de pagos y proveedor legítimo;
11. explicar la dependencia económica del reclutamiento, no solo el número de nodos;
12. enviar a Rex, Quincy, Celeste y Bruno con roles diferenciados; proteger a Rosie y documentar el papel mixto de Tilly.

#### Trampas

- Rosie tiene muchas conexiones o beneficio, pero eso puede ser comercio real;
- Tilly, Marco o Daisy aparecen reclutando, pero no todos controlan la estructura;
- Tessa comparte cuenta/dirección/dispositivo y no por ello es Tilly;
- el procesador y el proveedor aparecen en muchas transacciones legítimas;
- un seminario agresivo no basta sin comisión, control y dependencia.

**Finales:** el paquete fija `CLEAN_COLLAR` en una resolución de economía, operadores, rol mixto y retail legítimo; exagerar un participante da `CASE_CLOSED_KENNEL_WRECKED`; quedarse en presión de reclutamiento da `THE_SCENT_WENT_COLD`; acusar a vendedores legítimos o víctimas da `BARKING_UP_THE_WRONG_TREE`.

### A3 — The Phantom Veterinary Clinic (`PHANTOM_VET`)

**Mecanismo:** reclamaciones veterinarias/aseguradoras falsas, procedimientos inexistentes, uso de licencia y desvío de pagos.  
**Presupuesto:** 80; candidatos 6; exactas 5; Genie 8; 50 filas; 8 iniciales.

#### Fases y movimientos correctos

1. comparar reclamaciones con citas, registros médicos, propietarios y agenda;
2. demostrar que Rowan controla la clínica y cuentas shell posteriores;
3. demostrar que Phantom presentó procedimientos sin citas, propietarios o evidencia médica;
4. aislar el uso de la credencial VET-NC-44119 de Elena;
5. verificar horario, dispositivo, quejas y agenda de Elena para demostrar que no participó;
6. atribuir a Mira la preparación/envío de lotes repetidos;
7. atribuir a Dexter la firma consciente de encuentros plantilla y bundles repetidos;
8. seguir los pagos a laboratorio shell, farmacia y cuentas personales;
9. proteger a Elena y a propietarios/rescates que no recibieron ni autorizaron tratamientos;
10. separar proveedor real, laboratorio, clínica y cuenta de desvío;
11. enviar con evidencia de credencial, reclamación, autoría, control y flujo de pago.

#### Trampas

- culpar a Elena porque su licencia aparece en los formularios;
- culpar a los dueños porque una reclamación usa sus datos;
- llamar a todo procedimiento repetido “error administrativo” sin seguir control;
- acusar a cualquier veterinario legítimo conectado al laboratorio;
- probar reclamación falsa sin probar control y destino del dinero.

**Finales:** `CLEAN_COLLAR` exige clínica, actores, uso de credencial, reclamaciones y desvío; acusar a Elena o un proveedor legítimo produce `BARKING_UP_THE_WRONG_TREE`.

### A4 — The Golden Fire Hydrant Contract (`GOLDEN_HYDRANT`)

**Mecanismo:** fraude de contratación pública, ofertas coordinadas, cambios inflados, empresas shell, kickbacks y trabajo de campo ficticio; contiene comparadores de emergencias legítimas.  
**Presupuesto:** 80; candidatos 6; exactas 5; Genie 8; 50 filas; 8 iniciales.

#### Fases y movimientos correctos

1. leer necesidad operativa, licitación, ofertas, puntuaciones, órdenes de cambio y certificaciones;
2. separar una emergencia real de una excusa para modificar precios;
3. demostrar que Gideon controla el contratista favorecido y la red shell;
4. comparar plantillas, precios, IP, comunicaciones y orden temporal de ofertas;
5. demostrar coordinación de ofertas entre Golden y licitadores acompañantes;
6. revisar puntuación prepublicación y aprobación para atribuir a Petra la manipulación de evaluación;
7. reconciliar cambios de contrato con trabajo de campo, GPS, fotos y excavación;
8. probar población de hidrantes duplicada o no soportada;
9. seguir pagos de subcontratistas a principales y Pointer Civic Advisory;
10. proteger a Hazel: documentó una necesidad real y no seleccionó proveedores ni aprobó facturas;
11. proteger a Iris: detectó anomalías y no tenía control de contratación/pago;
12. proteger a ingenieros, jefe de bomberos, inspectores y contratistas legítimos cuando la evidencia los exculpe;
13. enviar a Gideon y Petra con coordinación, trabajo fantasma, cambios y kickbacks enlazados.

#### Trampas

- acusar a Hazel porque inició la solicitud de emergencia;
- acusar a Iris porque conocía todos los documentos;
- usar el alto grado del jefe de bomberos/ingeniero como prueba de control;
- tratar toda oferta repetida como colusión sin comparar precio y comunicación;
- confundir una obra de emergencia legítima con la población duplicada del expediente;
- acusar a todos los subcontratistas por recibir pagos.

**Finales:** `CLEAN_COLLAR` requiere licitación, trabajo de campo, kickbacks y protección de funcionarios; el núcleo correcto con daño a un actor legítimo produce `CASE_CLOSED_KENNEL_WRECKED`; acusar a funcionario/ingeniero produce `BARKING_UP_THE_WRONG_TREE`.

---

## 14. Carrera Senior Dog: casos y movimientos

Senior reduce el margen de error y exige trabajar con identidad, control, temporalidad, jurisdicción, comparadores legítimos y roles intermediarios sin sobreinterpretar la infraestructura.

### V1 — Love, Leashes & Offshore Transfers (`LOVE_LEASHES_OFFSHORE`)

**Mecanismo:** manipulación romántica, fábrica de identidades, peticiones escalonadas de emergencia/paquete/legal/recuperación y transferencia transfronteriza.

#### Fases y movimientos correctos

1. separar personas, perfiles, imágenes, cuentas, dispositivos, plataformas y organizaciones;
2. demostrar que Serena controla la fábrica de identidades y la red corporativa;
3. identificar reutilización de imágenes, datos de recuperación, dispositivos y plantillas;
4. reconstruir las etapas de grooming: confianza → emergencia → paquete → exigencia legal/recuperación;
5. identificar a Adrian como operador del mecanismo de grooming;
6. demostrar que Kendra y Harbor Heart emitieron exigencias legales/recuperación no verificadas conectadas a cuentas controladas;
7. demostrar que los registros de Star Paw reutilizan etiquetas, tracking, eventos y demandas de pago;
8. seguir fondos de víctimas por intermediarios domésticos hasta cuentas offshore y distribuciones de Quinn;
9. diferenciar a Basil y Vera como facilitadores conocedores;
10. proteger a Theo: fue manipulado sin conocer el fraude;
11. proteger a Nina: reenvió un paquete sin controlar persona, petición o dinero;
12. reconocer la relación genuina de Clara y Henry mediante mensajes únicos, viajes, remesas y soporte independiente;
13. enviar a Serena y roles operativos con evidencia de perfiles, mensajes, bancos y cuentas.

#### Trampas específicas

- Evelyn no es culpable por enviar dinero o confiar;
- Bernard no se vuelve cómplice por continuar una conversación;
- Theo no es mule conocedor solo porque el dinero pasó por su cuenta;
- Nina no es operadora por reenviar un paquete;
- una relación a distancia no convierte a Clara o Henry en fraude;
- un courier o un procesador internacional no es ilícito solo por cruzar fronteras;
- Moonlight no es Moonlit Leash Media solo por parecido.

**Finales:** `CLEAN_COLLAR` exige fábrica, grooming, flujo offshore y distinción entre víctimas y facilitadores. Culpar a víctima o mule involuntario produce `BARKING_UP_THE_WRONG_TREE`; el núcleo correcto con un rol exagerado, `CASE_CLOSED_KENNEL_WRECKED`.

### V2 — The Long Con at Crypto Kennel (`CRYPTO_KENNEL_LONG_CON`)

**Mecanismo:** fraude de inversión prolongado, saldos/plataforma ficticios, tokens, bloqueos de retirada, barrido de wallets y flujo offshore.

#### Fases V2 y movimientos correctos

1. comparar saldos mostrados con activos externos y precios verificables;
2. demostrar que Lyra controla Crypto Kennel y sus frentes;
3. reconstruir confianza, pequeñas ganancias, upgrades y urgencia;
4. probar que el ledger de plataforma no coincide con activos reales;
5. seguir la infraestructura administrativa de Bone Vault y atribuir control de tokens a Bruno;
6. identificar a Silas como operador de cobro de tasas de retirada;
7. seguir barridos, bridges, KYC, distribución y cash-out hacia cuentas offshore de Mara;
8. diferenciar a Gavin y Vera como facilitadores conocedores;
9. proteger a Tessa: no tiene control de plataforma, aunque aparezca en comunicaciones;
10. proteger a Nora: moderaba mensajes, pero no controlaba precios, wallets ni retiros;
11. utilizar Clara, Henry, ClearChain y Open Paw como comparadores de actividad legítima;
12. enviar a Lyra con fake platform, long con, fees, tokens, sweeps y offshore flow.

#### Trampas

- todo inversor con una ganancia no es operador;
- un developer o exchange con actividad legítima no es automáticamente parte del fraude;
- un moderador con muchos mensajes no controla la plataforma;
- una wallet común requiere control, administración y beneficios, no solo una coincidencia;
- tasas de retirada son mecanismo solo si se vinculan a bloqueo y destino;
- acusar a Tessa o Nora como principales produce el peor final.

**Reglas de final observadas:** clean desde 870 sin falsas; caso cerrado desde 720 con principal, fake platform y flujo offshore pero un rol exagerado; rastro frío desde 480; presupuesto, selección masiva o víctima/agente involuntario como principal en los otros finales.

### V3 — The Panama Pawpers (`PANAMA_PAWPERS`)

**Mecanismo:** estructuras offshore, beneficiario efectivo oculto, nominees, facturas falsas, layering, distribuciones y ambigüedad entre estructuras legales y abuso.

#### Fases V3 y movimientos correctos

1. abrir registros de constitución, trusts, agentes, directores nominales, contratos y cuentas;
2. distinguir entidad legal, nombre comercial, lookalike y empresa controlada;
3. demostrar que Marcellus es beneficiario efectivo y beneficiario económico;
4. seguir a Iris en formaciones, filings, logins, plantillas y comunicaciones;
5. seguir a Nolan como coordinador de nominee directors y declaraciones incompletas;
6. atribuir a Beatrice diseño consciente de ocultación mediante comunicaciones, engagement y KYC;
7. separar el trabajo profesional legítimo de los actos de diseño de concealment;
8. identificar facturas falsas de consulting, IP y management emitidas por entidades controladas de Crown;
9. reconstruir layering por shells, trusts, jurisdicciones y cuentas offshore;
10. seguir distribución y retorno de fondos a Marcellus y Felix;
11. reconocer trusts/fondos legítimos con propósito, propietarios, auditoría y KYC apoyados;
12. proteger a June, Vera, Colin, Hope, Tessa y firmas legítimas cuando solo existe asociación;
13. mantener distintos a los lookalikes de Crown y de Marcellus;
14. enviar con ownership, filings, nominees, legal structure, false invoices, layering, distribution, comparador legítimo y hard negative.

#### Trampas

- June no es culpable por presentar muchas sociedades;
- Vera no es culpable solo por ser trustee;
- Hope no es culpable solo por ser beneficiaria;
- Tessa no es facilitadora conocedora solo por manejar documentos;
- un registered agent de alto grado no controla automáticamente la red;
- un fondo offshore no es fraudulento por estar offshore;
- un lookalike no es Crown Harbor;
- un agente legal no se convierte en autor por aparecer en la cadena.

**Reglas de final:** clean desde 870 sin falsas; núcleo probado con un rol exagerado como `CASE_CLOSED_KENNEL_WRECKED`; shells sin beneficiario/flujo completo como `THE_SCENT_WENT_COLD`; agente, beneficiario o fondo legítimo como objetivo principal como `BARKING_UP_THE_WRONG_TREE`.

---

## 15. Secuencias de fallo de producción y rutas de aprendizaje

Las siguientes coreografías son las secuencias funcionales que deben probarse en cada paquete cuando se serialicen sus escenarios. No se presentan como fixtures actuales: son la traducción jugable de las trampas, afirmaciones obligatorias y finales que ya están descritos en los paquetes.

### 15.1 Patrón común de fallo

Para cada caso deben existir, como mínimo, estas seis rutas:

1. **Fallo parcial:** encontrar una anomalía y enviar sin principal, mecanismo o flujo completos → `THE_SCENT_WENT_COLD`.
2. **Fallo económico:** gastar en consultas amplias o repetidas, llegar a cero y enviar con claims incompletos → `BISCUIT_BUDGET_BLOWN`.
3. **Fallo masivo:** seleccionar todo lo conectable y acusar sin evidencia individual → `CHASED_EVERY_SQUIRREL`.
4. **Fallo de árbol equivocado:** seleccionar como principal a víctima, reportero, auditor, proveedor o infraestructura legítima → `BARKING_UP_THE_WRONG_TREE`.
5. **Fallo de daño limitado:** acertar principal y mecanismo, pero acusar a un actor secundario protegido → `CASE_CLOSED_KENNEL_WRECKED`.
6. **Fallo de precisión:** mezclar identidades, campos exactos, papeles y culpa hasta que el expediente sea incompatible con la evidencia → final incorrecto según la precedencia del caso.

### 15.2 Coreografías por caso

#### P1 — Maddog

- **Parcial:** inspeccionar estados, detectar ganancias imposibles y enviar sin seguir depósitos posteriores a pagos anteriores.
- **Económico:** pedir “todos los inversores sospechosos”, repetir coincidencias de nombre y no completar la cuenta 9921.
- **Masivo:** acusar a Maxwell, Silas, Nina, Hazel, empleados, inversores y Blue Bone por aparecer en la red.
- **Árbol equivocado:** enviar a Nina o Hazel como principal.
- **Daño limitado:** presentar a Maxwell y Ponzi, pero marcar a Nina como operadora por su acceso.
- **Precisión:** fusionar todos los Maxwell/Blue Bone y usar los estados fabricados como confirmación bancaria.

#### P2 — CEO Who Barked Twice

- **Parcial:** demostrar que la factura cambió, pero no seguir buzón, cuenta 8842 y dispersión.
- **Económico:** buscar “cualquier correo sospechoso” y gastar el presupuesto antes de comparar 2207/8842.
- **Masivo:** acusar a Bea, Penny, Copper Paw, Victor, Ivy, Grant y Rowan sin separar papeles.
- **Árbol equivocado:** enviar a Bea o Penny como coordinadora principal.
- **Daño limitado:** acertar Rowan y desvío, pero acusar a Copper Paw o Penny como cómplices.
- **Precisión:** llamar a Ivy controladora económica o a Grant operador técnico sin la evidencia de sus respectivas funciones.

#### P3 — Biscuit Relief

- **Parcial:** detectar impacto inflado, pero no demostrar liquidaciones, shell vendors y cuentas personales.
- **Económico:** consultar todo lo “sospechoso” de la campaña y agotar créditos antes de comparar almacén y beneficiarios.
- **Masivo:** acusar a voluntarios, beneficiarios, procesador, proveedores y trabajadores por marca compartida.
- **Árbol equivocado:** enviar a Hope, Violet o PawBridge como autores.
- **Daño limitado:** acertar Arlo y desvío, pero acusar a Priya porque procesó donaciones.
- **Precisión:** atribuir a Mina control financiero o a Felix la autoría completa de la campaña.

#### A1 — Bone Ledger

- **Parcial:** encontrar diarios falsos sin unir Chester, Hollow Bone, facturas y activos.
- **Económico:** ejecutar búsquedas amplias de todas las filiales y no reconciliar una sola cadena de pasivo.
- **Masivo:** acusar a cada director, auditor, filial, vendedor y trabajador.
- **Árbol equivocado:** enviar a Amelia o Lucy como principal.
- **Daño limitado:** acertar Chester, pero acusar a Amelia por haber visto el problema.
- **Precisión:** tratar una deuda legítima, una filial o un auditor como evidencia de shell/concealment sin control ni intención.

#### A2 — Downline

- **Parcial:** observar reclutamiento intenso sin demostrar comisiones, dependencia económica y control de Rex.
- **Económico:** pedir todos los participantes y repetir vínculos de dirección/dispositivo sin reconciliar retail y comisiones.
- **Masivo:** acusar a todos los reclutadores, clientes, procesador y proveedor.
- **Árbol equivocado:** enviar a Rosie o Tilly como principal sin distinguir retail/rol mixto.
- **Daño limitado:** acertar Rex y el esquema, pero marcar a Rosie como operadora por su volumen de ventas.
- **Precisión:** fusionar Tessa con Tilly y convertir una compra de producto en prueba de pirámide.

#### A3 — Phantom Veterinary Clinic

- **Parcial:** demostrar reclamaciones sin cita, pero no seguir credencial, control de Rowan y pagos.
- **Económico:** pedir todas las coincidencias de licencias y repetir consultas de dueños sin reconstruir lotes.
- **Masivo:** acusar a todos los dueños, veterinarios, laboratorios, farmacias y proveedores.
- **Árbol equivocado:** enviar a Elena como principal.
- **Daño limitado:** acertar Rowan, pero llamar cómplice a Elena o a un proveedor legítimo.
- **Precisión:** confundir licencia utilizada con participación personal o atribuir a Dexter la coordinación completa de la clínica.

#### A4 — Golden Hydrant

- **Parcial:** detectar ofertas parecidas sin conectar puntuación, cambio de contrato, trabajo fantasma y kickback.
- **Económico:** pedir todos los contratos de emergencia y perder créditos antes de reconciliar GPS, fotos y campo.
- **Masivo:** acusar a licitadores, inspectores, ingenieros, jefe de bomberos, subcontratistas y denunciantes.
- **Árbol equivocado:** enviar a Hazel o a Iris como principales.
- **Daño limitado:** acertar Gideon/Petra, pero acusar al funcionario que documentó una necesidad real.
- **Precisión:** llamar colusión a toda oferta repetida sin comunicación, precio coordinado o control común.

#### V1 — Love, Leashes & Offshore

- **Parcial:** encontrar perfiles reutilizados sin probar grooming, exigencias, flujo offshore y Serena.
- **Económico:** buscar todas las relaciones internacionales y agotar créditos sin seguir una cadena de pagos.
- **Masivo:** acusar víctimas, parejas, courier, procesadores, facilitadores y organizaciones legítimas.
- **Árbol equivocado:** enviar a Clara, Henry, Theo o Nina como principal.
- **Daño limitado:** acertar Serena, pero marcar a Theo/Nina como mules conocedores.
- **Precisión:** fusionar Moonlight con Moonlit o usar distancia geográfica como identidad/culpabilidad.

#### V2 — Crypto Kennel

- **Parcial:** detectar precios falsos sin unir Lyra, tokens, fees, sweeps y offshore.
- **Económico:** hacer consultas masivas sobre wallets y exchanges antes de comparar ledger y activos externos.
- **Masivo:** acusar a inversores, exchange, developer, moderadores y proveedores legítimos.
- **Árbol equivocado:** enviar a Tessa o Nora como principal.
- **Daño limitado:** acertar Lyra, pero acusar a Nora por moderar o a un exchange por procesar operaciones.
- **Precisión:** tratar una wallet común o un token compartido como control probado sin administración ni beneficio.

#### V3 — Panama Pawpers

- **Parcial:** encontrar shells y nominees sin demostrar beneficiario efectivo, layering y distribución.
- **Económico:** investigar todas las jurisdicciones y agentes sin fijar primero el ownership de Marcellus.
- **Masivo:** acusar a cada trustee, beneficiary, registered agent, fondo y firma legal.
- **Árbol equivocado:** enviar a June, Vera, Hope, Tessa o el fondo legítimo.
- **Daño limitado:** acertar Marcellus y flujo, pero atribuir automáticamente a un agente legal toda la ocultación.
- **Precisión:** fusionar Crown con el lookalike o interpretar offshore como sinónimo de fraudulento.

### 15.3 Hacks legítimos de jugador

Estos atajos son estrategias permitidas, no exploits:

1. **Empieza por procedencia, no por el grafo.** Abre el registro y entiende de dónde sale cada relación.
2. **Formula primero la afirmación.** Antes de pagar, escribe mentalmente “quiero probar control”, “quiero probar flujo” o “quiero excluir a esta persona”.
3. **Una consulta, una pregunta.** Genie rinde mejor cuando la pregunta tiene objeto, filtro y ventana temporal concretos.
4. **Usa la lista para precisión y el grafo para estructura.** La lista permite fechas, importes y campos; el grafo permite ciclos, rutas y agrupación.
5. **Reserva créditos para el cuello de botella.** Si ya tienes control y mecanismo, no gastes en una consulta decorativa.
6. **Acepta un no-resultado válido.** No es automáticamente un fallo; es información sobre el alcance de la búsqueda.
7. **Busca evidencia exculpatoria temprano.** Proteger un actor no es una tarea de cierre; evita que una primera impresión contamine el expediente.
8. **Distingue la relación de la afirmación.** “Comparte IP” puede apoyar una investigación, pero no equivale a “controla la cuenta”.
9. **Usa dos categorías independientes.** Una factura más otra comunicación es mejor que cinco variantes de la misma fila.
10. **Anota limitaciones en el momento.** Una cámara ausente o un KYC nulo deben registrarse antes de olvidar su significado.
11. **No cierres por número de sospechosos.** El expediente correcto suele tener menos actores y más roles.
12. **Revisa el presupuesto antes de confirmar.** El coste de la próxima acción debe responder a una necesidad, no a curiosidad.

### 15.4 Cheat sheet de investigación

Antes de cada pago:

```text
[ ] ¿Qué afirmación quiero probar?
[ ] ¿Qué registros ya están revelados?
[ ] ¿La acción trabaja solo sobre esos registros?
[ ] ¿Cuál es el coste y el límite?
[ ] ¿Puede devolver cero resultados?
[ ] ¿Qué evidencia independiente tengo si no pago?
[ ] ¿Estoy buscando datos o intentando que la herramienta acuse?
```

Antes de enviar:

```text
[ ] Principal identificado por control, beneficio y/o autorización.
[ ] Mecanismo explicado en orden temporal.
[ ] Flujo de dinero/documentos reconstruido.
[ ] Roles operativos diferenciados.
[ ] Víctimas, testigos, auditores, empleados engañados y proveedores protegidos.
[ ] Identidades candidatas clasificadas, no fusionadas por reflejo.
[ ] Relaciones exactas interpretadas como asociación.
[ ] Dos o más familias de evidencia por conclusión crítica.
[ ] Alternativas y contradicciones anotadas.
[ ] Cada afirmación tiene evidencia enlazada.
[ ] Ningún pago pendiente.
[ ] La selección no es una acusación masiva.
```

### 15.5 Trampas de diseño que el juego debe hacer visibles

| Trampa | Síntoma | Respuesta correcta |
|---|---|---|
| Nodo central | Un actor tiene muchos enlaces | Preguntar si es banco, proveedor, oficina o infraestructura |
| Nombre parecido | Dos registros comparten nombre | Buscar contactos, control y contexto antes de fusionar |
| Campo compartido | Misma dirección, IP o teléfono | Ver si es familia, sede, quiosco o servicio común |
| Pago recibido | Una cuenta aparece en el flujo | Seguir autorización, conocimiento, beneficio y control |
| Acceso técnico | Un empleado puede entrar | Buscar acción, intención, beneficio y comunicaciones |
| Documento perfecto | Estado o factura muy pulida | Compararla con fuente, activo, servicio y cronología |
| Ausencia de dato | Cámara/KYC/archivo no disponible | Declarar limitación, no convertir ausencia en negativo |
| Testimonio conflictivo | Dos personas cuentan cosas distintas | Registrar incertidumbre y corroborar por fuentes independientes |
| Consulta amplia | “Dame todo lo sospechoso” | Rechazar/limitar y preguntar por mecanismo verificable |
| Select-all | Todo parece sospechoso | Reducir a claims y evidencia necesarias |

### 15.6 Límites de los “cheats” reales

No son jugadas válidas:

- manipular el navegador para cambiar créditos;
- leer bundles, mapas de código, logs o respuestas para obtener la verdad oculta;
- recargar un guardado clasificado para recuperar créditos;
- duplicar un clic para conseguir dos resultados con un cobro;
- pedir acceso entre casos o a datos no revelados;
- convertir una hipótesis manual en hecho mediante el texto del expediente;
- usar errores de proveedor, modo Practice o fixtures de QA para progresar en Ranked;
- tratar el audio, las posiciones del grafo o los colores como pistas secretas.

El jugador puede denunciar un fallo sin que el fallo se convierta en una regla de juego.

---

## 16. Arquitectura funcional de la experiencia

Esta sección describe responsabilidades observables y límites de comportamiento, no componentes ni código.

### 16.1 Responsabilidades

| Área funcional | Debe decidir |
|---|---|
| Identidad/cuenta | Quién puede entrar y qué carreras posee |
| Catálogo | Qué casos existen, estado, orden y razón de disponibilidad |
| Ronda | Caso, modo, perfil, versión, presupuesto y estado inmutable |
| Estado revelado | Qué registros, relaciones y documentos puede ver el jugador |
| Economía | Precio, confirmación, débito, no-resultado, devolución y reconciliación |
| Procedencia | Si una relación es directa, manual, candidata o exacta |
| Expediente | Cómo se expresan identidad, rol, culpa, daño, claims, evidencia e incertidumbre |
| Evaluación | Score, puertas, penalizaciones, final, coaching y progresión |
| Narrativa | Apertura, briefing, transcript, cierre y debrief |
| Accesibilidad | Equivalentes semánticos y operación sin audio/grafo directo |
| Ranking | Opt-in, segmento, desempates, privacidad y retirada |

Ninguna de estas áreas debe permitir que una vista decorativa, un proveedor de análisis o el navegador se convierta en autoridad de culpabilidad.

### 16.2 Flujo funcional de una acción pagada

```text
Jugador formula intención
        ↓
Validación gratuita del alcance
        ↓
Cálculo de cotización y advertencias
        ↓
Confirmación explícita
        ↓
Reserva/débito único
        ↓
Resultado: datos, no-resultado, fallo o recuperación
        ↓
Procedencia + historial + estado económico
        ↓
Estado revelado coherente en lista y grafo
```

Un timeout nunca salta directamente de “en ejecución” a “fallido”. Primero se reconcilia.

### 16.3 Flujo funcional del expediente

```text
Registro / relación / documento
        ↓
Interpretación del jugador
        ↓
Afirmación explícita
        ↓
Evidencia enlazada y procedencia
        ↓
Actor + rol + culpabilidad + daño + incertidumbre
        ↓
Advertencias
        ↓
Instantánea inmutable
        ↓
Score + final + coaching + debrief
```

La evaluación no reescribe el expediente del jugador. Si el expediente es incompleto, el resultado lo explica como incompleto.

### 16.4 Transiciones de carrera

```text
Caso OPEN
  → ronda ACTIVE
  → expediente SUBMISSION_PENDING
  → evaluación EVALUATION_PENDING
  → caso CLOSED
  → siguiente caso OPEN
```

Academy, Practice, Review, Replay y Kennel Lab se bifurcan fuera de la progresión clasificada.

### 16.5 Interacción de lista, grafo y expediente

```text
Una selección común
     ↙       ↓       ↘
 Lista    Grafo    Acciones
     ↘       ↓       ↙
 Estado revelado común
          ↓
      Expediente
```

La selección cambia la vista y prepara una acción; no cambia créditos por sí misma. Una arista no crea una acusación. Una acusación no existe hasta que el jugador la coloca en el expediente y la envía.

---

## 17. Pantallas actualmente observadas frente al diseño completo

### 17.1 Conjunto de pantallas vigente observado

El archivo de definición de pantallas actual declara:

1. `LAUNCH`: comenzar o reanudar;
2. `PATH_SELECTION`: elegir sección;
3. `CASE_SELECTION`: elegir caso;
4. `CASE_INTRODUCTION`: páginas de apertura y transcript;
5. `INVESTIGATION_BOARD`: tablero de ronda;
6. `CASE_RESOLUTION`: pantalla interna declarada, todavía sin acciones/transiciones públicas.

El repositorio antiguo añade históricamente login, selección de ruta, cuatro selectores de casos y un `board-empty`. Es una evidencia de evolución, no una especificación de la experiencia final.

### 17.2 Pantallas que faltan para completar la promesa funcional

Para que el juego consolidado esté completo, deben existir funcionalmente:

- autenticación y recuperación;
- dashboard multi-carrera;
- catálogo con estados y razones;
- confirmación de carrera;
- apertura/transcript/briefing;
- tablero con lista y grafo equivalentes;
- cotización y resultado de cada acción;
- inspector de evidencia;
- expediente estructurado;
- revisión previa al envío;
- espera de evaluación y recuperación;
- score, final y coaching;
- cómic de cierre y debrief;
- leaderboard opt-in y Casebook Bloopers opt-in;
- Review, Practice y Revisit;
- preferencias de audio, movimiento, contraste y ayuda.

Esta lista describe funcionalidad de producto, no una lista de archivos o componentes que deban construirse.

---

## 18. Auditoría de fuentes realizada

### 18.1 Inventario recursivo

Se hizo inventario recursivo de todas las rutas de las carpetas solicitadas antes de redactar. El volumen observado fue:

| Fuente | Archivos | Tamaño aproximado | Tratamiento |
|---|---:|---:|---|
| `C:\ANGEL\Personal\Articles\FGA` | 50 | 158,7 MB | Lectura semántica de artículos, planes, documentos, audio, PDF, presentación, imágenes y archivos auxiliares |
| `fraud-graph-arena` actual | 12.296 | 1,37 GB | Lectura semántica de especificaciones, paquetes, pantallas, casos, guion y documentación; inventario del resto generado/vendor |
| `fraud-graph-arena-old` | 19.116 | 1,88 GB | Lectura semántica de reglas, contratos de juego, pantallas, casos, economía, evaluator y evolución histórica; inventario del resto generado/vendor |
| `articles/src/content/articles/fga` | 22 Markdown | 580 KB | Revisión de los 22 artículos y del artículo de Data Forensics |
| `angelic-assets/images/articles/fga` | 46 imágenes | 97,8 MB | Revisión de formatos, dimensiones, hashes, duplicados PNG/WEBP y contacto visual de las 46 piezas |

Los conteos de los dos repositorios incluyen dependencias, caches, mapas, builds, bytecode, zips y artefactos generados. Esos archivos fueron evaluados uno por uno como inventario y clasificados como no fuente de reglas de juego; no se ha atribuido a una dependencia o a un bytecode ninguna decisión de diseño.

### 18.2 Artículos de la serie revisados

Se revisaron los 22 Markdown:

`00-the-game-starts-here`, `01-its-alive-but-it-does-nothing`, `02-typewriter-of-the-living-dead`, `03-screen-me-up-before-you-go-go`, `04-the-dog-ate-my-data-contract`, `05-the-case-of-the-copycat-tables`, `06-who-let-the-graphs-out`, `07-every-node-you-take`, `08-bring-me-the-usual-suspects`, `09-zingg-me-a-river`, `10-graphframes-of-mind`, `11-money-for-nothing-evidence-for-everything`, `12-case-me-if-you-can`, `13-puppy-love-adult-problems`, `14-nobody-expects-the-fraud-inquisition`, `15-the-world-around-the-case`, `16-test-me-baby-one-more-time`, `17-docker-i-hardly-know-her`, `18-log-me-tender`, `19-the-board-must-go-on`, `20-nothing-compares-2-mvp` y `data-forensics-with-databricks-zingg-and-graphframes`.

Contribución funcional consolidada:

- 00: bucle de investigación, economía, expediente y ley central;
- 01: camino Academy-first y advertencia de que el MVP inicial era un tablero vacío;
- 02: tablero, typewriter, lista/grafo, responsive, foco y composición;
- 03: pantallas, navegación, guards y transiciones observables;
- 04: semántica de registros, entidades, candidatos, asociación, control y culpabilidad;
- 05: persistencia, versiones y separación de estado;
- 06–08: grafo, nodos, sospechosos, infraestructura y lectura de conexiones;
- 09–10: candidatos de identidad y relaciones exactas;
- 11–12: evidencia, claims, expediente y cierre;
- 13: Puppy/Adult y progresión;
- 14: evaluación, consecuencias y protección frente a la “inquisición”; 
- 15: mundo alrededor del caso y debrief;
- 16: pruebas de las reglas;
- 17: empaquetado/liberación, usado aquí solo como contexto histórico;
- 18: logs, degradación y fallo visible;
- 19: versiones, inmutabilidad y rondas;
- 20: definición del MVP significativo y sus límites;
- Data Forensics: similitud, coincidencias, nulos, nombres comunes, direcciones, entidades corporativas, productos, confianza de modelo, filtros deterministas y necesidad de revisión humana.

### 18.3 Carpeta personal FGA

Se revisaron los 50 archivos. Los documentos que más directamente alimentan este guion son:

- `Fraud Graph Arena — Master Series Outline Updated.md`;
- `FGA_Development_Series_Outline_07-19.md`;
- artículos y notas de FGA 03–09;
- `FGA_Iteration_03_Codex_Implementation_and_Test_Plan.md`;
- `FGA_Iteration_04_Codex_Implementation_and_Test_Plan.md`;
- `FGA_Iteration_05_Codex_Implementation_and_Test_Plan.md`;
- `FGA_Unified_Static_Implementation_Gap_Audit_Pending_Tasks.md`;
- `FGA_09_RECOMMENDATION_AUDIT.md`;
- `FGA-04_Cambios_Mejoras_y_Correcciones.md`;
- `Next in the Series — FGA 08_ Bring Me the Usual Suspects.md`;
- `notas.txt`, `youtube.txt` y `script.txt`;
- `fraud_graph_arena_demo_english.html` y `fraud_graph_arena_talk.html`;
- los 12 PNG personales;
- los siete documentos ofimáticos/PDF de `Data Forensics` y el script auxiliar.

El DOCX de FGA 05 tiene tamaño cero y no aporta contenido legible; se registra como hueco de fuente, no se rellena con una inferencia. El script Python y su bytecode se excluyen de la descripción de jugabilidad.

### 18.4 Documentos ofimáticos, PDF y presentación

Se extrajo el texto legible de los DOCX, se comprobó la estructura de la presentación y se renderizaron/revisaron visualmente las 34 páginas del PDF y las 40 imágenes embebidas en la presentación. El PDF es esencialmente un deck visual, por lo que su texto no siempre está disponible como capa extraíble. Aportaciones relevantes:

- FGA 00–03 repiten y desarrollan el recorrido, el tablero, las pantallas y la separación entre obra visual y comportamiento;
- `Data Forensics - The article.docx` refuerza las trampas de nombres comunes, teléfonos compartidos, direcciones, entidades corporativas, valores nulos, Unicode y confianza de matching;
- `Demo.docx` fija el concepto de preguntas naturales acotadas, filtros deterministas, candidatos, red, selección y guardado de caso; sus requisitos de plataforma se han excluido;
- `Data Forensics.pdf` y `Data Forensics.pptx` son materiales de apoyo visual/educativo de 34 páginas y 39 diapositivas; muestran deduplicación, linkage, canonicalización, Zingg, GraphFrames, componentes, propagación y una demo conceptual.
- Las páginas/imágenes finales de Data Forensics muestran un mockup de selección `EASY / MEDIUM / HARD`, un tablero de grafo con panel de caso y una puerta “Private Paw”. Se registran como referencias visuales históricas/conceptuales: la autoridad actual usa `Detective Academy`, `Puppy`, `Adult Dog` y `Senior Dog`, y por tanto no se copia automáticamente esa nomenclatura ni se interpreta el mockup como pantalla implementada.
- La arquitectura gráfica de esas láminas se ha usado únicamente para confirmar la intención de tablero, controles y panel de caso; sus rótulos técnicos no se convierten en reglas de jugador.

### 18.5 Imágenes de artículos

Se revisaron las 46 imágenes de las 23 carpetas, dos por artículo, con seis variantes WEBP además de PNG. La auditoría visual confirma una identidad coherente:

- portada tipo periódico noir `The Dogtective`;
- páginas interiores con paneles, fichas, gráficos, tablas y máquinas de escribir;
- paleta sepia/negro, papel envejecido y humor de detective;
- continuidad visual entre artículo técnico y juego;
- variantes verticales y horizontales según el artículo;
- pares PNG/WEBP visualmente equivalentes en los artículos 03, 05 y 06.

Las imágenes explican atmósfera y conceptos, pero no se han usado como fuente única de una regla cuando el texto o el paquete de caso ofrece una definición más precisa. La interfaz final debe mantener el texto funcional fuera de las imágenes para conservar traducción, accesibilidad y estado real.

### 18.6 Presentación HTML adjunta

`fraud_graph_arena_talk.html` es una presentación con guion de 18 diapositivas. Su contenido útil para jugabilidad es:

- semilla → pregunta de identidad/grafo → control presupuestario → evidencia → envío;
- selección gratuita y proveedor como ayuda, no como verdad;
- demo de Academy con identidad por 3 créditos y GraphFrames por 3;
- radio como atmósfera;
- tablero y case file como destino del razonamiento.

Las teclas de flechas, espacio, `I`, `N`, `V`, `F`, `T`, `Home`, `End` y `?` pertenecen al visor de diapositivas; no son controles que el jugador deba memorizar.

---

## 19. Matriz de estado de los paquetes de caso

| Grupo | Afirmaciones | Evidencia | Alternativas | Prohibiciones | Finales | Escenarios exactos |
|---|---:|---:|---:|---:|---:|---:|
| T1 | Sí | Sí | controladas | Sí | Sí | Sí |
| T2 | Sí | Sí | controladas | Sí | Sí | Sí |
| T3 | Sí | Sí | controladas | Sí | Sí | Sí |
| P1 | Sí | Sí | Sí | Sí | vacío observado | Vacío |
| P2–P3 | Sí | Sí | Sí | Sí | Sí | Vacío |
| A1–A4 | Sí | Sí | según caso | Sí | Sí | Vacío |
| V1–V3 | Sí | Sí | según caso | Sí | Sí | Vacío |

Consecuencia de diseño: no se debe presentar la secuencia de producción de este documento como una prueba ya ejecutada. Antes de declarar Ranked completo, cada caso necesita escenarios dorados, puertas de fallo, puntuación esperada, créditos restantes, acusaciones falsas y orden de precedencia serializados y probados.

---

### 19.1 Requisitos mínimos de evidencia por caso de producción

Los mínimos y pesos siguientes proceden de `evidence_requirements.csv`. `Mín.` es el número de elementos distintos exigidos para cubrir la afirmación; `Puntos` es el peso actual del requisito, no la puntuación final completa.

#### Puppy

| Caso | Claim | Familia de evidencia | Mín. | Puntos |
|---|---|---|---:|---:|
| P1 | Control de Maxwell | Control/propiedad | 2 | 120 |
| P1 | Flujo Ponzi | Cronología bancaria | 2 | 140 |
| P1 | Estados falsos | Custodia de estados | 2 | 120 |
| P1 | Desvío a cuenta 9921 | Propiedad/transferencia | 2 | 100 |
| P1 | Silas conocedor | Ventas/comunicación temporal | 2 | 90 |
| P1 | Nina inocente | Acceso/comunicación exculpatoria | 2 | 70 |
| P1 | Hazel víctima | Pérdida/sin beneficio | 2 | 70 |
| P2 | Mecanismo completo | Mecanismo/cronología | 2 | 170 |
| P2 | Rowan coordinador | Identidad/control/comunicación | 2 | 150 |
| P2 | Ivy técnica | Dominio/buzón/autenticación | 2 | 120 |
| P2 | Grant mule | Propiedad de cuenta/flujo | 2 | 100 |
| P2 | Sustitución | Factura/proveedor | 2 | 140 |
| P2 | Flujo 420.000 BSC | Flujo bancario | 2 | 120 |
| P2 | Compromiso de Penny | Regla de buzón/login | 2 | 80 |
| P2 | Bea inocente | Comunicación/viaje | 2 | 50 |
| P2 | Penny inocente | Acceso/beneficio | 2 | 35 |
| P2 | Proveedor inocente | Confirmación/proveedor/dominio | 2 | 15 |
| P3 | Control de Arlo | Control/propiedad | 2 | 130 |
| P3 | Desvío de donaciones | Liquidación/flujo bancario | 3 | 150 |
| P3 | Impacto inflado | Campaña/beneficiario/almacén | 3 | 130 |
| P3 | Mina conocedora | Autoría/comunicación | 2 | 95 |
| P3 | Felix conocedor | Aprobación/comunicación | 2 | 95 |
| P3 | Hope protegida | Sin beneficio/pérdida propia | 2 | 80 |
| P3 | Violet protegida | Acceso/distribución verificada | 2 | 70 |
| P3 | Beneficiarios infrafinanciados | Solicitud/distribución | 2 | 70 |

#### Adult Dog

| Caso | Claim | Familia de evidencia | Mín. | Puntos |
|---|---|---|---:|---:|
| A1 | Chester principal | Control/propiedad/aprobación | 3 | 130 |
| A1 | Pasivos ocultos | Préstamo/garantía/diario | 3 | 150 |
| A1 | Facturas falsas | Orden/factura/pago/existencia | 3 | 120 |
| A1 | Apropiación de activos | Registro/serie/movimiento | 3 | 120 |
| A1 | Greta conocedora | Autoría de diario/comunicación | 2 | 95 |
| A1 | Marvin conocedor | Compras/custodia | 2 | 95 |
| A1 | Amelia protegida | Advertencia/escalado de auditoría | 2 | 75 |
| A1 | Lucy protegida | Límites de acceso/whistleblower | 2 | 65 |
| A2 | Rex principal | Control/identidad/pagos | 3 | 150 |
| A2 | Mecanismo piramidal | Sponsor/orden/comisión/economía | 4 | 190 |
| A2 | Quincy comisiones | Autoría de comisión/mensaje | 2 | 90 |
| A2 | Celeste crecimiento | Mensajes/seminarios/social | 2 | 90 |
| A2 | Bruno reclutador | Sponsor/seminario/comisión | 2 | 80 |
| A2 | Rosie retail legítimo | Ventas/productos/proveedor | 3 | 90 |
| A2 | Tilly rol mixto | Sponsor/economía/quejas | 3 | 90 |
| A2 | Sesgo testimonial | Plantilla/economía | 3 | 80 |
| A3 | Rowan principal | Control/KYC/flujo | 3 | 130 |
| A3 | Reclamaciones Phantom | Dueño/cita/evidencia médica | 3 | 160 |
| A3 | Credencial de Elena | Licencia/agenda/dispositivo/queja | 3 | 110 |
| A3 | Mira conocedora | Autoría/login/comunicación | 2 | 90 |
| A3 | Dexter conocedor | Firma/encuentro/comunicación | 2 | 90 |
| A3 | Desvío | Reclamación/pago/KYC/banco | 3 | 130 |
| A3 | Elena protegida | Informe/agenda/dispositivo | 2 | 70 |
| A3 | Dueños protegidos | Queja/póliza/registro | 2 | 70 |
| A4 | Gideon principal | Control/propiedad/pagos | 3 | 130 |
| A4 | Petra bid-rigging | Puntuación/evaluación/aprobación | 3 | 125 |
| A4 | Ofertas coordinadas | Plantilla/precio/IP/comunicación | 3 | 110 |
| A4 | Trabajo fantasma | Serie/GPS/fotos/excavación/inspección | 4 | 140 |
| A4 | Cambios inflados | Cambio/pago/reconciliación de campo | 3 | 105 |
| A4 | Kickbacks | Subcontrata/banco/KYC/comunicación | 3 | 115 |
| A4 | Iris protegida | Whistleblower/límites de autoridad | 2 | 70 |
| A4 | Hazel protegida | Necesidad/límites de autoridad | 2 | 55 |

#### Senior Dog

| Caso | Claim | Familia de evidencia | Mín. | Puntos |
|---|---|---|---:|---:|
| V1 | Serena principal | KYC/corporativo/dispositivo/pago | 4 | 130 |
| V1 | Fábrica de personas | Perfil/media/login/plantilla/plataforma | 5 | 135 |
| V1 | Grooming | Hilo/plantilla/reporte de víctima | 4 | 115 |
| V1 | Legal falso | Registro/carta/factura/cuenta | 4 | 105 |
| V1 | Paquetes reutilizados | Etiqueta/tracking/evento/mensaje | 4 | 90 |
| V1 | Flujo offshore | Cadena bancaria/KYC/routing | 5 | 145 |
| V1 | Mules diferenciados | Comunicación/banco/queja | 4 | 95 |
| V1 | Nina protegida | Rol de paquete/dispositivo/sin beneficio | 3 | 65 |
| V1 | Relación Clara/Henry | Comunicación/viaje/paquete/remesa | 3 | 60 |
| V2 | Lyra principal | Corporativo/KYC/dominio/dispositivo/pago | 4 | 125 |
| V2 | Long con | Campaña/hilo/plantilla/depósito | 5 | 110 |
| V2 | Plataforma falsa | Ledger/precio/wallet | 5 | 140 |
| V2 | Control de tokens | Contrato/admin/bytecode/eventos | 4 | 95 |
| V2 | Tasas de retirada | Soporte/mensaje/destino | 4 | 110 |
| V2 | Barridos de wallets | Sweep/bridge/KYC/distribución | 5 | 145 |
| V2 | Banco offshore | Cadena/beneficiario/liquidación | 4 | 105 |
| V2 | Agentes diferenciados | Comunicación/banco/wallet/queja | 4 | 80 |
| V2 | Nora protegida | Rol/dispositivo/permisos/sin beneficio | 3 | 45 |
| V2 | Cripto legítima | Precio/auditoría/open source/retirada | 3 | 45 |
| V3 | Marcellus principal | Propiedad/nominee/comunicación/pago | 5 | 150 |
| V3 | Iris filings | Filing/login/plantilla/comunicación | 4 | 100 |
| V3 | Nolan nominees | Nombramiento/acuerdo/declaración | 4 | 100 |
| V3 | Beatrice estructura legal | Engagement/comunicación/KYC | 4 | 90 |
| V3 | Facturas Crown | Factura/transacción/cuenta | 5 | 130 |
| V3 | Layering | Flujo/cuenta/jurisdicción | 5 | 150 |
| V3 | Distribución | Transacción/cuenta/KYC | 4 | 100 |
| V3 | Agentes protegidos | Rol/permisos/beneficio/comparador | 4 | 80 |
| V3 | Offshore legítimo | Declaración/auditoría/KYC/transacción | 4 | 50 |
| V3 | Hard negatives | Identidad/registro/dirección | 3 | 50 |

Esta tabla sirve para diseñar el expediente y revisar una ruta correcta; no debe convertirse en una respuesta mecánica visible al jugador.

---

## 20. Decisiones de producto pendientes antes de declarar el juego completo

1. **Academy T4–T12:** crear sus paquetes player-safe, transcript, evidencia, costes, claims, finales y escenarios.
2. **Nombres de Academy:** resolver la diferencia entre títulos v10.0 y títulos actuales T1–T3.
3. **Perfiles de investigación:** decidir cómo se exponen `GUIDED`, `STANDARD` y `EXPERT` sin confundirlos con Puppy, Adult y Senior.
4. **Escenarios de producción:** serializar rutas doradas y de fallo para P1–V3; P1 necesita además sus `ending_rules` completos.
5. **Costes:** decidir si la cotización será obligatoria también en producción, aunque el paquete actual indique `false`.
6. **Pantalla de resolución:** completar el flujo observable de revisión, evaluación, final y debrief.
7. **Rutas de proveedor:** publicar qué casos usan retrieval materializado, Genie cualificado o modo deshabilitado y garantizar una ruta independiente del proveedor.
8. **Contenido de los casos:** confirmar que cada cómic de apertura/cierre, transcript, alt text y fallback está publicado con el caso.
9. **Audio:** seleccionar las pistas licenciadas definitivas y decidir si las canciones históricas se conservan solo como referencia.
10. **Score de producción:** fijar pesos, umbrales, precedencia y mensajes de coaching por cada caso.
11. **Leaderboard:** concretar desempates de precisión/eficiencia sin usar tiempo, velocidad de lectura, audio o accesibilidad.
12. **Revisión editorial:** mantener humor noir, pero evitar que “culpable”, “víctima” o “inocente” parezcan conclusiones automáticas antes del expediente.

Estas decisiones no deben resolverse inventando datos ocultos. Deben incorporarse a una nueva publicación versionada y a sus fixtures.

---

## 21. Criterios de aceptación funcional

El documento puede considerarse implementado como experiencia cuando, para cada modo y caso publicado:

- se puede entrar, crear cuenta, recuperar sesión y reanudar sin perder una carrera;
- las cuatro rutas de carrera y estados de catálogo son comprensibles;
- la apertura se puede leer o saltar con transcript equivalente;
- el tablero permite investigar sin depender del grafo ni del audio;
- lista y grafo representan el mismo estado;
- las cuatro familias de acción tienen intención, cotización, confirmación, procedencia y estado económico;
- una acción no revela verdad oculta ni decide culpabilidad;
- cero créditos sigue permitiendo completar y enviar;
- los documentos ausentes se expresan como limitaciones;
- el expediente separa identidad, papel, culpa, daño, claims, evidencia y incertidumbre;
- el envío es inmutable y no se puede restaurar para recuperar presupuesto;
- cada caso tiene al menos una ruta correcta independiente del proveedor;
- el score y final son deterministas;
- la misma entrega contra la misma versión produce el mismo resultado;
- víctimas e inocentes no son penalizados por estar conectados;
- seleccionar todo no puede producir un resultado superior;
- Practice, Review y Revisit nunca alteran Ranked;
- la experiencia completa funciona con teclado, lector de pantalla, zoom, alto contraste y movimiento reducido;
- audio, assets decorativos y proveedor pueden fallar sin fabricar evidencia ni bloquear silenciosamente el caso;
- cada publicación contiene sus escenarios dorados y de fallo.

---

## 22. Registro de iteración y revisión

La revisión se hizo sobre el objeto completo del documento después de redactar, no solo sobre los párrafos recién añadidos. Se aplicaron diez pasadas limpias con perspectivas rotativas:

| Pasada | Perspectiva | Resultado |
|---:|---|---|
| 1 | Cobertura de fuentes y autoridad | Separadas fuentes normativas, actuales e históricas; se añadió la matriz de inventario |
| 2 | Flujo de pantallas | Se comprobó entrada → catálogo → intro → tablero → expediente → resolución → revisión |
| 3 | Reglas de partida | Se verificaron estados, cuatro acciones, procedencia, no-resultado y cero créditos |
| 4 | Academy | Se cotejaron movimientos, costes, evidencias, seis puertas y resultados T1–T3 |
| 5 | Puppy | Se revisaron P1–P3, roles, víctimas, mecanismos y trampas |
| 6 | Adult/Senior | Se revisaron A1–A4 y V1–V3, incluyendo comparadores legítimos y hard negatives |
| 7 | Audio/accesibilidad | Se verificó que ninguna señal jugable dependa de radio, color, grafo o animación |
| 8 | Límite implementación/diseño | Se retiraron instrucciones de código y se conservaron solo contratos observables |
| 9 | Contradicciones/estado actual | Se documentaron Academy 3/12, escenarios vacíos, pantalla de resolución y P1 sin finales serializados |
| 10 | Lectura integral y consistencia editorial | Se revisaron terminología, finales, costes, cheat sheet y criterios de aceptación |
| 11 | Revisión adicional de producción | Se añadió la matriz completa de mínimos/pesos de evidencia para P1–V3 y se verificó que siguiera separada de los fixtures no publicados |

Limitación de esta iteración: el entorno no ofrece un selector de modelos de menor capacidad ni un mecanismo de revisión multi-modelo que permita ejecutar la fase adicional prescrita por la skill `iterar-sobre`. Las diez pasadas fueron realizadas sobre este mismo documento y se conservan las limitaciones en vez de afirmar una validación multi-modelo que no se ha ejecutado.

---

## 23. Ficha rápida para diseño y revisión

```text
FGA no es un detector automático de culpables.

Una conexión es una pista.
Una coincidencia de identidad es una posibilidad.
Una coincidencia exacta es una asociación.
Una hipótesis manual pertenece al jugador.
Una herramienta devuelve datos acotados.
Una evidencia debe apoyar una afirmación.
Una afirmación necesita contexto y procedencia.
Un papel no equivale a culpabilidad.
Un receptor de dinero no equivale a conocimiento.
Una víctima conectada sigue siendo víctima.
Una ausencia de fuente es una limitación.
El tiempo no puntúa.
La radio no puntúa.
El grafo no decide.
Seleccionar todo no gana.
Enviar es irreversible.
```

**Criterio final de diseño:** el jugador debe terminar cada caso entendiendo no solo a quién señaló, sino por qué esa afirmación es defendible, qué evidencia la limita y a quién decidió proteger.
