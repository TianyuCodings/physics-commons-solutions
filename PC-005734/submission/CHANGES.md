# Changes Addressing Reviewer Requests on Issue #12938 (PC-005734)

## Reviewer Point 1: Misstatement of Huet–Rausch de Traubenberg–Schubert (`arXiv:1812.08380`), citation of `arXiv:2001.06667`, and removal of unlocated "Prediction #2"

1. **Corrected the description of `arXiv:1812.08380` (Huet, Rausch de Traubenberg, & Schubert, JHEP 03 (2019) 167):**
   - **Old (`## Comparison with known results`):** *"In $1+1$D QED, Huet et al. computed the 3-loop quenched ($N_f^1$) EHL and showed that the $1+1$D analog of exponentiation fails at 3 loops, while conjecturing (Prediction #2) that non-quenched ($N_f \ge 2$) diagrams are suppressed in the $n=1$ weak-field limit."*
   - **New (`## Comparison with known results`):** Corrected to state accurately that `1812.08380` computed the three-loop quenched Euler–Heisenberg Lagrangian in $1+1\mathrm{D}$ spinor QED and its first six weak-field coefficients, explicitly leaving to future work (Sec. 5 and Sec. 6) the computation of enough coefficients to confirm or refute the $1+1\mathrm{D}$ analogue of the exponentiation conjecture.

