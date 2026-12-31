# PC-006195 — Location of the Finite-Density Tricritical Point in the (2+1)-Flavor QCD Light-Quark Chiral Limit

**Claim:** `partial result` (Revision Round 1 addressing GitHub Issue `#11830`)

## Files

- [`SOLUTION.md`](./SOLUTION.md) — Complete derivation, numerical benchmarks, two-loop $d=3$ $O(4)$ RG proofs, continuum QCD conditional bounds, verbatim verification log, and literature comparison.
- [`verify.py`](./verify.py) — Self-contained Python 3 verification script (standard library + `numpy` + `scipy` only; zero network or file I/O; exits `0` with zero warnings under `python3 -W error`).
- [`CHANGES.md`](./CHANGES.md) — Point-by-point response to all Revision Round 1 reviewer requests on `#11830`, old-vs-new comparison tables, and updated GitHub issue fields.

## Summary of Results

We address the two open gaps identified in Bernhardt & Fischer (2025) [`arXiv:2507.21680`] and restated in Fischer & Pawlowski (2026) [`arXiv:2603.11135`, Sec. V.1]—direct $m_\ell = 0$ coupled DSE computation at finite $\mu_B$ and controlled wing extrapolation beyond the linear $(117, 473)\text{ MeV}$ estimate—together with exact two-loop $d=3$ $O(4)$ RG theory and continuum $(2+1)$-flavor QCD geometric bounds ($m_u = m_d = 0$, physical $m_s$):

### 1. Published-Parameter Giessen DSE & Direct $m_\ell = 0$ Tricritical Point (Truncation-Specific)

Using the exact published Giessen RL-quark + 1BC-gluon parameters with **zero free parameters** ($d_1^q = 12.85\text{ GeV}^2$, $d_1 = 8.49\text{ GeV}^2$, $m_\ell(80\text{ GeV}) = 1.47(m_\pi/140)^2\text{ MeV}$, $m_s(80\text{ GeV}) = 37.8\text{ MeV}$, $\zeta_g = 10\text{ GeV}$, Pauli–Villars $\Lambda_{\rm PV} = 200\text{ GeV}$ [`1906.11644` fn. 3], complex gluon-loop $p_+^2 + p_-^2 = \vec{p}_+^2 + \vec{p}_-^2 + 2(\omega_n + i\mu_q)^2$, split-$q$/$\ln k^2$ quadrature, cubic-in-$s$ interpolation) on our stated primary grid $(N_m, N_p, N_z, N_k) = (14, 18, 10, 40)$:

- **Published benchmarks reproduced live:**
  - Vacuum RL propagator (`2106.08356` Fig. 3): $M_\ell(0) = 479.80\text{ MeV}$ (pub $\sim 483$), $Z_F(0) = 0.7055$ (pub $\sim 0.708$), $Z_F(p^2 = 100\text{ GeV}^2) = 0.9535$ (pub $\sim 0.955$).
  - Unquenched finite-$T$ gluon (`1405.4762` Figs. 6–7, $T = 143\text{ MeV}$): $Z_L(0.5) = 0.713$ (pub $\sim 0.72$), $Z_T(1.0) = 1.140$ (pub $\sim 1.12$).
  - Physical $\mu_B = 0$ pseudocritical temperature: $T_c(m_\pi = 140\text{ MeV}) = 153.49\text{ MeV}$ ($M_\ell(0)$ inflection, within $+0.19\text{ MeV}$ of `2507.21680`'s $153.3\text{ MeV}$) / $154.21\text{ MeV}$ ($\Delta_{\ell s}$ inflection, matching `2106.08356` Table I's $155 \pm 1\text{ MeV}$).
  - Diagnostic check at $m_\pi = 140\text{ MeV}, T = 116\text{ MeV}$: strictly a **smooth crossover** (two-branch gap $= 0.01\text{ MeV}$, $\mu_c = 608.7\text{ MeV}$).
  - All four finite-mass endpoints of `arXiv:2507.21680` Fig. 5 computed live by convergence-verified dynamic-midpoint two-branch spinodal bisection:

| $m_\pi$ [MeV] | Published `2507.21680` $(T, \mu_B)$ [MeV] | Our Solver $(14,18,10,40)$ [MeV] | Residual $(\Delta T, \Delta\mu_B)$ [MeV] |
|---|---|---|---|
| $55$ | $(115,\; 534)$ | $(117.38,\; 523.71)$ | $(+2.38,\; -10.29)$ |
| $80$ | $(115,\; 552)$ | $(115.38,\; 558.70)$ | $(+0.38,\; +6.70)$ |
| $110$ | $(113,\; 594)$ | $(113.62,\; 599.97)$ | $(+0.62,\; +5.97)$ |
| $140$ | $(112,\; 630)$ (`2106`: $112, 636$) | $(113.12,\; 634.28)$ | $(+1.12,\; +4.28)$ |

Across all four pion masses, $\mathrm{rms}(\Delta T, \Delta\mu_B) = (1.36, 7.15)\text{ MeV}$. The small remaining $+0.4\text{ to }+2.4\text{ MeV}$ temperature residual (and $-10.3\text{ to }+6.7\text{ MeV}$ in $\mu_B$) relative to `2507.21680`'s internal discretization is reported explicitly.

