# rag-dg

**Bilingual (EN/ES) Data Governance RAG agent that cites a real source on every answer — and refuses to answer when it has no grounding, instead of hallucinating.**

Ask data-governance questions in English or Spanish and get answers backed by primary sources: EU regulation (GDPR, Data Governance Act), frameworks (NIST CSF 2.0, ISO/IEC 38500, DGI), and Argentine bank/fintech regulation (Ley 25.326, Ley 25.246, UIF, BCRA). Every claim carries a `[N]` citation traceable to a URL.

```bash
pip install rag-dg
rag-dg init        # one-time: downloads the pre-built knowledge base (GitHub Release)
rag-dg ask "What does GDPR Article 32 require?"
rag-dg ask "¿Qué exige la Comunicación A 7724 del BCRA sobre activos de información?"
```

## Why it's interesting

- **Citations are enforced, not hoped for.** The answer pipeline numbers its context `[1] [2] …` and extracts which sources the model actually cited — so every statement is traceable.
- **A similarity gate prevents cited hallucination.** If no retrieved chunk clears the relevance threshold, the agent returns *"insufficient information"* with zero citations rather than inventing a plausible answer. Out-of-domain questions (EN and ES) are blocked at the gate.
- **Genuinely bilingual.** A multilingual embedding model (`paraphrase-multilingual-MiniLM-L12-v2`) means Spanish questions retrieve Spanish regulation correctly — and Spanish out-of-domain questions are rejected just like English ones.
- **Hybrid retrieval.** Dense (embeddings) + BM25 (lexical) fused with Reciprocal Rank Fusion, so exact terms like *"Artículo 32"* and semantic matches both surface.
- **Reproducible, verifiable knowledge base.** A pinned embedding model with a hard-fail manifest check: a KB built with one model can never be silently queried with another.

## How it works

```
question → detect language → hybrid retrieve (dense + BM25 + RRF)
        → similarity gate → build cited context → LLM → extract citations
```

Single orchestrator (`RAGService.query()`) shared by the CLI and any future API, so both give identical answers. Full walk-through in [docs/ARCHITECTURE-E2E.md](docs/ARCHITECTURE-E2E.md).

**LLM is flexible** (`ollama` / `claude` / `huggingface` via config); **embeddings are pinned** (changing them requires a full KB rebuild, enforced by `embedding_manifest.json`).

## Bring your own private sources

```bash
rag-dg extend --path ./my-dama-dmbok.txt --name "DAMA-DMBOK 2nd Ed." --lang en
```
Paid/owned material (e.g. DAMA-DMBOK) is ingested into a separate **private** collection on your machine and is never published.

## Knowledge base coverage

28 public-domain / openly-licensed sources across: DG fundamentals, IT governance (ISO 38500, NIST CSF 2.0), privacy & data sharing (GDPR, EU DGA), implementation guides, data quality & metadata, board-level governance, and **Argentine banking/fintech regulation** (data protection, AML/UIF, BCRA tech-risk & payment-service-provider rules). Full list and inclusion rationale in [docs/SOURCES-FINAL.md](docs/SOURCES-FINAL.md).

## Repository layout

This is the **public `product`** repository: the slim runtime. The knowledge base is delivered as a GitHub Release asset (downloaded by `rag-dg init`), not committed here. The full training pipeline and raw source corpus live in a separate **private `dev`** repository — see [docs/BRANCHES.md](docs/BRANCHES.md).

## Tech stack

Python · Typer (CLI) · ChromaDB · sentence-transformers · rank-bm25 · Ollama / Claude API

## Setup & docs

- [docs/SETUP.md](docs/SETUP.md) — installation and provider configuration
- [docs/ARCHITECTURE-E2E.md](docs/ARCHITECTURE-E2E.md) — end-to-end architecture
- [docs/USER_GUIDE.md](docs/USER_GUIDE.md) — commands and usage

## License & sources

Code is provided for portfolio/demonstration purposes. Ingested sources are public-domain or openly-licensed primary documents (EU/Argentine official legal texts, openly-licensed papers and guides); each is attributed with its origin URL in the citations and in `docs/SOURCES-FINAL.md`.
