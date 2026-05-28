"""Convert label dicts from the provider into a typed ExtractedInvoice."""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from .llm import LLMProvider, MockLLMProvider
from .schemas import ExtractedInvoice, InvoiceLineItem


def _to_float(value: Optional[str]) -> Optional[float]:
    if value is None:
        return None
    cleaned = value.strip().replace(",", ".")
    cleaned = "".join(c for c in cleaned if c.isdigit() or c in ".-")
    if not cleaned or cleaned in {".", "-", "-."}:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _to_date(value: Optional[str]) -> Optional[date]:
    if value is None:
        return None
    raw = value.strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def extract_invoice(text: str, provider: LLMProvider | None = None) -> ExtractedInvoice:
    """Run the (mock) extractor and coerce values into typed fields."""

    if provider is None:
        provider = MockLLMProvider()
    labels = provider.extract_labels(text)

    raw_items = (
        MockLLMProvider.parse_line_items(text)
        if isinstance(provider, MockLLMProvider)
        else []
    )
    line_items: list[InvoiceLineItem] = []
    for item in raw_items:
        qty = _to_float(item.get("quantity")) or 1.0
        unit = _to_float(item.get("unit_price"))
        total = _to_float(item.get("line_total"))
        if unit is None or total is None:
            continue
        line_items.append(
            InvoiceLineItem(
                description=item["description"].strip(),
                quantity=qty,
                unit_price=unit,
                line_total=total,
            )
        )

    currency = labels.get("currency")
    if currency:
        currency = currency.upper()

    return ExtractedInvoice(
        vendor_name=labels.get("vendor_name"),
        vendor_registry_code=labels.get("vendor_registry_code"),
        vendor_vat_id=labels.get("vendor_vat_id"),
        invoice_number=labels.get("invoice_number"),
        invoice_date=_to_date(labels.get("invoice_date")),
        due_date=_to_date(labels.get("due_date")),
        currency=currency,
        subtotal=_to_float(labels.get("subtotal")),
        vat_amount=_to_float(labels.get("vat_amount")),
        total=_to_float(labels.get("total")),
        category=labels.get("category"),
        line_items=line_items,
    )
