# Revision Summary for PC-005801 (`PC-5801`, Issue `#14987`)

This revision addresses all three reviewer requests on issue `#14987` and fixes four underlying technical inconsistencies uncovered during re-verification against the primary literature. Every revised number below is reproduced verbatim by `python3 /workspace/submission/PC-005801/verify.py`.

---

## Request 1: Withdraw/Qualify Zero-Free-Parameter Closure & Show Full $3 \times 2$ PDF $\times$ Self-Shielding Matrix

- **Reviewer's critique:** At $z=4$, the MHR00 distribution predicted only $0.53$ of the observed mean free path in the CDDF opacity integral, while the SAGUARO distribution reproduced that path but yielded $C_{\rm DBF}/C_{\rm abs,eq} \approx 1.4\text{--}1.6$. Requested showing both comparisons for all three distributions and both self-shielding prescriptions, or claiming only conditional agreement.
- **Changes made (`SOLUTION.md` Result item 1, Section 5.1, Comparison; `verify.py` Part 3A):**
  1. **Withdrew the "zero-free-parameter closure" claim** everywhere in `SOLUTION.md` and `verify.py`. All post-reionization comparisons are now framed strictly as conditional on the adopted density PDF.
  2. **Fixed mixed self-shielding & local-balance inconsistencies in Part 3:** The previous `verify.py` evaluated `C_abs_eq` using `ss_mode="saguaro"` (calibrated to $x_{\rm HI}=0.5$ under Case A) while evaluating `lam_CDDF` using `ss_mode="rahmati"` (under Case A), and evaluated only MHR00. We now use the **same** self-shielding prescription in both integrals, enforce self-consistent local balance $\Gamma_{\rm ext} n_{\rm HI} = [\alpha_B(T) + f_{\rm esc,1}(\Delta)\alpha_1(T)] n_e n_{\rm HII}$ to $<10^{-10}$, and calibrate SAGUARO self-shielding to Cain et al.'s (2026, `2603.25788`, Section 4.1) actual published threshold definition $x_{\rm HII}^2(\Delta_{\rm ss}) = 0.5$ ($x_{\rm HI} = 0.2929$).
  3. **Evaluated and tabulated all $3 \times 2 = 6$ combinations** (`MHR00`, `LUMINA`, `SAGUARO` $\times$ `Rahmati+13`, `SAGUARO`) for **both** $\mathcal{R}_{\rm unmod} = C_{\rm DBF}/C_{\rm eq,\infty}$ and $\lambda_{\rm CDDF}/\lambda_{\rm obs}$ across $z = 4.00\text{--}5.93$.
- **Before vs. After numbers at $z = 4.00$, $5.08$, and $5.93$:**
  - *Before (previous submission, Part 3 mixed-SS MHR00 only, plus audit of previous Case-A / $x_{\rm HI}=0.5$ convention at $z=4.00$):*
    - Displayed only MHR00 (`C_DBF/C_eq = 0.81` using SAGUARO SS, `lam_CDDF/lam_obs = 0.53` using Rahmati SS at $z=4.00$), claiming "zero-free-parameter closure within $1\text{--}19\%$".
    - Consistent audit under the previous Case-A / $x_{\rm HI}=0.5$ convention at $z=4.00$ (reproduced in `verify.py` Part 3A audit block): MHR00 gave `(R_unmod, lam_CDDF/lam_obs)` $= (0.67, 0.53)$ [Rahmati] and $(0.87, 0.47)$ [SAGUARO]; LUMINA gave $(0.53, 0.43)$ and $(0.72, 0.38)$; SAGUARO gave $(1.39, 1.18)$ and $(1.63, 1.06)$.
  - *After (revised self-consistent $\alpha_{\rm eff}$ + SAGUARO $x_{\rm HII}^2=0.5$, full $3\times 2$ table in Section 5.1):*
    - **MHR00 + Rahmati:** $z=4.00$: $(0.59, 0.56)$; $z=5.08$: $(0.93, 0.85)$; $z=5.93$: $(3.07, 2.63)$.
    - **MHR00 + SAGUARO:** $z=4.00$: $(0.62, 0.55)$; $z=5.08$: $(0.90, 0.86)$; $z=5.93$: $(2.56, 2.75)$.
    - **LUMINA + Rahmati:** $z=4.00$: $(0.46, 0.45)$; $z=5.08$: $(0.92, 0.84)$; $z=5.93$: $(3.19, 2.72)$.
    - **LUMINA + SAGUARO:** $z=4.00$: $(0.49, 0.44)$; $z=5.08$: $(0.89, 0.85)$; $z=5.93$: $(2.70, 2.85)$.
    - **SAGUARO + Rahmati:** $z=4.00$: $(1.30, 1.22)$; $z=5.08$: $(1.51, 1.38)$; $z=5.93$: $(3.71, 3.22)$ (and $1.52\text{--}1.56$ at $z=4.40\text{--}4.75$).
    - **SAGUARO + SAGUARO:** $z=4.00$: $(1.34, 1.20)$; $z=5.08$: $(1.48, 1.40)$; $z=5.93$: $(3.25, 3.36)$ (and $1.57\text{--}1.59$ at $z=4.40\text{--}4.75$).
  - This explicitly exposes the PDF-conditional tension (MHR00/LUMINA overpredict opacity and $C_{\rm DBF}$ at $z=4.0$, consistent with Sobacchi & Mesinger 2014 Eq. 12, while SAGUARO is closer to $\lambda_{\rm mfp}^{\rm obs}$ at $z=4.0$ but leaves $\mathcal{R}_{\rm unmod} = 1.30\text{--}1.59$ across $z=4.0\text{--}5.08$), while verifying $0.93\text{--}1.17\times$ internal consistency between phase-space and CDDF absorption rates across all 6 models.

