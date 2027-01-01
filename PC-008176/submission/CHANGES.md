# Revision Summary — PC-008176 (PC-8176, GitHub Issue #13074)

## Reviewer Request Addressed

> Thank you for your submission. Please address the following points, then comment with `/recheck`:
>
> 1. Please address the uncertainty budget (SOLUTION.md tables; verify.py lines 6787-6789, 7006 and 7056): the collective and 2p-2h terms, the ChEFT many-body term and most of the Tl/Cs ratio's total error are fixed fractions typed into the code (e.g. 10% and 5% for Cs, 5% and 12% for Tl), not results of the calculation. Please derive them (for instance by propagating your PVC and deformation runs) or state them openly as assumed, and restate the error bars, the -7.00 +/- 0.35 headline and the tension significances accordingly.

---

## Point-by-Point Disposition of Every Previously Hardcoded Fraction

Every single fixed fraction has been **removed from the primary calculation in `verify.py`** and replaced by either a **directly propagated live calculation (Tier 1: `calc`)** or a **cleanly separated, phenomenological $\mu$-calibrated beyond-1p1h proxy anchored to our live 7-EDF magnetic-moment residual (Tier 2: `2p2h*`, explicitly labeled as a model-truncation assumption)**:

| Previous Hardcoded Term (Old `verify.py`) | Old Value | New Treatment in Revised `verify.py` & `SOLUTION.md` |
|---|---|---|
| Collective term `f_coll` (old lines `6787, 6789`) | `0.10 * a_cent` ($^{133}\mathrm{Cs}$), `0.05 * a_cent` ($^{205}\mathrm{Tl}$) | **Directly Derived (Tier 1, lines `7215–7239`)**: Split into $\Sigma_{\rm PVC} + \Sigma_{\rm def}$. $\Sigma_{\rm PVC}$ propagates live per-coupling `run_pvc_analysis` ratios across all 7 core EDFs plus bracketing neighbor even–even cores ($^{132}\mathrm{Xe}$/$^{134}\mathrm{Ba}$ for $^{133}\mathrm{Cs}$, $^{204}\mathrm{Hg}$/$^{206}\mathrm{Pb}$ for $^{205}\mathrm{Tl}$): $\sigma_{\rm PVC} \approx 1.6\text{–}2.3\%$ (Cs), $2.7\text{–}3.5\%$ (Tl). $\Sigma_{\rm def}$ propagates live 7-EDF per-coupling axial deformation runs at $\beta_2 = \pm 0.10$ for transitional $^{133}\mathrm{Cs}$ ($\sigma_{\rm def} \approx 6.8\text{–}7.3\%$). For spherical $I=1/2^+$ $^{205}\mathrm{Tl}$, $\Sigma_{\rm def} = \mathbf{0}$ because $\langle 1/2 \| Q_2 \| 1/2 \rangle \equiv 0$ forbids static lab-frame deformation and unprojected Nilsson mixing induces a spurious linear $3s_{1/2}$–$2d_{3/2}$ cross-term absent in proper lab-frame PVC (diagnosed explicitly in Stage 2). |
| 2p-2h term `f_2p2h` (old lines `6788–6789`) | `0.05 * a_cent` ($^{133}\mathrm{Cs}$), `0.12 * a_cent` ($^{205}\mathrm{Tl}$) | **Cleanly Separated & Phenomenologically Anchored to Live $\mu$-Residual (Tier 2, lines `7244–7262`)**: Computed live from the 7-EDF magnetic-moment discrepancy $\Delta g_s^{\rm emp} = (\mu_{\rm exp} - \bar{\mu}_{\rm QRPA}) / \overline{(\partial\mu/\partial g_s)}$ (from `gs_fac = 1.0` vs `0.8` QRPA runs across all 7 core EDFs with standard pionic orbital-MEC $g_l^p = 1.10, g_l^n = -0.05$; Towner 1987) multiplied by the live 7-EDF $\times$ 2-SRC spin-current anapole vector $\bar{\mathbf{a}}_{\rm spin}$ (mag Diagram I + mag BCS triangle + mag Diagram IIa + $q_{\sigma,p}\text{MEC}$ + nucleonic AM). Explicitly labeled as an uncalculated-physics phenomenological proxy (assuming $\eta_{1^-/1+} = 1.0$, with live sensitivity checked across $\eta \in \{0.5, 1.0, 1.5\}$ and naive $|\Delta\mu/\mu|$ scalings): gives $\Delta g_s^{\rm emp} = -0.0368 \Rightarrow \sim 4.4\text{–}5.0\%$ in $^{133}\mathrm{Cs}$, and $\Delta g_s^{\rm emp} = -0.2749 \Rightarrow \sim 36\text{–}40\%$ in $^{205}\mathrm{Tl}$ (exposing the real $27.5\%$ $\mu(^{205}\mathrm{Tl})$ discrepancy previously masked by `12%`). |
| ChEFT many-body term `f_mb` (old line `7006`) | `0.14` ($^{133}\mathrm{Cs}$), `0.16` ($^{205}\mathrm{Tl}$) | **Computed Directly in ChEFT (Tier 1 + Tier 2, lines `7291–7429`)**: Replaced single-EDF SAMi scalar rescaling + hardcoded `f_mb` with **direct 7-EDF ChEFT NLO+TPE + full 2-body ChEFT Diagram IIa** plus live ChEFT propagation of $\Sigma_{\rm EDF}$ (7 EDFs), $\Sigma_{\rm reg+SRC}$ ($\Lambda \in \{500, 600\}\,\mathrm{MeV}$, $\Lambda_S \in \{600, 700\}\,\mathrm{MeV}$ with central $\Lambda_S = 600\,\mathrm{MeV}$ matching arXiv:2605.07826 Table `tab:Ci`, contact SRC $\in \{\text{None}, \text{AV18}, \text{CD-Bonn}\}$, OPE SRC $\in \{\text{AV18}, \text{CD-Bonn}\}$), direct ChEFT $\Sigma_{\rm spin}$, $\Sigma_{\rm pair}$, $\Sigma_{\rm op}$, 7-EDF $\Sigma_{\rm PVC}$, 7-EDF $\Sigma_{\rm def}$, and Tier 2 $\mu$-calibrated $\Sigma_{\rm 2p2h}^{\rm (emp)}$, plus explicit LO/NLO-TPE/NLO-contact breakdown and Weinberg power-counting $\mathrm{N}^2\mathrm{LO}$ truncation diagnostics at both $Q = m_\pi$ and $Q = k_F$. |
| `Tl/Cs` ratio total error `f_rat` (old line `7056`) & `-7.00 +/- 0.35` headline | `sqrt((r_s/r_m)^2 + 0.10^2 + 0.05^2 + 0.05^2 + 0.12^2)` = `17.8%`; headline advertised EDF+SRC-only `+/- 0.35` (`5.0%`) | **Directly Propagated Full Ratio Budget & Restated Headline (lines `7432–7551`)**: Propagates all 8 Tier 1 components live — correlated `EDF` (`5.1%`), correlated `SRC` (`0.3%`, combined EDF+SRC `+/- 0.36` [`5.1%`]), correlated `Spin` (`2.5%`), uncorrelated `Pairing` (`3.4%`), correlated `Op` (`2.0%`), correlated 7-EDF + neighbor-core `PVC` (`4.7%`, mean multiplier $0.956 \pm 0.015$), 7-EDF $^{133}\mathrm{Cs}$ `Def` (`8.0%`), and `D2` hadronic coupling $\Sigma_h$ (`1.8%`) — yielding **Tier 1 within-model $R = -7.01 \pm 0.82$ (`11.7%`)**, and adding Tier 2 live $\mu$-calibrated `2p2h*` (`39.2%`, dominated by $^{205}\mathrm{Tl}$'s $-38.9\%$ vs. $^{133}\mathrm{Cs}$'s $-4.8\%$) gives **Tier 2 total $R = -7.01 \pm 2.86$ (`40.9%`)** (with directional $\mu$-quenched diagnostic $R_{\rm dir} = -4.50$). |
| Undocumented $^{19}\mathrm{F}$ `20%` theory error (old line `6734`) | `sqrt(190^2 + (0.20*740)^2)` | **Removed from Primary Fit (line `7136`)**: Replaced with Haxton et al. (2002) Table VI verbatim experimental error `sig = 190.0` (matching `p_alpha` and `18F`), with an explicit `[Robustness]` check confirming $+20\%$ $^{19}\mathrm{F}$ theory error shifts `D2` by $<0.0002$ ($<0.02\sigma$). |

