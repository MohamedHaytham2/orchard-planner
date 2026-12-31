"""Tests for the block arithmetic."""

import unittest

import orchard as O


class GeometryTest(unittest.TestCase):
    def test_trees_per_hectare(self):
        self.assertAlmostEqual(O.trees_per_hectare(6, 4), 10000 / 24, places=6)
        self.assertAlmostEqual(O.trees_per_hectare(5, 5), 400.0)

    def test_spacing_must_be_positive(self):
        with self.assertRaises(ValueError):
            O.trees_per_hectare(0, 4)

    def test_block_counts_whole_trees_only(self):
        self.assertEqual(O.trees_in_block(60, 80, 6, 4), {"rows": 10, "per_row": 20, "trees": 200})
        # a 65 m width fits ten 6 m rows, with 5 m left over
        self.assertEqual(O.trees_in_block(65, 80, 6, 4)["rows"], 10)

    def test_canopy_cover_is_capped(self):
        self.assertEqual(O.canopy_cover(1000, 5, 100), 1.0)
        self.assertAlmostEqual(O.canopy_cover(200, 1.8, 4800), 200 * 3.141592653589793 * 3.24 / 4800, places=6)

    def test_yield_band(self):
        self.assertEqual(O.yield_band(200, 20, 35), {"low_kg": 4000, "high_kg": 7000})
        with self.assertRaises(ValueError):
            O.yield_band(10, 35, 20)


class HeatTest(unittest.TestCase):
    def test_gdd_ignores_days_below_base(self):
        self.assertEqual(O.growing_degree_days([5, 10, 15, 20], 10), 15.0)
        self.assertEqual(O.growing_degree_days([], 10), 0.0)

    def test_harvest_day_is_first_crossing(self):
        self.assertEqual(O.harvest_window([20] * 30, 10, 55), {"day": 6, "gdd": 60.0})

    def test_harvest_returns_none_when_never_reached(self):
        self.assertIsNone(O.harvest_window([12] * 30, 10, 1000))

    def test_plan_is_consistent(self):
        out = O.plan(60, 80, 6, 4, 1.8, 20, 35, [22] * 200, 10, 1400)
        self.assertEqual(out["trees"], 200)
        self.assertAlmostEqual(out["low_kg"], 4000.0)
        self.assertAlmostEqual(out["trees_per_hectare"], 416.7)
        self.assertEqual(out["harvest_day"], 117)


if __name__ == "__main__":
    unittest.main()
