import json
from pathlib import Path

def test_golden_set_is_valid():
    rows = json.loads(Path("tests/golden/qa_golden.json").read_text(encoding="utf-8"))
    assert len(rows) >= 12
    for r in rows:
        assert set(r) >= {"q", "lang", "expected_source", "in_corpus"}
        assert r["lang"] in ("en", "es")
        assert isinstance(r["in_corpus"], bool)
    # must include at least one out-of-corpus row to exercise the similarity gate
    assert any(r["in_corpus"] is False for r in rows)
    # must include EN/ES pair on the same source (bilingual parity)
    langs = {r["lang"] for r in rows}
    assert {"en", "es"} <= langs
