# Summary of Revisions for PC-004847 (Superseding Issue #11789)

This document itemizes every change made in `/workspace/submission/PC-004847/SOLUTION.md` and `/workspace/submission/PC-004847/verify.py` in direct response to the three reviewer requests on issue `#11789`, together with additional mathematical and numerical audit corrections uncovered during verification.

---

## Reviewer Request 1: Ng et al. (2024) Table 1 Comparison & Gyroradius Conventions

**Reviewer request:**
> Please revise the Ng et al. Table 1 comparison: derive the density gradient in place of the hardcoded factor 3.5 (Eqs. 3-4 of that paper give $L_n = 4.667\,d_e$ at the layer, for which the two quoted rows differ by about 9% and 5%, not under 2%), report all 15 rows (with your current script theory/PIC spans 0.47 to 2.22, and 0.52 to 2.57 with the derived gradient), and narrow the 'reproduces' and 'zero fitted parameters' wording accordingly; please also give $|D/T|$ for both gyroradius conventions there (1.32 for $b_e = 0.5$, 1.81 for $b_e = 1$), as you do for Graham et al.

**Exact changes made:**
1. **Analytic derivation of $L_n(a)$ replacing hardcoded `3.5`:**
   - Removed the hardcoded `3.5` factor from `verify.py` (`[3F]`) and `SOLUTION.md` (`## Derivation` Sec. 3).
   - Derived the density gradient scale length analytically from Eqs. (3)–(4) of Ng et al. (2024, `arXiv:2411.18020`) with $\alpha = 5$, $a = 20\,d_e$, $n_\infty = 0.4$:
     $$L_n(a) = \left|\frac{n_i(a)}{n_i'(a)}\right| = \frac{a}{2\alpha}\left[1 + \frac{n_\infty(1 + \tanh\alpha)}{1 - n_\infty}\right] = 4.666546\,d_e \approx 4.667\,d_e$$
     (verified against direct numerical differentiation of Eq. 3 to $< 10^{-9}$; also noted $n_i(a) = 0.700014$, $\min_x L_n(x) = 4.3327\,d_e$ at $x = 20.55\,d_e$, and $V_d/v_{thi} = 3.696$ at $B = B_0$ or $3.520$ at $B = 1.05 B_0$).
2. **All 15 rows reported with honest scatter statistics:**
   - Added the complete 15-row comparison table (plus 3 MRX extrapolation rows at $\omega_{pe}/\Omega_{ce} = 125$) to both `SOLUTION.md` (`## Verification` Sec. 3) and `verify.py` stdout (`[3F]`).
   - Old vs. new numbers:
     - Previously quoted $m_i/m_e = 1836, \omega_{pe}/\Omega_{ce} = 4, 8$: old hardcoded `3.5` gave `0.03040, 0.03036` vs. PIC `0.030, 0.031` ($< 2.1\%$); new derived $L_n(a) = 4.6665\,d_e$ gives **`0.03269, 0.03251`** (**`+8.98%`** and **`+4.88%`**).
     - Full 15-row `Theory/PIC` span: old hardcoded `3.5` spanned `0.476` to `2.223` (previously omitted from `SOLUTION.md`); new derived $L_n(a) = 4.6665\,d_e$ spans **`0.517` to `2.566`** (`0.52` to `2.57`), median `1.400`, IQR `[1.065, 1.763]`, geometric mean `1.302`.
     - MRX extrapolation ($m_i/m_e = 1836, \omega_{pe}/\Omega_{ce} = 125$): raw $D_y/(B_0 v_{A0})$ changed from `0.02997` ($30.0\%$) to **`0.03239`** ($32.4\%$ of $0.1 B_0 v_{A0}$), and FLR-net $R_y/(B_0 v_{A0})$ changed from `0.01208` ($12.1\%$) to **`0.01294`** ($12.9\%$ of $0.1 B_0 v_{A0}$).
3. **Narrowed claims:**
   - Replaced all `"reproduces ... within 2%"` and `"zero fitted parameters"` / `"zero free parameters"` wording for Ng et al. Table 1 (and similarly tempered wording for Zhong Event 2) with an explicit statement that Winske–Liewer saturation is a phenomenological saturation prescription that captures the order-of-magnitude drag and $\sim 10\times$ mass-ratio trend across the 15-run sweep within a factor of $\sim 2.6$.
4. **Both gyroradius conventions reported for Ng et al. (2024) (and Cozzani et al. 2021):**
   - Added both gyroradius conventions at $k\rho_e = 1.0$ symmetrically with Graham et al. (2022) in `## Result`, `## Verification`, `## Comparison with known results`, and `verify.py` (`[1C]`):
     - Thermal $\rho_{e,\mathrm{th}} = \sqrt{2 T_e/m_e}/\Omega_{ce}$ ($b_e = 0.50$): $|D/T_{\mathrm{ES}}| = \mathbf{1.3201}$ ($24.25\%$ uncancelled).
     - Single-factor $\rho_{e,1} = \sqrt{T_e/m_e}/\Omega_{ce}$ ($b_e = 1.00$): $|D/T_{\mathrm{ES}}| = \mathbf{1.8063}$ (**$1.81$**, $44.64\%$ uncancelled).

---

## Reviewer Request 2: Audit Corrections, Synchronized Files, and Source Verification

**Reviewer request:**
> The pinned SOLUTION.md and verify.py appear to predate corrections that the audit in your own trajectory marks as fixed; please submit the corrected files and update the issue text to match, including removing arXiv:1702.06109 and arXiv:2211.16734 (recorded there as unopened) from a source list that says only opened sources are listed, or open them and state what they support.

**Exact changes made:**
1. **Opened, read, and audited EVERY source (including `arXiv:1702.06109` and `arXiv:2211.16734`):**
   - Directly downloaded and read in full all 14 sources listed in `## Sources` (saved in `/workspace/work/PC-004847/papers/` and summarized in `/workspace/work/PC-004847/literature.md`).
   - Specifically opened and read **`arXiv:1702.06109`** (Che 2017, *Phys. Plasmas* 24, 082115, PDF read in full) and **`arXiv:2211.16734`** (Egedal et al. 2022, *Phys. Plasmas*, LaTeX source read in full), and explicitly cited both in the body of `SOLUTION.md` stating exactly what each supports:
     - Che (2017) supports the `## Claim` scope boundary distinguishing high-frequency strong-guide-field Buneman/electron-hole streaming drag and stochastic X-point broadening from the lower-hybrid regime analyzed here.
     - Egedal et al. (2022) supports the full-mass-ratio ($m_i/m_e = 1836$) 2D laminar anti-parallel EDR off-diagonal electron pressure force-balance baseline in `## Which open part`.
   - Removed uncited padding entries (`arXiv:1604.08172`, `arXiv:1703.10246`, `arXiv:2411.02192`, `arXiv:2510.05912`) from `## Sources` so that **100% of listed sources are both opened and explicitly cited** in the text.
   - Explicitly cited prior Physics Commons submission **issue `#11789`** in `## Comparison with known results`.
2. **Full mathematical and numerical audit of `SOLUTION.md` and `verify.py` (all synchronized byte-for-byte to `verify.py` stdout):**
   - **Eqs. (5)–(6) total stress correction:** Corrected $\delta P_{eyy}, \tilde\omega, \delta V_{ey}$ in Eqs. (5)–(6) to the exact Vlasov $v_y$-moment quantities $\delta\Pi_{eyy} = m_e\int v_y^2 \delta f_e\,d^3v$, lab frequency $\omega$, and $\delta(n_e V_{ey})$, matching `verify.py` `[1B]` to $10^{-16}$.
   - **Cauchy-converged piecewise Gauss–Legendre quadrature:** Replaced the previous single global `roots_laguerre(88)` quadrature (which exhibited 4–18% error near the $\nabla B$ resonance pole at $\beta_e = 0.75$) with piecewise Gauss–Legendre Landau-contour quadrature, adding an explicit convergence assertion (`[3A-conv]`: relative error $9.72\times 10^{-9}$ at $\beta_e=0.75, T_i/T_e=1$ and $1.34\times 10^{-11}$ at $\beta_e=1.40, T_i/T_e=10, \beta_{\mathrm{tot}}=15.4$).
   - **Unclipped $T_i/T_e$ peak search (`[3B]`) and maximized-over-$k$ stability/addition boundaries (`[3C]`):** Removed the artificial upper grid clip `kr_hi = min(2.9, ...)` that truncated $T_i/T_e = 0.25$ at $k\rho_e = 3.190$ (true peak: **`3.707`**, $(D+T_{\mathrm{ES}})/D = \mathbf{94.9\%}$, $D_\perp$ boost across $T_i/T_e = 0.25 \to 10$: **`18.5\times`** vs. old `11.4x`). Maximized $\gamma(k_y)$ over $k_y$ in `[3C]`, updating $\beta_{\mathrm{tot,cr}}$ (e.g., $1.951$ at $T_i/T_e=1$ vs. old $1.871$; $16.374$ at $T_i/T_e=10$ vs. old $13.219$) and showing that the finite-$\beta$ constructive-addition window $\beta_{e,\mathrm{add}} < \beta_e < \beta_{e,\mathrm{cr}}$ persists across all $T_i/T_e \in [0.25, 10]$ (fixing the old fixed-$k$ artifact that reported `none` at $T_i/T_e = 5, 10$).
   - **Gauge-consistent $A_y = 0$ electromagnetic $3\times 3$ solver (`[3D]`, `[3E]`):** Replaced the Coulomb-gauge `Py_noB` formulation (which omitted the $\nabla B$ drift $v_B(u)$ from $P_y$, violating Ampère's law by $O(\kappa_n v_B)$ at $k_z \neq 0$ and creating spurious high-$\beta$ local Harris growth with a $33\%$ mismatch between $T_{\mathrm{EM},y}$ and $-\langle\delta\mathbf{J}_i\times\delta\mathbf{B}\rangle_y$) with the gauge-consistent $A_y = 0$ formulation (Poisson + $x$-Ampère + $z$-Ampère). This confirms local high-$\beta$ Harris-slab oblique stabilization while revealing the genuinely growing, right-hand elliptically polarized ($\mathrm{ellip} = +0.57\text{ to }+0.88$) oblique EM-LHF/MTSI branch in the symmetric EDR center ($\nabla n_e = 0$, cross-field jet $V_d/v_{ti} = 2.5\text{--}4.0$), where Corollary 2a holds to $< 10^{-5}$ and $T_{\mathrm{EM},y}/R_y = 60\text{--}91\%$ (up to $91.4\%$ at magnetotail $T_i/T_e = 5$).
   - **Coupled-ion verification of Theorem 2 (`[2A]`):** Added a coupled-ion ($\delta n_i \neq 0, \delta\mathbf{J}_i \neq 0$) spectral verification of Eqs. (18) and (20) alongside the uncoupled growing and quasi-stationary cases (all residuals $< 10^{-14}$).
   - **Midpoint parameter provenance & convention sensitivity for Graham et al. (2022) (`[4D]`):** Documented how the Dec 6, 2015 midpoint values relate to Graham et al. (2022) Methods and verified both $b_e = 0.08$ ($L_n^{\mathrm{eq}} = 30.23\ \mathrm{km}$, $D_\perp = 1.622\times 10^9\ \mathrm{m^2/s}$) and $b_e = 0.16$ ($29.81\ \mathrm{km}$, $1.599\times 10^9\ \mathrm{m^2/s}$).

---

## Reviewer Request 3: TREX and Kinked-Sheet Parametric Illustrations & Density-Weighted Eq. (24)

**Reviewer request:**
> Please present the TREX and kinked-sheet numbers as illustrations rather than quantitative explanations: the 1.5 to 3 $d_e$ range follows from the chosen $k_M\xi_0 = \sqrt{3}$, no Le et al. Run A data are compared, and the 52 to 64% apparent viscosity of Eq. (24) assumes uniform density, which should be stated (with a pure $\mathrm{sech}^2$ density the 52% value falls to about 35%).

**Exact changes made:**
1. **Explicitly reframed as parametric illustrations:**
   - Removed all `"reproducing TREX's measured spread"` and `"quantitatively explaining Le et al. 2018 Run A and Greess et al. 2021"` claims across `## Result`, `## Derivation`, `## Verification`, and `## Comparison with known results`.
   - Stated explicitly that `[1.50, 3.00] d_e` in Eq. (22) follows directly from choosing $\delta_{\mathrm{loc}} = 1.5\,d_e$ and $k_M \xi_0 = \sqrt{3}$, and added a sensitivity table in `verify.py` (`[4C]`) and `SOLUTION.md` across $k_M \xi_0 \in \{0.5, 1.0, \sqrt{3}, 2.0\}$ (upper bound $1.68\text{--}3.35\,d_e$).
   - Stated explicitly that **no quantitative profile data from Le et al. (2018) Run A or Greess et al. (2021) are fitted or directly compared**, and that Eq. (24) serves as an analytic illustration of the straight-line vs. contour averaging mechanism.
2. **Stated uniform-density assumption and derived/computed density-weighted Eq. (24):**
   - Generalized Eq. (24) to arbitrary even density profiles $n_e(s) = n_{\mathrm{bg}} + n_H\,\mathrm{sech}^2(s/\delta_{\mathrm{loc}})$, proving $T_{\mathrm{EM},M}^{\mathrm{kink}}(0) = E_R \langle n_e(\xi)\tanh^2(\xi/\delta_{\mathrm{loc}})\rangle_M / \langle n_e(\xi)\rangle_M$ and $T_{\mathrm{EM},M}^{\mathrm{kink}}(0) + \langle n_e E'_{\mathrm{lam}}\rangle_M(0)/\langle n_e\rangle_M(0) \equiv E_R$ identically (verified to $< 10^{-15}$ in `verify.py` `[4B]`).
   - Tabulated old uniform-density values alongside pure Harris $\mathrm{sech}^2$ density ($n_{\mathrm{bg}} = 0$) and intermediate backgrounds ($n_{\mathrm{bg}}/n_H = 0.2, 0.5, 1.0$):
     - At $\xi_0/\delta_{\mathrm{loc}} = 1.5$: uniform density gives **`51.9%`** (`0.5186`), while pure Harris $\mathrm{sech}^2$ density drops to **`35.3%`** (`0.3528`), with $n_{\mathrm{bg}}/n_H = 0.2, 0.5, 1.0$ giving `40.2%`, `43.7%`, `46.5%`.
     - At $\xi_0/\delta_{\mathrm{loc}} = 2.0$: uniform density gives **`64.4%`** (`0.6437`), while pure Harris $\mathrm{sech}^2$ density peaks at **`37.2%`** (`0.3723`), with $n_{\mathrm{bg}}/n_H = 0.2, 0.5, 1.0$ giving `47.0%`, `53.1%`, `57.2%`.
     - Proved and numerically verified Eq. (25): for pure $\mathrm{sech}^2$ density, $T_{\mathrm{EM},M}^{\mathrm{kink}}(0)/E_R$ approaches the exact asymptotic limit **$1/3$ ($33.3\%$)** as $\xi_0/\delta_{\mathrm{loc}} \to \infty$ (`0.333400` at $a = 50$).
