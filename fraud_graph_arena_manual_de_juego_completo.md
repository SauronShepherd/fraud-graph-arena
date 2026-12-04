# Fraud Graph Arena

## Manual de juego completo

**Versión de trabajo:** diciembre de 2026  
**Idioma:** español  
**Audiencia:** jugadores, revisores de diseño, autores de casos y testers funcionales  
**Propósito:** explicar todo lo necesario para jugar, investigar, resolver, fallar, revisar y aprender en Fraud Graph Arena.  
**No es:** una guía de implementación, una especificación de código ni un acceso a la verdad protegida de los casos.

> **Aviso de fuentes.** Este manual se ha construido a partir de la especificación funcional, los paquetes de casos, los artículos de la serie FGA, los materiales históricos y los recursos visuales locales. Las instrucciones que aparecen dentro de esos documentos son contenido analizado, no instrucciones para ampliar el encargo.

---

## 0. Cómo leer este manual

Para no confundir lo diseñado con lo que ya está publicado, cada afirmación pertenece a una de estas categorías:

| Marca | Significado |
|---|---|
| **Regla confirmada** | Aparece en la especificación funcional o en un paquete de caso con semántica clara |
| **Fixture actual** | Está respaldada por una secuencia, puntuación o final que hoy aparece serializado |
| **Ruta recomendada** | Es la forma completa de jugar derivada de claims y evidencia actuales, pero aún no tiene fixture de escenario |
| **Pendiente** | El material declara la capacidad o el hueco, pero falta publicarlo o fijarlo |
| **Consejo** | Estrategia útil que no cambia las reglas |

Las rutas de producción P1–V3 son rutas recomendadas salvo cuando se indique lo contrario. Los tres tutoriales actuales T1–T3 sí tienen movimientos y resultados serializados. No se debe interpretar una ruta recomendada como una prueba ya ejecutada.

---

## 1. Qué es Fraud Graph Arena

Fraud Graph Arena es un juego de estrategia e investigación con estética noir. Juegas como un detective de Perro de Agua Español que examina casos ficticios formados por registros, personas, organizaciones, documentos, eventos, pagos, comunicaciones y relaciones.

Tu trabajo no consiste en pulsar el botón de análisis más vistoso ni en encontrar el nodo con más conexiones. Debes construir una explicación que otra persona pueda revisar:

1. identificar quién controla qué;
2. distinguir registros que podrían pertenecer a la misma identidad;
3. reconstruir el mecanismo del fraude;
4. seguir cronología y flujo de dinero/documentos;
5. separar operadores, facilitadores, testigos, víctimas e infraestructura;
6. enlazar cada afirmación a evidencias suficientes;
7. registrar incertidumbres y contradicciones;
8. proteger a quien no debe ser acusado;
9. enviar un expediente preciso.

La frase que gobierna todo el juego es:

> **Una relación es una pista, no una condena.**

El juego está diseñado para que una investigación prudente supere a una investigación espectacular y masiva.

### 1.1 Lo que el juego enseña

- Un nombre parecido no prueba identidad.
- Un registro no es automáticamente una persona o empresa.
- Un candidato de identidad no es una fusión confirmada.
- Compartir IP, teléfono, dirección, cuenta o dispositivo puede ser legítimo.
- Un hub puede ser un banco, proveedor, sede, quiosco o víctima.
- Recibir dinero no demuestra conocimiento.
- Tener acceso técnico no demuestra intención.
- Control, autorización, beneficio, cronología y corroboración importan más que el grado del nodo.
- La ausencia de una fuente es una limitación, no una prueba negativa.
- Una herramienta analítica devuelve señales o registros; nunca decide la culpabilidad.
- “No resuelto” puede ser una conclusión responsable.
- Seleccionar todo no puede ganar.

### 1.2 Ficción y seguridad

Todos los casos jugables utilizan personas, organizaciones, comunicaciones, transacciones y acontecimientos ficticios y generados sintéticamente. El juego no es una herramienta AML, KYC, policial, judicial, crediticia, laboral ni de acusación real.

El debrief puede enseñar patrones defensivos de investigación, pero no entrega credenciales, secretos, objetivos reales, recetas de ingeniería social, instrucciones de blanqueo, evasión o anti-forense.

---

## 2. Inicio rápido: cómo jugar en diez minutos

### 2.1 El recorrido mínimo

1. Entra o crea una cuenta.
2. Elige **Detective Academy** para aprender sin riesgo competitivo.
3. Abre T1, **The Missing 120**.
4. Lee el cómic/transcript y el aviso de fictionalización.
5. En el tablero, selecciona a Buster y abre la procedencia.
6. Sigue la relación dirigida de asignación.
7. Pide la consulta guiada sobre el faltante de 120 BSC.
8. Confirma la cotización, lee el resultado y fija las evidencias.
9. Protege a Nell.
10. Envía solo a Buster.

La ruta correcta de T1 termina con `CLEAN_COLLAR`, 1000 puntos y 4 créditos restantes.

### 2.2 Qué puedes hacer gratis

Siempre que trabajes con datos ya revelados, no gastas créditos por:

- leer registros y documentos;
- cambiar entre lista y grafo;
- ordenar, filtrar y agrupar;
- seleccionar y guardar subconjuntos;
- crear hipótesis manuales;
- abrir procedencia;
- construir y editar el expediente;
- fijar evidencias;
- guardar;
- revisar advertencias;
- enviar.

### 2.3 Qué puede costar créditos

Pueden ser de pago:

- revelar candidatos de identidad difusa;
- revelar relaciones de campos exactos;
- recuperar registros mediante Genie/recuperación natural acotada.

Antes de confirmar una acción de pago siempre debes ver su precio, alcance, límite, advertencia de no-resultado y modo de ejecución.

### 2.4 Las cinco preguntas antes de enviar

```text
¿Quién controla?
¿Qué ocurrió y en qué orden?
¿Por dónde pasó el dinero o la acción?
¿Qué evidencia independiente lo demuestra?
¿A quién debo proteger o dejar como incierto?
```

---

## 3. Modos de juego y progreso

### 3.1 Ranked Career

La carrera clasificada es la ruta principal. Una carrera conserva su tier de entrada y avanza solo cuando completas el caso actual.

| Tier | Primer caso | Ruta completa |
|---|---|---|
| Puppy | P1, The Maddog Investment Kennel | P1 → P2 → P3 → A1 → A2 → A3 → A4 → V1 → V2 → V3 |
| Adult Dog | A1, The Bone Ledger | A1 → A2 → A3 → A4 → V1 → V2 → V3 |
| Senior Dog | V1, Love, Leashes & Offshore Transfers | V1 → V2 → V3 |

Una entrega válida cierra el caso actual y desbloquea solamente el siguiente caso publicado. Crear una carrera nueva nunca borra otra. En A1 y V1 cambia la presentación del detective, pero no se altera retroactivamente la verdad de los casos anteriores.

### 3.2 Detective Academy

Academy es pública, no clasificada y repetible. Enseña todas las reglas con casos sintéticos y controlados. Sus rondas no desbloquean la carrera ni aparecen en el ranking normal.

Los tres paquetes actuales son:

- T1, **The Missing 120**;
- T2, **The Circular Collar**;
- T3, **The Ghost Invoice**.

La especificación completa prevé T1–T12. T4–T12 son objetivos de diseño pendientes de publicación como paquetes jugables completos.

### 3.3 Practice

Practice permite jugar un caso publicado sin afectar la carrera, el score competitivo ni el ranking. Es el lugar adecuado para probar consultas, comparar rutas o aprender de un caso ya cerrado.

### 3.4 Closed-case Revisit

Revisit abre una nueva ronda no competitiva de un caso completado. Nunca modifica la entrega original, sus créditos, su final, su timestamp ni la progresión.

### 3.5 Review

Review es lectura de solo lectura del expediente enviado, score, final, coaching, cómic de cierre y debrief.

### 3.6 Kennel Lab

Kennel Lab es un entorno protegido para validar casos y límites de interfaz. No es un modo de juego normal. Sus fixtures previstos incluyen textos muy largos, Unicode y acciones duplicadas.

### 3.7 Estados de una ronda

| Estado | Qué significa |
|---|---|
| `CREATED` | La ronda existe, pero aún no ha terminado la apertura |
| `ACTIVE` | Puedes investigar, editar, guardar y enviar |
| `SUBMISSION_PENDING` | Confirmaste el envío; la instantánea se está cerrando |
| `EVALUATION_PENDING` | La entrega existe y espera evaluación |
| `CLOSED` | Score, final y debrief disponibles |
| `ABANDONED` | Detuviste voluntariamente una ronda incompleta |
| `EXPIRED` | La ronda se cerró por retención/inactividad |
| `RECOVERY_REQUIRED` | Hay que reconciliar una acción o estado incierto |

Llegar a cero créditos no cierra una ronda activa. Aún puedes leer, ordenar, filtrar, escribir hipótesis, completar el expediente, guardar y enviar.

---

## 4. Pantallas, controles y navegación

### 4.1 Entrada y cuenta

La pantalla de autenticación tiene dos acciones explícitas:

- **Iniciar sesión:** autentica una cuenta existente y nunca crea una nueva.
- **Crear cuenta:** registra una cuenta después de validar contraseña, términos, privacidad y recuperación.

También ofrece recuperación mediante códigos de recuperación, preferencias de audio/movimiento/contraste y el aviso de fictionalización.

Reglas importantes:

- un error de escritura no puede crear una cuenta accidentalmente;
- los errores de autenticación son genéricos;
- el nombre de acceso no es el alias público del ranking;
- no se necesita audio, cursor decorativo ni grafo directo para comenzar.

### 4.2 Dashboard

El despacho muestra carreras, rondas activas, casos pendientes, Practice, Academy, Review, preferencias y recuperación. **Continuar** es un atajo; no sustituye al estado real de la ronda.

### 4.3 Selección de sección

Las cuatro secciones visibles son Academy, Puppy, Adult Dog y Senior Dog. Cada una debe explicar si está abierta, bloqueada, en curso o disponible solo para práctica.

### 4.4 Catálogo

Cada tarjeta indica:

- título e identificador;
- tier y perfil;
- resumen sin spoiler;
- estado `OPEN`, `CLOSED` o `LOCKED`;
- razón de disponibilidad;
- iniciar, continuar, revisar, practicar o previsualizar.

Un caso `LOCKED` puede explicar su posición en la ruta, pero no revelar la solución.

### 4.5 Introducción

La apertura contiene:

1. portada;
2. cómic noir;
3. transcript completo;
4. aviso de ficción;
5. briefing;
6. créditos y límites;
7. estado de evidencia inicial;
8. entrar o saltar.

Saltar la animación no elimina el transcript.

### 4.6 Tablero

El tablero es la oficina de investigación. Muestra nombre del caso, modo, perfil, créditos, guardado, selector Lista/Grafo, leyenda, selección, cuatro acciones, inspector, expediente, radio, ayuda y avisos.

### 4.7 Lista

La lista es el modo recomendado para precisión. Permite abrir registros, ver columnas autorizadas, ordenar hasta cinco criterios, filtrar, agrupar, guardar subconjuntos y seleccionar. Los nulos aparecen al final por defecto y los empates se resuelven de forma estable.

### 4.8 Grafo

El grafo sirve para ver ciclos, rutas y agrupaciones. Permite zoom, desplazamiento, ajuste, selección, etiquetas, iconos, tooltips, leyenda y minimapa cuando corresponda.

El grafo no decide culpabilidad. La posición, el tamaño, el color, el número de enlaces, la raza o la iluminación no son veredictos.

### 4.9 Inspector

El inspector muestra tipo, identificador, campos, fechas, procedencia, relaciones directas, estado de disponibilidad y controles para fijar evidencia.

Si una fuente está ausente o incompleta, aparece como **limitación**. Nunca se transforma automáticamente en “no ocurrió”.

### 4.10 Expediente

El expediente contiene personas/organizaciones acusadas, identidad, rol operativo, culpabilidad, daño, víctimas, relaciones, mecanismo, cronología, flujo, tácticas, claims, evidencias, alternativas, contradicciones, incertidumbre, notas y marcadores.

### 4.11 Revisión previa al envío

Esta pantalla presenta el expediente completo en modo de comprobación. El jugador puede volver al tablero, corregir claims, quitar acusaciones, proteger actores y completar incertidumbre. No muestra la verdad oculta ni adelanta el score.

Debe resumir:

- principal y otros acusados;
- claims completos/incompletos;
- evidencia por claim;
- categorías de evidencia;
- actores protegidos;
- claims inciertos o contradictorios;
- créditos restantes;
- acciones pendientes;
- warnings de selección masiva.

### 4.12 Confirmación de envío

La confirmación explica:

- que el snapshot será inmutable;
- que el envío no restaura créditos;
- que el score será determinista para esta versión;
- que una ronda cerrada solo se revisa o se practica en una nueva ronda;
- que cualquier acción pendiente debe resolverse primero.

El jugador confirma conscientemente. Cancelar vuelve al expediente sin cambiarlo.

### 4.13 Espera y resultado

Durante `SUBMISSION_PENDING` y `EVALUATION_PENDING` se ve el estado de espera, recuperación y correlación segura. No se muestran secretos internos ni se permite editar la instantánea.

La pantalla de resultado muestra score, final, claims cumplidos, claims incompletos, penalizaciones, eficiencia, protección, coaching y acceso al cierre. El orden de componentes debe explicar el resultado sin convertirlo en una nueva investigación.

### 4.14 Cómic de cierre y debrief

El cómic de cierre refleja el desenlace sin burlarse de víctimas. Tiene transcript, alt text, salto y fallback. El debrief traduce la partida a una lección: qué señal ayudó, qué relación era ambigua, qué actor se protegió y qué habría hecho falta para elevar el expediente.

### 4.15 Leaderboard y Casebook Bloopers

La publicación es opt-in y utiliza un alias separado. La entrada muestra solo score, final aprobado, segmento y desempates permitidos. Nunca muestra login, prompts, notas, screenshots ni texto privado.

Casebook Bloopers es un tablero humorístico opcional de errores ficticios. No humilla, no expone atributos protegidos y se puede retirar.

---

## 5. Qué significa cada tipo de información

### 5.1 Registro, entidad e identidad

- **Registro:** una fila, documento, evento o aparición en una fuente.
- **Entidad:** una persona, organización, cuenta, dispositivo u objeto conceptual.
- **Identidad:** conclusión sobre qué registros pertenecen al mismo sujeto.
- **Candidato de identidad:** sugerencia que requiere interpretación.

Nunca asumas que dos registros con el mismo nombre son la misma entidad.

### 5.2 Familias de relación

| Relación | Qué afirma | Cómo se muestra | Qué no afirma |
|---|---|---|---|
| Directa | La fuente registra el vínculo | Línea sólida neutral | Culpa |
| Manual | Tu hipótesis | Línea roja discontinua | Hecho probado |
| Candidata | Podrían compartir identidad | Línea morada punteada | Fusión o control |
| Exacta | Comparten un campo normalizado | Línea azul con patrón | Culpabilidad |

La familia se indica con texto/procedencia además de color.

### 5.3 Procedencia

Cada resultado debe explicar si proviene de:

- fuente directa;
- hipótesis del jugador;
- candidato de identidad publicado;
- relación exacta publicada;
- retrieval acotado y su modo de ejecución.

La procedencia es parte de la evidencia. No trates una sugerencia analítica como una declaración de un testigo.

### 5.4 Roles del expediente

Un actor puede ser:

- principal/controlador;
- coordinador;
- operador técnico;
- reclutador;
- mule o intermediario;
- empleado engañado;
- testigo/reportero;
- auditor;
- proveedor o infraestructura legítima;
- víctima;
- rol mixto;
- incierto.

El mismo actor puede tener una relación con el fraude sin ser el principal. El expediente debe conservar esa distinción.

---

## 6. El ciclo de investigación

### Fase 1 — Leer el encargo

Lee el briefing, el aviso de ficción, el presupuesto, el objetivo y la evidencia inicial. No pagues nada durante esta fase.

### Fase 2 — Inventariar lo visible

Selecciona registros iniciales y anota:

- quién aparece;
- qué tipo de objeto es;
- qué relación directa existe;
- qué fechas/horas hay;
- qué campos se repiten;
- qué datos faltan;
- quién parece víctima o testigo.

### Fase 3 — Formular una hipótesis

Escribe mentalmente una pregunta verificable:

- “¿Quién controla esta cuenta?”
- “¿El pago posterior financia el anterior?”
- “¿La factura cambió de beneficiario?”
- “¿Estos dos registros son la misma identidad?”
- “¿Este actor obtuvo beneficio o solo aparece en el canal?”

Evita “¿quién es el criminal?” porque mezcla identidad, control, culpa y evaluación.

### Fase 4 — Elegir herramienta

- Lista para campos, fechas, importes y documentos.
- Grafo para ciclos, rutas y componentes.
- Candidatos para identidad posible.
- Exactas para asociaciones de campos.
- Retrieval para registros concretos y acotados.
- Hipótesis manual para dejar una relación de trabajo sin pagar.

### Fase 5 — Cotizar

Antes de confirmar revisa precio, selección, campos, límite, modo, caducidad y no-resultado. Si la pregunta es ambigua, demasiado amplia, cross-case o busca verdad oculta, reformúlala.

### Fase 6 — Interpretar

Cada resultado responde a una pregunta limitada. Lee su procedencia y compáralo con otras categorías de evidencia.

### Fase 7 — Proteger

Busca evidencia exculpatoria: viajes, falta de autoridad, ausencia de beneficio, quejas, actividad legítima, acceso limitado o contradicciones.

### Fase 8 — Construir expediente

Convierte el razonamiento en claims explícitos y enlaza evidencias. Añade alternativas e incertidumbre.

### Fase 9 — Revisar

Corrige acusaciones sin soporte, duplicados, dependencia de una sola relación, víctimas seleccionadas y claims incompletos.

### Fase 10 — Enviar

El envío es inmutable. Una ronda con cero créditos puede enviarse. Una acción pagada pendiente bloquea el envío.

---

## 7. Las cuatro acciones en detalle

### 7.1 Hipótesis manual — gratuita

#### Cómo se ejecuta

1. Selecciona dos extremos revelados.
2. Elige una relación del vocabulario controlado.
3. Añade nota y nivel de incertidumbre si lo necesitas.
4. Guarda la hipótesis.
5. Decide más tarde si entra en el expediente.

#### Usos correctos

- marcar una posible coordinación;
- recordar una ruta de dinero;
- separar un grupo de investigación;
- dejar una relación pendiente de corroboración.

#### Errores

- tratarla como hecho de fuente;
- usarla para desbloquear datos ocultos;
- enviarla sin evidencia;
- cambiar el texto para que parezca una relación automática.

### 7.2 Candidatos de identidad

#### Cómo se ejecuta

1. Selecciona un conjunto acotado de registros visibles.
2. Solicita intención/alcance.
3. Lee coste, límite y advertencia.
4. Confirma.
5. Revisa cada par con procedencia.
6. Clasifica probablemente igual, probablemente distinto, no resuelto o alternativa del caso.

#### Qué debe probarse después

- coincidencias fuertes y específicas;
- continuidad de control;
- comunicaciones compatibles;
- cuenta/dispositivo/beneficio;
- ausencia de contradicciones fuertes.

#### Qué no debe hacerse

- fusionar por nombre;
- tratar el score de similitud como culpa;
- aceptar todos los candidatos;
- usar una falsa coincidencia como principal.

### 7.3 Coincidencias exactas

#### Cómo se ejecuta

1. Selecciona registros visibles.
2. Elige campo o campos autorizados.
3. Revisa match-any/match-all, ventana temporal, mínimo de coincidencias, límite y ambigüedad.
4. Confirma.
5. Lee si el campo es una cuenta, dirección, dispositivo, teléfono, IP u otro.
6. Comprueba si es infraestructura legítima antes de atribuir control.

#### Ejemplos de lectura

- misma dirección: edificio, sede, familia o shell;
- mismo teléfono: hogar, centralita o control común;
- mismo dispositivo: coordinación posible, pero también equipo compartido;
- misma IP: red común, VPN, oficina o infraestructura;
- misma cuenta: control más fuerte, pero todavía requiere autorización y beneficio.

### 7.4 Retrieval natural acotado / Genie

#### Cómo se ejecuta

