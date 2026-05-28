"""argparse-based CLI for the workbench."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .pipeline import review_invoice


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="accounting-ai-workbench",
        description=(
            "Public reference scaffold for an AI-assisted accounting-operations "
            "workflow. Synthetic data only. Not tax, legal, accounting, EMTA, or "
            "compliance advice."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    review = sub.add_parser(
        "review",
        help="Run the demo review pipeline against a synthetic invoice text file.",
    )
    review.add_argument("path", type=Path, help="Path to a synthetic invoice text file.")
    review.add_argument(
        "--json", action="store_true", help="Print the full ReviewResult as JSON."
    )
    review.add_argument(
        "--policy-dir",
        type=Path,
        default=None,
        help="Directory of policy markdown files. Defaults to ./examples/policies.",
    )
    review.add_argument(
        "--audit-log",
        type=Path,
        default=None,
        help="Optional JSONL audit log path. Raw invoice text is never written.",
    )
    return parser


def _print_summary(result_dict: dict) -> None:
    inv = result_dict["invoice"]
    print(f"Decision: {result_dict['decision']}")
    print(f"Vendor:   {inv.get('vendor_name') or '(missing)'}")
    print(f"Number:   {inv.get('invoice_number') or '(missing)'}")
    print(f"Date:     {inv.get('invoice_date') or '(missing)'}")
    print(f"Total:    {inv.get('total')} {inv.get('currency') or ''}")
    findings = result_dict.get("findings", [])
    if findings:
        print(f"Findings ({len(findings)}):")
        for f in findings:
            print(f"  [{f['severity']}] {f['rule_id']}: {f['message']}")
    else:
        print("Findings: none")
    snippets = result_dict.get("policy_snippets", [])
    if snippets:
        print(f"Policy snippets ({len(snippets)}):")
        for s in snippets:
            print(f"  - {s['source']} (score={s['score']:.2f})")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "review":
        path: Path = args.path
        if not path.is_file():
            print(f"error: file not found: {path}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        result = review_invoice(
            text,
            policy_dir=args.policy_dir,
            audit_log_path=args.audit_log,
        )
        result_dict = result.model_dump(mode="json")
        if args.json:
            print(json.dumps(result_dict, indent=2, ensure_ascii=False))
        else:
            _print_summary(result_dict)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
