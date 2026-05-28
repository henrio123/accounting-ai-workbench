"""Local keyword-overlap retrieval over policy markdown files.

This is intentionally simple. No embeddings, no vector store, no external
service. The goal is to demonstrate the pattern, not the state of the art.
"""

from __future__ import annotations

import re
from pathlib import Path

from .schemas import PolicySnippet

_TOKEN_RE = re.compile(r"[A-Za-z0-9_]+")
_STOPWORDS = frozenset(
    {
        "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "is",
        "are", "be", "with", "this", "that", "it", "as", "by", "at", "from",
        "must", "should", "may", "not", "if", "when",
    }
)


def _tokenize(text: str) -> set[str]:
    return {
        t.lower()
        for t in _TOKEN_RE.findall(text)
        if t.lower() not in _STOPWORDS and len(t) > 2
    }


def _split_sections(text: str) -> list[tuple[str, str]]:
    """Split a markdown doc into ``(heading, body)`` sections.

    A section spans from one heading line to the next. The first chunk before
    any heading is labeled ``intro``.
    """

    sections: list[tuple[str, str]] = []
    current_heading = "intro"
    current_lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("#"):
            body = "\n".join(current_lines).strip()
            if body:
                sections.append((current_heading, body))
            current_heading = line.lstrip("#").strip() or "section"
            current_lines = []
        else:
            current_lines.append(line)
    body = "\n".join(current_lines).strip()
    if body:
        sections.append((current_heading, body))
    return sections


class PolicyRetriever:
    """Loads markdown policies and ranks sections by keyword overlap."""

    def __init__(self, policy_dir: Path | str) -> None:
        self.policy_dir = Path(policy_dir)
        self._chunks: list[tuple[str, str, set[str]]] = []
        self._load()

    def _load(self) -> None:
        if not self.policy_dir.is_dir():
            return
        for path in sorted(self.policy_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for heading, body in _split_sections(text):
                source = f"{path.name}#{heading}"
                self._chunks.append((source, body, _tokenize(body)))

    def search(self, query: str, top_k: int = 3) -> list[PolicySnippet]:
        query_tokens = _tokenize(query)
        if not query_tokens or not self._chunks:
            return []
        scored: list[PolicySnippet] = []
        for source, body, tokens in self._chunks:
            overlap = len(query_tokens & tokens)
            if overlap == 0:
                continue
            denom = max(len(query_tokens), 1)
            score = overlap / denom
            scored.append(PolicySnippet(source=source, score=score, text=body))
        scored.sort(key=lambda s: s.score, reverse=True)
        return scored[:top_k]
