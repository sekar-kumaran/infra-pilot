"""
InfraPilot v4 — AnsibleExecutor
Full Ansible control: playbook CRUD, run, dry-run, lint, inventory, roles.
"""
import os
import re
import shutil
import subprocess
import urllib.request
from typing import Any, Dict, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

from ..workspace import WorkspaceFileEngine
from .base import utcnow_iso


class AnsibleExecutor:
    def __init__(self, root_path: str):
        self.root_path = root_path
        self.ws = WorkspaceFileEngine(root_path)

    def _layout(self):
        return self.ws.discover_layout()

    def _ansible_bin(self) -> Optional[str]:
        return shutil.which("ansible-playbook")

    def list_playbooks(self) -> List[Dict[str, Any]]:
        layout = self._layout()
        items = []
        for rel in layout["ansible_playbooks"]:
            full = os.path.join(self.root_path, rel)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    raw = f.read()
                parsed = yaml.safe_load(raw) if yaml else []
                plays = parsed if isinstance(parsed, list) else []
                first = plays[0] if plays and isinstance(plays[0], dict) else {}
                tasks = first.get("tasks") or []
                size = os.path.getsize(full)
                items.append({
                    "file": rel,
                    "name": first.get("name", os.path.basename(rel)),
                    "hosts": first.get("hosts", "all"),
                    "task_count": len(tasks),
                    "tasks": [t.get("name", "task") for t in tasks if isinstance(t, dict)],
                    "size_bytes": size,
                    "plays": len(plays),
                    "vars": first.get("vars", {}),
                    "gather_facts": first.get("gather_facts", True),
                })
            except Exception as e:
                items.append({"file": rel, "name": os.path.basename(rel), "error": str(e)})
        return items

    def list_inventories(self) -> List[Dict[str, Any]]:
        layout = self._layout()
        items = []
        for rel in layout.get("ansible_inventories", []):
            full = os.path.join(self.root_path, rel)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                items.append({
                    "file": rel,
                    "filename": os.path.basename(rel),
                    "size_bytes": os.path.getsize(full),
                    "lines": len(content.splitlines()),
                    "content_preview": content[:500],
                })
            except Exception as e:
                items.append({"file": rel, "error": str(e)})
        return items

    def list_roles(self) -> List[Dict[str, Any]]:
        """Discover Ansible roles directory."""
        roles_dir = os.path.join(self.root_path, "ansible", "roles")
        items = []
        if os.path.isdir(roles_dir):
            for entry in sorted(os.listdir(roles_dir)):
                rpath = os.path.join(roles_dir, entry)
                if os.path.isdir(rpath):
                    subdirs = [d for d in os.listdir(rpath) if os.path.isdir(os.path.join(rpath, d))]
                    items.append({
                        "name": entry,
                        "path": f"ansible/roles/{entry}",
                        "subdirs": subdirs,
                        "has_tasks": "tasks" in subdirs,
                        "has_handlers": "handlers" in subdirs,
                        "has_templates": "templates" in subdirs,
                        "has_vars": "vars" in subdirs,
                    })
        return items

    def create_playbook(self, filename: str, play_name: str, hosts: str, task_name: str, url: str, method: str = "GET") -> Dict[str, Any]:
        if not filename.endswith((".yml", ".yaml")):
            filename += ".yml"
        layout = self._layout()
        base_dir = os.path.dirname(layout["ansible_playbooks"][0]) if layout["ansible_playbooks"] else "ansible/playbooks"
        rel = f"{base_dir}/{os.path.basename(filename)}"
        doc = [{
            "name": play_name,
            "hosts": hosts,
            "gather_facts": False,
            "tasks": [{"name": task_name, "uri": {"url": url, "method": method.upper(), "status_code": 200}}],
        }]
        res = self.ws.write_file(rel, "---\n" + (yaml.safe_dump(doc, sort_keys=False) if yaml else str(doc)))
        return {"status": "created", "file": rel, "play_name": play_name, "size_bytes": res["size_bytes"]}

    def lint_playbook(self, rel_path: str) -> Dict[str, Any]:
        """Run ansible-lint or --syntax-check on a playbook."""
        full = os.path.join(self.root_path, rel_path)
        if not os.path.isfile(full):
            return {"status": "error", "output": f"Playbook not found: {rel_path}"}

        # Try ansible-lint first
        lint_bin = shutil.which("ansible-lint")
        if lint_bin:
            proc = subprocess.run([lint_bin, full], cwd=self.root_path, capture_output=True, text=True, timeout=30)
            return {
                "playbook": rel_path,
                "tool": "ansible-lint",
                "exit_code": proc.returncode,
                "passed": proc.returncode == 0,
                "output": (proc.stdout + "\n" + proc.stderr).strip(),
            }

        # Try ansible-playbook --syntax-check
        ap_bin = self._ansible_bin()
        if ap_bin:
            proc = subprocess.run([ap_bin, "--syntax-check", full], cwd=self.root_path, capture_output=True, text=True, timeout=15)
            return {
                "playbook": rel_path,
                "tool": "ansible-playbook --syntax-check",
                "exit_code": proc.returncode,
                "passed": proc.returncode == 0,
                "output": (proc.stdout + "\n" + proc.stderr).strip(),
            }

        # Fallback: local YAML parse
        errors = []
        try:
            with open(full, "r", encoding="utf-8") as f:
                content = f.read()
            if yaml:
                parsed = yaml.safe_load(content)
                if not isinstance(parsed, list):
                    errors.append("Playbook must be a YAML list of plays")
            else:
                errors.append("PyYAML not available for syntax check")
        except Exception as e:
            errors.append(f"YAML parse error: {e}")
        return {
            "playbook": rel_path,
            "tool": "local-yaml",
            "exit_code": 1 if errors else 0,
            "passed": not errors,
            "output": "\n".join(errors) or "YAML syntax OK",
        }

    def syntax_check(self, rel_path: str) -> Dict[str, Any]:
        return self.lint_playbook(rel_path)

    def run_playbook(self, rel_path: str, check_mode: bool = False) -> Dict[str, Any]:
        """Run ansible-playbook (native binary if available), else built-in YAML task runner."""
        ap_bin = self._ansible_bin()
        layout = self._layout()
        if ap_bin and os.environ.get("INFRAPILOT_USE_NATIVE_ANSIBLE", "1") == "1" and layout.get("ansible_inventories"):
            inv = os.path.join(self.root_path, layout["ansible_inventories"][0])
            pb = os.path.join(self.root_path, rel_path)
            cmd = [ap_bin, "-i", inv, pb] + (["--check", "--diff"] if check_mode else [])
            try:
                proc = subprocess.run(cmd, cwd=self.root_path, capture_output=True, text=True, timeout=60)
                return {
                    "playbook": rel_path,
                    "engine": "ansible-playbook (native)",
                    "check_mode": check_mode,
                    "status": "SUCCEEDED" if proc.returncode == 0 else "FAILED",
                    "ok": 1 if proc.returncode == 0 else 0,
                    "changed": 0 if check_mode else (1 if proc.returncode == 0 else 0),
                    "failed": 0 if proc.returncode == 0 else 1,
                    "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
                    "executed_at": utcnow_iso(),
                }
            except Exception as e:
                return {"playbook": rel_path, "engine": "ansible-playbook (native)", "status": "ERROR", "stdout": str(e), "executed_at": utcnow_iso()}

        # Built-in YAML task runner
        data = self.ws.read_file(rel_path)
        plays = (yaml.safe_load(data["content"]) if yaml else []) or []
        lines = ["[Dry-Run Mode — no mutations]" if check_mode else "[Live Execution Mode]"]
        ok_c = chg_c = fail_c = 0

        for play in (plays if isinstance(plays, list) else []):
            pname, hosts = play.get("name", rel_path), play.get("hosts", "all")
            lines.append(f"\nPLAY [{pname}] ({hosts}) " + "*" * 36)
            for task in (play.get("tasks") or []):
                tname = task.get("name", "Task")
                lines.append(f"\nTASK [{tname}] " + "*" * 36)
                if "uri" in task:
                    u = task["uri"]
                    url, method, expected = u.get("url", ""), (u.get("method") or "GET").upper(), int(u.get("status_code", 200))
                    if check_mode and method in ("POST", "PUT", "DELETE"):
                        ok_c += 1
                        lines.append(f"ok: [{hosts}] => (check_mode: would send {method} {url})")
                        continue
                    try:
                        req = urllib.request.Request(url, method=method, data=b"{}" if method in ("POST", "PUT") else None, headers={"Content-Type": "application/json"})
                        with urllib.request.urlopen(req, timeout=5) as resp:
                            if resp.status == expected:
                                ok_c += 1
                                if method in ("POST", "PUT", "DELETE"):
                                    chg_c += 1
                                    lines.append(f"changed: [{hosts}] => (status={resp.status})")
                                else:
                                    lines.append(f"ok: [{hosts}] => (status={resp.status})")
                            else:
                                fail_c += 1
                                lines.append(f"fatal: [{hosts}] => expected {expected}, got {resp.status}")
                    except Exception as e:
                        fail_c += 1
                        lines.append(f"fatal: [{hosts}] => {e}")
                elif "command" in task or "shell" in task:
                    cmd_str = task.get("command") or task.get("shell")
                    if check_mode:
                        ok_c += 1
                        lines.append(f"ok: [{hosts}] => (check_mode: would run `{cmd_str}`)")
                    else:
                        try:
                            proc = subprocess.run(cmd_str, shell=True, cwd=self.root_path, capture_output=True, text=True, timeout=15)
                            if proc.returncode == 0:
                                ok_c += 1; chg_c += 1
                                lines.append(f"changed: [{hosts}] => rc=0")
                            else:
                                fail_c += 1
                                lines.append(f"fatal: [{hosts}] => rc={proc.returncode} {proc.stderr.strip()[:120]}")
                        except Exception as e:
                            fail_c += 1
                            lines.append(f"fatal: [{hosts}] => {e}")
                else:
                    ok_c += 1
                    lines.append(f"ok: [{hosts}] => (module: {list(task.keys())[0] if task else 'unknown'})")

        lines.append("\nPLAY RECAP " + "*" * 46)
        lines.append(f"target : ok={ok_c}  changed={chg_c}  unreachable=0  failed={fail_c}")
        return {
            "playbook": rel_path,
            "engine": "infrapilot-ansible-runner",
            "check_mode": check_mode,
            "status": "SUCCEEDED" if fail_c == 0 else "FAILED",
            "ok": ok_c, "changed": chg_c, "failed": fail_c,
            "stdout": "\n".join(lines),
            "executed_at": utcnow_iso(),
        }

    def dry_run_playbook(self, rel_path: str) -> Dict[str, Any]:
        return self.run_playbook(rel_path, check_mode=True)

    def delete_playbook(self, rel_path: str) -> Dict[str, Any]:
        return self.ws.delete_file(rel_path)
