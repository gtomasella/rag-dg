from __future__ import annotations
import chromadb
from chromadb.config import Settings


class ChromaStore:
    """Persistent Chroma wrapper over two collections: dg_core + user_local.
    Distances are cosine; score = 1 - distance (higher is better)."""

    def __init__(self, path: str, dim: int = 384):
        self.dim = dim
        self._client = chromadb.PersistentClient(
            path=path,
            settings=Settings(anonymized_telemetry=False),
        )

    def _coll(self, name: str):
        return self._client.get_or_create_collection(
            name=name, metadata={"hnsw:space": "cosine"})

    def add(self, collection: str, ids, embeddings, documents, metadatas) -> None:
        self._coll(collection).add(ids=ids, embeddings=embeddings,
                                   documents=documents, metadatas=metadatas)

    def query(self, collection: str, embedding: list[float], k: int = 5) -> list[dict]:
        coll = self._coll(collection)
        if coll.count() == 0:
            return []
        res = coll.query(query_embeddings=[embedding],
                         n_results=min(k, coll.count()),
                         include=["documents", "metadatas", "distances"])
        out = []
        for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0],
                                   res["distances"][0]):
            out.append({"document": doc, "metadata": meta or {},
                        "score": 1.0 - float(dist)})
        return out

    def query_both(self, embedding: list[float], k: int = 5) -> list[dict]:
        hits = self.query("dg_core", embedding, k) + \
               self.query("user_local", embedding, k)
        hits.sort(key=lambda h: h["score"], reverse=True)
        return hits[:k]

    def all_docs(self) -> list[dict]:
        docs = []
        for name in ("dg_core", "user_local"):
            coll = self._coll(name)
            if coll.count() == 0:
                continue
            got = coll.get(include=["documents", "metadatas"])
            for cid, text, meta in zip(got["ids"], got["documents"],
                                       got["metadatas"]):
                docs.append({"id": cid, "text": text, "metadata": meta or {}})
        return docs
