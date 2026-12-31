# Summary of Changes (Revision of Issue #15058 — PC-006996)

This revision directly addresses all three reviewer requests on GitHub issue `#15058`. All production scripts, raw JSON/TXT outputs, compact offline real-data LOS bundles, and the updated standalone offline `verify.py` are included under `/workspace/submission/PC-006996/`.

---

## Response to Reviewer Request 1
> *"Please add the scripts and outputs behind Verification items 4–6 of SOLUTION.md (including `05_exp2_lcdm_ensemble.py` and `06_exp3_4_attractor_and_nn.py`), and reconcile them with `verify_output.txt`, which for `Vm=300, Rm=220, CF4 W1, N=3246` gives an M3 evidence of `+16.57` and outer RMSE `257.7` to `89.2 km/s` rather than `+8.39` and `155.1` to `67.1`; quoting the spread over several mock realisations would settle this."*

### What was added
- Added all reproducible scripts under `scripts/` and their complete raw `.json` and `.txt` outputs under `outputs/`:
  - `scripts/tfr_core.py`: shared marginalised forward-TF likelihood (7-pt Gauss–Hermite + 100-pt trapezoidal radial quadrature, analytical Fisher-identity gradients, both linear and smooth power-law galaxy bias, prior-regularized Student-$t$ importance sampling, and 1D Laplace-profile quadrature `m3_profile_quadrature_lnZ` over $\lambda \in [0, 0.95]$).
  - `scripts/00_prepare_real_cf4_data.py`: builds the offline real-data LOS bundles in `data/`.
  - `scripts/04_exp1_fisher_kl_flux.py` $\to$ `outputs/exp1_fisher_kl_flux.{json,txt}` (Verification item 4: $N=4{,}000$ CRN Fisher/Schur projection, $V_m=600$ KL scatter partition, and $m_{\rm lim}=14.2$ flux-selection test).
  - `scripts/05_exp2_lcdm_ensemble.py` $\to$ `outputs/exp2_lcdm_ensemble.{json,txt}` (Verification item 5: 34 independent $128^3$ correlated $\Lambda$CDM boxes at $R_{\max}=200$ [12 W1, 12 SDSS] and $R_{\max}=155\,h^{-1}\mathrm{Mpc}$ [10 W1] with paired CRN constant-dipole controls).
  - `scripts/06_exp3_4_attractor_and_nn.py` $\to$ `outputs/exp3_4_attractor_and_nn.{json,txt}` (Verification item 6: 24-realization W1 ensembles at $cz_{\max}=15{,}000$ and $18{,}500\,\mathrm{km\,s}^{-1}$, 12-realization SDSS ensemble, explicit reproduction of `seed=303`, 5 full 7-model IS benchmarks, bounded-$\lambda$ 8-realization/$V_m$ detection-threshold scan, and Exp 4 super-survey NN absorption).
  - `scripts/07_real_cf4_fits.py` $\to$ `outputs/real_cf4_fits.{json,txt}` (Verification item 7: real public CF4 fits across 8 suites).
