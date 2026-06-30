from __future__ import annotations
import re

# Spanish-only characters: their presence is a strong, unambiguous ES signal.
_ES_CHARS = "¿¡ñ"
# Common Spanish words (accented + bare forms) used as a fallback vote count.
_ES_WORDS = {
    "que", "qué", "como", "cómo", "cual", "cuál", "cuales", "cuáles", "es",
    "el", "la", "los", "las", "de", "del", "un", "una", "para", "por", "con",
    "gobierno", "datos", "según", "segun", "protección", "proteccion", "exige",
    "marco", "componentes", "seguridad", "tratamiento",
}

INSUFFICIENT = {
    "en": "I don't have sufficient information in the knowledge base to answer this. "
          "Try rephrasing, or add a relevant source with `rag-dg extend`.",
    "es": "No tengo información suficiente en la base de conocimiento para responder. "
          "Reformulá la pregunta o agregá una fuente con `rag-dg extend`.",
}


def detect_language(text: str) -> str:
    t = text.lower()
    if any(ch in t for ch in _ES_CHARS) or any(ch in t for ch in "áéíóú"):
        return "es"
    words = set(re.findall(r"[a-záéíóúñü]+", t))
    return "es" if len(words & _ES_WORDS) >= 2 else "en"


def system_prompt(lang: str) -> str:
    if lang == "es":
        return (
            "Sos un asistente experto en Gobierno de Datos. Respondé SOLO con la "
            "información del contexto provisto. Citá cada afirmación con marcadores "
            "[1], [2], ... que correspondan a las fuentes numeradas. Si el contexto "
            "NO contiene la respuesta, decílo explícitamente y no inventes. Respondé "
            "en español."
        )
    return (
        "You are a Data Governance expert assistant. Answer ONLY from the provided "
        "context. Cite every claim with markers [1], [2], ... matching the numbered "
        "sources. If the context does NOT contain the answer, say so explicitly and "
        "do not make things up. Answer in English."
    )
