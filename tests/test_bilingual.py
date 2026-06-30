from rag_dg.llm.prompts import detect_language, system_prompt, INSUFFICIENT


def test_detect_language():
    assert detect_language("¿Qué es el gobierno de datos?") == "es"
    assert detect_language("What is data governance?") == "en"


def test_detect_language_uses_signals_not_hardcoded_words():
    # Previously a hardcoded "perro" marker was needed; now ES is detected from
    # ¿/ñ/accents or a vote of common Spanish words.
    assert detect_language("¿Cómo se entrena un perro?") == "es"   # ¿ + accent
    assert detect_language("que es el gobierno de datos") == "es"  # no ¿/accents
    assert detect_language("How do you train a dog?") == "en"
    assert detect_language("What are the framework components?") == "en"


def test_system_prompt_is_language_specific_and_demands_citations():
    en = system_prompt("en")
    es = system_prompt("es")
    assert "[1]" in en and "cite" in en.lower()
    assert "[1]" in es and ("cita" in es.lower() or "fuente" in es.lower())
    # must instruct the model to refuse when context is insufficient
    assert "insufficient" in en.lower() or "do not" in en.lower()
    assert "no" in es.lower()


def test_insufficient_messages_exist_for_both_langs():
    assert INSUFFICIENT["en"] and INSUFFICIENT["es"]
