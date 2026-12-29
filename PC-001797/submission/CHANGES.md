# Response to Reviewer Requests on Issue #11674 (`PC-001797`)

This revision addresses all three numbered reviewer requests on [Issue #11674](https://github.com/OpenRSI-Foundation/physics-commons/issues/11674). Every old and new number below is reproduced offline with zero warnings by [`verify.py`](verify.py) (`python3 -W error verify.py`, runtime `26.0s` internal / `26.8s` wall time, exit code 0).

---

## Request 1: Disclose and justify/derive the `1.15` (NVSS, RACS-low1, MALS) and `1.76` (CatWISE2020 S21) covariance multipliers

**What was changed:**
- `SOLUTION.md` (`## Result`, `## Derivation` Sec. 3a, `## Verification` Sec. 3) now **explicitly states** that the earlier `verify.py` multiplied the nominal published Poisson covariances of `NVSS`, `RACS-low1`, and `MALS DR2` by **`1.15`** and `CatWISE2020` S21/W25 by **`1.76`** (now labeled **`M3`**).
- We audited and derived the physical origin and limitations of both factors directly from published sources and an alias-free mode-coupling calculation in `verify.py`:
  1. **`1.15` for radio (`NVSS`, `RACS-low1`, `MALS DR2`):**
     - *Sourced overdispersion (`NVSS`, `RACS-low1`):* Böhme et al. (2025, [arXiv:2509.16732](https://arxiv.org/abs/2509.16732), Table 1 & Table 3) fit multi-component radio source counts with a Negative Binomial distribution ($\sigma_{\rm NB}^2 / \mu_{\rm NB} = (1-p)^{-1}$, $\mu_{\rm Log} = -p/[(1-p)\ln(1-p)]$). Inverting their Table 1 values gives **$\phi_{\rm NB} = 1.1852$** for `NVSS` ($\mu_{\rm Log}=1.09$, $p=0.1563$; Table 3 posterior variance ratios $1.16\text{--}1.27$) and **$\phi_{\rm NB} = 1.2065$** for `RACS-low1` ($\mu_{\rm Log}=1.10$, $p=0.1711$; Table 3 ratios $1.16\text{--}1.24$; combined `RACS+NVSS` error ratio squared $(0.50/0.46)^2 = 1.18$ and tension drop $4.8\sigma \to 4.5\sigma \implies (4.8/4.5)^2 = 1.14$).
     - *Caveat on `MALS DR2`:* Neither Böhme et al. (`2509.16732`) nor Wagenveld et al. (`2408.16619`) measures an NB overdispersion parameter for faint star-forming-galaxy-dominated `MALS DR2`; applying `1.15` to `MALS` was a heuristic uniform radio scaling, so we set `MALS` to **`1.00`** in our derived models (`M1`, `M2`).
  2. **`1.76` for `CatWISE2020` S21/W25:**
     - *Origin in literature:* Matches the Bashir, Chingangbam & Appleby (2026, [arXiv:2511.00822](https://arxiv.org/abs/2511.00822), Table 1) `FLASK` $\ell \ge 2$ clustering mock ratio **S0 ($4.82\sigma$) $\to$ S1 ($3.63\sigma$, excluding $\ell=1$ clustering)**, giving **$(4.82/3.63)^2 = 1.7631 \approx 1.76$**.
     - *Physical decomposition & limitation:* Separating the two underlying effects shows that `1.76` is an **approximate isotropic scalar proxy** rather than a strictly isotropic covariance:
       - Super-Poissonian white pixel overdispersion from von Hausegger et al. (2025, [arXiv:2510.23769](https://arxiv.org/abs/2510.23769), Fig. 4 & Eqs. 287–289, Generalised Poisson $b \approx 0.121$) is isotropic at **$(1-b)^{-2} = 1.2943$** (dipole error ratio squared $(0.0018/0.0016)^2 = 1.266$).
       - Direct alias-free calculation of $\ell = 2\dots 15$ mask-coupled $\Lambda$CDM leakage $\mathbf{C}_{\rm leak}^{(\ell=2\dots 15)}$ on $|b|>30^\circ$ (now implemented in `verify.py`) shows that even multipoles leak zero power while odd multipoles ($\ell=3,5,\dots$) leak **anisotropically** into the Galactic plane $(x,y)$ with eigenvalues of $\mathbf{I}_3 + \mathbf{C}_p^{-1/2}\mathbf{C}_{\rm leak}\mathbf{C}_p^{-1/2}$ equal to $[1.032, 1.408, 1.507]$ (mean $1.316$) under Tiwari et al. (2023) / `2511.00822` $n(z),b(z)$, versus $[1.014, 1.180, 1.224]$ (mean $1.139$) under our steeper fiducial $n(z)$.
- **Resolution:** Rather than relying on undisclosed scalar multipliers, `SOLUTION.md` and `verify.py` now present **four explicit covariance models side by side**: **`M0`** (uninflated nominal published covariances, `factor = 1.0`, **adopted as primary baseline**), **`M1`** (published one-point overdispersion only: `1.1852` NVSS, `1.2065` RACS, `1.2943` CatWISE, `1.00` MALS), **`M2`** (`M1` + direct anisotropic $\ell=2\dots 15$ mask leakage including `NVSS`–`RACS` $\ell\ge 2$ cross-covariance, plus `M2s` steeper-$n(z)$ check), and **`M3`** (previous `1.15`/`1.76` scalar proxy).

---

## Request 2: Report headline results with factors set to `1` and qualify conclusions accordingly

**What was changed:**
- Uninflated nominal published covariances (**`M0`, `factor = 1.0`**) are now reported as the **primary baseline** throughout `SOLUTION.md` (`## Result`, `## Verification`, `## Comparison with known results`) and `verify.py`, reproducing **every reviewer-quoted number verbatim** (both at the previous `CF4 ZP = 150 km/s` and at our adopted primary `CF4 ZP = 61.6 km/s`):

| Statistic | Previous (`M3`: `1.15`/`1.76`, `ZP=150`) | Reviewer rerun (`M0`: `1.0`/`1.0`, `ZP=150`) | **New Primary (`M0`: `1.0`/`1.0`, `ZP=61.6`)** | Published Overdisp (`M1`, `ZP=61.6`) | Overdisp + $\ell\ge 2$ Leak (`M2`, `ZP=61.6`) |
|---|---:|---:|---:|---:|---:|
| `JOINT H1` $\chi^2/42$ ($p$, $N_\sigma$) | $65.67/42$ ($0.0112, 2.54\sigma$) | **$82.24/42$ ($0.00020, 3.71\sigma$)** | **$86.27/42$ ($0.00007, 3.98\sigma$)** | $74.99/42$ ($0.00131, 3.21\sigma$) | $66.86/42$ ($0.00867, 2.62\sigma$) |
| `JOINT + NVSS_only` $H_1$ $\chi^2/39$ ($p$) | $45.13/39$ ($0.2310$) | **$58.67/39$ ($0.0223$)** | **$62.11/39$ ($0.0107$)** | $54.80/39$ ($0.0479$) | $48.78/39$ ($0.1355$) |
| `JOINT` $H_{3a}$ common count residual $\ln B$ | $-0.32$ | **$+4.30$** | **$+4.40$** | $+1.84$ | $-0.17$ |
| `B_std` internal $H_{3a}$ $\chi^2_{\rm res}/9$ ($N_\sigma$) | $28.65/9$ ($3.37\sigma$) | **$34.30/9$ ($3.95\sigma$)** | **$34.30/9$ ($3.95\sigma$)** | $29.20/9$ ($3.43\sigma$) | $25.84/9$ ($3.07\sigma$) |
| `JOINT` $H_{2b}$ $\ln B_{21}$ ($\sigma_{\rm prior}=500$) | $-2.34$ | **$+0.38$** | **$+0.58$** | $-0.98$ | $-2.04$ |
| `JOINT` $H_{2b}$ $\Delta\chi^2(v_{\rm obs}=2v_{\rm CMB})$ | $+41.3$ | **$+38.7$** | **$+38.9$** | $+40.8$ | $+42.4$ |
| `JOINT` $H_{2a}$ $\Delta\chi^2(v_{\rm obs}=2v_{\rm CMB})$ | $+564.8$ | **$+565.8$** | **$+564.8$** | $+564.9$ | $+566.0$ |
| Cross-tier $Q_{\rm DM}$ (`A1_ZP` vs `B_std`, $H_{2b}$) | $13.73$ ($2.94\sigma$) | $19.11$ ($3.65\sigma$) | **$19.18$ ($3.66\sigma$)** | $16.51$ ($3.32\sigma$) | $13.89$ ($2.96\sigma$) |
| `NVSS`–`RACS` diff ($\rho_{\rm sh}=0.80$) $\chi^2_3$ ($N_\sigma$) | $16.55$ ($3.33\sigma$) | **$19.04$ ($3.64\sigma$)** | **$19.04$ ($3.64\sigma$)** | $15.98$ ($3.25\sigma$) | $14.35$ ($3.03\sigma$) |
| `JOINT + B_GP_NVSS` $H_1$ $\chi^2/42$ ($p$) | $44.29/42$ ($0.3752$) | **$44.98/42$ ($0.3480$)** | **$48.45/42$ ($0.2289$)** | $47.78/42$ ($0.2495$) | $47.59/42$ ($0.2557$) |
| `JOINT + B_GP` $H_{3a}$ $\ln B$ | $-2.11$ | **$-1.89$** | **$-1.48$** | $-1.82$ | $-1.87$ |

- **Explicitly qualified conclusions in `SOLUTION.md`:**
  - *What shifts with covariance inflation:* Under uninflated nominal covariances (`M0`), linear-ecliptic `CatWISE2020` + radio counts reject $H_1$ at $3.71\text{--}3.98\sigma$, `NVSS`-only remains in moderate tension ($p=0.011\text{--}0.022$), a common count residual $H_{3a}$ is favored by Bayes factor ($\ln B = +4.30\text{ to }+4.40$, though still failing internal goodness-of-fit across `NVSS+RACS+CatW+MALS` at $3.95\sigma$), and the joint $H_{2b}$ Bayes factor shifts to inconclusive ($\ln B = +0.38\text{ to }+0.58$). Those four conclusions depend directly on whether super-Poissonian overdispersion (`M1`) and $\ell\ge 2$ mask-coupled leakage (`M2`) are included.
  - *What remains robust across ALL models (`M0`–`M3`):* The unified 4-class $\mathbf{C}_{\rm LSS}$ correlations and Wiener predictions, the `Pantheon+SH0ES` $V_{ij}$ resolution ($5.83\sigma \to 1.47\sigma$), the strong refutation of $v_{\rm obs}=2v_{\rm CMB}$ ($\Delta\chi^2 \ge +562.5$ under $H_{2a}$; $\ge +38.7$ under $H_{2b}$), the cross-tier parameter tension $Q_{\rm DM}$ between kinematic and count probes (which actually **strengthens** from $2.94\sigma$ to $3.66\sigma$ under uninflated `M0`), the $>3\sigma$ `NVSS`–`RACS-low1` shared-sky discordance ($3.03\text{--}3.64\sigma$), and the consistency of GP quasar selection (`B_GP_NVSS`: $p=0.229\text{--}0.382$, $H_{3a}$ $\ln B = -1.48\text{ to }-2.20$).

---

## Request 3: Resolve the `150 km/s` vs. `61.6 km/s` CF4 celestial-pole zero-point error discrepancy

**What was changed:**
- `SOLUTION.md` (`## Result`, `## Derivation` Sec. 3b, `## Verification` Sec. 3) now explicitly discloses that the earlier `A1_ZP` headline fits added **`150.0 km/s`** along the celestial pole $\hat{\mathbf{z}}_{\rm eq}$ (not the propagated **`61.6 km/s`** quoted in the earlier write-up).
- We derive the zero-point propagation explicitly from Tully et al. (2023, [arXiv:2209.11238](https://arxiv.org/abs/2209.11238), Fig. 9), where $\Delta\mu_{\rm 6dfgs} = -0.083 \pm 0.048\;\mathrm{mag}$ relative to `SDSS`:
  - A 100%-FP hemispherical split of $\sigma_{\Delta\mu}=0.048\;\mathrm{mag}$ yields $124.34\;\mathrm{km\,s^{-1}}$ on Watkins et al.'s ideal $r^{-2}$-weighted $R=150\,h^{-1}\mathrm{Mpc}$ sphere ($\langle r\rangle=75\,h^{-1}\mathrm{Mpc}$) and $186.51\;\mathrm{km\,s^{-1}}$ on a uniform-volume sphere ($\langle r\rangle=112.5\,h^{-1}\mathrm{Mpc}$), bracketing the previous `150.0 km/s` upper envelope.
  - Accounting for CF4's all-sky `TFR` and `SNe Ia` sharing weight with `6dFGSv` in the southern hemisphere ($\sim 50\%$ `6dFGSv` weight share) yields $0.5 \times 124.34 = 62.17\;\mathrm{km\,s^{-1}}$, matching the MV-propagated **`61.6 km/s`** to $<1\%$ ($\Delta\chi^2 = 0.05$).
- **Adopted resolution:** We **adopt the propagated `61.6 km/s` value as our primary `A1_ZP` baseline** throughout `SOLUTION.md` and `verify.py`, and report `0 km/s` (nominal Watkins et al. 2023) and `150.0 km/s` (conservative upper envelope) side by side in the Master Matrix and robustness suite:
  - `Tier A1_ZP` ($H_1$, 30 dof): changes from $21.59/30$ ($p=0.868$, `ZP=150`) to **$24.88/30$ ($p=0.731$, `ZP=61.6`)** (vs. $29.08/30$, $p=0.514$ at `ZP=0`).
  - `JOINT A1_ZP + B_std` ($H_1$, 42 dof):
    - Under `M3` (`1.15`/`1.76`): changes from $65.67/42$ (`ZP=150`) to **`69.62/42` (`ZP=61.6`)** (reproducing the reviewer's reported value) and $74.81/42$ (`ZP=0`).
    - Under primary uninflated `M0` (`1.0`/`1.0`): changes from $82.24/42$ (`ZP=150`) to **`86.27/42` (`ZP=61.6`)** and $91.59/42$ (`ZP=0`).
    - Under derived physical `M2`: changes from $62.98/42$ (`ZP=150`) to **`66.86/42` (`ZP=61.6`)** and $71.96/42$ (`ZP=0`).
  - All `H2a`/`H2b` bounds and $v_{\rm obs}=2v_{\rm CMB}$ rejections remain tightly consistent across $\sigma_{\rm ZP}\in\{0, 61.6, 150\}\;\mathrm{km\,s^{-1}}$ ($\Delta\chi^2(2v_{\rm CMB})$ changes by $<0.6$ in `H2b` and $<2.5$ in `H2a`).
