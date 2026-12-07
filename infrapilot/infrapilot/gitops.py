"""Real GitOps Engine for InfraPilot v4.0 (git status, diff, commit, log, revert)."""
import os
import subprocess
from typing import Any, Dict, List


class GitOpsEngine:
    def __init__(self, root_path: str):
        self.root_path = os.path.abspath(root_path)

    def _run(self, args: List[str]) -> subprocess.CompletedProcess:
        return subprocess.run(["git"] + args, cwd=self.root_path, capture_output=True, text=True, timeout=15)

    def is_git_repo(self) -> bool:
        return os.path.isdir(os.path.join(self.root_path, ".git"))

    def ensure_repo(self) -> Dict[str, Any]:
        if not self.is_git_repo():
            self._run(["init"])
            self._run(["config", "user.name", "InfraPilot GitOps"])
            self._run(["config", "user.email", "gitops@infrapilot.io"])
            self._run(["add", "-A"])
            self._run(["commit", "-m", "chore: initial InfraPilot GitOps baseline"])
            return {"initialized": True}
        return {"initialized": False}

    def status(self) -> Dict[str, Any]:
        if not self.is_git_repo():
            return {"is_git_repo": False, "branch": None, "changed_files": [], "diff": ""}
        br = self._run(["rev-parse", "--abbrev-ref", "HEAD"]).stdout.strip() or "main"
        st = self._run(["status", "--porcelain"]).stdout.splitlines()
        diff = self._run(["diff"]).stdout
        return {"is_git_repo": True, "branch": br, "changed_files": st, "diff": diff}

    def commit(self, message: str, author: str = "admin") -> Dict[str, Any]:
        self.ensure_repo()
        self._run(["config", "user.name", author])
        self._run(["config", "user.email", f"{author}@infrapilot.io"])
        self._run(["add", "-A"])
        res = self._run(["commit", "-m", message])
        sha = self._run(["rev-parse", "--short", "HEAD"]).stdout.strip()
        return {
            "status": "committed" if res.returncode == 0 else "nothing_to_commit",
            "commit_sha": sha,
            "message": message,
            "stdout": (res.stdout + "\n" + res.stderr).strip(),
        }

    def log(self, limit: int = 10) -> List[Dict[str, str]]:
        if not self.is_git_repo():
            return []
        res = self._run(["log", f"-n{limit}", "--pretty=format:%h|%an|%ai|%s"])
        out = []
        for line in res.stdout.splitlines():
            parts = line.split("|", 3)
            if len(parts) == 4:
                out.append({"sha": parts[0], "author": parts[1], "date": parts[2], "message": parts[3]})
        return out
