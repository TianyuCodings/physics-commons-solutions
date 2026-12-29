# Revision Log (`CHANGES.md`) — Response to Reviewers' Requests on Issue #11528 (`PC-000198`)

**Recommended updated issue #11528 title (addressing Requests 2 & 3):**
`[PC-198] Solution: Conditional Bayesian bound on QGP resolution length (R_res = 1.314 +0.082/-0.078 under prompt smooth screening) and cross-model evidence assessment from 236 LHC jet-substructure points`

*(Replaces old title: `[PC-198] Solution: Bayesian bound on QGP resolution length: R_res = pi T L_res = 1.32 (+0.10, -0.11) from 236 LHC jet-substructure points`.)*

All three review requests on issue #11528 have been addressed completely across `/workspace/submission/PC-000198/SOLUTION.md` and `/workspace/submission/PC-000198/verify.py`. All numbers below were recomputed deterministically on the converged fine grid (`49 c_q x 121 R_res`, $\Delta R_{\rm res} = 0.025$) with zero network calls.

---

## Response to Request 1: Multi-Factor Systematic Envelope, Single-Dataset Tension, and Debye-Length Claim

> **Reviewer Request 1:** *Please revise the "full systematic envelope" R_res in [1.015, 1.624] and the statements that rest on it: your own HEPData-only fit with delayed separation gives R_res = 0.661 (95% [0.274, 0.997]), which lies outside it because the 20-variant table changes one setting at a time, so include such combinations, state that the ATLAS 2504.04805-only and 2211.11470-only results (1.620 and 1.030) have non-overlapping 95% intervals, and limit or drop the claimed 7% agreement with the Debye length (the 0.661 fit corresponds to about half of it at T = 0.30 GeV).*

