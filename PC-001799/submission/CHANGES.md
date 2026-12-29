# Revision Summary for Issue #11677 (PC-001799)

This revision directly addresses Reviewer Request #1 on Issue #11677:

> *"1. Please revise the all-sky amplitude limits (for example A < 0.88 ppm) and the '2.4x-3.3x tighter' claims, because they depend strongly on a prior uniform in amplitude: with your own optical+ALMA rows, a flat prior on the dipole vector gives about 2.0 ppm for Model 8 (95.45%), and a 2 ppm dipole in a poorly covered direction raises chi-square above the best fit by only about 3.1 for three parameters, so either show this prior and direction dependence (for all five models) and restate the headline accordingly, comparing with 2.9/3.3 ppm only on the same sample and convention, or limit the claim to the constraint along the archival axis, set against Müller et al. (2026), who already report that their two ALMA absorbers rule out an amplitude of about 1 ppm or more (3 sigma) along that direction."*

We implemented **both** the complete five-model prior- and directional-anisotropy audit **and** the explicit archival-axis decomposition against Muller et al. (2026, A&A 706, A365; `arXiv:2512.14441`, author spelling S. Muller). All old and new numbers below are reproduced offline by `verify.py`.

## 1. Withdrawn Claims & Restated Headlines

| Item | Previous Submission (#11677) | Revised Submission |
|---|---|---|
| Headline all-sky amplitude limit (M8, `D3b` Gauss $\Delta\mu/\mu$) | Unqualified `A < 0.88 ppm` ($95.45\%$ CL, `flat-A` $dA\,d\Omega$ only) | **Withdrawn as an unqualified all-sky headline.** Full prior/directional spectrum reported: `flat-A` $<0.88\,\mathrm{ppm}$ vs. Cartesian `flat-c` ($d^3\mathbf{c}$) **$<1.99\,\mathrm{ppm}$**, frequentist worst-direction $\Delta\chi^2\le 4$ $<2.18\,\mathrm{ppm}$, 3D $95.45\%$ ellipsoid ($\Delta\chi^2\le 8.025$) $<2.81\,\mathrm{ppm}$; $\Delta\chi^2_{\min}(2.0\,\mathrm{ppm}) = 3.10$ near $(14.3\,\mathrm{h},+49^\circ)$. |
| `"3.3x tighter"` (M8 vs. Martins $2.9\,\mathrm{ppm}$) and `"2.4x tighter"` (Log vs. Martins $3.3\,\mathrm{ppm}$) | Claimed by dividing `flat-A` $95.45\%$ CDF on `D3b` ($N=31$ strict optical + ALMA) into flat-$(\mathrm{RA},\mathrm{Dec})$ LR4 on `D1` ($N=33$ Martins sample) | **Completely withdrawn.** Comparisons against Martins et al. (2022) are now restricted strictly to matched samples (`D1` convention audit, `D1` vs. `D1+ALMA`, and `D2` vs. `D3`) and matched conventions (LR4, isotropic `flat-A`, Cartesian `flat-c`, frequentist $\Delta\chi^2\le 4$, and 3D ellipsoid). |
| Archival-axis credit relative to Muller et al. (2026) | Described Muller et al. (2026) only as a "rough 2-point fixed-axis dipole estimate $\mathcal{D}\lesssim 1\,\mathrm{ppm}$" without decomposing ALMA-only vs. Optical+ALMA fixed-axis precision | Explicitly acknowledges that Muller et al. (2026, Sec. 5) **already rule out $\mathcal{D}\gtrsim 1\,\mathrm{ppm}$ ($3\sigma$) along the archival axis** from their two ALMA sightlines alone, confirms via 1D fixed-axis WLS fits that adding optical data changes the fixed-axis error bar by $\le 0.01\,\mathrm{ppm}$, and specifies what combining $N=29$ strict optical systems with ALMA uniquely adds (closing ALMA's rank-2 singularity $\sigma_{\max}=\infty$, finite 3D-marginalized archival projections, monopole-marginalized models with $>0$ dof, steeper $f(z)$ scaling tests, and full 3D/4D Wald tensions and Bayes factors). |

## 2. Direct Reproduction of Reviewer Diagnostics & Complete Five-Model Prior/Direction Table

### Verification of Reviewer #11677 Benchmarks (`verify.py` Section C1)
- **M8 (`D3b: Opt+ALMA, Gauss dmu`)**:
  - `flat-A` ($dA\,d\Omega$, $95.45\%$ CDF): $0.88\,\mathrm{ppm}$ (previous headline)
  - `flat-c` ($d^3\mathbf{c} = A^2\,dA\,d\Omega$, $95.45\%$ CDF): **$1.99\,\mathrm{ppm}$** (eigen-rotated GL quadrature $1.986\,\mathrm{ppm}$, cross-checked by $5\times 10^5$ direct $\mathcal{N}(\hat{\mathbf{c}}_D,\mathbf{C}_D)$ draws: $1.99\,\mathrm{ppm}$ — matching reviewer's $\sim 2.0\,\mathrm{ppm}$)
  - Minimum $\Delta\chi^2$ above best fit for a $2.0\,\mathrm{ppm}$ dipole across all sky directions: **$\Delta\chi^2_{\min}(2.0\,\mathrm{ppm}) = 3.10$** at $(\mathrm{RA},\mathrm{Dec})=(14.3\,\mathrm{h},+49^\circ)$ (Lagrange secular equation, verified by 7,200-pt sphere search — matching reviewer's $\sim 3.1$ for 3 parameters)
  - Principal uncertainties of $\mathbf{C}_D$: $(\sigma_{\min},\sigma_{\mathrm{mid}},\sigma_{\max})=(0.08, 0.35, 0.75)\,\mathrm{ppm}$ ($9.1\times$ anisotropy); worst eigen-direction $\hat{\mathbf{e}}_{\max}=(14.4\,\mathrm{h},+51^\circ)$ sits $3.8^\circ$ from the great-circle normal $\hat{\mathbf{n}}_{\mathrm{gc}}=(14.69\,\mathrm{h},+54.0^\circ)$ of PKS 1830$-$211 and B 0218$+$357.

### Old vs. New All-Sky $95.45\%$ Bounds Across All Five Models (`D3b: Opt+ALMA, Gauss dmu`)

| Model | Old `flat-A` ($dA\,d\Omega$) | New `flat-c` ($d^3\mathbf{c}$) | Freq. Profile ($\Delta\chi^2\le 4$) | 3D Ellipsoid ($\Delta\chi^2\le 8.025$) | $(\sigma_{\min},\sigma_{\mathrm{mid}},\sigma_{\max})$ | Worst-Dir $\Delta\chi^2_{\min}(A_0)$ | Geometric Origin of $\hat{\mathbf{e}}_{\max}$ |
|---|---:|---:|---:|---:|---|---:|---|
| **M8** ($\mathrm{ppm}$) | $<0.88$ | **$<1.99$** | $<2.18$ | $<2.81$ | $(0.08,0.35,0.75)$ | $3.10$ ($A_0=2.0$) | $3.8^\circ$ from $\hat{\mathbf{n}}_{\mathrm{gc}}$ (ALMA null axis) |
| **M7** ($\mathrm{ppm}$) | $<1.77$ | **$<4.63$** | $<5.17$ | $<6.81$ | $(0.17,0.57,1.97)$ | $0.15$ ($A_0=2.0$) | $1.2^\circ$ from $\hat{\mathbf{n}}_{\mathrm{plane}}$ (PKS/B02/HE0515 monopole degeneracy) |
| **M10** ($\mathrm{ppm/GLyr}$) | $<0.12$ | **$<0.24$** | $<0.27$ | $<0.34$ | $(0.01,0.06,0.09)$ | $3.36$ ($B_0=0.25$) | $7.9^\circ$ from $\hat{\mathbf{n}}_{\mathrm{gc}}$ |
| **M9** ($\mathrm{ppm/GLyr}$) | $<0.22$ | **$<0.53$** | $<0.59$ | $<0.78$ | $(0.02,0.07,0.22)$ | $0.22$ ($B_0=0.25$) | $3.2^\circ$ from $\hat{\mathbf{n}}_{\mathrm{plane}}$ |
| **Log** ($\mathrm{ppm}$) | $<1.38$ | **$<2.69$** | $<2.90$ | $<3.71$ | $(0.13,0.65,0.98)$ | $1.18$ ($A_0=2.0$) | $10.2^\circ$ from $\hat{\mathbf{n}}_{\mathrm{gc}}$ |

*(Full results for `D1: Martins22 (N=33)`, `D1+ALMA (N=35)`, `D2: Strict Opt (N=29)`, `D3a` [$\Delta\mu=0$], `D3c` [conservative $3\sigma/3$], and `D3d` [no-Kotuš + ALMA Cons] are provided in `SOLUTION.md` Table 1 and verified in `verify.py` Section C1.)*

## 3. Matched-Sample & Matched-Convention Comparison with Martins et al. (2022)

- **Convention effect on the same sample (`D1: Martins22, N=33`)**:
  - **M8**: $2.93\,\mathrm{ppm}$ [flat $(\mathrm{RA},\mathrm{Dec})$, LR4, $91.9\%$ CDF; published $2.9$] $\to 3.54$ [flat $(\mathrm{RA},\mathrm{Dec})$, $95.45\%$ CDF] $\to 3.62$ [iso `flat-A`, $95.45\%$] $\to 6.38$ [Cartesian `flat-c`, $95.45\%$] $\to 6.94$ [$\Delta\chi^2\le 4$] $\to 9.07\,\mathrm{ppm}$ [3D ellipsoid].
  - **Log**: $3.34\,\mathrm{ppm}$ [flat $(\mathrm{RA},\mathrm{Dec})$, LR4, $93.2\%$ CDF; published $3.3$] $\to 3.76$ [flat $(\mathrm{RA},\mathrm{Dec})$, $95.45\%$ CDF] $\to 3.84$ [iso `flat-A`, $95.45\%$] $\to 6.47$ [Cartesian `flat-c`, $95.45\%$] $\to 6.95$ [$\Delta\chi^2\le 4$] $\to 9.24\,\mathrm{ppm}$ [3D ellipsoid].
- **Adding ALMA on the same sample (`D1 -> D1+ALMA`, Gauss / Cons)**:
  - **M8**: `flat-c` $6.38 \to 1.80 / 1.94\,\mathrm{ppm}$; `flat-A` $3.62 \to 0.82 / 1.10\,\mathrm{ppm}$; Martins LR4 $2.93 \to 0.51 / 0.87\,\mathrm{ppm}$.
  - **Log**: `flat-c` $6.47 \to 2.38 / 2.71\,\mathrm{ppm}$; `flat-A` $3.84 \to 1.27 / 1.63\,\mathrm{ppm}$; Martins LR4 $3.34 \to 0.83 / 1.34\,\mathrm{ppm}$.
- **Adding ALMA on Murphy's strictly distortion-controlled optical sample (`D2 -> D3b / D3c`)**:
  - **M8**: `flat-c` $13.66 \to 1.99 / 2.11\,\mathrm{ppm}$; `flat-A` $9.79 \to 0.88 / 1.18\,\mathrm{ppm}$; 3D ellipsoid $17.46 \to 2.81 / 2.89\,\mathrm{ppm}$.
  - **Log**: `flat-c` $15.47 \to 2.69 / 3.00\,\mathrm{ppm}$; `flat-A` $11.22 \to 1.38 / 1.80\,\mathrm{ppm}$; 3D ellipsoid $19.76 \to 3.71 / 4.00\,\mathrm{ppm}$.

## 4. Archival-Axis Decomposition vs. Muller et al. (2026) (`verify.py` Section C2)

- Reproduced Muller et al. (2026) Sec. 5 $|x|+3\sigma_x$ arithmetic ($0.545 \approx 0.55\,\mathrm{ppm}$ for PKS 1830$-$211, $1.502 \approx 1.50\,\mathrm{ppm}$ for B 0218$+$357, quadrature difference $1.60\,\mathrm{ppm}$ across $\Delta\cos\Theta\approx 1.6 \implies \mathcal{D}\gtrsim 1\,\mathrm{ppm}$ ruled out at $3\sigma$).
- Added `SOLUTION.md` Table 2 explicitly comparing **ALMA-only**, **Optical-only ($N=29$)**, and **Optical+ALMA ($N=31$)** for all 5 models on both 1D fixed-axis fits and full data-space predictive tension / Bayes factors ($T_2^2 / T_1^2$ for ALMA alone vs. $T_3^2$ for Optical and Optical+ALMA).

## 5. Additional Code, Numerical, & Citation Refinements

- **Grid-independent LR4 interpolation & eigen-rotated quadrature**: Upgraded `verify.py` to linearly interpolate $-2\ln[p(A)/p_{\max}]=4$ on a finer $n_A=1201$ grid (updating Martins `D1` LR4 CDF coverages from `91.8%/93.0%` to `91.9%/93.2%`, `Log D1` LR4 from `3.33` to `3.34 ppm`, and `Log D2` `flat-A` from `11.21` to `11.22 ppm`), aligned the Gauss–Legendre polar axis with $\hat{\mathbf{e}}_{\max}$ to prevent thin-belt discretization error on anisotropic ellipsoids, and added $5\times 10^5$-sample direct multivariate-Gaussian Monte Carlo cross-checks for `flat-c` and spherical-grid cross-checks for $\Delta\chi^2_{\min}(A_0)$.
- **Citation corrections**: Updated Muller et al. (2026) to its published journal citation (`A&A 706, A365`, `arXiv:2512.14441`, author spelling `S. Muller`) and corrected Bainbridge & Webb (2017, MNRAS 468, 1639) from `arXiv:1704.08710` (their Universe 2017 companion paper) to `arXiv:1606.07393` (`10.1093/mnras/stx179`).
- **Unchanged valid results preserved**: King et al. (2012) Table 2 benchmark and $2\times 10^5$-trial permutation bootstrap reconciliation, full 3D/4D Wald tensions and Bayes factors, redshift-scaling tests ($f(z)=z, z^2$ and matched $z<1.5 / z\ge 1.5$ slices), and the 293-absorber WM15 LRD + telescope-monopole decomposition (including per-model profile-MLE $\sigma_{\mathrm{rand}}$ AIC/BIC and $\sigma_{\mathrm{rand}}$ scale sweep) are fully preserved and pass all assertions in `verify.py` (`43.0 s`, `EXIT=0`).
