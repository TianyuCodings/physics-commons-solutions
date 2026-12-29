# Revision Summary (Changes Addressing Reviewers' Requests on Issue #11419)

Every point raised in the review of Issue #11419 has been addressed analytically in `SOLUTION.md` and reproduced offline in `verify.py` (`cd /tmp && python3 -W error /workspace/submission/PC-000223/verify.py`: exit code `0`, zero warnings, runtime `167.29 s`).

---

## Request 1: Include two-pion state preparation (including partial-wave shells and $H_E$ cutoff dependence in the filter) in end-to-end $T$-counts and exponents, or cost a subdominant construction

### Diagnosis & Audit of Previous Submission
- The reviewer correctly identified that the previous `verify.py` computed only `readout calls x evolution queries` (`8 * rich_mult * M_QAE * Q_ev * T_q`), omitting two-pion state preparation, and that placing a Chebyshev QSVT filter of degree $\sqrt{2}\lambda_H\tau_{\rm HR}\sqrt{\ln(4/\varepsilon)}$ inside an amplitude-amplified block of $R_{\rm AA} \sim \sigma_\parallel\sigma_\perp^2/r_s^3$ rounds causes preparation to dominate evolution and grow as $\epsilon \to 0$.
- Module 6A of `verify.py` now explicitly audits the previous naive global-Chebyshev-inside-AA construction for $\rho(770)$ with 1-step Richardson:
  - Even ignoring $H_E$ ($\lambda_H \to \lambda_{\rm int}$, unit constants), preparation exceeds evolution by **`7.3x`** ($\epsilon = 10^{-1}$), **`18.4x`** ($\epsilon = 10^{-2}$), and **`43.8x`** ($\epsilon = 10^{-3}$), directly confirming the reviewer's figures (`~7, 18, 44`).
  - Including the electric Hamiltonian $H_E$ inside $\lambda_H = \lambda_{\rm int} + \lambda_E$ (where $\lambda_E = \frac{3Vg^2}{2a}(\Lambda^2 + 2\Lambda)$ for $SU(3)$ Casimir $C_2(\Lambda,\Lambda)=\Lambda^2+2\Lambda$, because Chebyshev QSVT cannot fast-forward $H_E$) adds an extra penalty $\lambda_H/\lambda_{\rm int}$ of **`366.2x`**, **`496.8x`**, **`615.6x`** (semiclassical $\Lambda_{\rm sc}$) and **`2.07e+06x`**, **`8.84e+07x`**, **`3.51e+09x`** (provable $\Lambda_{\rm prov}$).

### New Factorized Construction & Complete End-to-End Accounting
We replaced the naive Chebyshev-inside-AA scheme with a **Factorized Static Tree-Givens + Outer Fourier-LCU IP-Qubitization** preparation algorithm, explicitly costed end-to-end in `SOLUTION.md` (Derivation §3–§4 and Verification Module 6) and `verify.py` (Modules 1D, 2B, 6B, 6C):
1. **Static Tree-Givens LCU + AA (zero Hamiltonian queries)**:
   - Exploits exact disjoint-ball parallel factorization $W_{\rm sm} = \prod_{\mathbf{x}\in S_{\rm sub}} U_{\rm tree}(\mathbf{x})$ (verified to error `5.01e-16` on a 4096-dim 2-ball $SU(3)$ Fock space in Module 2B), choosing per AA round the cheaper of $W_{\rm sm}$ on $V_{\rm supp}$ vs cyclic barrel-shifts + two single-ball $U_{\rm tree}(\mathbf{0})$.
   - Explicitly derives and costs **partial-wave spherical-shell states** $\Psi_{\ell m}(\mathbf{x}_1,\mathbf{x}_2) = \Phi_{\rm CM}(\mathbf{R})\psi_{\ell m}^{\rm rel}(\mathbf{r})$ ($\sigma_{\rm CM} = \sigma_r = \sigma_\parallel$): exact 6D $L^1$ norm $\|\Psi_{\ell m}\|_{L^1} = 8\pi c_{\ell m} d_0 \sigma_\parallel^2$ ($c_{00}=\sqrt{4\pi}, c_{10}=\sqrt{3\pi}$), reversible $(\mathbf{R},\mathbf{r}) \mapsto (\mathbf{x}_1,\mathbf{x}_2)$ `PREP` in $O(a^0)$ gates, giving $R_{\rm static}^{\rm PW} = \Theta(d_0 \sigma_\parallel^2/r_s^3) = \Theta(\epsilon^{-3/2})$ (bare) or $\Theta(\epsilon^{-3/4})$ (1-step Richardson).
