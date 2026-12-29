# Summary of Revisions Addressing Issue #11849 Reviewer Requests (PC-000092)

This document lists each numbered reviewer request from [OpenRSI-Foundation/physics-commons#11849](https://github.com/OpenRSI-Foundation/physics-commons/issues/11849#issuecomment-8171165404) and details the added simulations, corrected statistical analyses, old-versus-new numbers, and narrowed claims in the revised `SOLUTION.md` and `verify.py`.

---

## Request 1: Stellar-flyby orientation & cliff-zone coverage, and `Siraj+2026` transient-planet $a_p = 55\text{--}60\text{ AU}$ runs

> *Reviewer request*: "Please narrow the claim that stellar flybys and the Siraj et al. transient planet are excluded, or add the missing runs: the 336-flyby grid fixes both orientation angles at zero and has no particles between 46.5 and 52 AU, and only one planet orbit with perihelion 50 AU was integrated (semimajor axis 55 AU, 10 Myr), although Siraj et al. (arXiv:2612.08196, Secs. VI.8 and VI.9) find 55 to 60 AU viable, and say the recovery radius depends on aphelion, so the statement that no such orbit can avoid the 78 to 100 AU rebound is not shown."

### 1A. Stellar flybys — Added complete 5D orientation sweep & explicit $47.5\text{--}50.5\text{ AU}$ cliff-zone particles (and narrowed scope phrasing)
- **Exact disk symmetry proofs verified with unsoftened `DOP853`**: For an initially axisymmetric coplanar disk ($z = 0$), $\Omega_\star$ is strictly degenerate by rotational invariance ($|\Delta\sigma_e(\Omega_\star=37.3^\circ)| = 1.59\times 10^{-8}, |\Delta\sigma_i| = 1.01\times 10^{-6\circ}$), and $\omega_\star \mapsto \omega_\star + 180^\circ$ is strictly invariant by $z$-reflection parity ($|\Delta\sigma_e| = 2.76\times 10^{-14}, |\Delta\sigma_i| = 2.84\times 10^{-13\circ}$). Sampling $\omega_\star \in \{0^\circ, 30^\circ, 60^\circ, 90^\circ, 120^\circ, 150^\circ\}$ therefore spans the entire unique 3D orientation space.
- **Expanded sweep (`336` $\to$ `2,394` flybys) + cliff-zone particles (`47.5, 49.0, 50.5 AU`)**: Using a 320-step fused Wisdom–Holman Kepler-drift integrator cross-validated against unsoftened `DOP853` to $\Delta\sigma_e = 3.6\times 10^{-5}, \Delta\sigma_i = 2.7\times 10^{-3\circ}$, we evaluated all **2,394** flybys spanning $M_\star \in \{0.5, 1, 2\}\,M_\odot$, $e_\star \in \{1, 2, 4\}$, 8 inclinations ($0^\circ\text{--}180^\circ$), all 6 unique $\omega_\star$ angles, and 7 scaled perihelia $q_\star$, with explicit cliff-zone rings at $a_0 = 47.5, 49.0, 50.5\text{ AU}$ alongside $42.5, 44.5, 46.5, 52.0, 56.0, 60.0\text{ AU}$ (57 closest flybys unbind $\ge 2/3$ of $44.5\text{ AU}$).
- **Old vs. New results**:
  - **Old**: `0/336` viable at $52\text{--}60\text{ AU}$ ($\omega_\star = 0$ only; no $47.5\text{--}50.5\text{ AU}$ particles; min survival $= 74.1\%$ among 157 cold-preserving flybys).
  - **New**: **`0/2,394`** strict and **`0/2,394`** loose viable across all four truncation definitions: among 1,117 cold-preserving flybys ($\sigma_e(44.5) \le 0.065, \sigma_i(44.5) \le 2.0^\circ$), minimum survival is **$75.9\%$** in $52\text{--}60\text{ AU}$ ($i<10^\circ, q>35\text{ AU}$), **$88.0\%$** in $47.5\text{--}60\text{ AU}$, **$100.0\%$** in $47.5\text{--}50.5\text{ AU}$ ($i<10^\circ, q>35\text{ AU}$), and **$59.3\%$** even under a strict cold cut ($i<5^\circ, e<0.15$) in $47.5\text{--}50.5\text{ AU}$ (cross-checked with unsoftened `DOP853` at $i_\star = 70^\circ, \omega_\star = 30^\circ$: $60.6\%$ cold survival). The analytical quadrupole ratio is even tighter at the cliff ($1.271$ at $48\text{ AU}$, $1.430$ at $50\text{ AU}$).
- **Narrowed scope wording**: Explicitly states exclusion applies to *single-encounter massless-disk flybys across the sampled 5D parameter space* as a standalone cliff origin (does not cover multi-star cascades or coupled gaseous-disk flybys).

### 1B. `Siraj+2026` transient planet — Added full 60-Myr integrations across $a_p = 55\text{--}65\text{ AU}$ + all Pocket 2 Ranks #4–#6, and **explicitly narrowed/withdrew** the broad Pocket 1 exclusion claim
- **Added missing runs**: Replaced the single 10-Myr $a_p = 55\text{ AU}$ run with **four full 60-Myr** symplectic Wisdom–Holman integrations ($3\,M_\oplus, q_p = 50\text{ AU}, i_p = 2^\circ$, $N = 400$ particles each, $|\Delta E_p/E_p| \le 1.1\times 10^{-7}$, $\Delta t = 45$ vs $22.5\text{ yr}$ convergence verified at $20\text{ Myr}$) across **$a_p \in \{55.0, 57.5, 60.0, 65.0\}\text{ AU}$** ($Q_p = 60, 65, 70, 80\text{ AU}$), plus **all three** top-10 Pocket 2 orbits (Ranks #4 `1.5 M_E 30 Myr`, #5 `2.5 M_E 9 Myr`, #6 `2.0 M_E 13 Myr`).
- **New quantitative findings (Pocket 1)**:
  - Cold-belt survival ($e < 0.1, i < 5^\circ$) in $[78, 100)\text{ AU}$ at $t = 60\text{ Myr}$ declines monotonically with planet aphelion as **$r_{\rm rec} \approx 1.3\,Q_p$**:
    - $a_p = 55.0\text{ AU}$ ($Q_p = 60\text{ AU}$): **`100.0%`** (`[78,86)=100%`, `[86,94)=100%`, `[94,110)=100%`), kernel surv $= 26\%$.
    - $a_p = 57.5\text{ AU}$ ($Q_p = 65\text{ AU}$): **`88.4%`** (`[78,86)=58%`, `[86,94)=100%`, `[94,110)=100%`), kernel surv $= 2\%$.
    - $a_p = 60.0\text{ AU}$ ($Q_p = 70\text{ AU}$): **`60.5%`** (`[78,86)=17%`, `[86,94)=61%`, `[94,110)=100%`), kernel surv $= 18\%$.
    - $a_p = 65.0\text{ AU}$ ($Q_p = 80\text{ AU}$, disfavored in `2612.08196` Table 2): **`7.0%`** (`[78,86)=0%`, `[86,94)=0%`, `[94,110)=47%`), kernel surv $= 20\%$.
- **Claim explicitly withdrawn / narrowed**:
  - **Old**: Claimed *"no $q_p = 50\text{ AU}$ orbit can simultaneously avoid the $78\text{--}100\text{ AU}$ rebound and keep $\sigma_i$ cold"* and listed Pocket 1 as *"Excluded as truncation of an extended primordial belt."*
  - **New**: **Withdrawn.** Confirming `Siraj+2026` Sec. VI.9, larger aphelion pushes recovery outward as $r_{\rm rec} \approx 1.3\,Q_p$ (lowering $[78, 100)\text{ AU}$ survival to $60.5\%$ at $a_p = 60\text{ AU}$). Combined with the revised short-arc-bias-free limits in Request 2, under **flat $dN/da$** (Siraj+2026's uniform-$a$ model), **neither $a_p = 55\text{ AU}$ nor $a_p = 57.5\text{--}60\text{ AU}$ is excluded** by current OSSOS + HSC data (awaiting Rubin/LSST multi-year inclinations). Only under a **flat-$\Sigma(R)$** extended primordial disk are $a_p = 55\text{--}57.5\text{ AU}$ excluded ($88\text{--}100\%$ vs $f_{95\%} = 0.459\text{--}0.571$ nominal, $0.620\text{--}0.799$ at $+1\sigma$ SFD). What **survives** against Pocket 1 is: (i) algebraic refutation of the hard $Q \le 50\text{ AU}$ ejection-ceiling explanation ($\sigma_e \le 0.05322 \ll 0.083$, corroborated dynamically since every snapshot with $\sigma_e > 0.0532$ has $43\text{--}100\%$ $Q > 50\text{ AU}$ survivors), (ii) non-uniqueness of the $\sigma_e(a)$ motivation (Request 3), and (iii) $74\text{--}98\%$ erosion of a pre-existing $44\text{ AU}$ kernel over $60\text{ Myr}$.
- **Pocket 2 strengthened**: All three top-10 candidates (Ranks #4, #5, #6; previously only Rank #6 was integrated) fail the outward $\sigma_e(a)$ rise under the observational $i < 4^\circ$ cut ($\sigma_e(46.5) = 0.033, 0.027, 0.043$) and destroy $90\text{--}98\%$ of the $44\text{ AU}$ kernel (survival $2.0\%, 2.0\%, 10.0\%$).

---

## Request 2: Redo $70\text{--}100\text{ AU}$ limits without applying an inclination cut to short-arc HSC orbits

> *Reviewer request*: "Please redo the 70 to 100 AU limits without relying on an inclination cut applied to short-arc orbits: all four HSC objects at 78 to 100 AU have arcs of 29 days or less, and Fraser et al. (arXiv:2407.21142, Appendix C) report that such fits are biased to high inclination; counting these four as possible cold objects, with the reference sample also uncut, raises the flat dN/da 95% limit at 78 to 100 AU from about 0.36 to about 0.89 by our estimate."

### Changes & Old vs. New numbers
- **Removed short-arc inclination cut completely**: Verified directly from `Fraser+2024` Table A1 that all 4 HSC objects in $[78, 100)\text{ AU}$ have arcs $\le 29\text{ d}$ (`2020 MJ53` 4 d, `2020 PD95` 3 d, `2022 LS16` 29 d, `2022 LX15` 28 d) and 5/6 in $[70, 78)\text{ AU}$ have arcs $\le 29\text{ d}$. Following `Fraser+2024` Appendix C, we no longer apply any inclination cut to short-arc HSC orbits.
- **Reproduced the reviewers' ~0.89 estimate and reported all 4 bias-free modes**: Also fixed the OSSOS reference count directly from `OSSOS_characterized.CDS` (`187` $\to$ `189` `cla, i<5` objects in $R \in [42, 47)\text{ AU}$; `289` total uncut; `5` `cla, i<5` in $[50, 55)\text{ AU}$ and `0` in $[55, 100)\text{ AU}$).

| Radial Bin & Baseline (Kav21 nominal SFD) | Old (Issue #11849, biased HSC $i < 5^\circ$ cut) | New: `OSS_cold` only (multi-yr arcs, zero bias) | New: `HSCunc+OSSc` (HSC uncut $N_{\rm ref}=90$ + OSSOS cold) | New: `ConsCold` (HSC cold ref $69$ + ALL short-arc obs kept) | New: `BothUnc` (both surveys uncut) |
|---|---|---|---|---|---|
| $[55, 70)$ AU, flat $dN/da$ | $f_{95\%} = 0.072$ ($k=2$) | **$0.061$** ($E=49.17, k=0, p=8.3\times 10^{-20}$) | $0.118$ ($E=100.67, k=6$) | $0.104$ ($E=88.65, k=4$) | $0.221$ |
| $[70, 100)$ AU, flat $dN/da$ | $f_{95\%} = 0.148$ ($k=0$) | **$0.474$** ($E=6.33, k=0, p=1.9\times 10^{-3}$) | $0.694$ ($E=24.67, k=10$) | $0.777$ ($E=20.39, k=9$) | $0.780$ |
| **$[78, 100)$ AU, flat $dN/da$** | $f_{95\%} = 0.360$ ($k=0$) | $1.760$ ($E=1.71, k=0, p=0.18$) | **$0.886$** ($E=10.39, k=4, p=0.024$) — **matches reviewers' ~0.89** | **$1.101$** ($E=8.37, k=4, p=0.082$) | $0.928$ ($k=5$) |
| $[78, 100)$ AU, flat $dN/da$ ($+1\sigma$ SFD) | $f_{95\%} = 0.503$ ($k=0$) | $9.569$ | **$1.196$** ($p=0.12$) | **$1.541$** ($p=0.29$) | $1.338$ |
| **$[78, 100)$ AU, flat $\Sigma(R)$** | $f_{95\%} = 0.187$ ($k=0$) | $0.934$ ($p=0.040$) | **$0.459$** ($E=20.07, k=4, p=2.4\times 10^{-5}$) | **$0.571$** ($E=16.14, k=4, p=4.5\times 10^{-4}$) | $0.482$ |
| $[78, 100)$ AU, flat $\Sigma(R)$ ($+1\sigma$ SFD) | $f_{95\%} = 0.261$ ($k=0$) | $5.168$ | **$0.620$** ($p=1.1\times 10^{-3}$) | **$0.799$** ($p=1.1\times 10^{-2}$) | $0.694$ |
| $[70, 100)$ AU, flat $\Sigma(R)$ | $f_{95\%} = 0.084$ ($k=0$) | **$0.276$** ($p=2.4\times 10^{-5}$) | **$0.391$** ($p=5.1\times 10^{-9}$) | **$0.439$** ($p=2.7\times 10^{-7}$) | $0.442$ |

- **Narrowed conclusion**: We explicitly withdraw the claim that a flat-$dN/da$ cold rebound at $[78, 100)\text{ AU}$ is ruled out by existing surveys (since `HSCunc+OSSc` gives $f_{95\%} = 0.886$, `ConsCold` gives $1.101$, and $+1\sigma$ SFD gives $1.196\text{--}1.541$). Conversely, a **flat-$\Sigma(R)$** belt at $[78, 100)\text{ AU}$ remains excluded across all combined modes and all four SFD fits ($f_{95\%} = 0.459\text{--}0.571$ nominal, $0.620\text{--}0.799$ at $+1\sigma$ SFD), and the $[55, 70)\text{ AU}$ gap and $[70, 100)\text{ AU}$ cold belt remain strongly constrained by multi-year-arc OSSOS alone ($f_{95\%} = 0.061$ and $0.474$ under flat $dN/da$).

---

## Request 3: Remove circularity and improper dof/$\chi^2_\nu$ comparison in the zero-planet result

> *Reviewer request*: "Please revise the zero-planet result: the hot fraction and hot eccentricity dispersion in each bin are taken from the same data being fitted, and the predicted inclination dispersions are the output of the inclination fit itself, so the quoted 8 degrees of freedom and the comparison with the reduced chi-square of 3.02 from Siraj et al. do not show that this model explains the eccentricity rise better than a planet."

### Changes & Old vs. New numbers
- **Removed ALL circular components**:
  1. Dropped the 5-bin inclination-mixture fit predicting $\sigma_i(a)$ completely; we now fit **only the 5 $\sigma_e(a)$ bins** and explicitly state that our zero-planet model does **not** explain the baseline cold inclination dispersion $\sigma_{i,c} \simeq 1.5^\circ$.
  2. Stopped taking bin-by-bin $f_{\rm hot}(a_k)$ or bin-by-bin $\sigma_{e,\rm hot}(a_k)$ from the fitted sample. Instead, $\sigma_{e,\rm hot}(a) = 0.0907 + 0.0107(a - 44.5)$ (pooled $0.0919$) is calibrated via unbinned Rayleigh MLE exclusively on the **strictly disjoint** high-inclination sample $i_{\rm free} \ge 6^\circ$ ($N = 131$, zero overlap with $i_{\rm free} < 4^\circ$), whose bin counts `[29, 32, 15, 26, 29]` are consistent with radially flat ($\chi^2 = 6.67, 4\text{ dof}$).
  3. Replaced the misleading 8-dof / 10-bin comparison against `Siraj+2026`'s 10-bin $(\sigma_e, \sigma_i)$ ranking statistic $\chi^2_\nu = 3.02$ with an **apples-to-apples 5-bin $\sigma_e(a)$ comparison** against `Siraj+2026` Table 2's 5-bin $\chi^2_e$ ($\chi^2_e/5 = 1.09$ for $a_p = 55\text{ AU}$, $1.20$ for $a_p = 60\text{ AU}$), with honest parameter and degree-of-freedom accounting (`4 dof` for 1-parameter Model A; `3 dof` for 2-parameter Model B; `5 dof` for 0-parameter OSSOS++ $\to$ MPC cross-transfer).
  4. Also deduplicated `OSSOSPP_CLA_42_50` from `514` to **`510` unique** classicals (removing 4 multi-survey `PD` duplicates: `o3e20PD`, `o3e37PD`, `o5c051PD`, `o5d135PD`), updating OSSOS++ $i_{\rm free} < 4^\circ$ counts from $\{49, 117, 97, 42, 17\}$ to $\{49, 115, 96, 41, 17\}$ ($N = 318$).

- **Old vs. New metrics**:
  - **Old (Issue #11849)**: Circular 10-bin $(\sigma_e, \sigma_i)$ fit using bin-by-bin $f_{\rm hot}$ (`6.3% -> 65.8%`) and bin-by-bin $\sigma_{e,\rm hot}$ from the same data, reporting $\chi^2 = 11.85$ ($\chi^2/10 = 1.19$, claimed `8 dof` $\implies \chi^2_\nu = 1.48$) compared against `Siraj+2026`'s 10-bin $\chi^2_\nu = 3.02$.
  - **New (Revised, 5 $\sigma_e$ bins ONLY, zero circularity)**:
    - **Model A (1 free param $q_{\min}$, 0 hot, honest `4 dof`)**: Inner constant-$q$ floor + fixed Kavelaars+2021 Malmquist weighting captures $\sim 84\%$ of the outward rise alone:
      - `Siraj+2026` MPC ($N = 741$): $q_{\min} = 39.82\text{ AU}$, $\chi^2_e = 14.16$ ($\chi^2_e/5 = 2.83$, $\chi^2_e/4 = 3.54$).
      - OSSOS++ ($N = 318$): $q_{\min} = 39.89\text{ AU}$, $\chi^2_e = 4.63$ ($\chi^2_e/5 = 0.93$, $\chi^2_e/4 = 1.16$).
    - **Model B (2 free params $q_{\min}$ and flat $N_{\rm hot,bin}$, disjoint $\sigma_{e,\rm hot}(a)$, honest `3 dof`)**:
      - `Siraj+2026` MPC ($N = 741$): $q_{\min} = 40.17\text{ AU}$, overall $f_{\rm hot} = 7.7\%$ (bins `[9.2, 4.2, 5.2, 14.0, 30.2]%`, within `Siraj+2026`'s $3.5\text{--}18\%$ range), **$\chi^2_e = 1.46$ ($\chi^2_e/5 = 0.29$, $\chi^2_e/3 = 0.49$)** vs `Siraj+2026` Table 2 best planet $\chi^2_e/5 = 1.09$. Constant-$\sigma_{e,\rm hot}$ sensitivity check: $\chi^2_e = 10.61$ ($\chi^2_e/3 = 3.54$).
      - OSSOS++ ($N = 318$): $q_{\min} = 40.23\text{ AU}$, overall $f_{\rm hot} = 7.9\%$ (bins `[10.3, 4.4, 5.3, 12.3, 29.7]%`), **$\chi^2_e = 0.20$ ($\chi^2_e/5 = 0.04$, $\chi^2_e/3 = 0.07$)**; constant-$\sigma_{e,\rm hot}$ sensitivity check: $\chi^2_e = 3.04$ ($\chi^2_e/3 = 1.01$).
      - **Cross-transfer OSSOS++ $\to$ MPC (0 params fitted to MPC, `5 dof`; noting partial catalog overlap)**: **$\chi^2_e = 1.92$ ($\chi^2_e/5 = 0.38$)**.
- **Additional housekeeping fixes**: Verified every reference in `## Sources` directly against downloaded LaTeX sources/PDFs, removed 7 citations that had not been directly opened in this revision, and corrected inaccurate titles/author initials from the prior draft (`Fraser+2023`, `Petit+2023`, `Fraser+2024`, `Campbell+2025`, `Li & Chiang 2025`).
