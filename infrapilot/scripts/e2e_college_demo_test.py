#!/usr/bin/env python3
"""
10-Stage Live End-to-End Verification Suite for InfraPilot v3.0.0 + TaskPulse 3-Microservice App.
Boots all 3 real TaskPulse microservices (5101, 5102, 5103) + InfraPilot Control Plane (18000)
and verifies Auth/JWT, File System CRUD, Docker CRUD/Logs/Exec, Nagios live fault detection,
Ansible real playbook remediation, Terraform state plan/apply, and CLI commands.
"""
import os
import sys
import time
import json
import subprocess
import urllib.request
import urllib.error

WORKSPACE = "/working_dir/c_ca53553a22f68844"
DEMO_DIR = os.path.join(WORKSPACE, "work/demo_taskpulse_app")
DB_FILE = "/tmp/infrapilot_v3_e2e.db"
CP_PORT = 18000
CP_URL = f"http://127.0.0.1:{CP_PORT}"


def req_json(url: str, method: str = "GET", payload=None, token: str = None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    r = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(r, timeout=8) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    for f in (DB_FILE, "/tmp/taskpulse_app.db"):
        if os.path.exists(f):
            os.remove(f)

    env = os.environ.copy()
    env["INFRAPILOT_DB_PATH"] = DB_FILE
    env["PYTHONPATH"] = "/tmp/it_sync"

    print("[1/10] Starting TaskPulse Microservices (DB :5103, Backend :5102, Frontend :5101) & InfraPilot Control Plane (:18000)...")
    procs = [
        subprocess.Popen([sys.executable, os.path.join(DEMO_DIR, "services/db_service/app.py")], env=env),
        subprocess.Popen([sys.executable, os.path.join(DEMO_DIR, "services/backend_api/app.py")], env=env),
        subprocess.Popen([sys.executable, os.path.join(DEMO_DIR, "services/frontend_web/app.py")], env=env),
        subprocess.Popen([sys.executable, "-c", f"import sys; sys.path.insert(0, '/tmp/it_sync'); import uvicorn; from infrapilot.server import app; uvicorn.run(app, host='127.0.0.1', port={CP_PORT}, log_level='warning')"], env=env),
    ]

    try:
        for _ in range(40):
            try:
                req_json("http://127.0.0.1:5103/health")
                req_json("http://127.0.0.1:5102/health")
                req_json("http://127.0.0.1:5101/health")
                req_json(f"{CP_URL}/health")
                break
            except Exception:
                time.sleep(0.25)
        else:
            raise RuntimeError("Services failed to boot in time")

        print("[2/10] Verifying JWT Security Guard (HTTP 401 when unauthenticated) + admin/admin Login & Password Change...")
        try:
            req_json(f"{CP_URL}/api/v1/workspaces")
            raise AssertionError("Expected 401 Unauthorized without JWT!")
        except urllib.error.HTTPError as he:
            assert he.code == 401

        login1 = req_json(f"{CP_URL}/api/v1/auth/login", "POST", {"username": "admin", "password": "admin"})
        assert login1["user"]["must_change_password"] is True
        pw_res = req_json(f"{CP_URL}/api/v1/auth/change-password", "POST", {"username": "admin", "current_password": "admin", "new_password": "CollegeDemo!2026"})
        assert pw_res["user"]["must_change_password"] is False
        token = pw_res["access_token"]

        print("[3/10] Connecting TaskPulse Workspace & 4 DevOps Tools (Docker, Nagios, Ansible, Terraform)...")
        ws = req_json(f"{CP_URL}/api/v1/workspaces", "POST", {"name": "TaskPulse Microservices App", "root_path": DEMO_DIR, "endpoint_url": "http://127.0.0.1:5101"}, token=token)
        for name, prov, ep in [
            ("TaskPulse Docker Compose", "DOCKER", "http://127.0.0.1:2375"),
            ("TaskPulse Nagios Core", "NAGIOS", "http://127.0.0.1:5101/health"),
            ("TaskPulse Ansible Runner", "ANSIBLE", os.path.join(DEMO_DIR, "ansible/inventory.ini")),
            ("TaskPulse Terraform IaC", "TERRAFORM", os.path.join(DEMO_DIR, "terraform")),
        ]:
            req_json(f"{CP_URL}/api/v1/integrations", "POST", {"name": name, "provider": prov, "endpoint": ep, "workspace_id": ws["id"]}, token=token)

        print("[4/10] Testing Real DevOps File System CRUD (List, Read, Create, Modify, Rollback, Delete)...")
        files = req_json(f"{CP_URL}/api/v1/files", token=token)
        assert len(files) >= 15, f"Expected >=15 real files, got {len(files)}"
        tf_file = req_json(f"{CP_URL}/api/v1/files/content?path=terraform/main.tf", token=token)
        assert "docker_container" in tf_file["content"]
        req_json(f"{CP_URL}/api/v1/files/content", "PUT", {"path": "ansible/playbooks/temp_test.yml", "content": "---\n- name: Temp Test\n  hosts: all\n  tasks: []\n"}, token=token)
        req_json(f"{CP_URL}/api/v1/files/content", "PUT", {"path": "ansible/playbooks/temp_test.yml", "content": "---\n- name: Temp Test v2\n  hosts: all\n  tasks: []\n"}, token=token)
        rb = req_json(f"{CP_URL}/api/v1/files/rollback", "POST", {"path": "ansible/playbooks/temp_test.yml"}, token=token)
        assert "Temp Test\n" in rb["content"]
        req_json(f"{CP_URL}/api/v1/files?path=ansible/playbooks/temp_test.yml", "DELETE", token=token)

        print("[5/10] Testing Real Docker Service CRUD, Live Microservice Logs & Real Command Exec...")
        svcs = req_json(f"{CP_URL}/api/v1/docker/services", token=token)
        assert len(svcs) == 3 and all(s["status"] == "RUNNING" for s in svcs), f"Unexpected services: {svcs}"
        req_json(f"{CP_URL}/api/v1/docker/services", "POST", {"name": "taskpulse-cache", "image": "redis:7-alpine", "port": "6379:6379", "replicas": 1}, token=token)
        req_json(f"{CP_URL}/api/v1/docker/services/taskpulse-cache/scale", "PATCH", {"replicas": 2}, token=token)
        req_json(f"{CP_URL}/api/v1/docker/services/taskpulse-cache", "DELETE", token=token)
        logs = req_json(f"{CP_URL}/api/v1/docker/services/taskpulse-backend/logs", token=token)
        assert len(logs) >= 1
        ex = req_json(f"{CP_URL}/api/v1/docker/exec", "POST", {"target": "taskpulse-backend", "command": "ls -la"}, token=token)
        assert ex["exit_code"] == 0 and "docker-compose.yml" in ex["stdout"]

        print("[6/10] Testing Real Nagios Live Active Checks & .cfg CRUD...")
        nag_ok = req_json(f"{CP_URL}/api/v1/nagios/run", "POST", {}, token=token)
        assert nag_ok["ok"] == 3 and nag_ok["critical"] == 0, f"Expected 3 OK: {nag_ok}"
        req_json(f"{CP_URL}/api/v1/nagios/checks", "POST", {"host_name": "taskpulse-backend", "service_description": "Todos API Endpoint", "endpoint": "http://127.0.0.1:5102/api/todos"}, token=token)
        req_json(f"{CP_URL}/api/v1/nagios/checks?service_description=Todos%20API%20Endpoint", "DELETE", token=token)

        print("[7/10] Injecting Real Fault into Backend (:5102) -> Verifying Nagios CRITICAL & Auto-Incident...")
        req_json("http://127.0.0.1:5102/api/fault", "POST", {"reason": "Simulated production DB lock"})
        nag_crit = req_json(f"{CP_URL}/api/v1/nagios/run", "POST", {}, token=token)
        assert nag_crit["critical"] == 1, f"Expected 1 CRITICAL: {nag_crit}"
        incs = req_json(f"{CP_URL}/api/v1/incidents", token=token)
        assert len(incs) >= 1 and incs[0]["severity"] == "CRITICAL"

        print("[8/10] Executing Real Ansible Playbook (restart_backend.yml) -> Verifying Auto-Recovery...")
        ans_res = req_json(f"{CP_URL}/api/v1/ansible/run", "POST", {"file": "ansible/playbooks/restart_backend.yml"}, token=token)
        assert ans_res["status"] == "SUCCEEDED" and ans_res["failed"] == 0
        nag_healed = req_json(f"{CP_URL}/api/v1/nagios/run", "POST", {}, token=token)
        assert nag_healed["ok"] == 3 and nag_healed["critical"] == 0

        print("[9/10] Testing Real Terraform HCL CRUD, Drift Plan & State Apply...")
        req_json(f"{CP_URL}/api/v1/terraform/resources", "POST", {"type": "docker_volume", "name": "taskpulse_backup_vol", "attributes": {"name": "taskpulse_backups"}}, token=token)
        plan1 = req_json(f"{CP_URL}/api/v1/terraform/plan", "POST", {}, token=token)
        assert "docker_volume.taskpulse_backup_vol" in plan1["to_add"]
        app1 = req_json(f"{CP_URL}/api/v1/terraform/apply", "POST", {}, token=token)
        assert app1["added"] == 1
        req_json(f"{CP_URL}/api/v1/terraform/resources/docker_volume/taskpulse_backup_vol", "DELETE", token=token)
        app2 = req_json(f"{CP_URL}/api/v1/terraform/apply", "POST", {}, token=token)
        assert app2["destroyed"] == 1

        print("[10/10] Verifying Real `infrapilot` CLI Commands (status, files list, nagios check, terraform plan)...")
        for args in (["status"], ["files", "list"], ["nagios", "check"], ["terraform", "plan"]):
            res = subprocess.run([os.path.expanduser("~/.local/bin/infrapilot"), "--db-path", DB_FILE] + args, capture_output=True, text=True, timeout=10)
            assert res.returncode == 0, f"CLI failed: {args}\n{res.stderr}"

        print("\n✅ ALL 10 LIVE END-TO-END STAGES PASSED (TaskPulse 3 Microservices + InfraPilot v3.0 Control Plane)!")
    finally:
        for p in procs:
            p.terminate()
        for p in procs:
            p.wait(timeout=5)


if __name__ == "__main__":
    main()
