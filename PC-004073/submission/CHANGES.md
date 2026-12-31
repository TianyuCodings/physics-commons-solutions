# Summary of Revisions for PC-004073 (Issue #14948)

This revision addresses all three numbered reviewer requests on GitHub Issue `#14948`, narrows claims where proofs or numerical consensus are incomplete, resolves a numerical FFT-aliasing artifact in Sec. D while openly documenting the remaining quantitative discrepancy of the Bold T-matrix model, updates `verify.py` to reproduce every number in `SOLUTION.md` and `CHANGES.md`, and aligns `## Sources` strictly with directly opened and verified references.

---

## Reviewer Request 1: Cite Costin & Dunne (`arXiv:2108.01145`, Eq. 21) and withdraw the two-slit map from claimed new results

- **Reviewer request:** Cite Costin and Dunne, `arXiv:2108.01145`, Eq. (21), for the two-slit map of Sec. E.2 (it is the same map with $\alpha = \theta/\pi$), and withdraw it from the new results in Result item 5, `## Claim`, and `## Which open part`.
- **Direct verification of the source:** Opened `arXiv:2108.01145` (O. Costin and G. V. Dunne, *Eur. Phys. J. Spec. Top.* **230**, 2679–2690 (2021), DOI `10.1140/epjs/s11734-021-00267-x`, Sec. 3.2.3, Eq. (21)):
  $$p = c(\theta)\frac{w}{(1+w)^2}\left(\frac{1+w}{1-w}\right)^{2\theta/\pi}, \qquad c(\theta) = 4\left(\frac{\theta}{\pi}\right)^{\theta/\pi}\left(1-\frac{\theta}{\pi}\right)^{1-\theta/\pi}.$$
  Setting $\alpha = \theta/\pi$ and $z(w) = R_*\,p(w)$ yields identically $z(w) = R_*\,\frac{4\alpha^\alpha(1-\alpha)^{1-\alpha}\,w}{(1-w)^{2\alpha}(1+w)^{2(1-\alpha)}}$ (verified numerically to $9.49\times 10^{-16}$ in `verify.py` Check 6).
- **Changes made:**
  - **`SOLUTION.md` — `## Result` item 5:** Retitled from *"Two-slit conformal mapping theorem & unpolarized + polarized resummation..."* to *"Single-slit conformal divergence ceiling and application of Costin & Dunne's (`arXiv:2108.01145`, Eq. 21) two-slit conformal map toward quantum degeneracy"*. Removed *"We derive the exact closed-form two-slit Riemann map..."* and *"our two-slit conformal map"*; explicitly attributes the map to Costin & Dunne (2021, `arXiv:2108.01145`, Eq. 21) and limits the claimed contribution to the conditional single-slit divergence ceiling ($z_{\max}^{(1)} = 3.212$ at $1.20 e^{\pm i 130^\circ}$) and the direct fugacity-plane application to the 3D unitary Fermi gas.
  - **`SOLUTION.md` — `## Claim`:** Withdrew *"the two-slit conformal Riemann map"* from the list of proved theorems / new results and added an explicit parenthetical attribution stating that Sec. E.2's map is Eq. (21) of Costin & Dunne (2021) with $\alpha = \theta/\pi$.
  - **`SOLUTION.md` — `## Which open part`:** Removed *"exact two-slit conformal resummation theorem"* from *"Solved rigorously"*; listed the direct fugacity-plane application of Costin & Dunne's Eq. (21) map under benchmarked applications.
  - **`SOLUTION.md` — Sec. E.2:** Retitled to *"Application of Costin & Dunne's (`arXiv:2108.01145`, Eq. 21) two-slit conformal map onto the unit disk"*, wrote out Eq. (21) verbatim, and displayed the algebraic equivalence with $\alpha = \theta_*/\pi$.
  - **`SOLUTION.md` — `## Sources` & `## Comparison with known results`:** Added Costin & Dunne (2021, `arXiv:2108.01145`) as Source #2 and added a dedicated comparison bullet explicitly withdrawing the map as a new result.
  - **`verify.py` — Check 6:** Added an explicit algebraic-equivalence assertion between `costin_dunne_eq21(w, theta)` and `zeta_of_w(w, theta/pi)` (verified to $<10^{-14}$).

---

## Reviewer Request 2: Remove (or prove) the claim that $R > 0$ is strictly proved in the static-impurity limit

