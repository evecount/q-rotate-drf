"""Iterative QAE (IQAE) for VaR / Tail-VaR and exceedance estimation (Mori & Miyamoto 2024)."""

import math
import numpy as np


def estimate_iqae_exceedance(true_p: float, total_shots: int = 2000, seed: int = 303) -> float:
    rng = np.random.default_rng(seed)
    theta = math.asin(math.sqrt(max(1e-9, min(1.0 - 1e-9, true_p))))
    grover_powers = [0, 1, 3, 7]
    shots_per_round = max(1, total_shots // len(grover_powers))
    p_est = true_p
    for k in grover_powers:
        prob_1 = math.sin((2 * k + 1) * theta) ** 2
        obs = rng.binomial(shots_per_round, prob_1) / shots_per_round
        theta_cand = math.asin(math.sqrt(max(0.0, min(1.0, obs)))) / (2 * k + 1)
        p_est = 0.5 * p_est + 0.5 * (math.sin(theta_cand) ** 2)
    return round(float(p_est), 6)
