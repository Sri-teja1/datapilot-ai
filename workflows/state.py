
from typing import TypedDict

from models.schemas import (
    SQLAnalysis,
    SQLMigration,
    SQLValidation
)


class MigrationState(TypedDict):

    original_sql: str

    source_dialect: str

    target_dialect: str

    analysis: SQLAnalysis | None

    migration: SQLMigration | None

    validation: SQLValidation | None

    retry_count: int

    max_retries: int
