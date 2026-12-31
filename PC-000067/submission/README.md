# PC-67 (PC-000067): The solar abundance discrepancy between spectroscopy and helioseismology

## Result

We audit GS98, AGSS09met, AAG21, MB22p, BLP25, and AG26 via the Linear Solar Model (SFIII, GG24/Borexino, Γ₁, BiSON-13, Li/Be mixing) with a **consistent 15% diffusion error** (Vinyoles et al. 2017) in both SSMs & NSSMs:

1. **First B23-SFIII SSM predictions** (anchor diff ≤ 0.28%/0.43%): **AG26** (Z/X = 0.0191): ⁷Be = 4.534×10⁹, ⁸B = 4.341×10⁶, CNO = 3.941×10⁸, Y_s = 0.2351, R_cz = 0.7180; **BLP25** (0.0216): 4.857×10⁹, 5.041×10⁶, 4.863×10⁸, 0.2436, 0.7126.
2. **Exact 3D nullspace & whitened mixing–diffusion collinearity:** On (⁷Be, ⁸B, CNO, Y_s, R_cz), N J_κ = 0 (rank 3) gives χ²_min = (Ny)^T (N C N^T)^{-1} (Ny) (exact to 1.8×10⁻¹⁵). In the basis-invariant C_{N,0}^{-1}-whitened metric, all 6 mixing prescriptions are **≥99.94% collinear** with diffusion reduction (fiducial cos θ_w = 0.9996, −29.8% eff. diff.; Sherman–Morrison Δχ² = −3.97 on AG26 at 15% diff.; raw N: 0.9954, −27.3%).
3. **Consistent 2p linear opacity fits (restated):** With 15% diff. error in both SSM & NSSM (GG24+BA04, 3 dof), mixing shifts low-Z χ²_min from 3.44→6.65 (p = 0.084, AG26), 3.93→7.43 (p = 0.060, AAG21), and 4.86→8.89 (p = 0.031, AGSS09met), spanning 5.28–10.36 (AG26) and 5.98–11.29 (AAG21) across 6 prescriptions (6.52/7.28 with 4-CLES cov.). **Mixing induces moderate tension, not p < 0.05 exclusion of AG26/AAG21 at 15% diff**; p < 0.05 needs σ_diff ≤ 10% (0%: 10.62/11.80) or Borexino-final CNO (8.21/9.02, p = 0.042/0.029).
4. **3p non-negative opacity (5 obs):** κ_a ≥ 0, κ_a + κ_b ≥ 0, κ_loc ≥ 0 hits κ_b = −κ_a, giving AG26 χ²_5(2d) = 4.98 (p = 0.083; 6.05 at 0%) and +Γ₁(3d): p = 0.079–0.243 (> 0.05 for all 5 mixtures).
5. **Single- & 5-radius sound-speed fits (restated):** AG26 linear fits cut RMS₅ (0.30%→0.21–0.24%), while κ_b = −κ_a worsens c(0.48) by +3.7–5.0σ. **Single-radius exclusion is radius- & diff.-dependent**: at 0% diff, c(0.15) gives AG26 p = 0.105 and c(0.28) rejects GS98 (p = 0.009, node σ_mod = 0.028%); at 15% diff, c(0.48) gives AG26 p = 0.105/0.077. Across **all 5 radii** (7 dof, 6 radial correlations), rigid 3p opacity rejects **all** mixtures incl. GS98 (p ≤ 0.012) while closing κ_b < 0 (Δχ²₁₀ > 14). With **Song+18 GP** (L_GP = 0.2, 15% diff): on **all 5 radii** (full 10×10 GP), high-Z passes (SSM p = 0.08–0.11, NSSM 0.14–0.18 at TM_c=0) while low-Z fails in SSM & NSSM (p = 0.003–0.017) via the 0.66 tachocline peak; on **4 no-peak radii** (6 dof), all 6 SSMs pass (0.10–0.69), high-Z NSSMs pass (0.34–0.52), and low-Z NSSMs sit borderline (AG26 p = 0.051–0.072 [5×5] / 0.038–0.059 [10×10]).
6. **Helium–⁸B scaling:** AG26 predicts Y_s = 0.2568 ± 0.0071 (15% diff; ±0.0047 at 0%), 0.2534 (κ_b = −κ_a), 0.2511 (−10% ⁸B), spanning 0.2536–0.2619 across 6 prescriptions (−1.06σ vs. BA04, +0.09σ vs. Buldgen+26).
7. **CNO meter & pathways:** Mixing raises opacity-free N_CN by +6.02% to (5.29 ± 0.82)×10⁻⁴ (+2.14σ vs. AG26). Viable (χ²/dof ≲ 1): **Pathway I** (AG26 + mixing + BCZ/core opacity + higher Y_s + Chen+24 S₁₁₄ / Hoppe+25 C / +5% accretion: χ²₅ = 0.38–2.18; 9-obs+GP p = 0.226) and **Pathway II** (BLP25 + mixing: χ²₆+Γ₁ = 4.03, p = 0.402; 9-obs+GP+Γ₁ p = 0.339; 10-obs+GP+Γ₁ p = 0.146).

## Claim

partial result

## Which open part

Physics Commons problem PC-67 asks which photospheric composition and model inputs (such as radiative opacities) simultaneously reconcile solar spectroscopy and helioseismology. Solar Fusion III (Acharya et al. 2025, §II.A.1) and the DOE/NSF NSAC 2023 Long Range Plan (Ch. 5.2) identify this discrepancy as open due to opacity–composition degeneracy and nuclear/neutrino uncertainties.

