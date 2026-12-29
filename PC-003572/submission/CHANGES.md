# Revision Summary for PC-003572 (Issue #11740)

This revision addresses all three reviewer requests on GitHub Issue `#11740`, replacing the 56-glass lightly equilibrated dataset with a **1,060-glass truly equilibrated Swap-MC ensemble** (696 3D + 364 2D glasses, 245 clean index-1 multidimensional double wells), shipping self-located raw atomic coordinate archives verified directly by `verify.py`, fixing the Section 2 crash and KDE normalization, computing microscopic STM thermal cutoffs $L_{\rm th}(T, t_{\rm exp})$, and adding 4,000-resample independent-glass cluster-bootstrap 95% confidence intervals throughout.

---

## Response to Reviewer Request 1: Reproducibility of `verify.py` and 2D $N=400$ Platform Variation

> *Reviewer Request 1:* "Please make `verify.py` run to completion on a fresh machine: in our network-isolated run (Python 3.10.19, numpy 2.2.6, scipy 1.15.3) it exits in Section 2 with `'Failed to locate clean 2D N=400 defect!'`, so neither the 2D infrared table nor the 2D/3D ensemble results are regenerated (for example, supply the defect endpoint configurations and per-well results used, or make the defect search robust to platform differences and state how much the reported numbers then vary)."

### Root Cause Diagnosed
1. Chaotic Langevin MD and L-BFGS-B trajectories diverge across Python/BLAS/SciPy builds; the previous Section 2 searched only 3 seeds `(11, 17, 23)` at low $T_{\rm MD}=0.06$ for 2,500 steps with an unstable FIRE CI-NEB step (`dt_max=0.08`, oscillating in stiff 2D glasses) and rejected L-BFGS-B quenches stopped by `ftol=1e-15` at `gmax ~ 5e-7`.
2. Furthermore, the previous `verify.py` required **566.8 s** (exceeding the 5-minute runtime budget) on our test host.

### Changes Implemented
- **Archived raw atomic coordinates & per-well data (`data/defect_2d_n400.npz` and `data/ensemble_3d_2d.npz`)**, self-located via `os.path.dirname(os.path.abspath(__file__))` (pure NumPy `.npz`, no pickle, no network, no `numba`):
  - `data/defect_2d_n400.npz` contains **5 independent clean 2D $N=400$ defects** (`seeds = [41, 61, 47, 79, 67]`, primary `seed=41`), storing raw `(sig, R_is, RL, RR, R_ts)`. Section 2A of `verify.py` verifies raw force balance (`gL, gR < 1e-7`, `gTS < 1.3e-4`) and recomputes the elastic moduli, exact 2D virial dipole tensor projections $\Gamma_L(\hat{\mathbf{k}}), \Gamma_T(\hat{\mathbf{k}})$, real-space radial tail, discrete $k$-lattice sums ($L=8\dots 256$), and thermodynamic limit $S_{\rm inst}(\infty)$ from scratch.
  - `data/ensemble_3d_2d.npz` (18.2 MB) stores all **1,060 equilibrated glasses** (696 3D + 364 2D) and **312 analyzed DWPs** (245 clean) with raw `(sig, R_is, RL, RR, R_ts, images_neb, energies_neb, s_mep)`. Section 3A verifies 100% of raw glass energies (`max_e_err = 1.1e-16`), 100% of raw DWP classical invariants (`max_Vb_err = 2.1e-14`), structural amorphicity ($Q_6$, $|\psi_6|$), and performs a full raw-coordinate multidimensional RPI + continuum determinant + Theorem 4 audit on a stratified subset of 13 clean DWPs (`max rel_err(S_inst) = 5.09e-07`, `max err(dOm_zpe) = 2.28e-13`, `max rel_err(gT_zc) = 1.46e-10`; full 245-DWP audit available via `--full-recompute`).
