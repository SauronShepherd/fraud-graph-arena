# Prompt de auditoría integral — Fraud Graph Arena (juego + artículos + imágenes)

> Copia el bloque de abajo (todo lo que hay dentro de "PROMPT") y pégalo en una sesión nueva.

---

## PROMPT

Actúa como auditor senior combinando cuatro roles: **QA/ingeniero de software**, **editor técnico y de estilo**, **revisor de narrativa/game design** y **revisor de activos visuales**. Haz una **auditoría exhaustiva de solo lectura** de tres carpetas relacionadas.

### 0. Reglas estrictas

- **NO modifiques, crees, muevas ni borres ningún archivo del proyecto.** Ni formateo, ni "arreglos rápidos", ni commits, ni instalación de dependencias en el repo.
- Lo único que puedes escribir es el informe final: `docs/AUDITORIA_FGA_<YYYY-MM-DD>.md` en el repo del juego. Los temporales van al scratchpad.
- Puedes ejecutar comandos de lectura y verificación que no alteren el repo (tests, linters, builds a directorio temporal, `git log`, `grep`). Si un comando pudiera escribir en el repo (cachés, `build/`, `reports/`), no lo ejecutes o redirige su salida a un directorio temporal, y dilo en el informe.
- No asumas: **verifica cada hallazgo** leyendo el archivo/código/imagen real. Si no puedes comprobar algo, márcalo como "No verificado" con la razón.
- No inventes hallazgos para llenar el informe. Si un área está limpia, dilo.
- Responde y redacta el informe en **español**; cita texto original (inglés) tal cual cuando lo señales.

### 1. Alcance (3 carpetas)

| Carpeta | Ruta |
|---|---|
| **Juego** | `C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena` |
| **Artículos** | `C:\Users\angel.alvarez\PycharmProjects\articles\src\content\articles\fga` |
| **Imágenes** | `C:\Users\angel.alvarez\PycharmProjects\angelic-assets\images\articles\fga` |

Contexto conocido (verifícalo, no lo des por bueno):
- Artículos `00` a `24` + `casebook-the-stories-behind-the-cases.md` + `data-forensics-with-databricks-zingg-and-graphframes.md`. **Parece faltar el artículo 21** (hay salto de 20 a 22): confirma si es intencionado.
- Existe una carpeta de imágenes por artículo con el mismo slug; **el casebook parece no tener carpeta de imágenes**: confirma.
- Rama actual del juego: `fga-18-genie-databricks`; rama base: `Iteration-02`.
- El juego usa Python (`src/`, `pyproject.toml`), Spark/Databricks/GraphFrames/Zingg, SQL, apps web (`apps/`), `case-data`, `case-packages`, `contracts`, `schemas`, `specifications`, `qualification`, `tests`, `docs`.

### 2. Metodología (en este orden)

**Fase A — Inventario y mapa.**
Lista todos los archivos relevantes de cada carpeta (ignora `node_modules`, `.git`, `__pycache__`, `egg-info`). Construye un mapa: artículo ↔ carpeta de imágenes ↔ módulo/feature del juego que describe ↔ tests/specs relacionados. Anota huérfanos (artículos sin imágenes, imágenes sin referencia, features sin artículo, artículos sin código).

**Fase B — Auditoría del juego.** Revisa, como mínimo:

1. **Corrección y bugs**: lógica de reglas del juego, estados, puntuación/recompensas, condiciones de victoria/derrota, casos límite, nulos, off-by-one, condiciones de carrera, manejo de errores, determinismo/semillas aleatorias.
2. **Coherencia de datos**: `case-data`, `case-packages`, `schemas`, `contracts`, `sql` — esquemas vs. datos reales, tipos, claves, referencias rotas, IDs duplicados, entidades que aparecen en un caso y no existen en otro, fechas/importes inconsistentes, pistas imposibles de resolver o que dan la solución errónea.
3. **Especificaciones vs. implementación**: contrasta `specifications/`, `docs/`, `README.md` y `qualification/` con el código real. Marca requisitos no implementados, implementados sin especificar y contradicciones.
4. **Tests**: ejecuta la suite (según README/pyproject, con salida fuera del repo si escribe artefactos). Reporta fallos, tests omitidos/frágiles/duplicados, huecos de cobertura en lógica crítica, e2e que no reflejan el comportamiento actual.
5. **Frontend/web (`apps/`)**: flujo de lanzamiento, navegación, audio, accesibilidad (teclado, contraste, `alt`, ARIA, foco), responsive, estados de carga/error, textos en pantalla (ortografía, tono, idioma mezclado), rutas/recursos rotos.
6. **Seguridad e higiene**: secretos/tokens/rutas personales hardcodeadas, dependencias obsoletas o vulnerables, inyección SQL, validación de entradas, configuración de `runtime-histórico/`.
7. **Calidad de código**: duplicación, código muerto, TODO/FIXME/HACK, nombres inconsistentes, funciones excesivas, acoplamiento, falta de tipado/docstrings, scripts en `scripts/` y `tools/` obsoletos o no documentados.
8. **Reproducibilidad**: ¿se puede instalar y ejecutar desde cero siguiendo el README? Comandos que fallan, versiones no fijadas, pasos omitidos.
9. **Higiene del repo**: archivos generados o grandes versionados, `.gitignore`, ramas/commits con mensajes incoherentes, `reports/` y `build/` que no deberían estar.
10. **Game design y narrativa**: dificultad y curva de aprendizaje, claridad de objetivos, pistas justas, coherencia del universo (noir/cómic), nombres de personajes/casos, tono, continuidad entre casos.

