#!/usr/bin/env python3
"""TaskPulse Database Microservice (Port 5103) — Manages Todos & Meetings in SQLite."""
import os
import shutil
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import FastAPI, Body, HTTPException

PORT = int(os.environ.get("DB_SERVICE_PORT", "5103"))
DB_PATH = os.environ.get("TASKPULSE_DB_PATH", "/tmp/taskpulse_app.db")
LOGS: List[Dict[str, str]] = []

app = FastAPI(title="TaskPulse Database Microservice", version="1.0.0")


def log_event(level: str, msg: str):
    LOGS.append({"ts": datetime.now(timezone.utc).isoformat(), "level": level, "service": "taskpulse-db", "message": msg})
    if len(LOGS) > 200:
        del LOGS[:-200]


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'OPEN',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                scheduled_time TEXT NOT NULL,
                owner TEXT NOT NULL DEFAULT 'team',
                created_at TEXT NOT NULL
            );
        """)
    log_event("INFO", f"Database microservice initialized SQLite schema at {DB_PATH}")


init_db()


@app.get("/health")
def health():
    with get_conn() as conn:
        todos_c = conn.execute("SELECT COUNT(*) FROM todos").fetchone()[0]
        meets_c = conn.execute("SELECT COUNT(*) FROM meetings").fetchone()[0]
    return {"status": "ok", "service": "taskpulse-db", "todos": todos_c, "meetings": meets_c}


@app.get("/logs")
def get_logs(tail: int = 50):
    return {"service": "taskpulse-db", "logs": LOGS[-tail:]}


@app.get("/db/todos")
def list_todos():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM todos ORDER BY id DESC").fetchall()]


@app.post("/db/todos")
def create_todo(payload: Dict[str, Any] = Body(...)):
    title = (payload.get("title") or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="title is required")
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO todos (title, status, created_at) VALUES (?, ?, ?)", (title, "OPEN", now))
        tid = cur.lastrowid
    log_event("INFO", f"Inserted todo #{tid}: {title}")
    return {"id": tid, "title": title, "status": "OPEN", "created_at": now}


@app.delete("/db/todos/{todo_id}")
def delete_todo(todo_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    log_event("INFO", f"Deleted todo #{todo_id}")
    return {"deleted": todo_id}


@app.get("/db/meetings")
def list_meetings():
    with get_conn() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM meetings ORDER BY id DESC").fetchall()]


@app.post("/db/meetings")
def create_meeting(payload: Dict[str, Any] = Body(...)):
    title = (payload.get("title") or "").strip()
    sched = (payload.get("scheduled_time") or "Tomorrow 10:00 AM").strip()
    owner = (payload.get("owner") or "devops-team").strip()
    if not title:
        raise HTTPException(status_code=400, detail="title is required")
    now = datetime.now(timezone.utc).isoformat()
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO meetings (title, scheduled_time, owner, created_at) VALUES (?, ?, ?, ?)",
            (title, sched, owner, now),
        )
        mid = cur.lastrowid
    log_event("INFO", f"Scheduled meeting #{mid}: {title} ({sched})")
    return {"id": mid, "title": title, "scheduled_time": sched, "owner": owner, "created_at": now}


@app.post("/db/backup")
def backup_db():
    bak_path = f"{DB_PATH}.backup"
    if os.path.exists(DB_PATH):
        shutil.copy2(DB_PATH, bak_path)
    log_event("INFO", f"Database snapshot written to {bak_path}")
    return {"status": "backed_up", "backup_path": bak_path}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
