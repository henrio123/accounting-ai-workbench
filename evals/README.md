# Eval harness

A small harness that runs each JSON case in `evals/cases/` through the
review pipeline and asserts on:

- the final decision (`approve`, `review`, `reject`)
- the presence or absence of specific demo rule IDs
- selected extracted invoice field values

The cases are designed against the synthetic invoices under
`examples/invoices/` and the deterministic `MockLLMProvider`. They are not
a benchmark and do not claim coverage of real invoice variability.

## Run

```bash
python3 evals/run_evals.py
```

Exit code is `0` on success, `1` on any failed case.
