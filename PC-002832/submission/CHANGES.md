# Changes Addressing Issue #12781 Reviewer Requests (PC-002832)

This revision addresses all three reviewer points from Issue #12781 (`pc-intake:revision-1`) and updates `SOLUTION.md` and `verify.py` so every number, table, ratio, crossover, and provenance label is 100% consistent. We also set `## Claim` conservatively to `partial result` (previously `improvement of the published record`) to reflect honestly that $b > 1$ entries for cluster abundances/profiles are model-based rescalings and $b > 1$ entries for galaxy morphology are wavelength-extrapolated model-calibrated estimates, while Probes 1A, 1B, 4, and 5 are direct $b$-resolved likelihood evaluations.

---

## Request 1: Correct/support the $b$-dependence of galaxy morphology & remove false "zero extrapolation" claim

- **What was wrong previously:** Previous `SOLUTION.md` and `verify.py` claimed "zero extrapolation" / "strict interior interpolation" because $\rho_\lambda \equiv (\lambda_{C0}^{\mathrm{Planck}}/\lambda_{C,b=1}^{\mathrm{DF}})^2 \in [1.27, 6.97] \subset [1, 10]$. However, Desmond & Ferreira's (`arXiv:2009.08743`) four finite $b = 19$ calibration stars in Fig. 7 ($\lambda_C \in \{2.4, 4.4, 6.4, 8.0\}\,\mathrm{Mpc}$) sit at $b = 1$ equivalent Compton wavelengths $\lambda_{C,b=1}^{\mathrm{DF}} \in [0.759, 2.530]\,\mathrm{Mpc}$, whereas the 95% CL roots for $1 \le b \le 10$ evaluate the $b = 1$ curve below $0.759\,\mathrm{Mpc}$ (previously $0.47$–$0.63\,\mathrm{Mpc}$; after Request 2's $2\sigma$ anchor update, **$0.558$–$0.745\,\mathrm{Mpc}$** on Planck 2018 and **$0.535$–$0.716\,\mathrm{Mpc}$** on DF20's cosmology).
- **Changes made:**
  1. **Removed all "zero extrapolation" / "strict interior interpolation" claims** across `SOLUTION.md` and `verify.py`.
  2. **Explicitly labeled** all $b > 1$ galaxy-morphology values (`Morph† (6)`) and all probe reach ratios built on them (`Best LSS / Morph†`, `SPT-F* / Morph†`, `DESI / Morph†`) as **wavelength-extrapolated, model-calibrated estimates**, stating explicitly the calibration range ($[0.759, 2.530]\,\mathrm{Mpc}$) vs the evaluation range ($[0.558, 0.745]\,\mathrm{Mpc}$).
  3. **Added three quantitative sub-Mpc validations in `verify.py` and `SOLUTION.md`:**
     - Checked against DF20's sub-Mpc $b = 19$ $1\sigma$ crossings: text $\lambda_C \lesssim 2.0\,\mathrm{Mpc}$ ($\lambda_{C,b=1}^{\mathrm{DF}} = 0.632\,\mathrm{Mpc}$, $|f_{R0}| = 3.91\times 10^{-8} \Rightarrow \gamma_w = 1.000$) and Fig. 7 piecewise-linear segment $\lambda_C = 2.212\,\mathrm{Mpc}$ ($\lambda_{C,b=1}^{\mathrm{DF}} = 0.700\,\mathrm{Mpc}$, $|f_{R0}| = 4.78\times 10^{-8} \Rightarrow \gamma_w = 1.193$), compared to $\gamma_w = 0.747 \in [0.620, 0.799]$ from the four $b = 19$ stars.
     - Checked against DF20's $b = 3$ $1\sigma$ bound ($< 10^{-7}$): yields $1.74\times 10^{-8}$ (DF20 cosmo), $1.95\times 10^{-8}$ (Planck 2018, $\gamma_w = 0.747$), and $2.36\times 10^{-8}$ (Planck 2018, $\gamma_w = 1.193$), all strictly $< 10^{-7}$.
     - Cross-checked against the analytic homogeneous-sphere environmental-screening budget $\Phi_{\mathrm{hom}}(\lambda_{C0})/\chi = 0.05162\,(1+\delta_{\mathrm{loc}})(b+1)$, which predicts $|f_{R0}|(10)/|f_{R0}|(1) \in [1.44, 2.02]$ for $1+\delta_{\mathrm{loc}} \in [0.5, 0.9]$, matching fiducial $1.94\times$ and bounded by $\gamma_w = 1.193$ ($2.86\times$).
  4. **Added a dedicated wavelength-extrapolation uncertainty band** ($\gamma_w \in [0.620, 1.193]$) in Table 4 and `verify.py` (expanding the full systematic upper edge at $b = 10$ from $2.73\times 10^{-7}$ to **$4.88\times 10^{-7}$**), AND added the extrapolation-free **`Best LSS / Ceph`** column to Table 1 ($10.1\times \to 120.5\times$) alongside `Best LSS / Morph†`.

