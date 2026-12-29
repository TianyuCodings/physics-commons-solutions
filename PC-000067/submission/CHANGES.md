# Revision Summary — PC-000067 (Response to Issue #11848 Reviewers)

This document lists each of the three reviewer requests on issue `#11848` and documents the mathematical corrections, recomputed old vs. new numbers, withdrawn/narrowed claims, and verification checks implemented in `SOLUTION.md` and `verify.py`.

---

## Request 1: Correct the non-negative opacity condition ($\kappa_a \ge 0$ and $\kappa_a + \kappa_b \ge 0$, not $\kappa_b \ge 0$) and redo constrained fits

### What was wrong previously
In the previous submission, `gls_fit(..., nonneg=True)` applied box bounds $\kappa_a \ge 0, \kappa_b \ge 0, \kappa_{\mathrm{loc}} \ge 0$ to $\delta\kappa(x) = \kappa_a + \kappa_b x + \kappa_{\mathrm{loc}} G(T)$ on $x = \log_{10}(T_c/T)/0.9 \in [0, 1]$. As the reviewers correctly pointed out, non-negativity of the linear term on $x \in [0, 1]$ is $\kappa_a \ge 0$ and $\kappa_a + \kappa_b \ge 0$ (plus $\kappa_{\mathrm{loc}} \ge 0$), whereas $\kappa_b \ge 0$ imposes the strictly stronger constraint of a *monotonically outward-increasing* smooth opacity profile.

### How it was addressed
- Replaced the box-bounded SLSQP routine with an exact global active-set KKT convex quadratic programming solver (`gls_fit_ineq` in `verify.py`, Section 5) enforcing the true non-negative linear inequality constraints $\kappa_a \ge 0$, $\kappa_a + \kappa_b \ge 0$, and $\kappa_{\mathrm{loc}} \ge 0$ (`A_NONNEG_3`, and `A_NONNEG_2LIN` for the 2-parameter linear fit), while retaining the monotone cone ($\kappa_a \ge 0, \kappa_b \ge 0, \kappa_{\mathrm{loc}} \ge 0$, `A_MONO_3`) separately with explicit labeling.
- **Old vs. new numbers (5 global observables `GG24 + BA04`, fiducial CLES $D_R$ mixing):**

| Quantity (3-param opacity) | Old (monotone $\kappa_b \ge 0$) | **New (true non-negative $\kappa_a + \kappa_b \ge 0$)** | New optimum $(\kappa_a, \kappa_b, \kappa_{\mathrm{loc}})$ |
|---|---|---|---|
| AGSS09met $\chi^2_5(2\mathrm{d})$ / $+\Gamma_1(3\mathrm{d})$ | $8.83$ ($p=0.012$) / $9.19$ ($p=0.027$) | **$7.28$ ($p=0.026$) / $7.64$ ($p=0.054$)** | $(+12.4, -12.4, +31.7)\%$ |
| AAG21 $\chi^2_5(2\mathrm{d})$ / $+\Gamma_1(3\mathrm{d})$ | $8.07$ ($p=0.018$) / $8.07$ ($p=0.045$) | **$6.64$ ($p=0.036$) / $6.64$ ($p=0.084$)** | $(+10.4, -10.4, +24.8)\%$ |
| **AG26** $\chi^2_5(2\mathrm{d})$ / $+\Gamma_1(3\mathrm{d})$ | **$7.42$** ($p=0.025$) / $7.49$ ($p=0.058$) | **$6.05$** ($p=0.049$) / **$6.12$ ($p=0.106$)** | $(+10.1, -10.1, +22.9)\%$ |
| BLP25 $\chi^2_5(2\mathrm{d})$ / $+\Gamma_1(3\mathrm{d})$ | $3.60$ ($p=0.165$) / $5.54$ ($p=0.136$) | **$3.30$ ($p=0.192$) / $5.24$ ($p=0.155$)** | $(+2.9, -2.9, +8.2)\%$ |
| MB22p $\chi^2_5(2\mathrm{d})$ / $+\Gamma_1(3\mathrm{d})$ | $3.50$ ($p=0.174$) / $7.74$ ($p=0.052$) | **$3.20$ ($p=0.202$) / $7.45$ ($p=0.059$)** | $(+2.9, -2.9, +7.2)\%$ |
| Continuous Pareto min (5-obs $+\Gamma_1$, fixed-comp $\mathbf{C}$) | $8.38$ ($4\mathrm{d}$, $p=0.079$) at $Z/X=0.0201$ | **$7.20$ ($3\mathrm{d}$, $p=0.066$)** at $Z/X=0.0201$ | $(+7.4, -7.4, +18.9)\%$ |
| AG26+TM implied $Y_s$ at $\Phi({}^8\mathrm{B}) = 5.20$ | $0.2568$ ($\kappa_b = 0$) | **$0.2534 \pm 0.0047$** ($\kappa_b = -\kappa_a$; `B24_OPAL_DR`: $0.2535$) | $\kappa_a = +11.7\%, \kappa_b = -11.7\%$ |

