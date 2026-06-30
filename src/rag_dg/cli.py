from __future__ import annotations
import sys

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(name="rag-dg",
                  help="Bilingual Data Governance RAG agent with citations",
                  no_args_is_help=True)
console = Console(force_terminal=True)


def _prompt_choice(prompt: str, max_n: int) -> int:
    """Ask user to pick a numbered option. Returns 0-based index."""
    while True:
        raw = input(f"\n{prompt} [1-{max_n}]: ").strip()
        if raw.isdigit() and 1 <= int(raw) <= max_n:
            return int(raw) - 1
        console.print(f"  [red]Enter a number between 1 and {max_n}[/red]")


def _build_service():
    """Wire config → store → retriever → service. Imported lazily to keep CLI fast."""
    from rag_dg.config import get_config
    from rag_dg.knowledge.embeddings import get_embedding_client
    from rag_dg.storage.vector_store import ChromaStore
    from rag_dg.retrieval.retriever import HybridRetriever
    from rag_dg.llm.provider import simple_chat
    from rag_dg.service import RAGService

    cfg = get_config()
    cfg.ensure_dirs()
    embedder = get_embedding_client()
    store = ChromaStore(path=str(cfg.chroma_path()), dim=cfg.embedding_dim)
    retriever = HybridRetriever(store=store, embedder=embedder,
                                candidates=cfg.candidates)

    def chat_fn(prompt, system="", **kw):
        return simple_chat(prompt, system=system, provider=cfg.llm_provider,
                           model=(cfg.ollama_model if cfg.llm_provider == "ollama" else None),
                           api_key=cfg.anthropic_api_key, ollama_host=cfg.ollama_host)

    return RAGService(retriever=retriever, chat_fn=chat_fn,
                      min_relevance=cfg.min_relevance, final_k=cfg.final_k)


@app.command()
def setup():
    """Discover available LLM providers and configure rag-dg interactively."""
    from pathlib import Path
    from rag_dg.llm.discovery import discover, LLMOption

    console.print("\n[bold]rag-dg setup[/bold] — LLM provider discovery\n")
    console.print("Scanning for available LLM providers...\n")

    result = discover()

    # --- Report what was found ---
    tbl = Table(title="Environment check", show_header=False, pad_edge=False)
    tbl.add_column(style="bold")
    tbl.add_column()
    tbl.add_row("Ollama (local)",
                "[green]found[/green]" if result.ollama_local else "[dim]not found[/dim]")
    tbl.add_row("Docker",
                "[green]running[/green]" if result.docker_running
                else ("[yellow]installed but stopped[/yellow]" if result.docker_available
                      else "[dim]not found[/dim]"))
    if result.docker_ollama_containers:
        names = ", ".join(c["name"] for c in result.docker_ollama_containers)
        tbl.add_row("Docker Ollama", f"[green]{names}[/green]")
    tbl.add_row("Claude API key",
                "[green]set[/green]" if result.claude_api_key else "[dim]not set[/dim]")
    console.print(tbl)

    # --- Build menu ---
    options = result.options
    if not options:
        console.print("\n[red]No LLM providers found.[/red]")
        console.print("Install one of:")
        console.print("  1) Ollama        — https://ollama.com/download")
        console.print("  2) Docker+Ollama — docker run -d -p 11434:11434 ollama/ollama")
        console.print("  3) Claude API    — export ANTHROPIC_API_KEY=sk-ant-...")
        console.print("\nThen run [bold]rag-dg setup[/bold] again.")
        raise typer.Exit(1)

    console.print(f"\n[bold]Available LLM options ({len(options)}):[/bold]\n")
    for i, opt in enumerate(options, 1):
        console.print(f"  [bold cyan]{i}[/bold cyan]) {opt.label}")

    choice_idx = _prompt_choice("Select provider", len(options))
    chosen = options[choice_idx]

    # --- Handle "no models pulled" case ---
    if not chosen.model and chosen.provider in ("ollama", "docker-ollama"):
        console.print("\n[yellow]No models pulled yet.[/yellow]")
        console.print("  1) llama3.2:3b   (2 GB, recommended)")
        console.print("  2) llama3.2:1b   (1 GB, lightweight)")
        console.print("  3) Enter custom model name")
        pull_idx = _prompt_choice("Which model to pull", 3)
        if pull_idx == 0:
            chosen.model = "llama3.2:3b"
        elif pull_idx == 1:
            chosen.model = "llama3.2:1b"
        else:
            chosen.model = input("  Model name: ").strip()
        if chosen.model:
            _pull_model(chosen)

    # --- Write .env ---
    _write_env(chosen)

    console.print(f"\n[green bold]Done![/green bold] Provider: {chosen.label}")
    console.print("  Config saved to [bold].env[/bold]")
    console.print("\n  Next steps:")
    console.print("    1) [bold]rag-dg init[/bold]   — download knowledge base (first time)")
    console.print("    2) [bold]rag-dg ask \"...\"[/bold] — ask a question")
    console.print()


