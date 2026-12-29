# Revision Summary for PC-006053 (GitHub Issue #11412)

This revision addresses both reviewer requests on Issue `#11412` (`pc-intake:revision-1`), updates `SOLUTION.md`, `verify.py`, and `DATA_PROVENANCE.json` (correcting two mistyped upstream arXiv IDs in `DATA_PROVENANCE.json` while keeping `cf4_compact_catalog.npz` unchanged and loaded offline via `Path(__file__).resolve().parent`), and supplies aligned replacement text for the GitHub issue title, issue summary, and repository `README.md`.

---

## Response to Reviewer Point 1: Published Nusser & Tully (AJ 172, 333, 19 Nov 2026) Section 6.3, Priority Correction, Comparison, and Refocused Title/Summary

**Reviewer request:**
> 1. Please cite the published version of Nusser & Tully (AJ 172, 333, 19 November 2026, doi:10.3847/1538-3881/aeb880), whose Section 6.3, absent from the arXiv text you cite, already adds a shared 2% 6dFGS distance-scale covariance and lowers the 120–160 h⁻¹Mpc dipole from 3.4σ to 2.1σ and the six-shell result from 2.3σ to 1.2σ; then compare your numbers with it, remove the statements that yours is the first such propagation or fills a gap they left open, and change the title and result summary so that they lead with what you add beyond that test.

### Changes Made
1. **Primary citation updated to the published journal article:**
   - Added full citation and live DOI to **Nusser & Tully (2026), *AJ* 172, 333 (19 November 2026), `doi:10.3847/1538-3881/aeb880`** (specifically citing **Section 6.3** and **Appendix A Eq. A14**, plus updated equation/table numbering: velocity floor $\sigma_{\rm floor}=100\,\mathrm{km\,s^{-1}}$ in Eq. 7, `120–160` fit $\widehat{m}=270\pm 40$, $|\widehat{\mathbf{V}}_{\rm dip}|=630\pm 80\,\mathrm{km\,s^{-1}}$ in Eq. 26 & Table 8, while retaining `arXiv:2608.14265` noted explicitly as the earlier preprint lacking Sec. 6.3).
2. **Removed all priority / gap-filling claims:**
   - Removed *"Both Watkins et al. (2023, 2026) and Nusser & Tully (2026) omit cross-catalog calibration tying covariance (Nusser & Tully explicitly note 'without cross-catalog calibration covariance')"*, *"We compute the first linear propagation of the full hierarchical Tully et al. (2023) Figs. 7 & 16 calibration covariance into both the 6-shell Nusser & Tully estimator..."*, and *"We directly resolve the cross-catalog calibration gap they explicitly left open (Abstract & Sec. 8.1)"* from `## Which open part` and `## Comparison with known results`.
   - Replaced with accurate attribution acknowledging that Nusser & Tully (*AJ* **172**, 333, Sec. 6.3 & Eq. A14) already propagated an illustrative single-parameter shared $2\%$ ($\sigma_D = 0.02 \iff \sigma_{\Delta\mu} = 0.04343\ \mathrm{mag}$) 6dFGS distance-scale covariance into the `All Individual` shell fits.
3. **Direct numerical reproduction and side-by-side comparison added in `verify.py` (Modules 3 & 4) and `SOLUTION.md` (Tables 1 & 2):**

