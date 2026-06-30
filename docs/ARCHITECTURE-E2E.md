# rag-dg — Arquitectura End-to-End

## 1. Qué es el proyecto

Un agente RAG (Retrieval-Augmented Generation) bilingüe (EN/ES) especializado en **Data Governance**, que responde preguntas **citando siempre sus fuentes** y se **niega a responder** cuando la pregunta está fuera de su base de conocimiento — en vez de alucinar.

Tres promesas concretas que el sistema debe cumplir (y que los tests verifican):
1. **Nunca responde sin fundamento.** Si la pregunta no tiene respaldo en el KB, dice "no tengo información suficiente" en vez de inventar.
2. **Siempre cita.** Cada afirmación de la respuesta debe poder rastrearse hasta una fuente real (`[1]`, `[2]`, ...) con su URL.
3. **Funciona en EN y ES** detectando el idioma de la pregunta automáticamente.

## 2. Los 3 viajes de datos (vista de alto nivel)

```
┌─────────────────────────────────────────────────────────────────┐
│  A) BUILD-TIME (una vez, "dev branch")                          │
│  Fuentes públicas → texto → chunks → embeddings → ChromaDB      │
│  → tar.gz + manifest                                             │
└─────────────────────────────────────────────────────────────────┘
                              │ se distribuye
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  B) INSTALL-TIME (usuario final, una vez)                       │
│  rag-dg init → descarga/extrae tar.gz → ~/.rag-dg/               │
└─────────────────────────────────────────────────────────────────┘
                              │ queda instalado
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  C) QUERY-TIME (cada pregunta del usuario)                      │
│  pregunta → retrieve → gate → LLM → cita → respuesta             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. A) Build-time — cómo se construye el conocimiento

**Quién lo corre:** el mantenedor del proyecto (no el usuario final). Comando: `make rebuild-product-db`.

```
docs/sources/sources_index.json   scripts/seed_sources.py          scripts/build_kb.py
┌──────────────────────┐         ┌──────────────────────┐         ┌─────────────────────────────┐
│ 21 fuentes públicas   │  ──▶    │ lee cada .txt/.pdf     │  ──▶    │ FixedSizeChunker (512/64)    │
│ (id, file, url, lang) │         │ extraído bajo          │         │   texto → chunks con overlap │
│                        │         │ docs/sources/raw/core/ │         │ EmbeddingClient               │
│                        │         │ → fetched.json         │         │   chunk → vector 384-dim      │
└──────────────────────┘         └──────────────────────┘         │ ChromaStore.add("dg_core",...)│
                                                                     │ EmbeddingManifest.save(...)   │
                                                                     │ tar.gz                        │
                                                                     └─────────────────────────────┘
```

- **[`sources_manifest.json`](../src/rag_dg/data/sources_manifest.json)** declara qué fuentes son `core` (texto completo, redistribuible) vs `reference` (paywalled, JS-only, o bloqueadas — solo se cita por link, nunca se ingesta). Ver [`docs/SOURCES-FINAL.md`](SOURCES-FINAL.md) para el detalle completo de las 21 `core` + 3 `reference` y por qué cada una quedó en su categoría.
- **[`sources_index.json`](../docs/sources/sources_index.json)** + **[`seed_sources.py`](../scripts/seed_sources.py)**: el contenido real de cada fuente `core` vive como archivo de texto/PDF-extraído en `docs/sources/raw/core/`, no como strings embebidas en código. `seed_sources.py` solo lee ese índice y esos archivos (porque `data/` está gitignored — sin este script, un clon fresco no podría reconstruir la KB).
- **[`FixedSizeChunker`](../src/rag_dg/knowledge/chunker.py)** parte cada documento en ventanas de 512 palabras con 64 de overlap, y genera un `id` estable (hash SHA-256 del texto) — así un rebuild no duplica chunks idénticos.
- **El embedding model está PINEADO** a `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (384 dim). Es multilingüe por diseño: el modelo anterior (`all-MiniLM-L6-v2`, English-centric) ubicaba cualquier texto en español en un cluster apretado, y al crecer el corpus ES dejaba pasar preguntas ES fuera de dominio por el gate; el multilingüe lo resuelve de raíz. Este es el invariante más importante del proyecto: **si cambia, hay que reconstruir toda la KB**, porque los vectores viejos quedan en un espacio incompatible. El [`EmbeddingManifest`](../src/rag_dg/manifest.py) graba el modelo+dim usados, y cualquier instalación posterior lo verifica.
- Salida: `data/kb/chroma.db` + `embedding_manifest.json`, empaquetados en `dg-knowledge-base-1.0.0.tar.gz`.

