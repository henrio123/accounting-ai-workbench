from pathlib import Path

from accounting_ai_workbench.retrieval import PolicyRetriever

POLICY_DIR = Path(__file__).resolve().parents[1] / "examples" / "policies"


def test_retriever_loads_policies() -> None:
    retriever = PolicyRetriever(POLICY_DIR)
    snippets = retriever.search("currency allowlist EUR USD", top_k=3)
    assert snippets, "expected at least one snippet match for currency query"
    assert any("currency" in s.text.lower() for s in snippets)


def test_retriever_returns_empty_on_unknown_terms() -> None:
    retriever = PolicyRetriever(POLICY_DIR)
    snippets = retriever.search("zzzzz qqqqq wwwww", top_k=3)
    assert snippets == []


def test_retriever_handles_missing_directory(tmp_path: Path) -> None:
    retriever = PolicyRetriever(tmp_path / "does_not_exist")
    assert retriever.search("anything") == []