| Quantity / Shell ($h^{-1}\mathrm{Mpc}$) | Baseline ($p_V / p_{m+V}$) | **NT26 AJ Sec. 6.3 Published (2% 6dF)** | Our 2% 6dF-only (`0.0434 mag`) | Our 6dF-only (`0.048 mag`) | **Our Full 8-Class RelCal (`0.048 mag`)** |
|---|---|---|---|---|---|
| `90–120` (reconstructed, $\delta\mu_S=-0.035$) | `3.34σ / 3.28σ` | `2.6σ / 2.4σ` (from `3.1 / 3.1σ`) | `2.78σ / 2.54σ` | `2.69σ / 2.43σ` | `2.70σ / 2.42σ` |
| `120–160` (reconstructed, $\delta\mu_S=-0.035$) | `3.43σ / 3.86σ` | **`2.1σ / 1.9σ`** (from `3.4 / 3.9σ`) | **`2.10σ / 1.90σ`** | `1.94σ / 1.72σ` | **`1.94σ / 1.66σ`** |
| `120–160` (direct on NT26 AJ Eq. 26/Tab. 8 vector) | `3.40σ / 3.86σ` | **`2.1σ / 1.9σ`** | **`2.08σ / 1.90σ`** | `1.93σ / 1.72σ` | **`1.93σ / 1.66σ`** |
| `120–160` (direct on NT26 arXiv v1 vector) | `3.38σ / 3.87σ` | — | `2.06σ / 1.90σ` | `1.91σ / 1.72σ` | `1.91σ / 1.65σ` |
| All 6 shells (`40–300`, $\delta\mu_S=-0.035$) | `2.47σ / 2.51σ` | **`1.2σ / 1.1σ`** (from `2.3 / 2.4σ`) | **`1.28σ / 1.18σ`** | `1.18σ / 1.09σ` | **`1.19σ / 1.05σ`** |
| Watkins+ 2023 Pub MV ($R=150$, $\chi^2_3$) | `16.02 (3.26σ)` | *(not in NT26)* | `12.81 (2.80σ)` | `12.30 (2.73σ)` | **`12.24 (2.72σ)`** [`2.52σ` w/ W3.78] |
| Watkins+ 2023 Pub MV ($R=200$, $\chi^2_3$) | `23.55 (4.17σ)` | *(not in NT26)* | `16.02 (3.26σ)` | `15.07 (3.13σ)` | **`14.86 (3.10σ)`** [`2.77σ` w/ W3.78] |
| Watkins+ 2023 Pub MV Joint 6-dof $(150,200)$ | `31.91 (4.30σ)` | *(not in NT26)* | `17.43 (2.66σ)` | — | **`15.79 (2.43σ)`** [`2.00σ` w/ W3.78] |

   This shows quantitatively that our 6-shell pipeline reproduces Nusser & Tully Sec. 6.3 (`2.10σ/1.90σ` vs. `2.1σ/1.9σ` at `120–160`; `1.28σ/1.18σ` vs. `1.2σ/1.1σ` across 6 shells), and that extending from their illustrative $2.00\%$ ($0.0434\ \mathrm{mag}$) 1-parameter shift to the full 8-class hierarchical covariance grounded in Tully et al. (2023) Figs. 7 & 16 shifts `120–160` to `1.93σ–1.94σ / 1.66σ` and 6-shell to `1.19σ / 1.05σ`—almost entirely from using Fig. 7's empirical $2.21\%$ ($0.048\ \mathrm{mag}$) width, while the other 7 distance classes shift $p_V$ by $\le 0.02\sigma$ (and $p_{m+V}$ by $\le 0.06\sigma$).

