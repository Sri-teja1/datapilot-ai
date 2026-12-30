
import streamlit as st
from pathlib import Path

from workflows.migration_workflow import build_workflow


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="🤖",
    layout="wide"
)

st.title("DataPilot AI")
st.subheader("Agentic SQL Migration Assistant")

st.write(
    "Analyze, migrate, validate and automatically "
    "correct SQL queries using Agentic AI."
)

st.divider()


# ==========================================
# 2. SESSION STATE
# ==========================================

if "final_state" not in st.session_state:
    st.session_state.final_state = None

if "execution_history" not in st.session_state:
    st.session_state.execution_history = []


# ==========================================
# 3. MIGRATION SETTINGS
# ==========================================

st.sidebar.header("Migration Settings")

source_dialect = st.sidebar.selectbox(
    "Source SQL Dialect",
    ["Teradata", "Spark SQL", "DuckDB"]
)

target_dialect = st.sidebar.selectbox(
    "Target SQL Dialect",
    ["Spark SQL", "Teradata", "DuckDB"]
)

max_retries = st.sidebar.slider(
    "Maximum Correction Attempts",
    min_value=0,
    max_value=5,
    value=2
)

st.sidebar.divider()

st.sidebar.subheader("Technology Stack")

st.sidebar.markdown("""
- Ollama
- Qwen2.5-Coder
- LangChain
- LangGraph
- SQLGlot
- DuckDB
- Pydantic
""")


# ==========================================
# 4. SQL INPUT
# ==========================================

sample_file = (
    Path(__file__).parent
    / "samples"
    / "legacy_query.sql"
)

sample_sql = sample_file.read_text(
    encoding="utf-8"
)

st.header("Original SQL")

sql = st.text_area(
    "Enter your SQL query",
    value=sample_sql,
    height=300
)

st.info(
    "Local validation currently uses synthetic "
    "customer_transactions data."
)


# ==========================================
# 5. RUN WORKFLOW
# ==========================================

if st.button("Run AI Migration", type="primary"):

    st.session_state.final_state = None
    st.session_state.execution_history = []

    if not sql.strip():

        st.warning("Please enter a SQL query.")

    elif source_dialect == target_dialect:

        st.warning(
            "Please select different source "
            "and target dialects."
        )

    else:

        initial_state = {
            "original_sql": sql,
            "source_dialect": source_dialect,
            "target_dialect": target_dialect,
            "analysis": None,
            "migration": None,
            "validation": None,
            "retry_count": 0,
            "max_retries": max_retries
        }

        current_state = initial_state.copy()

        with st.status(
            "Running Agentic AI workflow...",
            expanded=True
        ) as status:

            try:

                workflow = build_workflow()

                for event in workflow.stream(
                    initial_state,
                    stream_mode="updates"
                ):

                    for node_name, update in event.items():

                        current_state.update(update)

                        if node_name == "analysis":

                            message = (
                                "Analysis Agent: "
                                "SQL analysis completed."
                            )

                        elif node_name == "migration":

                            message = (
                                "Migration Agent: "
                                "SQL migration generated."
                            )

                        elif node_name == "validation":

                            validation = update["validation"]

                            if validation.passed:

                                message = (
                                    "Validation Agent: "
                                    "Local validation passed."
                                )

                            else:

                                message = (
                                    "Validation Agent: "
                                    "Validation failed."
                                )

                        elif node_name == "correction":

                            attempt = current_state[
                                "retry_count"
                            ]

                            message = (
                                f"Correction Agent: "
                                f"Attempt {attempt} completed."
                            )

                        else:

                            message = (
                                f"{node_name} completed."
                            )

                        st.write(message)

                        st.session_state.execution_history.append(
                            message
                        )

                st.session_state.final_state = current_state

                if current_state["validation"].passed:

                    status.update(
                        label="Local validation passed",
                        state="complete",
                        expanded=False
                    )

                else:

                    status.update(
                        label="Migration requires human review",
                        state="error",
                        expanded=True
                    )

            except Exception as error:

                status.update(
                    label="Workflow execution failed",
                    state="error"
                )

                st.error(f"Workflow failed: {error}")
                st.info("Check that Ollama is running and the configured model is installed.")


# ==========================================
# 6. DISPLAY RESULTS
# ==========================================

if st.session_state.final_state is not None:

    result = st.session_state.final_state

    analysis = result["analysis"]
    migration = result["migration"]
    validation = result["validation"]

    st.divider()
    st.header("Migration Results")

    if validation.passed:

        st.success(
            "Migration passed local validation. "
            "Human review is still required."
        )

    else:

        st.error(
            "Migration failed validation. "
            "Human intervention is required."
        )

    # Summary metrics

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Validation",
        "Passed" if validation.passed else "Failed"
    )

    col2.metric(
        "Correction Attempts",
        result["retry_count"]
    )

    col3.metric(
        "Original Rows",
        validation.original_row_count
    )

    col4.metric(
        "Migrated Rows",
        validation.migrated_row_count
    )

    st.caption(
        f'{result["source_dialect"]} '
        f'→ {result["target_dialect"]}'
    )

    # SQL comparison

    st.subheader("SQL Comparison")

    left, right = st.columns(2)

    with left:

        st.markdown("**Original SQL**")

        st.code(
            result["original_sql"],
            language="sql"
        )

    with right:

        st.markdown("**Migrated SQL**")

        st.code(
            migration.migrated_sql,
            language="sql"
        )

    # Detailed reports

    analysis_tab, migration_tab, validation_tab, history_tab = (
        st.tabs([
            "SQL Analysis",
            "Migration Details",
            "Validation Report",
            "Execution History"
        ])
    )

    with analysis_tab:

        st.subheader("SQL Analysis")

        st.json(
            analysis.model_dump()
        )

    with migration_tab:

        st.subheader("Migration Details")

        st.json(
            migration.model_dump(
                exclude={"migrated_sql"}
            )
        )

    with validation_tab:

        st.subheader("Validation Checks")

        checks = {
            "SQL Syntax and Translation":
                validation.syntax_valid,

            "Database Execution":
                validation.execution_successful,

            "Output Columns":
                validation.columns_match,

            "Query Results":
                validation.results_match
        }

        for name, passed in checks.items():

            if passed:
                st.success(f"{name}: Passed")
            else:
                st.error(f"{name}: Failed")

        if validation.issues:

            st.subheader("Detected Issues")

            for issue in validation.issues:
                st.warning(issue)

        st.json(
            validation.model_dump()
        )

    with history_tab:

        st.subheader("Agent Execution History")

        for index, message in enumerate(
            st.session_state.execution_history,
            start=1
        ):

            st.write(f"{index}. {message}")

st.divider()
st.caption("Developed by Sri Teja Kale")
