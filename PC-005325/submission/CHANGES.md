# Revision Summary for PC-005325 (Issue `#14981`)

This document details verbatim how each of the three numbered reviewer requests on issue `#14981` (plus independent peer-review audit upgrades) was addressed in the revised `SOLUTION.md` and `verify.py`, together with old-versus-new numerical comparisons.

---

## Reviewer Request 1
> *"Please give a source or derivation for every entry of the response matrix `H` and for the `S2a/S2b` priors in Section 3 of `SOLUTION.md` (for example `-55`, `+80`, `-42`, `+25`, `+22` and the `-0.10`, `+0.15`, `-0.02` entries have none), or label them as assumptions and show how the quoted EAS uncertainties change when they are varied."*

### How Addressed
1. **Grid-converged coupled 1D longitudinal cascade solver (`verify.py` Suite 5):** Implemented `solve_cascade_1d` solving the coupled nucleon–pion–EM–muon 1D cascade equations (`arXiv:2105.06148` Eq. 1) on a converged 221-bin logarithmic energy grid ($\Delta\log_{10} E = 0.050$, $E \in [1, 10^{11}]\text{ GeV}$, $\Delta X = 1.0\text{ g/cm}^2$, verified against a $2\times$ finer grid $(\Delta X=0.5, \Delta\log_{10} E=0.025)$ to $\le 1.62\%$ in $\mathbf{H}$ and $\le 0.20\%$ in `S2a`/`S2b`) with our self-consistent Glauber–Gribov cross sections, energy-conserving forward-hemisphere splitting kernels (verified to $10^{-12}$ and matching `arXiv:2607.22323` Table I: $\alpha_{\rm had} = 0.799$, $\zeta_{\rm had} = 1.93$, $\zeta_{\rm EM} = 0.70$), Greisen EM convolution, and exact isothermal analytic muon survival. Benchmarked directly against `1010.4310` ($+99.3$ vs $+97\text{ g/cm}^2$), `1601.06567` ($\langle X_{\max}\rangle = 798.0$ vs $790$, $\langle X_{\max}^\mu\rangle = 565.0$ vs $568$, ratio $4.23$ vs $4.6$), `2504.08610` Eq. (7) ($-27.7\text{ g/cm}^2$), and `2601.12422` Figs. 10–11 ($-29.7$ vs $-27\text{ g/cm}^2$, $-0.043$ vs $-0.042$ in $\ln N_\mu$, and zenith sign reversal of $\partial\ln N_\mu/\partial\ln\kappa_{\rm el}$ from $-0.154$ at $0^\circ$ to $+0.037$ at $60^\circ$).
2. **Complete provenance audit of all 18 entries of $\mathbf{H}$ (`SOLUTION.md` Sec. 3.B):** Every single entry of $\mathbf{H}$ is now explicitly tagged as either `CASCADE-DERIVED` (columns 1, 3, 4, 6 from Suite 5 at Auger's reference $A=5$, $5\text{ EeV}$, $55^\circ$, $X_{\rm obs} = 1525\text{ g/cm}^2$, log-ramp $E > 1\text{ TeV}$ normalized at $10^9\text{ GeV}$) or `PUBLISHED` (column 2 from `2401.10740`/`2508.07105`/`1407.5919`; column 5 from `1601.06567` pp. 3 & 5 Fig. 1 and `2404.02085` Fig. 17). Four factual errors in the old unsourced entries were identified and corrected:
   - $c_{X,\alpha}$: changed from unsourced wrong-sign `+80` to cascade-derived **`-36.9`** (orthogonal in $(c_{\rm sec}, \kappa_{\rm el})$, agreeing with `1010.4310` Fig. 7, `2105.06148` Fig. 10–11, and `2504.08610` Eq. 16; strict fixed-$\alpha_{\rm had}$ orthogonal col 4 cross-check gives $\pm 19.8\%$ / $\pm 33.4\%$).
   - $c_{X^\mu,\rm el}$: changed from unsourced `+22` to cascade-derived **`+84.4`** (confirming `2409.05501` pp. 10–11 & Fig. 17 that elasticity shifts $X_{\max}^\mu$ more than $X_{\max}$).
   - $c_{X^\mu,\pi\text{-spec}}$: changed from `+50` (which conflated the model-vs-data gap) to the exact published `1601.06567` p. 5 EPOS-LHC minus QGSJET-II-04 $\pi$-air $B\bar{B}$ ($+14$) + meson hardness ($+12$) sum **`+26.0`** (with $c_{X,\pi\text{-spec}} = \mathbf{+6.0}$ from `1601.06567` p. 3 and $c_{\mu,\pi\text{-spec}} = \mathbf{+0.100}$ from `2404.02085` Fig. 17).
   - Inclined-zenith $\ln R_\mu$ and $\sigma_{p\text{--air}}$ entries: replaced unsourced `(-0.05, -0.10, +0.15, -0.02)` and `(-55, -42)` with cascade-derived **`(-0.161, +0.070, +0.100, -0.111)`** and **`(-70.0, -101.6)`**.
3. **Complete provenance audit of all `S1a/S1b/S2a/S2b` priors and $r(X_{\max}, X_{\max}^\mu)$:**
   - Replaced unsourced $\sigma(\delta_p) = 0.05$ with the published experimental $p$–air uncertainty **`0.075`** (`1208.1520` $\pm 7.7\%$, `2604.05512` $\pm 7.4\%$).
   - Labeled $\sigma_{\ln A} = 1.16 = \ln 56/\sqrt{12}$ as an exact analytical uniform-prior std, and explicitly labeled $\sigma_{\ln A} = 0.35$, $\sigma_{\alpha|\rm el} = 0.05/0.06$, $\sigma_{\rm el} = 0.25/0.45$, $\sigma_{\pi\text{-spec}} = 0.50/1.25$ (rescaled consistently with the corrected $+26.0\text{ g/cm}^2$ unit), and $r(X_{\max}, X_{\max}^\mu) = 0.50$ as **modeling assumptions** anchored to cited scales (`2401.10740`, `2105.06148` Fig. 11, `2607.22323` Table I, `2409.05501`, `2404.02085`).
4. **Comprehensive sensitivity analysis (`SOLUTION.md` Sec. 3.C & `verify.py` Suite 6):** Varied primary mass ($A=5$ vs $A=1$), strict fixed-$\alpha_{\rm had}$ orthogonalization, all 6 $\delta\ln\sigma_{\pi\text{--air}}(E)$ energy profiles, all individual $\mathbf{H}$ entries (including zeroing all 4 small $\ln R_\mu$ entries, swapping $c_{X,\alpha}$ to `0` or `+80`, sweeping $c_{X^\mu,\rm el}$ from `+22` to `+126.7`, testing old $c_{X^\mu,\pi\text{-spec}}=+50$ and $c_{X,\sigma_p}, c_{X^\mu,\sigma_p}$), $r \in [0, 0.75]$, global ($0.5\times\text{--}2.0\times$) and single-prior scalings, and a 10,000-draw Monte Carlo ($\mathbf{H}\pm 30\%$, priors $\times[0.67, 1.5]$, $r \in [0, 0.75]$).

### Old vs New Numbers (Request 1)
| Quantity | Old (`#14981`) | Revised |
|---|---:|---:|
| $\mathbf{H}$ row 1 ($\Delta\langle X_{\max}\rangle$) | `[-48.0, -24.8, +80.0, +48.0, +5.0, -55.0]` | `[-47.9, -24.8, -36.9, +39.4, +6.0, -70.0]` |
| $\mathbf{H}$ row 2 ($\ln R_\mu$) | `[-0.05, +0.085, +3.8, -0.10, +0.15, -0.02]` | `[-0.161, +0.085, +3.376, +0.070, +0.100, -0.111]` |
| $\mathbf{H}$ row 3 ($\Delta\langle X_{\max}^\mu\rangle$) | `[-130.0, -18.6, +25.0, +22.0, +50.0, -42.0]` | `[-150.6, -18.6, +49.1, +84.4, +26.0, -101.6]` |
| Priors `S2a` $[\ln A, \alpha, \kappa_{\rm el}, \pi\text{-spec}, \delta_p]$ | `[0.35, 0.05, 0.25, 0.50, 0.05]` | `[0.35, 0.05, 0.25, 0.50, 0.075]` |
| Priors `S2b` $[\ln A, \alpha, \kappa_{\rm el}, \pi\text{-spec}, \delta_p]$ | `[1.16, 0.06, 0.45, 0.80, 0.05]` | `[1.16, 0.06, 0.45, 1.25, 0.075]` |
| 3-obs UHE EAS bound `S0 / S1a / S1b` ($10^9\text{ GeV}$) | `13.6% / 14.3% / 15.3%` | `11.6% / 12.7% / 13.0%` |
| 3-obs UHE EAS bound `S2a / S2b` ($10^9\text{ GeV}$) | `23.9% / 37.5%` | `20.4% / 33.3%` (at $10^{10}\text{ GeV}$: `23.8% / 38.9%`) |
| 10,000-draw MC 5–95% range (`S2a` / `S2b`) | *(not computed)* | `[14.6%, 32.9%]` (med `21.8%`) / `[21.6%, 60.3%]` (med `36.5%`) |
| Combined $10^9\text{ GeV}$ width (`S2a` / `S2b`) | `±10.0% / ±10.6%` (`9.2% / 4.0%` tight.) | `±10.1% / ±10.9%` (`13.0% / 5.5%` tight.) |
| Combined $10^{10}\text{ GeV}$ width (`S2a` / `S2b`) | `±10.5% / ±11.1%` (`10.1% / 4.5%` tight.) | `±10.9% / ±11.7%` (`11.1% / 4.6%` tight.) |
| Auger 3-obs shifts (`QGSJET-II.04` / `EPOS LHC`, `S2a`) | `-4.3% / +29.7% (±23.3%)` | `+23.4% / +47.4% (±20.0%)` |
| Auger 2-obs shifts (`EPOS LHC-R / QGS-III / SIB 2.3e`) | `+1.7% / -32.2% / -49.9% (±38.4%)` | `-2.0% / -43.4% / -56.8% (±35.1%)` |

---

## Reviewer Request 2
> *"Please correct the support for `c_{X,sigma_pi} = -48 g/cm2` in Section 3: the half in `arXiv:1010.4310` refers to the share of air-shower development in the `Xmax` shift for protons, not to secondary pions, and the roughly 5% cross-section difference used with `arXiv:1601.06567` needs a stated origin."*

### How Addressed
1. **Corrected `arXiv:1010.4310` interpretation (`SOLUTION.md` Sec. 3.A, `verify.py` Suite 5 Benchmark 5.1):** Explicitly states that the roughly $50/50$ split on p. 9 of `1010.4310` ($+97\text{ g/cm}^2 \approx +50\text{ g/cm}^2$ from $\Delta X_1$ plus $+47\text{ g/cm}^2$ from $\Delta(\Delta X)$ at $f_{19} = 0.5$ above $1\text{ PeV}$ for $10^{19.5}\text{ eV}$ protons) refers to first-interaction depth versus post-$X_1$ development when *all* hadronic cross sections are scaled—not to secondary pions alone. Using our benchmarked 1D cascade solver, we reproduce $+99.3\text{ g/cm}^2$ ($\Delta X_1 = +56.1$, $\Delta(\Delta X) = +43.2\text{ g/cm}^2$) and explicitly decompose $\Delta(\Delta X)$ into secondary nucleons ($+16.1\text{ g/cm}^2$, $37\%$ of $\Delta(\Delta X)$) and secondary pions ($+26.0\text{ g/cm}^2$, $60\%$ of $\Delta(\Delta X)$, or $26\%$ of total $\Delta X_{\max}$).
2. **Withdrew unsourced "~5%" for `arXiv:1601.06567` (`SOLUTION.md` Sec. 3.A, `verify.py` Suite 5 Benchmark 5.2):** Explicitly notes that `1601.06567` (pp. 3 & 5, Fig. 1) never states a percentage $\sigma_{\pi\text{--air}}$ difference between QGSJET(01) and QGSJET-II-04, removing the unsourced "~5%" claim completely. Uses `1601.06567` solely for the model-independent ratio it establishes ($\Delta X_{\max}^\mu / \Delta X_{\max}\big|_{\sigma_\pi} \approx 14/3 \approx 4.6$), which our 1D cascade reproduces as $4.23$ under uniform $\sigma_{\pi\text{--air}}$ rescaling.
3. **Direct derivation & energy-profile dependence of $c_{X,\sigma_\pi}$ (`SOLUTION.md` Sec. 3.A):** Derives $c_{X,\sigma_\pi} = \mathbf{-47.9\text{ g/cm}^2}$ (and $c_{\mu,\sigma_\pi} = -0.161$, $c_{X^\mu,\sigma_\pi} = -150.6\text{ g/cm}^2$) directly from `solve_cascade_1d` for the physically anchored $E > 1\text{ TeV}$ log-ramp normalized at $10^9\text{ GeV}$ ($A=5$, $5\text{ EeV}$, $55^\circ$), cross-checked against Cazon et al. `2504.08610` Eq. (7)'s exact 2nd-generation floor ($-27.7\text{ g/cm}^2$), and tabulates all six energy-dependence profiles spanning $-16.2\text{ g/cm}^2$ (Ulrich $E > 1\text{ PeV}$ ramp) to $-91.1\text{ g/cm}^2$ (uniform rescaling across all $E \ge 1\text{ GeV}$).

---

## Reviewer Request 3
> *"Please revise Section 1 and 'Which open part' so that only data actually entering a fit are called calibration data (LHCf, ATLAS p-O and the Auger p-air value are only compared in `verify.py`), and either justify the band as a 1 sigma interval or describe it as an envelope of assumed variations."*

### How Addressed
1. **Strict separation of calibration data vs independent validation benchmarks (`SOLUTION.md` Result Sec. 1, `Which open part`, Derivation Secs. 1–2; `verify.py` Suites 2–3):**
   - **Removed Auger $57\text{ TeV}$** from the elementary $pp$ COMPETE $B$ fit (verified exclusion shift $-0.000011\text{ mb}$) and replaced the 4 approximate $pp$ targets in `fit_eik_pp` with a **full simultaneous 7-parameter pure-accelerator + fixed-target fit** directly to the 7 Tevatron/LHC $pp/\bar{p}p$ $\sigma_{\rm tot}$ points, COMPETE low-energy $pp$ and $\pi^\pm p$ anchors, SELEX $610\text{ GeV}/c$, $B_{\rm el}^{pp}(13\text{ TeV})$, SELEX Eq. (31) forward $B_{\rm el}^{\pi p}(158\text{ GeV}/c, q^2=0.02)=10.630\pm 0.30\text{ GeV}^{-2}$, and the 8 NA61/SHINE + SELEX $\pi^\pm A$ points ($\chi^2 = 33.14/17\text{ dof}$, Birge $1.40$).
   - **Only fitted datasets are called calibration data:** pure accelerator $pp/\bar{p}p$, COMPETE/SELEX $\pi^\pm p$, and the 8 fixed-target NA61/SHINE + SELEX $\pi^\pm A$ points (joint $\lambda_\pi = 0.7713\pm 0.0312$, $\chi^2_{\rm nuc} = 7.75/8\text{ pts}$).
   - **LHCf leading-neutron $\pi^+ p$ (`1705.03685`, `1612.03418`), ATLAS 2026 $p$–O / $p$–air (`2604.05512`), and Auger 2012 $p$–air (`1208.1520`)** are explicitly labeled everywhere as **independent validation benchmarks (compared only, NOT fitted)**.
2. **Exact separation of $7\times 7$ fit-covariance uncertainty vs model/assumption variation envelope (`SOLUTION.md` Result Sec. 1, Derivation Sec. 2, Comparison Sec. 2; `verify.py` Suite 4):**
   - Propagated the full non-diagonal $7\times 7$ joint Gauss–Newton covariance matrix $\mathbf{C}_{7\times 7}^{\rm fit}$ through `gg2_air`, reporting the conditional fit-covariance uncertainty $\delta_{\rm fit} = 1.1\text{--}4.0\text{ mb}$ ($\pm 0.5\text{--}0.8\%$, or $\pm 0.7\text{--}1.1\%$ Birge-scaled) alongside the headline band.
   - Described the five-component headline band **everywhere** as a **quadrature-combined model/assumption variation envelope** (citing COMPETE `hep-ph/0206172` footnote [c]), never calling it a "$1\sigma$ interval". Also reported the without-ATLAS-ramp envelope ($\pm 10.9\%$ at $10^9\text{ GeV}$, $\pm 11.6\%$ at $10^{10}\text{ GeV}$) and worst-case linear sum ($\pm 10.3\text{--}23.9\%$).
   - Replaced "$\sigma$" pulls in the 5-generator comparison table with **envelope half-width units $\Delta/\Delta_{\rm env}$ (`e`)**, and explicitly described combining the envelope half-width with the Gaussian EAS Fisher matrix as a **proxy / pseudo-Gaussian combination**.

### Old vs New Numbers (Request 3)
| Quantity | Old (`#14981`) | Revised (Joint 7-Param Pure-Acc + Fixed-Target) |
|---|---:|---:|
| COMPETE $B$ (all $pp$) | $0.2946 \pm 0.0034\text{ mb}$ (incl. Auger) | $0.29456 \pm 0.00338\text{ mb}$ (7 pure acc pts) |
| `Eik_AQM` $(g_{pp},\,\Delta,\,B_{0,pp},\,g_{\pi p}/g_{pp})$ | $(22.99,\,0.1033,\,6.56,\,0.609)$ | $(22.81,\,0.1009,\,7.86,\,0.612)$ |
| Fixed-target $\lambda_\pi$ fit ($\chi^2_{\rm nuc}$) | $0.70 \pm 0.02$ ($6.47$, grid step $0.02$) | $0.7713 \pm 0.0312$ ($7.75/8\text{ pts}$, joint 7-param) |
| ATLAS 2026 $p$–O / $p$–air / Auger $p$–air benchmark | $477.9 / 443.9 / 498.0\text{ mb}$ | $486.6 / 452.2 / 510.1\text{ mb}$ |
| $\sigma_{\pi\text{--air}}^{\rm prod}$ at $10^3\text{ GeV}$ | $214.0\;[202.7, 225.5]\text{ mb}$ ($\pm 5.3\%$) | $219.4 \pm 1.1_{\rm fit}$, env $[207.3, 232.6]\text{ mb}$ ($\pm 5.8\%$) |
| $\sigma_{\pi\text{--air}}^{\rm prod}$ at $10^6\text{ GeV}$ | $307.0\;[285.0, 336.6]\text{ mb}$ ($\pm 8.4\%$) | $312.8 \pm 2.2_{\rm fit}$, env $[289.2, 343.7]\text{ mb}$ ($\pm 8.7\%$) |
| $\sigma_{\pi\text{--air}}^{\rm prod}$ at $10^9\text{ GeV}$ | $414.7\;[375.9, 467.2]\text{ mb}$ ($\pm 11.0\%$) | $422.6 \pm 3.3_{\rm fit}$, env $[381.9, 479.7]\text{ mb}$ ($\pm 11.6\%$) |
| $\sigma_{\pi\text{--air}}^{\rm prod}$ at $10^{10}\text{ GeV}$ | $451.8\;[404.0, 509.1]\text{ mb}$ ($\pm 11.6\%$) | $461.3 \pm 3.7_{\rm fit}$, env $[411.2, 524.3]\text{ mb}$ ($\pm 12.3\%$) |
| $\sigma_{\pi\text{--air}}^{\rm prod}$ at $10^{11}\text{ GeV}$ | $489.2\;[430.7, 549.0]\text{ mb}$ ($\pm 12.1\%$) | $500.5 \pm 4.0_{\rm fit}$, env $[439.2, 567.8]\text{ mb}$ ($\pm 12.8\%$) |
| Cubic fit $\sigma_{\rm prod}^{\rm cent}(L)$ | $216.04 + 24.01 L + 2.414 L^2 - 0.1451 L^3$ | $221.15 + 24.65 L + 2.209 L^2 - 0.1169 L^3$ |

---

## Additional Verification, Numerical-Accuracy & Citation Upgrades
- **Fixed eikonal quadrature log-singularity (`verify.py` Suite 1):** Replaced the uniform grid with a 64-point Gauss–Legendre rule under $u = t^4$, matching `scipy.integrate.quad` to `1.88e-16` in $\sigma_{\rm tot}$ and `1.33e-13` in $B_{\rm el}$, and verifying exact $A=1$ unitarity (`60.000000 mb`, `15.000000 GeV^-2`, $|\sigma_{\rm qe}| \le 9.57\times 10^{-14}\text{ mb}$).
- **SELEX Eq. (31) forward slope & joint 7-parameter covariance:** Updated $B_{\rm el}^{\pi p}(158\text{ GeV}/c, q^2=0.02\text{ GeV}^2) = 10.630\pm 0.30\text{ GeV}^{-2}$ from SELEX Eq. (31) and propagated the full non-diagonal $7\times 7$ joint Gauss–Newton covariance matrix (capturing elementary–nuclear correlations).
- **Verified cascade grid convergence (`verify.py` Suite 5):** Refined production grid to `(DX=1.0, DU=0.050)` and verified against `(0.5, 0.025)` to $\le 1.62\%$ in $\mathbf{H}$ and $\le 0.20\%$ in `S2a`/`S2b`.
- **Corrected figure reference & cleaned citations:** `arXiv:2607.22323` $\sigma_{\pi\text{--air}}$ generator curves are in **Supplemental Material Fig. 4**; removed uncited orphan `hep-ph/9802384` and all local file-URI links; verified zero warnings under `python3 -W error verify.py` (`43.51 s`, exit code `0`).