- **Reviewer request:** Remove, or prove, the statement in Result item 1 that $R > 0$ is strictly proved in the static-impurity limit, since Sec. B.1 treats only the coefficient of $z_\downarrow$ ($q = 1$) and gives no bound on $b_{p,q}$ with $q \ge 2$.
- **Mathematical and physical resolution:**
  - **Old claim (`SOLUTION.md`, Result item 1):** *"$R > 0$ is strictly proved in both the static-impurity limit $\alpha \to 0^+$ and the 1-loop/large-$N$ NSR limit."*
  - **New narrowed statement:** Removed the claim that $R > 0$ for the full two-variable series is proved in the static-impurity limit. Sec. B.1 proves **only** the exact all-$p$ formula and convergence radius $|z_\uparrow| < 1$ of the single-impurity $q=1$ subseries $\Phi_1^{\mathrm{static}}(z_\uparrow) = \sum_{p\ge 0} b_{p,1}^{\mathrm{static}} z_\uparrow^p = \sqrt{1+z_\uparrow}$ taken in the strict limit $z_\downarrow \to 0$ first, then $\alpha = m_\uparrow/m_\downarrow \to 0^+$ (matching Endo & Castin 2022, Eqs. 27–29), and gives **no bound on $b_{p,q}$ for $q \ge 2$**.
  - **Physical obstruction for $q \ge 2$ added to Sec. B.1 and Check 2:** In the scale-invariant zero-range unitary gas, two static unitary scatterers ($q = 2$) at separation $R$ bind a single light spin-$\uparrow$ fermion via $\kappa R = e^{-\kappa R}$, whose root $\kappa R = W_0(1) = 0.567143$ ($[W_0(1)]^2 = 0.321652$) generates an attractive Born–Oppenheimer potential $V_{\mathrm{BO}}(R) = -\hbar^2 [W_0(1)]^2/(2 m_\uparrow R^2)$. Consequently, the $(1,2)$ subsystem becomes Efimov-unstable for all $\alpha < 1/\alpha_c^{2,1} \simeq 0.0734917$ (Endo & Castin 2022, Eq. 6), so finite scale-invariant zero-range coefficients $b_{p,q}$ with $q \ge 2$ do not even exist in the $\alpha \to 0^+$ limit.
- **Changes made:**
  - **`SOLUTION.md` — `## Result` items 1 & 2, `## Claim`, `## Which open part`, Sec. A.1, Sec. B.1, and `## Comparison with known results`:** Narrowed every reference to the static-impurity limit strictly to the $q=1$ ($O(z_\downarrow^1)$) subseries ($z_\downarrow \to 0$ then $\alpha \to 0^+$, $|z_\uparrow| < 1$), explicitly stating that no bound on $q \ge 2$ is established there and documenting the $(1,2)$ Efimov obstruction for $\alpha < 0.0734917$.
  - **`verify.py` — Check 2:** Added verification of $W_0(1) = 0.567143$ ($W_0(1)^2 = 0.321652$) and $\alpha_c^{-1} = 1/13.60697 = 0.0734917$, and updated printed messages to specify the $q=1$ subseries strictly.

---

## Reviewer Request 3: Restate $R_{\mathrm{2D}}(1) < 1 < R_{\mathrm{ray}}(1) = 1.20$, the sign law, and the ray phase diagram as numerical conjectures, and address the Sec. D Bold T-matrix conflict

