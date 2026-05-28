from datetime import date

from accounting_ai_workbench.extraction import extract_invoice
from accounting_ai_workbench.llm import MockLLMProvider


SAMPLE = """
Vendor: Demo Office Supplies OU
Invoice number: DEMO-2026-0001
Invoice date: 2026-04-15
Due date: 2026-05-15
Currency: eur
Subtotal: 32.00
VAT amount: 6.40
Total: 38.40

Line items:
- Synthetic A4 paper ream | 5 | 4.00 | 20.00
- Synthetic blue ink pens | 2 | 6.00 | 12.00
"""


def test_mock_provider_docstring_states_test_double() -> None:
    doc = (MockLLMProvider.__doc__ or "").lower()
    assert "deterministic test double" in doc
    assert "not an ai model" in doc


def test_extract_basic_fields() -> None:
    inv = extract_invoice(SAMPLE)
    assert inv.vendor_name == "Demo Office Supplies OU"
    assert inv.invoice_number == "DEMO-2026-0001"
    assert inv.invoice_date == date(2026, 4, 15)
    assert inv.due_date == date(2026, 5, 15)
    assert inv.currency == "EUR"
    assert inv.subtotal == 32.00
    assert inv.vat_amount == 6.40
    assert inv.total == 38.40


def test_extract_line_items() -> None:
    inv = extract_invoice(SAMPLE)
    assert len(inv.line_items) == 2
    assert inv.line_items[0].description == "Synthetic A4 paper ream"
    assert inv.line_items[0].quantity == 5
    assert inv.line_items[0].line_total == 20.00


def test_extract_partial_fields_returns_none_for_missing() -> None:
    text = "Vendor: Test Vendor OU\nTotal: 10.00\n"
    inv = extract_invoice(text)
    assert inv.vendor_name == "Test Vendor OU"
    assert inv.total == 10.00
    assert inv.invoice_number is None
    assert inv.invoice_date is None
    assert inv.currency is None