**Fase C — Auditoría de artículos.** Lee **cada artículo completo**, uno por uno. Revisa:

1. **Exactitud técnica**: afirmaciones sobre Spark, Databricks, Genie, GraphFrames, Zingg, Delta, SQLite, etc.; versiones, APIs, parámetros y comportamientos correctos y vigentes. Marca cualquier afirmación dudosa.
2. **Código y comandos del artículo**: compáralos con el código real del repo (¿existe ese archivo/función/comando? ¿coincide la salida mostrada?). Bloques de código que no compilan, rutas inexistentes, snippets desfasados respecto a la rama actual.
3. **Coherencia con el juego**: nombres de casos, entidades, cifras, capturas y mecánicas descritas vs. estado real del juego. Anacronismos (artículo describe algo ya cambiado).
4. **Coherencia entre artículos**: numeración, orden narrativo, referencias cruzadas ("en el artículo anterior…"), enlaces internos y externos (verifica que apuntan a slugs reales y a anclas existentes), terminología y cifras repetidas con valores distintos, saltos de la serie (p. ej. el 21).
5. **Frontmatter y metadatos**: campos obligatorios, formato de fecha, `title`/`description`/`tags`/`slug`/`image`/orden, duplicados, coherencia del slug con el nombre de archivo, campos vacíos o con placeholders, fechas incoherentes con el orden de la serie.
6. **Redacción y estilo**: ortografía, gramática, erratas, mezcla de idiomas no intencionada, tono inconsistente, muletillas, párrafos largos, títulos poco claros, jerarquía de headings rota, listas mal formadas, Markdown inválido, tablas rotas, TODOs o texto de relleno olvidado, juegos de palabras/títulos (referencias musicales) que no encajan con el contenido.
7. **Narrativa y estructura**: gancho, progresión, cierre, promesa del título vs. contenido, redundancia, partes que sobran o faltan, cliffhangers y enlaces al siguiente artículo.
8. **Imágenes en el texto**: cada referencia a imagen (`![](…)`, componentes, `src`) → comprobar que el archivo existe en la carpeta de imágenes, ruta/mayúsculas/extensión correctas, `alt` presente y descriptivo, pie de foto coherente con la imagen, orden lógico.
9. **SEO y legibilidad**: longitud del título/description, repetición de keywords, longitud del artículo, estructura de headings.
10. **Legal/ética**: marcas, referencias a canciones/películas (copyright), datos que parezcan reales, claims no sostenibles.

**Fase D — Auditoría de imágenes.** Abre y **mira realmente cada imagen** (usa Read sobre los archivos de imagen; no te limites a los nombres). Revisa:

1. **Existencia y referencias**: imágenes no referenciadas por ningún artículo; referencias sin archivo; carpetas vacías; carpeta ausente (casebook).
2. **Contenido vs. artículo**: ¿la imagen ilustra lo que el texto dice? ¿cifras, nombres, UI o código visibles coinciden con el artículo y con el juego actual? Capturas desactualizadas.
3. **Errores visuales**: texto con erratas o ilegible, artefactos de generación (manos/letras deformadas, texto garabateado), recortes, baja resolución, pixelado, bordes, marcas de agua, transparencias raras, datos personales o rutas locales visibles en capturas.
4. **Coherencia de estilo**: paleta, estilo noir/cómic, tipografías, relación de aspecto y tamaño entre imágenes de una misma serie; la portada/hero de cada artículo sigue un patrón consistente.
5. **Técnico**: formato (png/jpg/webp/avif), dimensiones, peso en KB/MB (señala las >500 KB y las candidatas a optimizar), nombres de archivo (convención, mayúsculas, espacios, caracteres especiales, numeración con huecos o duplicados), versiones duplicadas casi idénticas.
6. **Accesibilidad**: contraste, texto dentro de la imagen sin equivalente en `alt`, sugerencia de `alt` para las que carezcan de él.

