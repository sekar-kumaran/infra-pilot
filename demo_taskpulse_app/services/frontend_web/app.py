#!/usr/bin/env python3
"""TaskPulse Frontend Web Microservice (Port 5101) — Todo & Meeting UI."""
import os
from datetime import datetime, timezone
from typing import Dict, List
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

PORT = int(os.environ.get("FRONTEND_WEB_PORT", "5101"))
BACKEND_URL = os.environ.get("BACKEND_API_URL", "http://127.0.0.1:5102")
LOGS: List[Dict[str, str]] = []

app = FastAPI(title="TaskPulse Frontend Microservice", version="1.0.0")


def log_event(level: str, msg: str):
    LOGS.append({"ts": datetime.now(timezone.utc).isoformat(), "level": level, "service": "taskpulse-frontend", "message": msg})


log_event("INFO", f"Frontend Web microservice started on :{PORT} -> Backend API {BACKEND_URL}")


@app.get("/health")
def health():
    return {"status": "ok", "service": "taskpulse-frontend", "backend_url": BACKEND_URL}


@app.get("/logs")
def get_logs(tail: int = 50):
    return {"service": "taskpulse-frontend", "logs": LOGS[-tail:]}


@app.get("/", response_class=HTMLResponse)
def index():
    return f"""<!DOCTYPE html>
<html><head><title>TaskPulse — Todo &amp; Meeting Microservices App</title>
<style>body{{font-family:sans-serif;background:#0f172a;color:#f8fafc;max-width:780px;margin:40px auto;padding:20px;}}
.card{{background:#1e293b;padding:18px;border-radius:10px;margin-bottom:16px;}}
input,button{{padding:8px 12px;border-radius:6px;border:1px solid #334155;}}
button{{background:#2563eb;color:#fff;cursor:pointer;border:none;}}</style></head>
<body>
  <h1>TaskPulse — Todo &amp; Meeting Microservices Demo</h1>
  <p>Frontend (:5101) &rarr; Backend API ({BACKEND_URL}) &rarr; Database Service (:5103)</p>
  <div class="card">
    <h3>Todos</h3>
    <input id="todo-in" placeholder="New todo..." />
    <button onclick="addTodo()">Add Todo</button>
    <ul id="todo-list"></ul>
  </div>
  <div class="card">
    <h3>Meetings</h3>
    <input id="meet-in" placeholder="Meeting title..." />
    <button onclick="addMeet()">Schedule Meeting</button>
    <ul id="meet-list"></ul>
  </div>
  <script>
    const API = "{BACKEND_URL}";
    async function load() {{
      const t = await (await fetch(API + "/api/todos")).json();
      document.getElementById("todo-list").innerHTML = t.map(x => "<li>" + x.title + " (" + x.status + ")</li>").join("");
      const m = await (await fetch(API + "/api/meetings")).json();
      document.getElementById("meet-list").innerHTML = m.map(x => "<li>" + x.title + " — " + x.scheduled_time + "</li>").join("");
    }}
    async function addTodo() {{
      await fetch(API + "/api/todos", {{method:"POST", headers:{{"Content-Type":"application/json"}}, body:JSON.stringify({{title:document.getElementById("todo-in").value}})}});
      document.getElementById("todo-in").value = ""; load();
    }}
    async function addMeet() {{
      await fetch(API + "/api/meetings", {{method:"POST", headers:{{"Content-Type":"application/json"}}, body:JSON.stringify({{title:document.getElementById("meet-in").value, scheduled_time:"Today 3:00 PM"}})}});
      document.getElementById("meet-in").value = ""; load();
    }}
    load();
  </script>
</body></html>"""


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
