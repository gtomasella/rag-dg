from rag_dg.retrieval.retriever import HybridRetriever, RetrievedChunk


class _StubStore:
    def __init__(self, hits, docs):
        self._hits = hits
        self._docs = docs

    def query_both(self, embedding, k):
        return self._hits[:k]

    def all_docs(self):
        return self._docs


class _StubEmbed:
    dim = 3

    def embed(self, text):
        return [1.0, 0.0, 0.0]


def test_retrieve_returns_chunks_sorted_by_score():
    hits = [
        {"document": "gdpr article 32 encryption", "metadata": {"source": "u-gdpr"}, "score": 0.81},
        {"document": "data governance policy", "metadata": {"source": "u-dg"}, "score": 0.55},
    ]
    docs = [
        {"id": "1", "text": "gdpr article 32 encryption", "metadata": {"source": "u-gdpr"}},
        {"id": "2", "text": "data governance policy", "metadata": {"source": "u-dg"}},
    ]
    r = HybridRetriever(store=_StubStore(hits, docs), embedder=_StubEmbed())
    out = r.retrieve("what does gdpr require", k=2)
    assert all(isinstance(c, RetrievedChunk) for c in out)
    assert out[0].score >= out[1].score
    assert out[0].source.startswith("u-")


def test_top_score_exposed():
    hits = [{"document": "x", "metadata": {"source": "s"}, "score": 0.42}]
    r = HybridRetriever(
        store=_StubStore(hits, [{"id": "1", "text": "x", "metadata": {"source": "s"}}]),
        embedder=_StubEmbed(),
    )
    out = r.retrieve("q", k=1)
    assert out[0].score == 0.42