4. **Refocused `## Result`, `## Which open part`, `## Verification`, `## Comparison with known results`, and the proposed Issue/README title to lead with what we genuinely add beyond Nusser & Tully Sec. 6.3:**
   - **Lead #1:** Multi-Survey Zero-Point-Invariant MV estimator on all 38,004 CF4 groups (flattening the rising $100 \to 150 \to 200\,h^{-1}\mathrm{Mpc}$ curve from `325.0 -> 405.5 -> 436.6 km/s` to `299.7 -> 336.2 -> 341.1 km/s` with $2.56\ \mathrm{km\,s^{-1}}$ 1D noise cost at $R = 200$) + full 4-survey leave-one-out jackknife (cutting $R = 200$ spread $3.30\times$ from `122.0` to `36.9 km/s`).
   - **Lead #2:** Direct propagation of the 8-class hierarchical calibration covariance into the **Watkins et al. (2023, 2026) MV estimator** (which Nusser & Tully explicitly did not analyze, AJ Sec. 8.2), reducing Watkins et al.'s published $R = 150/200$ single-radius tensions (`3.26σ -> 2.72σ`, `4.17σ -> 3.10σ`; `2.52σ / 2.77σ` w/ W3.78) and published joint 6-dof $(150,200)$ tension (`4.30σ -> 2.43σ`; `2.00σ` w/ W3.78).
   - **Lead #3 (now secondary to MV):** Reproducing and extending Nusser & Tully Sec. 6.3 to the full 8-class hierarchical covariance + cosmic-variance-free disjoint-group overlap audit.
   - **Lead #4:** Exact spherical-Bessel internal/external split $W_{\rm TH}(kR) = j_2(kR) + j_0(kR)$, linear-theory Shapley + Vela propagation through Multi-ZP MV weights, and Hollinger et al. (2026) CF4++ZOA Table 2 excess-mass audit.
   - Also tightened wording so we do not overstate that the excess "disappears" (explicitly noting that a calibration-invariant $\sim 334\text{–}341\ \mathrm{km\,s^{-1}}$ flow at $2.58\sigma\text{–}3.09\sigma$ remains before mock variance scaling or Shapley + Vela subtraction, and noting the window-projection caveat of per-survey constraints and monopole/$H_0$ degeneracy).

---

## Response to Reviewer Point 2: Corrected Description of Whitford, Howlett & Davis (2023), Section 4.3.3

**Reviewer request:**
> 2. Please correct the description of Whitford et al. (2023), Section 4.3.3, in SOLUTION.md and README.md: their relative offset is σ_η = 0.017 in log₁₀ distance ratio (about 0.085 mag, described as five times the Tully et al. Fig. 16 uncertainty), not 0.017 mag, so it is larger than your 0.048 mag and the claims that they overlooked a 2.8 times larger uncertainty should be removed.

### Changes Made
1. **Verified directly from `arXiv:2306.11269` (Sec. 2 footnote 1 & Sec. 4.3.3):**
   - Whitford et al. define $\eta = \log_{10}(D(z_{\rm CMB})/D(z_{\rm rec}))$, so $\Delta\mu = -5\eta$ and $\sigma_{\Delta\mu} = 5\sigma_\eta$.
   - In Sec. 4.3.3, they explicitly test a relative offset of **$\sigma_\eta = \pm 0.017$ in $\log_{10}$ distance ratio**—i.e., **$\sigma_{\Delta\mu} = 5 \times 0.017 = 0.085\ \mathrm{mag}$** ($\sigma_D/D = 3.91\%$)—described as **five times** the $1\sigma$ statistical uncertainty in Tully et al. (2023) Fig. 16 ($\sigma_{\Delta\mu} = 0.017\ \mathrm{mag} \iff \sigma_\eta = 0.0034$), applied to CF4TF mocks (Fig. 10) and 6dFGSv mocks.
   - This $0.085\ \mathrm{mag}$ test shift is **$1.77\times$ larger** than our $1\sigma$ Tully et al. (2023) Fig. 7 6dFGS–SDSS tie width ($0.048\ \mathrm{mag} \iff \sigma_\eta = 0.0096$).
2. **Removed all erroneous statements in `SOLUTION.md` (and in the aligned `README.md` replacement block below):**
   - Deleted *"while Whitford et al. (2023, Sec. 4.3.3) benchmarked only against Tully et al. (2023) Fig. 16's $\sigma=0.017\ \mathrm{mag}$ inter-method uncertainty and overlooked Fig. 7's $2.8\times$ larger intra-FP $\sigma(\Delta\mu_{\rm 6dFGS}-\Delta\mu_{\rm SDSS})=0.048\ \mathrm{mag}$ tying uncertainty"* (previously `## Which open part`, item 1).
   - Deleted *"and correct the calibration benchmark in their Sec. 4.3.3 by propagating Tully et al. (2023) Fig. 7's $\sigma_{\Delta\mu}=0.048\ \mathrm{mag}$ ($\sigma_\eta=0.0096$) rather than only Fig. 16's $0.017\ \mathrm{mag}$ ($\sigma_\eta=0.0034$)"* (previously `## Comparison with known results`).
