# Revision Changes Addressing Physics Commons Issue #11809 (`pc-intake:revision-2`)

This round-2 revision addresses all three reviewer requests raised on Physics Commons Issue `#11809` (2026-12-29T21:33:50Z), updating `SOLUTION.md` and `verify.py` throughout while preserving all round-1 (`pc-intake:revision-1`) revisions.

---

## Reviewer Request 1: Amon et al. (2023) Large-Scale Ratios (Table 4 vs. Fig. 5 [`JointfitLSonly.pdf`] Diagonal Fit)

> *"1. Please revisit the CMASS large-scale ratios from Amon et al. Fig. 6 (Result 1, Table 2, Section 3): verify.py fits them with diagonal errors only, giving C1 0.606±0.069 (−5.74σ) and L2 0.991±0.064, whereas the Planck LS DES+KiDS row of Amon et al.'s table of A gives C1 0.61±0.11 (about 3σ) and L2 0.82±0.10. Please use or reconcile with the published constraints, or give a covariance-including fit, and correct the C1 significance and the per-bin χ² statements."*

### What Changed
- **Adopted published full-covariance Table 4 constraints everywhere (`Result 1`, `Table 2`, `Derivation` Sec. 1 & 3, `Verification`, `Comparison`, and `verify.py` `AMON_TAB4`):** Replaced the naive diagonal-error fits to Amon et al. Fig. 5 (`JointfitLSonly.pdf`, mislabeled Fig. 6 in prior revisions; we also corrected all Amon et al. figure/section numbers across `SOLUTION.md` and `verify.py` to match published MNRAS 518, 477 / `arXiv:2202.07440v2`: Fig. 4 model uncertainties, Fig. 5 `JointfitLSonly.pdf`, Fig. 7 `LensingClustering_errors_ksz_C2.pdf`, Sec. 6.1 $p$-values, and Sec. 7.1 Table 4/C1) with Amon et al. (2023, `arXiv:2202.07440`) Table 4 (`Planck | LS | DES+KiDS`) full-covariance, 5-parameter HOD-marginalized, Hartlap-corrected posteriors and Section 6.1 joint $w_p+\Delta\Sigma$ ($A=1$) $p$-values (evaluated with mock-calibrated $\mathrm{DoF}_{\rm eff}$):

| BOSS Lens Bin ($R > 5.25\,h^{-1}\mathrm{Mpc}$, DES+KiDS, *Planck*) | Old (Naive Diagonal Fig. 5 Fit) | **Revised (Amon et al. 2023 Published Table 4 & Sec. 6.1)** |
|:---|:---|:---|
| **L1** ($0.15 \le z \le 0.31$) | $0.939 \pm 0.057$ ($-1.07\sigma$), $\chi^2=3.60/5$ ($p=0.61$) | **$0.89^{+0.08}_{-0.09}$** ($-1.4\sigma$); Fig. 5 $A=1$ joint $p=0.15$ ($\mathrm{DoF}_{\rm eff}=7.85$) |
| **L2** ($0.31 \le z \le 0.43$) | $0.991 \pm 0.064$ ($-0.14\sigma$), $\chi^2=3.17/5$ ($p=0.67$) | **$0.82 \pm 0.10$** ($-1.8\sigma$); Fig. 5 $A=1$ joint $p=0.02$ ($\mathrm{DoF}_{\rm eff}=8.23$) |
| **C1** ($0.43 \le z \le 0.54$) | $0.606 \pm 0.069$ ($-5.74\sigma$), $\chi^2=34.89/5$ ($p=1.6\times 10^{-6}$) | **$0.61 \pm 0.11$** ($\sim 3\sigma$ in Amon et al. text; nominally $-3.5\sigma$); Fig. 5 $A=1$ $p=0.01$ ($\mathrm{DoF}_{\rm eff}=6.23$; $p=0.18$ with free $A$) |
| **C2** ($0.54 \le z \le 0.70$) | $0.852 \pm 0.091$ ($-1.64\sigma$), $\chi^2=3.46/5$ ($p=0.63$) | **$0.88^{+0.14}_{-0.15}$** ($-0.9\sigma$); Fig. 5 $A=1$ joint $p=0.94$ ($\mathrm{DoF}_{\rm eff}=6.53$) |
| **Combined L1+L2+C2 (no C1)** | — | **$0.86 \pm 0.06$ ($2.3\sigma$)** (verified by IVW: $0.864 \pm 0.059$; all 4 bins: $0.80 \pm 0.05$) |

