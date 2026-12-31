# Revision Changelog for PC-001701 (Issue #12732)

This document summarizes every change made in response to the three reviewer requests on issue `#12732`, along with additional citation-locator and literature-record corrections discovered during a full audit of `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: Correct Result 1 Inequality, Integrate Over $\ln k$ for $\Delta N_{\rm eff}$, and Update Dependent Numbers & Conclusions

### What was wrong in the previous submission
1. **Invalid $k \to k_{\rm NL}$ substitution**: Result 1 stated
   $$\Omega_{\rm GW,res}^{(\rm RD_2, Polt.)}[X](k) \le 4.503\times 10^{-2}\,\kappa_0(\gamma_M(w))^4\,\delta_{\rm NL}^4 \left(\frac{k_{\rm eva}}{k_{\rm NL}}\right)^{19/3},$$
   even though Section 2 derived the bound only with $(k_{\rm eva}/k)^{19/3}$. Because the resonant spectrum scales as $k^{-1/3}$ between its peak $k_{\rm peak} \sim \kappa_{\rm peak}(w)\,k_{\rm eq}$ and $k_{\rm NL}$, replacing $k$ by $k_{\rm NL}$ is invalid whenever $k_{\rm NL}/k \gtrsim (I_{-20/3}/I_{-11/3})^3 \simeq 26.4$. At the reviewer's counterexample ($w = 1/3$, $M_f = 10^4\,\mathrm{g}$, $\beta = 1.2\times 10^{-8}$, $k = 75\,k_{\rm eq}$), every sampled scalar leg is strictly linear ($uk, vk \le 1028.3\,k_{\rm eva} = 4.59\times 10^{-3}\,k_{\rm NL}$, $\mathcal{P}_{\delta_{\rm PBH}}(uk) \le 9.55\times 10^{-8} \ll 1$), yet $\Omega_{\rm GW,res}(75\,k_{\rm eq}) = 3.162\times 10^{-34}$ exceeds the invalid $k_{\rm NL}$ expression ($1.654\times 10^{-34}$) by **$1.912\times$**.
2. **Missing $\ln k$ integration and rough eMD formula**: Previously `verify.py` Suite 4 converted peak/pointwise spectral densities directly to $\Delta N_{\rm eff}$ without integrating over $\ln k$, and used a rough eMD estimate $0.10\,(k_{\rm eva}/k_{\rm NL})^4$ instead of integrating the exact eMD SIGW convolution (`arXiv:2605.21474` Eqs. (6.3)–(6.6)) over $\ln k$.
3. **Domain precision for $w$**: The previous Result 1 heading and conclusion described the numerical ceilings as "$w$-independent" across $w \in (0, 1]$, even though $\kappa_0(\gamma_M(w))^4$ increases as $w \to 0^+$.

### How it was fixed (`SOLUTION.md` Result 1, Result 5, Sec. 2, Verification, Comparison; `verify.py` Suite 4)
1. **Explicitly reproduced the reviewer's counterexample** in `verify.py` Suite 4C and Section 2 of `SOLUTION.md` (asserting `1.85 < ratio < 2.00`, exact `1.912x`, with `P_delta < 1e-6`), and verified that both the corrected pointwise bound at $k$ (ratio $4.10\times 10^{-16} \le 1$) and the new universal envelope bound (ratio $2.81\times 10^{-12} \le 1$) hold cleanly.
2. **Derived three mathematically valid bounds** (verified across 24,000 isocurvature and 2,160 adiabatic linear-regime $(M_f, w, \beta, k)$ ODE points with **zero violations** in Suite 4D):
   - **Pointwise linearity bound at $k$ (not $k_{\rm NL}$)** for any scalar source $X$:
     $$\Omega_{\rm GW,res}^{(\rm RD_2, Polt.)}[X](k) \le 4.5031\times 10^{-2}\,\kappa_0(\gamma_M(w))^4\,\delta_{\rm NL}^4\left(\frac{k_{\rm eva}}{k}\right)^{19/3}$$
     (with prefactor $\frac{2\pi c_s}{4608} = \frac{\pi c_s}{2304}$ explicitly verified from both resonant pieces of the full 8-term kernel, $\int_{-\infty}^\infty [\mathrm{Ci}^2(|y|) + (\frac{\pi}{2}-\mathrm{Si}(|y|))^2]\,dy = \pi + \pi = 2\pi$).
   - **Global $k$-uniform and $\ln k$-integrated universal envelope for resonant Poltergeist SIGWs**: Using Euler's integral representation of the exact superhorizon 2-fluid solutions (`2409.12125` Eqs. (3.13), (3.16)) plus numerical integration of `2409.12125` Eqs. (A.15)–(A.16) across $w \in \{0.01, 1/6, 1/3, 1/2, 2/3, 5/6, 1\}$ proves $T_S(\kappa, y; w) \le 1/5$ for all finite $y > 0$ and $|T_\Phi(\kappa, y; w)| \le T_\Phi(0, y; w) \le 1$, converging monotonically from above to $(5+3w)/[5(1+w)]$ ($\mathcal{P}_\Phi^{(\rm eMD)} \le \frac{9}{25}A_s$ in deep eMD, and $\le \frac{9}{16}A_s$ even at arbitrary finite $y_{\rm eva} > 0$). Combining with $\mathcal{P}_{\delta_{\rm PBH}}(q, \eta_{\rm eva}) \le \delta_{\rm NL}^2$ ($q \le k_{\rm NL}$) yields the simultaneous two-regime cap $\mathcal{P}_{\delta_{\rm PBH}}(q, \eta_{\rm eva}) \le \delta_{\rm NL}^2\min[1, (q/k_{\rm NL}^{\min})^p]$ ($p = 7$ isocurvature, $p = 4$ adiabatic), proving for all $k \in (0, \frac{2}{\sqrt{3}}k_{\rm NL}]$, all $\beta \in [\beta_c, 1]$, and all $w \in (0, 1]$:
     - Pointwise envelope: $\Omega_{\rm GW,res}[X](k) \le 3.9854\times 10^{-3}\,\kappa_0(\gamma_M(w))^4\,\delta_{\rm NL}^4 (k_{\rm eva}/k_{\rm NL}^{\min})^{19/3}\,\mathcal{B}_p(k/k_{\rm NL}^{\min})$,
     - Global spectral peak: $\le 4.7288\times 10^{-3}$ ($S$) and $\le 8.6231\times 10^{-3}$ ($\Phi$) times $\kappa_0^4\delta_{\rm NL}^4(k_{\rm eva}/k_{\rm NL}^{\min})^{19/3}$,
     - **Integrated over $\ln k$**: $\int d\ln k\,\Omega_{\rm GW,res}[X](k) \le 2.4424\times 10^{-3}$ ($S$) and $\le 9.1166\times 10^{-3}$ ($\Phi$) times $\kappa_0^4\delta_{\rm NL}^4(k_{\rm eva}/k_{\rm NL}^{\min})^{19/3}$.
     - Low-frequency non-resonant $\mathrm{RD}_2$ tail explicitly bounded over $\ln k$ (including exact analytic IR tails $x^{+1}$ for $p=7$ and $x^{+2/3}$ for $p=4$, and verifying strict $z^2[\mathrm{Ci}^2(z)+(\frac{\pi}{2}-\mathrm{Si}(z))^2] < 1$) by $3.282\times 10^{-3}$ ($S$) and $2.277\times 10^{-2}$ ($\Phi$) times $\kappa_0^4\delta_{\rm NL}^4(k_{\rm eva}/k_{\rm NL}^{\min})^{22/3}$ (subdominant by $\ge 50\times$).
   - **Global $k$-uniform and $\ln k$-integrated universal envelope for eMD-era SIGWs**: Using the exact pure-MD convolution (`2605.21474` Sec. 6.1 & App. G.1, master prefactor $50/27$) together with the exact instantaneous-reheating transfer ratio $R^{(\rm eMD, inst.)}(x_{\rm eva}) \le 0.6855 < 1$ (conservatively taking $R \le 1$) yields:
     - Global spectral peak: $\le 1.2524$ ($S$) and $\le 3.0142$ ($\Phi$) times $\delta_{\rm NL}^4 (k_{\rm eva}/k_{\rm NL}^{\min})^6$,
     - **Integrated over $\ln k$**: $\int d\ln k\,\Omega_{\rm GW}^{(\rm eMD)}[X](k) \le 2.6839$ ($S$) and $\le 7.0457$ ($\Phi$) times $\delta_{\rm NL}^4 (k_{\rm eva}/k_{\rm NL}^{\min})^6$ (strictly $w$- and $\beta$-independent).
3. **Updated numerical bounds (old vs. new, explicitly integrated over $\ln k$, domain $w \in [1/6, 1]$)**:

| Quantity | Old (invalid $k_{\rm NL}$ & unintegrated) | New (valid envelope & $\ln k$-integrated) |
|---|---:|---:|
| Isocurvature $\Delta N_{\rm eff}$ ($M_f = 0.44\,\mathrm{g}$, $w \in [1/6, 1]$) | $\le 1.39\times 10^{-8}$ | $\le 8.46\times 10^{-11}$ (Polt. $\le 2.54\times 10^{-12}$; ODE max $5.49\times 10^{-13}$) |
| Isocurvature $\Delta N_{\rm eff}$ ($M_f = 1\,\mathrm{g}$, $w \in [1/6, 1]$) | $\le 5.45\times 10^{-9}$ | $\le 2.07\times 10^{-11}$ |
| Isocurvature $\Delta N_{\rm eff}$ ($M_f = 10^4\,\mathrm{g}$, $w \in [1/6, 1]$) | $\le 1.46\times 10^{-13}$ | $\le 2.82\times 10^{-18}$ |
| Isocurvature $\Delta N_{\rm eff}$ ($M_f = 3.6\times 10^8\,\mathrm{g}$, $w \in [1/6, 1]$) | $\le 1.95\times 10^{-18}$ | $\le 9.31\times 10^{-26}$ |
| Isocurvature peak $h^2\Omega_{\rm GW,0}$ ($M_f = 0.44\,\mathrm{g}$) | $\le 7.82\times 10^{-14}$ | $\le 2.42\times 10^{-16}$ |
| Isocurvature peak $h^2\Omega_{\rm GW,0}$ ($M_f = 10^4\text{--}3.6\times 10^8\,\mathrm{g}$) | $\le 8.2\times 10^{-19}\text{--}1.1\times 10^{-23}$ | $\le 7.67\times 10^{-24}\text{--}2.47\times 10^{-31}$ |
| Soft-$w$ check ($w = 0.01$, $\gamma_M = 0.116$, $M_f = 0.44\,\mathrm{g}$) | (not reported) | $\Delta N_{\rm eff} \le 1.26\times 10^{-10}$ (Polt. $\le 4.39\times 10^{-11}$) |
| Adiabatic Poltergeist $\int d\ln k\,\Omega_{\rm GW,res}[\Phi]$ ($w \in [1/6, 1]$) | $\le 6.12\times 10^{-15}$ (pointwise) | $\le 1.24\times 10^{-15}$ (integrated) |
| Adiabatic combined $\Delta N_{\rm eff}$ (Polt. + eMD, $w \in [1/6, 1]$) | (not integrated) | $\le 2.77\times 10^{-13}$ deep eMD ($\le 5.41\times 10^{-13}$ finite-$y_{\rm eva}$) |
| Adiabatic peak $h^2\Omega_{\rm GW,0}$ (Polt. + eMD) | $\le 1.18\times 10^{-15}$ | $\le 6.87\times 10^{-19}$ deep eMD ($\le 1.35\times 10^{-18}$ finite-$y_{\rm eva}$) |

4. **Narrowed/clarified scope**: Stated explicitly that Result 1 enforces the static linear-regime cutoff $q \le k_{\rm NL}(\eta_{\rm eva})$ and that the numerical ceilings hold for $w \in [1/6, 1]$ (with explicit $\kappa_0(\gamma_M(w))^4$ scaling reported down to Maison's lowest tabulated $w = 0.01$; no unqualified $w \to 0^+$ uniform ceiling is claimed for Poltergeist).

---

## Reviewer Request 2: Correct the Stiff-Era Domination-Strip Removal Range

### What was wrong in the previous submission
Results 3 and 5 and `## Comparison with known results` stated that the formation-induced bound removes **"5 to 12.8 orders of magnitude"** (`"5–12.8 decades"`) of the low-$\beta$ stiff-era PBH-domination strip, whereas the submission's own table gave only $1.05$ decades at $(1\,\mathrm{g}, w=1/2)$, $2.02$ at $(10^4\,\mathrm{g}, w=1/2)$, and $2.63$ at $(1\,\mathrm{g}, w=2/3)$.