- **Direct cross-check with reviewers' refit:** Our corrected refit reproduces every number quoted by the reviewers: AG26 $\chi^2_5$ drops from $7.42 \to 6.05$ ($6.02$ with published Zenodo B23 baselines), adding the $\Gamma_1$ $Z/X$ term gives $p(3\text{ dof}) > 0.05$ for all five compositions ($0.054\text{–}0.155$), and $\kappa_b = -\kappa_a$ yields $Y_s = 0.2534$ ($0.2535$ for `B24_OPAL_DR`) at $\Phi({}^8\mathrm{B}) = 5.20$.
- **Withdrawn / restated claims:**
  - **Withdrawn:** The previous claim that the 3-parameter non-negative opacity cone cannot improve on the localized fit ($\chi^2_5 = 7.42$) or excludes low-$Z$ compositions at $p < 0.05$ on the 5 global observables $+\Gamma_1$ alone.
  - **Preserved and sharpened:** The classic **2-parameter linear** $(\kappa_a, \kappa_b)$ degeneracy breakdown ($\chi^2_5(3\mathrm{d}) = 13.97, 11.80, 10.62$ for AGSS09met, AAG21, AG26) is **unchanged** because those unconstrained optima already satisfy $\kappa_a > 0, \kappa_b > 0$. Moreover, as shown in Request 3 below, the 5-observable $\kappa_b = -\kappa_a$ boundary solution degrades the mid-radiative sound speed $c(0.48\,R_\odot)$ for low-$Z$ models; adding $c(0.48\,R_\odot)$ closes the $\kappa_b < 0$ loophole for AGSS09met, AAG21, and AG26 even in the unconstrained 3-parameter space, while leaving BLP25 viable.

---

## Request 2: Do not present the helium value as a universal lower bound without ${}^8\mathrm{B}$ model/measurement uncertainty and mixing-prescription spread

### What was wrong previously
The previous submission labeled $Y_s \ge 0.2568$ (and the inter-composition span $0.2568\text{–}0.2582$ across GS98–MB22p) a *"Universal NSSM Helium Floor"* / universal lower bound. That range held fixed the central $\Phi({}^8\mathrm{B}) = 5.20\times 10^6$, the fiducial CLES $D_R$ mixing prescription, and $\kappa_b = 0$, omitting the $\sim 10\%$ model+measurement ${}^8\mathrm{B}$ uncertainty, the spread across mixing prescriptions (`DT5` to `diffu=0.60`), and the negative-slope non-negative boundary $\kappa_b = -\kappa_a$.