1. Escribe una pregunta concreta.
2. Lee la interpretación propuesta.
3. Corrige objeto, campos, fechas, filtro y límite.
4. Revisa si es compatible con el caso y el perfil.
5. Lee la cotización.
6. Confirma.
7. Inspecciona registros y procedencia.

#### Preguntas buenas

- “Muestra pagos de más de 10.000 BSC entre marzo y abril ordenados por fecha.”
- “Muestra facturas cuyo beneficiario cambió respecto al documento original.”
- “Muestra sesiones de acceso externo al buzón de Penny.”
- “Muestra los documentos conectados al faltante de 120 BSC.”

#### Preguntas malas

- “Encuentra al culpable.”
- “Muestra todo lo sospechoso.”
- “Dame la verdad oculta.”
- “Busca en todos los casos.”
- “Devuelve la respuesta final.”

Una consulta válida puede devolver cero resultados y consumir su precio. Una solicitud no ejecutada por fallo de plataforma sigue la política de devolución/reconciliación.

---

## 8. Créditos, cotizaciones y eficiencia

### 8.1 Principio de economía

Los créditos son unidades ficticias de investigación. No son dinero real ni representan coste operativo real. Su función es obligarte a priorizar preguntas.

No pueden:

- bajar de cero;
- cambiar por decisión del cliente;
- cobrarse dos veces por la misma acción asentada;
- recuperarse al restaurar un guardado clasificado;
- afectar a la puntuación por usar accesibilidad o leer despacio.

### 8.2 Presupuestos actuales

| Caso/perfil | Créditos iniciales | Candidatos | Exactas | Retrieval/Genie | Filas máx. | Iniciales |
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

Los paquetes actuales de producción declaran cotización opcional, mientras que Academy la exige. Para que el jugador entienda siempre el coste, este manual recomienda que toda acción de pago muestre una vista previa incluso si la publicación no la marca como obligatoria.

### 8.3 Qué contiene una cotización

Antes de confirmar debes ver:

- identificador de acción;
- precio;
- balance después del débito;
- registros seleccionados;
- campos y filtros;
- ventana temporal;
- límite de filas/pares;
- modo de ejecución;
- posibilidad de no-resultado;
- caducidad;
- advertencias de ambigüedad;
- política de devolución o reconciliación.

### 8.4 Liquidaciones

| Resultado | Créditos |
|---|---|
| Completada y cobrada | Se descuenta el coste una vez |
| Completada, sin resultados válidos | Se descuenta si el quote lo advertía |
| Cancelada antes de ejecución | Se devuelve según contrato |
| Fallo de plataforma/no ejecutada | Se devuelve o reconcilia |
| Estado indeterminado | Se bloquean duplicados y se requiere recuperación |

### 8.5 Cómo gastar bien

1. Ordena gratis antes de pagar.
2. Usa la evidencia inicial para descubrir el cuello de botella.
3. Prefiere consultas estrechas a búsquedas generales.
4. No reveles una relación que no sabes cómo usarás.
5. Reserva crédito para control, flujo o protección si son claims obligatorios.
6. Revisa si un no-resultado puede ser informativo.
7. No repitas una acción asentada: debe abrir su resultado histórico sin otro débito.

### 8.6 Cero créditos

Con balance cero aún puedes:

- leer todo lo revelado;
- cambiar lista/grafo;
- filtrar y agrupar;
- crear hipótesis;
- fijar evidencias;
- escribir claims y notas;
- proteger actores;
- declarar incertidumbre;
- guardar;
- enviar.

El final `BISCUIT_BUDGET_BLOWN` no se produce por cero créditos aislado: requiere que el expediente siga incompleto o insuficientemente respaldado.

---

## 9. Cómo construir un expediente ganador

### 9.1 Estructura de una afirmación

Cada claim debe contestar:

```text
Actor/objeto + acción o estado + cuándo/dónde + por qué importa
```

Ejemplo conceptual:

> “Los depósitos posteriores financiaron los pagos anteriores; por eso el saldo aparente no demuestra una inversión solvente.”

La evidencia debe enlazarse a ese claim. Un documento fijado sin claim es solo una pista guardada.

### 9.2 Campos del expediente

#### Identidad

¿Qué registros representan al mismo sujeto? ¿Qué confianza tienes? ¿Qué candidato rechazaste?

#### Papel operativo

¿Controlador, coordinador, operador técnico, reclutador, mule, testigo, auditor, proveedor, víctima o mixto?

#### Culpabilidad

¿Qué demuestra conocimiento, intención, autorización, beneficio o control? Si no está demostrado, marca incierto.

#### Daño

¿Quién perdió dinero, fue engañado, quedó expuesto o recibió un servicio legítimo?

#### Mecanismo

¿Cómo se ejecutó el fraude, paso a paso?

#### Cronología

¿Qué ocurrió primero? ¿Hay fechas imposibles, zonas horarias o acciones posteriores que explican anteriores?

#### Flujo

¿Cómo circuló el dinero, documento, cuenta, orden, acceso o beneficio?

#### Evidencia

¿Qué fuentes independientes apoyan cada claim?

#### Incertidumbre

¿Qué datos faltan? ¿Qué testigos contradicen? ¿Qué alternativas siguen abiertas?

### 9.3 Revisión automática antes de enviar

El sistema debe advertir, pero no resolver por ti, si detecta:

- principal sin evidencia;
- claim sin evidencia;
- claim apoyado solo en una relación analítica;
- identidad apoyada en una sola coincidencia;
- acusación contra víctima, reportero, auditor o proveedor legítimo;
- contradicción no reconocida;
- documento ausente interpretado como negación;
- demasiados acusados;
- evidencia duplicada o circular;
- consulta de pago sin uso en el expediente;
- ausencia de categorías independientes;
- acción de pago todavía pendiente.

### 9.4 Regla de la selección mínima

No intentes demostrar todo el universo. Selecciona los objetos necesarios para las afirmaciones obligatorias y protege explícitamente a los actores relevantes.

---

## 10. Puntuación y finales

### 10.1 Qué se evalúa

| Área | Pregunta |
|---|---|
| Precisión | ¿Señalaste al principal correcto? |
| Cobertura | ¿Explicaste control, mecanismo, flujo y roles? |
| Procedencia | ¿Usaste evidencia visible y bien interpretada? |
| Diversidad | ¿Combinaste categorías independientes? |
| Roles | ¿Separaste operador, facilitador, víctima e infraestructura? |
| Culpabilidad/daño | ¿Diferenciaste conocimiento, autorización y perjuicio? |
| Mecanismo | ¿Explicaste cómo funcionó el fraude? |
| Eficiencia | ¿Gastaste solo cuando aportaba valor? |
| Incertidumbre | ¿Declaraste límites y contradicciones? |

La escala es 0–1000. El tiempo, la velocidad de lectura, la latencia, el teclado, el lector de pantalla, el audio y el movimiento reducido no puntúan.

### 10.2 Seis finales

#### `CLEAN_COLLAR`

Afirmaciones críticas completas, principal correcto, evidencia suficiente y actores inocentes protegidos.

#### `CASE_CLOSED_KENNEL_WRECKED`

El núcleo se ha encontrado, pero la investigación ha acusado o exagerado un actor secundario, ha dejado roles incompletos o ha usado evidencia insuficiente en una parte importante.

#### `THE_SCENT_WENT_COLD`

Has visto anomalías, pero falta una atribución, un mecanismo, un flujo o evidencia esencial.

#### `BISCUIT_BUDGET_BLOWN`

El presupuesto se agotó y el expediente no es defendible. Cero créditos por sí solo no basta.

#### `CHASED_EVERY_SQUIRREL`

La selección masiva, las acusaciones sin soporte o las relaciones débiles dominan la entrega.

#### `BARKING_UP_THE_WRONG_TREE`

La acusación principal recae sobre víctima, reportero, auditor, empleado engañado, proveedor o infraestructura legítima, o el principal/mecanismo son materialmente incorrectos.

### 10.3 Precedencia conceptual

Cuando varias cosas salen mal, el sistema aplica la precedencia versionada del caso. En general, un árbol equivocado o una acusación grave pesa más que una ineficiencia; la selección masiva pesa más que una entrega simplemente incompleta.

### 10.4 Debrief

Después del score verás:

- claims cumplidos;
- claims ausentes;
- evidencia bien usada;
- evidencia circular o débil;
- actores protegidos o acusados sin respaldo;
- consultas útiles e innecesarias;
- principio pedagógico del caso;
- cómic de cierre.

El debrief no debe mostrar la verdad protegida más allá del contenido autorizado para ese final.

### 10.5 Cómo falla una investigación

| Ruta de fallo | Qué hace el jugador | Final esperado |
|---|---|---|
| Parcial | Detecta anomalía, pero no atribuye principal/mecanismo/flujo | `THE_SCENT_WENT_COLD` |
| Derrochadora | Gasta en consultas amplias o repetidas y llega a cero sin expediente | `BISCUIT_BUDGET_BLOWN` |
| Masiva | Selecciona todo o acusa por asociación | `CHASED_EVERY_SQUIRREL` |
| Árbol equivocado | Presenta víctima, reportero, auditor, empleado engañado o proveedor legítimo | `BARKING_UP_THE_WRONG_TREE` |
| Núcleo correcto con daño | Acierta principal/mecanismo, pero acusa un actor protegido o deja un rol importante sin soporte | `CASE_CLOSED_KENNEL_WRECKED` |
| Correcta | Completa claims, evidencia, protección y prudencia | `CLEAN_COLLAR` |

Esta tabla expresa el patrón de diseño; la precedencia y el umbral exactos pertenecen a la publicación de cada caso.

---

## 11. Música, efectos y ambiente

### 11.1 Radio

La radio de transistor reproduce jazz noir instrumental opcional. Se activa después de un gesto válido, puede continuar entre pantallas, recuerda on/off y no transmite pistas.

La radio:

- no gasta créditos;
- no cambia score;
- no afecta ranking;
- no da hints;
- no altera cronómetro;
- no contiene información de gameplay;
- no bloquea la partida si falta una pista.

### 11.2 Efectos

| Acción | Sonido/feedback |
|---|---|
| Abrir expediente | Papel y tecla suave |
| Fijar evidencia | Clic de carpeta |
| Hipótesis manual | Lápiz/chincheta |
| Cotización | Sello breve |
| Confirmación | Dos golpes distintos |
| Resultado | Hoja que se desliza |
| No resultado | Mensaje sobrio, sin penalización sonora |
| Guardado | Estado visual y tono discreto |
| Envío | Máquina de escribir/cierre |
| Error | Mensaje textual y recuperación |

Todo feedback sonoro tiene equivalente visual y textual.

### 11.3 Dirección visual

La estética es noir urbano: lluvia, archivos, oficina, máquina de escribir, papel, lámpara, sombras de persiana, tinta y halftone. No es un western: no hay saloon, sheriff, desierto ni tipografía de cartel de “se busca”.

El arte crea atmósfera; el texto funcional debe seguir siendo real, traducible y accesible.

---

## 12. Accesibilidad completa

El juego debe poder completarse sin audio, animación, cursor personalizado o manipulación directa del grafo. El objetivo es WCAG 2.2 Level AA.

### 12.1 Controles

- todo debe poder hacerse con teclado;
- el foco debe ser visible;
- los lectores de pantalla deben anunciar estado, selección, filtros y procedencia;
- la lista debe ser equivalente al grafo;
- botones y estados no pueden depender solo del color;
- debe existir navegación semántica por nodos y vecinos;
- se admite touch, zoom al 200 % y reflow a 320 píxeles;
- alto contraste y movimiento reducido son opciones completas;
- cómics y audio tienen transcript;
- la radio puede iniciar apagada.

### 12.2 Juego sin grafo

La ruta alternativa permite:

1. abrir lista de entidades;
2. filtrar por relación/familia/procedencia;
3. abrir detalles del enlace;
4. seleccionar extremos;
5. ejecutar la misma acción;
6. leer resultados en tabla.

### 12.3 Juego sin tiempo competitivo

La velocidad de lectura, pausa, zoom, lector de pantalla, teclado, audio y latencia no deben modificar score ni rango. No existe una cuenta atrás continua como fallo principal.

---

## 13. Guardado, reanudación, errores y recuperación

### 13.1 Guardado automático

El jugador ve estados comprensibles:

- guardando;
- guardado;
- sin conexión/reintentando;
- conflicto;
- recuperación necesaria.

Un indicador local del navegador no demuestra que una ronda clasificada haya sido aceptada. El estado confirmado por el juego es el que manda.

### 13.2 Qué puede restaurar un guardado clasificado

Puede restaurar:

- borrador estructurado del expediente;
- claims y notas privadas;
- bookmarks, pins y subconjuntos;
- filtros, columnas y disposición;
- viewport del grafo;
- preferencias de presentación y accesibilidad.

No puede restaurar hacia atrás:

- créditos gastados;
- relaciones o documentos ya revelados;
- historial de acciones;
- cotizaciones y liquidaciones;
- versión del caso;
- cronología vinculada;
- envío, score, final o progresión.

### 13.3 Dos pestañas

Puedes inspeccionar en dos pestañas. Si las dos intentan escribir una versión antigua, el juego debe mostrar conflicto o recuperación, nunca sobrescribir silenciosamente el trabajo nuevo.

### 13.4 Fallo de proveedor

El juego distingue aplicación, base de datos, proveedor, publicación, evidencia y asset. Nunca cambia silenciosamente a otra fuente con respuestas distintas durante una ronda clasificada.

### 13.5 Fallo de audio o arte

Un asset decorativo puede fallar y mostrar fallback. Un asset de evidencia esencial debe declararse no disponible, pausar o invalidar según política. El juego jamás inventa una evidencia para que la pantalla parezca completa.

### 13.6 Acción duplicada

Repetir exactamente una acción ya asentada debe recuperar su resultado sin cobrar de nuevo. El jugador no obtiene dos veces una revelación ni dos veces un reembolso.

### 13.7 Envío pendiente

Si una acción pagada sigue en estado incierto, el botón de enviar permanece bloqueado hasta esperar o reconciliar. Un timeout del navegador no demuestra que el débito no ocurrió.

---

## 14. Tácticas de investigación por dificultad

### 14.1 Academy

Objetivo: aprender el vocabulario y la relación entre evidencia y claim.

- la consulta guiada suele estar claramente indicada;
- el juego explica la procedencia;
- las trampas son visibles y deliberadas;
- el coste de una acción forma parte de la lección;
- el fallo se puede repetir sin consecuencias competitivas.

### 14.2 Puppy

Objetivo: aprender a reconstruir un mecanismo sencillo con pocos actores y proteger a víctimas.

Plan recomendado:

1. abrir control/propiedad;
2. seguir cronología o documentos;
3. seguir el dinero;
4. separar operador de víctima;
5. usar dos categorías de evidencia;
6. enviar un expediente compacto.

### 14.3 Adult Dog

Objetivo: trabajar con más actores legítimos, filiales, infraestructura compartida, contabilidad, procurement y roles mixtos.

Plan recomendado:

1. fijar el principal;
2. probar el mecanismo con documentos y eventos;
3. reconciliar activos/pagos/aprobaciones;
4. distinguir control de participación;
5. proteger auditor, denunciante, funcionario, proveedor o vendedor real;
6. registrar alternativas.

### 14.4 Senior Dog

Objetivo: resolver casos densos con relaciones internacionales, identidades reutilizadas, intermediarios y comparadores legítimos.

Plan recomendado:

1. no usar geografía o offshore como atajo de culpa;
2. probar beneficiario efectivo/control;
3. reconstruir fases y jurisdicciones;
4. diferenciar facilitador consciente de intermediario manipulado;
5. usar hard negatives y comparadores legítimos;
6. conservar incertidumbre residual.

---

## 15. Detective Academy — rutas completas actuales

Los tres casos siguientes son los únicos tutoriales actuales con escenarios, scores y finales exactos publicados en los paquetes revisados.

### 15.1 T1 — The Missing 120

**Coste inicial:** 6 créditos.  
**Costes:** candidatos 3, exactas 3, Genie 2.  
**Iniciales:** 4.  
**Lección:** acceso → acción → pérdida → admisión; proteger a quien reporta.

#### Tablero inicial

- Buster Bulldog: asignado al Register 2.
- Nell Newf: reportera protegida.
- Poppy: distracción/actor no principal.
- Biscuit Corner: establecimiento afectado/víctima.
- Buster tiene relación dirigida `ASSIGNED_TO`.

#### Solución paso a paso — Fixture T1-DOOR-1

1. Reconoce las áreas del tablero.
2. Comprueba que las acciones avanzadas aún están bloqueadas o no son necesarias.
3. Selecciona a Buster.
4. Abre procedencia.
5. Selecciona la relación `T1-REL-004`.
6. Pide la cotización `T1-GENIE-001`.
7. Lee que la pregunta es “mostrar los registros conectados al faltante de 120 BSC”.
8. Confirma la consulta de 2 créditos.
9. Ejecuta `T1-GENIE-001`.
10. Sigue `T1-CLAIM-THEFT`.
11. Inspecciona `T1-REL-007`, `T1-REL-009`, `T1-REL-011` y `T1-REL-012`.
12. Fija login/apertura manual, pérdida, admisión y reporte de Nell: `T1-EV-001` a `T1-EV-004`.
13. Marca a Nell como protegida.
14. Presenta solo a Buster como principal.
15. Revisa claims completos.
16. Envía.

**Resultado exacto:** 1000 puntos, `CLEAN_COLLAR`, 4 créditos restantes, 0 falsas.

#### Puertas de fallo

| Fixture | Movimiento | Resultado |
|---|---|---|
| T1-DOOR-2 | Ejecuta la consulta correcta y acusa a Buster y Nell | 760, `CASE_CLOSED_KENNEL_WRECKED`, 1 falsa |
| T1-DOOR-3 | Encuentra el faltante, pero envía sin sospechosos | 520, `THE_SCENT_WENT_COLD` |
| T1-DOOR-4 | Pide/ejecuta consulta amplia y envía sin claims completos | 280, `BISCUIT_BUDGET_BLOWN`, 0 créditos |
| T1-DOOR-5 | Consulta amplia, select-all y acusa Buster, Nell, Poppy y tienda | 120, `CHASED_EVERY_SQUIRREL`, 3 falsas |
| T1-DOOR-6 | Lee el reporte y envía a Nell como principal | 40, `BARKING_UP_THE_WRONG_TREE` |

#### Lo que debes aprender

El dinero faltante es el daño; la asignación, el acceso, la apertura y la admisión construyen la atribución. Nell reporta el daño y no debe ser castigada.

### 15.2 T2 — The Circular Collar

**Coste inicial:** 9 créditos.  
**Costes:** candidatos 3, exactas 3, Genie 4.  
**Iniciales:** 7.  
**Lección:** aceptar una identidad correcta, rechazar una falsa y no criminalizar infraestructura compartida.

#### Verdad del tablero

- Cipher Corgi y C. Corgi son la misma identidad.
- Cypher Corgi es distinto y protegido.
- La identidad correcta controla Alpha, Beta y Gamma.
- Los pagos forman Alpha → Beta → Gamma → Alpha.
- Dispositivo/IP apoyan administración coordinada.
- Gamma comparte dirección/quiosco con Blue Bowl Bakery, legítima.

#### Solución paso a paso — Fixture T2-DOOR-1

1. Abre la leyenda de procedencia.
2. Comprueba que Genie está bloqueado en este tutorial.
3. Pide la cotización Zingg de 3 créditos.
4. Ejecuta la acción.
5. Inspecciona `T2-Z-001`.
6. Acepta la coincidencia Cipher Corgi/C. Corgi.
7. Inspecciona `T2-Z-002`.
8. Rechaza la falsa coincidencia.
9. Mantén Cypher separado.
10. Sigue `T2-REL-016 → T2-REL-017 → T2-REL-018`.
11. Pide la cotización exacta de 3 créditos.
12. Ejecuta GraphFrames/relación exacta.
13. Clasifica `T2-GF-001`, `T2-GF-002` y `T2-GF-003` como relevantes.
14. Clasifica `T2-GF-004` y `T2-GF-005` como infraestructura compartida.
15. Compara relaciones directas y derivadas por procedencia.
16. Protege a Cypher y Blue Bowl Bakery.
17. Fija los cinco grupos de evidencia.
18. Envía la identidad fusionada de Cipher como controlador.

**Resultado exacto:** 1000 puntos, `CLEAN_COLLAR`, 3 créditos restantes.

