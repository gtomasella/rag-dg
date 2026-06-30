from __future__ import annotations

import shutil
import tarfile
from pathlib import Path

import httpx

from rag_dg.manifest import verify_manifest

_SENTINEL = ".installed"


def is_installed(data_dir: Path) -> bool:
    """Check if a KB is installed by looking for the .installed sentinel."""
    return (Path(data_dir) / _SENTINEL).exists()


def install_from_tarball(
    tarball: Path, data_dir: Path, runtime_model: str, runtime_dim: int
) -> None:
    """
    Extract tarball, verify manifest compatibility, and mark as installed.

    Atomically stages to a temp directory first; only moves to final location
    after manifest verification passes.

    Args:
        tarball: Path to .tar.gz KB file
        data_dir: Destination directory for KB
        runtime_model: Expected embedding model (must match manifest)
        runtime_dim: Expected embedding dimension (must match manifest)

    Raises:
        ManifestMismatch: If KB model/dim doesn't match runtime config
    """
    data_dir = Path(data_dir)
    staging = data_dir.with_suffix(".staging")

    # Clean up any leftover staging directory
    if staging.exists():
        shutil.rmtree(staging)

    staging.mkdir(parents=True)

    # Extract tarball
    with tarfile.open(tarball, "r:gz") as t:
        t.extractall(staging)

    # Verify manifest BEFORE committing (will raise ManifestMismatch if mismatch)
    verify_manifest(
        staging / "embedding_manifest.json",
        runtime_model=runtime_model,
        runtime_dim=runtime_dim,
    )

    # Atomic commit: replace old with new
    if data_dir.exists():
        shutil.rmtree(data_dir)
    staging.rename(data_dir)

    # Mark as installed
    (data_dir / _SENTINEL).write_text("ok", encoding="utf-8")


def download_release_asset(url: str, dest: Path) -> Path:
    """
    Stream-download a file from a GitHub Release asset URL.

    Args:
        url: HTTPS URL to the asset
        dest: Destination file path

    Returns:
        Path to downloaded file
    """
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)

    with httpx.stream("GET", url, follow_redirects=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_bytes():
                f.write(chunk)

    return dest
