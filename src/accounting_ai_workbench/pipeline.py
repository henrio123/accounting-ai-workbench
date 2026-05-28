"""End-to-end review pipeline: extract, retrieve, evaluate, audit."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Optional

from .audit import append_audit, hash_input
from .extraction import extract_invoice
from .llm import LLMProvider, MockLLMProvider
from .retrieval import PolicyRetriever
from .rules import decide, evaluate
from .schemas import PolicySnippet, ReviewResult

DEFAULT_POLICY_DIR = Path(__file__).resolve().parents[2] / "examples" / "policies"


def review_invoice(
    text: str,
    *,
    provider: Optional[LLMProvider] = None,
    policy_dir: Path | str | None = None,
    audit_log_path: Path | str | None = None,
    today: date | None = None,
) -> ReviewResult:
    """Run the full review pipeline on synthetic invoice text."""

    provider = provider or MockLLMProvider()
    invoice = extract_invoice(text, provider=provider)
    findings = evaluate(invoice, today=today)
    decision = decide(findings)

    retriever_dir = Path(policy_dir) if policy_dir else DEFAULT_POLICY_DIR
    retriever = PolicyRetriever(retriever_dir)
    query_parts = [f.message for f in findings]
    if invoice.category:
        query_parts.append(invoice.category)
    query = " ".join(query_parts) or "invoice review"
    snippets: list[PolicySnippet] = retriever.search(query, top_k=3)

    digest = hash_input(text)
    result = ReviewResult(
        invoice=invoice,
        findings=findings,
        policy_snippets=snippets,
        decision=decision,  # type: ignore[arg-type]
        input_sha256=digest,
    )

    if audit_log_path is not None:
        append_audit(
            audit_log_path,
            input_sha256=digest,
            decision=decision,
            finding_count=len(findings),
            rule_ids=[f.rule_id for f in findings],
        )

    return result
