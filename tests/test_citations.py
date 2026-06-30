from rag_dg.retrieval.retriever import RetrievedChunk
from rag_dg.citations import build_context, extract_used_sources


def _chunks():
    return [
        RetrievedChunk(text="GDPR Art 32 needs encryption.", score=0.8,
                       source="https://eur-lex/gdpr", metadata={"lang": "en"}),
        RetrievedChunk(text="Data governance defines roles.", score=0.6,
                       source="https://wiki/dg", metadata={"lang": "en"}),
    ]


def test_build_context_numbers_sources():
    ctx, mapping = build_context(_chunks())
    assert "[1]" in ctx and "[2]" in ctx
    assert "https://eur-lex/gdpr" in ctx
    assert mapping[1] == "https://eur-lex/gdpr"
    assert mapping[2] == "https://wiki/dg"


def test_extract_used_sources_only_returns_cited():
    _, mapping = build_context(_chunks())
    used = extract_used_sources("Encryption is required [1].", mapping)
    assert used == [{"marker": 1, "source": "https://eur-lex/gdpr"}]


def test_extract_handles_no_markers():
    _, mapping = build_context(_chunks())
    assert extract_used_sources("No markers here.", mapping) == []