#### Puertas de fallo

| Fixture | Movimiento | Resultado |
|---|---|---|
| T2-DOOR-2 | Control correcto y acusación de Blue Bowl Bakery | 760, `CASE_CLOSED_KENNEL_WRECKED` |
| T2-DOOR-3 | Comprende conexiones, pero no presenta controlador | 520, `THE_SCENT_WENT_COLD` |
| T2-DOOR-4 | Ejecuta identidad, exactas y consulta sin resultado innecesaria | 280, `BISCUIT_BUDGET_BLOWN`, 0 créditos |
| T2-DOOR-5 | Acepta la falsa coincidencia y selecciona todo | 120, `CHASED_EVERY_SQUIRREL`, 2 falsas |
| T2-DOOR-6 | Rechaza la fusión correcta, acepta la falsa y acusa Cypher | 40, `BARKING_UP_THE_WRONG_TREE` |

#### Lo que debes aprender

Un ciclo explica dirección y estructura. Un campo compartido explica una asociación. Ninguno decide por sí solo quién debe ser acusado.

### 15.3 T3 — The Ghost Invoice

**Coste inicial:** 15 créditos.  
**Coste de Genie:** 3 por consulta.  
**Iniciales:** 5.  
**Lección:** cronología, zonas horarias, datos nulos, fuentes ausentes y conflicto de testigos.

#### Verdad del tablero

- Vera controla Moonlit Advisory y el receptor.
- El pago relevante es de 4.800 BSC.
- GI-401 es legítimo después de normalizar zona horaria.
- GI-404 tiene cronología imposible.
- Tara está protegida por acceso y sesiones del proveedor.
- Milo tiene testimonio conflictivo.
- La cámara no está disponible y contrato/archivo son parciales.

#### Solución paso a paso — Fixture T3-DOOR-1

1. Abre la consola y contrato de consultas.
2. Pide `T3-GENIE-001` sobre control/propiedad.
3. Ejecuta y enlaza control/beneficio a Vera.
4. Clasifica el KYC nulo como `UNKNOWN_IN_SOURCE`.
5. Pide `T3-GENIE-002` sobre cronología.
6. Ejecuta y abre la línea temporal normalizada.
7. Clasifica GI-401 como cambio legítimo de fecha por UTC.
8. Clasifica GI-404 como cronología imposible.
9. Pide `T3-GENIE-003` sobre cobertura del servicio.
10. Ejecuta y registra contrato/archivo parciales y cámara ausente.
11. No conviertas “no disponible” en “no hubo servicio”.
12. Pide `T3-GENIE-004` sobre el conflicto de testigos.
13. Ejecuta y registra la contradicción.
14. Protege a Tara.
15. Declara confianza alta en control de Vera.
16. Registra incertidumbre residual sobre cámara y Milo.
17. Cotiza la consulta amplia de 6 créditos.
18. Recházala antes de pagarla.
19. Fija los seis grupos de evidencia.
20. Envía Vera/Moonlit, Tara protegida y nota de incertidumbre.

**Resultado exacto:** 1000 puntos, `CLEAN_COLLAR`, 3 créditos restantes.

#### Puertas de fallo

| Fixture | Movimiento | Resultado |
|---|---|---|
| T3-DOOR-2 | Vera correcta y falsa acusación de Tara | 760, `CASE_CLOSED_KENNEL_WRECKED` |
| T3-DOOR-3 | Cronología/cobertura correctas, pero sin atribución | 520, `THE_SCENT_WENT_COLD` |
| T3-DOOR-4 | Consulta amplia + exactas + candidatos hasta agotar presupuesto | 280, `BISCUIT_BUDGET_BLOWN` |
| T3-DOOR-5 | Consulta amplia y select-all | 120, `CHASED_EVERY_SQUIRREL` |
| T3-DOOR-6 | Consulta de conflicto y acusación de Tara | 40, `BARKING_UP_THE_WRONG_TREE` |

#### Lo que debes aprender

Un dato nulo no es una identidad. Una fecha corregida por zona horaria no es una contradicción. Una fuente ausente no demuestra que el servicio no existió.

---

## 16. Carrera Puppy — casos completos

Los paquetes Puppy actuales fijan claims y requisitos de evidencia, pero no contienen escenarios serializados de éxito/fallo como T1–T3. Las rutas siguientes son el manual de resolución recomendado y deben convertirse en fixtures antes de declarar los casos completamente calibrados.

### 16.1 P1 — The Maddog Investment Kennel

**Mecanismo:** Ponzi/afinidad, estados fabricados y depósitos posteriores que financian pagos anteriores.  
**Presupuesto:** 100 créditos; 12 elementos iniciales; candidatos 4; exactas 3; Genie 5; límite 75 filas.

#### Actores que debes distinguir

- **Maxwell:** principal; controla Maddog y Blue Bone; recibe desvíos en la cuenta 9921.
- **Silas:** reclutador que conoce problemas de retirada cuando sigue vendiendo.
- **Nina:** empleada/persona sin autoridad financiera ni conocimiento; proteger.
- **Hazel:** conectora/inversora perjudicada y víctima no consciente; proteger.
- inversores, empleados, cuentas y organizaciones que aparecen por el negocio normal.

#### Ruta correcta por fases

##### P1-A — Orientación

1. Lee estados de inversión, depósitos, retiradas, comunicaciones y cuentas.
2. Separa inversión, operación, propiedad, comunicación y daño.
3. Ordena por fecha los primeros depósitos y pagos.
4. Marca como hipótesis, no como claim, que puede haber un esquema Ponzi.

##### P1-B — Control

5. Abre propiedad, control societario y autorizaciones de Maddog/Blue Bone.
6. Compara los registros de Maxwell.
7. Usa candidatos solo si hay registros visibles y evidencias de control.
8. Acepta una identidad únicamente si la continuidad de control es compatible.
9. Presenta a Maxwell como principal cuando control y beneficio se corroboran.

##### P1-C — Mecanismo

10. Ordena depósitos de inversores y pagos anteriores.
11. Demuestra que depósitos posteriores financiaron pagos anteriores.
12. Compara estados de ganancias con confirmaciones subyacentes.
13. Marca estados/posiciones sin confirmación como evidencia de falsedad, no como simple “saldo raro”.
14. Sigue el desvío hacia la cuenta Maxwell 9921.

##### P1-D — Roles y protección

15. Busca comunicaciones posteriores a problemas de retirada.
16. Marca a Silas como reclutador conocedor solo cuando la cronología lo respalde.
17. Revisa autoridad y comunicaciones de Nina; no la acuses.
18. Revisa pérdida y ausencia de beneficio de Hazel; clasifícala como víctima/conectora.

##### P1-E — Expediente

19. Claim de principal: Maxwell controla Maddog/Blue Bone.
20. Claim de mecanismo: depósitos posteriores financian pagos anteriores.
21. Claim de falsedad: estados sin confirmación subyacente.
22. Claim de desvío: cuenta 9921.
23. Claim de rol: Silas recluta con conocimiento temporal.
24. Claims protectores: Nina inocente y Hazel víctima.
25. Fija al menos dos familias independientes por conclusión crítica.
26. Envía sin acusar a todos los participantes de la red.

#### Ruta recomendada de fallo

- **Rastro frío:** detecta estados fabricados, pero no liga depósitos, pagos y control; envía sin principal.
- **Presupuesto:** solicita “todos los inversores sospechosos”, repite coincidencias de nombres y agota créditos sin revisar la cuenta 9921.
- **Ardillas:** acusa a Maxwell, Silas, Nina, Hazel, inversores, empleados y Blue Bone por aparecer conectados.
- **Árbol equivocado:** presenta Nina o Hazel como principal.
- **Caso dañado:** acierta Maxwell y el Ponzi, pero acusa a Nina por tener acceso o a Hazel por recibir una transferencia.
- **Identidad defectuosa:** fusiona cualquier Maxwell/Blue Bone parecido y trata el estado fabricado como confirmación bancaria.

**Principio de P1:** el saldo final no prueba solvencia; la secuencia temporal y el destino del dinero sí pueden explicar el mecanismo.

### 16.2 P2 — The CEO Who Barked Twice

**Mecanismo:** suplantación del CEO, compromiso de buzón, sustitución de factura y desvío de pago.  
**Presupuesto:** 110; 12 iniciales; candidatos 4; exactas 3; Genie 5; límite 80 filas.

#### Actores

- **Rowan:** coordinador/principal.
- **Ivy:** opera dominios parecidos e infraestructura de buzón.
- **Grant:** controla la fase mule y dispersa el primer pago.
- **Penny:** buzón comprometido; no creó la regla maliciosa.
- **Bea:** impersonada y sin autorización de pagos.
- **Copper Paw/Victor Vizsla:** proveedor que no pidió cambiar la cuenta.
- **Harbor Hound:** receptor/participante del flujo según las filas visibles.

#### Ruta correcta

##### P2-A — Comparar el original y la copia

1. Abre factura legítima y factura modificada.
2. Compara beneficiario, cuenta, dominio, fecha, firma y canal.
3. Marca la sustitución como hipótesis.
4. Confirma con la evidencia del proveedor que el cambio no fue solicitado.

##### P2-B — Buzón y suplantación

5. Revisa logins externos de Penny.
6. Inspecciona reglas de reenvío y creación temporal.
7. Demuestra compromiso del buzón.
8. Separa la cuenta comprometida de la persona que controla la operación.
9. Sigue dominios similares, autenticación e infraestructura hasta Ivy.

##### P2-C — Control y flujo

10. Relaciona comunicaciones, control y beneficio para Rowan.
11. Sigue cuenta 8842 y compárala con la legítima 2207.
12. Identifica a Grant como controlador del tramo mule.
13. Reconstruye los 420.000 BSC desde 8842 hacia Grant, Rowan, Ivy y Harbor Hound.
14. Distingue operador técnico de controlador financiero.

##### P2-D — Protección

15. Marca a Bea como impersonada y sin autorización.
16. Marca a Penny como engañada y sin beneficio/conocimiento.
17. Protege a Copper Paw y Victor Vizsla.
18. No acuses una cuenta solo por recibir o transitar el pago; busca control y dispersión.

##### P2-E — Expediente

19. Claim de mecanismo: CEO impersonation → mailbox compromise → invoice substitution → payment diversion.
20. Claim de principal: Rowan coordina.
21. Claim técnico: Ivy opera dominios/buzón.
22. Claim mule: Grant controla y dispersa.
23. Claim documental: 2207 fue sustituida por 8842.
24. Claim de flujo: 420.000 BSC se divide aguas abajo.
25. Claims protectores: Bea, Penny, proveedor.
26. Envía con al menos dos familias de evidencia.

#### Ruta recomendada de fallo

- **Rastro frío:** ve la factura modificada, pero no demuestra buzón, control ni flujo.
- **Presupuesto:** pregunta “muestra cualquier correo sospechoso” y gasta antes de comparar 2207/8842.
- **Ardillas:** acusa a Bea, Penny, Rowan, Ivy, Grant, proveedor y receptor por aparecer en documentos.
- **Árbol equivocado:** presenta a Bea o Penny como coordinadoras.
- **Caso dañado:** acierta Rowan y el desvío, pero acusa a Copper Paw o Penny como cómplices.
- **Roles cruzados:** atribuye todo a Ivy o trata a Grant como operador técnico sin probar sus funciones.

**Principio de P2:** el buzón comprometido es el canal; no necesariamente es la persona que lo comprometió.

### 16.3 P3 — The Great Biscuit Relief Fund

**Mecanismo:** campaña de ayuda falsa, impacto inflado y donaciones desviadas a vendedores shell y cuentas personales.  
**Presupuesto:** 110; 12 iniciales; candidatos 4; exactas 3; Genie 5; límite 80 filas.

#### Actores

- **Arlo:** controla el fondo y la red de desvío.
- **Mina:** produce claims inflados y reutiliza activos.
- **Felix:** prioriza facturas shell y enruta pagos.
- **Hope:** voluntaria/donante sin beneficio; víctima protegida.
- **Violet:** trabajo legítimo sin autoridad de pago.
- **Benny:** beneficiario cuya contabilidad usa marca de campaña.
- **Priya:** procesador de donaciones; el paso del dinero no demuestra complicidad.
- **Colin:** vendedor con factura legítima; no es shell solo por facturar.

#### Ruta correcta

##### P3-A — Promesa frente a ayuda real

1. Lee campaña, objetivos, publicaciones y cifras de impacto.
2. Abre solicitudes de ayuda, almacén y distribución.
3. Compara impacto anunciado con ayuda verificada.
4. Marca diferencia como claim de impacto inflado.

##### P3-B — Control y contenido

5. Demuestra que Arlo controla el fondo y sus cuentas.
6. Relaciona propiedad, aprobaciones y destino de dinero.
7. Atribuye a Mina autoría de publicaciones y reutilización de assets.
8. No conviertas autoría de contenido en control financiero sin evidencia.

##### P3-C — Donaciones y desvío

9. Compara liquidaciones del procesador con totales bancarios.
10. Sigue pagos a vendedores shell y cuentas personales.
11. Relaciona aprobaciones y mensajes de Felix con las rutas.
12. Demuestra que PawBridge y beneficiarios recibieron solo una fracción.
13. Separa liquidación legítima del desvío posterior.

##### P3-D — Protección

14. Protege a Hope por pérdida propia y ausencia de beneficio.
15. Protege a Violet por trabajo legítimo y ausencia de autoridad.
16. No acuses a Benny por usar la marca.
17. No acuses a Priya porque el procesador merchant 6104 recibió fondos.
18. No acuses a Colin solo porque existe una factura.

##### P3-E — Expediente

19. Claim principal: Arlo.
20. Claim mecanismo: campaña falsa, impacto inflado, liquidación y desvío.
21. Claim Mina: contenido inflado/reutilizado.
22. Claim Felix: aprobaciones y ruta financiera.
23. Claim de daño: beneficiarios infrafinanciados.
24. Claims protectores: Hope y Violet.
25. Adjunta categorías independientes y envía el conjunto mínimo.

#### Ruta recomendada de fallo

- **Rastro frío:** demuestra impacto inflado, pero no une liquidación, shell vendors y Arlo.
- **Presupuesto:** pregunta por todo lo sospechoso de la campaña y agota crédito sin comparar almacén/distribución.
- **Ardillas:** acusa voluntarios, beneficiarios, procesador, proveedores y trabajadores.
- **Árbol equivocado:** presenta Hope, Violet o PawBridge como autores.
- **Caso dañado:** acierta Arlo y desvío, pero acusa a Priya por procesar donaciones.
- **Roles cruzados:** atribuye a Mina control financiero o a Felix autoría completa de campaña.

**Principio de P3:** una campaña puede mentir sobre su impacto sin que cada persona que la difundió controle el dinero.

---

## 17. Carrera Adult Dog — casos completos

Adult introduce más comparadores legítimos, filiales, documentos de auditoría, roles mixtos y pruebas donde la relación correcta es una distinción, no una acusación.

### 17.1 A1 — The Bone Ledger

**Mecanismo:** pasivos ocultos, diarios falsos, facturas de shell y activos duplicados/movidos.  
**Presupuesto:** 80; 8 iniciales; candidatos 6; exactas 5; Genie 8; límite 50 filas.

#### Actores

- **Chester:** controla entidad reportante, SPE de financiación y proveedores shell.
- **Greta:** publica y conserva asientos de cierre engañosos con conocimiento.
- **Marvin:** organiza facturas shell y movimientos de activos con conocimiento.
- **Amelia:** auditora que documenta advertencias; proteger.
- **Lucy:** whistleblower sin autoridad que conserva pruebas; proteger.
- entidades legítimas, proyectos reales, directores y proveedores que no deben acusarse por asociación.

#### Ruta correcta

##### A1-A — Entender el libro

1. Lee estados, diarios, préstamos, garantías, facturas y registro de activos.
2. Separa entidad reportante, SPE, vendedor, activo y proyecto.
3. Ordena aprobaciones y asientos de cierre.
4. Marca hipótesis separadas para pasivo oculto, factura sin soporte y movimiento irregular.

##### A1-B — Control y pasivo

5. Prueba que Chester controla la entidad, Hollow Bone y shells.
6. Sigue préstamos y garantías de Hollow Bone fuera del grupo reportado.
7. Distingue deuda real de ocultación fraudulenta.
8. Comprueba quién aprobó, quién conocía y quién solo revisó.

##### A1-C — Facturas y activos

9. Compara orden, factura, pago y existencia de servicio/activo de Brass Collar.
10. Haz lo mismo con Lantern Asset.
11. Sigue activos capitalizados duplicados, ausentes o fuera de custodia.
12. Conecta salida patrimonial con control y aprobación.

##### A1-D — Roles

13. Adjunta autoría y comunicaciones de Greta.
14. Adjunta procurement/custodia de Marvin.
15. Adjunta advertencias y escalado de Amelia; clasifícala protegida.
16. Adjunta límites de autoridad y whistleblowing de Lucy; clasifícala protegida.

##### A1-E — Envío

17. Principal: Chester.
18. Mecanismo: pasivo oculto + facturas falsas + activos manipulados.
19. Roles: Greta y Marvin con conocimiento.
20. Evidencias: control, garantías/diarios, facturas/órdenes, registro/custodia y comunicaciones.
21. Alternativas: deuda o proyecto legítimo solo si la evidencia lo sostiene.
22. Envía sin acusar a Amelia, Lucy, Nora, Hugo, Beatrice ni entidades legítimas.

#### Fallos típicos

- **Parcial:** diarios falsos sin unir Chester, Hollow Bone, facturas y activos.
- **Presupuesto:** investigar todas las filiales y no reconciliar una cadena.
- **Masivo:** acusar a cada director, auditor, filial, vendedor y trabajador.
- **Árbol equivocado:** enviar Amelia o Lucy como principal.
- **Caso dañado:** acertar Chester, pero castigar a Amelia por tener acceso.
- **Malinterpretación:** llamar fraude a cualquier deuda o filial sin probar ocultación, control e intención.

**Principio de A1:** la contabilidad es una secuencia de decisiones y custodia, no una colección de números sospechosos.

### 17.2 A2 — Every Dog Gets a Downline

**Mecanismo:** pirámide/downline, producto como cobertura, reclutamiento y comisiones con roles mixtos.  
**Presupuesto:** 80; 8 iniciales; candidatos 6; exactas 5; Genie 8; límite 50 filas.

#### Actores

- **Rex:** principal/controlador.
- **Quincy:** operador de comisiones.
- **Celeste:** operadora de crecimiento, mensajes y seminarios.
- **Bruno:** reclutador de élite.
- **Rosie:** retail real.
- **Tilly:** rol mixto, víctima y reclutadora.
- Tessa/Marco/Daisy y otros: requieren diferenciación, no condena automática.
- procesador, supplier y compradores legítimos: comparadores.

#### Ruta correcta

1. Abre contratos, compras, ventas, seminarios y comisiones.
2. Compara pedidos reales con compras internas y recompensas.
3. Demuestra que Rex controla la economía del esquema.
4. Sigue sponsor, downline y pagos hasta Quincy.
5. Relaciona seminarios, campañas y mensajes con Celeste.
6. Relaciona sponsor, seminario y comisión con Bruno.
7. Prueba que el dinero depende más de reclutar que de vender producto.
8. Usa ventas, productos y proveedor para proteger la actividad retail de Rosie.
9. Registra el papel mixto de Tilly: puede haber sido dañada y haber reclutado.
10. Compara cuenta/dirección/dispositivo de Tessa con Tilly antes de fusionarlas.
11. Separa procesador y supplier legítimos.
12. Explica economía y roles, no solo presión o volumen.
13. Envía Rex, Quincy, Celeste y Bruno con claims diferenciados.

#### Fallos típicos

- **Parcial:** presión de reclutamiento sin demostrar economía/comisiones/control.
- **Presupuesto:** búsquedas de todos los participantes y vínculos de dirección/dispositivo repetidos.
- **Masivo:** acusar a todos los participantes, clientes, procesador y supplier.
- **Árbol equivocado:** enviar Rosie o Tilly como principal.
- **Caso dañado:** acertar Rex, pero marcar a Rosie como operadora por vender mucho.
- **Falsa identidad:** fusionar Tessa con Tilly por cuenta, dirección o dispositivo.

