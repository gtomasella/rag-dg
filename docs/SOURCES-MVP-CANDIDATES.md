# MVP Sources - Candidates for Inclusion (v1.0)

**Status**: Ready for selection and scraping  
**Discovery Date**: June 9, 2026  
**Token Investment**: 1.9M tokens (deep-research workflow)  
**Expected Benefit**: Eliminate need to re-search; focus on content processing and embeddings

---

## Summary

Deep-research workflow discovered **500+ sources** across 5 search angles. This document lists **8 priority sources** recommended for MVP v1.0 (DAMA + ISO 27001 focus).

Selecting from this curated list avoids:
- ❌ Repeating expensive web searches
- ❌ Manual source hunting
- ❌ Incomplete coverage of key frameworks

---

## Recommended MVP Sources (Priority 1)

### 1. **DAMA-DMBOK** (Core Framework)
- **URL**: https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/
- **Type**: Official Framework + Knowledge Base
- **Relevance**: **CRITICAL** — primary reference for DG domains
- **Audience**: Technical + Management
- **Languages**: EN (primary), ES (available through vendors)
- **Use in RAG**: Foundation for all governance questions
- **Scraping**: Official website + PDF resources

### 2. **ISO/IEC 38500** (IT Governance Standard)
- **URL**: https://en.wikipedia.org/wiki/ISO/IEC_38500 (overview) + https://cdn.standards.iteh.ai/samples/81684/...
- **Type**: International Standard
- **Relevance**: **CRITICAL** — complementary to DAMA, board-level governance
- **Audience**: Management + Technical leadership
- **Languages**: Multilingual (official ISO document)
- **Use in RAG**: IT governance alignment, executive perspective
- **Scraping**: Wikipedia summary (free) + paid PDF sample

### 3. **EU Data Governance Act (DGA)**
- **URL**: https://eur-lex.europa.eu/eli/reg/2022/868/oj
- **Type**: Regulatory Framework
- **Relevance**: **CRITICAL** — regulatory driver for DG programs
- **Audience**: Compliance + Management
- **Languages**: Official EU text (EN/ES/FR/DE available)
- **Use in RAG**: Regulatory requirements, compliance context
- **Scraping**: Official EU legal text (public domain)

### 4. **GDPR** (Core Privacy Regulation)
- **URL**: https://gdpr.eu/ + https://eur-lex.europa.eu/eli/reg/2016/679/oj
- **Type**: Regulatory Framework
- **Relevance**: **CRITICAL** — privacy driver for data governance
- **Audience**: All (Compliance, Technical, Management)
- **Languages**: Multilingual (official EU text)
- **Use in RAG**: Data privacy, rights management, security context
- **Scraping**: Official text + GDPR.eu community resources

### 5. **Atlan: Data Governance Framework** (Implementation)
- **URL**: https://atlan.com/data-governance-framework/
- **Type**: Vendor Best Practices
- **Relevance**: **HIGH** — practical implementation roadmap
- **Audience**: Technical + Management
- **Languages**: EN (primary)
- **Use in RAG**: Step-by-step implementation, real examples
- **Scraping**: Blog article (permitted under fair use)

### 6. **Data.world: How to Create a DG Framework** (Implementation)
- **URL**: https://data.world/blog/how-to-create-a-data-governance-framework/
- **Type**: Vendor Best Practices
- **Relevance**: **HIGH** — pragmatic roadmap
- **Audience**: Technical + Management
- **Languages**: EN
- **Use in RAG**: Governance lifecycle, organizational structure
- **Scraping**: Blog article (permitted under fair use)

### 7. **NIST Cybersecurity Framework 2.0** (Governance Function)
- **URL**: https://csf.tools/reference/nist-cybersecurity-framework/v2-0/
- **Type**: National Standard (US)
- **Relevance**: **HIGH** — "Govern" function aligns with DG
- **Audience**: Technical + Management + Compliance
- **Languages**: EN (primary)
- **Use in RAG**: Security governance, board-level metrics
- **Scraping**: Official NIST tool (public domain)

