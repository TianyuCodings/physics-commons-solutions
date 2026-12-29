# Changes Addressing Reviewer Requests on Issue #11539 (PC-000229)

This revision addresses all three numbered reviewer requests from `pc-intake:revision-1` on Issue #11539, together with an additional primary-source audit fix identified while re-verifying all cited arXiv manuscripts.

---

## Reviewer Request 1 — Withdraw Claimed Error in `arXiv:2511.07358` (Lines 749–754)

- **Direct Primary-Source Audit:** Downloaded and inspected `arXiv:2511.07358` v1 (`review_EPJ_format.tex`, 10 Nov 2025), v2 (`review_EPJ_format_v2.tex`, 18 Nov 2025), and v3 (`review_EPJ_format_v3.tex`, 17 Mar 2026; published in *Eur. Phys. J. Spec. Top.* 2026, DOI `10.1140/epjs/s11734-026-02225-x`). Verified verbatim that:
  - In v1 (lines 684–690), the formula $a^2 \to a^2(1+\epsilon_{\rm nf})$, $(A/a - 1) \to (A/a - 1) + \epsilon_{\rm nf}[(\Delta C_3^{\rm nf}/V_2^{\rm nf})/(\Delta C_3/V_2)-1]$ was introduced qualitatively as *"primarily the following changes"* summarizing preliminary STAR results (`Wang:chirality`).
  - By v2 and identically in v3 (lines 738–769, including lines 749–754), that entire preliminary STAR block is **commented out (`%`)** in the LaTeX source and does not appear in the published review.
- **Changes Made:**
  - **Withdrew completely** the claimed quantitative error in `arXiv:2511.07358` from `SOLUTION.md` (`## Result`, `## Derivation` Theorem 1, `## Verification`, and `## Comparison with known results`) and from `verify.py`.
  - Removed Block `1B` (`Audit of linearized eta3 formula (arXiv:2511.07358 L749-754)`) and its $-15\%$ to $-30\%$ bias printout from `verify.py`. Retained the exact algebraic Theorem 1b ($\eta_3$ form) verification across 10,000 random trials (`max |err| = 3.937e-13 [PASS]`) strictly as an equivalent algebraic parameterization of Theorem 1a.
  - **Before vs. After:**
    - *Before:* Claimed two quantitative errors in prior evaluations, including *"the linearized preliminary formula in arXiv:2511.07358 (lines 749–754) omits $[1+\epsilon_{\rm nf}(1-\eta_3)]$ from the denominator, incurring a $-15\%$ to $-30\%$ bias"*.
    - *After:* Zero error attributed to `arXiv:2511.07358`; Theorem 1's audit focuses strictly on the verified $a^*_{\rm AMPT}\approx 0.770$ vs. $a^*_{\rm data}\approx 0.855\text{–}0.875$ denominator mismatch in `arXiv:2106.15595` (lines 493 & 514 of `NonflowInFcme.tex`).

---

## Reviewer Request 2 — Report the Complete Outcome of the SP/PP Re-Analysis (FE Reduction and Simultaneous SE Increase)