---

## Request 2: Compute $\mathcal{F}_{\rm NI}$, $\mathcal{F}_{\rm neq}$, $\mathcal{B}_{\Gamma\kappa}$ or Present as Unevaluated & Remove Closure Claims

- **Reviewer's critique:** $\mathcal{F}_{\rm NI}$, $\mathcal{F}_{\rm neq}$, and $\mathcal{B}_{\Gamma\kappa}$ were quoted qualitatively without computation from stated inputs, while claiming they accounted for the $z=5.93$ residual and numerically closed the six-factor identity.
- **Changes made (`SOLUTION.md` Result item 1, Which open part, Section 3, Section 5.1, Comparison; `verify.py` Part 3A):**
  1. **Explicitly presented $\mathcal{F}_{\rm NI}$, $\mathcal{F}_{\rm neq}$, and $\mathcal{B}_{\Gamma\kappa}$ as unevaluated** within our 1-point semi-analytic framework (proving why each requires 3D RT: neutral-island chord distribution for $\mathcal{F}_{\rm NI}$, time-dependent D-type I-front photoevaporation for $\mathcal{F}_{\rm neq}$, and 3D radiation–opacity covariance for $\mathcal{B}_{\Gamma\kappa}$).
  2. **Removed all claims** that the six-factor relation is "numerically closed" and that $\mathcal{F}_{\rm NI}, \mathcal{F}_{\rm neq}, \mathcal{B}_{\Gamma\kappa}$ "account for" or "explain" the $z=5.93$ residual.
  3. **Removed the unjustified $\mathcal{B}_{\Gamma\kappa} \ge 1$ assumption** in Section 3, noting that source–sink clustering pushes $\mathcal{B}_{\Gamma\kappa} > 1$ while opacity self-regulation ($\kappa \propto \Gamma^{-\xi}$) and neutral-island–void anti-correlation push $\mathcal{B}_{\Gamma\kappa} < 1$.
  4. **Separated the unmodeled residual $\mathcal{R}_{\rm unmod} \equiv C_{\rm DBF}/C_{\rm eq,\infty}$** ($= 2.56\text{--}3.71$ at $z = 5.93$ across the 6 models, alongside $\lambda_{\rm CDDF}/\lambda_{\rm obs} = 2.63\text{--}3.36$) from the separately computed hydrodynamic minihalo relaxation factor ($\mathcal{F}_{\rm relax} = (C_{B,{\rm eq}} + \Delta C_{\rm mh})/C_{B,{\rm eq}} = 1.23\text{--}1.34$ at $z=5.93$) and SAGUARO's published Fig. 19 3D-RT ratio ($C_A/C_R \approx 1.25\text{--}1.32$ at $z=6$), explicitly stating that these do not close the $z=5.93$ excess on their own.
