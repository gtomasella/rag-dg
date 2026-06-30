# CLAUDE.md

## Project
Bilingual (EN/ES) Data Governance RAG agent with citation-backed answers.
Public portfolio project.

## Commands
- `pytest -v` — run unit tests (63 tests, skips live)
- `pytest -m live -v` — run live integration tests (needs Ollama on :11434)
- `make rebuild-product-db` — seed sources + rebuild KB (seed_sources.py → build_kb.py)
- `rag-dg init` — install the KB into ~/.rag-dg (local build, --source, or --url)
- `rag-dg status` — check KB installation
- `rag-dg ask "..."` — query the agent

## Architecture
- Embeddings are PINNED to `paraphrase-multilingual-MiniLM-L12-v2` (384-dim). Never change without full KB rebuild. (Switched from English-centric `all-MiniLM-L6-v2`: with a large Spanish corpus that model let ES out-of-domain questions leak the gate.)
- `embedding_manifest.json` enforces model match — hard-fail on mismatch.
- Two Chroma collections: `dg_core` (public) + `user_local` (private, never committed).
- LLM provider is flexible (`ollama`/`claude`/`huggingface`) via `config.llm_provider`.
- Similarity gate (`min_relevance=0.45`) blocks out-of-domain questions — returns "insufficient information" with zero citations. With the multilingual model, out-of-domain (EN+ES) scores ≤0.27 vs in-domain ≥0.53; 0.45 sits in that gap.
- Ollama runs in Docker container `platform_ollama` on `localhost:11434`.

## Conventions
- `data/` is gitignored — KB artifacts never committed.
- `.env` is gitignored — secrets stay local. Use `.env.example` as template.
- Live tests require `@pytest.mark.live` and a running Ollama with `llama3.2:3b`.
- Citations use `[N]` pattern extracted via regex from LLM output.
- Two git branches planned: `dev` (training pipeline) + `product` (slim runtime).