---

## 4. B) Install-time — cómo llega al usuario

**Quién lo corre:** el usuario final, una vez. Comando: `rag-dg init`.

```
rag-dg init
   │
   ├─ --source path.tar.gz   (tarball local explícito)
   ├─ --url https://...      (descarga un Release de GitHub)
   └─ (nada)                 (busca ./data/dg-knowledge-base-*.tar.gz)
   │
   ▼
install_from_tarball()
   1. Extrae a un directorio STAGING (no pisa nada todavía)
   2. verify_manifest(): ¿el modelo/dim del tarball coincide con el runtime?
        NO → ManifestMismatch, aborta, no instala nada (falla seguro)
        SÍ → continúa
   3. Mueve staging → ~/.rag-dg/ (atómico)
   4. Crea el sentinel .installed
```

Esto es **defensivo por diseño**: si alguien intenta instalar una KB construida con un embedding model distinto, el sistema rechaza la instalación en vez de dejar vectores incompatibles silenciosamente rotos. (`test_distribution.py::test_install_rejects_mismatched_model` prueba exactamente esto.)

Resultado en disco:
```
~/.rag-dg/
├─ chroma.db/                  (2 colecciones: dg_core, user_local)
├─ embedding_manifest.json
└─ .installed
```

---

## 5. C) Query-time — qué pasa cuando preguntás algo

Este es el corazón del sistema. Todo pasa por **un único punto de entrada**, [`RAGService.query()`](../src/rag_dg/service.py), usado tanto por el CLI (`rag-dg ask`) como por cualquier integración futura (API) — garantía de que ambos dan la misma respuesta para la misma pregunta.

```
"¿Qué exige el artículo 32 del RGPD?"
            │
            ▼
┌───────────────────────────────────────────────────────────────────┐
│ 1. detect_language()                                              │
│    ¿/ñ/acentos o ≥2 palabras de un vocabulario ES → "es", sino "en"│
└───────────────────────────────────────────────────────────────────┘
            │  lang = "es"
            ▼
┌───────────────────────────────────────────────────────────────────┐
│ 2. HybridRetriever.retrieve(query, k=5)                            │
│    a) embed(query) → vector 384-dim                                │
│    b) store.query_both() → top-50 candidatos por coseno            │
│       (busca en dg_core + user_local a la vez)                     │
│    c) BM25Index sobre TODOS los docs → top-50 por coincidencia     │
│       léxica exacta de términos                                    │
│    d) rrf_fusion(denso, BM25) → ranking combinado, top-5            │
│       (Reciprocal Rank Fusion: un doc que aparece arriba en         │
│        AMBOS rankings sube, aunque ninguno lo tenga como #1)        │
└───────────────────────────────────────────────────────────────────┘
            │  5 chunks con score [0,1]
            ▼
┌───────────────────────────────────────────────────────────────────┐
│ 3. passes_gate(scores, min_relevance=0.45)                         │
│    ¿Algún chunk supera 0.45?                                       │
│        NO  → devuelve INSUFFICIENT[lang], citations=[], FIN         │
│        SÍ  → continúa                                              │
└───────────────────────────────────────────────────────────────────┘
            │  pasa el gate
            ▼
┌───────────────────────────────────────────────────────────────────┐
│ 4. build_context(chunks)                                           │
│    "[1] (url1)\ntexto1\n\n---\n\n[2] (url2)\ntexto2..."             │
│    + mapping {1: url1, 2: url2, ...}                                │
└───────────────────────────────────────────────────────────────────┘
            │
            ▼
┌───────────────────────────────────────────────────────────────────┐
│ 5. simple_chat(prompt, system=system_prompt(lang))                 │
│    system_prompt obliga: "respondé SOLO con el contexto, citá       │
│    cada afirmación con [1][2]..., si no está en el contexto decilo"│
│    provider: ollama (local) | claude (API) — config.llm_provider    │
│    Si Claude falla → fallback a Ollama (con motivo logueado a stderr)│
└───────────────────────────────────────────────────────────────────┘
            │  "El RGPD exige cifrado... [1]"
            ▼
┌───────────────────────────────────────────────────────────────────┐
│ 6. extract_used_sources(answer, mapping)                            │
│    regex \[(\d+)\] sobre la respuesta → solo las fuentes REALMENTE  │
│    citadas por el LLM (no todas las que se le dieron de contexto)  │
└───────────────────────────────────────────────────────────────────┘
            │
            ▼
   { answer, citations: [{marker:1, source:"eur-lex..."}],
     sufficient: true, language: "es" }
```

