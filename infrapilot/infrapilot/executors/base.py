"""
InfraPilot v4 — Shared Docker API helpers and utilities.
Used by all tool executors. Never import tool executors here.
"""
import os
import json
import socket
import http.client
import subprocess
import urllib.request
import urllib.error
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class _UnixHTTP(http.client.HTTPConnection):
    def __init__(self, sock_path: str, timeout: int = 3):
        super().__init__("localhost", timeout=timeout)
        self.sock_path = sock_path

    def connect(self):
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(self.timeout)
        s.connect(self.sock_path)
        self.sock = s


def _docker_api_get(path: str) -> Optional[Any]:
    """Queries live Docker Engine API via DOCKER_HOST (TCP/Socat) or /var/run/docker.sock."""
    dh = os.environ.get("DOCKER_HOST", "").strip()
    try:
        if dh.startswith(("http://", "https://")):
            with urllib.request.urlopen(f"{dh.rstrip('/')}{path}", timeout=3.0) as r:
                return json.loads(r.read().decode("utf-8", errors="replace"))
        sock_path = dh[len("unix://"):] if dh.startswith("unix://") else "/var/run/docker.sock"
        if os.path.exists(sock_path):
            conn = _UnixHTTP(sock_path, timeout=3)
            conn.request("GET", path, headers={"Host": "localhost"})
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            conn.close()
            if resp.status == 200:
                return json.loads(raw)
    except Exception:
        return None
    return None


def _docker_api_post(path: str, data: Optional[bytes] = None) -> bool:
    """Executes POST action on live Docker Engine API."""
    dh = os.environ.get("DOCKER_HOST", "").strip()
    try:
        if dh.startswith(("http://", "https://")):
            req = urllib.request.Request(
                f"{dh.rstrip('/')}{path}", method="POST",
                data=data or b"", headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=10.0) as r:
                return r.status in (200, 204)
        sock_path = dh[len("unix://"):] if dh.startswith("unix://") else "/var/run/docker.sock"
        if os.path.exists(sock_path):
            conn = _UnixHTTP(sock_path, timeout=10)
            conn.request("POST", path, body=data or b"", headers={"Host": "localhost", "Content-Type": "application/json"})
            resp = conn.getresponse()
            st = resp.status
            conn.close()
            return st in (200, 204)
    except Exception:
        return False
    return False


def _docker_api_delete(path: str) -> bool:
    """Executes DELETE action on live Docker Engine API."""
    dh = os.environ.get("DOCKER_HOST", "").strip()
    try:
        if dh.startswith(("http://", "https://")):
            req = urllib.request.Request(f"{dh.rstrip('/')}{path}", method="DELETE")
            with urllib.request.urlopen(req, timeout=10.0) as r:
                return r.status in (200, 204)
        sock_path = dh[len("unix://"):] if dh.startswith("unix://") else "/var/run/docker.sock"
        if os.path.exists(sock_path):
            conn = _UnixHTTP(sock_path, timeout=10)
            conn.request("DELETE", path, headers={"Host": "localhost"})
            resp = conn.getresponse()
            st = resp.status
            conn.close()
            return st in (200, 204)
    except Exception:
        return False
    return False


def _docker_api_text(path: str) -> str:
    """Fetches raw text (logs) from Docker Engine API."""
    dh = os.environ.get("DOCKER_HOST", "").strip()
    try:
        if dh.startswith(("http://", "https://")):
            with urllib.request.urlopen(f"{dh.rstrip('/')}{path}", timeout=5.0) as r:
                return r.read().decode("utf-8", errors="replace")
        sock_path = dh[len("unix://"):] if dh.startswith("unix://") else "/var/run/docker.sock"
        if os.path.exists(sock_path):
            conn = _UnixHTTP(sock_path, timeout=5)
            conn.request("GET", path, headers={"Host": "localhost"})
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            conn.close()
            return raw
    except Exception as e:
        return f"Unable to fetch logs: {e}"
    return ""


def _docker_api_post_json(path: str, payload: Any) -> Optional[Any]:
    """POST with JSON body, return parsed JSON response."""
    dh = os.environ.get("DOCKER_HOST", "").strip()
    data = json.dumps(payload).encode("utf-8")
    try:
        if dh.startswith(("http://", "https://")):
            req = urllib.request.Request(
                f"{dh.rstrip('/')}{path}", method="POST",
                data=data, headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=15.0) as r:
                return json.loads(r.read().decode("utf-8", errors="replace"))
        sock_path = dh[len("unix://"):] if dh.startswith("unix://") else "/var/run/docker.sock"
        if os.path.exists(sock_path):
            conn = _UnixHTTP(sock_path, timeout=15)
            conn.request("POST", path, body=data, headers={"Host": "localhost", "Content-Type": "application/json"})
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            conn.close()
            return json.loads(raw)
    except Exception:
        return None
    return None


def _docker_api_post_raw(path: str, payload: Any) -> str:
    """POST with JSON body, return raw string response (for exec/start)."""
    dh = os.environ.get("DOCKER_HOST", "").strip()
    data = json.dumps(payload).encode("utf-8")
    try:
        if dh.startswith(("http://", "https://")):
            req = urllib.request.Request(
                f"{dh.rstrip('/')}{path}", method="POST",
                data=data, headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=20.0) as r:
                return r.read().decode("utf-8", errors="replace")
        sock_path = dh[len("unix://"):] if dh.startswith("unix://") else "/var/run/docker.sock"
        if os.path.exists(sock_path):
            conn = _UnixHTTP(sock_path, timeout=20)
            conn.request("POST", path, body=data, headers={"Host": "localhost", "Content-Type": "application/json"})
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            conn.close()
            return raw
    except Exception as e:
        return f"Execution error: {e}"
    return ""


def _docker_container_exec(cname: str, command: str, cwd: Optional[str] = None) -> Dict[str, Any]:
    """
    Run a shell command inside a named container.
    Uses Docker Engine exec API first, falls back to `docker exec` subprocess.
    """
    payload: Dict[str, Any] = {
        "AttachStdout": True,
        "AttachStderr": True,
        "Tty": True,
        "Cmd": ["sh", "-c", command],
    }
    if cwd and cwd.strip():
        payload["WorkingDir"] = cwd.strip()

    exec_create = _docker_api_post_json(f"/containers/{cname}/exec", payload)
    if exec_create and "Id" in exec_create:
        exec_id = exec_create["Id"]
        raw = _docker_api_post_raw(f"/exec/{exec_id}/start", {"Detach": False, "Tty": True})
        info = _docker_api_get(f"/exec/{exec_id}/json") or {}
        return {
            "exit_code": info.get("ExitCode", 0),
            "stdout": raw.strip(),
            "stderr": "",
        }
    # Fallback: docker exec subprocess
    try:
        cmd_args = ["docker", "exec"]
        if cwd and cwd.strip():
            cmd_args += ["-w", cwd.strip()]
        cmd_args += [cname, "sh", "-c", command]
        proc = subprocess.run(
            cmd_args,
            capture_output=True, text=True, timeout=15
        )
        return {
            "exit_code": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
    except Exception as e:
        return {"exit_code": 1, "stdout": "", "stderr": f"Failed to exec into {cname}: {e}"}
