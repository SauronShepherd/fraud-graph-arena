# Estado y mantenimiento del repositorio

**Fecha de la medición:** 2026-12-06<br>
**Repositorio:** `fraud-graph-arena`<br>
**Rama activa:** `fga-18-genie-databricks`<br>
**Commit consolidado:** `e7ea537`

## Qué ocupaba el espacio

La mayor parte del tamaño no procedía de código temporal:

| Área | Tamaño aproximado | Naturaleza |
|---|---:|---|
| `apps/web/dist` antes de limpiar | 1,43 GB | build frontend regenerable, ignorado por Git |
| `.git` antes de compactar | 1,28 GB | objetos históricos y objetos sueltos acumulados por auditorías/worktrees |
| `apps/web/public/assets/legacy` | 1,46 GB | imágenes y audio versionados del juego |
| `apps/web/node_modules` | 133 MB | dependencias locales de frontend |
| `.venv` | 47 MB | entorno local de Python |

La conclusión es importante: los assets legacy son contenido del producto y no
deben tratarse como basura. El build `dist`, los caches y los objetos Git
huérfanos sí eran regenerables o prescindibles.

## Limpieza realizada

Se eliminaron únicamente artefactos locales regenerables:

- `apps/web/dist`;
- `.fga` y sus bases SQLite/receipts temporales;
- `apps/web/test-results`, `playwright-report` y `*.tsbuildinfo`;
- `.pytest_cache`, `build`, `qualification/.vite`, `qualification/dist`;
- `__pycache__`, `*.egg-info` y bytecode generado;
- worktrees temporales registrados por Git;
- objetos Git huérfanos tras expirar reflogs y ejecutar `git gc --prune=now`.

Se conservaron `apps/web/node_modules`, `.venv` y `.idea` porque son
dependencias/configuración local útil para volver a ejecutar el proyecto sin
reinstalación. Los assets versionados y los datos de casos tampoco se tocaron.

Después de la limpieza:

- workspace aproximado: **2,63 GB**;
- `.git`: **765 MB** en un único pack;
- `git count-objects`: cero objetos sueltos y cero basura;
- `git fsck --full --unreachable --no-reflogs`: sin objetos inalcanzables;
- worktrees: únicamente el worktree principal.

Los tamaños son una medición fechada, no un contrato: un build, una suite E2E
o una reinstalación de dependencias volverá a crear salidas ignoradas.

## Ramas y propagación

La rama activa estaba cinco commits por delante de su remoto. Se publicaron
todos los commits revisados:

| Repositorio | Rama | Commit remoto |
|---|---|---|
| `fraud-graph-arena` | `fga-18-genie-databricks` | `e7ea537` |
| `fraud-graph-arena` | `Iteration-02` | `e7ea537` mediante fast-forward |
| `articles` | `fga-18-genie-databricks` | `885ff61` |
| `angelic-assets` | `fga-18-genie-databricks` | `80b0350` |

Las ramas remotas `FGA-00` … `FGA-23` y `archive/*` se conservaron porque
representan snapshots históricos usados por los informes de trazabilidad. No
son worktrees temporales ni ramas locales abandonadas. No se propagaron cambios
hacia ellas para no reescribir el historial de cada iteración.

## Estado de cambios ajenos al juego

El repositorio de artículos conserva una modificación SDA preexistente en
`src/content/articles/sda/06-detecting-primary-keys-foreign-keys-and-join-relationships.md`.
No se incluyó en el commit ni se sobrescribió porque no pertenecía a esta
limpieza ni había sido revisada como parte de la entrega FGA.

## Limpieza reproducible

Antes de borrar cualquier salida ignorada, revisar siempre el inventario:

```powershell
git clean -ndX
```

Después, limitar la limpieza a rutas regenerables conocidas. Por ejemplo:

```powershell
git clean -fXd -- apps/web/dist apps/web/test-results apps/web/playwright-report
git clean -fXd -- .pytest_cache build qualification/dist qualification/.vite
git clean -fXd -- src/fraud_graph_arena tests scripts
git gc --prune=now
```

No ejecutar `git clean -fdX` sin revisar antes las exclusiones: podría borrar
dependencias locales (`node_modules`, `.venv`) y configuración del IDE.
