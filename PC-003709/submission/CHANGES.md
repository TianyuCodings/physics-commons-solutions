# Summary of Revisions for PC-003709 (Issue #11743)

This document summarizes every change made in `/workspace/submission/PC-003709/SOLUTION.md` and `/workspace/submission/PC-003709/verify.py` in response to the two reviewer revision requests on Issue #11743 (`pc-intake:revision-1`, 2026-12-29), together with additional verification and bibliographic precision improvements.

---

## Reviewer Request 1

> *1. Please state that the `O(beta^2)` result removes only the gauge tensor signs and is not a nonnegative representation, because the baryon-loop sign can be negative even at `beta = 0` and `mu = 0` (for example, one baryon loop on your six-link cube-corner cycle), so please correct the statement that this sign remains only at nonzero `mu`, and limit `'positive'`, `'sharp boundary'` and `'negativity starts at O(beta^3)'` in the title, summary and Theorem 3 to the sector where this loop sign is `+1`.*

### Changes Made

1. **Title (`SOLUTION.md`, line 1):**
   - **Before:** `# PC-003709: Exact Positivity Obstructions, #P-Hardness of Contracted Plaquette Weights, and Sharp O(beta^2) Positive Resummation for 4D Lattice QCD`
   - **After:** `# PC-003709: Pure-Gauge Sign and #P-Hardness Obstructions, O(beta^2) Gauge-Tensor Positivity in the sigma_f = +1 Sector, and Baryon-Bag Boundaries in 4D Lattice QCD`
   - Positivity is strictly scoped to **gauge-tensor positivity in the $\sigma_f = +1$ sector**; the unqualified "Sharp $\mathcal{O}(\beta^2)$ Positive Resummation" claim has been removed.

2. **Summary (`## Result`) and Theorem 3 statement:**
   - **Opening sentence:** Removed the unqualified *"delineating the sharp mathematical and computational boundary between polynomial-time positive worldline/gauge-flux dualizations and irreducible sign/complexity obstructions"* and replaced with *"characterizing irreducible sign and computational-complexity obstructions alongside partial positivity boundaries"*.
   - **Theorem 3 heading:** Changed from `Theorem 3 (Sharp O(beta^2) Polynomial-Time Positive Resummation vs. O(beta^3) Pure-Bosonic Obstruction in 4D Staggered QCD)` to `Theorem 3 (O(beta^2) Gauge-Tensor Positivity and Sharp O(beta^3) Tensor-Contraction Obstruction in the sigma_f = +1 Sector of 4D Staggered QCD)`.
   - **Explicit scope caveat added directly inside Theorem 3 (in `## Result`, `## Which open part`, and `## Derivation` Sec. 3 of Proof of Theorem 3):**
     - Explicitly states that the $\mathcal{O}(\beta^2)$ bubble contraction **removes only the gauge-tensor (DOI / color-contraction) signs** and is **not** a nonnegative representation of the full 4D lattice QCD partition function—not even at $\beta = 0$ and $\mu = 0$—because the staggered fermionic baryon-loop / odd-flux sign $\sigma_f$ (`arXiv:1911.08389`, Sec. IV.C, Eqs. (34)–(35)) can be $-1$ even at $\beta = 0$ and $\mu = 0$.
     - Explicitly derives and verifies the reviewer's concrete certificate: a single purely spatial ($\omega = 0$) baryon loop ($f_\ell = \pm 3$) on the six-link cube-corner cycle $C_6: 1\to 4\to 2\to 6\to 3\to 5\to 1$ ($L = 6$, $A = 3$, $\prod_{\ell\in C_6}\eta_\ell = -1$, $N_\ell = 1$, $N_- = 3$, $\omega = 0$) has
       $$\sigma_f(C_6) = (-1)\cdot(-1)^{1+3+0} = (-1)^{1+3+3} = -1$$
       and exact weight $w_{\mathrm{baryon},C_6}(\beta=0, m, \mu=0) = -(2m)^3 < 0$ (with monomer $m_0 = 3$ at site $0$; or $-1 < 0$ on the 6-site cycle $C_6$ alone at any $m \ge 0$, including $m = 0$).
     - Contrasts this cleanly with Gattringer's baryon-bag determinant (`arXiv:1802.09417`, Theorem 4): at $\beta = 0, \mu_B = 0$, $\det D(C_6; M, 0) = (2M)^6 + 6(2M)^4 + 9(2M)^2 \ge 0$ stays nonnegative only by resumming the two negative oriented 6-cycle baryon loops ($-2$) against the two positive baryon dimer covers ($+2$) on $C_6$.
   - **Corrected the erroneous "only at $\mu \ne 0$" statement (`## Which open part`):**
     - **Before (previous line 59):** *"Our Theorem 3 positive $\mathcal{O}(\beta^2)$ resummation removes all gauge/tensor signs through $\mathcal{O}(\beta^2)$ (and all orders for isolated plaquettes), leaving at $\mathcal{O}(\beta^2)$ only the $\beta=0$-type geometric baryon-loop sign $\sigma_f$ at $\mu \ne 0$, while irreducible bosonic-sector negativity enters at $\mathcal{O}(\beta^3)$ in $d\ge 3$."*
     - **After:** *"Theorem 3's $\mathcal{O}(\beta^2)$ bubble contraction removes **only the gauge-tensor contraction signs** through $\mathcal{O}(\beta^2)$ (and to all orders for isolated Type I plaquettes); it is **not** a globally nonnegative representation of the full partition function because the staggered fermionic baryon-loop / odd-flux sign $\sigma_f$ can already be negative at $\beta = 0$ and $\mu = 0$ (e.g., $\sigma_f(C_6) = -1$ on the six-link cube-corner cycle) as well as at $\mu \ne 0$. Strictly within the $\sigma_f = +1$ sector (equivalently, for the contracted gauge-tensor weights), positivity holds through $\mathcal{O}(\beta^2)$ and contracted color-tensor negativity starts at $\mathcal{O}(\beta^3)$ in $d \ge 3$."*
   - **Strictly limited `'positive'`, `'sharp boundary'`, and `'negativity starts at O(beta^3)'`:** Every occurrence in the title, `## Result`, `## Which open part`, Theorem 3 proof, and `## Comparison with known results` is now explicitly restricted to the $\sigma_f = +1$ sector / contracted gauge-tensor weights.

