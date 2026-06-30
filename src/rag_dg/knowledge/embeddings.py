from __future__ import annotations
from functools import lru_cache


class EmbeddingClient:
    def __init__(self, model: str = "sentence-transformers/all-MiniLM-L6-v2",
                 device: str = "cpu", dim: int = 384):
        self.model = model
        self.device = device
        self.dim = dim
        self._st = None

    def _model(self):
        if self._st is None:
            from sentence_transformers import SentenceTransformer
            self._st = SentenceTransformer(self.model, device=self.device)
        return self._st

    def embed(self, text: str) -> list[float]:
        return self.embed_batch([text])[0]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        vectors = self._model().encode(texts, normalize_embeddings=True)
        return [list(map(float, v)) for v in vectors]


@lru_cache(maxsize=1)
def get_embedding_client() -> EmbeddingClient:
    from rag_dg.config import get_config
    c = get_config()
    return EmbeddingClient(model=c.embedding_model, device=c.embed_device, dim=c.embedding_dim)
