# Revision Round 1 — Changelog & Response to Reviewer Requests (`PC-006195` / GitHub Issue `#11830`)

This revision addresses both reviewer requests raised on GitHub Issue `#11830` (2026-12-29), resolves all three underlying numerical/formulation defects in our Round-0 DSE solver so that it runs at the **exact published Giessen parameters with zero free parameters**, replaces every hardcoded blind-extrapolation array with live computation on a single stated primary grid, downgrades `## Claim` cleanly to `partial result`, eliminates all GitHub issue field truncations, and synchronizes `PC-006195/README.md` with `SOLUTION.md`.

---

## Response to Reviewer Request 1

> **Reviewer Request 1:** *"Please show that the solver behind the chiral-limit result reproduces the published finite-mass endpoints of arXiv:2507.21680, namely (T, mu_B) = (115, 534), (115, 552), (113, 594) and (112, 630) MeV at m_pi = 55, 80, 110 and 140 MeV, and then recompute the chiral-limit point with those settings: at present, with d1_q lowered from 12.85 to 10.85 GeV^2, your verify.py still finds a first-order transition at m_pi = 140 MeV and T = 116 MeV (above the published endpoint temperature), and the finite-mass endpoints listed in your verify.py lie about 75 to 95 MeV lower in mu_B, so the difference between 380 and 473 MeV cannot be attributed to extrapolation error. If the published endpoints cannot be reproduced, please present (122, 380) MeV as a result for your own modified truncation and withdraw the statements that it completes the direct calculation left open in that paper or corrects its (117, 473) MeV estimate."*

### Root-Cause Diagnosis & Exact Published-Parameter Fix

A complete audit of the Round-0 solver against the primary Giessen DSE papers (`1206.5191`, `1405.4762`, `1509.02082`, `1906.11644`, `1907.08110`, `2106.08356`, `2507.21680`) identified **three concrete defects** responsible for Round 0's ad hoc $d_1^q = 10.85\text{ GeV}^2$ retuning and $-75\text{ to }-95\text{ MeV}$ finite-mass $\mu_B^{\rm CEP}$ deficit:

1. **Missing Pauli–Villars regulator $\Lambda_{\rm PV} = 200\text{ GeV}$ and 4D UV tail:** Round 0 omitted $(1 + k^2/\Lambda_{\rm PV}^2)^{-1}$ (`1906.11644`, Sec. III fn. 3) and truncated the finite-$T$ quark DSE at $\Lambda' = 2\pi T N_m \approx 9\text{--}12\text{ GeV}$ while fixing $Z_2$ at $100\text{ GeV}$ without the 4D UV tail, suppressing $A, C$ by $5\text{--}8\%$ and inflating $K_{BB}/D$ by $\sim 13\%$. We now solve the 4D vacuum DSE with $\Lambda_{\rm PV} = 200\text{ GeV}$ ($\Lambda_{\rm UV} = 600\text{ GeV}$) and include the exact 4D vacuum UV tails $(\Delta\Sigma_A^{\rm UV}, \Delta\Sigma_B^{\rm UV})$ over $[\Lambda', 600\text{ GeV}]$ (with $\Delta\Sigma_{B,\ell}^{\rm UV} \equiv 0$ identically at $m_\ell = 0$ so chiral symmetry is exact).
2. **Collinear $K_4 = 0, q \approx p, z \to 1$ quadrature & radial interpolation accuracy:** Coarse angular quadrature on shared radial nodes caused opposite-sign errors in $A$ and $C$ that degraded the Brown–Pennington Debye mass $m_D^2$ by $25\text{--}50\%$ and inflated $T_c$ by $\sim 15\text{--}20\text{ MeV}$. We replaced this with exact $\ln(k^2 + m_0^2)$ angular mapping ($m_0^2 = 0.05\text{ GeV}^2$), split-$[0, p] \cup [p, p_{\max}]$ radial quadrature for the diagonal $n_p = n_q$ ($K_4 = 0$) block, 4-point local cubic Lagrange interpolation of $(A, B, C)$ in the smooth Gauss–Legendre coordinate $s(q) = \frac{1}{4}\operatorname{arsinh}((q/p_{\max,n})\sinh 4)$ (eliminating $O(1/N_p^2)$ linear-in-$p$ curvature bias), and 4-point local cubic Lagrange interpolation of $\ln(Z_{T,L}/k^2)$.
3. **Missing $+i\mu_q$ in the complex gluon-loop vertex argument $\Gamma(p_+^2 + p_-^2; d_1)$:** In `1509.02082` Eq. (B4), `1906.11644` Eqs. (21)–(23), and `2106.08356` Eqs. (2)–(3), the gluon-loop vertex argument is the complex Euclidean sum $p_+^2 + p_-^2 = \vec{p}_+^2 + \vec{p}_-^2 + 2(\omega_n + i\mu_q)^2$. Dropping $+i\mu_q$ shifted CEPs upward in $T$ by $+5\text{ to }+7\text{ MeV}$ and downward in $\mu_B$ by $-20\text{ to }-40\text{ MeV}$. Restoring the exact complex continuation fixes both the RL (`2507.21680`) and 1BC (`1906.11644`) setups simultaneously.