- **Reviewer request:** Restate $R_{\mathrm{2D}}(1) < 1 < R_{\mathrm{ray}}(1) = 1.20$, the checkerboard sign law, and the polarized ray phase diagram as numerical conjectures rather than established results, or settle the conflict in Sec. D (Bold T-matrix gives $R_{\mathrm{ray}}(1) \approx 0.89\text{--}0.99$ and $b_{3,1} = 0.095$ against the reference $0.184$, and its $[3/3]$ and $[4/4]$ poles at $\eta = 0.5$ disagree).
- **Root-cause diagnosis and old-vs-new numbers:**
  1. **Genuine diagrammatic conflict in Bold T-matrix (cannot be removed within the ladder approximation):** Bold T-matrix (Haussmann *et al.* 2007) truncates the Luttinger–Ward functional to the particle-particle ladder ring, omitting 3-body Skorniakov–Ter-Martirosian crossed fermion-exchange diagrams (already required at 3rd order for exact $b_{2,1}$, Leyronas 2011) and 4-body/particle-hole vertex corrections (Ngampruetikorn *et al.* 2015). Explicit side-by-side comparison now included in Sec. D.1 and Check 4:
     - $b_{1,1}$: Bold $+1.42237$ vs. exact $+1.41421$ ($+0.6\%$ discretization error; diagrammatically exact at $n=2$).
     - $b_{2,1}$: Bold $-0.21943$ vs. exact $-0.35510$ ($38\%$ underestimate).
     - $b_{3,1}$: Bold $+0.09537$ vs. reference $+0.18374$ ($48\%$ underestimate).
     - $b_{2,2}$: Bold $-0.34384$ vs. reference $-0.24450$ ($41\%$ overestimate).
     - $b_{4,1}$: Bold $-0.05525$ vs. reference $-0.1196(14)$ ($54\%$ underestimate).
     - $b_{3,2}$: Bold $+0.14208$ vs. reference $+0.1976(58)$ ($28\%$ underestimate).
     - Total $b_4$: Bold **$-0.10780$ (wrong sign!)** vs. UFG reference **$+0.03024$**.
     Because of these omitted vertex corrections, Bold T-matrix itself has an unpolarized convergence radius **$R_{\mathrm{ray}}^{\mathrm{LW}}(1) \approx 0.87 < 1$** (strictly below $1$, though still $> r_{\mathrm{opp}}^{*,\mathrm{LW}} \approx 0.683$), rather than $1.20 > 1$.
  2. **Resolution of the $\eta = 0.50$ $[3/3]$ vs. $[4/4]$ disagreement inside Bold T-matrix:** In the previous submission, extracting $B_9^{\mathrm{LW}}(0.50)$ from a coarse $12\times 12$ 2D FFT introduced wrap-around aliasing ($B_9^{\mathrm{2D}} = +0.00611$ vs. unaliased $+0.00619$), shifting the $[4/4]$ Padé pole to a spurious real negative value ($R = 1.2746, \theta = 180.0^\circ$) that contradicted $[3/3]$ ($R = 1.5847, \theta = \pm 107.0^\circ$). Replacing that extraction with an **unaliased 1D ray Cauchy FFT** ($N_1 = 32, r_0 = 0.45$, accurate through $n=14$, Froissart filter `res > 0.02`) brings $[3/3], [4/4], [5/5], [6/6]$ into complete qualitative agreement across all $\eta$:
     - $\eta \in \{0.05, 0.10, 0.25\}$: all four orders $[3/3]\text{--}[6/6]$ yield strictly negative-real poles ($\theta_* = 180.0^\circ$, $R \in [1.137, 1.304] > 1$).
     - $\eta = 0.50$: all four orders yield complex-conjugate poles ($[3/3]$ $1.5618$ at $\pm 106.9^\circ$; $[4/4]$ $1.3997$ at $\pm 132.4^\circ$; $[5/5]$ $1.3982$ at $\pm 113.4^\circ$; $[6/6]$ $1.2065$ at $\pm 107.7^\circ$).
     - $\eta = 0.75$: $[3/3]\text{--}[6/6]$ drift smoothly $1.2164 \to 1.1015 \to 1.0311 \to 1.0309$ ($\pm 104.7^\circ\text{--}109.2^\circ$).
     - $\eta = 1.00$: $[3/3]\text{--}[6/6]$ drift monotonically inward $1.0506 \to 0.9534 \to 0.8896 \to 0.8681$ ($\pm 103.2^\circ\text{--}108.8^\circ$), with $|B_{14}^{\mathrm{LW}}(1)| = 0.18940$ growing — demonstrating branch-cut pole accumulation (Costin & Dunne 2021) and confirming $R_{\mathrm{ray}}^{\mathrm{LW}}(1) \approx 0.87 < 1$ in Bold T-matrix.
  3. **Branch-point caveat on multi-point Padé $R_{\mathrm{ray}}(1) \approx 1.20$:** Even though multi-point Padé fits $[2/3],[3/3],[3/4],[4/3],[4/4]$ ($\chi^2 = 0.16\text{--}1.45$) to $b_1,\dots,b_5$ and Rossi *et al.* Table S1 stably place effective poles at $z_\pm = -0.77(2) \pm 0.92(2)i$ ($|z_\pm| = 1.20(1)$), rational approximants to a branch point systematically slightly overestimate the branch-point radius (as illustrated by the Bold T-matrix $[3/3]\to[6/6]$ inward drift $1.051\to 0.868$).