*(Recommended updated GitHub issue title if the issue title is edited on recheck: `[PC-8176] Solution: Skyrme EDF+QRPA 133Cs anapole kappa_a(Hax)=0.0492+-0.0077(calc)/0.0081(tot) [DDH BV], Tl/Cs ratio -7.01+-0.82(calc)/2.86(tot)`.)*

---

## Before vs. After Summary of All Error Bars, Headlines, and Tension Significances

### 1. DDH Response Coefficients & Error Bars

| Quantity | Previous (`previous/`) | Revised Tier 1 (`calc`, within-model) | Revised Tier 2 (`tot`, incl. $\mu$-cal. `2p2h*`) |
|---|---|---|---|
| $^{133}\mathrm{Cs}$ $f_\pi$ | $+47.52 \pm 6.75$ (14.2%) | $+47.52 \pm 5.39$ (11.3%) | $+47.52 \pm 5.89$ (12.4%) |
| $^{133}\mathrm{Cs}$ $h_\rho^0$ | $-16.02 \pm 3.78$ (23.6%) | $-16.02 \pm 3.61$ (22.5%) | $-16.02 \pm 3.69$ (23.1%) |
| $^{133}\mathrm{Cs}$ $h_\rho^1$ | $-4.47 \pm 1.14$ (25.5%) | $-4.47 \pm 1.11$ (24.9%) | $-4.47 \pm 1.13$ (25.2%) |
| $^{133}\mathrm{Cs}$ $h_\rho^2$ | $+0.09 \pm 0.07$ (81.3%) | $+0.09 \pm 0.09$ (92.7%) | $+0.09 \pm 0.09$ (98.5%) |
| $^{133}\mathrm{Cs}$ $h_\omega^0$ | $-12.15 \pm 3.19$ (26.3%) | $-12.15 \pm 3.05$ (25.1%) | $-12.15 \pm 3.10$ (25.5%) |
| $^{133}\mathrm{Cs}$ $h_\omega^1$ | $-11.57 \pm 3.09$ (26.7%) | $-11.57 \pm 2.98$ (25.8%) | $-11.57 \pm 3.02$ (26.1%) |
| $^{133}\mathrm{Cs}$ DDH BV $\kappa_a^{\rm Hax}$ | $+0.0492 \pm 0.0087$ (17.7%) | $+0.0492 \pm 0.0077$ (15.7%) | $+0.0492 \pm 0.0081$ (16.4%) |
| $^{205}\mathrm{Tl}$ $f_\pi$ | $-35.83 \pm 5.98$ (16.7%) | $-35.83 \pm 3.90$ (10.9%) | $-35.83 \pm 14.64$ (40.9%) |
| $^{205}\mathrm{Tl}$ $h_\rho^0$ | $+13.03 \pm 3.48$ (26.7%) | $+13.03 \pm 3.17$ (24.4%) | $+13.03 \pm 6.06$ (46.5%) |
| $^{205}\mathrm{Tl}$ DDH BV $\kappa_a^{\rm Hax}$ | $-0.3414 \pm 0.0687$ (20.1%) | $-0.3414 \pm 0.0539$ (15.8%) | $-0.3414 \pm 0.1439$ (42.1%) |
| **Correlated $R = \kappa_{\rm Tl}/\kappa_{\rm Cs}$ (`D2`)** | **$-7.00 \pm 0.35$ (EDF+SRC; 17.8% hardcoded tot)** | **$-7.01 \pm 0.82$ (11.7%)** | **$-7.01 \pm 2.86$ (40.9%)** *(dir. quenched: $-4.50$)* |

