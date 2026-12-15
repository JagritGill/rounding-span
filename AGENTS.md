# Agent guide

Purpose: detect rounding drift due to contiguous batch boundaries alone.

- `rounding_span.py`: validation, exact bounds, witnesses, JSON CLI.
- `examples/batches.json`: equal inputs with unequal legal totals.
- `tests/test_rounding.py`: exhaustive independent oracle and CLI behavior.
- `scripts/check_release.py`: release inventory, syntax and privacy checks.
- `docs/`: recurrence, tradeoffs and closest work.

Python 3.13+; no install. Run from checkout:
`python3 -B rounding_span.py examples/batches.json`,
`python3 -B -m unittest discover -s tests -v`,
`python3 -B scripts/check_release.py` on the staged or committed tree, and
`git diff --check HEAD` after committing. No full linter or type checker.

Never reorder rows, convert the objective to floats, drop signed entries,
or let a batch be empty. Both witnesses must cover every entry exactly
once. Preserve v1 JSON and gate exit semantics unless versioning a change.
Keep fixtures synthetic and CLI offline. Update the oracle with model
changes; verify local tests, release scope and exact CI before handoff.
