"""
Classical baselines for ADB joint-loss modelling:
- Gaussian Copula + Monte Carlo
- Student-t Copula (df=4) + Monte Carlo
- Scrambled Sobol quasi-Monte Carlo
- Stratified sampling
- Importance sampling (exponential tilting toward joint tail)
"""

import numpy as np
from scipy import stats
from scipy.stats import qmc

TARGET_EXPECTED_LOSS_M = 10.06
TARGET_PAYOUT_RATE = 0.04414


def generate_scenario_losses(scenario: str, n_years: int, seed: int = 42):
    """Generate 2-country joint-loss samples calibrated to ADB scenario regimes."""
    rng = np.random.default_rng(seed)
    cfg = {
        "adb-base": (2.3, 1.0, 12.0),
        "adb-independent": (2.6, 0.0, 0.0),
        "adb-common-shock": (2.0, 1.4, 16.0),
        "adb-rain-stress": (2.2, 1.15, 13.5),
        "adb-rain-cover": (2.3, 1.05, 12.5),
    }
    pareto_a, shared_w, tail_k = cfg.get(scenario, cfg["adb-base"])
    z_shared = rng.pareto(a=pareto_a, size=n_years) * shared_w
    eps_kgz = rng.lognormal(mean=0.6, sigma=0.75, size=n_years)
    eps_tjk = rng.lognormal(mean=0.6, sigma=0.75, size=n_years)

    tail_boost = np.where(z_shared > 1.8, tail_k * (z_shared - 1.5), 0.0)
    l1 = 1.6 * eps_kgz + 2.4 * z_shared + tail_boost
    l2 = 1.5 * eps_tjk + 2.3 * z_shared + 0.95 * tail_boost
    scale = TARGET_EXPECTED_LOSS_M / np.mean(l1 + l2)
    return l1 * scale, l2 * scale


def evaluate_five_targets(l1: np.ndarray, l2: np.ndarray, weights: np.ndarray | None = None):
    """Evaluate the 5 ADB focus targets on joint losses (or weighted IS samples)."""
    joint = l1 + l2
    w = np.ones_like(joint) / len(joint) if weights is None else weights / np.sum(weights)
    el = float(np.sum(w * joint))
    prob_gt_80 = float(np.sum(w * (joint > 80.0)))
    both_exhausted = float(np.sum(w * ((l1 >= 80.0) & (l2 >= 80.0))))
    excess_80 = np.maximum(0.0, joint - 80.0)
    el_above_80_usd = float(np.sum(w * excess_80) * 1_000_000.0)

    order = np.argsort(joint)
    cdf = np.cumsum(w[order])
    var_95 = float(joint[order[np.searchsorted(cdf, 0.95, side="left")]])
    tail = joint >= var_95
    tvar_95 = float(np.sum(w[tail] * joint[tail]) / max(1e-12, np.sum(w[tail])))
    return {
        "expected_loss_m": round(el, 4),
        "var_95_m": round(var_95, 4),
        "tvar_95_m": round(tvar_95, 4),
        "prob_gt_80m": round(prob_gt_80, 5),
        "el_above_80m_usd": round(el_above_80_usd, 1),
        "both_bonds_exhausted_prob": round(both_exhausted, 6),
    }


def sample_gaussian_copula(train_l1, train_l2, n_sim: int = 10_000, seed: int = 101):
    rng = np.random.default_rng(seed)
    n = len(train_l1)
    z1 = stats.norm.ppf((stats.rankdata(train_l1) - 0.5) / n)
    z2 = stats.norm.ppf((stats.rankdata(train_l2) - 0.5) / n)
    rho = np.clip(np.corrcoef(z1, z2)[0, 1], -0.95, 0.95)
    sim_u = stats.norm.cdf(rng.multivariate_normal([0.0, 0.0], [[1.0, rho], [rho, 1.0]], size=n_sim))
    return np.quantile(train_l1, sim_u[:, 0]), np.quantile(train_l2, sim_u[:, 1])


def sample_t_copula(train_l1, train_l2, df: int = 4, n_sim: int = 10_000, seed: int = 102):
    rng = np.random.default_rng(seed)
    n = len(train_l1)
    t1 = stats.t.ppf((stats.rankdata(train_l1) - 0.5) / n, df=df)
    t2 = stats.t.ppf((stats.rankdata(train_l2) - 0.5) / n, df=df)
    rho = np.clip(np.corrcoef(t1, t2)[0, 1], -0.95, 0.95)
    g = rng.multivariate_normal([0.0, 0.0], [[1.0, rho], [rho, 1.0]], size=n_sim)
    chi2 = rng.chisquare(df, size=n_sim)[:, None]
    sim_u = stats.t.cdf(g / np.sqrt(chi2 / df), df=df)
    return np.quantile(train_l1, sim_u[:, 0]), np.quantile(train_l2, sim_u[:, 1])


def sample_sobol_copula(train_l1, train_l2, n_sim: int = 8192, seed: int = 103):
    m = int(np.ceil(np.log2(max(2, n_sim))))
    u = qmc.Sobol(d=2, scramble=True, seed=seed).random_base2(m=m)[:n_sim]
    return np.quantile(train_l1, np.clip(u[:, 0], 1e-4, 1 - 1e-4)), np.quantile(train_l2, np.clip(u[:, 1], 1e-4, 1 - 1e-4))


def sample_stratified_copula(train_l1, train_l2, n_sim: int = 10_000, seed: int = 104):
    rng = np.random.default_rng(seed)
    k = int(math.sqrt(n_sim)) if "math" in globals() else int(np.sqrt(n_sim))
    grid_i, grid_j = np.meshgrid(np.arange(k), np.arange(k))
    u1 = (grid_i.ravel() + rng.uniform(size=k * k)) / k
    u2 = (grid_j.ravel() + rng.uniform(size=k * k)) / k
    return np.quantile(train_l1, u1), np.quantile(train_l2, u2)


def sample_importance_tilted(train_l1, train_l2, n_sim: int = 10_000, seed: int = 105):
    rng = np.random.default_rng(seed)
    joint = train_l1 + train_l2
    tilt = np.exp(0.03 * np.minimum(joint, 120.0))
    p = tilt / np.sum(tilt)
    idx = rng.choice(len(train_l1), size=n_sim, p=p)
    weights = (1.0 / len(train_l1)) / p[idx]
    return train_l1[idx], train_l2[idx], weights
