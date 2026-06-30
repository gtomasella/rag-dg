from __future__ import annotations
import hashlib


def text_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


class FixedSizeChunker:
    def __init__(self, size: int = 512, overlap: int = 64):
        if overlap >= size:
            raise ValueError("overlap must be smaller than size")
        self.size = size
        self.overlap = overlap

    def split(self, text: str) -> list[dict]:
        words = text.split()
        if not words:
            return []
        step = self.size - self.overlap
        chunks: list[dict] = []
        for start in range(0, len(words), step):
            window = words[start : start + self.size]
            if not window:
                break
            chunk_text = " ".join(window)
            chunks.append({"id": text_id(chunk_text), "text": chunk_text})
            if start + self.size >= len(words):
                break
        return chunks
