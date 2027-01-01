# Revision Summary (`CHANGES.md`) — Issue `#12930` (PC-005521)

Every numbered reviewer request from issue `#12930` has been addressed in full in `SOLUTION.md` and reproduced end-to-end by `verify.py` (`python3 -I -B -W error verify.py`, exit 0 with zero warnings).

---

## Request 1 — Corrected Width Comparison (Table II Fits vs. Asteroid-Mass Widths, Separated from Within-Model Stellar-to-Asteroid Shifts)

### Issue Raised
The previous submission stated that importing Gow et al.'s (`2009.03204` Table II) fits overestimates $\sigma_{\ln M}$ by `23.3%` ($\Delta=2$) and `24.0%` ($\Delta=5$), which actually compared our own compaction-threshold (CT) model at $30\,M_\odot$ ($f_{\rm PBH}=1$) against $10^{19}\,\mathrm{g}$ ($1.012 \to 0.775$ and $2.209 \to 1.679$), rather than integrating Gow et al.'s Table II fits (`0.871` SLN / `0.867` GCC at $\Delta=2$; `2.11` SLN / `1.81` GCC at $\Delta=5$).

### How Addressed
1. **Corrected everywhere** in `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Sec. 4, `## Verification` Suite 4C, and `## Comparison with known results`) and explicitly computed and asserted in `verify.py` (Suite 4C).
2. **Identified the origin of the previous stellar-anchor discrepancy**: Gow et al. (`2008.03289`, `2009.03204`) normalized their LIGO-range benchmark to **$f_{\rm PBH}=2\times 10^{-3}$** ($m_p \approx 35\text{--}41\,M_\odot$, $\nu_p \approx 7.08\text{--}7.20$), whereas our previous stellar anchor used $f_{\rm PBH}=1$ ($30\,M_\odot$, $\nu_p \approx 5.75\text{--}5.97$). At the matching stellar benchmark ($35\,M_\odot, f_{\rm PBH}=2\times 10^{-3}$), CT gives $\sigma_{\ln M} = 0.904$ ($\Delta=2$) and $1.981$ ($\Delta=5$), agreeing within $1.3\text{--}4.4\%$ with Gow et al.'s exact numerical stellar widths ($0.866$ and $1.956$).
3. **Presented BOTH comparisons cleanly and separately**:

| Quantity | Old Claim | **New Exact Value ($\Delta=2$)** | **New Exact Value ($\Delta=5$)** |
|---|---|---|---|
| Integrated Table II SLN $\sigma_{\ln M}$ | *(not quoted)* | **$0.871$** | **$2.110$** |
| Integrated Table II GCC $\sigma_{\ln M}$ | *(not quoted)* | **$0.867$** | **$1.806$** |
| Table II excess over CT Asteroid (`0.775`, `1.679`) | erroneously `23.3%`, `24.0%` | **`+12.4%` (SLN) / `+11.9%` (GCC)** | **`+25.7%` (SLN) / `+7.6%` (GCC)** |
| Table II excess over Gow-TP Asteroid (`0.750`, `1.641`) | *(new)* | **`+16.2%` (SLN) / `+15.7%` (GCC)** | **`+28.6%` (SLN) / `+10.0%` (GCC)** |
| Within-model Gow-TP shift (Stel $f=2\times 10^{-3} \to$ Ast $f=1$) | *(new)* | $0.866 \to 0.750$ (**`-13.4%`**) | $1.956 \to 1.641$ (**`-16.1%`**) |
| Within-model CT shift (Stel $f=2\times 10^{-3} \to$ Ast $f=1$) | *(new)* | $0.904 \to 0.775$ (**`-14.2%`**) | $1.981 \to 1.679$ (**`-15.2%`**) |
| Within-model CT shift (fixed $f=1$: $30\,M_\odot \to 10^{19}\,\mathrm{g}$) | `23.3%`, `24.0%` (mislabeled) | $1.012 \to 0.775$ (**`-23.3%`**, clearly labeled) | $2.209 \to 1.679$ (**`-24.0%`**, clearly labeled) |

---

## Request 2 — Direct Implementation and Asteroid-Mass Evaluation of Gow et al.'s Own Peaks-Theory Method

### Issue Raised
Overturning Gorton & Green's $\Delta=5$ closure previously compared Gow et al.'s peaks-theory fits against our threshold-statistics model (whose $f_{\rm PBH}=1$ stellar anchor already differed in width). The reviewer asked to either rerun Gow et al.'s own published method (BBKS peaks theory with their modified Gaussian window) at asteroid masses, or restrict the reopening claim to our model only.