3. **New Verification in `verify.py` (Step 3d):**
   - Evaluates Eq. (34) of `arXiv:1911.08389` on $C_6$: asserts `prod_eta_c6 == -1`, `n_minus_c6 == 3`, and `sigma_f_c6 == -1`.
   - Evaluates the raw $21\times 21$ staggered Dirac determinant on 5 random $\mathrm{SU}(3)^9$ configurations at $\beta=0, \mu=0$ for $m = 0.5, 0.7$: confirms $w_{\mathrm{baryon},C_6} = -(2m)^3$ to `5.48e-15`, plus raw $18\times 18$ determinant on $C_6$ at $m=0, \mu=0$ equal to `-1` to `< 1e-12`.
   - Verifies $\det D(C_6; M, 0) = (2M)^6 + 6(2M)^4 + 9(2M)^2 \ge 0$ for $M \in \{0.0, 0.4, 1.0\}$ to `< 1e-12`.
   - Output:
     ```
     [PASS] beta=0, mu=0 baryon loop on 6-link corner cycle C_6: sigma_f(C_6) = -1, exact w = -(2m)^3 (err=5.48e-15; -1 on C_6 at m=0); baryon-bag det D(C_6; M, 0) = (2M)^6+6(2M)^4+9(2M)^2 >= 0.
     ```

---

## Reviewer Request 2

> *2. Please withdraw or reword the claimed refutation of `arXiv:1911.08389` Sec. III.C: the statement there that dimers and diquarks carry `sigma_f = +1` concerns the fermionic sign only, not positivity of the full contracted weight, so your corner example (which has `sigma_f = +1`) shows a negative tensor contraction and does not contradict it.*

### Changes Made

