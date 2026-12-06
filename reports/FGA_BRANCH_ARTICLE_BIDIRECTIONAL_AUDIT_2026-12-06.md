# Auditoría bidireccional de ramas, artículos e implementación

**Fecha:** 2026-12-06<br>
**Repositorio auditado:** `fraud-graph-arena`<br>
**Rama consolidada inspeccionada al iniciar:** `fga-18-genie-databricks` (`ea4b7f0389df10dfa441f62f755933d25cce57b0`)<br>
**Repositorios relacionados:** `articles`, `angelic-assets`

## Veredicto ejecutivo

La línea consolidada actual queda verde en sus puertas de calidad locales: **3.395 tests Python pasados y 5 omitidos**, **84 tests frontend pasados**, typecheck, validación de pantallas, build y **48 pruebas E2E de navegador pasadas**. La correspondencia bidireccional se ha revisado para los artículos publicados FGA 00–20 y FGA 22–24, manteniendo explícito el hueco histórico FGA 21.

Esto no permite afirmar que todas las instantáneas históricas pasen hoy ni que exista cobertura cloud completa. Las ramas históricas son snapshots y varias contienen regresiones conocidas que desaparecen en la rama consolidada. Los cinco skips y la evidencia remota marcada `REVIEW` siguen declarados como tales.

## Criterio y alcance

Se contrastaron:

- ramas `origin/FGA-00` … `origin/FGA-23` y la rama consolidada;
- artículos fuente en `articles/src/content/articles/fga/`;
- README, código, tests, scripts de release y manifiestos de evidencia;
- assets relacionados en `angelic-assets` cuando estaban referenciados por la implementación;
- trazabilidad en ambos sentidos: artículo → código/test y código/test → artículo.

No se modificó el artículo SDA que ya estaba cambiado antes de esta iteración: `articles/src/content/articles/sda/06-detecting-primary-keys-foreign-keys-and-join-relationships.md`.

## Correcciones aplicadas

1. **Resolución canónica:** `src/fraud_graph_arena/case_resolution/evaluator.py` transforma IDs de registros publicados (`PR-*`, `OR-*`) en IDs de entidad antes de puntuar verdad protegida, culpable principal y dimensiones. También reconoce marcadores históricos (`PRINCIPAL`, `CONTROLLER`, `MASTERMIND`, `CULPRIT`), evita mezclar máximos de scoring legacy con la escala canónica y resuelve paquetes con `ending_rules.csv` vacío o reglas legacy sin expresión.
2. **Regresión de casos canónicos:** se añadió `tests/iteration_12/test_canonical_resolution.py`, parametrizado sobre los 13 casos canónicos publicados; comprueba puntuación alta, final `CLEAN_COLLAR`, cero acusaciones falsas y claims completos.
3. **Gobernanza:** `config/governance/owners.yaml` cubre los documentos de auditoría locales y se corrigió el enlace roto del informe de auditoría previo.
4. **Trazabilidad editorial:** README y los artículos FGA 16, FGA 18 y FGA 24 se alinearon con los conteos y la numeración editorial vigente. Se conserva la distinción entre numeración histórica de implementación y numeración de artículo.
5. **Evidencia de release:** se regeneraron el manifiesto FGA19 y la aceptación MVP FGA20 con los conteos actuales; el perfil histórico `fga` de la receipt de frontera pública se conserva deliberadamente, mientras que la evidencia Genie actual usa `fga_sdg`.
6. **No se añadió epílogo:** el alcance respeta la decisión previa de no escribirlo.

## Artículo → implementación → tests