- **Direct chiral-limit ($m_\ell = 0$) solution on the exact same solver and grid $(14, 18, 10, 40)$:**
  - $T_c^0(0) = 148.43\text{ MeV}$, $b_{\rm LS}(0) = +0.1786$ (strictly second order), $\kappa_2^0 = 0.01711$, $\kappa_4^0 = 0.00015$.
  - Unique tricritical point: **$(T_{\rm tri}, \mu_B^{\rm tri}) = (126.08, 423.99)\text{ MeV}$** ($T_{\rm tri}/T_c^0 = 0.8494$, $\mu_B^{\rm tri}/T_{\rm tri} = 3.363$, $b_{\rm LS} = +1.06\times 10^{-5}$), confirmed by nonlinear Nambu–Goldstone / Wigner–Weyl hysteresis tests above ($T = 138, \mu_B = 370$) and below ($T = 115, \mu_B = 520$) $T_{\rm tri}$.
  - 3-grid convergence: $(12,16,10,36) \to (126.01, 422.86)$, $(14,18,10,40) \to (126.08, 423.99)$, $(16,20,12,44) \to (126.12, 424.76)\text{ MeV}$ ($T_{\rm tri}/T_c^0 = 0.8484 \to 0.8494 \to 0.8501$).
  - Dynamical gluon-unquenching shift relative to Wigner-frozen gluon $(120.95, 466.12)\text{ MeV}$: **$\Delta T_g = +5.13\text{ MeV}, \Delta\mu_{B,g} = -42.12\text{ MeV}$**.

### 2. Exact Two-Loop $d=3$ $O(4)$ RG & Live-Validated Reanalysis of `2507.21680`

- Exact two-loop $d=3$ $O(4)$ wing scaling: $|\xi_0| \propto m_\pi^{4/5}|\ln m_\pi|^{-11/85}$, $\sigma_0 \propto m_\pi^{8/5}|\ln m_\pi|^{-1/5} R_{\rm wing}(4; L)$, with closed-form scale-dependent curvature enhancement $R_{\rm wing}(4; L) = 1 + \frac{5}{3}(1 - L^{-1/17}) \to 8/3$ (verified to $5.1\times 10^{-13}$ against direct ODE integration).
- **Live blind validation on $(14, 18, 10, 40)$ (zero hardcoded DSE inputs):** Using the live-computed four finite-mass endpoints, chiral boundary $(T_c^0 = 148.43\text{ MeV}, \kappa_2^0 = 0.01711, \kappa_4^0 = 0.00015)$, and ground-truth tricritical point $(126.08, 423.99)\text{ MeV}$:
  - Linear fit in $m_\pi$: $(119.72, 453.38)\text{ MeV}$ — bias **$(-6.35, +29.38)\text{ MeV}$**.
  - Unconstrained LO $m_\pi^{4/5}$: $(120.90, 423.95)\text{ MeV}$ — bias **$(-5.18, -0.04)\text{ MeV}$**.
  - Phase-boundary & tangency-constrained wing fit ($\kappa_2^0 + \kappa_4^0$): $(126.20, 424.32)\text{ MeV}$ — bias **$(+0.12, +0.32)\text{ MeV}$** ($\kappa_2^0$-only: $(+0.63, +9.73)\text{ MeV}$).
- Applied to `arXiv:2507.21680`'s published endpoints and Table 1 chiral boundary, `(117, 473) MeV` shifts to **$(121.6 \pm 1.0, 436.9 \pm 10.4)\text{ MeV}$** (MF; exact ellipse $(120.9 \pm 1.4, 427.1 \pm 12.5)\text{ MeV}$) and **$(120.9 \pm 1.0, 444.4 \pm 9.9)\text{ MeV}$** (2-loop $O(4)$ RG).

### 3. Conditional Continuum $(2+1)$-Flavor QCD Bounds

Combining HotQCD continuum $T_c^0 = 132^{+3}_{-6}\text{ MeV}$ [`1903.04801`], $N_\tau = 8$ chiral curvatures [`2403.09390`], and the functional QCD CEP consensus $(115\text{--}105, 600\text{--}650)\text{ MeV}$ [`2603.11135`, Eq. (1)] gives hard upper bound $\mu_{\max} = 401.8^{+49.0}_{-63.3}\text{ MeV}$ ($\mu_S = 0$; $P(<473) = 93.1\%$, $P(\mu/T < 4.5) = 95.3\%$) and wing-conditional ($f_\perp \in [0.40, 0.75]$) $(120.4^{+3.2}_{-3.5}, 289^{+67}_{-80})\text{ MeV}$, compared with Functional QCD $T_c^0 \in [141.3, 146.7]\text{ MeV}$ [`2112.01395`, `2309.06737`] giving $(117.7^{+4.7}_{-4.9}, 480^{+64}_{-53})\text{ MeV}$.

## Verification

Run offline from any directory with no environment dependencies beyond Python 3, `numpy`, and `scipy`:

```bash
python3 -I -W error verify.py
```

Tested on **Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3** (`cd /tmp && env -i PATH="$PATH" python3 -I -W error /path/to/verify.py`): exits `0` with zero warnings in **51.4 s** (8 CPU workers; **83.5 s** under 4-core `taskset -c 0-3`, with bit-for-bit identical numerical outputs).
