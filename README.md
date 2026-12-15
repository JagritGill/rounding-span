# rounding-span

**Same amounts, same number of batches, different rounded total.** Audit how
much an ordered ledger can drift just from moving its batch boundaries. The
tool gives exact minimum and maximum totals and a set of cuts that attains each.

With four rows of 0.499 minor units each, splitting them into two batches can
produce **1** (one row plus three) or **2** (two plus two). Neither the entries
nor the rounding rule changed.

With Python 3.13+ from this checkout, no install:

```sh
python3 -B rounding_span.py examples/batches.json
python3 -B -m unittest discover -s tests -v
```

The [example](examples/batches.json) prints minimum 1 and maximum 2 alongside
per-row 0 and whole-ledger 2 for reference (those references need not be legal
partitions). Use `--require-invariant` to exit 1 on unequal bounds; it still
prints the full report. Valid reporting exits 0; malformed input exits 2.

Supply `ticks`: 1–200 signed integer amounts in **thousandths of a minor unit**
(e.g. thousandths of a cent); `batches`: the exact number of nonempty,
contiguous batches; and `max_rows`: the maximum size of each batch (1–200).
Rounding is nearest integer, midpoint away from zero. Output positions are
zero-based half-open intervals. This is a synthetic regression aid, not a tax
calculator or a claim about how any payment processor bills.

See [architecture](docs/architecture.md), [related work](docs/related-work.md),
[agent guide](AGENTS.md) and [attribution](NOTICE.md).