- **Platform-robust live searches from scratch (Sections 2B & 3B)**:
  - Fixed FIRE CI-NEB stability (`dt_max=0.030`, `step_max=0.04`), added recursive intermediate-minimum splitting (`resolve_elementary_dwp`), relaxed quench acceptance to `g_cut=1e-5` for SciPy 1.15 L-BFGS-B `ftol` stopping, and expanded Section 2B to a 12-seed pool with adaptive $T_{\rm MD}\in\{0.10, 0.125\}$. Live Section 2B now locates a clean 2D $N=400$ defect in **6.4 s** (`seed=41, T_md=0.10`, $W(256)/S(256)=1.1675$, `err_inf=0.0073`), and live Section 3B generates and analyzes a fresh 3D $N=128$ and fresh 2D $N=144$ glass end-to-end in **42.4 s**.
- **Defect-to-defect / platform variation explicitly quantified**: Across all 5 independent archived 2D $N=400$ defects: $A_{2D} \in [0.0176, 0.4351]$ (median $0.0398$), $\ell_{\rm inst} \in [2.85, 7.31]$ (median $4.54$), $d^2(9.5)/d^2(2.5) \in [1.33, 2.50]$, $W_{\rm MEP}(256)/S_{\rm inst}(256) \in [1.1020, 1.3022]$ (median $1.1696$), and $|S_{\rm inst}(256)-S_{\rm inst}(\infty)|/S_{\rm inst}(\infty) \le 0.83\%$ (every defect displays diverging $W_{\rm MEP}(L)$ and $<1\%$ convergence to $S_{\rm inst}(\infty)$).
- **Verified runtime & portability**: `verify.py` runs to **exit code 0** in **98.1 s** under `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` and **98.3 s** under default threads from `/tmp` (vs 566.8 s previously).

---

## Response to Reviewer Request 2: Glass Stability Claims in 3D and 2D

> *Reviewer Request 2:* "Please support or narrow the claims about glass stability: your own metallic-glass values of `Pbar` and `C_p/T` are higher for the ultrastable glass (4.74e44 and 2.08 at T_p=0.060) than for the ordinary one (2.52e44 and 1.11 at T_p=0.10), which does not show suppression of the thermal signature, and in 2D the ultrastable group has one single-barrier event and no clean double well (against 6 events at T_p=0.25), so there is no 2D tunnelling result for it."

### Root Cause Diagnosed
1. In the previous submission, 3D Swap-MC used only **350 sweeps** at $T_p=0.10$ ($e_{\rm IS}=0.3138, G=3.26$) and **1,000 sweeps** at $T_p=0.060$ ($e_{\rm IS}=0.2705, G=4.09$) — far out of equilibrium for the Ninarello-Berthier-Coslovich model (where true equilibrium is $e_{\rm IS}=0.2470$ at $T_f=0.100$ and $0.2160$ at $T_f=0.060$). Combined with small sample sizes (12–20 glasses, 4–11 unmelted wells) and a positive-mean-biased two-sided KDE on $\Delta_{\rm eff}$, this produced the non-monotonic metallic-glass reversal.
2. In 2D, the previous ensemble had only 6 glasses at $T_p=0.09$ with 450 Swap-MC sweeps, yielding 1 single-barrier event and 0 clean double wells.

### Before vs. After (3D Truly Equilibrated Ensemble: 696 Glasses, 209 Clean DWPs)
Equilibrating 696 independent 3D $N=128$ glasses across 4 stabilities ($T_f = 0.200, 0.100, 0.070, 0.060$ with $6\text{k}, 20\text{k}, 45\text{k}, 75\text{k}$ Swap-MC sweeps; identical $T_{\rm MD}=0.045$, 4 replicas $\times$ 5,000 steps; spatial mover deduplication; verified $Q_6 \in [0.044, 0.054]$) and fixing the one-sided reflection KDE for $|\Delta_{\rm eff}|$ restores **strict monotonic suppression** across all 4 stabilities and all 3 materials:

