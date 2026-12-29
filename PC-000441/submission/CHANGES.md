# Changes Made in Response to Review on Issue #11861 (PC-000441)

Every numbered reviewer request on issue `#11861` has been addressed directly in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1 — Narrow hole-doped conclusion to computed band parameterisations and verify $|t'/t| < 0.204$

- **What changed in `SOLUTION.md`**:
  - **Old claim**: Stated that *"All realistic hole-doped cuprate hot spots lie deep inside this breakdown regime"* and framed Part I as a universal breakdown across hole-doped cuprates.
  - **New claim**: Explicitly narrowed the two-loop dip-loss conclusion to the band parameterisations actually computed—two Bi-2212 variants (Norman 1995: $\phi_0 = 0.5211\pi$; UD $+30\,\mathrm{meV}$ shift: $\phi_0 = 0.6511\pi$) and Bi-2201 (Mascot 2022: $\phi_0 = 0.5791\pi$)—and, more generally, to bands satisfying the crossing-angle criterion $\phi_0 < \phi_{0,\mathrm{crit}} = 0.75353\pi$, i.e., $|(t' - 2t'')/t|\cos k_h > 0.2039$ via our generalized exact $t$–$t'$–$t''$ identity $\tan[(\pi-\phi_0)/2] = 2|(t'-2t'')/t|\cos k_h$.
  - Explicitly highlighted that a pure $t$–$t'$ band ($t'' = 0$) with $|t'/t| < 0.2039$ is **never** in the two-loop dip-loss regime: for $t'/t = -0.15, t'' = 0$, $\phi_0$ satisfies the rigorous lower bound $\phi_0 \ge 0.81445\pi$ ($146.60^\circ$) at all dopings (e.g., $\phi_0 = 0.8193\pi$ at $n = 0.90$), where the two-loop spectral function **retains** a pseudogap dip at $\lambda_{\mathrm{th}} = 0.85$.
  - Also contrasted pure $t$–$t'$ bands ($t'/t = -0.15, -0.17, -0.25$) with a $t$–$t'$–$t''$ LSCO-like band following Yoshida et al. (*PRB* 2006, `cond-mat/0510608`, $t'/t = -0.15, t''/t = +0.075$), showing analytically why $t'' > 0$ enters with double weight in $|t' - 2t''|/t$ and moves $\phi_0$ to $0.6766\pi$ at $n = 0.85$.
- **What changed in `verify.py` (old vs. new numbers)**:
  - **Old**: Evaluated Part I only on NCCO (`0.8636pi`), Bi-2212 (`0.5211pi`), Bi-2212 UD (`0.6511pi`), and Bi-2201 (`0.5791pi`), and checked real-axis spectra only for NCCO, Bi-2201, and Bi-2212.
  - **New**: Added explicit checks in `[1.1]`, `[1.3]`, and `[1.4]` for:
    - Exact $t$–$t'$–$t''$ identity verified to `< 1.1e-10` on NCCO, pure $t$–$t'$ ($t'/t = -0.15, n = 0.90$), and LSCO-like $t$–$t'$–$t''$ ($t'/t = -0.15, t''/t = +0.075, n = 0.85$).
    - Pure $t$–$t'$ ($t'/t = -0.15, t'' = 0$) minimum bound $\phi_0 \ge 0.81445\pi$: $\lambda_{\mathrm{th},c}^{(2)} = 0.29002$; at $\lambda_{\mathrm{th}} = 0.85$, $A_2(0) = 0.3428 < \max A_2 = 0.4355$ at $\omega = \pm 0.25\,v_F\xi^{-1}$ (`dip=True`).
    - Pure $t$–$t'$ ($t'/t = -0.15, t'' = 0, n = 0.90$, $\phi_0 = 0.8193\pi$): $\lambda_{\mathrm{th},c}^{(2)} = 0.27724$; at $\lambda_{\mathrm{th}} = 0.85$, $A_2(0) = 0.3338 < \max A_2 = 0.4421$ at $\omega = \pm 0.25\,v_F\xi^{-1}$ (`dip=True`).
    - Also added real-axis checks for Bi-2212 UD (`0.6511pi`, `dip=False` for $\lambda_{\mathrm{th}} = 0.50\text{--}1.50$) and table rows for $t'/t = -0.25$ (`0.7179pi`, `NONE`) and LSCO $t$–$t'$–$t''$ (`0.6766pi`, `NONE`).

