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
