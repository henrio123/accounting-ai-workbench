"""LLM provider interface and the MockLLMProvider test double."""

from __future__ import annotations

import re
from typing import Protocol


class LLMProvider(Protocol):
    """Minimal LLM provider interface for the workbench.

    V1 ships only MockLLMProvider. Real providers are intentionally not
    implemented to keep the scaffold free of external runtime calls.
    """

    def extract_labels(self, text: str) -> dict[str, str]:
        ...


class MockLLMProvider:
    """MockLLMProvider is a deterministic test double for local development. It is not an AI model.

    It parses simple ``Label: value`` lines from synthetic invoice text using
    regex and string matching. Output is fully deterministic given the input.
    """

    # Map of canonical field names to label aliases used in synthetic inputs.
    _LABEL_ALIASES: dict[str, tuple[str, ...]] = {
        "vendor_name": ("vendor", "supplier", "from"),
        "vendor_registry_code": ("registry code", "registry", "reg code"),
        "vendor_vat_id": ("vat id", "vat number", "vat"),
        "invoice_number": ("invoice number", "invoice no", "invoice #"),
        "invoice_date": ("invoice date", "date"),
        "due_date": ("due date", "payment due"),
        "currency": ("currency",),
        "subtotal": ("subtotal", "net"),
        "vat_amount": ("vat amount", "vat total"),
        "total": ("total", "amount due", "grand total"),
        "category": ("category",),
    }

    def extract_labels(self, text: str) -> dict[str, str]:
        """Return a dict of canonical field name to raw string value.

        Lines that do not match a known ``Label: value`` pattern are ignored.
        Only the first occurrence of each canonical field is kept.
        """

        results: dict[str, str] = {}
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line or ":" not in line:
                continue
            label_part, _, value_part = line.partition(":")
            label_norm = label_part.strip().lower()
            value = value_part.strip()
            if not value:
                continue
            for canonical, aliases in self._LABEL_ALIASES.items():
                if canonical in results:
                    continue
                if label_norm in aliases:
                    results[canonical] = value
                    break
        return results

    @staticmethod
    def parse_line_items(text: str) -> list[dict[str, str]]:
        """Parse ``- desc | qty | unit_price | line_total`` lines if present."""

        items: list[dict[str, str]] = []
        pattern = re.compile(
            r"^\s*-\s*(?P<desc>[^|]+?)\s*\|\s*(?P<qty>[^|]+?)\s*\|\s*"
            r"(?P<unit>[^|]+?)\s*\|\s*(?P<total>[^|]+?)\s*$"
        )
        for line in text.splitlines():
            match = pattern.match(line)
            if not match:
                continue
            items.append(
                {
                    "description": match.group("desc"),
                    "quantity": match.group("qty"),
                    "unit_price": match.group("unit"),
                    "line_total": match.group("total"),
                }
            )
        return items


def get_provider(name: str = "mock") -> LLMProvider:
    """Factory returning a provider by name. V1 only supports ``mock``."""

    if name == "mock":
        return MockLLMProvider()
    raise ValueError(
        f"Unsupported provider {name!r}. V1 only supports the deterministic "
        "test double 'mock'. Live providers are not implemented."
    )