2. **Outer Poisson-Summation Fourier-LCU IP-Qubitization Energy Filter (fast-forwarding $H_E$)**:
   - Moves the $G$-parity $3\pi$-gap energy filter **outside** static creation (amplifying the $O(1)$ smeared overlap $f_{2\pi} = f_{1\pi}^2$ in $R_{\rm filt} = \lceil \pi/(4 f_{1\pi}) \rceil = 2$ rounds for $f_{1\pi} = 0.5$) and enforces non-overlapping separation $d_0 = d_0^{\rm sep} + 2 v_g t_{\max}$ so incoming pions do not collide during $[-t_{\max}, +t_{\max}]$.
   - Discretizes $F_{\rm HR} = \sum_{|m|\le M} p_m e^{i(E_{\rm vac}+2E_k)m\Delta t} e^{-i H m\Delta t}$ with $\Delta t = \pi/(2\lambda_H)$ (explicitly including $H_E$ in $\lambda_H = \lambda_{\rm int} + \lambda_E$!). Verified in Module 1D to have unit LCU 1-norm $\le 1$ and spectral aliasing + tail error $< \varepsilon$ across $[-2\lambda_H, +2\lambda_H]$.
   - Implemented via signed-binary controlled HHKL + IP-Qubitization over $B = 1 + \lceil\log_2(2\lambda_H t_{\max}/\pi + 1)\rceil = 48$–$105$ bits (total evolution time $\le 2 t_{\max}$), so **$H_E$ and $\Lambda$ enter ONLY logarithmically**. The outer filter scales as $\tilde{O}(V t_{\max}/a)$ per readout call—strictly asymptotically subdominant to collision evolution ($\tilde{O}(\epsilon^{+1/2})$ bare, $\tilde{O}(\epsilon^{+1/4})$ Richardson; `filt/ev = 4.9` at $\epsilon=10^{-2}$ and `4.0` at $\epsilon=10^{-3}$ for $\rho(770)$ Richardson).
3. **Explicit separation of Evolution+Readout vs End-to-End Total + Vacuum Oracle Counts**:
   - Every table and scaling summary now reports Evolution+Readout, Full End-to-End Total (both `sc` and `prov`), the preparation/evolution breakdown (`stat` and `filt`), and the vacuum-oracle query count $N_{U_\Omega}$.

### Old vs. New Numbers (Request 1 — $\rho(770)$ Benchmark & Asymptotic Exponents)

| Quantity | Old Submission (evolution-only, no $2v_g t_{\max}$ clearance) | Revised Submission (Full End-to-End incl. Prep, PW shells & $H_E$) |
|---|---|---|
| $\rho(770)$, Rich., $\epsilon=10^{-2}$: $L$ / $N$ / Qubits (sc) | $45.0\text{ fm}$ / $1{,}740$ / $9.17\times 10^{11}$ | $115.8\text{ fm}$ / $4{,}474$ / $1.56\times 10^{13}$ (enforces $d_0 \ge d_0^{\rm sep} + 2v_g t_{\max}$) |
| $\rho(770)$, Rich., $\epsilon=10^{-2}$: $T_{\rm ev+read}$ PW (sc) | $8.45\times 10^{25}$ | $3.88\times 10^{27}$ |
| $\rho(770)$, Rich., $\epsilon=10^{-2}$: **$T_{\rm end\text{-}to\text{-}end}$ PW (sc / prov)** | *Not computed* | **$8.51\times 10^{29}$ / $2.18\times 10^{30}$** (`prep/ev = 218.5`: `stat=213.6, filt=4.9`; only $2.56\times$ prov/sc!) |
| $\rho(770)$, Rich., $\epsilon=10^{-2}$: **$T_{\rm end\text{-}to\text{-}end}$ Gauss+IQAE (sc)** | $1.11\times 10^{26}$ (evol only) | **$9.63\times 10^{28}$** (`prep/ev = 10.8`, $8.8\times$ cheaper than PW at $\epsilon=10^{-2}$) |
| $\rho(770)$, Rich., $\epsilon=10^{-3}$: **$T_{\rm end\text{-}to\text{-}end}$ PW (sc / prov)** | $1.68\times 10^{30}$ / $7.53\times 10^{30}$ (evol only) | **$7.12\times 10^{33}$ / $1.77\times 10^{34}$** (`prep/ev = 217.5`—flat, non-growing!) |
| Asymptotic exponent: Bare Gauss + Hadamard | `7.214` (theory `7.0` evol-only) | `7.174` (evol-only `7.0`) $\to$ **`7.649` (end-to-end `7.5`)** |
| Asymptotic exponent: Bare Gauss + IQAE | `5.714` (theory `5.5` evol-only) | `5.674` (evol-only `5.5`) $\to$ **`6.149` (end-to-end `6.0`)** |
| Asymptotic exponent: Bare PW + IQAE | `5.214` (theory `5.0` evol-only) | `5.174` (evol-only `5.0`) $\to$ **`5.675` (end-to-end `5.5`)** |
| Asymptotic exponent: **1-step Rich. Gauss + IQAE** | *Not reported* | `4.269` (evol-only `4.25`) $\to$ **`4.274` (end-to-end `4.25`)** |
| Asymptotic exponent: **1-step Rich. PW + IQAE (sc / prov)** | `4.229` (theory `4.0` evol-only) | `4.019` (evol-only `4.0`) $\to$ **`4.016` sc / `4.052` prov (end-to-end `4.0` preserved!)** |
| Vacuum-oracle queries $N_{U_\Omega}$ (Rich. PW / Rich. G+IQAE) | *Not counted* | $9.13\times 10^{13}$ at $\epsilon=10^{-2}$; exponents **`1.742` (`1.75`)** / **`2.000` (`2.00`)** |

