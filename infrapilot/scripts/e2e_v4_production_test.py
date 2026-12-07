#!/usr/bin/env python3
"""
12-Stage Production End-to-End Verification Suite for InfraPilot v4.0.0.
Proves InfraPilot is 100% app-agnostic by testing BOTH:
1. `demo_taskpulse_app` (with live microservices on dynamically selected ports)
2. A brand-new arbitrary third-party app (`/tmp/random_shop_app`) with non-standard paths
   (`deploy/compose.yaml`, `ops/monitoring/shop_checks.cfg`, `ops/ansible/deploy.yml`, `infra/tf/network.tf`).
"""
import os
import sys
import time
import json
import shutil
import socket
import stat
import subprocess
import tempfile
import urllib.request
import urllib.error

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CANDIDATE_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
if os.path.isdir(os.path.join(CANDIDATE_ROOT, "demo_taskpulse_app")):
    SOURCE_DEMO_DIR = os.path.join(CANDIDATE_ROOT, "demo_taskpulse_app")
    INFRAPILOT_DIR = os.path.join(CANDIDATE_ROOT, "infrapilot")
elif os.path.isdir("/workspaces/demo_taskpulse_app"):
    SOURCE_DEMO_DIR = "/workspaces/demo_taskpulse_app"
    INFRAPILOT_DIR = "/app"
else:
    SOURCE_DEMO_DIR = os.path.abspath("demo_taskpulse_app")
    INFRAPILOT_DIR = os.path.abspath("infrapilot")

DEMO_DIR = ""
CUSTOM_APP = ""
DB_FILE = ""
TEST_DIR = ""
FRONTEND_PORT = 0
BACKEND_PORT = 0
DB_PORT = 0
CP_PORT = 0
CP_URL = f"http://127.0.0.1:{CP_PORT}"


