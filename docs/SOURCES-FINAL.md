# rag-dg — Fuentes de la Knowledge Base (lista definitiva)

> Estado al 2026-06-29. KB: **28 fuentes `core` / 349 chunks**. Embedding pineado `paraphrase-multilingual-MiniLM-L12-v2` (384-dim, multilingüe).

Esta es la lista canónica de qué hay (y qué deliberadamente NO hay) en la KB pública (`dg_core`). El contenido real de cada fuente `core` vive como archivo en [`docs/sources/raw/core/`](sources/raw/core/), indexado por [`sources_index.json`](sources/sources_index.json) y declarado en [`sources_manifest.json`](../src/rag_dg/data/sources_manifest.json). `scripts/seed_sources.py` lee esos archivos para construir la KB — el texto ya no vive embebido como strings en el código.

## Regla de inclusión

Una fuente entra como `core` (se vectoriza) solo si su **contenido real y completo** es de acceso abierto/redistribuible. Quedan **fuera** (`reference`, solo citables por link):
- **Pagas / paywalled** (DAMA-DMBOK, COBIT, el PDF oficial de ISO, journals cerrados).
- **"Cáscara"** — páginas que solo describen un estándar sin contener su texto (ej. la Wikipedia de ISO/IEC 38500 *es* el texto que tenemos, no un stub de algo más completo que pudiéramos haber traído).
- **Bloqueadas técnicamente** — servidores que rechazan acceso automatizado o contenido renderizado solo por JavaScript que el fetch no puede extraer.

---

## Fuentes `core` (21) — vectorizadas

### Fundamentos y definiciones
| id | lang | tipo | url |
|---|---|---|---|
| `wikipedia-data-governance` | EN | texto completo | https://en.wikipedia.org/wiki/Data_governance |
| `iso-38500-wikipedia` | EN | overview (ver nota) | https://en.wikipedia.org/wiki/ISO/IEC_38500 |

> **ISO/IEC 38500:** el estándar oficial es pago. La página de Wikipedia es la mejor fuente gratuita disponible y describe los 6 principios; **no** es un stub de un texto más completo que se haya omitido — es lo máximo accesible legalmente. Se documenta esta limitación explícitamente.

### Regulación y marcos legales (texto completo oficial)
| id | lang | alcance | url |
|---|---|---|---|
| `gdpr-eurlex` | EN | RGPD completo, Artículos 1–99 (sin recitales) | https://eur-lex.europa.eu/eli/reg/2016/679/oj |
| `gdpr-eurlex-es` | ES | RGPD, artículos clave en español | https://eur-lex.europa.eu/eli/reg/2016/679/oj/spa |
| `dga-eurlex` | EN | Data Governance Act completo, Artículos 1–38 | https://eur-lex.europa.eu/eli/reg/2022/868/oj |
| `eu-commission-dga-practical-guide` | EN | Guía práctica oficial UE de la DGA (2024) | https://ec.europa.eu/newsroom/dae/redirection/document/108504 |
| `worldbank-dg-legal-frameworks` | EN | Banco Mundial: mapeo global de marcos legales de DG | https://documents.worldbank.org/.../mapping-data-governance-legal-frameworks-around-the-world |

### Frameworks y estándares
| id | lang | alcance | url |
|---|---|---|---|
| `nist-csf-2` | EN | NIST CSF 2.0 — las 6 funciones completas (Govern/Identify/Protect/Detect/Respond/Recover) con sus categorías | https://csf.tools/reference/nist-cybersecurity-framework/v2-0/ |
| `dgi-framework` | EN | DGI Data Governance Framework (10 componentes) | https://datagovernance.com/the-dgi-data-governance-framework/ |
| `dgi-components` | EN | DGI — los 4 pilares (WHY/WHAT/WHO/HOW) | https://datagovernance.com/data-governance-framework-components/ |

### Académicas (open access)
| id | lang | nota | url |
|---|---|---|---|
| `koblenz-2024-dg-ontology` | EN | Ontología de sub-conceptos de DG (CEUR-WS, open access) | https://ceur-ws.org/Vol-3737/paper12.pdf |
| `arxiv-2311-board-governance` | EN | DG dirigida a decisiones de directorio (arXiv, open access) | https://arxiv.org/abs/2311.17578 |
| `von-solms-2016-cyber-governance` | EN | **Resumen parafraseado, no texto literal** — licencia del journal no confirmada como abierta | https://www.businessperspectives.org/.../item_id=8262 |

