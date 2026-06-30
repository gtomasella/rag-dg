from typer.testing import CliRunner
from rag_dg.cli import app

runner = CliRunner()

def test_status_runs():
    result = runner.invoke(app, ["status"])
    assert result.exit_code == 0
    assert "rag-dg" in result.stdout.lower()

def test_ask_uses_service(monkeypatch):
    import rag_dg.cli as C
    def fake_build_service():
        class S:
            def query(self, q):
                return {"answer": "Encryption required [1].",
                        "citations": [{"marker": 1, "source": "https://eur-lex/gdpr"}],
                        "sources": [], "sufficient": True, "language": "en"}
        return S()
    monkeypatch.setattr(C, "_build_service", fake_build_service)
    result = runner.invoke(app, ["ask", "What does GDPR require?"])
    assert result.exit_code == 0
    assert "Encryption required" in result.stdout
    assert "https://eur-lex/gdpr" in result.stdout

def test_ask_shows_insufficient(monkeypatch):
    import rag_dg.cli as C
    def fake_build_service():
        class S:
            def query(self, q):
                return {"answer": "I don't have sufficient information...",
                        "citations": [], "sources": [], "sufficient": False,
                        "language": "en"}
        return S()
    monkeypatch.setattr(C, "_build_service", fake_build_service)
    result = runner.invoke(app, ["ask", "best pizza?"])
    assert result.exit_code == 0
    assert "sufficient" in result.stdout.lower()


def test_init_reports_already_installed(monkeypatch):
    import rag_dg.storage.distribution as D
    monkeypatch.setattr(D, "is_installed", lambda d: True)
    result = runner.invoke(app, ["init"])
    assert result.exit_code == 0
    assert "already installed" in result.stdout.lower()


def test_init_errors_when_no_kb_source(monkeypatch, tmp_path):
    import rag_dg.storage.distribution as D
    monkeypatch.setattr(D, "is_installed", lambda d: False)
    monkeypatch.chdir(tmp_path)  # no ./data/*.tar.gz here
    import rag_dg.cli as C
    monkeypatch.setattr(C, "_find_local_tarball", lambda: None)
    result = runner.invoke(app, ["init"])
    assert result.exit_code == 1
    assert "no kb source" in result.stdout.lower()


def test_find_local_tarball_prefers_project_data(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "data").mkdir()
    tb = tmp_path / "data" / "dg-knowledge-base-1.0.0.tar.gz"
    tb.write_bytes(b"stub")
    from rag_dg.cli import _find_local_tarball
    assert _find_local_tarball().resolve() == tb.resolve()
