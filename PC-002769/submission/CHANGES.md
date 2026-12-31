# Revision Changes for PC-002769 (`PC-2769`, Issue #11721)

This revision addresses all three points requested by reviewers on Physics Commons issue #11721 (2026-12-29). Every numerical result below is verified offline by `verify.py` (with `published_masks.npz` co-located in the submission directory).

---

## Request 1

> 1. Please narrow the statement that five single-mechanism classes are "rigorously" closed to the parameter points and templates you actually tested, since apart from specific results such as the exact S_QO invariance under isotropic cutoffs, Theorems 1 to 3 do not by themselves exclude these classes, and state the numerical criterion for "explains" (for example, your MC19 best-fit modulation alone gives joint p(S_1/2, A_LV) = 4.4% on the 1% mask against 0.16% for the null).

### Changes Made
1. **Narrowed all scope claims across `H1 title`, `Result`, `Which open part`, `Derivation`, and `Comparison`:**
   - Removed the previous claim that "Our results rigorously close the five leading single-mechanism ... classes" and "No single-mechanism model among the five leading candidate classes simultaneously explains any two...".
   - Explicitly separated **(a) exact class-wide structural results proved by Theorems 1–3 under their stated hypotheses** (exact $S_{QO}$ invariance and $\mathbb{E}[\vec{d}_{\rm LV}] = \vec{0}$ for any isotropic $P(k)$ modification; strict monotonic growth $\mathbb{E}[\hat{C}_\ell^{\rm mod}] \ge C_\ell$ for unmodified-spectrum dipolar modulation; exact all-$\ell$ vanishing $\mathbb{E}[\vec{d}_{\rm LV}] = \vec{0}$ for parity-even Gaussian models and on-axis $E_1$–$E_6$ observers; exact quadratic $\mathbb{E}[\hat{S}_{1/2}^{\rm obs}]$ identity and $-11.46\%$ convex-QP lower bound for uncorrelated additive foreground power spectra) from **(b) numerical exclusions strictly scoped to the specific parameter points, 11 manifold configurations, and aligned planar $\ell=2, 3$ template family actually tested**.
   - Updated the H1 title to `# Partial Result for PC-002769 (PC-2769): Published-Mask, CMB-Only, and Polarization Tests of Tested Single-Mechanism Explanations for Large-Angle CMB Temperature Anomalies`.
2. **Defined an explicit 4-part numerical criterion (`C1`–`C4`) for "simultaneously explains" (`Result` item 1, `Derivation` Sec. 4, and `verify.py`):**
   - `C1` (genuine two-anomaly enhancement, ruling out single-anomaly piggybacking): $p_M(X) \ge 2\,p_{\rm null}(X)$ and $p_M(Y) \ge 2\,p_{\rm null}(Y)$.
   - `C2` (individual marginal relief): $p_M(X) \ge 5\%$ and $p_M(Y) \ge 5\%$ on the target mask.
   - `C3` (joint relief): $p_M(X \wedge Y) \ge 5\%$ on the $1\%$ mask (with common-mask joint $p$ also reported).
   - `C4` (external observational consistency): Planck matched-circle bound $d_{\rm NC} \ge 0.985\,L_{\rm LSS}$, Planck 2018 VII high-$\ell$ dipolar modulation bound $A_T(\ell=2\text{--}220) = 0.022^{+0.008}_{-0.004}$, and Planck 2018 low-$\ell$ $EE/TE$ bandpower consistency ($\Delta\chi^2_{EE}, \Delta\chi^2_{TE}$ within $2\sigma$).
3. **Explicitly analyzed the borderline `MC19 BF` (and `Sanyal26` / `Const A=0.07`) $1\%$-mask case:**
   - Added a `C1-3(SA)` column in the full-resolution table (`SOLUTION.md` Sec. 4 and `verify.py` Module 4) flagging `MC19 BF`, `Sanyal26`, and `Const A=0.07` as `1-ANOM`.
   - Quantified explicitly why `MC19 BF` raises $1\%$-mask joint $p(S_{1/2}^{1\%} \le 5965 \wedge A_{\rm LV}^{1\%} \ge 0.09)$ by $31\times$ from $0.140\%$ (null) to $4.33\%$ (and `Sanyal26` / `Const A=0.07` reach $4.54\%$ / $6.00\%$): the boost comes $100\%$ from $A_{\rm LV}$ ($2.08\% \to 79.75\text{--}97.46\%$), while $p(S_{1/2}^{1\%})$ actually *decreases* below the null ($6.41\% \to 5.37\text{--}6.12\%$, failing `C1`), riding on the already-mild $1\%$-mask $S_{1/2}$ null value ($6.41\%$). On the common mask (where $S_{1/2}^{\rm com}$ is genuinely anomalous at $0.27\%$), joint $p(S_{1/2}^{\rm com}, A_{\rm LV}^{\rm com}) \le 0.21\%$.
   - Contrasted cleanly with the two-mechanism baseline `IR-cut + MC19 BF`, which satisfies all four criteria `C1`–`C4` simultaneously for $(S_{1/2}^{1\%}, A_{\rm LV}^{1\%})$ ($p(S_{1/2}^{1\%}) = 32.46\%$, $p(A_{\rm LV}^{1\%}) = 78.17\%$, joint $24.71\%$, $A_T(200) = 0.0195$).

