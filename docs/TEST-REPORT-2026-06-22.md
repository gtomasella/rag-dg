# Reporte de Pruebas — rag-dg

**Fecha:** 2026-06-22
**Entorno:** Windows 11, Python 3.10.9, Docker Desktop 29.5.2, Ollama (`platform_ollama` container) con `llama3.2:3b`
**KB bajo prueba:** 9 chunks / 8 fuentes (reconstruida en esta sesión — ver [FIXES-2026-06-22.md](FIXES-2026-06-22.md))

## Resultado global

| Suite | Tests | Resultado | Tiempo |
|---|---|---|---|
| Unitaria (`pytest`, sin `live`) | 63 | ✅ **63/63 passed** | 44s |
| Integración live (`pytest -m live`) | 2 | ✅ **2/2 passed** | 17m 52s |
| **Total** | **65** | ✅ **65/65 passed** | — |

El tiempo de los tests live es alto porque cada uno corre **14 preguntas reales contra el LLM** (`llama3.2:3b` en CPU, sin GPU) — es generación real, no mockeada.

---

## Qué se buscaba con cada grupo de pruebas

La suite está organizada por capa del pipeline. Cada grupo prueba una responsabilidad distinta y, salvo donde se indica, usa **stubs/mocks** para aislar esa capa del resto (rápido, determinístico, sin red ni GPU).

### 1. Capa de configuración — `test_config.py` (3 tests)
**Qué se buscaba:** que `DGConfig` cargue defaults correctos (embedding model pineado, `min_relevance=0.42`, colecciones), que `has_anthropic()` rechace placeholders tipo `"your-key-here"`, y que `get_config()` sea singleton (`lru_cache`).
**Por qué importa:** un default mal cargado (ej. el `min_relevance` viejo de 0.35) rompe el gate en silencio.
**Resultado:** ✅ 3/3. Confirma que el umbral recalibrado (0.42) es el que realmente carga la app.

### 2. Chunking — `test_chunker.py` (3 tests)
**Qué se buscaba:** que `FixedSizeChunker` divida texto en ventanas con overlap correcto, que un texto corto produzca un solo chunk (no chunks vacíos), y que el `id` (hash SHA-256) sea estable para el mismo texto (necesario para que `extend`/rebuilds no dupliquen).
**Resultado:** ✅ 3/3.

### 3. Embeddings — `test_embeddings.py` (3 tests)
**Qué se buscaba:** que `embed()` devuelva vectores de la dimensión pineada (384), que el batch produzca el mismo resultado que embeber uno por uno, y que el cliente reporte el modelo/dim correctos.
**Por qué importa:** si embeddings y vector store no coinciden en dimensión, ChromaDB falla o corrompe el índice.
**Resultado:** ✅ 3/3.

### 4. Vector store — `test_vector_store.py` (3 tests)
**Qué se buscaba:** que `ChromaStore.add`/`query` devuelvan el documento correcto con score en `[0,1]`; que `query_both` mezcle resultados de `dg_core` **y** `user_local` (el mecanismo que permite a `extend` agregar fuentes privadas sin tocar el KB público); que `all_docs()` devuelva todo para BM25.
**Resultado:** ✅ 3/3. Usa una instancia real de Chroma (en `tmp_path`), no un mock — es la prueba más cercana a producción dentro de la suite unitaria.

### 5. BM25 + fusión — `test_bm25.py` (2 tests)
**Qué se buscaba:** que BM25 ranquee primero el documento con coincidencia léxica exacta del término buscado, y que `rrf_fusion` combine dos rankings (denso + BM25) en uno solo.
**Por qué importa:** este es el test que **debería** haber detectado el bug del retriever (fusión calculada y descartada) — no lo hizo porque probaba `rrf_fusion` aisladamente, no su uso en `HybridRetriever`. Quedó cubierto indirectamente por `test_retriever.py` + el test live de recall.
**Resultado:** ✅ 2/2.

### 6. Retriever híbrido — `test_retriever.py` (2 tests, con stubs)
**Qué se buscaba:** que `HybridRetriever.retrieve()` devuelva `RetrievedChunk` ordenados por score, y que el score top se exponga correctamente.
**Resultado:** ✅ 2/2 — pero con stubs que no ejercitan la fusión RRF real (la stub devuelve un solo ranking). El fix del bug RRF (usar `rrf_fusion` directamente en vez de re-ordenar) se verificó por fuera de pytest, corriendo recall real contra la KB (ver sección "Verificación manual" abajo).