- **Changes Made:**
  - **Revised Title of `SOLUTION.md`:**
    - *Before:* `# PC-229: Exact Nonlinear Background-Control Theory, Event-Shape Identifiability, Self-Consistent Isobar Feedback, Post-2026 Global Bounds, and Discovery Floors for the Chiral Magnetic Effect` (and GitHub issue title *"exact SP/PP inversion reduces STAR's 2.93 sigma hint to 0.74-0.77 sigma"*).
    - *After:* `# PC-229: Nonlinear SP/PP Re-Analysis of STAR Au+Au (FE 0.74–0.77σ, SE 2.0–2.7σ), Event-Shape Covariance-Leakage Theory, Self-Consistent Isobar Bounds, Post-Feb-2026 Global Limits, and Discovery Floors for the Chiral Magnetic Effect` (recommended issue title update: `[PC-229] Solution: Nonlinear SP/PP re-analysis lowers STAR FE to 0.74-0.77 sigma while raising SE to 2.0-2.7 sigma; post-Feb-2026 LHC/RHIC CME bounds and discovery floors`).
  - **Revised `## Result` (item 1), `## Which open part`, `## Derivation` (Theorem 1), and `## Comparison with known results`** to present **both** halves of the bifurcated SP/PP outcome symmetrically and prominently:
    - **Full-Event (FE, $0.2\text{–}2.0\text{ GeV}/c$):** Drops from $+14.70 \pm 5.02\%$ ($+2.93\sigma$) to $+8.29 \pm 10.73\%$ ($+0.77\sigma$, FC95 $[0.0, 29.3]\%$) at $\lambda_b=1.00$ or $+5.37 \pm 7.25\%$ ($+0.74\sigma$, FC95 $[0.0, 19.6]\%$) at $\lambda_b=0.88\pm 0.08$ (sweep over $a^*_{\rm data}\in[0.840, 0.870]$: $0.56\text{–}0.91\sigma$, all $<1.1\sigma$).
    - **Sub-Event (SE, $\Delta\eta=0.1$ and $\Delta\eta=0.3$):** The **exact same** Theorem 1 inversion **raises** STAR's naive $+8.80 \pm 5.10\%$ ($+1.73\sigma$) and $+6.30 \pm 5.59\%$ ($+1.13\sigma$) results to:
      - $\lambda_b=0.88\pm 0.08$: **$+11.18 \pm 5.20\%$ ($+2.15\sigma$, FC95 $[2.6, 21.4]\%$)** for $\Delta\eta=0.1$ and **$+10.77 \pm 5.32\%$ ($+2.02\sigma$, FC95 $[2.0, 21.2]\%$)** for $\Delta\eta=0.3$ (sweep over $a^*_{\rm data}\in[0.855, 0.885]$ for $\Delta\eta=0.1$: $2.12\text{–}2.17\sigma$, all $>2.0\sigma$);
      - $\lambda_b=1.00$: **$+16.89 \pm 6.36\%$ ($+2.66\sigma$, FC95 $[5.6, 29.4]\%$)** for $\Delta\eta=0.1$ and **$+16.36 \pm 6.70\%$ ($+2.44\sigma$, FC95 $[4.8, 29.5]\%$)** for $\Delta\eta=0.3$,
      with **95% CL Feldman–Cousins intervals excluding zero in all four SE cases**.
  - **Added explicit model-dependence check in `verify.py` (Theorem 1B & 1C):** Added `Thm1 (lam=0.88, xi3=0)` diagnostics showing that the upward SE shift is driven entirely by HIJING's unmeasured 3-particle nonflow $\xi_3$ (setting $\xi_3=0$ gives $-0.85\pm 4.31\%$ [$-0.20\sigma$] for SE $\Delta\eta=0.1$ and $-0.58\pm 4.58\%$ [$-0.13\sigma$] for SE $\Delta\eta=0.3$), alongside an explicit $a^*_{\rm data}$ sweep for SE (`[2.17, 2.15, 2.12]` $\sigma$).

---

## Reviewer Request 3 — Withdraw Claim That Theorem 2 Resolves STAR BES-II; Reframe as Covariance-Leakage Identity + Toy-Model Illustration