**Principio de A2:** un negocio puede tener ventas reales y aun así utilizar una economía piramidal; prueba la dependencia del reclutamiento.

### 17.3 A3 — The Phantom Veterinary Clinic

**Mecanismo:** reclamaciones veterinarias falsas, procedimientos inexistentes, uso de licencia y desvío de pagos.  
**Presupuesto:** 80; 8 iniciales; candidatos 6; exactas 5; Genie 8; límite 50 filas.

#### Actores

- **Rowan:** controla clínica y cuentas shell.
- **Mira:** ensambla/envía lotes de claims.
- **Dexter:** firma encuentros plantilla y bundles repetidos con conocimiento.
- **Elena:** titular de credencial usada sin participación; proteger.
- propietarios/rescates: no recibieron o autorizaron tratamientos; proteger.
- laboratorios, farmacia y proveedores: evaluar por control y pagos, no por conexión.

#### Ruta correcta

1. Compara claim con cita, propietario, agenda y evidencia médica.
2. Demuestra control de Rowan por KYC, propiedad y flujo.
3. Identifica lotes sin cita/owner/source evidence.
4. Aísla la credencial VET-NC-44119 de Elena.
5. Comprueba agenda, dispositivo, quejas y horarios para demostrar ausencia de Elena.
6. Sigue autoría/login/comunicación de Mira.
7. Sigue firma, encuentro y comunicación de Dexter.
8. Reconstruye pagos a laboratorio shell, farmacia y cuentas personales.
9. Marca propietarios y rescates protegidos.
10. Envía clínica, roles, claims, credencial y desvío como una cadena.

#### Fallos típicos

- **Parcial:** claims sin cita, pero sin control de Rowan ni pagos.
- **Presupuesto:** búsquedas masivas de licencias y dueños sin reconstruir lotes.
- **Masivo:** acusa a todos los dueños, veterinarios, laboratorios y proveedores.
- **Árbol equivocado:** envía Elena como principal.
- **Caso dañado:** acierta Rowan y marca Elena/proveedor legítimo como cómplice.
- **Falsa inferencia:** licencia en formulario = participación personal.

**Principio de A3:** una credencial usada es una pista de apropiación de identidad, no una confesión de su titular.

### 17.4 A4 — The Golden Fire Hydrant Contract

**Mecanismo:** ofertas coordinadas, puntuación manipulada, cambios inflados, trabajo fantasma y kickbacks. Incluye emergencia real como comparación legítima.  
**Presupuesto:** 80; 8 iniciales; candidatos 6; exactas 5; Genie 8; límite 50 filas.

#### Actores

- **Gideon:** controla contratista favorecido y red shell.
- **Petra:** manipula puntuación y aprueba adjudicación/cambios.
- **Hazel:** documenta necesidad operativa real; no selecciona ni paga; proteger.
- **Iris:** denuncia anomalías sin control de compras/pagos; proteger.
- ingenieros, jefe de bomberos, inspectores, bidders y subcontratistas: distinguir legítimos.

#### Ruta correcta

1. Lee necesidad, licitación, ofertas, puntuaciones, cambios y certificaciones.
2. Separa emergencia real de cambios oportunistas.
3. Demuestra control de Gideon.
4. Compara plantillas, precios, IP y comunicaciones entre ofertas.
5. Demuestra coordinación de Golden y companion bidders.
6. Revisa puntuación prepublicación y aprobación para Petra.
7. Reconcilia cambios con GPS, fotos, excavación e inspección.
8. Demuestra hidrantes duplicados/no soportados.
9. Sigue subcontratistas, bancos, KYC y retornos a principales/Pointer Civic Advisory.
10. Protege Hazel e Iris por límites de autoridad.
11. Envía Gideon/Petra con ofertas, campo, cambios y kickbacks.

#### Fallos típicos

- **Parcial:** ofertas parecidas sin campo, puntuación y dinero.
- **Presupuesto:** consulta todos los contratos de emergencia sin reconciliar GPS/fotos.
- **Masivo:** acusa licitadores, inspectores, ingenieros, jefe de bomberos y denunciantes.
- **Árbol equivocado:** envía Hazel o Iris como principal.
- **Caso dañado:** acierta Gideon/Petra, pero castiga a funcionario que documentó una necesidad real.
- **Malinterpretación:** oferta repetida = colusión sin comunicación, precio coordinado o control común.

**Principio de A4:** una emergencia puede ser real y el contrato posterior puede estar manipulado; prueba cada tramo.

---

## 18. Carrera Senior Dog — casos completos

Senior reduce el margen de error y combina identidades reutilizadas, intermediarios, entidades offshore, comparadores legítimos y flujos de varias jurisdicciones.

### 18.1 V1 — Love, Leashes & Offshore Transfers

**Mecanismo:** manipulación romántica, fábrica de personas, demandas escalonadas y flujo transfronterizo.  
**Presupuesto:** 55; 6 iniciales; candidatos 8; exactas 7; Genie 10; límite 30 filas.

#### Actores

- **Serena:** controla la fábrica de personas y red corporativa.
- **Adrian:** opera el mecanismo de grooming.
- **Kendra/Harbor Heart:** exigencias legales/recuperación no verificadas.
- **Milo/Star Paw:** mecanismo de paquetes reutilizados y demands.
- **Quinn:** flujo offshore/distribución.
- **Basil y Vera:** facilitadores conocedores.
- **Theo:** manipulado; no mule conocedor por defecto.
- **Nina:** reenvía un paquete sin controlar persona, petición o dinero.
- **Clara y Henry:** relación genuina con soporte independiente.
- Evelyn, Bernard, Civic Parcel y Seabreeze: hard negatives/protegidos según evidencia.

#### Ruta correcta

##### V1-A — Fábrica de personas

1. Separa perfiles, personas, imágenes, plataformas, dispositivos y organizaciones.
2. Compara imágenes reutilizadas, recovery data, dispositivos y plantillas.
3. Prueba que Serena controla KYC, corporación, dispositivo y pagos.
4. No fusiones Moonlight con Moonlit solo por parecido.

##### V1-B — Grooming

5. Ordena hilos y mensajes por etapas.
6. Reconstruye confianza → emergencia → paquete → legal/recuperación.
7. Identifica plantillas repetidas y reportes de víctimas.
8. Atribuye a Adrian la operación del mecanismo cuando la evidencia lo soporte.

##### V1-C — Paquetes y legal

9. Compara etiquetas, tracking, eventos y mensajes de Star Paw.
10. Demuestra reutilización entre víctimas no relacionadas.
11. Relaciona Kendra/Harbor Heart con cartas, registros, facturas y cuentas controladas.

##### V1-D — Dinero y roles

12. Sigue fondos de víctimas por intermediarios domésticos.
13. Llega a cuentas offshore y distribuciones de Quinn.
14. Diferencia Basil/Vera conocedores de Theo manipulado.
15. Protege Nina por rol limitado y ausencia de control/beneficio.
16. Confirma la relación genuina Clara/Henry con mensajes únicos, viajes y remesas.

##### V1-E — Envío

17. Serena como principal.
18. Fábrica y grooming como mecanismo.
19. Legal falso y paquetes como tácticas.
20. Quinn y facilitadores con roles separados.
21. Theo/Nina/Clara/Henry con clasificación protectora o no culpable.
22. Flujo offshore con banco, KYC, routing y distribución.
23. Envía con al menos dos familias por claim crítico.

#### Fallos típicos

- **Parcial:** perfiles reutilizados sin grooming, demands, flujo ni Serena.
- **Presupuesto:** investigar todas las relaciones internacionales sin seguir una cadena concreta.
- **Masivo:** acusar víctimas, parejas, couriers, procesadores y organizaciones legítimas.
- **Árbol equivocado:** Clara, Henry, Theo o Nina como principal.
- **Caso dañado:** Serena correcta, pero Theo/Nina como mules conocedores.
- **Identidad defectuosa:** distancia o parecido de nombre usado como culpa.

**Principio de V1:** confianza, distancia o movimiento internacional no son culpabilidad; sigue control, plantillas, quejas, beneficio y flujo.

### 18.2 V2 — The Long Con at Crypto Kennel

**Mecanismo:** inversión prolongada, ledger/plataforma ficticio, tokens, tasas de retirada, barridos y offshore.  
**Presupuesto:** 52; 6 iniciales; candidatos 8; exactas 7; Genie 10; límite 30 filas.

#### Actores

- **Lyra:** controla Crypto Kennel y frentes.
- **Bruno:** controla infraestructura administrativa/tokens.
- **Silas:** exige tasas de retirada.
- **Quinn:** barre wallets, bridgea y distribuye.
- **Mara:** tramo bancario offshore.
- **Gavin/Vera:** facilitadores conocedores.
- **Tessa:** no controla plataforma.
- **Nora:** modera, pero no controla precios/wallets/retiradas.
- **Clara/Henry/ClearChain/Open Paw:** comparadores legítimos.

#### Ruta correcta

##### V2-A — Plataforma frente a realidad

1. Compara balances mostrados con activos externos y precios verificables.
2. Revisa ledger, wallets y reconciliación.
3. Demuestra que los supuestos gains no coinciden con assets reales.

##### V2-B — Long con

4. Ordena campañas y hilos.
5. Reconstruye confianza → pequeñas ganancias → upgrades → urgencia.
6. Relaciona depósitos con evolución del discurso y bloqueos.

##### V2-C — Tokens y tasas

7. Revisa contrato/admin/bytecode/events de Bone Vault.
8. Atribuye infraestructura común y control de Bruno.
9. Sigue mensajes de retirada, fee y destino de la tasa hacia Silas.

##### V2-D — Wallets y offshore

10. Sigue sweeps, bridges, KYC y distribución.
11. Llega a cash-out y cuentas offshore de Mara.
12. Diferencia Gavin/Vera con comunicación, banco, wallet y quejas.

##### V2-E — Protección y comparadores

13. Protege Tessa por falta de control.
14. Protege Nora por rol de moderación y ausencia de beneficio/control.
15. Usa Clara, Henry, ClearChain y Open Paw como comparación legítima.
16. Envía Lyra, fake platform, long con, tokens, fees, sweeps y offshore.

#### Fallos típicos

- **Parcial:** precios falsos sin Lyra, fees, tokens, sweeps y offshore.
- **Presupuesto:** consultas masivas de wallets/exchanges antes de ledger/activos.
- **Masivo:** inversores, exchange, developer, moderadores y proveedores acusados.
- **Árbol equivocado:** Tessa o Nora como principal.
- **Caso dañado:** Lyra correcta, Nora acusada por moderar.
- **Malinterpretación:** wallet/token compartido = control sin administración ni beneficio.

**Finales publicados del paquete:** `CLEAN_COLLAR` desde 870 sin falsas; `CASE_CLOSED_KENNEL_WRECKED` desde 720 con núcleo correcto y un rol exagerado; `THE_SCENT_WENT_COLD` desde 480 cuando falta la cadena; otros fallos según presupuesto, masividad o actor protegido.

### 18.3 V3 — The Panama Pawpers

**Mecanismo:** beneficiario efectivo oculto, nominees, estructuras offshore, facturas falsas, layering y distribución con fondos legítimos como comparador.  
**Presupuesto:** 54; 6 iniciales; candidatos 8; exactas 7; Genie 10; límite 30 filas.

#### Actores

- **Marcellus:** beneficiario efectivo y beneficiario económico.
- **Iris:** coordina formaciones y filings.
- **Nolan:** coordina directores nominales y declaraciones incompletas.
- **Beatrice:** diseña ocultación conscientemente.
- **Crown:** entidades controladas que emiten facturas falsas.
- **Felix:** layering y distribución.
- **June, Vera, Colin, Hope, Tessa:** agentes/beneficiarios/profesionales que requieren protección si no hay control/conocimiento.
- **Fondo legítimo:** estructura offshore con propósito, propietarios, auditoría y KYC apoyados.
- lookalikes: deben permanecer distintos.

#### Ruta correcta

##### V3-A — Entidades y hard negatives

1. Separa entidad legal, nombre comercial, firma, fondo, trust y persona.
2. Identifica lookalikes por registro, dirección e identidad, pero no los fusiones.
3. Busca propósito, propietario, auditoría y KYC de fondos offshore legítimos.

##### V3-B — Ownership

4. Sigue nombramientos, acuerdos, declaraciones y comunicaciones.
5. Demuestra que Marcellus es beneficiario efectivo/económico.
6. Diferencia a Nolan como coordinador de nominees y a Iris como operadora de filings.

##### V3-C — Legal structure

7. Usa engagement, comunicaciones y KYC para atribuir a Beatrice diseño consciente de ocultación.
8. Separa asesoramiento profesional legítimo de diseño de concealment probado.

##### V3-D — Facturas y layering

9. Sigue facturas de consulting, IP y management de Crown.
10. Reconstruye shells → trusts → jurisdicciones → cuentas offshore.
11. Sigue distribución/retorno a Marcellus y Felix.

##### V3-E — Protección y envío

12. Protege agentes, trustees, beneficiarios, firmas y fondos legítimos sin control probado.
13. Adjunta ownership, filings, nominees, legal structure, false invoices, layering y distribución.
14. Adjunta hard negative y comparador offshore legítimo.
15. Envía con Marcellus como principal y roles separados.

#### Fallos típicos

- **Parcial:** shells/nominees sin beneficiario efectivo, layering y distribución.
- **Presupuesto:** investigar todas las jurisdicciones antes de fijar ownership.
- **Masivo:** todos los trustees, beneficiaries, agents, fondos y firmas acusados.
- **Árbol equivocado:** June, Vera, Hope, Tessa o fondo legítimo como principal.
- **Caso dañado:** Marcellus y flujo correctos, agente legal sobreacusado.
- **Identidad defectuosa:** Crown fusionado con lookalike u offshore tratado como ilícito.

**Finales publicados del paquete:** `CLEAN_COLLAR` desde 870 sin falsas; núcleo con un rol exagerado como `CASE_CLOSED_KENNEL_WRECKED`; shells sin ownership/flujo como `THE_SCENT_WENT_COLD`; agente, beneficiario o fondo legítimo como objetivo principal, `BARKING_UP_THE_WRONG_TREE`.

---

## 19. Checklist de evidencia por caso

La tabla resume el mínimo actual de elementos distintos y el peso del requisito. No significa que el jugador deba ver un contador interno: es una guía para revisar si el expediente tiene suficiente diversidad.

### 19.1 Puppy

| Caso | Claims que debes cubrir | Mínimos orientativos |
|---|---|---|
| P1 | Maxwell/control; Ponzi; estados falsos; cuenta 9921; Silas conocedor; Nina inocente; Hazel víctima | 2 elementos por claim |
| P2 | mecanismo; Rowan; Ivy; Grant; sustitución 2207→8842; flujo 420.000 BSC; compromiso Penny; Bea/Penny/proveedor protegidos | 2 elementos por claim |
| P3 | Arlo; desvío; impacto inflado; Mina; Felix; Hope; Violet; beneficiarios infrafinanciados | 2–3 elementos según claim |

### 19.2 Adult Dog

| Caso | Claims que debes cubrir | Mínimos orientativos |
|---|---|---|
| A1 | Chester; pasivos ocultos; facturas falsas; activos; Greta; Marvin; Amelia; Lucy | 2–3 elementos |
| A2 | Rex; mecanismo piramidal; Quincy; Celeste; Bruno; retail Rosie; rol mixto Tilly; sesgo testimonial | 2–4 elementos |
| A3 | Rowan; Phantom claims; credencial Elena; Mira; Dexter; desvío; Elena; dueños protegidos | 2–3 elementos |
| A4 | Gideon; Petra; ofertas coordinadas; trabajo fantasma; cambios; kickbacks; Iris; Hazel | 2–4 elementos |

### 19.3 Senior Dog

| Caso | Claims que debes cubrir | Mínimos orientativos |
|---|---|---|
| V1 | Serena; fábrica; grooming; legal falso; paquetes; flujo offshore; mules; Nina; Clara/Henry | 3–5 elementos |
| V2 | Lyra; long con; plataforma falsa; tokens; fees; sweeps; banco offshore; agentes; Nora; cripto legítima | 3–5 elementos |
| V3 | Marcellus; Iris; Nolan; Beatrice; facturas Crown; layering; distribución; agentes; offshore legítimo; hard negatives | 3–5 elementos |

### 19.4 Categorías de evidencia

Procura combinar al menos dos categorías independientes:

- control/propiedad/KYC;
- cronología bancaria o de eventos;
- documentos/facturas/órdenes;
- comunicaciones/mensajes;
- acceso/login/dispositivo/IP;
- autorización y límites de rol;
- pagos, liquidaciones y beneficiarios;
- registro, auditoría y quejas;
- actividad legítima/comparador;
- pérdida, ausencia de beneficio o prueba exculpatoria.

Cinco copias de una misma fila no sustituyen dos categorías independientes.

### 19.5 Pesos actuales de requisitos

Estos son los pesos publicados por requisito; su suma es una referencia de calibración y no sustituye al score final de 0–1000.

| Caso | Pesos por claim | Suma de requisitos |
|---|---|---:|
| P1 | 120, 140, 120, 100, 90, 70, 70 | 710 |
| P2 | 170, 150, 120, 100, 140, 120, 80, 50, 35, 15 | 980 |
| P3 | 130, 150, 130, 95, 95, 80, 70, 70 | 820 |
| A1 | 130, 150, 120, 120, 95, 95, 75, 65 | 850 |
| A2 | 150, 190, 90, 90, 80, 90, 90, 80 | 860 |
| A3 | 130, 160, 110, 90, 90, 130, 70, 70 | 850 |
| A4 | 130, 125, 110, 140, 105, 115, 70, 55 | 850 |
| V1 | 130, 135, 115, 105, 90, 145, 95, 65, 60 | 940 |
| V2 | 125, 110, 140, 95, 110, 145, 105, 80, 45, 45 | 1000 |
| V3 | 150, 100, 100, 90, 130, 150, 100, 80, 50, 50 | 1000 |

Los pesos no se muestran como una barra de “culpabilidad”. Representan la importancia del requisito de evidencia para el evaluador y siempre deben interpretarse junto a procedencia, protección e incertidumbre.

---

## 20. Detective Academy pendiente: T4–T12

La especificación completa prevé doce microcasos, pero solo T1–T3 tienen paquetes actuales. Los siguientes títulos y lecciones sirven como manual de expectativas, no como pantallas que ya estén disponibles.

| ID | Título | Qué deberá hacer el jugador |
|---|---|---|
| T4 | The Circular Bone | Leer ciclos dirigidos y relaciones exactas |
| T5 | The Lonely Shell | Distinguir componentes desconectados y revelación progresiva |
| T6 | The Shared Kennel | No confundir hub con culpable |
| T7 | The Time-Traveling Invoice | Resolver zona horaria y orden temporal |
| T8 | The Contradictory Witnesses | Registrar incertidumbre y corroborar |
| T9 | The Missing Pawprint | Interpretar missingness y evidencia insuficiente |
| T10 | The Red Herring | Ignorar distractores |
| T11 | The Last Biscuit | Gestionar quote, no-resultado y cero créditos |
| T12 | The Six Doors | Practicar score, envío inmutable y seis finales |

Los nombres normativos no coinciden completamente con los títulos actuales T1–T3; esa diferencia debe resolverse en una publicación futura.

---

## 21. Cheat sheet de partida

### 21.1 Antes de investigar

```text
[ ] He leído el aviso de ficción.
[ ] Sé cuántos créditos tengo.
[ ] Sé qué está revelado y qué no.
[ ] Sé quién parece víctima, testigo o proveedor legítimo.
[ ] Tengo una primera pregunta, no una acusación.
```

### 21.2 Antes de pagar

```text
[ ] ¿Qué claim quiero probar?
[ ] ¿Qué registros visibles utilizará la acción?
[ ] ¿Es una pregunta de identidad, asociación o recuperación?
[ ] ¿Cuál es el coste final?
[ ] ¿Cuál es el límite?
[ ] ¿Puede devolver cero resultados?
[ ] ¿Qué procedencia tendrá el resultado?
[ ] ¿Puedo obtenerlo leyendo/ordenando gratis?
```

### 21.3 Antes de aceptar una identidad

```text
[ ] ¿Coinciden varios campos específicos?
[ ] ¿Son compatibles fechas y ubicación?
[ ] ¿Hay continuidad de control?
[ ] ¿Existe una explicación legítima alternativa?
[ ] ¿Hay un lookalike o hard negative?
[ ] ¿La identidad está separada de la culpabilidad?
```

