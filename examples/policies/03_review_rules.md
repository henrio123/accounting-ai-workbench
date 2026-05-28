> **Demo policy for public reference implementation. Not accounting, tax, legal, EMTA, or compliance advice. Synthetic example only.**

# Demo review rules

These rules are demo rules implemented in `rules.py`. They exist to exercise
the workflow against synthetic invoices. They are not official accounting,
tax, legal, EMTA, or compliance rules.

## Required field rules

- R001_required_vendor: blocks if vendor name is missing
- R002_required_invoice_number: blocks if invoice number is missing
- R003_required_invoice_date: blocks if invoice date is missing or unparseable
- R004_required_total: blocks if total amount is missing

## Currency rules

- R010_currency_missing: warns if no currency is declared
- R011_currency_unsupported: blocks if currency is outside the demo allowlist
  (currently EUR and USD)

## Date rules

- R020_invoice_too_old: warns if the invoice date is older than 180 days from
  the reference date. The threshold is a demo value.

## Arithmetic rules

- R030_totals_mismatch: warns if subtotal plus VAT amount does not equal total
  within one cent.

## Decision mapping

- Any block finding maps to decision `reject`.
- Otherwise any warn finding maps to decision `review`.
- No findings maps to decision `approve`.
