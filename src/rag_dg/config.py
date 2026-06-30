from functools import lru_cache
from pathlib import Path
import os
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_data_dir() -> str:
    base = os.environ.get("RAG_DG_DATA_DIR")
    if base:
        return base
    return str(Path.home() / ".rag-dg")


class DGConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", env_file=".env", extra="ignore")

    # LLM (flexible)
    anthropic_api_key: str = ""
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    llm_provider: str = "ollama"  # claude | ollama | huggingface

    # Embeddings (PINNED — do not change without rebuilding the KB)
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_dim: int = 384
    embed_device: str = "cpu"

    # Storage
    data_dir: str = ""
    chroma_collection_core: str = "dg_core"
    chroma_collection_user: str = "user_local"

    # Retrieval
    final_k: int = 5
    candidates: int = 50
    # Similarity gate threshold. Tuned for the multilingual embedding model on the
    # bilingual KB: out-of-domain questions (EN and ES) score <=0.27 against in-domain
    # text, while in-domain questions clear >=0.53. 0.45 sits in that gap with margin
    # on both sides. (The earlier English-centric MiniLM let ES out-of-domain leak at
    # ~0.55 once the Spanish corpus grew; the multilingual model fixed that at the root.)
    min_relevance: float = 0.45

    def resolved_data_dir(self) -> Path:
        d = Path(self.data_dir) if self.data_dir else Path(_default_data_dir())
        return d

    def chroma_path(self) -> Path:
        return self.resolved_data_dir() / "chroma.db"

    def ensure_dirs(self) -> None:
        self.chroma_path().mkdir(parents=True, exist_ok=True)

    def has_anthropic(self) -> bool:
        k = self.anthropic_api_key.strip()
        return k.startswith("sk-ant-") and "your" not in k.lower()


@lru_cache(maxsize=1)
def get_config() -> DGConfig:
    return DGConfig()
