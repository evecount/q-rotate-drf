# ADB Quantum Innovation Challenge — Phase 1 Scientific Proposal

**Working Title:** Rotational Born Machines and Amplitude Estimation for Joint-Loss Modelling: Learning Correlated Disaster Tails from Sparse Data  
**Team:** Eve Count Quantum Systems (Singapore) — Gwendalynn Lim (Lead)  
**Track:** QAI Ventures & AWS Track · Phase 1 Submission  

---

## 1. Problem & Approach (25%)

### 1.1 Challenge & Benchmark Instrument
Disaster risk financing across developing member countries depends on accurately pricing joint extreme-event losses across borders where historical records are capped at **30–50 years** of high-quality data. We anchor our Phase 1 benchmark on the **Kyrgyz Republic / Tajikistan Disaster Relief Bond** (May 2026):
- **Total Bond Size:** US$160M (US$80M per country, 3-year term)
- **Peril Sub-Limits & Cadence:** US$70M earthquake (**quarterly** step accumulation, 4×/year) and US$10M precipitation (**annual**)
- **Expected Annual Loss (Target):** US$10.06M | **Payout Rate:** 4.414% (both countries)
- **Tail Attachment Risk (Loss > US$80M):** 1.205% | **Both Bonds Exhausted:** 0.0032% (~3 in 100,000)

### 1.2 The State-Space Scaling Inflection
Exact state-space enumeration scales from **100 annual states at $n=2$** countries to **100,000 annual states at $n=5$** countries, making brute-force enumeration intractable for multi-country regional risk pooling and making tail-accurate sampling essential.

### 1.3 Proposed Hybrid Quantum & Quantum-Inspired Stack
Classical Gaussian and Student-$t$ copulas impose rigid tail symmetry and fixed-scale assumptions that break under sparse records (30–50 years) and sudden black-swan variance. Our core insight is an **Invariant Core + Rotational Scale Envelope $(\theta, s)$**: we anchor on the invariant structural relationship between adjacent countries' bond payoffs while using **rotational parameters $\theta$** (to align coupled regimes between Country A and Country B across contingency states) and **scale expansion $s$** (to expand the outer-end envelope and absorb high-variance tail shocks without distorting the core). We implement this through a three-pillar hybrid architecture:
1. **Layer 1 — Rotational Born Machine / MPS Copula:** Learns non-linear joint-loss dependencies from sparse data using `RZ`/`RX` single-qubit rotations and `RXX` entangling layers (Zhu et al., 2022, `arXiv:2109.06315`).
2. **Layer 2 — QUBO Tranche & Parametric Trigger Optimiser:** Formulates regional risk-pooling tranche allocation and parametric payout trigger selection as a Quadratic Unconstrained Binary Optimization (QUBO) problem to minimize basis risk and capital shortfall.
3. **Layer 3 — Iterative Quantum Amplitude Estimation (IQAE) Tail-VaR Benchmark:** Evaluates Value-at-Risk (VaR) and Tail-VaR (TVaR) on Qiskit Aer and AWS Braket against classical Monte Carlo (`arXiv:2404.10624`; Woerner & Egger, 2019, `arXiv:1806.06893`).

---

## 2. Technical Rigor & Classical Baselines (20%)

Every model is evaluated on **identical synthetic scenarios and targets** (`adb-base`, `adb-independent`, `adb-common-shock`, `adb-rain-stress`, `adb-rain-cover`) against:
- **Gaussian Copula + Standard Monte Carlo**
- **Student-$t$ Copula ($\text{df}=4$) + Standard Monte Carlo**
- **The Challenge Brief's Remaining Classical Baselines** — **Scrambled Sobol QMC**, **Stratified Sampling**, and **Importance Sampling** — already implemented and executed at matched budgets in `src/qrotate_drf/benchmark.py` (with official ADB dataset parity scheduled for Phase 2).

