from __future__ import annotations
import sys


def _via_anthropic(prompt, system, model, temperature, max_tokens, api_key):
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    msg = client.messages.create(
        model=model, max_tokens=max_tokens, temperature=temperature,
        system=system or "", messages=[{"role": "user", "content": prompt}])
    return {"answer": msg.content[0].text, "provider": "claude", "model_used": model}


def _via_ollama(prompt, system, model, temperature, max_tokens, host):
    import ollama
    client = ollama.Client(host=host)
    full = f"{system}\n\n{prompt}" if system else prompt
    resp = client.generate(model=model, prompt=full,
                           options={"temperature": temperature,
                                    "num_predict": max_tokens})
    return {"answer": resp["response"], "provider": "ollama", "model_used": model}


def simple_chat(prompt: str, system: str = "", provider: str = "ollama",
                model: str | None = None, temperature: float = 0.0,
                max_tokens: int = 512, api_key: str = "",
                ollama_host: str = "http://localhost:11434") -> dict:
    if provider == "claude":
        try:
            return _via_anthropic(prompt, system, model or "claude-opus-4-8",
                                  temperature, max_tokens, api_key)
        except Exception as e:
            # Surface why we fell back instead of failing silently.
            print(f"[rag-dg] Claude provider failed ({type(e).__name__}: {e}); "
                  f"falling back to Ollama at {ollama_host}", file=sys.stderr)
            provider = "ollama"
    return _via_ollama(prompt, system, model or "llama3.2:3b",
                       temperature, max_tokens, ollama_host)