| Artículo | Implementación verificable | Evidencia de tests/validación |
|---|---|---|
| FGA 00 | Esqueleto de aplicación, contratos, gobernanza y rutas base | `tests/governance`, validadores de markdown/owners |
| FGA 01 | Walking skeleton, health/readiness y estructura de servicio | `tests/iteration_01`, tests de API y contratos |
| FGA 02 | Modelo de dominio y persistencia inicial | `tests/iteration_01` acumulado |
| FGA 03 | Importación, normalización y entidades del grafo | `tests/iteration_03` |
| FGA 04 | Caso jugable, claims y resolución inicial | `tests/iteration_04` |
| FGA 05 | Economía, evidencia y puntuación | `tests/iteration_05` |
| FGA 06 | Academy, onboarding y primer caso | `tests/iteration_06` |
| FGA 07 | Evolución de Academy y regresiones de caso | `tests/iteration_06` acumulado |
| FGA 08 | UI narrativa y selección de caso | `tests/iteration_08` |
| FGA 09 | Audio, responsive y navegación | `tests/iteration_09` |
| FGA 10 | Accesibilidad y estados de interacción | `tests/iteration_10` |
| FGA 11 | Economía/resolución consolidada | `tests/iteration_11` |
| FGA 12 | Casos canónicos y resolución protegida | `tests/iteration_12`, incluido el nuevo test parametrizado |
| FGA 13 | Flujos completos y contenido de casos | `tests/iteration_13` |
| FGA 14 | Transiciones, navegación e integración | `tests/iteration_14` |
| FGA 15 | Narrativa, memoria y evolución de panel | `tests/iteration_15` |
| FGA 16 | Panel por panel, radio y timing narrativo | `tests/iteration_16`, `tests/iteration_16_radio` |
| FGA 17 | Academy editorial y journeys | `tests/iteration_17`, frontend y E2E |
| FGA 18 | Genie local, contrato y prompts | `tests/iteration_18`, tests de prompts y evidencia |
| FGA 19 | Genie Databricks y recepción remota | `tests/iteration_22`, receipt remota; límites abajo |
| FGA 20 | SQLite/estado local y persistencia reproducible | tests SQLite, backend completo y E2E |
| FGA 21 | **Hueco histórico:** no existe artículo publicado correspondiente | no se inventa una implementación ni cobertura inexistente |
| FGA 22 | Observabilidad y smoke checks | script de observabilidad y validaciones actuales |
| FGA 23 | Manifiesto y release candidate | `scripts/generate_fga19_release_manifest.py`, manifiesto regenerado |
| FGA 24 | Retrospectiva/aceptación MVP | `scripts/qualify_fga20_mvp.py`, receipt regenerada y E2E |

Artículos de contexto no numerados de la serie FGA también se revisaron para no atribuirles features que pertenecen a la línea FGA; el artículo SDA modificado previamente quedó fuera de los cambios.

## Implementación → artículo

| Área implementada | Artículo donde se explica | Comprobación inversa |
|---|---|---|
| walking skeleton y contratos | FGA 00–02 | rutas, modelos y tests aparecen en la secuencia inicial |
| ingestión y grafo | FGA 03–05 | importadores, normalización, claims y scoring tienen cobertura acumulada |
| Academy y onboarding | FGA 06–07 y FGA 17 | journeys de frontend/E2E y contratos backend |
| selección, narrativa y panel | FGA 08, 14–16 | selección, paneles, radio y timing están documentados y testeados |
| accesibilidad, audio y responsive | FGA 09–10 | validaciones frontend, E2E y assets de interfaz |
| resolución canónica | FGA 11–13 y FGA 24 | 13 casos canónicos, regresión específica y aceptación MVP |
| Genie local | FGA 18 | prompts, contrato y pruebas de proveedor local |
| Genie Databricks | FGA 19 | receipt remota y validación de herencia; la evidencia cloud sigue parcialmente `REVIEW` |
| SQLite y estado local | FGA 20 | tests de persistencia y E2E |
| observabilidad | FGA 22 | smoke script y sección correspondiente del README |
| release | FGA 23 | generador de manifiesto y JSON actual |
| aceptación/retrospectiva MVP | FGA 24 | script de cualificación, receipt y E2E |

No se detectó una funcionalidad nueva en el código consolidado que carezca de una ubicación editorial razonable. En los casos donde el código procede de una rama histórica con numeración distinta, el README y esta matriz declaran la correspondencia editorial en vez de falsear el número de la rama.

## Auditoría de ramas históricas

Cada rama remota se probó en un worktree temporal contra el conjunto de tests que existía en ese snapshot. Los worktrees temporales se eliminaron al finalizar; solo queda el worktree principal.

