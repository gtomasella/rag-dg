# Branch model

## `dev` (default) — training/build
Full pipeline: scrapers, `scripts/build_kb.py`, raw sources (gitignored), all tests.
Build the KB here: `make rebuild-product-db`.

## `product` — distribution
Slim runtime only (query path, gate, citations, CLI). No pipeline, no raw sources.
Ships tiny; the knowledge base is downloaded on first `rag-dg init` from a
**GitHub Release** asset (`dg-knowledge-base-<version>.tar.gz` + `embedding_manifest.json`),
verified against the runtime embedding model, then cached locally.

Produce it with `make build-product` — never hand-edit `product`.

## Why not ship the DB in the wheel?
PyPI wheels cap near 100MB and the Chroma DB + model weights exceed that.
GitHub Release assets have no such limit and let the KB be versioned independently.
