"""Deterministic demo review rules.

These are demo review rules for a public reference implementation.
They are NOT official accounting, tax, legal, EMTA, or compliance rules.
"""

from __future__ import annotations

from datetime import date, timedelta

from .schemas import ExtractedInvoice, ReviewFinding

# Demo-only allowlist of currency codes accepted by the synthetic workflow.
SUPPORTED_CURRENCIES: frozenset[str] = frozenset({"EUR", "USD"})

# Demo-only horizon for "old invoice" warning, in days.
OLD_INVOICE_THRESHOLD_DAYS = 180


def _required_fields_rule(invoice: ExtractedInvoice) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    if not invoice.vendor_name:
        findings.append(
            ReviewFinding(
                rule_id="R001_required_vendor",
                severity="block",
                message="Vendor name is missing. Demo rule requires a vendor name.",
            )
        )
    if not invoice.invoice_number:
        findings.append(
            ReviewFinding(
                rule_id="R002_required_invoice_number",
                severity="block",
                message="Invoice number is missing. Demo rule requires an invoice number.",
            )
        )
    if invoice.invoice_date is None:
        findings.append(
            ReviewFinding(
                rule_id="R003_required_invoice_date",
                severity="block",
                message="Invoice date is missing or unparseable. Demo rule requires a valid invoice date.",
            )
        )
    if invoice.total is None:
        findings.append(
            ReviewFinding(
                rule_id="R004_required_total",
                severity="block",
                message="Total amount is missing. Demo rule requires a total.",
            )
        )
    return findings


def _currency_rule(invoice: ExtractedInvoice) -> list[ReviewFinding]:
    if invoice.currency is None:
        return [
            ReviewFinding(
                rule_id="R010_currency_missing",
                severity="warn",
                message="Currency is missing. Demo workflow assumes a currency is declared.",
            )
        ]
    if invoice.currency not in SUPPORTED_CURRENCIES:
        return [
            ReviewFinding(
                rule_id="R011_currency_unsupported",
                severity="block",
                message=(
                    f"Currency {invoice.currency!r} is not in the demo allowlist "
                    f"{sorted(SUPPORTED_CURRENCIES)}."
                ),
            )
        ]
    return []


def _old_invoice_rule(
    invoice: ExtractedInvoice, today: date | None = None
) -> list[ReviewFinding]:
    if invoice.invoice_date is None:
        return []
    reference = today or date.today()
    if reference - invoice.invoice_date > timedelta(days=OLD_INVOICE_THRESHOLD_DAYS):
        return [
            ReviewFinding(
                rule_id="R020_invoice_too_old",
                severity="warn",
                message=(
                    f"Invoice date {invoice.invoice_date.isoformat()} is older than "
                    f"{OLD_INVOICE_THRESHOLD_DAYS} days. Demo rule flags for review."
                ),
            )
        ]
    return []


def _totals_sanity_rule(invoice: ExtractedInvoice) -> list[ReviewFinding]:
    if invoice.subtotal is None or invoice.vat_amount is None or invoice.total is None:
        return []
    expected = round(invoice.subtotal + invoice.vat_amount, 2)
    actual = round(invoice.total, 2)
    if abs(expected - actual) > 0.01:
        return [
            ReviewFinding(
                rule_id="R030_totals_mismatch",
                severity="warn",
                message=(
                    f"Subtotal + VAT ({expected}) does not match total ({actual}). "
                    "Demo arithmetic check."
                ),
            )
        ]
    return []


def evaluate(
    invoice: ExtractedInvoice, today: date | None = None
) -> list[ReviewFinding]:
    """Run all demo review rules and return findings."""

    findings: list[ReviewFinding] = []
    findings.extend(_required_fields_rule(invoice))
    findings.extend(_currency_rule(invoice))
    findings.extend(_old_invoice_rule(invoice, today=today))
    findings.extend(_totals_sanity_rule(invoice))
    return findings


def decide(findings: list[ReviewFinding]) -> str:
    """Map findings to a coarse decision label."""

    if any(f.severity == "block" for f in findings):
        return "reject"
    if any(f.severity == "warn" for f in findings):
        return "review"
    return "approve"