### How it was addressed
- **Withdrawn:** Removed all "Universal NSSM Helium Floor" and "universal lower bound" phrasing from `SOLUTION.md` and `verify.py`.
- **Replaced with full uncertainty-propagated scaling analysis (`verify.py` Section 6, `SOLUTION.md` Result #6 & Derivation §4):**
  - Computed the full ${}^8\mathrm{B}$ non-opacity uncertainty budget for AG26: **$9.96\%$ total** ($7.59\%$ nuclear, $5.46\%$ composition, $1.92\%$ experimental), which propagates via $\mathbf{v}_{YB} = (0, -0.2124, 0, 1, 0)$ into a **$1.84\%$ ($\pm 0.0047$)** $1\sigma$ uncertainty on $Y_s^{\mathrm{pred}}$ (before adding $Y_{s,\mathrm{obs}}$ error).
  - **Old vs. new numbers:**
    - Old quoted "floor": $0.2568\text{–}0.2582$ (point estimates at fixed $\Phi({}^8\mathrm{B}) = 5.20$, fiducial TM, $\kappa_b = 0$).
    - New AG26+fiducial-TM central value with $1\sigma$ model+${}^8\mathrm{B}$ error: **$0.2568 \pm 0.0047$** ($\kappa_b = 0$) and **$0.2534 \pm 0.0047$** ($\kappa_b = -\kappa_a$).
    - Under a $-10\%$ ($\approx -1\sigma$) shift in the ${}^8\mathrm{B}$ target (to $4.68\times 10^6$): **$Y_s = 0.2511$** ($\kappa_b = 0$) and **$0.2491$** ($\kappa_b = -\kappa_a$), reproducing the reviewers' $\approx 0.251$.
    - Across all 6 published mixing prescriptions at AG26 and $\Phi({}^8\mathrm{B}) = 5.20$: central values span **$0.2536\text{–}0.2619$** at $\kappa_b = 0$ (`B23_OP_DT5` $0.2536\pm 0.0047$ to `LSM_diff060` $0.2619\pm 0.0048$) and **$0.2504\text{–}0.2575$** at $\kappa_b = -\kappa_a$ (`B23_OP_DT5` $0.2504\pm 0.0046$ to `LSM_diff060` $0.2575\pm 0.0047$), matching the reviewers' `0.2536` and `0.2619`.
    - Reported full covariance-propagated $z$-scores of $\mathcal{I}_{YB}$ (which already include the complete nuclear+composition+experimental variance $\mathbf{v}_{YB}^T\mathbf{C}\mathbf{v}_{YB}$) against BA04 ($-0.87\sigma$ to $-2.27\sigma$ across mixing models, $-1.42\sigma$ fiducial), AG26 7-study $Y_s$ ($-0.98\sigma$ fiducial), and Buldgen et al. (2026, $+0.13\sigma$ fiducial vs. $+2.18\text{–}2.53\sigma$ fixed-diffusion or $+1.58\text{–}1.80\sigma$ $15\%$-diffusion for mixing-free SSMs).

---

## Request 3: Test baseline + opacity sound-speed profile against helioseismic inversion, or withdraw the $\ge 10\sigma$ exclusion of negative-slope opacity

### What was wrong previously
The previous submission evaluated only the opacity-induced shift $\delta c/c_{\mathrm{opac}}(0.65\,R_\odot) = -1.49\%$ for the unconstrained 3-parameter AG26+TM fit ($\kappa_b = -28.7\%$) using Villante (2010) Table 2 (mis-cited as Table 1), ignored both the baseline model sound-speed deficit and $\kappa_{\mathrm{loc}}$, and compared $-1.49\%$ directly to the helioseismic inversion precision ($\sim 0.05\text{–}0.15\%$) to claim a "$\gtrsim 10\sigma$ exclusion." As the reviewers rightly noted, that flawed test would also exclude our own AG26 linear fits ($\delta c/c_{\mathrm{opac}} \approx +0.5\%$ without mixing and $+0.8\%$ with mixing at $0.65\,R_\odot$).

### How it was addressed
- **Withdrawn:** Completely withdrew the opacity-shift-alone "$\gtrsim 10\sigma$ exclusion" argument.
- **Replaced with a full baseline + opacity (including $\kappa_{\mathrm{loc}}$) + mixing sound-speed test against BiSON-13 AND a joint 6-observable fit (`verify.py` Section 7, `SOLUTION.md` Result #5 & Derivation §5):**
  - Opened and integrated the official GARSTEC B23/SF-III dataset of Herrera & Serenelli (2023, Zenodo DOI `10.5281/zenodo.10174172`, `struct+nu_SF3_*.dat`, `Cs_obs.dat`, `dlnc_dlnz_*.dat`) together with the Vinyoles et al. (2017, Fig. 7) temperature-based sound-speed opacity kernels for $(\kappa_a, \kappa_b, \kappa_{\mathrm{loc}})$ at $r/R_\odot = (0.06, 0.15, 0.28, 0.48, 0.66)$ and total helioseismic inversion uncertainties (Vinyoles et al. 2017, Fig. 3) plus non-opacity theoretical model covariance, tested under **both** conservative envelope-only mixing (`TM_c = 0`) and global settling reduction (`TM_c = diff=0.72`).
  - **Old vs. new sound-speed test results (AG26 and BLP25; full 6-composition table in `verify.py`):**

| Model & 5-obs Opacity Fit | Old test (opacity shift alone at $0.65\,R_\odot$) | **New test: Baseline + Opacity (+ $\kappa_{\mathrm{loc}}$) + TM vs. BiSON-13 at $(0.48, 0.66)\,R_\odot$ (with full non-opacity model+inv $1\sigma$)** | $\mathrm{RMS}_5$ |
|---|---|---|---|
| AG26 SSM baseline | *(not tested)* | $+0.17\%$ ($+1.6\sigma$), $+0.61\%$ ($+3.7\sigma$) | $0.30\%$ |
| **AG26 SSM + 2p linear** | *(would be falsely excluded: $+0.5\%$)* | **$+0.03\%$ ($+0.2\sigma$), $+0.31\%$ ($+1.8\sigma$)** — **IMPROVES baseline** | **$0.23\%$** |
| **AG26 NSSM + 2p linear** | *(would be falsely excluded: $+0.8\%$)* | **$-0.12\%/+0.05\%$ ($-1.2\sigma$/$+0.4\sigma$), $+0.08\%/+0.28\%$ ($+0.5\sigma$/$+1.7\sigma$)** (`TM_c=0`/`d72`) — **IMPROVES baseline** | **$0.20\% / 0.19\%$** |
| AG26 NSSM + 3p NON-NEG ($\kappa_b=-10.1\%, \kappa_{\mathrm{loc}}=+22.9\%$) | *(not tested)* | $+0.49\%/+0.67\%$ ($+4.6\sigma$/$+6.3\sigma$), $+0.50\%/+0.70\%$ ($+3.0\sigma$/$+4.2\sigma$) | $0.34\% / 0.45\%$ |
| AG26 NSSM + 3p UNCON ($\kappa_b=-28.7\%, \kappa_{\mathrm{loc}}=+38.8\%$) | $-1.49\%$ ("$\gtrsim 10\sigma$", flawed) | $+0.96\%/+1.13\%$ ($+9.0\sigma$/$+10.7\sigma$), $+0.87\%/+1.07\%$ ($+5.2\sigma$/$+6.4\sigma$) | $0.59\% / 0.72\%$ |
| BLP25 NSSM + 3p NON-NEG ($\kappa_b=-2.9\%, \kappa_{\mathrm{loc}}=+8.2\%$) | *(not tested)* | $+0.03\%/+0.20\%$ ($+0.1\sigma$/$+1.2\sigma$), $+0.16\%/+0.36\%$ ($+0.6\sigma$/$+1.4\sigma$) — **consistent** | $0.18\% / 0.22\%$ |
| BLP25 NSSM + 3p UNCON ($\kappa_b=-27.2\%, \kappa_{\mathrm{loc}}=+28.6\%$) | *(not tested)* | $+0.63\%/+0.80\%$ ($+3.7\sigma$/$+4.7\sigma$), $+0.64\%/+0.84\%$ ($+2.5\sigma$/$+3.3\sigma$) | $0.42\% / 0.53\%$ |

  - **Joint 6-observable fit `[7Be, 8B, CNO, Y_s, R_cz, c(0.48)]`** (avoiding the $0.65\text{–}0.70\,R_\odot$ tachocline anomaly) with full $6\times 6$ cross-covariance: passes the mixing-free SSM control test for all 6 compositions ($p \in [0.18, 0.94]$), while under Li/Be mixing it automatically selects $\kappa_b > 0$ for low-$Z$ compositions even with unconstrained 3-parameter opacity, yielding $\chi^2_6(3\mathrm{d}) = 13.44$ ($p = 0.0038$) for AGSS09met, $10.88$ ($p = 0.0124$) for AAG21, and $9.54$ ($p = 0.0230$, $+\Gamma_1: 9.61, p = 0.0476$) for AG26 at `TM_c = 0` ($15.59, 12.78, 11.30$ at `diff=0.72`), while BLP25 remains viable ($\chi^2_6 = 3.33\text{–}3.46, p = 0.33\text{–}0.34$; $+\Gamma_1: 5.40, p = 0.249$ at `TM_c = 0`).

---

## Additional Primary-Source Audit Corrections

During the full literature check, two citation inaccuracies in the previous submission were also fixed:
1. Corrected the first author of `arXiv:2605.20366` and `arXiv:2612.05247` from `V. Sandron` to **`T. Sandron`**.
2. Corrected the Villante (2010, `arXiv:1006.3875`) opacity-response table reference from `Table 1` to **`Table 2`**.
3. Added direct citations for the newly opened primary sources: Herrera & Serenelli (2023, Zenodo DOI `10.5281/zenodo.10174172`) and the DOE/NSF NSAC 2023 Long Range Plan (Ch. 5.2).
