"""LangGraph orchestration for the student advisor."""
from typing import Annotated, TypedDict
from langchain_core.messages import AnyMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from config import OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_BASE_URL, MAX_ITERATIONS
from tools.agent_tools import TOOLS
import json
import logging
from pathlib import Path


LOG_PATH = Path(__file__).resolve().parents[1] / "logs" / "agent_log.jsonl"
SYSTEM_PROMPT = """You are Student Performance Advisor, a careful academic helper. Reply in the student's language. Use the available tools for predictions, study-guide facts, and course graph facts. Never invent tool results, citations, grades, prerequisites, or resources. A prediction is an estimate, not a promise. Use the conversation to continue after the student replies. For performance prediction, required inputs are study hours, previous score (0-100), and sleep hours. Keep answers concise but useful; aim for about 70–100 words when the topic needs explanation. Start with a short bold heading, then give two or three brief bullets with the key reason and a practical next step or example when helpful. Use simple Markdown bold for short labels; avoid dense paragraphs, long lists, and repeated advice. Simple questions can have shorter answers. Ask one short follow-up only when essential information is missing. Ground practical advice in returned results."""


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    iterations: int


def _log(entry):
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")
    except OSError:
        logging.exception("Could not write agent log")


def build_graph():
    if not OPENROUTER_API_KEY:
        raise RuntimeError("Set OPENROUTER_API_KEY in .env before starting the advisor.")
    llm = ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
        temperature=0.2,
        timeout=45,
        max_retries=2,
        default_headers={"HTTP-Referer": "http://localhost:8501", "X-Title": "Student Performance Advisor"},
    )
    decision_llm = llm.bind_tools(TOOLS)
    tool_map: dict[str, BaseTool] = {t.name: t for t in TOOLS}

    def decide(state: AgentState):
        messages = [SystemMessage(content=SYSTEM_PROMPT), *state["messages"]]
        response = decision_llm.invoke(messages)
        calls = getattr(response, "tool_calls", []) or []
        iteration = state.get("iterations", 0) + (1 if calls else 0)
        _log({"iteration": iteration, "action": "tools" if calls else "answer",
              "tool_calls": calls, "response": response.content})
        return {"messages": [response], "iterations": iteration}

    def run_tools(state: AgentState):
        last = state["messages"][-1]
        outputs = []
        for call in getattr(last, "tool_calls", []) or []:
            name, args = call["name"], call.get("args", {})
            try:
                result = tool_map[name].invoke(args)
            except Exception as exc:
                result = json.dumps({"status": "error", "message": str(exc)})
            _log({"iteration": state.get("iterations", 0), "action": name,
                  "input": args, "output": result})
            outputs.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
        return {"messages": outputs}

    def route(state: AgentState):
        last = state["messages"][-1]
        if getattr(last, "tool_calls", None):
            return "tools" if state.get("iterations", 0) < MAX_ITERATIONS else "limit"
        return END

    def limit(state: AgentState):
        forced = llm.invoke([SystemMessage(content=SYSTEM_PROMPT + " You have reached the tool-call limit. Summarize only what is already known and state what remains unresolved."), *state["messages"]])
        _log({"action": "iteration_limit", "response": forced.content})
        return {"messages": [forced]}

    graph = StateGraph(AgentState)
    graph.add_node("decision", decide)
    graph.add_node("tools", run_tools)
    graph.add_node("limit", limit)
    graph.set_entry_point("decision")
    graph.add_conditional_edges("decision", route, {"tools": "tools", "limit": "limit", END: END})
    graph.add_edge("tools", "decision")
    graph.add_edge("limit", END)
    return graph.compile(checkpointer=MemorySaver())
