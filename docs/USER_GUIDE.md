# 3. CÓMO USARLO — Manual para el Usuario Final

## RESUMEN RÁPIDO (TL;DR)

```bash
# Installation (1-2 min)
pip install rag-dg
rag-dg init

# First query (2-5 min)
rag-dg ask "What is GDPR Article 32?"

# Get a citation-rich answer:
# [Answer text here...]
# [1] GDPR: https://eur-lex.europa.eu/...
# [2] Wikipedia: https://en.wikipedia.org/...
```

---

## PREREQUISITOS

### Must Have (Todos)
- **Python 3.10+** (tested on 3.10.9)
- **Internet connection** (first run downloads KB tarball, ~36 MB)
- **~200 MB disk space** (final installed size)

### LLM Options (Choose One)

#### Option A: Local Ollama (RECOMMENDED for privacy)
**Pros:**
- ✅ Offline after init
- ✅ No API keys
- ✅ Free
- ✅ Data stays on your machine

**Requires:**
- Docker (for easy setup)
- 4 GB RAM minimum
- ~3 GB disk for model

**Setup:**
```bash
# Docker must be running
docker run -d -p 11434:11434 ollama/ollama

# Or use existing container
docker start platform_ollama
```

#### Option B: Claude API (RECOMMENDED for quality)
**Pros:**
- ✅ Best answer quality
- ✅ No local setup
- ✅ Automatic scaling