- **Direct Primary-Source Audit:** Inspected `arXiv:2506.00278/main.tex` (lines 595–620, Eqs. 15–17) and `Fig13.BES.kappa.inclusive.pdf`. Confirmed verbatim that Eqs. (16)–(17) extract $\kappa_{\rm bg}^{112} = (\Delta\gamma^{112}-\Delta\gamma_{\rm ESS}^{112})/[v_2(\Delta\delta+\Delta\gamma_{\rm ESS}^{112})] \approx 2.5$ explicitly *"Assuming the ESS method removes all of the flow-related background."* Thus using $\kappa_{\rm bg}^{112}\approx 2.5$ to argue that $\Delta\gamma_{\rm ESS}^{112}$ is biased background is circular; under $H_0$ ($f_{\rm CME}=0$), the background coupling is instead the unsubtracted inclusive ratio $\kappa^{112} = \Delta\gamma^{112}/(v_2\Delta\delta)$ (Fig. 13, $\sim 2.3\text{–}3.6$ at 11.5–19.6 GeV, $\sim 2.45\text{–}2.75$ at 200 GeV, and also $\sim 1.8\text{–}3.4$ at 7.7–9.2 GeV where STAR's ESS residual is consistent with zero).
- **Changes Made:**
  - **Withdrew completely** all claims that Theorem 2 *"analytically resolves the 2025–2026 STAR BES-II ESS vs Li–Feng–Wang controversy"*, *"explains STAR's $[15.9\pm 2.7\pm 1.1]\%$ residual"*, or proves STAR's BES-II residual is pure background (`## Result` item 2, `## Which open part`, `## Derivation` Theorem 2, `## Verification`, `## Comparison with known results`).
  - **Explicitly stated all three scope limitations** in `SOLUTION.md`: (i) circularity of STAR's Eqs. 16–17 $\kappa_{\rm bg}^{112}\approx 2.5$ input (contrasted with inclusive $\kappa^{112}$ under $H_0$ and the null 7.7–9.2 GeV ESS results), (ii) assumed/unmeasured daughter-weight ratio $\bar{w}_d/\bar{w}_{\rm eff}$ and dynamical-to-statistical variance ratio $R_{{\rm dyn},w}$ (plus omission of LCC, TMC, and multi-body decays from the two-component neutral-cluster model), and (iii) clear attribution of the 200,000-event Monte Carlo numbers to our own synthetic two-component toy Monte Carlo—never to AMPT or EBE-AVFD.
  - **Relabeled all three MC scenarios in `verify.py` (Theorem 2C) and `SOLUTION.md`:**
    - *Before:* `AMPT-like (k112~1.47)`, `STAR BES-II-like (k~2.56)`, `STAR 200GeV-like (high N)` (and text quoting `-31.4%` for AMPT and `+15-25%` matching STAR BES-II).
    - *After:* `Toy Regime A (low-kappa, neg bias)` ($-31.35\pm 0.77\%$ MC vs $-32.49\%$ IV formula), `Toy Regime B (high-kappa, low-N, pos)` ($+23.75\pm 0.36\%$ vs $+24.31\%$), and `Toy Regime C (high-kappa, high-N, atten)` ($+8.52\pm 0.27\%$ vs $+8.91\%$), explicitly labeled as synthetic two-component toy-MC closures.
  - **Added parametric sensitivity sweep in `verify.py` (Theorem 2D):** Tabulated $(1 - 2(\bar{w}_d/\bar{w}_{\rm eff})/\kappa_{\rm bg}^{112})/(1+R_{{\rm dyn},w})$ across $\kappa_{\rm bg}^{112}\in\{1.3, 2.4, 3.0\}$, $\bar{w}_d/\bar{w}_{\rm eff}\in\{1.0, 1.2, 1.4, 1.5\}$, and $R_{{\rm dyn},w}\in\{0.1, 0.5, 1.5\}$, demonstrating transparently that the sign and magnitude depend on unmeasured microscopic inputs.

---

## Additional Primary-Source Audit Cleanups

1. **ALICE 2020 Mixed-Harmonics (`arXiv:2005.14640`) in Theorem 4 (`SOLUTION.md` & `verify.py`):**
   - Direct inspection of `2005.14640/figures/gamma112bkg_Ratio_from_Data_Run2AllCorrel_KappaOne.pdf` and `Results.tex` (lines 455–516) revealed that $+0.003 \pm 0.029$ is **statistical-only**, accompanied by a $\sim 7\%$ correlated systematic band (producing ALICE's published 15–18% 95% CL upper limit in 0–40%, still excluding $\kappa_2\approx \kappa_3$ model uncertainty).
   - **Before:** Included `0.003 ± 0.029` as a total uncertainty in a 4-dataset LHC GLS fit yielding `<4.53%` ($\rm T_RENTo$) and `<4.91%` (Glauber).
   - **After:** Removed the flawed 4-dataset fit from `verify.py` and `SOLUTION.md`; retained the clean, model-independent **3-dataset LHC 5.02 TeV GLS combination** (ALICE Feb 2026 ESE + ALICE Feb 2026 SP/PP + CMS $p_1$-corrected ESE: $+2.23\pm 1.60\%$, $<5.37\%$ $\rm T_RENTo$; $+2.48\pm 1.86\%$, $<6.13\%$ Glauber) and documented ALICE 2020 separately with its true 15–18% published limit and statistical-only fit error.
2. **Citation, Verification, and Hygiene Fixes (`SOLUTION.md`, `verify.py`):**
   - Corrected two primary-source equation/section citations verified directly from LaTeX sources: `arXiv:2106.15595` `Sec. 4, Eq. 17b` $\to$ **`Sec. V, Eqs. 21b & 22b`**, and `arXiv:2310.13096` `Eq. 27` $\to$ **`Eq. 22`**.
   - Replaced the tautological Theorem 5 null-hypothesis decoupling assertion in `verify.py` with direct finite-difference checks of the forward models $R^*(f; \lambda_b)$ and $p_{1,\rm data}(f; p_{1,\rm MC})$ at $f=0$ (`0.0e+00`) vs $f=10\%$ (nonzero).
   - Removed uncited source `arXiv:2608.14188` from `## Sources` so every listed source is both opened and cited in the text, updated the GitHub check note to reference Issue #11539 accurately, stripped machine-local paths, and restricted "exact" strictly to proved algebraic/contour-integral/IV identities (zero occurrences of "definitive" or "first-principles").
