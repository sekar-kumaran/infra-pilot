"""
InfraPilot v4 — NagiosExecutor
Full Nagios control: .cfg CRUD, active checks, plugin listing, reload, validate.
"""
import os
import re
import time
import urllib.request
import urllib.error
import subprocess
from typing import Any, Dict, List, Optional

from ..workspace import WorkspaceFileEngine
from .base import utcnow_iso, _docker_api_post, _docker_api_post_json, _docker_container_exec


class NagiosExecutor:
    def __init__(self, root_path: str, nagios_web_url: str = "http://localhost/nagios"):
        self.root_path = root_path
        self.ws = WorkspaceFileEngine(root_path)
        layout = self.ws.discover_layout()

        # Auto-discover nagios_web_url from nagios.cfg
        discovered_web_url = None
        search_cfgs = list(layout.get("nagios_configs", []))
        for direct in ["nagios/nagios.cfg", "conf/nagios.cfg", "nagios.cfg"]:
            full_direct = os.path.join(root_path, direct)
            if os.path.isfile(full_direct) and direct not in search_cfgs:
                search_cfgs.insert(0, direct)

        for cfg_rel in search_cfgs:
            full_path = os.path.join(self.root_path, cfg_rel)
            if os.path.isfile(full_path):
                try:
                    with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                        for line in f:
                            clean = line.strip()
                            if clean.startswith("#") or clean.startswith(";"):
                                continue
                            if "nagios_web_url" in clean:
                                parts = clean.split("=", 1)
                                if len(parts) == 2:
                                    discovered_web_url = parts[1].strip()
                                    break
                except Exception:
                    pass
            if discovered_web_url:
                break

        self.nagios_web_url = (discovered_web_url or nagios_web_url or "http://localhost/nagios").rstrip("/")

        # Auto-discover primary services cfg
        svc_cfgs = [p for p in layout["nagios_configs"] if "service" in os.path.basename(p).lower()]
        self.primary_cfg_rel = (
            svc_cfgs[0] if svc_cfgs
            else (layout["nagios_configs"][0] if layout["nagios_configs"] else "nagios/conf.d/services.cfg")
        )

        # Nagios container name (auto-detected)
        self.nagios_container = self._find_nagios_container()

    def _find_nagios_container(self) -> Optional[str]:
        """Find the running nagios container by checking image name or container name."""
        from .base import _docker_api_get
        containers = _docker_api_get("/containers/json?all=1") or []
        fallback = None
        for c in containers:
            names = [n.lstrip("/") for n in (c.get("Names") or [])]
            img = (c.get("Image") or "").lower()
            state = (c.get("State") or "").lower()
            for name in names:
                if "nagios" in name.lower() or "nagios" in img:
                    if state == "running":
                        return names[0]
                    if not fallback:
                        fallback = names[0]
        return fallback

    def _parse_blocks(self, text: str, block_type: str) -> List[Dict[str, str]]:
        pattern = re.compile(rf"define\s+{block_type}\s*\{{(.*?)\}}", re.DOTALL | re.IGNORECASE)
        items = []
        for m in pattern.finditer(text):
            entry: Dict[str, str] = {}
            for line in m.group(1).splitlines():
                line = line.split("#", 1)[0].split(";", 1)[0].strip()
                if not line:
                    continue
                parts = re.split(r"\s+", line, maxsplit=1)
                if len(parts) == 2:
                    entry[parts[0].strip()] = parts[1].strip()
            if entry:
                items.append(entry)
        return items

    def list_checks(self) -> List[Dict[str, Any]]:
        layout = self.ws.discover_layout()
        checks = []
        for rel in layout["nagios_configs"]:
            full = os.path.join(self.root_path, rel)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
                for svc in self._parse_blocks(text, "service"):
                    svc["config_file"] = rel
                    checks.append(svc)
            except Exception:
                pass
        return checks

    def list_hosts(self) -> List[Dict[str, Any]]:
        layout = self.ws.discover_layout()
        hosts = []
        for rel in layout["nagios_configs"]:
            full = os.path.join(self.root_path, rel)
            try:
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
                for host in self._parse_blocks(text, "host"):
                    host["config_file"] = rel
                    hosts.append(host)
            except Exception:
                pass
        return hosts

    def list_cfg_files(self) -> List[Dict[str, Any]]:
        """List all .cfg files in workspace nagios directory with metadata."""
        result = []
        layout = self.ws.discover_layout()
        for rel in layout.get("nagios_configs", []):
            full = os.path.join(self.root_path, rel)
            try:
                stat = os.stat(full)
                with open(full, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                services = len(self._parse_blocks(content, "service"))
                hosts = len(self._parse_blocks(content, "host"))
                result.append({
                    "path": rel,
                    "filename": os.path.basename(rel),
                    "size_bytes": stat.st_size,
                    "service_count": services,
                    "host_count": hosts,
                    "lines": len(content.splitlines()),
                })
            except Exception as e:
                result.append({"path": rel, "filename": os.path.basename(rel), "error": str(e)})
        return result

    def list_plugins(self) -> List[Dict[str, Any]]:
        """List nagios plugin files from container or local path."""
        plugins = []
        # Try inside nagios container
        if self.nagios_container:
            res = _docker_container_exec(self.nagios_container, "ls -la /usr/local/nagios/libexec/ 2>/dev/null || ls -la /usr/lib/nagios/plugins/ 2>/dev/null")
            if res.get("exit_code", 1) == 0 and res.get("stdout"):
                for line in res["stdout"].splitlines():
                    parts = line.split()
                    if len(parts) >= 9 and not line.startswith("total"):
                        fname = parts[-1]
                        perms = parts[0]
                        size = parts[4] if len(parts) > 4 else "?"
                        is_exec = "x" in perms
                        plugins.append({
                            "name": fname,
                            "permissions": perms,
                            "size": size,
                            "executable": is_exec,
                            "source": "container",
                        })
                return plugins

        # Fallback: local nagios/plugins directory
        local_plugins_dir = os.path.join(self.root_path, "nagios", "plugins")
        if os.path.isdir(local_plugins_dir):
            for fname in sorted(os.listdir(local_plugins_dir)):
                fpath = os.path.join(local_plugins_dir, fname)
                stat = os.stat(fpath)
                plugins.append({
                    "name": fname,
                    "size": stat.st_size,
                    "executable": os.access(fpath, os.X_OK),
                    "source": "local",
                })
        return plugins

    def run_plugin(self, plugin_name: str, args: str = "") -> Dict[str, Any]:
        """Run a nagios plugin inside the nagios container."""
        if not self.nagios_container:
            return {"status": "error", "output": "Nagios container not found", "exit_code": 1}
        clean_plugin = os.path.basename(plugin_name.strip())
        cmd = (
            f"if [ -x /usr/local/nagios/libexec/{clean_plugin} ]; then "
            f"/usr/local/nagios/libexec/{clean_plugin} {args}; "
            f"elif [ -x /usr/lib/nagios/plugins/{clean_plugin} ]; then "
            f"/usr/lib/nagios/plugins/{clean_plugin} {args}; "
            f"else echo 'Plugin not found: {clean_plugin}'; exit 3; fi"
        ).strip()
        res = _docker_container_exec(self.nagios_container, cmd)
        # Nagios exit codes: 0=OK, 1=WARNING, 2=CRITICAL, 3=UNKNOWN
        state_map = {0: "OK", 1: "WARNING", 2: "CRITICAL", 3: "UNKNOWN"}
        ec = res.get("exit_code", 3)
        return {
            "plugin": plugin_name,
            "args": args,
            "exit_code": ec,
            "state": state_map.get(ec, "UNKNOWN"),
            "output": (res.get("stdout") or "") + (res.get("stderr") or ""),
        }

    def validate_cfg(self, cfg_path: Optional[str] = None) -> Dict[str, Any]:
        """Validate nagios config using nagios -v inside container, or basic syntax check."""
        if self.nagios_container:
            main_cfg = "/opt/nagios/etc/nagios.cfg"
            res = _docker_container_exec(self.nagios_container, f"nagios -v {main_cfg} 2>&1")
            output = (res.get("stdout") or "") + (res.get("stderr") or "")
            ok = res.get("exit_code", 1) == 0
            return {
                "valid": ok,
                "exit_code": res.get("exit_code", 1),
                "output": output,
                "method": "nagios -v (container)",
            }
        # Basic local syntax check
        target = os.path.join(self.root_path, cfg_path) if cfg_path else os.path.join(self.root_path, self.primary_cfg_rel)
        errors = []
        if os.path.isfile(target):
            with open(target, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            open_braces = text.count("{")
            close_braces = text.count("}")
            if open_braces != close_braces:
                errors.append(f"Brace mismatch: {open_braces} open vs {close_braces} close")
        return {"valid": len(errors) == 0, "output": "\n".join(errors) or "Syntax OK (local check)", "method": "local"}

    def reload_nagios(self) -> Dict[str, Any]:
        """Send reload signal to nagios (HUP) or restart the container."""
        if self.nagios_container:
            # Send SIGHUP to nagios process inside container
            res = _docker_container_exec(self.nagios_container, "kill -HUP $(cat /opt/nagios/var/nagios.lock 2>/dev/null || pgrep nagios) 2>&1 || true")
            return {
                "status": "reloaded",
                "container": self.nagios_container,
                "output": res.get("stdout", "") + res.get("stderr", ""),
            }
        return {"status": "no_container", "output": "No nagios container found"}

    def add_service_check(self, host_name: str, service_description: str, endpoint: str, warning_ms: int = 250, critical_ms: int = 1000) -> Dict[str, Any]:
        existing = ""
        full = os.path.join(self.root_path, self.primary_cfg_rel)
        if os.path.isfile(full):
            with open(full, "r", encoding="utf-8") as f:
                existing = f.read()
        block = f"""
define service {{
    use                     generic-service
    host_name               {host_name}
    service_description     {service_description}
    check_command           check_http!-u {endpoint}
    _endpoint               {endpoint}
    check_interval          1
    warning_ms              {warning_ms}
    critical_ms             {critical_ms}
}}
"""
        self.ws.write_file(self.primary_cfg_rel, existing.rstrip() + "\n" + block)
        return {"status": "created", "host_name": host_name, "service_description": service_description, "endpoint": endpoint, "file": self.primary_cfg_rel}

    def delete_service_check(self, service_description: str) -> Dict[str, Any]:
        layout = self.ws.discover_layout()
        pattern = re.compile(
            r"define\s+service\s*\{[^}]*service_description\s+" + re.escape(service_description) + r"[^}]*\}",
            re.DOTALL,
        )
        for rel in layout["nagios_configs"]:
            full = os.path.join(self.root_path, rel)
            with open(full, "r", encoding="utf-8") as f:
                text = f.read()
            new_text, count = pattern.subn("", text)
            if count > 0:
                self.ws.write_file(rel, new_text.strip() + "\n")
                return {"status": "deleted", "service_description": service_description, "file": rel}
        raise KeyError(f"Nagios service '{service_description}' not found in any .cfg file")

    def run_active_checks(self) -> Dict[str, Any]:
        checks = self.list_checks()
        results, issues = [], []
        for c in checks:
            ep = c.get("_endpoint", "")
            warn_ms = int(c.get("warning_ms", "250"))
            crit_ms = int(c.get("critical_ms", "1000"))
            t0 = time.time()
            state, output, http_code = "OK", "", None
            if ep.startswith(("http://", "https://")):
                try:
                    with urllib.request.urlopen(ep, timeout=3.0) as resp:
                        http_code = resp.status
                        latency = round((time.time() - t0) * 1000, 1)
                        if latency >= crit_ms:
                            state, output = "CRITICAL", f"HTTP CRITICAL - {ep} {latency}ms >= {crit_ms}ms"
                        elif latency >= warn_ms:
                            state, output = "WARNING", f"HTTP WARNING - {ep} {latency}ms >= {warn_ms}ms"
                        else:
                            state, output = "OK", f"HTTP OK: {http_code} - {latency}ms"
                except urllib.error.HTTPError as he:
                    http_code, latency = he.code, round((time.time() - t0) * 1000, 1)
                    state, output = "CRITICAL", f"HTTP CRITICAL: {ep} returned HTTP {he.code}"
                except Exception as e:
                    # Docker gateway fallback
                    fallback = ep.replace("127.0.0.1", "host.docker.internal").replace("localhost", "host.docker.internal")
                    try:
                        with urllib.request.urlopen(fallback, timeout=3.0) as fb:
                            http_code = fb.status
                            latency = round((time.time() - t0) * 1000, 1)
                            state, output = "OK", f"HTTP OK (via gateway): {http_code} - {latency}ms"
                    except Exception:
                        latency = round((time.time() - t0) * 1000, 1)
                        state, output = "CRITICAL", f"CRITICAL - Unreachable {ep}: {e}"
            else:
                latency = 0.0
                state, output = "WARNING", f"WARNING - No _endpoint in {c.get('config_file', '')}"

            rec = {
                "host_name": c.get("host_name", "host"),
                "service_description": c.get("service_description", "check"),
                "config_file": c.get("config_file", ""),
                "endpoint": ep,
                "state": state,
                "http_code": http_code,
                "latency_ms": latency,
                "output": output,
                "checked_at": utcnow_iso(),
            }
            results.append(rec)
            if state in ("WARNING", "CRITICAL"):
                issues.append(rec)

        return {
            "nagios_web_url": self.nagios_web_url,
            "checked_at": utcnow_iso(),
            "total": len(results),
            "ok": sum(1 for r in results if r["state"] == "OK"),
            "warning": sum(1 for r in results if r["state"] == "WARNING"),
            "critical": sum(1 for r in results if r["state"] == "CRITICAL"),
            "results": results,
            "issues": issues,
        }