---

## Request 2

> 2. The full-resolution limits p(S_1/2) <= 11.04%, p(A_LV) <= 1.92% and joint <= 0.167% are reported for all 11 valid topologies, but verify.py simulates masked skies for only three (E2 generic, E6 on-axis, E6 generic), so please run the others or restrict the statement, and say that these runs use one orientation relative to the mask and add topology only at l <= 15, which limits what they can show about A_LV.

### Changes Made
1. **Simulated ALL 11 valid compact Euclidean topologies at full masked-sky resolution in `verify.py` (Module 4, $N = 2{,}400$/topology):**
   - Previously, `verify.py` kept covariances for only 3 topologies (`E2 generic .55`, `E6 on-ax .707`, `E6 generic .90`) and simulated masked skies for only those 3.
   - Now `verify.py` saves covariances for and simulates **all 11 valid configurations** (`E1 cubic 1.0`, `E1 slab 1.4/1.0`, `E2 on-ax 1.0`, `E2 Wyckoff .505`, `E2 generic .55`, `E3 on-ax 1.0`, `E3 generic .30`, `E4 generic .35`, `E5 generic .30`, `E6 on-ax .707`, `E6 generic .90`) on the exact published masks at $N_{\rm side}=128, \ell_{\max}=256, 60'$ FWHM.
   - **Before vs. After full-resolution topology envelope (1% mask | common mask):**
     - Before (3 of 11 topologies, proxy mask, 1 orientation): $1\%$ mask $p(S_{1/2}) \le 11.04\%$, $p(A_{\rm LV}) \le 1.92\%$, joint $\le 0.167\%$.
     - After (**all 11 of 11 valid topologies**, published masks, Haar-$SO(3)$ orientation-averaged, with `E6` axis-mode multiplicity corrected from COMPACT IIa Eq. 4.62's $2\mathbb{Z}^{\neq 0}$ typo to $2\mathbb{Z}_{>0}$): $1\%$ mask $p(S_{1/2}) \le 12.58\%$ (`E6 on-ax .707`, still below `C1`'s $2\times$ null threshold $12.82\%$), $p(S_{QO}) \le 0.13\%$, $p(A_{\rm LV}) \le 2.08\%$ (`E5 generic .30`), joint $p(S_{1/2}, A_{\rm LV}) \le 0.292\%$ (`E4 generic .35`, vs. $0.140\%$ null); common mask $p(S_{1/2}) \le 0.96\%$ (`E2 Wyckoff .505`), $p(A_{\rm LV}) \le 0.33\%$ (`E5 generic .30`), joint $p(S_{1/2}, A_{\rm LV}) = 0.000\%$ ($<1/2400$).
2. **Eliminated single-orientation limitation via exact $SO(3)$ Wigner-$D$ averaging + explicit orientation-sensitivity table:**
   - Implemented exact real-SH block-diagonal Wigner-$D$ rotation matrices (`build_real_wigner_block_diag`, orthogonality verified to $1.33\times 10^{-15}$, $D_{\rm KL}$ invariance verified to $<10^{-11}$).
   - All 11 full-resolution topology ensembles are averaged over 48 independent Haar-uniform random $SO(3)$ orientations per topology relative to the Galactic mask and ecliptic poles.
   - Added Module 4b (`SOLUTION.md` Sec. 4) explicitly testing fixed canonical ($\beta=0^\circ$) and equatorial ($\beta=90^\circ$) alignments ($N=1{,}200$ each) on `E1 slab 1.4/1.0`, `E2 generic .55`, and `E6 on-ax .707`, quantifying modest common-mask $S_{1/2}$ variation (e.g., `E2 generic`: $0.92\%$ at $\beta=0^\circ$ vs. $0.42\%$ at $\beta=90^\circ$ vs. $0.58\%$ $SO(3)$-averaged) while keeping $A_{\rm LV}^{1\%} \le 1.83\%$ and joint $p \le 0.167\%$.
