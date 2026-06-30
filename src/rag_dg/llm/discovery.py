"""Discover available LLM providers: local Ollama, Docker containers, Claude API."""
from __future__ import annotations

import shutil
import subprocess
import json
from dataclasses import dataclass, field


@dataclass
class LLMOption:
    provider: str          # "ollama" | "claude" | "docker-ollama"
    label: str             # human-readable label for menu
    model: str = ""        # e.g. "llama3.2:3b"
    host: str = ""         # e.g. "http://localhost:11434"
    container: str = ""    # Docker container name/id
    api_key: str = ""


@dataclass
class DiscoveryResult:
    docker_available: bool = False
    docker_running: bool = False
    ollama_local: bool = False
    ollama_local_models: list[str] = field(default_factory=list)
    docker_ollama_containers: list[dict] = field(default_factory=list)
    claude_api_key: str = ""
    options: list[LLMOption] = field(default_factory=list)


def _run(cmd: list[str], timeout: int = 10) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return 1, ""


def _check_ollama_local() -> tuple[bool, list[str]]:
    if not shutil.which("ollama"):
        return False, []
    code, out = _run(["ollama", "list"])
    if code != 0:
        return True, []
    models = []
    for line in out.splitlines()[1:]:
        name = line.split()[0] if line.strip() else ""
        if name:
            models.append(name)
    return True, models


def _check_docker() -> tuple[bool, bool]:
    if not shutil.which("docker"):
        return False, False
    code, _ = _run(["docker", "info"])
    return True, code == 0


def _find_docker_ollama_containers() -> list[dict]:
    code, out = _run([
        "docker", "ps",
        "--filter", "ancestor=ollama/ollama",
        "--format", "{{.ID}}\t{{.Names}}\t{{.Ports}}\t{{.Status}}"
    ])
    if code != 0 or not out.strip():
        return []
    containers = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        cid, name, ports, status = parts[0], parts[1], parts[2], parts[3]
        host = _extract_host_port(ports)
        containers.append({
            "id": cid, "name": name, "host": host, "status": status
        })
    return containers


def _extract_host_port(ports_str: str) -> str:
    for segment in ports_str.split(","):
        segment = segment.strip()
        if "11434" in segment and "->" in segment:
            left = segment.split("->")[0].strip()
            if ":" in left:
                parts = left.rsplit(":", 1)
                return f"http://localhost:{parts[1]}"
    return "http://localhost:11434"


def _list_docker_ollama_models(host: str) -> list[str]:
    try:
        import httpx
        resp = httpx.get(f"{host}/api/tags", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
    except Exception:
        pass
    return []


def _check_claude_api() -> str:
    import os
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if key.startswith("sk-ant-") and "your" not in key.lower():
        return key
    try:
        from dotenv import dotenv_values
        vals = dotenv_values(".env")
        key = vals.get("ANTHROPIC_API_KEY", "")
        if key.startswith("sk-ant-") and "your" not in key.lower():
            return key
    except Exception:
        pass
    return ""


def discover() -> DiscoveryResult:
    result = DiscoveryResult()

    result.ollama_local, result.ollama_local_models = _check_ollama_local()
    result.docker_available, result.docker_running = _check_docker()

    if result.docker_running:
        result.docker_ollama_containers = _find_docker_ollama_containers()
        for c in result.docker_ollama_containers:
            models = _list_docker_ollama_models(c["host"])
            c["models"] = models

    result.claude_api_key = _check_claude_api()

    result.options = _build_options(result)
    return result


def _build_options(r: DiscoveryResult) -> list[LLMOption]:
    opts: list[LLMOption] = []

    if r.ollama_local and r.ollama_local_models:
        for m in r.ollama_local_models:
            opts.append(LLMOption(
                provider="ollama", label=f"Ollama local: {m}",
                model=m, host="http://localhost:11434",
            ))
    elif r.ollama_local:
        opts.append(LLMOption(
            provider="ollama", label="Ollama local (no models pulled yet)",
            host="http://localhost:11434",
        ))

    for c in r.docker_ollama_containers:
        for m in c.get("models", []):
            opts.append(LLMOption(
                provider="docker-ollama",
                label=f"Docker [{c['name']}]: {m}",
                model=m, host=c["host"], container=c["name"],
            ))
        if not c.get("models"):
            opts.append(LLMOption(
                provider="docker-ollama",
                label=f"Docker [{c['name']}] (no models pulled)",
                host=c["host"], container=c["name"],
            ))

    if r.claude_api_key:
        opts.append(LLMOption(
            provider="claude", label="Claude API (Anthropic)",
            model="claude-haiku-4-5-20251001", api_key=r.claude_api_key,
        ))

    return opts
