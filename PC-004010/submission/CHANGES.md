# Revision Summary for PC-004010 (Issue #11757, rev-1)

Every reviewer request on Physics Commons Issue #11757 has been addressed in full across `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1

> *Please cite Iritani et al. (`arXiv:1703.07210`, Phys. Rev. D 96, 034521), which already states in Appendix B (see also Fig. 5) that the CalLat ERE fits of `arXiv:1508.00886` contradict the physical pole condition, and remove the corresponding residue result from the list of new results or say precisely what you add to it.*

### Changes Made

1. **Prominent citation of Iritani et al. (`arXiv:1703.07210`, Phys. Rev. D 96, 034521 (2017)):**
   - Added Iritani et al. (`arXiv:1703.07210`, Phys. Rev. D **96**, 034521 (2017), DOI `10.1103/PhysRevD.96.034521`) to `## Sources` (Ref. 4) and cited it explicitly in `## Result` (Part II.2), `## Which open part`, `## Derivation` (Secs. II.1 and II.3), `## Comparison with known results`, and `verify.py`.
   - Specifically referenced Iritani et al. Sec. II (Eq. (6), Eq. (7), Fig. 5 Left/Right), Table IV (Sanity check (iii) = `No`), Appendix B (Fig. 15), and Table XI as having **already established** that the CalLat ERE fits of `arXiv:1508.00886` contradict the infinite-volume physical bound-state pole residue condition $\frac{d}{dk^2}[k\cot\delta_0(k) - (-\sqrt{-k^2})] < 0$.
