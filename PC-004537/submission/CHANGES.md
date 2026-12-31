# Changes Addressing Reviewers' Requests on Issue #14960 (PC-004537)

**Suggested updated issue title** (addressing Reviewer Request 1 for the title):
`[PC-4537] Solution: Exact dephasing rate G(t,T) in oscillator-bath model corrects a factor 2 in Eq. (22) of arXiv:1806.05556v3; no new measurement`

---

## Request 1: Correct equation and figure references to `arXiv:1806.05556` throughout title, Result, Derivation, and `verify.py`

**What we checked:** Downloaded and inspected both the compiled PDF (`1806.05556.pdf`) and LaTeX e-print source (`article.tex`) of `arXiv:1806.05556v3` (24 Sep 2019; published as *Phys. Rev. A* **100**, 043839 (2019)), verifying every equation and figure number directly.

**Exact changes made:**
- Added an explicit numbering convention statement at the top of `SOLUTION.md` (`## Result`) and `verify.py` (module docstring) stating that all references follow the **`arXiv:1806.05556v3`** preprint numbering.
- Updated every citation across `SOLUTION.md` (Result, Claim, Derivation, Verification, Sources, Comparison with known results) and `verify.py` (docstrings, function names, comments, print headers):

| Item in `arXiv:1806.05556v3` | Previous submission | Revised submission |
| :--- | :--- | :--- |
| Ohmic spectral density $J(\omega)$ & correlation function $C(t, T)$ | Eqs. (12)–(13) | **Eqs. (20)–(21)** |
| Printed dephasing-rate envelope with factor-of-2 error | Eq. (14) (`G_pub_eq14`) | **Eq. (22)** (`G_pub_eq22`) |
| Conduction-band population vs. field-amplitude plot | Fig. 5 | **Fig. 6** |
| TCL2 memory integral (verified unchanged in v3) | Eq. (5) | Eq. (5) |
| Factorization $\gamma_{nm,\mathbf{k}}^{(\alpha)} = G_\alpha F_{nm,\mathbf{k}}^{(\alpha)}$, SBE, EID | (unnumbered) | Explicitly cited as Eqs. (11)–(12), Eqs. (13a)–(13b), Eq. (23) |
| LO-phonon $300\;\mathrm{K}$ envelope, $T=0$ comparison, Fresnel-screened NIR field | Fig. 2(a) | Explicitly cited as Fig. 2(a), Fig. 3, Fig. 5(a) |
| Issue title | `Eq. (14) of 1806.05556` | Updated to `Eq. (22) of arXiv:1806.05556v3` (above) |

---

## Request 2: Include ALL 300 K points from Fig. 4 of `arXiv:1602.05186` in Check 6, update fit coefficients and quoted residual, and state that values were read from the figure

**What we checked:** Downloaded the PDF and LaTeX/figure e-print source of `arXiv:1602.05186v2` (March et al., *ACS Photonics* **4**, 1515 (2017); also corrected the erroneous `Sci. Rep. 6, 39139 (2016)` comment in `verify.py` line 460). Decoded the original source image `Marchfig4.jpg` ($1004\times 1028\;\mathrm{px}$), calibrated the log-$T_2$ y-axis against the major ticks ($10, 100, 1000\;\mathrm{fs}$, decade consistency $0.014\;\mathrm{px}$) and linear $n_{eh}$ x-axis against ticks $0\text{--}7\times 10^{16}\;\mathrm{cm}^{-3}$ (max residual $0.96\;\mathrm{px}$), and performed exact $21\times 25\;\mathrm{px}$ marker template matching with visual overlay verification.

**Findings:** Fig. 4 contains **10** visible $300\;\mathrm{K}$ GaAs markers ($\nabla$, replotted from Hügel et al. 1999) and **6** visible $10\;\mathrm{K}$ GaAs markers ($\Delta$, replotted from Yildirim et al. 2012). The previous submission had silently included only 5 single-representative $300\;\mathrm{K}$ points, omitting 5 visible markers near $50.8\;\mathrm{fs}$, $35.5\;\mathrm{fs}$, $28.4\;\mathrm{fs}$, $24.2\;\mathrm{fs}$, and $23.0\;\mathrm{fs}$.