This work addresses the open **multi-observable inversion and opacity–composition–mixing degeneracy** sub-problem within a calibrated LSM framework cross-checked against nonlinear GARSTEC and CLES models:
1. Providing the first B23-SFIII SSM predictions for **BLP25** and **AG26**.
2. Deriving the exact 3D opacity left nullspace and proving that Li/Be mixing is $\ge 99.94\%$ collinear ($99.96\%$ fiducial) with microscopic diffusion reduction in the basis-invariant $\mathbf{C}_{N,0}^{-1}$-whitened metric—showing that under a consistent $15\%$ diffusion uncertainty + mixing-prescription spread, mixing shifts low-$Z$ 2-param linear fits into moderate tension ($p=0.060\text{–}0.084$ for AAG21/AG26 under GG24+BA04, vs. $p<0.05$ only at $\sigma_{\mathrm{diff}}\le 10\%$ or Borexino-final CNO), and evaluating 5-observable non-negative 3-param fits jointly with single-radius and full 5-radius BiSON-13 sound-speed profiles under stated radial correlations and Song et al. (2018) GP residual opacity (both all-5 and 4 no-peak radii).
3. Quantifying the full uncertainty-propagated Helium–${}^8\mathrm{B}$ scaling relation (not a composition-independent lower bound), the $+6.02\%$ NSSM upward shift of the opacity-free CNO meter, and quantitative coordinates for minimal viable multi-ingredient pathways (Pathway I for AG26; Pathway II for BLP25).

What remains open (`partial result`): experimentally separating Pathway I (AG26 + BCZ/core opacity + CNO/$S_{114}$/C revision + higher $Y_s$) from Pathway II (BLP25/MB22 + small opacity shift + $\Gamma_1$ EOS revision), resolving the $0.65\text{–}0.70\,R_\odot$ tachocline sound-speed peak with nonlinear NSSM inversions, and tightening laboratory opacity, diffusion, and $S_{114}$/CNO neutrino errors.

## Comparison with known results

- **Prior Physics Commons submissions:** None beyond issue `#11848`, of which this is revision round 2.
- **Mixing-free SSM opacity–composition fits** (Villante 2010; Villante et al. 2014; Vinyoles et al. 2017; Song et al. 2018; Villante & Serenelli 2020, 2021): Established that linear opacity tilts reconcile low-$Z$ SSMs globally (reproduced here: AG26 SSM $\chi^2_{\min}(3\mathrm{d}) = 3.44, p = 0.329$), while correlated sound-speed model errors cause rigid parametric opacities to fail even GS98 unless the $0.65\text{–}0.70\,R_\odot$ tachocline peak is excluded (Vinyoles+17) or GP opacity-shape freedom is added (Song+18).
- **Non-standard mixing, localized BCZ opacity, and recent abundances** (Magg et al. 2022; Buldgen et al. 2023–2026; GG24; Chen, X. et al. 2024/2025; Deal et al. 2025; BLP25; Kunitomo et al. 2025; Hoppe et al. 2025; Sandron et al. 2026; AG26): Evaluated discrete models for AAG21/MB22p, finding that Li/Be mixing raises $Y_s$ by $+0.007\text{–}0.010$ and depresses ${}^8\mathrm{B}$/CNO fluxes, direct $\Gamma_1$ favors $(Z/X)_{\mathrm{seis}}=0.0187\pm 0.0012$, and atomic-diffusion formalisms still shift NSSM $Y_s$ by $\sim 1.4\%$ (Deal+25).
- **What is new here:** (1) First B23-SFIII SSM predictions for **AG26** and **BLP25** ($\le 0.28\%/0.43\%$ anchor-invariant); (2) Exact 3D left-nullspace projection theorem and basis-invariant $\mathbf{C}_{N,0}^{-1}$-whitened proof that all 6 Li/Be mixing prescriptions are $\ge 99.94\%$ collinear ($99.96\%$ fiducial) with microscopic diffusion reduction—showing that under consistent $15\%$ diffusion error, mixing shifts AG26/AAG21 into moderate tension ($p = 0.084/0.060$ on GG24+BA04, vs. $p < 0.05$ only at $\le 10\%$ diff. or Borexino-final CNO); (3) Single-radius and full 5-radius BiSON-13 sound-speed joint fits across six radial correlations plus Song+18 GP (both all-5 full $10\times 10$ and 4 no-peak radii), proving single-radius exclusion is radius/diffusion-dependent while the full 5-radius profile closes $\kappa_b < 0$; (4) Uncertainty-propagated Helium–${}^8\mathrm{B}$ scaling (not a lower bound), $+6.02\%$ NSSM CNO-meter shift, and quantitative coordinates for Pathways I (AG26) and II (BLP25).

## Files & Reproduction

- [`SOLUTION.md`](SOLUTION.md): Full derivation, tables, verification summary, and 28 verified primary sources.
- [`verify.py`](verify.py): Standalone offline verification script (Python 3 + `numpy` + `scipy`, zero network, `< 1 s` wall time).
- [`CHANGES.md`](CHANGES.md): Complete response to revision round 2 reviewer requests on issue `#11848` and updated GitHub issue fields.

Run verification:
```bash
python3 -I -W error verify.py
```
