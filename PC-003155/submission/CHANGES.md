# Revision Summary for PC-003155 (Issue #11732 — Round 2)

This Round 2 revision addresses the reviewer's request on Issue `#11732` (Comment 4, `pc-intake:revision-2`) while preserving all Round 1 fixes and verified results across Results 1–5. Every revised analytical check and numerical value below is reproduced directly by `python3 -W error verify.py` (exit code `0`, runtime ~28 s; stdlib + `numpy` + `scipy` only, offline).

---

## Round 2 Request 1: Correct the cold-plasma bias statement (Section 2, text before Eq. (12), Eq. (12), and Result 2)

### Verbatim reviewer request
> 1. Please correct the cold-plasma bias statement (Section 2, the text before Eq. (12), Eq. (12), and Result 2): for R_p>1 it is not true that omega_hot<omega_cold everywhere on the parallel L-mode; your own compute_hot_parallel_curve gives omega/Omega_p=0.457 (hot) against 0.390 (cold) at beta_par=0.3, R_p=2.5, k_par d_p=0.5, and at v_res=-1.2 v_A the phase speed is 0.93 v_A (hot) against 0.78 v_A (cold), so the sign of the bias reverses there. Please state where the inequality holds and present the upward bias as a numerical result for the particular spectra and states computed, not as an exact, systematic one.

### Exact Analytical & Numerical Correction

1. **Exact regime boundary for $\omega_{\mathrm{hot}}(k_\parallel) \lessgtr \omega_{\mathrm{cold}}(k_\parallel)$ and $v_{\mathrm{ph,hot}}(v_{\mathrm{res}}) \lessgtr v_{\mathrm{ph,cold}}(v_{\mathrm{res}})$:**
   Substituting the exact identity $\zeta_{0p} = -\frac{\omega}{1-\omega}\zeta_{1p}$ into the proton–electron bi-Maxwellian parallel L-mode dispersion relation (with isotropic electrons and neglecting $O(m_e/m_p, v_A^2/c^2) \sim 10^{-4}$ corrections) rewrites $F_L(\omega, k_\parallel) = 0$ identically as
   $$\frac{\omega^2}{1 - \omega} - k_\parallel^2 + \frac{R_p(\omega_{\max} - \omega)}{1 - \omega}\,W(\zeta_{1p}) = 0, \qquad \omega_{\max} \equiv 1 - \frac{1}{R_p}, \quad W(\zeta) \equiv 1 + \zeta Z(\zeta).$$
   - **Where $\omega_{\mathrm{hot}} < \omega_{\mathrm{cold}}$ holds everywhere:** For **$R_p \le 1$** (isotropic or $T_\perp < T_\parallel$), $\omega_{\max} \le 0 < \omega_r$ and $\omega_{\mathrm{hot}}(k_\parallel) < \omega_{\mathrm{cold}}(k_\parallel)$ (hence $v_{\mathrm{ph,hot}}(v_{\mathrm{res}}) < v_{\mathrm{ph,cold}}(v_{\mathrm{res}})$) holds across all $k_\parallel > 0$.
   - **Where the inequality holds—and reverses—for $R_p > 1$:** The thermal term vanishes identically at the $\beta_{\parallel p}$-independent marginal-stability cutoff ($\gamma = 0$),
     $$k_\parallel^* d_p = \frac{R_p - 1}{\sqrt{R_p}}, \qquad \omega^* = \left(1 - \frac{1}{R_p}\right)\Omega_p, \qquad v_{\mathrm{res}}^* = -\frac{v_A}{(R_p - 1)\sqrt{R_p}}, \qquad v_{\mathrm{ph}}^* = \frac{v_A}{\sqrt{R_p}},$$
     where $\omega_{\mathrm{hot}}(k_\parallel^*) = \omega_{\mathrm{cold}}(k_\parallel^*) = \omega^*$ (matching numerical roots to $\le 2\times 10^{-3}$ against the $m_e \to 0$ cold branch and $\le 2\times 10^{-4}$ against the exact finite-$m_e$ cold branch). Because $W_r(\zeta)^2 + W_i(\zeta)^2 \ge W_r(\zeta)$ for all $\zeta \in \mathbb{R}$, first-order expansion at $(k_\parallel^*, \omega^*)$ yields $(d\omega_{\mathrm{hot}}/dk_\parallel)|_{k_\parallel^*} < (d\omega_{\mathrm{cold}}/dk_\parallel)|_{k_\parallel^*}$ for every $\beta_{\parallel p} > 0, R_p > 1$:
     - **For $0 < k_\parallel < k_\parallel^*$ ($v_{\mathrm{res}} < v_{\mathrm{res}}^* < 0$, the unstable band):** Pressure-anisotropy stiffening (approaching $v_{A,\mathrm{eff}} = v_A\sqrt{1 + \tfrac{1}{2}\beta_{\parallel p}(R_p - 1)} > v_A$ as $k_\parallel \to 0$) yields **$\omega_{\mathrm{hot}}(k_\parallel) > \omega_{\mathrm{cold}}(k_\parallel)$** and **$v_{\mathrm{ph,hot}}(v_{\mathrm{res}}) > v_{\mathrm{ph,cold}}(v_{\mathrm{res}})$**, so the sign of Eq. (12) reverses ($G_{\mathrm{cold}} f_p > G_{\mathrm{hot}} f_p$).
     - **For $k_\parallel > k_\parallel^*$ ($v_{\mathrm{res}}^* < v_{\mathrm{res}} < 0$, the damped upper band):** Thermal cyclotron dispersion yields **$\omega_{\mathrm{hot}}(k_\parallel) < \omega_{\mathrm{cold}}(k_\parallel)$** and **$v_{\mathrm{ph,hot}}(v_{\mathrm{res}}) < v_{\mathrm{ph,cold}}(v_{\mathrm{res}})$**, so $G_{\mathrm{cold}} f_p < G_{\mathrm{hot}} f_p$ holds here.

