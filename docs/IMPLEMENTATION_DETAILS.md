# 2. LO IMPLEMENTADO — Arquitectura Real, Componentes, y Flujo Q&A

## STACK TÉCNICO FINAL

```
rag-dg (Python 3.10+)
├─ CLI: Typer (v1.0)
├─ Backend: FastAPI ready (v1.1 planned)
├─ Vector DB: Chroma (embedded, no server needed)
├─ Embeddings: Sentence-Transformers all-MiniLM-L6-v2 (384-dim, PINNED)
├─ LLM: Flexible (Ollama/Claude/HuggingFace)
├─ Config: Pydantic BaseSettings + .env
└─ Tests: pytest + LangSmith

External:
├─ Ollama (Docker): llama3.2:3b on localhost:11434
└─ Claude API: fallback (requires ANTHROPIC_API_KEY)
```

---

## COMPONENTES PRINCIPALES

### 1. CLI Layer (`src/rag_dg/cli.py`)
**Responsabilidad:** Entry point + command routing

```
rag-dg init       → Initialize KB download + setup
rag-dg ask        → Q&A interface
rag-dg status     → Show KB status
rag-dg extend     → Ingest user documents
```

**Patrón:** Typer app con callbacks, config loading via DGConfig

---

### 2. Service Layer (`src/rag_dg/service.py`)
**Responsabilidad:** Orchestrate retrieval → LLM → citations

```python
class RAGService:
    def query(q: str) -> Dict[str, Any]:
        1. Detect language (EN/ES auto-detect)
        2. Retrieve chunks (hybrid search)
        3. Check similarity gate (min_relevance=0.35)
        4. Call LLM with context
        5. Extract citations [1], [2], ...
        6. Return {answer, sources, metadata}
```

**Key methods:**
- `_detect_language(q)` — FastText or heuristic
- `retrieve(q, k=5)` — Hybrid search (BM25 + dense)
- `_similarity_gate(score)` — Block if score < 0.35
- `chat_fn(prompt, system)` — Route to LLM provider
- `_extract_citations(answer)` — Regex [N] patterns

**Data flow:**
```
User input
  ↓
language detection (ES detected)
  ↓
retrieval (score=0.68, passes gate)
  ↓
LLM prompt = system_prompt(lang="es") + retrieved context
  ↓
LLM response = "Data governance es... [1]..."
  ↓
citation extraction = [{index: 1, source: "https://...", text: "..."}]
  ↓
Return to user
```

---

### 3. Storage Layer (`src/rag_dg/storage/vector_store.py`)
**Responsabilidad:** Vector DB access + dual collections

```python
class ChromaStore:
    def __init__(path="~/.rag-dg/chroma.db", dim=384):
        self.client = chromadb.PersistentClient(path)
        self.core = client.get_or_create_collection("dg_core")
        self.user = client.get_or_create_collection("user_local")
    
    def search_all(query_embedding, k=5):
        # Query both collections, merge results by RRF fusion
```

**Two collections:**
- **dg_core** — Public, redistributable (Wikipedia, GDPR, NIST)
- **user_local** — Private, never published (DAMA-DMBOK, user docs)

**Why two?**
- Licensing: Some sources (DAMA-DMBOK) are paid → reference-only in public KB
- Privacy: Users' own documents stay local, never synchronized
- Flexibility: Users can ingest proprietary docs without sharing

---

### 4. Retrieval Layer (`src/rag_dg/retrieval/hybrid.py`)
**Responsabilidad:** Multi-modal search (BM25 + dense + fusion)

```python
def hybrid_search(query, store, candidates=50, k=5):
    # 1. BM25 search (keyword-based, fast)
    bm25_results = store.bm25_search(query, top_k=candidates)
    
    # 2. Dense search (embeddings, semantic)
    embedding = encode(query)  # all-MiniLM-L6-v2
    dense_results = store.similarity_search(embedding, top_k=candidates)
    
    # 3. RRF fusion (reciprocal rank fusion)
    # Score = 1/(60 + rank_bm25) + 1/(60 + rank_dense)
    combined = rrf_fusion(bm25_results, dense_results)
    
    # 4. Return top-k with normalized scores [0, 1]
    return combined[:k]
```

**Why RRF?**
- BM25 catches exact matches (GDPR Article 32)
- Dense catch semantic matches (data quality ≈ data governance)
- RRF balances both without manual weighting