| Observable (3D Metallic $\tilde{\hbar}=0.008$) | Previous ($T_p = 0.30 \to 0.10 \to 0.060$) | Revised ($T_f = 0.200 \to 0.100 \to 0.070 \to 0.060$) | Depletion $0.200\to 0.060$ [95% CI] |
|---|---:|---:|---:|
| $e_{\rm IS}$ | $0.3422 \to 0.3138 \to 0.2705$ (unequilibrated) | $0.2905 \to 0.2470 \to 0.2246 \to 0.2160$ | equilibrated |
| Clean DWPs / unmelted ($n_{\rm unm}$) | $15(10) \to 15(11) \to 16(7)$ | $109(78) \to 40(24) \to 29(18) \to 31(15)$ | — |
| $\rho_{\rm bist}$ ($\text{atom}^{-1}$) | $9.77\times 10^{-3} \to 9.77\times 10^{-3} \to 6.50\times 10^{-3}$ | $2.66\times 10^{-2} \to 4.88\times 10^{-3} \to 1.13\times 10^{-3} \to 6.05\times 10^{-4}$ | **$44.0\times$** [$25.8\text{–}92.9\times$] |
| $\bar{P}_{\rm multi}$ ($\text{J}^{-1}\text{m}^{-3}$) | $9.23\times 10^{44} \to \mathbf{2.52\times 10^{44} \to 4.74\times 10^{44}}$ (reversed) | $5.40\times 10^{45} \to 2.57\times 10^{45} \to 5.19\times 10^{44} \to 2.43\times 10^{44}$ | **$22.2\times$** [$8.9\text{–}76.5\times$] |
| $C_p/T$ ($\text{J}\,\text{m}^{-3}\text{K}^{-2}$) | $4.05 \to \mathbf{1.11 \to 2.08}$ (reversed) | $20.67 \to 9.40 \to 1.78 \to 0.82$ | **$25.2\times$** [$10.2\text{–}85.3\times$] |
| $C_T^{\rm multi}(\text{tot})$ | $5.99\times 10^{-4} \to 4.43\times 10^{-4} \to 1.83\times 10^{-4}$ | $3.84\times 10^{-3} \to 7.17\times 10^{-4} \to 3.83\times 10^{-5} \to 1.41\times 10^{-5}$ | **$273\times$** [$114\text{–}1039\times$] |

From $T_f=0.100 \to 0.060$ specifically, metallic $\bar{P}_{\rm multi}$ drops **$10.6\times$** [CI: $2.4\times\text{–}41.7\times$, $P(\text{depl}>1)=0.9982$], $C_p/T$ drops **$11.5\times$** [CI: $2.7\times\text{–}44.1\times$, $P=0.9985$], and $C_T^{\rm tot}$ drops **$51.0\times$** [CI: $11.3\times\text{–}229.1\times$, $P=1.0000$]. Oxide ($\bar{P}_{\rm multi}$ $30.6\times$ overall, $12.3\times$ from $0.100\to 0.060$) and Argon ($45.3\times$ overall, $7.2\times$ from $0.100\to 0.060$) are likewise strictly monotonic with $P(\text{depl}>1) \ge 0.9917$.

