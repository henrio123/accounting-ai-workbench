from datetime import date

import pytest
from pydantic import ValidationError

from accounting_ai_workbench.schemas import (
    ExtractedInvoice,
    InvoiceLineItem,
    PolicySnippet,
    ReviewFinding,
    ReviewResult,
)


def test_extracted_invoice_defaults_are_empty() -> None:
    inv = ExtractedInvoice()
    assert inv.vendor_name is None
    assert inv.line_items == []


def test_extracted_invoice_round_trip() -> None:
    inv = ExtractedInvoice(
        vendor_name="Demo Office Supplies OU",
        invoice_number="DEMO-2026-0001",
        invoice_date=date(2026, 4, 15),
        currency="EUR",
        total=38.40,
        line_items=[
            InvoiceLineItem(
                description="Synthetic A4 paper",
                quantity=5,
                unit_price=4.0,
                line_total=20.0,
            )
        ],
    )
    dumped = inv.model_dump(mode="json")
    again = ExtractedInvoice.model_validate(dumped)
    assert again == inv


def test_review_result_rejects_unknown_decision() -> None:
    with pytest.raises(ValidationError):
        ReviewResult(
            invoice=ExtractedInvoice(),
            findings=[],
            policy_snippets=[],
            decision="unknown",  # type: ignore[arg-type]
            input_sha256="0" * 64,
        )


def test_policy_snippet_and_finding_basic() -> None:
    snippet = PolicySnippet(source="03_review_rules.md#Currency rules", score=0.5, text="...")
    finding = ReviewFinding(rule_id="R011_currency_unsupported", severity="block", message="x")
    assert snippet.score == 0.5
    assert finding.severity == "block"
