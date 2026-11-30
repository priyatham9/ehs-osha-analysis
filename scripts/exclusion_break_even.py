"""How much of the selected filings' aggregate weight makes two annual rates tie?"""
import argparse
import json
from fractions import Fraction as F
from pathlib import Path


def break_even(cases, hours, selected_cases, selected_hours, next_cases, next_hours):
    """Return exclusion weight in [0,1], 'all' if always tied, or None if unreachable."""
    if min(cases, selected_cases, next_cases) < 0 or not 0 <= selected_cases <= cases:
        raise ValueError("invalid case totals")
    if not (0 <= selected_hours < hours and next_hours > 0):
        raise ValueError("remaining hours must be positive at both endpoints")
    intercept = cases * next_hours - next_cases * hours
    slope = selected_cases * next_hours - next_cases * selected_hours
    if slope == 0:
        return "all" if intercept == 0 else None
    x = F(intercept, slope)
    return x if 0 <= x <= 1 else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("findings", nargs="?", type=Path, default=Path(__file__).resolve().parents[1] /
                        "outputs/research/benchmark_fragility/findings.json")
    data = json.loads(parser.parse_args().findings.read_text())
    years = {r["year"]: r for r in data["annual_rates"]}
    selected = data["suspect_filings"]
    if not selected or any(r["year"] != 2023 for r in selected):
        raise ValueError("expected nonempty 2023 selection")
    if len({r["filing_id"] for r in selected}) != len(selected):
        raise ValueError("duplicate selected filing")
    def count(x):
        if not isinstance(x, (int, float)) or int(x) != x:
            raise ValueError("expected whole cases and hours")
        return int(x)
    c, h, c1, h1 = [count(years[y][k]) for y in (2023, 2024) for k in ("cases", "hours")]
    dc, dh = [sum(count(r[k]) for r in selected) for k in ("cases", "hours")]
    x = break_even(c, h, dc, dh, c1, h1)
    if x == "all":
        print("All weights tie.")
    elif x is None:
        print("No tie within the selected filings' exclusion range.")
    else:
        print(f"2023–24 break-even: exclude {float(x):.2%} of the selected filings' combined cases and hours.")
        print(f"Equivalent share of all screened 2023 hours: {float(x * dh / h):.2%}.")
    print("Sensitivity analysis only; a fractional weight is not a corrected filing or an error probability.")


if __name__ == "__main__":
    main()
