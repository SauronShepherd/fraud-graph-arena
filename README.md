# Fraud Graph Arena

Fraud Graph Arena is a local investigation game built around bounded case
stories, comic introductions, an explorable graph, evidence questions and a
persistent investigation ledger.

## Local-only runtime

The supported development and test runtime is SQLite plus the local deterministic
Genie emulator. Hosted providers, remote qualification commands and container
runtimes are outside the project contract.

```powershell
$env:PYTHONPATH = "src"
python -m fraud_graph_arena.runtime
```

The web application is served by FastAPI and the React bundle in `apps/web`.
Use the scripts in `apps/web/package.json` for typechecking, unit tests and the
production build.

## Quality gates

```powershell
python scripts/validate_no_container_runtime_refs.py
python -m pytest -q
Set-Location apps/web
npm run typecheck
npm test -- --run
npm run build
```

The local guard rejects container-runtime references and rejects reintroducing
the retired hosted-provider name into active web surfaces. Historical audit
material is maintained outside the checkout.

## Game surfaces

- path and case selection;
- short comic pages shown vignette by vignette;
- responsive investigation board with nodes, relationships, dossier and minimap;
- GraphFrames, Zingg and Local Genie investigation modes;
- claims, submission, resolution and reloadable ledger;
- local Test Center and reproducible evidence snapshots.

The authoritative internal QA reports are stored outside this repository in
`C:\ANGEL\Personal\Articles\FGA`.
