# Revision Summary for PC-007092 (PC-7092) — Addressing Review on Issue #13018

This revision addresses both numbered reviewer requests on GitHub Issue #13018 (`<!-- pc-intake:revision-1 -->`) as well as the automated arXiv title checks, without altering any underlying catalog data tables (`lv_dirr_gc_catalog.csv`, `cluster_dirr_seth2004.csv`, `hoyer2021_nucleation_dwarfs.csv`, `overlap_acs_wfpc2_check.csv`).

---

## Request 1: Correct the Nucleation Audit (`Result` item 3, Section 4, `verify.py` Section 5)

**Reviewer critique:**
> *Please correct the nucleation audit (Result item 3, Section 4, verify.py section 5): the N=303 'TT>=7' sample is not the N=320 sample minus six dSphs (it drops 46 galaxies and adds 29), and the six were selected as nucleated with positive tidal index, including dw1240-1118, which has no UNGC type in your table. A morphology criterion applied regardless of nucleation status (for example removing all TT<=0 from the N=320 sample) and accurate wording would settle this.*

**What changed:**
1. **Removed the outcome- and predictor-conditioned 6-galaxy selection** from `verify.py` Section 5, `Result` item 3, `Derivation` Section 4, and `Comparison with known results` (no filtering on `Nuc == 1` or `Theta10 > 0`, and no hardcoded galaxy-name exception for `dw1240-1118`).
2. **Audited and asserted the set-difference accounting between `N=320` (`T_H21 >= 7`) and `N=303` (`TT_ungc >= 7`)** in `verify.py` Section 5 and `Derivation` Section 4:
   - Intersection (`T_H21 >= 7` and `TT_ungc >= 7`): **$274$** galaxies.
   - Dropped from $N=320$ (`S320 \ S303`): **$46$** galaxies — **$23$** with UNGC early-type `TT_ungc <= 0` ($6$ nucleated, $17$ non-nucleated), **$1$** with `0 < TT_ungc < 7` (`NGC4618`, `TT=6`, nucleated), and **$22$** absent from the 2013 UNGC table (`TT_ungc = NaN`: $3$ nucleated including `dw1240-1118`, $19$ non-nucleated).
   - Added to $N=303$ (`S303 \ S320`): **$29$** galaxies — **$11$** with `T_H21 <= 0` ($2$ nucleated), **$18$** with `0 < T_H21 < 7` ($9$ nucleated), and **$0$** with missing `T_H21`.
   - Set-difference identity verified: $320 - 46 + 29 = 303$.
   - Added an explicit, transparent note that `dw1240-1118` has no UNGC type (`TT_ungc = NaN`) in `hoyer2021_nucleation_dwarfs.csv` (it is a post-2013 M104 dSph satellite in Carlsten+2022 `arXiv:2105.03440`) and is **retained** in our primary `N=297` morphology cleanup without any ad-hoc exclusion.
