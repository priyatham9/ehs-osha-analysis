import unittest
from fractions import Fraction
from scripts.exclusion_break_even import break_even


class BreakEvenTest(unittest.TestCase):
    def test_exact_crossing(self):
        x = break_even(6, 15, 0, 6, 1, 2)
        self.assertEqual(x, Fraction(1, 2))
        self.assertEqual(6 / (15 - 6*x), Fraction(1, 2))

    def test_boundaries(self):
        self.assertEqual(break_even(5, 10, 0, 2, 1, 2), 0)
        self.assertEqual(break_even(4, 10, 0, 2, 1, 2), 1)

    def test_unreachable_and_parallel(self):
        self.assertIsNone(break_even(1, 10, 0, 2, 1, 2))
        self.assertIsNone(break_even(1, 10, 1, 2, 1, 2))
        self.assertEqual(break_even(5, 10, 1, 2, 1, 2), "all")

    def test_undefined_endpoint(self):
        with self.assertRaises(ValueError):
            break_even(1, 10, 1, 10, 1, 2)


class StandaloneScenarioTest(unittest.TestCase):
    def test_zero_cases_at_full_exclusion(self):
        from scripts.exclusion_break_even import standalone_scenario
        tie, change = standalone_scenario(1, 10, 1, 2, 1, 2)
        self.assertIsNone(tie)
        self.assertIsNone(change)

    def test_endpoint_tie_is_not_an_interior_reversal(self):
        from scripts.exclusion_break_even import standalone_scenario
        self.assertEqual(standalone_scenario(4, 10, 0, 2, 1, 2), (1, 0))

    def test_cli_on_committed_audit(self):
        from pathlib import Path
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[1]
        output = subprocess.check_output(
            [sys.executable, str(root / "scripts/exclusion_break_even.py")], text=True
        )
        self.assertIn("exclude 80.50%", output)
        self.assertIn("2156121: tie at 92.38% exclusion; 2023–24 change at full exclusion: -1.30%", output)
        self.assertIn("2465032: no feasible tie; 2023–24 change at full exclusion: +13.22%", output)
        self.assertIn("Verify first: 2156121.", output)
