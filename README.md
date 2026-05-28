# accounting-ai-workbench

Public reference implementation. Synthetic examples only. Not tax, legal, accounting, EMTA, or compliance advice. Not production-deployed.

MockLLMProvider is a deterministic test double, not an AI model.

## Status

V1 local scaffold. Single-process Python. No external runtime calls. No
deployment. Intended as a public portfolio reference for an
AI-assisted accounting-operations workflow.

## What it does

Given a synthetic invoice text file, the workbench:

1. Extracts structured fields with a deterministic test double provider.
2. Retrieves relevant snippets from local policy markdown files using a
   simple keyword-overlap retriever.
3. Evaluates a small set of deterministic demo review rules.
4. Returns a typed `ReviewResult` (Pydantic v2) and optionally writes a
   JSONL audit log that records a SHA-256 of the input. Raw invoice text
   is intentionally never written.

## Why it exists

To show the shape of an AI engineering workflow for an accounting-ops
problem (extraction, retrieval over policies, rule-based review, auditable
output) in a form that is safe to publish: no live model calls, no live
customer records, no genuine company identifiers, and no claims about
live tax, legal, or accounting rules.

## Architecture

```
input text --> extraction (MockLLMProvider)
            --> typed ExtractedInvoice (Pydantic v2)
            --> evaluate(demo rules)
            --> retrieve(policy snippets)
            --> ReviewResult JSON
            --> JSONL audit log (SHA-256 of input, no raw text)
```

See `docs/architecture.md` for module-level detail.

## Tech stack

- Python 3.11+
- Pydantic v2 for typed schemas
- pytest for tests
- argparse for the CLI
- standard library hashlib, json, pathlib, re

No vector store, no embeddings, no external API client, no web framework.

## Quickstart

```bash
cd ~/projects/accounting-ai-workbench
python3 -m pip install -e ".[dev]"

python3 -m accounting_ai_workbench.cli --help
python3 -m accounting_ai_workbench.cli review examples/invoices/01_simple_invoice.txt --json
python3 -m pytest -v
python3 evals/run_evals.py
```

## Example workflow

```bash
python3 -m accounting_ai_workbench.cli review \
    examples/invoices/01_simple_invoice.txt \
    --audit-log audit.log.jsonl
```

The audit log line records the timestamp, a SHA-256 of the input, the
decision, the number of findings, and the list of rule IDs. The raw text
of the invoice is not written.

## Eval harness

`evals/run_evals.py` runs five JSON cases under `evals/cases/` and checks
the decision, presence and absence of demo rule IDs, and selected
extracted invoice fields. Exit code is non-zero on any failed case.

## Safety and privacy

- All example data is synthetic. No live customer records, genuine company
  names, valid registry codes, valid VAT identifiers, working bank
  account numbers, live invoices, live emails, phone numbers, or postal
  addresses are included.
- `MockLLMProvider` is a deterministic test double, not an AI model. It
  performs no network calls.
- The audit log hashes the raw input with SHA-256 and never writes the raw
  invoice text.
- The demo review rules are not official accounting, tax, legal, EMTA, or
  compliance rules. They exist only to exercise the workflow against
  synthetic inputs.

## What is not included

- PDF parsing
- OCR
- Vector stores or embeddings (no Chroma, no sentence-transformers)
- Live Anthropic, OpenAI, or other LLM API calls
- A web framework or frontend
- Integrations with accounting software
- EMTA or other tax-authority integrations
- Production deployment

## Roadmap

Possible later iterations, intentionally not implemented in V1:

- Add additional deterministic providers behind the same interface.
- Replace the keyword-overlap retriever with a local BM25 implementation.
- Add a structured benchmark harness over a larger synthetic corpus.
- Add a sandboxed PDF-to-text adapter that still keeps raw text out of the
  audit log.

## License

MIT. See `LICENSE`.
