from rag_dg.citations import passes_gate


def test_gate_blocks_low_scores():
    assert passes_gate([0.20, 0.10], threshold=0.35) is False


def test_gate_allows_when_any_above():
    assert passes_gate([0.20, 0.42], threshold=0.35) is True


def test_gate_blocks_empty():
    assert passes_gate([], threshold=0.35) is False