- **Before vs. After:**
  - *Before:* Claimed "numerically closing the six-factor continuity-transfer relation" and "Combining neutral-island opacity ($\mathcal{F}_{\rm NI} \approx 1.5\text{--}2.3$) and transient unrelaxed photoevaporation ($\mathcal{F}_{\rm neq}\cdot C_R/C_{R,{\rm eq}} \approx 1.6\text{--}2.2$) accounts for this excess."
  - *After:* $\mathcal{F}_{\rm NI}$, $\mathcal{F}_{\rm neq}$, and $\mathcal{B}_{\Gamma\kappa}$ are explicitly marked unevaluated; $\mathcal{R}_{\rm unmod}(5.93) = 2.56\text{--}3.71$ is reported openly as an unclosed residual requiring full 3D RT.

---

## Request 3: Correct the JWST Photon-Budget Conclusion (Emissivity vs. Dense-Gas Recombinations)

- **Reviewer's critique:** On the GLIMPSE emissivity, the low-clumping baseline ($C_{\rm eff} = 1.65$) was already at $+1.1\sigma$ from Planck ($\tau_{\rm CMB} = 0.0615$), and the fiducial clumping track shifted $\tau_{\rm CMB}$ only to $0.0601$, so Planck agreement is mainly set by the emissivity rather than by dense-gas recombinations.
- **Changes made (`SOLUTION.md` Result item 4, Section 5.4, Comparison; `verify.py` Part 6):**
  1. **Added explicit $\Delta\tau_{\rm CMB}$ decomposition and completion redshift $z_{99}$** (plus the computed lower-bound track) in `verify.py` Part 6 and Section 5.4.
  2. **Corrected Result item 4, Section 5.4, and Comparison** to state plainly that Planck $\tau_{\rm CMB}$ agreement on the GLIMPSE emissivity is governed predominantly by the reduced emissivity rather than by dense-gas recombinations.
  3. **Specified precisely where dense-gas recombinations do matter:** nearly doubling late-epoch cumulative recombinations $N_{\rm rec}(5.5)$ and shifting completion $z_{99}$ toward $z \approx 5.4\text{--}6.0$, while explaining why the fiducial track slightly raises $\tau_{\rm CMB}$ on the Muñoz+24 crisis track ($0.0784 \to 0.0788$) due to $C_{\rm eff}(z>10) < 1.65$ under post-I-front heating.
- **Before vs. After numbers (Planck 2018 $\tau_{\rm CMB} = 0.054 \pm 0.007$):**
  - *Before:* Claimed dense recombinations + minihalos "bring the reionization history into full agreement with Planck ($\tau_{\rm CMB} = 0.0535\text{--}0.0601$)" without highlighting that $C_{\rm eff}=1.65$ already gave $0.0615$ ($+1.1\sigma$).
  - *After:*
    - Pure emissivity reduction (Muñoz+24 $\to$ GLIMPSE at fixed $C_{\rm eff}=1.65$): $\tau_{\rm CMB} = 0.0784$ ($+3.5\sigma$) $\to 0.0615$ ($+1.1\sigma$), **$\Delta\tau_{\rm emiss} = -0.0169$ ($-2.4\sigma$)**.
    - Fiducial dense-gas clumping on GLIMPSE ($1.65 \to$ fiducial): $0.0615 \to 0.0599$ ($+0.8\sigma$), **$\Delta\tau_{\rm clump,fid} = -0.0016$ ($-0.23\sigma$)**, i.e., $|\Delta\tau_{\rm clump,fid}/\Delta\tau_{\rm emiss}| = 0.096 < 10\%$ (lower bound: $0.0612$, $\Delta\tau = -0.0003$; upper envelope: $0.0521$, $\Delta\tau = -0.0093$).
    - Dense-gas impact on $N_{\rm rec}(5.5)$ and $z_{99}$ (GLIMPSE): $N_{\rm rec}(5.5)$ rises from $0.57$ ($C_{\rm eff}=1.65$) to $0.94\text{--}1.47$ (fiducial $1.13$), and $z_{99}$ shifts from $6.47$ to $6.03$ (fiducial) and $5.42$ (upper envelope).
    - Muñoz+24 crisis emissivity ($\log_{10}\dot{n}_{\rm ion}(7)=51.35$): lower bound $0.0800$ ($+3.7\sigma$), fiducial $0.0788$ ($+3.5\sigma$), upper envelope $0.0711$ ($+2.4\sigma$, $N_{\rm rec}(5.5) = 2.96$).

