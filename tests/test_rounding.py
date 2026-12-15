from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from rounding_span import audit, rounded

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples/batches.json"


def oracle_round(value):
    return int((Decimal(value) / 1000).to_integral_value(rounding=ROUND_HALF_UP))


class RoundingTests(unittest.TestCase):
    def test_batch_boundaries_alone_change_total(self):
        r = audit(json.loads(FIXTURE.read_text()))
        self.assertEqual((r["per_row"], r["whole_ledger"]), (0, 2))
        self.assertEqual((r["minimum"]["minor_units"], r["maximum"]["minor_units"]), (1, 2))
        self.assertEqual([b["end"] for b in r["minimum"]["batches"]], [1, 4])
        self.assertEqual([b["end"] for b in r["maximum"]["batches"]], [2, 4])

    def test_signed_midpoints_and_large_integers(self):
        for t in (0, 499, 500, 501, 1500, -499, -500, -501, -1500, 10**12-500):
            self.assertEqual(rounded(t), oracle_round(t))

    def test_exhaustive_partition_oracle(self):
        for ticks in product((-501, -499, 0, 499, 500), repeat=5):
            for count, cap in ((1, 5), (2, 4), (3, 2), (5, 1)):
                r = audit({"ticks": list(ticks), "batches": count, "max_rows": cap})
                totals = []
                for cuts in combinations(range(1, 5), count - 1):
                    limits = (0, *cuts, 5)
                    pieces = [ticks[a:b] for a, b in zip(limits, limits[1:])]
                    if all(len(p) <= cap for p in pieces):
                        totals.append(sum(oracle_round(sum(p)) for p in pieces))
                for key, bound in (("minimum", min(totals)), ("maximum", max(totals))):
                    result = r[key]
                    self.assertEqual(result["minor_units"], bound)
                    self.assertEqual(len(result["batches"]), count)
                    last = net = 0
                    for b in result["batches"]:
                        self.assertEqual(b["start"], last)
                        self.assertTrue(1 <= b["end"] - last <= cap)
                        self.assertEqual(b["minor_units"], oracle_round(sum(ticks[last:b["end"]])))
                        net += b["minor_units"]
                        last = b["end"]
                    self.assertEqual((last, net), (len(ticks), bound))

    def test_reject_invalid_inputs(self):
        for ticks, k, m in (([], 1, 1), ([True], 1, 1), ([3], True, 1),
                            ([100, 200], 1, 1), ([1], 2, 1), ([10**12+1], 1, 1)):
            with self.subTest(ticks=ticks, batches=k, cap=m), self.assertRaises(ValueError):
                audit({"ticks": ticks, "batches": k, "max_rows": m})

    def test_cap_can_remove_worst_partition(self):
        spec = json.loads(FIXTURE.read_text())
        spec["max_rows"] = 2
        r = audit(spec)
        self.assertEqual((r["minimum"]["minor_units"], r["maximum"]["minor_units"]), (2, 2))

    def test_maximum_length_and_negative_symmetry(self):
        ticks = [499] * 200
        a = audit({"ticks": ticks, "batches": 70, "max_rows": 4})
        b = audit({"ticks": [-t for t in ticks], "batches": 70, "max_rows": 4})
        self.assertEqual(a["minimum"]["minor_units"], -b["maximum"]["minor_units"])
        self.assertEqual(a["maximum"]["minor_units"], -b["minimum"]["minor_units"])

    def test_cli_gate(self):
        base = [sys.executable, "-B", str(ROOT / "rounding_span.py")]
        regular = subprocess.run(base + [str(FIXTURE)], capture_output=True)
        gate = subprocess.run(base + [str(FIXTURE), "--require-invariant"], capture_output=True)
        self.assertEqual((regular.returncode, gate.returncode), (0, 1))
        self.assertEqual(regular.stdout, gate.stdout)
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory, "case.json")
            p.write_text('{"ticks":[1],"batches":1,"max_rows":1}')
            invariant = subprocess.run(base + [str(p), "--require-invariant"], capture_output=True)
            self.assertEqual(invariant.returncode, 0)
            p.write_text('{"ticks":[],"ticks":[]}')
            invalid = subprocess.run(base + [str(p)], capture_output=True)
            self.assertEqual((invalid.returncode, invalid.stdout), (2, b""))
            self.assertIn(b"duplicate JSON", invalid.stderr)
