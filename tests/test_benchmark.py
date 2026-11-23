import unittest
from qrotate_drf.benchmark import load_adb_reference, run_all_scenarios


class TestADBBenchmark(unittest.TestCase):
    def test_adb_reference_values_loaded(self):
        ref = load_adb_reference()
        self.assertEqual(ref["bond_total_m"], 160.0)
        self.assertEqual(ref["bond_per_country_m"], 80.0)
        self.assertAlmostEqual(ref["reference_targets"]["expected_loss_m"], 10.06, places=2)
        self.assertAlmostEqual(ref["reference_targets"]["both_bonds_exhausted_prob"], 0.000032, places=6)
        self.assertEqual(len(ref["scenarios"]), 5)

    def test_all_five_scenarios_run(self):
        out = run_all_scenarios()
        self.assertEqual(set(out["scenarios"].keys()), {
            "adb-base", "adb-independent", "adb-common-shock", "adb-rain-stress", "adb-rain-cover"
        })
        for sc, data in out["scenarios"].items():
            self.assertIn("gaussian_copula_mc", data["baselines"])
            self.assertIn("importance_sampling", data["baselines"])
            self.assertGreater(data["qubo"]["allocated_capital_m"], 0.0)
            self.assertGreaterEqual(data["iqae_prob_gt_80m"], 0.0)


if __name__ == "__main__":
    unittest.main()
