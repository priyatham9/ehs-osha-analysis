#!/usr/bin/env python3
"""Reproduce the August 2026 interim readout of the frozen 2025 ITA predictions.

Usage: see docs/OSHA_2025_INTERIM.md. Offline: reads separately downloaded
OSHA files, never downloads data or writes into the frozen checkout.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import subprocess
import sys
import tempfile
from io import StringIO
from pathlib import Path

import pandas as pd

REGISTRATION = "79e2ca9ad7a897b1bae8723716b4a4726e92160c"
FROZEN_SHA = "a1139c55dd3c4f6ef1fdb01ef82a83d2a9eb7784c597ce7a63ed5bb521417fd0"
AUGUST = "ITA_300A_Summary_Data_2025_through_08-31-2026.csv"
AUGUST_BYTES = 88383913
AUGUST_SHA = "9ea2ee5d7265cddf753d22633af17d4aaba4ab81629341462a8c9912d19a99fc"
BANDS = dict(zip(("Q6.%s" % i for i in range(1, 8)), (
    "001-019", "020-049", "050-099", "100-249", "1000+", "250-499", "500-999",
)))
COLUMNS = dict(zip(("Q1", "Q2", "Q3", "Q4", "Q5"), (
    "implausible_share", "aggregate_trir_screened", "aggregate_trir_unscreened",
    "hours_share_implausible", "ratio_screened_to_unscreened",
)))


def finite(x):
    """Return a finite float, or None for missing/non-numeric values."""
    try:
        v = float(x)
    except (ValueError, TypeError):
        return None
    return v if math.isfinite(v) else None


def validate_registration(predictions):
    expected = {**dict.fromkeys(COLUMNS, "all"), **BANDS}
    pairs = [(r["id"], r["group"]) for r in predictions]
    if len(pairs) != len(expected) or dict(pairs) != expected:
        raise ValueError("frozen ID/group pairs do not match registration")


def validated_observations(quality, peers):
    """Read only target-year data. Never enumerate IDs from observed bands."""
    q = quality.loc[pd.to_numeric(quality["label"], errors="raise") == 2025]
    p = peers.loc[pd.to_numeric(peers["year_filing_for"], errors="raise") == 2025]
    observations, reasons = {}, {}
    for key, column in COLUMNS.items():
        if len(q) != 1:
            reasons[key] = "missing or duplicated 2025 quality row"
            continue
        row = q.iloc[0]
        value = finite(row.get(column))
        filings = finite(row.get("n_filings"))
        hours = finite(row.get("hours_total"))
        flagged = finite(row.get("hours_share_implausible"))
        naive = finite(row.get("aggregate_trir_unscreened"))
        denom_ok = {
            "Q1": filings is not None and filings > 0,
            "Q2": hours is not None and hours > 0 and flagged is not None and flagged < 1,
            "Q3": hours is not None and hours > 0,
            "Q4": hours is not None and hours > 0,
            "Q5": naive is not None and naive > 0 and "Q2" in observations and "Q3" in observations,
        }[key]
        if value is None or not denom_ok:
            reasons[key] = "missing/nonfinite observation or invalid denominator"
        else:
            observations[key] = value

    for key, band in BANDS.items():
        cells = p.loc[p["size_band"] == band]
        if cells.empty:
            reasons[key] = "no 2025 cells for registered band"
            continue
        if cells["naics3"].isna().any() or cells["naics3"].duplicated().any():
            reasons[key] = "missing or duplicate NAICS cell identity"
            continue
        weights = pd.to_numeric(cells["n_with_metric"], errors="coerce").astype(float)
        shares = pd.to_numeric(cells["zero_share"], errors="coerce").astype(float)
        if (not weights.map(math.isfinite).all() or (weights < 0).any()
                or (weights % 1 != 0).any() or weights.sum() <= 0):
            reasons[key] = "invalid or zero total metric count"
            continue
        positive = weights > 0
        if not shares[positive].between(0.0, 1.0).all():
            reasons[key] = "missing/nonfinite/out-of-range share at positive weight"
            continue
        observations[key] = float((shares[positive] * weights[positive]).sum() / weights.sum())
    return observations, reasons


def verify_file(path, length, digest):
    if path.stat().st_size != length:
        raise ValueError(f"Unexpected byte count for {path.name}")
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    if h.hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path.name}; refusing to score")


def run(checkout, data):
    checkout, data = checkout.resolve(), data.resolve()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(checkout), *args], text=True).strip()

    if git("rev-parse", "HEAD") != REGISTRATION or git(
        "status", "--porcelain", "--", "scripts", "src", "docs/preregistration_2025_predictions.csv"
    ):
        raise ValueError("Provide a clean, detached registration checkout at " + REGISTRATION)
    sys.path[:0] = [str(checkout / "scripts"), str(checkout / "src")]
    import preregister_2025 as pre
    import evaluate_preregistration as evaluator
    from ehs_osha import catalog, load, peers, quality

    target = checkout / "docs/preregistration_2025_predictions.csv"
    frozen = target.read_bytes()
    if hashlib.sha256(frozen).hexdigest() != FROZEN_SHA:
        raise ValueError("Prediction bytes differ from October registration")
    predictions = list(csv.DictReader(StringIO(frozen.decode())))
    validate_registration(predictions)

    def yearly(spec):
        df, report = load.load_ita_300a(data, files=[spec])
        if df["year_filing_for"].isna().any() or set(df["year_filing_for"].unique()) != {spec.calendar_year}:
            raise ValueError(f"Unexpected or missing filing year in {spec.local_name}; cannot partition")
        screened = quality.apply_screen(df)
        q = quality.summarise_by(screened, "year_filing_for")
        p = peers.percentile_table(peers.add_peer_keys(screened, naics_level="naics3"),
                                   peers.PeerTableConfig(metric="trir", min_group_n=30, naics_level="naics3"),
                                   year_column="year_filing_for")
        return q, p, report

    historic_q, historic_p = [], []
    for spec in catalog.ITA_300A_FILES:
        verify_file(data / spec.local_name, spec.expected_bytes, spec.expected_sha256)
        q, p, _ = yearly(spec)
        historic_q.append(q)
        historic_p.append(p)
    with tempfile.TemporaryDirectory() as temp:
        tables = Path(temp)
        qfile, pfile = tables / "quality_by_year.csv", tables / "peer_percentiles_by_year.csv"
        pd.concat(historic_q, ignore_index=True).to_csv(qfile, index=False)
        pd.concat(historic_p, ignore_index=True).to_csv(pfile, index=False)
        if pre.render_csv(pre.build_predictions(tables)).encode() != frozen:
            raise ValueError("Regenerated historical predictions differ; no target scores produced")

        verify_file(data / AUGUST, AUGUST_BYTES, AUGUST_SHA)
        spec = catalog.DatasetFile("ita_300a_2025_august", 2025,
                                   "https://www.osha.gov/sites/default/largefiles/" + AUGUST,
                                   AUGUST, AUGUST_BYTES, AUGUST_SHA)
        q, p, report = yearly(spec)
        q.to_csv(qfile, index=False)
        p.to_csv(pfile, index=False)
        # Match the original scorer's CSV round trip, including pandas' parsing.
        q, p = pd.read_csv(qfile), pd.read_csv(pfile)
        obs, reasons = validated_observations(q, p)
        if not reasons:
            original = evaluator.observed_2025(tables)
            if set(obs) != set(original) or not all(
                math.isclose(v, original[k], rel_tol=1e-12, abs_tol=1e-15) for k, v in obs.items()
            ):
                raise ValueError("Complete target data disagree with the frozen extractor")
            obs = original  # do not introduce last-bit changes at interval endpoints
        results = evaluator.score(predictions, obs)
        for r, pred in zip(results, predictions):
            r["group"] = pred["group"]
            r["reason"] = reasons.get(r["id"], "")
            if r["group"] != "all" and r["id"] not in reasons:
                cells = p.loc[p["size_band"] == r["group"]]
                r["n_with_metric"] = int(cells.n_with_metric.sum())
        return results, report, q.iloc[0]


def render_scorecard(results, report, quality):
    """Generate a dependency-free, read-only review page; no outside requests."""
    from html import escape

    def fmt(key, val):
        if val is None:
            return "Not available"
        if key in ("Q1", "Q4") or key.startswith("Q6."):
            return f"{100 * val:.2f}%"
        if key == "Q5":
            return f"{val:.2f}×"
        return f"{val:.4f}"

    row_by_id = {r["id"]: r for r in results}
    short = ["Flagged filings", "Recordable rate · screened", "Recordable rate · all filings",
             "Hours from flagged filings", "Screened / unscreened rate"]
    labels = dict(zip(COLUMNS, short))
    nheld = sum(r["verdict"] == "held" for r in results)
    nscored = sum(r["verdict"] != "not evaluable" for r in results)
    rows = []
    for r in results:
        k = r["id"]
        label = escape(labels[k] if k in labels else f"Zero recordables · {r['group']} employees")
        interval = ("Strictly above 1×" if k == "Q5" else
                    f"{fmt(k, r['lo95'])} to {fmt(k, r['hi95'])}")
        detail = (f"<small>{r['n_with_metric']:,} valid metric records</small>"
                  if "n_with_metric" in r else "")
        verdict = escape(r["verdict"].capitalize())
        css = "pass" if r["verdict"] == "held" else "other"
        reason = "<small>" + escape(r["reason"]) + "</small>" if r["reason"] else ""
        rows.append(f"<tr><th scope='row'><small>{k}</small>{label}{detail}</th>"
                    f"<td>{interval}</td><td>{fmt(k, r['observed'])}</td>"
                    f"<td><span class='{css}'>{verdict}</span>{reason}</td></tr>")
    def obs(k):
        return fmt(k, row_by_id[k]["observed"])

    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Did the OSHA filing forecasts hold? | 2025 interim review</title>
<style>
:root{font:100%/1.55 system-ui,sans-serif;color:#172f33;background:#f4f4ee}
*{box-sizing:border-box}body{margin:0}main{max-width:64rem;margin:auto;padding:clamp(1rem,5vw,4rem)}
header,section{border-top:1px solid #9baead;padding:1.5rem 0}header{border-top:5px solid #21685e}
h1{font:600 clamp(2rem,5vw,3.8rem)/1.05 Georgia,serif;max-width:16em;margin:1rem 0}
h2{font:600 1.55rem/1.2 Georgia,serif;margin:.3rem 0 1rem}p{max-width:69ch}.kicker,small{font-size:.8rem;color:#435a60}
.kicker{font-weight:700;letter-spacing:.06em;text-transform:uppercase}.deck{font-size:1.18rem}
.metrics{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));gap:1rem;margin:1.5rem 0 0}
.metrics div{padding:1rem;background:#e4efea;border-left:3px solid #487e70}.metrics strong,.metrics span,small{display:block}
.metrics strong{font-size:1.65rem}.metrics span{font-size:.88rem}a{color:#125f58}a:focus-visible,.scroll:focus-visible{outline:3px solid #a14c0b;outline-offset:3px}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.94rem;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:.65rem .5rem;border-bottom:1px solid #c8d3ce}thead{background:#253f40;color:white}
th[scope=row]{min-width:10rem}td{min-width:6rem}tbody tr:nth-child(even){background:#eaf0ea}
.pass,.other{display:inline-block;border-radius:.25rem;padding:.1rem .5rem;font-weight:650}.pass{background:#c8e5d8;color:#13493c}.other{background:#f6e3c3;color:#643804}
footer{font-size:.9rem}code{overflow-wrap:anywhere;font-size:.9em}.plain{font-weight:400}
@media(max-width:40rem){th,td{padding:.55rem .3rem}table{font-size:.85rem}td{min-width:4.4rem}}
@media print{body{background:white}main{padding:0}tr{break-inside:avoid}}
</style></head><body><main>
""" + f"""<header><div class="kicker">Field notes / Data quality / Interim evaluation</div>
<h1>Did the OSHA filing forecasts hold?</h1>
<p class="deck">{nheld} of {nscored} evaluable predictions met their frozen rules. The 12 registered tests describe filings, not whether workplaces became safer.</p>
<p>Reporting year <b>2025</b> · Submissions received through <b>August 31, 2026</b> · Analysis December 5, 2026.</p>
<div class="metrics"><div><strong>{report.rows_after_dedup:,}</strong><span>filings after deduplication</span></div>
<div><strong>{obs('Q1')}</strong><span>flagged by the plausibility screen</span></div>
<div><strong>{obs('Q4')}</strong><span>of reported hours in flagged filings</span></div></div></header>
<section><h2>What the comparison changes</h2>
<p>The recordable case rate was <b>{obs('Q3')}</b> using all filings and <b>{obs('Q2')}</b> after applying the registered screen, per 200,000 reported hours. Before using the lower figure as a benchmark, inspect the hours denominator. A flag is a data-review signal, not proof of a filing error.</p></section>
<section><h2>Every registered test</h2><p>Intervals include their endpoints. The rate ratio is a separate, strict threshold test.
Figures displayed below are rounded; verdicts use the original unrounded observations and the frozen CSV bounds.</p>
<div class="scroll" role="region" aria-label="All twelve registered forecasts, scroll horizontally if needed" tabindex="0"><table>
<thead><tr><th scope="col">Quantity</th><th scope="col">Registered rule</th><th scope="col">Observed</th><th scope="col">Verdict</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p>Size-group shares weight each screened industry-by-size cell by its valid metric count. The ID order follows the frozen file; Q6.5 is the 1,000+ group.</p></section>
<section><h2>What this does not establish</h2>
<p>Two intervals, for the unscreened rate and the share of hours flagged, were very wide. The forecasts share filings, and one is a threshold rather than an interval. Twelve passes are not evidence of independent 95% calibration.</p>
<p>The October 27 registration fixed the analysis after some 2025 data were already public. A related September project also reported a 2025 rate under different screening rules. This is a dated, reproducible test, not a blinded prospective forecast. The August snapshot is not a final collection or a representative national injury estimate.</p></section>
<footer><a href="OSHA_2025_INTERIM.md">Reproduce the analysis</a> · <a href="preregistration_2025_predictions.csv">Frozen predictions (CSV)</a> · <a href="https://www.osha.gov/itadata">OSHA data and definitions</a></footer>
</main></body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registered-repo", type=Path, required=True)
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--write-scorecard", type=Path, help="Optional HTML output; input files are never changed.")
    args = ap.parse_args()
    results, report, quality = run(args.registered_repo, args.data_dir)
    print(f"2025 filings received through August 31, 2026: {report.rows_raw:,} raw; "
          f"{report.rows_after_dedup:,} after amendment deduplication; "
          f"{int(quality['n_implausible']):,} flagged. Historical predictions reproduced.")
    for r in results:
        value = "n/a" if r["observed"] is None else f"{r['observed']:.12g}"
        n = f" (n={r['n_with_metric']:,})" if 'n_with_metric' in r else ""
        print(f"{r['id']:5} {r['group']:7} {r['verdict']:14} {value:16}{n} {r['reason']}".rstrip())
    print(f"{sum(r['verdict']=='held' for r in results)} held; "
          f"{sum(r['verdict']=='not held' for r in results)} did not hold; "
          f"{sum(r['verdict']=='not evaluable' for r in results)} not evaluable; 12 registered.")
    if args.write_scorecard is not None:
        args.write_scorecard.write_text(render_scorecard(results, report, quality), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