2. **Added verified citation to `arXiv:2001.06667` (Huet, Rausch de Traubenberg, & Schubert, talk by C. Schubert) presented as a numerical indication:**
   - **New (`## Sources` #9 and `## Comparison with known results`):** Cited `arXiv:2001.06667` directly with verified verbatim quotes from p. 5: based on eight weak-field coefficients (seven obtained with the method of `1812.08380` plus one computed by E. Panzer), convergence to the conjectured asymptotic value *"appears unlikely"* and exponentiation in $\alpha$ *"seems not to be true (at least not for $D = 2$)"*. Explicitly framed this as an **indication** in $1+1\mathrm{D}$ rather than a demonstrated failure (noting also Fedotov et al. `2203.00019`, Sec. 8.4.1).

3. **Removed the unlocated `"Prediction #2"` label and cited exact primary sources for $n=1$ non-quenched suppression:**
   - Direct inspection of `1812.08380` confirmed that it contains **no** `"Prediction #2"`.
   - **Removed** the `"Prediction #2"` label and its attribution to `1812.08380` completely.
   - Instead cited the exact opened primary sources that predict suppression/subdominance of non-quenched ($\ge 2$ charged-loop) diagrams in the $n=1$ weak-field limit: **Dunne & Schubert (`hep-th/0409021`, J. Phys.: Conf. Ser. 37, 59–72 (2006), Sec. 7, prediction (ii))** and **Huet, McKeon, & Schubert (`arXiv:1010.5315`, JHEP 12 (2010) 036, Sec. 1, item 3)**.

---

## Reviewer Point 2: Withdrawal of the 1PR term as a second, independent disproof

1. **Withdrew the 1PR term as a second, independent disproof everywhere in `SOLUTION.md` and `verify.py`:**
   - **Old (`## Result`, opening & item 2; `## Which open part`; `## Comparison with known results`):** Claimed disproof *"via two independent exact mechanisms"*, titled item 2 *"Stronger power-law breakdown in the 1PR ($N_f^3$ at 3 loops, $N_f^L$ at all odd loops) sector for $n \ge L$"*, and claimed disproof *"at three loops and all higher odd loops"* in both the quenched and 1PR sectors.
   - **New (`## Result`, opening & items 1–2; `## Which open part`; `## Derivation` Sec. 3; `## Verification`; `## Comparison with known results`; `verify.py`):**
     - Rests the **disproof** of Lebedev–Ritus exponentiation for all $n \ge 2$ squarely and exclusively on the **envelope-independent, gauge-invariant 1PI quenched ($N_f^1$) three-loop result** ($\mathcal{R}_n \neq 1$, identical for 4D spinor and scalar QED, with $\mathcal{R}_2 = 0.994447507918\ldots$, $\mathcal{R}_3 = 1.019844440478\ldots$, $\mathcal{R}_\infty = 1.0265966711\ldots$).
     - Explicitly withdraws the 1PR ($N_f^3$ and higher odd-loop $N_f^L$) cubic/multi-instanton term as an independent constant-field disproof and reports it strictly as an **envelope-dependent observation**, emphasizing that it arises from products of one-loop imaginary parts ($-(I')^2 I''$ at three loops) with an IR-envelope-dependent coefficient $c_3^{\mathrm{env}}$ equal to $\frac{1}{6}$ for Karbstein's $O(4)$-covariant limit, $\frac{1}{2}$ for 1D envelopes $E(t)$ or $E(z)$, and **$0$ identically** for a transverse envelope $E(x_\perp)$ (and $c_L^{(\perp)} = 0$ for all $L \ge 2$).

---

## Additional Verification, Mathematical, and Bibliographic Corrections Found During Audit

1. **Mathematical corrections in the 1PR formulas (Sec. 3 and `## Result` item 2):**
   - Fixed the flavor-number exponent in the normalized 1PR ratios: dividing $\operatorname{Im}\mathcal{L}^{(3)}_{\mathrm{1PR}, N_f^3} \propto N_f^3$ by $\operatorname{Im}\mathcal{L}^{(1)} \propto N_f$ scales as **$N_f^2$** (previously written $N_f^3$), and dividing $\operatorname{Im}\mathcal{L}^{(L)}_{\mathrm{1PR}, N_f^L} \propto N_f^L$ by $\operatorname{Im}\mathcal{L}^{(1)} \propto N_f$ scales as **$N_f^{L-1}$** (previously written $N_f^L$). Included the corresponding overall factor of $N_f$ in the 1D Lagrange-inversion formula for $\mathcal{L}_{\mathrm{tot}}^{\mathrm{1D}}(\bar E)$ with $\mathcal{L}^{(1)}(E) = N_f m^4\ell(\beta)$. Verified explicitly in `verify.py` Check 4E for $N_f = 1, 3$.
   - Fixed sign consistency in `## Derivation` Sec. 3 for the 2-loop and 3-loop $N_f^2$ 1PR formulas: since $c_2^{O(4)} = -\frac{1}{4}$ and $c_2^{\mathrm{1D}} = -\frac{1}{2}$ are already negative, changed $\operatorname{Im}[-c_2^{\mathrm{env}}(R'+iI')^2]$ and $-2c_2^{\mathrm{env}}(\partial_E\mathcal{L}^{(2)}_{\mathrm{1PI}})(\partial_E\mathcal{L}^{(1)})$ to $+c_2^{\mathrm{env}}(R'+iI')^2$ and $+2c_2^{\mathrm{env}}(\partial_E\mathcal{L}^{(2)}_{\mathrm{1PI}})(\partial_E\mathcal{L}^{(1)})$ (matching the verified signs in `verify.py`).

2. **Strengthened verification in `verify.py`:**
   - Added `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, and `NUMEXPR_NUM_THREADS=1` defaults before importing `numpy`/`scipy`.
   - Added direct raw $8\times 8$ verification of the single-valued meromorphic $-1/y$ continuation across the upper half-plane ($\operatorname{Re} y < 0$, $y = 1.3i$, $\operatorname{Re} y > 0$) in Check 3E, plus direct numerical verification of the Hadamard finite-part scaling in Check 3F (confirming zero $e^{-2\pi/\beta}$ contribution from $\operatorname{Im} J$).
   - Extended Check 4A to verify **all 16** tabulated 2-loop scalar 1PR coefficients ($m = 0, \dots, 15$) of Gupta & Thalapillil (`2311.05688`, Appendix D, Table 3), rather than only the first six.
   - Added explicit transverse-envelope ($c_L^{(\perp)} = 0$) and $N_f^2$ scaling checks in Checks 4E and 4F.
   - Updated reported runtime in `## Verification` to the measured CWD-independent single-threaded runtime (`~4.5 s`).

3. **Bibliographic and equation/table-number corrections (verified directly against opened arXiv sources/PDFs):**
   - **Karbstein (`arXiv:2312.09804`):** Corrected the title from *Large $N$ external-field quantum electrodynamics* (which belongs to `arXiv:2109.04823`) to the actual title *Towards the full Heisenberg-Euler effective action at large $N$*, and replaced `.tex` line numbers erroneously cited as equation numbers (`Eqs. (456)–(458)` and `Eq. (354)`) with the verified printed equation numbers **Eq. (54)**, **Eq. (35)**, and **Eq. (41)**.
   - **Gupta & Thalapillil (`arXiv:2311.05688`):** Corrected author initials (`D. Gupta and A. M. Thalapillil`, not `A. Gupta`), exact title (*Resurgence in the Scalar Quantum Electrodynamics Euler-Heisenberg Lagrangian*), journal citation (`Eur. Phys. J. C 85, 307 (2025)`, not `160`), and table reference (**Appendix D, Table 3**, not Table 1).
   - **Gupta & Thalapillil (`arXiv:2512.22775`):** Corrected first author initial (`D. Gupta`, not `A. Gupta`) and added DOI.
   - **Gies & Karbstein (`arXiv:1612.07251`):** Corrected arXiv version note from `v3/v4` to `v4/v5` and cited Eq. (35) for the leading weak-field 2-loop 1PR coefficient.
   - **Lebedev & Ritus (1984):** Removed the unverified internal equation number `Eq. (38)` (as `jetp.ras.ru` was unreachable from this environment) and referenced Lebedev & Ritus (1984) together with Fedotov et al. (`2203.00019`, Sec. 8.4.1).
   - Removed two uncited entries (`hep-th/0205005` and `1807.10697`) from `## Sources` so every listed reference is both opened and cited in the text, and added the opened sources `2001.06667`, `hep-th/0409021`, and `1010.5315`.
   - Updated the final bullet of `## Comparison with known results` to reference this revision of issue `#12938`.
