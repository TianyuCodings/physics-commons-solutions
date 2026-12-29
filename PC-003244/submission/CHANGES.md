# Revision Summary for PC-3244 (Issue #11433)

This revision directly addresses all three reviewer requests from Issue #11433 Comment #2 (2026-12-28) as well as the self-critique items noted in the issue body.

---

## Response to Reviewer Request 1 (Equilibrated MD Validation, Code, and Run Lengths)

**Reviewer critique:** Previous embedded MD data had missing (`NaN`) low-$T$ $\tau_\alpha$, non-monotonic `KA_WCA` $\tau_\alpha$ ($11.2 \to 6.7$ on cooling), `KA_LJ(T=0.44)` only $1.2\times$ slower than `KA_WCA(T=0.42)` (vs. $\sim 10^2\times$ near $T=0.435$ in Coslovich 2013), relied on the Yvon force identity (which does not test structural equilibration), and omitted MD simulation code and run lengths.

**Actions taken:**
1. **Redid all MD simulations from scratch** with larger systems ($N=500$ for BW and KA; $N=512$ for SW), zero-center-of-mass CSVR thermostatting, stepwise cooling from a hot melt, and explicit structural equilibration verification at every retained state point (replacing the Yvon force identity, which we explicitly note does not test structural equilibration):
   - Zero missing (`NaN`) $\tau_\alpha$ and strictly monotonic $\tau_\alpha(T)$ on cooling across all 7 simulated liquids (`BW_0.64`, `BW_0.72`, `BW_0.80`, `KA_LJ`, `KA_WCA`, `SW_18.75`, `SW_23.15`).
   - Explicit structural equilibration criteria enforced in `verify.py`: $t_{\text{eq}}/\tau_\alpha \ge 9.9$ ($\ge 10.0$ at all points except `BW_0.80 T=0.00245` at $9.94$; $23.0\text{–}43.8$ in SW), $t_{\text{prod}}/\tau_\alpha \ge 17.8$ ($56.7\text{–}175.4$ in SW), first-half vs. second-half aging check ($\tau_{\text{H1}}$ vs. $\tau_{\text{H2}}$), $|F_s(k^*, t_{\text{end}})| \le 0.007$, diffusive $\text{MSD} \ge 2.25\sigma^2$, and 3D Bragg amorphousness check $S_{\max}^{(3\text{D})}$ ($\le 3.05$ in all SW runs, down from $7.85$ in the old $N=128$ runs). The single non-equilibrated point (`KA_WCA` $T=0.30$, $t_{\text{eq}}/\tau_\alpha = 3.8$) is explicitly excluded.
2. **Reproduced Coslovich (2013) / Berthier–Tarjus (2009) KA-LJ vs. KA-WCA separation and revised conclusions honestly:**
   - Matched-$T$ $\tau_{\text{LJ}}/\tau_{\text{WCA}}$ now grows cleanly from $1.08\times$ ($T=1.50$) to $18.2\times$ ($T=0.50$), $34.3\times$ ($T=0.48$), and **$47.8\times$ ($+1.68$ decades) at $T=0.47$** ($\tau_{\text{LJ}}=454.07$ vs. $\tau_{\text{WCA}}=9.49$).
   - We now report transparently that while pair-only direct-$\mathbf{S}(k)$ ECNLE gets the right sign at all matched $T$ and strong within-liquid correlation ($r=0.979$ LJ, $0.969$ WCA), it captures only $+0.36$ of the $+1.68$-decade slowdown at $T=0.47$ and strongly underpredicts the low-$T$ steepness (reversing the old unequilibrated slope ordering: pred $1.50$ vs. MD $7.75$ for LJ; pred $1.63$ vs. MD $4.89$ for WCA).
