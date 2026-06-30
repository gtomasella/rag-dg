import json
import pytest
from pathlib import Path

pytestmark = pytest.mark.live  # requires built KB + embedding model; skipped by default


@pytest.fixture(scope="module")
def service():
    from rag_dg.cli import _build_service
    return _build_service()


def test_in_corpus_questions_retrieve_expected_source(service):
    rows = json.loads(Path("tests/golden/qa_golden.json").read_text(encoding="utf-8"))
    in_corpus = [r for r in rows if r["in_corpus"]]
    hits, total = 0, len(in_corpus)
    for r in in_corpus:
        res = service.query(r["q"])
        cited = {c["source"] for c in res["citations"]} | {s["source"] for s in res["sources"]}
        if any(r["expected_source"] in c for c in cited):
            hits += 1
    assert hits / total >= 0.7, f"retrieval recall {hits}/{total} below 0.7"


def test_out_of_corpus_questions_hit_the_gate(service):
    rows = json.loads(Path("tests/golden/qa_golden.json").read_text(encoding="utf-8"))
    for r in [r for r in rows if not r["in_corpus"]]:
        res = service.query(r["q"])
        assert res["sufficient"] is False
        assert res["citations"] == []