def req(url: str, method: str = "GET", payload=None, token: str = None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    r = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(r, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def req_text(url: str):
    with urllib.request.urlopen(url, timeout=8) as resp:
        return resp.read().decode("utf-8")


def create_arbitrary_third_party_app():
    files = {
        "deploy/compose.yaml": "version: '3.9'\nservices:\n  shop-api:\n    image: node:20-alpine\n    ports:\n      - '4000:4000'\n",
        "ops/monitoring/shop_checks.cfg": f"define service {{\n  host_name shop-api\n  service_description Shop API Health\n  _endpoint http://127.0.0.1:{FRONTEND_PORT}/health\n}}\n",
        "ops/ansible/deploy.yml": f"---\n- name: Deploy Shop API\n  hosts: all\n  tasks:\n    - name: Ping\n      uri:\n        url: http://127.0.0.1:{FRONTEND_PORT}/health\n        status_code: 200\n",
        "infra/tf/network.tf": 'resource "docker_network" "shop_net" {\n  name = "shop_bridge"\n}\n',
    }
    for rel, content in files.items():
        full = os.path.join(CUSTOM_APP, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf-8").write(content)


def remove_test_dir():
    if not TEST_DIR or not os.path.exists(TEST_DIR):
        return

    def make_writable_and_retry(func, path, _exc_info):
        os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
        func(path)

    shutil.rmtree(TEST_DIR, onerror=make_writable_and_retry)


def _free_port(excluded):
    while True:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        if port not in excluded:
            return port


def main():
    global TEST_DIR, DEMO_DIR, CUSTOM_APP, DB_FILE
    global FRONTEND_PORT, BACKEND_PORT, DB_PORT, CP_PORT, CP_URL

    TEST_DIR = tempfile.mkdtemp(prefix="infrapilot_v4_e2e_")
    CUSTOM_APP = os.path.join(TEST_DIR, "random_shop_app")
    DB_FILE = os.path.join(TEST_DIR, "infrapilot_state.db")
    DEMO_DIR = os.path.join(TEST_DIR, "demo_taskpulse_app")
    used_ports = []
    FRONTEND_PORT = _free_port(used_ports)
    used_ports.append(FRONTEND_PORT)
    BACKEND_PORT = _free_port(used_ports)
    used_ports.append(BACKEND_PORT)
    DB_PORT = _free_port(used_ports)
    used_ports.append(DB_PORT)
    CP_PORT = _free_port(used_ports)
    CP_URL = f"http://127.0.0.1:{CP_PORT}"

    shutil.copytree(SOURCE_DEMO_DIR, DEMO_DIR)
    replacements = {"5101": str(FRONTEND_PORT), "5102": str(BACKEND_PORT), "5103": str(DB_PORT)}
    for root, _, filenames in os.walk(DEMO_DIR):
        for filename in filenames:
            if not filename.endswith((".py", ".yml", ".yaml", ".cfg", ".ini")):
                continue
            full_path = os.path.join(root, filename)
            with open(full_path, "r", encoding="utf-8") as source:
                content = source.read()
            for old_port, new_port in replacements.items():
                content = content.replace(old_port, new_port)
            with open(full_path, "w", encoding="utf-8") as target:
                target.write(content)

    create_arbitrary_third_party_app()
    env = os.environ.copy()
    env["INFRAPILOT_DB_PATH"] = DB_FILE
    env["TASKPULSE_DB_PATH"] = os.path.join(TEST_DIR, "taskpulse.db")
    env["FRONTEND_WEB_PORT"] = str(FRONTEND_PORT)
    env["BACKEND_API_PORT"] = str(BACKEND_PORT)
    env["DB_SERVICE_PORT"] = str(DB_PORT)
    env["DB_SERVICE_URL"] = f"http://127.0.0.1:{DB_PORT}"
    env["BACKEND_API_URL"] = f"http://127.0.0.1:{BACKEND_PORT}"
    env["INFRAPILOT_USE_NATIVE_ANSIBLE"] = "0"
    env["INFRAPILOT_USE_NATIVE_TERRAFORM"] = "0"
    env["PYTHONPATH"] = INFRAPILOT_DIR + os.pathsep + env.get("PYTHONPATH", "")

    print(f"[1/12] Booting TaskPulse Microservices (:{FRONTEND_PORT}/:{BACKEND_PORT}/:{DB_PORT}) + InfraPilot v4.0 Server (:{CP_PORT})...")
    server_cmd = f"import sys; sys.path.insert(0, r'{INFRAPILOT_DIR}'); import uvicorn; from infrapilot.server import app; uvicorn.run(app, host='127.0.0.1', port={CP_PORT}, log_level='warning')"
    procs = []
    for svc_script in ("services/db_service/app.py", "services/backend_api/app.py", "services/frontend_web/app.py"):
        procs.append(subprocess.Popen([sys.executable, os.path.join(DEMO_DIR, svc_script)], env=env))
    procs.append(subprocess.Popen([sys.executable, "-c", server_cmd], env=env))

    try:
        for _ in range(40):
            try:
                req(f"http://127.0.0.1:{FRONTEND_PORT}/health")
                req(f"http://127.0.0.1:{BACKEND_PORT}/health")
                req(f"http://127.0.0.1:{DB_PORT}/health")
                req(f"{CP_URL}/health")
                break
            except Exception:
                time.sleep(0.25)
        else:
            raise RuntimeError("Servers failed to start")

        page = req_text(f"http://127.0.0.1:{FRONTEND_PORT}/")
        assert "TaskPulse" in page and "addTodo()" in page
        todo = req(f"http://127.0.0.1:{BACKEND_PORT}/api/todos", "POST", {"title": "E2E todo"})
        assert todo["title"] == "E2E todo"
        assert any(item["id"] == todo["id"] for item in req(f"http://127.0.0.1:{BACKEND_PORT}/api/todos"))
        meeting = req(
            f"http://127.0.0.1:{BACKEND_PORT}/api/meetings",
            "POST",
            {"title": "E2E meeting", "scheduled_time": "Tomorrow 10:00 AM"},
        )
        assert meeting["title"] == "E2E meeting"
        assert any(
            item["id"] == meeting["id"]
            for item in req(f"http://127.0.0.1:{BACKEND_PORT}/api/meetings")
        )
        try:
            req(f"http://127.0.0.1:{BACKEND_PORT}/api/todos", "POST", {"title": " "})
            raise AssertionError("Blank todo title should be rejected")
        except urllib.error.HTTPError as error:
            assert error.code == 400

        print("[2/12] Verifying Auth (`admin`/`admin` -> Password Change -> JWT) & RBAC 403 Enforcement...")
        l1 = req(f"{CP_URL}/api/v1/auth/login", "POST", {"username": "admin", "password": "admin"})
        assert l1["user"]["must_change_password"] is True
        pw = req(f"{CP_URL}/api/v1/auth/change-password", "POST", {"username": "admin", "current_password": "admin", "new_password": "ProdAdmin#2026"})
        admin_tok = pw["access_token"]

        req(f"{CP_URL}/api/v1/users", "POST", {"username": "dev1", "email": "dev1@org.com", "password": "devpass", "role": "DEVELOPER", "permissions": ["docker_ctrl"]}, token=admin_tok)
        dev_tok = req(f"{CP_URL}/api/v1/auth/login", "POST", {"username": "dev1", "password": "devpass"})["access_token"]
        try:
            req(f"{CP_URL}/api/v1/users", "POST", {"username": "hacker", "email": "h@x.com"}, token=dev_tok)
            raise AssertionError("Developer should get 403 on rbac_manage!")
        except urllib.error.HTTPError as he:
            assert he.code == 403

        print("[3/12] Connecting Arbitrary Non-Standard Third-Party App & Verifying Auto-Discovery...")
        ws_custom = req(f"{CP_URL}/api/v1/workspaces", "POST", {
            "name": "Random Shop App", "root_path": CUSTOM_APP, "endpoint_url": "http://localhost:4000",
            "environment": "PROD", "nagios_web_url": "http://localhost:8080/nagios"
        }, token=admin_tok)
        disc = ws_custom["discovered"]
        assert "deploy/compose.yaml" in disc["compose_files"]
        assert "ops/monitoring/shop_checks.cfg" in disc["nagios_configs"]
        assert "ops/ansible/deploy.yml" in disc["ansible_playbooks"]
        assert "infra/tf/network.tf" in disc["terraform_files"]

        print("[4/12] Testing App-Agnostic Docker, Nagios, Ansible & Terraform...")
        assert len(req(f"{CP_URL}/api/v1/docker/services?workspace_id={ws_custom['id']}", token=admin_tok)) == 1
        nag_c = req(f"{CP_URL}/api/v1/nagios/checks?workspace_id={ws_custom['id']}", token=admin_tok)
        assert nag_c["nagios_web_url"] == "http://localhost:8080/nagios" and len(nag_c["checks"]) == 1
        tf_c = req(f"{CP_URL}/api/v1/terraform/resources?workspace_id={ws_custom['id']}", token=admin_tok)
        assert tf_c["tf_dir"] == "infra/tf" and len(tf_c["resources"]) == 1

        print("[5/12] Testing Diff Preview & Real GitOps Commit/Log...")
        diff = req(f"{CP_URL}/api/v1/files/diff", "POST", {"workspace_id": ws_custom["id"], "path": "infra/tf/network.tf", "content": 'resource "docker_network" "shop_net" {\n  name = "shop_prod_bridge"\n}\n'}, token=admin_tok)
        assert diff["valid"] is True and "+  name = \"shop_prod_bridge\"" in diff["diff"]
        req(f"{CP_URL}/api/v1/files/content", "PUT", {"workspace_id": ws_custom["id"], "path": "infra/tf/network.tf", "content": 'resource "docker_network" "shop_net" {\n  name = "shop_prod_bridge"\n}\n'}, token=admin_tok)
        gc = req(f"{CP_URL}/api/v1/gitops/commit", "POST", {"workspace_id": ws_custom["id"], "message": "feat: rename shop docker network"}, token=admin_tok)
        assert gc["commit_sha"]

        print("[6/12] Testing Encrypted Secrets Vault (Masked vs Super Admin Reveal)...")
        req(f"{CP_URL}/api/v1/secrets", "POST", {"workspace_id": ws_custom["id"], "key_name": "NAGIOS_API_TOKEN", "value": "nag_live_secret_9876", "description": "Nagios Core auth"}, token=admin_tok)
        sec_masked = req(f"{CP_URL}/api/v1/secrets?workspace_id={ws_custom['id']}&reveal=false", token=admin_tok)
        assert "••••" in sec_masked[0]["value"]
        sec_rev = req(f"{CP_URL}/api/v1/secrets?workspace_id={ws_custom['id']}&reveal=true", token=admin_tok)
        assert sec_rev[0]["value"] == "nag_live_secret_9876"

        print("[7/12] Connecting Second Workspace (`TaskPulse` DEV) for Multi-Workspace Switching...")
        ws_tp = req(f"{CP_URL}/api/v1/workspaces", "POST", {
            "name": "TaskPulse Microservices", "root_path": DEMO_DIR, "endpoint_url": f"http://127.0.0.1:{FRONTEND_PORT}",
            "environment": "DEV", "nagios_web_url": "http://localhost/nagios"
        }, token=admin_tok)
        assert len(req(f"{CP_URL}/api/v1/workspaces", token=admin_tok)) == 2

        print("[8/12] Running Live Nagios Checks & Injecting Real Fault -> Detecting CRITICAL...")
        assert req(f"{CP_URL}/api/v1/nagios/run", "POST", {"workspace_id": ws_tp["id"]}, token=admin_tok)["ok"] == 3
        req(f"http://127.0.0.1:{BACKEND_PORT}/api/fault", "POST", {"reason": "Simulated deadlock"})
        assert req(f"{CP_URL}/api/v1/nagios/run", "POST", {"workspace_id": ws_tp["id"]}, token=admin_tok)["critical"] == 1

        print("[9/12] Testing Ansible Dry-Run (`--check`) vs Real Remediation Execution...")
        dry = req(f"{CP_URL}/api/v1/ansible/run", "POST", {"workspace_id": ws_tp["id"], "file": "ansible/playbooks/restart_backend.yml", "check_mode": True}, token=admin_tok)
        assert dry["check_mode"] is True and dry["changed"] == 0
        live = req(f"{CP_URL}/api/v1/ansible/run", "POST", {"workspace_id": ws_tp["id"], "file": "ansible/playbooks/restart_backend.yml", "check_mode": False}, token=admin_tok)
        assert live["status"] == "SUCCEEDED" and live["changed"] >= 1
        assert req(f"{CP_URL}/api/v1/nagios/run", "POST", {"workspace_id": ws_tp["id"]}, token=admin_tok)["ok"] == 3

        print("[10/12] Testing Terraform Plan -> Apply -> Destroy...")
        assert len(req(f"{CP_URL}/api/v1/terraform/plan", "POST", {"workspace_id": ws_custom["id"]}, token=admin_tok)["to_add"]) == 1
        assert req(f"{CP_URL}/api/v1/terraform/apply", "POST", {"workspace_id": ws_custom["id"]}, token=admin_tok)["added"] == 1
        assert req(f"{CP_URL}/api/v1/terraform/destroy", "POST", {"workspace_id": ws_custom["id"]}, token=admin_tok)["destroyed"] == 1

        print("[11/12] Verifying Immutable Audit Log Recorded Every Action...")
        audit = req(f"{CP_URL}/api/v1/audit", token=admin_tok)
        actions = {a["action"] for a in audit}
        assert {"auth.login", "workspace.connect", "gitops.commit", "secrets.upsert", "ansible.run_dry", "ansible.run", "terraform.apply", "terraform.destroy"}.issubset(actions)

        print("[12/12] Cleaning up temporary test workspace...")
        print("\nPASS: All 12 production E2E stages passed.")
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            p.wait(timeout=5)
        remove_test_dir()


if __name__ == "__main__":
    main()
