# Summary of Revisions for PC-007196 (Issue #13038)

This revision addresses every point requested by the reviewers on Physics Commons Issue #13038 (<https://github.com/OpenRSI-Foundation/physics-commons/issues/13038>), plus minor technical tightenings verified directly against the downloaded arXiv sources and `verify.py`.

---

## Response to Reviewer Request 1

> **Reviewer Request 1:** *"Please revise Theorem 4 and point 3 of 'Which open part' in SOLUTION.md: with delta>1 or at T=Tc, chi_pi - chi_sigma does not vanish, so these are not regimes with SU(2)_A restored at the level of susceptibilities (arXiv:2404.03546 requires finite chi_pi). Either state the result as applying outside the chirally restored side and not as settling the question there, or show that full restoration holds."*

### Changes Made
1. **Explicit algebraic proof that $\Delta(m) \to \infty$, $\delta > 1$, and $T = T_c^0$ lie outside susceptibility-level $\mathrm{SU}(2)_A$ restoration:**
   - Added **Step 4.1** in `## Derivation` (and corresponding statements in `## Result` Theorem 4) proving two facts:
     - Unconditionally from $0 \le m^2 f^2 \le f$ (and Theorem 3's pointwise $|C_\delta(x)| \le C_\pi(x)$), $0 \le \Delta(m) \le \frac{1}{2}\chi_\pi(m)$, so $\Delta(m) \to \infty$ forces $\chi_\pi(m) \to \infty$.
     - Whenever $\Sigma(m) \sim c\,m^{1/\delta}$ with $\delta > 1$ (including the 3D $\mathrm{O}(4)$ chiral critical point $T = T_c^0$ with $\delta \approx 4.789$ and Azcoiti's nonanalytic $\delta > 1$ scenario `arXiv:2101.06439`, `arXiv:2304.14725`), $\chi_\pi(m) = \Sigma/m \sim c\,m^{-(1-1/\delta)} \to +\infty$ and $\chi_\sigma(m) = \partial_m \Sigma \sim (c/\delta) m^{-(1-1/\delta)} \to +\infty$, yielding Eq. (4.1):
       $$\chi_\pi(m) - \chi_\sigma(m) \sim c\left(1 - \frac{1}{\delta}\right) m^{-(1-1/\delta)} \to +\infty \neq 0.$$
   - Cited `arXiv:2404.03546` and `arXiv:2510.24381` Sec. III.B, which establish that $\mathrm{SU}(2)_A$ restoration at the level of susceptibilities requires finite $\chi_\pi(0)$ and $\chi_\pi - \chi_\sigma \to 0$ (and explicitly exclude continuous critical points $T = T_c^0$).
2. **Revised Theorem 4 (`## Result` and `## Derivation`):**
   - Retitled Theorem 4 to *Spatial Delocalization & Mobility-Edge Collapse in Diverging-$\Delta$ Regimes Outside the Susceptibility-Level Restored Phase*.
   - Removed all wording describing $\delta > 1$ or $T = T_c^0$ as a "chirally restored regime" at the susceptibility level.
   - Explicitly stated that **Theorem 4 applies strictly outside the susceptibility-level $\mathrm{SU}(2)_A$-restored side $T > T_c^0$ and does not settle the localization or mobility-edge question on the chirally restored side $T > T_c^0$** (where $\chi_\pi(0) < \infty$ and $\Delta(0) < \infty$, so $D_\sigma/\Delta$ remains $O(1)$).
3. **Revised Point 3 of `## Which open part`, Theorem 1 regime labels, and `## Comparison with known results`:**
   - Rewrote Point 3 of `## Which open part` to separate cleanly: (a) Theorem 3, which holds on the susceptibility-level chirally restored side $T > T_c^0$ and yields rigorous spatial-correlator bounds / lattice diagnostics without resolving whether modes delocalize there; and (b) Theorem 4, which applies **outside** the susceptibility-level restored side (at $T = T_c^0$ or in $\delta > 1$ diverging-susceptibility regimes) and **does not settle PC-007196 on the chirally restored side $T > T_c^0$**.
   - Updated Theorem 1 (`## Result`, Step 1.3, `## Which open part` Point 1) and `## Comparison with known results` Point 3 for complete terminological consistency across the entire document.
4. **Added numerical verification in `verify.py` (Test 4A & Test 3A):**
   - Added **Test 4A** directly contrasting $\chi_\pi(m) - \chi_\sigma(m)$ for $\delta = 1$ ($\Sigma = m + 0.5 m^3$: $-10^{-2}, -10^{-4}, -10^{-6}, -10^{-8} \to 0$) against $\delta = 2, 3, 4.789$ ($\Sigma = m^{1/\delta}$: diverging to `50.00`, `309.4`, and `1156` at $m = 10^{-4}$, with $\Delta \ge 12.50, 77.36, 289.0$), confirming quantitatively that $\delta > 1$ and $T = T_c^0$ lie outside susceptibility-level $\mathrm{SU}(2)_A$ restoration.
   - Added an explicit check of $\Delta_{\mathrm{pos}} \le \frac{1}{2}\chi_\pi$ on the 4D Neuberger overlap lattice in **Test 3A** (`0.503220 <= 0.792249`).

---

## Response to Reviewer Request 2

> **Reviewer Request 2:** *"Please revise Theorem 2 and the comparison section: arXiv:2510.24392 Sec. IV.B states the mass-independent bound (Eq. 82) as an assumption, so describe your ensemble as showing that this assumption can fail rather than as refuting a no-go theorem. In Step 2.2, please also either show that splittings drawn independently of the actual lump positions can arise from a local Ginsparg-Wilson Dirac operator or call the ensemble a statistical toy model."*

### Changes Made
1. **Accurate characterization of `arXiv:2510.24392` Sec. IV.B, Eq. (82) (and Sec. IV.C):**
   - Verified directly from the LaTeX source of `arXiv:2510.24392` (Sec. IV.B, `eq:ltpf2_gen`, Eq. (82)) that $|\rho_c^{(2)}(\lambda,\lambda'; m)| \le \bar C\,\rho(\lambda; m)\rho(\lambda'; m)$ with a mass-independent $\bar C$ is explicitly stated as an **assumption** (*"one can reasonably assume that [Eq. (82)]"*), from which Eq. (83) deduces $\Delta' = \Delta = 0$ if $\lambda_c \not\to 0$ (and likewise in Sec. IV.C for $\bar\lambda_c \equiv 0$).
   - Removed every instance of "no-go theorem", "refuting a no-go theorem", "analytical overclaim", and "invalidates" across the title, `## Result` (Theorem 2), `## Which open part` (Point 2), `## Derivation` (Step 2.1–2.2), `## Verification`, `## Comparison with known results` (Points 1–2), and `verify.py`.
   - Reframed Theorem 2 throughout as proving the sharp $O(m^{-2})$ lower bound (Part A) and constructing a two-tier **statistical toy model** demonstrating concretely **how the mass-independent bound assumption of `arXiv:2510.24392` Sec. IV.B, Eq. (82) (and Sec. IV.C) can fail** for exponentially localized, Poisson modes without violating any susceptibility-level $\mathrm{SU}(2)_A$ constraint.
2. **Explicit classification of Step 2.2 as a statistical toy model:**
   - Explicitly labeled the Step 2.2 ensemble a **statistical toy model** across `## Result` (Theorem 2 Part B), `## Which open part` (Point 2), `## Derivation` (Step 2.2), `## Verification` (Test 2), `## Comparison with known results` (Point 2), and `verify.py`.
   - Added an explicit *Scope of the construction (statistical toy model vs. local GW Dirac operator)* paragraph in Step 2.2 explaining clearly that because the pair splittings $u_\alpha, v_\beta$ are drawn independently of the actual spatial lump positions and modulated by the global 3D density $\nu_{3D} = N/V_3$, global tier cutoff $r(N) = \lfloor N^{2/3}\rfloor$, and box scale $\epsilon_V = A e^{-\pi T L}$, the ensemble is a **statistical toy model rather than a realization of a local lattice Ginsparg–Wilson Dirac operator** (whose tunneling overlaps depend on local gauge-field matrix elements and inter-lump separations $|x_i - \bar x_j|$). Stated clearly that whether locality of the 4D thermal QCD GW Dirac operator enforces Eq. (82) or permits $O(m^{-2})$ topological-counting correlations remains an open dynamical question.
   - Clarified transparently in Step 2.2 item 4 that on the smooth open quadrant $(0, \lambda_c)^2$, the $f$-weighted integrated Tier-1 ratio alone already gives $\overline{C}_*^{\mathrm{tier1}} = |I_{11}^{(2)}[f,f]|/(I_1^{(1)}[f])^2 = (\chi_0 m^2)^{-1} + o(m^{-2}) = O(m^{-2}) \to \infty$ (forcing the pointwise supremum $C_*^{\mathrm{tier1}} \ge \overline{C}_*^{\mathrm{tier1}} = O(m^{-2})$ and in fact growing as $O(m^{-10/3})$ at the bump midpoint due to $\partial_{\ln\nu}\ln\Lambda_{\mathrm{loc}} = O(m^{-2/3})$, violating Eq. (82) on the ordinary $C^\infty$ part of the two-point function), while Tier 2 concentrates its macroscopic variance $+\frac{1}{4}(1 - 2/\pi)\chi_0 m^2$ onto the box-scale window $x, x' \lesssim \epsilon_V = A e^{-\pi T L}$ (forming a positive covariance atom at $(0,0)$ in the infinite-volume limit while leaving the 1-point spectral density $r(x; m)$ completely smooth and free of $\delta(x)$).
3. **Additional quantitative checks in `verify.py` (Test 2C-ii):**
   - Added $m = 0.25$ ($V_4 = 102400$) alongside $m = 0.20, 0.15$ and explicitly printed the bare $f$-weighted integrated normalized correlator lower bounds $\overline{C}_*^{\mathrm{tot}} = 20.49 \to 32.02 \to 56.99$ and $\overline{C}_*^{\mathrm{tier1}} = 38.60 \to 60.31 \to 109.91$ growing as $O(m^{-2})$ as $m$ decreases, directly illustrating the failure of any mass-independent constant $\bar C$ in Eq. (82).

---

## Additional Technical & Verification Improvements

1. **Dimensional consistency of the thermal exponent in Step 2.2 (Theorem 2):**
   - Replaced the earlier lattice-unit shorthand $T\nu^{-1/3}$ / $T V_4^{1/3}$ with the strictly dimensionless 3D-separation exponent $\pi T \nu_{3D}^{-1/3} = \pi T^{4/3}\nu^{-1/3}$ ($\nu_{3D} = N/V_3 = \nu/T$) and $\pi T L = \pi T^{4/3} V_4^{1/3}$, correcting the thermal power in Eq. (2.3) to $\chi_0 A^2 < \frac{8\pi^3 e^2}{27\sqrt{c_4}} T^4$ (achieved at $\nu_{\min} = \frac{8\pi^3}{27} T^4$, i.e., $\nu_{3D,\min} = \frac{8\pi^3}{27} T^3$) and verifying $T^4$ scaling numerically at $T = 1.0$ (`67.883590`) and $T = 1.5$ (`343.660677`) in `verify.py` Test 2A.
2. **Tightened Step 1.3 hard-window variance bound, Step 2.2 Hoeffding bound, Epanechnikov factor, and Giordano section/equation citations:**
   - Made explicit the 2D integration-by-parts bound $|I_{<\Lambda_1}^{(2)}[g_1, g_1]| \le 4\mathcal{M}_1(m)(\Lambda_1^4/m^4) = o(m^2)$ under bounded sub-window peak number variance $\mathcal{M}_1(m) = \sup_{0\le x,x'\le\Lambda_1}|\mathcal{N}^{(2)}(x, x'; m)| = O(m^2)$ so the variance transfer from $N_f$ to the hard-window count $N(\Lambda_1)$ is completely rigorous.
   - Corrected the intermediate Epanechnikov constant in Step 3.2 item 3 from $\frac{15}{7\pi r_0^3}$ to $\frac{15}{14\pi r_0^3}$ (matching $c_3 = \frac{15}{14\pi}(3/7)^{3/2} = \frac{45\sqrt{3}}{98\sqrt{7}\,\pi}$), tightened the Hoeffding exponent in Eq. (2.2) to $2 r(N)^2/N$ (with explicit $(1+\delta J_2)^{k_2}$ derivative bound), disclosed the Tier-2 $(0,0)$ covariance atom upfront in `## Result` and `## Comparison`, tightened Step 4.2's `limsup` derivation, and corrected section/equation references against the downloaded `.tex` sources (`arXiv:2404.03546` Supplemental Material Sec. IV.B, `arXiv:2510.24392` Eq. (59), and `arXiv:2510.24381` Sec. IV.A).
3. **Full source and GitHub verification:**
   - Directly downloaded and opened all 19 cited arXiv entries (20 papers including both Kovács references) from `https://arxiv.org/src/<id>`, verified every DOI/journal citation (adding `10.1103/PhysRevD.109.014501` to `2310.03621`) and quoted numerical value (`1.799(85)`, `28.15`, `3.03(31)`, `2.03(16)`, `150–160 MeV`), and updated `## Comparison with known results` to reference Issue #13038 accurately.
   - Executed `verify.py` standalone from `/tmp`: runtime `~10 s`, exit code `0`, all assertions passing.