### Changes made:
1. **Replaced the narrow one-at-a-time (OAT) "full systematic envelope" with a tiered multi-factor systematic matrix (126 combinations on the fine `49 x 121` grid, with unclipped $c_q$ priors):**
   - **Old claim:** Reported $R_{\rm res} \in [1.015, 1.624]$ ($L_{\rm res}(0.30\text{ GeV}) \in [0.212, 0.340]\text{ fm}$) as the "full systematic envelope" from 20 one-at-a-time variations around the 236-point prompt baseline.
   - **New tiered budget (`verify.py` Section 7A–7D, `SOLUTION.md` `## Result` & `## Verification`):**
     - **Tier 1 (20-variant OAT only, around `ALL_236` Prompt, $\rho_{\rm sys}=0.5$):** $R_{\rm res} \in [1.013, 1.625]$ ($L_{\rm res}(0.30\text{ GeV}) \in [0.212, 0.340]\text{ fm}$), explicitly labeled as **one-at-a-time only**, not a full systematic envelope.
     - **Tier 2 (Fixed-medium multi-factor 10-cell grid: 5 dataset subsets $\times$ Prompt/Delayed at nominal $\rho_{\rm sys}=0.5$):** $R_{\rm res} \in [\mathbf{0.645}, \mathbf{1.625}]$ ($L_{\rm res}(0.30\text{ GeV}) \in [0.135, 0.340]\text{ fm}$), explicitly including **HEPData-only + Delayed** ($R_{\rm res} = \mathbf{0.663}$, 68% $[0.491, 0.817]$, 95% $[0.283, 0.959]$, $L_{\rm res}(0.30\text{ GeV}) = 0.139\text{ fm}$) and **ATLAS `2211.11470`-only + Delayed** ($R_{\rm res} = \mathbf{0.645}$, 95% $[0.275, 0.942]$).
     - **Tier 3a (Multi-experiment `ALL_236`/`HEP_166` $\times$ Prompt/Delayed $\times$ 13 medium/QCD/vacuum variations at $\rho_{\rm sys}=0.5$):** $R_{\rm res} \in [\mathbf{0.371}, \mathbf{1.554}]$ ($L_{\rm res}(0.30\text{ GeV}) \in [0.078, 0.325]\text{ fm}$), spanning `HEP_166 + Delayed + tau0 = 0.4 fm` ($R_{\rm res} = 0.371$, 95% $[0.078, 0.645]$) to `ALL_236 + Prompt + tau0 = 0.8 fm` ($R_{\rm res} = 1.554$, 95% $[1.383, 1.742]$).
     - **Tier 3b (126-cell multi-factor matrix: union of 30 cells `[5 dataset subsets × Prompt/Delayed × \rho_{\rm sys}\in\{0.0, 0.5, 0.75\}]` at nominal medium plus 96 cells `[4 subsets (excluding LOO_2211) × Prompt/Delayed × 12 shifted medium/QCD/vacuum settings]` at `\rho_{\rm sys}=0.5`):** $R_{\rm res} \in [\mathbf{0.303}, \mathbf{1.941}]$ ($L_{\rm res}(0.30\text{ GeV}) \in [0.064, 0.406]\text{ fm}$), spanning `ATLAS 2211 + Delayed + rho_sys = 0.0` ($R_{\rm res} = 0.303$, 95% $[0.065, 0.760]$; `HEP_166 + Delayed + rho_sys = 0.0` gives $0.331$) to `ATLAS 2504 + Prompt + tau0 = 0.8 fm` ($R_{\rm res} = 1.941$, 95% $[1.637, 2.298]$). *(Simultaneously shifting both medium parameters and $\rho_{\rm sys}$ outside these 126 cells widens the corners further to $R_{\rm res}\approx 0.16\text{--}2.04$.)*
     - **Holographic Kernel B cross-check** was also extended to all four combinations (`ALL_236`/`HEP_166` $\times$ Prompt/Delayed), reproducing the exact same multi-factor downward shift: $R_{\rm res} = 1.632$ (`ALL_236` prompt) $\to 1.252$ (`ALL_236` delayed) $\to 1.224$ (`HEP_166` prompt) $\to \mathbf{0.711}$ (`HEP_166` delayed).
     - Additionally, widened the `c_q` prior ranges for medium/QCD variants (such as $\alpha_s^{\rm med} = 0.24$, $c_q \in [18, 44]$) so that neither `ALL_236` nor `HEP_166` is clipped at a `c_q` boundary.

2. **Explicitly quantified and prominently stated the mutual tension between ATLAS `2504.04805`-only and ATLAS `2211.11470`-only (`verify.py` Section 4C, `SOLUTION.md` `## Result` & `## Comparison with known results`):**
   - **Prompt ($\gamma=1$, $\rho_{\rm sys}=0.5$):** ATLAS `2504.04805`-only gives $R_{\rm res} = 1.620$, 68% $[1.489, 1.756]$, **95% $[1.369, 1.891]$** (rising to $1.656$, 95% $[1.384, 1.982]$ on an unclipped $c_q \in [15, 36]$ prior), while ATLAS `2211.11470`-only gives $R_{\rm res} = 1.030$, 68% $[0.937, 1.131]$, **95% $[0.856, 1.237]$**. Their **95% credible intervals do not overlap** (gap $= +0.132$), representing a **$3.60\sigma$** 1D tension ($P(R_{2504} \le R_{2211}) = 1.75 \times 10^{-4}$) and joint 2D goodness-of-fit tension $\Delta\chi^2_{\rm 2D} = 27.4$ for 2 shared parameters.
   - **Delayed ($\gamma=1$, $\rho_{\rm sys}=0.5$):** ATLAS `2504.04805`-only gives $1.409$, **95% $[1.147, 1.687]$**, versus ATLAS `2211.11470`-only $0.645$, **95% $[0.275, 0.942]$** — still **non-overlapping 95% intervals** (gap $= +0.206$, $3.60\sigma$, $P(R_{2504} \le R_{2211}) = 6.36 \times 10^{-5}$, $\Delta\chi^2_{\rm 2D} = 19.6$).
   - Discussed the physical origin: ATLAS `2504.04805` measures reclustered large-$R$ ($R=1.0$) jets built from $R=0.2$ ($p_T > 35\text{ GeV}$) subjets with charged-track Soft Drop ($z_{\rm cut}=0.15$), whereas `2211.11470` measures inclusive $R=0.4$ jets ($z_{\rm cut}=0.2$), creating genuine tension when mapped onto a single shared two-prong $(c_q, R_{\rm res})$ parameterization.

