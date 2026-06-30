# Setup

## LLM choice (setup wizard / .env)
- **Local (Ollama):** `ollama pull llama3.2:3b`; set `OLLAMA_HOST`, `OLLAMA_MODEL`.
- **Claude API:** set `ANTHROPIC_API_KEY=sk-ant-...`, `llm_provider=claude`.

## Embeddings are PINNED
The knowledge base is built with `sentence-transformers/all-MiniLM-L6-v2` (384-dim).
Do not change `embedding_model` — `rag-dg` hard-fails on mismatch to avoid silent
garbage retrieval. `extend` uses the same pinned model.

## Insufficient information
If retrieval finds nothing above the relevance threshold, rag-dg says so and cites
nothing — it will not fabricate an answer.
