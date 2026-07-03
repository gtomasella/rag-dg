# CLAUDE.md

## Project
Bilingual (EN/ES) Data Governance RAG agent with citation-backed answers.
Public product repository (slim runtime). The KB build pipeline and raw sources live in the private dev repo.

## Commands
- `pytest -v` — run unit tests (59 tests, skips live)
- `pytest -m live -v` — run live integration tests (needs Ollama on :11434)
- `rag-dg init` — install the KB into ~/.rag-dg (GitHub Release asset, --source, or --url)
- `rag-dg status` — check KB installation
- `rag-dg ask "..."` — query the agent

## Architecture
- Embeddings are PINNED to `paraphrase-multilingual-MiniLM-L12-v2` (384-dim). Never change: the KB is distributed pre-built and a mismatch makes vectors incompatible.
- `embedding_manifest.json` enforces model match — hard-fail on mismatch at install time.
- Two Chroma collections: `dg_core` (public, from the Release tarball) + `user_local` (private, via `rag-dg extend`, never published).
- LLM provider is flexible (`ollama`/`claude`/`huggingface`) via `config.llm_provider`.
- Similarity gate (`min_relevance=0.45`) blocks out-of-domain questions — returns "insufficient information" with zero citations.
- Ollama runs in Docker container `platform_ollama` on `localhost:11434`.

## Conventions
- `data/` is gitignored — KB artifacts never committed. The KB arrives via GitHub Release (`rag-dg init`).
- `.env` is gitignored — secrets stay local. Use `.env.example` as template.
- Live tests require `@pytest.mark.live` and a running Ollama with `llama3.2:3b`.
- Citations use `[N]` pattern extracted via regex from LLM output.
