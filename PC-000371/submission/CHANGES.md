# Revision Log Addressing Reviewer Requests on Issue #11548 (PC-000371)

This document lists each numbered reviewer request from Issue `#11548` (2026-12-28) and details the exact mathematical, numerical, and textual revisions made across [SOLUTION.md](file:///workspace/submission/PC-000371/SOLUTION.md) and [verify.py](file:///workspace/submission/PC-000371/verify.py), together with additional citation corrections found during our full primary-source re-audit.

---

## Reviewer Request 1: Correct or restrict the speckle sign corollary (Section 3.1, Result 3, and Elimination Matrix row 7)

**Reviewer critique:** Equal unweighted means of $|\nabla\ln A|^2$ and $|\nabla\phi|^2$ do not remove the second term in the IBP identity, which is weighted by $P(I)$. For $k=1$, $x\in[0,2\pi)$ periodic, $w=(1+\tanh(6\cos x))/2$, $\ln A = 3(2w-1) + 0.3 w\cos 20x$, $\phi \propto (1-w)\cos 20x$ scaled to equal unweighted means, and $P = I^{0.05}$, $\langle P\,\delta k\rangle/\langle P\rangle \approx +3.3$. Either state and justify a sufficient assumption on the field for Parker's beam or bound that term.

**How addressed:**
1. **Reproduced the counterexample in [verify.py](file:///workspace/submission/PC-000371/verify.py) (Module 3A) and documented it explicitly in [SOLUTION.md](file:///workspace/submission/PC-000371/SOLUTION.md) (Section 3.1):**
   - With $c = 0.569357$ giving $\langle|\nabla\ln A|^2\rangle = \langle|\nabla\phi|^2\rangle = 30.7780$, $P(I) = I^{0.05}$ yields $T_1 = -1.6123$, $T_2 = +4.9462$, and $\langle P\,\delta k\rangle/\langle P\rangle = +3.3339 > 0$ (matching the reviewer's $\approx +3.3$).
   - Removed the erroneous claim that "developed speckle ($\langle|\nabla_\perp\ln A|^2\rangle = \langle|\nabla_\perp\phi|^2\rangle$)" eliminates $T_2$ for any monotonic $P'(I)\ge 0$.
2. **Derived the second algebraically equivalent form (IBP-2) and established three complementary rigorous conditions/bounds:**
   - **Condition 1 (Unconditional, distribution-free super-square-root sign theorem):** Rewriting the exact IBP identity as
     $$\langle P(I)\,\delta k_{\rm rel}\rangle = \frac{1}{k^2}\left\langle\left(\frac{1}{2}P(I) - I P'(I)\right)|\nabla_\perp\ln A|^2\right\rangle - \frac{1}{2k^2}\left\langle P(I)|\nabla_\perp\phi|^2\right\rangle$$
     proves $\langle P\,\delta k_{\rm rel}\rangle \le 0$ for *every* smooth periodic/localized scalar paraxial field (zero statistical assumptions) whenever $I P'(I)/P(I) \ge 1/2$ across the field support. Verified on the reviewer's own counterexample field: $\langle P\,\delta k\rangle/\langle P\rangle$ flips from $+0.0338$ ($p=0.49$) to $-0.1813$ ($p=0.50$, $U_1 \equiv 0$) and $-9.5908$ ($p=1.00$). Evaluated on Parker's exact Floquet Bloch survival $P_{125}(U_0)$, $d\ln P_{125}/d\ln U_0 \ge 1/2$ holds for all $U_0 \le 14.58\,E_r$ ($P_{125} \le 0.9497$), covering Parker's $I_c = 0.85 \pm 0.05\,I_0$ ($U_0 \approx 13.0 \pm 0.8\,E_r$) regime, with explicit caveats for saturated beam cores ($U_0 > 14.58\,E_r$) or single-photon scattering loss.
   - **Condition 2 (Exact conditional symmetry for circularly symmetric complex Gaussian Rician/Rayleigh speckle):** Using $|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2 = \operatorname{Re}[(\nabla_\perp E)^2 / E^2]$, for a uniform coherent carrier plus stationary, zero-mean, zero-tilt circularly symmetric complex Gaussian scattered field $E = E_0 + E_s$ (Goodman's model for stray-light reflections/dust scattering traced in Parker Supp. Sec. 4B), $\nabla_\perp E_s$ is independent of $E_s$ with $\mathbb{E}[(\nabla_\perp E_s)^2] = 0$, proving $\mathbb{E}[|\nabla_\perp\ln A|^2 - |\nabla_\perp\phi|^2 \mid I] \equiv 0$ for all $I>0$ and $\mathbb{E}[T_2] = 0$ for *every* $P(I)$ (verified numerically in `verify.py` across 40 realizations at $\sigma_s \in \{0.005, 0.05, 0.20\}$ with $P=I^{0.05}$, $|z| \le 0.99$, plus Fresnel propagation checks showing mixing for $z \gg k l^2$ vs. positive transients at $z \lesssim k l^2$). Explicitly noted the macroscopic carrier background $(\nabla_\perp E_0)^2$ and the near-field deterministic aberration caveat.
   - **Condition 3 (Distribution-free quantitative upper bound on positive Bloch speckle shift):** Dropping both Conditions 1 and 2 (allowing adversarial $\nabla_\perp\phi \equiv 0$ and flat saturated $P' \equiv 0$), Eq. (IBP-2) bounds stationary weak-speckle positive Bloch bias under Parker's CCD limit $|r_{I,\rm filt}^{(2)}|\le 2.44\times 10^{-9}\,\mu\text{m}^{-2}$ to $f_B\cdot\frac{|r_{I,\rm filt}^{(2)}|}{8 k_{\rm Cs}^2}\frac{T_{\rm Bloch}(l)}{T_{\rm box}(l)} \le +0.0066\ \text{ppb}$ ($l \ge 15\,\mu\text{m}$), $+0.0140\ \text{ppb}$ ($l = 10\,\mu\text{m}$), and $+0.0535\ \text{ppb}$ ($l = 5\,\mu\text{m}$), with the explicit $1/f_{\rm surv}$ caveat for adversarially segregated fields.
3. **Updated Result 3, Section 3.1, and Elimination Matrix Row 7** to reflect these exact restricted conditions and quantitative bounds (before: "Strictly $\delta\alpha \le 0$ — Excluded by exact IBP Sign Theorem"; after: "$\delta\alpha \le 0$ under Cond. 1 ($U_0\le 14.58\,E_r$) or Cond. 2 (Rician); Cond. 3 adversarial positive bound $\le +0.0066\ \text{ppb}$ ($l\ge 15\,\mu\text{m}$), $\le +0.0535\ \text{ppb}$ ($l=5\,\mu\text{m}$)").

---

## Reviewer Request 2: Withdraw claim of independently confirming Morel's speckle correction; fix relative vs. absolute survival and unsourced $\eta = 0.98$ (Result 3, Section 3.2, Matrix row 8, Comparison)

**Reviewer critique:** Withdraw the statement that Morel's speckle correction is independently confirmed (or derive it from independent inputs): the normalization came from Morel's own $1\ \text{ppb}$ reduced-intensity test, the $40\%$ atom loss there was read as absolute survival $0.60$, and the operating value $\eta = 0.98$ was unsourced (giving $-0.084\ \text{ppb}$ at $\eta = 0.95$), so the $\eta \ge 0.96$ bound and matrix row 8 need a justified range of $\eta$.

**How addressed:**
1. **Explicitly withdrew all claims of "independent confirmation"** in Result 3, Section 3.2, Elimination Matrix Row 8, Comparison with known results, and `verify.py` Module 3B. Stated clearly that scaling from Morel's own Extended Data Fig. 4b test ($-1.0\ \text{ppb}$ in $h/m$ at $50\%$ intensity) is an internal scaling sensitivity analysis, not an independent derivation.
2. **Corrected the relative-vs.-absolute survival interpretation and sourced $r_{0.9}$ directly from Extended Data Fig. 4b:**
   - Noted verbatim from Morel Methods p. 9 and Extended Data Fig. 4b that the y-axis is `Relative number of atoms` normalized to $1.0$ at $I/I_{\max} = 1.0$, giving $N(0.5)/N(1.0) = 0.60$ and $r_{0.9} \equiv N(0.9)/N(1.0) \approx 0.96\text{--}0.975$ (studied across $r_{0.9}\in[0.95, 0.98]$), while absolute $\eta_{\max} = \eta(1.0) \le 1$ is unreported.
   - Applied proper differential calibration $\Delta_{\rm obs} = \delta\alpha(0.5) - \delta\alpha(1.0) = -0.50\ \text{ppb}$ in the uniform-beam Bade–Stein model across $\eta_{\max} \in [0.50, 1.00]$ and $r_{0.9}\in[0.95, 0.98]$. Reproduced $-0.0843\ \text{ppb}$ at $(\eta_{\max}=1, r_{0.9}=0.95)$ and $-0.0384\ \text{ppb}$ at $(1, 0.98)$, and explicitly showed that unknown $\eta_{\max} < 1$ widens the uniform-beam shift to $-0.426\ \text{ppb}$ ($\eta_{\max}=0.80$) and $-1.161\ \text{ppb}$ ($\eta_{\max}=0.50$) — proving uniform-beam Bade–Stein alone cannot tightly bound Morel's bias without sourcing $\eta_{\max}$.
3. **Replaced the unsourced $\eta \ge 0.96$ claim with two physically justified analyses verified in `verify.py` (Module 3B-ii & 3B-iii):**
   - *Normalization-invariant radial-beam scaling:* Using the exact identity $S_{\rm Bloch}(I_0) = \langle I_{\rm bg} P'(I_{\rm bg})\rangle/\langle P(I_{\rm bg})\rangle = d\ln N_{\rm rel}/d\ln I_0$ (in which unknown $\eta_{\max}$ cancels identically) fitted to the shape of Extended Data Fig. 4b ($N_{\rm rel}(0.5)=0.60, N_{\rm rel}(0.9)=r_{0.9}\in[0.95,0.98]$; checking $N_{\rm rel}(0.7), N_{\rm rel}(0.8)$) yields implied $\eta_{\max}\in[0.582, 0.952]$ and differential operating-point shifts of **$-0.353$ to $-0.052\ \text{ppb}$** (multiplicative) or **$-0.149$ to $-0.028\ \text{ppb}$** (additive) — $3.3\text{--}6\times$ below $1.166\ \text{ppb}$ across the full $r_{0.9}\in[0.95,0.98]$ range ($[-0.191, -0.028]\ \text{ppb}$ for $r_{0.9}\ge 0.96$).
   - *Independent Config A vs. Config D Floquet threshold cross-check:* Computed exact $50\%$ Landau–Zener thresholds $U_c(A) = 21.97\,E_r$ ($N_B=500, \tau_{\rm osc}=12\,\mu\text{s}$) vs. $U_c(D) = 15.13\,E_r$ ($N_B=250, \tau_{\rm osc}=24\,\mu\text{s}$), ratio $0.689$. This predicts a $32.7\text{--}70.6\%$ bias reduction in Config D ($0.38\text{--}0.82\ \text{ppb}$ difference if a $-1.166\ \text{ppb}$ bias existed in Config A), disfavored by the $\sim 0.15\ \text{ppb}$ consistency across all four configurations in Morel Fig. 3c (while noting the longitudinal-averaging caveat).
4. **Updated Matrix Row 8** from `"Excluded ([-0.070, -0.021] ppb, >16x too small)"` to `"Tightly constrained, NOT independently confirmed"` with the full sensitivity ranges and explicit caveats.

---

## Reviewer Request 3: Fix the citation `Zhong et al. Eqs. (309, 316-317)`

**Reviewer critique:** The arXiv version of Zhong *et al.* (`1901.03487`) has only equations (1) to (7), and the gravity-gradient brackets appear in Eq. (6).

**How addressed:**
- Downloaded and inspected both the compiled PDF (`arXiv:1901.03487v1`) and the LaTeX source (`main.tex`), confirming that equations (1)–(7) are the only equations and that the previous submission had inadvertently cited the LaTeX source line numbers (`309` for Eq. (5) and `316–317` for Eq. (6)).
- Fixed every occurrence in [SOLUTION.md](file:///workspace/submission/PC-000371/SOLUTION.md) (Result 2, Section 2.2, Verification output, Comparison with known results) and [verify.py](file:///workspace/submission/PC-000371/verify.py) (docstring, Module 2B comments/output, Module 5 summary) to **Zhong *et al.* (2020, `arXiv:1901.03487`) Eqs. (5)–(6)** (specifically **Eq. (6)** for the $C_{BD,T}$ gravity-gradient brackets).

---

## Additional Primary-Source Citation Fixes Identified During Re-Audit

While auditing all primary-source LaTeX/PDF files, we caught and fixed three additional citation defects carried over from the previous submission:
1. **Parker *et al.* (2016, `arXiv:1609.06344`):** Fixed `Eq. 98` (which was also a LaTeX line number in `pulseShapeBraggv7.tex`) to **Eq. (3)**, and fixed `Fig. 3` (which is the Stark-compensation contrast plot) to **Fig. 4 & Table I** (where $\Omega_0 = 7.81\,\omega_r$ at $\tau = 14.5\,\mu\text{s}$ appears) in both `SOLUTION.md` and `verify.py`.
2. **CODATA 2022 (`Rev. Mod. Phys.` 97, 025002, 2025; `arXiv:2409.03787`):** Replaced raw LaTeX table labels (`tab:rmass20`, `tab:ccpdata`, `tab:anomaly`, and LaTeX line numbers) with their actual table numbers **Tables I, XVI, and XXIII**.
3. **Parker *et al.* (2018, `arXiv:1812.04130`):** Clarified supplementary page numbering (`Supp. p. 6 / arXiv PDF p. 21`, `Supp. p. 7 / arXiv PDF p. 22`, `Supp. p. 9 / arXiv PDF p. 24`) and corrected a comment in `verify.py` referencing `Parker (2018) Fig. 1` to **Fig. 2**.
