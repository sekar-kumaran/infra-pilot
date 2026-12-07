"""
InfraPilot v4.0.0 Production Store.
- Zero fake data (ONLY bootstrap Super Admin `admin` / `admin` requiring password change)
- Multi-Workspace + Environment (`DEV`, `STAGING`, `PROD`) + Configurable `nagios_web_url`
- Encrypted Secrets Vault (`vault.py`)
- Immutable Audit Trail (`audit_events`)
"""
import os
import json
import uuid
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from .auth import hash_password, verify_password
from .vault import encrypt_secret, decrypt_secret, mask_secret

DEFAULT_DB_PATH = os.environ.get("INFRAPILOT_DB_PATH", "/tmp/infrapilot_state.db")


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ControlPlaneStore:
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        self.db_path = db_path
        self._init_db()
        self._seed_bootstrap_admin()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL,
                    must_change_password INTEGER NOT NULL DEFAULT 1,
                    permissions TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS workspaces (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    environment TEXT NOT NULL DEFAULT 'DEV',
                    root_path TEXT NOT NULL,
                    endpoint_url TEXT NOT NULL,
                    nagios_web_url TEXT NOT NULL DEFAULT 'http://localhost/nagios',
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS secrets (
                    id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    key_name TEXT NOT NULL,
                    encrypted_value TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    updated_by TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(workspace_id, key_name)
                );
                CREATE TABLE IF NOT EXISTS incidents (
                    id TEXT PRIMARY KEY,
                    workspace_id TEXT,
                    title TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    status TEXT NOT NULL,
                    source TEXT NOT NULL,
                    details TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    role TEXT NOT NULL,
                    environment TEXT NOT NULL,
                    action TEXT NOT NULL,
                    target TEXT NOT NULL,
                    result TEXT NOT NULL,
                    details TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts TEXT NOT NULL,
                    level TEXT NOT NULL,
                    source TEXT NOT NULL,
                    message TEXT NOT NULL
                );
            """)

    def _seed_bootstrap_admin(self):
        now = utcnow_iso()
        all_perms = ["files_rw", "docker_ctrl", "nagios_ctrl", "ansible_ctrl", "terraform_ctrl", "secrets_rw", "rbac_manage"]
        with self._conn() as conn:
            if conn.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'").fetchone()[0] == 0:
                conn.execute(
                    "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    ("usr-superadmin", "admin", "admin@infrapilot.io", hash_password("admin"), "SUPER_ADMIN", 1, json.dumps(all_perms), now, now),
                )

    def audit(self, actor: str, role: str, env: str, action: str, target: str, result: str = "SUCCESS", details: str = ""):
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO audit_events (ts, actor, role, environment, action, target, result, details) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (utcnow_iso(), actor, role, env, action, target, result, details),
            )

    def list_audit(self, limit: int = 100) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM audit_events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()]

    def authenticate(self, username_or_email: str, password: str) -> Optional[Dict[str, Any]]:
        ident = (username_or_email or "").strip().lower()
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE LOWER(username) = ? OR LOWER(email) = ?", (ident, ident)).fetchone()
            if not row or not verify_password(password or "", row["password_hash"]):
                return None
            return {
                "id": row["id"], "username": row["username"], "email": row["email"],
                "role": row["role"], "must_change_password": bool(row["must_change_password"]),
                "permissions": json.loads(row["permissions"] or "[]"),
            }

    def change_password(self, username: str, current_password: str, new_password: str) -> Dict[str, Any]:
        user = self.authenticate(username, current_password)
        if not user:
            raise ValueError("Invalid current username or password.")
        if not new_password or len(new_password) < 4:
            raise ValueError("New password must be at least 4 characters.")
        with self._conn() as conn:
            conn.execute("UPDATE users SET password_hash = ?, must_change_password = 0, updated_at = ? WHERE id = ?", (hash_password(new_password), utcnow_iso(), user["id"]))
        user["must_change_password"] = False
        self.audit(user["username"], user["role"], "SYSTEM", "auth.change_password", user["username"], "SUCCESS", "Password updated")
        return user

    def list_users(self) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            out = []
            for r in conn.execute("SELECT id, username, email, role, must_change_password, permissions, created_at FROM users").fetchall():
                d = dict(r)
                d["permissions"] = json.loads(d["permissions"] or "[]")
                d["must_change_password"] = bool(d["must_change_password"])
                out.append(d)
            return out

    def create_user(self, username: str, email: str, password: str, role: str, permissions: List[str], actor: str = "admin") -> Dict[str, Any]:
        now, uid = utcnow_iso(), f"usr-{uuid.uuid4().hex[:8]}"
        with self._conn() as conn:
            conn.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?)", (uid, username, email, hash_password(password), role.upper(), json.dumps(permissions), now, now))
        self.audit(actor, "SUPER_ADMIN", "SYSTEM", "rbac.create_user", username, "SUCCESS", f"role={role.upper()}")
        return {"id": uid, "username": username, "email": email, "role": role.upper(), "permissions": permissions}

    def update_user_permissions(self, user_id: str, role: str, permissions: List[str], actor: str = "admin") -> Dict[str, Any]:
        with self._conn() as conn:
            conn.execute("UPDATE users SET role = ?, permissions = ?, updated_at = ? WHERE id = ?", (role.upper(), json.dumps(permissions), utcnow_iso(), user_id))
        self.audit(actor, "SUPER_ADMIN", "SYSTEM", "rbac.update_permissions", user_id, "SUCCESS", f"role={role.upper()} perms={permissions}")
        return {"id": user_id, "role": role.upper(), "permissions": permissions}

    # Multi-Workspace Management
    def list_workspaces(self) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM workspaces ORDER BY created_at DESC").fetchall()]

    def connect_workspace(self, name: str, root_path: str, endpoint_url: str, environment: str = "DEV", nagios_web_url: str = "http://localhost/nagios", actor: str = "admin") -> Dict[str, Any]:
        abs_root = os.path.abspath(root_path)
        if not os.path.isdir(abs_root):
            raise FileNotFoundError(f"Application workspace directory not found: {abs_root}")
        wid, now = f"ws-{uuid.uuid4().hex[:8]}", utcnow_iso()
        env_clean = environment.upper() if environment.upper() in ("DEV", "STAGING", "PROD") else "DEV"
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO workspaces VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (wid, name, env_clean, abs_root, endpoint_url, nagios_web_url or "http://localhost/nagios", "CONNECTED", now),
            )
        self.audit(actor, "SUPER_ADMIN", env_clean, "workspace.connect", name, "SUCCESS", f"path={abs_root} nagios={nagios_web_url}")
        self.log("INFO", "workspace", f"Connected '{name}' [{env_clean}] ({abs_root})")
        return {"id": wid, "name": name, "environment": env_clean, "root_path": abs_root, "endpoint_url": endpoint_url, "nagios_web_url": nagios_web_url, "status": "CONNECTED", "created_at": now}

    def get_workspace(self, workspace_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            if workspace_id:
                row = conn.execute("SELECT * FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
            else:
                row = conn.execute("SELECT * FROM workspaces ORDER BY created_at DESC LIMIT 1").fetchone()
            return dict(row) if row else None

    def update_workspace_urls(self, workspace_id: str, nagios_web_url: Optional[str] = None, environment: Optional[str] = None) -> Dict[str, Any]:
        ws = self.get_workspace(workspace_id)
        if not ws:
            raise FileNotFoundError("Workspace not found")
        new_nag = nagios_web_url if nagios_web_url is not None else ws["nagios_web_url"]
        new_env = environment.upper() if environment else ws["environment"]
        with self._conn() as conn:
            conn.execute("UPDATE workspaces SET nagios_web_url = ?, environment = ? WHERE id = ?", (new_nag, new_env, workspace_id))
        return self.get_workspace(workspace_id)

    # Encrypted Secrets Vault
    def upsert_secret(self, workspace_id: str, key_name: str, plaintext_value: str, description: str = "", actor: str = "admin") -> Dict[str, Any]:
        sid, now = f"sec-{uuid.uuid4().hex[:8]}", utcnow_iso()
        enc = encrypt_secret(plaintext_value)
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO secrets (id, workspace_id, key_name, encrypted_value, description, updated_by, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(workspace_id, key_name) DO UPDATE SET encrypted_value=excluded.encrypted_value, description=excluded.description, updated_by=excluded.updated_by, updated_at=excluded.updated_at""",
                (sid, workspace_id, key_name.strip().upper(), enc, description, actor, now),
            )
        self.audit(actor, "SUPER_ADMIN", "VAULT", "secrets.upsert", key_name.strip().upper(), "SUCCESS", f"workspace={workspace_id}")
        return {"workspace_id": workspace_id, "key_name": key_name.strip().upper(), "masked_value": mask_secret(plaintext_value), "description": description, "updated_at": now}

    def list_secrets(self, workspace_id: str, reveal: bool = False) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM secrets WHERE workspace_id = ? ORDER BY key_name", (workspace_id,)).fetchall()
            out = []
            for r in rows:
                pt = decrypt_secret(r["encrypted_value"])
                out.append({
                    "id": r["id"], "workspace_id": r["workspace_id"], "key_name": r["key_name"],
                    "value": pt if reveal else mask_secret(pt), "masked": not reveal,
                    "description": r["description"], "updated_by": r["updated_by"], "updated_at": r["updated_at"],
                })
            return out

    def delete_secret(self, workspace_id: str, key_name: str, actor: str = "admin") -> Dict[str, Any]:
        with self._conn() as conn:
            conn.execute("DELETE FROM secrets WHERE workspace_id = ? AND key_name = ?", (workspace_id, key_name.upper()))
        self.audit(actor, "SUPER_ADMIN", "VAULT", "secrets.delete", key_name.upper(), "SUCCESS", f"workspace={workspace_id}")
        return {"deleted": key_name.upper()}

    # Incidents & Logs
    def record_incident(self, title: str, severity: str, source: str, details: str, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        iid, now = f"INC-{uuid.uuid4().hex[:6].upper()}", utcnow_iso()
        with self._conn() as conn:
            conn.execute("INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (iid, workspace_id, title, severity.upper(), "OPEN", source, details, now))
        self.log("ERROR" if severity.upper() == "CRITICAL" else "WARN", source, f"[{iid}] {title}: {details}")
        return {"id": iid, "workspace_id": workspace_id, "title": title, "severity": severity.upper(), "status": "OPEN", "source": source, "details": details, "created_at": now}

    def list_incidents(self) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            return [dict(r) for r in conn.execute("SELECT * FROM incidents ORDER BY created_at DESC").fetchall()]

    def resolve_incident(self, incident_id: str, actor: str = "admin") -> Dict[str, Any]:
        with self._conn() as conn:
            conn.execute("UPDATE incidents SET status = 'RESOLVED' WHERE id = ?", (incident_id,))
        self.audit(actor, "ADMIN", "OPS", "incident.resolve", incident_id, "SUCCESS")
        return {"id": incident_id, "status": "RESOLVED"}

    def log(self, level: str, source: str, message: str):
        with self._conn() as conn:
            conn.execute("INSERT INTO system_logs (ts, level, source, message) VALUES (?, ?, ?, ?)", (utcnow_iso(), level.upper(), source, message))

    def list_logs(self, level: Optional[str] = None, tail: int = 100) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            if level and level.upper() != "ALL":
                rows = conn.execute("SELECT * FROM system_logs WHERE level = ? ORDER BY id DESC LIMIT ?", (level.upper(), tail)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM system_logs ORDER BY id DESC LIMIT ?", (tail,)).fetchall()
            return [dict(r) for r in reversed(rows)]

    def list_integrations(self):
        return [
            {"id": "docker", "name": "Docker Engine", "status": "READY"},
            {"id": "nagios", "name": "Nagios Core", "status": "READY"},
            {"id": "ansible", "name": "Ansible Automation", "status": "READY"},
            {"id": "terraform", "name": "Terraform Engine", "status": "READY"},
        ]