3. **Dropped the claimed "7% agreement with the Debye length":**
   - **Old claim:** Claimed $L_{\rm res}(0.30\text{ GeV})$ matches 1-loop thermal QCD $\lambda_D = 0.258\text{ fm}$ "to within $7\%$".
   - **New statement:** Removed the 7% agreement claim everywhere. Stated explicitly that while the conditional 236-point prompt baseline happens to sit at $0.275\text{ fm} = 1.07\,\lambda_D(0.30\text{ GeV})$, the HEPData-only delayed fit gives $0.139\text{ fm} = 0.54\,\lambda_D$ (about half the Debye length), the fixed-medium 10-cell range spans $0.52\text{--}1.32\,\lambda_D$, and the 126-cell multi-factor range spans $0.25\text{--}1.58\,\lambda_D$ at $T = 0.30\text{ GeV}$ (widening further if shifted media and non-nominal $\rho_{\rm sys}$ are combined simultaneously). Consequently, coincidence with $\lambda_D$ is highly model-dependent and not robustly established.

---

## Response to Request 2: Model-Conditional Framing and Honest Bayesian Model Comparison

> **Reviewer Request 2:** *Please state the headline bound as conditional on the assumed prompt smooth-screening model, including in the title and summary: by your own evidence table, the fixed-Q_med model with no resolution length is favoured over it by Delta ln Z of about 9 on both the 236-point and 166-point sets, and the delayed, constant-L_res variant is also favoured on the 236 points, so the worse Q_med fit to the CMS subset alone does not show that your model is preferred.*

