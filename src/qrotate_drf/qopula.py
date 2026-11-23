"""
Zhu et al. (2022) qopula Quantum Circuit Born Machine (arXiv:2109.06315).
Alternating RZ/RX rotation drivers and RXX entanglers (simulator only).
"""

import math
import numpy as np
from scipy import stats
from scipy.optimize import minimize


def _rx(theta: float) -> np.ndarray:
    c, s = math.cos(theta / 2.0), math.sin(theta / 2.0)
    return np.array([[c, -1j * s], [-1j * s, c]], dtype=np.complex128)


def _rz(theta: float) -> np.ndarray:
    return np.array([[np.exp(-0.5j * theta), 0], [0, np.exp(0.5j * theta)]], dtype=np.complex128)


def _rxx(theta: float) -> np.ndarray:
    c, s = math.cos(theta / 2.0), math.sin(theta / 2.0)
    return np.array([
        [c, 0, 0, -1j * s],
        [0, c, -1j * s, 0],
        [0, -1j * s, c, 0],
        [-1j * s, 0, 0, c],
    ], dtype=np.complex128)


def _apply_1q(state: np.ndarray, gate: np.ndarray, qubit: int, n_qubits: int) -> np.ndarray:
    psi = state.reshape([2] * n_qubits)
    psi = np.moveaxis(np.tensordot(gate, psi, axes=([1], [qubit])), 0, qubit)
    return psi.reshape(-1)


def _apply_2q(state: np.ndarray, gate: np.ndarray, q0: int, q1: int, n_qubits: int) -> np.ndarray:
    psi = state.reshape([2] * n_qubits)
    perm = [q0, q1] + [i for i in range(n_qubits) if i not in (q0, q1)]
    psi_t = gate @ np.transpose(psi, perm).reshape(4, -1)
    return np.transpose(psi_t.reshape([2] * n_qubits), np.argsort(perm)).reshape(-1)


def qopula_probs(params: np.ndarray, n_qubits: int = 4, layers: int = 2) -> np.ndarray:
    state = np.zeros(2 ** n_qubits, dtype=np.complex128)
    state[0] = 1.0
    p_idx = 0
    for _ in range(layers):
        for q in range(n_qubits):
            state = _apply_1q(state, _rz(float(params[p_idx])), q, n_qubits)
            state = _apply_1q(state, _rx(float(params[p_idx + 1])), q, n_qubits)
            p_idx += 2
        for q in range(n_qubits - 1):
            state = _apply_2q(state, _rxx(float(params[p_idx])), q, q + 1, n_qubits)
            p_idx += 1
        state = _apply_2q(state, _rxx(float(params[p_idx])), 0, 2, n_qubits)
        p_idx += 1
    probs = np.abs(state) ** 2
    return probs / np.sum(probs)


def fit_and_sample_qopula(train_l1: np.ndarray, train_l2: np.ndarray, n_sim: int = 10_000, seed: int = 202):
    rng = np.random.default_rng(seed)
    n_qubits, layers, bins = 4, 2, 4
    u1 = (stats.rankdata(train_l1) - 0.5) / len(train_l1)
    u2 = (stats.rankdata(train_l2) - 0.5) / len(train_l2)
    b1 = np.clip((u1 * bins).astype(int), 0, bins - 1)
    b2 = np.clip((u2 * bins).astype(int), 0, bins - 1)

    emp = np.full(bins ** 2, 1e-3, dtype=np.float64)
    for i, j in zip(b1, b2):
        emp[i * bins + j] += 1.0
    emp /= np.sum(emp)

    n_params = layers * (2 * n_qubits + (n_qubits - 1) + 1)
    init = rng.uniform(-math.pi, math.pi, size=n_params)
    res = minimize(
        lambda th: float(np.sum(emp * np.log(emp / np.clip(qopula_probs(th, n_qubits, layers), 1e-9, 1.0)))),
        init,
        method="COBYLA",
        options={"maxiter": 120},
    )
    probs = qopula_probs(res.x, n_qubits, layers)
    idx = rng.choice(len(probs), size=n_sim, p=probs)
    sim_u1 = (idx // bins + rng.uniform(size=n_sim)) / bins
    sim_u2 = (idx % bins + rng.uniform(size=n_sim)) / bins
    return (
        np.quantile(train_l1, np.clip(sim_u1, 1e-4, 1 - 1e-4)),
        np.quantile(train_l2, np.clip(sim_u2, 1e-4, 1 - 1e-4)),
        {"kl_divergence": round(float(res.fun), 5), "n_qubits": n_qubits, "n_params": n_params},
    )