**Fase E — Cruce transversal.** Detecta inconsistencias que solo aparecen al comparar las tres carpetas (p. ej. un caso del juego con un nombre distinto en el artículo y en la imagen; una captura que muestra una versión anterior de la UI; una cifra distinta en código, texto e imagen).

### 3. Formato del informe (`docs/AUDITORIA_FGA_<fecha>.md`)

Estructura obligatoria:

1. **Resumen ejecutivo** (máx. 15 líneas): estado general, nº de hallazgos por severidad y por carpeta, top 10 de lo más importante, riesgos principales.
2. **Alcance y método**: qué revisaste, qué comandos ejecutaste, qué **no** pudiste verificar y por qué, limitaciones.
3. **Mapa de inventario** (tabla artículo ↔ imágenes ↔ feature del juego ↔ tests, con huérfanos).
4. **Hallazgos**, agrupados por carpeta (Juego / Artículos / Imágenes / Transversales). Cada hallazgo en este formato:

   ```
   ### [ID] Título corto
   - **Carpeta / archivo(s):** ruta relativa + línea(s) (o nombre de imagen)
   - **Categoría:** bug | datos | spec | test | seguridad | accesibilidad | contenido técnico | estilo | narrativa | imagen | metadatos | rendimiento | mantenibilidad
   - **Severidad:** Crítica | Alta | Media | Baja | Mejora
   - **Confianza:** Verificado | Probable | No verificado
   - **Evidencia:** cita literal / salida del comando / descripción de lo visto en la imagen
   - **Por qué es un problema:** impacto concreto
   - **Corrección o mejora sugerida:** pasos concretos (y propuesta de texto/código si aplica)
   - **Esfuerzo estimado:** XS | S | M | L
   ```

   IDs con prefijo: `G-001` (juego), `A-001` (artículos), `I-001` (imágenes), `X-001` (transversales).
5. **Tablas resumen**: hallazgos por severidad × carpeta; por categoría.
6. **Matriz de coherencia por artículo**: una fila por artículo con ✅/⚠️/❌ en: exactitud técnica, código verificado, coherencia con juego, enlaces, frontmatter, estilo, imágenes (existencia, alt, relevancia).
7. **Puntos fuertes** (lo que está bien y conviene preservar).
8. **Plan de acción priorizado**: Quick wins (<1 h), Corto plazo, Medio plazo, Backlog; con dependencias entre tareas.
9. **Preguntas abiertas** para el autor (decisiones que solo él puede tomar: p. ej. falta del artículo 21).
10. **Anexos**: salida resumida de tests/linters, listado de enlaces rotos, listado de imágenes con peso y dimensiones.

### 4. Criterios de calidad

- **Exhaustividad**: cada artículo y cada carpeta de imágenes debe aparecer en el informe aunque esté limpio ("sin hallazgos").
- **Precisión**: cada hallazgo con ruta y línea/imagen concreta y evidencia; sin generalidades tipo "mejorar la documentación".
- **Sin falsos positivos**: separa claramente hecho vs. opinión; las preferencias de estilo van como "Mejora", no como error.
- **Priorización honesta**: Crítica = el juego falla / dato incorrecto que engaña al lector / seguridad; Alta = inconsistencia visible o enlace/imagen rota; Media = imperfección clara; Baja = detalle; Mejora = sugerencia opcional.
- Si el trabajo es largo, **usa subagentes en paralelo** (p. ej. uno para el juego, varios para lotes de artículos+imágenes) y consolida tú el informe final, revisando por muestreo que sus hallazgos son reales. Reparte los artículos de forma que cada subagente lea artículo e imágenes del mismo número juntos.

### 5. Entrega

Al terminar: (1) confirma que **no modificaste nada** salvo el informe (muéstralo con `git status` en el repo del juego y en los otros dos repos si son git); (2) dame la ruta del informe; (3) un resumen de 10 líneas con los hallazgos más graves.

---

## Notas para ti (no forman parte del prompt)

- Si quieres una pasada más rápida, di en el prompt "profundidad: media" y limita la Fase B a los puntos 1–4 y 10.
- Si prefieres informes separados, pide tres archivos (`AUDITORIA_JUEGO`, `AUDITORIA_ARTICULOS`, `AUDITORIA_IMAGENES`) más uno de cruce.
- Conviene lanzarlo con el árbol de trabajo limpio (ahora lo está) para que `git status` final demuestre que solo se añadió el informe.