- **Removed all invalid diagonal per-bin $\chi^2$ statements:** Deleted `chi2 = 34.89/5 (p = 1.6e-6)` and `"L1, L2, and C2 all have chi2_Planck = 3.17-3.60 for 5 bins, p > 0.60"` (which masked L2's published $p=0.02$).
- **Explicit 3-part reconciliation (`Derivation` Sec. 3 & `verify.py` Section 2):** Directly verified from `src_2202.07440/main.tex` and `JointfitLSonly.pdf` why naive diagonal fits to Fig. 5 diverge from Table 4:
  1. Fig. 5 plots **joint $w_p + \Delta\Sigma$ fits with $A \equiv 1$ fixed** (not clustering-only predictions); in L2, forcing $A=1$ pulls the best-fit $w_p$ curve visibly below the measured BOSS $w_p$ points, dragging $\Delta\Sigma$ down and biasing naive Fig. 5 ratios upward toward $\sim 1$, whereas freeing $A$ in Table 4 restores the $w_p$ fit and yields $A_{\rm L2} = 0.82 \pm 0.10$.
  2. Fig. 5 displays diagonal error bars only, omitting the positive off-diagonal DES Y3 (75-patch jackknife) + KiDS-1000 ($4\,\mathrm{deg}^2$ bootstrap) bin-to-bin covariances, the Hartlap correction, and calibration systematics (DES Y3 $\sigma_{\rm sys} = [1\%, 1.5\%, 2\%, 2.5\%]$; KiDS-1000 $<1.5\%$); even applying our DES Y3 correlation matrix alone inflates C1's fixed-curve $\sigma_A$ from $0.069 \to 0.093$.
  3. Table 4 marginalizes over 5 HOD parameters constrained by $w_p$'s 400-region jackknife covariance, and Section 6.1 evaluates goodness-of-fit $p$-values via mock-calibrated $\mathrm{DoF}_{\rm eff} = [7.85, 8.23, 6.23, 6.53]$.
- Also verified consistency between our Fig. 7 clustering-only DES+KiDS C2 LS ratio ($0.832 \pm 0.114$, $-1.47\sigma$) and Table 4's DES+KiDS C2 ($0.88^{+0.14}_{-0.15}$, $-0.9\sigma$).

---

## Reviewer Request 2: CMASS Selection & Spectroscopic Weights (`LWB I`)

> *"2. In the note on CMASS selection and spectroscopic weights (Section 3), please withdraw or re-argue that the weight test confirms C1's discrepancy is isolated to selection modelling: your own numbers show a larger weight shift in C2 (+4.6% to +12.1%) than in C1 (+2.9% to +7.9%). Selection effects can be offered as a possible explanation, as Amon et al. do."*

### What Changed
- **Withdrawn claim (`Result 1`, `Table 2`, `Derivation` Sec. 3, `Comparison`):** Removed every statement claiming that the LWB I (`wtot` vs. `now`) weight test "confirms" C1's discrepancy is isolated to selection/completeness modeling, or labeling C1 as a proven "selection outlier."
- **Explicit quantitative comparison (`Derivation` Sec. 3 & `verify.py` Section 2 & assertions):** Explicitly stated and asserted that LWB I's empirical `(wtot - now)/wtot` shift on $R > 1\,\mathrm{Mpc}$ (physical) is **larger in C2 ($+4.6\%$ to $+12.1\%$, mean $+7.5\%$) than in C1 ($+2.9\%$ to $+7.9\%$, mean $+6.0\%$)**—in minimum, maximum, and survey mean (with L1 $+1.8\%$ to $+2.9\%$, mean $+2.3\%$, and L2 $+2.8\%$ to $+6.1\%$, mean $+4.4\%$)—and noted LWB I's $3.5\text{--}4.0\sigma$ Galactic-hemisphere trend and $3.9\text{--}6\sigma$ stellar-density trend in C2, concluding clearly that **the weight test does not establish that C1 is uniquely isolated to selection or weight modeling**.
- **Aligned framing with Amon et al. (2023):** Offered unmodeled color–magnitude selection / redshift incompleteness near C1's steeply rising comoving $n(z)$ edge ($0.43 \le z \le 0.54$) strictly as a **possible explanation** alongside unmodeled measurement systematics, explicitly citing Amon et al. (2023, Sec. 7.1 & Appendix C.1), who noted that their 2-parameter incompleteness HOD did not resolve the discrepancy and left the distinction between complex incompleteness and measurement systematics open.

---

## Reviewer Request 3: Overlapping Source Galaxies & Cross-Covariance in Result 3 and Section 5.2

> *"3. In Result 3 and Table of Section 5.2, please remove 'strictly non-overlapping/disjoint' or quantify the cross-covariance: CMASS C2 uses DES Y3 and KiDS-1000 source galaxies, which also enter the KiDS-Legacy cosmic shear and DESI×DES Y3 values it is combined with."*

### What Changed
- **Removed all `'strictly non-overlapping'` / `'strictly disjoint'` overclaims** from `Result 3`, `Claim`, `Derivation` Sec. 5.2, `Verification`, `Comparison`, and `verify.py`.
- **Explicit pairwise source-galaxy & sky-footprint overlap audit (`Derivation` Sec. 5.2 & `verify.py` Section 4):** Documented directly from Amon et al. (2023, Table 1), Wright et al. (2025, `967.4 deg^2` effective / `1,347 deg^2` tile area), Chen et al. (2024, `4,143 deg^2` DES Y3), and Anbajagane et al. (2025, `5,412 deg^2` NGC outside DES) that:
  - **CMASS C2** ($771\,\mathrm{deg}^2$ DES Y3 + $409\,\mathrm{deg}^2$ KiDS-1000 + $137\,\mathrm{deg}^2$ HSC Y1) shares **$100\%$ of its $409\,\mathrm{deg}^2$ KiDS-1000 sources** with **KiDS-Legacy** ($f_{\rm ov} = 409/\sqrt{1180 \times 967.4} = 0.383$) and **$100\%$ of its $771\,\mathrm{deg}^2$ DES Y3 sources** (plus overlapping $0.54\text{--}0.70$ LRG volume) with **DESI$\times$DES Y3** ($f_{\rm ov} = 771/\sqrt{1180 \times 4143} = 0.349$).
  - **DECADE LOWZ** overlaps KiDS-North ($\sim 484\,\mathrm{deg}^2$, $f_{\rm ov} = 0.212$ w/ KiDS-Legacy; $409\,\mathrm{deg}^2$ w/ CMASS C2 at disjoint lens redshifts, $f_{\rm ov} = 0.162$), while sharing **$0\,\mathrm{deg}^2$ of sky** ($f_{\rm ov} = 0$) with **DESI$\times$DES Y3**.
  - **KiDS-Legacy** and **DESI$\times$DES Y3** have a small sky overlap in KiDS-South ($\sim 300\,\mathrm{deg}^2$, $f_{\rm ov} = 0.150$).
  - **BOSS LOWZ RSD ($s>6.3$)** and **BOSS$\times$CMB $\kappa$** use zero optical WL sources but share BOSS LOWZ volume ($\rho = 0.30$ in $\mathbf{R}_{\rm geom}$) and overlap KiDS-North/DES Y3 on sky ($f_{\rm ov} = 0.136, 0.124$).
- **Quantified cross-covariance via principled geometric-overlap proxy $\mathbf{R}_{\rm geom}$, uniform $\rho_{\rm ov} \in [0, 0.50]$ scans, non-negative IVW full-$\mathbf{C}$, C2-dropped subset, and $0\,\mathrm{deg}^2$-overlap optical-GGL pair** (explicitly noting that 4-probe $\mathbf{R}_{\rm geom}$ BLUE assigns a slightly negative weight $w_{\rm C2} = -0.058$ because $\sigma_{\rm KiDS}/\sigma_{\rm C2} = 0.325 < f_{\rm C2,KiDS} = 0.383$, directly motivating non-negative IVW full-$\mathbf{C}$ and the C2-omitted 3-probe subset):

| Large-Scale $S_8$ Combination | Old ($\rho = 0$, labeled "strictly disjoint") | **Revised: $\mathbf{R}_{\rm geom}$ (BLUE / IVW full-$\mathbf{C}$)** | **Sensitivity Scan ($\rho_{\rm ov} \in [0, 0.50]$)** |
|:---|:---:|:---:|:---|
| **Sky- & source-disjoint optical GGL** (`DECADE` + `DESI×DES`, $0\,\mathrm{deg}^2$ overlap) | *(new)* | **$0.785 \pm 0.025$ ($-1.65\sigma$)** | Exact $\rho = 0$ ($Q = 2.88/1, p = 0.089$) |
| **BOSS-GGL LS** (`DECADE` + `CMASS C2`) | $0.766 \pm 0.027$ ($-2.20\sigma$) | **$0.764 \pm 0.029$** / $0.766 \pm 0.029$ ($-2.15\sigma$ / $-2.09\sigma$) | $\rho=0$: $-2.20\sigma$; $\rho=0.5$: $-2.25\sigma$ BLUE ($-1.90\sigma$ IVW) |
| **External LS** (`KiDS-Legacy` + `DESI×DES`) | $0.820 \pm 0.017$ ($-0.56\sigma$) | **$0.818 \pm 0.018$** / $0.820 \pm 0.018$ ($-0.61\sigma$ / $-0.55\sigma$) | $-0.56\sigma$ to $-0.84\sigma$ BLUE ($-0.51\sigma$ IVW at $\rho=0.5$) |
| **Non-GGL BOSS + External** (`RSD` + `CMBκ` + `KiDS-L` + `DESI`) | $0.816 \pm 0.016$ ($-0.79\sigma$) | **$0.817 \pm 0.017$** / $0.816 \pm 0.018$ ($-0.68\sigma$ / $-0.72\sigma$) | $-0.79\sigma$ to $-0.58\sigma$ ($Q=1.20/3, p=0.753, I^2=0\%$) |
| **3-probe omitting CMASS C2** (`DECADE` + `KiDS-L` + `DESI`) | *(new)* | **$0.806 \pm 0.017$** / $0.805 \pm 0.017$ ($-1.23\sigma$ / $-1.29\sigma$) | All BLUE weights $>0$; $\rho_{\rm ov}=0.5$: IVW $-1.18\sigma$ |
| **4-probe BOSS-GGL + External** (`DECADE` + `C2` + `KiDS-L` + `DESI`) | $0.804 \pm 0.014$ ($-1.42\sigma$) | **$0.807 \pm 0.016$** / $0.804 \pm 0.018$ ($-1.19\sigma$ / $-1.26\sigma$) | $\rho=0$: $-1.42\sigma$; $\rho_{\rm ov}=0.5$: $-1.09\sigma$ BLUE / $-1.14\sigma$ IVW ($Q=4.25/3, p=0.236$) |

- Also verified that substituting Amon et al. Table 4's DES+KiDS C2 value ($S_8 = 0.749 \pm 0.101$) into the 4-probe $\mathbf{R}_{\rm geom}$ synthesis gives $0.811 \pm 0.016$ BLUE / $0.803 \pm 0.017$ IVW ($-1.04\sigma$ / $-1.31\sigma$).

---

## Verification & Performance Improvements
- **Exact rank-2 Woodbury / matrix-determinant marginalization** in `eval_marg_prior_width` and **analytic gradients (`jac=True`)** in `fit_aem_3d` reduce `verify.py` runtime from ~220 s to **~10–35 s** (~8.1 s unloaded) while improving numerical precision (Section 5.1 NGC `RSD-only` updates by $0.001$ from $0.791\pm 0.030$ to $0.792\pm 0.031$, reflected in Section 5.1 Table).
- `python3 -W error verify.py` (tested CWD-independently from an external working directory) exits `0` with zero warnings and passes all Round-1 and Round-2 assertions.