| Rama | Resultado del snapshot | Observación |
|---|---:|---|
| FGA-00 | 11 passed | gobernanza base |
| FGA-01 | 24 passed, 1 failed | faltaba `/api/v1/health/live` en ese snapshot antiguo |
| FGA-02 | 34 passed | correcto en su alcance |
| FGA-03 | 14 passed | correcto en su alcance |
| FGA-04 | 20 passed | correcto en su alcance |
| FGA-05 | 66 passed | correcto en su alcance |
| FGA-06 | 10 passed | correcto en su alcance |
| FGA-07 | 32 passed | correcto en su alcance |
| FGA-08 | 12 passed | correcto en su alcance |
| FGA-09 | 28 passed | correcto en su alcance |
| FGA-10 | 17 passed | correcto en su alcance |
| FGA-11 | 11 passed | correcto en su alcance |
| FGA-12 | 8 passed | correcto en su alcance |
| FGA-13 | 9 passed | correcto en su alcance |
| FGA-14 | 8 passed | correcto en su alcance |
| FGA-15 | 5 passed | correcto en su alcance |
| FGA-16 | 2 passed | el snapshot aún no contenía `tests/iteration_16_radio` |
| FGA-17 | 1 failed | `NameError: _legacy_case` en adaptador legacy; además faltaba el directorio radio esperado por el runner acumulado |
| FGA-18 | 3 passed, 1 error | mismo `NameError: _legacy_case` al arrancar la app |
| FGA-19 | 6 passed | pruebas de la rama histórica de Genie |
| FGA-20 | 3 passed, 1 error | mismo `NameError: _legacy_case` |
| FGA-21 | 4 passed, 3 errors | mismo `NameError: _legacy_case` |
| FGA-22 | 9 passed | correcto en su alcance |
| FGA-23 | 12 passed, 1 failed | aserción histórica esperaba 2 páginas; el snapshot ya tenía 4 tras consolidar paneles |

Estos fallos se reportan, no se maquillan como cobertura completa. La rama consolidada contiene las correcciones necesarias y su suite actual queda verde.

## Verificación de la rama consolidada

| Puerta | Resultado |
|---|---:|
| Python backend completo | **3.395 passed, 5 skipped** |
| Regresión de resolución canónica | **13 passed** |
| Economía/resolución + gobernanza | **19 passed, 1 skipped** |
| Panel y radio | **12 passed** |
| Frontend typecheck | **pass** |
| Frontend unit tests | **84 passed en 29 archivos** |
| Validación de pantallas | **pass** |
| Frontend build | **pass** |
| Browser E2E | **48 passed** |
| Markdown y owners governance | **0 errores** |
| `git diff --check` | **pass** |

La E2E cubre los 13 bucles canónicos, los dos journeys de Academy, observabilidad, responsive, medios a velocidad humana, launch gate/fullscreen/music, narrativa, novice, accesibilidad, history, transitions y walking skeleton.

## Límites declarados

- Los 5 tests omitidos no se convierten en aprobados por interpretación.
- La receipt de Genie Databricks conserva resultados remotos con estados `PASS` y `REVIEW`; no se afirma que la validación cloud sea equivalente a una ejecución local completa.
- No se volvió a certificar en esta pasada una auditoría visual exhaustiva de todas las imágenes contra cada párrafo; las referencias de assets y las rutas usadas por el juego sí se comprobaron donde formaban parte de los gates ejecutados.
- No se inventa el artículo FGA 21 ni se fuerza una cobertura editorial inexistente.
- La matriz acredita trazabilidad por ubicación y evidencia disponible; no equivale a una prueba formal de que cada frase de un artículo tenga una línea de código.

## Reproducción

Desde la raíz del juego:

```powershell
$env:PYTHONPATH = "src"
python -m pytest -p no:cacheprovider -q
cd frontend
npm run typecheck
npm test -- --run
npm run validate:screens
npm run build
npm run test:e2e
```

Para regenerar la evidencia de release:

```powershell
python scripts/generate_fga19_release_manifest.py `
  --output reports/iteration-19/fga19-release-manifest-audit-2026-12-06.json
python scripts/qualify_fga20_mvp.py `
  --release-manifest reports/iteration-19/fga19-release-manifest-audit-2026-12-06.json `
  --output reports/iteration-20/fga20-mvp-acceptance-current.json
```

## Estado de ramas y worktrees

La auditoría se ejecutó en worktrees temporales para no alterar las ramas históricas. Se eliminaron al terminar y la comprobación final deja únicamente el worktree principal del repositorio del juego. No se usó `reset --hard` ni se sobrescribió el cambio previo del artículo SDA.


