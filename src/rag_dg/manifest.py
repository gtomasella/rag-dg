from __future__ import annotations
import json
from dataclasses import dataclass, asdict
from pathlib import Path


class ManifestMismatch(RuntimeError):
    """Raised when the runtime embedding model does not match the KB manifest."""


@dataclass(frozen=True)
class EmbeddingManifest:
    model: str
    dim: int
    distance: str
    db_version: str

    def save(self, path: Path) -> None:
        Path(path).write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "EmbeddingManifest":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**{k: data[k] for k in ("model", "dim", "distance", "db_version")})


def verify_manifest(path: Path, runtime_model: str, runtime_dim: int) -> EmbeddingManifest:
    m = EmbeddingManifest.load(path)
    if m.model != runtime_model:
        raise ManifestMismatch(
            f"KB built with embedding model '{m.model}' but runtime uses "
            f"'{runtime_model}'. Vectors are incompatible. Rebuild KB or fix config."
        )
    if m.dim != runtime_dim:
        raise ManifestMismatch(f"KB dim {m.dim} != runtime dim {runtime_dim}.")
    return m
