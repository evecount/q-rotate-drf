"""
MPS / Born Machine Copula (quantum-inspired tensor-network copula).
Uses bond dimension chi as a regulariser and provides exact classical sampling.
"""

import numpy as np
from scipy import stats


class MPSBornCopula:
    """Two-site / multi-site SVD-truncated MPS copula with exact sampling."""

    def __init__(self, bins_per_country: int = 8, bond_dim: int = 4):
        self.bins = bins_per_country
        self.bond_dim = bond_dim
        self.probs_2d = None

    def fit(self, train_l1: np.ndarray, train_l2: np.ndarray, smoothing: float = 1e-3):
        n = len(train_l1)
        u1 = (stats.rankdata(train_l1) - 0.5) / n
        u2 = (stats.rankdata(train_l2) - 0.5) / n
        b1 = np.clip((u1 * self.bins).astype(int), 0, self.bins - 1)
        b2 = np.clip((u2 * self.bins).astype(int), 0, self.bins - 1)

        hist = np.full((self.bins, self.bins), smoothing, dtype=np.float64)
        for i, j in zip(b1, b2):
            hist[i, j] += 1.0
        psi = np.sqrt(hist / np.sum(hist))

        # SVD truncation at bond dimension chi (regularises sparse joint tails)
        u, s, vt = np.linalg.svd(psi, full_matrices=False)
        chi = min(self.bond_dim, len(s))
        psi_mps = (u[:, :chi] * s[:chi]) @ vt[:chi, :]
        probs = np.abs(psi_mps) ** 2
        self.probs_2d = probs / np.sum(probs)
        return self

    def sample(self, train_l1: np.ndarray, train_l2: np.ndarray, n_sim: int = 10_000, seed: int = 201):
        rng = np.random.default_rng(seed)
        flat = self.probs_2d.ravel()
        idx = rng.choice(len(flat), size=n_sim, p=flat)
        sb1, sb2 = idx // self.bins, idx % self.bins
        u1 = (sb1 + rng.uniform(0.0, 1.0, size=n_sim)) / self.bins
        u2 = (sb2 + rng.uniform(0.0, 1.0, size=n_sim)) / self.bins
        return np.quantile(train_l1, np.clip(u1, 1e-4, 1 - 1e-4)), np.quantile(train_l2, np.clip(u2, 1e-4, 1 - 1e-4))
