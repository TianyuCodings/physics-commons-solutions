# Summary of Changes Addressing Review Comments on Issue #12760 (PC-002427)

Every requested revision from Comment #2 on GitHub Issue `#12760` (`OpenRSI-Foundation/physics-commons`) has been addressed in full in `SOLUTION.md` and `verify.py`.

---

## Request 1: Conditional logarithmic-overlap theorem & withdrawal of DNS constant-ridge confirmation

**Reviewer request:**
> 1. Please state the logarithmic-overlap result as conditional on the assumed closure and on an assumed nonzero limit of S_inf as Lambda goes to 0, and withdraw the claim that the DNS confirms a constant ridge in that limit: the 0.4-2.5% constancy is at fixed lambda+ of about 455-1818, which does not probe large lambda+, while the outer-station array in verify.py (lambda/R about 0.91, never used) rises from 1.34 to 2.17 with Re_tau and the Re_tau=12055 ridge varies from 1.36 to 1.82 over lambda/R=0.075-0.30.

**Before:**
- `SOLUTION.md` Sec. 1.2 & Result Item 1 stated the CBS logarithmic-overlap result without explicitly flagging it as conditional on the assumed spectral closure and assumed nonzero limit $S_\infty(0^+) > 0$, and claimed *"Direct DNS confirmation on Pirozzoli (2024) pipe azimuthal spectra"* based solely on fixed-inner $y_e^+ = 50, 100, 200$ ($0.43\%\text{--}2.46\%$ relative standard deviation).
- `verify.py` defined `PIRO_RIDGE_OUTER_01` ($\Lambda = \lambda/R \approx 0.909$) at line 142 but never referenced or analyzed it, and did not report the ridge variation along $\Lambda = 0.075\text{--}0.30$ at $Re_\tau = 12{,}055$.

**After:**
- **Theorem 1B** (`SOLUTION.md` Result Item 1, Sec. 1.2, and Which open part) is now explicitly stated as **conditional on** (i) Bradshaw's continuous Stokes-layer spectral closure (H1)–(H3) AND (ii) an **assumed** finite nonzero limit $S_\infty(0^+) = \lim_{\Lambda \to 0^+} \lim_{Re_\tau \to \infty} S_{\mathrm{ridge}}(\Lambda Re_\tau, \Lambda) = S_0 > 0$.
- The claim that Pirozzoli's (2024) pipe DNS confirms a constant ridge in the PC-2427 double limit ($\lambda^+ \to \infty$ followed by $\Lambda \to 0^+$) is **explicitly withdrawn**.
- **Sec. 1.3 & `verify.py` `[1C]`** now analyze **all** DNS ridge arrays (with zero unused arrays):
  - Fixed inner stations $y_e^+ = 50, 100, 200, 400$ ($\lambda^+ = 454.5, 909.1, 1818.2, 3636.4$): explicitly noted as probing $\Lambda \to 0$ at **fixed moderate $\lambda^+$**, not large $\lambda^+$ (rel. std $1.50\%, 0.43\%, 2.46\%, 0.92\%$).
  - Fixed outer station `PIRO_RIDGE_OUTER_01` ($Y_e = 0.10, \Lambda = 0.909$, $\lambda^+ = 451 \to 10{,}959$): actively analyzed and asserted to **rise** from $1.340$ ($Re_\tau = 496$) to $2.166$ ($Re_\tau = 12{,}055$) ($+61.7\%$ overall; $+7.3\%$ from $6006$ to $12{,}055$), alongside `PIRO_RIDGE_OUTER_02_03` at $Y_e = 0.20, 0.30$ ($1.735 \to 1.422$ and $1.099 \to 0.992$).
  - Along the $Re_\tau = 12{,}055$ ridge (`PIRO12K_FIXED_LAM` & $y$-cuts): over $\Lambda = 0.075\text{--}0.30$ ($\lambda^+ = 902\text{--}3607$), $S_{\mathrm{ridge}}$ **rises from $1.355$ to $1.817$** ($+34.1\%$, local log-log slope $+0.2117$; y-cut values $1.346 \to 1.809$, slope $+0.2134$), continuing to $2.164\text{--}2.166$ at $\Lambda \approx 0.90\text{--}0.91$.
  - Matched-$\Lambda$ cross-$Re_\tau$ check ($Re_\tau = 6006 \to 12{,}055$ at $\Lambda = 0.0755, 0.1511, 0.3022, 0.9091$): $S_{\mathrm{ridge}}$ shifts by $-3.2\%, +13.3\%, +10.7\%, +7.3\%$, showing quantitatively that DNS up to $Re_\tau = 12{,}055$ has not converged to a small-$\Lambda$ plateau and leaves $S_\infty(0^+) > 0$ vs. $S_\infty(\Lambda) \sim c\Lambda^\gamma \to 0$ unresolved.