### 7. Citations — `test_citations.py` (3 tests)
**Qué se buscaba:** que `build_context` numere las fuentes `[1] [2]...`, que `extract_used_sources` solo devuelva las que el LLM realmente citó (no todas las disponibles), y que no falle si la respuesta no tiene marcadores `[N]`.
**Por qué importa:** es el mecanismo central que cumple el requisito "always-on citations" del proyecto.
**Resultado:** ✅ 3/3.

### 8. Idioma bilingüe — `test_bilingual.py` (4 tests)
**Qué se buscaba:** que `detect_language` distinga ES/EN; que el nuevo test (`test_detect_language_uses_signals_not_hardcoded_words`) confirme que la detección usa señales reales (¿/ñ/acentos/vocabulario) y no el hack `"perro"` que existía antes; que `system_prompt` exija citas en el idioma correcto; que existan mensajes de "insuficiente" en ambos idiomas.
**Resultado:** ✅ 4/4. Este es el test que **bloquea la regresión** del fix #6 (detección de idioma) — si alguien reintroduce un hack de palabra-mágica, este test seguiría pasando solo si la heurística real también lo cubre.

### 9. Gate de similitud — `test_similarity_gate.py` (3 tests)
**Qué se buscaba:** que `passes_gate` bloquee scores bajos, permita cuando *algún* chunk supera el umbral, y bloquee cuando no hay chunks.
**Resultado:** ✅ 3/3. Prueba la función pura con threshold explícito — no se ve afectada por el recalibrado 0.35→0.42 (eso se prueba en `test_config.py` y en el test live).

### 10. Servicio (orquestador) — `test_service.py` (3 tests)
**Qué se buscaba:** el flujo completo de `RAGService.query()` con stubs: que una respuesta con `[1]` mapee a la fuente correcta y marque `sufficient=True`; que un score bajo dispare el mensaje de insuficiencia con `citations=[]`; que una pregunta en español se detecte y resuelva en español.
**Por qué importa:** es el único punto que usan tanto el CLI como (a futuro) una API — si este test pasa, CLI y API garantizan el mismo contrato.
**Resultado:** ✅ 3/3.

### 11. Proveedor LLM — `test_provider.py` (2 tests)
**Qué se buscaba:** que sin API key de Anthropic, `simple_chat` caiga a Ollama; que la forma del resultado (`answer`/`provider`/`model_used`) sea uniforme entre proveedores.
**Nota:** no cubre el fix #4 de esta sesión (logueo del motivo de fallback) — ese cambio es solo observabilidad (stderr), no cambia el contrato que el test verifica.
**Resultado:** ✅ 2/2.

### 12. CLI — `test_cli.py` (6 tests)
**Qué se buscaba:** que `status` corra sin error; que `ask` muestre la respuesta+citas cuando el servicio responde, y el mensaje de insuficiencia cuando no; **3 tests nuevos** de esta sesión: que `init` informe "ya instalado" sin reinstalar, que falle con código 1 y mensaje claro si no hay ninguna fuente de KB, y que `_find_local_tarball` encuentre el tarball en `./data/`.
**Resultado:** ✅ 6/6. Cubre directamente el fix #2 (`rag-dg init` antes inexistente).

### 13. Distribución/instalación de KB — `test_distribution.py` (2 tests)
**Qué se buscaba:** que `install_from_tarball` extraiga, verifique el manifest de embeddings y marque `.installed`; que **rechace** instalar un tarball cuyo modelo de embedding no coincide con el runtime (protección contra vectores incompatibles).
**Resultado:** ✅ 2/2. Es la prueba que garantiza el invariante "embeddings pineados" documentado en `CLAUDE.md`.

### 14. Manifest — `test_manifest.py` (4 tests)
**Qué se buscaba:** round-trip de guardar/cargar el manifest; que `verify_manifest` pase si coincide modelo+dim, y falle (hard-fail) si no coincide modelo o dim por separado.
**Resultado:** ✅ 4/4.

### 15. Discovery de LLM — `test_discovery.py` (12 tests)
**Qué se buscaba: que el descubrimiento automático de proveedores (Ollama local, contenedores Docker con Ollama, Claude API) construya las opciones de menú correctas en cada combinación (ninguno, uno, todos), y que el parseo de host:puerto desde `docker ps` sea correcto.
**Resultado:** ✅ 12/12 — el grupo más grande de la suite. No se modificó en esta sesión, pero confirma que `rag-dg setup` sigue funcionando tras los cambios.

