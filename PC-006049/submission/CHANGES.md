# Changes in Revision of PC-006049 (Issue #11823)

This revision addresses all three numbered reviewer requests on issue `#11823` in full, along with minor audit corrections discovered during re-verification. Every updated number below is reproduced and asserted offline by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network access, exit `0` in `175.7s`); previous numbers match the original `#11823` `verify.py` run (`58.5s`, exit `0`).

---

## Request 1: Complete Barrier Ranges Across Every Dataset and Prior Choice

> **Reviewer request 1:** *In the Synthesis of your write-up, please correct the statement of an irreducible barrier of +4.8 to +10.6, because your own lensing-inclusive results give +3.22 for Pantheon+ (+2.27 with sigma_tau = 0.010) and your distance-only gaps with supernovae are +0.27 to +3.36; quote the range for each dataset and prior choice, including these lower values.*

### What was changed
- **Removed the over-narrowed range `"irreducible barrier +4.8–+10.6 in chi2"`** from the Synthesis (previous `SOLUTION.md` line 36) and revised every barrier summary across `Result`, `Synthesis`, `Derivation`, and `Comparison with known results`.
- **Quoted the complete dataset- and prior-dependent numerical $\mathrm{Gap}(\mathrm{WEC}\text{ vs. }\mathrm{CPL}) \equiv \chi^2_{\min}(\mathcal{C}_{\rm WEC}) - \chi^2_{\min}(\mathrm{CPL})$ ranges everywhere**, explicitly including all lower values:
  - **Distance-only (verbatim `cmb_desi` Eq. A.1, no lensing):** `+0.27` to `+3.36` with SNe (`+0.27` Pantheon+ [`+1.45` locking $z \le 0.0101$], `+2.17` DES-Dovekie, `+2.26` DES-SN5YR, `+3.36` Union3) and `+7.34` without SNe; under **true Lemos–Lewis (`2302.12911`) $\omega_{bc} = 0.141436$ ($\omega_m = 0.14208$)**, `-0.82` to `+1.97` with SNe (`-0.82` Pantheon+ [`+0.36` locking $z \le 0.0101$], `+1.03` DES-Dovekie, `+1.06` DES-SN5YR, `+1.97` Union3) and `+5.73` without SNe.
  - **Distance-only (`cmb_bh`, Plik+ACT DR6 lensing compressed prior):** `+1.63` to `+5.06` with SNe (`+1.63` Pantheon+, `+3.58` DES-Dovekie, `+3.78` DES-SN5YR, `+5.06` Union3) and `+9.29` without SNe.
  - **Lensing-inclusive (verbatim `cmb_desi` + 19-bin ACT DR6 + Planck PR4 baseline, $\sigma_\tau = 0.006$):** `+3.16` to `+6.29` with SNe (`+3.16` Pantheon+ [`+5.00` locking $z \le 0.0101$], `+4.72` DES-Dovekie, `+4.90` DES-SN5YR, `+6.29` Union3) and `+10.06` without SNe (previous single-$L=100$ values were `+3.22` to `+6.37` with SNe and `+10.18` without SNe); under **true Lemos–Lewis $\omega_{bc} = 0.141436$**, `+2.21` to `+5.20` with SNe and `+8.84` without SNe.
  - **Lensing-inclusive (verbatim `cmb_desi` + 19-bin ACT DR6 + Planck PR4 baseline, widened $\sigma_\tau = 0.010$):** `+2.35` to `+5.48` with SNe (`+2.35` Pantheon+, `+4.01` DES-Dovekie, `+4.17` DES-SN5YR, `+5.48` Union3) and `+9.30` without SNe (previous single-$L=100$ values were `+2.27` to `+5.42` with SNe and `+9.29` without SNe); under **true Lemos–Lewis $\omega_{bc} = 0.141436$**, `+1.37` to `+4.31` with SNe and `+7.98` without SNe.
  - **Individual & extended bandpowers ($\sigma_\tau = 0.006$):** Planck PR4 alone (9 bins) `+2.03` to `+5.10` (`+8.86` No SN); ACT DR6 baseline alone (10 bins) `+3.20` to `+6.47` (`+10.39` No SN); ACT DR6 + Planck PR4 extended (22 bins) `+3.71` to `+6.92` (`+10.76` No SN).
  - **Separate RSD cross-checks added to 19-bin `actplanck_baseline` ($\sigma_\tau = 0.006$):** `+DESI DR1` $f\sigma_{s8}$ gives `+3.70` to `+6.78` (`+10.48` No SN); `+SDSS DR16` $f\sigma_8$ gives `+5.06` to `+7.41` (`+9.16` No SN).
  - **High-$\tau$ CMB priors (distance-only):** `SPA-no-tau` ($\tau = 0.076$) gives `-1.47` to `+1.13` (`+4.78` No SN); `High-tau P-ACT` ($\tau = 0.11$) reverses sign across all four SN datasets to `-3.79` to `-2.21` (`+1.06` No SN).

