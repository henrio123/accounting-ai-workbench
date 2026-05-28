from datetime import date

from accounting_ai_workbench.rules import decide, evaluate
from accounting_ai_workbench.schemas import ExtractedInvoice


def _good_invoice() -> ExtractedInvoice:
    return ExtractedInvoice(
        vendor_name="Demo Office Supplies OU",
        invoice_number="DEMO-2026-0001",
        invoice_date=date(2026, 4, 15),
        currency="EUR",
        subtotal=32.0,
        vat_amount=6.4,
        total=38.4,
    )


def test_good_invoice_approves() -> None:
    findings = evaluate(_good_invoice(), today=date(2026, 5, 1))
    assert findings == []
    assert decide(findings) == "approve"


def test_missing_invoice_number_blocks() -> None:
    inv = _good_invoice().model_copy(update={"invoice_number": None})
    findings = evaluate(inv, today=date(2026, 5, 1))
    rule_ids = {f.rule_id for f in findings}
    assert "R002_required_invoice_number" in rule_ids
    assert decide(findings) == "reject"


def test_unsupported_currency_blocks() -> None:
    inv = _good_invoice().model_copy(update={"currency": "ZZZ"})
    findings = evaluate(inv, today=date(2026, 5, 1))
    rule_ids = {f.rule_id for f in findings}
    assert "R011_currency_unsupported" in rule_ids
    assert decide(findings) == "reject"


def test_old_invoice_warns_to_review() -> None:
    inv = _good_invoice().model_copy(update={"invoice_date": date(2024, 1, 1)})
    findings = evaluate(inv, today=date(2026, 5, 1))
    rule_ids = {f.rule_id for f in findings}
    assert "R020_invoice_too_old" in rule_ids
    assert decide(findings) == "review"


def test_totals_mismatch_warns() -> None:
    inv = _good_invoice().model_copy(update={"vat_amount": 10.0})
    findings = evaluate(inv, today=date(2026, 5, 1))
    rule_ids = {f.rule_id for f in findings}
    assert "R030_totals_mismatch" in rule_ids
    assert decide(findings) == "review"


def test_missing_currency_warns() -> None:
    inv = _good_invoice().model_copy(update={"currency": None})
    findings = evaluate(inv, today=date(2026, 5, 1))
    rule_ids = {f.rule_id for f in findings}
    assert "R010_currency_missing" in rule_ids
    assert decide(findings) == "review"
