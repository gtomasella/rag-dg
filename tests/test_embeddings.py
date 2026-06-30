from rag_dg.knowledge.embeddings import EmbeddingClient

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def test_embed_returns_fixed_dim_vector():
    client = EmbeddingClient(model=MODEL)
    v = client.embed("data governance")
    assert isinstance(v, list) and len(v) == 384
    assert all(isinstance(x, float) for x in v[:5])


def test_batch_matches_single():
    client = EmbeddingClient(model=MODEL)
    batch = client.embed_batch(["a", "b"])
    assert len(batch) == 2 and len(batch[0]) == 384


def test_reports_model_and_dim():
    client = EmbeddingClient(model=MODEL)
    assert client.model == MODEL
    assert client.dim == 384