We do not claim quantum advantage in Phase 1; instead, we establish a reproducible head-to-head parity harness measuring Expected Loss, $\text{VaR}_{95}$, $\text{TVaR}_{95}$, tail exceedance $P(\text{Loss} > \text{US\$80M})$, basis risk, and compute cost.

---

## 3. Proof of Concept — Phase 1 Lightweight Prototype (20%)

We built and executed a self-contained, reproducible Python prototype (`src/qrotate_drf/benchmark.py`, results saved in `benchmark_sample_output.json`) simulating a 35-year sparse historical sample drawn from a 100,000-year correlated disaster-loss testbed (`adb-base` calibrated to US$10.06M expected loss):

| Model / Estimator | Expected Loss (US$M) | $\text{VaR}_{95}$ (US$M) | $\text{TVaR}_{95}$ (US$M) | $P(\text{Loss} > \text{\$80M})$ | Notes |
|---|---:|---:|---:|---:|---|
| **Ground Truth (`adb-base`, 100k yrs)** | 10.0600 | 29.6104 | 78.8793 | 0.01266 | Calibrated testbed |
| **Gaussian Copula + MC** | 9.7516 | 28.6321 | 37.1085 | 0.00000 | Empirical quantile cap |
| **Student-$t$ ($\text{df}=4$) + MC** | 9.5348 | 28.3473 | 38.2672 | 0.00000 | Empirical quantile cap |
| **Scrambled Sobol QMC** | 9.5965 | 26.6992 | 30.2610 | 0.00000 | Empirical quantile cap |
| **Stratified Sampling** | 9.5934 | 26.6674 | 30.2423 | 0.00000 | Empirical quantile cap |
| **Importance Sampling** | **10.0479** | 46.5998 | 48.3058 | 0.00000 | Closest EL to 10.06 target |
| **MPS Born Copula ($\chi=4$)** | 9.2163 | 27.2590 | 36.1574 | 0.00000 | Exact classical sampling |
| **Qopula Simulator (4q)** | 9.5359 | 27.5740 | 33.1775 | 0.00000 | KL = 0.02158 (24 params) |
| **IQAE Tail Estimator (2,000 shots)** | — | — | — | **0.011073** | Grover powers $k \in \{0,1,3,7\}$ |

- **QUBO Tranche Optimiser Result:** Selected triggers `[35.0, 55.0, 85.0]` US$M, allocating **US$80.0M** capital (`QUBO energy = 22.07`).
- **Testbed Calibration Note:** The synthetic `adb-base` 100k-year testbed is intentionally conservative in the extreme far tail (`both_bonds_exhausted = 0.359%` vs. `0.0032%` in the brief; `EL > $80M = $1,174,122.4` vs. `$282,355`) to stress-test rare-event sensitivity before onboarding the official ADB dataset.
- **Honest Diagnostic Finding:** Under 35 sparse training years with pure empirical quantile marginals, *all* copula and sampling models underestimate $\text{TVaR}_{95}$ and cap $P(\text{Loss} > \text{\$80M})$ at `0.0` because no sample exceeds the historical maximum, while Importance Sampling achieves the closest Expected Loss (`10.0479` US$M). This directly motivates integrating Generalized Pareto (EVT) tail marginals with the Rotational Scale Envelope (`src/qrotate_drf/envelope.py`) in Phase 2.

---

## 4. Resource Estimation, AWS Credit Request & Error Mitigation (10%)

Explicit quantum and classical resource accounting for Qiskit Aer and **Amazon Braket** (`SV1`, `TN1`, `IonQ`):