---

## Request 2: Reconcile the galaxy-morphology 95% CL conversion with `arXiv:2009.08743`

- **What was wrong previously:** Previous submission quoted $|f_{R0}| < 2.22\times 10^{-8}$ at $b = 1$ (and $2.01\times 10^{-8}$ on DF20's cosmology) by combining `Corner_0`'s $q_{95}/q_{68} = 2.332$ (measured only at $\lambda_C = 0.4\,\mathrm{Mpc}$) with log-log interpolation across the wide, unsampled $\lambda_C \in [0.4, 0.8]\,\mathrm{Mpc}$ gap, which was tighter than Desmond & Ferreira's own published $2\sigma$ bound of $2.8\times 10^{-8}$ (Sec. IV of `arXiv:2009.08743`).
- **Changes made:**
  - Directly adopted DF20's published $b = 1$ $2\sigma$ (95.45% CL) bound **`2.80e-8`** on DF20's Eq. (12) cosmology ($z = 0$, $\delta_{\mathrm{env}} = 0$; verified identically in `verify.py`).
  - Transferred transparently to our common Planck 2018 background ($\lambda_{C0} = 0.3601\sqrt{|f_{R0}|/10^{-8}}\,\mathrm{Mpc}$, $+8.4\% \to 3.04\times 10^{-8}$) plus sample median redshift $z_{\mathrm{med}} = 0.03$ ($+1.9\%$), giving **$3.09\times 10^{-8}$** at $b = 1$ (never tighter than DF20's $2.80\times 10^{-8}$!). Both Planck 2018 and unshifted DF20-cosmology series are reported side-by-side in Table 3.

| Quantity | Old (`previous/SOLUTION.md`) | New (`submission/SOLUTION.md`) |
|---|---:|---:|
| Morph $b = 1$ (DF20 Eq. 12 cosmo, $z = 0$) | $2.01\times 10^{-8}$ (log-log $q_{95}=2.332$) | **$2.80\times 10^{-8}$** (exact DF20 published $2\sigma$) |
| Morph $b = 1$ (Planck 2018 + $z = 0.03$, primary) | $2.22\times 10^{-8}$ | **$3.09\times 10^{-8}$** (extrap. band $[3.05, 3.25]\times 10^{-8}$) |
| Morph $b = 2$ | $2.58\times 10^{-8}$ | **$3.59\times 10^{-8}$** |
| Morph $b = 3$ | $2.87\times 10^{-8}$ | **$3.99\times 10^{-8}$** (extrap. band $[3.78, 4.82]\times 10^{-8}$) |
| Morph $b = 4$ | $3.13\times 10^{-8}$ | **$4.35\times 10^{-8}$** |
| Morph $b = 6$ | $3.57\times 10^{-8}$ | **$4.97\times 10^{-8}$** (extrap. band $[4.56, 6.72]\times 10^{-8}$) |
| Morph $b = 10$ (Planck 2018 / DF20 cosmo) | $4.33\times 10^{-8}$ / — | **$6.02\times 10^{-8}$** / **$5.00\times 10^{-8}$** (extrap. $[5.38, 9.27]\times 10^{-8}$) |
| Morph $\delta_{\mathrm{env}} \in [-0.5, +1.0]$ at $b = 10$ | $[2.30\times 10^{-8}, 1.39\times 10^{-7}]$ | **$[3.20\times 10^{-8}, 1.93\times 10^{-7}]$** |
| Morph full systematic envelope at $b = 10$ | $[1.44\times 10^{-8}, 2.73\times 10^{-7}]$ | **$[2.01\times 10^{-8}, 4.88\times 10^{-7}]$** |

---

## Request 3: Use SPT FORGE-calibrated `4.79e-6` as primary SPT anchor & label $b > 1$ cluster/profile entries as model-based rescalings

- **What was wrong previously:** Previous Table 1 used the uncalibrated semi-analytic SPT HMF bound `3.47e-6` ($\log_{10}|f_{R0}| < -5.46$, `arXiv:2409.13556` Eq. 30) as primary, even though Vogt et al. explicitly designate the FORGE-calibrated bound `4.79e-6` ($\log_{10}|f_{R0}| < -5.32$, Eq. 29) as their baseline and attribute `3.47e-6` to an overprediction of halo abundances by the semi-analytic HMF compared to the 49 FORGE $N$-body simulations. Additionally, $b > 1$ cluster and profile entries were not consistently labeled as model-based rescalings.
- **Changes made:**
  1. Switched primary Table 1 SPT column to **`SPT-F* (2a)`** anchored at **`4.79e-6`** (`arXiv:2409.13556` baseline), moved uncalibrated `SPT-semi*` (`3.47e-6`) to Table 2 as a sensitivity check, and recomputed the Table 4 SPT environmental band ($\delta_{\mathrm{env,lin}} \in [0.0, 0.8]$) for **SPT-FORGE\***.
  2. Explicitly marked and described all $b > 1$ cluster-abundance (Probes 2a/2b/2c) and cluster-profile (Probes 3a/3b) entries throughout `SOLUTION.md`, Tables 1–4, and `verify.py` as **model-based $b > 1$ rescalings** of published $b = 1$ anchors (contrasted against direct $b$-resolved likelihood fits in Probes 1A, 1B, 4, 5 and isolated published $b > 1$ measurements at $b = 3, 4, 19$).
  3. Recomputed ALL dependent `Best LSS` values, reach ratios, and internal LSS crossovers (notably, **direct-likelihood Consensus RSD now overtakes SPT-FORGE\* at $b_\times = 3.47$, becoming the leading LSS probe at $b = 4$ and $b = 5$**):

| Quantity | Old (`SPT_semi` + old Morph) | New (`SPT-FORGE*` + revised Morph†) |
|---|---:|---:|
| SPT primary $b = 1$ | $3.47\times 10^{-6}$ (uncalibrated) | **$4.79\times 10^{-6}$** (FORGE-calibrated baseline) |
| SPT primary $b = 2, 3, 4, 6, 10$ | $8.19\times 10^{-6},\; 1.77\times 10^{-5},\; 3.60\times 10^{-5},\; 1.35\times 10^{-4},\; 1.76\times 10^{-3}$ | **$1.15\times 10^{-5},\; 2.54\times 10^{-5},\; 5.37\times 10^{-5},\; 2.29\times 10^{-4},\; 3.86\times 10^{-3}$** |
| SPT Table 4 $\delta_{\mathrm{env,lin}} \in [0, 0.8]$ at $b = 3, 6, 10$ | $[1.33, 2.84]\times 10^{-5}$;\; $[7.10\times 10^{-5}, 4.16\times 10^{-4}]$;\; $[6.00\times 10^{-4}, 1.15\times 10^{-2}]$ | **$[1.95, 4.00]\times 10^{-5}$;\; $[1.27, 6.39]\times 10^{-4}$;\; $[1.54\times 10^{-3}, 2.29\times 10^{-2}]$** |
| Best LSS at $b = 1, 2, 3$ | $3.47\times 10^{-6},\; 8.19\times 10^{-6},\; 1.77\times 10^{-5}$ (SPT-semi) | **$4.79\times 10^{-6},\; 1.15\times 10^{-5},\; 2.54\times 10^{-5}$ (SPT-FORGE\*)** |
| Best LSS at $b = 4$ (and improvement over Hu+16 $1.6\times 10^{-3}$) | $3.60\times 10^{-5}$ (SPT-semi; $44\times$) | **$4.13\times 10^{-5}$ (direct Consensus RSD 1A; $39\times$)** |
| Best LSS at $b = 5, 6, 10$ | $5.32\times 10^{-5}$ (RSD),\; $6.38\times 10^{-5},\; 6.64\times 10^{-5}$ (Coma) | **$5.32\times 10^{-5}$ (RSD),\; $6.38\times 10^{-5},\; 6.64\times 10^{-5}$ (Coma\*)** |
| Crossover: RSD overtakes SPT | $b_\times = 4.33$ | **$b_\times = 3.47$** |
| Crossover: Coma\* overtakes SPT | $b_\times = 4.83$ | **$b_\times = 4.20$** |
| Crossover: XMM\* overtakes SPT | $b_\times = 5.78$ | **$b_\times = 4.92$** |
| Crossovers: RSD/DESI & Coma\*/RSD | $b_\times = 1.32$ & $5.71$ | **$b_\times = 1.32$ & $5.71$** (unchanged) |
| Best LSS / Morph† at $b = 1, 4, 6\text{ (peak)}, 10$ | $156\times,\; 1152\times,\; 1785\times,\; 1536\times$ ($2.19 \to 3.25 \to 3.19$ dex) | **$155\times,\; 950.5\times,\; 1284\times,\; 1104\times$ ($2.19 \to 3.11 \to 3.04$ dex)** [b=10 extrap. band $717\times$–$1235\times$; full-sys min $136\times$] |
| SPT / Morph† at $b = 1 \to 10$ | $156\times \to 4.07\times 10^4\times$ ($2.19 \to 4.61$ dex) | **$155\times \to 6.41\times 10^4\times$ ($2.19 \to 4.81$ dex)** |
| DESI / Morph† at $b = 1 \to 10$ | $847\times \to 1.05\times 10^5\times$ ($2.93 \to 5.02$ dex) | **$608\times \to 7.56\times 10^4\times$ ($2.78 \to 4.88$ dex)** |
| Best LSS / Ceph (extrapolation-free) at $b = 1 \to 10$ | — (not previously tabulated) | **$10.1\times \to 120.5\times$ ($1.00 \to 2.08$ dex)** [direct LSS / Ceph: $39.6\times \to 327\times$] |
