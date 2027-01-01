# Changes Addressing Reviewer Requests on Issue #12790 (PC-003190 / PC-3190)

This revision addresses every point raised by the reviewer on Issue `#12790`, plus minor citation and baseline-accounting audits uncovered while re-verifying all primary arXiv sources.

---

## Reviewer Request 1: Birth-Mass ($M_{\rm ini} \in [30, 100]\,M_\odot$) Basis, Solar-$Z$ `Faint-Red` Claim, Tables, Mixtures, and Survey Rates

**Reviewer comment:**
> 1. Please compute the 30–100 solar-mass outcome fractions on a birth-mass basis, as the problem asks: with full LBV stripping, every Faint-Red accretor/merger you keep was born at 20 or 23 solar masses and enters only through M_eff, and your own M_ini option then gives a solar-metallicity Faint-Red fraction of 0.000 rather than 0.010, so please correct that claim (including "only channel above 30 solar masses") and the tables and mixtures built on the M_eff basis.

**How addressed:**
1. **Switched the entire synthesis strictly to the birth-mass ($M_{\rm ini} \in [30, 100]\,M_\odot$) basis** in `verify.py` (`s24_accmrg_ini`) and `SOLUTION.md`, matching both the problem statement and Sana et al. (2012, `arXiv:1207.6397` Fig. 2), whose channel fractions (`29%` single, `33%` stripped donors, `38%` mergers/accretors) are defined per O-type star *at birth*.
2. **Corrected the solar-$Z$ full-LBV `Faint-Red` fraction from `0.010` to `0.000` and completely removed the incorrect "only channel above 30 solar masses" claim:**
   - Added an explicit programmatic audit in `verify.py` (`[Birth-Mass LBV Audit (S24)]`) verifying that all 9 `Faint-Red` BH accretor/merger rows in Schneider et al. (2024, `arXiv:2403.03984`) with $M_{\rm ini} \ge 30\,M_\odot$ ($M_{\rm ini} \in \{30, 35, 40\}\,M_\odot$) have $\delta t_{\rm LBV} \in [14.2, 55.9]\times 10^4\text{ yr} > 10^4\text{ yr}$. Under full eruptive LBV stripping ($\delta t_{\rm LBV} > 10^4\text{ yr} \to$ `Silent-WR`), `0` birth-mass rows survive, yielding solar-$Z$ `Faint-Red` $= 0.000$ (both for all $f_{\rm acc} \le 2.0$ and binary-only $f_{\rm acc} \le 1.0$).
   - Explicitly verified and documented as a brief secondary diagnostic note that the 8 LBV-free `Faint-Red` rows reaching $M_{\rm eff} \ge 30\,M_\odot$ in `2403.03984` were all born at $M_{\rm ini} \in \{20.0, 23.0\}\,M_\odot$ and are therefore **excluded** from the $30\text{--}100\,M_\odot$ birth-mass outcome fractions.
   - Narrowed the solar-$Z$ `Faint-Red` statement: on the birth-mass basis, solar-$Z$ binary accretors/mergers produce `Faint-Red` $= 0.027$ ($0.037$ for $f_{\rm acc} \le 1.0$) *only* if eruptive LBV stripping is absent/inefficient (`LBV = False`), dropping to **`0.000`** under full LBV stripping (`LBV = True`), in which case all $M_{\rm ini} \in [30, 100]\,M_\odot$ `Faint-Red` collapses in the Local-$Z$ mixture come from the sub-solar ($0.1\,Z_\odot$) component.
3. **Recomputed every table, mixture, mass bin, sensitivity sweep, failed-SN contribution, and Suite 3 survey rate on the $M_{\rm ini}$ basis** (old $M_{\rm eff}$ vs. new $M_{\rm ini}$):

