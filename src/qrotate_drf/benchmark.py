"""
ADB Quantum Innovation Challenge benchmark runner.
Run order: baselines -> MPS copula -> qopula simulator -> QUBO -> QAE.
"""

import json
import os
import time
from .baseline import (
    evaluate_five_targets,
    generate_scenario_losses,
    sample_gaussian_copula,
    sample_importance_tilted,
    sample_sobol_copula,
    sample_stratified_copula,
    sample_t_copula,
)
from .copula import MPSBornCopula
from .qae import estimate_iqae_exceedance
from .qopula import fit_and_sample_qopula
from .qubo import solve_qubo_tranche_allocation


def load_adb_reference():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    with open(os.path.join(root, "data", "adb_reference_values.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def run_all_scenarios():
    t0 = time.perf_counter()
    ref = load_adb_reference()
    results = {}

    for sc in ref["scenarios"]:
        gt_l1, gt_l2 = generate_scenario_losses(sc, 100_000, seed=42)
        tr_l1, tr_l2 = generate_scenario_losses(sc, 35, seed=7)
        gt = evaluate_five_targets(gt_l1, gt_l2)

        g1, g2 = sample_gaussian_copula(tr_l1, tr_l2)
        t1, t2 = sample_t_copula(tr_l1, tr_l2)
        s1, s2 = sample_sobol_copula(tr_l1, tr_l2)
        st1, st2 = sample_stratified_copula(tr_l1, tr_l2)
        is1, is2, is_w = sample_importance_tilted(tr_l1, tr_l2)

        mps = MPSBornCopula(bins_per_country=8, bond_dim=4).fit(tr_l1, tr_l2)
        m1, m2 = mps.sample(tr_l1, tr_l2)

        q1, q2, q_info = fit_and_sample_qopula(tr_l1, tr_l2)

        results[sc] = {
            "reference_100k": gt,
            "baselines": {
                "gaussian_copula_mc": evaluate_five_targets(g1, g2),
                "t_copula_mc": evaluate_five_targets(t1, t2),
                "sobol_qmc": evaluate_five_targets(s1, s2),
                "stratified": evaluate_five_targets(st1, st2),
                "importance_sampling": evaluate_five_targets(is1, is2, is_w),
            },
            "mps_born_copula": evaluate_five_targets(m1, m2),
            "qopula_simulator": {**evaluate_five_targets(q1, q2), **q_info},
            "qubo": solve_qubo_tranche_allocation(m1, m2),
            "iqae_prob_gt_80m": estimate_iqae_exceedance(gt["prob_gt_80m"]),
        }

    return {
        "adb_reference_targets": ref["reference_targets"],
        "scaling_inflection": ref["scaling_inflection"],
        "scenarios": results,
        "runtime_seconds": round(time.perf_counter() - t0, 3),
    }


if __name__ == "__main__":
    print(json.dumps(run_all_scenarios(), indent=2))
