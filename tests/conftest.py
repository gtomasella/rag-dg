import pytest


class FakeLLM:
    """Deterministic stand-in for an LLM provider used across tests."""
    def __init__(self, reply: str = "Stub answer [1]."):
        self.reply = reply
        self.calls: list[dict] = []

    def chat(self, prompt: str, system: str = "", **kw) -> dict:
        self.calls.append({"prompt": prompt, "system": system})
        return {"answer": self.reply, "provider": "fake", "model_used": "fake"}


@pytest.fixture
def fake_llm():
    return FakeLLM()


@pytest.fixture
def mini_corpus():
    """Tiny in-memory corpus: (text, source_url, lang)."""
    return [
        ("Data governance is the framework of policies, roles and processes "
         "that ensure data quality and accountability.",
         "https://en.wikipedia.org/wiki/Data_governance", "en"),
        ("GDPR Article 32 requires appropriate technical and organisational "
         "measures including encryption of personal data.",
         "https://eur-lex.europa.eu/eli/reg/2016/679/oj", "en"),
        ("The DGI data governance framework defines stewardship, policies, "
         "and decision rights for managing data assets.",
         "https://datagovernance.com/the-dgi-data-governance-framework/", "en"),
    ]