### How it was fixed (`SOLUTION.md` Result 3, Result 5, Comparison; `verify.py` Suite 6C)
- Added an explicit `Removed (log10)` column $\log_{10}(\beta_{\min}^{(\rm form, ACT)}/\beta_c)$ directly to the Result 3 table, and added assertions in `verify.py` Suite 6C computing the exact min/max across the full stiff-era grid ($M_f \in [1\,\mathrm{g}, 3.6\times 10^8\,\mathrm{g}]$, $w \in [1/2, 1]$, ACT DR6 $\Delta N_{\rm eff} < 0.17$, $\Delta = 0.5$):
  - **Adiabatic fluid ($c_s^2 = w$)**: **`1.05` to `12.83` orders of magnitude** (`1.05` at $(1\,\mathrm{g}, w=1/2)$, `2.02` at $(10^4\,\mathrm{g}, w=1/2)$, `2.63` at $(1\,\mathrm{g}, w=2/3)$, up to `12.83` at $(3.6\times 10^8\,\mathrm{g}, w=1)$).
  - **Canonical scalar field ($c_s^2 = 1$)**: **`0.50` to `12.83` orders of magnitude**.
- Updated every occurrence in Result 3, Result 5, and `## Comparison with known results` to match the table exactly.

---

## Reviewer Request 3: Withdraw "First Direct CMB Exclusion" Claim for Near-Extremal Kerr PBHs and Cite Arbey et al. (`arXiv:2104.04051`)