### Guías de implementación (práctica)
| id | lang | url |
|---|---|---|
| `atlan-dg-framework` | EN | https://atlan.com/data-governance-framework/ |
| `airbyte-dg-framework` | EN | https://airbyte.com/data-engineering-resources/data-governance-framework |
| `coalesce-dg-implementation` | EN | https://coalesce.io/data-insights/5-step-data-governance-framework/ |
| `hex-dg-framework` | EN | https://hex.tech/blog/data-governance-framework/ |

### Calidad de datos y metadata
| id | lang | url |
|---|---|---|
| `dqops-metadata-management` | EN | https://dqops.com/metadata-management-framework-definition-and-implementation/ |
| `estuary-dg-blog` | EN | https://estuary.dev/blog/data-governance/ |
| `harvard-metadata-guide` | EN | https://datamanagement.hms.harvard.edu/collect-analyze/documentation-metadata/readme-files |
| `ids-dga-reflection` | EN | https://internationaldataspaces.org/idsa-position-paper-explores-data-governance-act-and-data-intermediaries/ |

### Regulación argentina — banco / fintech (texto oficial completo, ES)
| id | lang | qué cubre | url |
|---|---|---|---|
| `ar-ley-25326-proteccion-datos` | ES | Ley 25.326 de Protección de Datos Personales (texto actualizado) | https://servicios.infoleg.gob.ar/infolegInternet/anexos/60000-64999/64790/texact.htm |
| `ar-decreto-1558-2001-datos` | ES | Decreto 1558/2001 reglamentario (medidas de seguridad) | https://servicios.infoleg.gob.ar/infolegInternet/anexos/70000-74999/70368/norma.htm |
| `ar-ley-25246-lavado-activos` | ES | Ley 25.246 — encubrimiento y lavado de activos; crea la UIF | https://servicios.infoleg.gob.ar/infolegInternet/anexos/60000-64999/62977/texact.htm |
| `ar-uif-res-200-2024` | ES | Resolución UIF 200/2024 — enfoque basado en riesgo (sector financiero/PSP) | https://www.boletinoficial.gob.ar/detalleAviso/primera/318446/20241219 |
| `ar-bcra-riesgos-tecnologia-seguridad` | ES | BCRA — T.O. Riesgos de Tecnología y Seguridad de la Información (**incorpora la Com. "A" 7724**: gobierno de TI, inventario y clasificación de activos de información, data ownership, calidad y ciclo de vida del dato) | https://www.bcra.gob.ar/archivos/Pdfs/Texord/t-rmgcti.pdf |
| `ar-bcra-riesgos-servicios-financieros-digitales` | ES | BCRA — T.O. Riesgos de Tecnología y Seguridad asociados a los Servicios Financieros Digitales (autenticación, canales digitales de cliente) | https://www.bcra.gob.ar/archivos/Pdfs/Texord/t-rmrtsd.pdf |
| `ar-bcra-to-psp` | ES | BCRA — T.O. Proveedores de Servicios de Pago (PSP, cuentas de pago/CVU) | https://www.bcra.gob.ar/archivos/Pdfs/Texord/t-snp-psp.pdf |

---

## Fuentes `reference` (5) — NO vectorizadas, solo citables por link

| id | razón de exclusión | url |
|---|---|---|
| `dama-dmbok` | **Libro pago.** No redistribuible. Ingestable localmente por el usuario vía `rag-dg extend` con su propia copia. | https://dama.org/learning-resources/dama-data-management-body-of-knowledge-dmbok/ |
| `dataworld-dg-framework` | **Bloqueada técnicamente.** Página renderizada por JavaScript; el fetch automatizado solo obtuvo navegación, sin cuerpo del artículo. | https://data.world/blog/how-to-create-a-data-governance-framework/ |
| `dod-cmmc-model-overview` | **Bloqueada técnicamente.** El servidor `.mil` rechaza el acceso automatizado (HTTP 403). | https://dodcio.defense.gov/Portals/0/Documents/CMMC/ModelOverview_V2.0_FINAL2_20211202_508.pdf |
| `gafi-40-recomendaciones` | **Demasiado extenso + contexto, no vinculante en AR.** Estándar internacional AML que ya está implementado por Ley 25.246 + Res. UIF 200/2024; el doc completo es orientado a evaluadores. | https://www.fatf-gafi.org/content/dam/fatf-gafi/translations/Recommendations/FATF-40-Rec-2012-Spanish.pdf |
| `ar-ley-27440-financiamiento-productivo` | **Off-topic para DG.** Mayormente reforma de mercado de capitales (CNV/crowdfunding); diluiría el retrieval con texto no relacionado. | https://servicios.infoleg.gob.ar/infolegInternet/verNorma.do?id=310084 |