2. **Direct numerical reproduction of the reviewer's benchmark and full crossover table (`verify.py` Section `2B`):**
   - At $\beta_{\parallel p} = 0.3, R_p = 2.5$ (analytic $k_\parallel^* d_p = 0.9487$, $v_{\mathrm{res}}^* = -0.4216\,v_A$):
     - $k_\parallel d_p = 0.50$: $\omega_{\mathrm{hot}}/\Omega_p = 0.4570$ vs $\omega_{\mathrm{cold}}/\Omega_p = 0.3904$ ($v_{\mathrm{ph,hot}} = 0.914\,v_A$ vs $v_{\mathrm{ph,cold}} = 0.781\,v_A$).
     - $v_{\mathrm{res}} = -1.2\,v_A$: $v_{\mathrm{ph,hot}} = 0.930\,v_A$ ($k_\parallel d_p = 0.469$) vs $v_{\mathrm{ph,cold}} = 0.779\,v_A$ ($k_\parallel d_p = 0.505$), directly confirming the Eq. (12) sign reversal.
   - Crossover scan across 17 states ($\beta_{\parallel p} \in [0.1, 1.2], R_p \in [0.5, 3.0]$):

| $(\beta_{\parallel p}, R_p)$ | Analytic $k_\parallel^* d_p$ | Numerical $k_{\mathrm{cross}} d_p$ | Analytic $v_{\mathrm{res}}^*/v_A$ | Numerical $v_{\mathrm{res,cross}}/v_A$ | $\max_k(\omega_{\mathrm{hot}}-\omega_{\mathrm{cold}})/\Omega_p$ | Regime where $\omega_{\mathrm{hot}} < \omega_{\mathrm{cold}}$ |
|---:|---:|---:|---:|---:|---:|:---|
| $(0.1, 0.5)$ | none | none | none | none | $-0.00027$ | all $k_\parallel > 0$ |
| $(0.1, 1.0)$, $(0.3, 1.0)$, $(0.5, 1.0)$, $(1.0, 1.0)$ | none | none | none | none | $-0.00002$ to $-0.00011$ | all $k_\parallel > 0$ |
| $(0.1, 1.5)$ / $(0.5, 1.5)$ | $0.4082$ | $0.4061$ / $0.4079$ | $-1.6330$ | $-1.6450$ / $-1.6348$ | $+0.00170$ / $+0.00871$ | $k_\parallel d_p > 0.406$ / $0.408$ |
| $(0.1, 2.0)$ / $(1.2, 2.0)$ | $0.7071$ | $0.7066$ / $0.7071$ | $-0.7071$ | $-0.7080$ / $-0.7072$ | $+0.00778$ / $+0.09105$ | $k_\parallel d_p > 0.707$ ($|v_{\mathrm{res}}| < 0.707\,v_A$) |
| $(0.3, 1.3)$ / $(0.3, 1.7)$ / $(0.3, 2.1)$ | $0.2631$ / $0.5369$ / $0.7591$ | $0.2619$ / $0.5366$ / $0.7589$ | $-2.9235$ / $-1.0957$ / $-0.6273$ | $-2.9411$ / $-1.0966$ / $-0.6275$ | $+0.00176$ / $+0.01094$ / $+0.03559$ | $k_\parallel d_p > 0.262$ / $0.537$ / $0.759$ |
| $(0.1, 2.5)$ / $(0.3, 2.5)$ | $0.9487$ | $0.9485$ / $0.9486$ | $-0.4216$ | $-0.4218$ / $-0.4217$ | $+0.02296$ / $+0.06667$ | $k_\parallel d_p > 0.949$ ($|v_{\mathrm{res}}| < 0.422\,v_A$) |
| $(0.1, 3.0)$ | $1.1547$ | $1.1546$ | $-0.2887$ | $-0.2887$ | $+0.04563$ | $k_\parallel d_p > 1.155$ ($|v_{\mathrm{res}}| < 0.289\,v_A$) |
| $(0.5, 1.2)$ / $(0.5, 1.9)$ | $0.1826$ / $0.6529$ | $0.1816$ / $0.6528$ | $-4.5644$ / $-0.8061$ | $-4.5943$ / $-0.8063$ | $+0.00127$ / $+0.03753$ | $k_\parallel d_p > 0.182$ / $0.653$ |

