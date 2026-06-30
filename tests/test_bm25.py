from rag_dg.retrieval.bm25 import BM25Index, rrf_fusion

def test_bm25_ranks_exact_term_first():
    docs = [{"id": "1", "text": "data governance policy"},
            {"id": "2", "text": "machine learning models"},
            {"id": "3", "text": "governance and stewardship"}]
    idx = BM25Index(docs)
    ranked = idx.search("governance", top_n=2)
    assert ranked[0]["id"] in {"1", "3"}
    assert len(ranked) == 2

def test_rrf_merges_two_rankings():
    dense = [{"id": "a"}, {"id": "b"}, {"id": "c"}]
    bm25 = [{"id": "b"}, {"id": "a"}, {"id": "d"}]
    fused = rrf_fusion(dense, bm25, top_n=3)
    ids = [r["id"] for r in fused]
    assert ids[0] in {"a", "b"}        # items in both rank high
    assert len(ids) == 3
