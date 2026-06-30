from __future__ import annotations
import re


def passes_gate(scores: list[float], threshold: float) -> bool:
    return any(s >= threshold for s in scores) if scores else False


def build_context(chunks) -> tuple[str, dict[int, str]]:
    parts, mapping = [], {}
    for i, c in enumerate(chunks, 1):
        mapping[i] = c.source
        parts.append(f"[{i}] ({c.source})\n{c.text}")
    return "\n\n---\n\n".join(parts), mapping


def extract_used_sources(answer: str, mapping: dict[int, str]) -> list[dict]:
    used = []
    seen = set()
    for m in re.findall(r"\[(\d+)\]", answer):
        n = int(m)
        if n in mapping and n not in seen:
            seen.add(n)
            used.append({"marker": n, "source": mapping[n]})
    return used
