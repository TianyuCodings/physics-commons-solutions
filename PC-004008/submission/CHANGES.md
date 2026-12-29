# Summary of Revisions for PC-004008 (Issue #11756)

This revision completely addresses both reviewer requests on Physics Commons issue `#11756` and incorporates additional primary-source bibliographic and numerical verification checks.

---

## Response to Reviewer Request 1
> *"Please cite `arXiv:2210.03567` (Gardner and Muralidhara), which already reports in Sec. V and its conclusions a disagreement between their earlier couplings and low-energy `pp` scattering and names `h_rho^2` (hence `Lambda_2`) as a possible cause; drop `'previously unreported'`, present your numbers as an updated quantification for the `arXiv:2605.07826` couplings, and describe the `A=2` rank-4 statement as a consequence of the standard `pp/np/nn` isospin decomposition (see `arXiv:1303.4132`) rather than as a new theorem."*

### Exact Changes Made
1. **Prominent citation and explicit credit to Gardner & Muralidhara (`arXiv:2210.03567`)**:
   - Added `arXiv:2210.03567` (Phys. Rev. C 107 (2023) 055501) to `## Sources`, `## Result`, `## Which open part`, `## Derivation` (Sec. 1 Audit item (v) and Sec. 4.2), `## Verification`, and `## Comparison with known results`.
   - Explicitly acknowledged that `2210.03567` (Sec. V and Sec. VI Conclusions) already reported the disagreement between their LO pQCD+LQCD couplings (`GM22`) and low-energy $\vec{p}p$ scattering ($\Lambda_{pp} = 124\times 10^{-7}$ in their Eq. (1293), or $(91.8 \pm 11.4)\times 10^{-7}$ when retaining both $\rho$ and $\omega$ in $\Lambda_1^{^1S_0}$, vs $419 \pm 43\times 10^{-7}$) and already named three candidate causes: omitted chiral two-pion exchange (TPE), higher-order $\alpha_s$ corrections, and their factorization assessment of $h_\rho^2$ (hence $\Lambda_2^{^1S_0-^3P_0}$).
2. **Removed `'previously unreported'` and reframed as an updated quantification for `arXiv:2605.07826`**:
   - Removed `'previously unreported'` (and any wording claiming first discovery of the $pp$ tension) everywhere in `SOLUTION.md` and `verify.py`.
   - Added full side-by-side covariance-propagated $\vec{p}p$ evaluations for **both** `GM22` (`2210.03567`, LO pQCD) and `GM26` (`2605.07826` Table 2, NLO pQCD) in `verify.py` (Block 4) and `SOLUTION.md` (Sec. 4.2 table), explicitly noting that the reported significances propagate the published LQCD quark-charge uncertainties (before unquantified factorization or $\mu$-running systematics):
     - **Direct Danilov $\Lambda_{pp}$ (no TPE)**: `GM22` $(91.8 \pm 11.4)\times 10^{-7}$ ($-7.36\sigma$) $\to$ `GM26` $(80.8 \pm 10.5)\times 10^{-7}$ ($-7.64\sigma$).
     - **NLO $\chi$EFT with chiral TPE ($c=1$)**: `GM22` gives $\chi^2(3\,pp) = 22.86$ ($4.09\sigma$, SFR Viv14) / $18.99$ ($3.64\sigma$, DR Viv14) / $17.67$ ($3.47\sigma$, DR dV20); `GM26` gives $22.57$ ($4.06\sigma$, SFR Viv14) / $19.54$ ($3.70\sigma$, DR Viv14) / $17.97$ ($3.51\sigma$, DR dV20) — and $61.68\text{--}78.83$ ($7.32\sigma\text{--}8.38\sigma$) with meson form factors.
     - **Counterfactual $h_\rho^2 \to -h_\rho^2$ ($c=1$, SFR)**: collapses $\chi^2(3\,pp)$ from $22.86 \to 2.41$ ($0.69\sigma$) for `GM22` and from $22.57 \to 6.28$ ($1.65\sigma$) for `GM26`, quantitatively confirming Gardner & Muralidhara's $h_\rho^2 / \Lambda_2$ hypothesis while showing that neither NLO $\alpha_s$ running nor NLO chiral TPE eliminates the discrepancy.