- Updated `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network, `184.9 s` total runtime, exit code `0`, output archived in `outputs/verify_output.txt`) so it both executes live nonlinear checks and cross-audits all saved JSON outputs.

### Multi-realization reconciliation of `+16.57` / `257.7 -> 89.2` vs. `+8.39` / `155.1 -> 67.1`
The discrepancy arose because the previous `SOLUTION.md` and `verify.py` each quoted a **single mock realization** (and `verify.py` used `seed=303` with $cz_{\max}=18{,}500\,\mathrm{km\,s}^{-1}$ rather than $15{,}000\,\mathrm{km\,s}^{-1}$). Because only $\sim 150\text{--}170$ galaxies at $r>100\,h^{-1}\mathrm{Mpc}$ sample the steep $(1-r/R_m)^{-2}$ infall gradient near $R_m=220\,h^{-1}\mathrm{Mpc}$, single-realization realizations have substantial realization-to-realization scatter. Running **24 independent realizations** settles the discrepancy cleanly:

| Benchmark (`Vm=300, Rm=220, l=295°, b=-3°, alpha=2, CF4 W1, N=3246`) | $\Delta\ln\mathcal{Z}(\text{M3}-\text{M0})$ | $\Delta\ln\mathcal{Z}(\text{M1}_\Lambda-\text{M0})$ | $\Delta\ln\mathcal{Z}(\text{M4}-\text{M0})$ | Outer RMSE ($r>100\,h^{-1}\mathrm{Mpc}$) `M0 -> M3` [km/s] |
|---|---:|---:|---:|---:|
| Previous `SOLUTION.md` (single mock, $cz<15{,}000$) | $+8.39$ | $+2.17$ | $-5.29$ | $155.1 \to 67.1$ |
| Previous `verify_output.txt` (`seed=303`, $cz<18{,}500$) | $+16.57$ | $+4.41$ | $-5.30$ | $257.7 \to 89.2$ |
| **New 24-realization ensemble ($cz<15{,}000$, med [IQR])** | **$+10.59$ [$+7.79\ldots+12.77$]** (mean $+11.26\pm 4.86$, range $[+5.13,+23.55]$) | **$+2.92$ [$+1.97\ldots+3.47$]** | **$-5.07$** | **$170.8$ [$154.9\ldots 184.8$] $\to 62.9$ [$56.6\ldots 75.0$]** |
| **New 24-realization ensemble ($cz<18{,}500$, med [IQR])** | **$+10.88$ [$+8.10\ldots+14.32$]** (range $[+4.88,+23.42]$) | **$+3.09$ [$+1.87\ldots+3.77$]** | **$-4.99$** | **$177.9$ [$163.0\ldots 192.5$, max $302.0$] $\to 63.6$ [$60.0\ldots 79.6$]** |
| Reproduced `seed=303` (`W1_prev_verify_seed303`) | $+16.52$ (IS $+16.40\pm 0.10$) | $+4.41$ (IS $+4.63\pm 0.15$) | $-5.30$ (IS $-5.14\pm 0.08$) | $257.7 \to 89.2$ |
| Live median representative in new `verify.py` (`W1_median_rep`) | $+9.20$ (IS $+8.99\pm 0.16$) | $+3.25$ | $-5.66$ | $164.6 \to 61.0$ |

Thus `seed=303` (`+16.52`, `257.7 -> 89.2 km/s`) sits in the upper tail of the 24-realization distribution, while the earlier `+8.39` (`155.1 -> 67.1 km/s`) sits in the lower quartile, and `M3` decisively beats `M0` in **24/24** realizations.

### Additional numerical bug fixes identified while building the scripts
- **Boundary-Laplace artifact in `M3` detection-threshold scan:** When $\hat\lambda$ hit the boundary $\lambda=0$ (especially at $V_m=0$), clamping small Hessian eigenvalues in a naive 16D Laplace approximation produced a spurious positive $\Delta\ln\mathcal{Z}$ offset. Replacing it with 1D Laplace-profile quadrature over $\lambda\in[0,0.95]$ (`m3_profile_quadrature_lnZ`) restores unbiased null calibration: across 8 realizations per $V_m$, median $\Delta\ln\mathcal{Z}(\text{M3}-\text{M0}) = -0.03$ [IQR $-0.28\ldots+0.06$], $+1.13$, $+3.86$, $+7.38$, $+12.02$, $+19.81$ at $V_m = 0, 120, 180, 240, 300, 380\,\mathrm{km\,s}^{-1}$.
- **Paired CRN control in `05_exp2_lcdm_ensemble.py`:** Computing $\Lambda$CDM bias via paired CRN against the constant-dipole truth isolates pure spatial-flow misspecification from finite-sample estimation noise ($\mathrm{RMS}(\Delta a_{\rm TFR})=0.0015\,\mathrm{mag}$, max $0.0030\,\mathrm{mag}$ on SDSS, matching analytical scaling, vs. previous un-paired $0.0072\,\mathrm{mag}$).

---

## Response to Reviewer Request 2
> *"Please compare with Willick et al. 1997 (`astro-ph/9612240`, Sec. 4), which added a traceless external quadrupole to a forward Tully-Fisher fit on real data and found a much higher likelihood, and state what your result adds beyond it."*

- Downloaded and inspected the full LaTeX source (`willick.tex`) of **Willick, Strauss, Dekel, & Kolatt (1997)** (`astro-ph/9612240`, ApJ 486, 629), specifically Sec. 4.4–4.7, Table 2, and Appendix B.
- Added an explicit quantitative comparison in `## Derivation` (Sec. 1), `## Verification` (Item 1), `## Sources`, and `## Comparison with known results`:
  - **What Willick+97 did:** Added a traceless symmetric external quadrupole $\mathbf{v}_Q(\mathbf{r}) = \mathcal{V}_Q\mathbf{r}$ to `VELMOD` on $N=838$ Mark III TF galaxies ($cz_{\rm LG}\le 3{,}000\,\mathrm{km\,s}^{-1}$) vs. IRAS 1.2 Jy ($R_{\max}=128\,h^{-1}\mathrm{Mpc}$). Fixing $\mathcal{V}_Q$ to its $\beta_I$-averaged exploratory values reduced $-2\ln\mathcal{L}$ by $\sim 20$ points (heuristic $\sim e^{7.5}\approx 2000$), revealed a $3.3\%$ rms shear toward Ursa Major ($147\,\mathrm{km\,s}^{-1}$ at $20\,h^{-1}\mathrm{Mpc}$), shifted $\beta_I: 0.563\pm 0.074 \to 0.492\pm 0.068$ fixed ($0.47$ freely fitted; $0.635\to 0.544$ at $500\,\mathrm{km\,s}^{-1}$ smoothing), and made $\chi^2_\xi$ acceptable. In Appendix B.2, they attributed the $3.3\%$ shear primarily to internal Wiener-filter damping ($1.5\text{--}3\%$) and shot noise ($1.7\beta\%$) inside $30\text{--}128\,h^{-1}\mathrm{Mpc}$.
  - **Analytical correction to Willick+97 Eq. (B12):** We identified that Eqs. (B9–B10) of Willick+97 omitted the wavevector-direction factor $P_2(\hat{\mathbf{k}}\cdot\hat{\mathbf{z}})$, whose spherical average $\langle P_2^2\rangle = 1/5$ yields $r^{-1}\langle[v_{{\rm ext},r}^{(2)}]^2\rangle^{1/2}/H_0 = \frac{2f}{3\sqrt{5}}\sigma_R$ — a factor $\sqrt{5}$ smaller than Eq. (B12)'s $\frac{2f}{3}\sigma_R$ ($0.372\%$ vs. $0.832\%$ at $R_{\max}=200$; $0.732\%$ vs. $1.636\%$ at $R_{\max}=128\,h^{-1}\mathrm{Mpc}$), strengthening Willick+97's conclusion that pure exterior $\Lambda$CDM shear at $R_{\max}=128$ is sub-percent.
  - **Four concrete additions beyond Willick+97:** (1) CMB-frame deep CF4 depths ($r/R_{\max}\sim 0.75\text{--}1$ vs. LG-frame $r/R_{\max}\le 0.23$) where $\mathbf{V}_0$, shear, and $\ell\ge 3$ multipoles jointly couple to asymmetric survey footprints; (2) full joint marginalization & Laplace/Student-$t$ IS/1D-quadrature Bayesian model comparison across 6 nested models including the 1-extra-parameter harmonic exterior attractor `M3`; (3) closed-form $\Lambda$CDM multipole variances for all $\ell\ge 1$, internal–external correlation $\rho_{\rm ie}^{(\ell)}(r)$, Harmonic Shell Theorem / ZoA parity blindness, 1st-order Fisher/Schur footprint-leakage law, and 2nd-order KL scatter-partition theorem; (4) modern real-data CF4+2MRS fits showing that strong tidal shear against linear Wiener-filtered 2MRS (`CORAS`, $+9.24$ W1 / $+8.91$ SDSS, shifting $\beta$ by $-0.075$ on W1) collapses when switching to neural-network 2MRS (`Lilow+24`, $+2.26$ W1 / $-0.47$ SDSS), empirically validating Willick+97 Appendix B.2's Wiener-damping mechanism on modern surveys.

