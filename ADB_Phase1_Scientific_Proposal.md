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

Every model is evaluated on **identical synthetic scenarios and targets** against:
- **Gaussian Copula + Standard Monte Carlo**
- **Student-$t$ Copula ($\text{df}=4$) + Standard Monte Carlo**
- **The Challenge Brief's Four Classical Baselines** (to be run with matched sample budgets on the Fair Data Use Agreement dataset in Phase 2).

We do not claim quantum advantage in Phase 1; instead, we establish a reproducible head-to-head parity harness measuring Expected Loss, $\text{VaR}_{95}$, $\text{TVaR}_{95}$, tail exceedance $P(\text{Loss} > \text{US\$80M})$, basis risk, and compute cost.

---

## 3. Proof of Concept — Phase 1 Lightweight Prototype (20%)

We built and executed a self-contained, reproducible Python prototype ([adb_joint_loss_prototype.py](file:///C:/Users/User/Desktop/ADB/prototype/adb_joint_loss_prototype.py)) simulating a 35-year sparse historical sample drawn from a 100,000-year correlated disaster-loss testbed calibrated to US$10.06M expected loss (`runtime: 0.907s` on CPU):

| Model / Estimator | Expected Loss (US$M) | $\text{VaR}_{95}$ (US$M) | $\text{TVaR}_{95}$ (US$M) | $P(\text{Loss} > \text{\$80M})$ | Notes |
|---|---:|---:|---:|---:|---|
| **Ground Truth (100k yrs)** | 10.0600 | 29.6062 | 78.8793 | 0.01266 | Calibrated testbed |
| **Gaussian Copula + MC** | 9.7516 | 28.6142 | 37.1085 | 0.00000 | Empirical quantile cap |
| **Student-$t$ ($\text{df}=4$) + MC** | 9.5348 | 28.3262 | 38.2672 | 0.00000 | Empirical quantile cap |
| **Rotational Born Machine (4q)** | 9.6145 | 27.6417 | 32.3931 | 0.00000 | KL = 0.03024 (24 params, 140 iters) |
| **IQAE Tail Estimator (2,000 shots)** | — | — | — | **0.01117** | Grover powers $k \in \{0,1,3,7\}$ |

- **QUBO Tranche Optimiser Result:** Selected triggers `[35.0, 55.0, 85.0]` US$M, allocating **US$80.0M** capital (`QUBO energy = 22.07`).
- **Honest Diagnostic Finding:** Under 35 sparse training years with pure empirical quantile marginals, *all three* copula samplers underestimate $\text{TVaR}_{95}$ and cap $P(\text{Loss} > \text{\$80M})$ at `0.0` because no sample exceeds the historical maximum. This directly motivates integrating Generalized Pareto (EVT) tail marginals with the Born Machine copula in Phase 2.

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

1. **Immediate (24–29 Nov 2026):** Confirm portal deadline status, sign Fair Data Use Agreement if dataset-gated, and submit Phase 1 package (proposal, prototype repo, pitch deck, 2m15s video).
2. **30 Nov – 20 Dec 2026 (Baselines & MPS/EVT):** Run the brief's four classical baselines on the official ADB dataset; pair the Rotational Born Machine with EVT tail marginals on AWS Braket.
3. **21 Dec 2026 – 22 Jan 2027 (QUBO & QAE at $n=5+$):** Scale from the $n=2$ Kyrgyz–Tajik bond to $n=5+$ multi-country regional risk pooling (100,000+ states) with full ZNE/readout mitigation and classical fallback parity.
4. **25 Jan 2027 (Finalist Pitch):** Present validated prototype and business case for US$20,000 seed funding.

---

## 6. Team Skills & Engineering Discipline (10%)

- **Gwendalynn Lim (Lead, Eve Count Quantum Systems):** B.Sc. (Hons) Applied Computing (SIT), Advanced ML & AI (NTU), Microsoft AICO 2026 Gold Medalist, IEEE Guest Lecturer, and `WiT@NTU` Mentor. Prior M&A financial due diligence & quantitative risk valuation at BDO Stoy Hayward.
- **Compiler & Benchmarking Pedigree:** Prior `Q-Rotate` work (`github.com/evecount/quantum_rotation`, 9-qubit and 17-qubit `pytket`/`Guppy` RUS trapped-ion compilation, 0 SWAPs) is cited strictly as trapped-ion compiler and simulation-benchmarking experience—not as a proven disaster-loss result. All `q-rotate-drf` claims are measured on simulators at matched sample budgets against the ADB reference targets.

---

## References
1. ADB Quantum Innovation Challenge Portal & Rules: `https://challenges.adb.org/en/challenges/quantum-joint-loss-challenge`
2. Zhu et al. (2022), *Generative quantum learning of joint probability distribution functions* (`arXiv:2109.06315`)
3. *Quantum algorithm for copula-based risk aggregation using quantum Monte Carlo integration* (`arXiv:2404.10624`)
4. Woerner & Egger (2019), *Quantum Risk Analysis*, npj Quantum Information (`arXiv:1806.06893`)
