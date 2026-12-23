# How far from the reversal is the reported trend?

Full removal of two influential 2023 filings reverses the direction of the screened 2023–24 rate change. But reversing direction is not automatic for a small change in their weight. Keeping 2024 fixed, the two rates tie after removing **80.50% of those filings’ combined hours and cases**, equivalent to **13.59% of all screened 2023 hours**. Below that weight the reported trend is upward; above it, downward.

This is a common-weight sensitivity path: both selected filings receive the same multiplier, applied to both cases and hours. It is not a probability that a filing is wrong, an estimate of corrected hours, or a prescription to remove records. Other perturbation paths need not have the same crossing.

## Which filing should we verify first?

**Start with filing 2156121.** It is the only one of these two filings that can reverse the direction on its own. The table holds the other filing at its reported weight and leaves all of 2024 unchanged. For reference, the reported year-over-year change is +15.73% before any exclusions.

| Only 2023 filing varied | Share of that filing’s hours and cases excluded at a tie | 2023–24 change if fully excluded |
| --- | ---: | ---: |
| 2156121 | 92.38% | −1.30% |
| 2465032 | No tie between 0% and 100% | +13.22% |

The denominator for the middle column is **that filing**, not all 2023 hours. The last column compares the unchanged 2024 rate with the adjusted 2023 rate. A tie exactly at an endpoint would erase the direction, not reverse it. This is a reason to verify a source record before briefing the trend, not evidence that the record is incorrect.

## Reproduce without downloading the raw snapshots

From the repository root, run `python scripts/exclusion_break_even.py` (Python standard library only). The inputs are the annual case and hour totals and the selected filing records in [the published audit output](../outputs/research/benchmark_fragility/findings.json). This calculation reuses those published totals; it does not validate the raw submissions.

For 2023 totals C, H; selected case and hour totals c, h; and 2024 totals D, T, solve (C − xc)/(H − xh) = D/T. The factor of 200,000 cancels. For a unique crossing, x = (CT − DH)/(cT − Dh); only x in [0,1] represents a feasible exclusion. The calculation uses exact fractions before rounding.

Run the boundary and degeneracy tests with `python -m unittest discover -s tests -p test_exclusion_break_even.py`.