### Las dos salidas posibles
- **Insuficiente** (gate bloquea): `{"sufficient": false, "citations": [], "answer": "No tengo información suficiente..."}`
- **Respondida con cita**: `{"sufficient": true, "citations": [...], "answer": "...[1]..."}`

No hay una tercera opción "responde sin citar" — el `system_prompt` lo exige y `extract_used_sources` hace explícito qué citó.

---

## 6. Componentes y sus responsabilidades

| Componente | Archivo | Responsabilidad única |
|---|---|---|
| CLI | [`cli.py`](../src/rag_dg/cli.py) | Comandos: `setup`, `init`, `status`, `ask`, `extend`. Solo orquesta — no contiene lógica de negocio. |
| Config | [`config.py`](../src/rag_dg/config.py) | Defaults + `.env`. Único lugar con el embedding pineado y el umbral del gate. |
| Discovery | [`llm/discovery.py`](../src/rag_dg/llm/discovery.py) | Detecta Ollama local, contenedores Docker con Ollama, y API key de Claude — alimenta el menú de `rag-dg setup`. |
| Chunker | [`knowledge/chunker.py`](../src/rag_dg/knowledge/chunker.py) | Texto → ventanas con overlap + id estable. |
| Embeddings | [`knowledge/embeddings.py`](../src/rag_dg/knowledge/embeddings.py) | Texto → vector 384-dim (sentence-transformers). |
| Vector store | [`storage/vector_store.py`](../src/rag_dg/storage/vector_store.py) | Wrapper de ChromaDB sobre 2 colecciones (`dg_core` público, `user_local` privado). |
| BM25 | [`retrieval/bm25.py`](../src/rag_dg/retrieval/bm25.py) | Búsqueda léxica + `rrf_fusion` para combinar con la búsqueda densa. |
| Retriever | [`retrieval/retriever.py`](../src/rag_dg/retrieval/retriever.py) | Orquesta denso + BM25 + fusión → `RetrievedChunk[]`. |
| Citations | [`citations.py`](../src/rag_dg/citations.py) | Gate de similitud, numerado de contexto, extracción de citas usadas. |
| Prompts | [`llm/prompts.py`](../src/rag_dg/llm/prompts.py) | Detección de idioma, system prompt bilingüe, mensajes de insuficiencia. |
| Provider | [`llm/provider.py`](../src/rag_dg/llm/provider.py) | Routing Ollama/Claude con fallback. |
| Service | [`service.py`](../src/rag_dg/service.py) | **El orquestador único** — punto de entrada compartido CLI/API. |
| Manifest | [`manifest.py`](../src/rag_dg/manifest.py) | Pin de embeddings + verificación hard-fail. |
| Distribution | [`storage/distribution.py`](../src/rag_dg/storage/distribution.py) | Descarga/instalación atómica del tarball de KB. |

---

## 7. Decisiones de diseño que vale la pena entender

- **Por qué dos colecciones (`dg_core`/`user_local`):** separa lo público (versionable, distribuible) de lo privado (documentos del usuario via `rag-dg extend`, nunca se commitea ni se publica). `query_both()` las busca juntas para el usuario, pero solo `dg_core` sale en el tarball publicado.
- **Por qué retrieval híbrido (denso + BM25) y no solo denso:** la búsqueda densa (embeddings) captura significado pero puede fallar con términos exactos poco frecuentes (ej. "Artículo 32"); BM25 los encuentra por coincidencia léxica. RRF combina ambos sin necesitar normalizar sus escalas de score, que son incomparables entre sí.
- **Por qué un gate de similitud y no dejar que el LLM decida si sabe la respuesta:** los LLMs tienden a inventar una respuesta plausible aunque el contexto no la contenga. El gate corta esa posibilidad *antes* de llamar al LLM, basado en evidencia medible (score de similitud), no en el juicio del modelo sobre sí mismo.
- **Por qué el embedding model está pineado y no es configurable:** los vectores de dos modelos de embedding distintos no son comparables entre sí. Si el usuario pudiera cambiar el modelo libremente, una KB construida con un modelo y consultada con otro daría resultados sin sentido, en silencio. El manifest + `ManifestMismatch` convierten ese error potencial silencioso en un fallo explícito al instalar.
- **Por qué el LLM provider sí es configurable:** la generación de texto (a diferencia de los vectores) no tiene esa restricción de compatibilidad — cualquier LLM puede leer el mismo contexto recuperado y generar una respuesta. Por eso `ollama`/`claude`/`huggingface` son intercambiables vía config, pero el embedding no.

---

## 8. Cómo los tests verifican (o no) que el sistema cumple su objetivo