---

## Request 2: Global Optimality vs. Numerical Optimization Results

> **Reviewer request 2:** *Please either prove global optimality or describe the minima as numerical results, removing wording such as "we prove ... no further distance gain is possible" and "cannot be bridged by any" history, which goes beyond your own note that the optimisation is only certified numerically.*

### What could not be proved analytically, and how claims were narrowed
- **Plain statement of limitation:** Because $D_M(z)$, $D_H(z)$, and $\mu(z)$ depend nonlinearly on $u(z) = \omega_{\rm DE}(z)$ through $H(z)^{-1}$, the composite objective $\chi^2(\omega_b, \omega_{bc}, u)$ is **not** analytically proved globally convex over $\mathcal{C}_{\rm quint^+}$, $\mathcal{C}_{\rm WEC}$, or $\mathcal{C}_{\rm NEC}$. We therefore do **not** claim an analytical proof of global optimality.
- **Claims narrowed throughout `SOLUTION.md` and `verify.py`:**
  - Removed all overclaiming phrases: `"we prove ... no further distance gain is possible"` (previous line 237), `"cannot be bridged by any"` (previous line 36), `"irreducible barrier"` (previous lines 16, 31, 36, 240), `"rigorously solve the infinite-dimensional ... problem"` (previous line 44), `"rule out all evolving dark-energy models"` (previous line 5), and `"global optimality is therefore certified numerically"` (previous line 100, changed to `"corroborated numerically"`).
  - Replaced `"Infinite-Dimensional Non-Phantom Variational Lower Bounds"` with `"Non-Phantom Variational Structure (Proved Analytically) and Discretized Distance Bounds (Numerical Optimization Results)"` (and updated `verify.py` Section 2 header accordingly).
  - Explicitly separated **what is proved analytically** from **what is numerical**:
    - *Proved analytically:* Theorem 1 (kinematic bijection and convex-cone structure) and Theorem 2, Part A (explicit proof via the Intermediate Value Theorem—including strict positivity $H^2(z; c_{k-1}) > H^2(z_{k-1}; u(z_{k-1})) > 0$ even for negative $c_{k-1}$ in $\mathcal{C}_{\rm NEC}$ since $\omega_{bc}(1+z)^3 + \omega_{r+\nu}(z)$ is strictly increasing, and zero extra jumps at data redshifts $z_k$—that the infimum of $\chi^2$ over all monotone histories in $\mathcal{C}_{\rm WEC}/\mathcal{C}_{\rm NEC}$ equals the infimum over finite staircases with at most one jump per data-free redshift interval) + Part B (adjoint influence function $\Psi(s)$ and Pontryagin/KKT necessary conditions).
    - *Numerical optimization results:* Every $\chi^2_{\min}$ value and $\Delta\chi^2$ gap is described as a numerical optimization result on the discretized problem, corroborated by analytical gradients (verified against central finite differences to $10^{-12}$–$10^{-7}$), KKT complementarity satisfaction asserted across all 10 runs (`WEC max|act_psi|=1.87e-4`, `min(psi)=-3.13e-6`, `quint+ max KKT=2.23e-5`, `min BB=97.5%`, `max|NEC-WEC|=4.55e-13`), continuum refinement ($M = 65, 120, 235$), full-$[0, z_*]$ extension ($z_{\rm cut} = 1089$), nested lensing-inclusive WEC grid refinement ($M = 22 \to 65$, agreeing to $\le 0.0028$), and **expanded randomized multi-start checks** across all 5 SN configurations in `verify.py` Section 3 (increased from 6 NEC starts on 2 datasets to **10 NEC starts including $u_0 < 0$, 6 `quint+` starts, and 6 CPL starts on all 5 datasets**, all converging to the same minimum to `0.00000`).
  - Also removed all non-mathematical uses of `"exact"` across `SOLUTION.md`.