### How Addressed
We directly implemented **Gow et al.'s exact published peaks-theory + modified Gaussian window method** (`arXiv:2008.03289` Sec. 2, `arXiv:2009.03204` Sec. 2: $W_{\rm G}(k,R) = e^{-(kR)^2/4}$, $K=10$, $C_c=0.25$, $\gamma=0.36$, BBKS traditional peaks theory `G, TP`) in Module 3B and Suite 4 of `verify.py`:

1. **Exact verification against Gow et al.'s published stellar-mass tables** (Suites 4A & 4B):
   - Reproduces `2008.03289` Table I ($M_{H,\mathcal{P}}=4\,M_\odot, f_{\rm PBH}=2\times 10^{-3}$) to $\le 0.21\%$ for `G, TP` ($A = 2.932\times 10^{-3}, 3.785\times 10^{-3}, 8.157\times 10^{-3}, 1.507\times 10^{-2}$ vs. published $2.93\times 10^{-3}, 3.78\times 10^{-3}, 8.14\times 10^{-3}, 1.51\times 10^{-2}$ for $\Delta = 0, 0.3, 1, 2$) and $\le 0.32\%$ for `G, PS`.
   - Reproduces `2009.03204` Table II SLN fit parameters $(\sigma, \alpha)$ at $f_{\rm PBH}=2\times 10^{-3}$ ($m_p=40.8\,M_\odot$ for $\Delta\le 2$, $35\,M_\odot$ for $\Delta=5$) to $\le 0.02$: $(0.55,-2.25)$, $(0.57,-2.05)$, $(0.71,-1.30)$, $(0.97,-0.66)$, $(2.78,+1.40)$ vs. published $(0.55,-2.27)$, $(0.57,-2.07)$, $(0.71,-1.31)$, $(0.97,-0.66)$, $(2.77,+1.39)$.
   - At the stellar anchor, exact Gow-TP also closes `Future-GG24/25` at $\Delta=5$ with $f_{\rm PBH}^{\max} = \mathbf{0.37}$ (bracketing Table II SLN `0.20` and GCC `0.42`).
2. **Rerunning Gow et al.'s exact published method at asteroid masses** ($m_p = 10^{19}\,\mathrm{g}, f_{\rm PBH}=1$; Suites 4B, 4D, 4F):
   - $\sigma_{\ln M}$ at $\Delta=5$ drops from $1.956$ (stellar) to **$1.641$** (asteroid $10^{19}\,\mathrm{g}$), shifting the refitted SLN parameters from $(2.77, +1.39)$ to $(2.02, +0.94)$.
   - **Gow et al.'s own published method reopens the $\Delta=5$ future asteroid-mass window** to **$m_p \in [2.22\times 10^{18},\,4.85\times 10^{18}]\,\mathrm{g}$ with $f_{\rm PBH}^{\max} = 2.2$** (and $f_{\rm PBH}^{\max} = \mathbf{2.55}$ when evaluated self-consistently without shape shifting directly at $m_p = 3.2\times 10^{18}\,\mathrm{g}$, where $\sigma_{\ln M} = 1.630$).
   - **Robustness across all Gow et al. method variants** at $\Delta=5$ asteroid mass (Suite 4F): true BBKS $\mathrm{d}\nu = \mathrm{d}C/\sigma_0$ ($\sigma_{\ln M}=1.583$, $f_{\max}=3.6$), nonlinear $C = C_L - \frac{3}{8}C_L^2$ ($\sigma_{\ln M}=1.640$, $f_{\max}=2.2$), Press–Schechter `G, PS` ($\sigma_{\ln M}=1.677$, $f_{\max}=1.7$), truncated top-hat `TH, TP` ($\sigma_{\ln M}=1.629$, $f_{\max}=2.3$), and even the asteroid-mass refitted SLN $(2.02, +0.94)$ ($\sigma_{\ln M}=1.692$, $f_{\max}=1.2$).
   - **Universal closure criterion verified for Gow-TP** (Suite 5A): Gow-TP Asteroid closes at $\Delta_{\max} = (5.38, 6.80, 7.16, 7.83)$ for Future, +EDGES, Current-2025, and Conservative bounds, corresponding to $\sigma_{\ln M}^{\rm crit} = (1.76, 2.21, 2.32, 2.53)$ — identical to CT $\kappa=2$ and stochastic $\kappa=1$!

---

## Request 3 — Explicit Comparison Against BOTH Gow-GCC (Best Narrow Fit) and Gow-SLN at $\Delta=0.3$ (and $\Delta=0, 1$)

### Issue Raised
The previous submission quoted only the `+71%` upward shift of the lower boundary at $\Delta=0.3$ relative to SLN (`4.86e17 g`), although Gorton & Green (`2403.03839`) and Gow et al. (`2009.03204`) identify GCC as the better fit for narrow peaks ($\Delta\le 0.5$), against which `8.30e17 g` vs. `7.03e17 g` is `~+18%`.