---

## Request 2 — Present missing dip as a property of the two-loop truncation & fix Kokkinis & Chubukov description

- **What changed in `SOLUTION.md`**:
  - **Old claim**: Presented Part I as *"Exact Two-Loop Geometric Breakdown of Thermal AF Precursors in Hole-Doped Cuprates"*, asserted that *"weak-coupling thermal magnetic precursor theory fails geometrically for hole-doped cuprates above $T_c$"*, and described Kokkinis & Chubukov as having *"left open why and how this thermal precursor paradigm fails in underdoped hole-doped cuprates."*
  - **New claim**:
    1. **Reframed strictly as a breakdown of the two-loop perturbative truncation**: Removed every claim that our two-loop calculation disproves the thermal-precursor mechanism itself. Explicitly reported the $O(1)$ non-perturbative two-loop/one-loop ratios at $\lambda_{\mathrm{th}} = 0.85$ below $\phi_{0,\mathrm{crit}}$ ($|\Sigma^{(2)}(0)/\Sigma^{(1)}(0)| = 0.451\text{--}0.480$, $|a_1^{(2)}\lambda_{\mathrm{th}}/a_1^{(1)}| = 1.46\text{--}1.51$, $|b_2^{(2)}\lambda_{\mathrm{th}}/b_2^{(1)}| = 2.52\text{--}2.79$, and causality ceilings $\lambda_{\max} = 1.772\text{--}1.883$ for the three Bi-2212 / Bi-2201 dispersions), demonstrating that the two-loop terms are not small there.
    2. **Added exact Appendix C truncation-vs-all-orders proof**: Analyzed Kokkinis & Chubukov's own broadened $\delta$-function model from Appendix C (`arXiv:2505.11727` Eqs. `uu_7`–`uu_9`, where $-\Sigma^{(2B)}/\Sigma^{(2A)} \equiv 1/3$, matching our exact $\phi_0 = \pi/2$ ratio). Proved analytically that the full two-loop truncation (including both rainbow $+9\lambda^4/z^3$ and crossed vertex $-3\lambda^4/z^3$) satisfies $\mathcal{C}_2(u) = -(1 - 3u + 8u^2) - \frac{2}{3}u^3 - \frac{4}{3}u^4 < 0$ ($u = 3\lambda^2/\gamma^2$) and has **no dip at any causal coupling**, whereas the exact all-orders Borel-resummed vertex series of the same model **restores the pseudogap dip** for all $\lambda/\gamma > x_c^{\mathrm{full}} = 0.44623$ (demonstrated explicitly at causal $x = 0.60$).
    3. **Corrected description of Kokkinis & Chubukov (2026) everywhere**: Directly quoted their published Discussion (`Nat. Commun. 17, 1075, 2026` / `PMC12852862`) and Appendix C (`arXiv:2505.11727`), noting accurately that they *ask whether* the same thermal-precursor scenario applies to hole-doped cuprates (*"An intriguing question is whether the same scenario applies to hole-doped cuprates... More studies are needed to settle on the origin of pseudogap in hole-doped cuprates"*), argue in Appendix C that all-orders vertex corrections are essential, and do *not* claim that the scenario fails.
- **What changed in `verify.py` (old vs. new numbers)**:
  - **New `[1.3]` columns**: Added `lam_max`, `|S2/S1|_0`, `|a1r| = |a1_2*lam/a1_1|`, and `|b2r| = |b2_2*lam/b2_1|` at $\lambda_{\mathrm{th}} = 0.85$ with explicit assertions verifying $O(1)$ two-loop terms below $\phi_{0,\mathrm{crit}}$.
  - **New `[1.5]` section**: Numerically verified all five Appendix C curvature formulas against finite differences (errors `6.2e-10`–`4.3e-06`), verified $\mathcal{C}_{2A}(u) < 0$ and $\mathcal{C}_2(u) < 0$ for $u \ge 0$, computed $x_c^{\mathrm{full}} = 0.44623$ vs $x_c^{(1)} = 1/3$ and $x_{\max} = 1/\sqrt{2} = 0.70711$, and verified at $x = 0.60$ that 1-loop (`A(0)=0.1530`, peak `0.1900` at $\omega=0.96\gamma$) and Exact Borel (`A(0)=0.1762`, peak `0.1825` at $\omega=0.65\gamma$) exhibit a dip while full 2-loop (`A(0)=0.2444`, peak at $0$) and SCOLT (`A(0)=0.1925`, peak at $0$) do not.