**Exact changes made:**
- Included **all 10** digitized $300\;\mathrm{K}$ GaAs points and **all 6** digitized $10\;\mathrm{K}$ GaAs points in `verify.py` (Check 6) and `SOLUTION.md` (Result item 4, Derivation Sec. 4, Verification Check 6), with zero silent exclusions.
- Explicitly stated in `SOLUTION.md` and `verify.py` that **all $(n_{eh}, T_2)$ values were read/digitized directly from Fig. 4 of `arXiv:1602.05186v2`** (stating calibration method and typical digitization uncertainty $\sim 0.01\times 10^{16}\;\mathrm{cm}^{-3}$ in $n_{eh}$ and $\sim 1\text{--}2\%$ in $T_2$).
- Reported full OLS uncertainties, $R^2(1/T_2)$, relative RMS residuals in $T_2$, max relative error, nonlinear log-$T_2$ least-squares stability checks, and a transparent $N=9$ sensitivity check (omitting only the single $50.78\;\mathrm{fs}$ point) alongside the plotted solid $300\;\mathrm{K}$ curve from Fig. 4:

| Quantity (GaAs FWM, Fig. 4 of `arXiv:1602.05186v2`) | Previous (`verify.py` / `SOLUTION.md`) | Revised (ALL digitized points) |
| :--- | :--- | :--- |
| $300\;\mathrm{K}$ points included | $N = 5$ (omitted points near 50, 35, 28, 24, 23 fs) | **$N = 10$ (all visible markers):** $(0.274, 43.37)$, $(0.480, 50.78)$, $(0.464, 40.63)$, $(1.089, 35.47)$, $(1.089, 31.13)$, $(2.373, 28.38)$, $(2.373, 26.59)$, $(4.941, 24.24)$, $(4.891, 22.96)$, $(4.891, 21.74)$ |
| $300\;\mathrm{K}$ OLS $\gamma_0$ ($T_{2,0}$) | $0.00917\;\mathrm{fs}^{-1}$ ($109.1\;\mathrm{fs}$) | **$(0.00720 \pm 0.00251)\;\mathrm{fs}^{-1}$ ($138.9\;\mathrm{fs}$)** |
| $300\;\mathrm{K}$ OLS $c$ | $9.609\times 10^{-8}\;\mathrm{fs}^{-1}\,\mathrm{cm}$ | **$(1.0005 \pm 0.0922)\times 10^{-7}\;\mathrm{fs}^{-1}\,\mathrm{cm}$** |
| $300\;\mathrm{K}$ rel RMS residual in $T_2$ ($R^2$) | $1.64\%$ (quoted `< 1.7%`) | **$7.80\%$** ($R^2 = 0.9363$, max $|$err$| = 18.22\%$ at $50.78\;\mathrm{fs}$) |
| $300\;\mathrm{K}$ sensitivity ($N=9$, excl. $50.78\;\mathrm{fs}$ only) | *(not reported)* | $\gamma_0 = (0.00965 \pm 0.00206)\;\mathrm{fs}^{-1}$ ($103.6\;\mathrm{fs}$), $c = (9.277 \pm 0.734)\times 10^{-8}\;\mathrm{fs}^{-1}\,\mathrm{cm}$, rel RMS $= 4.42\%$ (agrees within $1\sigma$ with plotted Fig. 4 curve $\gamma_0 \approx 0.00985$, $c \approx 9.20\times 10^{-8}$) |
| $10\;\mathrm{K}$ points included | $N = 6$ (hand-read rounded values) | **$N = 6$ (pixel-calibrated):** $(0.126, 153.17)$, $(0.225, 137.39)$, $(0.324, 122.56)$, $(0.431, 112.35)$, $(0.497, 112.35)$, $(3.624, 58.82)$ |
| $10\;\mathrm{K}$ OLS $\gamma_0$ ($T_{2,0}$) | $0.00137\;\mathrm{fs}^{-1}$ ($731.2\;\mathrm{fs}$) | **$(0.00108 \pm 0.00025)\;\mathrm{fs}^{-1}$ ($923.3\;\mathrm{fs}$)** |
| $10\;\mathrm{K}$ OLS $c$ | $4.616\times 10^{-8}\;\mathrm{fs}^{-1}\,\mathrm{cm}$ | **$(4.782 \pm 0.129)\times 10^{-8}\;\mathrm{fs}^{-1}\,\mathrm{cm}$** |
| $10\;\mathrm{K}$ rel RMS residual in $T_2$ ($R^2$) | $1.42\%$ | **$2.43\%$** ($R^2 = 0.9971$, max $|$err$| = 4.50\%$) |
| Heuristic $10\;\mathrm{K}$ $n_{eh}$ where $T_2 = \tau_b$ ($133.2\;\mathrm{fs}$) | $2.35\times 10^{15}\;\mathrm{cm}^{-3}$ | **$2.43\times 10^{15}\;\mathrm{cm}^{-3}$** |
| Heuristic $10\;\mathrm{K}$ $n_{eh}$ where $T_2 = (\tau_b+\tau_d)/3$ ($277.3\;\mathrm{fs}$) | $1.14\times 10^{14}\;\mathrm{cm}^{-3}$ | **$1.47\times 10^{14}\;\mathrm{cm}^{-3}$** |
| Extrapolated $10\;\mathrm{K}$ $T_2$ at $n_{eh}=10^{18}\text{--}10^{19}\;\mathrm{cm}^{-3}$ | $9.9\text{--}21.0\;\mathrm{fs}$ | **$9.6\text{--}20.5\;\mathrm{fs}$** (explicitly marked as extrapolation beyond FWM range) |

