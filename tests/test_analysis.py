import unittest

from ripplelab.analysis import (
    difference_in_means,
    interference_diagnostic,
    sample_ratio_mismatch,
)


class AnalysisTests(unittest.TestCase):
    def test_difference_in_means_uses_assigned_users(self):
        rows = [
            {"assigned": False, "outcome": 0},
            {"assigned": False, "outcome": 1},
            {"assigned": True, "outcome": 1},
            {"assigned": True, "outcome": 1},
        ]
        result = difference_in_means(rows)
        self.assertAlmostEqual(result["estimate"], 0.5)
        self.assertEqual(result["control_n"], 2)
        self.assertEqual(result["treatment_n"], 2)

    def test_interference_diagnostic_compares_control_exposure(self):
        rows = [
            {"assigned": False, "treated_neighbor_share": 0.0, "outcome": 0},
            {"assigned": False, "treated_neighbor_share": 0.0, "outcome": 0},
            {"assigned": False, "treated_neighbor_share": 0.5, "outcome": 1},
            {"assigned": False, "treated_neighbor_share": 0.5, "outcome": 1},
            {"assigned": True, "treated_neighbor_share": 0.2, "outcome": 1},
        ]
        result = interference_diagnostic(rows, threshold=0.25)
        self.assertEqual(result["unexposed_control_n"], 2)
        self.assertEqual(result["exposed_control_n"], 2)
        self.assertAlmostEqual(result["observed_spillover_difference"], 1.0)

    def test_sample_ratio_mismatch_flags_large_imbalance(self):
        result = sample_ratio_mismatch([True] * 80 + [False] * 20, expected_treatment_share=0.5)
        self.assertTrue(result["flagged"])
        self.assertAlmostEqual(result["observed_treatment_share"], 0.8)


if __name__ == "__main__":
    unittest.main()