---

## Response to Reviewer Request 3
> *"Please either fit M0, M1 and M3 to the public CF4 Tully-Fisher data with a published reconstruction, or limit the claims to mock forecasts, in particular the heading 'Resolution of the Watkins+25 vs. Stiskalek+25 vs. Yasin+26 discrepancy' and the statement in 'Comparison with known results' that the `2509.14997` signals are proven not to come from mass outside `200 Mpc/h`."*

We did **both**: we legitimately downloaded and fitted real public CF4 Tully–Fisher catalogs against two published real-space 2MRS reconstructions, **and** narrowed/de-hyped the overclaiming headings and statements to match exact empirical scope.

### Direct real-data CF4 + 2MRS fits (`scripts/07_real_cf4_fits.py`, verified offline in `verify.py [6/6]`)
- **Public data used:** CosmicFlows-4 TF catalog (Kourkchi et al. 2020, ApJ 902, 145, VizieR `J/ApJ/902/145`, Stiskalek+25 cuts `Q==5`, $\eta>-0.3$, $|b|>7.5^\circ$, $0<V_{\rm CMB}<15{,}000\,\mathrm{km\,s}^{-1}$: $N=3{,}276$ WISE W1 and $N=5{,}018$ SDSS $i$-band after $4\sigma$ clip, plus unclipped $Q=5$ cross-checks) coupled to two published $R_{\max}=200\,h^{-1}\mathrm{Mpc}$ real-space 2MRS reconstructions: **Lilow & Nusser (2021, `CORAS`)** linear Wiener filter (`zCMB` and `zLG`) and **Lilow, Ganeschaiah Veena & Nusser (2024, `2MRS-NeuralNet`)** neural network. (The 2M++/Carrick+15 and BORG/Manticore-Local servers were unreachable from this container; we state this limitation explicitly in `## Result`, `## Claim`, and `## Which open part`.)
- **Key real-data findings (all 8 suites in `outputs/real_cf4_fits.txt`):**

