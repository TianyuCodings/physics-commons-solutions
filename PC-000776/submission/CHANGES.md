# Revision Summary (`CHANGES.md`) — PC-000776 (Issue #11599 Revision 1)

This document summarizes every change made to `SOLUTION.md` and `verify.py` in direct response to the three expert reviewer requests on [Issue #11599](https://github.com/OpenRSI-Foundation/physics-commons/issues/11599) (`pc-intake:revision-1`).

---

## Point 1 — Theorem 1.4: Extra Condition $\alpha\Phi_p'(\alpha)\ge 0$ and Unit-Cube Counterexample

### Reviewer Critique
> Theorem 1.4: the upper bound $\Delta E_{\text{WT}}/E \le \mathcal{L}_H(2f-f^2)$, and the claim $d\ln E_{\text{WT}}/d\ln |H_R| \le 2$, need the extra condition $\alpha\Phi_p'(\alpha) \ge 0$, which does not hold on general domains; near $H_R = 0$ the logarithmic derivative is about $2 - \kappa_p\alpha$, so for example in a unit cube with flux only on the lower face, $B_z = -\cos 3\pi y - 0.37\cos\pi x - 0.35\cos 2\pi x\cos\pi y + 0.57\cos 2\pi x\cos 3\pi y + 0.39\cos 3\pi x\cos 2\pi y$, $H_R \approx -0.00136$ and $f = 0.5$ give about $0.751$ instead of at most $0.750$, so please state the condition (for instance a symmetry of $B_n$ that makes $\Phi_p$ even) or drop the upper bound where it is used.

### How Addressed
1. **Exact Derivation of the Logarithmic Derivative & Exact Condition (Theorem 1.1 & Theorem 1.4):**
   - From $H_{PJ}^*(\alpha) = 2\alpha\Phi_p(\alpha)$, $H_J^*(\alpha) = \alpha^2\Phi_p'(\alpha)$, and $8\pi E_{\text{free}}^{\text{WT}}(\alpha) = \alpha^2[\Phi_p(\alpha)+\alpha\Phi_p'(\alpha)]$, we derived the exact identity on the smooth sub-resonant branch $\alpha\in(-\lambda_1^-,\lambda_1^+)$:
     $$\frac{d\ln E_{\text{free}}^{\text{WT}}}{d\ln |H_R|} = 1 + \frac{\Phi_p(\alpha)}{\Phi_p(\alpha)+\alpha\Phi_p'(\alpha)} = 2 - \frac{\alpha\Phi_p'(\alpha)}{\Phi_p(\alpha)+\alpha\Phi_p'(\alpha)} = 2 - \frac{\alpha H_J^*(\alpha)}{8\pi E_{\text{free}}^{\text{WT}}(\alpha)}.$$
   - Separated cleanly what holds **unconditionally** vs. **conditionally**:
     - *Unconditional lower bound (all domains $V$, all $B_n$, all $H_R$):* $d\ln E_{\text{free}}^{\text{WT}}/d\ln |H_R| > 1$ (smooth branch; $\ge 1$ globally) and $\Delta E_{\text{WT}}(f_H)/E_{\text{free}} \ge \mathcal{L}_H f_H$.
     - *Exact condition for the quadratic upper bound:* $d\ln E_{\text{free}}^{\text{WT}}/d\ln |H_R| \le 2 \iff \alpha\Phi_p'(\alpha)\ge 0 \iff H_R H_J^*(\alpha)\ge 0$. Because $\Phi_p''(\alpha)>0$ and $H_R^{*\prime}(\alpha)>0$, the one-sided condition $H_R\kappa_p \ge 0$ guarantees $\alpha\Phi_p'(\alpha)\ge 0$ on $(0,\alpha(H_R)]$ and hence $\Delta E_{\text{WT}}(f_H)/E_{\text{free}} \le \mathcal{L}_H(2f_H-f_H^2)$ for all $f_H\in[0,1]$ (verified for Low & Lou Case I, where $H_R\kappa_p = +2.6449 > 0$).
     - *Two-sided necessary & sufficient condition (both signs of $H_R$):* $\kappa_p = \Phi_p'(0)/\|\mathbf{a}_p\|^2 = 0$; proved explicitly that any orientation-reversing isometry $R:V\to V$ ($\det R=-1$) with $B_n(R\mathbf{x}) = \pm B_n(\mathbf{x})$ satisfies $T_R\mathbf{a}_p = \mp\mathbf{a}_p$ and $\mathcal{K}T_R = -T_R\mathcal{K}$, forcing $\Phi_p(-\alpha)=\Phi_p(\alpha)$ even and $\kappa_p = 0$.
     - *Asymptotic failure when $H_R\kappa_p < 0$:* Derived $d\ln E_{\text{free}}^{\text{WT}}/d\ln |H_R| = 2 - \kappa_p\alpha - 2(\sigma_p^2-\kappa_p^2)\alpha^2 + O(\alpha^3)$ near $H_R=0$.
2. **Exact Reproduction of Reviewer's Unit-Cube Counterexample (`verify.py` Module 3f):**
   - Verified on $[0,1]^3$ with the exact lower-face $B_z$ above across $N=16, 24, 32$ plus $O(h^2)$ Richardson extrapolation:
     - Old claim: $d\ln E_{\text{WT}}/d\ln |H_R| \in [1, 2]$ and $\Delta E_{\text{WT}}/E_{\text{WT}} \le 2f_H - f_H^2 = 0.750000$ unconditionally.
     - New verified counterexample numbers at $H_R = -0.001360$:
       - $N=16$: $\kappa_p = +0.017089$, $\alpha = -1.06262$, $H_J^* = +5.161\times 10^{-6} > 0$, $d\ln E_{\text{WT}}/d\ln |H_R| = 2.007618 > 2$, $f_H=0.5 \implies \Delta E_{\text{WT}}/E_{\text{WT}} = 0.751276 > 0.750000$.
       - $N=24$: $\kappa_p = +0.016608$, $\alpha = -1.04892$, $H_J^* = +4.676\times 10^{-6} > 0$, $d\ln E_{\text{WT}}/d\ln |H_R| = 2.006901 > 2$, $f_H=0.5 \implies \Delta E_{\text{WT}}/E_{\text{WT}} = 0.751187 > 0.750000$.
       - $N=32$: $\kappa_p = +0.016435$, $\alpha = -1.04442$, $H_J^* = +4.505\times 10^{-6} > 0$ (opposite sign to $H_R<0$), $\alpha\Phi_p'(\alpha)=-4.314\times 10^{-6}<0$, $d\ln E_{\text{WT}}/d\ln |H_R| = 2.006647 > 2$ (identity error $9.6\times 10^{-13}$), $f_H=0.5 \implies \Delta E_{\text{WT}}/E_{\text{WT}} = 0.751155 > 0.750000$.
       - $O(h^2)$ Richardson $(24,32)$: $\kappa_p \to +0.016212$, $d\ln E_{\text{WT}}/d\ln |H_R| \to 2.006321 > 2$, $f_H=0.5 \implies \Delta E_{\text{WT}}/E_{\text{WT}} \to \mathbf{0.751115} > 0.750000$.
     - Small-$\alpha$ check ($\alpha=-0.10, N=32$): $d\ln E_{\text{WT}}/d\ln |H_R| = 2.0015463$ vs. $2 - \kappa_p\alpha - 2(\sigma_p^2-\kappa_p^2)\alpha^2 = 2.0015461$.
     - Positive-sign check ($N=24$, $H_R=+0.001360$, $H_R\kappa_p > 0$): $d\ln E_{\text{WT}}/d\ln |H_R| = 1.973609 < 2$, $f_H=0.5 \implies \Delta E_{\text{WT}}/E_{\text{WT}} = 0.746957 < 0.750000$.
     - Parity-symmetric check ($B_z = \cos\pi x\cos\pi y$, $N=16$): $|\kappa_p| = 3.08\times 10^{-18}$, $d\ln E_{\text{WT}}/d\ln |H_R| = 1.993178 < 2$ for both signs of $H_R$.
3. **Propagation Across All Sections:**
   - Dropped the unconditional quadratic upper bound wherever general asymmetric solar magnetograms are discussed (in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results`), restricting it strictly to domains/fluxes satisfying $\alpha\Phi_p'(\alpha)\ge 0$ (e.g., $H_R\kappa_p\ge 0$ or reflection-symmetric $B_n$).
   - Clarified in Pillar 3 (Section 3 & Module 5c) that $\Delta E_{\text{WT}}^{\text{quad}}(f_H) = \mathcal{L}_H(2f_H-f_H^2)E_{\text{free}}$ is used as the leading-order small-$H_R$ quadratic scaling, and reported the exact 3D Low & Lou WT curve drops ($12.79\%, 14.40\%, 21.71\%$ at $f_H = 0.115, 0.130, 0.200$) side-by-side.

---

## Point 2 — Credit to MacTaggart (2025, `doi:10.1007/s11038-025-09578-8`) for $\mathbf{a}_p$ and $W_{\text{opt}}$

### Reviewer Critique
> Please correct the comparison with MacTaggart 2025 (`doi:10.1007/s11038-025-09578-8`) and add it to the source list: its Eqs. 18–19 already use the Coulomb, boundary-tangent reference potential (your $\mathbf{a}_p$) and give $|H_R| \le \|\mathbf{B}_J\|^2/\lambda_1 + 2\|\mathbf{a}_p\|\|\mathbf{B}_J\|$, so $W_{\text{opt}}$ is that inequality solved for the free energy rather than a sharper new bound, and the gains over Yeates and Hornig that come from it should be credited accordingly.

### How Addressed
1. **Direct Verification & Addition to Sources:**
   - Opened and read the full open-access text of **MacTaggart, D. (2025)**, *A bound for relative magnetic helicity in terms of free magnetic energy*, *Discover Space* 129, Issue 1, Article 19, `doi:10.1007/s11038-025-09578-8` (`PMC12713518`), confirming verbatim Eqs. 14–17 (proving $L^2$-minimality of the Coulomb, boundary-tangent gauge $\nabla\cdot\mathbf{A}'=0$, $\mathbf{A}'\cdot\mathbf{n}|_{\partial\Omega}=0$, i.e., $\mathbf{a}_p$) and Eqs. 18–19 ($|H_R| \le c_0 E_{\mathbf{B}^*} + c_1 E_{\mathbf{B}^*}^{1/2}$ with $c_0 = 2|\lambda_{\max}| = 2/\lambda_1$ and $c_1 = 4 E_{\mathbf{A}'}^{1/2}$).
   - Added MacTaggart (2025) to `## Sources` (Item 3) with DOI and PMC URL, and also fixed the author initial typo in Lindberg, **S.** & MacTaggart, D. (2025) (was `Lindberg, D.`).
2. **Corrected Attribution & Renaming ($W_{\text{opt}} \to W_{\text{MT25}}$):**
   - Withdrew the inaccurate statement in `#11599` that *"MacTaggart (2025) tightened only the $H_J$ coefficient to $\lambda_1^{-1}$ while retaining a coarse potential-field bound"* and withdrew the headline claim of *"sharpening Yeates & Hornig (2026) by $10\times\text{--}974\times$"* as our own new bound.
   - Renamed $W_{\text{opt}}$ to **$W_{\text{MT25}}$** throughout `SOLUTION.md` and `verify.py`, explicitly identifying it as **MacTaggart (2025, Eqs. 18–19) solved for the free magnetic energy**.
   - Explicitly credited **MacTaggart (2025)** for all gains of $W_{\text{MT25}}$ over Yeates & Hornig (2026)'s $W_3$:
     - Spherical shells: $11.7\times\text{--}17.2\times$ at $r_0/r_1=0.40$ ($77.04\%\text{--}85.80\%$ tightness), $407.7\times\text{--}845.9\times$ at $r_0/r_1=0.05$ ($65.38\%\text{--}84.49\%$ tightness), asymptotic small-$H_R$ gain $(\pi r_1/(2L_{\text{AR}}))^2 = 1009.7\times$.
     - Low & Lou Case I ($N=48$): $4.69\times$ ($53.77\%$ of 3D WT floor with Poincaré $\lambda_1$) and $6.01\times$ ($68.84\%$ of 3D WT floor with our cube $\lambda_1$) over the Poincaré-only $W_3$ box analogue ($11.46\%$).
3. **Clear Delineation of Genuinely New Contributions Beyond MacTaggart (2025):**
   - **First quantitative benchmark** of MacTaggart (2025) against Yeates & Hornig (2026) $W_3$ and exact Woltjer–Taylor minima, deriving $(\pi r_1/(2L_{\text{AR}}))^2$.
   - **Two strictly sharper bounds above MacTaggart (2025) (`Theorem 1.2`):**
     - $W_{\text{sym}}$ (reflection-symmetric $B_n$): improves over $W_{\text{MT25}}$ by **$1.155\times\text{--}1.249\times$** at $r_0/r_1=0.40$ (raising tightness from $77.04\%\text{--}85.80\%$ to **$95.92\%\text{--}99.12\%$**, closing **$77.0\%\text{--}93.8\%$** of MacTaggart's remaining gap; $1.151\times\text{--}1.241\times$ at $r_0/r_1=0.05$, closing $42.9\%\text{--}82.2\%$).
     - $W_{\text{spec}}^{(2)}$ (arbitrary asymmetric 3D active regions): improves over $W_{\text{MT25}}$ on Low & Lou Case I by **$1.384\times$** with cube $\lambda_1$ (raising tightness from $68.84\%$ to **$95.25\%$** at $N=48$, $95.23\%$ at $N=64$, closing **$84.76\%$** of MacTaggart's remaining gap to the 3D WT floor; **$1.560\times$** with Poincaré $\lambda_1$).
   - **Exact 3D SPD Woltjer–Taylor solver (`Theorem 1.1`)** and **first explicit Cartesian-box total-energy Arnol'd bound $C_{\text{box}}$ + two-solver $\lambda_1(V)$ (`Theorem 1.3`)**, which both solves Yeates & Hornig (2026, Sec. VI) and supplies the missing box eigenvalues $\lambda_1(V)$ needed to evaluate MacTaggart (2025) on Cartesian active-region boxes.

---

## Point 3 — Theorem 2.1 and DeRosa et al. (2015) Comparison: Finite-Box Boundary Stress & Area Mismatch

### Reviewer Critique
> Theorem 2.1 and the DeRosa comparison: a force-free field in a finite box need not have $F_z = 0$ on the lower face alone (stress can cross the side and top boundaries), and $B_{\text{rms}}$ is taken over the full magnetogram while the quoted changes are over the smaller analysis footprint, so please either show that both conditions hold for these solutions and use the same area, or withdraw the word 'unconditional' and the percentages presented as explained by a rigorous bound.

### How Addressed
1. **Withdrew `"unconditional"` Everywhere and Made Theorem 2.1 Rigorous on Finite Boxes:**
   - Removed the word `"unconditional"` from Theorem 2.1 and throughout `SOLUTION.md` and `verify.py`.
   - Derived the exact finite-box vertical Maxwell-stress balance $F_z^{\text{bot}} + F_z^{\text{top}} + F_z^{\text{sides}} = 0 \implies (B_{z,\text{rms}}^{\text{FF}})^2 - (B_{h,\text{rms}}^{\text{FF}})^2 = 8\pi F_z^{\text{ext}}/A$ (with $F_z^{\text{ext}} \equiv F_z^{\text{top}} + F_z^{\text{sides}}$), proving the exact finite-box fixed-$B_z$ and joint Minkowski lower bounds retaining $F_z^{\text{ext}}$ explicitly.
   - Stated explicitly that the simplified bound $\Delta_h^{\text{rms}} + \Delta_z^{\text{rms}} \ge B_{z,\text{rms}}^{\text{obs}} - B_{h,\text{rms}}^{\text{obs}} = B_{h,\text{rms}}^{\text{obs}}\epsilon_F$ holds rigorously **only when $F_z^{\text{ext}} \le 0$** (e.g., isolated half-space limit or preprocessing enforcing $F_z^{\text{bot}}\to 0$).
2. **Direct Numerical Verification on Exact Analytical Finite Boxes (`verify.py` Module 4c):**
   - Verified $F_z^{\text{bot}} + F_z^{\text{top}} + F_z^{\text{sides}} = 0$ on three nested Low & Lou Case I boxes ($M=128$):
     - $[-1.0,1.0]^2\times[0,2.0]$: $F_z^{\text{bot}}/F_0 = -0.00290$, $F_z^{\text{sides}}/F_0 = +0.00289$, residual $+7.42\times 10^{-7}$.
     - $[-0.5,0.5]^2\times[0,1.0]$: $F_z^{\text{bot}}/F_0 = -0.03280$, $F_z^{\text{sides}}/F_0 = +0.03277$, residual $+3.21\times 10^{-6}$.
     - $[-0.3,0.3]^2\times[0,0.6]$: $F_z^{\text{bot}}/F_0 = -0.10441$, $F_z^{\text{sides}}/F_0 = +0.10443$, residual $-8.05\times 10^{-6}$.
   - Demonstrated explicitly on the exact force-free field on $[-0.3,0.3]^2\times[0,0.6]$ ($\Delta_h=\Delta_z=0$) that the naive half-space formula wrongly predicts $\Delta_{\min}^{\text{HS}} = 11.511 > 0$, whereas Theorem 2.1's exact finite-box formula gives $+9.37\times 10^{-4}$ (zero to quadrature accuracy), and verified both the tight and FF-independent finite-box joint bounds on collinear ($48.0354$ vs. $48.0363$) and rotated ($55.8418 > 48.0363 > 9.2384$) non-force-free perturbations.
3. **Withdrew DeRosa et al. (2015) Rigorous Percentage Claims (`verify.py` Module 4d & `SOLUTION.md`):**
   - Confirmed by reading DeRosa et al. (2015, `arXiv:1508.05455`) in full that (i) side/top boundary stress $F_z^{\text{ext}}$ and post-extrapolation $F_z^{\text{bot}}$ are not published (and Fig. 5 shows open field lines crossing lateral/top boundaries), and (ii) Table 1 ($F_0, F_z/F_0$) is computed over the full remapped magnetogram (e.g., $564\times 418$ px at Bin 2) whereas Table 3 ($\Delta_h^{\text{rms}}, \Delta_z^{\text{rms}}$) is computed over the smaller analysis footprint $\mathcal{V}$ ($457\times 265$ px at Bin 2; area ratio $A_{\mathcal{V}}/A_{\text{full}} = 51.4\%\text{--}54.8\%$ across Bins 2–16).
   - **Old claim (withdrawn):** Theorem 2.1 gives an *"unconditional"* bound strictly explaining *$49.3\%\text{--}61.2\%$ (CFIT), $52.6\%\text{--}69.3\%$ (XTRAPOL), $52.1\%\text{--}65.4\%$ (FEMQ), $45.0\%\text{--}53.5\%$ ($55.1\%\text{--}74.5\%$ of $\Delta_h^{\text{rms}}$; Optimization), and $60.9\%\text{--}69.0\%$ (Magnetofrictional)* of Table 3 changes.
   - **New statement:** All those percentages are **withdrawn** (and the corresponding `assert d_min < ...` checks removed from `verify.py`). DeRosa et al.'s full-FOV half-space diagnostic scale ($\Delta_{\min}^{\text{HS,full}} = 195.4\text{--}210.6\text{ G}$ vs. Table 3's $225\text{--}409\text{ G}$) is presented strictly as a qualitative order-of-magnitude comparison with both caveats (unmeasured $F_z^{\text{ext}}$ and Table 1 vs. Table 3 area mismatch) explicitly stated.

---

## Verification Status

- Script: `verify.py` (Python 3 + `numpy` + `scipy` only, zero network calls).
- Clean execution from `/tmp` with `python3 -W error verify.py`: exits with status `0`, zero warnings, all assertions passing, runtime ~43–48 s (well under 90 s).
