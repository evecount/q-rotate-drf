# Addendum — 4 December 2026: qopula executed on IBM Quantum hardware

The submitted work ran the qopula Quantum Circuit Born Machine (Zhu et al. 2022
ansatz, `src/qrotate_drf/qopula.py`) on a classical statevector simulator only.
This addendum records its first execution on real quantum hardware. The original
submission is unchanged.

## What was run

- The benchmark fit for scenario `adb-base` was reproduced exactly as the repo's
  pipeline runs it (training losses: `generate_scenario_losses(scenario, 35, seed=7)`;
  fit: seeded COBYLA, seed 202). Fit quality: KL divergence 0.02158, 24 parameters,
  4 qubits, 2 layers.
- The fitted circuit was transcribed to OpenQASM 3 (`qopula_adb_base.qasm`).

## Hardware run (the valid one)

- Backend: **ibm_kingston** (156-qubit Heron r2), IBM Quantum Open Plan, instance `open-instance`
- Job ID: **dc96ge4o36ts73d255sg**, 4,096 shots, completed 4 Dec 2026, 15:14 SGT
- Executed circuit: `qopula_adb_base_kingston.qasm`. Kingston's transpiler only
  accepts RZZ-form angles in [0, pi/2], so each RXX gate was decomposed into a
  CX / RX / CX form with the angle reduced into range and exact Clifford
  corrections. The decomposed circuit was verified **unitary-identical** to the
  original before submission (|Tr(U_orig† U_repl)| / 16 = 1.0).
- Result: total variation distance between the hardware distribution and the
  repo's simulator distribution is **0.0563**. The four most frequent outcomes
  agree in identity and order (0110, 0001, 1111, 0000). Full counts, fitted
  parameters and simulator probabilities: `ibm_kingston_run.json`.

## Superseded first attempt

Job dc96dosaia7s73epcaeg (same day, same backend) is **not** a valid run of this
circuit. The raw circuit's RXX angles fall outside the range ibm_kingston
accepts after transpilation (IBM error 1517), and the improvised decomposition
used to get that attempt through was not unitary-equivalent to the original
circuit; its distribution sits at TVD 0.5994 from the simulator. It is recorded
here for completeness and should not be cited as a qopula result.

## Files

- `qopula_adb_base.qasm` — the fitted circuit in its original RXX form
- `qopula_adb_base_kingston.qasm` — the verified equivalent circuit actually executed
- `ibm_kingston_run.json` — job metadata, fitted parameters, simulator probabilities, hardware counts

## Full scenario sweep (added later the same day, 4 Dec 2026)

All five scenarios in the ADB benchmark reference were subsequently fitted with
the same seeded pipeline and executed on ibm_kingston at 4,096 shots each.
Every circuit was verified unitary-identical to its original RXX form before
submission, by the method described above.

| Scenario | Fit KL | Job ID | TVD vs simulator |
|---|---|---|---|
| adb-base | 0.02158 | dc96ge4o36ts73d255sg | 0.0563 |
| adb-independent | 0.03112 | dc96itq47qes73bj3osg | 0.0489 |
| adb-common-shock | 0.03636 | dc96k9i47qes73bj3r1g | 0.0800 |
| adb-rain-stress | 0.04827 | dc96meko36ts73d25eh0 | 0.0527 |
| adb-rain-cover | 0.09046 | dc96ntko36ts73d25h40 | 0.0574 |

Full parameters, simulator probabilities and hardware counts for the four
additional scenarios are in `ibm_kingston_scenarios.json`; the executed
circuits are the `qopula_adb-*_kingston.qasm` files alongside it.