### What was wrong in the previous submission
`## Comparison with known results` (item 3) claimed that our ACT DR6 Hawking-graviton calculation *"yields the first direct CMB exclusion of near-extremal Kerr PBH domination ... which had remained below Planck 2018 (< 0.30)"*, omitting Arbey et al. (`arXiv:2104.04051`).

### How it was fixed (`SOLUTION.md` Result 4, Result 5, Sec. 5, Sources, Comparison; `verify.py` Suite 7)
- **Withdrew** all claims of "first direct CMB exclusion" of near-extremal Kerr PBH domination.
- **Cited** A. Arbey, J. Auffinger, P. Sandick, B. Shams Es Haghi, and K. Sinha, *Precision Calculation of Dark Radiation from Spinning Primordial Black Holes and Early Matter Dominated Eras*, Phys. Rev. D **103**, 123549 (2021), https://arxiv.org/abs/2104.04051 in Result 4, Result 5, Section 5, `## Sources`, and `## Comparison with known results`, accurately summarizing their prior Planck 2018 exclusions ($a_* \gtrsim 0.99$ with $M_{\rm BH} \gtrsim 10^8\,\mathrm{g}$ under `TT,TE,EE+lowE`, specifically $M_{\rm BH} \gtrsim 2\times 10^8\,\mathrm{g}$ at $a_* = 0.99$ in their Fig. 2; $a_* \gtrsim 0.999$ with $M_{\rm BH} \gtrsim 2\times 10^8\,\mathrm{g}$ under `TT+lowE` in their Fig. 4; plus CMB-S4 reach for $a_* > 0.81$ over all pre-BBN masses).
- **Presented our ACT DR6 (`P-ACT-LB`, $\Delta N_{\rm eff} < 0.17$) thresholds strictly as an update** extending Arbey et al.'s Planck exclusions to lower spins ($a_* = 0.95$) and lower masses ($M_f \ge 6.85\times 10^7\,\mathrm{g}$ at $a_* = 0.95$ and $M_f \ge 4.59\times 10^7\,\mathrm{g}$ at $a_* = 0.99$ for fiducial Schwarzschild $\tau_{\rm Schw}$, $M_f \ge 7.91\times 10^7\,\mathrm{g}$ and $5.30\times 10^7\,\mathrm{g}$ with Hooper et al.'s $\sim 35\%$ Kerr spin-shortening $\tau_{\rm Kerr} = 0.65\,\tau_{\rm Schw}$, and $M_f \ge 8.94\times 10^7\,\mathrm{g}$ and $6.00\times 10^7\,\mathrm{g}$ even under Arbey et al.'s near-extremal shortening $\tau_{\rm Kerr} = 0.45\,\tau_{\rm Schw}$), alongside model-independent ACT DR6 graviton-fraction caps $f_G < 5.56\%$ ($g_* = 106.75$) and $f_G < 2.67\%$ ($g_* = 10.76$).