def _pull_model(opt: LLMOption) -> None:
    """Pull a model via Ollama CLI or Docker exec."""
    import subprocess
    console.print(f"\n  Pulling [bold]{opt.model}[/bold]... (this may take a few minutes)")
    try:
        if opt.provider == "ollama":
            subprocess.run(["ollama", "pull", opt.model], check=True)
        elif opt.provider == "docker-ollama" and opt.container:
            subprocess.run(
                ["docker", "exec", opt.container, "ollama", "pull", opt.model],
                check=True,
            )
        console.print(f"  [green]Model {opt.model} pulled successfully.[/green]")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        console.print(f"  [red]Failed to pull model: {e}[/red]")
        console.print(f"  Pull it manually: ollama pull {opt.model}")


def _write_env(opt: LLMOption) -> None:
    """Write selected provider config to .env file."""
    from pathlib import Path
    env_path = Path(".env")
    existing: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                existing[k.strip()] = v.strip()

    if opt.provider in ("ollama", "docker-ollama"):
        existing["LLM_PROVIDER"] = "ollama"
        existing["OLLAMA_HOST"] = opt.host or "http://localhost:11434"
        existing["OLLAMA_MODEL"] = opt.model
    elif opt.provider == "claude":
        existing["LLM_PROVIDER"] = "claude"
        existing["ANTHROPIC_API_KEY"] = opt.api_key

    lines = [f"{k}={v}" for k, v in existing.items()]
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _find_local_tarball():
    """Find a built KB tarball: project ./data first, then packaged data dir."""
    from pathlib import Path
    for base in (Path("data"), Path(__file__).parent / "data"):
        hits = sorted(base.glob("dg-knowledge-base-*.tar.gz"), reverse=True)
        if hits:
            return hits[0]
    return None


@app.command()
def init(
    url: str = typer.Option("", help="GitHub Release asset URL to download the KB tarball"),
    source: str = typer.Option("", help="Path to a local KB tarball (.tar.gz)"),
    force: bool = typer.Option(False, help="Reinstall even if a KB is already installed"),
):
    """Install the knowledge base into the data dir (first-time setup).

    Resolution order: --source > --url (download) > local build in ./data.
    """
    from pathlib import Path
    from rag_dg.config import get_config
    from rag_dg.storage.distribution import (
        is_installed, install_from_tarball, download_release_asset,
    )
    from rag_dg.manifest import ManifestMismatch

    cfg = get_config()
    data_dir = cfg.resolved_data_dir()

    if is_installed(data_dir) and not force:
        console.print(f"[green]KB already installed[/green] at {data_dir}")
        console.print("  Reinstall with [bold]rag-dg init --force[/bold].")
        return

    tmp = None
    if source:
        tarball = Path(source)
        if not tarball.exists():
            console.print(f"[red]Tarball not found:[/red] {source}")
            raise typer.Exit(1)
    elif url:
        console.print(f"Downloading KB from {url} ...")
        tmp = data_dir.parent / "dg-kb-download.tar.gz"
        tarball = download_release_asset(url, tmp)
    else:
        tarball = _find_local_tarball()
        if tarball is None:
            console.print("[red]No KB source found.[/red] Provide one of:")
            console.print("  rag-dg init --source path/to/dg-knowledge-base-1.0.0.tar.gz")
            console.print("  rag-dg init --url https://github.com/<org>/rag-dg/releases/"
                          "download/v1.0.0/dg-knowledge-base-1.0.0.tar.gz")
            raise typer.Exit(1)

    console.print(f"Installing KB from [bold]{tarball.name}[/bold] ...")
    try:
        install_from_tarball(tarball, data_dir, cfg.embedding_model, cfg.embedding_dim)
    except ManifestMismatch as e:
        console.print(f"[red]Embedding mismatch:[/red] {e}")
        raise typer.Exit(1)
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()

    console.print(f"[green bold]KB installed[/green bold] at {data_dir}")
    console.print('  Try: [bold]rag-dg ask "What is data governance?"[/bold]')


