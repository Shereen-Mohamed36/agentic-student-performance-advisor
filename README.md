# 🎓 Student Performance Advisor — Agentic AI System

An intelligent academic advising assistant built with **LangGraph** that dynamically orchestrates **Machine Learning**, **Vector RAG (ChromaDB)**, and **Graph Knowledge Base (Neo4j)** tools to predict student performance, identify course prerequisites, and recommend personalized study strategies.

> **Course:** Introduction to Data Science — Agentic AI Project (Project 5)

---

## System Architecture & Workflow

The agent operates as a stateful **LangGraph** loop capped at **5 iterations** per user query:
1. **LLM Node:** Analyzes the student's request and conversation history, decides whether to invoke a tool, ask a clarifying question, or generate a final answer.
2. **Tool Node:** Executes the chosen tool (`ML Regression`, `ChromaDB Search`, or `Neo4j Graph Query`) with structured JSON outputs and graceful error handling.
3. **Conditional Edges:** Routes execution dynamically—stopping early once sufficient information is gathered, or forcing a summarized response if the 5-iteration limit is reached.



---

## Core Tools & Capabilities

| Tool | Technology | Purpose |
| :--- | :--- | :--- |
| **1. Performance Predictor** | `Scikit-Learn` (Regression) | Predicts expected exam scores based on study hours, attendance, and past grades, and simulates *"what-if"* improvement scenarios. |
| **2. Study Guide Retriever** | `ChromaDB` + `HuggingFace Embeddings` | Performs semantic search across academic study guides (Pomodoro, Active Recall, Spaced Repetition, Exam Prep). |
| **3. Course Knowledge Graph** | `Neo4j` (Cypher) | Maps relationships between courses, prerequisites (`REQUIRES`), covered topics (`COVERS`), and curated learning resources (`RECOMMENDED_RESOURCE`). |

---

## 📂 Repository Structure

```text
├── data/               # Raw datasets and educational study guide documents
├── artifacts/          # Saved ML model (.pkl), ChromaDB store, and Neo4j Cypher script
├── tools/              # Independent Python tool implementations 
├── agent/              # LangGraph state, nodes, routing logic, and iteration counter 
├── scripts/            # Data preparation, model training, and embedding scripts
├── docs/               # Architecture diagram, Neo4j graph visual, and execution test logs
├── main.py             # Interactive CLI / Chat interface
└── requirements.txt    # Project dependencies
