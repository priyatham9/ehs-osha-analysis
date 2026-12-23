# Reporting-year 2025: interim review of the frozen ITA predictions

[Read the 12-row scorecard](2025-interim.html) · [Frozen rules](PREREGISTRATION_2025.md) · [Original prediction CSV](preregistration_2025_predictions.csv)

**December 5, 2026.** All 12 registered quantities met their specified rule in the August submission snapshot; none was missing. The most useful paired checks are the modest share of flagged filings (2.73%) and their large share of reported hours (88.02%). With all filings the aggregate recordable rate is 0.4280; using the protocol's screen it is 3.4906 per 200,000 hours. Investigate the denominator before interpreting the smaller rate as an improvement. A flagged record is not necessarily erroneous. This comparison is about the submitted data, not a national workplace-safety estimate.

## All 12 verdicts

| ID | Quantity | Frozen interval or rule | Observed | Verdict | Valid metric records (size cells) |
|---|---|---:|---:|---|---:|
| Q1 | Flagged filings | 1.36% to 3.64% | 2.73% | Held | — |
| Q2 | Recordable rate · screened | 2.2827 to 5.3127 | 3.4906 | Held | — |
| Q3 | Recordable rate · all filings | 0.0019 to 523.3899 | 0.4280 | Held | — |
| Q4 | Hours from flagged filings | 0.13% to 99.97% | 88.02% | Held | — |
| Q5 | Screened / unscreened rate | Strictly above 1× | 8.15× | Held | — |
| Q6.1 | Zero recordables · 001-019 employees | 70.66% to 81.99% | 78.82% | Held | 107,265 |
| Q6.2 | Zero recordables · 020-049 employees | 41.71% to 55.82% | 49.54% | Held | 110,836 |
| Q6.3 | Zero recordables · 050-099 employees | 20.75% to 31.67% | 27.70% | Held | 70,298 |
| Q6.4 | Zero recordables · 100-249 employees | 9.47% to 14.85% | 13.34% | Held | 64,830 |
| Q6.5 | Zero recordables · 1000+ employees | 4.87% to 17.60% | 10.30% | Held | 5,857 |
| Q6.6 | Zero recordables · 250-499 employees | 5.94% to 10.31% | 7.31% | Held | 22,244 |
| Q6.7 | Zero recordables · 500-999 employees | 5.33% to 15.82% | 9.68% | Held | 8,028 |

Percentages and rates here are rounded for reading, not for scoring.

## Which vintage?

- Data: [OSHA Form 300A summary, reporting year 2025](https://www.osha.gov/itadata), submitted January 1 through August 31, **2026**. The [bare August CSV](https://www.osha.gov/sites/default/largefiles/ITA_300A_Summary_Data_2025_through_08-31-2026.csv) was 88,383,913 bytes; SHA-256 `9ea2ee5d7265cddf753d22633af17d4aaba4ab81629341462a8c9912d19a99fc`. There were 400,288 raw rows and 400,288 after the frozen loader's amendment deduplication; 10,930 were flagged.
- Training: all nine 2016–24 zip archives matched the byte counts and SHA-256 values in the [registration-time catalog](https://github.com/priyatham9/ehs-osha-analysis/blob/79e2ca9ad7a897b1bae8723716b4a4726e92160c/src/ehs_osha/catalog.py). The March 2025-report-year CSV mentioned in that catalog is **not** the input to this result.
- Registration commit: `79e2ca9ad7a897b1bae8723716b4a4726e92160c`, October 27, 2026. The forecast CSV regenerated from the nine raw archives matches the registered CSV byte for byte: SHA-256 `a1139c55dd3c4f6ef1fdb01ef82a83d2a9eb7784c597ce7a63ed5bb521417fd0`.
- This is **not a blind prospective evaluation**: [OSHA announced a 2025 release in June](https://www.osha.gov/quicktakes/060826); [a related project had already analyzed a 2025 snapshot in September](https://github.com/priyatham9/ehs-benchmarks/commit/d137dfd05ff97047f6fa1f13691862c4bba0e668) under different screening thresholds. The original registration refers to the absence of 2025 outcomes *in this repository*. No claim is made about who saw other public data.
- This is an interim collection. OSHA permits updates during the submission year; rerun separately on a later published snapshot, retaining this dated result. The 12 verdicts do not validate nominal 95% calibration: the tests share filings, Q3 and Q4 have very broad bounds, and Q5 is a threshold rather than a prediction interval.

## Reproduce, without changing the frozen analysis

From this review branch (Python with the repository requirements installed):

```sh
scratch=$(mktemp -d)
git worktree add --detach "$scratch/registered" 79e2ca9ad7a897b1bae8723716b4a4726e92160c
python "$scratch/registered/scripts/download_data.py" --dest "$scratch/raw"
name=ITA_300A_Summary_Data_2025_through_08-31-2026.csv
curl --fail --location "https://www.osha.gov/sites/default/largefiles/$name" -o "$scratch/raw/$name"
python scripts/check_2025_interim.py --registered-repo "$scratch/registered" \
  --data-dir "$scratch/raw" --write-scorecard "$scratch/2025-interim.html"
cmp "$scratch/2025-interim.html" docs/2025-interim.html
python -m unittest discover -s tests -p test_2025_interim.py -v
```

The command is offline after downloading. It reads the registered repository's loader (including amendment deduplication), default plausibility screen (120–4,500 hours per employee and the other registered rules), annual quality summary, and NAICS-3 × size-band peer-table functions. It runs the two relevant annual table calculations one reporting year at a time to bound memory, not unrelated regressions or figures. The input-year check and the loader’s establishment/year deduplication key keep the partitions disjoint. All historical inputs must match the catalog, the nine-year predictions must reproduce *before* target scoring, and the August file must match its own byte count and hash. The original prediction intervals, cutoff rule, forecast generator and scorer are unchanged.

The additional review guard maps **explicit frozen ID/group pairs**, rather than assigning IDs by position in the bands that happen to be observed. It checks for missing or duplicated target-year groups/cells, nonfinite observations, invalid metric weights and missing denominators; an unavailable quantity is not a miss. Positive-weight cells with invalid zero shares cannot silently contribute zero. On complete input the guarded observations must match the frozen extractor within numerical precision, and the frozen values are passed to the original decision rule. Q5 requires a ratio strictly above 1; the 11 interval decisions include their endpoints. No limits or checks were selected from the 2025 scores. The seven synthetic guard tests were run before computing the target outcomes.

The scorecard contains every quantity as well as the valid-metric record count for each size group. Those counts are not interchangeable with all filings; a filing can be flagged or lack a usable peer key. Group shares are weighted by valid metric records, not equally across industries. The 1,000+ group intentionally retains frozen ID Q6.5.

Verified locally with CPython 3.12.16, pandas 2.2.3 and NumPy 2.3.5. Do not bypass a failed digest or history check: first establish which data or software version changed.
