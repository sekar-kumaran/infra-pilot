"""
InfraPilot v4.0.0 Production FastAPI Control Plane Server.
App-agnostic multi-workspace control plane with JWT Auth, RBAC, Universal Auto-Discovery,
File CRUD + Diff + GitOps Commit, Encrypted Secrets Vault, Immutable Audit Trail,
Dry-Run Ansible/Terraform, and Configurable Nagios Web UI Integration.
"""
import os
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Body, Depends, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from .auth import create_access_token, decode_access_token
from .store import ControlPlaneStore, DEFAULT_DB_PATH
from .workspace import WorkspaceFileEngine
from .gitops import GitOpsEngine
from .executors import DockerExecutor, NagiosExecutor, AnsibleExecutor, TerraformExecutor

store = ControlPlaneStore(db_path=DEFAULT_DB_PATH)
app = FastAPI(title="InfraPilot v4.0 Production DevOps Control Plane", version="4.0.0")

app.add_middleware(
    CORSMiddleware, allow_origins=["*"],
    allow_credentials=False, allow_methods=["*"], allow_headers=["*"]
)


# ───────────────────────────────────────────── AUTH HELPERS ─────────────────
def get_current_user(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer JWT token")
    payload = decode_access_token(authorization.split(" ", 1)[1].strip())
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired JWT token")
    return payload


def require_perm(perm: str):
    def _chk(user: Dict[str, Any] = Depends(get_current_user)):
        if user.get("role") == "SUPER_ADMIN":
            return user
        if perm not in (user.get("permissions") or []):
            raise HTTPException(status_code=403, detail=f"RBAC Denied: requires permission '{perm}'")
        return user
    return _chk


def _ws(workspace_id: Optional[str] = None) -> Dict[str, Any]:
    w = store.get_workspace(workspace_id)
    if not w:
        raise HTTPException(
            status_code=404,
            detail="No workspace connected. Connect an application directory first."
        )
    return w


# ───────────────────────────────────────────── UI ───────────────────────────
@app.get("/", response_class=HTMLResponse)
def serve_ui():
    ui_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "infrapilot_control_plane.html"
    )
    if os.path.isfile(ui_path):
        return open(ui_path, "r", encoding="utf-8").read()
    return "<h1>InfraPilot v4.0 API Online — visit /docs</h1>"


@app.get("/health")
def health():
    return {"status": "ok", "version": "4.0.0"}


# ───────────────────────────────────────────── AUTH & RBAC ──────────────────
@app.post("/api/v1/auth/login")
def login(payload: Dict[str, Any] = Body(...)):
    user = store.authenticate(payload.get("username", ""), payload.get("password", ""))
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials. Default bootstrap login is admin / admin.")
    store.audit(user["username"], user["role"], "SYSTEM", "auth.login", user["username"], "SUCCESS")
    return {"access_token": create_access_token(user), "token_type": "bearer", "user": user}


@app.post("/api/v1/auth/change-password")
def change_password(payload: Dict[str, Any] = Body(...)):
    try:
        user = store.change_password(
            payload.get("username", "admin"),
            payload.get("current_password", ""),
            payload.get("new_password", "")
        )
        return {"status": "password_updated", "access_token": create_access_token(user), "user": user}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/users")
def list_users(user: Dict[str, Any] = Depends(get_current_user)):
    return store.list_users()


@app.post("/api/v1/users")
def create_user(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("rbac_manage"))):
    return store.create_user(
        payload["username"], payload["email"],
        payload.get("password", "changeme"),
        payload.get("role", "DEVELOPER"),
        payload.get("permissions", ["files_rw", "docker_ctrl"]),
        actor=user["username"]
    )


@app.patch("/api/v1/users/{user_id}")
def patch_user(user_id: str, payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("rbac_manage"))):
    return store.update_user_permissions(user_id, payload.get("role", "DEVELOPER"), payload.get("permissions", []), actor=user["username"])


# ───────────────────────────────────────────── WORKSPACES ───────────────────
@app.get("/api/v1/workspaces")
def list_workspaces(user: Dict[str, Any] = Depends(get_current_user)):
    workspaces = store.list_workspaces()
    for w in workspaces:
        try:
            ng = NagiosExecutor(w["root_path"], w.get("nagios_web_url"))
            if ng.nagios_web_url and ng.nagios_web_url != w.get("nagios_web_url"):
                store.update_workspace_urls(w["id"], nagios_web_url=ng.nagios_web_url)
                w["nagios_web_url"] = ng.nagios_web_url
        except Exception:
            pass
    return workspaces