| Quantity | Old ($M_{\rm eff}$ basis) | New ($M_{\rm ini}$ basis) |
| :--- | :---: | :---: |
| $Z_\odot$ Acc/Mrg (`LBV = False`): $f_{\rm BH}$ / `Red` / `Blue` / `SilBSG` / `SilWR` | `0.393 / 0.076 / 0.232 / 0.083 / 0.002` | `0.611 / 0.070 / 0.418 / 0.102 / 0.022` |
| $Z_\odot$ Acc/Mrg (`LBV = True`): $f_{\rm BH}$ / `Red` / `Blue` / `SilBSG` / `SilWR` | `0.393 / 0.027 / 0.007 / 0.030 / 0.328` | `0.611 / 0.000 / 0.000 / 0.000 / 0.611` |
| $Z_\odot$ Binary (`LBV = False`): $f_{\rm BH}$ / `Red` / `Blue` / `SilBSG` / `SilWR` (`TotSil`) | `0.488 / 0.029 / 0.218 / 0.136 / 0.106 (0.241)` | `0.571 / 0.027 / 0.288 / 0.143 / 0.113 (0.256)` |
| $Z_\odot$ Binary (`LBV = True`): $f_{\rm BH}$ / `Red` / `Blue` / `SilBSG` / `SilWR` (`TotSil`) | `0.488 / 0.010 / 0.003 / 0.011 / 0.463 (0.475)` | `0.571 / 0.000 / 0.000 / 0.000 / 0.571 (0.571)` |
| Local-$Z$ 70/30 Binary (`LBV = False`): $f_{\rm BH}$ / `Red` / `Blue` / `SilBSG` / `SilWR` (`TotSil`) | `0.566 / 0.182 / 0.152 / 0.095 / 0.137 (0.232)` | `0.624 / 0.181 / 0.202 / 0.100 / 0.142 (0.242)` |
| Local-$Z$ 70/30 Binary (`LBV = True`): $f_{\rm BH}$ / `Red` / `Blue` / `SilBSG` / `SilWR` (`TotSil`) | `0.566 / 0.169 / 0.002 / 0.008 / 0.387 (0.395)` | `0.624 / 0.162 / 0.000 / 0.000 / 0.462 (0.462)` |
| $Z_\odot$ mass bins `[30-45 / 45-70 / 70-100]` $f_{\rm BH}$ | `0.372 / 0.519 / 0.830` | `0.472 / 0.616 / 0.819` |
| $Z_\odot$ $f_{\rm bin} \in \{0, 0.5, 1.0\}$ $f_{\rm BH}$ | `0.806 / 0.647 / 0.488` | `0.806 / 0.689 / 0.571` |
| $Z_\odot$ $\alpha \in \{1.90, 2.35, 2.70\}$ $f_{\rm BH}$ | `0.513 / 0.488 / 0.469` | `0.593 / 0.571 / 0.555` |
| Local-$Z$ 3D explosive-BH sensitivity (`2412.07831`, $f_{\rm expl,BH}=0.15\text{--}0.25$) | `0.566 -> 0.481..0.425` | `0.624 -> 0.531..0.468` |
| $30\text{--}100\,M_\odot$ contribution to total $8\text{--}100\,M_\odot$ failed-SN fraction | `0.079` | `0.087` |
| Rubin WFD (`yr^-1`, `LBV = False` `[LBV = True]`): `Faint-Red` / `Fast-Blue` / `CSM-SBO` | `3.88 [3.61] / 4.30 [0.055] / 6.25 [5.81]` | `3.85 [3.45] / 5.69 [0.000] / 6.20 [5.56]` |
| Roman HLWAS 2-pass blind diff (`Faint-Red` / `Fast-Blue`, `LBV = False` `[LBV = True]`) | `73.6 [68.4] / 0.12 [0.002]` | `73.0 [65.4] / 0.17 [0.000]` |
| 77 cataloged $D \le 10\text{ Mpc}$ HLWAS galaxies (`0.5 yr` / `5 yr`) | `0.0035 / 0.035` (hardcoded `0.566`) | `0.0038 / 0.038` (computed from `0.624`) |

---

## Reviewer Request 2: Removing the Unsupported Torus Rescaling & Stating Bolometric Separation Conditionality

**Reviewer comment:**
> 2. Please replace or remove the torus comparison: verify.py models no torus but rescales the spherical-shell luminosity by 0.08 + 0.92/(1+τ/2) (0.108 at τ = 63.5), which conflicts with the cited Kochanek disk paper (dimming by at most a factor of about 2) and with your own stated floor of 0.25–0.5, so the torus ratios such as 1.000–3.988 are unsupported; please also state that the survivor/black-hole bolometric separation is conditional on the assumed constant survivor luminosity and t^-p black-hole fading.

**How addressed:**
1. **Completely removed the ad-hoc torus rescaling (`torus=True`, `f_inf = 0.08, tau_c = 2.0`) and all unsupported torus numerical ratios (`1.000–3.988` on M31-2014-DS1 and `1.000–1.460` on N6946-BH1)** from both `verify.py` and `SOLUTION.md`.
2. **Restricted our 1D numerical RT claims strictly to 1D spherical shells** (`evolve_spherical`), and cited Kochanek (2024, `arXiv:2305.11936`, Abstract, Sec. 3–4, Fig. 8) directly and accurately for 2D axisymmetric dusty disks:
   - Explicitly stated that our 1D spherical solver does not model 2D disks/tori.
   - Cited Kochanek's published 2D `RADMC-3D` bound without inventing ad-hoc 1D rescalings: even for an $\eta = 8$, $\tau_e = 1000$ disk viewed edge-on ($i = 90^\circ$), $L_{\rm iso}(90^\circ)/L_* \gtrsim 0.5$ (at most a factor of $\sim 2$ dimming; infinite slab $\gtrsim 0.25$ at $\tau_V = 100$ in Adams et al. 2017, `arXiv:1609.01283`), which alone cannot hide a constant-luminosity progenitor at $0.081$ (DS1) or $0.124$ (BH1); and as $\tau_e$ falls in Fig. 8 of `2305.11936`, $L_{\rm iso}(90^\circ)/L_*$ moves back toward $1$ (opposite in sign to $t^{-p}$ fading, bounded by $\lesssim 2\times$).