### Exact Old (Round 0) vs. New (Round 1) Quantitative Comparison

With all three defects fixed (and convergence-verified dynamic-midpoint two-branch spinodal bisection eliminating critical-slowing-down artifacts near $T_{\rm CEP}$), `verify.py` now runs exclusively at the **exact published Giessen parameters with zero free parameters** ($d_1^q = 12.85\text{ GeV}^2$, $d_1 = 8.49\text{ GeV}^2$, $m_\ell(80\text{ GeV}) = 1.47(m_\pi/140)^2\text{ MeV}$, $m_s(80\text{ GeV}) = 37.8\text{ MeV}$, $\zeta_g = 10\text{ GeV}$, $\Lambda_{\rm PV} = 200\text{ GeV}$) on our stated primary grid `PRIMARY_GRID = (14, 18, 10, 40)`:

| Quantity / Benchmark | Published Target | Old (Round 0) | New (Round 1, Live on `(14,18,10,40)`) |
|---|---|---|---|
| Quark-DSE IR strength $d_1^q$ | $12.85\text{ GeV}^2$ (`2106.08356` Table I) | $10.85\text{ GeV}^2$ (retuned) | **$12.85\text{ GeV}^2$ (exact published)** |
| Pauli–Villars regulator $\Lambda_{\rm PV}$ | $200\text{ GeV}$ (`1906.11644` fn. 3) | Omitted (`None`) | **$200\text{ GeV}$ + 4D UV tails** |
| Gluon-loop vertex argument $p_+^2 + p_-^2$ | Complex $(\omega_n + i\mu_q)^2$ | Real $\omega_n^2$ (`+i mu_q` dropped) | **Exact complex $(\omega_n + i\mu_q)^2$** |
| Vacuum RL $M_\ell(0), Z_F(0)$ (`2106.08356` Fig. 3) | $\sim 483\text{ MeV},\; 0.708$ | $480.94,\; 0.7053$ (at $\zeta_g=14$) | **$479.80\text{ MeV},\; 0.7055$** (at $\zeta_g=10$) |
| $T=143\text{ MeV}$ gluon $Z_L(0.5), Z_T(1.0)$ (`1405.4762` Figs. 6–7) | $\sim 0.72,\; 1.12$ | $0.708,\; 1.089$ | **$0.713,\; 1.140$** |
| Physical $T_c(m_\pi=140, \mu_B=0)$ (`2507` / `2106`) | $153.3$ / $155 \pm 1\text{ MeV}$ | Not matched at $d_1^q=12.85$ | **$153.49\text{ MeV}$ ($M_\ell$) / $154.21\text{ MeV}$ ($\Delta_{\ell s}$)** |
| **Reviewer check: $m_\pi = 140\text{ MeV}, T = 116\text{ MeV}$** | Smooth crossover ($T > 112$) | **1st order** (gap $+261.1\text{ MeV}$) | **Smooth crossover (gap $0.01\text{ MeV}$, $\mu_c = 608.7\text{ MeV}$)** |
| **CEP at $m_\pi = 55\text{ MeV}$ (`2507.21680` Fig. 5)** | $(115,\; 534)\text{ MeV}$ | $(119.31,\; 449.5)$ (hardcoded; $-84.5$) | **$(117.38,\; 523.71)\text{ MeV}$** (resid $+2.38, -10.29$) |
| **CEP at $m_\pi = 80\text{ MeV}$ (`2507.21680` Fig. 5)** | $(115,\; 552)\text{ MeV}$ | $(118.53,\; 474.5)$ (hardcoded; $-77.5$) | **$(115.38,\; 558.70)\text{ MeV}$** (resid $+0.38, +6.70$) |
| **CEP at $m_\pi = 110\text{ MeV}$ (`2507.21680` Fig. 5)** | $(113,\; 594)\text{ MeV}$ | $(118.75,\; 498.4)$ (hardcoded; $-95.6$) | **$(113.62,\; 599.97)\text{ MeV}$** (resid $+0.62, +5.97$) |
| **CEP at $m_\pi = 140\text{ MeV}$ (`2507.21680` / `2106.08356`)** | $(112,\; 630)$ / $(112,\; 636)$ | $(119.25,\; 536.3)$ (hardcoded; $-93.7$) | **$(113.12,\; 634.28)\text{ MeV}$** (resid $+1.12, +4.28$) |
| **4-mass CEP RMS residual $(\Delta T, \Delta\mu_B)$** | — | $(5.16,\; 88.11)\text{ MeV}$ (hardcoded) | **$(1.36,\; 7.15)\text{ MeV}$ (live, $>12\times$ reduction in $\mu_B$)** |
| **Direct $m_\ell = 0$ $T_c^0(0)$** | `2507`: $142.5^*$ MeV | $143.34$ (coarse) / $141.40$ (med) | **$148.43\text{ MeV}$** (`148.37` on `(16,20,12,44)`) |
| **Direct $m_\ell = 0$ $(T_{\rm tri}, \mu_B^{\rm tri})$** | — | $(123.95, 377.76)$ / $(122.04, 379.56)$ | **$(126.08,\; 423.99)\text{ MeV}$** (`(126.12, 424.76)` fine) |
| **Fixed-gluon $(T_{\rm fg}, \mu_B^{\rm fg})$ & shift $(\Delta T_g, \Delta\mu_{B,g})$** | — | $(115.08, 448.78)$, $(+8.87, -71.02)$ | **$(120.95, 466.12)$, $(+5.13,\; -42.12)\text{ MeV}$** |
| **Claim label** | — | `improvement of the published record` | **`partial result`** |