---

## Request 2: Honest parameter/input accounting for CBS profile comparison & cross-$Re_\tau$ tests

**Reviewer request:**
> 2. Please correct the claim that the profile comparison eliminates alpha, A and D as fitted inputs: the CBS curve in verify.py replaces D with the measured DNS Region IV integral of the same Re_tau=12055 case being predicted (I_IV_dns=3.038295), and also uses Region I and III formulas and S0 from Pirozzoli-Hwang, so it is not an independent test.

**Before:**
- `SOLUTION.md` and `verify.py` claimed CBS *"eliminated three fitted parameters ($\alpha, A, D$)"* (`zero fitted alpha, A, D`) while plugging Case G's own in-sample measured `I_IV_dns = 3.038295` into Region IV and reusing PH26's Region I, Region III, and $S_0 = p(1) = 1.60$.

**After:**
- The claim that CBS eliminates $\alpha, A, D$ or provides an independent parameter-free prediction of $Re_\tau = 12{,}055$ is **explicitly withdrawn**.
- **Sec. 1.3(4) & `verify.py` `[1D]`** give an exact input audit:
  - *Shared PH26-calibrated inputs:* Region I (`0.129, 14.8, 94.4, 0.86`), Region III (`A_III = 4.8, q = 1/3`, which also fixes $S_0 = p(1) = 1.60$), and cutoffs ($\beta = 0.11, \lambda_s^+ = 400, \lambda_\ell/R = 0.50$).
  - *Eliminated relative to PH26:* **2** empirical Region II power-law parameters ($A = 3.37, \alpha = 0.18$).
  - *Replaced (not eliminated) relative to PH26:* **1** Region IV amplitude parameter ($D = 0.025$) is **replaced** by **1** outer Region IV integral $I_{\mathrm{IV}}(0.10)$.
- **Separate in-sample vs. cross-$Re_\tau$ tests** (using exact $I_{\mathrm{IV}}(0.10)$ extracted directly from primary Pirozzoli spectra across Cases B–G: `2.1213, 2.1647, 2.5644, 2.9732, 3.0303, 3.0383`):
  - Case G ($Re_\tau = 12{,}055$, $y^+ = 15\text{--}1205$):
    - CBS **in-sample** ($I_{\mathrm{IV,G}} = 3.0383$, DNS $F$): RMSE $= 0.2077$ (explicitly flagged as in-sample).
    - CBS **cross-$Re_\tau$** from Case F ($I_{\mathrm{IV,F}} = 3.0303$, DNS $F$): RMSE $= 0.2062$ (Region IV at $y^+ = 15$: $1.1025$ vs. DNS $1.0681$, $+3.2\%$).
    - CBS **cross-$Re_\tau$** from Case E ($I_{\mathrm{IV,E}} = 2.9732$, DNS $F$): RMSE $= 0.1996$.
    - CBS **cross-$Re_\tau$** from Case F ($I_{\mathrm{IV,F}} = 3.0303$, analytical log-law $F_{\log}$ on $y^+ \ge 50$): RMSE $= 0.2368$.
    - PH26 ($A = 3.37, \alpha = 0.18, D = 0.025$): RMSE $= 0.1588$.
  - Case F ($Re_\tau = 6006$, $y^+ = 15\text{--}601$): CBS($I_{\mathrm{IV,E}}$) RMSE $= 0.1921$, CBS($I_{\mathrm{IV,F}}$, in-sample) $= 0.1997$, PH26 $= 0.1387$.
  - Explicitly noted that because Region I, Region III, and $S_0 = 1.60$ are shared with PH26, even the cross-$Re_\tau$ checks test **conditional structural consistency** of the Region II + IV closure, not an independent prediction of the full profile.