3. **Evaluated strictly morphology-based, nucleation-blind criteria** (independent of `Nuc` and $\Theta_{10}$):
   - **Old wording/sample:** Claimed removing 6 nucleated high-$\Theta_{10}$ dSphs from $N=320$ gave $N=303$ ($\gamma_{\Theta_{10}} = +0.044 \pm 0.159$, $p=0.784$).
   - **New nucleation-blind morphology table (all reported in `Result` item 3, `Derivation` Section 4, and `verify.py` Section 5):**
     - Raw Hoyer+2021 `T_H21 >= 7` ($N=320$): $f_n = 0.156$ (`<0`: $39/275=0.142$, `>=0`: $11/45=0.244$), $\gamma_{\Theta_{10}} = +0.245 \pm 0.131$, LRT $p = 0.066$.
     - **Primary cleanup — remove all 23 UNGC `TT <= 0` from $N=320$ (keeps `TT>0` and all 22 `TT=NaN`, incl. `dw1240-1118`):** **$N=297$**, $f_n = 0.148$ (`<0`: $38/263=0.144$, `>=0`: $6/34=0.176$), **$\gamma_{\Theta_{10}} = +0.082 \pm 0.162$, LRT $p = 0.616$**.
     - UNGC-confirmed within $N=320$ (`T_H21 >= 7` and `TT > 0`): **$N=275$**, $f_n = 0.149$ (`<0`: $0.148$, `>=0`: $0.156$), $\gamma_{\Theta_{10}} = +0.045 \pm 0.177$ ($p = 0.799$); on $\Theta_1^{\rm UNGC}$: $+0.044 \pm 0.120$ ($p = 0.714$).
     - Strict intersection (`T_H21 >= 7` and `TT >= 7`, dropping all 46 without adding external galaxies): **$N=274$**, $f_n = 0.146$ (`<0`: $0.145$, `>=0`: $0.156$), $\gamma_{\Theta_{10}} = +0.044 \pm 0.178$ ($p = 0.807$); on $\Theta_1^{\rm UNGC}$: $+0.021 \pm 0.123$ ($p = 0.865$).
     - Independent UNGC `TT >= 7` ($N=303 = 320 - 46 + 29$): $f_n = 0.168$ (`<0`: $0.169$, `>=0`: $0.162$), $\gamma_{\Theta_{10}} = +0.044 \pm 0.159$ ($p = 0.784$); on $\Theta_1^{\rm UNGC}$: $-0.058 \pm 0.115$ ($p = 0.615$).
     - Independent UNGC `TT > 0` ($N=308$): $f_n = 0.175$, $\gamma_{\Theta_{10}} = +0.074 \pm 0.157$ ($p = 0.637$).
     - `LV+Fornax+Virgo` `T_H21 >= 7` minus LV `TT <= 0` ($N=318$ vs. raw $N=341$): drops from $+0.221 \pm 0.100$ ($p = 0.030$) to $+0.148 \pm 0.113$ ($p = 0.196$).
4. **Updated the thinned-NB2 GC-inspiral consistency test** to use the primary cleaned late-type reference $f_{n0} = 44/297 = 0.1481$ (giving $\mathcal{E} = 1.013640$ at baseline vs. old $1.015636$; $\gamma_{\rm nuc}^{\rm pred} = -0.244 \pm 0.147$, 95% CI $[-0.537, +0.055]$) and to evaluate consistency under **both** baseline ancient LG counts and Howell+2026 A counts ($\mathcal{E} = 1.021114$, $\gamma_{\rm nuc}^{\rm pred} = -0.046 \pm 0.121$, 95% CI $[-0.285, +0.202]$):
   - Global all-type gradient ($+0.362 \pm 0.044$) remains rejected under both baseline ($Z = +3.95$, $p = 7.7 \times 10^{-5}$) and Howell+2026 A ($Z = +3.17$, $p = 1.5 \times 10^{-3}$).
   - LV early-type gradient (`T_H21 <= 0`, $+0.433 \pm 0.169$) remains in tension under both baseline ($Z = +3.03$, $p = 2.5 \times 10^{-3}$) and Howell+2026 A ($Z = +2.31$, $p = 0.021$).
   - Every nucleation-blind cleaned LV late-type nucleation slope (`N=297`, `N=274`, `N=303`) is fully consistent with both baseline ($p = 0.136$–$0.212$) and Howell+2026 A ($p = 0.528$–$0.678$).

---

## Request 2: Revise Headline Bound and Howell+2026 / Targeted-dIrr Sensitivity (`Result` item 1, `Comparison with known results`, `verify.py` Sections 2B & 3)

**Reviewer critique:**
> *Please revise the headline bound and the statement that the Howell+2026 counts and targeted dIrrs leave all environmental bounds unchanged (Result item 1 and Comparison with known results): with your own Howell counts, fit_nb2 gives a Theta10 slope of -0.045 with 95% interval about [-0.28, +0.20], compared with [-0.53, +0.05] at baseline. Quoting the bound across these count choices would settle it.*

**What changed:**
1. **Added dedicated Section 2B in `verify.py` and an explicit Count-Choice Bounds table in `## Result`**, running `fit_nb2(..., profile_ci=True)` across all six LG count and targeted-sample combinations on all six density metrics (`Theta1_H21`, `Theta5_H21`, `Theta10_H21`, `Ti1_UNGC`, `Ti5_UNGC`, `Tij_UNGC`), plus 1,000-draw bootstrap for Howell+2026 A on $\Theta_{10}^{\rm H21}$ (`[-0.385, +0.194]`) and full profile 95% CIs for all 21 systematic variants in Section 3 (adding the combined `Extended + Howell+26 A` and `Extended + Howell+26 B` variants) and Howell+2026 A in Section 4 (cluster dIrr extension):

