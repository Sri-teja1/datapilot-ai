
from pathlib import Path

from workflows.migration_workflow import build_workflow


def main():

    print("=" * 50)
    print("DataPilot AI - Agentic SQL Migration")
    print("=" * 50)

    sql_file = (
        Path(__file__).parent
        / "samples"
        / "legacy_query.sql"
    )

    sql = sql_file.read_text(encoding="utf-8")

    print("\nOriginal SQL:")
    print(sql)

    initial_state = {
        "original_sql": sql,
        "source_dialect": "Teradata",
        "target_dialect": "Spark SQL",
        "analysis": None,
        "migration": None,
        "validation": None,
        "retry_count": 0,
        "max_retries": 2
    }

    workflow = build_workflow()

    final_state = workflow.invoke(initial_state)

    print("\n" + "=" * 50)
    print("FINAL MIGRATION REPORT")
    print("=" * 50)

    print("\nAnalysis:")
    print(
        final_state["analysis"].model_dump_json(
            indent=2
        )
    )

    print("\nFinal Migrated SQL:")
    print(final_state["migration"].migrated_sql)

    print("\nValidation Report:")
    print(
        final_state["validation"].model_dump_json(
            indent=2
        )
    )

    print(
        "\nCorrection attempts:",
        final_state["retry_count"]
    )

    if final_state["validation"].passed:
        print("\nSTATUS: LOCAL VALIDATION PASSED")
        print("Human review is still required.")
    else:
        print("\nSTATUS: MIGRATION FAILED")
        print("Human intervention required.")


if __name__ == "__main__":
    main()