---

## Request 3: Rigorous correction of Theorem 4 (exact two-state Law of Total Variance, $>1$ ratios, and dominance range)

**Reviewer request:**
> 3. Please correct Theorem 4: the lower bound is not model-free because it assumes no velocity fluctuation in the non-turbulent state, your own table gives a jump variance of 1.03 and 1.39 times the total variance at y/delta99=0.90 and 1.00 with the borrowed intermittency fit (which is impossible for this decomposition), and the jump term is only 2-11% of the variance at y/delta99=0.5-0.6 although the text says it dominates for Y above about 0.5.

**Before:**
- `SOLUTION.md` Sec. 4.1 assumed a quiescent constant free-stream state ($U|_{I=0} \equiv U_\infty$, zero fluctuation), called $\gamma_I(Y) \ge (U_\infty^+ - U^+)^2 / [(U_\infty^+ - U^+)^2 + M_1(Y)]$ a *"model-free exact lower bound"*, and stated *"For $Y \gtrsim 0.5$, this jump term dominates $M_1$"*.
- `verify.py` printed `JumpVar/M1 = 1.0321` at $y/\delta_{99} = 0.901$ and `1.3929` at $y/\delta_{99} = 1.003$ using Chauhan et al.'s (2014) borrowed $\delta_c = 1.25\delta_{99}$ fit without flagging that $>1$ is mathematically impossible for the decomposition, while also printing `0.0234` ($2.3\%$) at $y/\delta_{99} = 0.499$ and `0.1087` ($10.9\%$) at $y/\delta_{99} = 0.598$.

**After:**
- **Exact, truly model-free derivation (`SOLUTION.md` Sec. 4.1, Eqs. 13–15):** Retains both arbitrary non-turbulent fluctuations $u'_{NT}$ ($\sigma_{NT}^{+2} \ge 0$) and arbitrary conditional non-turbulent mean $U_{NT}^+(Y)$:
  $$M_1(Y) = \gamma_I\,\sigma_T^{+2} + (1-\gamma_I)\,\sigma_{NT}^{+2} + \frac{1-\gamma_I}{\gamma_I}(U_{NT}^+ - U^+)^2, \qquad \frac{V_{\mathrm{jump}}}{M_1} \le 1 - \frac{(1-\gamma_I)\sigma_{NT}^{+2}}{M_1} \le 1.$$
  - The truly model-free bound involves the unknown conditional mean $U_{NT}^+(Y)$: $\gamma_I(Y) \ge (U_{NT}^+ - U^+)^2 / [(U_{NT}^+ - U^+)^2 + M_1]$.
  - The label *"model-free"* is **withdrawn** for $\gamma_{I,\min}^{(\infty)} = (U_\infty^+ - U^+)^2 / [(U_\infty^+ - U^+)^2 + M_1]$ and for the zero-$u'_{NT}$ moment formula: both are explicitly stated as **conditional on the quiescent-freestream model** ($U_{NT}^+(Y) = U_\infty^+$, plus $u'_{NT} \equiv 0$ for $q \ge 2$).