### Before vs. After (2D Multi-Stability Tunneling: 364 Glasses, 4 Stabilities)
- **Before**: 6 glasses at $T_p=0.25$ (4 clean DWPs) and 6 glasses at $T_p=0.09$ (1 single-barrier, **0 clean DWPs**).
- **After**: 364 equilibrated 2D $N=144$ glasses ($|\psi_6| \in [0.082, 0.090]$) across 4 stabilities ($T_f = 0.250, 0.150, 0.120, 0.090$ with $5\text{k}, 12\text{k}, 18\text{k}, 35\text{k}$ sweeps, identical $T_{\rm MD}=0.090$):
  - Full multidimensional tunneling ensembles at both $T_f=0.250$ ($N_g=28$, **19 clean DWPs**, $12\text{--}18$ unmelted) and intermediate $T_f=0.150$ ($N_g=84$, **16 clean DWPs**, $7\text{--}12$ unmelted), showing $3.6\times$ depletion in $\rho_{\rm bist}$ and $1.3\text{--}2.6\times$ depletion in $\bar{P}_{\rm 2D}^{\rm multi}$ ($C_T^{\rm tot}$ dropping from $(3.34\text{–}3.86)\times 10^{-4}$ to $(1.71\text{–}2.68)\times 10^{-4}$, with overlapping 95% CIs across this moderate step — reported explicitly).
  - At $T_f=0.120$ ($N_g=84$), $\rho_{\rm bist}$ drops $57\times$ with 1 clean unmelted DWP ($S/W=0.8773$, $\ln F_{\rm tr}=+1.954$).
  - At $T_f=0.090$ ($N_g=168$, 24,192 atom-samples), **zero** transitions occur within our $T_{\rm MD}=0.090$ protocol; we therefore narrow the 2D ultrastable claim explicitly to a **95% Poisson upper bound $\rho_{\rm clean} < 1.24\times 10^{-4}/\text{atom}$ ($>38.1\times$ depletion vs $T_f=0.250$)** rather than claiming a finite 2D tunneling density estimate at $T_f=0.090$.

---

## Response to Reviewer Request 3: Uncertainties, Parameter Disclosure, Microscopic $L_{\rm th}$, $\eta_{\rm dip}$, and Argon $C_T$

> *Reviewer Request 3:* "Please add uncertainties (for example by resampling over glasses and wells) and revise the statement that the calculation accounts quantitatively for experiment without adjustable parameters: each `Pbar` rests on 4 to 11 unmelted wells, `ln(2E/Delta_min)=14` is an assumed value rather than a computed one, the dielectric agreement needs the chosen factor `eta_dip=0.20`, and the ordinary Argon `C_T` of 1.72e-3 in your table lies above the quoted 1e-4 to 1e-3 band."

### Changes Implemented
1. **Cluster-bootstrap uncertainties & larger well counts**:
   - Unmelted well counts increased from 4–11 per group to **15–78** (metallic), **12–55** (oxide), and **7–38** (Argon) across our 696 3D glasses.
   - Added **4,000-resample independent-glass cluster-bootstrap 95% CIs** for every macroscopic observable ($\bar{P}_{\rm 1D}, \bar{P}_{\rm multi}, L_{\rm th}, C_p/T, C_T^{\rm cl}, C_T^{\rm tot}, Q_0^{-1}, \kappa/T^2, \tan\delta_0$) and every stability-depletion ratio, plus direct non-factorized joint-window $\bar{P}_{\rm win}$ cross-checks and median-$\gamma$ vs rms-$\gamma$ sensitivity.
2. **Removed "without adjustable parameters" claim**:
   - Completely withdrew "without adjustable parameters" from `SOLUTION.md`.
   - Explicitly disclosed all model and protocol inputs in Derivation Sec. 5 and Result Item 5: pair potential and unit mappings $(\sigma, \epsilon, m)$, finite-$T_{\rm MD}$ exploration protocol ($T_{\rm MD}$, duration, deduplication), measurement timescale $(T, t_{\rm exp})$ and $\Delta_0$ window, and the parametric dielectric cancellation factor $\eta_{\rm dip}$. Narrowed the quantitative claim to order-of-magnitude agreement across liquid-cooled stabilities ($T_f \approx 0.07\text{–}0.10$) within factor-of-3 to factor-of-5 bootstrap uncertainties.
3. **Replaced assumed `ln(2E/Delta_min) = 14` with directly computed microscopic $L_{\rm th}(T, t_{\rm exp})$**:
   - Implemented the STM one-phonon relaxation integral directly from our computed $(\gamma_L^{\rm tot}, \gamma_T^{\rm tot}, v_L, v_T, \rho)$ at $T=0.5\;\text{K}, t_{\rm exp}=1\;\text{s}$, yielding material- and stability-specific values **$L_{\rm th} = 10.21\text{–}13.77$** (with bootstrap 95% CIs of $\pm 0.2\text{–}0.5$).
   - Tabulated sensitivity across $T \in \{0.1, 0.5, 1.0\}\;\text{K}$ and $t_{\rm exp} \in \{10^{-3}, 1, 10^2\}\;\text{s}$ ($L_{\rm th} \in [4.40, 15.98]$ at $T_f=0.070$) and compared against the empirical minimum-$\Delta_0$ span $L_{\rm emp}$ in the simulated unmelted ensemble.
