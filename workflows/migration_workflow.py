
from langgraph.graph import StateGraph, START, END

from workflows.state import MigrationState

from agents.analysis_agent import analyze_sql
from agents.migration_agent import migrate_sql
from agents.validation_agent import validate_sql
from agents.correction_agent import correct_sql


def analysis_node(state: MigrationState):

    print("\n[Analysis Agent] Analyzing SQL...")

    analysis = analyze_sql(
        sql=state["original_sql"],
        source_dialect=state["source_dialect"],
        target_dialect=state["target_dialect"]
    )

    return {"analysis": analysis}


def migration_node(state: MigrationState):

    print("\n[Migration Agent] Generating SQL...")

    migration = migrate_sql(
        sql=state["original_sql"],
        source_dialect=state["source_dialect"],
        target_dialect=state["target_dialect"],
        analysis=state["analysis"]
    )

    return {"migration": migration}


def validation_node(state: MigrationState):

    print("\n[Validation Agent] Validating SQL...")

    validation = validate_sql(
        original_sql=state["original_sql"],
        migrated_sql=state["migration"].migrated_sql,
        source_dialect=state["source_dialect"],
        target_dialect=state["target_dialect"]
    )

    print(validation.model_dump_json(indent=2))

    return {"validation": validation}


def correction_node(state: MigrationState):

    attempt = state["retry_count"] + 1

    print(
        f"\n[Correction Agent] "
        f"Correction attempt {attempt}..."
    )

    migration = correct_sql(
        original_sql=state["original_sql"],
        migration=state["migration"],
        validation=state["validation"],
        source_dialect=state["source_dialect"],
        target_dialect=state["target_dialect"]
    )

    return {
        "migration": migration,
        "validation": None,
        "retry_count": attempt
    }


def route_after_validation(state: MigrationState):

    if state["validation"].passed:
        return "finish"

    if state["retry_count"] >= state["max_retries"]:
        return "finish"

    return "correct"


def build_workflow():

    graph = StateGraph(MigrationState)

    graph.add_node("analysis", analysis_node)
    graph.add_node("migration", migration_node)
    graph.add_node("validation", validation_node)
    graph.add_node("correction", correction_node)

    graph.add_edge(START, "analysis")
    graph.add_edge("analysis", "migration")
    graph.add_edge("migration", "validation")

    graph.add_conditional_edges(
        "validation",
        route_after_validation,
        {
            "finish": END,
            "correct": "correction"
        }
    )

    graph.add_edge("correction", "validation")

    return graph.compile()