---

## Cobertura por arista de Data Governance

| Arista | Cubierta por |
|---|---|
| Definición / fundamentos | Wikipedia DG, DGI |
| Gobierno corporativo de TI | ISO/IEC 38500, NIST CSF 2.0 |
| Privacidad / protección de datos | GDPR (EN/ES) |
| Compartición y mercados de datos | EU Data Governance Act + guía práctica UE, IDS |
| Marco legal comparado global | Banco Mundial |
| Frameworks operativos | DGI (componentes y framework), Atlan, Airbyte, Coalesce, Hex |
| Calidad de datos y metadata | dqops, Estuary, Harvard, Wikipedia DG (sección metadata) |
| Gobernanza a nivel directorio | arXiv 2311.17578, Von Solms 2016 |
| Ciberseguridad como parte de DG | NIST CSF 2.0, Von Solms 2016, BCRA T.O. Tecnología/Seguridad |
| **Protección de datos AR** | Ley 25.326 + Decreto 1558/2001 |
| **AML/CFT (banco/fintech AR)** | Ley 25.246, Res. UIF 200/2024 |
| **Riesgo tecnológico financiero AR** | BCRA T.O. Tecnología y Seguridad (Com. "A" 7724: inventario/clasificación de activos, data ownership, calidad, ciclo de vida) + T.O. Servicios Financieros Digitales |
| **Sistema de pagos / fintech AR** | BCRA T.O. Proveedores de Servicios de Pago (PSP/CVU) |

---

## Historial

- **v1.0 (sesión inicial):** 8 fuentes / 9 chunks (Wikipedia DG, ISO 38500, GDPR EN/ES resumen, DGA resumen, NIST CSF solo Govern, DGI x2).
- **v1.1 (2026-06-29):** ampliación a 21 fuentes / 189 chunks. GDPR y DGA pasaron de resumen a texto completo; NIST de solo-Govern a las 6 funciones; +13 fuentes nuevas (institucionales, académicas, guías de implementación, calidad/metadata). Migración del contenido de strings hardcodeadas en `seed_sources.py` a archivos reales en `docs/sources/raw/core/`. Golden set ampliado de 14 a 27 preguntas.
- **v1.2 (2026-06-29):** arista regulatoria argentina (banco/fintech): +6 fuentes `core` ES (Ley 25.326 + Decreto 1558/2001, Ley 25.246, Res. UIF 200/2024, BCRA T.O. Tecnología/Seguridad y T.O. PSP) → 27 fuentes / 305 chunks. Golden set a 33 preguntas. **Cambio del modelo de embeddings** de `all-MiniLM-L6-v2` (English-centric) a `paraphrase-multilingual-MiniLM-L12-v2`: el corpus ES grande hacía que el modelo viejo dejara filtrar preguntas ES fuera de dominio por el gate; el multilingüe lo resuelve (out-of-domain ES 0.55→0.27). Gate re-tuneado 0.42→0.45.
- **v1.3 (2026-06-29):** corrección de la fuente BCRA de la Com. "A" 7724. La v1.2 había ingestado por error el T.O. de *Servicios Financieros Digitales* (`t-rmrtsd`, autenticación/canales) en vez del T.O. general de Tecnología y Seguridad (`t-rmgcti`) que es el que incorpora la Com. 7724 con los conceptos de DG (inventario y clasificación de activos, data ownership, calidad y ciclo de vida del dato). Se agregó `t-rmgcti` (texto correcto) y se mantuvo `t-rmrtsd` reetiquetado. → 28 fuentes / 349 chunks, golden set a 35 preguntas.