**Scoring:** Final score = cosine similarity (used for gate)

---

### 5. LLM Provider Layer (`src/rag_dg/llm/provider.py`)
**Responsabilidad:** Flexible LLM routing (no vendor lock-in)

```python
def simple_chat(prompt, system, provider, model=None, **kwargs):
    if provider == "ollama":
        return _via_ollama(prompt, system, model="llama3.2:3b")
    elif provider == "claude":
        return _via_claude(prompt, system)
    elif provider == "huggingface":
        return _via_huggingface(prompt, system, model)
```

**Config-driven:**
- `config.llm_provider` — "ollama" | "claude" | "huggingface"
- `config.ollama_host` — http://localhost:11434 (default)
- `config.anthropic_api_key` — Required for Claude

**Fallbacks:**
- If Ollama unavailable → try Claude API
- If no API key → prompt user to set ANTHROPIC_API_KEY

---

### 6. Configuration (`src/rag_dg/config.py`)
**Responsabilidad:** Centralized settings via Pydantic

```python
class DGConfig(BaseSettings):
    # LLM (flexible)
    llm_provider: str = "ollama"
    anthropic_api_key: str = ""
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    
    # Embeddings (PINNED — critical!)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384
    
    # Retrieval
    min_relevance: float = 0.35  # Gate threshold
    final_k: int = 5  # Final results
    candidates: int = 50  # Pre-filtering
```

**Source hierarchy:**
1. Environment variables (ANTHROPIC_API_KEY=...)
2. .env file (RAG_DG_DATA_DIR=/custom/path)
3. Hardcoded defaults

---

### 7. Citations (`src/rag_dg/citation/extractor.py`)
**Responsabilidad:** Extract [N] patterns from LLM output

```python
def extract_citations(answer_text, retrieved_chunks):
    # Regex: \[(\d+)\]
    # Find all [1], [2], [3] in text
    # Map to source URL + metadata
    
    citations = [
        {
            "index": 1,
            "source": "https://en.wikipedia.org/wiki/Data_governance",
            "snippet": "Data governance is...",
            "lang": "en"
        },
        ...
    ]
    
    return citations
```

---

## HOW QUESTIONS GET ANSWERED (Step-by-Step)

### Example: User asks "¿Qué es data governance?"

**Step 1: Input Reception**
```
CLI receives: rag-dg ask "¿Qué es data governance?"
```

**Step 2: Language Detection**
```python
lang = detect_language("¿Qué es data governance?")
# Output: "es" (Spanish)
```

**Step 3: Retrieval**
```python
results = hybrid_search("¿Qué es data governance?", k=5)
# Output:
# [
#   {chunk: "Data governance es...", score: 0.68, source: "Wikipedia DG"},
#   {chunk: "Incluye procesos...", score: 0.54, source: "GDPR Art 32"},
#   ...
# ]
```

**Step 4: Similarity Gate**
```python
if results[0].score >= 0.35:
    # PASS: score=0.68 >= 0.35
    pass_to_llm = True
else:
    # BLOCK: return "Insufficient information"
    pass_to_llm = False
```

**Step 5: LLM Prompt Assembly**
```python
system_prompt = system_prompt(lang="es")
# Spanish system message: "Eres un experto en Data Governance..."

context = "\n".join([
    f"[{i}] {chunk.text}"
    for i, chunk in enumerate(results, 1)
])

prompt = f"""
{system_prompt}

Context:
{context}

Question: ¿Qué es data governance?
"""
```

**Step 6: LLM Inference**
```python
response = ollama.generate(
    model="llama3.2:3b",
    prompt=prompt,
    stream=False
)

# LLM output:
# "Data governance es la práctica de gestionar
#  la disponibilidad, integridad y seguridad de datos
#  dentro de la organización [1]. Incluye políticas
#  y procesos para asegurar calidad [2]..."
```

**Step 7: Citation Extraction**
```python
citations = extract_citations(response)
# Output:
# [
#   {index: 1, source: "https://en.wikipedia.org/wiki/Data_governance"},
#   {index: 2, source: "https://eur-lex.europa.eu/eli/reg/2016/679/oj"}
# ]
```

**Step 8: CLI Output**
```
[Answer in Spanish]
Data governance es la práctica de gestionar
la disponibilidad, integridad y seguridad de datos
dentro de la organización [1]. Incluye políticas
y procesos para asegurar calidad [2]...

[1] Wikipedia: https://en.wikipedia.org/wiki/Data_governance
[2] GDPR Article 32: https://eur-lex.europa.eu/eli/reg/2016/679/oj
```