3. **Replaced with accurate description and new quantitative cross-check in `verify.py` (Module 4) & `SOLUTION.md`:**
   - Accurately state Whitford et al.'s exact convention ($\sigma_\eta = \pm 0.017$ in $\log_{10}$ distance ratio $\approx \pm 0.085\ \mathrm{mag}$, $5\times$ Tully et al. Fig. 16's $0.017\ \mathrm{mag}$ [$\sigma_\eta=0.0034$] uncertainty and $1.77\times$ larger than Fig. 7's $0.048\ \mathrm{mag}$ tie width).
   - Added a direct quantitative check in `verify.py` Module 4 showing that at Whitford et al.'s deterministic $\Delta\mu = 0.085\ \mathrm{mag}$ ($\sigma_\eta = 0.017$) shift, Standard Peery MV shifts by **`50.0`, `109.0`, `134.9 km/s`** for 6dFGS and **`12.8`, `21.2`, `23.6 km/s`** for TFR at $R = 100, 150, 200\,h^{-1}\mathrm{Mpc}$, whereas Multi-ZP MV is invariant to **`< 1e-8 km/s`** for both—directly quantifying their qualitative mock observation and clarifying what we add beyond Sec. 4.3.3 (folding $\mathbf{C}_{\rm cal}$ into the CF4 data MV $\chi^2$ and removing inter-survey zero-point sensitivity via Multi-ZP MV).

---

## Aligned Update Block for GitHub Issue #11412 & Repository `README.md`

Because the reviewer explicitly asked to update the **issue title**, **result summary**, and **`README.md`** (in addition to `SOLUTION.md`), below are the exact aligned replacements:

### Proposed Revised Title for Issue #11412
> `[PC-6053] Partial result: Multi-survey zero-point-invariant MV estimator flattens the CF4 150–200 h⁻¹Mpc bulk flow (437→341 km/s) and cuts 4-survey jackknife spread 3.3× (122→37 km/s)`

*(Replaces old title: `[PC-6053] Solution: CF4's ±0.048 mag 6dFGS–SDSS tie uncertainty, propagated as covariance, cuts the 120–160 h⁻¹Mpc dipole tension from 3.4σ to 1.9σ`.)*