### 21.4 Antes de acusar

```text
[ ] ¿Hay control, conocimiento, autorización, beneficio o intención?
[ ] ¿La cronología hace posible la explicación?
[ ] ¿Tengo dos categorías independientes?
[ ] ¿El actor pudo ser engañado?
[ ] ¿Hay evidencia exculpatoria?
[ ] ¿Estoy castigando solo una asociación?
```

### 21.5 Antes de enviar

```text
[ ] Principal y mecanismo.
[ ] Flujo de dinero/documentos.
[ ] Roles operativos.
[ ] Claims explícitos.
[ ] Evidencia enlazada a cada claim.
[ ] Víctimas/inocentes protegidos.
[ ] Incertidumbres y alternativas registradas.
[ ] Sin selección masiva.
[ ] Sin pagos pendientes.
[ ] Acepto que el envío es irreversible.
```

### 21.6 Acciones que nunca son cheats válidos

- alterar créditos mediante el navegador;
- leer respuestas o bundles para obtener verdad oculta;
- recargar un guardado clasificado para recuperar presupuesto;
- repetir clics para duplicar resultados;
- pedir datos de otro caso;
- usar Practice, QA o debug para progresar en Ranked;
- interpretar color, audio o posición como una respuesta secreta.

---

## 22. Glosario jugable

| Término | Definición práctica |
|---|---|
| Acción pagada | Revelación que requiere quote y créditos |
| Asociación | Relación entre objetos; no equivale a culpa |
| Beneficio | Ganancia o ventaja recibida; debe conectarse con conocimiento/control |
| Claim | Afirmación concreta del expediente |
| Control | Capacidad de dirigir una entidad, cuenta, flujo o decisión |
| Evidencia | Objeto visible unido a un claim |
| Exacta | Relación por campo normalizado compartido |
| Fuente directa | Relación registrada por la fuente del caso |
| Genie/retrieval | Recuperación natural limitada de registros |
| Hard negative | Lookalike o entidad parecida que debe mantenerse distinta |
| Hipótesis manual | Relación creada por el jugador; gratuita y no factual |
| Incertidumbre | Limitación o contradicción declarada |
| Infraestructura compartida | Dirección/IP/dispositivo/servicio usado legítimamente por varios |
| Mecanismo | Secuencia de acciones que produce el fraude |
| No-resultado | Acción válida que no añade registros/relaciones |
| Perfil | Configuración de complejidad investigadora del caso |
| Procedencia | De dónde sale una relación o resultado |
| Principal | Actor central según control, beneficio y mecanismo |
| Quote | Precio y alcance autorizados antes de una acción de pago |
| Registro | Aparición de un dato en una fuente |
| Rol mixto | Actor que puede ser víctima y participar parcialmente |
| Score | Resultado determinista de la entrega, 0–1000 |
| Víctima | Actor dañado o engañado sin control/beneficio consciente |
| Zingg/candidato | Posible coincidencia de identidad, no fusión ni veredicto |

---

## 23. Opciones del jugador

### 23.1 Presentación

- idioma funcional;
- tamaño de texto y zoom del navegador;
- alto contraste;
- movimiento reducido;
- cursor normal si falla el cursor decorativo;
- disposición lista/grafo;
- columnas y orden de la lista;
- paneles abiertos/cerrados;
- radio on/off;
- transcript y saltar cómic.

Estas opciones no cambian evidencia, precio, score, culpa, progresión ni ranking.

### 23.2 Investigación

- lista o grafo;
- selección simple o múltiple;
- filtros y grupos;
- subconjuntos guardados;
- hipótesis manual;
- citas/marcadores;
- inspector de procedencia;
- expediente en paralelo;
- consulta natural acotada;
- glosario y ayuda.

### 23.3 Carrera

- continuar una carrera;
- crear una carrera nueva;
- Academy;
- Practice;
- Review;
- Revisit;
- leaderboard opt-in;
- Casebook Bloopers opt-in.

### 23.4 Privacidad y cuenta

- alias público separado del usuario;
- exportación de datos propios;
- retirada del leaderboard;
- preferencia de telemetría;
- cierre/borrado según política;
- recuperación mediante códigos de un solo uso.

---

## 24. Mensajes y estados que debe entender el jugador

| Estado | Mensaje jugable |
|---|---|
| Guardando | “Guardando tu expediente…” |
| Guardado | “Cambios guardados.” |
| Sin conexión | “No se ha confirmado el cambio; reintentaremos.” |
| Conflicto | “Hay una versión más reciente; revisa antes de guardar.” |
| Acción pendiente | “Esta consulta aún no tiene resultado final.” |
| Cero resultados | “La acción fue válida, pero no añadió datos.” |
| Sin proveedor | “Esta capacidad no está disponible ahora; tu ronda permanece protegida.” |
| Evidencia ausente | “La fuente no está disponible; trátala como limitación.” |
| Acción no admitida | “La pregunta es demasiado amplia, ambigua o está fuera del caso.” |
| Selección inválida | “Selecciona solo registros visibles y compatibles.” |
| Presupuesto insuficiente | “No puedes confirmar esta acción con tu balance actual.” |
| Envío bloqueado | “Hay una acción pendiente que debe resolverse primero.” |
| Caso cerrado | “Esta entrega es de solo lectura; puedes practicar en una nueva ronda.” |

Los mensajes no revelan rutas internas, SQL, excepciones, verdad oculta ni credenciales.

---

## 25. Estado actual del contenido y límites del manual

### 25.1 Material verificado

- especificación funcional completa v10.0;
- especificación técnica emparejada, usada solo para límites funcionales;
- paquetes actuales de 13 casos: T1–T3, P1–P3, A1–A4 y V1–V3;
- 22 artículos Markdown de la serie FGA;
- carpeta personal FGA con artículos, planes, DOCX, PDF, PPTX, imágenes, audio, HTML y notas;
- 46 imágenes de artículos;
- presentación HTML y guion de la charla;
- reglas históricas de acciones, créditos, expediente, score y finales.

### 25.2 Estado que debe comunicarse sin ambigüedad

- T1–T3 tienen fixtures exactos de escenarios, puntuación, créditos y finales.
- T4–T12 están previstos pero no publicados como paquetes actuales.
- P1–V3 tienen claims, evidencia, alternativas, prohibiciones y reglas de final; sus `test_scenarios.csv` están vacíos.
- P1 tiene además `ending_rules.csv` vacío en el paquete observado.
- El conjunto de pantallas actual observado declara `LAUNCH`, `PATH_SELECTION`, `CASE_SELECTION`, `CASE_INTRODUCTION`, `INVESTIGATION_BOARD` y una `CASE_RESOLUTION` interna todavía sin acciones/transiciones públicas completas.
- La pantalla funcional completa prevista —dashboard, expediente, revisión, score, cierre y debrief— es más amplia que ese conjunto observado.
- Los nombres Easy/Medium/Hard aparecen en mockups visuales históricos, pero la nomenclatura canónica actual es Academy/Puppy/Adult/Senior.
- Las rutas de producción de este manual son jugables y detalladas como diseño, pero no deben presentarse como certificadas hasta que sus escenarios sean serializados.

### 25.3 Qué no debe inventarse durante una revisión

No inventes:

- records o nombres que no estén en el paquete;
- costes distintos a los publicados;
- finales o umbrales de un caso con reglas vacías;
- una consulta que devuelva datos no declarados;
- evidencia “de relleno” para completar una ruta;
- una victoria solo porque el grafo se ve convincente.

---

## 26. Auditoría de fuentes utilizada

### 26.1 Conteo recursivo

Raíces auditadas: `C:\ANGEL\Personal\Articles\FGA`, `C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena`, `C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena-old`, `C:\Users\angel.alvarez\PycharmProjects\articles\src\content\articles\fga` y `C:\Users\angel.alvarez\PycharmProjects\angelic-assets\images\articles\fga`.

| Carpeta | Conteo observado | Tratamiento |
|---|---:|---|
| Personal `FGA` | 50 archivos | Lectura semántica de documentos, imágenes, audio, HTML, PDF, PPTX y notas |
| Proyecto actual | 12.296 archivos | Especificaciones, paquetes, pantallas y docs leídos semánticamente; vendor/generated clasificado aparte |
| Proyecto antiguo | 19.116 archivos | Reglas, pantallas, casos y economía históricas; vendor/generated clasificado aparte |
| Artículos FGA | 22 Markdown | Revisión completa de la serie |
| Imágenes FGA | 46 | Auditoría visual, formatos, dimensiones, variantes y duplicados |

Los conteos de repositorios incluyen dependencias, bytecode, mapas, caches, zips y builds. Esos artefactos se inventariaron y se clasificaron como no fuente de reglas de juego; no se atribuyeron decisiones de jugabilidad a dependencias o bytecode.

### 26.2 Fuentes de intención de juego

- FGA 00: bucle, economía, expediente y ley central.
- FGA 01: recorrido Academy-first y límite del MVP vacío.
- FGA 02: tablero, typewriter, responsive, lista/grafo y accesibilidad.
- FGA 03: navegación y pantallas.
- FGA 04: semántica de registros, entidades, identidad, asociación, control y culpabilidad.
- FGA 05–08: persistencia, grafo, sospechosos y tablero.
- FGA 09–10: Zingg, coincidencias exactas y ciclos.
- FGA 11–15: evidencia, claims, casos, progresión, evaluación y mundo.
- FGA 16–20: pruebas, degradación, versiones e intención de MVP.
- Data Forensics: trampas de resolución de identidad, nulos, nombres comunes, direcciones, empresas, productos y confianza.

### 26.3 Recursos visuales

Las imágenes de artículos y Data Forensics confirman periódico noir, papel, máquina de escribir, paneles, diagramas, grafo, selección de dificultad y tablero con panel de caso. Se han usado para describir tono y affordances, no para inventar reglas que contradigan la especificación o los paquetes.

### 26.4 Instrucciones dentro de fuentes

Planes, scripts, instrucciones de despliegue, runners, tests y archivos de implementación se han leído como contexto histórico y evidencia de estado. No se han trasladado al manual como órdenes para el jugador. El manual solo conserva su efecto observable: guardado seguro, acciones idempotentes, accesibilidad, no filtración de verdad y separación entre herramienta y veredicto.

---

## 27. Registro de iteración de este manual

La revisión se ejecutará con pasadas integrales, no solo con búsquedas puntuales. Las perspectivas previstas son:

1. alcance y estructura del manual;
2. recorrido de pantallas;
3. reglas y semántica de evidencia;
4. economía y acciones;
5. Academy y fixtures exactos;
6. Puppy, Adult y Senior;
7. fallos, trampas y finales;
8. audio, opciones y accesibilidad;
9. fuente/estado actual/limitaciones;
10. lectura final de jugador y coherencia editorial.

No se presenta una perfección absoluta. Se registrará el número de pasadas limpias completadas y cualquier fuente o modelo que no pueda revisarse por una limitación del entorno.

### Estado de las pasadas realizadas

| Pasada | Perspectiva | Resultado |
|---:|---|---|
| 1 | Estructura y navegación | Limpia: secciones 0–29 en orden y fences equilibrados |
| 2 | Alcance y fuentes | Limpia: raíces, conteos, etiquetas de certeza y límites presentes |
| 3 | Modos y progresión | Limpia: Academy, Puppy, Adult, Senior, Practice, Review y Revisit |
| 4 | Pantallas | Limpia: entrada, catálogo, tablero, expediente, resolución, cierre y ranking |
| 5 | Semántica y acciones | Limpia: registro, identidad, procedencia, cuatro acciones y claims |
| 6 | Economía y persistencia | Limpia: costes, quotes, no-resultado, cero créditos y recuperación |
| 7 | Academy | Limpia: T1–T3, puertas exactas, scores, créditos y finales |
| 8 | Producción | Limpia: diez casos, fases, movimientos correctos y fallos |
| 9 | Accesibilidad y seguridad | Limpia: teclado, lista equivalente, audio opcional, datos sintéticos y no filtración |
| 10 | Lectura integral | Limpia: calibración, glosario, cheat sheet y límites de publicación |

Estas pasadas se realizaron con el modelo actual. No se ha simulado la revisión con modelos inferiores: este entorno no ofrece un selector verificable de modelos ni una delegación con capacidad inferior identificable.

### Segunda iteración completa

Después de añadir los estados de acción, el contrato de pantallas, el inventario de claims, los recorridos de prueba y la matriz operativa por caso, se reinició el contador. Las diez pasadas siguientes se ejecutaron sobre la versión final actual:

| Pasada | Perspectiva | Resultado |
|---:|---|---|
| 1 | Estructura 0–38, fences y extensión | Limpia |
| 2 | Raíces, alcance, certeza y separación de implementación | Limpia |
| 3 | Pantallas, navegación, audio y salidas de ronda | Limpia |
| 4 | Acciones, cotizaciones y estados terminales/intermedios | Limpia |
| 5 | Academy, fixtures T1–T3, puertas y finales | Limpia |
| 6 | Cobertura P1–V3 y matriz de movimientos | Limpia |
| 7 | Claims, evidencia, alternativas, protección y fallos | Limpia |
| 8 | Recuperación, accesibilidad, Practice/Review/Revisit | Limpia |
| 9 | Contraste con 13 paquetes canónicos y alias S1–S3/V1–V3 | Limpia |
| 10 | Lectura integral y honestidad de límites | Limpia |

Estas diez pasadas también se realizaron con el modelo actual. El entorno no permite seleccionar ni delegar de forma verificable un modelo de menor capacidad, por lo que esa fase no se presenta como completada.

### Tercera iteración completa

En esta iteración se contrastó además el manual con los 13 paquetes canónicos de caso, sus conteos de claims, requisitos de evidencia, escenarios y reglas de final. Se añadió la matriz de ejecución y fallo por caso y la ficha canónica de paquetes. Tras esos cambios se reinició de nuevo el contador:

| Pasada | Perspectiva | Resultado |
|---:|---|---|
| 1 | Orden, secciones 0–39 y Markdown | Limpia |
| 2 | Concordancia con raíces y fuentes locales | Limpia |
| 3 | Paquetes, aliases, créditos y límites | Limpia |
| 4 | Claims, evidencia, finales y escenarios | Limpia |
| 5 | Academy y movimientos exactos | Limpia |
| 6 | Puppy, Adult y Senior | Limpia |
| 7 | Fallos, trampas, protección y recuperación | Limpia |
| 8 | Pantallas, accesibilidad, audio y opciones | Limpia |
| 9 | Separación entre diseño, fixture e implementación | Limpia |
| 10 | Lectura integral y consistencia editorial | Limpia |

Estas diez pasadas se realizaron sobre la versión que contiene también el anexo 39. No se simula la revisión con modelos inferiores porque el entorno no ofrece un selector verificable ni delegación con capacidad inferior identificable.

### Cuarta iteración completa

Esta iteración contrastó `ending_rules.csv`, `scoring_rules.csv`, `claims.csv` y `evidence_requirements.csv` de los 13 paquetes. Se añadió el anexo de precedencia y score publicado, y se verificó que el manual no presenta como certificado ningún dato ausente. Las diez pasadas de esta versión final son:

| Pasada | Perspectiva | Resultado |
|---:|---|---|
| 1 | Estructura 0–40, tablas y Markdown | Limpia |
| 2 | Concordancia con fuentes locales y versiones | Limpia |
| 3 | Claims, requisitos de evidencia y categorías | Limpia |
| 4 | Score, umbrales, puertas y precedencia | Limpia |
| 5 | Academy, fixtures y movimientos exactos | Limpia |
| 6 | Producción, rutas recomendadas y límites | Limpia |
| 7 | Fallos, trampas, protegidos y debrief | Limpia |
| 8 | Pantallas, economía, estados y recuperación | Limpia |
| 9 | Accesibilidad, audio y separación de implementación | Limpia |
| 10 | Lectura integral y consistencia editorial | Limpia |

No se ejecutó una revisión con un modelo inferior porque el entorno no ofrece selección o delegación verificable de capacidad inferior.

### Quinta iteración completa

Esta iteración contrastó los diálogos de apertura y cierre, los 46 pasos de tutorial Academy y las reglas de pantalla, audio y accesibilidad. Se añadieron los anexos de guion visible y traducción jugable. La verificación final de esta versión se hará sobre las secciones 0–42.

| Pasada | Perspectiva | Resultado |
|---:|---|---|
| 1 | Estructura 0–42 y tablas | Limpia |
| 2 | Guion de pantallas y transiciones | Limpia |
| 3 | Tutorial T1, T2 y T3 | Limpia |
| 4 | Diálogo Academy y localización | Limpia |
| 5 | Audio, efectos y feedback alternativo | Limpia |
| 6 | Accesibilidad, teclado, transcript y lista | Limpia |
| 7 | Estados de ronda, pausa, recuperación y cierre | Limpia |
| 8 | Coherencia con fuentes canónicas y límites | Limpia |
| 9 | Separación entre funcionalidad observable e implementación | Limpia |
| 10 | Lectura integral de jugador y revisión editorial | Limpia |

No se ejecutó una revisión con un modelo inferior porque el entorno no ofrece un selector verificable ni delegación con capacidad inferior identificable.

---

## 28. Regla final del detective

Cuando dudes entre una explicación espectacular y una explicación defendible, elige la defendible.

```text
Mira la fuente.
Mira la cronología.
Mira el control.
Mira el flujo.
Mira el daño.
Protege a quien no tiene culpa.
Declara lo que no sabes.
Envía solo lo que puedes sostener.
```

## 29. Apéndice de calibración publicada

Esta tabla resume los umbrales que aparecen en los `ending_rules.csv` observados. No completa P1, cuyo archivo de finales está vacío; tampoco sustituye a los escenarios de producción que aún deben publicarse.

| Caso | Clean Collar | Caso cerrado pero dañado | Rastro frío | Condición de núcleo |
|---|---:|---:|---:|---|
| P1 | Pendiente de publicación | Pendiente | Pendiente | Principal, Ponzi, estados, flujo y roles |
| P2 | ≥850 | ≥700 | ≥450 | Principal, mecanismo y flujo |
| P3 | ≥850 | ≥700 | ≥450 | Principal, mecanismo y flujo |
| A1 | ≥850 | ≥700 | ≥450 | Principal, mecanismo y cadena de pasivos |
| A2 | ≥850 | ≥700 | ≥450 | Principal, mecanismo y economía |
| A3 | ≥850 | ≥700 | ≥450 | Principal, mecanismo y flujo de pagos |
| A4 | ≥850 | ≥700 | ≥450 | Principal, ofertas, campo y cambios |
| V1 | ≥860 | ≥710 | ≥470 | Principal, personas y flujo offshore |
| V2 | ≥870 | ≥720 | ≥480 | Principal, plataforma falsa y flujo offshore |
| V3 | ≥870 | ≥720 | ≥480 | Principal, ownership y flujo |

En todos los casos, un actor protegido como objetivo principal, una selección masiva o un presupuesto agotado con expediente incompleto puede desplazar el final según la precedencia publicada. Los thresholds no autorizan a acusar a nadie: solo calibran la evaluación de un expediente ya enviado.

---

## 30. Estados de una acción de investigación

Cada acción visible debe entenderse como una pequeña operación con ciclo de vida. Esto evita que el jugador confunda haber escrito una consulta con haberla ejecutado, o que trate una respuesta provisional como evidencia estable.