---

## Request 3 — Withdraw or restate the claim that Theorem 1 falsifies Niu et al.

- **What changed in `SOLUTION.md`**:
  - **Old claim**: Stated that Theorem 1 *"falsifies Niu et al.'s inference that $E_{\mathrm{pair}} = \Delta_{\mathrm{PG}}$ unambiguously excludes local non-pairing orders"* and framed Part II as an adversarial refutation of Niu et al. (*Science* **394**, 682, 2026).
  - **New claim**:
    1. **Withdrew the falsification claim completely**: Directly quoted Niu et al. (Abstract and p. 4 of `arXiv:2409.15928`), noting that they exclude only a *pure* local-order / pure two-gap scenario (where antinodal pairing $\Delta_{\mathbf{k}}^{\mathrm{SC}} \equiv 0$, as explicitly modeled in their SM pp. 16–17) and explicitly state *"our results do not rule out the possibility of a pseudogap that is related to both, pairing and local order."*
    2. **Restated Theorem 1 as a quantitative microscopic characterization of coexisting (hybrid) pairing + local order**: Showed that Theorem 1 provides the exact microscopic BdG mechanism behind Niu et al.'s own caveat—and sharpens its quantitative implication by proving that unit-slope $E_{\mathrm{pair}} = \Delta_{\mathrm{PG}}$ (`slope = 1.0215` across $\Delta_{\mathrm{PG},0} \in [30, 70]\,\mathrm{meV}$) does **not** require a large ($70\,\mathrm{meV}$) or spatially heterogeneous pairing gap $\Delta_0^{\mathrm{SC}}$, since a small, spatially uniform $\Delta_0^{\mathrm{SC}} = 25\,\mathrm{meV}$ coexisting with a heterogeneous Class I local order $M_0(\mathbf{r})$ yields the identical $E_{\mathrm{pair}}$ to within $0.25\,\mathrm{mV}$.
    3. **Highlighted the constructive discrimination program (Theorems 2–3)**: Positioned $\mathcal{P}(V) = \frac{d}{dV}[(q_{2e}(V)-1)I(V)] = dI_A/dV$ (whose normalized peak ratio $\mathcal{R}_{\mathrm{AN}}/\mathcal{R}_{\mathrm{1\text{-}gap}} = (\Delta_0^{\mathrm{SC}}/\Delta_{\mathrm{PG},0}(\mathbf{r}))^2$ distinguishes one-gap pairing from hybrid Class I order) and the exact $\pm V$ bias-asymmetry identity $[q_{2e}(+V)-1]/[q_{2e}(-V)-1] = |I(-V)|/|I(+V)|$ as concrete diagnostics testable on Niu et al.'s existing positive- and negative-bias Bi-2212 noise-STM data (Figs. 2, S11–S13).
- **What changed in `verify.py` (old vs. new numbers)**:
  - Renamed internal model label `"niu_literal_red"` to `"niu_pure_local"` to reflect accurately that it is Niu et al.'s pure local-order two-gap benchmark; all existing Part II numerical checks are unchanged and continue to pass.
  - Added a broadening sensitivity scan in `[2.2]` across $\Gamma \in \{0.6, 1.5, 3.0, 6.0\}\,\mathrm{meV}$ (`1%, 2.5%, 5%, 10%` of $\Delta_{\mathrm{PG},0} = 60\,\mathrm{meV}$), verifying that $1e$ Pauli blocking remains `57.2%`, `50.2%`, `48.5%`, and `48.2%` of the one-gap $dq_{\mathrm{ex}}/dV$ dip across all realistic broadenings.

---

## Additional Verification & Hygiene Checks

- **Sources audit**: Replaced unverified/unopened secondary references from the previous draft with strictly opened primary sources (`cond-mat/9905219`, `2409.15928`, `2505.11727` + `PMC12852862`, Norman 1995 DOI via Niu et al. SM Ref. 7, `cond-mat/0012051`, `cond-mat/0510608`, `2111.13703`, `cond-mat/0602164`, `2209.09237`, `2508.20164`, `2602.06298`).
- **Final script execution**: Re-ran `/workspace/submission/PC-000441/verify.py` from `/tmp` with `PYTHONPATH=""`; exit code `0`, runtime ~`11.4 s`, zero external file or network dependencies.