### 2. Chiral EFT (NLO + TPE + Full IIa) Response & GM2026 Predictions

| Quantity | Previous (`previous/`, SAMi-scaled + hardcoded `f_mb`) | Revised Direct 7-EDF Tier 1 (`calc`) | Revised Direct 7-EDF Tier 2 (`tot`) |
|---|---|---|---|
| $^{133}\mathrm{Cs}$ $(h_\pi^1, C_0, C_1, C_2, C_3, C_4)$ | $+47.71(6.68), +8.43(1.53), -2.89(0.44), -2.59(0.39), -0.67(0.11), -6.68(1.02)$ | $+45.65(5.15), +8.94(1.42), -3.80(0.44), -3.30(0.43), +0.31(0.09), -6.52(0.98)$ | $+45.65(5.67), +8.94(1.48), -3.80(0.47), -3.30(0.46), +0.31(0.09), -6.52(1.04)$ |
| $^{133}\mathrm{Cs}$ GM2026 $\kappa_a^{\rm Hax}$ | $+0.0450 \pm 0.0028_{\rm LEC} \pm 0.0076_{\rm nuc}$ | $+0.0449 \pm 0.0031_{\rm LEC} \pm 0.0067_{\rm calc}$ | $+0.0449 \pm 0.0031_{\rm LEC} \pm 0.0070_{\rm tot}$ *(N2LO $m_\pi/k_F$: $\pm 0.0087/0.0155$)* |
| $^{205}\mathrm{Tl}$ GM2026 $\kappa_a^{\rm Hax}$ | $-0.3589 \pm 0.0219_{\rm LEC} \pm 0.0669_{\rm nuc}$ | $-0.3522 \pm 0.0231_{\rm LEC} \pm 0.0521_{\rm calc}$ | $-0.3522 \pm 0.0231_{\rm LEC} \pm 0.1442_{\rm tot}$ *(N2LO $m_\pi/k_F$: $\pm 0.0702/0.1258$)* |

