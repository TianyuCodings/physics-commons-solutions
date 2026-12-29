# Revision Summary for Physics Commons PC-000162 (Issue #11410)

All numbered reviewer requests on GitHub Issue `#11410` have been addressed in full in `SOLUTION.md` and `verify.py`, verified against primary-source arXiv LaTeX/figure files and re-executed cleanly from `/tmp` (`exit code 0`, `88.53 s`).

---

## Response to Reviewer Request 1 (Full Intermediate-Window Baseline & Agreement Scope)

> *"1. Please correct or source the full intermediate-window comparison: verify.py hard-codes a BaBar value of 231.9(1.1), whereas Davier et al. (arXiv:2312.02053, Fig. 12) give 230.8 ± 1.1 ± 1.0 for BaBar, and adding your shift of 3.42 to that gives about 234.2, roughly 1.1σ below BMW/DMZ-26 and 1.3σ below WP25 rather than 0.59σ and 0.79σ, so the statement of agreement within 1σ across all windows needs revising (your light-quark-connected values do not use this input)."*

### What Was Changed
1. **Replaced unsourced `231.9(1.1)` and `0.6` in `verify.py` (`[C4]`) with the primary-source DHLMZ Fig. 12 value:**
   - Direct inspection of Davier, Hoecker, Lutz, Malaescu, and Zhang (`arXiv:2312.02053`, Fig. 12 `figures/amu_win_comp.pdf`) and Boccaletti et al. (`arXiv:2407.10913v2`, `main.tex` lines 320–336 & `values.tex` lines 70–73) confirms that the published BaBar-2009 full QCD+QED intermediate-window value is
     $$a_\mu^{\mathrm{win}}(\text{BaBar-2009}) = (230.8 \pm 1.1_{\pi\pi} \pm 1.0_{\text{non-}\pi\pi})\times 10^{-10} = 230.80(1.49)\times 10^{-10},$$
     which directly reproduces BMW/DMZ-26's published $3.5\sigma$ tension ($-3.45\sigma$ vs `236.29(57)`) and gives $-3.73\sigma$ vs WP25 (`236.58(43)`). The previously hard-coded `231.9(1.1)` and non-$\pi\pi$ error `0.6` were unsourced and have been removed.
2. **Recomputed the full intermediate-window shift and tensions in `verify.py` (`[C4]`) and `SOLUTION.md`:**
   - Adding our BaBar-2026 minus BaBar-2009 shift $\Delta W = +3.4207\times 10^{-10}$ (`+3.42`) to `230.8` and replacing BaBar-2009's $\pm 1.1_{\pi\pi}$ with BaBar-2026's $\pm 1.41_{\pi\pi}$ (stat $0.87$, syst $0.98$, $\pm 15\%/\text{GeV}$ shape $0.51$) while keeping DHLMZ's $\pm 1.00_{\text{non-}\pi\pi}$ gives:

| Quantity (Full QCD+QED $W$, $0.4\text{–}1.0\text{ fm}$, $\times 10^{-10}$) | Previous Submission (unsourced `231.9`, err `0.6`) | Revised Submission (`2312.02053` Fig. 12: `230.8 ± 1.1 ± 1.0`) |
| :--- | :---: | :---: |
| BaBar-2009 baseline | `231.9(1.1)` | `230.80 ± 1.10 ± 1.00 = 230.80(1.49)` ($-3.45\sigma$ BMW, $-3.73\sigma$ WP25) |
| **BaBar-2026** (shifted, with $\pm 15\%/\text{GeV}$ shape err) | `235.32(1.53)` | **`234.22 ± 1.41 ± 1.00 = 234.22(1.73)`** |
| **BaBar-2026** tension vs BMW/DMZ-26 `236.29(57)` | `-0.59σ` | **`-1.14σ`** (`-1.19σ` without shape err, `234.22(1.65)`) |
| **BaBar-2026** tension vs WP25 `236.58(43)` | `-0.79σ` | **`-1.33σ`** (`-1.38σ` without shape err, `234.22(1.65)`) |
| BaBar-2009+2026 (shifted, $\Delta W = +1.324$) | *(not reported)* | `232.12 ± 1.22 ± 1.00 = 232.12(1.58)` (`-2.48σ` BMW, `-2.72σ` WP25) |
| CMD-3 reference (`2312.02053` Fig. 12) | *(not printed)* | `234.20 ± 1.20 ± 1.00 = 234.20(1.56)` (`-1.26σ` BMW, `-1.47σ` WP25) |