**Requires:**
- Anthropic API key (https://console.anthropic.com/)
- Internet for each query
- Pay per query (~0.01-0.05 USD per ask)

**Setup:**
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

#### Option C: HuggingFace (Advanced)
**Pros:**
- ✅ Custom models
- ✅ No API keys

**Setup varies** — requires pointing to a HF inference endpoint or local model server.

---

## INSTALLATION STEPS

### Step 1: Install Package
```bash
pip install rag-dg
```

This downloads:
- Python package (~15 MB)
- Dependencies (requests, pydantic, sentence-transformers, chromadb, typer)

### Step 2: Initialize Knowledge Base
```bash
rag-dg init
```

`init` installs the KB into `~/.rag-dg/`, resolving the source in this order:
1. `--source path/to/dg-knowledge-base-1.0.0.tar.gz` (explicit local tarball)
2. `--url https://github.com/<org>/rag-dg/releases/download/v1.0.0/...` (download a Release asset)
3. A local build in `./data/dg-knowledge-base-*.tar.gz` (when you cloned + ran `make rebuild-product-db`)

It then verifies embedding compatibility against the manifest (hard-fail on mismatch) and writes the `.installed` sentinel. Re-run with `--force` to reinstall.

**Result:**
```
~/.rag-dg/
├─ chroma.db/              (vector store, embeddings)
├─ embedding_manifest.json (version pinning)
└─ .installed              (sentinel)
```

### Step 3: Start LLM Provider (if using Ollama)
```bash
# Using existing Docker container
docker start platform_ollama

# Or start fresh
docker run -d -p 11434:11434 ollama/ollama
```

Verify:
```bash
curl http://localhost:11434/api/tags
# Should show: {"models":[{"name":"llama3.2:3b",...}]}
```

### Step 4: Test Installation
```bash
rag-dg status
# Output: KB installed: True
```

---

## BASIC USAGE

### Command: `rag-dg ask`
Ask questions in English or Spanish. Answers are auto-generated with citations.

**Usage:**
```bash
rag-dg ask "What is data governance?"
rag-dg ask "¿Qué es el gobierno de datos?"
rag-dg ask "How does GDPR Article 32 work?"
```

**Output format:**
```
[Generated answer with context from KB]

[1] Source Name: https://source.url
[2] Another Source: https://another.url
```

**Supports:**
- ✅ English (EN)
- ✅ Spanish (ES)
- ✅ Auto-detection
- ✅ Mixed language (detects primary)

**Behind the scenes:**
1. Detect language
2. Retrieve relevant chunks from KB
3. Check similarity gate (blocks out-of-domain questions)
4. LLM generates answer with context
5. Extract citations from response
6. Format for display

---

### Command: `rag-dg status`
Check KB status and installed sources.

**Usage:**
```bash
rag-dg status
```

**Output:**
```
rag-dg status
  data dir: C:\Users\you\.rag-dg
  embedding model (pinned): sentence-transformers/all-MiniLM-L6-v2
  LLM provider: ollama
  KB installed: True
  KB chunks: 9   sources: 8
    - https://csf.tools/reference/nist-cybersecurity-framework/v2-0/
    - https://en.wikipedia.org/wiki/Data_governance
    - ...
```

---

### Command: `rag-dg extend` (Advanced)
Add your own documents to the knowledge base (local only, never published).

**Usage:**
```bash
rag-dg extend /path/to/document.pdf
rag-dg extend /path/to/research-paper.md
```

**What happens:**
1. Document is read + chunked
2. Chunks are vectorized using pinned embedding model
3. Stored in `user_local` collection (never leaves your machine)
4. Available for future queries

**Example:**
```bash
# Add DAMA-DMBOK (if you have a copy)
rag-dg extend ~/Documents/DAMA-DMBOK-2e.pdf

# Now queries can reference it
rag-dg ask "What is data stewardship according to DAMA?"
```

---

## CONFIGURATION

### Environment Variables

Set any of these in `.env` or export as env vars:

```bash
# LLM Provider (default: ollama)
export LLM_PROVIDER="ollama"  # or "claude" or "huggingface"

# For Ollama
export OLLAMA_HOST="http://localhost:11434"
export OLLAMA_MODEL="llama3.2:3b"

# For Claude API
export ANTHROPIC_API_KEY="sk-ant-..."

# Optional: Custom data directory
export RAG_DG_DATA_DIR="/custom/path/to/.rag-dg"
```

### .env File (Project-Specific)

Create `.env` in your project directory:

```bash
# .env
LLM_PROVIDER=ollama
OLLAMA_HOST=http://localhost:11434

# Or use Claude
# LLM_PROVIDER=claude
# ANTHROPIC_API_KEY=sk-ant-...
```

**Priority:**
1. Environment variables (highest)
2. `.env` file
3. Hardcoded defaults (lowest)

---

## TROUBLESHOOTING

### Error: "Failed to connect to Ollama"
**Problem:** Ollama not running on localhost:11434

**Solution:**
```bash
# Check if container exists
docker ps -a | grep ollama

# If exists, start it
docker start platform_ollama

# If not, create new one
docker run -d -p 11434:11434 ollama/ollama

# Test connection
curl http://localhost:11434/api/tags
```

### Error: "KB not found"
**Problem:** `rag-dg init` didn't complete

**Solution:**
```bash
# Re-run initialization
rag-dg init

# Or manually download:
# https://github.com/your-org/rag-dg/releases/download/v1.0.0/dg-kb-1.0.0.tar.gz
```

### Error: "Insufficient information to answer"
**Problem:** Question is outside KB scope

**This is intentional!** The similarity gate blocks out-of-domain questions to prevent hallucination.

**Solutions:**
1. Rephrase question to match KB topics (Data Governance, GDPR, NIST, compliance)
2. Use `rag-dg extend` to add documents that cover your topic
3. Check what's in the KB: `rag-dg status`

### Error: "ANTHROPIC_API_KEY required"
**Problem:** Using Claude API but no key set

**Solution:**
```bash
# Get key from https://console.anthropic.com/
export ANTHROPIC_API_KEY="sk-ant-..."

# Or set in .env
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
```

---

## TYPICAL WORKFLOWS

### Workflow 1: Quick Research (5 min)
```bash
# 1. Start container (if not running)
docker start platform_ollama

# 2. Ask multiple questions
rag-dg ask "What is data quality?"
rag-dg ask "¿Cuál es el ciclo de vida de los datos?"
rag-dg ask "How does GDPR Article 32 relate to data governance?"

# 3. Use citations to dig deeper
# Click [1], [2], [3] links to original sources
```

### Workflow 2: Add Custom Documents (10 min)
```bash
# 1. Get your document(s)
# (e.g., internal policy, research paper, standard)

# 2. Extend the KB
rag-dg extend /path/to/my-document.pdf

# 3. Now query your custom docs
rag-dg ask "What does my custom policy say about data retention?"
```

### Workflow 3: Production Integration (Varies)
```python
# Python integration (FastAPI coming in v1.1)
from rag_dg.service import RAGService
from rag_dg.config import get_config

config = get_config()
service = RAGService(config)

# Query directly
result = service.query("What is data governance?")
print(result['answer'])
print(result['citations'])  # [{index: 1, source: '...', text: '...'}]
```

---

## ADVANCED TOPICS

### What's in the Public KB?

The public knowledge base includes:
- **Wikipedia:** Data Governance (overview, concepts)
- **GDPR Article 32:** Security of processing (compliance)
- **NIST CSF 2.0:** Govern function (frameworks)

**Not included (reference-only):**
- DAMA-DMBOK (add via `rag-dg extend`)
- Internal policies (user's own docs)
- Proprietary standards

### How to Update the KB

**v1.0 (Current):** KB is static (built at release time)

**v1.1 (Planned):** Add incremental updates
```bash
rag-dg update  # (coming soon)
```

For now, if you need newer sources:
1. Use `rag-dg extend` for your own documents
2. Wait for v1.1 release
3. Or rebuild locally from GitHub `dev` branch

### Embedding Pinning (Why It Matters)

The KB was built with a specific embedding model:
```json
{
  "model": "sentence-transformers/all-MiniLM-L6-v2",
  "dim": 384,
  "distance": "cosine"
}
```

**Important:**
- ✅ OK to change LLM provider (ollama → claude)
- ❌ NOT OK to change embedding model (would break retrieval)
- If you try to use a different embedding model, rag-dg will error and refuse to proceed

**Why?** The vectors in chroma.db were computed with the pinned model. Using a different model would produce incompatible vectors and incorrect retrieval.

### Privacy & Data Storage

**Data that stays local:**
- ✅ User's own documents (via `rag-dg extend`)
- ✅ Query history
- ✅ Cached responses

**Data sent externally:**
- If using Claude API: Queries go to Anthropic (see privacy policy)
- If using Ollama local: Nothing leaves your machine

**What rag-dg never does:**
- ❌ Doesn't store conversations
- ❌ Doesn't sync to cloud
- ❌ Doesn't log queries
- ❌ Doesn't share documents

---

## THE PRODUCT YOU GET FROM GIT

If you download from GitHub and want to build locally:

```bash
# Clone
git clone https://github.com/.../rag-dg.git
cd rag-dg

# Install (editable mode)
pip install -e ".[dev]"

# Run tests
pytest

# Build locally
make rebuild-product-db

# Or use via CLI
rag-dg ask "..."
```

**What you get:**
- Full source code
- Unit + integration tests
- Build scripts (Makefile)
- Documentation (this guide + design docs)
- CLI tool (rag-dg)
- Python API (for custom integrations)

**What you DON'T get:**
- Raw source documents (PDF, TXT files) — downloaded on first run
- Training pipeline (only on `dev` branch)
- LLM model (installed separately, e.g., Docker Ollama)

---

## QUICK REFERENCE TABLE

| Task | Command | Time | Notes |
|------|---------|------|-------|
| Install | `pip install rag-dg` | 1 min | First time only |
| Initialize KB | `rag-dg init` | 1-2 min | First time only, needs internet |
| Ask question | `rag-dg ask "..."` | 2-5 sec | Local retrieval + LLM inference |
| Check status | `rag-dg status` | 1 sec | See KB info |
| Add document | `rag-dg extend /path` | 2-10 min | Depends on doc size |
| Update KB | N/A (planned v1.1) | - | Coming soon |
| Uninstall | `pip uninstall rag-dg` | <1 min | Leaves ~/.rag-dg/ intact |

---

## GETTING HELP

**Issues or questions?**
- GitHub Issues: https://github.com/.../rag-dg/issues
- Documentation: `docs/` folder
- Email: guido.thelion@gmail.com

---

## NEXT STEPS

1. ✅ **Install:** `pip install rag-dg`
2. ✅ **Initialize:** `rag-dg init`
3. ✅ **Choose LLM:** Ollama (local) or Claude API (cloud)
4. ✅ **Try:** `rag-dg ask "What is data governance?"`
5. 🔧 **Extend:** `rag-dg extend /path/to/your/docs.pdf` (optional)
6. 🚀 **Integrate:** Use Python API for custom workflows (v1.1)

---

## APPENDIX: File Structure (For Reference)

```
User's Machine:
~/.rag-dg/
├─ chroma.db/
│  ├─ [vector indices for 3 sources]
│  └─ metadata (language, source URL)
├─ embedding_manifest.json
└─ .installed

GitHub (rag-dg repo):
├─ src/
│  └─ rag_dg/
│     ├─ cli.py (commands)
│     ├─ service.py (orchestrator)
│     ├─ config.py (settings)
│     ├─ storage/ (vector store)
│     ├─ retrieval/ (search)
│     ├─ llm/ (provider routing)
│     └─ citation/ (extraction)
├─ tests/
├─ docs/
├─ Makefile
└─ pyproject.toml
```

---

## Done! You're ready to use rag-dg.
