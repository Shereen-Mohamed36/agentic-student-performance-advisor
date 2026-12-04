"""Validated tool interfaces exposed to the conversational agent."""
from langchain_core.tools import tool
from tools.performance_tool import predict_performance as _predict
from tools.study_db import retrieve_passages
from tools.neo4j_tool import query_course_graph
import json


@tool
def predict_student_performance(hours_studied: float, previous_scores: float,
                                sleep_hours: float, what_if_study_hours: float | None = None) -> str:
    """Estimate a student's Performance Index (0-100) from weekly/daily study hours, prior score and sleep hours. Ask for missing values first."""
    try:
        return json.dumps({"status": "success", "data": _predict(hours_studied, previous_scores, sleep_hours, what_if_study_hours)})
    except Exception as exc:
        return json.dumps({"status": "error", "message": str(exc)})


@tool
def search_study_guides(query: str, k: int = 3) -> str:
    """Find relevant passages in the local study guides; include their titles and source files."""
    try:
        items = retrieve_passages(query, max(1, min(k, 5)))
        return json.dumps({"status": "success" if items else "not_found", "data": items}, ensure_ascii=False)
    except Exception as exc:
        return json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False)


@tool
def query_learning_graph(search_term: str) -> str:
    """Look up a course by name or code to find prerequisites, covered topics and learning resources. Never invent a course or run arbitrary Cypher."""
    return query_course_graph(search_term)


TOOLS = [predict_student_performance, search_study_guides, query_learning_graph]
