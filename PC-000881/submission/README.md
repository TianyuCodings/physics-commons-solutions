# PC-000881: Deterministic Photon–Photon Gates Mediated by Single Emitters

**Submission (Revision Round 2) for Physics Commons Issue `#11620`**  
**Claim:** `partial result` (evaluated under the upheld Issue `#4751` full two-qubit Haar measure on $\mathbb{C}^4$)

## Files in This Submission

- **`SOLUTION.md`**: Full write-up (Result, Claim, Which open part, Derivation, Verification, Sources, Comparison with known results).
- **`verify.py`**: Standalone Python 3 verification suite (standard library, `numpy`, `scipy` only; zero network calls). Run via `python3 -W error verify.py` (exits `0` in **~8 s**).
- **`CHANGES.md`**: Point-by-point response to Revision Round 2 reviewer requests plus exact drop-in replacement blocks for GitHub Issue `#11620`.

## Summary of Results by Physical Architecture

Every fidelity and efficiency figure below is explicitly tied to its exact physical emitter, cavity, switch, and circuit architecture. No result above $90.914\%$ uses one passive two-level emitter (which Theorem 0 strictly forbids on identical-spectrum orthogonal-port photons).

| Result / Benchmark | Exact Physical Architecture & Circuit Class | Key Verified Numbers (Full Two-Qubit Haar Measure) |
| :--- | :--- | :--- |
| **Theorem 0 (Universal Passive 1-TLE No-Go)** | **1 physical two-level emitter** in **any** passive, time-independent lossless $M$-port ($M\ge 4$) linear optical network (arbitrary cavities, beam splitters, feedback loops, circulators, vacuum ancilla ports), identical-spectrum orthogonal-port (dual-rail or polarization) qubits | $\bar{F}_{\mathrm{CZ}} \le \frac{179+16\sqrt{6}}{240} < \mathbf{90.914\%}$ ($\approx 90.913\%$) unpostselected; at $\bar{\eta}_{\mathrm{code}}\ge 90\%$: $F_{\mathrm{surv}} \le \mathbf{98.793\%} < 99\%$, $\bar{F}_{\mathrm{deliv,avg}} < \mathbf{98.914\%} < 99\%$ ($\approx 98.913\%$). Tighter 1-ideal-NS-unit frontier: $73.14\%$ unpostselected ($\bar{\eta}_{\mathrm{code}} = 88.96\%$), $81.23\%$ at $\bar{\eta}_{\mathrm{code}} = 90\%$. |
| **Theorems 1 & 2 (Bare Chiral Emitter in Specific `diag(1, a, a, b)` Circuit)** | **Strictly the `diag(1, a, a, b)` bare-emitter circuit** ($N=0$ cavities, identical input $f$ / output $h$): realized by **Gate A** (**1 passive symmetric 3-level $V$-emitter**, 0 cavities, 0 rail-mixing BSs), **Gate B** (**1 bare TLE + 2 active switches**, $\Delta T \to \infty$), or **unmultiplexed dual-arm KLM** (**2 passive bare TLEs**). *Does NOT prove a general no-go for arbitrary passive linear networks around 1 bare $V$-emitter.* | Exact dispersion matching ($\lvert a\rvert=1$): $\bar{F}_{\mathrm{CZ}} \le \mathbf{77.50\%}$ (unique $\operatorname{sech}$ soliton; $F_{\mathrm{surv}} \le \tfrac{31}{36} \approx 86.11\% < 86.12\%$ at $\bar{\eta}_{\mathrm{code}}\ge 90\%$). Arbitrary identical-photon $(f, h)$: unconditioned $\bar{F}_{\mathrm{CZ}} \le \mathbf{92.9\%}$ (real), $\le \mathbf{98.0\%} < 99\%$ (complex). Global optima: **$83.11\%$** (all-pass, $\bar{\eta}_{\mathrm{code}} = 83.78\%$), $80.55\%$ (arbitrary+delay), $80.17\%$ (Gaussian+delay); constrained $\bar{\eta}_{\mathrm{code}} \ge 90\% \implies F_{\mathrm{surv}} = 83.43\%$. |
| **Detuned $N$-Cavity Polariton & Band-Edge Gates** | **`diag(1, a, a, b)` circuit with $N = 1\text{--}5$ cavities** (requires **Gate A: 1 passive symmetric 3-level $V$-emitter + $N$ pol.-deg. cavities**, **Gate B: 1 TLE + $N$ cavities + 2 active switches**, or **unmultiplexed KLM: 2 passive TLEs + $2N$ cavities**; **impossible** for 1 passive TLE above $90.914\%$) | Lossless ($\bar{\eta}_{\mathrm{phys}}=100\%$) unconditioned $\bar{F}_{\mathrm{CZ}}$ (Freq & RK4 agree to $< 10^{-5}$): **$86.37\%$** ($N=1$ res.), **$86.90\%$** ($N=1$ det.), **$90.22\%$** ($N=2$ det.), **$91.41\%$** ($N=2$ Fano), **$92.03\%$** ($N=3$ det.), **$92.77\%$** ($N=4$ det.; $\lvert a\rvert=1$ reaches $90.60\%$), **$92.88\%$** ($N=5$ det.). Under idealized lossless mode-$h$ projection, $N=2\text{--}4$ reach $\bar{\eta}_{\mathrm{code}} = 90.97\%\text{--}93.31\%$ and $F_{\mathrm{surv}} = 99.17\%\text{--}99.43\%$ (Gate B $N=5$ switch/delay loss budget at $\eta_{\mathrm{sw}} = 0.99, \eta_{\mathrm{del}} = 0.99$: $\bar{\eta}_{\mathrm{phys}} = 96.07\%, \bar{F}_{\mathrm{unpost}} = 89.28\%$). |
| **Duda & Kok (`arXiv:2609.26429`) Refutation** | Unmultiplexed passive dual-arm KLM with **$2N$ TLEs + $2N$ resonant cavities** ($2N = 2, 4, 10, 16$ at $N = 1, 2, 5, 8$); compensated $N=1$ Gaussian gate uses **Gate A (1 passive $V$-emitter + 1 cav)**, **Gate B (1 TLE + 1 cav + 2 active sw)**, or **2-TLE KLM (2 TLEs + 2 cav)** | Claimed $60\%$ ceiling is a non-entangling linear-phase artifact ($\bar{F}_{\mathrm{DK}} = 57.48\%\text{--}59.70\% < \bar{F}_{\mathrm{lin}} = 58.97\%\text{--}59.98\% \le 60.0\%$). Restoring passive delay/phase on $N=1$ resonant cavity raises Gaussian fidelity to **$82.49\%$**. |
| **Tian & Chen (`arXiv:2312.10719`) Refutation** | Single NS node (**1 TLE + $N = 1\text{--}4$ resonant cavities**); full CZ gate requires **Gate A (1 passive $V$-emitter + $N$ cav)**, **Gate B (1 TLE + $N$ cav + 2 active sw)**, or **2-TLE KLM (2 TLEs + $2N$ cav)** | Table I claims ($89.5\%, 97.0\%, 98.8\%, 99.1\%$) use incompatible shifts $T_1 - T_2 = 0.95\text{--}1.15/g$ (from Wigner gap $\tau_1 - \tau_2 \approx 1.0/g$); under any physical common delay $T$, all four collapse to **$73.58\%, 77.95\%, 78.75\%, 78.72\%$**. |
| **Non-Identical-Photon Passive Escape Hatches** | (i) Passive frequency-multiplexed **1 bare TLE** ($\omega_A > 0, \omega_B < 0$); (ii) passive **1 strongly asymmetric bare 3-level $V$-emitter** ($\gamma_2 \gg \gamma_1$, distinct bandwidths) | (i) $\bar{F}_{\mathrm{unpost}} = 70.06\%, \bar{\eta} = 87.75\%, \bar{F}_{\mathrm{unpost}}/\bar{\eta} = 79.84\%$ (spectral bunching loss); (ii) $\bar{F}_{\mathrm{CZ}}^{\mathrm{disp}} = 99.03\%$ at $\gamma_2/\gamma_1 = 2000$ (requires $\sim 88.2\times$ bandwidth mismatch, non-cascadable). |

## Reproduction

```bash
python3 -W error verify.py
```

Expected result: exits `0` in ~8 s with zero warnings and prints every assertion matching `SOLUTION.md`.
