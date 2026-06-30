# rag-dg

Bilingual (EN/ES) Data Governance RAG agent. Cites sources on every answer.
Pre-built knowledge base; flexible LLM (Claude / local Ollama / HuggingFace).

## Quick start (end user)
```bash
pip install rag-dg
rag-dg init        # one-time: downloads the knowledge base (GitHub Release)
rag-dg ask "What does GDPR Article 32 require?"
rag-dg ask "¿Qué es el gobierno de datos?"
```

## Add your own source (e.g. your DAMA-DMBOK copy)
```bash
rag-dg extend --path ./my-dama-dmbok.txt --name "DAMA-DMBOK 2nd Ed." --lang en
```
The book stays on your machine; it is never published.

See [SETUP.md](SETUP.md) and [BRANCHES.md](BRANCHES.md).