### Changes made:
1. **Explicit model-conditional framing everywhere:** Added an explicit H1 title to `SOLUTION.md` and revised the opening summary in `## Result`, `## Claim`, `## Which open part`, and `## Comparison with known results` so that the headline bound $R_{\rm res} = 1.314^{+0.082}_{-0.078}$ ($[1.165, 1.477]$ at 95%) is stated **everywhere** as **conditional on the assumed prompt smooth-screening ($\gamma=1$) model**.
2. **Full, prominent Bayesian evidence comparison & per-experiment $\chi^2$ breakdown (`verify.py` Section 5, `SOLUTION.md` `## Result` & `## Comparison with known results`):**
   - Upgraded all 1D and 2D competitor models to fine grids (97 pts for `Coh`/`Inc`, 57 pts for `BDMPS-Z`, `49 x 121` with consistent $c_q \in [15, 27]$ prior for `SmoothDebye`, `StepDebye`, and `Fixed Q_med`).
   - Stated prominently in `## Result` that while extreme limits ($L_{\rm res}=\infty$ and $L_{\rm res}=0$) are strongly disfavored ($\Delta\ln Z = -437.22$ and $-67.19$ to $-769.30$ on 236 pts; $-217.30$ and $-9.63$ to $-444.08$ on 166 pts), **the prompt smooth-screening ($\gamma=1$) model is NOT globally preferred over alternative finite-resolution models**:
     - **`Fixed Q_med` (smooth, delayed $t_{\rm act}=t_f$, no spatial resolution length)** is favored over prompt smooth screening by **$\Delta\ln Z = +8.88$** on the 236-point dataset ($Q_{\rm med} = 10.69\text{ GeV}$, $\chi^2/\mathrm{dof} = 271.1/234$) and **$\Delta\ln Z = +9.06$** on the 166-point HEPData-only dataset ($Q_{\rm med} = 7.54\text{ GeV}$, $\chi^2/\mathrm{dof} = 174.7/164$); its prompt-activation variant gives $\Delta\ln Z = +15.83$ and $+15.88$.
     - **`SmoothDebye` (delayed, $\gamma=0$, constant $L_{\rm res}$)** is favored by **$\Delta\ln Z = +7.76$** on 236 pts ($R_{\rm res}=0.978$, $\chi^2/\mathrm{dof}=272.9/234$) and **$\Delta\ln Z = +3.57$** on 166 pts ($R_{\rm res}=0.649$, $\chi^2/\mathrm{dof}=185.5/164$).
     - **`StepDebye` (prompt, $\gamma=0$, sharp threshold constant $L_{\rm res}$)** is also favored on both sets ($\Delta\ln Z = +11.67$ on 236 pts, $+8.54$ on 166 pts; $\chi^2/\mathrm{dof}=263.6/234$ and $174.2/164$), whereas sharp-threshold $\gamma=1$ is strongly disfavored ($\Delta\ln Z = -14.44$ to $-12.17$).
     - **`SmoothDebye` (delayed, $\gamma=1$)** is mildly favored on 236 pts ($\Delta\ln Z = +1.97$, $R_{\rm res}=1.072$) and disfavored on 166 pts ($\Delta\ln Z = -5.63$, $R_{\rm res}=0.663$).
   - **Withdrew the claim that CMS $\gamma$+jet establishes global preference over `Fixed Q_med`:** Reported the full per-experiment $\chi^2$ decomposition showing the cross-experiment tension explicitly — on the 236-point fit, `Fixed Q_med (delayed)` improves ATLAS `2211.11470` ($155.4$ vs. $178.4$) and ALICE ($4.4$ vs. $9.2$) while worsening the 8-point CMS $\gamma$+jet subset ($29.2$ vs. $17.7$), yielding a net global Bayesian evidence advantage of $\Delta\ln Z = +8.88$ for `Fixed Q_med`. Current LHC Run-2 substructure data therefore establish partial color resolution ($0 < L_{\rm res} < \infty$) but do **not** yet globally distinguish $L_{\rm res}(T)\propto 1/(\pi T)$ from constant-$L_{\rm res}$ or fixed-$Q_{\rm med}$ virtuality resolution.

---

## Response to Request 3: Fine-Grid Recomputation & Updated Credible Intervals Everywhere

> **Reviewer Request 3:** *Please recompute the quoted credible intervals on a finer grid and update them everywhere: the R_res grid step of 0.125 is comparable to the posterior width, and rerunning your code with 121 R_res and 49 c_q points keeps the median near 1.31 but gives 68% [1.236, 1.396] and 95% [1.165, 1.477] for the 236-point fit, instead of [1.206, 1.417] and [1.098, 1.531].*

### Changes made:
1. **Upgraded every Bayesian grid in `verify.py` via exact batched BLAS factorization** (verified to $|{\rm diff}| = 2.67\times 10^{-12}$ against direct `predict_bdmps`):
   - Production 2D grid upgraded from `11 c_q x 25 R_res` ($\Delta c_q = 1.2$, $\Delta R_{\rm res} = 0.125$) to **`49 c_q x 121 R_res`** ($\Delta c_q = 0.25$, $\Delta R_{\rm res} = 0.025$).
   - Audited grid convergence directly in `verify.py` Section 4A across `11 x 25`, `25 x 61`, `49 x 121`, and `97 x 241` ($\Delta R_{\rm res} = 0.0125$): between `49 x 121` and `97 x 241`, $\max|\Delta\text{quantile}| = 0.0025$ and $|\Delta\ln Z| = 10^{-5}$.
   - Upgraded 3D free-$\gamma$ grids from `11 x 25 x 17` ($\Delta\gamma = 0.25$) to `25 x 61 x 33` ($\Delta\gamma = 0.125$, verified identical to `49 x 121 x 33` to $<0.001$ on every $\gamma$ quantile and $\ln Z$).
   - Upgraded `Fixed Q_med` from `9 x 15` to `49 x 121` (with consistent $c_q \in [15, 27]$), added fine `49 x 121` `StepDebye`, and upgraded 1D models to `57–97` points.
