from __future__ import annotations

import json
import logging
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from agent.graph import build_graph
from config import MAX_ITERATIONS

ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "static" / "index.html"
GRAPH = build_graph()
LOG_PATH = ROOT / "logs" / "webapp.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(filename=LOG_PATH, level=logging.ERROR, encoding="utf-8")


def content_text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in value
        )
    return str(value or "")


def tool_steps(messages):
    steps = []
    pending = {}
    for message in messages:
        if isinstance(message, AIMessage):
            for call in getattr(message, "tool_calls", []) or []:
                pending[call.get("id")] = {
                    "tool": call.get("name", "tool"),
                    "input": call.get("args", {}),
                }
        elif isinstance(message, ToolMessage):
            step = pending.pop(getattr(message, "tool_call_id", None), None)
            if step:
                raw = content_text(message.content)
                try:
                    step["output"] = json.loads(raw)
                except (TypeError, ValueError):
                    step["output"] = raw
                steps.append(step)
    return steps


class Handler(BaseHTTPRequestHandler):
    server_version = "Studybud/1.0"

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urlparse(self.path).path not in ("/", "/index.html"):
            self.send_error(404)
            return
        body = INDEX.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if urlparse(self.path).path != "/api/chat":
            self.send_json(404, {"error": True, "answer": "Route not found."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 16000:
                self.send_json(400, {"error": True, "answer": "Invalid request."})
                return
            data = json.loads(self.rfile.read(length))
            prompt = str(data.get("message", "")).strip()
            thread_id = str(data.get("thread_id", "")).strip()
            if not prompt or len(prompt) > 2000 or not thread_id or len(thread_id) > 100:
                self.send_json(400, {"error": True, "answer": "Enter a valid question and try again."})
                return
            result = GRAPH.invoke(
                {"messages": [HumanMessage(content=prompt)], "iterations": 0},
                config={"configurable": {"thread_id": thread_id}},
            )
            answer = next(
                (content_text(m.content) for m in reversed(result["messages"])
                 if isinstance(m, AIMessage) and m.content),
                "I could not prepare a clear answer. Please rephrase your question.",
            )
            self.send_json(200, {
                "answer": answer,
                "steps": tool_steps(result["messages"]),
                "iterations": result.get("iterations", 0),
                "max_iterations": MAX_ITERATIONS,
                "error": False,
            })
        except Exception as exc:
            logging.exception("Chat request failed")
            error_type = type(exc).__name__.lower()
            error_text = str(exc).lower()
            if "timeout" in error_type or "timed out" in error_text:
                message = "The AI model took too long to respond. Please try again."
            elif "connection" in error_type or "connection" in error_text:
                message = "Could not reach OpenRouter. Check your internet connection and try again."
            else:
                message = "The assistant hit an unexpected error. Please try again."
            self.send_json(200, {
                "answer": message,
                "steps": [], "iterations": 0, "max_iterations": MAX_ITERATIONS,
                "error": True,
            })

    def do_DELETE(self):
        if urlparse(self.path).path != "/api/chat":
            self.send_json(404, {"error": True, "answer": "Route not found."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 2000:
                self.send_json(400, {"error": True, "answer": "Invalid request."})
                return
            data = json.loads(self.rfile.read(length))
            thread_id = str(data.get("thread_id", "")).strip()
            if not thread_id or len(thread_id) > 100:
                self.send_json(400, {"error": True, "answer": "Invalid chat ID."})
                return
            GRAPH.checkpointer.delete_thread(thread_id)
            self.send_json(200, {"deleted": True})
        except Exception:
            logging.exception("Chat deletion failed")
            self.send_json(500, {"error": True, "answer": "Could not delete this chat. Please try again."})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    print("Studybud is running at http://127.0.0.1:8501")
    ThreadingHTTPServer(("127.0.0.1", 8501), Handler).serve_forever()