3. **Explicitly stated and quantitatively audited the conditionality of the survivor vs. BH bolometric separation** in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py` Suite `2E`:
   - Clearly stated that the 4-yr $0.5\text{--}28\,\mu\text{m}$ bolometric separation holds **conditional on an approximately constant survivor bolometric luminosity ($p_{\rm surv} \approx 0$) and monotonic power-law $t^{-p}$ BH fallback fading**.
   - Added a direct numerical scan in `verify.py` Suite `2E` over intrinsically fading survivors $L_{\rm surv}(t) \propto t^{-p_{\rm surv}}$ for $p_{\rm surv} \in \{0, 0.25, 0.50, 0.75, 1.00, 19/16, 1.50\}$ at $v_{\rm sh} = 60\text{ km s}^{-1}$ (yielding $L_{0.5\text{--}28}$ ratios $0.993 \to 0.578$ on DS1 and $0.994 \to 0.663$ on BH1), demonstrating explicitly that an intrinsically dimming survivor (e.g., a Kelvin–Helmholtz contracting merger remnant or relaxing LBV outburst) overlaps the BH fallback band once $p_{\rm surv} \gtrsim 1.0$, and explaining how progenitor-luminosity floors (`2604.05019` Tables 6–7) and optical dust-clearing horizons (`t_reb`) break that remaining degeneracy.

---

## Additional Verification Audits Corrected During This Revision

1. **Primary-source equation/table locator fixes** (audited directly against downloaded arXiv LaTeX):
   - Maltsev et al. (2025, `arXiv:2503.23856`): corrected $M_{\rm CO}$ tables from "Tables 2–3" to **Tables 3–4**.
   - Antoni, Jiang & Quataert (2025, `arXiv:2509.16308`): corrected RHD plateau scaling equations from "Eqs. 11–12" to **Eqs. (8)–(9)** (and Popov 1993 scalings from "Eqs. 9–10" to **Eqs. (6)–(7)**).
   - Forés-Toribio & Kochanek (2026, `arXiv:2604.05019`): corrected N6946-BH1 JWST photometry locator from "Table 3" to **Table 4**; added `arXiv:1609.01283` (Adams et al. 2017) and Draine (2003) ApJ 598, 1017 (`10.1086/379118`) to `## Sources`.
2. **Eliminated Roman HLTDS Extended Component overlap with 2-yr Core:** Updated the non-Core Extended Deep-tier monitoring baseline in `verify.py` from `5.0 yr` (which overlapped the 2-yr Core) to `8 * 120 d = 2.63 yr` matching ROTAC `2505.10574` Sec. `sec:hltds` (updating HLTDS `Faint-Red` from `1.81 + 1.49 = 3.30` to `1.79 + 0.78 = 2.57` [`2.31` for `LBV = True`]).
3. **Transparent grid-coverage & sensitivity reporting:** Explicitly documented that `2403.03984` models end at $M_{\rm ini} = 70\text{--}75\,M_\odot$ (Voronoi-extrapolated to $100\,M_\odot$) and added a binary-only $f_{\rm acc} \le 1.0$ sensitivity check to `verify.py` Suite `1D`.
4. **Second-round adversarial referee fixes (`M_d` shell-thickness identity & ZTF filter matching):**
   - Fixed an algebraic typo in `SOLUTION.md` Pillar 2 Invariants I & III: for a $\rho \propto r^{-2}$ shell on $[R_{\rm in}, Y R_{\rm in}]$, $\tau_\lambda = \frac{\kappa_\lambda M_d}{4\pi R_{\rm in}^2 Y}$ and $M_{\rm gas,min} = f_{gd}\frac{4\pi(v_{\rm sh}t)^2\tau_{V,\min}}{\kappa_V}\,Y$ (previously printed with $(Y-1)/Y$ and $Y/(Y-1)$, which happened to coincide numerically at $Y=2$ only; now verified to $<10^{-12}$ against `solve_rt_newton` across $Y \in \{1.2, 2.0, 10.68\}$ and explicitly labeled $Y=2$, with thin-shell $Y\to 1$ giving $0.5\times$).
   - Fixed ZTF `Faint-Red` filter matching in `verify.py` Suite 3 to use matched $r'$-band magnitudes ($M_r = -10.84 / -9.29$ instead of $i$-band) and Murakawa et al. (`2610.30276`) limiting magnitudes ($r' = 20.6, g' = 20.8$), updating ZTF 7.5-yr expectations to `Faint-Red` $= 0.16$ `[0.14]` `(0.02)` and `Fast-Blue` $= 0.26$ `[0.000]`.
   - Directly downloaded and verified Adams et al. (`arXiv:1609.01283`) infinite-slab $25\%$ ($\tau_V = 100$) bound, and verified RT sensitivity to $(N_r, N_\lambda) = (64, 440)$ ($<0.05\%$) and pure-absorption stellar heating ($<0.7\%$).