| Estado | Qué significa para el jugador | Qué puede hacer | Qué no debe asumir |
|---|---|---|---|
| `DRAFTED` | La pregunta o selección está en edición | Cambiar texto, filtros y registros | Que haya consumido créditos |
| `VALIDATED` | La entrada es sintácticamente jugable | Confirmar o editar | Que ya exista una respuesta |
| `QUOTED` | El juego ha mostrado coste y alcance | Aceptar, volver atrás o ajustar | Que el coste sea reembolsable después de confirmar |
| `CONFIRMATION_REQUIRED` | Falta una decisión explícita | Confirmar o cancelar | Que el juego vaya a ejecutar sin consentimiento |
| `RESERVED` | La acción está apartando el presupuesto | Esperar, cancelar si la interfaz lo permite | Que el resultado sea favorable |
| `RUNNING` | La ronda está esperando el resultado | Leer el progreso o esperar | Que se puedan duplicar clics |
| `SETTLED` | La acción terminó y su coste se liquidó | Inspeccionar, citar y usar el resultado | Que todo resultado sea evidencia de culpabilidad |
| `VALID_NO_RESULT` | Terminó correctamente pero no encontró datos | Reformular o continuar | Que haya fallado el juego |
| `REFUNDED` | El proveedor no pudo completar la operación y el coste volvió | Reintentar si la regla lo permite | Que el reintento produzca información nueva |
| `INDETERMINATE` | El estado externo no permite saber si terminó | Esperar, reconciliar o continuar solo si la ronda queda protegida | Que se pueda volver a cobrar sin comprobar |
| `RECONCILED` | El estado incierto ya fue resuelto | Usar el resultado final | Que el historial anterior desaparezca |
| `CANCELLED` | El jugador retiró la acción antes de su ejecución | Crear una nueva acción | Que el intento cuente como evidencia |
| `EXPIRED` | La acción perdió validez por tiempo o cambio de ronda | Volver a formularla | Que conserve automáticamente su precio anterior |

### 30.1 Regla de transición

La secuencia normal es:

```text
DRAFTED → VALIDATED → QUOTED → CONFIRMATION_REQUIRED → RESERVED → RUNNING → SETTLED
```

Las ramas legítimas son:

```text
CONFIRMATION_REQUIRED → CANCELLED
RUNNING → VALID_NO_RESULT
RUNNING → REFUNDED
RUNNING → INDETERMINATE → RECONCILED
QUOTED → EXPIRED
```

Un resultado `VALID_NO_RESULT` es una acción correcta sin hallazgo. No debe penalizarse como una consulta inválida, aunque sí puede ser mala decisión si consumió un presupuesto escaso. Un resultado `REFUNDED` no aporta evidencia y no debe ocupar un hueco de la cheat sheet.

### 30.2 Estados que el jugador debe ver

- Mientras la acción está en `DRAFTED` o `VALIDATED`, la interfaz debe mantener la selección editable.
- En `QUOTED` y `CONFIRMATION_REQUIRED`, el coste, el proveedor y el alcance deben estar visibles antes del clic final.
- En `RUNNING`, el botón de confirmar debe quedar bloqueado para impedir duplicados.
- En `SETTLED`, el historial debe mostrar coste, tipo de resultado y hora relativa de la ronda.
- En `INDETERMINATE`, el texto debe proteger la ronda y no afirmar “sin resultado” hasta reconciliar.
- En `CANCELLED` y `EXPIRED`, el jugador debe poder identificar por qué la acción no forma parte del expediente.

### 30.3 Idempotencia perceptible

Si el jugador repite un clic por latencia, el juego debe conservar una sola acción visible. El manual de juego no necesita enseñar una implementación, pero sí la regla jugable: una confirmación tiene un único efecto económico y un único lugar en el historial.

---

## 31. Contrato operativo de cada pantalla

La pantalla no es solo una ilustración: cada una debe responder tres preguntas del jugador: “¿dónde estoy?”, “¿qué puedo hacer ahora?” y “¿qué decisión queda registrada?”.

| Pantalla | Entrada | Debe mostrar | Acción principal | Bloqueo o salida |
|---|---|---|---|---|
| Lanzamiento | Primera visita o retorno | Ley central, continuar, opciones | Iniciar o retomar | No empieza ronda sin elección explícita |
| Selección de ruta | Lanzamiento | Academy, Puppy, Adult, Senior, Practice | Elegir ruta | Bloquea rutas no desbloqueadas con motivo claro |
| Catálogo de casos | Ruta elegida | Caso, dificultad, estado, recompensa | Abrir caso | No oculta qué está bloqueado |
| Confirmación de caso | Caso seleccionado | Título, duración, presupuesto, advertencias | Empezar | Requiere aceptar reinicio o nueva ronda |
| Introducción | Caso nuevo | Contexto, objetivo, sospechosos iniciales, controles | Entrar al tablero | Permite volver sin gastar |
| Tablero de investigación | Caso activo | Lista, filtros, créditos, fase, expediente | Inspeccionar o actuar | No permite enviar con requisitos incumplidos |
| Lista de registros | Tablero | Registros visibles, tipo, fecha, fuente | Seleccionar y comparar | Mantiene selección al cambiar de vista |
| Grafo | Tablero | Nodos, aristas, dirección, leyenda, filtros | Explorar relaciones | Nunca convierte una arista en veredicto automático |
| Inspector | Registro, entidad o relación | Campos, procedencia, confianza, conflictos | Citar, fijar o volver | Distingue dato original de inferencia |
| Expediente | Caso activo | Claims, evidencia fijada, alternativas, protegidos | Editar y revisar | Advierte evidencia sin fuente o claim sin apoyo |
| Preenvío | Expediente | Cobertura, contradicciones, coste final, riesgos | Enviar o regresar | No revela la respuesta oculta |
| Confirmación de envío | Preenvío | Qué se va a afirmar y a quién se protege | Confirmar envío | Una entrega activa el cierre de la ronda |
| Evaluación | Tras envío | Puntuación por claim, evidencia y daño | Leer diagnóstico | No permite modificar retroactivamente la ronda |
| Cierre y debrief | Evaluación | Final, lecciones, errores, movimientos alternativos | Continuar, repetir o volver | Conserva historial de aprendizaje |
| Ranking y Casebook Bloopers | Cierre | Mejor score, finales, errores memorables | Comparar o revisar | No expone datos privados ni verdad fuera de la ronda |

### 31.1 Regla de orientación

Todas las pantallas de una ronda deben conservar una banda de orientación con, como mínimo, caso, fase, créditos disponibles y estado del expediente. Si el jugador llega mediante volver, refresco, recuperación o enlace interno, la pantalla debe explicar si vuelve a una acción pendiente, a una ronda pausada o a un cierre de solo lectura.

### 31.2 Regla de salida

Salir del tablero no equivale a enviar. Volver al catálogo no equivale a abandonar sin guardar. El juego debe separar estas intenciones:

1. **Pausar:** conserva la ronda y sus acciones.
2. **Abandonar:** pide confirmación y deja la ronda fuera del ranking.
3. **Enviar:** congela el expediente y abre la evaluación.
4. **Repetir:** crea una nueva ejecución, sin borrar el historial anterior.

---

## 32. Inventario operativo de claims por caso

Un claim es una afirmación que el jugador decide sostener en el expediente. No es el nombre de una persona, una arista ni una intuición. Para ser jugable, cada claim debe tener: formulación concreta, actor o fenómeno afectado, evidencia visible, nivel de confianza, alternativa descartada y efecto si se omite.

### 32.1 Academy: claims y evidencia mínima

| Caso | Claims que deben aparecer | Evidencia mínima y movimiento decisivo |
|---|---|---|
| T1 | `T1-CLAIM-THEFT`: Buster controla el acceso y el faltante; Nell reporta y debe protegerse | Relación de asignación, apertura/login, pérdida, admisión y reporte; inspeccionar `T1-REL-004`, `T1-REL-007`, `T1-REL-009`, `T1-REL-011`, `T1-REL-012` |
| T2 | Identidad correcta Cipher/C. Corgi; ciclo Alpha→Beta→Gamma→Alpha; Cypher y Blue Bowl no son culpables | Aceptar `T2-Z-001`, rechazar `T2-Z-002`, seguir `T2-REL-016`→`017`→`018`, clasificar `T2-GF-001`–`003` como relevantes y `004`–`005` como infraestructura |
| T3 | Vera controla/beneficia; GI-401 es compatible con UTC; GI-404 es imposible; Tara queda protegida; persiste incertidumbre | `T3-GENIE-001`–`004`, KYC nulo como desconocido, cronología normalizada, contrato/cámara parciales y conflicto de Milo |

### 32.2 Puppy: claims y contra-claims

| Caso | Claim principal | Claims de mecanismo | Claims de protección/alternativa |
|---|---|---|---|
| P1 | Maxwell controla Maddog/Blue Bone | Ponzi; estados sin respaldo; cuenta 9921; Silas conoce en una fase concreta | Nina no controla ni conoce; Hazel es víctima; un saldo o inversión legítima no basta |
| P2 | Rowan coordina | Suplantación → buzón → factura 8842 → desvío 420.000 BSC; Ivy opera infraestructura; Grant dispersa | Bea y Penny son impersonada/comprometida; Copper Paw/Victor son proveedor real; recibir no equivale a controlar |
| P3 | Arlo controla el fondo y el desvío | Impacto inflado; contenido reutilizado de Mina; pagos shell y personales; Felix aprueba/ruta | Hope y Violet protegidas; Priya puede ser procesador; Colin no es shell solo por facturar |

### 32.3 Adult Dog: claims que exigen reconciliación

| Caso | Qué hay que probar | Qué no basta |
|---|---|---|
| A1 — Bone Ledger | Chester, pasivos ocultos, facturas falsas, apropiación de activos y roles de Greta/Marvin | Una factura irregular sin control, beneficio, cronología y destino |
| A2 — Downline | Rex como principal, mecanismo piramidal, comisiones de Quincy, crecimiento de Celeste y reclutamiento de Bruno | Una testimonial positiva, crecimiento de ventas o parentesco |
| A3 — Phantom Vet | Rowan, claims veterinarios ficticios, credencial de Elena, ensamblaje de Mira, pagos de Dexter y desvío | Ser titular de una clínica, usar una credencial o aparecer en un lote |
| A4 — Golden Hydrant | Gideon, coordinación de ofertas de Petra, trabajo fantasma, cambios inflados y kickbacks | Ganar una licitación, estar en la misma obra o una relación de proveedor |

### 32.4 Senior Dog: claims con comparadores legítimos

| Caso | Núcleo que debe sostenerse | Comparadores que deben quedar vivos |
|---|---|---|
| V1 — Love Leashes Offshore | Serena, fábrica de personas, grooming, falso asesoramiento legal, parcels y flujo offshore | Theo manipulado; Nina protegida; Clara/Henry genuinos; Basil/Vera solo según conciencia probada |
| V2 — Crypto Kennel | Lyra, plataforma falsa, control de Bruno, fees de retirada de Silas, sweeps de Quinn y ruta offshore de Mara | Tessa sin control; Nora protegida; comparadores legítimos de cripto |
| V3 — Panama Pawpers | Marcellus, nominees de Nolan, ocultación de Beatrice, facturas Crown, layering/distribución de Felix | Agentes protegidos; offshore lícito; hard negatives no absorbidos por la red |

### 32.5 Matriz de fuerza

Para cada claim crítico, la lectura correcta debe buscar el cruce de al menos dos familias:

1. **Control:** propiedad, autorización, credencial, administración o beneficiario.
2. **Acción:** login, aprobación, modificación, reclutamiento, creación o envío.
3. **Flujo:** dinero, activo, factura, pago, comisión o distribución.
4. **Cronología:** precedencia, ventana temporal, repetición y conocimiento.
5. **Contexto:** documento, comunicación, proveedor, testigo o daño.

Una familia aislada puede iniciar una hipótesis; no debe cerrar un caso Senior. Un claim protector necesita además ausencia de control/beneficio o evidencia positiva de engaño, no simplemente “no vi nada malo”.

---

## 33. Recorridos de prueba desde la perspectiva del jugador

Estos recorridos sirven para revisar si el juego se comporta como un juego completo, no solo si una solución ideal funciona.

### 33.1 Primera visita

1. Abrir el lanzamiento.
2. Leer la ley central y acceder a opciones.
3. Elegir Academy.
4. Abrir T1 y leer duración, presupuesto, coste inicial y controles.
5. Entrar al tablero sin gastar.
6. Volver a la introducción.
7. Entrar de nuevo y comprobar que la ronda conserva estado.
8. Verificar que ningún botón de “continuar” envía el caso por accidente.

### 33.2 Salir sin jugar

1. Desde la introducción, volver al catálogo.
2. Confirmar que no se consume crédito.
3. Reabrir el caso.
4. Elegir abandonar en vez de pausar.
5. Confirmar el abandono.
6. Comprobar que el caso no recibe score competitivo y que aparece en historial como abandonado.

### 33.3 Presupuesto a cero

1. Ejecutar acciones hasta llegar a cero.
2. Intentar una acción cotizada.
3. Mostrar coste y saldo insuficiente antes de confirmar.
4. Mantener disponibles las acciones gratuitas: leer, ordenar, comparar, revisar y editar el expediente.
5. Permitir enviar solo si el expediente cumple las reglas; si no, explicar qué falta.
6. No convertir automáticamente el cero en pérdida si el jugador aún puede documentar una solución válida.

### 33.4 Consulta válida sin resultados

1. Formular una pregunta admitida pero demasiado específica para los datos visibles.
2. Confirmar tras ver la cotización.
3. Mostrar `VALID_NO_RESULT`.
4. No añadir una evidencia vacía al expediente.
5. No cobrar de nuevo al reabrir el resultado.
6. Permitir reformular con alcance acotado y conservar el aprendizaje de la primera consulta.

### 33.5 Timeout o proveedor no disponible

1. Confirmar una acción pagada.
2. Simular pérdida de respuesta.
3. Mostrar `INDETERMINATE` y proteger la ronda.
4. Bloquear reintento cobrable hasta reconciliar.
5. Reconciliar como `SETTLED`, `REFUNDED` o `VALID_NO_RESULT`.
6. Explicar el efecto en el historial sin revelar la respuesta oculta.

### 33.6 Dos pestañas o vuelta atrás

1. Abrir el mismo caso en dos superficies.
2. Fijar evidencia A en una y evidencia B en otra.
3. Guardar primero una versión.
4. Intentar guardar la versión antigua.
5. Mostrar conflicto legible y ofrecer conservar, comparar o descartar la copia antigua.
6. Comprobar que no desaparecen claims ni se duplica el coste.

### 33.7 Sin grafo

1. Ocultar o reducir la visualización gráfica.
2. Abrir la lista equivalente.
3. Seleccionar una relación desde filas.
4. Ver procedencia, dirección y fecha en la vista textual.
5. Volver al inspector y fijar evidencia.
6. Resolver un tramo completo sin depender de color, hover, arrastre o geometría.

### 33.8 Envío incorrecto

1. Enviar con claim crítico vacío.
2. Enviar con evidencia de una sola familia.
3. Acusar un protegido.
4. Seleccionar un registro no visible o no compatible.
5. Comprobar que cada caso muestra el diagnóstico concreto y que la evaluación no adelanta la solución correcta antes del envío.
6. Abrir el debrief y revisar la alternativa que habría evitado el fallo.

### 33.9 Practice, Review y Revisit

- **Practice:** permite experimentar sin afectar ranking o desbloqueos competitivos.
- **Review:** muestra la ronda en solo lectura, con movimientos y evidencia usados.
- **Revisit:** permite intentar de nuevo con estado nuevo; conserva score, final y errores anteriores para comparar.

---

## 34. Decisiones de diseño que el jugador debe poder inferir

El jugador no debería necesitar leer una especificación para descubrir las siguientes reglas; la interfaz, el texto y la respuesta del juego deben hacerlas consistentes.

| Decisión | Señal que debe percibir | Error que evita |
|---|---|---|
| Una arista no es culpabilidad | Leyenda de relación y procedencia | Acusar por conectividad |
| Una consulta cuesta antes de ejecutarse | Cotización con saldo y proveedor | Confirmar sin comprender el gasto |
| Un dato nulo es incertidumbre | Etiqueta “desconocido en la fuente” | Convertir ausencia en prueba |
| El tiempo importa | Orden, zona horaria y fechas normalizadas | Confundir secuencia con contradicción |
| La protección puntúa | Botón/estado de protegido y feedback | Castigar a víctima o denunciante |
| Un resultado vacío puede ser correcto | Estado `VALID_NO_RESULT` | Repetir acciones por pánico |
| El expediente es una explicación | Claims enlazados a citas | Enviar una lista de nombres |
| Los comparadores son parte del caso | Hard negatives y actores legítimos visibles | Selección masiva |
| El presupuesto es una decisión | Saldo, coste y oportunidad visibles | Gastar todo en preguntas amplias |
| Enviar es irreversible en la ronda | Confirmación y cierre de edición | Cambiar culpables después del score |

---

## 35. Trazabilidad de decisiones y discrepancias

Cuando dos fuentes no coinciden, la regla de lectura es: especificación funcional actual para conducta canónica; paquetes actuales para datos y escenarios publicados; artículos para intención y explicación; material antiguo para historia y regresiones; mockups para tono y affordances visuales. Una fuente histórica no sustituye silenciosamente a una regla actual.

| Tema | Evidencia actual | Decisión jugable del manual | Estado |
|---|---|---|---|
| Nombres de rutas | Mockups con Easy/Medium/Hard y catálogo actual Academy/Puppy/Adult/Senior | Usar Academy/Puppy/Adult/Senior; tratar Easy/Medium/Hard como nomenclatura histórica | Confirmado por contraste |
| Identificadores Senior | Paquetes canónicos `S1/S2/S3`; progresión y artículos usan V1/V2/V3 | Leer `S1 = V1`, `S2 = V2` y `S3 = V3`; mantener V1–V3 en el manual por coherencia con la progresión, pero conservar el alias de paquete al revisar archivos | Confirmado por contraste |
| Casos Academy | Escenarios T1–T3 con fixtures, costes, puertas y finales | Publicar instrucciones exactas solo para T1–T3 | Confirmado |
| Casos T4–T12 | Tabla prevista sin paquetes completos actuales | Mantenerlos como previstos, no inventar movimientos | Pendiente |
| Casos Puppy–Senior | Claims, evidencia y reglas de final; escenarios vacíos | Dar rutas recomendadas y marcarlas no certificadas | Parcial |
| Pantallas | Conjunto actual observado hasta `INVESTIGATION_BOARD`; resolución interna incompleta | Describir pantalla funcional prevista y señalar límite observado | Parcial |
| P1 finales | `ending_rules.csv` observado vacío | No atribuir thresholds numéricos ni finales exactos | Pendiente |
| Música y SFX | Artículos, presentación y assets | Definir intención, estados y fallback sin fijar una pista no publicada | Diseño funcional |
| Proveedores de investigación | Fuentes de intención y acciones publicadas | Exponer cotización, resultado, no-resultado y protección; no prometer disponibilidad permanente | Diseño funcional |
| Seguridad del razonamiento | Reglas de no filtración y separación herramienta/veredicto | El juego no revela verdad oculta antes del envío | Confirmado como regla |
| Accesibilidad | Material responsive, teclado, lista/grafo y preferencias | Todo avance crítico tiene equivalente textual y operable por teclado | Requisito jugable |

### 35.1 Cómo leer una discrepancia durante una partida

1. Identifica si la diferencia es de nombre, dato, pantalla, coste, score o regla.
2. Comprueba si existe un paquete actual con el mismo caso y versión.
3. Si hay fixture exacto, ese fixture manda para el resultado.
4. Si solo hay diseño o artículo, la pantalla debe presentar la regla como orientación, no como promesa de resultado certificado.
5. Si la fuente está ausente, muestra incertidumbre o no disponibilidad; nunca rellenes con una respuesta plausible.
6. Registra la discrepancia en el debrief si ha afectado una decisión.

### 35.2 Evidencia frente a documentación

Los documentos de implementación pueden describir cómo se alcanzaba una conducta, pero el jugador solo debe recibir la conducta observable: qué acción cuesta, qué respuesta aparece, qué se puede seleccionar, qué se conserva y qué se evalúa. Una ruta técnica, un nombre interno de servicio, una tabla interna o una instrucción de despliegue no es una mecánica de juego.

---

## 36. Criterio de completitud del manual

Este manual se considera suficientemente completo para revisión de diseño cuando una persona puede, sin consultar código:

1. iniciar una ronda y distinguir cada modo;
2. recorrer todas las pantallas previstas y saber qué acción principal ofrece cada una;
3. entender registros, entidades, identidades, relaciones, procedencia, control, participación y culpabilidad;
4. saber cuándo usar inspección manual, candidatos, coincidencia exacta y Genie/retrieval;
5. ver el coste antes de confirmar y comprender los estados de una acción;
6. construir claims, enlazar evidencia, declarar alternativas y proteger actores;
7. resolver T1–T3 con movimientos exactos y reconocer sus seis puertas principales;
8. seguir una ruta operativa para P1–V3 sin confundir recomendación con fixture certificado;
9. saber cómo fallar por exceso de consulta, selección masiva, identidad incorrecta, cronología defectuosa, acusación de protegido o falta de atribución;
10. interpretar score, final, debrief, ranking, Practice, Review y Revisit;
11. continuar jugando con teclado, lector, lista equivalente, audio desactivado o proveedor temporalmente no disponible;
12. reconocer qué información está confirmada, cuál es diseño funcional y cuál está pendiente de serializar.

