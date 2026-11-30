# How far from the reversal is the reported trend?

Full removal of two influential 2023 filings reverses the direction of the screened 2023–24 rate change. But reversing direction is not automatic for a small change in their weight. Keeping 2024 fixed, the two rates tie after removing **80.50% of those filings’ combined hours and cases**, equivalent to **13.59% of all screened 2023 hours**. Below that weight the reported trend is upward; above it, downward.

This is a common-weight sensitivity path: both selected filings receive the same multiplier, applied to both cases and hours. It is not a probability that a filing is wrong, an estimate of corrected hours, or a prescription to remove records. Other perturbation paths need not have the same crossing.

## Reproduce without downloading the raw snapshots

From the repository root, run `python scripts/exclusion_break_even.py` (Python standard library only). The inputs are the annual case and hour totals and the selected filing records in [the published audit output](../outputs/research/benchmark_fragility/findings.json). This calculation reuses those published totals; it does not validate the raw submissions.

For 2023 totals C, H; selected case and hour totals c, h; and 2024 totals D, T, solve (C − xc)/(H − xh) = D/T. The factor of 200,000 cancels. For a unique crossing, x = (CT − DH)/(cT − Dh); only x in [0,1] represents a feasible exclusion. The calculation uses exact fractions before rounding.

Run the boundary and degeneracy tests with `python -m unittest discover -s tests -p test_exclusion_break_even.py`.
