
from pathlib import Path

import duckdb
import sqlglot
from sqlglot import exp


DIALECTS = {
    "Teradata": "teradata",
    "Spark SQL": "spark",
    "DuckDB": "duckdb"
}


def translate_to_duckdb(sql: str, dialect: str) -> str:

    source = DIALECTS.get(dialect, dialect.lower())

    statements = sqlglot.parse(sql, read=source)

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    query = statements[0]

    if not isinstance(query, exp.Select):
        raise ValueError("Only SELECT queries are supported.")

    return query.sql(
        dialect="duckdb",
        unsupported_level=sqlglot.ErrorLevel.RAISE
    )


def create_test_database():

    connection = duckdb.connect(
        database=":memory:",
        config={"enable_external_access": "false"}
    )

    data_file = (
        Path(__file__).resolve().parent.parent
        / "samples"
        / "transactions.sql"
    )

    try:
        connection.execute(
            data_file.read_text(encoding="utf-8")
        )
    except Exception:
        connection.close()
        raise

    return connection


def execute_query(connection, sql: str):

    result = connection.execute(sql)

    columns = [
        column[0]
        for column in result.description
    ]

    rows = result.fetchall()

    return columns, rows