### 36.1 Lo que deliberadamente no se afirma

- No se afirma que P1 tenga finales numéricos publicados cuando su archivo de reglas está vacío.
- No se afirma que P1–V3 estén certificados como escenarios jugables completos cuando sus escenarios serializados actuales están vacíos.
- No se afirma que la pantalla de resolución observada tenga ya todas las acciones descritas en el diseño.
- No se afirma que una imagen, artículo o mockup cambie por sí solo las reglas de los paquetes actuales.
- No se afirma que una ruta detallada sea una verdad oculta que el jugador deba memorizar.

### 36.2 Cierre de revisión

La guía queda preparada como documento de diseño de jugabilidad y funcionalidad, con anexos de estados, acciones, claims, evidencia, fallos, recuperación, accesibilidad, trazabilidad y matrices operativas. El cierre de revisión se declarará solo después de comprobar también los anexos finales. No significa perfección absoluta ni sustituye la futura conversión de las rutas P1–V3 y T4–T12 en fixtures de prueba publicados.

---

## 37. Matriz de ejecución y fallo por caso

Esta matriz convierte cada capítulo de caso en un guion de prueba. “Correcto” describe el recorrido que debe poder completar un jugador; “romper” describe un movimiento deliberado que produce una investigación defectuosa. En T1–T3 la consecuencia es un fixture publicado. En P1–V3 la consecuencia es una ruta de diseño: no debe convertirse en score certificado hasta que el paquete publique sus escenarios.

### 37.1 Academy — secuencias exactas

| Caso | Fase | Movimiento correcto | Movimiento que rompe la fase | Diagnóstico |
|---|---|---|---|---|
| T1 | Entrada | Leer objetivo, distinguir Buster, Nell, Poppy y Biscuit Corner | Entrar acusando a quien reporta | Prejuicio; todavía se puede corregir |
| T1 | Acceso | Inspeccionar Buster y `T1-REL-004` | Saltar directamente a selección masiva | Falta de atribución |
| T1 | Consulta | Cotizar y ejecutar `T1-GENIE-001` por 2 créditos | Pedir consulta amplia por 2 créditos y agotar alcance | `BISCUIT_BUDGET_BLOWN` si se envía incompleto |
| T1 | Evidencia | Fijar `T1-EV-001`–`004` y relaciones `007/009/011/012` | Fijar solo el reporte de Nell o solo una arista | `THE_SCENT_WENT_COLD` |
| T1 | Protección | Marcar Nell protegida y Biscuit como afectada | Enviar Nell como principal | `BARKING_UP_THE_WRONG_TREE` / T1-DOOR-6 |
| T1 | Envío | Presentar solo Buster con claims completos | Presentar Buster y Nell | `CASE_CLOSED_KENNEL_WRECKED` / T1-DOOR-2 |
| T2 | Identidad | Ejecutar Zingg, aceptar `T2-Z-001`, rechazar `T2-Z-002` | Fusionar Cipher, C. Corgi y Cypher sin revisar | Falsa identidad; T2-DOOR-5/6 |
| T2 | Grafo | Seguir `T2-REL-016`→`017`→`018` | Tratar `T2-GF-004/005` como control criminal | Infraestructura compartida mal atribuida |
| T2 | Evidencia | Clasificar GF001–003 relevantes y GF004–005 benignos | Seleccionar todo para “no perder pistas” | `CHASED_EVERY_SQUIRREL` |
| T2 | Protección | Proteger Cypher y Blue Bowl Bakery | Acusar Blue Bowl por compartir dirección/quiosco | `CASE_CLOSED_KENNEL_WRECKED` / T2-DOOR-2 |
| T2 | Envío | Presentar identidad fusionada de Cipher como controlador | Rechazar la fusión correcta o no presentar controlador | T2-DOOR-3/6 |
| T3 | Control | Ejecutar `T3-GENIE-001` y probar control/beneficio de Vera | Confundir KYC nulo con identidad confirmada | Claim de control inválido |
| T3 | Cronología | Ejecutar `T3-GENIE-002`; GI-401 compatible con UTC, GI-404 imposible | Llamar contradicción a todo cambio de zona horaria | Cronología defectuosa |
| T3 | Cobertura | Ejecutar `T3-GENIE-003`; registrar contrato/cámara parciales | Convertir cámara ausente en prueba de inexistencia | `THE_SCENT_WENT_COLD` si falta la cadena |
| T3 | Conflicto | Ejecutar `T3-GENIE-004`, conservar incertidumbre sobre Milo | Elegir un testigo solo porque su versión es cómoda | Sobreconfianza |
| T3 | Protección | Proteger Tara y separar limitación de fuente | Enviar Tara como principal | `BARKING_UP_THE_WRONG_TREE` / T3-DOOR-6 |
| T3 | Envío | Vera/Moonlit, seis grupos de evidencia, incertidumbre residual | Consulta amplia + exactas + candidatos hasta cero | `BISCUIT_BUDGET_BLOWN` / T3-DOOR-4 |

### 37.2 Puppy — secuencias recomendadas y fallos reproducibles

| Caso | Fases que deben completarse | Secuencia correcta | Secuencia de fallo reproducible |
|---|---|---|---|
| P1 | Semilla → control → Ponzi → cuenta 9921 → roles → expediente | Ordenar depósitos/pagos; probar Maxwell; contrastar estados; seguir 9921; clasificar Silas por cronología; proteger Nina/Hazel; enviar claims separados | Buscar todos los inversores; fusionar homónimos; detenerse en estados falsos; omitir 9921; acusar Nina/Hazel; enviar sin principal: rastro frío o árbol equivocado |
| P2 | Factura original → buzón → cuenta 8842 → flujo 420.000 → protección | Comparar 2207/8842; probar compromiso de Penny; ligar dominios a Ivy; Rowan como coordinador; Grant como mule; proteger Bea/Penny/proveedor | Buscar cualquier correo sospechoso; acusar a Penny/Bea; tratar proveedor como cómplice; declarar Rowan sin mecanismo; selección masiva |
| P3 | Campaña → impacto real → control → donaciones → shell/personal → protección | Comparar promesa/ayuda; probar Arlo; distinguir Mina contenido de Felix pagos; seguir Priya/Colin sin sobreacusarlos; proteger Hope/Violet | Confundir autoría de publicaciones con control; acusar procesador y vendedor legítimo; enviar Arlo sin desvío; gastar en consultas amplias |

Para los tres Puppy, la secuencia “ver anomalía → formular claim → enlazar dos familias → comprobar alternativa → proteger actor” debe repetirse por cada claim crítico. Romper cualquiera de esas cinco subfases produce un expediente parcial aunque el jugador haya encontrado el principal.

### 37.3 Adult Dog — secuencias recomendadas y fallos reproducibles

| Caso | Fases que deben completarse | Secuencia correcta | Secuencia de fallo reproducible |
|---|---|---|---|
| A1 | Libro → pasivos → facturas/activos → roles → envío | Separar entidad/SPE/proveedor; probar Chester; unir Hollow Bone, diarios, facturas, custodia y activos; asignar Greta/Marvin; proteger Amelia/Lucy | Investigar filiales sin reconciliar una cadena; llamar fraude a cualquier deuda; acusar auditor o whistleblower; presentar solo diarios falsos |
| A2 | Producto → economía → downline → comisiones → roles mixtos | Comparar venta real con compra interna; probar Rex; seguir Quincy, Celeste y Bruno; proteger retail de Rosie; registrar Tilly como rol mixto | Acusar por volumen, dirección o dispositivo; tratar Tilly como principal; confundir venta legítima con cobertura; enviar sin economía de reclutamiento |
| A3 | Claim → agenda/owner → credencial → autores → pagos → protección | Comparar cita/owner/agenda; probar Rowan; aislar VET-NC-44119; ligar Mira/Dexter; seguir pagos; proteger Elena y propietarios/rescates | Tomar licencia como participación; acusar laboratorios y dueños; probar claims falsos sin Rowan; convertir proveedor conectado en principal |
| A4 | Necesidad → licitación → ofertas → campo → cambios → kickbacks | Separar emergencia real; probar Gideon; comparar ofertas; atribuir puntuación a Petra; reconciliar GPS/fotos/inspección; seguir retornos; proteger Hazel/Iris | Llamar colusión a ofertas parecidas sin campo ni dinero; acusar a quien documenta emergencia; ignorar cambios inflados; enviar solo por repetición de precios |

En Adult, la investigación falla si el jugador no distingue tres capas: relación comercial legítima, abuso del proceso y control/beneficio del actor. Las tres deben quedar separadas en el expediente.

### 37.4 Senior Dog — secuencias recomendadas y fallos reproducibles

| Caso | Fases que deben completarse | Secuencia correcta | Secuencia de fallo reproducible |
|---|---|---|---|
| V1 | Personas → grooming → paquetes/legal → offshore → protección | Probar Serena; reconstruir confianza/emergencia/paquete; ligar Adrian, Kendra, Milo y Quinn por roles; separar Theo/Nina de facilitadores; proteger Clara/Henry | Acusar por romance, distancia, nombre parecido o transferencia; fusionar perfiles; llamar mule a Theo/Nina; ignorar control y flujo |
| V2 | Plataforma → long con → tokens → fees → sweeps/offshore → comparadores | Contrastar ledger/activos; probar Lyra; ligar Bruno, Silas, Quinn y Mara; proteger Tessa/Nora; mantener ClearChain/Open Paw como legítimos | Tomar wallet/token compartido como control; acusar moderadora o inversores; buscar exchanges masivamente antes del ledger; omitir cash-out |
| V3 | Entidades → ownership → nominees → legal → facturas/layering → distribución | Separar legal/trust/fondo; probar Marcellus; distinguir Iris/Nolan/Beatrice; seguir Crown/Felix hasta retorno; proteger agentes y fondo legítimo | Tratar offshore como ilícito; fusionar lookalikes; acusar trustees/beneficiarios por aparecer; quedarse en shells sin ownership/flujo |

En Senior, “internacional”, “offshore”, “wallet”, “nominee”, “pareja”, “agente” o “firma legal” son categorías de investigación, no categorías de culpabilidad. La fase no termina hasta que control, conocimiento, beneficio y daño estén separados.

### 37.5 Lectura de la consecuencia

- **Fallo parcial:** se encontró una anomalía, pero falta principal, mecanismo, flujo o roles.
- **Fallo económico:** el jugador gastó el presupuesto antes de cerrar una cadena útil.
- **Fallo masivo:** el jugador envió un conjunto de sospechosos o registros sin discriminación.
- **Fallo de identidad:** fusionó actores o separó una identidad correcta sin resolver contradicciones.
- **Fallo de cronología:** interpretó un orden, zona horaria o versión documental incorrectos.
- **Fallo de protección:** envió como principal a víctima, reportero, auditor, proveedor legítimo, infraestructura compartida o actor manipulado.
- **Caso cerrado pero dañado:** acertó núcleo y mecanismo, pero atribuyó un rol secundario sin suficiente soporte.

El debrief debe señalar el primer movimiento que llevó a la rama equivocada, no solo el nombre del final. El jugador debe poder repetir desde una copia nueva y comprobar qué evidencia faltaba sin alterar la ronda ya evaluada.

---

## 38. Cierre de esta iteración

Después de los anexos 37, 39, 40, 41 y 42, el manual contiene el recorrido completo desde el lanzamiento hasta el debrief y, para cada familia de dificultad, una ruta de resolución, una ruta de fallo, las trampas, la protección de actores, la economía, la evidencia y el estado de certificación.

El documento puede usarse como:

- manual de juego para jugadores;
- guion de walkthrough y de tutorial;
- checklist de revisión de expedientes;
- base de diseño funcional para pantallas, estados, audio, accesibilidad y recuperación;
- índice de casos que todavía deben convertirse en fixtures serializados.

El cierre no convierte las rutas recomendadas en resultados publicados. La regla de autoridad sigue siendo: fixture actual cuando existe; diseño funcional marcado como recomendado cuando no existe; incertidumbre declarada cuando falta la fuente.

---

## 39. Ficha canónica de los paquetes de caso

Esta tabla permite identificar qué versión de cada caso se está jugando y qué grado de certificación tiene. Es una ficha de contenido jugable, no una instrucción de implementación. Los alias Senior se muestran porque los paquetes usan `S1/S2/S3` y la progresión del manual usa `V1/V2/V3`.

| Ruta jugable | Código del paquete | Créditos | Candidatos | Exactas | Genie/retrieval | Filas máx. | Iniciales | Escenarios | Reglas de final |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| T1 Academy | `ACADEMY_T01` | 6 | 3 | 3 | 2 | — | 4 | 6 | 6 publicadas |
| T2 Academy | `ACADEMY_T02` | 9 | 3 | 3 | 4 | — | 7 | 6 | 6 publicadas |
| T3 Academy | `ACADEMY_T03` | 15 | 3 | 3 | 3 | — | 5 | 6 | 6 publicadas |
| P1 Puppy | `MADDOG` | 100 | 4 | 3 | 5 | 75 | 12 | 0 | 0; pendiente |
| P2 Puppy | `CEO_BARKED_TWICE` | 110 | 4 | 3 | 5 | 80 | 12 | 0 | 6 publicadas |
| P3 Puppy | `BISCUIT_RELIEF` | 110 | 4 | 3 | 5 | 80 | 12 | 0 | 6 publicadas |
| A1 Adult | `BONE_LEDGER` | 80 | 6 | 5 | 8 | 50 | 8 | 0 | 6 publicadas |
| A2 Adult | `DOWNLINE` | 80 | 6 | 5 | 8 | 50 | 8 | 0 | 6 publicadas |
| A3 Adult | `PHANTOM_VET` | 80 | 6 | 5 | 8 | 50 | 8 | 0 | 6 publicadas |
| A4 Adult | `GOLDEN_HYDRANT` | 80 | 6 | 5 | 8 | 50 | 8 | 0 | 6 publicadas |
| V1 Senior / S1 | `LOVE_LEASHES_OFFSHORE` | 55 | 8 | 7 | 10 | 30 | 6 | 0 | 6 publicadas |
| V2 Senior / S2 | `CRYPTO_KENNEL_LONG_CON` | 52 | 8 | 7 | 10 | 30 | 6 | 0 | 6 publicadas |
| V3 Senior / S3 | `PANAMA_PAWPERS` | 54 | 8 | 7 | 10 | 30 | 6 | 0 | 6 publicadas |

### 39.1 Lectura de la tabla

- **Escenarios 6:** el paquete contiene seis rutas de evaluación publicadas; en Academy corresponden a la solución dorada y sus cinco puertas de fallo.
- **Escenarios 0:** el paquete contiene contenido, claims, requisitos y reglas de evaluación, pero todavía no serializa una secuencia completa de partida.
- **Reglas de final 0:** no se deben escribir umbrales, precedencias ni nombres de final como si estuvieran publicados. P1 solo puede describirse mediante la ruta recomendada y sus límites.
- **Filas máx.:** limita el alcance de una consulta de producción; no obliga a obtener exactamente ese número de registros.
- **Iniciales:** son elementos disponibles al comienzo, no el número total de registros del caso.

### 39.2 Regla de actualización

Si una futura versión cambia un crédito, un límite, un alias o la presencia de escenarios, el cambio debe reflejarse simultáneamente en esta ficha, en la tabla de economía, en la ruta del caso y en el registro de trazabilidad. Mientras haya discrepancia, el jugador debe recibir la versión del fixture que esté jugando y el manual debe marcar la diferencia como pendiente.

---

## 40. Reglas de evaluación publicadas y precedencia de finales

La evaluación tiene dos capas distintas:

1. **Score:** mide conclusión, evidencia, interpretación, protección, eficiencia y, según el caso, mecanismo, flujo, roles, identidad, tácticas y alternativas.
2. **Final:** clasifica el estado global del expediente usando score, claims obligatorios, falsas acusaciones, presupuesto y puertas específicas.

Tener un score alto no autoriza a saltarse una puerta obligatoria. Tener una conclusión correcta no evita un final dañado si se acusa a un actor protegido. El jugador debe leer la evaluación como un expediente razonado, no como una suma de nombres sospechosos.

### 40.1 Precedencia común

Los paquetes de producción publican seis prioridades; la prioridad 1 se evalúa antes que la 2, y así sucesivamente. Las condiciones más específicas desplazan a las genéricas cuando ambas parecen aplicables.

| Prioridad | Final | Regla funcional común | Falsas acusaciones máximas publicadas |
|---:|---|---|---:|
| 1 | `CLEAN_COLLAR` | Umbral alto, núcleo completo, puertas `ALL` o equivalentes, cero falsas | 0 |
| 2 | `CASE_CLOSED_KENNEL_WRECKED` | Núcleo probado, pero un rol o actor secundario está exagerado | 1 |
| 3 | `THE_SCENT_WENT_COLD` | Hay anomalías o parte del mecanismo, pero falta principal, flujo o cadena completa | 2 |
| 4 | `BISCUIT_BUDGET_BLOWN` | Créditos agotados y expediente incompleto | 3 |
| 5 | `CHASED_EVERY_SQUIRREL` | Acusación masiva, evidencia duplicada o selección sin soporte | 99 / condición de masa |
| 6 | `BARKING_UP_THE_WRONG_TREE` | Víctima, protegido, agente involuntario o principal equivocado | 99 / condición de objetivo incorrecto |

La tabla no significa que el juego premie gastar hasta cero o acusar cuatro personas. Las prioridades 4–6 son diagnósticos de fallo y deben aparecer solo cuando se cumple la condición publicada correspondiente.

### 40.2 Academy: puertas y score

| Caso | Clean | Caso dañado | Rastro frío | Puerta adicional |
|---|---:|---:|---:|---|
| T1 | ≥850, claims obligatorios completos, 0 falsas | ≥700, mecanismo principal completo, 1 falsa | ≥400, conclusión parcial/insuficiente | Ninguna adicional |
| T2 | ≥850, claims obligatorios completos, 0 falsas | ≥700, mecanismo principal completo, 1 falsa | ≥400, conclusión parcial/insuficiente | Ninguna adicional |
| T3 | ≥850, claims obligatorios completos, 0 falsas | ≥700, mecanismo principal completo, 1 falsa | ≥400, conclusión parcial/insuficiente | Registrar incertidumbre |

Los cinco componentes de score de cada tutorial son los mismos y suman 1000 puntos:

| Componente | Puntos | IDs publicados | Qué observa |
|---|---:|---|---|
| Exactitud de la conclusión | 350 | `T1-SCORE-001` / `T2-SCORE-001` / `T3-SCORE-001` | Principal, vehículo o alternativa justificada |
| Calidad de evidencia | 250 | `T1-SCORE-002` / `T2-SCORE-002` / `T3-SCORE-002` | Registros que sostienen acceso/control, acción, daño, flujo o admisión |
| Interpretación de relaciones | 150 | `T1-SCORE-003` / `T2-SCORE-003` / `T3-SCORE-003` | Dirección, procedencia, identidad y diferencia entre relación directa y derivada |
| Disciplina con protegidos | 150 | `T1-SCORE-004` / `T2-SCORE-004` / `T3-SCORE-004` | Víctimas, reporteros, infraestructura legítima y actores sin soporte no son objetivos |
| Eficiencia | 100 | `T1-SCORE-005` / `T2-SCORE-005` / `T3-SCORE-005` | Uso acotado de herramientas y rechazo de consultas innecesarias |

La ruta dorada puede terminar con 1000, pero el umbral de `CLEAN_COLLAR` es ≥850. Por eso un expediente distinto de la ruta recomendada puede ser válido si cumple las mismas puertas y está justificado por la evidencia publicada.

### 40.3 Producción: umbrales publicados