3. **Included complete runnable MD code and full run-length tables:** Both production scripts (`md_bw_ka_prod.py` and `md_sw_prod.py`) are included directly in `/workspace/submission/PC-003244/`, and full run-length/equilibration tables ($N$, $\Delta t$, $n_{\text{eq}}$, $n_{\text{prod}}$, $n_{\text{rep}}$, $t_{\text{eq}}/\tau_\alpha$, $\tau_{\text{H1}}, \tau_{\text{H2}}$, $S_{\max}^{(3\text{D})}$) are reported in `SOLUTION.md` and verified in `verify.py`.
4. **Stillinger–Weber cross-replica verification:** Redone at $N=512$ using **two completely independent trajectories A and B** per state point (`SW_18.75` $T=0.080\text{–}0.033$; `SW_23.15` $T=0.080\text{–}0.066$ strictly above crystallization), verifying strictly amorphous equilibrium liquids ($S_{\max}^{(3\text{D})} \le 3.05$, $|\tau_{\text{H2}}/\tau_{\text{H1}}-1| < 4\%$, $t_{\text{eq}}/\tau_\alpha \ge 23.0$) in which pair-only NLE still fails ($\beta F_B^{(2)}=0$) while unbiased $\hat{c}_A^{(3)}\hat{c}_B^{(3)}$ ($r_{AB} = 0.929\text{–}0.981$) restores localization monotonically on cooling, while explicitly reporting $q_{\max}$-cutoff sensitivity.

---

## Response to Reviewer Request 2 (Explicit Triplet Formula & Exact Sum Rule)