### How Addressed
1. Updated `SOLUTION.md` (`## Result`, `## Which open part`, `## Comparison with known results`) and added Suite 4E in `verify.py` to report **both** GCC and SLN comparisons side-by-side and accurately decompose the attribution:

| Width $\Delta$ | Bound Set | Gow-SLN (g) | Gow-GCC (g) | SLN $\to$ GCC | **CT Asteroid (g)** | **Gow-TP Asteroid (g)** | **Shift vs. GCC (best narrow fit)** | Shift vs. SLN |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| $0.0$ ($\delta$) | Current-2025 | $4.70\times 10^{17}$ | $7.54\times 10^{17}$ | $+60.5\%$ | — | $8.34\times 10^{17}$ | **`+10.6%`** | $+77.5\%$ |
| $0.3$ | Current-2025 | $4.86\times 10^{17}$ | $7.03\times 10^{17}$ | $+44.8\%$ | $8.30\times 10^{17}$ | $8.33\times 10^{17}$ | **`+18.0%` (CT) / `+18.4%` (Gow-TP)** | $+70.9\%$ / $+71.5\%$ |
| $0.3$ | Future-2025 | $7.72\times 10^{17}$ | $9.34\times 10^{17}$ | $+21.0\%$ | $1.03\times 10^{18}$ | $1.04\times 10^{18}$ | **`+10.5%` (CT) / `+10.9%` (Gow-TP)** | $+33.7\%$ / $+34.2\%$ |
| $1.0$ | Current-2025 | $6.25\times 10^{17}$ | $6.77\times 10^{17}$ | $+8.3\%$ | $8.61\times 10^{17}$ | $8.58\times 10^{17}$ | **`+27.3%` (CT) / `+26.7%` (Gow-TP)** | $+37.8\%$ / $+37.2\%$ |
| $1.0$ | Future-2025 | $9.02\times 10^{17}$ | $9.37\times 10^{17}$ | $+3.9\%$ | $1.07\times 10^{18}$ | $1.06\times 10^{18}$ | **`+13.8%` (CT) / `+13.4%` (Gow-TP)** | $+18.2\%$ / $+17.8\%$ |

2. **Revised physical attribution**: At $\Delta=0.3$ (Current-2025), the majority of the `+71%` gap between SLN and the exact calculations (`+44.8%`, $4.86\to 7.03\times 10^{17}\,\mathrm{g}$) is already captured by switching from SLN to the better-fitting GCC power-law form; the remaining **`+18.0%` (CT) / `+18.4%` (Gow-TP)** shift is due to GCC's peak-calibrated low-mass exponent ($\alpha=3.34$) being steeper than the true asymptotic critical-collapse floor ($1/\gamma = 2.778$). At $\Delta=1.0$ (where SLN and GCC fit the peak nearly equally well, while GCC pushes $\alpha$ up to $5.76$), the true critical-collapse floor shifts the Current-2025 lower edge upward by `+27.3%` (CT) / `+26.7%` (Gow-TP) relative to GCC.

---

## Additional Verification & Hygiene Improvements

1. **Updated comparison with prior submission `#12036`**: Reflected `#12036`'s 2026-12-29 revision and acceptance (commit `89e9b98`, using `Voyager18 + INTEGRAL20 + HSC20` without extrapolation, yielding 4/9 allowed benchmarks). Suite 7 reproduces `#12036`'s revised numbers to 3 digits and shows that 2 of its 4 remaining allowed cases (`3e17, s=0.4` and `1e19, s=1.4`) are excluded by updated 2025 Galactic 511 keV bounds (`2406.11949` Erratum).
2. **Numerical hygiene & performance in `verify.py`**:
   - Added `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1` before importing `numpy`/`scipy`.
   - Replaced nested Python loops in spectral-moment integrals with exact strided-BLAS matrix products and exact large-$x$ oscillation-averaged kernels ($x>200$ in `get_variances`, $x>100$ in `build_gs_peak_mf`), removing high-$k$ aliasing (so LN $\Delta=0.3$ leakage slope becomes exact `-4.000`, and GS-Peak $\Delta=5.0$ gives converged $\sigma_{\ln M}=1.673$, `Future = [2.20, 3.39]e18 g`, $f_{\max}=1.4$) and cutting total runtime from `70.0 s` to **`34.7 s`** even with the full Gow et al. peaks-theory suite added.
3. **Audited `## Sources`**: Added `arXiv:2008.03289` (Gow, Byrnes, Cole & Young 2021), corrected the title of `arXiv:2107.00013` (Cheek et al. 2022), and ensured every single entry in `## Sources` was directly opened and verified from primary source files.