---

## Request 3: Evaluation Against Official ACT DR6 and Planck PR4 CMB Lensing Bandpowers

> **Reviewer request 3:** *Please either evaluate the best-fit histories against the ACT DR6 and Planck PR4 lensing bandpowers, or present the single-multipole (L = 100) comparison as an approximate indication and keep it separate from the headline conclusion that CMB lensing raises the non-phantom barrier.*

### What was changed (Option A implemented in full)
- **Downloaded and embedded official published lensing likelihoods offline in `verify.py`:**
  - From `ACTCollaboration/act_dr6_lenslike` v1.2 (LAMBDA `ACT_dr6_likelihood_v1.2.tgz`): official bandpowers, bin window matrices, CMB-marginalized covariances (including the ~18% ACT$\times$Planck cross-covariance and Hartlap debiasing), and CAMB fiducial spectrum `cosmo2017_10K_acc3_lenspotentialCls.dat` for `act_baseline` (10 bins, $40 \le L \le 763$), `act_extended` (13 bins, $40 \le L \le 1300$), `actplanck_baseline` (19 bins, $8 \le L \le 763$), and `actplanck_extended` (22 bins, $8 \le L \le 1300$), plus unmarginalized `act_baseline` for the published $A_{\rm lens}$ benchmark.
  - From `carronj/planck_PR4_lensing`: official standalone 9-bin `PlanckPR4LensingMarged` ($8 \le L \le 400$) bandpowers, bin windows, CMB-marginalized covariance, published $N^{(1)}$ linear delta-window correction matrices, and CAMB fiducial spectrum `FFP10_wdipole_lenspotentialCls.dat`.
- **Replaced single-$L=100$ linear proxy with a calibrated nonlinear Limber $C_L^{\kappa\kappa}$ model:**
  - Computes $C_L^{\kappa\kappa}$ across 35 log-spaced multipole nodes $L \in [2, 2998]$ (pre-contracted with the official bin window matrices) using the Hamiltonian linear-growth ODE, the Eisenstein & Hu (1999) massive-neutrino master transfer function (`astro-ph/9710252` Eqs. 15–26), and Takahashi et al. (2012) revised Halofit (`1208.2701` Eqs. A6–A13), ratio-anchored to the published CAMB FFP10 fiducial spectrum.
  - **Direct validation in `verify.py` Section 1:**
    - Raw unanchored `EH99 + Halofit` deviates from CAMB FFP10 by up to `2.65%` near $L \sim 200$ (showing why CAMB ratio-anchoring is required).
    - FFP10 ratio-anchoring cross-validates against a **second, independent** CAMB spectrum (`cosmo2017_10K_acc3`) to **`0.15%` max error on $L \le 700$** and **`0.94%` on $L \le 1200$**.
    - Reproduces official `test_act.py` $\chi^2$ (`ACT10 = 14.01` vs. `14.06`, `ACT13 = 17.45` vs. `17.66`, `AP19 = 20.94` vs. `21.07`, `AP22 = 24.11` vs. `24.40`), `tests_pr4lensing.py` (`8.425` vs. CAMB `8.368`), Carron et al. (`2206.07773`) Planck PR4 ($A_{\rm lens} = 1.0032 \pm 0.0241, \chi^2 = 8.50$ vs. pub. $1.004 \pm 0.024, \chi^2 = 8.5$), and Qu et al. (`2304.05202`) ACT DR6 baseline unmarginalized ($A_{\rm lens} = 1.0163 \pm 0.0235$ vs. pub. $1.013 \pm 0.023$).
    - On the 19-bin CMB-marginalized `actplanck_baseline` likelihood, Planck 2018 yields $A_{\rm lens} = 1.0082 \pm 0.0206$ ($\chi^2 = 19.88$), capturing the broader error ($\pm 0.0206$ vs. naive uncorrelated $\pm 0.018$ in `#11823`).
