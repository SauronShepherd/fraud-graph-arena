# QA Report — Fraud Graph Arena

**Fecha:** 2026-12-08  
**Ciclo:** 1 de 5  
**Rama/commit base:** `main` / `dc215bd`  
**Estado Git:** working tree con cambios preexistentes no atribuibles a este ciclo.  
**Evidencia:** [`docs/qa/evidence/2026-12-08`](./evidence/2026-12-08)

## Resumen ejecutivo

La aplicación frontend supera typecheck, build y la suite E2E existente. El primer ciclo visual detectó un defecto S2 en móvil: las fichas de paths se comprimían y el contenido era ilegible. Se corrigió con una superficie móvil semántica y visible. También se corrigió el caso `ACADEMY_001`, que era únicamente `sr-only`, convirtiéndolo en una tarjeta de entrenamiento visible. La suite Python no está verde por una diferencia entre el OpenAPI comprometido y el generado. El veredicto actual es **⚠️ Con reservas**.

## Resultados técnicos

| Comprobación | Resultado |
|---|---:|
| `npm run validate:screens` | ✅ |
| `npm run typecheck` | ✅ |
| `npm run build` | ✅ |
| Unit tests frontend | ✅ 27 archivos / 90 tests |
| E2E completo previo | ✅ 32/32 |
| E2E dirigido post-fix | ✅ 15/15 |
| Viewport matrix paths/cases | ✅ 7 tamaños, sin overflow ni controles de tamaño cero |
| Python collection | ✅ 3.423 tests coleccionados |
| Python suite | ❌ Primer fallo en contrato OpenAPI |

## Hallazgos

| ID | Sev | Categoría | Pantalla/viewport | Descripción | Evidencia | Estado |
|---|---|---|---|---|---|---|
| QA-001 | S2 | Responsive / Visual / UX | Paths, 375×812 | Cuatro dossiers 16:9 se comprimían en una franja vertical; texto ilegible y hotspots invisibles. | Captura visual inicial observada en navegador; DOM con cuatro botones sin contenido visible. | Corregido y verificado |
| QA-002 | S2 | Funcional / Accesibilidad | Academy cases | `ACADEMY_001` era un botón `sr-only`, sin hotspot visual ni tarjeta de entrenamiento. | `CaseSelectionPage.tsx`; DOM inicial. | Corregido y verificado |
| QA-003 | S3 | Visual / Layout | Academy cases, 375×812 | El bloque `Academy qualification track` heredaba el ocultamiento global de `.selection-brief` y se recortaba. | `scrollHeight > clientHeight` antes del rebuild. | Corregido y verificado |
| QA-004 | S2 | Backend / Contrato | Python | `contracts/openapi-v1.json` difiere del OpenAPI generado; falla `test_committed_openapi_matches_application_contract`. | Primer fallo reproducible tras 91 tests correctos. | Abierto |
| QA-005 | S3 | Cobertura | Todos los casos | Los E2E actuales no prueban todavía todas las soluciones correctas, score/closing/economía esperados por caso. | Alcance de `all-paths-complete-loop.spec.ts`. | Abierto |
| QA-006 | S3 | Accesibilidad / Grafo | Board | Los edges SVG no son una superficie fiable de interacción visible para Playwright/teclado. | Observación de sesiones anteriores y test de grafo. | Abierto |

## Correcciones aplicadas en este ciclo

- Añadidos labels visibles de paths en móvil.
- Añadidos labels visibles de casos en móvil.
- Reemplazado el botón `sr-only` de `ACADEMY_001` por una tarjeta de entrenamiento visible.
- Creado layout vertical responsive para selección en portrait.
- Conservado el arte como textura ambiental sin deformar la superficie interactiva.
- Restaurado el contenido completo del panel `selection-brief` en móvil anulando el estilo global de ocultación.
- Añadido `QA_PROMPT_CODEX.md` con la adaptación del prompt de Claude.

## Evidencia del ciclo

- [Launch 1280×720](./evidence/2026-12-08/qa-cycle-01-launch-1280x720.png)
- [Paths 375×812 después](./evidence/2026-12-08/qa-cycle-01-paths-375x812-after.png)
- [Academy cases 375×812 después](./evidence/2026-12-08/qa-cycle-01-academy-cases-375x812-after.png)

Medición móvil posterior:

```text
375×812
bodyScrollWidth = 375
clientWidth = 375
horizontal overflow = false
interactive elements with zero size = 0
```

La misma comprobación no encontró overflow ni controles de tamaño cero en 768×1024, 1280×720, 1366×768, 1440×900, 1920×1080 y 2560×1080 para paths y Academy cases.

## Cobertura pendiente

- No se ha ejecutado todavía una matriz completa de screenshots de tablero, comic, modal, resolución y closing en los siete viewports.
- No se ha validado aún zoom 80/100/125/150 %, forced colors, contraste computado y FPS con métricas persistidas.
- No se han completado escenarios correctos de los 13 casos.
- No se ha corregido el contrato OpenAPI.
- No se ha resuelto la discrepancia de metadatos de comics observada por la suite Python.
- `test:engine` sigue siendo un panel interactivo y no un test batch terminable.

## Historial de ciclos

### Ciclo 1

- Encontrado: selección móvil ilegible, Academy training oculto y panel de Academy recortado.
- Corregido: layout móvil semántico, tarjeta Academy visible y overflow del panel.
- Verificado: build, typecheck, 15 E2E dirigidos, matriz de siete viewports y capturas persistidas.
- Regresión: ninguna en los tests ejecutados.

## Próximas acciones de mayor impacto

1. Regenerar o corregir `contracts/openapi-v1.json` y cerrar el primer fallo Python.
2. Añadir fixtures de solución correcta para los 13 casos y comparar API/UI.
3. Crear una lista semántica de relaciones del grafo y convertirla en superficie primaria para teclado y lectores de pantalla.

## Backlog S5

- Refinar estados hover/focus de las tarjetas móviles.
- Capturar y comparar visualmente tablero, comic, modal, receipt y closing.
- Medir rendimiento real con grafos de 220–300 nodos.
- Añadir microinteracciones de transición sin comprometer reduced motion.
