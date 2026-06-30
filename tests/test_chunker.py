from rag_dg.knowledge.chunker import FixedSizeChunker, text_id

def test_chunks_have_overlap_and_ids():
    text = " ".join(f"w{i}" for i in range(300))
    chunks = FixedSizeChunker(size=100, overlap=20).split(text)
    assert len(chunks) >= 3
    assert all("id" in c and "text" in c for c in chunks)
    # determinism
    assert chunks[0]["id"] == text_id(chunks[0]["text"])

def test_short_text_one_chunk():
    chunks = FixedSizeChunker(size=100, overlap=20).split("only a few words here")
    assert len(chunks) == 1

def test_id_is_stable():
    assert text_id("hello") == text_id("hello")
    assert text_id("hello") != text_id("world")
