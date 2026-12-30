# DataPilot AI

An agentic SQL migration assistant that analyzes legacy SQL, converts it between dialects, validates output against sample data and attempts corrections when validation fails.

## Architecture

```mermaid
flowchart LR
    A[SQL input] --> B[Analysis agent]
    B --> C[Migration agent]
    C --> D[SQLGlot + DuckDB validation]
    D -->|Matches| E[Migration report]
    D -->|Fails, retries remain| F[Correction agent]
    F --> D
    D -->|Retries exhausted| E
```

- **UI:** Streamlit with side-by-side SQL and agent execution history.
- **Agents:** LangChain, LangGraph and Qwen2.5-Coder through Ollama.
- **Validation:** SQLGlot translation, DuckDB execution, output-column and row-multiset comparison.
- **Dialects:** Teradata, Spark SQL, DuckDB.

## Run locally

Requires Python 3.10+ and [Ollama](https://ollama.com/).

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5-coder:7b
# In a separate terminal, if Ollama isn't already running:
ollama serve
# Launch the app:
streamlit run app.py
```

Open http://localhost:8501. The sample Teradata query is preloaded. Select Spark SQL as the target and run the migration.

Optional configuration: set `OLLAMA_MODEL` and `OLLAMA_BASE_URL` in your environment. Defaults are `qwen2.5-coder:7b` and `http://localhost:11434`.

Run the terminal workflow with `python main.py`. Check your Ollama connection with `python check_llm.py`.

## Tests

```bash
pip install pytest
python -m pytest -q
```

The tests exercise query validation and the migration/correction workflow with mocked AI agents, so CI does not need Ollama.

## Limitations

Only single SELECT queries are accepted for execution. Validation runs on synthetic customer transaction data in an in-memory DuckDB database, not your production system. Matching results on sample data do not prove semantic equivalence for all data. Review generated SQL before using it in production.

---

Developed by Sri Teja Kale