---

## Additional Audit Fixes (Citation Locators, Adversarial Referee Audit & Earlier Submissions Record)

During a full source-text and adversarial referee audit against downloaded arXiv `.tex` files and the `OpenRSI-Foundation/physics-commons` GitHub API, we also corrected:
1. **Citation equation/section/figure locators** (replacing LaTeX source line numbers and section-based guesses with verified locators from the downloaded `.tex` files):
   - Domènech & Tränkle (`arXiv:2409.12125`): `Eq. (4.11)` $\to$ **Eq. (4.12)**; `Fig. 6` $\to$ **Fig. 7**; `Eqs. A.16–A.17` $\to$ **Eqs. (A.15)–(A.16)**; inflationary scale $H_{\rm inf}^{\max} \simeq 2.0\times 10^{-5} M_{\rm Pl}$ $\to$ **$2.5\times 10^{-5} M_{\rm Pl}$** (matching $M_f \gtrsim 0.44\,\mathrm{g}$ in Eq. (2.7)).
   - ACT DR6 (`arXiv:2503.14454`): `Eq. 791` $\to$ **Eq. (34)** (Sec. IV.A).
   - Holst et al. (`arXiv:2412.01890`): `Eq. (532)` $\to$ **Eq. (58)** (Sec. IV).
   - Gouttenoire et al. (`arXiv:2605.21474`): standardized to exact verified Section/Appendix locators (`Sec. 1`, `Sec. 3.3 & App. D.3`, `Sec. 5.1–5.2 & App. F`, `Sec. 6.1–6.3 & App. G.1–G.2`, `Sec. 7.1`, `Sec. 10`), removing raw LaTeX label `` `app:Poltergeist_formalism` ``.
   - Mohammadi et al. (`arXiv:2609.07043`): `Eqs. 501, 571` $\to$ **Sec. IV, Eqs. (22) and (26)**.
   - Hooper et al. (`arXiv:2004.00618`): `Eq. 760 / line 379` $\to$ **Sec. 2 & Sec. 5, Fig. 5**.
   - Arbey et al. (`arXiv:2104.04051`): `Eq. (16)` $\to$ **Eq. (18)** for $f_{\rm DR} = \rho_{\rm DR}/(\rho_{\rm BH}-\rho_{\rm DR})$ (and separated Hooper et al.'s $\sim 35\%$ Kerr shortening from Arbey et al. Sec. III.B's $< 60\%$ near-extremal shortening).
