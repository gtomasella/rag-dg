from rag_dg.retrieval.retriever import RetrievedChunk
from rag_dg.service import RAGService


class _StubRetriever:
    def __init__(self, chunks):
        self._chunks = chunks

    def retrieve(self, query, k=5):
        return self._chunks


def _service(chunks, llm_reply, threshold=0.35):
    def fake_chat(prompt, system="", **kw):
        return {"answer": llm_reply, "provider": "fake", "model_used": "fake"}

    return RAGService(
        retriever=_StubRetriever(chunks),
        chat_fn=fake_chat,
        min_relevance=threshold,
    )


def test_answer_with_citations():
    chunks = [
        RetrievedChunk(
            "GDPR needs encryption",
            0.8,
            "https://eur-lex/gdpr",
            {"lang": "en"},
        )
    ]
    svc = _service(chunks, "Encryption is required [1].")
    res = svc.query("What does GDPR require?")
    assert res["answer"] == "Encryption is required [1]."
    assert res["citations"] == [{"marker": 1, "source": "https://eur-lex/gdpr"}]
    assert res["sufficient"] is True
    assert res["language"] == "en"


def test_similarity_gate_blocks_and_returns_insufficient():
    chunks = [RetrievedChunk("unrelated text", 0.10, "https://x", {})]
    svc = _service(chunks, "should never be called")
    res = svc.query("What is the best pizza topping?")
    assert res["sufficient"] is False
    assert res["citations"] == []
    assert "sufficient" in res["answer"].lower()


def test_spanish_query_detected_and_answered():
    chunks = [
        RetrievedChunk(
            "El gobierno de datos define roles",
            0.7,
            "https://wiki/dg",
            {"lang": "es"},
        )
    ]
    svc = _service(chunks, "El gobierno de datos define políticas [1].")
    res = svc.query("¿Qué es el gobierno de datos?")
    assert res["language"] == "es"
    assert res["sufficient"] is True