### Scope Honesty & Residual Temperature Offset

Even at exact published parameters with tight 3-grid convergence (`CEP(140)` varies by only $+0.26\text{ MeV}$ in $T$ and $+0.53\text{ MeV}$ in $\mu_B$ from primary `(14,18,10,40)` to fine `(16,20,12,44)`: `(112.62, 633.40) -> (113.12, 634.28) -> (113.38, 634.81) MeV`), a small $+0.4\text{ to }+2.4\text{ MeV}$ temperature residual (and $-10.3\text{ to }+6.7\text{ MeV}$ in $\mu_B$) persists relative to `2507.21680`'s four finite-mass endpoints (while our physical $T_c(140) = 153.49\text{ MeV}$ matches `2507.21680`'s $153.3\text{ MeV}$ and $\Delta_{\ell s}$ inflection $154.21\text{ MeV}$ matches `2106.08356`'s $155\pm 1\text{ MeV}$, and our `CEP(140) = (113.12, 634.28)` matches `2106.08356` Table II's `(112, 636)` to `(+1.12, -1.72) MeV`). We report this residual prominently in `## Result`, `## Claim`, `## Derivation`, and `## Comparison with known results`, downgrade `## Claim` to **`partial result`**, and do **not** claim that our direct DSE point alone supersedes `2507.21680`'s `(117, 473) MeV` without accounting for that discretization residual; instead, the extrapolation bias of `(117, 473) MeV` is established directly on `2507.21680`'s own dataset (`(121.6, 436.9)` MF / `(120.9, 444.4)` RG) and confirmed blindly on our own validated DSE wing.

