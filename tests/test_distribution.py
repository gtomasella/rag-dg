import json
import tarfile
from pathlib import Path
import pytest

from rag_dg.storage.distribution import is_installed, install_from_tarball
from rag_dg.manifest import ManifestMismatch


def _make_tarball(tmp_path) -> Path:
    kb = tmp_path / "kb"
    kb.mkdir()
    (kb / "embedding_manifest.json").write_text(
        json.dumps(
            {
                "model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                "dim": 384,
                "distance": "cosine",
                "db_version": "1.0.0",
            }
        ),
        encoding="utf-8",
    )
    (kb / "chroma.sqlite3").write_text("fake-db", encoding="utf-8")
    tar = tmp_path / "kb.tar.gz"
    with tarfile.open(tar, "w:gz") as t:
        t.add(kb, arcname=".")
    return tar


def test_install_verifies_manifest_and_marks_installed(tmp_path):
    tar = _make_tarball(tmp_path)
    dest = tmp_path / "data"
    install_from_tarball(
        tar,
        dest,
        runtime_model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        runtime_dim=384,
    )
    assert is_installed(dest)
    assert (dest / "embedding_manifest.json").exists()


def test_install_rejects_mismatched_model(tmp_path):
    tar = _make_tarball(tmp_path)
    dest = tmp_path / "data"
    with pytest.raises(ManifestMismatch):
        install_from_tarball(tar, dest, runtime_model="OTHER", runtime_dim=384)
    assert not is_installed(dest)