---

## Request 2: Correct the Lüscher reference in Module 5 (exact diagonalization) and re-establish or withdraw the real-time vs. Lüscher phase-shift match

### Diagnosis & Root Cause Found
- The reviewer correctly found that the previous $\tau=7.0$ Chebyshev-filtered states in Module 5 were not eigenstates at $q=1, 2$ (`res = 5.42e-2, 2.27e-2`), and that exact diagonalization gives dominant levels $E_2 = 3.241430$ (carrying `94.4%` of the old filtered state, $\delta_L = +66.85^\circ$) and $E_2 = 3.520648$ (`86.8%`, $\delta_L = +3.54^\circ$), with $q=3$ at $E_2 = 3.821400$ (`99.9%`, $\delta_L = -17.20^\circ$).
- By performing exact shift-invert Lanczos diagonalization across **multiple lattice volumes ($N = 10, 12, 14$)** (every eigenstate verified to residual `< 5e-14`), we uncovered the physical root cause: at $(m=0.5, g=0.9)$ there is a **narrow $V+V$ resonance** at $E_{\rm res} \approx 3.432$ ($k_{\rm res} \approx 0.735$: exact level $E_2 = 3.431909$, $\delta_L = +65.32^\circ$ on $N=14$, and $E_2 = 3.433715$, $\delta_L = -31.44^\circ$ on $N=10$) that causes a $+180^\circ$ Breit–Wigner phase jump right between $q=1$ ($k^*=0.282$) and $q=2$ ($k^*=0.889$).
  1. Fitting a smooth 3-point parabola across $(q=1, 2, 3)$ ignored this $+180^\circ$ jump, distorting the wavepacket-averaged prediction at $q=3$ from $-15.2^\circ$ to $-11.9^\circ$.
  2. At $N=14, q=2$ ($k_0=0.8976, \sigma=1.6, d_0=6.0$), the wavepacket's momentum tail straddles the narrow resonance at $k_{\rm res}=0.735$ (dropping $|\widehat{S}|$ to $0.8522$) while also suffering finite-$N$ overlap; with the exact multi-volume Lüscher curve and the exact relative-momentum Gaussian weight $w(k_{\rm rel}) \propto e^{-4\sigma_{\rm eff}^2(k_{\rm rel}-k_0)^2}$ (fixing the previous factor-of-2 variance bug $e^{-2\sigma_{\rm eff}^2\Delta k^2}$), the discrepancy at $N=14, q=2$ is **`0.0718 rad` (`4.11 deg`) > `0.05 rad`**.
- **Withdrawal + Clean Re-Establishment**:
  - We **explicitly withdraw** the previous `< 0.05 rad` match claim for $N=14, q=2$ at $(m=0.5, g=0.9)$ and document its `0.0718 rad` resonance-straddling discrepancy in both `SOLUTION.md` and `verify.py`.
  - Above the resonance at $(m=0.5, g=0.9)$, real-time scattering cleanly reproduces the exact $N=10,12,14$ ED Lüscher curve at $N=14, q=3$ (`diff = 0.0213 rad`, $|\widehat{S}|=0.9997$) and out-of-sample $N=16, q=3$ (`diff = 0.0015 rad`, $|\widehat{S}|=0.9726$).
  - To re-establish quantitative agreement across **opposite-sign phase shifts (sign reversal)** without resonance contamination, Module 5B verifies a **resonance-free elastic Schwinger benchmark** at $(m=0.5, g=1.2)$ using exact shift-invert ED across $N=10,12,14$ (all residuals `< 5e-14`; PCHIP and CubicSpline agree to `< 0.07 deg`): all five real-time points on $N=14$ ($q=2,3$) and $N=16$ ($q=2,3,4$, spanning $+6.61^\circ \to -23.68^\circ \to -41.57^\circ$) match exact multi-volume Lüscher within **`0.0152`–`0.0230 rad` (`0.87`–`1.32 deg`)**, less than half the `0.05 rad` tolerance.

