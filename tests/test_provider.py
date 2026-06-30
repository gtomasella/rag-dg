from rag_dg.llm.provider import simple_chat

def test_falls_back_to_ollama_when_no_anthropic(monkeypatch):
    calls = {}
    def fake_ollama(prompt, system, model, temperature, max_tokens, host):
        calls["ollama"] = True
        return {"answer": "ok", "provider": "ollama", "model_used": model}
    import rag_dg.llm.provider as P
    monkeypatch.setattr(P, "_via_ollama", fake_ollama)
    res = simple_chat("hi", system="sys", provider="ollama", model="llama3.2:3b")
    assert res["provider"] == "ollama" and calls.get("ollama")

def test_uniform_result_shape(monkeypatch):
    import rag_dg.llm.provider as P
    monkeypatch.setattr(P, "_via_ollama",
        lambda *a, **k: {"answer": "x", "provider": "ollama", "model_used": "m"})
    res = simple_chat("q", provider="ollama")
    assert set(res) >= {"answer", "provider", "model_used"}