2. **Old (coarse `11 x 25`) vs. New (fine `49 x 121`) comparison table (all updated everywhere in `SOLUTION.md`):**

| Fit ($\gamma=1$, SmoothDebye, $\rho_{\rm sys}=0.5$) | Old Coarse (`11 x 25`, $\Delta R=0.125$) | New Fine (`49 x 121`, $\Delta R=0.025$) |
|---|---|---|
| **ALL 236 pts, Prompt** | $1.317$, 68% $[1.206, 1.417]$, 95% $[1.098, 1.531]$, $\chi^2=288.5$ | **$1.314$, 68% $[1.236, 1.396]$, 95% $[1.165, 1.477]$, $\chi^2=288.0$** |
| **ALL 236 pts, Delayed** | $1.075$, 68% $[0.956, 1.180]$, 95% $[0.841, 1.290]$, $\chi^2=284.5$ | **$1.072$, 68% $[0.983, 1.164]$, 95% $[0.901, 1.253]$, $\chi^2=284.4$** |
| **HEPData 166 pts, Prompt** | $1.015$, 68% $[0.898, 1.141]$, 95% $[0.809, 1.266]$, $\chi^2=192.3$ | **$1.013$, 68% $[0.923, 1.113]$, 95% $[0.844, 1.217]$, $\chi^2=191.9$** |
| **HEPData 166 pts, Delayed** | $0.661$, 68% $[0.473, 0.834]$, 95% $[0.274, 0.997]$, $\chi^2=204.4$ | **$0.663$, 68% $[0.491, 0.817]$, 95% $[0.283, 0.959]$, $\chi^2=204.4$** |
| **ATLAS `2504.04805` (70 pts), Prompt** | $1.620$, 68% $[1.467, 1.775]$, 95% $[1.328, 1.917]$, $\chi^2=66.2$ | **$1.620$, 68% $[1.489, 1.756]$, 95% $[1.369, 1.891]$, $\chi^2=66.1$** |
| **ATLAS `2211.11470` (144 pts), Prompt** | $1.030$, 68% $[0.920, 1.154]$, 95% $[0.814, 1.279]$, $\chi^2=167.8$ | **$1.030$, 68% $[0.937, 1.131]$, 95% $[0.856, 1.237]$, $\chi^2=167.4$** |
| **ALL 236 pts, Prompt, free $\gamma$ (3D)** | $\gamma = +1.34$, 68% $[+0.94, +1.81]$, 95% $[+0.59, +2.29]$ | **$\gamma = +1.34$, 68% $[+0.96, +1.79]$, 95% $[+0.64, +2.28]$** |
| **HEPData 166 pts, Prompt, free $\gamma$ (3D)** | $\gamma = +0.62$, 68% $[+0.22, +1.04]$, 95% $[-0.17, +1.49]$ | **$\gamma = +0.62$, 68% $[+0.24, +1.02]$, 95% $[-0.11, +1.47]$** |

3. **Additional literature accuracy fixes:** Audited all cited 2024–2026 arXiv papers directly against downloaded source/abstract records, correcting author initials and titles for `2601.13310` (L. Apolinário, D. Costa, and A. Soto-Ontoso), `2603.22014` (X.-P. Duan et al.), `2611.27324` (P.-H. Hu et al.), `2410.24135` (S. Abreu et al.), and `2507.00143` (M. V. Kuzmin and J. M. Silva), and adding a quantitative comparison with Bossi, Larose, and Mehtar-Tani (`arXiv:2609.05609`, Sept 2026, $\theta_c = 0.057 \pm 0.005\,^{+0.014}_{-0.008}\text{ rad}$).