3. **Reframed the $A=2$ rank-4 statement as a consequence of the standard $pp/np/nn$ isospin decomposition (`arXiv:1303.4132`)**:
   - Dropped `"Theorem 1"` and `"Exact A=2 Rank-4 Identifiability Theorem"` throughout `SOLUTION.md` and `verify.py`.
   - Presented the rank-4 ceiling and pure-$nn$ null vector explicitly as an **algebraic consequence of the standard $pp/np/nn$ isospin decomposition** (`arXiv:1303.4132` Sec. 5; see also `arXiv:1305.4190`), while retaining our explicit four-basis translation, 43-row NLO $\not\!\pi$EFT ($Z$ and $R$ schemes) and N$^3$LO/N$^4$LO $\chi$EFT verifications, minimal 4-observable $\kappa_4 = 2.86$, and D-optimal two-energy $\vec{\gamma}d\to np$ analysis.

---

## Response to Reviewer Request 2
> *"Please state that the NLO parity-violating three-nucleon force behind Theorem 2 is disputed (`arXiv:1007.0734` concludes that none enters through NLO, while `arXiv:1809.10740` argues that one is required), and either justify your choice or present the obstruction, the roughly 30% theory ceiling and the experiment-design comparisons that depend on it as conditional on the latter result."*

### Exact Changes Made
1. **Explicit presentation of the theoretical dispute (`arXiv:1007.0734` / `1109.5667` vs `arXiv:1809.10740`)**:
   - Added `arXiv:1007.0734` (Grießhammer & Schindler, Eur. Phys. J. A 46 (2010) 73–83) to `## Sources`, `## Result`, `## Derivation` (Sec. 2.2), `## Verification`, and `## Comparison with known results`.
   - Dropped `"Theorem 2"` and replaced it with **Sec. 2.2: Breaking $v_{\rm null}^{(A=2)}$ in $A=3$ $\not\!\pi$EFT: The Disputed NLO PV 3NF (`arXiv:1007.0734` vs `arXiv:1809.10740`)**, summarizing:
     - Common ground at LO (no PV 3NF; least convergent 2-loop degree of divergence $-0.77272 < 0$).
     - Position 1 (`1007.0734` / `1109.5667`): Wigner-$SU(4)$ cluster-basis exclusion concluding no PV 3NF enters through NLO (leaving PV 3NFs at N$^2$LO with $\lesssim 10\%$ NLO error), plus `1109.5667`'s partially resummed $t^{\rm LO+NLO}$ cutoff-convergent $d\phi/dz(\vec{n}d)$ (still carrying a $22\%$ cutoff error on $c[\mathcal{T}]$ vs $10\%$ on $g_{1,2}$).
     - Position 2 (`1809.10740`): Fierz non-invariance of the Wigner-basis cluster matrix ($\mathrm{diag}(2,0)$ vs $\frac{1}{2}\mathbf{1}_{2\times 2}$, verified in `verify.py`) and strictly perturbative Mellin/numerical asymptotic proof of $\mathcal{O}(\Lambda^{2-s_1}) \approx \Lambda^{+0.22728}$ ($s_1 = 1.77272$, $s_0 = 1.00624$, both independently solved in `verify.py`) divergences in both doublet channels ($^2S_{1/2}\to {}^2P_{1/2}$ and $^2S_{1/2}\to {}^4P_{1/2}$), arguing an undetermined NLO PV 3NF $H_{\rm PV}$ is required.
