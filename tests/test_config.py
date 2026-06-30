from rag_dg.config import DGConfig, get_config


def test_defaults():
    c = DGConfig(_env_file=None)
    assert c.embedding_model == "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    assert c.embedding_dim == 384
    assert c.chroma_collection_core == "dg_core"
    assert c.chroma_collection_user == "user_local"
    assert c.min_relevance == 0.45


def test_has_anthropic_rejects_placeholder():
    assert DGConfig(_env_file=None, anthropic_api_key="").has_anthropic() is False
    assert DGConfig(_env_file=None, anthropic_api_key="your-key-here").has_anthropic() is False
    assert DGConfig(_env_file=None, anthropic_api_key="sk-ant-api03-real").has_anthropic() is True


def test_singleton():
    assert get_config() is get_config()