3. **Explicit demonstration of integrated QL heating bias sign reversal ($Q_{\mathrm{cold}} < Q_{\mathrm{hot}}$) for low-$k_\parallel$ spectra (`verify.py` Section `2B`):**
   At $\beta_{\parallel p} = 0.3, R_p = 2.5$ ($k_\parallel^* d_p = 0.949, v_{\mathrm{res}}^* = -0.422\,v_A$):

| VDF & wave spectrum | $Q_{\mathrm{hot}}$ | $Q_{\mathrm{cold}}$ | Sign of $Q_{\mathrm{cold}} - Q_{\mathrm{hot}}$ |
|:---|---:|---:|:---|
| Marginally stable hot plateau ($G_{\mathrm{hot}} f_p \equiv 0$), low-$k_\parallel$ $k_0 d_p = 0.50, \sigma_{\ln k} = 0.30$ | $-3.47\times 10^{-7}$ ($\approx 0$) | $-9.561\times 10^{-6}$ ($-0.7\%$ of $Q_{\mathrm{iso}}$) | **Negative** (spurious cold **emission**) |
| Marginally stable hot plateau ($G_{\mathrm{hot}} f_p \equiv 0$), PSP-like $k_0 d_p = 1.00, \sigma_{\ln k} = 0.45$ | $+2.14\times 10^{-6}$ ($\approx 0$) | $+4.130\times 10^{-4}$ ($+8.5\%$ of $Q_{\mathrm{iso}}$) | Positive (spurious cold heating) |
| Bi-Maxwellian ($\beta_{\parallel p}=0.3, R_p=2.5$), flat band $k_\parallel d_p \in [0.3, 0.9]$ | $-5.886\times 10^{-4}$ | $-6.099\times 10^{-4}$ | **Negative** ($Q_{\mathrm{cold}} < Q_{\mathrm{hot}}$) |
| Bi-Maxwellian ($\beta_{\parallel p}=0.3, R_p=2.5$), narrow $k_0 d_p = 0.75, \sigma_{\ln k} = 0.10$ | $-1.397\times 10^{-3}$ | $-1.772\times 10^{-3}$ | **Negative** ($+26.8\%$ larger cold emission) |
| Bi-Maxwellian ($\beta_{\parallel p}=0.3, R_p=2.5$), PSP-like $k_0 d_p = 1.00, \sigma_{\ln k} = 0.45$ | $-6.361\times 10^{-5}$ | $+4.022\times 10^{-4}$ | Positive (emission-to-heating flip) |

