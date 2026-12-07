"""
InfraPilot v4 — TerraformExecutor
Full Terraform control: plan, apply, destroy, validate, fmt, state, outputs, resource CRUD.
"""
import os
import re
import json
import shutil
import subprocess
from typing import Any, Dict, List, Optional

from ..workspace import WorkspaceFileEngine
from .base import utcnow_iso


class TerraformExecutor:
    def __init__(self, root_path: str):
        self.root_path = root_path
        self.ws = WorkspaceFileEngine(root_path)
        layout = self.ws.discover_layout()
        self.tf_rel_dir = layout["terraform_dirs"][0] if layout["terraform_dirs"] else "terraform"
        self.tf_dir = os.path.join(self.root_path, self.tf_rel_dir)
        self.state_rel = f"{self.tf_rel_dir}/terraform.tfstate" if self.tf_rel_dir != "." else "terraform.tfstate"
        self.main_tf_rel = f"{self.tf_rel_dir}/main.tf" if self.tf_rel_dir != "." else "main.tf"

    def _tf_bin(self) -> Optional[str]:
        if os.environ.get("INFRAPILOT_USE_NATIVE_TERRAFORM", "1") != "1":
            return None
        return shutil.which("terraform")

    def parse_desired_resources(self) -> List[Dict[str, Any]]:
        if not os.path.isdir(self.tf_dir):
            return []
        resources = []
        res_re = re.compile(r'resource\s+"([^"]+)"\s+"([^"]+)"\s*\{(.*?)\}', re.DOTALL)
        kv_re = re.compile(r'^\s*([a-zA-Z0-9_]+)\s*=\s*(.+?)\s*$')
        for fn in sorted(os.listdir(self.tf_dir)):
            if not fn.endswith(".tf"):
                continue
            full = os.path.join(self.tf_dir, fn)
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            for m in res_re.finditer(text):
                rtype, rname, body = m.group(1), m.group(2), m.group(3)
                attrs: Dict[str, str] = {}
                for line in body.splitlines():
                    km = kv_re.match(line.split("#", 1)[0])
                    if km:
                        attrs[km.group(1)] = km.group(2).strip().strip('"')
                rel = f"{self.tf_rel_dir}/{fn}" if self.tf_rel_dir != "." else fn
                resources.append({
                    "type": rtype,
                    "name": rname,
                    "address": f"{rtype}.{rname}",
                    "file": rel,
                    "attributes": attrs,
                })
        return resources

    def list_tf_files(self) -> List[Dict[str, Any]]:
        """List all .tf files with their resource counts."""
        result = []
        if not os.path.isdir(self.tf_dir):
            return result
        for fn in sorted(os.listdir(self.tf_dir)):
            if not fn.endswith(".tf"):
                continue
            full = os.path.join(self.tf_dir, fn)
            with open(full, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            resource_count = len(re.findall(r'^\s*resource\s+"', content, re.MULTILINE))
            var_count = len(re.findall(r'^\s*variable\s+"', content, re.MULTILINE))
            output_count = len(re.findall(r'^\s*output\s+"', content, re.MULTILINE))
            result.append({
                "file": fn,
                "path": f"{self.tf_rel_dir}/{fn}",
                "size_bytes": os.path.getsize(full),
                "lines": len(content.splitlines()),
                "resource_count": resource_count,
                "variable_count": var_count,
                "output_count": output_count,
            })
        return result

    def load_state(self) -> Dict[str, Any]:
        sf = os.path.join(self.root_path, self.state_rel)
        if not os.path.isfile(sf):
            return {"version": 4, "terraform_version": "1.8.4", "serial": 0, "resources": []}
        with open(sf, "r", encoding="utf-8") as f:
            return json.load(f)

    def show_state(self) -> Dict[str, Any]:
        """Return full parsed state with resource tree."""
        state = self.load_state()
        resources = state.get("resources", [])
        tree = {}
        for r in resources:
            rtype = r.get("type", "unknown")
            if rtype not in tree:
                tree[rtype] = []
            tree[rtype].append({
                "name": r.get("name", ""),
                "address": f"{r.get('type', '')}.{r.get('name', '')}",
                "attributes": r.get("attributes", {}),
            })
        return {
            "serial": state.get("serial", 0),
            "terraform_version": state.get("terraform_version", "unknown"),
            "total_resources": len(resources),
            "resource_types": list(tree.keys()),
            "resources_by_type": tree,
            "raw": state,
        }

    def get_outputs(self) -> Dict[str, Any]:
        """Extract output values from .tf files and state."""
        outputs = {}
        if os.path.isdir(self.tf_dir):
            out_re = re.compile(r'output\s+"([^"]+)"\s*\{(.*?)\}', re.DOTALL)
            for fn in sorted(os.listdir(self.tf_dir)):
                if not fn.endswith(".tf"):
                    continue
                with open(os.path.join(self.tf_dir, fn), "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
                for m in out_re.finditer(text):
                    oname, obody = m.group(1), m.group(2)
                    val_m = re.search(r'value\s*=\s*(.+?)(?:\n|$)', obody)
                    desc_m = re.search(r'description\s*=\s*"([^"]*)"', obody)
                    outputs[oname] = {
                        "name": oname,
                        "value": val_m.group(1).strip() if val_m else "(computed)",
                        "description": desc_m.group(1) if desc_m else "",
                    }
        return {"outputs": outputs, "count": len(outputs)}

    def validate(self) -> Dict[str, Any]:
        """Run terraform validate (native binary or local HCL check)."""
        tf_bin = self._tf_bin()
        if tf_bin and os.path.isdir(self.tf_dir):
            proc = subprocess.run(
                [tf_bin, "validate", "-json"],
                cwd=self.tf_dir, capture_output=True, text=True, timeout=30
            )
            try:
                result = json.loads(proc.stdout)
                return {
                    "valid": result.get("valid", False),
                    "error_count": result.get("error_count", 0),
                    "warning_count": result.get("warning_count", 0),
                    "diagnostics": result.get("diagnostics", []),
                    "stdout": proc.stdout,
                    "tool": "terraform validate",
                }
            except json.JSONDecodeError:
                pass
            return {
                "valid": proc.returncode == 0,
                "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
                "tool": "terraform validate",
            }

        # Local HCL syntax check
        errors = []
        if os.path.isdir(self.tf_dir):
            for fn in os.listdir(self.tf_dir):
                if not fn.endswith(".tf"):
                    continue
                with open(os.path.join(self.tf_dir, fn), "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
                opens = text.count("{")
                closes = text.count("}")
                if opens != closes:
                    errors.append(f"{fn}: brace mismatch ({opens} open, {closes} close)")
        return {
            "valid": not errors,
            "output": "\n".join(errors) or "HCL syntax OK (local check)",
            "tool": "local",
        }

    def fmt(self) -> Dict[str, Any]:
        """Run terraform fmt (or simulate formatting)."""
        tf_bin = self._tf_bin()
        if tf_bin and os.path.isdir(self.tf_dir):
            proc = subprocess.run(
                [tf_bin, "fmt", "-recursive"],
                cwd=self.tf_dir, capture_output=True, text=True, timeout=15
            )
            return {
                "status": "formatted" if proc.returncode == 0 else "failed",
                "files_changed": [l.strip() for l in proc.stdout.splitlines() if l.strip()],
                "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
                "tool": "terraform fmt",
            }
        return {"status": "skipped", "output": "terraform binary not available", "tool": "local"}

    def plan(self) -> Dict[str, Any]:
        tf_bin = self._tf_bin()
        if tf_bin and os.path.isdir(self.tf_dir):
            proc = subprocess.run(
                [tf_bin, "plan", "-no-color"],
                cwd=self.tf_dir, capture_output=True, text=True, timeout=120
            )
            return {
                "tf_dir": self.tf_rel_dir,
                "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
                "exit_code": proc.returncode,
                "tool": "terraform plan (native)",
                "serial": self.load_state().get("serial", 0),
            }

        desired = {r["address"]: r for r in self.parse_desired_resources()}
        state = self.load_state()
        current = {f"{r['type']}.{r['name']}": r for r in state.get("resources", [])}
        to_add, to_change, to_destroy = [], [], []
        lines = [f"Terraform Plan ({self.tf_rel_dir}):\n"]
        for addr, r in desired.items():
            if addr not in current:
                to_add.append(addr)
                lines.append(f"  + resource \"{r['type']}\" \"{r['name']}\" (create)")
            elif current[addr].get("attributes") != r["attributes"]:
                to_change.append(addr)
                lines.append(f"  ~ resource \"{r['type']}\" \"{r['name']}\" (update in-place)")
        for addr in current:
            if addr not in desired:
                to_destroy.append(addr)
                lines.append(f"  - resource \"{addr}\" (destroy)")
        if not (to_add or to_change or to_destroy):
            lines.append("No changes. Your infrastructure matches the configuration.")
        else:
            lines.append(f"\nPlan: {len(to_add)} to add, {len(to_change)} to change, {len(to_destroy)} to destroy.")
        return {
            "tf_dir": self.tf_rel_dir,
            "to_add": to_add,
            "to_change": to_change,
            "to_destroy": to_destroy,
            "drift_detected": bool(to_add or to_change or to_destroy),
            "stdout": "\n".join(lines),
            "serial": state.get("serial", 0),
            "tool": "infrapilot-hcl-engine",
        }

    def apply(self) -> Dict[str, Any]:
        tf_bin = self._tf_bin()
        if tf_bin and os.path.isdir(self.tf_dir):
            proc = subprocess.run(
                [tf_bin, "apply", "-auto-approve", "-no-color"],
                cwd=self.tf_dir, capture_output=True, text=True, timeout=300
            )
            return {
                "status": "APPLIED" if proc.returncode == 0 else "FAILED",
                "tf_dir": self.tf_rel_dir,
                "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
                "tool": "terraform apply (native)",
                "serial": self.load_state().get("serial", 0),
            }

        p = self.plan()
        desired = self.parse_desired_resources()
        state = self.load_state()
        state["serial"] = int(state.get("serial", 0)) + 1
        state["resources"] = [{"type": r["type"], "name": r["name"], "attributes": r["attributes"]} for r in desired]
        self.ws.write_file(self.state_rel, json.dumps(state, indent=2) + "\n")
        return {
            "status": "APPLIED",
            "tf_dir": self.tf_rel_dir,
            "added": len(p.get("to_add", [])),
            "changed": len(p.get("to_change", [])),
            "destroyed": len(p.get("to_destroy", [])),
            "serial": state["serial"],
            "total_resources": len(desired),
            "stdout": p["stdout"] + f"\n\nApply complete! Resources: {len(p.get('to_add',[]))} added, {len(p.get('to_change',[]))} changed. (Serial #{state['serial']})",
            "tool": "infrapilot-hcl-engine",
        }

    def destroy(self) -> Dict[str, Any]:
        tf_bin = self._tf_bin()
        if tf_bin and os.path.isdir(self.tf_dir):
            proc = subprocess.run(
                [tf_bin, "destroy", "-auto-approve", "-no-color"],
                cwd=self.tf_dir, capture_output=True, text=True, timeout=300
            )
            return {
                "status": "DESTROYED" if proc.returncode == 0 else "FAILED",
                "tf_dir": self.tf_rel_dir,
                "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
                "tool": "terraform destroy (native)",
            }

        state = self.load_state()
        count = len(state.get("resources", []))
        state["serial"] = int(state.get("serial", 0)) + 1
        state["resources"] = []
        self.ws.write_file(self.state_rel, json.dumps(state, indent=2) + "\n")
        return {
            "status": "DESTROYED",
            "destroyed": count,
            "serial": state["serial"],
            "stdout": f"Destroy complete! Resources: {count} destroyed. (Serial #{state['serial']})",
            "tool": "infrapilot-hcl-engine",
        }

    def add_resource(self, rtype: str, rname: str, attributes: Dict[str, Any]) -> Dict[str, Any]:
        existing = ""
        full = os.path.join(self.root_path, self.main_tf_rel)
        if os.path.isfile(full):
            with open(full, "r", encoding="utf-8") as f:
                existing = f.read()
        attr_lines = "\n".join([f'  {k} = "{v}"' for k, v in attributes.items()])
        block = f'\nresource "{rtype}" "{rname}" {{\n{attr_lines}\n}}\n'
        self.ws.write_file(self.main_tf_rel, existing.rstrip() + "\n" + block)
        return {"status": "created", "address": f"{rtype}.{rname}", "file": self.main_tf_rel}

    def delete_resource(self, rtype: str, rname: str) -> Dict[str, Any]:
        layout = self.ws.discover_layout()
        pattern = re.compile(rf'resource\s+"{re.escape(rtype)}"\s+"{re.escape(rname)}"\s*\{{[^}}]*\}}', re.DOTALL)
        for rel in layout["terraform_files"]:
            full = os.path.join(self.root_path, rel)
            with open(full, "r", encoding="utf-8") as f:
                text = f.read()
            new_text, count = pattern.subn("", text)
            if count > 0:
                self.ws.write_file(rel, new_text.strip() + "\n")
                return {"status": "deleted", "address": f"{rtype}.{rname}", "file": rel}
        raise KeyError(f"Resource {rtype}.{rname} not found in any .tf file")
