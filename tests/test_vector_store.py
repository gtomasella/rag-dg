from rag_dg.storage.vector_store import ChromaStore


def test_add_and_query_core(tmp_path):
    store = ChromaStore(path=str(tmp_path / "db"), dim=3)
    store.add("dg_core",
              ids=["1", "2"],
              embeddings=[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
              documents=["alpha", "beta"],
              metadatas=[{"source": "u1", "lang": "en"}, {"source": "u2", "lang": "en"}])
    hits = store.query("dg_core", embedding=[1.0, 0.0, 0.0], k=1)
    assert hits[0]["document"] == "alpha"
    assert hits[0]["metadata"]["source"] == "u1"
    assert 0.0 <= hits[0]["score"] <= 1.0


def test_query_both_merges(tmp_path):
    store = ChromaStore(path=str(tmp_path / "db"), dim=3)
    store.add("dg_core", ids=["1"], embeddings=[[1.0, 0.0, 0.0]],
              documents=["core doc"], metadatas=[{"source": "core"}])
    store.add("user_local", ids=["2"], embeddings=[[0.9, 0.1, 0.0]],
              documents=["user doc"], metadatas=[{"source": "dama"}])
    hits = store.query_both(embedding=[1.0, 0.0, 0.0], k=2)
    sources = {h["metadata"]["source"] for h in hits}
    assert sources == {"core", "dama"}


def test_all_docs_for_bm25(tmp_path):
    store = ChromaStore(path=str(tmp_path / "db"), dim=3)
    store.add("dg_core", ids=["1"], embeddings=[[1.0, 0.0, 0.0]],
              documents=["alpha"], metadatas=[{"source": "u1"}])
    docs = store.all_docs()
    assert docs[0]["text"] == "alpha" and docs[0]["id"] == "1"
