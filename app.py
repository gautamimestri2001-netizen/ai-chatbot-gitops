"""Small chatbot API that asks a local Ollama model."""
import json
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL = os.getenv("MODEL", "smollm:135m")
METRICS = {"requests": 0, "errors": 0, "seconds": 0.0}

PAGE = b"""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Chatbot</title><h1>AI Chatbot</h1>
<form action="/chat"><input name="q" placeholder="Ask something" required>
<button>Send</button></form>"""


def ask_model(question):
    body = json.dumps({
        "model": MODEL,
        "prompt": question,
        "stream": False,
        "options": {"num_predict": 60},
    }).encode()
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate", data=body,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)["response"].strip()


def metrics_text():
    return (
        "# TYPE chat_requests_total counter\n"
        f"chat_requests_total {METRICS['requests']}\n"
        "# TYPE chat_errors_total counter\n"
        f"chat_errors_total {METRICS['errors']}\n"
        "# TYPE chat_response_seconds_total counter\n"
        f"chat_response_seconds_total {METRICS['seconds']:.3f}\n")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self.reply(200, PAGE, "text/html")
        elif url.path == "/health":
            self.reply_json(200, {"status": "ok"})
        elif url.path == "/metrics":
            self.reply(200, metrics_text().encode(), "text/plain; version=0.0.4")
        elif url.path == "/chat":
            self.chat(parse_qs(url.query).get("q", [""])[0].strip())
        else:
            self.reply_json(404, {"error": "not found"})

    def chat(self, question):
        if not question or len(question) > 500:
            self.reply_json(400, {"error": "q must be 1 to 500 characters"})
            return
        METRICS["requests"] += 1
        start = time.time()
        try:
            self.reply_json(200, {"answer": ask_model(question)})
        except (OSError, KeyError, ValueError):
            METRICS["errors"] += 1
            self.reply_json(502, {"error": "model is not available"})
        finally:
            METRICS["seconds"] += time.time() - start

    def reply_json(self, code, body):
        self.reply(code, json.dumps(body).encode(), "application/json")

    def reply(self, code, data, content_type):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
