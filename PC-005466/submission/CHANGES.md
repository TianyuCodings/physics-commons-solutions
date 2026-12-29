# Revision Changelog for PC-005466 (Issue #11806)

This document summarizes how each reviewer request on [issue #11806](https://github.com/OpenRSI-Foundation/physics-commons/issues/11806) (`<!-- pc-intake:revision-1 -->`) has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: Withdraw or redo the Hall-based exclusion of WL + EEI (Sec. 2.2–2.3)

### Reviewer critique
The previously claimed bound $0 \le \gamma_H \le 2$ ($2\mu_H \le S_{\rm Hall} \le 0$) fails in a two-band electron–hole conductor because weak localization (WL) acting preferentially on the hole band gives a *positive* conductivity-space Hall slope ($S_{\rm Hall} > 0$, $\gamma_H > 2$). Explicitly, using $\mu_h = 10.4\,\mathrm{cm^2/Vs}$, $\mu_e = 19.9\,\mathrm{cm^2/Vs}$, and $\sigma_e = 2500\,\mathrm{S/cm}$, splitting the Stage 1 conductivity drop equally between hole-band WL and Altshuler–Aronov EEI gives $S_{\rm Hall} \approx +10.4\,\mathrm{cm^2/Vs}$ and $\gamma_H \approx 4$. Conclusions relying on that bound—including unique identification of correlation-driven hole suppression—either require independent quantitative support (e.g., from magnetoresistance) or must be stated as not established.

### Exact revisions made
1. **Withdrew the erroneous single-band bound $0 \le \gamma_H \le 2$** throughout the Result, Derivation (Sec. 2.2–2.3), Verification, and Comparison sections of `SOLUTION.md`.
2. **Derived the exact multiband WL + EEI Hall formula** (`SOLUTION.md` Eqs. 9–10; `verify.py` Part B3):
   - Band-by-band Altshuler–Aronov EEI preserves $\delta(\sigma_{xy,\alpha}/B)^{\rm EEI} = 0$, so **pure EEI** still universally satisfies $S_{\rm Hall}^{\rm EEI} = 0, \gamma_H^{\rm EEI} = 2$.
   - Band-by-band WL preserves the *single-band* Hall coefficient ($\delta R_{H,\alpha}^{\rm WL} = 0 \implies \delta(\sigma_{xy,h}/B)^{\rm WL} = +2\mu_h\delta\sigma_h^{\rm WL}$ and $\delta(\sigma_{xy,e}/B)^{\rm WL} = -2\mu_e\delta\sigma_e^{\rm WL}$), yielding the exact two-band range
     $$S_{\rm Hall}^{\rm WL+EEI} = 2 w_h\mu_h - 2 w_e\mu_e \in [-2\mu_e,\; +2\mu_h], \qquad \gamma_H^{\rm WL+EEI} = 2 + \frac{2 w_h\mu_h - 2 w_e\mu_e}{|\mu_H|}.$$
3. **Explicitly verified the reviewer's counterexample in `SOLUTION.md` (Sec. 2.3) and `verify.py` (Part B3)**:
   - With $\mu_h = 10.37$, $\mu_e = 19.86\,\mathrm{cm^2/Vs}$, $\sigma_e = 2500\,\mathrm{S/cm}$, splitting the Stage 1 drop ($\Delta\sigma_1 = 800.5\,\mathrm{S/cm}$) 50/50 between hole-band WL ($w_h = 0.50$) and EEI ($w_{\rm EEI} = 0.50$) gives:
     - First-order linearized: $S_{\rm Hall} = +10.37\,\mathrm{cm^2/Vs}$, $\gamma_H = 4.02 \pm 0.07$ ($40\,\mathrm{K}$ instantaneous $\gamma_H = 4.58$).
     - Exact finite-$R_{H,h}$ evolution: $S_{\rm Hall} = +9.63\,\mathrm{cm^2/Vs}$, $\gamma_H = 3.89 \pm 0.08$ at $w_h = 0.50$, and $S_{\rm Hall} = +10.34\,\mathrm{cm^2/Vs}$, $\gamma_H = 4.01 \pm 0.09$ at $w_h = 0.54$ (matching observed $+10.37 \pm 1.24$ and $4.05 \pm 0.32$).
4. **Added an independent quantitative MR and conductance-amplitude audit of Stage 1 ($8\text{--}40\,\mathrm{K}, B = 14\,\mathrm{T}$)** (`SOLUTION.md` Sec. 2.3; `verify.py` Part B4):
   - **What IS excluded**: Single coherent 2D slab WL+EEI ($N_{\rm eff} = 1$, requiring $C_{\rm slab} = 20.09 \gg 2\text{--}3$); pure EEI ($S_{\rm Hall} = 0$); equal-fraction multiband WL ($S_{\rm Hall} = 2\mu_H < 0$); pure electron-band WL and non-AHE electron-pocket scattering ($S_{\rm Hall} = -2\mu_e < 0$); and low-$T_K$ ($T_K \approx 5\,\mathrm{K}$) Kondo skew-scattering AHE ($35\text{--}46\%$ predicted Brillouin curvature at $14\,\mathrm{T}$ vs. linear $\rho_{yx}(B)$).
   - **What is NOT excluded (honest scope narrowing)**: For $N_{\rm eff} \approx 15$ decoupled $\mathrm{NiO}_2$ planes ($\tilde{F}_\sigma \le 0.441$ for a 50/50 split; max positive 2D Zeeman EEI MR $+0.77\%$ at $8\,\mathrm{K}, 14\,\mathrm{T}$ via exact Lee–Ramakrishnan $g_2(2.35) = 0.420$), solving the self-consistent AAK Nyquist equation at $g_\square = k_F\ell_h = 1.71$ ($\sigma_h = 2000\,\mathrm{S/cm}$) with ARPES-consistent correlated $v_F = 1\times 10^5\,\mathrm{m/s}$ gives $B_{\phi,N}(8\,\mathrm{K}) = 5.97\,\mathrm{T}$, orbital WL MR $= -1.23\%$, and net MR $= -0.45\%$—matching the observed $-0.49\%$! Generally any $B_\phi(8\,\mathrm{K}) \ge 2.4\text{--}4.4\,\mathrm{T}$ ($L_\phi(40\,\mathrm{K}) \le 1.6\text{--}2.7\,\mathrm{nm} > \ell_h = 0.26\text{--}0.36\,\mathrm{nm}$) satisfies the $14\,\mathrm{T}$ bound.
   - **Conclusion narrowed**: Unique identification of correlation-driven hole suppression over decoupled-plane hole-band WL + EEI in Stage 1 is now explicitly stated as **not established** by existing $B \le 14\,\mathrm{T}$ transport data; Hall data establish only that the Stage 1 conductivity drop resides primarily in the Ni $3d_{x^2-y^2}$ hole channel. (The exact algebraic audit of Lee et al. SI Table S2, the empirical Stage 1/Stage 2 sign reversal at $8\,\mathrm{K}$, and the Shao et al. thickness/anisotropic-MR audit remain intact, with Shao's affine $\sigma_{xy}^{\rm AHE}(\sigma_{xx})$ intercept noted as compatible with hole-band mechanisms generally rather than uniquely hole-density loss.)

---

## Reviewer Request 2: Restate $f_{\rm int} = 0.080 \pm 0.027$ as model-conditional; audit zero-intercept power law and $x = 0.075$ two-film solve

### Reviewer critique
The clean-limit upturn $f_{\rm int} = 0.080 \pm 0.027$ (title and Part 1) must be restated as conditional on assuming the same additive conductance drop $\Delta\sigma_{\rm dis}$ in every film, unless discriminating data are provided: a zero-intercept form $u = a\rho_0^b$ ($b \approx 0.5$) fits the same 24 points about equally well ($\Delta\mathrm{AICc} \approx 0.4$), so the data do not establish that a finite upturn survives as disorder vanishes. Likewise, the $x = 0.075$ value solves two unknowns from two films and tests nothing.

### Exact revisions made
1. **Updated Title, Result, Which open part, Derivation (Sec. 1), Verification, and Comparison**:
   - **Old title**: implied an unconditional finite clean-limit fractional upturn `0.080 +/- 0.027`.
   - **New title**: `Doping and Disorder Dependence of the Resistivity Upturn in Nd_{1-x}Sr_xNiO_2 Films: Model-Conditional Disorder Scaling, Multiband Hall–MR Constraints, and Overdoped Coexistence Budget (PC-005466)`.
   - Explicitly restated $f_{\rm int} = 0.080 \pm 0.027$ ($\Delta\sigma_{\rm dis} = 248 \pm 48\,\mathrm{S/cm}$) as **strictly conditional on assuming the same film-independent additive conductance drop $\Delta\sigma_{\rm dis}$ across all 24 films (Model M4)**, noting that the nested $F$-test ($F = 7.94, p = 0.010$) rejects only the uniform-$\Delta\sigma_{\rm dis}$ zero-intercept model M3.
2. **Added direct AICc, BIC, and residual comparison against zero-intercept power laws in `SOLUTION.md` (Sec. 1) and `verify.py` (Part A)**:
   - **M4 ($f_{\rm int}$ + uniform $\Delta\sigma_{\rm dis}$, $k = 2$)**: $\mathrm{RSS} = 0.05316$, $s_{\rm res} = 0.0492$, $\mathrm{AICc} = -139.50$, $\mathrm{BIC} = -137.17$.
   - **M7 (Zero-intercept $u = a\rho_0^b$, $k = 2$)**: $a = 0.2648 \pm 0.0122$, $b = 0.5347 \pm 0.0823$, $\mathrm{RSS} = 0.05407$, $s_{\rm res} = 0.0496$, $\mathrm{AICc} = -139.09$, $\mathrm{BIC} = -136.76$ (**$\Delta\mathrm{AICc} = +0.41$, $\Delta\mathrm{BIC} = +0.41$** across all 24 films; $+0.59$ on STO non-SC $N = 13$; $+0.55$ on all 20 STO films).
   - **M9 (Bounded saturating zero-intercept $u = a\rho_0^b/(1 + a\rho_0^b)$, $k = 2$)**: $a = 0.364 \pm 0.024$, $b = 0.692 \pm 0.112$, $\mathrm{RSS} = 0.05559$, $\mathrm{AICc} = -138.43$ ($\Delta\mathrm{AICc} = +1.08$).
   - **Explicit clean-limit conclusion**: Current $x = 0$ data **do not establish** whether a finite upturn survives as $\rho_0 \to 0$. Quantified the discrimination gap: at the cleanest film ($\rho_0 = 0.192\,\mathrm{m\Omega\,cm}$), $u_{\rm M4} - u_{\rm M7} = +0.0122 = 0.25\,s_{\rm res}$; reaching $1\,s_{\rm res}$ separation requires $\rho_0 \le 0.024\,\mathrm{m\Omega\,cm}$.
3. **Retracted the $x = 0.075$ two-film extrapolation as a test**:
   - Explicitly stated in Result, Derivation (Sec. 1), and `verify.py` (Part A) that solving M4 from the two $x = 0.075$ films (1 LSAT, 1 STO) in `2203.02580` Fig. 2e has **zero degrees of freedom ($\mathrm{dof} = 0$)** and tests nothing: both M4 ($f_{\rm int} = 0.239, \Delta\sigma_{\rm dis} = 83\,\mathrm{S/cm}$) and zero-intercept M7 ($a = 0.300, b = 0.119$) fit the two films with identically zero residual, and the two substrates also differ in epitaxial strain. Only the raw empirical contrast ($3.44\times$ larger $\Delta\sigma$ in the $4.1\times$ cleaner LSAT film at similar $T_{\rm upturn}$) is retained as an observation.

---

## Additional Quality & Citation Hygiene Improvements
- **Part C robustness check**: Added explicit $(v_F, k_F)$ sensitivity checks ($v_F \in [1, 4]\times 10^5\,\mathrm{m/s}$, $k_F \in [0.50, 0.80]\,\text{\AA}^{-1} \implies$ minimum $1\,\mathrm{K}$ magnetic share $53.5\text{--}66.1\%$) and a two-channel $\alpha = 2$ check ($\ge 20\%$ magnetic share) to confirm that the overdoped coexistence quantification remains solid.
- **Citation hygiene**: Pruned all citations that were not directly opened and verified in this revision, retaining strictly the 10 opened primary sources with exact URLs and arXiv IDs/DOIs (and explicitly flagging the 2 paywalled abstracts).
