# Summary of Changes Addressing Issue #12691 Review

This revision addresses all three numbered reviewer requests on issue **#12691** (`OpenRSI-Foundation/physics-commons`) and incorporates all thermodynamic-consistency, numerical-solver, optimization, and primary-source citation fixes uncovered during adversarial review. Every new number below is reproduced verbatim by `cd /tmp && python3 -W error /workspace/submission/PC-001019/verify.py` (exit `0`, runtime `166.4 s` on 10 effective CPU cores, zero warnings).

---

## Response to Reviewer Request 1: Reproduction of Counterexample and Correction of Finite-Grid Class-H Ceilings

- **Explicit counterexample reproduction** (`verify.py` Part 3a): Running `make_2seg_cet_eos("soft", 71, 1.0, 5000, 0, 1.0)` confirms the reviewer's finding. Under our thermodynamically consistent ($\delta\mu = 0$) SLy + Chiral-EFT ($1.1\,n_0$) envelope and high-precision `DOP853` + `brentq` extraction, this EOS gives $M_{\max,p} = 3.257\,M_\odot$, $\Lambda_{1.4} = 712.10 \le 720$ (compared to $\approx 718$ under the original round-1 script with its power-law CET splice, unscaled crust `atol`, and 52-point linear interpolation; $\Lambda_{1.4} = 715.77$ under the old power-law bridge with `DOP853`), and compactnesses $C(\Lambda_2 = 100, 300, 500, 1000) = (0.22372, 0.18843, 0.17291, 0.15295)$ — all strictly above the previous finite-grid Tier-1a values $(0.22222, 0.18671, 0.17118, 0.15124)$.
- **Continuous 1-segment Tier-1a boundary** (`verify.py` Part 3b): Solving $\Lambda_{1.4}(\Delta\varepsilon_1^*(c_1^2), c_1^2) = 720$ continuously via `brentq` across $c_1^2 \in [0.45, 1.0]$ shows monotonic increase up to $c_1^2 = 1.0$, $\Delta\varepsilon_1^* = 69.861\text{ MeV/fm}^3$ ($\Lambda_{1.4} = 719.99$), yielding $C(\Lambda_2 = 100, 300, 500, 1000) = (0.22375, 0.18845, 0.17294, 0.15298)$, superseding both the old finite grid and the `de1=71` point.

---

## Response to Reviewer Request 2: Continuous Multi-Segment Optimization, Actual 3- & 4-Segment Non-Monotonic Scans, Updated Dependent Quantities, and Narrowed Scope Framing

### 2.1 Genuine Continuous Optimization & Non-Monotonic Multi-Segment Scans in `verify.py`
- Implemented a general $k$-segment core constructor `make_nseg_cet_eos` ($k = 1, 2, 3, 4$) paired with a vectorized $u/s$-coordinate RK4 search engine (`solve_batch_rk4_u`, cross-checked to $4.08 \times 10^{-4}$ relative accuracy in $C$ against `DOP853` on a 3-segment core) and full `DOP853` + `brentq` verification (`verify_model_dop853`, including explicit monotonicity checks $dM/dP_c > 0$ across every interior pressure break below $P_c(1.4\,M_\odot)$).
- `verify.py` Part 3(c) executes **29 parallel multi-start continuous Nelder–Mead optimizations** (6 eight-parameter Tier-0 3-segment searches, 1 ten-parameter Tier-0 4-segment search, 5 five-parameter Tier-1a 2-segment searches, 12 five-parameter Tier-1a 3-segment stiff–soft–stiff searches across $C, \Lambda_2, \bar{I}, |\Sigma_2|$, 1 ten-parameter Tier-1a 4-segment search, and 4 continuous twin-star $R_{\min}^{\mathrm{H}}(M)$ minimizations) **plus an explicit 160-model randomized 3-segment non-monotonic sound-speed scan** (71 valid Tier-0, 14 strictly connected Tier-1a).
- **Physical discovery from 3- and 4-segment non-monotonic cores**:
  - For **Tier-0**, across all continuous 1-, 2-, 3-, and 4-segment non-monotonic searches and the 160-model random 3-segment scan, no multi-segment core exceeds the 1-segment maximally stiff `("soft", de1=0, c_s^2=1.0)` curve.
  - For **Tier-1a** (strictly connected primary branch, $\Lambda_{1.4} \le 720$), the numerical maximum splits into two regimes: (i) in the moderate-to-high compactness / GW170817 / NICER / double-pulsar window ($C \ge 0.16, \Lambda_2 \le 1000, \bar{I} \le 15, |\Sigma_2| \le 5$), the 1-segment continuous boundary `("soft", de1* = 69.861 MeV/fm^3, c_s^2 = 1.0)` attains the maximum; (ii) at low compactness / large tidal deformability ($C \le 0.14, \Lambda_2 \ge 1500, \bar{I} \ge 20, |\Sigma_2| \ge 10$), strictly connected **3-segment stiff–soft–stiff cores** overtake 1-segment cores and **saturate the full Tier-0 maximum** for $C \le 0.12, \Lambda_2 \ge 2800, \bar{I} \ge 22, |\Sigma_2| \ge 13$.

