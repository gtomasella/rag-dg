"""Tests for LLM provider discovery."""
from unittest.mock import patch, MagicMock
from rag_dg.llm.discovery import (
    discover, _check_ollama_local, _check_docker,
    _find_docker_ollama_containers, _extract_host_port,
    _build_options, DiscoveryResult, LLMOption,
)


def test_extract_host_port_standard():
    assert _extract_host_port("0.0.0.0:11434->11434/tcp") == "http://localhost:11434"


def test_extract_host_port_custom():
    assert _extract_host_port("0.0.0.0:9999->11434/tcp") == "http://localhost:9999"


def test_extract_host_port_no_match():
    assert _extract_host_port("something else") == "http://localhost:11434"


def test_build_options_ollama_local_with_models():
    r = DiscoveryResult(ollama_local=True, ollama_local_models=["llama3.2:3b", "phi3:mini"])
    opts = _build_options(r)
    assert len(opts) == 2
    assert opts[0].provider == "ollama"
    assert opts[0].model == "llama3.2:3b"
    assert opts[1].model == "phi3:mini"


def test_build_options_ollama_local_no_models():
    r = DiscoveryResult(ollama_local=True, ollama_local_models=[])
    opts = _build_options(r)
    assert len(opts) == 1
    assert opts[0].model == ""
    assert "no models" in opts[0].label.lower()


def test_build_options_docker_container():
    r = DiscoveryResult(
        docker_running=True,
        docker_ollama_containers=[{
            "id": "abc", "name": "platform_ollama",
            "host": "http://localhost:11434", "status": "Up",
            "models": ["llama3.2:3b"],
        }],
    )
    opts = _build_options(r)
    assert len(opts) == 1
    assert opts[0].provider == "docker-ollama"
    assert opts[0].container == "platform_ollama"
    assert opts[0].model == "llama3.2:3b"


def test_build_options_claude_api():
    r = DiscoveryResult(claude_api_key="sk-ant-test123")
    opts = _build_options(r)
    assert len(opts) == 1
    assert opts[0].provider == "claude"
    assert opts[0].api_key == "sk-ant-test123"


def test_build_options_empty():
    r = DiscoveryResult()
    opts = _build_options(r)
    assert opts == []


def test_build_options_all_sources():
    r = DiscoveryResult(
        ollama_local=True, ollama_local_models=["phi3:mini"],
        docker_running=True,
        docker_ollama_containers=[{
            "id": "x", "name": "my-ollama",
            "host": "http://localhost:11434", "status": "Up",
            "models": ["llama3.2:3b"],
        }],
        claude_api_key="sk-ant-abc",
    )
    opts = _build_options(r)
    assert len(opts) == 3
    providers = [o.provider for o in opts]
    assert "ollama" in providers
    assert "docker-ollama" in providers
    assert "claude" in providers


@patch("rag_dg.llm.discovery.shutil.which", return_value=None)
def test_check_ollama_local_not_installed(mock_which):
    found, models = _check_ollama_local()
    assert not found
    assert models == []


@patch("rag_dg.llm.discovery.shutil.which", return_value="/usr/bin/ollama")
@patch("rag_dg.llm.discovery._run", return_value=(0, "NAME\nllama3.2:3b\nphi3:mini"))
def test_check_ollama_local_with_models(mock_run, mock_which):
    found, models = _check_ollama_local()
    assert found
    assert models == ["llama3.2:3b", "phi3:mini"]


@patch("rag_dg.llm.discovery.shutil.which", return_value=None)
def test_check_docker_not_installed(mock_which):
    avail, running = _check_docker()
    assert not avail
    assert not running
