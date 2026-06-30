import json, pytest
from rag_dg.manifest import EmbeddingManifest, ManifestMismatch, verify_manifest

def test_roundtrip(tmp_path):
    m = EmbeddingManifest(model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                          dim=384, distance="cosine", db_version="1.0.0")
    p = tmp_path / "embedding_manifest.json"
    m.save(p)
    loaded = EmbeddingManifest.load(p)
    assert loaded == m

def test_verify_passes_on_match(tmp_path):
    m = EmbeddingManifest(model="x", dim=384, distance="cosine", db_version="1.0.0")
    p = tmp_path / "embedding_manifest.json"; m.save(p)
    verify_manifest(p, runtime_model="x", runtime_dim=384)  # no raise

def test_verify_hardfails_on_model_mismatch(tmp_path):
    m = EmbeddingManifest(model="x", dim=384, distance="cosine", db_version="1.0.0")
    p = tmp_path / "embedding_manifest.json"; m.save(p)
    with pytest.raises(ManifestMismatch):
        verify_manifest(p, runtime_model="DIFFERENT", runtime_dim=384)

def test_verify_hardfails_on_dim_mismatch(tmp_path):
    m = EmbeddingManifest(model="x", dim=384, distance="cosine", db_version="1.0.0")
    p = tmp_path / "embedding_manifest.json"; m.save(p)
    with pytest.raises(ManifestMismatch):
        verify_manifest(p, runtime_model="x", runtime_dim=512)