2. **Removed from new results & precise delimitation of what this submission adds:**
   - **Before:** `## Result` and `## Comparison with known results` listed *"proving the CalLat $q^4$ deep bound pole fails $\mathcal{R}>0$"* as a new result of this submission.
   - **After:** Removed the infinite-volume CalLat pole-residue failure from all lists of new results (`## Result`, `## Comparison with known results`). Explicitly delimited what Part II adds on top of Iritani et al.:
     1. Propagating Iritani et al.'s pole-residue condition directly into the **finite-volume** Briceño–Hansen residue $\mathcal{R}(E_n, L) = -[\mathcal{M}^{-1}(E_n)]^2/(\partial\mathcal{K}/\partial E)$ entering the $2+\mathcal{J}\to 2$ Lellouch–Lüscher factor $\mathcal{F}_{\mathrm{LL}}^{\mathrm{int}} = (\widetilde{\mathcal{R}}_{A_1^-, PP}\,\widetilde{\mathcal{R}}_{A_1^+, SS})^{-1/2}$ of Kurth et al.'s $|\Delta I|=2$ PV transition (`arXiv:1511.02260`), showing that the deep $q^4$ branch retains $\mathcal{R}(E_n, L) < 0$ in finite volume ($L/a=32$ central: $\Delta E = -21.47\,\mathrm{MeV}$, $\mathcal{R} = -3.812\times 10^{-5}\,\mathrm{MeV} < 0$; $L/a=24$ MC deep branch when real roots occur: median $-29.58\,\mathrm{MeV}$, $\mathcal{R} < 0$), rendering $\mathcal{F}_{\mathrm{LL}}^{\mathrm{int}}$ imaginary on that unphysical deep branch while the shallower branch has $\mathcal{R}>0$ and real $\mathcal{F}_{\mathrm{LL}}^{\mathrm{int}}$.
     2. Quantitative finite-volume parameter-uncertainty and correlation-sensitivity analysis at $L/a=24, 32$ against `arXiv:1508.00886` Table II.
     3. The spin-$\frac{1}{2}$ $2+\mathcal{J}\to 2$ Lellouch–Lüscher derivation ($w_{N'N}\equiv 0$, $\mathcal{W}_{{}^3F_4,{}^1S_0}\equiv 0$), answering Kurth et al.'s ${}^3P_0$ precision question ($1.22\%$ / $1.21\%$ error on $K_{P_0}$ from $32\%$ error on $a_1^{-1}$), evaluating BaSc (`2505.05547`) and physical Granada PWA (`1410.8097`) with $2\times 2$ ${}^3P_0\text{--}{}^3F_4$ mixing, and pionless-EFT / Danilov LEC matching.

---

## Reviewer Request 2

> *Please withdraw or qualify the statement that the `q^4` fit is proved to have no real below-threshold root at `L/a=24` (and that the Lellouch-Luscher factor there is not real-valued): it holds at the central values, but varying the three fit parameters independently within their quoted errors gives real roots in roughly a third of draws (correlations are not published), and `arXiv:1508.00886` Table 2 reports a measured `1S0` level of `-20.2(2.1)(1.5) MeV` at that volume.*

### Changes Made

1. **Withdrawn unqualified statements:**
   - **Before (`## Result`, `## Derivation` Sec. II.3, `## Comparison with known results`, `verify.py`):** Claimed without qualification that the CalLat $q^4$ ERE *"proves ... zero real below-threshold roots at Kurth et al.'s exact volume $L/a=24$"* and *"so the Lellouch–Lüscher factor is not even real-valued for that putative $\sim 22\,\mathrm{MeV}$ state"*.
   - **After:** Withdrew both unqualified statements across `SOLUTION.md` and `verify.py`. Strictly qualified the absence of a real below-threshold root at $L/a=24$ to the **central values only** of `arXiv:1508.00886` Table I's $q^4$ fit ($\max_{q^2<0}[q\cot\delta_0^{(q^4)} - 4\pi c_{00}]/m_\pi = -0.01594$ at $\Delta E = -18.71\,\mathrm{MeV}$ for $a=0.1453\,\mathrm{fm}$, or $-0.01623$ for $a=0.145\,\mathrm{fm}$).
2. **Added high-statistics Monte Carlo & correlation-sensitivity analysis in `verify.py` (`[PASS II.4b]`) and `SOLUTION.md` (Sec. II.3):**
   - **Independent Gaussian draws ($N = 50{,}000$, explicitly noting parameter correlations are not published in `arXiv:1508.00886`):** Varying $(1/(a_0 m_\pi), r_0 m_\pi, P_0 m_\pi^3)$ independently within $(0.056(24), 5.45(76), -202(114))$ yields real below-threshold roots in $(q/m_\pi)^2 \in [-0.25, 0)$ (verified with zero missed narrow root pairs via bounded border maximization) in **$32.21\%$** of draws ($16{,}104/50{,}000$ at $a=0.1453\,\mathrm{fm}$; $31.93\%$ at $a=0.145\,\mathrm{fm}$; $32.31\%$ on $[-0.50, 0)$) — confirming the reviewer's *"roughly a third of draws"*.
   - **Root & real-valued Lellouch–Lüscher distributions when real roots exist:**
     - **Shallower physical ($\mathcal{R}>0$) branch ($32.21\%$ of all draws, i.e., $100\%$ of draws with a real root in $[-0.25,0)$):** median $\Delta E = -13.60\,\mathrm{MeV}$ ($[16\%, 84\%]$ interval $[-16.35, -11.37]\,\mathrm{MeV}$), residue $\mathcal{R} = 2.440\,[2.039, 3.041]\times 10^{-3}\,\mathrm{MeV}$, and a **real-valued** integrated Lellouch–Lüscher factor $\mathcal{F}_{\mathrm{LL}}^{\mathrm{int}} = 85.87\,[76.94, 94.09]\,\mathrm{MeV}^{-1}$ (jointly sampling ${}^3P_0$; $85.92\,[76.96, 94.00]\,\mathrm{MeV}^{-1}$ at central ${}^3P_0$) with $\Delta E_{fi} = +99.72\,[+96.19, +104.43]\,\mathrm{MeV}$.
     - **Deeper unphysical ($\mathcal{R}<0$) branch ($31.51\%$ of all draws):** median $\Delta E = -29.58\,\mathrm{MeV}$ ($[16\%, 84\%]$ interval $[-40.23, -23.43]\,\mathrm{MeV}$), retaining $\mathcal{R} < 0$ (imaginary Lellouch–Lüscher factor).
   - **Correlation-sensitivity scan ($N = 50{,}000$ common-random-number ensembles):** Demonstrates real-root fraction sensitivity from **$17.53\%$** (WLS-inspired correlation from `1703.07210` Table XI) through **$30.05\%$** (moderate anti-correlation) and **$32.21\%$** (independent) up to **$37.20\%$** (strong positive $\rho_{ar}$), establishing that neither existence nor non-existence of a real $L/a=24$ $q^4$ root is proved without the unpublished fit covariance.
   - Also added $L/a=32$ independent MC ($68.09\%$ real roots; $67.39\%$ as physical/unphysical pair).
3. **Explicit comparison with `arXiv:1508.00886` Table II:**
   - Quoted `arXiv:1508.00886` Table II's directly measured $L/a=24$ ${}^1S_0$ energy level **$\Delta E_0 = -20.2(2.1)(1.5)\,\mathrm{MeV}$** ($\pm 2.58\,\mathrm{MeV}$ combined in quadrature; no $\Delta E_1$ resolved on $L/a=24$) and $L/a=32$ levels ($\Delta E_0 = -17.3(1.7)(2.3)\,\mathrm{MeV}$, $\Delta E_1 = -8.35(0.99)(0.48)\,\mathrm{MeV}$).
   - Showed that at the $L/a=24$ Table II momentum $(q/m_\pi)^2 = -0.05066$, Lüscher's equation gives $4\pi c_{00}/m_\pi = -0.19903$ ($a=0.1453\,\mathrm{fm}$) / $-0.19876$ ($a=0.145\,\mathrm{fm}$) (matching `1703.07210` Table XI: $-0.20(2)(1)$), while the central $q^4$ ERE evaluates to $-0.21566 \pm 0.03310$ (independent parameter errors), an offset of only **$-0.50\sigma$**. Explained why only $5.84\%$ of independent draws place a root within $1\sigma$ of $-20.2(2.6)\,\mathrm{MeV}$ ($2.40\%$ physical, $3.97\%$ unphysical): Table II's measured energy sits near the central tangency/coalescence region ($\Delta E \approx -18.7\,\mathrm{MeV}$) between the shallow ($\mathcal{R}>0$) and deep ($\mathcal{R}<0$) branches.

---

## Additional Verification & Bibliography Fixes

While verifying all cited primary sources directly from their arXiv LaTeX/PDF records and Crossref/arXiv metadata, five bibliographic inaccuracies in the previous submission were caught and corrected in `## Sources`:
1. `arXiv:1508.00886` (CalLat): removed erroneously listed `R. A. Briceño` from the author list (acknowledged only, not a co-author) and added DOI `10.1016/j.physletb.2016.12.024`.
2. `arXiv:1305.4903` (Briceño–Davoudi–Luu): corrected page number `114507` $\to$ `034502` (`Phys. Rev. D 88, 034502 (2013)`).
3. `arXiv:2006.06999` (Suzuki et al.): corrected journal `PTEP 2021, 013B03 (2021)` $\to$ `Phys. Rev. D 102, 034508 (2020)`.
4. `arXiv:2311.05086` (Muralidhara–Gardner): corrected journal `Phys. Lett. B 855, 138810 (2024)` $\to$ `Phys. Lett. B 849, 138428 (2024)`.
5. `arXiv:2603.28517` (Black et al.): updated with published reference `Phys. Rev. D 114, 094503 (2026)`, DOI `10.1103/47j9-h8s5`.