- **Direct bandpower evaluation at distance-only optima (`verify.py` Section 7a):**
  - Across all 5 SN configurations, the distance-only WEC optima suffer a lensing penalty relative to CPL of $\Delta\chi^2_{\rm lens}(\mathrm{WEC} - \mathrm{CPL}) = +3.97$ to $+4.61$ at fixed $\tau$ and $+3.00$ to $+3.48$ after profiling $\Delta\tau$ ($\sigma_\tau = 0.006$) on 19-bin `actplanck_baseline` (`+3.02` to `+3.54` on ACT 10-bin, `+1.70` to `+1.97` on Planck PR4 9-bin, `+3.64` to `+4.26` on 22-bin extended).
  - On DES-Dovekie, the WEC/CPL bandpower deficit widens monotonically from `-2.80%` to `-4.58%` across ACT DR6 ($L=53$–$701$) and `-2.70%` to `-4.06%` across Planck PR4 ($L=28$–$377$).
  - Modeling sensitivity checks on DES-Dovekie AP19 ($\sigma_\tau = 0.006$, base `+3.00`): explicit $w(z)$ in Halofit shifts CPL $\chi^2$ by `+0.0019`; nonlinear $\Delta\tau$ inside Halofit shifts WEC$-$CPL by `-0.0150`; linear-ratio scaling gives `+2.87`; CamSpec PR4 $(A_s, n_s)$ reference increases the split to `+3.51`.
- **Self-consistent $\tau \to \omega_m$ closure on 19-bin `actplanck_baseline`:**
  - $\tau = 0.051 \pm 0.006 \implies \omega_m = 0.14296$ (true Lemos–Lewis $\omega_{bc}$: `0.14250`; old $L=100$: `0.14313`; published SPA: `0.14332`).
  - $\tau = 0.110 \pm 0.006 \implies \omega_m = 0.14013$ (true Lemos–Lewis $\omega_{bc}$: `0.13969`; old $L=100$: `0.14000`; published High-$\tau$ P-ACT: `0.13960`).

### Old (`#11823`, single-$L=100$ proxy) vs. New (Official Full Bandpowers) Comparison Table
All values below are numerical $\mathrm{Gap}(\mathrm{WEC}\text{ vs. }\mathrm{CPL}) = \chi^2_{\min}(\mathrm{WEC}) - \chi^2_{\min}(\mathrm{CPL})$ on DESI DR2 + `cmb_desi`:

