# Walkthrough local de Fraud Graph Arena — 2026-12-06

## Precondiciones

- Repositorio: `C:\Users\angel.alvarez\PycharmProjects\fraud-graph-arena`.
- Frontend: `npm run dev -- --host 127.0.0.1 --port 4173`.
- Backend local: `PYTHONPATH=src; python -m fraud_graph_arena.runtime` en
  `127.0.0.1:8000`.
- No se usó runtime no soportado.
- No se usó Databricks.
- El backend/API se dejó para soporte técnico; la comprobación visual se hizo
  con navegador visible y no con llamadas directas para simular el recorrido.

## Cómic inmersivo

- Una sola viñeta ocupa el viewport; no hay panel editorial, caption ni
  transcript visible.
- El narrador aparece como bocadillo inferior y los protagonistas usan sus
  propios bocadillos definidos por la secuencia.
- El texto se escribe carácter a carácter.
- Un click o cualquier tecla revela el texto completo de la viñeta; la
  siguiente interacción avanza a la siguiente viñeta.
- `Escape` salta la introducción completa cuando la secuencia es skippable.

## Recorrido ejecutado

| Orden | Pantalla | Acción | Resultado visible |
|---:|---|---|---|
| 1 | `/paths` | abrir selección de investigation path | `SELECT_PATH.png` completo, sin scroll |
| 2 | `/paths` | mover/focalizar Puppy | borde dorado, halo, elevación y texto del dossier |
| 3 | `/paths/DETECTIVE_ACADEMY/cases` | abrir Academy | `SELECT_CASE_ACADEMY.png` completo; T1–T3 alineados |
| 4 | `/paths/PUPPY/cases` | abrir Puppy | `SELECT_CASE_PUPPY.png` completo; P1–P3 alineados |
| 5 | `/paths/ADULT_DOG/cases` | abrir Adult Dog | `SELECT_CASE_ADULT.png` completo; A1–A4 alineados |
| 6 | `/paths/SENIOR_DOG/cases` | abrir Senior Dog | `SELECT_CASE_SENIOR.png` completo; S1–S3 alineados |

En cada pantalla se comprobó que la imagen carga, que el documento no crece
verticalmente (`scrollHeight` igual a `clientHeight`) y que los botones siguen
siendo accesibles aunque sus etiquetas visuales solo aparezcan al pasar/focalizar.
El mensaje técnico `Screen ready` continúa como anuncio de accesibilidad, pero
está visualmente oculto y no aparece sobre la lámina.

## Grabación

- Fichero: `reports/walkthrough/2026-12-06/FGA_FULL_WALKTHROUGH.mp4`.
- Resolución: 1920×1200.
- FPS: 30.
- Códec: H.264.
- Duración: 51.633333 s.
- Tamaño: 4,986,097 bytes.
- SHA-256: `F97E66DBAA364C28D04513CD76FF5061097F3470743D74BDF145A9782D40ED33`.

La grabación es una evidencia de flujo local, no una afirmación de que los 13
casos canónicos se hayan completado de principio a fin.

## Incidencias y límites

- La primera versión dejaba bandas con arte de fondo y duplicaba el título;
  se corrigió a `object-fit: contain`, fondo propio y encabezados auxiliares
  solo accesibles.
- La lámina Academy muestra tres dossiers; `ACADEMY_001` sigue en el catálogo
  y se conserva como botón accesible fuera del arte para no romper la navegación
  técnica existente.
- No hubo pruebas remotas contra Databricks, por alcance explícito del
  propietario.
- No se detectaron errores de compilación ni fallos en los 87 tests del
  frontend.
