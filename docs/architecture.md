# Architecture

This document sketches the V1 architecture of accounting-ai-workbench. It is a
public reference scaffold. It uses synthetic data only and does not connect to
any external service.

## Pipeline overview

```
synthetic invoice text
        |
        v
   extraction        <-- MockLLMProvider (deterministic test double, not an AI model)
        |
        v
   ExtractedInvoice (Pydantic v2)
        |
        +----> rules.evaluate(...)  --> list[ReviewFinding]
        |
        +----> retrieval.search(...) --> list[PolicySnippet]
        |
        v
   ReviewResult (Pydantic v2)  -->  JSON output
        |
        v
   audit.append_audit(...)
   JSONL line with SHA-256 of input. Raw text is never written.
```

## Modules

- `schemas.py` defines Pydantic v2 models for the typed surface area.
- `llm.py` defines the provider interface and `MockLLMProvider`, a
  deterministic test double that parses simple `Label: value` lines from
  synthetic input. It is not an AI model and makes no external calls.
- `extraction.py` runs the provider and coerces label strings into typed
  fields (dates, floats, line items).
- `retrieval.py` loads policy markdown sections and ranks them by keyword
  overlap. No embeddings or external service.
- `rules.py` implements deterministic demo review rules. These are not
  official accounting, tax, legal, EMTA, or compliance rules.
- `audit.py` appends one JSONL record per review, hashing the input with
  SHA-256. Raw invoice text is intentionally not stored.
- `pipeline.py` orchestrates the steps above.
- `cli.py` exposes an argparse CLI with a `review` subcommand.

## Determinism

Every component is deterministic given the same input:

- `MockLLMProvider` uses string and regex matching only.
- Retrieval ranks sections by integer overlap counts and stable sort order.
- Rules are pure functions of the typed invoice and an optional reference
  date.

The eval harness pins `today` per case so date-driven rules produce stable
outcomes.
