# PC-3244: First-Principles Prediction of Glass-Forming Fragility Solely from Microscopic Static Structure

**Claim:** `partial result` (Revision Round 2)

This directory contains the Revision Round 2 submission for **PC-3244** (GitHub Issue `#11433`), replacing earlier Round-0/1 drafts.

## Files

- [`submission/SOLUTION.md`](submission/SOLUTION.md) — Complete write-up (`Result`, `Claim`, `Which open part`, `Derivation`, `Verification`, `Sources`, `Comparison with known results`).
- [`submission/verify.py`](submission/verify.py) — Self-contained verification script (Python 3 stdlib + `numpy` + `scipy` only; zero `numba`, zero network, zero external file dependencies) reproducing all 6 numerical verification suites in under 5 minutes.
- [`submission/CHANGES.md`](submission/CHANGES.md) — Itemized Revision Round 2 response to reviewer critiques, old-vs-new comparison table, and drop-in replacement blocks for GitHub Issue `#11433`.
- [`submission/md_bw_ka_prod.py`](submission/md_bw_ka_prod.py) — Production zero-COM CSVR molecular dynamics script ($N = 500$) for Berthier–Witten binary harmonic spheres and Kob–Andersen binary LJ vs. WCA mixtures (requires `numba`).
- [`submission/md_sw_prod.py`](submission/md_sw_prod.py) — Production zero-COM CSVR molecular dynamics script ($N = 512$, two independent replicas A and B per state point) for Stillinger–Weber tetrahedral liquids (requires `numba`).

## Summary of Round-2 Results & Scope

1. **Result 1 (Finite-Order MCT/GMCT Blowup at Physical $T_g$):** Evaluates $M = 100$ 3D PY hard-sphere MCT ($\phi_c = 0.515912, \gamma_1 = 2.46532, C_{\text{sep}} = 1.5429$) and Luo & Janssen (2020) Table I finite-$N$ GMCT exponents (`MF-2[1^2]`–`MF-5[4^1 1^1]`), showing realistic simulation-window fragilities ($m \approx 14\text{–}46$ at $\Delta = 3\text{–}4$) but blowup to $m(\Delta = 16) \in [1.64 \times 10^5, 3.31 \times 10^6]$ ($2.145 \times 10^6$ with computed $C_{\text{sep}}$).
2. **Result 2 (Conditional Numerical Sensitivity Bound of Universal Scalar-$S_0$ PY HS-ECNLE):** Converged ($k_{\max} = 800$) numerical evaluation gives $m_{S_0} = 47.44$ ($r_{\text{cage}} = 1.3$) and $48.74$ ($r_{\text{cage}} = 1.5$) at $\Delta = 16, a_c = 1$ ($17.73$ at $a_c = 0$). The inequality $m \ge m_{S_0}$ is conditional on $d\ln S_0/d\ln T \ge 1$ and can fail for anomalous network liquids such as $\text{SiO}_2$ where $dK_T/dT > 0$ (Bucaro & Dardy 1974; Polian et al. 2002).
3. **Result 3 (Uncontrolled Three-Wavevector Pair-Plus-Triplet Functional $\beta F_{\text{dyn}}^{(2+3)}(r)$ & Exact-Sum-Rule FMT Hard-Sphere Fragility):** Explicitly shows (Derivation 3.1 & Suite 3A2) that isolating the $c^{(3)}$-only vertex $V_{\text{kept}}$ via diagonal-in-$\mathbf{k}$ pair projection and three-wavevector truncation omits an $O(1)$ thermodynamic-limit wavevector integral $\Delta_{\text{off}}$ that does not cancel or vanish (at low density $\mathcal{P}_2^{\text{diag}}\mathbf{F}_1 = g(r)\mathbf{f}(r)$, recovering $2^{-(2-1/n)}$ of $M_s^{\text{exact}}(0)$ for IPL fluids and $1/2$ of $\langle \mathbf{F}_1|X\rangle$ for smooth $X$ in the hard-sphere limit; exact Parseval PY HS $|\Delta_{\text{off}}^{\text{(IIa)}}/V_{\text{kept}}| = 0.555\text{–}144.08$ at $\phi = 0.50$). Evaluating $\beta F_{\text{dyn}}^{(2+3)}(r)$ under its four uncontrolled closures across four exact-sum-rule FMT models (`RF`, `T`, `WBII`, `WBIIt`, following Pihlajamaa et al. 2025; sum rule verified to $\le 4.6 \times 10^{-10}$) reveals a singular hard-sphere UV threshold $C_3(\phi_{\text{UV}}) = 3$ ($\phi_{\text{UV}} = 0.5230\text{–}0.5823$) and strong closure/over-stabilization sensitivity ($\phi_g = 0.496\text{–}0.541$, $m_P^{(2+3)} = 72.80\text{–}126.51$).
4. **Pair-Only ($c^{(3)} = 0$) Direct-$\mathbf{S}(k,T)$ Benchmarks & Strictly Equilibrated Independent MD Tests:**
   - **IPL soft spheres (pair-only RY OZ):** Predicts monotonically decreasing $m_V(n)$ across $n = 6, 8, 12, 18, 36, \infty$ ($36.36 \to 25.63 \to 19.92 \to 0$ at $\Delta = 16$), **explicitly disagreeing** with the purely repulsive binary IPL MD of De Michele, Sciortino, & Coniglio (2004, `arXiv:cond-mat/0405282`), which found $n$-independent $m_V \approx 130$. (Sengupta et al. 2011 simulated attractive modified-LJ $(q,p)$ mixtures, not IPL fluids.)
   - **Berthier–Witten harmonic spheres (pair-only HNC & equilibrated $N = 500$ MD):** Shows compression-induced strong-to-fragile crossover below $47.44$ ($m(\Delta = 16) = 19.90 \to 31.24$), qualitatively corroborated by equilibrated MD ($t_{\text{eq}}/\tau_\alpha \ge 9.9$).
   - **KA-LJ vs. KA-WCA (pair-only analysis of equilibrated $N = 500$ MD):** MD reproduces $+1.68$ decades slowdown of KA-LJ over KA-WCA at $T = 0.47$ ($47.8\times$); pair-only direct-$\mathbf{S}(k)$ gets the right sign but captures only $+0.36$ decades and substantially underpredicts low-$T$ steepness.
   - **Stillinger–Weber tetrahedral liquids (equilibrated amorphous $N = 512$ MD, two independent replicas A & B):** Pair-only NLE fails to localize ($\beta F_B^{(2)} = 0$); inserting unbiased cross-replica $\hat{c}_A^{(3)}\hat{c}_B^{(3)}$ into the uncontrolled Result 3 functional restores localization monotonically on cooling (cutoff-dependent; equilibrium MD regime only, no fragility $m$ computed).

## Reproduction

Run the standalone verification suite in isolation with warnings treated as errors:

```bash
python3 -W error -I submission/verify.py
```

All 6 verification suites pass with exit code `0` and zero warnings (runtime ~3 minutes on a standard CPU).