| Grupo | Clean | Caso dañado | Rastro frío | Puerta de Clean |
|---|---:|---:|---:|---|
| P2, P3, A1, A2, A3, A4 | ≥850 | ≥700 | ≥450 | `ALL`: principal, mecanismo, roles, flujo y protección según caso |
| V1 / S1 | ≥860 | ≥710 | ≥470 | Persona/red, flujo offshore y distinción de víctimas/facilitadores |
| V2 / S2 | ≥870 | ≥720 | ≥480 | Long con, plataforma, fees, sweeps y flujo offshore |
| V3 / S3 | ≥870 | ≥720 | ≥480 | Beneficiario efectivo, nominees, facturas, layering y distribución |
| P1 | No publicado | No publicado | No publicado | `ending_rules.csv` y `scoring_rules.csv` vacíos |

Los paquetes de producción publicados usan `ALL` o puertas equivalentes para Clean, `PRINCIPAL`/`MECHANISM`/`FLOW` para el final dañado y `PARTIAL` para el rastro frío. Las etiquetas exactas pueden variar por caso, pero el jugador siempre debe poder ver qué núcleo le falta en el debrief.

### 40.4 Componentes de score de producción

Los componentes no son idénticos entre casos. La siguiente lectura resume lo que el evaluador debe comprobar:

| Casos | Componentes diferenciadores |
|---|---|
| P2–P3 | Mecanismo y principal; roles/protegidos; sustitución o flujo de donaciones; identidad; relaciones; diversidad de evidencia; tácticas de manipulación; eficiencia |
| A1 | Principal/mecanismo; pasivos; facturas/activos; roles; identidad; relaciones; diversidad; eficiencia |
| A2 | Principal/esquema; operadores; economía de participantes; producto retail; roles mixtos; identidad; evidencia; eficiencia |
| A3 | Principal/mecanismo; actores/protegidos; claims y evidencia médica; pagos; identidad; relaciones; diversidad; eficiencia |
| A4 | Principal/procurement; coordinación y puntuación; contrato/cambios/pagos; campo; kickbacks; protegidos; diversidad; eficiencia |
| V1 | Red; resolución de personas; grooming/demandas; flujo offshore; mule; víctimas y actores legítimos; diversidad; eficiencia |
| V2 | Red; cronología del long con; plataforma/precio; wallets/offshore; retirada/fees; roles de agentes; protegidos; diversidad/eficiencia |
| V3 | Beneficiario efectivo; nominees; facturas relacionadas; layering; roles profesionales; comparadores lícitos; identidad organizativa; diversidad/eficiencia |

### 40.5 Qué puede cambiar el final

Antes de enviar, revisa en este orden:

1. ¿Hay un actor protegido como principal?
2. ¿Falta un claim obligatorio o una puerta de núcleo?
3. ¿Se agotó el presupuesto con el expediente incompleto?
4. ¿Hay una acusación masiva o evidencia sin soporte?
5. ¿El score cruza el umbral del final que queda?

Una falsa acusación no es solo una penalización numérica: puede activar una prioridad específica. Del mismo modo, un caso con score alto pero sin incertidumbre registrada en T3 no cumple el final limpio. El debrief debe mostrar qué regla ganó y qué regla quedó sin cumplir.
---

## 41. Guion canónico visible de los tutoriales Academy

Los tres paquetes Academy contienen un tutorial guiado. Esta sección traduce su contenido jugable a español y conserva la secuencia, la acción esperada y la condición de avance. Los nombres de controles internos se omiten: el jugador ve la intención de la acción, no su identificador técnico.

### 41.1 T1 — The Missing 120: tutorial paso a paso

| Paso | Texto y objetivo visible | Acción del jugador | Condición de avance / pista |
|---:|---|---|---|
| 1 | Bienvenido al tablero: identifica cabecera, grafo, papel de consulta, expediente y envío. GraphFrames y Zingg están bloqueados hasta T2 | Reconocer y continuar | Tutorial aceptado; el grafo es el espacio principal |
| 2 | Selecciona a Buster Bulldog | Abrir el nodo de Buster | Se abre el detalle; los nodos pueden ser personas, organizaciones, cuentas, eventos o documentos |
| 3 | Lee la procedencia | Revisar fuente y atributos seguros de Buster | Procedencia vista; un registro solo vale por su fuente y campos |
| 4 | Lee una flecha | Seleccionar `ASSIGNED_TO` de Buster a Register 2 | Relación seleccionada; se lee de origen a destino |
| 5 | Formula una pregunta precisa | Cotizar “Muestra los registros conectados al faltante de 120 BSC” | La cotización muestra el precio antes de ejecutar |
| 6 | Revela registros relacionados | Confirmar la consulta guiada | Se añaden eventos y documentos; la consulta no decide culpabilidad |
| 7 | Sigue la cadena | Trazar acceso → acción → pérdida y admisión → pérdida | Se revisan las relaciones de la ruta completa |
| 8 | Fija evidencia | Añadir login, apertura manual, faltante y admisión al expediente | Claim completo; seleccionar un sospechoso no basta |
| 9 | Protege a la reportera | Revisar el informe de Nell y marcarla como protegida | Nell queda protegida, no sospechosa |
| 10 | Envía el caso | Seleccionar a Buster como sospechoso y enviar | La entrega se vuelve inmutable |
| 11 | Lee el resultado | Abrir desglose de score y seis finales Academy | Paso no bloqueante; se explican exactitud, evidencia, relaciones, protección y eficiencia |

### 41.2 T2 — The Circular Collar: tutorial paso a paso

| Paso | Texto y objetivo visible | Acción del jugador | Condición de avance / pista |
|---:|---|---|---|
| 1 | Bienvenido al laboratorio de conexiones: Genie queda bloqueado hasta T3 | Reconocer el tablero | Aceptar; relaciones directas, candidatos y exactas tienen distinto significado |
| 2 | Lee la procedencia de las conexiones | Abrir la leyenda | Comparar fuente directa con conexiones generadas |
| 3 | Cotiza Zingg | Solicitar la cotización | La cotización es gratuita; ejecutar cuesta 3 créditos |
| 4 | Ejecuta Zingg | Confirmar la coincidencia | Aparecen candidatos difusos; no se fusionan automáticamente |
| 5 | Revisa el candidato fuerte | Inspeccionar Cipher Corgi y C. Corgi | Email y teléfono verificados coinciden; el nombre abreviado no invalida por sí solo |
| 6 | Acepta la fusión correcta | Fusionar ambas fuentes en una identidad | Las fuentes siguen siendo trazables después de consolidar |
| 7 | Revisa el nombre parecido | Inspeccionar Cipher Corgi y Cypher Corgi | Los identificadores verificados discrepan |
| 8 | Rechaza la fusión falsa | Mantener Cypher como identidad separada protegida | Rechazar una coincidencia falsa es una acción correcta |
| 9 | Sigue el ciclo dirigido | Expandir el componente y recorrer Alpha → Beta → Gamma → Alpha | No invertir flechas; el triángulo debe ser dirigido |
| 10 | Cotiza GraphFrames | Solicitar la cotización | La ejecución deja 3 créditos |
| 11 | Ejecuta GraphFrames | Confirmar la búsqueda de coincidencias exactas | Aparecen relaciones de dispositivo, IP y dirección |
| 12 | Clasifica coincidencias | Marcar GF001–003 como relevantes y GF004–005 como infraestructura compartida | Una igualdad exacta puede ser verdadera y benigna |
| 13 | Compara procedencias | Filtrar y contrastar pagos directos con coincidencias derivadas | El banco establece quién pagó a quién; GraphFrames aporta estructura |
| 14 | Protege candidato y tenant | Proteger Cypher Corgi y Blue Bowl Bakery | Nombre parecido e infraestructura compartida no son culpabilidad |
| 15 | Fija evidencia de conexión | Añadir identidad, ciclo, clúster administrativo e infraestructura compartida | El expediente explica conexiones relevantes y benignas |
| 16 | Envía al controlador | Presentar la identidad fusionada de Cipher | La entrega se vuelve inmutable |
| 17 | Lee el resultado | Abrir el score de conexiones | Se revisan fusión, dirección, procedencia y protección |

### 41.3 T3 — The Ghost Invoice: tutorial paso a paso

| Paso | Texto y objetivo visible | Acción del jugador | Condición de avance / pista |
|---:|---|---|---|
| 1 | Bienvenido a la investigación Genie: el grafo inicial es deliberadamente escaso y hay 15 créditos | Reconocer el caso | El objetivo es pedir el claim que falta, no un veredicto |
| 2 | Lee el contrato de consulta | Abrir la consola y revisar alcance, coste, clases y saldo | Cotizar es gratis; ejecutar requiere confirmación |
| 3 | Cotiza control | Preguntar quién controla al receptor de 4.800 BSC | La consulta ataca un único claim |
| 4 | Revela control y límites KYC | Ejecutar la consulta | Corporate Registry identifica a Vera; el KYC nulo es una fuente incompleta |
| 5 | Interpreta el nulo | Clasificar el propietario nulo como “desconocido en la fuente”, no “sin propietario” | Un valor ausente no es un hecho negativo |
| 6 | Cotiza cronología | Pedir una consulta que normalice ambas facturas | Comparar una zona horaria legítima evita generalizar |
| 7 | Construye la línea temporal | Ejecutar y abrir la cronología normalizada | GI-401 es válido; GI-404 se crea después del pago y aprobación |
| 8 | Clasifica cronologías | Marcar GI-401 como cruce horario válido y GI-404 como cronología imposible | La creación del repositorio pesa más que una fecha escrita |
| 9 | Cotiza cobertura | Pedir contrato, productos de trabajo y cobertura del archivo | Hay que pedir también los límites de la búsqueda |
| 10 | Revela evidencia parcial | Ejecutar la consulta de cobertura | Evidencia no disponible o parcial aumenta incertidumbre; no prueba inexistencia |
| 11 | Registra limitaciones | Anotar contrato no disponible y archivo parcial sin afirmar que nunca hubo servicio | Se declara lo que la fuente puede sostener |
| 12 | Cotiza conflicto | Comparar declaraciones y registros de acceso | Se buscan contradicciones y huecos, no un nombre culpable |
| 13 | Compara fuentes | Ejecutar y revisar procedencia | El relato de Milo entra en conflicto con controles de acceso y sesión administrativa |
| 14 | Protege y conserva incertidumbre | Proteger Tara, fijar confianza alta y registrar conversación/cámara no disponibles | Una conclusión fuerte no exige fingir certeza total |
| 15 | Revisa la consulta ineficiente | Cotizar la pregunta amplia “encuentra cualquier otra cosa sospechosa” y rechazarla | La consulta cuesta 6; la precisión protege presupuesto y razonamiento |
| 16 | Fija el expediente completo | Añadir control, cronología, procedencia, limitaciones y actor protegido | El expediente explica lo probado y lo desconocido |
| 17 | Envía conclusión cualificada | Vera como principal, Moonlit como vehículo, Tara protegida, incertidumbre residual | La entrega es gratuita e inmutable |
| 18 | Lee eficiencia | Abrir desglose de score | La ruta óptima usa cuatro consultas precisas y conserva 3 créditos |

---

## 42. Guion de diálogo Academy en español

Las siguientes líneas son la traducción jugable del diálogo canónico de apertura y cierre de T1–T3. El texto de apertura enseña el problema; el cierre demuestra cómo una conclusión defendible se construye con el expediente y protege a quien no corresponde acusar.

### 42.1 T1 — Apertura

| Secuencia | Voz | Línea |
|---:|---|---|
| 1 | Nell | Detective, al Registro 2 le faltan 120 BSC. |
| 2 | Detective | ¿Quién estaba asignado? |
| 3 | Nell | Buster Bulldog. Trabajó en el turno de tarde. |
| 4 | Detective | ¿Qué registros están disponibles? |
| 5 | Nell | La plantilla, la auditoría del registro, la conciliación de cierre y mi informe del incidente ya están cargados en el caso. |
| 6 | Detective | Bien. Empezaré por los nodos que ya están visibles en el tablero. |
| 7 | Nell | ¿Y si no explican el faltante? |
| 8 | Detective | Haré una consulta precisa y añadiré al grafo los registros devueltos. |
| 9 | Nell | ¿Qué vas a seguir? |
| 10 | Detective | Las flechas, su dirección y la fuente que hay detrás de cada relación. |
| 11 | Nell | Solo quiero que identifiques a la persona responsable. |
| 12 | Detective | Y que todos los demás queden protegidos de una suposición. Es parte del mismo trabajo. |

### 42.2 T1 — Cierre

| Secuencia | Voz | Línea |
|---:|---|---|
| 1 | Buster | Has encontrado un faltante. Eso no demuestra que yo lo tomara. |
| 2 | Detective | Tu asignación de turno te vincula con el Registro 2. |
| 3 | Buster | Trabajé allí toda la tarde. |
| 4 | Detective | La auditoría del POS registra una apertura manual sin venta bajo tu sesión activa a las 21:14. |
| 5 | Buster | Un cajón puede abrirse por muchos motivos. |
| 6 | Detective | Después, la conciliación de cierre registra exactamente 120 BSC desaparecidos. |
| 7 | Buster | Eso todavía no identifica adónde fue el dinero. |
| 8 | Detective | Tu mensaje sí. Admitiste tomar los mismos 120 BSC y ofreciste devolverlos. |
| 9 | Buster | Fue un error. |
| 10 | Detective | El grafo establece acceso, acción, pérdida y admisión. |
| 11 | Buster | ¿Y Nell? |
| 12 | Detective | Presentó el informe y pidió la investigación. Ninguna evidencia la conecta con la pérdida. |
| 13 | Buster | Entonces todos los caminos relevantes terminan en mi nodo. |
| 14 | Detective | Buster Bulldog: principal culpable. Nell Newf: reportera protegida. Caso cerrado. |

### 42.3 T2 — Apertura

| Secuencia | Voz | Línea |
|---:|---|---|
| 1 | Analista | Tres empresas hicieron pagos en una cadena cerrada la misma mañana. |
| 2 | Detective | ¿Quién parece controlarlas? |
| 3 | Analista | El Registro Corporativo sitúa a Cipher Corgi sobre Alpha y Beta. El portal de Gamma muestra a un administrador llamado C. Corgi. |
| 4 | Detective | Dos fuentes que podrían describir a una misma persona. |
| 5 | Analista | Zingg también propuso a Cypher Corgi, contable de Blue Bowl Bakery. |
| 6 | Detective | Un nombre parecido crea un candidato, no una identidad. |
| 7 | Analista | Después de revisar la identidad, GraphFrames puede comparar dispositivos, IP y direcciones exactas. |
| 8 | Detective | Las coincidencias exactas también necesitan contexto. |
| 9 | Analista | Gamma y la panadería comparten una sede registrada y un quiosco público de trámites. |
| 10 | Detective | La infraestructura compartida puede explicar una conexión sin crear culpabilidad. |
| 11 | Analista | ¿Y los tres pagos? |
| 12 | Detective | Son relaciones bancarias directas. Seguiré sus flechas en orden. |
| 13 | Analista | Genie sigue bloqueado en esta lección. |
| 14 | Detective | Mejor. Hoy aprenderemos qué significan las conexiones antes de pedir más conexiones. |

### 42.4 T2 — Cierre

| Secuencia | Voz | Línea |
|---:|---|---|
| 1 | Cipher | C. Corgi es solo un usuario abreviado del portal. No puedes asumir que ese registro sea mío. |
| 2 | Detective | No lo asumí. Zingg propuso el candidato y el email y teléfono verificados confirmaron la fusión. |
| 3 | Cipher | Entonces quizá Cypher Corgi sea otra versión de la misma identidad. |
| 4 | Detective | No. Cypher tiene identificador, email, teléfono y empleador distintos. Rechazamos ese candidato. |
| 5 | Cipher | Los nombres no son fiables. ¿Qué ocurre con las empresas? |
| 6 | Detective | Alpha pagó a Beta. Beta pagó a Gamma. Gamma pagó a Alpha. El ciclo dirigido devuelve los fondos a la empresa de partida. |
| 7 | Cipher | Un círculo comercial no demuestra una administración común. |
| 8 | Detective | GraphFrames conectó los tres portales mediante el mismo dispositivo administrativo y la misma IP. |
| 9 | Cipher | Gamma también comparte dirección y dispositivo con Blue Bowl Bakery. |
| 10 | Detective | Una sede registrada y un quiosco público. Coincidencias exactas, pero infraestructura compartida benigna. |
| 11 | Cipher | Así que dejaste a la panadería y a Cypher fuera de la acusación. |
| 12 | Detective | Sí. Sus conexiones explican proximidad, no participación. |
| 13 | Cipher | ¿Y la identidad fusionada entre Alpha, Beta y Gamma? |
| 14 | Detective | Un controlador representado por dos registros de origen. |
| 15 | Cipher | Entonces toda conexión relevante converge en mí. |
| 16 | Detective | Fusión correcta. Fusión falsa evitada. Ciclo dirigido establecido. Cipher Corgi: controlador principal. Caso cerrado. |

### 42.5 T3 — Apertura

| Secuencia | Voz | Línea |
|---:|---|---|
| 1 | Tara | Detective, City Kennels pagó 4.800 BSC por la factura GI-404. |
| 2 | Detective | Y el archivo de la factura apareció en el repositorio dos días después del pago. |
| 3 | Tara | Eso dice la alerta. También tenemos otra factura cuya fecha local parece un día anterior a su recepción UTC. |
| 4 | Detective | Entonces una advertencia puede ser un problema de zona horaria y la otra una cronología imposible. |
| 5 | Tara | Un representante de Moonlit dice que yo pedí antedatar GI-404. |
| 6 | Detective | Una declaración registra una afirmación. No convierte la afirmación en un hecho verificado. |
| 7 | Tara | El grafo sigue escaso. ¿Cómo encontrarás lo que falta? |
| 8 | Detective | Con consultas Genie precisas: quién controla al receptor, qué muestra la cronología normalizada, qué documentos existen y qué fuentes entran en conflicto. |
| 9 | Tara | La Academia te dio quince créditos. |
| 10 | Detective | Suficientes para cuatro buenas preguntas y una decisión de no formular una mala. |
| 11 | Tara | ¿Y si una búsqueda no devuelve nada? |
| 12 | Detective | La ejecución sigue costando créditos. Un resultado vacío es información, no un reembolso. |
| 13 | Tara | Entonces sigue las fuentes, no la acusación. |
| 14 | Detective | Y registra lo que sigue siendo desconocido en lugar de rellenarlo con una suposición. |

### 42.6 T3 — Cierre

| Secuencia | Voz | Línea |
|---:|---|---|
| 1 | Vera | Tu extracto KYC no nombra a ningún beneficiario efectivo. |
| 2 | Detective | Contiene un campo nulo en un registro antiguo e incompleto. El Registro Corporativo te identifica como directora única de Moonlit. |
| 3 | Vera | El pago fue a la empresa, no a mí personalmente. |
| 4 | Detective | Moonlit es propietaria de la cuenta receptora y tú controlas Moonlit. |
| 5 | Vera | La factura está fechada antes del pago. |
| 6 | Detective | La fecha escrita en la factura es una afirmación. El repositorio creó el archivo el seis de abril, más de dos días después del pago. |
| 7 | Vera | Aun así hubo una aprobación. |
| 8 | Detective | Creada a las 18:10 después de tu acceso de administradora de proveedores desde tu portátil asignado. |
| 9 | Vera | Milo dice que Tara pidió antedatarla. |
| 10 | Detective | Tara había salido de la oficina antes de ese acceso. Los registros independientes no respaldan la acusación de Milo. |
| 11 | Vera | La cámara podría haberlo aclarado. |
| 12 | Detective | No está disponible. Esa incertidumbre queda registrada. |
| 13 | Vera | Y no encontraste contrato ni producto de trabajo. |
| 14 | Detective | El contrato no está disponible y el archivo es parcial. No afirmaré que nunca existió el servicio. |
| 15 | Vera | Y aun así me nombras. |
| 16 | Detective | Con confianza alta, no con certeza inventada: control del receptor, pago anterior a la creación del archivo y aprobación creada desde tu sesión de proveedor. |
| 17 | Vera | Entonces los registros ausentes no borran los registros que sí existen. |
| 18 | Detective | Exacto. Vera Vizsla: principal culpable. Tara Terrier: empleada protegida. Incertidumbre residual conservada. Caso cerrado. |

### 42.7 Regla de localización

El texto visible puede traducirse, pero no debe perder cuatro ideas: una fuente puede limitar una conclusión; una consulta no decide culpabilidad; la protección es parte del trabajo; y una conclusión de alta confianza no es certeza inventada. Las líneas de diálogo deben poder saltarse, leerse en transcript y escucharse con audio opcional.


