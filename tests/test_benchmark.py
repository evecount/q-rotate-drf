import unittest
import numpy as np
from qrotate_drf.benchmark import load_adb_reference, run_all_scenarios
from qrotate_drf.envelope import rotational_scale_envelope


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

    def test_rotational_scale_envelope_preserves_core(self):
        core = np.array([2.0, 5.0, 10.0, 25.0, 90.0])
        out = rotational_scale_envelope(core, theta=0.8, scale_s=1.2, fairness_cap=2.0)
        self.assertEqual(out[0], core[0])
        self.assertEqual(out[2], core[2])
        self.assertGreater(out[-1], core[-1])


if __name__ == "__main__":
    unittest.main()