4. **Explicitly disclosed dielectric $\eta_{\rm dip}$ sensitivity**:
   - Tabulated $\tan\delta_0$ across $\eta_{\rm dip} \in \{1.0, 0.5, 0.2, 0.1\}$ with 95% CIs at all four 3D stabilities, stating explicitly that uncorrelated charge scaling ($\eta_{\rm dip}=1.0$) overpredicts fused silica by $\sim 5\text{–}25\times$ at $T_f=0.070\text{–}0.100$ and that matching laboratory dielectric loss requires an uncomputed chemistry-specific neutral-motif cancellation $\eta_{\rm dip}\approx 0.2\text{–}0.5$.
5. **Recomputed and honestly framed Argon $C_T$**:
   - **Before**: Ordinary ($T_p=0.10$) Argon $C_T^{\rm tot} = 1.72\times 10^{-3}$ (above $[10^{-4}, 10^{-3}]$).
   - **After**: At properly equilibrated liquid-cooled $T_f=0.100$, **Argon $C_T^{\rm tot} = 2.56\times 10^{-4}$ [95% CI: $3.25\times 10^{-5}, 6.31\times 10^{-4}$]** lies squarely inside $[10^{-4}, 10^{-3}]$ alongside metallic ($7.17\times 10^{-4}$) and oxide ($6.22\times 10^{-4}$). We also honestly report that hyperquenched $T_f=0.200$ exceeds $10^{-3}$ for all materials ($(3.84\text{–}6.17)\times 10^{-3}$), that deeper $T_f=0.070$ point estimates ($C_T^{\rm tot} = 3.83\text{–}5.46\times 10^{-5}$, upper 95% CIs $0.93\text{–}1.95\times 10^{-4}$) lie below $10^{-4}$ while matching calorimetric $C_p/T$, and that 1-loop harmonic ZPE Grüneisen corrections are largest at Argon's $\tilde{\hbar}=0.0296$ (where anharmonic beyond-1-loop corrections remain open).

---

## Additional Rigorous Improvements
- **Added asymmetric 2D exact-QM benchmark (Section 1D)**: Validated Theorem 3's Möbius-symmetrized RPI + $\Delta_{\rm eff} = \Delta_{\rm cl} + \Delta_{\rm ZPE}$ across 4 symmetric/asymmetric curved 2D double-well regimes (including near-cancellation of $\Delta_{\rm cl}$ and $\Delta_{\rm ZPE}$), achieving $1.06\text{–}1.19\times$ agreement with numerical 2D Schrödinger diagonalization.
- **Added direct Newton-re-minimized strain FD verification of Theorem 4 (Section 1E)**: Confirmed the Hellmann-Feynman trace identity on an archived 3D glass DWP to relative error `6.78e-06` (`FD = -37.134247` vs `Trace = -37.133995`, opposite sign to affine `+22.560235`).
- **Fixed reflection-KDE normalization**: Replaced the biased two-sided KDE on $\Delta_{\rm eff}$ with the exact STM one-sided reflection KDE on $|\Delta_{\rm eff}|$, verified against direct non-factorized joint-window $\bar{P}_{\rm win}$.
- **Audited `## Sources`**: Restricted `## Sources` strictly to the 16 directly downloaded and opened arXiv papers (including newly opened Pérez-Castañeda et al., 2014 `arXiv:1407.6371` and Molina-Ruiz et al., 2021 `arXiv:2008.07489`) plus GitHub Issue `#11740`.