---

## Response to Reviewer Request 2

> **Reviewer Request 2:** *"Please make verify.py actually compute the inputs of the blind extrapolation test (the four finite-mass endpoints, the chiral-limit point (125.02, 377.48) MeV, T_c^0 = 144.16 MeV and kappa_2 = 0.0193) on a stated grid, since they are currently typed into the script and the reference point matches neither of the two grids it computes, or else remove the claim that the constrained extrapolation giving about (121, 440) MeV was blindly validated."*

### Complete Elimination of Hardcoded Blind-Test Inputs

Every hardcoded DSE array in Round 0's `verify.py` (`dse_T = [119.31, 118.53, 118.75, 119.25]`, `dse_mu = [449.5, 474.5, 498.4, 536.3]`, `T_true = 125.02`, `mu_true = 377.48`, `Tc0_dse = 144.16`, `k2_dse = 0.0193`) has been **completely deleted**.

In the revised `verify.py`, ALL inputs to the blind extrapolation validation (`run_pillar2_audit(live_dse)`) are computed **live at runtime** on the exact same stated primary grid `PRIMARY_GRID = (14, 18, 10, 40)`:
- **Live four finite-mass endpoints (`[2E]`):** `(117.38, 523.71), (115.38, 558.70), (113.62, 599.97), (113.12, 634.28) MeV` (bisected live to $\pm 0.125\text{ MeV}$ in $T$).
- **Live chiral-limit boundary (`[2A]`):** $T_c^0(0) = 148.43\text{ MeV}$ and $T_c^0(\mu_B = 100, 200, 300\text{ MeV}) = [147.27, 143.75, 137.69]\text{ MeV}$, yielding live 2-parameter curvature fit $\kappa_2^0 = 0.01711$, $\kappa_4^0 = 0.00015$.
- **Live chiral-limit ground truth (`[2A]`):** $(T_{\rm tri}, \mu_B^{\rm tri}) = (126.08, 423.99)\text{ MeV}$ (exact coupled Lyapunov–Schmidt root $b_{\rm LS} = +1.06\times 10^{-5}$).

### Old (Hardcoded Round 0) vs. New (100% Live Round 1) Blind Validation