1. **Complete withdrawal of the claimed refutation (`SOLUTION.md` and `verify.py`):**
   - **Before (previous line 31):** `**Sharpness at O(beta^3) (refutation of bosonic-sector positivity in arXiv:1911.08389 Sec. III.C):**`
   - **After:** `**Sharpness at O(beta^3) within the sigma_f = +1 sector (negative color-tensor contraction despite sigma_f = +1):**`
   - Explicitly states throughout (`## Result`, Proof of Theorem 3 Sec. 4, and `## Comparison with known results`) that `arXiv:1911.08389` Sec. IV.C's statement that dimers and diquarks carry $\sigma_f = +1$ refers strictly to the fermionic Grassmann-reordering/staggered sign $\sigma_f$ (Eq. (35)), NOT to the positivity of the contracted tensor network $\sum_{\{\rho\}} \prod_x T_x^\rho$.
   - Explicitly notes that our 3-cube-corner configuration has purely even net quark fluxes $f_\ell \in \{0, \pm 2\}$ ($\mathcal{C}_1 = \mathcal{C}_3 = \emptyset$), hence $\sigma_f = +1$ in **full agreement with** (and not contradicting) `arXiv:1911.08389` Sec. IV.C.
   - Reframed constructively: the corner certificate demonstrates that **despite $\sigma_f = +1$**, the contracted 9-link $\mathrm{SU}(3)$ color-tensor weight itself turns strictly negative at $\mathcal{O}(\beta^3)$ ($\mathcal{G}_{\mathrm{corner}} = +\frac{1}{9} - \frac{1}{3} = -\frac{2}{9} < 0$, or $\sum_{\{\rho\}} \prod_x T_x^\rho = 64 \times (-\frac{2}{9}) = -\frac{128}{9} < 0$ in Eq. (27)'s normalization), proving that $\sigma_f = +1$ does not guarantee positivity of the full contracted dual weight in $d \ge 3$. (By contrast, Theorem 1's disproof of `arXiv:1911.08389` Sec. VI's pure-Yang–Mills claim in $d=4$ remains valid and clearly distinguished.)

2. **Section-numbering correction for `arXiv:1911.08389`:**
   - Inspection of the arXiv PDF (`1911.08389v1`, p. 10) and LaTeX source (`StaggeredGaugeCorr.tex`) revealed that the *Sign Problem* subsection is **Section IV.C** (p. 10), even though its parent `\section{Partition Function in the Dual Representation}` carries `\label{III}` in the LaTeX source (which caused the earlier draft to write "Sec. III.C"). All citations in `SOLUTION.md` and `verify.py` now accurately cite **Sec. IV.C** (p. 10).

3. **Enhanced Verification in `verify.py` (Step 3e):**
   - Explicitly asserts that every link of the 3-cube-corner configuration carries even net flux $f_\ell \in \{0, \pm 2\}$ ($\mathcal{C}_1 = \mathcal{C}_3 = \emptyset \implies \sigma_f = +1$), verifies site-by-site Grassmann and flux-conservation constraints, verifies the Eq. (27) combinatorial denominator $64$ and contracted DOI tensor-network value $\sum_\rho \prod_x T_x^\rho = -128/9 < 0$, verifies the raw $21\times 21$ Dirac determinant formula to `2.01e-15`, and cross-checks via 9-link $\mathrm{SU}(3)^9$ Haar Monte Carlo (`-0.222007 +/- 0.003598` vs. `-2/9 = -0.222222`).

---

## Additional Verification & Precision Improvements

1. **Exhaustive orientation and multi-baryon coverage in Theorem 3 (`verify.py` Steps 3b–3c):**
   - Extended Type I all-orders Schur check to $k = 1, 2$ external baryon pairs (`96` and `12` configs, `0` mixed-sign Schur expansions).
   - Extended Types II-planar, II-L (3D), and III (4D) closed-bubble verification to **all four** plaquette orientation pairs $(s_1, s_2) \in \{+1,-1\}^2$ (`0` negative terms across all 12 orientation/type cases; exact $m=0.5$ sums: `689/3` and `356/3` for Type II-planar and II-L, `216` for Type III).
   - Extended external-baryon checks to all $k = 1, 2, 3$ disjoint incoming/outgoing pairs (`2906/694/46` on Type II-planar and II-L; `7008/2312/216` on Type III; `0` gauge-tensor sign conflicts).
2. **Exact `Fraction` check of the abstract 3-link identity in Theorem 1 (`verify.py` Step 1d):**
   - Added deterministic `Fraction` Levi-Civita contraction confirming $\int_{\mathrm{SU}(3)^3} dA\,dB\,dC\,\mathrm{Tr}(AB)\mathrm{Tr}(BC)\mathrm{Tr}(CA)\mathrm{Tr}(ABC) = -24/216 = -1/9$ alongside Haar MC.
3. **Baryon mass formula correction in Theorem 4:**
   - Corrected the relation between baryon mass $M$ and quark mass $m$ in Gattringer's baryon-bag representation (`arXiv:1802.09417`, Eq. (17)) from `(2m)^3/6` to `M = 4m^3 = (2m)^3/2` (since $\frac{(2m)^3}{3!}(\bar\chi\chi)^3 = (2m)^3 \bar B B = 2M\bar B B$), verified in `verify.py` to `< 1e-14`.
4. **Bibliographic accuracy in `## Sources`:**
   - Verified every cited paper directly from downloaded arXiv e-prints/PDFs and GitHub API; added full arXiv/DOI/GitHub URLs for all 15 sources; corrected Samberger et al. (`arXiv:2508.09891`) article number from `117309` to `117267` (`Nucl. Phys. B 1024 (2026) 117267`, DOI `10.1016/j.nuclphysb.2025.117267`), updated Sugimoto et al. (`arXiv:2601.20690`) published reference (`Phys. Rev. D 113 (2026) 114509`), and added Issue #11743.
5. **Runtime and reproducibility:**
   - `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 /workspace/submission/PC-003709/verify.py`: passed all assertions in **3.88 s** (exit 0).
   - `python3 /workspace/submission/PC-003709/verify.py` (default threads): passed all assertions in **4.15 s** (exit 0).