| Component | Qubits | Circuit Depth | Two-Qubit Gates | Shots & Error Mitigation | Target Backend |
|---|---|---|---|---|---|
| **Born Machine Copula ($n=2 \to n=5$)** | 4 qubits ($n=2$) $\to$ 10 qubits ($n=5$) | 12 ($n=2$) $\to$ 24 ($n=5$) | 8 `RXX` ($n=2$) $\to$ 22 `RXX` ($n=5$) | 2,000 shots/iter + readout calibration | Qiskit Aer / Amazon Braket SV1 & IonQ |
| **QUBO Pool Optimiser** | 6 binary vars ($p=2$ QAOA) | 10 | 30 `ZZ` entanglers | 1,024 shots + ZNE (scale 1, 3) | Qiskit Aer / Braket TN1 / Classical Annealer |
| **IQAE Tail-VaR Estimator** | 5 loss + 1 ancilla = 6 qubits | 18 – 64 (Grover $k=0..7$) | 42 – 140 `CX` | 2,000 shots total (500/round), IQAE depth cut | Qiskit Aer / Amazon Braket |

- **Phase 2 AWS Credit Justification:** We request AWS credits for **Amazon Braket `SV1` (statevector)** and **`TN1` (tensor-network)** managed simulators to scale $n=2 \to n=5$ (`100` to `100,000` states), **GPU instances** for EVT + MPS training across all 5 scenarios, and small-shot **IonQ trapped-ion QPU** validation runs with error mitigation.
- **Mechanistic Interpretability & Fallback:** Every layer is white-box interpretable (SVD bond dimension $\chi$, explicit copula probabilities, and QUBO basis-risk penalty weights). If QPU hardware noise exceeds the IQAE depth budget, execution falls back cleanly to exact MPS tensor-network sampling on CPU/GPU.

---

## 5. Phase 2 Work Plan (15%)

1. **30 Nov – 20 Dec 2026 (Baselines & MPS/EVT):** Onboard the official ADB benchmark dataset and verify all four classical baselines; pair the Rotational Born Machine and $(\theta, s)$ envelope with EVT tail marginals on Amazon Braket (`SV1`/`TN1`).
2. **21 Dec 2026 – 22 Jan 2027 (QUBO & QAE at $n=5+$):** Scale from the $n=2$ Kyrgyz–Tajik bond to $n=5+$ multi-country regional risk pooling (100,000+ states) with full ZNE/readout mitigation, IonQ QPU validation, and classical MPS fallback parity.
3. **25 Jan 2027 (Finalist Pitch):** Present validated prototype and business case for US$20,000 seed funding.

---

## 6. Team Skills & Engineering Discipline (10%)

- **Gwendalynn Lim (Lead, Eve Count Quantum Systems):** B.Sc. (Hons) Applied Computing at SIT via the CSM stackable micro-credential pathway (first micro-credential, Deep Learning Forecasting, completed Sep 2026; degree in progress), Advanced ML & AI SCTP (NTU), Microsoft AICO 2026 Gold Winner, IEEE Guest Lecturer, and `WiT@NTU` Mentor. Prior M&A Advisory Executive at BDO Stoy Hayward (2008–2009: financial due diligence & quantitative risk valuation).
- **Compiler & Benchmarking Pedigree:** Prior `Q-Rotate` work (`github.com/evecount/quantum_rotation`, 9-qubit and 17-qubit `pytket`/`Guppy` RUS trapped-ion compilation, 0 SWAPs) is cited strictly as trapped-ion compiler and simulation-benchmarking experience—not as a proven disaster-loss result. All `q-rotate-drf` claims are measured on simulators at matched sample budgets against the ADB reference targets.

---

## References
1. ADB Quantum Innovation Challenge Portal & Rules: `https://challenges.adb.org/en/challenges/quantum-joint-loss-challenge`
2. Zhu et al. (2022), *Generative quantum learning of joint probability distribution functions* (`arXiv:2109.06315`)
3. *Quantum algorithm for copula-based risk aggregation using quantum Monte Carlo integration* (`arXiv:2404.10624`)
4. Woerner & Egger (2019), *Quantum Risk Analysis*, npj Quantum Information (`arXiv:1806.06893`)
