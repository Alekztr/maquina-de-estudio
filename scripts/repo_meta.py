#!/usr/bin/env python3
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config.json"


def normalize_github_url(raw_url: str) -> str:
    url = raw_url.strip()
    ssh_match = re.match(r"^git@github\.com:([^/]+)/(.+?)(?:\.git)?$", url)
    if ssh_match:
        return f"https://github.com/{ssh_match.group(1)}/{ssh_match.group(2)}"
    https_match = re.match(r"^https?://github\.com/([^/]+)/(.+?)(?:\.git)?/?$", url)
    if https_match:
        return f"https://github.com/{https_match.group(1)}/{https_match.group(2)}"
    return url


def get_repo_metadata() -> dict:
    config = {}
    if CONFIG_PATH.exists():
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

    repo_url = config.get("github_repo_url", "https://github.com/Alekztr/maquina-de-estudio")
    source = "config.json"

    if config.get("auto_detect_git_remote", True):
        try:
            res = subprocess.run(
                ["git", "remote", "get-url", "origin"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=3,
            )
            if res.returncode == 0 and "github.com" in res.stdout:
                repo_url = normalize_github_url(res.stdout)
                source = "git_remote_origin"
        except Exception:
            pass

    owner = "Alekztr"
    repo_name = "maquina-de-estudio"
    m = re.match(r"^https?://github\.com/([^/]+)/([^/]+)$", repo_url)
    if m:
        owner, repo_name = m.group(1), m.group(2)

    return {
        "project_name": config.get("project_name", "Máquina de Estudio"),
        "repo_url": repo_url,
        "owner": owner,
        "repo_name": repo_name,
        "show_repo_star_banner": config.get("show_repo_star_banner", True),
        "detected_from": source,
    }


if __name__ == "__main__":
    print(json.dumps(get_repo_metadata(), indent=2, ensure_ascii=False))
