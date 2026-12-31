# Revision Round 2 Summary — PC-000067 (Response to Issue #11848 Reviewers)

This document addresses each of the three reviewer requests in Revision Round 2 on issue `#11848` (`<!-- pc-intake:revision-2 -->`), provides exact old-vs-new numbers, and supplies clean, synced replacement text for the GitHub issue fields and repository `README.md`.

---

## Request 1: Consistent error budget in `SOLUTION.md` Results 3 & 5 (diffusion & mixing-prescription uncertainty)

### What was inconsistent previously
In the previous revision, `verify.py` assigned a $15\%$ microscopic diffusion uncertainty (`diff_err = 0.15`, following Vinyoles et al. 2017 Table 2) to mixing-free SSMs, but set `diff_err = 0.0` for all Li/Be-calibrated NSSM fits. However, even when macroscopic turbulent mixing near the BCZ is calibrated to solar Li/Be, microscopic atomic diffusion still governs element settling across the radiative interior and core (Deal et al. 2025, Table 2 show that switching atomic-diffusion formalisms between `CESAM DT0` and `CLES DT0` at fixed Li calibration still shifts $Y_s$ by $+1.40\%$, comparable to the $1.16\%$ shift from $15\%$ diffusion uncertainty).

### Mathematical explanation & how it was addressed
- **Metric-invariant whitened geometric proof & Sherman–Morrison identity (`verify.py` Section 2):** In the proper, basis-invariant $\chi^2$-whitened nullspace metric $\mathbf{C}_{N,0}^{-1} = (\mathbf{N}\mathbf{C}_0\mathbf{N}^T)^{-1}$ (verified invariant under $\mathbf{N}\mapsto\mathbf{Q}_\perp$ to $< 10^{-14}$), the fiducial CLES $D_R$ mixing shift $\Delta\ln\mathbf{q}_{\mathrm{TM}}$ and microscopic diffusion reduction $-\mathbf{a}_{\mathrm{diff}}$ have **$\cos\theta_{\mathbf{C}_{N,0}^{-1}} = 0.99957$** (and **$\ge 0.99944$ across all six published mixing prescriptions**; whitened 5D $0.9916$; raw unweighted reference $0.9954$ in $\mathbf{N}$ / $0.9965$ in 5D), equivalent to a $-29.8\%$ effective diffusion reduction ($\Delta\ln\mathrm{diffu}_{\mathrm{eff}} = -0.3532$; $-27.3\%$ unweighted). By the exact Sherman–Morrison rank-1 update, adding `diff_err = 15%` reduces AG26 NSSM $\chi^2_{\min}$ by exactly $\Delta\chi^2 = -3.971$ ($10.623\to 6.651$, optimal $+1.36\sigma$ diffusion pull), while leaving SSM fits (whose $\mathcal{I}_{YRB}$ residual is already $\approx 0$) virtually unchanged.
- **100% consistent error budget across `verify.py` and `SOLUTION.md`:** Applied `diff_err = 15%` identically to both SSMs and NSSMs across Results 3, 4, 5, 6, and 7 (while reporting fixed-diffusion `0%` and Vinyoles+17's $7.5\%$ half-difference for sensitivity), reported the complete range across **all six mixing prescriptions** (`B24_OPAL_DR`, `B24_OPLIB_DR`, `B23_OP_DTR`, `B23_OP_DT5`, `LSM_diff072`, `LSM_diff060`), and added the empirical 4-CLES mixing-prescription covariance $\mathbf{C}_{\mathrm{TM},4}$.
- **Old vs. new numbers (reproducing reviewer's exact checks):**

| Quantity (`GG24 + BA04`, fiducial CLES $D_R$ NSSM) | Old (`d=0%` in NSSM, `d=15%` in SSM) | **New (consistent `d=15%` in BOTH)** | **New 6-prescription range (`d=15%`)** | **New (`d=15%` + 4-CLES $\mathbf{C}_{\mathrm{TM},4}$)** |
|---|---|---|---|---|
| **Result 3: AG26** 2p linear $\chi^2(3\mathrm{d})$ ($p$) | $10.62$ ($0.0140$) | **$6.65$ ($0.0839$)** | **$5.28\text{–}10.36$ ($0.0158\text{–}0.1527$)** | **$6.52$ ($0.0890$)** |
| **Result 3: AAG21** 2p linear $\chi^2(3\mathrm{d})$ ($p$) | $11.80$ ($0.0081$) | **$7.43$ ($0.0595$)** | **$5.98\text{–}11.29$ ($0.0103\text{–}0.1127$)** | **$7.28$ ($0.0636$)** |
| **Result 3: AGSS09met** 2p linear $\chi^2(3\mathrm{d})$ ($p$) | $13.97$ ($0.0029$) | **$8.89$ ($0.0308$)** | **$7.32\text{–}13.00$ ($0.0046\text{–}0.0625$)** | **$8.72$ ($0.0332$)** |
| Result 3: BLP25 / MB22p 2p linear $\chi^2(3\mathrm{d})$ ($p$) | $4.28$ / $4.06$ | **$2.55$ ($0.466$) / $2.13$ ($0.545$)** | $[1.61, 5.12]$ / $[1.15, 4.80]$ | $2.48$ / $2.06$ |
| Result 3 (Borexino-final CNO): AG26 / AAG21 / AGSS09met | $12.06$ / $13.23$ / $15.39$ | **$8.21$ ($0.042$) / $9.02$ ($0.029$) / $10.51$ ($0.015$)** | AG26: $[6.88, 11.90]$ ($p=0.008\text{–}0.076$) | — |
| Result 4: AG26 3p NON-NEG $\chi^2_5(2\mathrm{d})$ / $+\Gamma_1(3\mathrm{d})$ | $6.05$ ($0.049$) / $6.12$ ($0.106$) | **$4.98$ ($0.083$) / $5.06$ ($0.168$)** | — | — |
| **Result 5: AG26** 6-obs `[5+c(0.48)]` `TM_c=0 / d72` | $9.54$ ($0.023$) / $11.30$ ($0.010$) | **$6.14$ ($0.105$) / $6.85$ ($0.077$)** | `TM_c=0`: **$[5.07, 9.04]$ ($p=0.029\text{–}0.167$)** | — |
| **Result 5: AAG21** 6-obs `[5+c(0.48)]` `TM_c=0 / d72` | $10.88$ ($0.012$) / $12.78$ ($0.005$) | **$6.98$ ($0.073$) / $7.75$ ($0.052$)** | — | — |
| **Result 5: AGSS09met** 6-obs `[5+c(0.48)]` `TM_c=0 / d72` | $13.44$ ($0.004$) / $15.59$ ($0.001$) | **$8.56$ ($0.036$) / $9.45$ ($0.024$)** | — | — |
| Result 6: AG26 $Y_s^{\mathrm{pred}}$ $1\sigma$ error & $z_{\mathrm{BA04}}$ | $\pm 0.0047$ ($-1.42\sigma$) | **$\pm 0.0071$ ($-1.06\sigma$)** | $z_{\mathrm{BA04}} \in [-1.70, -0.66]\sigma$ | — |

- **Restated claim:** In `SOLUTION.md` (Result 3 & Derivation §3), we explicitly restate the claim: under a consistent $15\%$ diffusion uncertainty and `GG24 + BA04`, Li/Be mixing nearly doubles low-$Z$ $\chi^2_{\min}$ but produces **moderate tension, NOT a $p < 0.05$ exclusion of AG26 ($p=0.084$) or AAG21 ($p=0.060$)** (only AGSS09met reaches $p=0.031$). Formal $p < 0.05$ breakdown of the 2-parameter degeneracy for AG26/AAG21 holds only if microscopic diffusion error is tightened to $\le 10\%$ (e.g. $7.5\%$ Vinyoles+17 half-difference gives $p=0.030/0.019$; $0\%$ gives $p=0.014/0.008$) or with Borexino-final CNO ($p=0.042/0.029$ at $15\%$ diff).

---

## Request 2: Joint fit across ALL FIVE radii in Section 7B with stated error correlation (or restate exclusion as radius-dependent)

### What was incomplete previously
In Revision 1, `verify.py` Section 7B tested only a single sound-speed radius (`c(0.48 R_sun)`) in the 6-observable fit `[5 global + c(0.48)]` (and with `diff_err = 0%` in NSSMs). As the reviewer correctly pointed out, substituting `c(0.15)` gave AG26 $p = 0.105$, while `c(0.28)` rejected even GS98 ($p = 0.009$).

### How it was addressed
1. **Reproduced and diagnosed all five single-radius 6-observable fits (`verify.py` Section 7B, `SOLUTION.md` Derivation §5B):**
   - Verified the reviewer's exact numbers at `d=0%, TM_c=0`: `c(0.15)` gives AG26 $\chi^2_6 = 6.14$ ($p = 0.105$), and `c(0.28)` gives GS98 $\chi^2_6 = 11.68$ ($p = 0.009$; even GS98 SSM at `d=15%` gives $9.37, p = 0.025$).
   - Diagnosed the physical cause at $r = 0.28\,R_\odot$: every non-opacity nuclear, diffusion, and elemental sound-speed derivative passes through a **radial node** near $r \approx 0.26\text{–}0.30\,R_\odot$, reducing non-opacity model error to $\sigma_{\mathrm{mod}}(0.28) = 0.0283\%$ (total $\sigma = 0.0432\%$ for GS98 vs. B23/SF-III residual $+0.1333\% = +3.1\sigma$), while all three opacity columns are negative ($J_{c5}[2] = (-0.0068, -0.0029, -0.0011)$).
   - Showed that with consistent `diff_err = 15%`, even `c(0.48)` yields AG26 $p = 0.105$ (`TM_c=0`) / $0.077$ (`TM_c=d72`), AAG21 $p = 0.073 / 0.052$, and AGSS09met $p = 0.036 / 0.024$.
2. **Constructed the full 5-radius joint fit (`10 observables = 5 global + all 5 radii`, 7 dof) across SIX explicit, literature-grounded radial inversion-error correlation models (`verify.py` Section 7C, `SOLUTION.md` Derivation §5C):**
   - Directly decomposed Vinyoles et al. (2017, Fig. 3 `fig3.eps`) total inversion errors into BiSON-13 frequency noise ($\sigma_{\mathrm{freq}}$), Degl'Innocenti+97 inversion-parameter error ($\sigma_{\mathrm{param}}$), and 2000-SSM reference-model error ($\sigma_{\mathrm{ref}}$), verified to $2.6\times 10^{-5}\%$.
   - Tested: (i) uncorrelated ($\rho = 0$, Villante et al. 2014 / Vinyoles et al. 2017 / Song et al. 2018 baseline), (ii) exponential $L_c = 0.05\,R_\odot$ (Basu et al. 2009 SOLA averaging-kernel width), (iii) $L_c = 0.15\,R_\odot$, (iv) $L_c = 0.30\,R_\odot$, (v) component-decomposed Vinyoles+17 Fig. 3 (`Freq(L=0.05) + Param(L=0.15) + Ref(R_mod)`), and (vi) constant equicorrelation $\rho = 0.50$.
   - **Old vs. new 5-radius joint fit results (`d=15%`):**
     - Under rigid 3-parameter opacity, **ALL six compositions — including GS98, BLP25, and MB22p — are rejected ($p \le 0.012$) across all 6 radial correlation models** (e.g., $\rho=0$: SSM GS98 $29.69$, AG26 $44.48$; NSSM `TM_c=0` GS98 $19.86$ [$p=0.006$], BLP25 $18.11$ [$p=0.012$], AG26 $34.68$ [$p=1.3\times 10^{-5}$]), and positive correlation monotonically *increases* $\chi^2_{10}$ (driven by Cholesky $w^2 = 16.6$ at the $0.48\to 0.66\,R_\odot$ tachocline step and $w^2 = 6.2$ at the $0.28\,R_\odot$ node, reproducing Vinyoles et al. 2017 §4.1 & Table 2).
     - **What DOES hold robustly across all 5 radii and all 6 correlations:** low-$Z$ NSSMs always select strictly positive $\kappa_b > 0$ (closing the 5-observable $\kappa_b = -\kappa_a$ loophole) and lag high-$Z$ by $\Delta\chi^2_{10} > 14$.
3. **Evaluated Song et al. (2018, §3.2, Eqs. 14–16) GP residual opacity-shape covariance ($L_{\mathrm{GP}} = 0.2$) on BOTH all 5 radii and 4 no-peak radii (`verify.py` Section 7D):**
   - Projecting Song+18's GP opacity prior ($\sigma(T) = 0.02 + 0.05x, L_{\mathrm{GP}} = 0.2$, orthogonal to $(\kappa_a, \kappa_b, \kappa_{\mathrm{loc}})$) through Vinyoles+17 Figs. 7–9 kernels (both the $5\times 5$ sound-speed block and the full $10\times 10$ global+sound-speed matrix retaining $\sigma_{\mathrm{GP,res}}(R_{\mathrm{cz}})=0.30\%$ and its $-0.83$ correlation with $c(0.66\,R_\odot)$) cures the $0.28\,R_\odot$ node artifact (GS98 SSM at $0.28\,R_\odot$ improves from $p = 0.025 \to 0.412$).
   - On **all 5 radii + full $10\times 10$ Song+18 GP** (7 dof, `d=15%`, $\rho=0$ to $L_c=0.15\,R_\odot$): **high-$Z$ SSMs ($p=0.081\text{–}0.107$) and high-$Z$ NSSMs (`TM_c=0`: $p=0.137\text{–}0.179$; GS98/BLP25 `TM_c=d72`: $0.053\text{–}0.061$) pass**, while **all low-$Z$ mixtures fail in BOTH SSM ($p=0.015\text{–}0.017$) and NSSM ($p=0.003\text{–}0.017$)** due to the large $0.66\,R_\odot$ tachocline deficit (with $5\times 5$ block GP, high-$Z$ `TM_c=0` passes at $p=0.112\text{–}0.147$ while SSM/d72 retain marginal $0.66\,R_\odot$ tension even for GS98, $p=0.034\text{–}0.039$).
   - On the **4 no-peak radii + Song+18 GP** (6 dof, dropping $0.66\,R_\odot$ per Vinyoles+17 Table 2 to isolate the bulk radiative interior): **all 6 mixing-free SSMs pass** ($p = 0.10\text{–}0.69$), **all high-$Z$ NSSMs pass cleanly** ($p = 0.34\text{–}0.52$), and **low-$Z$ NSSMs sit in borderline/moderate tension**: AGSS09met $p = 0.027\text{–}0.039$ (`5×5`) / $0.020\text{–}0.032$ (`10×10`), AAG21 $0.038\text{–}0.055$ / $0.028\text{–}0.045$, **AG26 $p = 0.051\text{–}0.072$ (`5×5`) / $0.038\text{–}0.059$ (`10×10`)**.
- **Restated claim:** Explicitly restated Result 5 as **radius- and diffusion-error-dependent** for single-radius 6-observable exclusion, reporting the full 5-radius (rigid and Song+18 GP) and 4-radius no-peak+GP tables transparently rather than claiming an unconditional $p < 0.05$ exclusion of AG26 NSSM.

---

## Request 3: Remove withdrawn "Universal NSSM Helium Floor" from all issue-facing text and `README.md`

### What was stale previously
Both the GitHub issue `#11848` body (`Which open part does this address?`, `Earlier submissions this builds on`, and truncated `Result`) and the repository `PC-000067/README.md` still retained Revision 0 wording claiming a *"Universal NSSM Helium Floor"* ($Y_s \ge 0.2568$, $Y_s \ge 0.2582$ for MB22p), the withdrawn Villante (2010) $-1.49\%$ / $\ge 10\sigma$ claim, and stale author initials (`V. Sandron`).

### How it was addressed
- Audited and rewrote `SOLUTION.md` (with `## Result` kept to **3,135 chars** `< 3,200`, `## Which open part` **1,407 chars** `< 1,500`, and `## Comparison with known results` **2,192 chars** `< 2,400` so nothing is truncated on GitHub), replaced `README.md` cleanly in byte-for-byte sync with `SOLUTION.md`, and verified **zero** occurrences of `"Universal NSSM Helium Floor"`, `"helium floor"`, `"universal lower bound"`, `"Ys >= 0.2568"`, `"0.2582"`, `"V. Sandron"`, or `"Chen, Y."` in `SOLUTION.md`, `README.md`, and `verify.py`.
- Audited all entries in `## Sources` via arXiv API: fixed `Chen, Y.` $\to$ `Chen, X.` (`arXiv:2410.16086`), fixed the swapped Villante & Serenelli (2020/2021) venues (`arXiv:2101.03077` is *Front. Astron. Space Sci.* 7, 618356; `arXiv:2004.06365` is *Proc. 5th Int. Solar Neutrino Conf.*), restored 5th author `R. Scuflaire` on Sandron et al. (2026, A&A 710, A270), removed 3 uncited orphan references (`Appel+22`, `Kunitomo+22`, `Sandron+26b`), and verified all 28 remaining sources are explicitly cited in the text.

---

## Updated GitHub Issue & Repository Fields (Ready to Paste for Issue #11848)

### Title
```text
[PC-67] Partial result: Linear-solar-model predictions for AG26/BLP25, opacity-nullspace and consistent-error NSSM audit, and 5-radius sound-speed joint fits
```

### Claim
```text
partial result
```

### Which open part does this address?
```markdown
PC-67 asks which composition and model inputs (such as opacities) simultaneously reconcile solar spectroscopy and helioseismology—restated as open in Solar Fusion III (Acharya+25, §II.A.1) and the NSAC 2023 Long Range Plan (Ch. 5.2).

Within a calibrated LSM cross-checked against GARSTEC and CLES, this work addresses the **multi-observable inversion and opacity–composition–mixing degeneracy**:
1. First B23-SFIII SSM predictions for **BLP25** and **AG26**.
2. Exact 3D opacity left nullspace and basis-invariant $\mathbf{C}_{N,0}^{-1}$-whitened proof that Li/Be mixing is $\ge 99.94\%$ collinear ($99.96\%$ fiducial) with diffusion reduction—showing under consistent $15\%$ diffusion error + 6-prescription spread that mixing puts low-$Z$ 2p fits in moderate tension (AG26 $p=0.084$, AAG21 $0.060$; $p<0.05$ only at $\sigma_{\mathrm{diff}}\le 10\%$ or Borexino-final CNO)—plus joint non-negative 3p opacity fits with single- and 5-radius BiSON-13 sound speed across 6 radial correlations and Song+18 GP opacity (all-5 and 4 no-peak radii).
3. Uncertainty-propagated Helium–${}^8\mathrm{B}$ scaling (not a composition-independent floor), $+6.02\%$ NSSM CNO-meter shift, and viable Pathways I (AG26) & II (BLP25).

**Open (`partial result`):** separating Pathways I vs II, nonlinear NSSM modeling of the $0.65\text{–}0.70\,R_\odot$ tachocline peak, and tighter opacity, diffusion, and $S_{114}$/CNO errors.
```

### Earlier submissions this builds on
```markdown
- **Prior Physics Commons submissions:** None beyond issue `#11848`, of which this is revision round 2.
- **Mixing-free SSM opacity–composition fits** (Villante 2010; Villante et al. 2014; Vinyoles et al. 2017; Song et al. 2018; Villante & Serenelli 2020, 2021): Established that linear opacity tilts reconcile low-$Z$ SSMs globally (reproduced here: AG26 SSM $\chi^2_{\min}(3\mathrm{d}) = 3.44, p = 0.329$), while correlated sound-speed model errors cause rigid parametric opacities to fail even GS98 unless the $0.65\text{–}0.70\,R_\odot$ tachocline peak is excluded (Vinyoles+17) or GP opacity-shape freedom is added (Song+18).
- **Non-standard mixing, localized BCZ opacity, and recent abundances** (Magg et al. 2022; Buldgen et al. 2023–2026; GG24; Chen, X. et al. 2024/2025; Deal et al. 2025; BLP25; Kunitomo et al. 2025; Hoppe et al. 2025; Sandron et al. 2026; AG26): Evaluated discrete models for AAG21/MB22p, finding that Li/Be mixing raises $Y_s$ by $+0.007\text{–}0.010$ and depresses ${}^8\mathrm{B}$/CNO fluxes, direct $\Gamma_1$ favors $(Z/X)_{\mathrm{seis}}=0.0187\pm 0.0012$, and atomic-diffusion formalisms still shift NSSM $Y_s$ by $\sim 1.4\%$ (Deal+25).
- **What is new here:** (1) First B23-SFIII SSM predictions for **AG26** and **BLP25** ($\le 0.28\%/0.43\%$ anchor-invariant); (2) Exact 3D left-nullspace projection theorem and basis-invariant $\mathbf{C}_{N,0}^{-1}$-whitened proof that all 6 Li/Be mixing prescriptions are $\ge 99.94\%$ collinear ($99.96\%$ fiducial) with microscopic diffusion reduction—showing that under consistent $15\%$ diffusion error, mixing shifts AG26/AAG21 into moderate tension ($p = 0.084/0.060$ on GG24+BA04, vs. $p < 0.05$ only at $\le 10\%$ diff. or Borexino-final CNO); (3) Single-radius and full 5-radius BiSON-13 sound-speed joint fits across six radial correlations plus Song+18 GP (both all-5 full $10\times 10$ and 4 no-peak radii), proving single-radius exclusion is radius/diffusion-dependent while the full 5-radius profile closes $\kappa_b < 0$; (4) Uncertainty-propagated Helium–${}^8\mathrm{B}$ scaling (not a lower bound), $+6.02\%$ NSSM CNO-meter shift, and quantitative coordinates for Pathways I (AG26) and II (BLP25).
```

### Result
```markdown
We audit GS98, AGSS09met, AAG21, MB22p, BLP25, and AG26 via the Linear Solar Model (SFIII, GG24/Borexino, Γ₁, BiSON-13, Li/Be mixing) with a **consistent 15% diffusion error** (Vinyoles et al. 2017) in both SSMs & NSSMs:

1. **First B23-SFIII SSM predictions** (anchor diff ≤ 0.28%/0.43%): **AG26** (Z/X = 0.0191): ⁷Be = 4.534×10⁹, ⁸B = 4.341×10⁶, CNO = 3.941×10⁸, Y_s = 0.2351, R_cz = 0.7180; **BLP25** (0.0216): 4.857×10⁹, 5.041×10⁶, 4.863×10⁸, 0.2436, 0.7126.
2. **Exact 3D nullspace & whitened mixing–diffusion collinearity:** On (⁷Be, ⁸B, CNO, Y_s, R_cz), N J_κ = 0 (rank 3) gives χ²_min = (Ny)^T (N C N^T)^{-1} (Ny) (exact to 1.8×10⁻¹⁵). In the basis-invariant C_{N,0}^{-1}-whitened metric, all 6 mixing prescriptions are **≥99.94% collinear** with diffusion reduction (fiducial cos θ_w = 0.9996, −29.8% eff. diff.; Sherman–Morrison Δχ² = −3.97 on AG26 at 15% diff.; raw N: 0.9954, −27.3%).
3. **Consistent 2p linear opacity fits (restated):** With 15% diff. error in both SSM & NSSM (GG24+BA04, 3 dof), mixing shifts low-Z χ²_min from 3.44→6.65 (p = 0.084, AG26), 3.93→7.43 (p = 0.060, AAG21), and 4.86→8.89 (p = 0.031, AGSS09met), spanning 5.28–10.36 (AG26) and 5.98–11.29 (AAG21) across 6 prescriptions (6.52/7.28 with 4-CLES cov.). **Mixing induces moderate tension, not p < 0.05 exclusion of AG26/AAG21 at 15% diff**; p < 0.05 needs σ_diff ≤ 10% (0%: 10.62/11.80) or Borexino-final CNO (8.21/9.02, p = 0.042/0.029).
4. **3p non-negative opacity (5 obs):** κ_a ≥ 0, κ_a + κ_b ≥ 0, κ_loc ≥ 0 hits κ_b = −κ_a, giving AG26 χ²_5(2d) = 4.98 (p = 0.083; 6.05 at 0%) and +Γ₁(3d): p = 0.079–0.243 (> 0.05 for all 5 mixtures).
5. **Single- & 5-radius sound-speed fits (restated):** AG26 linear fits cut RMS₅ (0.30%→0.21–0.24%), while κ_b = −κ_a worsens c(0.48) by +3.7–5.0σ. **Single-radius exclusion is radius- & diff.-dependent**: at 0% diff, c(0.15) gives AG26 p = 0.105 and c(0.28) rejects GS98 (p = 0.009, node σ_mod = 0.028%); at 15% diff, c(0.48) gives AG26 p = 0.105/0.077. Across **all 5 radii** (7 dof, 6 radial correlations), rigid 3p opacity rejects **all** mixtures incl. GS98 (p ≤ 0.012) while closing κ_b < 0 (Δχ²₁₀ > 14). With **Song+18 GP** (L_GP = 0.2, 15% diff): on **all 5 radii** (full 10×10 GP), high-Z passes (SSM p = 0.08–0.11, NSSM 0.14–0.18 at TM_c=0) while low-Z fails in SSM & NSSM (p = 0.003–0.017) via the 0.66 tachocline peak; on **4 no-peak radii** (6 dof), all 6 SSMs pass (0.10–0.69), high-Z NSSMs pass (0.34–0.52), and low-Z NSSMs sit borderline (AG26 p = 0.051–0.072 [5×5] / 0.038–0.059 [10×10]).
6. **Helium–⁸B scaling:** AG26 predicts Y_s = 0.2568 ± 0.0071 (15% diff; ±0.0047 at 0%), 0.2534 (κ_b = −κ_a), 0.2511 (−10% ⁸B), spanning 0.2536–0.2619 across 6 prescriptions (−1.06σ vs. BA04, +0.09σ vs. Buldgen+26).
7. **CNO meter & pathways:** Mixing raises opacity-free N_CN by +6.02% to (5.29 ± 0.82)×10⁻⁴ (+2.14σ vs. AG26). Viable (χ²/dof ≲ 1): **Pathway I** (AG26 + mixing + BCZ/core opacity + higher Y_s + Chen+24 S₁₁₄ / Hoppe+25 C / +5% accretion: χ²₅ = 0.38–2.18; 9-obs+GP p = 0.226) and **Pathway II** (BLP25 + mixing: χ²₆+Γ₁ = 4.03, p = 0.402; 9-obs+GP+Γ₁ p = 0.339; 10-obs+GP+Γ₁ p = 0.146).
```