**Reviewer critique:** `SOLUTION.md` omitted its $c^{(3)}$ formula and falsely called $(c'_q c'_p + c'_q c'_k + c'_p c'_k)/(3 c'_0)$ "exact-sum-rule," even though at $\phi=0.58$ it gives only $0.78$ of the exact value at $q=4$ and $\approx 0.67$ for $q \in [7,14]$.

**Actions taken:**
1. **Stated every triplet formula explicitly in `SOLUTION.md` (Derivation Sec. 3.2):**
   - Explicitly wrote out `prev_ansatz` $= (c'_q c'_p + c'_q c'_k + c'_p c'_k)/(3c'_0)$, stopped calling it "exact-sum-rule" or "Denton–Ashcroft," and proved analytically that $c^{(3)}_{\text{prev}}(q,0) = c'(q)\big[\frac{2}{3} + \frac{1}{3}c'(q)/c'(0)\big]$, reproducing the reviewer's exact ratios ($0.7769$ at $q=4$; $0.6685, 0.6697, 0.6663$ at $q=7, 10, 14$).
   - Replaced/augmented it with **four genuine exact-sum-rule FMT closures** following Pihlajamaa, van de Pol, & Janssen (`arXiv:2508.14642`, 2025): **Rosenfeld (`RF`)**, **Tarazona tensorial (`T`)**, **White Bear II (`WBII`)**, and **Tensorial WBII (`WBIIt`)**, all written out explicitly and verified in `verify.py` Suite 3C to satisfy $c^{(3)}(q,0) = \partial c^{(2)}(q)/\partial\rho$ across $q \in [0, 20]$ to $\le 4.61 \times 10^{-10}$ AND certified against 3D Richardson functional finite-differencing of $\Phi(\{n_\alpha\})$ to $\le 4.25 \times 10^{-8}$.
2. **Identified the singular hard-sphere UV threshold & documented full closure dependence:**
   - Proved that exact-sum-rule hard-sphere FMT yields $c^{(3)} \sim O(Q^{-3})$ and $\beta F_{\text{dyn}}^{(3)}(r) \sim -C_3(\phi)\ln(d/r)$ as $r \to 0$, with UV collapse threshold $C_3(\phi_{\text{UV}}) = 3$ at $\phi_{\text{UV}} = 0.5404$ (`RF`), $0.5230$ (`T`), $0.5823$ (`WBII`), $0.5645$ (`WBIIt`).
   - Reported UV-converged ($q_{\max} \to \infty$) barrier comparisons at $\phi = 0.50$ (strictly below $\phi_{\text{UV}}$ for all closures) and UV-converged pair-plus-triplet fragility $m_P^{(2+3)}(\Delta=16)$ across all 7 closures, explicitly emphasizing that barriers and $\phi_g$ depend strongly on both the $c^{(3)}$ closure and the uncontrolled disconnected-norm / Gaussian-propagator approximations of Result 3.

---

## Response to Reviewer Request 3 (Headline Scope, Pair-Only vs. Pair+Triplet $m$, and Result 2 Framing)

**Reviewer critique:** No fragility $m$ was computed from the triplet term (quoted $m$ values were pair-only), so remove claims that a pair-plus-triplet theory is validated across four liquid families; describe Theorem 2 as a numerical result for a chosen $r_{\text{cage}}$ under $d\ln S_0/d\ln T \ge 1$ (which can fail for $\text{SiO}_2$) rather than a rigorous proof.

**Actions taken:**
1. **Removed all claims of "pair-plus-triplet validation across four liquid families"** and separated pair-only vs. pair-plus-triplet results explicitly throughout `Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison`:
   - **Pair-plus-triplet fragility $m_P^{(2+3)}(\Delta=16)$ is now genuinely computed for 3D hard spheres** across `prev_ansatz`, `RF`, `T`, `WBII`, `WBIIt` (showing both strong closure sensitivity and over-stabilization to $\phi_g = 0.496\text{–}0.541$).
   - **IPL soft spheres, Berthier–Witten harmonic spheres (HNC & MD), and KA-LJ/WCA (MD)** are explicitly labeled **pair-only ($c^{(3)} = 0$)** throughout.
   - **Stillinger–Weber** is explicitly labeled as an equilibrated MD **barrier-localization test** (no fragility $m$ at $\Delta = 16$ computed).
2. **Reframed Theorem 2 as Result 2 (Conditional Numerical Sensitivity Bound):** Explicitly framed as a UV-converged ($k_{\max}=800$) numerical sensitivity result $m_{S_0}$ for chosen $r_{\text{cage}} \in \{1.3, 1.5\}$ conditional on the explicit thermodynamic hypothesis $d\ln S_0/d\ln T \ge 1$, explicitly noting in `Result`, `Derivation`, and `Comparison` that this hypothesis **can fail** for anomalous liquids like $\text{SiO}_2$ where $dK_T/dT > 0$ (Bucaro & Dardy 1974; Polian, Vo-Thanh, & Richet 2002).
3. **Additional literature credit & precision fixes:** Replaced unverified GMCT exponents ($2.80, 3.20, 3.60$) with exact Luo & Janssen (2020) Table I values; credited Casalini & Roland (2004) for the IPL $m_P/m_V$ relation and Dell & Schweizer (2015) for pair-level attractive-liquid NLE/ECNLE sensitivity; documented all uncontrolled closures in Result 3.

---

## Summary Table of Old vs. New Numbers

| Quantity | Previous Submission | Revised Submission | Reason for Change |
| :--- | :---: | :---: | :--- |
| GMCT $m(\Delta=16)$ (`N=4/5`) | $> 4.35\times 10^4$ ($\gamma=3.60$, unverified) | $\ge 1.642\times 10^5$ (`MF-5[4^1 1^1]`, $\gamma=3.15$) | Exact Luo & Janssen (2020) Table I exponents |
| Result 2 $m_{S_0}$ ($\Delta=16, r_{\text{cage}}=1.3/1.5, a_c=1$) | $49.14$ / $50.85$ ($k_{\max}=150$) | $47.44$ / $48.74$ ($k_{\max}=800$) | UV convergence ($k_{\max} \gg 1/r_L$); reframed conditional on $d\ln S_0/d\ln T \ge 1$ |
| Result 2 $m_{S_0}$ ($\Delta=14, r_{\text{cage}}=1.3/1.5, a_c=1$) | $43.89$ / $45.38$ ($k_{\max}=150$) | $42.00$ / $43.18$ ($k_{\max}=800$) | UV convergence ($k_{\max}=800$) |
| Result 2 $m_{S_0}$ ($\Delta=16, a_c=0$) | $17.23$ | $17.73$ | UV convergence ($k_{\max}=800$) |
| PY HS isobaric limit $m_P(\Delta=16, r_{\text{cage}}=1.3)$ | $56.94$ | $55.02$ | UV convergence ($k_{\max}=800$) |
| HS $c^{(3)}(q,0)/c'(q)$ at $q=4, 7, 14$ ($\phi=0.58$) | $0.78, 0.67, 0.67$ (mislabeled "exact-sum-rule") | $1.000000000$ ($\le 4.6\times 10^{-10}$ err) for `RF`/`T`/`WBII`/`WBIIt` | Replaced with exact-sum-rule FMT closures; audited `prev_ansatz` explicitly |
| HS pair+triplet $m_P^{(2+3)}(\Delta=16, r_{\text{cage}}=1.3)$ | Not computed | `90.40` (`RF`), `126.51` (`T`), `72.80` (`WBII`), `109.88` (`WBIIt`), `52.44` (`prev`) | Newly computed UV-converged pair+triplet hard-sphere fragility |
| HS pair+triplet $\phi_g(\Delta=16, r_{\text{cage}}=1.3)$ | Not computed | `0.50010` (`RF`), `0.49578` (`T`), `0.54139` (`WBII`), `0.53527` (`WBIIt`) | Shows over-stabilization and strong closure sensitivity |
| BW MD `r(pred, tau)` ($\phi=0.64, 0.72, 0.80$) | $0.9966, 0.9093, 0.9879$ (missing NaNs, $N=160$) | $0.9914, 0.9965, 0.9921$ (0 NaNs, $N=500, t_{\text{eq}}\ge 9.9\tau$) | Redone equilibrated CSVR MD (`md_bw_ka_prod.py`) |
| BW MD isochronic slope $m_{2.5}$ (MD / pred) | Low-$T$ $1/D$ only ($1.21\to 3.63$ / $2.97\to 4.20$) | $1.59\to 3.10\to 4.44$ / $1.37\to 2.20\to 2.81$ | Equilibrated $\tau_\alpha$ at matched $\log_{10}\tau=2.5$ |
| KA matched-$T$ $\tau_{\text{LJ}}/\tau_{\text{WCA}}$ | $1.24\times$ ($T=0.44$ vs $0.42$, unequilibrated) | **$47.8\times$** at matched $T=0.47$ ($454.1$ vs $9.49$) | Redone equilibrated $N=500$ CSVR MD; approaches Coslovich (2013) |
| KA low-$T$ slope (MD / pair-only pred) | LJ $3.35/2.92$ vs WCA $1.84/2.27$ (unequilibrated) | LJ $7.75/1.50$ vs WCA $4.89/1.63$ (equilibrated) | Exposes pair-only underprediction of attractive-liquid steepness |
| SW amorphous check & equilibration | $N=128$, $S_{\max}^{(3\text{D})} = 7.85$, flat $\tau$, $r_{AB}=-0.22$ at high $T$ | $N=512$, $S_{\max}^{(3\text{D})} \le 3.05$, $t_{\text{eq}}\ge 23\tau$, $r_{AB}=0.93\text{–}0.98$ | Redone equilibrated 2-replica CSVR MD (`md_sw_prod.py`) |
| SW pair+triplet $\beta F_B^{(2+3)}$ ($q,p \le 10.0$) | $\lambda=23.15$: $4.31$; $\lambda=18.75$: $0.28$ | $\lambda=18.75$: $0.20\to 3.21$; $\lambda=23.15$: $0.19\to 1.48$ ($\beta F_B^{(2)}=0$) | Verified monotonic triplet rescue in equilibrated amorphous SW |