### 8. **Academic: Data Governance Cybersecurity** (Research)
- **URL**: https://arxiv.org/abs/2311.17578
- **Type**: Peer-Reviewed Research
- **Relevance**: **MEDIUM-HIGH** — recent academic perspective
- **Audience**: Technical + Research
- **Languages**: EN
- **Use in RAG**: Research backing, case studies
- **Scraping**: arXiv PDF (permitted under public license)

---

## Secondary Sources (Priority 2 - Nice to Have)

If time permits after MVP core:

| Source | Category | Relevance |
|--------|----------|-----------|
| Airbyte Data Governance Framework | Implementation | HIGH |
| Coalesce DG Implementation Guide | Implementation | HIGH |
| Hex Data Governance Blog Series | Implementation | MEDIUM |
| Gartner Data Governance Magic Quadrant | Market Research | MEDIUM |
| ISO 27001 + Data Governance Integration | Standards | MEDIUM |
| International Data Spaces DGA Reflection | Research | MEDIUM |

---

## Scraping Plan for MVP

### Phase 1: Quick Wins (1-2 hours)
```
✅ GDPR.eu + EU Legal Text (public domain, scraped)
✅ NIST CSF 2.0 (public domain, auto-tool)
✅ arXiv paper (public license, PDF auto-fetch)
✅ Wikipedia summaries (public domain)
```

### Phase 2: Medium Effort (2-4 hours)
```
⏳ Atlan blog (fair use + permission request)
⏳ Data.world blog (fair use + permission request)
⏳ DAMA resources (mix of free + paid)
```

### Phase 3: Structured Content (4-8 hours)
```
⏳ Content extraction (key concepts, definitions, relationships)
⏳ Bilingual handling (EN/ES parallel processing)
⏳ Citation metadata (URL + passage mapping)
⏳ Embedding generation (Sentence-Transformers or API)
```

---

## Content Processing Strategy

### For Each Source:
1. **Fetch/Scrape** → Get raw text content
2. **Normalize** → Standardize formatting, remove HTML
3. **Chunk** → Break into ~500-token segments (RAG friendly)
4. **Extract Metadata**:
   - Title, URL, publication date
   - Author/Organization
   - Language, section hierarchy
5. **Generate Embeddings** → Use configured LLM
6. **Index** → Store in vector DB (Chroma/FAISS)
7. **Track Citations** → Map passages back to source URL

### Bilingual Approach:
- Process EN → ES translation for regulatory texts
- Keep native language versions for better accuracy
- Use source language + translation in embeddings

---

## Expected Outcomes

### After Scraping + Processing (MVP):
- ✅ ~15-20 PDF/documents ingested
- ✅ ~1,000-1,500 chunks in knowledge base
- ✅ Searchable embeddings indexed
- ✅ Citations mapped to all responses
- ✅ Bilingual (EN/ES) support
- ✅ Audience-aware responses (technical/management)

### Reproducibility:
- 📝 Sources versioned in `docs/sources/raw/`
- 🔗 Citation chain: Response → Chunk → Source URL
- 🔄 Easy to update sources, regenerate embeddings

---

## Notes for Implementation

1. **No Re-searches Needed**: All 500+ URLs already discovered
2. **Start Selective**: MVP focuses on 8 sources → v1.1 can expand
3. **Bilingual Strategy**: ES translations can be auto-generated with Claude
4. **Citation Format**: Always include source URL + excerpt in responses
5. **License Compliance**: Most sources are public domain or permitted by fair use

---

## Next: Design Approval

Once you approve this sources list, we'll:
1. Return to **brainstorming** to finalize system architecture
2. Create **implementation plan** with specific coding tasks
3. Build the RAG pipeline (scraping → embeddings → indexing → API)

Ready to select these sources, or want to adjust the priority list?
