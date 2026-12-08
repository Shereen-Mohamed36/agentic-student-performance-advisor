# Student Performance Advisor

Academic advising chat app using LangGraph, OpenRouter, a scikit-learn regression model, ChromaDB study-guide retrieval, and a Neo4j course graph. The interface is served from `static/index.html`.

## Requirements

- Python 3.10+
- An OpenRouter API key. The default model is NVIDIA Nemotron 3.5 Lightning (free).
- Neo4j only if course prerequisite/resource lookup is needed

## Setup

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `OPENROUTER_API_KEY`. Set Neo4j connection values if using graph queries. Never commit `.env`.

Train the performance model from `ML regression/Student_Performance.csv`:

```powershell
python train_model.py
```

The model uses `Hours Studied`, `Previous Scores`, and `Sleep Hours` to estimate `Performance Index` on a 0-100 scale. Training is performed once; the saved artifact is `artifacts/performance_model.joblib`.

Study guides are in `data/documents`. The existing Chroma store is under `artifacts/chroma_db`. Rebuild it after editing the guides:

```powershell
python -m tools.study_db build
```

To enable course graph lookups, start a local Neo4j database and set its credentials in `.env`. Load the bundled sample graph into an empty database with `python -m tools.setup_neo4j`.

## Run the UI

```powershell
python webapp.py
```

Open [http://127.0.0.1:8501](http://127.0.0.1:8501). The chat keeps context per browser conversation. You can delete a conversation from the sidebar; the app asks for confirmation and removes the chat from browser storage and the agent checkpointer. Tool errors are returned to the model as structured results; detailed iteration records are written to `logs/agent_log.jsonl`.

## Project layout

- `webapp.py`: local HTTP server and chat endpoint
- `static/index.html`: Studybud chat interface
- `main.py`: Streamlit fallback interface
- `agent/graph.py`: LangGraph decision/tool loop and session checkpoint
- `tools/performance_tool.py`: training and prediction
- `tools/study_db.py`: ChromaDB indexing and retrieval
- `tools/neo4j_tool.py`: parameterized course graph lookup
- `tools/agent_tools.py`: validated tool interfaces exposed to the agent
- `artifacts/`: model and vector database artifacts