| Real CF4 Band + 2MRS Reconstruction | `M1` ($\Lambda$CDM) $\Delta\ln\mathcal{Z}_{\rm IS}$ ($s_{\rm rms}$) | `M1` (wide) $\Delta\ln\mathcal{Z}_{\rm IS}$ | `M3` ($\alpha=2$) $\Delta\ln\mathcal{Z}_{\rm Q}$ / IS | `M4` (ZP dipole) $\Delta\ln\mathcal{Z}_{\rm IS}$ ($\Delta_{\rm ZP}$) |
|---|---:|---:|---:|---:|
| CF4 W1 ($N=3{,}276$) + Linear `CORAS zCMB` | **$+9.24\pm 0.11$** ($0.58\%\,H_0$) | **$+15.69\pm 0.08$** | **$-1.58$ / $-1.91\pm 0.23$** | **$+16.81\pm 0.06$** ($0.1268\,\mathrm{mag}$) |
| CF4 W1 ($N=3{,}276$) + NN `Lilow+24` | $+2.26\pm 0.10$ ($0.32\%\,H_0$) | $-3.03\pm 0.07$ | $+0.22$ / $-0.47\pm 0.24$ | **$+14.98\pm 0.06$** ($0.1155\,\mathrm{mag}$) |
| CF4 SDSS $i$ ($N=5{,}018$) + Linear `CORAS zCMB` | **$+8.91\pm 0.09$** ($0.49\%\,H_0$) | **$+8.83\pm 0.08$** | **$-2.52$ / $-3.33\pm 0.28$** | **$-3.67\pm 0.07$** ($0.0555\,\mathrm{mag}$) |
| CF4 SDSS $i$ ($N=5{,}017$) + NN `Lilow+24` | **$-0.47\pm 0.09$** ($0.16\%\,H_0$) | $-8.78\pm 0.08$ | **$-2.00$ / $-2.11\pm 0.17$** | **$-5.54\pm 0.06$** ($0.0240\,\mathrm{mag}$) |

### Revised framing & corrected literature citations
- Replaced the overclaiming heading `'Resolution of the Watkins+25 vs. Stiskalek+25 vs. Yasin+26 discrepancy'` with `'Physical interpretation of the Watkins+25, Stiskalek+25, and Yasin+26 diagnostics'`.
- Replaced `'proven not to come from mass outside 200 Mpc/h'` with scoped empirical statements tied strictly to the tested harmonic exterior-mass models and 2MRS reconstructions (explicitly noting that direct evaluation on 2M++/Carrick+15 and Manticore-Local real-space grids remains open).
- Updated the cited cluster-quadrupole evidences from Yasin et al. (2026, `arXiv:2602.06007`, `Tables/table2_beyond_dipoles.tex`) from the outdated `-3.24` / `-3.68` values to the published values $\Delta\ln\mathcal{Z} = -0.58\pm 0.04$ (C15) and $+1.93\pm 0.04$ (Manticore, dropping to $-0.36\pm 0.04$ without A3526/S0753).
