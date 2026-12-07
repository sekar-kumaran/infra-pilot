#!/usr/bin/env python3
"""TaskPulse Backend API Microservice (Port 5102) — Talks to DB Microservice (:5103)."""
import os
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import FastAPI, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware

PORT = int(os.environ.get("BACKEND_API_PORT", "5102"))
DB_URL = os.environ.get("DB_SERVICE_URL", "http://127.0.0.1:5103")
STATE = {"healthy": True, "fault_reason": None, "requests_served": 0}
LOGS: List[Dict[str, str]] = []

app = FastAPI(title="TaskPulse Backend API Microservice", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def log_event(level: str, msg: str):
    LOGS.append({"ts": datetime.now(timezone.utc).isoformat(), "level": level, "service": "taskpulse-backend", "message": msg})
    if len(LOGS) > 200:
        del LOGS[:-200]


def db_request(path: str, method: str = "GET", payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(f"{DB_URL}{path}", data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            detail = json.loads(error.read().decode("utf-8")).get("detail", "Database request failed")
        except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
            detail = "Database request failed"
        log_event("ERROR", f"Database upstream returned HTTP {error.code}")
        raise HTTPException(status_code=error.code, detail=detail) from error
    except (urllib.error.URLError, TimeoutError) as error:
        log_event("ERROR", f"Database upstream unavailable: {error}")
        raise HTTPException(status_code=503, detail="Database service unavailable") from error


log_event("INFO", f"Backend API microservice started on :{PORT} -> DB upstream {DB_URL}")


@app.get("/health")
def health():
    if not STATE["healthy"]:
        log_event("ERROR", f"Health check failed: {STATE['fault_reason']}")
        raise HTTPException(status_code=503, detail=f"CRITICAL: {STATE['fault_reason']}")
    try:
        db_h = db_request("/health")
        return {"status": "ok", "service": "taskpulse-backend", "db_status": db_h["status"], "requests_served": STATE["requests_served"]}
    except Exception as e:
        log_event("ERROR", f"Database upstream unreachable: {e}")
        raise HTTPException(status_code=503, detail=f"DB upstream error: {e}")


@app.get("/logs")
def get_logs(tail: int = 50):
    return {"service": "taskpulse-backend", "logs": LOGS[-tail:]}


@app.get("/api/todos")
def get_todos():
    STATE["requests_served"] += 1
    return db_request("/db/todos")


@app.post("/api/todos")
def add_todo(payload: Dict[str, Any] = Body(...)):
    STATE["requests_served"] += 1
    res = db_request("/db/todos", method="POST", payload=payload)
    log_event("INFO", f"Created todo via API: {res['title']}")
    return res


@app.get("/api/meetings")
def get_meetings():
    STATE["requests_served"] += 1
    return db_request("/db/meetings")


@app.post("/api/meetings")
def add_meeting(payload: Dict[str, Any] = Body(...)):
    STATE["requests_served"] += 1
    res = db_request("/db/meetings", method="POST", payload=payload)
    log_event("INFO", f"Created meeting via API: {res['title']}")
    return res


@app.post("/api/fault")
def inject_fault(payload: Dict[str, Any] = Body(default={})):
    reason = payload.get("reason", "Simulated worker thread deadlock (HTTP 503)")
    STATE["healthy"] = False
    STATE["fault_reason"] = reason
    log_event("ERROR", f"FAULT INJECTED: {reason}")
    return {"status": "fault_active", "reason": reason}


@app.post("/api/recover")
def recover_service():
    STATE["healthy"] = True
    STATE["fault_reason"] = None
    log_event("INFO", "Service recovered via InfraPilot / Ansible remediation playbook -> HTTP 200 OK")
    return {"status": "recovered", "service": "taskpulse-backend"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