- **Direct DNS evidence of non-turbulent fluctuations and mean defect (`verify.py` `[4A]`):**
  - From Sillero et al. (2013) `Re_theta.6500.prof`, irrotational velocity fluctuations remain finite far into the free stream: $u_{\mathrm{rms}}^+ = 0.0810, 0.0651, 0.0423$ ($v_{\mathrm{rms}}^+ = 0.0924, 0.0704, 0.0360$) at $y/\delta_{99} = 1.402, 1.500, 1.797$ where vorticity RMS has fallen by $170\times\text{--}15{,}500\times$ relative to $y/\delta_{99} = 0.10$ and $|\langle uv\rangle^+| < 4\times 10^{-5}$, directly proving $\sigma_{NT}^{+2} > 0$.
  - From `pdf_u_6500.h5`, the upper/free-stream velocity PDF mode sits below $U_\infty^+ = 27.181$: $U_{\mathrm{mode}}^+ = 26.906$ at $y/\delta_{99} = 0.901$ and $27.079$ at $1.003$, confirming $U_{NT}^+ < U_\infty^+$.
- **Resolution of impossible $>1$ ratios:**
  - Proxy A ($U_{NT} = U_\infty$ + borrowed high-$Re_\tau$ Chauhan fit with $\delta_c = 1.25\delta_{99}$) gives $V_{\mathrm{jump}}^{(\infty)}/M_1 = 1.0321$ ($y/\delta_{99} = 0.901$) and $1.3929$ ($1.003$), now explicitly flagged (`!>1`) as an **inconsistency diagnostic** proving that $U_{NT} = U_\infty$ and $\delta_c = 1.25\delta_{99}$ cannot jointly describe the $Re_\theta = 6500$ DNS.
  - Self-consistent proxies strictly satisfy $V_{\mathrm{jump}}/M_1 < 1$ at every station: Proxy B ($U_{NT} = U_{\mathrm{mode}}$, $\delta_c = 1.25\delta_{99}$) peaks at $0.4853 < 1$; Proxy C ($U_{NT} = U_\infty$, $\delta_c = 1.35\delta_{99}$) peaks at $0.5493 < 1$.
- **Corrected spatial dominance statement:**
  - Withdrawn the false claim that the jump term dominates for $Y \gtrsim 0.5$.
  - Explicitly reported: at $y/\delta_{99} = 0.50\text{--}0.60$, $V_{\mathrm{jump}}/M_1$ is only **$2.34\%\text{--}10.87\%$** (Proxy A), **$1.02\%\text{--}4.86\%$** (Proxy C), or **$0.03\%\text{--}0.33\%$** (Proxy B). It becomes an $O(1)$ contributor (tens of percent, always strictly $< 100\%$) only in the far intermittent outer region $y/\delta_{99} \gtrsim 0.7\text{--}0.8$, while still vanishing super-exponentially ($< 3\times 10^{-4}$ for $y/\delta_{99} \le 0.30$) in the PC-2427 limit $Y \to 0$.

---

## Additional Primary-Source Citation & Cross-Check Corrections

By downloading and verifying every cited paper and DNS repository directly:
- Corrected the title and section number of **Nagib & Marusic (2025, JFM 1016, A24)**: *A method for evaluating relations of turbulent normal stresses by experimental data over a wide range of Reynolds numbers*, **Sec. 4** (previously misstated as *Normal stresses of turbulence in wall-bounded flows*, Sec. 3).
- Corrected the equation reference in **Monkewitz (2023, `arXiv:2307.00612v3`)** to **Eqs. (7)–(8)** (previously written Eq. 4.1).
- Corrected the TUdatalib DOI for `H_U1_Moments.txt` (**Oberlack, Hoyas et al. 2022**, PRL 128, 024502) to **`https://doi.org/10.48328/tudatalib-670`** (distinguished from `tudatalib-658` for `P10k.txt`).
- Added opened primary references for **Chauhan et al. (2014)** (`10.1017/jfm.2013.641`), **Monkewitz & Nagib (2015)** (`10.1017/jfm.2015.563`), and **Monkewitz & Nagib (2023)** (`10.1017/jfm.2023.448`), and noted both PDF section numbering and HTML sequential numbering for **`arXiv:2611.20578v1`**.