---

## Request 3: Revise overstated claims about resolving data-constraint parts of (i) and (ii) and Si/GaAs proof

**Exact changes made throughout `SOLUTION.md` and `verify.py`:**
- **Removed** the claim in `## Which open part` that `"We resolve the theoretical and data-constraint parts of (i) and (ii)"` and replaced it with an explicit statement that **both the empirical data-constraint part of (i) and the empirical test of $1/E_b$ scaling in (ii) remain open**.
- **Explicitly stated** in `## Result`, `## Claim`, `## Which open part`, `## Derivation` (Sec. 4), `## Comparison with known results`, and `verify.py` (Check 6) that the published GaAs, Si, and $\alpha$-quartz datasets report only **effective dephasing/damping times** ($T_2(n_{eh})$ or $\tau$), which provide **no measured constraint on $\tau_b$ or $\tau_d$** and **no test of the $1/E_b$ scaling**.
- **Removed** all claims of a `"proof"` or `"no-go bounds"` / `"mutual exclusion"` for Si and GaAs (`## Result`, `## Claim`, `## Derivation` Sec. 4, `verify.py` Check 5), recasting the Mott density $n_{\mathrm{Mott}}$, hydrogenic over-the-barrier field $F_{\mathrm{OTB}}$, exciton Keldysh parameter $\gamma_K^{\mathrm{ex}}$, $E_{\mathrm{LO}}/E_b$ ratios, and $10\;\mathrm{K}$ GaAs $T_2(n_{eh})$ comparisons explicitly as **order-of-magnitude physical estimates and heuristic regime diagnostics**.
- **Additional bibliographic & consistency cleanups verified from opened sources:**
  - Replaced the CAPTCHA-blocked PMC link for Zhang et al. (2025) with the directly opened Nature Communications URL (`https://www.nature.com/articles/s41467-025-62746-2`) and corrected the author order (`... S. Yu. Kruchinin, and T. T. Luu`).
  - Updated arXiv titles/versions in `## Sources` to match the exact opened arXiv preprints (`arXiv:1806.05556v3`, `arXiv:1602.05186v2`, `arXiv:2607.17109v1`, `arXiv:2511.14678v3`, `arXiv:2310.17005v1`, `arXiv:2109.04508v1`, `arXiv:2510.16651v2`), removing unverified journal DOIs not listed on the opened arXiv pages.
  - Fixed a dimensional typo in Derivation Sec. 1 ($\Gamma_{\mathrm{exact}}(t, T)$ prefactor $\gamma_0/(\pi\omega_c)$ consistent with `## Result`), tightened the Eq. (22) threshold assertion in `verify.py` Check 2 (`0.123016`), and updated the reported `verify.py` runtime in `## Verification` to match our measured run ($\sim 4\;\mathrm{s}$).
