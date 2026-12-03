# Student Performance Advisor — Phase 2 / Step 1: LangChain Tools

This folder wraps the **actual Phase 1** components in three callable LangChain tools.

## Files

- `01_LangChain_Tools.ipynb` — short instructional notebook with tests
- `agent_tools.py` — reusable `@tool` wrappers imported by the notebook and future LangGraph agent
- `phase1/chroma/study_db.py` and `phase1/chroma/chroma_db/` — original ChromaDB retrieval/database
- `phase1/neo4j_tool.py` — original Neo4j query logic with credentials moved to environment variables
- `models/performance_regression.joblib` — LinearRegression model trained from the original Phase 1 dataset/notebook
- `phase1/ml/Student_Performance.csv` — dataset from user-supplied zip

## Run in VS Code

1. Unzip this package and **Open Folder** `Student_Advisor_LangChain_Tools` in VS Code.
2. Select a Python 3.11 or 3.12 Notebook kernel (or another compatible kernel).
3. Run the `%pip install -r requirements.txt` cell while connected to the internet, then restart the kernel if needed.
4. Run cells in order to load and test the ML and ChromaDB tools.
5. Start your **local Neo4j** server at `neo4j://127.0.0.1:7687`. The notebook **already specifies** `NEO4J_USER=neo4j` and `NEO4J_PASSWORD=12345678`, as requested. The local `.env` file includes the same values so `agent_tools.py` can be imported by future LangGraph modules. No hidden password prompt is used.
6. Test the three tools using `.invoke(...)`. A Neo4j connection cannot be verified unless the server is running and the graph is imported.

## Actual tool interfaces

```python
from agent_tools import predict_performance, search_study_guides, query_course_graph, tools

predict_performance.invoke({"hours_studied": 6, "previous_scores": 75, "sleep_hours": 7})
search_study_guides.invoke({"question": "How do I prevent procrastination?", "top_k": 3})
query_course_graph.invoke({"search_term": "Artificial Intelligence"})
```

All return structured dictionaries (`status`, `tool`, and `data` on success). Errors return a structured `status=error` without crashing the notebook.

## Before implementing LangGraph

Each wrapper is now a LangChain tool and can be passed to a tool-calling LLM with `llm.bind_tools(tools)` and executed in a LangGraph `ToolNode(tools)`.

**Important:** This deliverable wraps the three tools; it does not implement LangGraph or connect to an LLM yet.

## Data notes

- The ML target is **Performance Index**, not `G3`.
- Real ML features are **Hours Studied, Previous Scores, Sleep Hours**.
- Chroma collection is `study_guides` (10 source text documents).
- Neo4j query uses `Course`, `Topic`, `Resource` labels and `REQUIRES`, `COVERS`, `RECOMMENDED_RESOURCE` relationships.
- The Neo4j server and graph data are **not included**. The connection credentials **are included in plaintext in the notebook and `.env`**, at the user's request. **Do not post or commit these files publicly. Change the password before sharing externally.**

## Official references

- https://docs.langchain.com/oss/python/langchain/tools
- https://docs.trychroma.com/
- https://neo4j.com/docs/python-manual/current/
