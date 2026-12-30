
from collections import Counter

from models.schemas import SQLValidation
from tools.sql_tools import (
    translate_to_duckdb,
    create_test_database,
    execute_query
)


def validate_sql(
    original_sql: str,
    migrated_sql: str,
    source_dialect: str,
    target_dialect: str
) -> SQLValidation:

    validation = SQLValidation()

    # Step 1: Parse and translate both queries
    try:
        original_query = translate_to_duckdb(
            original_sql,
            source_dialect
        )

        migrated_query = translate_to_duckdb(
            migrated_sql,
            target_dialect
        )

        validation.syntax_valid = True

    except Exception as error:
        validation.issues.append(
            f"SQL parsing or translation failed: {error}"
        )
        return validation

    # Step 2: Execute both queries
    connection = None

    try:
        connection = create_test_database()

        original_columns, original_rows = execute_query(
            connection,
            original_query
        )

        migrated_columns, migrated_rows = execute_query(
            connection,
            migrated_query
        )

        validation.execution_successful = True

        validation.original_columns = original_columns
        validation.migrated_columns = migrated_columns

        validation.original_row_count = len(original_rows)
        validation.migrated_row_count = len(migrated_rows)

        # Step 3: Compare output columns
        validation.columns_match = (
            original_columns == migrated_columns
        )

        if not validation.columns_match:
            validation.issues.append(
                f"Column mismatch. "
                f"Expected: {original_columns}. "
                f"Received: {migrated_columns}."
            )

        # Step 4: Compare result records
        validation.results_match = (
            Counter(original_rows)
            == Counter(migrated_rows)
        )

        if not validation.results_match:
            validation.issues.append(
                "Original and migrated query results differ."
            )

        # Step 5: Calculate final validation status
        validation.passed = all([
            validation.syntax_valid,
            validation.execution_successful,
            validation.columns_match,
            validation.results_match
        ])

    except Exception as error:
        validation.issues.append(
            f"SQL execution failed: {error}"
        )

    finally:
        if connection is not None:
            connection.close()

    return validation