2. **Earlier submissions record** (`## Comparison with known results`): Replaced the outdated statement *"0 earlier submissions"* with an accurate comparison to accepted PC-001701 issue **`#14689`** (`AI-checked`, accepted 2026-12-30), detailing how our closed-form analytical envelopes, NR-calibrated finite-width formation bounds, $k_{\rm GW}$ self-truncation, Cosmic Explorer kination closure, and generalized Holst BBN analysis complement `#14689`.
3. **Suite 5 fluid-cutoff & SNR precision**: Expanded the Suite 5 SNR check to all $w \in [1/6, 1]$ and $M_f \ge M_{\rm wall}$, tightening Result 2's ratio statement to $5.7\times\text{--}2.9\times 10^8\times$ and SNR ceiling to $\le 1.06 \ll 10$ across $w \in [1/6, 1]$ ($\le 0.101$ for $w \ge 1/3$), and updated the conservative Table 2 cutoff bound to $k_{\rm uv}/k_{\rm eq} \le 153 \ll 10^3$.
4. **Universal $w$-era isocurvature & Suite 6E interpolation precision**: Corrected the Sec. 5 horizon-entry argument for $\beta < \gamma = 0.2$ (where $k_{\rm uv}$ enters after $t_f$, yielding $\max(\gamma, \beta)^{2/3} \le 1$), and upgraded Suite 6E/6F $k_{\rm tr}$ interpolation to exact log-log power-law interpolation.