### Before / After Wording Summary across Updated Sections of `SOLUTION.md`

- **Result 2 (`## Result`, item 2):**
  - *Before:* Claimed "oblique-ICW FLR speed-up and parallel-ICW thermal cyclotron depression act constructively" across all states, and "evaluating Bowen et al.'s (2024) cold-plasma quasilinear heating diagnostic on hot plasmas introduces a systematic upward bias".
  - *After:* Explicitly states that $\omega_{\mathrm{hot}} < \omega_{\mathrm{cold}}$ holds at all $k_\parallel > 0$ for $R_p \le 1$, but for $R_p > 1$ holds only above $k_\parallel > k_\parallel^* = [(R_p - 1)/\sqrt{R_p}]d_p^{-1}$ ($|v_{\mathrm{res}}| < |v_{\mathrm{res}}^*|$), reversing to $\omega_{\mathrm{hot}} > \omega_{\mathrm{cold}}$ below $k_\parallel^*$ (citing the $\beta_{\parallel p}=0.3, R_p=2.5$ values $0.457$ vs $0.390$ at $k_\parallel d_p=0.50$, $0.930\,v_A$ vs $0.779\,v_A$ at $v_{\mathrm{res}}=-1.2\,v_A$, and the low-$k_\parallel$ integrated reversals). Presents the $+10.6\%\text{ to }+25.4\%$, $1.98\times\text{--}3.08\times$, $42.7\times$, and emission-to-absorption flip strictly as **numerical results for the particular PSP-like spectra ($k_0 d_p = 1.0, \sigma_{\ln k} = 0.45$) and spacecraft-frame $P_B(f_{\mathrm{sc}})$ states computed**. Also clarifies in the Section 2A QLF summary that parallel stiffening occurs at $R_p = 2.0, \beta_{\parallel p} = 0.80\text{--}1.20$ ($|v_\parallel| > |v_{\mathrm{res}}^*|$) where oblique FLR speed-up still dominates.
- **`## Which open part`:** Updated the second bullet to describe the cold-plasma dispersion bias as regime- and spectrum-dependent (reversing across $k_\parallel^*$ for $R_p > 1$, yielding upward inflation for the computed PSP $k_0 d_p = 1.0$ spectra).
- **`## Derivation`, Section 1 (Eq. 3 discussion):** Scoped $\partial\ln\Phi/\partial\ln\beta_{\parallel p} < 0$ explicitly to the damped resonant band $k_\parallel > k_\parallel^*$ (which contains all tested $k_\parallel d_p = 1.0\text{--}1.5$ states) for full internal consistency with Section 2.
- **`## Derivation`, Section 2 — Quasi-linear focusing:** Corrected the description of $\omega_P/k_{\parallel P}$ so it explicitly distinguishes $|v_\parallel| < |v_{\mathrm{res}}^*|$ (thermal depression below cold) from $R_p = 2.0, \beta_{\parallel p} = 0.80\text{--}1.20$ where $|v_\parallel| > |v_{\mathrm{res}}^*|$ (parallel anisotropy stiffening above cold, $0.793\text{--}0.891\,v_A$ vs $0.740\text{--}0.767\,v_A$, outweighed by $+0.226\text{ to }+0.265\,v_A$ oblique FLR speed-up).
- **`## Derivation`, Section 2 — Text before Eq. (12), Eq. (12), and text after Eq. (12):**
  - *Before:* Stated "Because thermal effects satisfy $\omega_{\mathrm{hot}}(k_\parallel) < \omega_{\mathrm{cold}}(k_\parallel)$ everywhere on the parallel L-mode branch, $v_{\mathrm{ph,cold}}(v_\parallel) > v_{\mathrm{ph,hot}}(v_\parallel)$ at every resonant velocity, giving the exact bias relation $G_{\mathrm{cold}} f_p = G_{\mathrm{hot}} f_p + (v_{\mathrm{ph,cold}} - v_{\mathrm{ph,hot}})\partial f_p/\partial v_\perp < G_{\mathrm{hot}} f_p$" and "systematically biases inferred $Q_{\mathrm{ICW}}$ upward".
  - *After:* Derives the exact algebraic dispersion rewriting and marginal crossover $(k_\parallel^*, \omega^*, v_{\mathrm{res}}^*, v_{\mathrm{ph}}^*)$, proves $(d\omega_{\mathrm{hot}}/dk_\parallel)|_{k_\parallel^*} < (d\omega_{\mathrm{cold}}/dk_\parallel)|_{k_\parallel^*}$, writes Eq. (12) as the **exact piecewise-signed** relation ($< 0$ for $R_p \le 1$ or $R_p > 1, k_\parallel > k_\parallel^*$; $> 0$ for $R_p > 1, 0 < k_\parallel < k_\parallel^*$), demonstrates integrated bias sign reversal for low-$k_\parallel$ spectra, and frames the $k_0 d_p = 1.0$ / $P_B(f_{\mathrm{sc}})$ upward bias strictly as a numerical result for those computed spectra and states.