- **Changes made:**
  - **`SOLUTION.md` — `## Result` (lead-in & item 4), `## Claim`, `## Which open part`, Sec. D.1, Sec. D.3, and `## Comparison with known results`:** Explicitly restated $R_{\mathrm{2D}}(1) < 1 < R_{\mathrm{ray}}(1) \approx 1.20$ (with $z_\pm^{\mathrm{UFG}} \approx -0.77 \pm 0.92 i$ and $b_6,\dots,b_9$), the checkerboard sign law $\operatorname{sgn}(b_{p,q})=(-1)^{\max(p,q)-1}$ for $p+q \ge 2$, and the two-regime polarized ray phase diagram $(R_{\mathrm{ray}}(\eta), \theta_*(\eta))$ as **numerical conjectures** rather than established results. Added the full Bold T-matrix vs. reference UFG table (including $b_{3,1}$ and $b_4$) and the unaliased $N_1 = 32$ 1D ray FFT Padé table and aliasing diagnosis.
  - **`verify.py` — Check 4:** Added explicit Bold T-matrix vs. UFG comparison printout (including $b_4^{\mathrm{LW}} = -0.10780$ vs. $+0.03024$), replaced the aliased $12\times 12$ ray Padé extraction with the unaliased $N_1=32$ 1D ray FFT for $[3/3]\text{--}[6/6]$ across $\eta\in\{0.05,0.10,0.25,0.50,0.75,1.00\}$, and printed the explicit $\eta=0.50$ aliasing comparison ($B_9^{\mathrm{2D}}=+0.00611$ vs. $B_9^{\mathrm{1D}}=+0.00619$).

---

## Additional Verification, Consistency, and Source-Hygiene Improvements

- **100% numerical reproducibility in `verify.py`:**
  - Set single-threaded BLAS (`OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`) inside `verify.py` before importing `numpy`/`scipy`.
  - Added to `verify.py` every previously unprinted number cited in `SOLUTION.md`: Check 2 Bold T-matrix $q=1$ FFT ($C_{\mathrm{pol}}^{\mathrm{FFT}} = 0.2886$, replacing the earlier unprinted `0.3040`); Check 3 NSR $b_{3,1}, b_{4,1}, b_4^{\mathrm{NSR}}, \Delta b_5^{\mathrm{NSR}}$; Check 4 UFG $\Delta B_4(-1) = -0.6120$, polaron estimate $r_{\mathrm{opp}}^{\mathrm{pol}} = 0.5803$, and spin polarizations $P$ at $z=7.0$; Check 6 multi-point $[4/3]$ and $[4/4]$ Padé fits, $\Delta b_6\dots\Delta b_9$, pure-Taylor $[2/2]$ poles for $n$ and $P$, the full 9-row unpolarized Rossi Table S1 & `anc/pressure.txt` resummation table, 5th-order UFG polarized single-slit ceilings $z_{\max}^{(1)}(\eta)$, and naive Virial-5 values at $z=7.0$ (correcting minor rounding mismatches in the previous table: `974.6, 1016.0, 2807.6, 15329.3`).
  - Removed unincluded "extended runs" (e.g., $z=-0.20$ AFMC and the uncomputed 7-point $r_2^*(r_1)$ list) from `SOLUTION.md` so that every numerical claim in `SOLUTION.md` and `CHANGES.md` is reproduced directly by `verify.py`.
  - Embedded the verbatim output of `python3 -W error verify.py` (exit code 0, zero warnings, runtime **77.7 s**) in `## Verification`.
- **Source verification (`## Sources`):**
  - Opened and verified every cited source directly from its arXiv/journal PDF and LaTeX source.
  - Added previously body-cited but unlisted sources (Costin & Dunne 2021 `arXiv:2108.01145`, Endo & Castin 2015 `arXiv:1507.05580`, Moser & Seiringer 2017 `arXiv:1609.08342`, Haussmann *et al.* 2007 `cond-mat/0608282`, Pemantle & Wilson 2008 `math/0512548`) and removed three previously uncited entries (`1907.10120`, `1302.6316`, `2410.00886`).
