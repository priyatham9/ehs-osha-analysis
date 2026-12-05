"""Target-year guard tests use invented inputs, not the August observations."""
import math
import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_2025_interim as guard


def quality():
    return pd.DataFrame([dict(label=2025, n_filings=10, implausible_share=0.1,
                              hours_total=10000, hours_share_implausible=0.2,
                              aggregate_trir_screened=2.5, aggregate_trir_unscreened=2.0,
                              ratio_screened_to_unscreened=1.25)])


def cells():
    return pd.DataFrame([
        dict(year_filing_for=2025, naics3=100 + i, size_band=band,
             n_with_metric=10, zero_share=(i + 1) / 10)
        for i, band in enumerate(guard.BANDS.values())
    ])


class GuardTests(unittest.TestCase):
    def test_full_mapping_and_shuffle(self):
        expected = {**dict.fromkeys(guard.COLUMNS, "all"), **guard.BANDS}
        rows = [{"id": k, "group": v} for k, v in reversed(list(expected.items()))]
        guard.validate_registration(rows)
        vals, excluded = guard.validated_observations(quality(), cells().sample(frac=1, random_state=1))
        self.assertFalse(excluded)
        self.assertEqual(len(vals), 12)
        self.assertAlmostEqual(vals["Q6.3"], 0.3)
        self.assertAlmostEqual(vals["Q6.6"], 0.6)
        with self.assertRaises(ValueError):
            guard.validate_registration(rows + rows[:1])
        rows[0]["group"] = "wrong"
        with self.assertRaises(ValueError):
            guard.validate_registration(rows)

    def test_missing_middle_band_does_not_shift_later_ids(self):
        p = cells()
        obs, why = guard.validated_observations(quality(), p[p.size_band != "050-099"])
        self.assertNotIn("Q6.3", obs)
        self.assertIn("Q6.3", why)
        self.assertEqual(obs["Q6.6"], 0.6)

    def test_zero_weight_and_missing_positive_weight_share(self):
        p = cells()
        for w, share in [(0, 0.5), (-1, 0.3), (0.5, 0.3), (float("inf"), 0.5),
                         (5, None), (5, float("inf")), (5, 1.1)]:
            bad = p.astype({"n_with_metric": float}).copy()
            bad.loc[2, ["n_with_metric", "zero_share"]] = [w, share]
            obs, why = guard.validated_observations(quality(), bad)
            self.assertEqual(set(why), {"Q6.3"})
            self.assertNotIn("Q6.3", obs)

    def test_duplicate_cell_and_weighted_mean(self):
        p = cells()
        r = p.iloc[[2]].copy()
        _, why = guard.validated_observations(quality(), pd.concat([p, r]))
        self.assertEqual(set(why), {"Q6.3"})
        r.loc[:, ["naics3", "n_with_metric", "zero_share"]] = [999, 30, 0.9]
        obs, why = guard.validated_observations(quality(), pd.concat([p, r]))
        self.assertFalse(why)
        self.assertAlmostEqual(obs["Q6.3"], (10*0.3+30*0.9)/40)

    def test_missing_and_duplicate_quality_rows(self):
        q = quality()
        for bad in (q.iloc[0:0], pd.concat([q,q])):
            obs, why = guard.validated_observations(bad, cells())
            self.assertEqual(set(why), set(guard.COLUMNS))
            self.assertEqual(set(obs), set(guard.BANDS))

    def test_aggregate_denominators_and_nonfinite_values(self):
        for key, value, unavailable in [
                ("hours_total",0,["Q2","Q3","Q4","Q5"]),
                ("n_filings",0,["Q1"]),
                ("hours_share_implausible",1,["Q2","Q5"]),
                ("aggregate_trir_unscreened",0,["Q5"]),
                ("aggregate_trir_screened",math.nan,["Q2","Q5"]),
                ("ratio_screened_to_unscreened",math.inf,["Q5"])]:
            q = quality()
            q.loc[0,key] = value
            _, why = guard.validated_observations(q, cells())
            self.assertEqual(set(why),set(unavailable))

    def test_reject_wrong_file_checksum(self):
        p = Path(__file__)
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            guard.verify_file(p, p.stat().st_size, "0"*64)


if __name__ == "__main__":
    unittest.main()