| Metric | Old Headline 95% CI (Baseline Only) | Howell+2026 A (`NGC6822=11, IC10=9, SMC=14`, $N=77$) | Baseline + Targeted LV ($N=83$) | Howell+2026 A + Targeted LV ($N=83$) | **New 6-Choice Union 95% Profile CI [Max 1-Sided Upper]** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| $\Theta_{10}^{\rm H21}$ | $[-0.530, +0.054]$ ($e^\gamma \le 1.06\times$) | $-0.045 \pm 0.118$, **$[-0.279, +0.198]$** ($e^\gamma \le 1.22\times$) | $-0.233 \pm 0.152$, $[-0.535, +0.073]$ | $-0.068 \pm 0.123$, $[-0.309, +0.185]$ | **$[-0.535, +0.198]$ ($e^\gamma \le 1.22\times$) [$\le +0.157$]** |
| $\Theta_1^{\rm UNGC}$ | $[-0.295, +0.186]$ ($e^\gamma \le 1.20\times$) | $+0.022 \pm 0.105$, $[-0.183, +0.240]$ ($e^\gamma \le 1.27\times$) | $-0.007 \pm 0.124$, $[-0.250, +0.245]$ | $+0.047 \pm 0.109$, $[-0.167, +0.271]$ | **$[-0.295, +0.271]$ ($e^\gamma \le 1.31\times$) [$\le +0.233$]** |
| $\Theta_j^{\rm UNGC}$ | $[-0.194, +0.299]$ ($e^\gamma \le 1.35\times$) | $+0.101 \pm 0.111$, $[-0.117, +0.330]$ ($e^\gamma \le 1.39\times$) | $+0.073 \pm 0.118$, $[-0.161, +0.313]$ | $+0.104 \pm 0.108$, $[-0.110, +0.323]$ | **$[-0.194, +0.330]$ ($e^\gamma \le 1.39\times$) [$\le +0.291$]** |
| $\Theta_1^{\rm H21}$ | $[-0.442, +0.062]$ | $-0.040 \pm 0.105$, $[-0.249, +0.173]$ | $-0.179 \pm 0.130$, $[-0.437, +0.082]$ | $-0.057 \pm 0.108$, $[-0.271, +0.163]$ | **$[-0.442, +0.173]$ ($e^\gamma \le 1.19\times$) [$\le +0.137$]** |
| $\Theta_5^{\rm H21}$ | $[-0.511, +0.052]$ | $-0.046 \pm 0.115$, $[-0.274, +0.189]$ | $-0.224 \pm 0.146$, $[-0.515, +0.070]$ | $-0.069 \pm 0.119$, $[-0.303, +0.176]$ | **$[-0.515, +0.189]$ ($e^\gamma \le 1.21\times$) [$\le +0.149$]** |
| $\Theta_5^{\rm UNGC}$ | $[-0.350, +0.188]$ | $+0.013 \pm 0.115$, $[-0.212, +0.254]$ | $-0.040 \pm 0.139$, $[-0.311, +0.244]$ | $+0.030 \pm 0.121$, $[-0.206, +0.279]$ | **$[-0.350, +0.279]$ ($e^\gamma \le 1.32\times$) [$\le +0.236$]** |

2. **Revised `Result` item 1, `Which open part`, `Derivation` Section 3, and `Comparison with known results`:**
   - Removed the inaccurate claim that Howell+2026 counts and targeted LV dIrrs *"leave all our environmental bounds unchanged"* (and removed the wording in Section 3 claiming Howell+2026 counts left the tight $+0.054$ upper bound intact).
   - Explicitly stated that while the null detection holds across all six count choices (all `NB2` LRT $p \ge 0.105$ across all six choices, and $p \ge 0.131$ across the five Howell+2026 / targeted extensions), adopting Howell+2026's $\ge 5\,$Gyr Local Group counts relaxes the $\Theta_{10}^{\rm H21}$ 95% profile CI from $[-0.530, +0.054]$ ($e^\gamma \le 1.06\times\,\mathrm{dex}^{-1}$) at baseline to $[-0.279, +0.198]$ ($e^\gamma \le 1.22\times\,\mathrm{dex}^{-1}$), yielding a conservative 6-choice union bound of $[-0.535, +0.198]$ on $\Theta_{10}^{\rm H21}$, $[-0.295, +0.271]$ on $\Theta_1^{\rm UNGC}$, and $[-0.194, +0.330]$ on $\Theta_j^{\rm UNGC}$.

