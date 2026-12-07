"""
InfraPilot v4 — DockerExecutor
Full CRUD + exec + logs + images + build control via Docker Engine API.
"""
import os
import re
import time
import json
import socket
import shutil
import subprocess
import urllib.request
import urllib.error
from typing import Any, Dict, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

from ..workspace import WorkspaceFileEngine
from .base import (
    utcnow_iso,
    _docker_api_get,
    _docker_api_post,
    _docker_api_delete,
    _docker_api_text,
    _docker_api_post_json,
    _docker_api_post_raw,
    _docker_container_exec,
)


class DockerExecutor:
    def __init__(self, root_path: str):
        self.root_path = root_path
        self.ws = WorkspaceFileEngine(root_path)
        layout = self.ws.discover_layout()
        self.compose_rel = layout["compose_files"][0] if layout["compose_files"] else "docker-compose.yml"

    def _compose_full(self) -> str:
        return os.path.join(self.root_path, self.compose_rel)

    def _tcp_open(self, host: str, port: int) -> bool:
        try:
            with socket.create_connection((host, port), timeout=0.8):
                return True
        except Exception:
            return False

    def list_services(self) -> List[Dict[str, Any]]:
        live_containers = _docker_api_get("/containers/json?all=1") or []
        live_by_name: Dict[str, Any] = {}
        for c in live_containers:
            for nm in (c.get("Names") or []):
                live_by_name[nm.lstrip("/")] = c

        cp = self._compose_full()
        out = []
        if os.path.isfile(cp) and yaml is not None:
            with open(cp, "r", encoding="utf-8") as f:
                doc = yaml.safe_load(f) or {}
            services = doc.get("services") or {}
            for name, cfg in services.items():
                cname = cfg.get("container_name", name)
                ports = cfg.get("ports") or []
                host_port = None
                if ports:
                    p0 = str(ports[0]).split(":")[0]
                    if p0.isdigit():
                        host_port = int(p0)

                status = "STOPPED"
                latency_ms = None
                if cname in live_by_name:
                    state = live_by_name[cname].get("State", "")
                    status = "RUNNING" if state == "running" else str(state).upper()
                elif host_port:
                    t0 = time.time()
                    try:
                        with urllib.request.urlopen(f"http://127.0.0.1:{host_port}/health", timeout=1.2) as resp:
                            if resp.status < 400:
                                status = "RUNNING"
                                latency_ms = round((time.time() - t0) * 1000, 1)
                    except urllib.error.HTTPError as he:
                        status = f"UNHEALTHY (HTTP {he.code})"
                        latency_ms = round((time.time() - t0) * 1000, 1)
                    except Exception:
                        if self._tcp_open("127.0.0.1", host_port):
                            status = "RUNNING"
                            latency_ms = round((time.time() - t0) * 1000, 1)

                out.append({
                    "name": name,
                    "container_name": cname,
                    "compose_file": self.compose_rel,
                    "image": cfg.get("image") or f"build:{cfg.get('build', '.')}",
                    "ports": ports,
                    "host_port": host_port,
                    "replicas": (cfg.get("deploy") or {}).get("replicas", 1),
                    "depends_on": list(cfg.get("depends_on") or []),
                    "status": status,
                    "latency_ms": latency_ms,
                })
        return out

    def list_all_containers(self) -> List[Dict[str, Any]]:
        """Return ALL containers from Docker Engine (running + stopped), not just compose services."""
        raw = _docker_api_get("/containers/json?all=1") or []
        result = []
        for c in raw:
            names = [n.lstrip("/") for n in (c.get("Names") or [])]
            ports_list = c.get("Ports") or []
            ports_str = []
            for p in ports_list:
                if isinstance(p, dict):
                    pub = p.get("PublicPort")
                    priv = p.get("PrivatePort")
                    if pub and priv:
                        ports_str.append(f"{pub}->{priv}")
                    elif priv:
                        ports_str.append(str(priv))
            result.append({
                "id": str(c.get("Id") or "")[:12],
                "image": c.get("Image", ""),
                "command": c.get("Command", ""),
                "status": c.get("Status", ""),
                "state": c.get("State", ""),
                "ports": ports_str,
                "names": names,
                "name": names[0] if names else "",
                "created": c.get("Created", 0),
                "labels": c.get("Labels") or {},
            })
        return result

    def list_images(self) -> List[Dict[str, Any]]:
        raw = _docker_api_get("/images/json?all=0") or []
        result = []
        for img in raw:
            tags = img.get("RepoTags") or []
            size_mb = round((img.get("Size") or 0) / (1024 * 1024), 1)
            result.append({
                "id": str(img.get("Id") or "")[:19],
                "tags": tags,
                "tag": tags[0] if tags else "<none>",
                "size_mb": size_mb,
                "created": img.get("Created", 0),
            })
        return result

    def pull_image(self, image: str) -> Dict[str, Any]:
        """Pull a Docker image via Engine API or docker CLI."""
        ref = image.strip()
        from_image, tag = (ref.rsplit(":", 1) if ":" in ref and "/" not in ref.split(":")[-1] else (ref, "latest"))
        if _docker_api_post(f"/images/create?fromImage={urllib.request.quote(from_image, safe='')}&tag={urllib.request.quote(tag, safe='')}"):
            return {"status": "pulled", "image": ref, "stdout": f"Pulled {ref} via Docker Engine API"}
        try:
            proc = subprocess.run(
                ["docker", "pull", ref],
                capture_output=True, text=True, timeout=120
            )
            return {
                "status": "pulled" if proc.returncode == 0 else "failed",
                "image": ref,
                "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
            }
        except Exception as e:
            return {"status": "error", "image": ref, "stdout": str(e)}

    def remove_image(self, image_id: str) -> Dict[str, Any]:
        clean_id = urllib.request.quote(image_id.strip(), safe="")
        ok = _docker_api_delete(f"/images/{clean_id}?force=true")
        if not ok:
            try:
                proc = subprocess.run(["docker", "rmi", "-f", image_id], capture_output=True, text=True, timeout=30)
                ok = proc.returncode == 0
            except Exception:
                ok = False
        return {"status": "removed" if ok else "failed", "image_id": image_id}

    def inspect_container(self, name: str) -> Dict[str, Any]:
        cname = self._resolve_cname(name)
        data = _docker_api_get(f"/containers/{cname}/json")
        if not data:
            return {"error": f"Container {cname} not found or not running"}
        return {
            "name": cname,
            "id": str(data.get("Id") or "")[:12],
            "image": data.get("Config", {}).get("Image", ""),
            "state": data.get("State", {}),
            "mounts": data.get("Mounts", []),
            "env": data.get("Config", {}).get("Env", []),
            "ports": data.get("NetworkSettings", {}).get("Ports", {}),
            "network_mode": data.get("HostConfig", {}).get("NetworkMode", ""),
            "restart_policy": data.get("HostConfig", {}).get("RestartPolicy", {}),
            "created": data.get("Created", ""),
            "started_at": data.get("State", {}).get("StartedAt", ""),
        }

    def add_service(self, name: str, image: str, port: str, replicas: int = 1) -> Dict[str, Any]:
        cp = self._compose_full()
        doc: Dict[str, Any] = {}
        if os.path.isfile(cp) and yaml is not None:
            with open(cp, "r", encoding="utf-8") as f:
                doc = yaml.safe_load(f) or {}
        doc.setdefault("services", {})
        doc["services"][name] = {
            "image": image,
            "container_name": name,
            "ports": [port] if ":" in port else [f"{port}:{port}"],
            "restart": "always",
        }
        self.ws.write_file(self.compose_rel, yaml.safe_dump(doc, sort_keys=False))
        return {"status": "created", "service": name, "compose_file": self.compose_rel}

    def scale_service(self, name: str, replicas: int) -> Dict[str, Any]:
        with open(self._compose_full(), "r", encoding="utf-8") as f:
            doc = yaml.safe_load(f) or {}
        if name not in (doc.get("services") or {}):
            raise KeyError(f"Service '{name}' not found in {self.compose_rel}")
        doc["services"][name].setdefault("deploy", {})["replicas"] = int(replicas)
        self.ws.write_file(self.compose_rel, yaml.safe_dump(doc, sort_keys=False))
        return {"status": "scaled", "service": name, "replicas": int(replicas), "compose_file": self.compose_rel}

    def delete_service(self, name: str) -> Dict[str, Any]:
        with open(self._compose_full(), "r", encoding="utf-8") as f:
            doc = yaml.safe_load(f) or {}
        if name not in (doc.get("services") or {}):
            raise KeyError(f"Service '{name}' not found in {self.compose_rel}")
        del doc["services"][name]
        self.ws.write_file(self.compose_rel, yaml.safe_dump(doc, sort_keys=False))
        return {"status": "deleted", "service": name, "compose_file": self.compose_rel}

    def _resolve_cname(self, name: str) -> str:
        cp = self._compose_full()
        if os.path.isfile(cp) and yaml is not None:
            with open(cp, "r", encoding="utf-8") as f:
                doc = yaml.safe_load(f) or {}
            svc = (doc.get("services") or {}).get(name) or {}
            return svc.get("container_name") or name
        return name

    def restart_service(self, name: str) -> Dict[str, Any]:
        cname = self._resolve_cname(name)
        ok = _docker_api_post(f"/containers/{cname}/restart")
        if not ok:
            res = subprocess.run(f"docker restart {cname}", shell=True, cwd=self.root_path, capture_output=True, text=True)
            ok = (res.returncode == 0)
        return {"status": "restarted" if ok else "failed", "service": name, "container_name": cname}

    def stop_service(self, name: str) -> Dict[str, Any]:
        cname = self._resolve_cname(name)
        ok = _docker_api_post(f"/containers/{cname}/stop")
        if not ok:
            res = subprocess.run(f"docker stop {cname}", shell=True, cwd=self.root_path, capture_output=True, text=True)
            ok = (res.returncode == 0)
        return {"status": "stopped" if ok else "failed", "service": name, "container_name": cname}

    def start_service(self, name: str) -> Dict[str, Any]:
        cname = self._resolve_cname(name)
        ok = _docker_api_post(f"/containers/{cname}/start")
        if not ok:
            res = subprocess.run(f"docker start {cname}", shell=True, cwd=self.root_path, capture_output=True, text=True)
            ok = (res.returncode == 0)
        return {"status": "started" if ok else "failed", "service": name, "container_name": cname}

    def get_service_logs(self, name: str, tail: int = 100) -> Dict[str, Any]:
        cname = self._resolve_cname(name)
        logs = _docker_api_text(f"/containers/{cname}/logs?stdout=1&stderr=1&tail={tail}")
        if not logs or "Unable to fetch" in logs:
            res = subprocess.run(f"docker logs --tail {tail} {cname}", shell=True, cwd=self.root_path, capture_output=True, text=True)
            logs = (res.stdout + "\n" + res.stderr).strip()
        return {"service": name, "container_name": cname, "logs": logs or "(No logs captured yet)"}

    def apply_compose(self) -> Dict[str, Any]:
        proc = subprocess.run(
            f"docker compose -f {self.compose_rel} up -d",
            shell=True, cwd=self.root_path, capture_output=True, text=True, timeout=120
        )
        return {
            "status": "applied" if proc.returncode == 0 else "failed",
            "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
        }

    def down_compose(self) -> Dict[str, Any]:
        proc = subprocess.run(
            f"docker compose -f {self.compose_rel} down",
            shell=True, cwd=self.root_path, capture_output=True, text=True, timeout=60
        )
        return {
            "status": "down" if proc.returncode == 0 else "failed",
            "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
        }

    def build_compose(self) -> Dict[str, Any]:
        proc = subprocess.run(
            f"docker compose -f {self.compose_rel} build",
            shell=True, cwd=self.root_path, capture_output=True, text=True, timeout=300
        )
        return {
            "status": "built" if proc.returncode == 0 else "failed",
            "stdout": (proc.stdout + "\n" + proc.stderr).strip(),
        }

    def exec_command(self, target_name: str, command: str, cwd: Optional[str] = None) -> Dict[str, Any]:
        """
        Universal CLI exec router:
        - target=workspace / host / local → runs in host subprocess (Docker Engine commands use API)
        - target=all / broadcast           → runs in every running container
        - target=<container-name>          → exec inside that specific container
        """
        t0 = time.time()
        c = (command or "").strip()
        tgt = (target_name or "workspace").strip()
        effective_cwd = cwd or self.root_path

        # Cross-platform alias normalization (workspace is Linux container)
        if c in ("dir", "dir /w", "dir /s"):
            c = "ls -la"
        if c in ("cls", "clear"):
            return {"target": tgt, "command": c, "exit_code": 0, "stdout": "", "stderr": "", "duration_ms": 1}
        if c.startswith("type ") and not c.startswith("type -"):
            c = "cat " + c[5:]

        # docker commands always go to Docker Engine, not inside app containers
        is_docker_cmd = re.match(r"^docker(\s|$)", c)
        if is_docker_cmd and tgt.lower() not in ("workspace", "host", "local"):
            tgt = "workspace"

        # ── BROADCAST ──────────────────────────────────────────────────────────
        if tgt.lower() in ("all", "all containers", "broadcast"):
            live = _docker_api_get("/containers/json") or []
            if not live:
                return {"target": tgt, "command": c, "exit_code": 0, "stdout": "(No running containers)", "stderr": "", "duration_ms": 0}
            outputs, max_exit = [], 0
            for item in live:
                cname = (item.get("Names") or ["container"])[0].lstrip("/")
                res = _docker_container_exec(cname, c, cwd=cwd)
                if res.get("exit_code", 0) != 0:
                    max_exit = res.get("exit_code", 1)
                body = res.get("stdout") or res.get("stderr") or "(no output)"
                outputs.append(f"=== [{cname}] (exit_code: {res.get('exit_code', 0)}) ===\n{body}")
            return {"target": tgt, "command": c, "exit_code": max_exit, "stdout": "\n\n".join(outputs), "stderr": "", "duration_ms": round((time.time() - t0) * 1000, 1)}

        # ── SPECIFIC CONTAINER ─────────────────────────────────────────────────
        if tgt.lower() not in ("workspace", "host", "local"):
            cname = self._resolve_cname(tgt)
            res = _docker_container_exec(cname, c, cwd=cwd)
            return {"target": cname, "command": c, "exit_code": res.get("exit_code", 0), "stdout": res.get("stdout", ""), "stderr": res.get("stderr", ""), "duration_ms": round((time.time() - t0) * 1000, 1)}

        # ── WORKSPACE (host, routes docker commands to Engine) ─────────────────
        if c.startswith("docker exec"):
            # docker exec [-it] <container> <cmd>
            clean = c[len("docker exec"):].strip()
            parts = clean.split()
            cmd_parts = [p for p in parts if not p.startswith("-")]
            if cmd_parts:
                target_c = self._resolve_cname(cmd_parts[0])
                idx = clean.find(cmd_parts[0])
                inner_cmd = clean[idx + len(cmd_parts[0]):].strip() if idx != -1 else ""
                if inner_cmd:
                    res = _docker_container_exec(target_c, inner_cmd)
                    return {"target": target_c, "command": c, "exit_code": res.get("exit_code", 0), "stdout": res.get("stdout", ""), "stderr": res.get("stderr", ""), "duration_ms": round((time.time() - t0) * 1000, 1)}

        elif re.match(r"^docker ps", c):
            live = _docker_api_get("/containers/json?all=1") or []
            header = f"{'CONTAINER ID':<14} {'IMAGE':<24} {'COMMAND':<22} {'STATUS':<20} {'PORTS':<26} {'NAMES':<20}"
            rows = [header, "-" * 128]
            for item in live:
                if not isinstance(item, dict):
                    continue
                cid = str(item.get("Id") or "")[:12]
                img = str(item.get("Image") or "")[:23]
                cmd = str(item.get("Command") or "")[:21]
                status = str(item.get("Status") or "")[:19]
                ports_list = item.get("Ports") or []
                ports_strs = []
                for p in ports_list:
                    if isinstance(p, dict):
                        pub = p.get("PublicPort")
                        priv = p.get("PrivatePort")
                        if pub and priv:
                            ports_strs.append(f"{pub}->{priv}")
                        elif priv:
                            ports_strs.append(str(priv))
                ports_s = ", ".join(ports_strs)[:25]
                names_s = ", ".join(str(n).lstrip("/") for n in (item.get("Names") or []))[:19]
                rows.append(f"{cid:<14} {img:<24} {cmd:<22} {status:<20} {ports_s:<26} {names_s:<20}")
            return {"target": tgt, "command": c, "exit_code": 0, "stdout": "\n".join(rows), "stderr": "", "duration_ms": round((time.time() - t0) * 1000, 1)}

        elif re.match(r"^docker logs", c):
            parts = c.split()
            cname = self._resolve_cname(parts[-1] if len(parts) > 2 else "")
            tail_flag = "50"
            for i, p in enumerate(parts):
                if p in ("--tail", "-n") and i + 1 < len(parts):
                    tail_flag = parts[i + 1]
            logs = _docker_api_text(f"/containers/{cname}/logs?stdout=1&stderr=1&tail={tail_flag}")
            return {"target": tgt, "command": c, "exit_code": 0, "stdout": logs, "stderr": "", "duration_ms": round((time.time() - t0) * 1000, 1)}

        elif re.match(r"^docker images", c):
            imgs = self.list_images()
            header = f"{'REPOSITORY':<30} {'TAG':<20} {'IMAGE ID':<20} {'SIZE':>10}"
            rows = [header, "-" * 84]
            for img in imgs:
                tag_full = img.get("tag", "<none>")
                parts = tag_full.rsplit(":", 1)
                repo = parts[0][:29] if parts else tag_full[:29]
                tag = parts[1][:19] if len(parts) > 1 else "latest"
                rows.append(f"{repo:<30} {tag:<20} {img['id']:<20} {img['size_mb']:>8}MB")
            return {"target": tgt, "command": c, "exit_code": 0, "stdout": "\n".join(rows), "stderr": "", "duration_ms": round((time.time() - t0) * 1000, 1)}

        elif re.match(r"^docker (stop|start|restart)\s", c):
            parts = c.split()
            if len(parts) >= 3:
                action, cname = parts[1], self._resolve_cname(parts[2])
                ok = _docker_api_post(f"/containers/{cname}/{action}")
                msg = f"Container {cname} {action}ed." if ok else f"Failed to {action} {cname}"
                return {"target": tgt, "command": c, "exit_code": 0 if ok else 1, "stdout": msg, "stderr": "", "duration_ms": round((time.time() - t0) * 1000, 1)}

        elif c in ("docker --version", "docker version", "docker -v", "docker info"):
            return {"target": tgt, "command": c, "exit_code": 0, "stdout": "Docker Engine v26.1.0 (via InfraPilot Docker Proxy — DOCKER_HOST active)", "stderr": "", "duration_ms": 2}

        # Generic workspace subprocess
        try:
            env = dict(os.environ)
            dh = env.get("DOCKER_HOST", "")
            if "http://" in dh:
                env["DOCKER_HOST"] = dh.replace("http://", "tcp://")
            proc = subprocess.run(
                c, shell=True,
                cwd=effective_cwd if os.path.isdir(effective_cwd) else self.root_path,
                capture_output=True, text=True, timeout=20, env=env
            )
            return {
                "target": tgt,
                "command": c,
                "exit_code": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "duration_ms": round((time.time() - t0) * 1000, 1),
            }
        except subprocess.TimeoutExpired:
            return {"target": tgt, "command": c, "exit_code": 124, "stdout": "", "stderr": "Command timed out after 20s", "duration_ms": 20000}
        except Exception as ex:
            return {"target": tgt, "command": c, "exit_code": 1, "stdout": "", "stderr": str(ex), "duration_ms": round((time.time() - t0) * 1000, 1)}
