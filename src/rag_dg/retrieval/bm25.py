from __future__ import annotations
from rank_bm25 import BM25Okapi


def _tok(text: str) -> list[str]:
    return text.lower().split()


class BM25Index:
    def __init__(self, docs: list[dict]):
        self.docs = docs
        self._bm25 = BM25Okapi([_tok(d["text"]) for d in docs]) if docs else None

    def search(self, query: str, top_n: int = 50) -> list[dict]:
        if not self._bm25:
            return []
        scores = self._bm25.get_scores(_tok(query))
        order = sorted(range(len(self.docs)), key=lambda i: scores[i], reverse=True)
        return [self.docs[i] for i in order[:top_n]]


def rrf_fusion(dense: list[dict], bm25: list[dict], top_n: int = 10,
               k_rrf: int = 60) -> list[dict]:
    scores: dict[str, float] = {}
    by_id: dict[str, dict] = {}
    for ranking in (dense, bm25):
        for rank, doc in enumerate(ranking):
            did = doc["id"]
            scores[did] = scores.get(did, 0.0) + 1.0 / (k_rrf + rank)
            by_id.setdefault(did, doc)
    ordered = sorted(scores, key=lambda d: scores[d], reverse=True)
    return [by_id[d] for d in ordered[:top_n]]
