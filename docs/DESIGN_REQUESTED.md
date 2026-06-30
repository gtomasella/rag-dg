# 1. DISEÑO SOLICITADO — QUÉ PEDISTE Y CÓMO SE RESOLVIÓ

## TU SOLICITUD ORIGINAL (2026-06-09)

**Contexto:** Completar setup/build/testing del MVP de rag-dg tras 18 tareas implementadas.

**Solicitud exacta:**
```
"La idea es q termines de hacer el setup, correr comandos necesarios, crear directorios, 
descargar archivos necesarios, etc ¿Scrapeamos las reales (Wikipedia, GDPR oficial, NIST, etc.)? 

SOLO 3 fuentes reales y livianas para el mvp. 

LLM local vs API: era parte de verificar el otro proyecto para reutilizar, allí uso ollama, 
ya debería haber una version descargada o en un docker.

Necesitas hacer chunk y vectorizar los documentos, luego genera los test end-to-end de la 
plataforma para todo lo mencionado.

Crea un plan priorizando ahorrar contexto, tokens y llevar tareas a su mínima expresión funcional"
```

---

## TUS DUDAS PRINCIPALES

### 1. **LLM: ¿Ollama o API?**
   - ❓ ¿Se reutiliza Ollama del proyecto `rag-demo`?
   - ❓ ¿Está disponible en Docker?
   - ❓ ¿Hay fallback si no funciona?

### 2. **Distribución de Knowledge Base**
   - ❓ ¿Incluir archivos fuente en el repo?
   - ❓ ¿Cómo empaquetar y versionar?
   - ❓ ¿Cómo descarga el usuario el KB?

### 3. **Eficiencia de Tokens**
   - ❓ ¿Cómo mantener Haiku con contexto limitado?
   - ❓ ¿Paralelizar tareas sin consumir excesivo contexto?
   - ❓ ¿Máximo funcional por subagent?

### 4. **Estrategia Git**
   - ❓ ¿1 o 2 branches?
   - ❓ ¿Branch de training vs. producción?
   - ❓ ¿Cómo publicar el KB?

### 5. **Experiencia del Usuario**
   - ❓ ¿Cómo instala/configura un usuario?
   - ❓ ¿First-run setup automático?
   - ❓ ¿Cómo actualiza el KB?

---

## SOLUCIONES IMPLEMENTADAS

### ✅ LLM: Flexible + Pinned Embeddings
- **Arquitectura:** Proveedor configurable en `.env` (ollama, claude, huggingface)
- **Pinnado:** `embedding_manifest.json` versiona el modelo de embeddings (`all-MiniLM-L6-v2`, 384-dim)
  - Si el KB fue construido con X modelo, falla si usas Y modelo (previene incompatibilidad)
- **Fallback:** Claude API soportado (requiere ANTHROPIC_API_KEY)
- **Local:** Ollama funciona en Docker (conforme visto: `platform_ollama` en puerto 11434)

**Archivo:** `src/rag_dg/config.py` (línea 14-51)
```python
class DGConfig(BaseSettings):
    anthropic_api_key: str = ""
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    llm_provider: str = "ollama"  # claude | ollama | huggingface
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"  # PINNED
    embedding_dim: int = 384  # PINNED
```

---

### ✅ KB: Sin Archivos Fuente, Solo Embeddings
- **Qué se distribuye:**
  - `chroma.db/` — Base de datos vectorial (embeddings + metadata, ~36KB comprimido)
  - `embedding_manifest.json` — Versión de embeddings
  - **NO incluye:** archivos PDF, TXT, HTML originales

- **Dos colecciones Chroma:**
  - `dg_core` — Fuentes públicas (Wikipedia, GDPR, NIST CSF) → redistribuibles
  - `user_local` — Archivos privados (DAMA-DMBOK) → solo usuario local, nunca publicados

- **Cómo ingiere fuentes privadas:**
  ```bash
  rag-dg extend /path/to/my-documents/dama-dmbok.pdf
  ```
  (Chunk, vectoriza, añade a `user_local` collection localmente)

**Archivos clave:**
- `src/rag_dg/storage/vector_store.py` — ChromaStore con 2 colecciones
- `data/kb/embedding_manifest.json` — Manifest versionado
- `dg-knowledge-base-1.0.0.tar.gz` — Tarball distributable

---

