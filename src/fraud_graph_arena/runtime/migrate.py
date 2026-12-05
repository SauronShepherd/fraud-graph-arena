"""SQLite migration composition root."""

from fraud_graph_arena.config import Settings
from fraud_graph_arena.case_resolution.repository import SqliteSubmissionRepository
from fraud_graph_arena.economy.repository import SqliteLedgerRepository
from fraud_graph_arena.entity_resolution.repository import SqliteEntityResolutionRepository
from fraud_graph_arena.investigation_commands.adapters.sqlite import SqliteInvestigationCommandRepository
from fraud_graph_arena.rounds.adapters.sqlite import SqliteRoundRepository
from fraud_graph_arena.storage import LakebaseDatabase


def run(settings: Settings | None = None) -> int:
    resolved = settings or Settings(runtime_role="MIGRATE")
    if resolved.round_repository == "lakebase":
        database = LakebaseDatabase(resolved.lakebase_url)
        from fraud_graph_arena.economy.lakebase_repository import LakebaseLedgerRepository
        from fraud_graph_arena.case_resolution.lakebase_repository import LakebaseSubmissionRepository
        from fraud_graph_arena.entity_resolution.lakebase_repository import LakebaseEntityResolutionRepository
        from fraud_graph_arena.investigation_commands.adapters.lakebase import LakebaseInvestigationCommandRepository
        from fraud_graph_arena.rounds.adapters.lakebase import LakebaseRoundRepository
        LakebaseRoundRepository(database)
        LakebaseLedgerRepository(database)
        LakebaseSubmissionRepository(database)
        LakebaseInvestigationCommandRepository(database)
        LakebaseEntityResolutionRepository(database)
        return 0
    path = resolved.sqlite_path
    SqliteRoundRepository(path)
    SqliteLedgerRepository(path)
    SqliteSubmissionRepository(path)
    SqliteInvestigationCommandRepository(path)
    SqliteEntityResolutionRepository(path)
    return 0