| Probe Combination | Version | No SN | Pantheon+ | DES-Dovekie | Union3 | DES-SN5YR |
|---|---|---:|---:|---:|---:|---:|
| Distance only (`cmb_desi`) | Unchanged | $+7.34$ | $+0.27^*$ | $+2.17$ | $+3.36$ | $+2.26$ |
| Distance only (`cmb_bh`) | Unchanged | $+9.29$ | $+1.63$ | $+3.58$ | $+5.06$ | $+3.78$ |
| `+CMBL` ($\sigma_\tau = 0.006$) | **Old (`#11823` $L=100$ proxy)** | $+10.18$ | $+3.22^\dagger$ | $+4.79$ | $+6.37$ | $+4.98$ |
| **`+ACT+PR4 baseline` (19 bins, $\sigma_\tau = 0.006$)** | **New (official bandpowers)** | **$+10.06$** | **$+3.16^\dagger$** | **$+4.72$** | **$+6.29$** | **$+4.90$** |
| `+CMBL` ($\sigma_\tau = 0.010$) | Old (`#11823` $L=100$ proxy) | $+9.29$ | $+2.27$ | $+3.96$ | $+5.42$ | $+4.12$ |
| **`+ACT+PR4 baseline` (19 bins, $\sigma_\tau = 0.010$)** | **New (official bandpowers)** | **$+9.30$** | **$+2.35$** | **$+4.01$** | **$+5.48$** | **$+4.17$** |
| `+ACT DR6 baseline alone` (10 bins, $\sigma_\tau = 0.006$) | **New** | $+10.39$ | $+3.20$ | $+4.86$ | $+6.47$ | $+5.05$ |
| `+Planck PR4 alone` (9 bins, $\sigma_\tau = 0.006$) | **New** | $+8.86$ | $+2.03$ | $+3.68$ | $+5.10$ | $+3.83$ |
| `+ACT+PR4 extended` (22 bins, $\sigma_\tau = 0.006$) | **New** | $+10.76$ | $+3.71$ | $+5.26$ | $+6.92$ | $+5.46$ |
| `+Lensing + DESI DR1` $f\sigma_{s8}$ ($\sigma_\tau = 0.006$) | Old ($L=100$) $\to$ **New (19 bins)** | $+10.58 \to \mathbf{+10.48}$ | $+3.75 \to \mathbf{+3.70}$ | $+5.22 \to \mathbf{+5.16}$ | $+6.86 \to \mathbf{+6.78}$ | $+5.40 \to \mathbf{+5.34}$ |
| `+Lensing + SDSS DR16` $f\sigma_8$ ($\sigma_\tau = 0.006$) | Old ($L=100$) $\to$ **New (19 bins)** | $+9.24 \to \mathbf{+9.16}$ | $+5.10 \to \mathbf{+5.06}$ | $+5.92 \to \mathbf{+5.87}$ | $+7.47 \to \mathbf{+7.41}$ | $+6.14 \to \mathbf{+6.09}$ |
| `+free` $\Delta m_B$ `+ Lensing` ($\sigma_\tau = 0.006$) | Old ($L=100$) $\to$ **New (19 bins)** | — | — | $+4.89 \to \mathbf{+4.84}$ | — | $+5.12 \to \mathbf{+5.05}$ |
| `True Lemos–Lewis` $\omega_{bc}=0.141436$ (distance only) | **New audit check** | $+5.73$ | $-0.82^\ddagger$ | $+1.03$ | $+1.97$ | $+1.06$ |
| `True Lemos–Lewis` $\omega_{bc}=0.141436$ `+ AP19` ($\sigma_\tau = 0.006$) | **New audit check** | $+8.84$ | $+2.21$ | $+3.78$ | $+5.20$ | $+3.93$ |
| `True Lemos–Lewis` $\omega_{bc}=0.141436$ `+ AP19` ($\sigma_\tau = 0.010$) | **New audit check** | $+7.98$ | $+1.37$ | $+3.02$ | $+4.31$ | $+3.14$ |

*($^*$Pantheon+ distance-only locking $z \le 0.0101$: `+1.45`. $^\dagger$Pantheon+ lensing-inclusive locking $z \le 0.0101$: Old `+5.06` $\to$ New **`+5.00`** [WEC `-4.30`, CPL `-9.29`]. $^\ddagger$True Lemos–Lewis Pantheon+ distance-only locking $z \le 0.0101$: `+0.36`. On `+free dmB + AP19`, DES-Dovekie WEC/CPL are `-0.14 / -4.98` vs. old `-0.15 / -5.04`; DES-SN5YR WEC/CPL are `-1.58 / -6.63` vs. old `-1.59 / -6.71`.)*

The new 19-bin `actplanck_baseline` gaps are `0.06`–`0.12` smaller than the old single-$L=100$ proxy at $\sigma_\tau = 0.006$ because the broader, properly correlated CMB-marginalized uncertainty ($\pm 0.0206$ vs. naive $\pm 0.018$, including the ~18% ACT$\times$Planck cross-covariance and Hartlap debiasing) slightly outweighs the steeper WEC lensing deficit at higher multipoles (up to `-4.58%` at $L=701$). Nested grid refinement ($M = 22 \to 65$) on `actplanck_baseline` ($\sigma_\tau = 0.006$) confirms convergence to $\le 0.0028$ (`-0.00128` No SN, `+0.00000` Pantheon+, `-0.00279` DES-Dovekie).

