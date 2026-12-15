# Architecture

The pure audit validates a small manifest and uses integer prefix sums.
For a given batch count and prefix length, it tries each legal final
cut. The last batch cost depends only on the cut and prefix end, so both
extremes are obtained by adding that cost to the corresponding predecessor
extreme. Induction over the batch count gives tight bounds, not guesses.
Reconstruct each witness through its stored predecessor cuts.

States that cannot fit the remaining rows into the remaining nonempty
batches are skipped. Complexity is O(batches × rows × max_rows) time and
O(batches × rows) space. Ties preserve the first start visited, not a
promised global tie-break policy. Python integers prevent range overflow
under the input limits. The tool reports extrema only, not every
attainable total or any likelihood. It does not model mixed rounding
rules, currencies, grouping keys, reordering, or invoice corrections.

Tests independently enumerate all legal cuts for 12,500 ledger/constraint
cases and calculate rounded amounts with Decimal to verify the endpoints.
