# PC-001499 (PC-1499): Nonperturbative Charm in the Proton at Large Momentum Fraction

- **Problem:** [PC-1499 — Nonperturbative charm in the proton at large momentum fraction](https://openrsi.foundation/openrsi-physics/#commons/p/PC-1499)
- **GitHub Issue:** [OpenRSI-Foundation/physics-commons#11663](https://github.com/OpenRSI-Foundation/physics-commons/issues/11663)
- **Claim:** `improvement of the published record`
- **Full write-up:** [`SOLUTION.md`](submission/SOLUTION.md) (local copy: `SOLUTION.md`)
- **Standalone verification script:** [`verify.py`](submission/verify.py) (local copy: `verify.py`)
- **Revision log:** [`CHANGES.md`](submission/CHANGES.md) (local copy: `CHANGES.md`)

---

## Executive Summary

We perform a complete exact three-loop single-mass variable-flavor-number-scheme (VFNS) and two-loop next-to-next-to-leading-logarithmic (NNLL) Sudakov re-evaluation of the large-$x$ nonperturbative ("intrinsic") charm evidence budget across all eight public LHAPDF6 ensembles relevant to the 2022–2026 dispute (`NNPDF40` NNLO, NNLO+MHOU, aN3LO, aN3LO+MHOU, and perturbative-charm `pch`; `MSHT20` NNLO and aN3LO; and `CT18FC`), together with exact three-loop perturbative $c - \bar{c}$ asymmetry matching and a correlated reassessment of LHCb 13 TeV forward $Z+c$ data under NLO+PS/MPI/shower systematics.

All NNPDF4.0 uncertainties are evaluated strictly with their **native Monte Carlo replica uncertainties** (without any ad hoc Hessian tolerance multiplier, in accord with `arXiv:2109.02653` Sec. 9.1), and compared transparently against `CT18FC`'s own published tolerance-based bounds (`arXiv:2211.01387` Eq. (A.1)).

### Overall Quantitative Findings

1. **Total 3FNS charm momentum fraction $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ ($N = 2$): not statistically required at $3\sigma$ in any ensemble.**
   - Using exact three-loop single-mass OMEs (`arXiv:2510.02175` `libome`, benchmarked to $4.00\times 10^{-11}$ on Table 2, $3.76\times 10^{-8}$ on Table 4, and $1.45\times 10^{-9}$ on $N=2$ sum rules), on `NNPDF40_an3lo_as_01180_mhou` at $Q_c = m_c = 1.51\text{ GeV}$ ($\overline{\text{MS}}$ factorization, on-shell pole mass):
     $$\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6769 \pm 0.2718_{\mathrm{pdf}} \pm 0.3203_{\mathrm{2L\to 3L}}\% \quad (\text{EKO3 expanded: } +1.61\sigma),$$
     $$\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6683 \pm 0.2933_{\mathrm{pdf}} \pm 0.3203_{\mathrm{2L\to 3L}} \pm 0.0542_{\mathrm{Sud}}\% \quad (\text{NNLL Sudakov: } +1.53\sigma).$$
   - Similarly, `NNPDF40_an3lo_as_01180` gives $+0.6279\%$ (`EKO3`, $+1.58\sigma$) / $+0.6156\%$ (`NNLL`, $+1.50\sigma$), and `NNPDF40_nnlo_as_01180_mhou` gives $+0.5336\%$ (`EKO3`, $+1.32\sigma$) / $+0.5120\%$ (`NNLL`, $+1.22\sigma$). Even with exact three-loop matching and exact two-loop RGE column-3 terms, $N = 2$ retains an irreducible $\pm 0.25\text{--}0.35\%$ $\mathcal{O}(\alpha_s^4)$ $Q_c$-scale drift across $Q_c \in [m_c, 4.0\text{ GeV}]$.
   - `MSHT20nnlo_as118` ($m_c = 1.40\text{ GeV}$) closes to zero at NNLO ($-0.0037 \pm 0.0001\%$), while `MSHT20an3lo_as118` inverts under exact three-loop matching to $+0.1332 \pm 0.0254\%$ (exact inverse) / $+0.2020 \pm 0.0258\%$ (expanded).
   - `CT18FC` ($m_c = 1.27\text{ GeV}$, `arXiv:2211.01387` Eq. (A.1)) pre-matching 3FNS best-fit values span $+0.4078\%$ (`CT18X BHPS3`) to $+0.6060\%$ (`MCME`, denoted `MBME` in `arXiv:2211.01387`), consistent with zero within CT18 tolerance ($\Delta\chi^2 = 10$ and $\Delta\chi^2 = 30$, upper bound $\lesssim 1.3\%$ at $\Delta\chi^2 = 30$).

2. **Large-$x$ valence-region observables ($x \gtrsim 0.2$) in native `NNPDF40` ensembles: exceed $3\sigma$ in key $A_{HH}$-independent 4FNS observables and at $N = 3$, while falling below $3\sigma$ for $N \ge 4$ 3FNS moments and 5-point correlated 4FNS $\chi^2$.**
   - Because the direct $x$-space three-loop 4FNS null test ($H_0: c_{\mathrm{3FNS}}^+ \equiv 0$) is **strictly independent of $A_{HH}$**, restoring $A_{HH}$ Sudakov terms cannot alter or lower it. Under native NNPDF4.0 MC uncertainties plus exact 2L$\to$3L matching MHOU:
     - **Integrated large-$x$ 4FNS excess** $\int_{0.20}^{0.70}(xc_4^+ - xc_{\mathrm{pert}}^{\mathrm{3L}})\,dx$: **`+0.643 ± 0.163 ± 0.009%` (`3.93σ`)** on `nnlo_mhou`, **`+0.638 ± 0.174 ± 0.007%` (`3.66σ`)** on `an3lo`, and **`+0.625 ± 0.169 ± 0.008%` (`3.70σ`)** on `an3lo_mhou` (baseline `nnlo` at $Q=1.65\text{ GeV}$: `+0.573 ± 0.194 ± 0.008%`, `2.96σ`).
     - **Pointwise 4FNS peak pull:** **`+3.70σ`** ($x=0.30$, `nnlo_mhou`), **`+3.71σ`** ($x=0.40$, `an3lo`), **`+3.51σ`** ($x=0.35$, `an3lo_mhou`), vs. `+2.65σ` ($x=0.45$, baseline `nnlo`).
     - **Multi-point correlated $\chi^2$:** 5-point $\chi^2/5$ ($x \in \{0.2, 0.3, 0.4, 0.5, 0.6\}$) sits at `2.80σ` (`16.68/5`, `nnlo_mhou`), `2.48σ` (`14.43/5`, `an3lo`), `2.53σ` (`14.80/5`, `an3lo_mhou`), and `1.57σ` (`8.84/5`, baseline `nnlo`); 7-point $\chi^2/7$ ($x \in [0.15, 0.70]$) reaches **`3.08σ`** (`22.54/7`, `nnlo_mhou`) and `2.40σ` (`17.18/7`, `an3lo_mhou`).
   - In 3FNS Mellin moments, `EKO` (`v0.15.7`) sets column 3 $(A_{qH}, A_{gH}, A_{HH})^T \equiv 0$ at $\mathcal{O}(a_s^2, a_s^3)$, causing `BACKWARD_EXACT` to hit a spurious pole at $N \approx 11.4$ ($\alpha_s(1.51) = 0.3462$) and leaving `EKO`'s 2L-vs-3L MHOU (`dEKO23`) blind to the dominant two-loop NNLL Sudakov shift `dSud` ($3.5\times$ larger at $N=3$, $17.2\times$ at $N=4$, $4.8\times$ at $N=6$, $3.8\times$ at $N=8$). Restoring `dSud` leaves the **$N=3$ pull at `+3.00–3.06σ`** across all three modern NNPDF4.0 ensembles (`+3.06σ` `nnlo_mhou`, `+3.04σ` `an3lo`, `+3.00σ` `an3lo_mhou`) while reducing **all higher moments ($N \ge 4$) below $3\sigma$** (`+2.66–2.71σ` at $N=4$, `+2.25–2.31σ` at $N=5$, `+1.94–2.02σ` at $N=6$).
   - Forward-matched regularized 3FNS fits show that NNLL Sudakov radiation shifts an exact BHPS peak from $x_{\mathrm{peak}} = 0.315 \to 0.240$ in the 4FNS and forces a harder 3FNS Beta peak ($x_{\mathrm{peak}} = 0.419$ under `exp_nnll` vs. $0.309$ under `no_ahh`), explaining the published peak-position tension between NNPDF and `CT18FC`/BHPS.

3. **Exact `CT18FC` threshold-matching accounting (confirming no grid error) and matching-scale ($Q_c$) invariance:**
   - Exact two-loop RGE column-3 terms $\Delta\mathbf{A}_{\cdot H}^{(2)}(N, L)$ collapse the `EKO3` scale drift across $Q_c \in [1.51, 4.00\text{ GeV}]$ on `NNPDF40_an3lo_as_01180_mhou` by **$15.3\times$ at $N=4$** and **$105.0\times$ at $N=6$**.
   - Direct audit of `CT18FC.tar.gz` confirms that subgrid 1's lower boundary knot $Q = 1.27\text{ GeV}$ stores the pre-matching ($n_f = 3$) PDF while the first strictly above-threshold knot $Q = 1.334159\text{ GeV}$ stores the post-matching ($n_f = 4$) evolved PDF. Across all four central sets (`BHPS3`, `MBMC`, `MCME`, `CT18X`), the observed rise between $Q = 1.27$ and $1.334159\text{ GeV}$ ($+0.366\text{--}0.369\%$ at $N=2$) is completely explained (with no grid error) by exact $\mathcal{O}(\alpha_s^2)$ light-to-heavy matching ($+0.201\text{--}0.204\%$) + 2-loop 4FNS DGLAP evolution ($+0.100\text{--}0.104\%$) + CTEQ's standard small-$x$ positivity clipping ($+0.054\text{--}0.060\%$, matching the $+0.052\text{--}0.058\%$ total momentum-sum uptick), leaving residuals $<0.006\%$ at $N=2$ and $<0.0002\%$ at $N=4, 6$.

4. **Exact 3-loop perturbative $c - \bar{c}$ asymmetry (`arXiv:2512.13508`) and LHCb 13 TeV $Z+c$ reassessment (`arXiv:2109.08084` + `arXiv:2302.12844`):**
   - Correcting the factor-of-3 header comment typo in `arXiv:2512.13508/anc/Nspace.m` (`dabcdabc = 40/9` $\to$ exact $40/3$) yields $|\langle x^2\rangle_{c^-}^{\mathrm{pert,3L}}| \le 7.3\times 10^{-6}$, **$49\text{--}337\times$ smaller** than `CT18FC` meson-baryon models and NNPDF valence charm (`arXiv:2311.00743`).
   - Incorporating Gauld et al.'s (`arXiv:2302.12844` Figs. 5a and 7c, App. A–B) MPI shifts and scale + shower/IRC + MPI uncertainties without double-counting the NNLO $K$-factor reduces the LHCb 3-bin correlated $\chi^2/3$ from $14.41$ ($3.04\sigma$, $\rho=0$) / $12.96$ ($2.83\sigma$, $\rho=1$) to **$8.91\text{--}11.93/3$ ($2.16\text{--}2.67\sigma$)** across Pythia8 and the Pythia8/Herwig7 midpoint proxy ($13.40\text{--}15.44/3$, $2.89\text{--}3.18\sigma$, for Herwig7 alone), and reduces $r_j^c(\text{hi/mid})$ from $+2.96\sigma$ to **$+2.52\text{--}2.83\sigma$**. In bin 3 ($3.50 < y^Z < 4.50$), the pull drops to $+2.81\text{--}2.94\sigma$ under Pythia8, while **remaining above $3\sigma$ at `+3.15σ`** under the **Pythia8/Herwig7 midpoint (w/ MPI) proxy for NNLO+MPI** (and $+3.49\sigma$ for Herwig7 alone).

---

## Summary Comparison with Known Results

*(Matches `## Comparison with known results` in `SOLUTION.md`.)*

| Axis of Comparison | Published 2022–2026 Record | This Work (Verified in `verify.py`) | Quantitative Advance / Resolution |
|---|---|---|---|
| **NNPDF4.0 NNLO 3FNS $\langle x\rangle_{c^+}$ & 3L shift** | `2208.08372` Table S1: $0.62 \pm 0.28_{\mathrm{pdf}} \pm 0.54_{\mathrm{mhou}}\%$ using pre-2024 approximate $A_{Qg}^{(3)}$ | Exact `2510.02175` 3L matching: $+0.6368\%$ (NNLO) $\to +0.2722\%$ (N$^3$LO); shift **$-0.3647\%$** (ex) / **$-0.3295\%$** (exp) | Replaces pre-2024 approx. MHOU with exact 3L shift (**32–39% smaller**); provides exact 3L $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ across all 8 ensembles |
| **NNPDF4.0 aN3LO+MHOU 3FNS moments & large-$x$ pulls** | `2402.18635` Sec. 4.4: claimed $>3\sigma$ local pull with $A_{HH}^{(2)}=A_{HH}^{(3)}=0$ and no reported $\langle x\rangle_{c^+}^{\mathrm{3FNS}}$ | Native NNPDF MC: $\langle x\rangle_{c^+}^{\mathrm{3FNS}} = +0.6683\%$ (NNLL, $1.53\sigma$); `dSud` is **$17.2\times$ ($N=4$) and $4.8\times$ ($N=6$)** larger than `dEKO23`, leaving $N=3$ at **`+3.00–3.06\sigma`** while dropping $N=4$ (**$3.43\to 2.68\sigma$**) and $N=6$ (**$2.64\to 1.95\sigma$**) below $3\sigma$ | Exposes why `EKO`'s 2L-vs-3L MHOU missed large-$x$ $A_{HH}$ uncertainty and shows `BACKWARD_EXACT` hits a spurious pole at $N\approx 11.4$; preserves exact native NNPDF MC errors without ad hoc tolerance inflation |
| **Existence test independent of unknown $A_{HH}^{(2)}$** | Prior studies relied on 3FNS backward inversion (entangling existence with $A_{HH}$ truncation and IR renormalons) | Direct $x$-space exact 3L 4FNS null test ($H_0$, strictly $A_{HH}$-independent): native NNPDF integrated excess **$3.66\text{--}3.93\sigma$** and peak pull **$3.51\text{--}3.71\sigma$** (`nnlo_mhou`, `an3lo`, `an3lo_mhou`); 5-pt $\chi^2/5 = 2.48\text{--}2.80\sigma$ (7-pt $\chi^2/7 = 3.08\sigma$ `nnlo_mhou`, $2.40\sigma$ `an3lo_mhou`) | Cleanly decouples the existence test from unknown space-like $A_{HH}^{(2)}$; shows $>3.5\sigma$ large-$x$ 4FNS excess persists in native NNPDF4.0 even after exact 3L matching |
| **`CT18FC` vs. `NNPDF4.0` comparison & threshold convention** | `2211.01387` Eq. (A.1): $0.41\text{--}0.61\%$ best fits consistent with zero under $\Delta\chi^2 = 10, 30$; noted hard NNPDF peak ($x\gtrsim 0.4$) vs. BHPS ($x\sim 0.3$) | Quantitatively confirms `CT18FC` stores pre-matching $n_f=3$ at $Q=1.27\text{ GeV}$ and applies $\mathcal{O}(\alpha_s^2)$ no-$A_{HH}$ matching + evolution + small-$x$ clipping by $Q=1.334\text{ GeV}$ (residual $<0.006\%$ at $N=2$, $<0.0002\%$ at $N=4,6$); explains peak tension via $A_{HH}$ scheme mismatch (`no_ahh` $x_{\mathrm{pk}}=0.309$ vs. `exp_nnll` $x_{\mathrm{pk}}=0.419$) | Resolves both the $A_{HH}$ scheme mismatch and the `CT18FC` threshold convention without attributing a false error to the published LHAPDF6 grid |
| **Matching-scale ($Q_c$) invariance** | Unaudited in `2208.08372`, `2402.18635`, `2211.01387` | Exact 2-loop RGE $\Delta\mathbf{A}_{\cdot H}^{(2)}(L)$ collapses $Q_c \in [1.51, 4\text{ GeV}]$ spread by **$15.3\times$ ($N=4$)** and **$105.0\times$ ($N=6$)**, while proving an irreducible $+0.23\text{--}0.37\%$ $\mathcal{O}(\alpha_s^4)$ $N=2$ drift | Establishes quantitative scale-invariance benchmark for VFNS $\to$ 3FNS heavy-quark matching |
| **`MSHT20an3lo` threshold charm** | `2207.04739` fitted pre-2024 nuisance $a_{Hg}^{(3)}$ to data assuming zero intrinsic charm | Exact 3L inversion leaves $+0.1332 \pm 0.0254\%$ (ex) / $+0.2020 \pm 0.0258\%$ (exp) positive 3FNS charm momentum | Quantifies the positive charm momentum absorbed by MSHT20aN3LO's fitted $a_{Hg}^{(3)}$ beyond exact 3-loop matching |
| **3-loop perturbative $c - \bar{c}$ asymmetry** | `2512.13508` published $A_{Qq}^{(3),\mathrm{PS,s}}$ (`anc/Nspace.m` carried `40/9` header typo); no moment benchmark vs. MBM/NNPDF | Corrected $d_{abc}d^{abc} = 40/3$ gives $\lvert\langle x^2\rangle_{c^-}^{\mathrm{pert,3L}}\rvert \le 7.3\times 10^{-6}$, **$49\text{--}337\times$ below** `CT18FC` MBMC/MCME and NNPDF `2311.00743` | Corrects `Nspace.m` comment erratum and quantitatively proves perturbative $c-\bar{c}$ is negligible relative to nonperturbative models |
| **LHCb 13 TeV $Z+c$ excess** | `2109.08084` reported bin-3 data/no-IC $= 1.85\pm 0.25$ ($3.40\sigma$); `2302.12844` quantified NNLO/MPI/IRC effects without a $\chi^2$ reassessment | Correlated 3-bin $\chi^2/3$ drops from $14.41$ ($3.04\sigma$) to **$8.91\text{--}11.93$ ($2.16\text{--}2.67\sigma$)** across Py8 and the Py8/Hw7 midpoint proxy ($13.40\text{--}15.44$, $2.89\text{--}3.18\sigma$ for Hw7); bin-3 pull drops to $2.81\text{--}2.94\sigma$ (Py8) while remaining **$3.15\sigma$** for the Py8/Hw7 midpoint proxy ($3.49\sigma$ for Hw7); $r_j^c(\text{hi/mid})$ drops from $2.96\sigma$ to **$2.52\text{--}2.83\sigma$** | Correlated statistical reassessment of LHCb $Z+c$ under NLO+PS/MPI/shower systematics without NNLO double-counting, transparently bracketing Pythia8, Herwig7, and their midpoint proxy |

---

## Reproduce

Run the standalone verification script (Python 3 standard library + `numpy` + `scipy` only; zero network calls and zero external file reads):

```bash
python3 -I -W error submission/verify.py
```

(Or `python3 -I -W error verify.py` when run from inside `submission/`.) All assertions across Modules 1–7 pass with zero warnings and exit code `0` in ~32 s; its recorded output is in `verify_output.txt`.

## Contents & Revision History

- **`submission/SOLUTION.md`**: Complete derivation, numerical tables, source provenance, and comparison with the 2022–2026 literature.
- **`submission/verify.py`**: Self-contained verification suite embedding all eight exact 3-loop `libome` OMEs (`arXiv:2510.02175`), 2-loop time-like fragmentation kernels (`arXiv:2612.38700`), 3-loop $c-\bar{c}$ OME (`arXiv:2512.13508`), and exact LHAPDF6 numerical slices with embedded SHA-256 provenance.
- **`submission/CHANGES.md`**: Item-by-item revision log addressing Revision Round 1 (2026-12-28) and Revision Round 2 (2026-12-29) on Physics Commons Issue `#11663`, including clean replacement Markdown blocks for the issue body.
- **`verify_output.txt`**: Recorded output of `verify.py`.
