"""Tiny eval harness for the demo workbench.

Each case is a JSON file under ``evals/cases``. The harness runs the review
pipeline and checks decision, presence/absence of rule IDs, and selected
invoice fields. Exit code is non-zero on any failure.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from accounting_ai_workbench.pipeline import review_invoice  # noqa: E402


def _parse_today(value: str | None) -> date | None:
    if not value:
        return None
    return date.fromisoformat(value)


def run_case(case_path: Path) -> tuple[bool, list[str]]:
    case = json.loads(case_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    input_path = ROOT / case["input_file"]
    if not input_path.is_file():
        return False, [f"missing input file: {input_path}"]
    text = input_path.read_text(encoding="utf-8")
    today = _parse_today(case.get("today"))
    result = review_invoice(
        text,
        policy_dir=ROOT / "examples" / "policies",
        today=today,
    )
    result_dict = result.model_dump(mode="json")
    expected = case.get("expected", {})

    if result_dict["decision"] != expected.get("decision"):
        errors.append(
            f"decision mismatch: expected {expected.get('decision')!r}, "
            f"got {result_dict['decision']!r}"
        )

    rule_ids = {f["rule_id"] for f in result_dict.get("findings", [])}
    for required in expected.get("must_contain_rules", []):
        if required not in rule_ids:
            errors.append(f"missing required rule_id: {required}")
    for forbidden in expected.get("must_not_contain_rules", []):
        if forbidden in rule_ids:
            errors.append(f"unexpected rule_id present: {forbidden}")

    inv = result_dict.get("invoice", {})
    for field, expected_value in expected.get("invoice_fields", {}).items():
        actual = inv.get(field)
        if actual != expected_value:
            errors.append(
                f"invoice field {field!r}: expected {expected_value!r}, got {actual!r}"
            )

    return not errors, errors


def main() -> int:
    cases_dir = Path(__file__).resolve().parent / "cases"
    case_files = sorted(cases_dir.glob("*.json"))
    if not case_files:
        print("no eval cases found", file=sys.stderr)
        return 2

    print(f"Running {len(case_files)} eval case(s) from {cases_dir}")
    failures = 0
    for case_file in case_files:
        ok, errors = run_case(case_file)
        if ok:
            print(f"  PASS {case_file.stem}")
        else:
            failures += 1
            print(f"  FAIL {case_file.stem}")
            for err in errors:
                print(f"    - {err}")

    total = len(case_files)
    passed = total - failures
    print(f"\nResult: {passed}/{total} cases passed")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