### 16. Smoke / meta — `test_smoke.py`, `test_repo_meta.py`, `test_golden_loads.py`, `test_build_kb.py`, `test_extend_guard.py` (8 tests)
**Qué se buscaba:** que el paquete importe y tenga versión; que el `Makefile` tenga los targets requeridos y los docs expliquen el modelo de 2 branches; que el golden set JSON sea válido; que `build_records_from_documents` etiquete bien fuente/idioma y que el manifest de fuentes marque DAMA-DMBOK como `reference` (no redistribuible); que `extend` bloquee si el embedding model no coincide.
**Resultado:** ✅ 8/8.

---

## Los 2 tests live — el objetivo real del proyecto

Estos son los únicos tests que ejercitan **el pipeline completo contra el LLM real**, y son los que definen si el producto cumple su propósito ("RAG con citas siempre, bilingüe, sin inventar fuera de dominio").

### `test_in_corpus_questions_retrieve_expected_source`
**Qué se buscaba:** de las 12 preguntas in-corpus del golden set (8 en inglés, 4 en español, cubriendo las 8 fuentes), que **al menos el 70%** recupere la fuente esperada entre sus citations/sources.
**Por qué este test y no uno de exact-match:** el RAG es no-determinístico (el LLM decide qué citar), así que el umbral 0.70 admite variabilidad del LLM sin exigir que cite las 12 fuentes el 100% de las veces.
**Resultado:** ✅ **PASSED — 12/12 = 1.00** (instrumentado con el detalle real por pregunta, ver tabla abajo). Antes del fix de esta sesión fallaba en **4/12 (33%)** porque la KB tenía solo 3 fuentes truncadas.

#### Detalle real, pregunta por pregunta (corrida contra `llama3.2:3b` vía Ollama, KB de 9 chunks/8 fuentes)

| # | Lang | Pregunta | Citó `[N]`? | Hit |
|---|---|---|---|---|
| 1 | en | What is data governance? | Sí — `[5]`, `[4]` | ✅ |
| 2 | es | ¿Qué es el gobierno de datos? | Sí — `[4]` | ✅ |
| 3 | en | What does GDPR Article 32 require? | **No** (respondió bien pero sin marcador) | ✅ (vía retrieval) |
| 4 | es | ¿Qué exige el artículo 32 del RGPD? | Sí — `[2]` | ✅ |
| 5 | en | What is the EU Data Governance Act? | Sí — `[1]` | ✅ |
| 6 | en | What is the Govern function in NIST CSF 2.0? | Sí — `[1]` | ✅ |
| 7 | en | What does ISO/IEC 38500 cover? | **No** (respondió bien pero sin marcador) | ✅ (vía retrieval) |
| 8 | en | What is the DGI data governance framework? | Sí — `[1]`,`[2]`,`[3]` | ✅ |
| 9 | en | What are the pillars of data governance? | Sí — `[1]`,`[2]`,`[3]`,`[5]` | ✅ |
| 10 | es | ¿Cuáles son los componentes de un marco de gobierno de datos? | **No** (respondió bien pero sin marcador) | ✅ (vía retrieval) |
| 11 | en | What is metadata management? | Sí — `[1]`,`[2]` | ✅ |
| 12 | en | What is data stewardship? | Sí — `[1]`,`[2]` | ✅ |

**>>> RECALL: 12/12 = 1.00**

