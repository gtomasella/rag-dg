from __future__ import annotations

from rag_dg.citations import build_context, extract_used_sources, passes_gate
from rag_dg.llm.prompts import INSUFFICIENT, detect_language, system_prompt


class RAGService:
    """Single core used by CLI and API. query() == retrieve + gate + generate + cite."""

    def __init__(
        self, retriever, chat_fn, min_relevance: float = 0.35, final_k: int = 5
    ):
        self.retriever = retriever
        self.chat_fn = chat_fn
        self.min_relevance = min_relevance
        self.final_k = final_k

    def query(self, question: str) -> dict:
        lang = detect_language(question)
        chunks = self.retriever.retrieve(question, k=self.final_k)
        scores = [c.score for c in chunks]

        if not passes_gate(scores, self.min_relevance):
            return {
                "answer": INSUFFICIENT[lang],
                "citations": [],
                "sources": [],
                "sufficient": False,
                "language": lang,
            }

        context, mapping = build_context(chunks)
        prompt = f"Context:\n{context}\n\nQuestion: {question}"
        result = self.chat_fn(prompt, system=system_prompt(lang))
        answer = result["answer"]
        citations = extract_used_sources(answer, mapping)
        sources = [
            {"source": c.source, "score": c.score, "text": c.text} for c in chunks
        ]
        return {
            "answer": answer,
            "citations": citations,
            "sources": sources,
            "sufficient": True,
            "language": lang,
            "provider": result.get("provider"),
        }