### Old vs. New Numbers (Request 2 — Module 5 Schwinger Benchmark)

| Benchmark Point | Old Submission ($\tau=7$ filtered $E_2$, 3-pt parabola) | Revised Submission (Exact Shift-Invert ED `res < 5e-14`, Multi-Volume $N=10,12,14$) | Status |
|---|---|---|---|
| $(m=0.5, g=0.9)$ $N=14$ $q=1$ Lüscher | $E_2=3.254339$ (`res=5.4e-2`), $\delta_L=+48.16^\circ$ | $E_2=3.241430$ (`res=2.6e-14`, `94.4%` wt), $\delta_L=+66.85^\circ$ | Corrected |
| $(m=0.5, g=0.9)$ $N=14$ $q=2$ Lüscher | $E_2=3.514688$ (`res=2.3e-2`), $\delta_L=+7.55^\circ$ | $E_2=3.520648$ (`res=1.9e-14`, `86.8%` wt), $\delta_L=+3.54^\circ$ | Corrected |
| $(m=0.5, g=0.9)$ $N=14$ $q=3$ Lüscher | $E_2=3.821404$ (`res=4.5e-3`), $\delta_L=-17.20^\circ$ | $E_2=3.821400$ (`res=1.0e-14`, `99.9%` wt), $\delta_L=-17.20^\circ$ | Corrected |
| $(m=0.5, g=0.9)$ Resonance level | *Missed* | $N=14$: $E_2=3.431909$ (`+65.32^\circ$); $N=10$: $3.433715$ (`-31.44^\circ$) | Identified |
| $(m=0.5, g=0.9)$ $N=14, q=2$ RT vs Lüscher | `+9.51` vs `+7.73 deg` (`0.031 rad`) | `+9.51` vs `+5.40 deg` (**`0.0718 rad > 0.05 rad`**) | **Withdrawn** |
| $(m=0.5, g=0.9)$ $N=14, q=3$ RT vs Lüscher | `-16.38` vs `-13.83 deg` (`0.044 rad`) | `-16.38` vs `-15.16 deg` (`pt -15.55`, **`0.0213 rad`**) | **Verified** |
| $(m=0.5, g=0.9)$ $N=16, q=3$ RT vs Lüscher | *Not run* | `-7.53` vs `-7.44 deg` (`|S|=0.9726`, **`0.0015 rad`**) | **New / Verified** |
| $(m=0.5, g=1.2)$ $N=14, q=2$ RT vs Lüscher | *Not run* | `-3.28` vs `-2.16 deg` (`cubic -2.18`, **`0.0195 rad`**) | **New / Verified** |
| $(m=0.5, g=1.2)$ $N=14, q=3$ RT vs Lüscher | *Not run* | `-32.35` vs `-31.05 deg` (`|S|=0.9996`, **`0.0227 rad`**) | **New / Verified** |
| $(m=0.5, g=1.2)$ $N=16, q=2$ RT vs Lüscher | *Not run* | **`+6.61` vs `+7.48 deg`** (`cubic +7.44, pt +6.92`, **`0.0152 rad`**) | **New / Verified (+)** |
| $(m=0.5, g=1.2)$ $N=16, q=3$ RT vs Lüscher | *Not run* | **`-23.68` vs `-22.54 deg`** (`cubic -22.61, pt -24.00`, **`0.0198 rad`**) | **New / Verified (-)** |
| $(m=0.5, g=1.2)$ $N=16, q=4$ RT vs Lüscher | *Not run* | **`-41.57` vs `-40.24 deg`** (`cubic -40.22, pt -39.69`, **`0.0230 rad`**) | **New / Verified (-)** |

---

## Additional Citation & Provenance Corrections
- Verified every cited paper directly from downloaded arXiv TeX sources: corrected author lists on `2505.03111` (Farrell, Zemlevskiy, Illa, and **Preskill**), `2609.31889` (added E. Rrapaj), and `2604.16210` (added S. Montangero), and updated the comparison-table numbers for `2405.10416` (exact `tablesu3.tex` entries: $1.3\times 10^{21}$ at $N=10^2$ and $2.0\times 10^{27}$ at $N=10^3$) and `2608.16783` (exact `tab:costs` scaling $O(n_A^4 V^{4/3}) + O(V^{5/3})$ CNOT/step).