@app.command()
def status():
    """Show configuration and whether the knowledge base is installed."""
    from rag_dg.config import get_config
    from rag_dg.storage.distribution import is_installed
    cfg = get_config()
    installed = is_installed(cfg.resolved_data_dir())
    console.print("[bold]rag-dg[/bold] status")
    console.print(f"  data dir: {cfg.resolved_data_dir()}")
    console.print(f"  embedding model (pinned): {cfg.embedding_model}")
    console.print(f"  LLM provider: {cfg.llm_provider}")
    console.print(f"  KB installed: {installed}")
    if installed:
        try:
            from rag_dg.storage.vector_store import ChromaStore
            store = ChromaStore(path=str(cfg.chroma_path()), dim=cfg.embedding_dim)
            docs = store.all_docs()
            sources = sorted({d["metadata"].get("source", "?") for d in docs})
            console.print(f"  KB chunks: {len(docs)}   sources: {len(sources)}")
            for s in sources:
                console.print(f"    - {s}")
        except Exception as e:
            console.print(f"  [yellow]could not read KB stats: {e}[/yellow]")


@app.command()
def ask(question: str):
    """Ask a Data Governance question (EN/ES auto-detected). Always cites sources."""
    svc = _build_service()
    res = svc.query(question)
    console.print(f"\n[bold]A:[/bold] {res['answer']}\n")
    if res["citations"]:
        console.print("[bold]Sources:[/bold]")
        for c in res["citations"]:
            console.print(f"  [{c['marker']}] {c['source']}")
    console.print()


@app.command()
def extend(path: str = typer.Option(..., help="Path to a local document (your own copy)"),
           name: str = typer.Option(..., help="Source name/URL for citations"),
           lang: str = typer.Option("en", help="en or es")):
    """Add a local source to user_local (e.g. your own DAMA-DMBOK copy).
    Uses the KB's pinned embedding model — never published."""
    from pathlib import Path
    from rag_dg.config import get_config
    from rag_dg.manifest import EmbeddingManifest
    from rag_dg.knowledge.ingestion import guard_embedding_model, normalize_and_chunk
    from rag_dg.knowledge.embeddings import get_embedding_client
    from rag_dg.storage.vector_store import ChromaStore

    cfg = get_config()
    manifest_path = cfg.chroma_path().parent / "embedding_manifest.json"
    if manifest_path.exists():
        guard_embedding_model(EmbeddingManifest.load(manifest_path).model,
                              cfg.embedding_model)
    text = Path(path).read_text(encoding="utf-8", errors="ignore")
    records = normalize_and_chunk(text, source=name, lang=lang)
    embedder = get_embedding_client()
    store = ChromaStore(path=str(cfg.chroma_path()), dim=cfg.embedding_dim)
    store.add("user_local",
              ids=[r["id"] for r in records],
              embeddings=embedder.embed_batch([r["text"] for r in records]),
              documents=[r["text"] for r in records],
              metadatas=[r["metadata"] for r in records])
    console.print(f"[green]Added {len(records)} chunks from '{name}' to user_local.[/green]")


if __name__ == "__main__":
    app()
