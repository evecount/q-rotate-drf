"""QUBO parametric trigger & risk-pool tranche optimiser."""

import numpy as np
from .baseline import TARGET_PAYOUT_RATE


def solve_qubo_tranche_allocation(s1: np.ndarray, s2: np.ndarray):
    joint = s1 + s2
    triggers_m = np.array([35.0, 45.0, 55.0, 65.0, 75.0, 85.0])
    tranches_m = np.array([25.0, 30.0, 35.0, 40.0, 30.0, 20.0])
    n_vars = len(triggers_m)

    best_x, best_energy = None, float("inf")
    for mask in range(1, 1 << n_vars):
        x = np.array([(mask >> i) & 1 for i in range(n_vars)], dtype=float)
        allocated = float(np.dot(x, tranches_m))
        mean_trig = float(np.mean(triggers_m[x > 0.5]))
        payout_prob = float(np.mean(joint > mean_trig))
        energy = abs(payout_prob - TARGET_PAYOUT_RATE) * 500.0 + 0.08 * (allocated - 80.0) ** 2
        if energy < best_energy:
            best_energy, best_x = energy, x

    return {
        "selected_triggers_m": triggers_m[best_x > 0.5].tolist(),
        "allocated_capital_m": float(np.dot(best_x, tranches_m)),
        "qubo_energy": round(best_energy, 4),
    }
