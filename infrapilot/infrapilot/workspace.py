"""
App-Agnostic DevOps Workspace & File Control Engine for InfraPilot v4.0.
Recursively auto-discovers Docker, Nagios, Ansible, Terraform, and .env files in ANY repository layout.
"""
import os
import json
import shutil
import difflib
from typing import Any, Dict, List, Tuple

try:
    import yaml
except ImportError:
    yaml = None


def classify_file(rel_path: str) -> str:
    low = rel_path.lower()
    base = os.path.basename(low)
    if "dockerfile" in base or "docker-compose" in base or base in ("compose.yml", "compose.yaml"):
        return "docker"
    if "nagios" in low or base.endswith(".cfg"):
        return "nagios"
    if "ansible" in low or "playbook" in low or base.endswith(".ini") or base == "hosts":
        return "ansible"
    if "terraform" in low or base.endswith((".tf", ".tfvars", ".tfstate")):
        return "terraform"
    if base == ".env" or base.startswith(".env."):
        return "secrets"
    return "application"


def validate_file_content(rel_path: str, content: str) -> Tuple[bool, List[str]]:
    low = rel_path.lower()
    if low.endswith((".yml", ".yaml")) and yaml is not None:
        try:
            yaml.safe_load(content)
        except Exception as e:
            return False, [f"YAML Syntax Error: {e}"]
    elif low.endswith((".json", ".tfstate")):
        try:
            json.loads(content)
        except Exception as e:
            return False, [f"JSON Syntax Error: {e}"]
    elif low.endswith((".tf", ".cfg")):
        if content.count("{") != content.count("}"):
            return False, [f"Unbalanced braces in {rel_path}: {content.count('{')} '{{' vs {content.count('}')} '}}'"]
    return True, []


class WorkspaceFileEngine:
    def __init__(self, root_path: str):
        self.root_path = os.path.abspath(root_path)
        if not os.path.isdir(self.root_path):
            raise FileNotFoundError(f"Workspace path does not exist: {self.root_path}")

    def _safe_path(self, rel_path: str) -> str:
        clean = rel_path.lstrip("/").replace("\\", "/")
        full = os.path.abspath(os.path.join(self.root_path, clean))
        if not (full == self.root_path or full.startswith(self.root_path + os.sep)):
            raise ValueError("Path traversal blocked outside connected workspace root.")
        return full

    def list_files(self, category: str = "all") -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        skip_dirs = {".git", "__pycache__", "node_modules", ".next", ".venv", "venv", ".terraform"}
        for root, dirs, files in os.walk(self.root_path):
            dirs[:] = [d for d in sorted(dirs) if d not in skip_dirs]
            for fn in sorted(files):
                if fn.endswith((".pyc", ".db", ".db-shm", ".db-wal", ".bak")):
                    continue
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, self.root_path).replace("\\", "/")
                cat = classify_file(rel)
                if category != "all" and cat != category.lower():
                    continue
                st = os.stat(full)
                results.append({
                    "path": rel,
                    "name": fn,
                    "category": cat,
                    "size_bytes": st.st_size,
                    "writable": os.access(full, os.W_OK),
                })
        return results

    def discover_layout(self) -> Dict[str, Any]:
        """Auto-discovers DevOps files anywhere in the connected workspace (zero hardcoded paths)."""
        all_files = self.list_files("all")
        compose_files = [f["path"] for f in all_files if "compose" in f["name"].lower() and f["name"].lower().endswith((".yml", ".yaml"))]
        dockerfiles = [f["path"] for f in all_files if "dockerfile" in f["name"].lower()]
        nagios_cfgs = [f["path"] for f in all_files if f["category"] == "nagios" and f["path"].endswith(".cfg")]
        ansible_playbooks = [f["path"] for f in all_files if f["category"] == "ansible" and f["path"].endswith((".yml", ".yaml"))]
        ansible_inventories = [f["path"] for f in all_files if f["category"] == "ansible" and (f["name"].endswith(".ini") or f["name"] == "hosts")]
        tf_files = [f["path"] for f in all_files if f["path"].endswith(".tf")]
        tf_dirs = sorted({os.path.dirname(p) or "." for p in tf_files})
        return {
            "total_files": len(all_files),
            "compose_files": compose_files,
            "dockerfiles": dockerfiles,
            "nagios_configs": nagios_cfgs,
            "ansible_playbooks": ansible_playbooks,
            "ansible_inventories": ansible_inventories,
            "terraform_files": tf_files,
            "terraform_dirs": tf_dirs,
        }

    def read_file(self, rel_path: str) -> Dict[str, Any]:
        full = self._safe_path(rel_path)
        if not os.path.isfile(full):
            raise FileNotFoundError(f"File not found: {rel_path}")
        with open(full, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return {
            "path": rel_path,
            "category": classify_file(rel_path),
            "content": content,
            "size_bytes": len(content.encode("utf-8")),
            "has_backup": os.path.isfile(full + ".bak"),
        }

    def preview_diff(self, rel_path: str, new_content: str) -> Dict[str, Any]:
        full = self._safe_path(rel_path)
        old_lines = []
        if os.path.isfile(full):
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                old_lines = f.readlines()
        new_lines = new_content.splitlines(keepends=True)
        diff_text = "".join(difflib.unified_diff(old_lines, new_lines, fromfile=f"a/{rel_path}", tofile=f"b/{rel_path}"))
        ok, errs = validate_file_content(rel_path, new_content)
        return {"path": rel_path, "valid": ok, "errors": errs, "diff": diff_text or "(No changes)"}

    def write_file(self, rel_path: str, content: str, create_if_missing: bool = True) -> Dict[str, Any]:
        ok, errs = validate_file_content(rel_path, content)
        if not ok:
            raise ValueError("; ".join(errs))
        full = self._safe_path(rel_path)
        existed = os.path.isfile(full)
        if not existed and not create_if_missing:
            raise FileNotFoundError(f"File does not exist: {rel_path}")
        os.makedirs(os.path.dirname(full), exist_ok=True)
        diff_text = ""
        if existed:
            with open(full, "r", encoding="utf-8", errors="replace") as old_f:
                old_lines = old_f.readlines()
            shutil.copy2(full, full + ".bak")
            diff_text = "".join(difflib.unified_diff(old_lines, content.splitlines(keepends=True), fromfile=f"a/{rel_path}", tofile=f"b/{rel_path}"))
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        return {
            "path": rel_path,
            "category": classify_file(rel_path),
            "status": "updated" if existed else "created",
            "size_bytes": len(content.encode("utf-8")),
            "diff": diff_text,
            "backup_created": existed,
        }

    def rollback_file(self, rel_path: str) -> Dict[str, Any]:
        full = self._safe_path(rel_path)
        bak = full + ".bak"
        if not os.path.isfile(bak):
            raise FileNotFoundError(f"No backup available to rollback: {rel_path}")
        shutil.copy2(bak, full)
        return self.read_file(rel_path)

    def delete_file(self, rel_path: str) -> Dict[str, Any]:
        full = self._safe_path(rel_path)
        if not os.path.isfile(full):
            raise FileNotFoundError(f"File not found: {rel_path}")
        os.remove(full)
        if os.path.isfile(full + ".bak"):
            os.remove(full + ".bak")
        return {"path": rel_path, "status": "deleted"}
