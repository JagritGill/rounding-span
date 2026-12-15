"""Audit rounding bounds over constrained partitions of an ordered ledger."""
import argparse
from itertools import accumulate
import json
from pathlib import Path
import sys


def rounded(ticks):
    """Convert thousandths of a minor unit, rounding midpoint away from zero."""
    magnitude = (abs(ticks) + 500) // 1000
    return -magnitude if ticks < 0 else magnitude


def audit(spec):
    if type(spec) is not dict or set(spec) != {"ticks", "batches", "max_rows"}:
        raise ValueError("expected exactly ticks, batches and max_rows")
    ticks, count, capacity = (spec[k] for k in ("ticks", "batches", "max_rows"))
    if type(ticks) is not list or not 1 <= len(ticks) <= 200:
        raise ValueError("ticks must be a list of 1–200 entries")
    if any(type(t) is not int or abs(t) > 10**12 for t in ticks):
        raise ValueError("ticks must be integers with magnitude at most 10^12")
    n = len(ticks)
    if type(count) is not int or type(capacity) is not int or not (
        1 <= count <= n and 1 <= capacity <= 200 and n <= count * capacity
    ):
        raise ValueError("infeasible batch count or row cap")

    prefix = list(accumulate(ticks, initial=0))
    # Each entry holds (minimum, maximum, minimizing start, maximizing start).
    layers = [{0: (0, 0, None, None)}]
    for k in range(1, count + 1):
        prev, layer = layers[-1], {}
        for end in range(k, min(n, k * capacity) + 1):
            # Skip states that cannot be completed with the remaining batches.
            if not count - k <= n - end <= (count - k) * capacity:
                continue
            best = None
            for start in range(max(k - 1, end - capacity), end):
                if start not in prev:
                    continue
                cost = rounded(prefix[end] - prefix[start])
                low, high = prev[start][0] + cost, prev[start][1] + cost
                if best is None:
                    best = [low, high, start, start]
                else:
                    if low < best[0]:
                        best[0], best[2] = low, start
                    if high > best[1]:
                        best[1], best[3] = high, start
            if best is not None:
                layer[end] = best
        layers.append(layer)

    def witness(index):
        end, batches = n, []
        for k in range(count, 0, -1):
            start = layers[k][end][2 + index]
            batches.append({"start": start, "end": end,
                            "minor_units": rounded(prefix[end] - prefix[start])})
            end = start
        return {"minor_units": layers[count][n][index], "batches": batches[::-1]}

    return {"version": 1, "per_row": sum(map(rounded, ticks)),
            "whole_ledger": rounded(prefix[-1]), "minimum": witness(0), "maximum": witness(1)}


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--require-invariant", action="store_true",
                     help="exit 1 if legal batchings can disagree")
    args = cli.parse_args()
    try:
        with args.input.open("rb") as f:
            raw = f.read(16385)
        if len(raw) > 16384:
            raise ValueError("input exceeds 16384 bytes")
        report = audit(json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object))
    except (ValueError, OSError, RecursionError) as e:
        print(f"rounding-span: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(args.require_invariant and
               report["minimum"]["minor_units"] != report["maximum"]["minor_units"])


if __name__ == "__main__":
    raise SystemExit(main())
