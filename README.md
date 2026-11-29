# q-rotate-drf

[![q-rotate-drf Solution Explainer Video](docs/banner.png)](https://youtu.be/j8kRkLAWzlg)

**Rotational Born Machines and Amplitude Estimation for Joint-Loss Modelling: Learning Correlated Disaster Tails from Sparse Data**

- **Challenge:** ADB Quantum Innovation Challenge: Joint-Loss Modelling for Disaster Risk Financing
- **Team:** Eve Count (Singapore) — Lead: Gwen Lim (`gwen@evecount.com` / `gwenlynn.lim@gmail.com`) · Singapore Institute of Technology (SIT)
- **Solution Explainer Video (YouTube):** https://youtu.be/j8kRkLAWzlg
- **Team Profile Video (YouTube):** https://youtu.be/7p13es41Mro
- **Anchor Paper:** QAI Ventures, *White Paper: Quantum in Finance* (17 June 2026, Dr Tobias Denzler & Fraser Levick)
- **Prior Work Scope:** `Q-Rotate` (`github.com/evecount/quantum_rotation`) is cited strictly as trapped-ion compiler and simulation-benchmarking experience, not as a proven disaster-loss result; all `q-rotate-drf` claims are measured on simulators at matched sample budgets against the ADB reference targets.

## Executive Summary
Disasters do not respect borders—when a fault line ruptures or a glacial lake bursts, losses ripple across nations in a single breath, leaving the hardest-to-price region of risk almost empty of history. The ADB Kyrgyz Republic and Tajikistan Disaster Relief Bond (US$160M total, US$80M each, 3-year term) captures this fragility in stark numbers: both bonds exhaust in just `0.0032%` of terms, yet that rare joint tail governs the true cost of protection. Classical Gaussian and Archimedean copulas with Monte Carlo flatten these shared extremes, while exact enumeration explodes from `100` annual states at $n=2$ countries to `100,000` at $n=5$.

`q-rotate-drf` models coupled cross-border risk through an **Invariant Core + Rotational Scale Envelope $(\theta, s)$**—anchoring on the invariant bond structure while using rotational angles $\theta$ and scale expansion $s$ to absorb high-variance, outer-end black-swan shocks across sparse records. It implements a reproducible, simulator-only benchmark comparing:
1. **Classical Baselines (`baseline.py`):** Gaussian / Student-$t$ copula + Monte Carlo, scrambled Sobol, stratified sampling, and importance sampling.
2. **MPS / Born Machine Copula (`copula.py`):** Tensor-network copula with bond dimension $\chi$ as regulariser and exact classical sampling.
3. **Qopula Simulator (`qopula.py`):** Zhu et al. (2022, `arXiv:2109.06315`) alternating `RZ`/`RX` rotation drivers and `RXX` entanglers (simulator only).
4. **QUBO Optimiser (`qubo.py`):** Parametric trigger and risk-pool tranche allocation minimising basis risk and capital shortfall.
5. **Iterative QAE (`qae.py`):** Tail-VaR and exceedance probability estimation following Mori & Miyamoto (2024, `arXiv:2404.10624`) and Woerner & Egger (2019).

## Benchmark Targets (Kyrgyz Republic / Tajikistan Bond)
- **Total Bond:** US$160M (US$80M per country, 3-year term; US$70M earthquake + US$10M precipitation sub-limits)
- **Expected Loss:** US$10.06M | **Payout Rate:** 4.414%
- **Loss > US$80M:** 1.205% | **Expected Loss > US$80M:** US$282,355 | **Both Bonds Exhausted:** 0.0032%
- **Scenarios:** `adb-base`, `adb-independent`, `adb-common-shock`, `adb-rain-stress`, `adb-rain-cover`
- **Scaling Inflection:** Exact enumeration scales from 100 annual states ($n=2$) to 100,000 ($n=5$).

## How to Run
```bash
pip install -r requirements.txt
python -m qrotate_drf.benchmark
python -m unittest discover -s tests -v
```

## AI-Tools Disclosure
This repository and its documentation were drafted and structured by Gwen Lim (Eve Count) with AI-assisted coding and editing support (Gemini / Antigravity). All numerical outputs are generated directly by the simulation code in `src/qrotate_drf/` against the ADB reference targets in `data/adb_reference_values.json`.