### 2.2 Scope Framing Corrected Throughout `SOLUTION.md`
- Replaced all claims of "model-independent rigorous upper bounds over all/arbitrary causal hybrid stars" with accurate wording describing every Class-H ceiling as a **continuously optimized numerical maximum over the explicitly searched 1-, 2-, 3-, and 4-segment piecewise-constant-$c_s^2$ causal core families matched to thermodynamically consistent ($\delta\mu=0$) SLy + Chiral-EFT ($1.1\,n_0$) envelopes** (cross-checked against the 160-model 3-segment scan and all 13 Read et al. 2009 EOSs).
- Explicitly documented the exact separation ranges after removing the $+1.84\text{ MeV}$ envelope-matching discontinuity (see Additional Audit Fixes #1 below): **Tier-1a** stays strictly separated below all single-phase drip-crusted Class-S EOSs throughout $C \le 0.22, \Lambda_2 \ge 100, \bar{I} \ge 10, |\Sigma_2| \ge 2$; **Tier-0** stays strictly separated throughout $C \le 0.20$ (and $C \le 0.22$ for $k_2, |j_2|$), $\Lambda_2 \ge 200, \bar{I} \ge 10, |\Sigma_2| \ge 2$ (dipping $-0.26\%$ at $\Lambda_2 = 100$ and $-0.03\%$ at $\tilde{I}(0.22)$).

### 2.3 Old vs. New Numerical Tables, Fits, Radius Gaps, $R_{\min}^{\mathrm{H}}(M)$, and Abundance Bounds

**Table A — Old (Round-1) vs. New Class-H Compactness Maxima $C_{\max}^{\mathrm{H}}(X)$ and Radius Gaps $\Delta R/R$ (Table 4):**

| Observable $X$ | Old $C_{\max}^{\mathrm{H,T0}}$ | New $C_{\max}^{\mathrm{H,T0}}$ | Old $C_{\max}^{\mathrm{H,720}}$ | New $C_{\max}^{\mathrm{H,720(all)}}$ (Winner) | Old $\Delta R/R$ (drip vs 720) | New $\Delta R/R$ (drip vs 720) | Old $\Delta R/R$ (bare vs 720) | New $\Delta R/R$ (bare vs 720) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $\Lambda_2 = 100$ | 0.22487 | 0.22571 | 0.22222 | **0.22375** (1-seg) | +1.33% | **+0.61%** | +3.68% | **+2.99%** |
| $\Lambda_2 = 300$ | 0.18973 | 0.19063 | 0.18671 | **0.18845** (1-seg) | +3.87% | **+2.93%** | +6.80% | **+5.91%** |
| $\Lambda_2 = 500$ | 0.17422 | 0.17520 | 0.17118 | **0.17294** (1-seg) | +4.99% | **+3.97%** | +8.25% | **+7.29%** |
| $\Lambda_2 = 1000$ | 0.15435 | 0.15534 | 0.15124 | **0.15298** (1-seg) | +6.56% | **+5.44%** | +10.31% | **+9.25%** |
| $\Lambda_2 = 5000$ | 0.11349 | 0.11455 | 0.11191 | **0.11455** (3-seg) | +9.42% | **+7.21%** | +14.63% | **+12.58%** |
| $\bar{I} = 10$ | 0.20835 | 0.20903 | 0.20541 | **0.20696** (1-seg) | +2.42% | **+1.64%** | +5.04% | **+4.29%** |
| $\bar{I} = 15$ | 0.16044 | 0.16127 | 0.15716 | **0.15893** (1-seg) | +6.08% | **+4.96%** | +9.68% | **+8.62%** |
| $\bar{I} = 30$ | 0.10248 | 0.10329 | 0.10093 | **0.10329** (3-seg) | +10.59% | **+8.38%** | +16.32% | **+14.30%** |
| $|\Sigma_2| = 3$ | 0.18939 | 0.19019 | 0.18636 | **0.18806** (1-seg) | +4.30% | **+3.38%** | +7.20% | **+6.33%** |
| $|\Sigma_2| = 10$ | 0.13727 | 0.13825 | 0.13508 | **0.13791** (3-seg) | +7.63% | **+5.66%** | +11.91% | **+10.04%** |

**Table B — Old (Round-1) vs. New Fixed-$C$ Tidal Love Number Maxima $k_{2,\max}^{\mathrm{H}}(C)$ (Table 3):**

| $C$ | Old $k_2^{\mathrm{H,T0}}$ | New $k_2^{\mathrm{H,T0}}$ | Old $k_2^{\mathrm{H,720}}$ | New $k_2^{\mathrm{H,720(1s)}}$ | New $k_2^{\mathrm{H,720(all)}}$ | Old $k_{2,\min}^{\mathrm{S,drip}}$ | New $k_{2,\min}^{\mathrm{S,drip}}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.08 | 0.12515 | 0.13275 | 0.12001 | 0.11706 | **0.13275** (3-seg) | 0.24625 | 0.24772 |
| 0.12 | 0.14028 | 0.14770 | 0.13043 | 0.13302 | **0.14770** (3-seg) | 0.21948 | 0.21895 |
| 0.16 | 0.12799 | 0.13313 | 0.11511 | 0.12260 | **0.12260** (1-seg) | 0.16889 | 0.16854 |
| 0.18 | 0.11647 | 0.12061 | 0.10556 | 0.11202 | **0.11202** (1-seg) | 0.14260 | 0.14222 |
| 0.20 | 0.10327 | 0.10659 | 0.09452 | 0.09970 | **0.09970** (1-seg) | 0.11709 | 0.11675 |
| 0.22 | 0.08951 | 0.09202 | 0.08262 | 0.08659 | **0.08659** (1-seg) | 0.09294 | 0.09266 |
| 0.24 | 0.07564 | 0.07760 | 0.07030 | 0.07340 | **0.07340** (1-seg) | 0.07016 | 0.07003 |

*(Note: The $+0.0008\text{--}0.0011$ upward shift in Class-H $C_{\max}^{\mathrm{H}}$ relative to round 1 arises from eliminating the $+1.84\text{ MeV}$ enthalpy discontinuity in the old power-law CET envelope splice, combined with continuous multi-segment optimization; small downward shifts in Class-S $C_{\min}^{\mathrm{S}}$ reflect `DOP853` crust-tolerance fixes plus inclusion of `mSQM(B=40, ms=150)`.)*

- **Updated quartic & 3-regime piecewise fits**:
  - Tier-0 quartics refit on `DOP853` curves: max relative error dropped from `(0.105%, 0.202%, 0.117%)` to **`(0.012%, 0.159%, 0.050%)`** for $\Lambda_2, \bar{I}, |\Sigma_2|$.
  - Added dedicated Tier-1a 1-segment GW170817/NICER-window quartic fits (`max err = 0.001%, 0.008%, 0.004%`) plus exact-asymptotic **3-regime piecewise fits** (using Tier-1a(1s) below $X_1$, a quadratic crossover bridge on $[X_1, X_2]$, and Tier-0 above $X_2$) that cut full-range Tier-1a fit error from `0.639% / 0.721% / 0.691%` down to **`0.085% / 0.159% / 0.101%`**.
- **Updated continuous $R_{\min}^{\mathrm{H}}(M)$ (single-branch & twin-star)**:
  - Single-branch causal + pQCD maximum jump increased continuously from `450` to **`462.03 MeV/fm^3`** ($M_{\max,p} = 2.0002\,M_\odot$), lowering subsolar $R_{\min}^{\mathrm{H}}(M)$ at $M = (0.20, 0.30, 0.40, 0.50, 0.77)\,M_\odot$ from `(8.463, 7.715, 7.590, 7.666, 8.004) km` to **`(7.969, 7.417, 7.380, 7.473, 7.863) km`** and shifting the bare `MIT(57.5)` crossing mass from `0.40` to **`0.365 M_sun`**.
  - Continuous twin-star optimization along the primary-branch $2.0\,M_\odot$ threshold ($P_{1,\min} = 34.291\text{ MeV/fm}^3$, $\Delta\varepsilon_2 = 650\text{--}1750\text{ MeV/fm}^3$, strict $\mu_c < 2.6\text{ GeV}$ pQCD) lowered $R_{\min}^{\mathrm{H}}(M)$ at $M = (1.00, 1.21, 1.40, 1.80)\,M_\odot$ to **`(7.033, 6.185, 7.137, 8.857) km`**, explicitly showing that XTE J1814-338 ($7.0 \pm 0.4\text{ km}$) is accommodated by a pQCD-consistent third-family twin branch while remaining below causal single-phase Class-S ($7.766\text{ km}$ bare / $7.958\text{ km}$ drip), and verifying that the lowest pQCD-consistent twin mass in our pool is $0.8333\,M_\odot > 0.77\,M_\odot$.
- **Updated PSR J0737-3039A, GW170817+NICER, leverage ratio, and abundance bounds**:
  - Leverage ratio $|\partial\ln C_{\max}^{\mathrm{H}}/\partial\ln\bar{I}| / |\partial\ln C_{\max}^{\mathrm{H}}/\partial\ln\Lambda_2|$: `0.6424 / 0.1669 = 3.85x` $\to$ **`0.6382 / 0.1652 = 3.86x`**.
  - PSR J0737-3039A ($1.338185\,M_\odot$): `MIT(57.5)` bare `R_min^H(T0)` `11.665 -> 11.610 km` (`+7.17% -> +6.73%`), `R_min^H(720)` `11.885 -> 11.768 km` (`+8.89% -> +7.99%`); drip `+3.73%/+5.52%` $\to$ **`+3.27%/+4.58%`**; `IntBag(57.5, g=1)` ($\bar{I}=21.19$) `+12.18%/+7.59%` $\to$ **`+11.56%/+6.94%`** (T0) / **`+11.57%/+6.94%`** (T1a, at the 3-segment saturation edge $R_{\min}^{\mathrm{H,720}} = 15.277\text{ km}$).
  - GW170817 + NICER $1.4\,M_\odot$ at $\Lambda_2 = (190, 300, 580, 720, 1000)$: $R_{\min}^{\mathrm{H,T0}} = \mathbf{(10.088, 10.845, 12.101, 12.560, 13.308)\text{ km}}$ and $R_{\min}^{\mathrm{H,720}} = \mathbf{(10.192, 10.970, 12.265, 12.739, 13.513)\text{ km}}$.
  - Exact binomial 95% CL abundance bounds are wired dynamically inside `verify.py` directly to Table 4's $\Lambda_2 = 500$ log-compactness excesses ($D_{\mathrm{bare}} = 6.27\%$ T0 / $7.57\%$ T1a; $D_{\mathrm{drip}} = 2.76\%$ T0 / $4.06\%$ T1a; replacing the round-1 hardcoded `7.5%, 9.5%, 5.5%`):
    - Current NICER+GW170817 ($N=3, 8\%, 50\%$): $\sigma_D = 11.50\%$, $p_{\mathrm{det}} = 0.025$, $f_{\mathrm{SS}} < 100.0\%$.
    - Next-gen $N=20, (2\%, 10\%)$ bare vs T0: $f_{\mathrm{SS}} < \mathbf{29.8\%}$; bare vs T1a: $f_{\mathrm{SS}} < \mathbf{21.0\%}$.
    - Next-gen $N=50, (2\%, 10\%)$ bare vs T1a: $f_{\mathrm{SS}} < \mathbf{8.8\%}$.
    - Next-gen $N=50, (1\%, 5\%)$ drip vs T0: $f_{\mathrm{SS}} < \mathbf{16.4\%}$; drip vs T1a: $f_{\mathrm{SS}} < \mathbf{7.9\%}$.

---

## Response to Reviewer Request 3: Attribution to Zdunik, Fortin & Haensel (`arXiv:1611.01357`, Eqs. 9–10) and Exact Additions

- **Explicit citation and derivation attribution**: `SOLUTION.md` (Result #2, Derivation Sec. 3, Verification Part 2, Sources #7, and Comparison #1) explicitly cites **Zdunik, Fortin & Haensel (2017, A&A 599, A119, `arXiv:1611.01357`, Eqs. 9 and 10)**, quoting their whole-star vs. core compactness relation through $\mu_{\mathrm{cc}}/\mu_0$ verbatim.
- **Thin-crust strange-star law framed as an application of Eqs. (9)–(10)**: Presented $1 - 2C = e^{2 h_{\mathrm{drip}}}(1 - 2C_{\mathrm{bare}})$ directly as the application of Zdunik et al. Eqs. (9)–(10) to a thin pre-neutron-drip strange-star crust ($\Delta M_{\mathrm{crust}} \lesssim 3\times 10^{-5}\,M_\odot$). Using the consistent outer-crust branch enthalpy $h_{\mathrm{drip}}(4.3\times 10^{11}) = 0.010171$ improves agreement with full GR by $40\times$ to **$-0.0055\%$ at $0.40\,M_\odot$ and $-0.0021\%$ to $-0.0015\%$ across $1.40\text{--}1.95\,M_\odot$**, paired with $\le 2.13\times 10^{-5}$ invariance of $\Lambda_2, \Sigma_2, \bar{I}$ to obtain the $(C/C_{\mathrm{bare}})^5$ and $(C/C_{\mathrm{bare}})^2$ scalings.
- **Explicit statement and numerical verification of what $-2\Delta M_{\mathrm{env}}/r_b$ and $\delta_{\mathrm{env}}$ add** (`verify.py` Part 2):
  1. Separating $1 - 2M/r_b = 1 - 2C_b - 2\Delta M_{\mathrm{env}}/r_b$ makes the exact finite envelope-mass shift relative to bare-core compactness $C_b = M_b/r_b$ explicit without Zdunik et al.'s thin-crust Eq. (19) pressure estimate (for SLy4 $1.4\,M_\odot$ up to $1.1\,n_0$, $\Delta M_{\mathrm{env}} = 0.1266\,M_\odot$, omitting $-2\Delta M_{\mathrm{env}}/r_b$ shifts $C$ by **$-10.95\%$**).
  2. Including $e^{2\delta_{\mathrm{env}}}$ restores the exact non-asymptotic TOV remainder (distributed self-gravity $M - m(r)$ minus relativistic pressure $4\pi r^2 P(r)$ omitted between Eq. 1 and Eq. 2 of Zdunik et al.), eliminating the remaining **$+0.543\%$** error in $C$ for SLy4 $1.4\,M_\odot$ ($0.177560 \to 0.176601$, residual $4.66\times 10^{-12}$) and the **$9.50\times 10^{-2}$** error in $1-2C$ for the thick analytic Schwarzschild interior star at $r_b = 0.7R$ (residual $2.22\times 10^{-16}$).

---

## Additional Audit Fixes (Thermodynamic Consistency, Solver Accuracy, Stress Tests & Citations)

1. **Thermodynamically consistent ($\delta\mu = 0$) SLy + Chiral-EFT envelope bridge**: Replaced the old power-law splice between SLy ($\rho_m = 10^{14}\text{ g/cm}^3$) and Komoltsev & Kurkela (2022) Table I soft/stiff endpoints (which carried an unphysical $+1.84\text{ MeV}$ chemical-potential jump, violating Zdunik–Fortin–Haensel `1611.01357` Sec. 3.3 and artificially depressing $C_{\max}^{\mathrm{H}}$ by $\sim 0.0010$) with an exact $C^\infty$ causal cubic-$P(\mu)$ bridge (`max |h_int - ln(mu_L/mu_0)| = 2.41e-11`, verified in Part 0).
2. **Outer-crust enthalpy segment consistency**: Fixed `compute_sly_crust_enthalpy(4.3e11)` to evaluate the extrapolated outer-crust branch (`outer_crust_only=True`, $h = 0.010171$) matching `make_crusted_strange_star_eos` instead of entering SLy segment 2 (inner neutron-drip crust, $h = 0.009970$), reducing ZFH Eqs. (9)–(10) error by $40\times$ to $-0.0055\%$ to $-0.0015\%$.
3. **Strict $\mu_c < 2.6\text{ GeV}$ pQCD filter & `DOP853` outer-crust solver precision**: Fixed `pqcd_consistent` to reject $\mu_c \ge \mu_H = 2.6\text{ GeV}$ (previously returned `True`), implemented segment-pressure-scaled `atol`, capped low-density outer-crust `max_step = 0.2 km` (eliminating a $0.26\%$ event-clamp glitch at $C = 0.10$) while using adaptive `DOP853` in the core, and upgraded `exact_ext_pool` screening from linear interpolation to high-order `CubicSpline` with `brentq` verification.
4. **Additional physics stress tests in `verify.py`**: Added a 7PN electric octupolar ($\Lambda_3$) cross-check to Part 1b ($\Lambda_3 = 483.56$ vs $445.08$, $\rho_{\text{ET-D}} = 8{,}563$), extreme Class-S robustness checks (`mSQM(B=35, ms=200, a4=0.65)+drip` and sub-conformal `cs2=0.25+drip`) + $M_{\max} > 2.0\,M_\odot$ confirmation on `2ph_QS` in Part 3, and 4-segment non-monotonic cross-checks.
5. **Primary-source citations, author names & equation numbers verified directly against downloaded arXiv LaTeX/PDF**:
   - Corrected author lists & initials directly from arXiv `.tex` sources: `Gao, D., Kuan, H.-J., Zhou, Y., Miao, Z., Gao, Y., Zhang, C. & Zhou, E.` (`2512.24703`, cleanly separated from `2601.21911`'s $\rho_{1\sigma} \gtrsim 4\times 10^4$), `Zhang, K.` (`2601.21911`), `Dong, X.` (`2604.21379`), and `Miyazono, H.` (`2612.18223`).
   - Completed full title for `Carlomagno et al. (2026, arXiv:2610.17230)`, corrected `Sagun et al. (2023, arXiv:2306.12326)` `Sec. III` $\to$ `Secs. 2–3`, clarified `Xie et al. (2025, arXiv:2506.22781)` parameter convention $g = \lambda/\pi$ and `Read et al. (2009, arXiv:0812.2163)` Table III SLy4 residual-adjusted benchmark values.
   - Verified equation numbers: Henry, Faye & Blanchet (`2005.13367`) **`Eq. (1.7)`**, Miyazono, Kyutoku & Yagi (`2612.18223`) **`Eqs. (6), (19), and (93)`**, Komoltsev & Kurkela (`2111.05350`) **`Table I & Secs. II–III (Eqs. 3–14)`**, and Witten (1984) / Farhi & Jaffe (1984) bibliographic records.