### 3. Restated Tension Significances

| Benchmark | Previous (`previous/`) | Revised Tier 1 (`calc`) | Revised Tier 2 (`tot`, incl. $\mu$-cal. `2p2h*`) |
|---|---|---|---|
| **D1** vs. Johnson03 / Chakrab24 / Pandey25 | $2.92\sigma$ / $3.13\sigma$ / $3.84\sigma$ | $2.98\sigma$ / $3.19\sigma$ / $3.91\sigma$ | $2.97\sigma$ / $3.17\sigma$ / $3.89\sigma$ (PDG $\kappa_{Z^0}$: $3.44\text{–}4.34\sigma$) |
| **D2** vs. Johnson03 / Chakrab24 / Pandey25 | $2.83\sigma$ / $3.04\sigma$ / $3.76\sigma$ | $2.90\sigma$ / $3.11\sigma$ / $3.84\sigma$ | $2.88\sigma$ / $3.09\sigma$ / $3.82\sigma$ (PDG $\kappa_{Z^0}$: $3.36\text{–}4.28\sigma$) |
| **D3** vs. Johnson03 / Chakrab24 / Pandey25 | $2.23\sigma$ / $2.43\sigma$ / $3.14\sigma$ | $2.28\sigma$ / $2.48\sigma$ / $3.21\sigma$ | $2.26\sigma$ / $2.46\sigma$ / $3.18\sigma$ (PDG $\kappa_{Z^0}$: $2.72\text{–}3.62\sigma$) |
| **D5** vs. Johnson03 / Chakrab24 / Pandey25 | $4.12\sigma$ / $4.35\sigma$ / $5.07\sigma$ | $4.14\sigma$ / $4.38\sigma$ / $5.10\sigma$ | $4.13\sigma$ / $4.36\sigma$ / $5.08\sigma$ (PDG $\kappa_{Z^0}$: $4.67\text{–}5.60\sigma$) |
| **ChEFT GM26** vs. Johnson03 / Chakrab24 / Pandey25 | $2.95\sigma$ / $3.17\sigma$ / $3.92\sigma$ | $3.02\sigma$ / $3.24\sigma$ / $4.00\sigma$ | $2.99\sigma$ / $3.22\sigma$ / $3.97\sigma$ *(+$\mathrm{N}^2\mathrm{LO}$ $m_\pi/k_F$: $2.69\text{–}3.60\sigma$ / $2.25\text{–}3.05\sigma$)* |
| **Cs vs. Tl** (Johnson03 / Pandey25 vs. Seattle) | $2.45\sigma$ / $2.73\sigma$ | $2.51\sigma$ / $2.82\sigma$ | **$2.12\sigma$ / $2.24\sigma$** *(dir. quenched: $1.99\sigma$ / $2.21\sigma$)* |
| **Cs vs. Tl** (Johnson03 / Pandey25 vs. Sea+Oxf) | $2.67\sigma$ / $3.00\sigma$ | $2.78\sigma$ / $3.18\sigma$ | **$2.12\sigma$ / $2.23\sigma$** *(dir. quenched: $2.13\sigma$ / $2.42\sigma$)* |

