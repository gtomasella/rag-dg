from __future__ import annotations

from dataclasses import dataclass

from rag_dg.retrieval.bm25 import BM25Index, rrf_fusion


@dataclass
class RetrievedChunk:
    text: str
    score: float
    source: str
    metadata: dict


class HybridRetriever:
    def __init__(self, store, embedder, candidates: int = 50):
        self.store = store
        self.embedder = embedder
        self.candidates = candidates

    def retrieve(
        self, query: str, k: int = 5, use_hybrid: bool = True
    ) -> list[RetrievedChunk]:
        emb = self.embedder.embed(query)
        dense = self.store.query_both(embedding=emb, k=self.candidates)
        for i, h in enumerate(dense):
            h.setdefault("id", h["metadata"].get("source", "") + f"::{i}")

        if use_hybrid:
            bm_docs = self.store.all_docs()
            bm_hits = BM25Index(bm_docs).search(query, top_n=self.candidates)
            # rrf_fusion already returns the combined ranking, top_n first.
            ranked = rrf_fusion(dense, bm_hits, top_n=k)
        else:
            ranked = dense[:k]

        out: list[RetrievedChunk] = []
        for h in ranked:
            text = h.get("document") or h.get("text", "")
            meta = h.get("metadata", {})
            out.append(
                RetrievedChunk(
                    text=text,
                    score=float(h.get("score", 0.0)),
                    source=meta.get("source", "unknown"),
                    metadata=meta,
                )
            )
        return out