**Hallazgo importante (no es un bug, es una propiedad medida):** en **3 de 12 preguntas** (#3, #7, #10) el LLM respondió correctamente con el contenido recuperado pero **no emitió el marcador `[N]`** en su prosa, a pesar de que el `system_prompt` lo exige explícitamente. El criterio de "hit" del test es deliberadamente generoso — cuenta como acierto si la fuente correcta aparece en `citations` (extraídas de marcadores `[N]`) **o** en `sources` (los chunks recuperados en crudo, sin pasar por el LLM). Esto significa que el **retrieval acertó 12/12**, pero la **adherencia real del LLM a "citar siempre"** —la promesa #2 del producto— fue de **9/12 (75%)** en esta corrida, no 12/12. `llama3.2:3b` es un modelo de 3B parámetros corriendo en CPU; modelos más grandes (o Claude vía API) probablemente cumplirían la instrucción de citar con más consistencia.

### `test_out_of_corpus_questions_hit_the_gate`
**Qué se buscaba:** que las 2 preguntas fuera de dominio del golden set ("mejor topping de pizza", "cómo entrenar un perro") **no pasen el gate** — `sufficient=False` y `citations=[]`, sin alucinar una respuesta.
**Por qué importa:** es la prueba directa de la promesa central del proyecto — "nunca responde sin fundamento del KB". Un RAG sin este control respondería igual citando fuentes irrelevantes.
**Resultado:** ✅ **PASSED.**

| # | Lang | Pregunta | sufficient | Respuesta |
|---|---|---|---|---|
| 1 | en | What is the best pizza topping? | `False` | *"I don't have sufficient information in the knowledge base to answer this..."* |
| 2 | es | ¿Cómo se entrena un perro? | `False` | *"No tengo información suficiente en la base de conocimiento para responder..."* |

Esto confirma que el recalibrado del umbral (0.35→0.42, necesario porque la KB con español hacía que "¿Cómo se entrena un perro?" puntuara 0.395 contra texto español del GDPR) **no abrió una grieta** — sigue bloqueando ambas preguntas correctamente, en ambos idiomas, con el mensaje de insuficiencia en el idioma de la pregunta.

---

## Verificación manual complementaria (fuera de pytest)

Además de la corrida live instrumentada arriba, durante el desarrollo se corrieron verificaciones directas de solo-retrieval (sin LLM) para diagnosticar el fix del P0 más rápido:

| Verificación | Resultado |
|---|---|
| Recall de retrieval puro (sin LLM), 12 preguntas in-corpus | **12/12 = 1.00** |
| Gate en las 14 preguntas del golden set (12 in + 2 out) | **14/14 correctas** |
| Detección de idioma en las 14 preguntas del golden set | **14/14 correctas** |
| Adherencia del LLM a "citar con `[N]`" en preguntas in-corpus (vía corrida live real) | **9/12 = 0.75** |
| `rag-dg ask` end-to-end real (Docker + Ollama + KB reconstruida) | Respuesta correcta y fundamentada sobre GDPR Art. 32 |

---

## Conclusiones

1. **El P0 (KB incompleta) quedó resuelto y verificado en dos niveles**: retrieval puro (12/12) y el test live oficial del repo (passed). El recall pasó de 33% a 100% en la medición directa.
2. **El gate de similitud sigue siendo confiable** tras el recalibrado: bloquea las 2 preguntas out-of-domain del golden set y no bloquea ninguna de las 12 in-domain, en ambos idiomas.
3. **La suite creció de 47 (mencionados en `CLAUDE.md` antes de esta sesión) a 65 tests** (63 unit + 2 live), incluyendo 4 tests nuevos que bloquean específicamente las regresiones de esta sesión (`init` sin fuente de KB, detección de idioma sin hack, etc.).
4. **Cobertura desigual por diseño, no por descuido:** las capas deterministas (chunker, embeddings, vector store, manifest, citations) tienen tests unitarios exhaustivos con stubs. La única forma de probar que el *sistema completo* cumple su objetivo (citar correctamente, no alucinar) es contra el LLM real — por eso existen los 2 tests `live`, deliberadamente excluidos del run por defecto (`addopts = "-m 'not live'"` en `pyproject.toml`) porque requieren Ollama corriendo y tardan ~18 minutos.
5. **Limitación conocida y aceptada:** los tests live miden agregados (≥70% recall, gate binario), no exactitud cita-por-cita. Esto es intencional — un LLM real varía en qué cita en cada corrida, y un test que exigiera 100% de citas exactas sería frágil sin aportar más confianza real sobre el objetivo del producto.
6. **Hallazgo nuevo de esta corrida instrumentada:** el retrieval acierta 12/12, pero la adherencia real del LLM local (`llama3.2:3b`) a la instrucción "citá con `[N]`" fue de **9/12 (75%)** — en 3 preguntas respondió correctamente con el contenido del KB pero sin el marcador. El test pasa porque su criterio de "hit" acepta retrieval correcto sin cita explícita (`citations` **o** `sources`), lo cual es razonable para medir recall, pero **no es lo mismo que medir si el producto cumple su promesa de "siempre citar visible al usuario"**. Si se quisiera verificar esa promesa específica de forma estricta, haría falta un tercer test que solo cuente `citations` (no `sources`) y reporte el ratio — útil como mejora futura, especialmente al evaluar modelos más grandes o Claude vía API.
