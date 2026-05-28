import json
from datetime import date
from pathlib import Path

from accounting_ai_workbench.audit import hash_input
from accounting_ai_workbench.pipeline import review_invoice

ROOT = Path(__file__).resolve().parents[1]
POLICY_DIR = ROOT / "examples" / "policies"
INVOICES = ROOT / "examples" / "invoices"


def test_pipeline_simple_invoice_approves() -> None:
    text = (INVOICES / "01_simple_invoice.txt").read_text(encoding="utf-8")
    result = review_invoice(text, policy_dir=POLICY_DIR, today=date(2026, 5, 1))
    assert result.decision == "approve"
    assert result.input_sha256 == hash_input(text)
    assert result.findings == []
    assert result.invoice.vendor_name == "Demo Office Supplies OU"


def test_pipeline_unsupported_currency_rejects() -> None:
    text = (INVOICES / "04_unsupported_currency.txt").read_text(encoding="utf-8")
    result = review_invoice(text, policy_dir=POLICY_DIR, today=date(2026, 5, 1))
    assert result.decision == "reject"
    rule_ids = {f.rule_id for f in result.findings}
    assert "R011_currency_unsupported" in rule_ids


def test_pipeline_audit_log_does_not_contain_raw_text(tmp_path: Path) -> None:
    text = (INVOICES / "01_simple_invoice.txt").read_text(encoding="utf-8")
    log_path = tmp_path / "audit.log.jsonl"
    result = review_invoice(
        text,
        policy_dir=POLICY_DIR,
        audit_log_path=log_path,
        today=date(2026, 5, 1),
    )
    log_text = log_path.read_text(encoding="utf-8")
    assert "Demo Office Supplies" not in log_text
    assert "DEMO-2026-0001" not in log_text
    line = log_text.strip().splitlines()[-1]
    record = json.loads(line)
    assert record["input_sha256"] == result.input_sha256
    assert record["decision"] == result.decision
    assert "raw_text" not in record


def test_pipeline_old_invoice_review(tmp_path: Path) -> None:
    text = (INVOICES / "03_old_invoice.txt").read_text(encoding="utf-8")
    result = review_invoice(text, policy_dir=POLICY_DIR, today=date(2026, 5, 1))
    assert result.decision == "review"
    rule_ids = {f.rule_id for f in result.findings}
    assert "R020_invoice_too_old" in rule_ids
