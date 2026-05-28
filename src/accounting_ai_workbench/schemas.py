"""Pydantic v2 schemas for invoice extraction and review results."""

from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class InvoiceLineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str
    quantity: float = 1.0
    unit_price: float
    line_total: float


class ExtractedInvoice(BaseModel):
    """Structured invoice fields produced by extraction.

    All fields are optional: extraction may fail to find some labels in the
    synthetic input. Downstream rules decide what is required.
    """

    model_config = ConfigDict(extra="forbid")

    vendor_name: Optional[str] = None
    vendor_registry_code: Optional[str] = None
    vendor_vat_id: Optional[str] = None
    invoice_number: Optional[str] = None
    invoice_date: Optional[date] = None
    due_date: Optional[date] = None
    currency: Optional[str] = None
    subtotal: Optional[float] = None
    vat_amount: Optional[float] = None
    total: Optional[float] = None
    category: Optional[str] = None
    line_items: list[InvoiceLineItem] = Field(default_factory=list)


class PolicySnippet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source: str
    score: float
    text: str


Severity = Literal["ok", "warn", "block"]


class ReviewFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule_id: str
    severity: Severity
    message: str


class ReviewResult(BaseModel):
    """Final review output. Public reference, demo rules only."""

    model_config = ConfigDict(extra="forbid")

    invoice: ExtractedInvoice
    findings: list[ReviewFinding]
    policy_snippets: list[PolicySnippet]
    decision: Literal["approve", "review", "reject"]
    input_sha256: str