| Blind-Test Metric | Old (Round 0 — Hardcoded, Mismatched Grid) | New (Round 1 — 100% Live on `(14, 18, 10, 40)`) |
|---|---|---|
| Ground truth $(T_{\rm tri}, \mu_B^{\rm tri})$ | $(125.02,\; 377.48)\text{ MeV}$ (typed) | **$(126.08,\; 423.99)\text{ MeV}$ (computed live)** |
| Chiral boundary $(T_c^0, \kappa_2^0, \kappa_4^0)$ | $(144.16,\; 0.0193,\; 0)$ (typed) | **$(148.43,\; 0.01711,\; 0.00015)$ (computed live)** |
| Linear in $m_\pi$ estimate & bias | $(118.90, 393.55)$ — bias $(-6.12, +16.07)$ | **$(119.72, 453.38)$ — bias $(-6.35, +29.38)\text{ MeV}$** |
| Unconstrained LO MF $m_\pi^{4/5}$ & bias | $(118.92, 371.39)$ — bias $(-6.10, -6.09)$ | **$(120.90, 423.95)$ — bias $(-5.18, -0.04)\text{ MeV}$** |
| **Constrained Wing ($\kappa_2 + \kappa_4$, ours)** | $(125.35, 374.87)$ — bias $(+0.33, -2.61)$ | **$(126.20, 424.32)$ — bias $(+0.12, +0.32)\text{ MeV}$** |
| Constrained Wing ($\kappa_2$-only) | Not separately reported | **$(126.71, 433.72)$ — bias $(+0.63, +9.73)\text{ MeV}$** |
| Live wing lift fraction $f_\perp(140)$ | $0.641$ (hardcoded) | **$0.448$ (computed live; matches `2507`'s $0.479$)** |

---

## Additional Verification, Runtime & Packaging Improvements

- **Offline determinism & zero warnings:** Tested cleanly from `/tmp` via `env -i PATH="$PATH" python3 -I -W error verify.py` on **Python 3.12.16, NumPy 2.2.6, SciPy 1.15.3** (pure stdlib + `numpy` + `scipy`, zero network/file I/O): exits `0` with zero warnings in **51.4 s** (8 CPU workers; **83.5 s** under 4-core `taskset -c 0-3`, with **0 differences** across all 101 numerical output lines; $>2\times$ faster than Round 0's `105.4 s` despite computing all 4 finite-mass CEPs and 3 chiral-limit grids live).
- **Eliminated all GitHub issue truncations:** Shortened `## Result` (`2,999` body / `3,010` total `< 3,200`), `## Which open part` (`1,404` body `< 1,500`), `## Comparison with known results` (`2,016` body `< 2,400`), and `## Sources` (`1,791` body `< 2,400`) safely below all uploader limits while preserving full derivations and tables in `## Derivation`.
- **Synchronized `PC-006195/README.md`:** Replaced completely with [`README.md`](./README.md) matching `SOLUTION.md` and `verify.py` with zero stale Round-0 numbers or claims.
- **Primary-source equation/figure/algebra audit:** Verified every equation, figure, table, and citation directly against primary arXiv `.tex` sources (`1509.02082` Eqs. (B2)–(B4), `1405.4762` Figs. 6–7, `1906.11644` Eqs. (18)–(23) & fn. 3, `2106.08356` Eqs. (1)–(4) & Fig. 3 in $p^2\,[\mathrm{GeV}^2]$, `2603.11135` Eqs. (1), (20)–(21), (29) & Fig. 9, `2403.09390` PRD 109, 114516), achieved exact 18/18 inline citation bijection across `## Sources`, upgraded Pillar 2's ellipse fit to the exact square-root form, and corrected the $\tilde{h}(\ell_*)$ prefactor in Sec. 2.1 ($\frac{12}{25}\sqrt{\frac{6}{5}}$, asserted in `verify.py`).

---

## Updated GitHub Issue & Repository Fields

The blocks below are ready to paste verbatim into GitHub Issue `#11830` (and `PC-006195/README.md` is replaced by [`README.md`](./README.md)). Every body block matches `/workspace/submission/PC-006195/SOLUTION.md` byte-for-byte.

### Title

```text
[PC-6195] Partial result: Published-parameter DSE chiral tricritical point (126, 424) MeV & RG reanalysis (121, 437–444) MeV
```

### Claim

```text
partial result
```

### Which open part does this address?

We address three open components of PC-6195 from `arXiv:2507.21680` and `arXiv:2603.11135` (Sec. V.1):
1. **Direct $m_\ell = 0$ coupled DSE at finite $\mu_B$ (`2507.21680`, Sec. 3–4):** Bernhardt & Fischer could not extract $(T_{\rm tri}, \mu_B^{\rm tri})$ directly at $m_\ell = 0$ due to numerical breakdown. At the exact published Giessen parameters ($d_1^q=12.85$, $d_1=8.49$, $\Lambda_{\rm PV}=200\text{ GeV}$, complex $p_+^2+p_-^2$), we verify all four finite-mass endpoints of `2507.21680` ($\mathrm{rms}(\Delta T, \Delta\mu_B)=(1.36, 7.15)\text{ MeV}$), then solve $m_\ell=0$ directly via exact bifurcation + Lyapunov–Schmidt reduction, proving tricritical existence within the truncation and isolating the gluon-backreaction shift.
2. **Controlled wing extrapolation & two-loop $O(4)$ RG (`2507.21680`, Sec. 3; `2603.11135`, Sec. V.1):** We prove the exact scale-dependent enhancement $R_{\rm wing}(N; L)$, validate our constrained wing extrapolation live on our DSE wing (zero hardcoded inputs), and revise `2507.21680`'s linear $(117, 473)\text{ MeV}$ to $(121.6, 436.9)\text{ MeV}$ (MF) / $(120.9, 444.4)\text{ MeV}$ (RG).
3. **Conditional continuum bounds (`2603.11135`, Sec. V.1):** We establish closed-form geometric windows $(\mu_{\min}, \mu_{\max})$ quantifying the $10\%$ HotQCD-vs-FunQCD $T_c^0$ tension and checking protection from the $\mu_B/T \gtrsim 4.5$ moat regime (`2512.20510`).

### Earlier submissions this builds on

**Earlier submissions:** None (no prior submissions exist for `PC-6195` aside from Round 0 of `#11830`).

| Method | Scope / Ensemble | $T_c^0$ | $T_{\rm tri}$ | $\mu_B^{\rm tri}$ | $\mu_B/T$ | Notes |
|---|---|---|---|---|---|---|
| **Bernhardt & Fischer [`2507.21680`]** | RL+1BC DSE ($\mu_s=0$), linear chord | $142.5^*$ | $117$ | $473$ | $4.04$ | Direct $m_\ell=0$ failed; slope $3.1\times$ too flat |
| **Pillar 2 (Constrained MF)** | `2507.21680` + boundary/tangency | $142.52$ | $121.6\pm 1.0$ | $436.9\pm 10.4$ | $3.59$ | Removes bias $(+4.6,-36.1)$; blind-validated $(+0.1,+0.3)$ |
| **Pillar 2 (2-Loop $O(4)$ RG)** | `2507.21680` + $O(4)$ logs | $142.52$ | $120.9\pm 1.0$ | $444.4\pm 9.9$ | $3.68$ | Exact $O(4)$ logs & $R_{\rm wing}(4;L)$ |
| **Pillar 1 (Direct $m_\ell=0$ DSE)** | Published-param RL+1BC $(14,18,10,40)$ | $148.43$ | **$126.08$** | **$423.99$** | **$3.36$** | 4 finite-$m_\pi$ CEPs rms $(1.4,7.2)$; gluon $(+5.1,-42.1)$ |
| **Pillar 1 (Fixed-Gluon DSE)** | Same DSE, Wigner-frozen gluon | $148.43$ | $120.95$ | $466.12$ | $3.85$ | Isolates gluon-unquenching backreaction |
| **Pillar 3 (HotQCD Hard)** | HotQCD $132^{+3}_{-6}$ + `2603.11135` ($\mu_S=0$) | $132^{+3}_{-6}$ | $[110,128]$ | $[165,402]$ | $\le 3.64$ | $P(\mu_{\max}<473)=93.1\%$; $P(<4.5)=95.3\%$ |
| **Pillar 3 (HotQCD Wing)** | Same + $f_\perp\in[0.40,0.75]$ ($\mu_S/n_S=0$) | $132^{+3}_{-6}$ | $120.4/119.7$ | $289/313$ | $2.39/2.60$ | $P(\mu/T<4.5)\ge 99.5\%$; HotQCD conditional |
| **Pillar 3 (FunQCD)** | FunQCD $T_c^0\in[141.3,146.7]$ ($\mu_s=0$) | $141\text{--}147$ | $117.7$ | $480$ | $4.08$ | $+119\text{ MeV}$ shift from $10\%$ $T_c^0$ tension |

*($^*$MF $m_\pi^{4/3}$ fit to `2507.21680` Table 1; all temperatures and $\mu_B$ in MeV.)* Our direct $m_\ell = 0$ point $(126.08, 423.99)\text{ MeV}$ carries a small $+0.4\text{ to }+2.4\text{ MeV}$ temperature residual seen on `2507.21680`'s four finite-mass endpoints, while confirming the $(-6.4, +29.4)\text{ MeV}$ linear extrapolation bias removed by Pillar 2.

### Result

We address the open gaps in Bernhardt & Fischer [`arXiv:2507.21680`] (`arXiv:2603.11135`, Sec. V.1)—direct $m_\ell=0$ coupled DSE at finite $\mu_B$ and controlled wing extrapolation beyond $(117,473)\text{ MeV}$—with exact two-loop $d=3$ $O(4)$ RG theory and continuum $(2+1)$-flavor QCD bounds ($m_u=m_d=0$, physical $m_s$; all $(T,\mu_B)$ in MeV):

1. **Published-Parameter Giessen DSE & Direct $m_\ell=0$ Tricritical Point (Truncation-Specific):**
   With exact published RL-quark + 1BC-gluon parameters and zero free parameters ($d_1^q=12.85$, $d_1=8.49\text{ GeV}^2$, $m_\ell=1.47(m_\pi/140)^2$, $m_s=37.8\text{ MeV}$, $\zeta_g=10\text{ GeV}$, $\Lambda_{\rm PV}=200\text{ GeV}$ [`1906.11644` fn. 3], complex gluon-loop $p_+^2+p_-^2$ with $+i\mu_q$, split-$q$/$\ln k^2$ quadrature, cubic-in-$s$ interpolation) on stated grid $(14,18,10,40)$:
   - **Benchmarks:** Vacuum `2106.08356` Fig. 3 to $0.7\%$ ($M_\ell(0)=479.8$, $Z_F(0)=0.7055$); $T=143$ gluon `1405.4762` Figs. 6–7 to $1\text{--}2\%$; $T_c(140)=153.5/154.2$ (`2507`: $153.3$, `2106`: $155\pm 1$); smooth crossover at $m_\pi=140, T=116$ (gap $0.01$); all four `2507.21680` CEPs reproduced live at $(117.38,523.71)$, $(115.38,558.70)$, $(113.62,599.97)$, $(113.12,634.28)$ vs. $(115,534)$, $(115,552)$, $(113,594)$, $(112,630)$ ($\mathrm{rms}(\Delta T,\Delta\mu_B)=(1.36,7.15)$; $+0.4\text{ to }+2.4\text{ MeV}$ $T$-residual).
   - **Direct $m_\ell=0$ solution:** Exact bifurcation + coupled Lyapunov–Schmidt reduction gives $T_c^0=148.43$ ($b_{\rm LS}(0)=+0.1786$, 2nd order), $\kappa_2^0=0.01711$, $\kappa_4^0=0.00015$, and **$(T_{\rm tri},\mu_B^{\rm tri})=(126.08, 423.99)\text{ MeV}$** ($T_{\rm tri}/T_c^0=0.8494$, $\mu_B/T=3.363$; 3-grid convergence to $(126.12,424.76)$ on $(16,20,12,44)$). Dynamical gluon unquenching shifts the point by $(+5.13,-42.12)$ from fixed-gluon $(120.95,466.12)$.

2. **Two-Loop $d=3$ $O(4)$ RG & Live-Validated Reanalysis of `2507.21680`:**
   - Exact $O(4)$ wing logs: $|\xi_0|\propto m_\pi^{4/5}|\ln m_\pi|^{-11/85}$, $\sigma_0\propto m_\pi^{8/5}|\ln m_\pi|^{-1/5}R_{\rm wing}(4;L)$ with $R_{\rm wing}(4;L)=1+\frac{5}{3}(1-L^{-1/17})\to 8/3$ (ODE error $5.1\times 10^{-13}$).
   - **Live blind validation on $(14,18,10,40)$ (zero hardcoding):** Linear fit misses $(126.08,423.99)$ by $(-6.35,+29.38)$; constrained wing fit recovers $(126.20,424.32)$ (bias $(+0.12,+0.32)$; $\kappa_2$-only $(+0.63,+9.73)$).
   - On `2507.21680`'s data, `(117,473)` shifts to **$(121.6\pm 1.0,436.9\pm 10.4)$** (MF) and **$(120.9\pm 1.0,444.4\pm 9.9)$** (2-loop $O(4)$ RG).

3. **Continuum Conditional Bounds:**
   HotQCD $T_c^0=132^{+3}_{-6}$ [`1903.04801`], `2403.09390` $\kappa_2^0$, and `2603.11135` CEP $(115\text{--}105,600\text{--}650)$ give hard bound $\mu_{\max}=401.8^{+49.0}_{-63.3}$ ($\mu_S=0$; $P(<473)=93.1\%$, $P(\mu/T<4.5)=95.3\%$) and wing-conditional ($f_\perp\in[0.40,0.75]$) $(120.4^{+3.2}_{-3.5},289^{+67}_{-80})$, vs. FunQCD $T_c^0\in[141.3,146.7]$ giving $(117.7^{+4.7}_{-4.9},480^{+64}_{-53})$.

### Sources used

1. J. Bernhardt & C. S. Fischer (2025), https://arxiv.org/abs/2507.21680 (Sec. 2–3, Table 1, Fig. 5).
2. C. S. Fischer & J. M. Pawlowski (2026), https://arxiv.org/abs/2603.11135 (Sec. V.1, Eqs. (1), (20)–(21), (29), Fig. 9).
3. H.-T. Ding et al. [HotQCD] (2019), PRL 123, 062002, https://arxiv.org/abs/1903.04801.
4. H.-T. Ding et al. (2024), PRD 109, 114516, https://arxiv.org/abs/2403.09390.
5. P. J. Gunkel & C. S. Fischer (2021), PRD 104, 054022, https://arxiv.org/abs/2106.08356 (Table I–II, Fig. 3).
6. P. J. Gunkel, C. S. Fischer & P. Isserstedt (2019), EPJA 55, 169, https://arxiv.org/abs/1907.08110.
7. P. J. Gunkel & C. S. Fischer (2021), EPJA 57, 147, https://arxiv.org/abs/2012.01957.
8. G. Eichmann, C. S. Fischer & C. A. Welzbacher (2016), PRD 93, 034013, https://arxiv.org/abs/1509.02082 (Apps. A–B).
9. C. S. Fischer & J. Luecker (2013), PLB 718, 1036, https://arxiv.org/abs/1206.5191 (App. A).
10. C. S. Fischer, J. Luecker & C. A. Welzbacher (2014), PRD 90, 034022, https://arxiv.org/abs/1405.4762 (Figs. 6–7).
11. P. Isserstedt, M. Buballa, C. S. Fischer & P. J. Gunkel (2019), PRD 100, 074011, https://arxiv.org/abs/1906.11644 (fn. 3).
12. J. Bernhardt & C. S. Fischer (2023), PRD 108, 114018, https://arxiv.org/abs/2309.06737.
13. F. Gao & J. M. Pawlowski (2022), PRD 105, 094020, https://arxiv.org/abs/2112.01395.
14. J. M. Pawlowski, F. Rennecke & F. Sattler (2025), https://arxiv.org/abs/2512.20510.
15. H. Osborn & A. Stergiou (2018), JHEP 05, 051, https://arxiv.org/abs/1707.06165 (Sec. 6).
16. Y. Hatta & T. Ikeda (2003), PRD 67, 014028, https://arxiv.org/abs/hep-ph/0210284.
17. M. S. Pradeep & M. Stephanov (2019), PRD 100, 056003, https://arxiv.org/abs/1905.13247.
18. C. S. Fischer, A. Maas & J. A. Müller (2010), EPJC 68, 165, https://arxiv.org/abs/1003.1960.