---

## Additional Quality, Numerical, & Citation Fixes
- **Numerical quadrature upgrade in `fit_pln` (`PLN+EIV`):** Fixed a quadrature aliasing bug in the original fixed 32-point unshifted Gauss-Hermite integration for `fit_pln`, which incurred up to $0.93$ log-likelihood error on galaxies with large published stellar-mass uncertainties (`ESO 137-18`, `e_logM* = 2.033`, $N=7$, $\sigma_{\rm eff} \approx 3.0$) and biased `PLN+EIV` slopes by up to $0.055$–$0.075$ (flipping the sign on ACS-only $\Theta_1^{\rm UNGC}$ EIV from $-0.041$ to $+0.012$). Upgraded `fit_pln` to mode-centered 96-point ($48+48$) split Gauss-Legendre quadrature (accurate to $\sim 10^{-8}$ against adaptive `scipy.integrate.quad` and $|\Delta\gamma| \le 1.6 \times 10^{-8}$ against $64+64$ split Gauss-Legendre), updated `Derivation` Section 3 ($\sigma_{\rm int} \approx 0.77$–$0.80$, accurate LRT $p$-value bounds distinguishing `NB2` [$p \ge 0.082$], `PLN+EIV` [$p \ge 0.093$], and un-debiased `PLN` [$p \ge 0.047$ negative]), and updated Section 3 grid printing to display `(n=Theta10&Ti1/Tij_UNGC)` explicitly.
- **Bibliographic & provenance verification across all 25 opened arXiv sources:** Downloaded, unpacked, opened, and verified every cited paper against arXiv and Crossref records:
  - Corrected **Carlsten et al. (2022, `arXiv:2105.03440`, ELVES II)** journal and VizieR catalog from `ApJ 922, 267` / `J/ApJ/922/267` (ELVES I) to **`ApJ 927, 44`** / **`J/ApJ/927/44`** (`DOI: 10.3847/1538-4357/ac457e`).
  - Added verified published journal volume/page/DOI metadata for **Berek et al. (2023, `ApJ 955, 22`)**, **Pace (2025, `Open Journal of Astrophysics 8`, `DOI: 10.33232/001c.144859`)**, **Howell et al. (2026, `A&A 706, A185`)**, **Larsen et al. (2025, `A&A 703, A113`)**, **Forbes et al. (2024, `PASA 41, e044`; completed author list with `Brodie, J. P.`)**, and **Bellazzini et al. (2024, `A&A 690, L12`)**, and noted **McGill et al. (2026, `arXiv:2608.28434`)** as an accepted MNRAS preprint.
  - Corrected arXiv titles/authors for `0803.0551`, `2105.03440`, `2409.16436`, `2509.10440`, `astro-ph/0505624`, `astro-ph/0311106`, `2306.14945`, `1609.04509`, `1904.01084`, `0704.3908`, `1802.02338`.
  - Downloaded, opened, and cited **Olsen et al. (2004, `AJ 127, 2674`, `arXiv:astro-ph/0401619`)** and **Harris, Harris & Alessi (2013, `ApJ 772, 82`, `arXiv:1306.2247`, `J/ApJ/772/82`)** to document direct provenance for targeted LV dIrrs `NGC 55` and `NGC 2915` (and noted `Georgiev+2010` for `NGC 1427A`), while keeping `0903.2857` and `0710.1550` removed as uncited entries so all 25 entries in `## Sources` are directly cited, downloaded, and opened.
- **Earlier submissions section:** Updated `## Comparison with known results` to accurately record Issue #13018 as our own prior submission (`needs-changes`) with no competing submissions.
- **Verification script engineering:** Updated `verify.py` to load CSVs via `Path(__file__).resolve().parent`, added the analytic gradient to `nb2_nll_and_grad`, and verified clean CWD-independent execution from `/tmp` (`python3 verify.py`, ~40 s, stdlib + `numpy` + `scipy` only, zero network calls, exit code `0`, 100% verbatim stdout parity).