| Promesa del producto | ¿Cómo se prueba? | ¿Qué tan fuerte es la prueba? |
|---|---|---|
| **"Nunca responde sin fundamento"** | `test_service.py::test_similarity_gate_blocks_and_returns_insufficient` (unitario, stub) + `test_out_of_corpus_questions_hit_the_gate` (**live**, real) | **Fuerte.** El test live corre las 2 preguntas out-of-domain reales contra el LLM real y confirma `sufficient=False` — no es solo lógica aislada, es el sistema completo. |
| **"Siempre cita correctamente"** | `test_citations.py` (unitario: extracción de `[N]`) + `test_in_corpus_questions_retrieve_expected_source` (**live**) | **Fuerte para retrieval, parcial para citación exacta.** El test live mide *recall agregado* (≥70% de las preguntas traen la fuente correcta entre sus citations/sources) — no exige que el LLM cite el 100% de las veces, porque eso depende de variabilidad del LLM, no del sistema de retrieval. |
| **"Funciona en EN y ES"** | `test_bilingual.py` (4 tests, detección de idioma) + golden set mixto (8 EN + 4 ES) en ambos tests live | **Fuerte.** Las preguntas ES del golden set pasan por el pipeline completo, incluyendo una fuente en español real (GDPR-ES) — no es un mock del idioma, es contenido real en ese idioma. |
| **"Los embeddings nunca se corrompen por mismatch"** | `test_manifest.py` + `test_distribution.py::test_install_rejects_mismatched_model` | **Fuerte y aislado.** Es lógica determinística pura — no necesita LLM real para probarse exhaustivamente. |
| **"El retriever híbrido realmente fusiona, no descarta BM25"** | `test_bm25.py` (prueba `rrf_fusion` aislada) + `test_retriever.py` (con stub de un solo ranking) | **Débil para el bug real de esta sesión.** Ninguno de los dos detectó que `HybridRetriever` calculaba la fusión y la descartaba — los stubs no ejercitan ese camino. La verificación real fue manual: medir recall antes/después del fix (33%→100%). *Oportunidad de mejora: un test de integración con datos reales que sí dependa del orden de fusión.* |

> **Nota (2026-06-29) — verificación de la KB ampliada (28 fuentes / 349 chunks):**
>
> Se agregó la **arista regulatoria argentina** (banco/fintech): 7 fuentes `core` en español (Ley 25.326 protección de datos + Decreto 1558/2001, Ley 25.246 lavado de activos, Res. UIF 200/2024, y tres Textos Ordenados del BCRA: Tecnología/Seguridad —que incorpora la Com. "A" 7724—, Servicios Financieros Digitales, y PSP). Ver [`SOURCES-FINAL.md`](SOURCES-FINAL.md).
>
> - **Tests unitarios:** 63/63 pasan.
> - **Retrieval-only (sin LLM, mismo pipeline retrieve+gate que el test live):** recall **27/32 = 0.84** sobre el golden set (35 preguntas) → **PASA** ≥0.70; las preguntas AR aciertan. Gate: ambas out-of-corpus bloqueadas (pizza 0.13, perro 0.27, ambas < 0.45).
> - **Cambio de embeddings (decisión de esta sesión):** al sumar mucho texto ES, el modelo English-centric `all-MiniLM-L6-v2` dejaba **filtrar** preguntas ES fuera de dominio por el gate ("¿cómo se entrena un perro?" matcheaba texto legal ES no relacionado a 0.55, por encima de preguntas ES legítimas). Se cambió a `paraphrase-multilingual-MiniLM-L12-v2` (también 384-dim): ahora out-of-domain ES baja a 0.27 y hay separación limpia (out ≤0.27 / in ≥0.53). Gate re-tuneado a **0.45**. Esto requirió rebuild completo de la KB (cambia el invariante pineado).
> - **Pendiente:** con Ollama arriba, correr `pytest -m live -v` para certificar el extremo de generación (citado) sobre la KB nueva.

### Limitación general de esta suite
Los 63 tests unitarios prueban **cada pieza en aislamiento** con datos sintéticos — son rápidos, determinísticos, y excelentes para detectar regresiones de lógica. Pero **no pueden probar si el sistema realmente cumple el objetivo de negocio** (responder bien, citar bien, no alucinar) porque eso depende de cómo un LLM real interpreta contexto real. Por eso los 2 tests `live` —aunque lentos (~18 min) y excluidos del run por defecto— son los que de verdad certifican el objetivo del producto, y son los que en esta sesión expusieron el problema real (KB incompleta) que ningún test unitario podía haber detectado, porque todos asumían que el KB ya tenía contenido correcto.
