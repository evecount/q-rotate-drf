"""
Invariant Core + Rotational Scale Envelope (theta, s) for High-Variance Tail Absorption.
Keeps the inner bond core trajectory invariant between Country A and Country B while
rotating phase (theta) and scaling the outer-dimension envelope (s) within a pre-weighted
fairness deviance band across situational event regimes.
"""

import math
import numpy as np


def rotational_scale_envelope(
    core_losses: np.ndarray,
    theta: float,
    scale_s: float = 1.0,
    fairness_cap: float = 2.5,
) -> np.ndarray:
    """
    Apply a bounded rotational scale envelope (theta, s) around the invariant core:
    - Preserves the inner core mean/direction when |loss - median| is small.
    - Expands outer-end tail deviations smoothly via sin^2(theta) * scale_s,
      clamped within the pre-weighted `fairness_cap` deviance band.
    """
    median_core = float(np.median(core_losses))
    dev = core_losses - median_core
    gain = 1.0 + min(fairness_cap, abs(scale_s) * (math.sin(theta) ** 2))
    outer_mask = dev > 0.0
    adjusted = core_losses.copy()
    adjusted[outer_mask] = median_core + dev[outer_mask] * gain
    return adjusted
