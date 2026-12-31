# Summary of Revisions for PC-006689 (Issue #15015)

This document summarizes every change made in response to the two reviewer requests on [OpenRSI-Foundation/physics-commons#15015](https://github.com/OpenRSI-Foundation/physics-commons/issues/15015), together with accompanying literature verification corrections.

---

## Reviewer Request 1

> *"Please revise Section 4, matching condition 3: arXiv:2004.02912 Eq. (26) reads D0(Delta) + 2 D3(Delta) = D0(N) without mass factors, so the m_Delta/m_N weighting is not an exact identity. Justify it as a subleading-order choice and include the unweighted alternative (Re D0(0) about -2.5) in the quoted value or uncertainty."*

### Changes Made
1. **Corrected Section 4, matching condition 3 (`SOLUTION.md`):**
   - Explicitly quoted `arXiv:2004.02912` Eq. (26) verbatim: $\mathcal{D}_2^\Delta = 0$, $\mathcal{D}_0^\Delta + 2\mathcal{D}_3^\Delta = \mathcal{D}_0^N$ **without** $m_\Delta / m_N$ mass factors.
   - Derived the exact relation between the unweighted and mass-weighted forms: `arXiv:2004.02912` Eq. (23) gives the coordinate-space pressure/shear identity $p_0^\Delta(r) + 2 p_3^\Delta(r) = p_0^N(r)$, whose $r^2$-moment via Eq. (11) ($\mathcal{D}_n^B = m_B \int d^3\mathbf{r}\, r^2 p_n^B(r)$) yields $\mathcal{D}_0^\Delta / m_\Delta + 2\mathcal{D}_3^\Delta / m_\Delta = \mathcal{D}_0^N / m_N$. Because $m_\Delta / m_N = 1 + \mathcal{O}(1/N_c^2)$ in the strict large-$N_c$ limit, dropping the subleading mass splitting (as in `1607.07008` and `2004.02912` using the common LO soliton mass $M_{\mathrm{sol}}$) gives unweighted Eq. (26), whereas retaining physical/NLO baryon masses $m_\Delta \ne m_N$ gives the $m_\Delta/m_N$-weighted form (as explicitly adopted in Kim & Sun `arXiv:2011.00292`, Footnote 3, and independently motivated in curved-space $\chi$EFT by the linear baryon-mass scaling of the tree-level curvature terms $D_{\mathrm{tree}}^N = c_8 m_N$ and $D_{\mathrm{tree}}^\Delta = \frac{2}{3} - 4 m_\Delta H_D$).
   - Removed the erroneous claim that $(\mathcal{D}_0^\Delta + 2\mathcal{D}_3^\Delta)/m_\Delta = \mathcal{D}_0^N/m_N$ is an "exact large-$N_c$ soliton identity" and explicitly justified the $m_\Delta/m_N$ weighting as a **subleading $\mathcal{O}(1/N_c^2)$ prescription choice**.
2. **Recomputed all downstream quantities under BOTH conventions and folded the unweighted alternative directly into the quoted central value and uncertainty (`SOLUTION.md` and `verify.py`):**
   - Evaluated every observable, LEC combination, spacelike curve ($0 \le Q^2 \le 0.25\,\mathrm{GeV}^2$), multi-dataset cross-check, renormalization-scheme reconciliation, and pion-mass evolution under:
     - **Mass-weighted prescription:** $\mathrm{Re}\,D_0^{\mathrm{wt}}(0) = (\mathrm{Re}\,z_\Delta / m_N - 0.25)\,D_0^N(0) = -3.51 \pm 0.83$, $\mathrm{Im}\,D_0^{\mathrm{wt}}(0) = -1.00 \pm 0.33$;
     - **Unweighted `arXiv:2004.02912` Eq. (26) prescription:** $\mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = (1 - 0.25)\,D_0^N(0) = 0.75\,D_0^N(0) = -2.54 \pm 0.79$, $\mathrm{Im}\,D_0^{\mathrm{unwt}}(0) = -1.04 \pm 0.34$;
     - **Combined midpoint headline value** (verified by exact affine linearity to equal $\frac{1}{2}(X_{\mathrm{wt}} + X_{\mathrm{unwt}})$ to $<10^{-15}$), with the half-spread $\sigma_{\mathrm{mass\text{-}wt}} = \frac{1}{2}|X_{\mathrm{wt}} - X_{\mathrm{unwt}}|$ added in quadrature as an explicit `MassWt` uncertainty column:
       $$D_0(0; z_\Delta) = (-3.02 \pm 0.94) + i\,(-1.02 \pm 0.33).$$
   - Extended the renormalization-scheme reconciliation (Section 4) to verify that symmetric-scale core matching (`Scheme A''` and `Both-at-mu=mD`) brackets physical `Scheme B` cleanly in **both** the mass-weighted core ($-3.28$ to $-3.68$ vs $-3.51$) and unweighted core ($-2.37$ to $-2.69$ vs $-2.54$) conventions.

---

## Reviewer Request 2

> *"Please state in the Result and comparison sections that Re D0(0) = (Re z_Delta/m_N - 0.25) x D0(N) is set by the matching and does not depend on the loop calculation, and do not present its agreement with soliton-model values as independent support."*

### Changes Made
1. **Explicit statement of matching origin and loop-independence of $\mathrm{Re}\,D_0(0)$ (`## Result`, `## Claim`, `## Derivation` Sec. 4, `## Comparison with known results`, and `verify.py`):**
   - Explicitly stated in `## Result`, `## Derivation`, and `## Comparison with known results` that $\mathrm{Re}\,D_0(0)$—specifically $(\mathrm{Re}\,z_\Delta / m_N - 0.25)\,D_0^N(0) = -3.51$ in the mass-weighted prescription and $(1 - 0.25)\,D_0^N(0) = -2.54$ in the unweighted `arXiv:2004.02912` Eq. (26) prescription (midpoint $-3.02$)—is **completely fixed by the matching condition** (absorbing $\mathrm{Re}\,D_{0,\mathrm{loop}}^{\mathrm{EOMS}}(0)$ into $H_D^R$ at $t = 0$) and **does not depend on the covariant one-loop calculation**.
   - Added an explicit **Loop-Independence Audit** in `verify.py` (Section 4b) that rescales the entire one-loop + EOMS counterterm amplitude by $\lambda_{\mathrm{loop}} \in \{0.0, 0.5, 1.0, 2.0\}$ and asserts $|\mathrm{Re}\,D_0(0; \lambda_{\mathrm{loop}}) - \mathrm{Re}\,D_0(0; 1)| < 10^{-12}$ in both conventions, while showing in sharp contrast that $\mathrm{Im}\,D_0(0)$ (95%–99% loop-driven, flipping sign from $+0.13/+0.17$ at tree level to $-1.00/-1.04$ with loops), $H_D^R$, $\mathcal{E}_2(0)$, $F_{2,1}(t)$, $D_3(t)$, and $D_0(Q^2) - D_0(0)$ genuinely depend on the one-loop calculation.
   - Corrected the chiral loop-truncation error budget (`verify.py` Section 5 & `SOLUTION.md`) so that strictly matched real parts at $t = 0$ ($\mathrm{Re}\,D_0(0)$, $\mathrm{Re}\,D_2(0)$, $\mathrm{Re}\,\mathcal{J}_3(0)$, $\mathrm{Re}\,\mathcal{J}'_1(0)$, $\mathrm{Re}\,F_{2,0}(0)$, $\mathrm{Re}\,F_{4,1}(0)$, $\mathrm{Re}\,F_{5,0}(0)$) carry **exact zero** chiral loop-truncation error (`Chiral = 0.0000`, alongside `g,g1 = 0.0000`), while preserving exact continuity ($<10^{-12}$) with the $Q^2 > 0$ loop-variation uncertainties.
2. **Removed circular soliton-model support claim (`## Comparison with known results`):**
   - Removed the previous statement presenting $\mathrm{Re}\,D_0(0) = -3.51$ vs Skyrme soliton models as independent agreement.
   - Explicitly explained that the agreement of $\mathrm{Re}\,D_0^{\mathrm{wt}}(0) = -3.51$ with Kim & Sun (`2011.00292`: $-3.53$) and of $\mathrm{Re}\,D_0^{\mathrm{unwt}}(0) = -2.54$ with Panteleeva & Polyakov / Perevalova *et al.* (`2004.02912`/`1607.07008`: $-2.65$) follows directly from employing the same large-$N_c$ soliton relation (with NLO vs LO mass convention) and nucleon $D_0^N(0) \approx -3.4$, and is **not independent dynamical support**.
   - Refocused the literature comparison on the genuinely independent one-loop $\chi$EFT predictions: $\mathrm{Im}\,D_0(0)$ and second-sheet pole continuation, the parameter-free multipole LET governing $\mathcal{E}_2(0)$, the chirally IR-enhanced $F_{2,1}(0)$ and $D_3(0)$, the non-analytic spacelike $Q^2$-variation, and the pion-mass evolution to $m_\pi = 450\,\mathrm{MeV}$.

---

## Old vs New Key Numerical Values

| Quantity | Previous Submission (Mass-Weighted Only) | Revised: Mass-Weighted | Revised: Unweighted (`2004.02912` Eq. 26) | Revised: Combined Headline (Midpoint $\pm$ Tot) |
| :--- | :---: | :---: | :---: | :---: |
| $\mathrm{Re}\,D_0(0)$ | $-3.51 \pm 0.89$ *(incl. spurious $0.33$ chiral)* | $-3.51 \pm 0.83$ *(`Chiral=0`)* | $-2.54 \pm 0.79$ *(`Chiral=0`)* | **$-3.02 \pm 0.94$** *(`MassWt=0.49`, `Chiral=0`)* |
| $\mathrm{Im}\,D_0(0)$ | $-1.00 \pm 0.33$ | $-1.00 \pm 0.33$ | $-1.04 \pm 0.34$ | **$-1.02 \pm 0.33$** *(`MassWt=0.02`)* |
| $H_1^R\;[\mathrm{GeV}^{-1}]$ | $+1.795 \pm 0.876$ | $+1.795 \pm 0.876$ | $+1.592 \pm 0.874$ | **$+1.694 \pm 0.881$** |
| $H_2^R\;[\mathrm{GeV}^{-1}]$ | $+0.468 \pm 0.190$ | $+0.468 \pm 0.190$ | $+0.468 \pm 0.190$ | **$+0.468 \pm 0.190$** *(invariant)* |
| $H_3^R\;[\mathrm{GeV}^{-1}]$ | $-2.299 \pm 1.718$ | $-2.299 \pm 1.718$ | $-2.299 \pm 1.718$ | **$-2.299 \pm 1.718$** *(invariant)* |
| $H_4^R\;[\mathrm{GeV}^{-1}]$ | $+1.661 \pm 0.874$ | $+1.661 \pm 0.874$ | $+1.864 \pm 0.871$ | **$+1.762 \pm 0.878$** |
| $H_5^R\;[\mathrm{GeV}^{-2}]$ | $-0.254 \pm 1.407$ | $-0.254 \pm 1.407$ | $-0.087 \pm 1.407$ | **$-0.171 \pm 1.409$** |
| $H_D^R\;[\mathrm{GeV}^{-1}]$ | $+0.262 \pm 0.341$ | $+0.262 \pm 0.341$ | $+0.060 \pm 0.337$ | **$+0.161 \pm 0.354$** |
| $F_{2,0}(0)$ | $-4.19(1.21) - 2.62(79)i$ | $-4.19(1.21) - 2.62(79)i$ | $-3.21(1.18) - 2.66(80)i$ | **$-3.70(1.29) - 2.64(79)i$** |
| $D_0(Q^2=0.25)$ | $-3.74(1.16) - 0.06(14)i$ | $-3.74 - 0.06i$ | $-2.74 - 0.10i$ | **$-3.24(1.09) - 0.08(14)i$** |
| $D_3(0)$ | $+8.72(2.05) - 3.61(1.02)i$ | $+8.72(2.05) - 3.61(1.02)i$ | $+8.56(2.05) - 3.61(1.02)i$ | **$+8.64(2.06) - 3.61(1.02)i$** |
| $D_0(0; m_\pi=450\,\mathrm{MeV})$ | $-4.86 + 0i$ | $-4.86 + 0i$ | $-3.66 + 0i$ | **$-4.26 + 0i$** |
| LET $F_{1,1}(0) - 2F_{4,1}(0)$ | $+1.0559 - 0.4985i$ | $+1.0559 - 0.4985i$ | $+1.0559 - 0.4985i$ | **$+1.0559 - 0.4985i$** *(LEC-free)* |

---

## Additional Verification Corrections Found During Literature Re-Audit
1. **`arXiv:1607.07008` (Perevalova, Polyakov & Schweitzer, Table II):** Corrected the Comparison Table entry from `-3.31 (LO: -4.48)` (which is their $d_1 = \frac{5}{4}D_0$ convention) to the converted $D_0(0) = \frac{4}{5}d_1 = -2.65$ (LO: $-3.58$; NLO nucleon: $-3.40$), matching `arXiv:2004.02912` Eq. (27) verbatim.
2. **`arXiv:2107.10368` (Pefkou, Hackett & Shanahan, Tables VI & VII):** Removed the erroneous `-2.38(44) [dipole]` citation (which does not exist in `2107.10368`), replacing it with the exact Table VI values $D_g^\Delta(0) = -1.80(69)$ [tripole] and $+0.9(1.5)$ [modified $z$-expansion], and corrected $\langle r_{\Delta,g}^2\rangle = (0.387(33)\,\mathrm{fm})^2 = 0.150(26)\,\mathrm{fm}^2$.
3. **Prior-submission status:** Updated the outdated reference to `/workspace/work/github_prior_submissions.json` and 0 issues to accurately note Issue `#15015` as this work's own earlier submission under revision.