### Plain statement of residual approximation (narrowing)
While the official ACT DR6 v1.2 and Planck PR4 bandpowers, window matrices, and CMB-marginalized covariances are evaluated directly without single-multipole compression, the theory spectrum $C_L^{\kappa\kappa}$ uses a CAMB-FFP10-ratio-anchored nonlinear Limber + EH99 + Takahashi-2012 Halofit pipeline combined with compressed early-CMB distance priors and CMB-marginalized lensing covariances (fixing $n_s = 0.9649$ and Planck 2018 $A_s e^{-2\tau_0}$, omitting late-ISW $\ell < 30$ and full primary-$C_\ell$ lensing-correction cross-terms) rather than a full CAMB/CLASS Boltzmann MCMC. These modeling approximations and their quantified sensitivities are stated explicitly in `Claim`, `Derivation` Section 5, and `Verification`.

---

## Additional Audit Fixes Made During Revision

1. **DESI DR1 fiducial $f\sigma_{s8}$ typo fixed in `verify.py`:** Previous `verify.py` line 2098 had a transcription typo `0.4720` instead of the published `0.4733` (`2411.12021` App. A) for the LRG1 fiducial $f\sigma_{s8}$ check; fixing it reduced the max fiducial benchmark residual from `0.0012` to `0.0001` (with zero change to data fits, which already used the published data vector).
2. **100% `verify.py` coverage of all numbers in `SOLUTION.md`:** Added SN-only flat-$\Lambda$CDM $\Omega_m$ checks, WEC $H_0$/$u_0$ outputs, and `Flex8` peak/high-$z$ bin outputs directly into `verify.py`, and removed the unbinned Foundation / CfA+CSP sub-catalog and extra redshift-cut numbers from `SOLUTION.md` that had not been printed by the standalone offline `verify.py`.
3. **Bibliographic metadata & DOI audit in `Sources`:** Verified every opened source and corrected DES-Dovekie (`2511.07517`) from unverified volume `"MNRAS 548 (2026)"` to verified `"MNRAS (2026), DOI: 10.1093/mnras/stag632"`, corrected Calabrese et al. (`1702.03272`) title to `*Cosmological Parameters from pre-Planck CMB Measurements: a 2017 Update*`, added Lemos & Lewis (`2302.12911`) for the `PlanckEarlyLCDM` $\omega_{bc}$ vs. $\omega_m$ audit, added verified DOIs across the reference list, and added the newly opened ACT DR6 parameter paper (`2304.05203`), Eisenstein–Hu 1999 (`astro-ph/9710252`), Takahashi et al. 2012 (`1208.2701`), and the official ACT DR6 / Planck PR4 lensing repositories.
4. **DESI DR2 Appendix A Eq. (A.1) $\omega_{bc}$ vs. $\omega_m$ sensitivity, Halofit Newton-polish fix, and lensing-inclusive grid refinement:** Identified via `PlanckEarlyLCDM.margestats` (`2302.12911` Table I) that `0.142079` printed under $\omega_{bc}$ in DESI DR2 Eq. (A.1) is actually `omegamh2` ($\omega_{bc} = 0.141434$, $\omega_{\nu,0} = 0.000645$); retained verbatim Eq. (A.1) as the literature-matched primary benchmark (matching DESI Table VI's $\Delta\chi^2_{\rm CPL} = -8.0$ via `-7.87`) and added explicit sensitivity verification for true $\omega_{bc} = 0.141436$ (both distance-only and 19-bin `AP19` at $\sigma_\tau = 0.006, 0.010$). Fixed a finite-difference precision mismatch in `_halofit_batch` (applying 3 Newton polish steps after bisection as well as warm-starts), added $\Lambda$CDM-start fallback + `cW <= cL` assertion in Section 7b, asserted WEC KKT complementarity (`max|act_psi| = 1.87e-4`) in Section 2, and added nested `M = 22 -> 65` lensing-inclusive WEC grid-refinement verification (`max |diff| = 0.0028`).