---

## Additional Technical Corrections Identified During Verification

1. **Same-definition Rahmati+13 vs. SAGUARO self-shielding comparison (`SOLUTION.md` Result item 2, Section 4; `verify.py` Part 1):** SAGUARO (`2603.25788`, Section 4.1) defines $\Delta_{\rm ss}$ by $x_{\rm HII}^2(\Delta_{\rm ss}) \equiv 0.5$ ($x_{\rm HI} = 0.2929$), not $x_{\rm HI} = 0.5$. The previous submission's "$3\text{--}9\%$ agreement" compared Rahmati+13's $x_{\rm HI}=0.5$ against SAGUARO's $x_{\rm HII}^2=0.5$. Correcting to the same definition reveals a systematic $-29.7\%$ to $-41.5\%$ offset at $T = 10^4\,\mathrm{K}$ ($-17.6\%$ to $-31.4\%$ at $1.5\times 10^4\,\mathrm{K}$) across $z = 5.5\text{--}11$ at $\Gamma_{-12} = 0.30$.
2. **Self-consistent local ionization balance (`verify.py` Sections 4–6; `SOLUTION.md` Sections 4–5):** Replaced Case-A `x_HI` paired with Case-B+$f_{\rm esc,1}\alpha_1$ absorption by self-consistent $\alpha_{\rm eff} = \alpha_B + f_{\rm esc,1}\alpha_1$ (verified to $<10^{-10}$). Updated $z = 6\text{--}12$ envelope accordingly: e.g., at $z=6$, $C_{\rm eff} = 3.73\text{--}7.65$ (fiducial $4.71$) vs. previous $3.59\text{--}6.57$ (fiducial $4.48$); at $z=8$, $2.38\text{--}6.11$ (fiducial $2.73$) vs. previous $2.32\text{--}5.38$ (fiducial $2.67$).
3. **Clarified $\mathcal{F}_{\rm He}$ normalization (`SOLUTION.md` Section 3):** Distinguished $C_{\rm eff}^{(\chi_e)}$ (normalized to local $\chi_e(z)$) from PC-5801's $C_{\rm eff}$ (normalized to fixed $\chi_{e,1} = 1+x_{\rm He}$); the two are identical for all $z \ge 4$ ($\mathcal{F}_{\rm He} = 1.00$) and differ by $\mathcal{F}_{\rm He} = 1.02\text{--}1.07$ during $\mathrm{He\,II}$ reionization at $z = 2.4\text{--}3.6$.
4. **Corrected SAGUARO Eulerian DC-mode quadrature weights (`verify.py` Part 7; `SOLUTION.md` Verification & Comparison):** Previous `verify.py` applied unweighted Lagrangian Gauss-Hermite weights $(1/6, 2/3, 1/6)$ without D'Aloisio et al.'s (2020, `2002.02467`, Appendix B Eqs. B1–B2) Eulerian volume contraction factor $1/(1+\delta_{\rm NL})$, spuriously boosting $\langle C_R\rangle_{\rm DC}$ from $2.80$ to $4.40$ in contradiction to SAGUARO Section 5.2 & Fig. 19. Incorporating EdS spherical-collapse $\Delta_{\rm box} = [0.516, 1.000, 3.109]$ ($\eta = 0.9588$, $w_{\rm Eul} = [0.3094, 0.6392, 0.0514]$) yields $\langle C_R\rangle_{\rm DC} = 2.76$ vs. $2.80$ and $\langle C_A\rangle_{\rm DC} = 3.06$ vs. $3.10$, matching SAGUARO directly.
5. **Strict source hygiene (`SOLUTION.md` Sources):** Retained only the 28 papers directly downloaded and inspected via arXiv HTML in this session, with verified URLs and DOIs.