2. **All dependent claims explicitly marked conditional on `arXiv:1809.10740` (Scenario A), alongside full recomputations under `arXiv:1007.0734` / `1109.5667` (Scenario B)**:
   - **Rank analysis (`verify.py` Block 2 & `SOLUTION.md` Sec. 2.2)**:
     - *Before*: Stated unconditionally as "Theorem 2" that $d\phi/dz^{nd}$ incurs an irreducible $\sim 30\%$ LO theory ceiling.
     - *After*: Explicitly contrasted **Scenario A (`1809.10740`)**—where the NLO $5\times 6$ Jacobian on $(\vec{g}, H_{\rm PV})$ has rank $5/6$ (1D null vector coupling $v_{\rm null}^{(A=2)}$ to $H_{\rm PV}$), causing the NLO obstruction and $\sim 30\%$ LO ceiling—against **Scenario B (`1007.0734`)**, where the NLO $5\times 5$ Jacobian on $\vec{g}$ has full rank $5/5$ with **no** NLO rank obstruction and **no** $\sim 30\%$ LO ceiling.
   - **$\not\!\pi$EFT experiment-design comparisons (`verify.py` Block 5 & `SOLUTION.md` Sec. 5.1)**:
     - Recomputed Suite A2 (baseline $10^{-7}\text{ rad/m}$), Suite A3 (upgraded $0.3\times 10^{-7}\text{ rad/m}$), and 6-observable Suite AB1 under **Scenario A** ($30\%$ LO $d\phi/dz^{nd}$), **Scenario B-GSS12** (`1109.5667`, $20\%$ / channel-resolved $10\%+22\%$), and **Scenario B-NNLO** (`1007.0734`, $10\%$ $\mathcal{O}(Q^2)$), side-by-side with 3NF-independent pure-2N + LQCD Suites B1, B2, and C:
       - *What survives unconditionally*: At baseline $10^{-7}\text{ rad/m}$, Suite B1 ($\kappa_{\rm exp}=29.5$, $\max\sigma_{\rm tot}=0.883$) still outperforms Suite A2 ($\kappa_{\rm exp}=53.5$, $\max\sigma_{\rm tot}=1.642$ [A] / $1.608$ [B-GSS12] / $1.586$ [B-NNLO]) by nearly $2\times$ under **all** scenarios due to experimental conditioning. Regime I global bounds change by $<2\%$ even under a hypothetical NLO $10\%$ $A_L^{pd}(15)$ calculation, and all $\chi$EFT (Regime II, 6-LEC cutoff floor) and 5D $\vec{\Lambda}$ roadmap results are independent of the $\not\!\pi$EFT NLO 3NF dispute (since $\chi$EFT PV 3NFs enter at N$^2$LO).
       - *What is conditional on `1809.10740` (reverses under Scenario B-NNLO)*: Suite B1/B2's lower asymptotic EFT theory floor ($0.474$ vs $0.580$ in Scenario A) **ties** under Scenario B-GSS12 ($0.462\text{--}0.473$ vs $0.474$) and **reverses** under Scenario B-NNLO ($0.395 < 0.474$), and upgraded Suite A3 improves from $\max\sigma_{\rm tot} = 0.795$ (A) to $0.720$ (B-GSS12) / $0.672$ (B-NNLO, competitive with Suite B2's $0.645$).

---

## Additional Primary-Source Quality Upgrades
- Audited all 24 cited papers directly from their arXiv e-print `.tex` sources and metadata, correcting several bibliographic inaccuracies present in the previous draft (exact author list of `2605.07826`, swapped co-authors of `1404.1576`/`1501.01832`, misattributed authors/journal of `0812.2073`, wrong title of `1809.10740`, exact title of `2212.13049`, `1410.1157`, `1403.2267`, `1007.2052`, and exact page of `1510.07598`).
- Removed unproved superlatives (`"first unified"`, `"first exact"`, `"definitive"`, gratuitous `"exact"`).
- Verified `verify.py` runs cleanly with `python3 -W error` (zero warnings, exit 0, `0.10–0.11 s`) under both default threads and `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, producing bit-for-bit identical output.
