from pathlib import Path
from unittest.mock import patch

from agents.validation_agent import validate_sql
from models.schemas import SQLAnalysis, SQLMigration
from workflows.migration_workflow import build_workflow

QUERY = (Path(__file__).parents[1] / "samples" / "legacy_query.sql").read_text()
CORRECT = """
WITH ranked AS (
    SELECT customer_id, transaction_id, transaction_amount, transaction_date,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY transaction_date DESC) AS transaction_rank
    FROM customer_transactions
    WHERE transaction_amount > 1000
)
SELECT customer_id, transaction_id, transaction_amount, transaction_date, transaction_rank
FROM ranked WHERE transaction_rank = 1
"""
BAD = CORRECT.replace("transaction_amount > 1000", "transaction_amount > 2000")

def test_equivalent_sql():
    result = validate_sql(QUERY, CORRECT, "Teradata", "Spark SQL")
    assert result.passed, result.issues
    assert result.original_row_count == 4

def test_different_results_and_unsafe_statements():
    assert not validate_sql(QUERY, BAD, "Teradata", "Spark SQL").passed
    assert not validate_sql(QUERY, "DROP TABLE customer_transactions", "Teradata", "Spark SQL").syntax_valid

def test_correction_loop():
    analysis = SQLAnalysis(summary="Latest transactions", tables=["customer_transactions"],
                           columns=[], filters=[], complexity="medium",
                           migration_challenges=[], security_concerns=[])
    def migration(sql):
        return SQLMigration(migrated_sql=sql, changes_made=[], assumptions=[], warnings=[], confidence="high")
    with patch("workflows.migration_workflow.analyze_sql", return_value=analysis), \
         patch("workflows.migration_workflow.migrate_sql", return_value=migration(BAD)), \
         patch("workflows.migration_workflow.correct_sql", return_value=migration(CORRECT)):
        result = build_workflow().invoke({"original_sql": QUERY, "source_dialect": "Teradata",
            "target_dialect": "Spark SQL", "analysis": None, "migration": None,
            "validation": None, "retry_count": 0, "max_retries": 2})
    assert result["validation"].passed
    assert result["retry_count"] == 1
