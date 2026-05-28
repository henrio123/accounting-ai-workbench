> **Demo policy for public reference implementation. Not accounting, tax, legal, EMTA, or compliance advice. Synthetic example only.**

# Required invoice fields (demo)

This demo policy lists the fields the reference workbench expects on every
synthetic invoice. These requirements are illustrative only.

## Mandatory fields

- Vendor name (e.g. Demo Office Supplies OU)
- Invoice number, a unique string per vendor
- Invoice date in ISO 8601 form (YYYY-MM-DD)
- Currency code (3 letter, uppercase)
- Total amount in the declared currency

## Optional fields

- Vendor registry code placeholder (e.g. REG00000000)
- Vendor VAT identifier placeholder (e.g. DEMO_VAT_000000000)
- Subtotal and VAT amount
- Due date
- Line items with description, quantity, unit price, line total
- Category label
