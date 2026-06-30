from __future__ import annotations
from rag_dg.manifest import ManifestMismatch
from rag_dg.knowledge.chunker import FixedSizeChunker


def guard_embedding_model(manifest_model: str, runtime_model: str) -> None:
    """extend MUST use the KB's pinned embedding model, else vectors collide."""
    if manifest_model != runtime_model:
        raise ManifestMismatch(
            f"This knowledge base was built with '{manifest_model}'. "
            f"`extend` must use the same model, but runtime is '{runtime_model}'. "
            f"Set RAG_DG embedding_model to '{manifest_model}' and retry."
        )


def normalize_and_chunk(text: str, source: str, lang: str = "en",
                        size: int = 512, overlap: int = 64) -> list[dict]:
    records = []
    for ch in FixedSizeChunker(size=size, overlap=overlap).split(text):
        records.append({"id": ch["id"], "text": ch["text"],
                        "metadata": {"source": source, "lang": lang}})
    return records
