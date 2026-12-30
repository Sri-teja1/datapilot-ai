# DataPilot AI

**Agentic SQL migration with executable validation**

[![CI](https://github.com/Sri-teja1/datapilot-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Sri-teja1/datapilot-ai/actions/workflows/ci.yml)

`Python` · `LangGraph` · `Streamlit` · `Ollama` · `DuckDB`

[Overview](#overview) · [Architecture](#architecture) · [Local setup](#local-setup) · [Verification](#verification)

## Overview

DataPilot AI assists with legacy SQL modernization. It analyzes queries, translates them to a selected target dialect, executes validation against synthetic sample data, and retries corrections when validation fails.

**Status:** Local development; cloud deployment planned.

## Features

- Multi-agent analysis, migration, validation and correction workflow
- Side-by-side SQL comparison with agent execution history
- Teradata, Spark SQL and DuckDB dialect support
- Syntax, result columns, row counts and row-multiset validation
- Bounded correction loop and a final migration report

## Tech stack

| Layer | Technology |
| :--- | :--- |
| Interface | Streamlit |
| Orchestration | LangGraph, LangChain |
| Model | Qwen2.5-Coder via Ollama |
| SQL tools | SQLGlot, DuckDB |
| Verification | pytest, GitHub Actions |

## Architecture

```mermaid
flowchart LR
    A[SQL input] --> B[Analysis agent]
    B --> C[Migration agent]
    C --> D[SQLGlot and DuckDB validation]
    D -->|Matches| E[Migration report]
    D -->|Retries remain| F[Correction agent]
    F --> D
    D -->|Retries exhausted| E
```

## Repository structure

```text
datapilot-ai/
├── agents/        # Analysis, migration, validation, correction
├── core/          # LLM configuration
├── models/        # Structured schemas
├── workflows/     # LangGraph state and orchestration
├── tools/         # SQL utilities
├── samples/       # Synthetic data and example SQL
├── tests/         # Automated validation and workflow tests
├── app.py         # Streamlit interface
├── main.py        # CLI entry point
└── requirements.txt
```

## Local setup

Requires Python 3.10+ and [Ollama](https://ollama.com/).

```bash
git clone https://github.com/Sri-teja1/datapilot-ai.git
cd datapilot-ai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen2.5-coder:7b
```

Start Ollama if it is not already running, then launch the app in another terminal:

```bash
ollama serve
# separate terminal: source .venv/bin/activate
streamlit run app.py
```

Open http://localhost:8501. Run the preloaded SQL migration from Teradata to Spark SQL, or use the CLI entry point `python main.py`.

## Configuration

| Variable | Default |
| :--- | :--- |
| `OLLAMA_MODEL` | `qwen2.5-coder:7b` |
| `OLLAMA_BASE_URL` | `http://localhost:11434` |

Run `python check_llm.py` to check connectivity to Ollama.

## Verification

```bash
pip install pytest
python -m pytest -q
```

Checks cover equivalent SQL, different results and unsafe statements, and the correction loop with mocked AI agents. A complete migration using the real model requires Ollama. Review [CI results](https://github.com/Sri-teja1/datapilot-ai/actions).

## Deployment

Planned AWS deployment: containerized application behind HTTPS, with a private Ollama runtime on suitably sized compute or a separately configured hosted model. Authentication, resource limits and cost controls should precede a public demo.

## Limitations

- Only single SELECT queries are accepted for execution.
- Validation uses synthetic data in an in-memory DuckDB database, not a production database.
- Matching sample results do not prove semantic equivalence on all datasets. Review generated SQL before production use.

---

**Developed by Sri Teja Kale** · [Portfolio](https://sri-teja1.github.io/portfolio/) · [LinkedIn](https://www.linkedin.com/in/sritejakale/)