### Proposed Revised `### Result` Block for Issue #11412
> Building beyond the published shell-dipole shared 2% 6dFGS distance-scale covariance test of Nusser & Tully (2026, *AJ* **172**, 333, Sec. 6.3, `doi:10.3847/1538-3881/aeb880`), we extend inter-survey zero-point propagation and invariance to the **38,004-group Watkins et al. (2023) Minimum Variance (MV) bulk-flow estimator**:
> - **Multi-Survey Zero-Point-Invariant MV estimator & 4-survey jackknife:** Replacing Peery et al.'s single global $H_0$ constraint with four per-survey constraints ($\sum_n w_{i,n} f_n cz_n \omega_{n,s} = 0$ for SDSS, 6dFGS, TFR, and Other) zeroes all four constrained blocks' linear zero-point sensitivity ($\mathbf{J}_{{\rm MZP},s} \equiv \mathbf{0}$, including $<10^{-8}\ \mathrm{km\,s^{-1}}$ shift under the $\sigma_\eta = 0.017 \approx 0.085\ \mathrm{mag}$ relative offsets tested on mocks by Whitford et al. 2023, Sec. 4.3.3) at $2.56\ \mathrm{km\,s^{-1}}$ 1D noise cost at $R = 200$. On all 38,004 reconstructed CF4 groups, it flattens the rising $100 \to 150 \to 200\,h^{-1}\mathrm{Mpc}$ curve from `325.0 → 405.5 → 436.6 km/s` (Standard Peery MV) to **`299.7 → 336.2 → 341.1 km/s`**, with $\chi^2_3 = 11.38\ (2.58\sigma)$ at $R = 150$ and $14.77\ (3.09\sigma)$ at $R = 200$ ($2.31\sigma / 2.56\sigma$ with Whitford et al. 2023's $3.78\times$ mock measurement-variance factor; joint 6-dof $(150,200)$ drops from $4.70\sigma$ to $2.59\sigma$, or $1.78\sigma$ with W3.78), and cuts the full 4-survey leave-one-out jackknife spread at $R = 200$ by **$3.30\times$**, from `122.0 km/s` (`357.7–479.7`) to **`36.9 km/s`** (`321.0–357.9`).
> - **Hierarchical 8-class calibration covariance on Watkins et al. (2023) MV:** Propagating $\mathbf{C}_{\rm cal} = \mathbf{J}\boldsymbol{\Sigma}_{\rm cal}\mathbf{J}^{\mathsf T}$ from Tully et al. (2023) Figs. 7 & 16 ($\sigma_{\rm 6dF} = 0.048\ \mathrm{mag} \equiv 2.21\%$, plus inter-method widths) onto Watkins et al. (2023)'s published $395$ and $427\ \mathrm{km\,s^{-1}}$ vectors lowers $\chi^2_3(150)$ from `16.02 (3.26σ)` to **`12.24 (2.72σ)`** [`2.80σ` at NT26's 2%; `2.52σ` w/ W3.78], $\chi^2_3(200)$ from `23.55 (4.17σ)` to **`14.86 (3.10σ)`** [`3.26σ` at 2%; `2.77σ` w/ W3.78], and the correlated 6-dof joint $(150,200)$ test on the published vectors from `31.91 (4.30σ)` to **`15.79 (2.43σ)`** [`2.00σ` w/ W3.78].
> - **6-shell comparison with Nusser & Tully (2026, *AJ* 172, 333, Sec. 6.3):** Reproducing their 2% (`0.0434 mag`) 6dFGS-only test gives `2.10σ / 1.90σ` at `120–160` (`2.08σ / 1.90σ` on their AJ rounded vector) and `1.28σ / 1.18σ` across 6 shells (vs. their published `2.1σ / 1.9σ` and `1.2σ / 1.1σ`); extending to the full 8-class Figs. 7 & 16 covariance shifts these modestly further to `1.94σ / 1.66σ` (`1.93σ / 1.66σ` AJ rounded) and `1.19σ / 1.05σ`.
> - **Not shown:** That the bulk flow disappears (a calibration-invariant $\sim 334\text{–}341\ \mathrm{km\,s^{-1}}$ flow at $2.6\text{–}3.1\sigma$ remains before mock variance scaling or Shapley + Vela subtraction), that the realized 6dFGS–SDSS offset equals the shell free-fit pull (`−0.134 ± 0.030 mag`), or that Multi-ZP MV's altered effective window is bias-free on realistic asymmetric mocks.

### Syncing `README.md` in the Materials Repository
- In the materials repository (`PC-006053/README.md`), replace the top title with `# PC-6053: Multi-survey zero-point-invariant MV estimator and calibration covariance on CosmicFlows-4`, replace the entire body (`## Result` through `## Comparison with known results`) directly with the updated `submission/PC-006053/SOLUTION.md` (which removes all erroneous Whitford Sec. 4.3.3 claims, adds Nusser & Tully *AJ* 172, 333 Sec. 6.3 comparisons, and leads with the MV results), and retain the `## Reproduce` and `## Provenance` footer sections.

---

## Verification Check
- Ran `python3 -I -W error <submission-dir>/verify.py` from `/tmp`: **passed all assertions with zero warnings, exit code `0`, runtime `104.6 s` (< 300 s offline budget, Python 3 stdlib + `numpy` + `scipy` only, zero network access)**.