3. **Revised the agreement claim across `Result`, `Which open part`, `Derivation`, `Verification`, and `Comparison`:**
   - Removed the claim of "$<1\sigma$ agreement across all Euclidean windows."
   - Clearly separated the **light-quark-connected (`lqc`) windows** (using Benton et al. `arXiv:2411.06637`, unaffected by the DHLMZ full-window baseline, where BaBar-2026 agrees within $<1\sigma$ of WP25 [`-0.9σ`, `-0.6σ`, `+0.2σ`, `+0.2σ`] and BMW/DMZ-26 [`-0.37σ`, `-0.59σ`, `+0.50σ`, `+0.20σ`]) from the **full QCD+QED intermediate window** (where BaBar-2026 reduces the tension from $3.5\sigma / 3.7\sigma$ to **$-1.14\sigma$ below BMW/DMZ-26 and $-1.33\sigma$ below WP25**, closely matching CMD-3's $-1.26\sigma / -1.47\sigma$ in the same DHMZ19 non-$\pi\pi$ baseline).

---

## Response to Reviewer Request 2 (Narrowing Two Conclusions & ISR Template Test)

> *"2. Please narrow two conclusions in SOLUTION.md: your own table shows that non-negative changes entirely outside 0.6–1.0 GeV can fit the windows (χ²_min = 0.00 for WP25, 0.11 for BMW/DMZ-26), so localisation holds only if changes of at least about 9% elsewhere are judged implausible, and the few templates tested cannot prove that no single mechanism reconciles the data (the quoted ISR Δχ² of 0.0–0.2 comes from adding the term to a constant offset, not from testing it alone)."*

### What Was Changed

#### 2a. Narrowed $\rho$-Region Localization to an Explicit Conditional Trade-Off
- **Removed** unconditional localization claims (*"Exact Sign-Unrestricted Primal–Dual Localization to the $\rho$-Resonance Region $[0.6, 1.0]\text{ GeV}$"*, *"Rigorously localizes..."*) across `Result`, `Which open part`, `Derivation`, and `Comparison`.
- **Stated up front** that Theorem 1 proves non-negative cross-section modifications ($\Delta R \ge 0$) supported *entirely outside* $[0.6, 1.0]\text{ GeV}$ (`NO-RHO`) **do fit** the Euclidean windows ($\chi^2_{\min} = 0.00$, $p = 1.00$ for WP25; $\chi^2_{\min} = 0.11$, $p = 0.998$ for BMW/DMZ-26 4-window; $\chi^2_{\min} = 0.11$, $p = 0.991$ for exact-correlation BMW/DMZ-26 3-window).
- **Scoped localization explicitly as conditional:** localization to $[0.6, 1.0]\text{ GeV}$ holds **only if** fractional modifications outside $[0.6, 1.0]\text{ GeV}$ of at least **$9.48\%$** (WP25) or **$9.10\%$** (BMW/DMZ-26 4-window; **$9.54\%$** on exact-correlation 3-window) at $95\%$ CL for arbitrary-sign shifts—or **$15.41\%$** (WP25) / **$16.19\%$** (BMW/DMZ-26 4-window; **$17.62\%$** 3-window) for strictly non-negative shifts $\Delta R \ge 0$ (new certified LP bound `solve_thm2_nonneg` added in `verify.py`, plus **$52.07\%$** to reach WP25's exact central discrepancy $\chi^2=0$ with $\Delta R \ge 0$, and **$13.77\% / 13.96\%$** signed when pQCD above $1.937\text{ GeV}$ is capped at $\pm 1\%$)—are judged experimentally implausible.
- Added explicit sourcing in `verify.py` (`[D2b]`) noting `arXiv:2311.09523` for `W2 = 93.75(36)` and documenting the modeled `W2` off-diagonal correlations alongside the exact-correlation BMW/DMZ-26 3-window cross-check.

#### 2b. Narrowed Single-Mechanism Conclusion & Separated ISR-Alone vs `c0 + ISR` Tests
- **Withdrew** all claims that our finite set of templates *proves* that *"no single mechanism reconciles the data"* or *"falsifies single-mechanism radiative/analyticity hypotheses"*.
- **Scoped the conclusion strictly to the tested parametric templates:** across our tested library (`1`, linear, $\delta E$, point-like sQED FSR $\frac{\alpha}{\pi}\eta_{2\pi}$, CHS22 $2\gamma$-box $A_{\mathrm{FB}}$, collinear ISR $\ln(1-s/S)$, 1- and 2-term conformal $G_{\mathrm{in}}(0)=1$, and $M_\pi/p_\pi$), no single experiment-independent shape reconciles all datasets, and for `CMD-3 / KLOE12` and `CMD-3 / KLOE10` each tested 1-parameter shape is disfavored relative to a flat multiplicative offset (or requires unphysically large $\kappa_{\mathrm{FSR}} = 5.84\text{--}7.13$). Explicitly noted that this finite template test does **not** exclude more complex detector- and selection-cut-dependent mechanisms (such as topology-dependent `PHOKHARA` NLO/NNLO ISR radiative-tail acceptance biases studied in `arXiv:2312.02053`).
- **Tested ISR $\ln(1-s/S)$ ALONE (1-param) and separately as `c0 + ISR` (2-param) in `verify.py` (`[B4]` & `[B4a]`):**

| Dataset | $\chi^2_{\mathrm{flat}}$ (1p) | **ISR alone** $\chi^2_{\mathrm{ISR}}$ (1p) | **$\Delta\chi^2$ (ISR alone vs flat)** | `c_0 + ISR` $\chi^2$ (2p) | Incremental $\Delta\chi^2_{\mathrm{add}}$ (`c_0 + ISR`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| KLOE08 ($N=60$) | $126.0$ | **$158.0$** | **$+32.0$** | $124.0$ | $+2.02$ |
| KLOE10 ($N=74$) | $72.0$ | **$109.0$** | **$+37.0$** | $71.8$ | $+0.21$ |
| KLOE12 ($N=60$) | $59.9$ | **$88.8$** | **$+28.8$** | $59.9$ | $+0.05$ |
| BESIII ($N=60$) | $38.1$ | **$47.2$** | **$+9.0$** | $31.9$ | $+6.23$ |

---

## Additional Primary-Source Audit Fixes
- Verified all 25 cited arXiv sources directly and corrected minor bibliographic inaccuracies from the prior draft:
  - Fixed author list of `arXiv:2205.12963` (`Lehner, Stoffer, Teubner` rather than `Kronfeld, Kubis, Stamen`).
  - Added explicit citation to Benton et al., Phys. Rev. D 109, 036010 (2024), `arXiv:2311.09523`, as the primary source of KNT19 `W2 = 93.75(36)`.
  - Corrected exact titles/authors of `arXiv:2605.12205`, `arXiv:2607.24642`, `arXiv:2611.04596`, and `arXiv:2612.23140` from their unpacked LaTeX sources.
  - Noted explicitly in `verify.py` and `SOLUTION.md` that BMW/DMZ-26's infinite-volume `HVP^lqc = 659.37(3.74)` is the uncorrelated window sum `SD + W + LD` of the published infinite-volume windows in `arXiv:2407.10913v2`.

---

## Aligned Issue #11410 / Summary Block

> **Updated Result Summary (aligned with `SOLUTION.md` and `verify.py`):**
> Mapping the three published BaBar-2026 $a_\mu^{\pi\pi}$ bands (`arXiv:2611.04596` Table 1: `60.7`, `454.6`, and `10.6 × 10⁻¹⁰` for `0.3–0.5`, `0.5–1.0`, and `1.0–1.4 GeV`) through band-averaged Euclidean-window kernels (with inferred inter-band correlations and a `±15%/GeV` shape uncertainty) gives `SD = 15.44(16)`, `W = 150.00(1.41)`, `W2 = 87.97(87)`, `LD = 360.46(3.83)`, and `VLD = 27.57(63) × 10⁻¹⁰` for `0.3–1.4 GeV` (upward shifts from BaBar-2009 of `+0.38`, `+3.42`, `+2.06`, `+8.90`, and `+1.01`). Substituting these into the Benton et al. (`arXiv:2411.06637`) light-quark-connected decomposition gives `SD^lqc = 47.65(51)` (`-0.9σ`), `W^lqc = 205.80(1.83)` (`-0.6σ`), `LD^lqc = 407.43(4.31)` (`+0.2σ`), and `HVP^lqc = 660.77(5.94)` (`+0.2σ`) × `10⁻¹⁰`—within `1σ` of WP25 (`48.123(83)`, `206.97(41)`, `406.0(4.9)`, `659.5(4.7)`) and BMW/DMZ-26 `lqc` (`-0.37σ` to `+0.50σ`), and close to CMD-3 and τ-based `2π+4π`. For the **full QCD+QED intermediate window**, anchoring to Davier et al. (`arXiv:2312.02053`, Fig. 12: BaBar-2009 `230.8 ± 1.1 ± 1.0 = 230.80(1.49)`) and shifting by `+3.42` gives `234.22 ± 1.41_ππ ± 1.00_non-ππ = 234.22(1.73) × 10⁻¹⁰`, reducing BaBar's `3.5σ` (`3.7σ`) tension to `-1.14σ` below BMW/DMZ-26 (`236.29(57)`) and `-1.33σ` below WP25 (`236.58(43)`)—closely matching CMD-3 (`234.20(1.56)`, `-1.26σ / -1.47σ`) rather than agreeing within `1σ`. Within KLOE, `ln(KLOE12/KLOE08)` on bare cross sections shows a slope of `+5.84 ± 1.58 %/GeV` (shared stat) / `+6.48 ± 2.67 %/GeV` (`+2.43σ`, full non-cancelling syst), while `ln(CMD-3/KLOE12)` is flat (`+4.78 ± 0.83%`, slope `-0.35 ± 2.37 %/GeV`) and disfavors every tested 1-parameter shape template (including ISR `ln(1-s/S)` tested alone: `Δχ² = +28.8` on KLOE12 and `+37.0` on KLOE10; adding ISR to a constant offset reduces `χ²` by only `0.05` and `0.21`), while a joint 4-experiment GLS of CMD-3 against BESIII, CMD-2, SND06, and SND20 (`170` points) yields a common slope of `-11.63 ± 2.12 %/GeV` (`-5.49σ`; `-11.06 ± 2.41` at `ρ_sys = 0.5`). Testing this finite library of templates does not prove that no detector- or cut-dependent single mechanism can reconcile subsets of the data. Finally, while non-negative spectral changes entirely outside `0.6–1.0 GeV` can mathematically fit the Euclidean windows (`χ²_min = 0.00` for WP25, `0.11` for BMW/DMZ-26), certified primal–dual LP bounds show that any outside-ρ reconciliation requires at least a `9.48%` (WP25) / `9.10%` (BMW/DMZ-26 4-win; `9.54%` exact-correlation 3-win) signed modification (`≥ 15.41% / 16.19%` for `ΔR ≥ 0`; `≥ 13.77% / 13.96%` with pQCD held within `±1%`) at `95% CL`, so localization to `0.6–1.0 GeV` holds conditionally on judging such outside-ρ changes implausible.