3. **Explicitly stated and quantified the $\ell \le 15$ topology truncation's limitation on $A_{\rm LV}$, plus added an $\ell \le 24$ diagnostic:**
   - Added exact multipole variance budgets in `verify.py` (Module 2) and `SOLUTION.md` Sec. 3: $\ell \le 15$ carries $100.35\%$ of $\mathbb{E}[S_{1/2}(\ell\le 40)]$ ($0.35\%$ negative off-diagonal cross-term offset) and $97.65\%$ of $\mathbb{E}[\sigma_{16}^2]$, **but only $12.24\%$ of $60'$-FWHM $8^\circ$-disk $\mathbb{E}[\sigma_{8^\circ}^2]$** ($87.76\%$ comes from spliced isotropic $\ell = 16\dots 256$ modes).
   - Explicitly distinguished the 6 parity-even or on-axis valid topologies (where Theorem 2 proves $\mathbb{E}[\vec{d}_{\rm LV}] = \vec{0}$ at *all* multipoles $\ell \ge 2$) from the 5 generic off-axis configurations (where $\ell \le 15$ masked-sky runs directly test only the $\ell \le 15$ slice of $A_{\rm LV}$ and cannot by themselves exclude hypothetical $\ell \in [16, 256]$ contributions).
   - Added Module 3b computing the discrete-mode covariance to $\ell \le 24$ for the two largest-dipole off-axis manifolds (`E5 generic .30`, `E6 generic .90`), showing rapid monotonic decay of adjacent $|\Delta\ell|=1$ odd-parity RMS correlations (`E5`: $0.0205 \to 0.0077 \to 0.0043 \to 0.0027$; `E6`: $0.0315 \to 0.0149 \to 0.0092 \to 0.0067$ across $\ell \in [2,10], [11,15], [16,20], [21,24]$) and tiny $8^\circ$-disk fractional expected dipoles ($\le 6.5\times 10^{-4}$ through $\ell \le 24$), while stating plainly that full $\ell \le 256$ topological covariance remains open.

---

## Request 3

> 3. Please correct the statement that the null p-values match the published ones in all nine checks (sigma_16^2 on the common mask is 0.038% against 0.17%, and your common-mask proxy removes 34.5% of the sky at Nside=16 against the published 45.5%), and either use the published Planck common mask or label the masked-sky results as proxy-mask, CMB-only estimates that do not yet meet the problem's same-mask and foreground-cleaning requirement.

### Changes Made
1. **Replaced all analytical proxy masks with the exact published Planck 2018 PR3 common mask and published $1\%$ ELC mask (packaged offline in `published_masks.npz`, 7.2 KB, SHA-256 verified):**
   - Downloaded official `COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits` from NASA/IPAC IRSA ($22.06\%$ masked at $N_{\rm side}=2048$) and official Herold25/Nofi25 masks (`1percent_mask.fits`, `com_mask_cutoff_0.9_nside_128.fits`, `1percent_mask_cutoff_0.9_nside_16.fits`, `com_mask_cutoff_0.9_nside_16.fits`, `mask_south_ecl_nside_16.fits`).
   - Verified `ELC_1percent_mask.fits` bit-for-bit against `1percent_mask.fits` ($1.00\%$ masked at $N_{\rm side}=128$, $3.61\%$ at $N_{\rm side}=16$), and verified direct harmonic downgrading of the IRSA PR3 $N_{\rm side}=2048$ common mask against Herold25's downgraded masks ($99.79\%$ pixel match at $N_{\rm side}=128$ [$25.71\%$ masked]; **$100.00\%$ pixel-for-pixel match [`3072/3072`]** at $N_{\rm side}=16$ [$35.51\%$ masked, $f_{\rm sky}=64.49\%$]).
2. **Resolved and documented the $35.5\%$ vs. $45.5\%$ $N_{\rm side}=16$ common-mask fraction discrepancy:**
   - Verified directly against official **Planck 2018 VII (`1906.02552`, Table 1)**, which reports $f_{\rm sky} = 64.5\%$ ($35.5\%$ masked) for the PR3 common temperature mask at $N_{\rm side}=16$, $640'$ FWHM, and against Herold25's own `Low_northern_variance_sigma16.ipynb` cell 10 (`commask: 31.8%` northern unmasked sky $= 49.22\% \times 64.49\%$), confirming that Herold25's actual computations used the $35.51\%$-masked PR3 common mask and that "$45.5\%$" in Herold25's paper text appears to be a single-digit typo for $35.5\%$.