---

## WHAT GETS REUSED FROM RAG-DEMO

The rag-demo project (`D:\Documentos\Proyectos AI\rag\projects\rag-demo`) provided **patterns & architecture**, NOT direct code copy:

### 1. **RAGService orchestration pattern**
   - **Original:** rag-demo/src/service.py
   - **Reused:** Core flow (retrieve → context → LLM → format)
   - **Difference:** rag-dg adds language detection + citations + gate

### 2. **Hybrid search (RRF fusion)**
   - **Original:** rag-demo/src/retrieval/rrf.py
   - **Reused:** BM25 + dense embeddings combination
   - **Difference:** rag-dg parameterizes candidate count + final k

### 3. **simple_chat() LLM interface**
   - **Original:** rag-demo/src/llm/provider.py
   - **Reused:** Provider enum + Ollama/Claude routing
   - **Difference:** rag-dg adds flexibility for 3+ providers

### 4. **Citation pattern [Fuente N]**
   - **Original:** rag-demo outputs [1], [2], ...
   - **Reused:** Same regex extraction + source linking
   - **Difference:** rag-dg makes it bilingual-aware

### 5. **Config via BaseSettings + lru_cache**
   - **Original:** rag-demo/src/config.py
   - **Reused:** Pydantic BaseSettings + environment variables
   - **Difference:** rag-dg pins embedding model, adds gate threshold config

### 6. **Typer CLI structure**
   - **Original:** rag-demo uses Typer for commands
   - **Reused:** Command structure (ask, status, etc.)
   - **Difference:** rag-dg adds init + extend commands

---

## KEY DIFFERENCES FROM RAG-DEMO

| Aspect | rag-demo | rag-dg |
|--------|----------|--------|
| **Language** | EN only | EN/ES bilingual |
| **Citations** | Simple [1] pattern | Rich metadata + URL linking |
| **Gate** | No threshold | min_relevance=0.35 blocks out-of-domain |
| **Collections** | Single | Two (dg_core + user_local) |
| **Embedding pinning** | Manual tracking | embedding_manifest.json enforced |
| **KB distribution** | Local file | GitHub Release asset download |
| **User workflow** | Ad-hoc | `rag-dg init` + `rag-dg ask` + `rag-dg extend` |

---

## COMMUNICATION BETWEEN LAYERS

```
┌─────────────────────────────────────────────────┐
│              CLI (Typer)                         │
│         "rag-dg ask <question>"                 │
└────────────────┬────────────────────────────────┘
                 │ (query_str)
                 ↓
┌─────────────────────────────────────────────────┐
│           RAGService (orchestrator)              │
│  • Detects language                              │
│  • Routes to Retrieval layer                     │
│  • Checks gate                                   │
│  • Calls LLM provider                            │
│  • Extracts citations                            │
└────────┬──────────────┬───────────────┬──────────┘
         │              │               │
    (embedding)   (threshold)    (prompt+context)
         ↓              ↓               ↓
   ┌──────────┐  ┌──────────┐  ┌──────────────┐
   │ChromaStore│  │  Gate    │  │ LLM Provider │
   │(retrieval)│  │ (0.35)   │  │(ollama/claude)
   └──────────┘  └──────────┘  └──────────────┘
         │              │               │
         └──────┬───────┴───────┬───────┘
                │               │
            (chunks)        (answer+cites)
                ↓               ↓
         ┌─────────────────────────┐
         │  Citation Extractor      │
         │  (regex [1], [2], ...)   │
         └──────────┬──────────────┘
                    │
              (formatted output)
                    ↓
         ┌─────────────────────────┐
         │      CLI Output          │
         │    [Answer + Sources]    │
         └─────────────────────────┘
```

---

## STATUS

✅ **Complete & Functional:**
- Retrieval layer (hybrid search + RRF)
- Similarity gate (prevents hallucination)
- Citation extraction
- Bilingual support
- Configuration system
- CLI interface
- Vector store (Chroma)

⚠️ **Partially tested:**
- LLM integration (Ollama responds, but generation quality test incomplete)
- Full E2E validation (gate works, retrieval works, LLM needs tuning)

---

## NEXT: Ver "CÓMO USARLO" para setup de usuario