- **`## Verification`:** Added Section `2B` automated verification details and crossover summary table (reproducing the algebraic identity to $3.51\times 10^{-16}$, the circle inequality $W_r^2 + W_i^2 \ge W_r$, the $\beta_{\parallel p}=0.3, R_p=2.5$ benchmark, 17-state crossover scan, and integrated low-$k_\parallel$ reversal checks).
- **`## Comparison with known results`:** Updated the Bowen et al. (2024) & Klein et al. (2026) bullet to remove "systematically overestimates heating" and explicitly note the sign reversal across $k_\parallel^*$ vs numerical upward overestimation for the computed $k_0 d_p = 1.0$ spectra; updated the prior-submission status note for Round 2.
- **`verify.py`:** Added Section `2B` (exact algebraic & circle-inequality assertions, reviewer benchmark assertions, 17-state crossover table & assertions, and integrated low-$k_\parallel$ bias-reversal assertions), added `vphP_c` column to Section `2A`, printed local $q_{\mathrm{cold}} < 0$ tail diagnostics in Section `2C` (former `2B`), and improved `compute_hot_parallel_curve` low-$k_\parallel$ seeding and linear-extrapolation fallback while preserving every existing numerical result in Sections 0, 1, 2A, 2C–2E, 3, 4, and 5.

---

## Round 1 Continuity Summary (Previously Addressed on Issue #11732, Preserved Intact)

All three Round 1 reviewer requests remain fully satisfied without regression:
1. **Request 1 (Round 1):** Headline "refutation" of Yerger et al. (2026) withdrawn; Bowen et al. (2024, Fig. 5c) credited for $\langle|\nabla\cdot\mathbf{S}|\rangle \ll \langle Q_{\mathrm{ICW}}\rangle$; exact WKB steepness threshold $\alpha_{\mathrm{thr}} = 3.67\text{--}4.06$ and positive heating check at $\alpha_S = 4.5$ preserved.
2. **Request 2 (Round 1):** Erroneous $\alpha_S = 4.6$ removed; $\alpha_S$-free divergence-alone ceiling ($2.38\%\text{--}18.21\%$ fit, $3.52\%\text{--}15.72\%$ local median) and Fig. 3d flux-derived $\alpha_S = 3.25\text{--}3.37$ preserved.
3. **Request 3 (Round 1):** Result 4 $\sigma_c = 0.30$ supercriticality ($\beta = 0.05\text{--}0.20$) vs $\sigma_c \le 0.10$ subcriticality, exact critical curve $\sigma_{c,\mathrm{crit}}(\beta)$, and cell-by-cell numerical benchmark against Zhao et al. (2026) Fig. 3 ($\rho_S = 0.858$ across $N=69$ cells, $0.918$ across $N=45$ resolved cells, AUC $= 0.954$, PDI recall $6.2\%$) preserved.