3. **Restored the $N_{\rm side}=16$ pixel window function $p_\ell^{(16)}$ and audited all 10 null calibration checks ($N = 10{,}000$) with exact binomial $z$-scores:**
   - The previous submission's $\sigma_{16}^2$ common-mask discrepancy ($0.038\%$ vs. $0.170\%$) was caused jointly by using a proxy mask and omitting the $N_{\rm side}=16$ pixel window function $p_\ell^{(16)}$ when synthesizing $N_{\rm side}=16$ maps.
   - **Before vs. After null calibration (published masks + $p_\ell^{(16)}$, $N = 10{,}000$):**
     - `sig16 cm (<=586.51)`: `0.00038` (previous proxy) $\to$ **`0.00160 ± 0.00041`** vs. published **`0.00170`** (`z = -0.24 sigma`).
     - `sig16 1% (<=693.62)`: `0.00225` (previous proxy) $\to$ **`0.00320 ± 0.00059`** vs. published **`0.00350`** (`z = -0.51 sigma`).
     - `sig16 fs (<=730.40)`: newly added check $\to$ **`0.00570 ± 0.00077`** vs. published **`0.00600`** (`z = -0.39 sigma`).
     - All 10 checks (`S12` full/$1\%$/com, `SQO` full, `R27` $1\%$, `sig16` full/$3.6\%$/com, `ALV` $1\%$/com) now agree with Herold25/Jones23 within $\pm 1.94\sigma$ binomial sampling error (and are tabulated transparently with exact standard errors and $z$-scores in `SOLUTION.md` Sec. 4).
4. **Transparently labeled all masked-sky results as published-mask, CMB-only estimates:**
   - Explicitly stated in the title, `Result`, `Which open part`, `Derivation` Sec. 4 & 6, and `Comparison` that while our simulations now use the exact published masks (meeting the same-mask requirement), they remain **noiseless CMB-only** realizations and do **not** run full multi-frequency component-separation / foreground-cleaning pipelines (Commander/NILC/SEVEM/SMICA or multi-band ELC cleaning + instrumental noise) on simulated skies, leaving full foreground-cleaning pipeline transfer as an explicit scope boundary.

---

## Additional Internal Audit Corrections (`verify.py` & `SOLUTION.md`)

1. **Hantzsche–Wendt (`E6`) axis-mode multiplicity (`verify.py` Module 3 & 4):** Restricted the `E6` axis-mode index set from $2\mathbb{Z}^{\neq 0}$ (COMPACT IIa Eq. 4.62 typo) to $2\mathbb{Z}_{>0}$ because `make_1a` already pairs $+\vec{k}$ and $-\vec{k}$ into one standing wave; refreshed `E6 on-ax .707` ($D_{\rm KL}^{\rm shape,(2,3)}: 0.4626 \to 0.3990$, $p_{\max}^{\rm KL}: 11.79\% \to 10.50\%$, $C_2^T/0: 0.549 \to 0.491$, $C_2^E/0: 0.952 \to 0.674$, $1\%$ $p(S_{1/2}): 9.29\% \to 12.58\%$) and `E6 generic .90` ($C_2^T/0: 1.007 \to 0.934$, $C_2^E/0: 1.069 \to 0.969$) across `SOLUTION.md` and `CHANGES.md`.
2. **Exact block-tridiagonal Wick $\Delta\mathbb{E}[\hat{S}_{1/2}]$ under dipolar modulation (`verify.py` Module 2 & `SOLUTION.md` Sec. 1):** Included the off-diagonal Wick covariances $\mathrm{Cov}(\hat{C}_\ell^{\rm mod}, \hat{C}_{\ell\pm 1}^{\rm mod})$ (`+0.11%–+4.41%` $\to$ exact **`+0.05%–+2.05%`** across the 5 tested laws), restricted Theorem 1's exact power-excess corollary strictly to $\mathbb{E}[\hat{C}_\ell^{\rm mod}] \ge C_\ell$, and asserted the localized counterexample $A_\ell = 0.3\delta_{\ell,5} \implies \Delta\mathbb{E}[\hat{S}_{1/2}] = -0.0843\% < 0$.
3. **Exact spin-2 $E\to E$ polarization coupling (`verify.py` Module 2 & `SOLUTION.md` Sec. 5):** Upgraded `dm_kl_TE_fast` from spin-0 to exact spin-2 $E\to E$ coupling $c_{\ell,m}^{(2)} = (\sqrt{\ell^2-4}/\ell)\,c_{\ell,m}^{(0)}$ (`MC19 BF` $D_{\rm KL}^{T+E}(\ell\le 220): 26.27 \to 26.18$; `MC19 Mean`: $11.26 \to 11.07$) and aligned $\ell \ge 11$ with `verify.py`.
4. **Bibliography & hygiene fixes:** Corrected `SOLUTION.md` Sources `#22` (Bernui+18 `1809.05924` exact title), `#24` (Jung+24 `2406.11543` full author list & `A&A 692, A180`), `#25` (Shi+23 `2206.05920` `et al.` & `ApJ 945, 79`), and `#26` (LiteBIRD `2508.16451` `JCAP 01 (2026) 036`), and verified `python3 -B -W error verify.py` completes in **`112.51 s`** (exit code `0`, zero warnings).
