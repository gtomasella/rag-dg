import pytest
from rag_dg.knowledge.ingestion import guard_embedding_model
from rag_dg.manifest import ManifestMismatch


def test_guard_allows_matching_model():
    guard_embedding_model(manifest_model="m1", runtime_model="m1")  # no raise


def test_guard_blocks_mismatched_model():
    with pytest.raises(ManifestMismatch):
        guard_embedding_model(manifest_model="m1", runtime_model="m2")