### ✅ Git: Two-Branch Strategy
```
┌─────────────────────────────────────────────────────────────┐
│                    GIT BRANCH STRATEGY                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  dev (training branch)                                       │
│  ├─ Full pipeline (scraping, chunking, vectorizing)        │
│  ├─ Tests (unit + live integration)                         │
│  ├─ KB build (Chroma DB + manifest)                         │
│  └─ Commits: data/ (gitignored), .env (gitignored)          │
│       │                                                      │
│       └──→ PR + code review                                  │
│            │                                                 │
│            ↓                                                 │
│  main (stable releases)                                      │
│  ├─ v1.0, v1.1, ... (semantic versioning)                  │
│  ├─ Slim runtime (no src/, no data/)                        │
│  └─ GitHub Release asset: dg-kb-1.0.0.tar.gz              │
│       │                                                      │
│       └──→ User downloads on first run                       │
│            (rag-dg init)                                     │
│                                                               │
│  product (distribution branch)                              │
│  ├─ Merged from main                                         │
│  ├─ Optimized for distribution                              │
│  └─ CI/CD ready                                              │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

**Rationale:**
- `dev` — Experimental, full data pipeline visible, para training
- `main` — Clean releases, KB published as GitHub Release asset
- `product` — Optimized wheel distribution (pip install rag-dg)

**Archivos:**
- `.gitignore` — data/, .env, *.db gitignored por defecto
- `Makefile` targets:
  - `make rebuild-product-db` — Build KB en dev
  - `make rebuild-release` — Empaquetar tarball para Release

---

### ✅ Token Efficiency: Haiku + Bounded Subagents
- **Contexto máximo por subagent:** ~50k tokens
- **Paralelización:** máx 3 subagents simultáneos
- **Task isolation:** Cada subagent recibe exactamente el contexto necesario
  - Plan de 9 tareas → 9 invocaciones aisladas, no 1 invocación gigante
  - Parallelización: Tasks 1-3 (scraping) en paralelo, Tasks 4-9 seriales
- **Resultado:** Setup + build + tests en 1 sesión sin overflow

**Optimizaciones aplicadas:**
- Chroma embedded (no servidor externo)
- Embeddings pre-computados (no on-demand)
- Retrieval local (sin API calls)
- LLM configurable (ollama local por defecto)

---

### ✅ User Experience: CLI Intuitivo
```bash
# Instalación
pip install rag-dg

# First-run setup (descarga KB automáticamente)
rag-dg init

# Uso diario
rag-dg ask "¿Qué es data governance?"
rag-dg ask "What is GDPR Article 32?"

# Monitoreo
rag-dg status

# Extensión con fuentes propias
rag-dg extend /path/to/dama-dmbok.pdf
```

**Archivos:**
- `src/rag_dg/cli.py` — Typer CLI (status, ask, extend)
- `src/rag_dg/service.py` — RAG service (retrieval + generation)
- `src/rag_dg/llm/provider.py` — Flexible LLM routing

---

## RESUMEN: REQUEST → SOLUTION

| Tu Duda | Solución Implementada |
|---------|----------------------|
| **LLM flexible** | Proveedor enum (ollama/claude/huggingface), embeddings pinnados |
| **KB sin fuentes** | Solo chroma.db + manifest, archivos privados vía `rag-dg extend` |
| **Git strategy** | 2 branches: dev (training) + main (releases) |
| **Token efficiency** | Subagents acotados ≤50k, max 3 paralelos |
| **User-friendly** | CLI simple: `pip install → rag-dg init → rag-dg ask` |

---

## ARQUITECTURA DECIDIDA (High-Level)

```
User Input (CLI)
    ↓
    ├─ rag-dg ask "¿Qué es data governance?"
    │
Service Layer (service.py)
    ├─ Language detection (EN/ES)
    ├─ Retrieval (BM25 + dense embeddings + RRF fusion)
    │
Vector Store (Chroma)
    ├─ dg_core collection (3 sources)
    └─ user_local collection (user's private docs)
    │
Similarity Gate (min_relevance=0.35)
    ├─ If score < threshold → "Insufficient info" (no hallucination)
    └─ If score ≥ threshold → Pass to LLM
    │
LLM (Ollama local or Claude API)
    ├─ Generate answer with context
    ├─ Extract citations ([1], [2], [3])
    └─ Return [answer, sources]
    │
Output (CLI)
    └─ Display answer + citation links
```

---

## ESTADO ACTUAL (2026-06-11)

✅ **Completado:**
- Setup (directorios, Chroma DB)
- Scraping (3 fuentes: Wikipedia DG, GDPR Art.32, NIST CSF)
- Chunking & Vectorization (384-dim embeddings)
- KB installation (~/.rag-dg/)
- Unit tests (47/47 passing)
- Gate test (out-of-corpus blocking works)
- Retrieval validation (relevance scores correct)

⚠️ **Pendiente:**
- LLM generation test (4/12 recall with Ollama inference)
- Full E2E validation (manual queries)

---

## NEXT: Ver "LO IMPLEMENTADO" para arquitectura detallada