---

## Additional Technical & Primary-Source Improvements
1. **Full 2-Body ChEFT Diagram IIa + Self-Test (`Bench 2D`)**: Added `cheft_two_body_as_me` and `compute_diagram_IIa_cheft`, verified against fast BLAS ChEFT+TPE $W_{\rm HF}$ to $3.55 \times 10^{-15}\,\mathrm{MeV}$ on $^{16}\mathrm{O}$, capturing the isotensor $\Delta I = 2$ cancellation in $C_3$ ($-0.69 \to +0.31$ in $^{133}\mathrm{Cs}$).
2. **Spectral Cutoff & Input Error Consistency**: Set central ChEFT TPE spectral cutoff to $\Lambda_S = 600\,\mathrm{MeV}$ to match Table `tab:Ci` of arXiv:2605.07826 verbatim (previous `verify.py` defaulted to `700.0` while `SOLUTION.md` wrote `600 MeV`), propagated $\Lambda_S \in [600, 700]\,\mathrm{MeV}$ directly into $\Sigma_{\rm reg+SRC}^{\rm ChEFT}$, combined GM26 $h_\pi^1$ LQCD (`0.22`) and largest scale (`0.33`) errors in quadrature (`0.40`), and removed the dead `M59_gal` spin config (and misleading "Galilean-restored Skyrme" wording).
3. **SRC-Averaged Spin/Op/Pairing, Symmetric $^{205}\mathrm{Tl}$ Pairing, & `2p2h*` Proxy Sensitivity**: Evaluated `M48/M610/native`, `ES/Cart`, and pairing variations across both `AV18` and `CD-Bonn` on `SAMi`, replaced $^{205}\mathrm{Tl}$'s one-sided $\Delta = 0.7 \to 1.0\,\mathrm{MeV}$ pairing shift with the symmetric bracket $\Delta = 0.7 \pm 0.3\,\mathrm{MeV}$ (`0.4` and `1.0`), explicitly disclosed pionic orbital-MEC $g_l^p = 1.10, g_l^n = -0.05$ (Towner 1987), and added live sensitivity checks across $\eta_{1^-/1+} \in \{0.5, 1.0, 1.5\}$ and naive $|\Delta\mu/\mu|$ scalings.
4. **Performance & Mathematical Verification (`Bench 4C`)**: Precomputed shared radial kernels once in parallel and added the exact linear BCS triangle contraction kernel `build_triangle_kernel_bcs` (verified against `compute_triangle_deltaV_bcs` to `rel = 0.00e+00 < 1e-13`), allowing the expanded 7-EDF DDH + 7-EDF ChEFT + 7-EDF PVC + 7-EDF deformation + full Diagram IIa + correlated ChEFT ratio suite to execute standalone from `/tmp` under `python3 -W error` with exit code `0` in **`103.1 s`** (`72.6 s` in verifier).
5. **Citation Audit**: Added full author lists for arXiv:2608.18219 (Udrescu, Belley, Holt, Perez, Garcia Ruiz) and arXiv:2605.11353 (Belley et al.), verified arXiv/DOI links for Pritychenko (2016), Kibédi–Spear (2002), Blyth et al. (2018), and Towner (1987).
6. **Correlated 7-EDF ChEFT $^{205}\mathrm{Tl}/^{133}\mathrm{Cs}$ Ratio Budget**: Added `_compute_correlated_cheft_ratio` in `verify.py` (directly paralleling DDH `_compute_correlated_ratio` with zero hardcoded fractions), yielding $R_{\rm ChEFT}(\mathrm{Tl}/\mathrm{Cs}) = -7.85 \pm 0.91_{\rm calc}$ (`11.6%`) $\mid \pm 3.15_{\rm tot}$ (`40.1%`, directional $R_{\rm dir} = -5.11$; `Reg+SRC` cancels to `0.5%` and GM26 `LEC` cancels to `0.5%`), confirming Cs–Tl tension robustness across both DDH and Chiral EFT (`2.67/2.20 sigma` Johnson03–Seattle, `3.40/2.30 sigma` Pandey25–Sea+Oxf).
