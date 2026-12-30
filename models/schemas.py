
from typing import Literal
from pydantic import BaseModel, Field


class SQLAnalysis(BaseModel):

    summary: str = Field(
        description="A simple explanation of what the SQL query does"
    )

    tables: list[str] = Field(
        description="Tables referenced in the SQL query"
    )

    columns: list[str] = Field(
        description="Columns referenced in the SQL query"
    )

    filters: list[str] = Field(
        description="Filtering conditions used in the query"
    )

    complexity: Literal["low", "medium", "high"] = Field(
        description="Estimated complexity of the SQL query"
    )

    migration_challenges: list[str] = Field(
        description="Potential issues when migrating to the target dialect"
    )

    security_concerns: list[str] = Field(
        description="Potential security or sensitive data concerns"
    )


class SQLMigration(BaseModel):

    migrated_sql: str = Field(
        description="Converted SQL for the target dialect"
    )

    changes_made: list[str] = Field(
        description="Explanation of the changes made during migration"
    )

    assumptions: list[str] = Field(
        description="Assumptions made during SQL migration"
    )

    warnings: list[str] = Field(
        description="Potential issues requiring further review"
    )

    confidence: Literal["low", "medium", "high"] = Field(
        description="Model's estimated confidence in the migration"
    )


class SQLValidation(BaseModel):

    syntax_valid: bool = False

    execution_successful: bool = False

    columns_match: bool = False

    results_match: bool = False

    original_columns: list[str] = Field(
        default_factory=list
    )

    migrated_columns: list[str] = Field(
        default_factory=list
    )

    original_row_count: int = 0

    migrated_row_count: int = 0

    issues: list[str] = Field(
        default_factory=list
    )

    passed: bool = False
