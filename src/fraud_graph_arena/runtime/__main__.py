import os

from fraud_graph_arena.config import RuntimeRole, Settings


def main() -> int:
    settings = Settings()
    if settings.runtime_role == RuntimeRole.WEB:
        import uvicorn

        host = os.getenv("DATABRICKS_APP_HOST", settings.host)
        port = int(os.getenv("DATABRICKS_APP_PORT", os.getenv("PORT", settings.port)))
        uvicorn.run("fraud_graph_arena.runtime.web:app", host=host, port=port)
        return 0
    if settings.runtime_role == RuntimeRole.MAINTENANCE:
        from .maintenance import run
    elif settings.runtime_role == RuntimeRole.EVALUATOR:
        from .evaluator import run
    else:
        from .migrate import run
    return run(settings)


raise SystemExit(main())