@app.post("/api/v1/workspaces")
def connect_workspace(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("files_rw"))):
    try:
        root_path = payload["root_path"]
        nagios_url = payload.get("nagios_web_url")
        try:
            ng = NagiosExecutor(root_path, nagios_url)
            if ng.nagios_web_url:
                nagios_url = ng.nagios_web_url
        except Exception:
            if not nagios_url:
                nagios_url = "http://localhost/nagios"
        ws = store.connect_workspace(
            name=payload.get("name", "Connected App"),
            root_path=root_path,
            endpoint_url=payload.get("endpoint_url", "http://localhost:3000"),
            environment=payload.get("environment", "DEV"),
            nagios_web_url=nagios_url,
            actor=user["username"],
        )
        ws["discovered"] = WorkspaceFileEngine(ws["root_path"]).discover_layout()
        return ws
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.patch("/api/v1/workspaces/{workspace_id}")
def patch_workspace(workspace_id: str, payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    return store.update_workspace_urls(workspace_id, nagios_web_url=payload.get("nagios_web_url"), environment=payload.get("environment"))


@app.get("/api/v1/workspaces/discover")
def discover_workspace(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(workspace_id)
    return {"workspace": w, "discovered": WorkspaceFileEngine(w["root_path"]).discover_layout()}


# ───────────────────────────────────────────── FILE SYSTEM ──────────────────
@app.get("/api/v1/files")
def list_files(category: str = Query("all"), workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return WorkspaceFileEngine(_ws(workspace_id)["root_path"]).list_files(category=category)


@app.get("/api/v1/files/content")
def read_file_api(path: str = Query(...), workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    try:
        return WorkspaceFileEngine(_ws(workspace_id)["root_path"]).read_file(path)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/v1/files/diff")
def diff_file(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    return WorkspaceFileEngine(_ws(payload.get("workspace_id"))["root_path"]).preview_diff(payload["path"], payload["content"])


@app.put("/api/v1/files/content")
def write_file_api(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("files_rw"))):
    w = _ws(payload.get("workspace_id"))
    try:
        res = WorkspaceFileEngine(w["root_path"]).write_file(payload["path"], payload["content"], create_if_missing=True)
        store.audit(user["username"], user["role"], w["environment"], f"file.{res['status']}", payload["path"], "SUCCESS")
        return res
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/files/rollback")
def rollback_file(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("files_rw"))):
    w = _ws(payload.get("workspace_id"))
    res = WorkspaceFileEngine(w["root_path"]).rollback_file(payload["path"])
    store.audit(user["username"], user["role"], w["environment"], "file.rollback", payload["path"], "SUCCESS")
    return res


@app.delete("/api/v1/files")
def delete_file_api(path: str = Query(...), workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("files_rw"))):
    w = _ws(workspace_id)
    res = WorkspaceFileEngine(w["root_path"]).delete_file(path)
    store.audit(user["username"], user["role"], w["environment"], "file.delete", path, "SUCCESS")
    return res


# ───────────────────────────────────────────── GITOPS ───────────────────────
@app.get("/api/v1/gitops/status")
def gitops_status(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    g = GitOpsEngine(_ws(workspace_id)["root_path"])
    return {"status": g.status(), "commits": g.log(limit=10)}


@app.post("/api/v1/gitops/commit")
def gitops_commit(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("files_rw"))):
    w = _ws(payload.get("workspace_id"))
    res = GitOpsEngine(w["root_path"]).commit(
        payload.get("message", "chore: update DevOps config via InfraPilot"),
        author=user["username"]
    )
    store.audit(user["username"], user["role"], w["environment"], "gitops.commit", res.get("commit_sha", "HEAD"), "SUCCESS", res["message"])
    return res


# ───────────────────────────────────────────── SECRETS ──────────────────────
@app.get("/api/v1/secrets")
def list_secrets(workspace_id: Optional[str] = None, reveal: bool = False, user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(workspace_id)
    allow_reveal = bool(reveal and user.get("role") == "SUPER_ADMIN")
    return store.list_secrets(w["id"], reveal=allow_reveal)


@app.post("/api/v1/secrets")
def upsert_secret(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("secrets_rw"))):
    w = _ws(payload.get("workspace_id"))
    return store.upsert_secret(w["id"], payload["key_name"], payload["value"], payload.get("description", ""), actor=user["username"])


@app.delete("/api/v1/secrets/{key_name}")
def delete_secret(key_name: str, workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("secrets_rw"))):
    w = _ws(workspace_id)
    return store.delete_secret(w["id"], key_name, actor=user["username"])


# ═══════════════════════════════════════════════════════════════════════════
#  TOOL 1: DOCKER
# ═══════════════════════════════════════════════════════════════════════════
@app.get("/api/v1/docker/services")
def docker_list(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return DockerExecutor(_ws(workspace_id)["root_path"]).list_services()


@app.get("/api/v1/docker/containers")
def docker_containers(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """List ALL containers from Docker Engine (not just compose services)."""
    return DockerExecutor(_ws(workspace_id)["root_path"]).list_all_containers()


@app.get("/api/v1/docker/images")
def docker_images(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return DockerExecutor(_ws(workspace_id)["root_path"]).list_images()


@app.post("/api/v1/docker/images/pull")
def docker_pull(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).pull_image(payload["image"])
    store.audit(user["username"], user["role"], w["environment"], "docker.pull", payload["image"], "SUCCESS" if res["status"] == "pulled" else "FAILED")
    return res


@app.delete("/api/v1/docker/images/{image_id:path}")
def docker_remove_image(image_id: str, workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(workspace_id)
    res = DockerExecutor(w["root_path"]).remove_image(image_id)
    store.audit(user["username"], user["role"], w["environment"], "docker.remove_image", image_id, "SUCCESS" if res["status"] == "removed" else "FAILED")
    return res


@app.get("/api/v1/docker/inspect/{name}")
def docker_inspect(name: str, workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return DockerExecutor(_ws(workspace_id)["root_path"]).inspect_container(name)


@app.post("/api/v1/docker/services")
def docker_add(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).add_service(payload["name"], payload["image"], str(payload["port"]), int(payload.get("replicas", 1)))
    store.audit(user["username"], user["role"], w["environment"], "docker.add_service", payload["name"], "SUCCESS")
    return res


@app.patch("/api/v1/docker/services/{name}/scale")
def docker_scale(name: str, payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).scale_service(name, int(payload["replicas"]))
    store.audit(user["username"], user["role"], w["environment"], "docker.scale", name, "SUCCESS", f"replicas={payload['replicas']}")
    return res


@app.delete("/api/v1/docker/services/{name}")
def docker_delete(name: str, workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(workspace_id)
    res = DockerExecutor(w["root_path"]).delete_service(name)
    store.audit(user["username"], user["role"], w["environment"], "docker.delete_service", name, "SUCCESS")
    return res


@app.post("/api/v1/docker/exec")
def docker_exec(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    try:
        w = _ws(payload.get("workspace_id"))
        cmd = payload.get("command", "")
        tgt = payload.get("target", "workspace")
        cwd = payload.get("cwd")
        res = DockerExecutor(w["root_path"]).exec_command(tgt, cmd, cwd=cwd)
        store.audit(user["username"], user["role"], w["environment"], "docker.exec", cmd[:60], "SUCCESS" if res.get("exit_code", 0) == 0 else "FAILED")
        return res
    except Exception as e:
        return {
            "target": payload.get("target", "workspace"),
            "command": payload.get("command", ""),
            "exit_code": 1,
            "stdout": "",
            "stderr": f"Exec error: {str(e)}",
            "duration_ms": 0,
        }


# Dedicated CLI endpoint (same routing, cleaner contract)
@app.post("/api/v1/cli/exec")
def cli_exec(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    """
    Unified CLI execution endpoint. Handles workspace, container, and all-broadcast targets.
    Body: {command, target, cwd?, workspace_id?}
    """
    try:
        w = _ws(payload.get("workspace_id"))
        cmd = payload.get("command", "").strip()
        tgt = payload.get("target", "workspace")
        cwd = payload.get("cwd")
        if not cmd:
            return {"target": tgt, "command": "", "exit_code": 0, "stdout": "", "stderr": "", "duration_ms": 0}
        res = DockerExecutor(w["root_path"]).exec_command(tgt, cmd, cwd=cwd)
        store.audit(user["username"], user["role"], w["environment"], "cli.exec", f"[{tgt}] {cmd[:50]}", "SUCCESS" if res.get("exit_code", 0) == 0 else "FAILED")
        return res
    except Exception as e:
        return {
            "target": payload.get("target", "workspace"),
            "command": payload.get("command", ""),
            "exit_code": 1,
            "stdout": "",
            "stderr": f"CLI exec error: {str(e)}",
            "duration_ms": 0,
        }


@app.post("/api/v1/docker/services/{name}/restart")
def docker_restart(name: str, payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).restart_service(name)
    store.audit(user["username"], user["role"], w["environment"], "docker.restart", name, "SUCCESS" if res["status"] == "restarted" else "FAILED")
    return res


@app.post("/api/v1/docker/services/{name}/stop")
def docker_stop(name: str, payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).stop_service(name)
    store.audit(user["username"], user["role"], w["environment"], "docker.stop", name, "SUCCESS" if res["status"] == "stopped" else "FAILED")
    return res


@app.post("/api/v1/docker/services/{name}/start")
def docker_start(name: str, payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).start_service(name)
    store.audit(user["username"], user["role"], w["environment"], "docker.start", name, "SUCCESS" if res["status"] == "started" else "FAILED")
    return res


@app.get("/api/v1/docker/services/{name}/logs")
def docker_logs(name: str, workspace_id: Optional[str] = None, tail: int = 100, user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(workspace_id)
    return DockerExecutor(w["root_path"]).get_service_logs(name, tail=tail)


@app.post("/api/v1/docker/compose/up")
def docker_compose_up(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).apply_compose()
    store.audit(user["username"], user["role"], w["environment"], "docker.compose_up", w["name"], "SUCCESS" if res["status"] == "applied" else "FAILED")
    return res


@app.post("/api/v1/docker/compose/down")
def docker_compose_down(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).down_compose()
    store.audit(user["username"], user["role"], w["environment"], "docker.compose_down", w["name"], "SUCCESS" if res["status"] == "down" else "FAILED")
    return res


@app.post("/api/v1/docker/compose/build")
def docker_compose_build(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("docker_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = DockerExecutor(w["root_path"]).build_compose()
    store.audit(user["username"], user["role"], w["environment"], "docker.compose_build", w["name"], "SUCCESS" if res["status"] == "built" else "FAILED")
    return res


# ═══════════════════════════════════════════════════════════════════════════
#  TOOL 2: NAGIOS
# ═══════════════════════════════════════════════════════════════════════════
@app.get("/api/v1/nagios/checks")
def nagios_list(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(workspace_id)
    ng = NagiosExecutor(w["root_path"], w.get("nagios_web_url"))
    if ng.nagios_web_url and ng.nagios_web_url != w.get("nagios_web_url"):
        store.update_workspace_urls(w["id"], nagios_web_url=ng.nagios_web_url)
        w["nagios_web_url"] = ng.nagios_web_url
    return {"nagios_web_url": ng.nagios_web_url, "checks": ng.list_checks()}


@app.get("/api/v1/nagios/hosts")
def nagios_hosts(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(workspace_id)
    return NagiosExecutor(w["root_path"], w.get("nagios_web_url")).list_hosts()


@app.get("/api/v1/nagios/files")
def nagios_files(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """List all .cfg files in the workspace nagios directory."""
    w = _ws(workspace_id)
    return NagiosExecutor(w["root_path"], w.get("nagios_web_url")).list_cfg_files()


@app.get("/api/v1/nagios/plugins")
def nagios_plugins(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    """List nagios plugins from container or local nagios/plugins directory."""
    w = _ws(workspace_id)
    return NagiosExecutor(w["root_path"], w.get("nagios_web_url")).list_plugins()


@app.post("/api/v1/nagios/plugins/run")
def nagios_run_plugin(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("nagios_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = NagiosExecutor(w["root_path"], w.get("nagios_web_url")).run_plugin(
        payload["plugin"], payload.get("args", "")
    )
    store.audit(user["username"], user["role"], w["environment"], "nagios.run_plugin", payload["plugin"], res.get("state", "UNKNOWN"))
    return res


@app.post("/api/v1/nagios/validate")
def nagios_validate(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(payload.get("workspace_id"))
    return NagiosExecutor(w["root_path"], w.get("nagios_web_url")).validate_cfg(payload.get("cfg_path"))


@app.post("/api/v1/nagios/reload")
def nagios_reload(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("nagios_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = NagiosExecutor(w["root_path"], w.get("nagios_web_url")).reload_nagios()
    store.audit(user["username"], user["role"], w["environment"], "nagios.reload", w["name"], "SUCCESS")
    return res


@app.post("/api/v1/nagios/checks")
def nagios_add(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("nagios_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = NagiosExecutor(w["root_path"], w.get("nagios_web_url")).add_service_check(
        payload["host_name"], payload["service_description"],
        payload["endpoint"],
        int(payload.get("warning_ms", 250)),
        int(payload.get("critical_ms", 1000))
    )
    store.audit(user["username"], user["role"], w["environment"], "nagios.add_check", payload["service_description"], "SUCCESS")
    return res


@app.delete("/api/v1/nagios/checks")
def nagios_delete(service_description: str = Query(...), workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("nagios_ctrl"))):
    w = _ws(workspace_id)
    res = NagiosExecutor(w["root_path"], w.get("nagios_web_url")).delete_service_check(service_description)
    store.audit(user["username"], user["role"], w["environment"], "nagios.delete_check", service_description, "SUCCESS")
    return res


@app.post("/api/v1/nagios/run")
def nagios_run(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(payload.get("workspace_id"))
    res = NagiosExecutor(w["root_path"], w.get("nagios_web_url")).run_active_checks()
    for iss in res["issues"]:
        store.record_incident(
            f"Nagios {iss['state']}: {iss['service_description']}",
            iss["state"], "nagios", iss["output"], workspace_id=w["id"]
        )
    store.audit(user["username"], user["role"], w["environment"], "nagios.run_checks", w["name"], "SUCCESS", f"ok={res['ok']} crit={res['critical']}")
    return res


# ═══════════════════════════════════════════════════════════════════════════
#  TOOL 3: ANSIBLE
# ═══════════════════════════════════════════════════════════════════════════
@app.get("/api/v1/ansible/playbooks")
def ansible_list(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return AnsibleExecutor(_ws(workspace_id)["root_path"]).list_playbooks()


@app.get("/api/v1/ansible/inventories")
def ansible_inventories(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return AnsibleExecutor(_ws(workspace_id)["root_path"]).list_inventories()


@app.get("/api/v1/ansible/roles")
def ansible_roles(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return AnsibleExecutor(_ws(workspace_id)["root_path"]).list_roles()


@app.post("/api/v1/ansible/playbooks")
def ansible_create(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("ansible_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = AnsibleExecutor(w["root_path"]).create_playbook(
        payload["filename"], payload["play_name"],
        payload.get("hosts", "all"),
        payload.get("task_name", "HTTP Check"),
        payload["url"],
        payload.get("method", "GET")
    )
    store.audit(user["username"], user["role"], w["environment"], "ansible.create_playbook", res["file"], "SUCCESS")
    return res


@app.post("/api/v1/ansible/lint")
def ansible_lint(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(payload.get("workspace_id"))
    return AnsibleExecutor(w["root_path"]).lint_playbook(payload["file"])


@app.post("/api/v1/ansible/syntax-check")
def ansible_syntax_check(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(payload.get("workspace_id"))
    return AnsibleExecutor(w["root_path"]).syntax_check(payload["file"])


@app.post("/api/v1/ansible/run")
def ansible_run(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("ansible_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    check_mode = bool(payload.get("check_mode", False))
    res = AnsibleExecutor(w["root_path"]).run_playbook(payload["file"], check_mode=check_mode)
    store.audit(user["username"], user["role"], w["environment"], "ansible.run_dry" if check_mode else "ansible.run", payload["file"], res["status"])
    return res


@app.delete("/api/v1/ansible/playbooks")
def ansible_delete(file: str = Query(...), workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("ansible_ctrl"))):
    w = _ws(workspace_id)
    res = AnsibleExecutor(w["root_path"]).delete_playbook(file)
    store.audit(user["username"], user["role"], w["environment"], "ansible.delete_playbook", file, "SUCCESS")
    return res


# ═══════════════════════════════════════════════════════════════════════════
#  TOOL 4: TERRAFORM
# ═══════════════════════════════════════════════════════════════════════════
@app.get("/api/v1/terraform/resources")
def tf_list(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    ex = TerraformExecutor(_ws(workspace_id)["root_path"])
    return {"tf_dir": ex.tf_rel_dir, "serial": ex.load_state().get("serial", 0), "resources": ex.parse_desired_resources()}


@app.get("/api/v1/terraform/files")
def tf_files(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return TerraformExecutor(_ws(workspace_id)["root_path"]).list_tf_files()


@app.get("/api/v1/terraform/state")
def tf_state(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return TerraformExecutor(_ws(workspace_id)["root_path"]).show_state()


@app.get("/api/v1/terraform/outputs")
def tf_outputs(workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(get_current_user)):
    return TerraformExecutor(_ws(workspace_id)["root_path"]).get_outputs()


@app.post("/api/v1/terraform/validate")
def tf_validate(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(payload.get("workspace_id"))
    return TerraformExecutor(w["root_path"]).validate()


@app.post("/api/v1/terraform/fmt")
def tf_fmt(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("terraform_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = TerraformExecutor(w["root_path"]).fmt()
    store.audit(user["username"], user["role"], w["environment"], "terraform.fmt", w["name"], "SUCCESS")
    return res


@app.post("/api/v1/terraform/resources")
def tf_add(payload: Dict[str, Any] = Body(...), user: Dict[str, Any] = Depends(require_perm("terraform_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = TerraformExecutor(w["root_path"]).add_resource(payload["type"], payload["name"], payload.get("attributes", {}))
    store.audit(user["username"], user["role"], w["environment"], "terraform.add_resource", res["address"], "SUCCESS")
    return res


@app.delete("/api/v1/terraform/resources/{rtype}/{rname}")
def tf_delete(rtype: str, rname: str, workspace_id: Optional[str] = None, user: Dict[str, Any] = Depends(require_perm("terraform_ctrl"))):
    w = _ws(workspace_id)
    res = TerraformExecutor(w["root_path"]).delete_resource(rtype, rname)
    store.audit(user["username"], user["role"], w["environment"], "terraform.delete_resource", res["address"], "SUCCESS")
    return res


@app.post("/api/v1/terraform/plan")
def tf_plan(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(get_current_user)):
    w = _ws(payload.get("workspace_id"))
    res = TerraformExecutor(w["root_path"]).plan()
    store.audit(user["username"], user["role"], w["environment"], "terraform.plan", res["tf_dir"], "SUCCESS")
    return res


@app.post("/api/v1/terraform/apply")
def tf_apply(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("terraform_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = TerraformExecutor(w["root_path"]).apply()
    store.audit(user["username"], user["role"], w["environment"], "terraform.apply", res["tf_dir"], "SUCCESS", f"serial=#{res.get('serial', '?')}")
    return res


@app.post("/api/v1/terraform/destroy")
def tf_destroy(payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("terraform_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    res = TerraformExecutor(w["root_path"]).destroy()
    store.audit(user["username"], user["role"], w["environment"], "terraform.destroy", w["name"], "SUCCESS", f"destroyed={res.get('destroyed', '?')}")
    return res


# ═══════════════════════════════════════════════════════════════════════════
#  AUDIT, INCIDENTS & LOGS
# ═══════════════════════════════════════════════════════════════════════════
@app.get("/api/v1/audit")
def list_audit(limit: int = 100, user: Dict[str, Any] = Depends(get_current_user)):
    return store.list_audit(limit=limit)


@app.get("/api/v1/incidents")
def list_incidents(user: Dict[str, Any] = Depends(get_current_user)):
    return store.list_incidents()


@app.post("/api/v1/incidents/{incident_id}/resolve")
def resolve_incident(incident_id: str, user: Dict[str, Any] = Depends(get_current_user)):
    return store.resolve_incident(incident_id, actor=user["username"])


@app.post("/api/v1/incidents/{incident_id}/remediate")
def auto_remediate_incident(incident_id: str, payload: Dict[str, Any] = Body(default={}), user: Dict[str, Any] = Depends(require_perm("ansible_ctrl"))):
    w = _ws(payload.get("workspace_id"))
    layout = WorkspaceFileEngine(w["root_path"]).discover_layout()
    pb = layout["ansible_playbooks"][0] if layout["ansible_playbooks"] else None
    if not pb:
        raise HTTPException(status_code=404, detail="No Ansible remediation playbooks found in workspace")
    ans_res = AnsibleExecutor(w["root_path"]).run_playbook(pb, check_mode=False)
    inc_res = store.resolve_incident(incident_id, actor=user["username"])
    store.audit(user["username"], user["role"], w["environment"], "incident.auto_remediate", incident_id, "SUCCESS", f"playbook={pb}")
    return {"incident": inc_res, "playbook_run": ans_res}


@app.get("/api/v1/logs")
def list_logs(level: str = "ALL", tail: int = 100, user: Dict[str, Any] = Depends(get_current_user)):
    return store.list_logs(level=level, tail=tail)
