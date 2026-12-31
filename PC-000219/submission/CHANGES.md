# Revision Summary for PC-000219 (Issue #12584)

This document lists each of the three numbered reviewer requests on Physics Commons issue `#12584` and records every change made across `SOLUTION.md` and `verify.py`, including old vs. new numbers and additional primary-source accuracy corrections identified during verification.

---

## Request 1: Credit Dev–Pilaftsis (`1209.4051`), Moffat–Pascoli–Weiland (`1712.07611`), and Kersten–Smirnov (`0705.3221`), and Reframe Theorem 2 as an Application to `2608.10062`

> **Reviewer request:** *Please credit the earlier work that covers the core of Theorem 2 and restate what is new: Dev and Pilaftsis (arXiv:1209.4051, Eq. (29)) study the same texture (a Majorana mass only on the singlet coupled to the lepton doublet, so light neutrinos are massless at tree level) and derive the Z and Higgs one-loop mass with the same loop function, and Moffat, Pascoli and Weiland (arXiv:1712.07611) show that massless light neutrinos are equivalent to lepton-number conservation and note that radiative corrections may spoil accidental tree-level cancellations (see also Kersten and Smirnov, arXiv:0705.3221), so Theorem 2 should be presented as an application of these results to arXiv:2608.10062 rather than as a new no-go theorem.*

### Changes Made
1. **Reclassification and framing:**
   - Renamed **Theorem 2** ("1-Loop Radiative-Naturalness No-Go Theorem for the Archimedean Seesaw") to **Proposition 2** (*Application of Dev–Pilaftsis / Moffat–Pascoli–Weiland / Kersten–Smirnov Radiative Stability to the Archimedean Seesaw (`arXiv:2608.10062`) & Audit of `arXiv:2604.06345v2` Eq. (16)*) throughout the title, `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py`.
2. **Full credit to primary prior art (all directly downloaded and read):**
   - **Dev & Pilaftsis (`arXiv:1209.4051`, PRD 86, 113001 (2012))** and follow-up **Dev & Pilaftsis (`arXiv:1212.3808`, PRD 87, 053007 (2013))**: Explicitly proved and verified in `verify.py` (`[PASS] 2A`) that permuting $(N_1^c, N_2^c) \leftrightarrow (S_L^c, \nu_R)$ maps `2608.10062` Eq. (8) identically to Dev & Pilaftsis Eq. (5) ($\mu_S = 0, \mu_R = M_{22}$). Explicitly derived and numerically cross-checked (`[PASS] 2B.2`) their one-loop $Z+H$ mass matrix formula (`1209.4051` PDF Eq. (18) / arXiv LaTeXML HTML Eq. (29)) against our all-order Grimus–Lavoura Eq. (48) expression, verifying algebraic agreement up to $\mathcal{O}(m_2^2/M_{12}^2)$ (`DP18 / all-ord = 1.000000`–`1.016716` across the five `2608.10062` benchmarks).
   - **Moffat, Pascoli & Weiland (`arXiv:1712.07611`)**: Credited for proving the general equivalence between massless light neutrinos and lepton-number conservation for an arbitrary number of singlets (Sec. 2.1–2.2, Eq. (2.11)), proving strict monotonicity/convexity of the $Z+H$ loop function (App. B), and noting that radiative corrections spoil accidental tree-level cancellations.
   - **Kersten & Smirnov (`arXiv:0705.3221`, PRD 76, 073005 (2007))**: Credited for proving radiative stability requires approximate lepton-number conservation for $n \le 3$ (Sec. II) and computing the one-loop threshold mass induced by the $\mu_R$-type Majorana entry $\epsilon_1 M$ (Sec. III.A, Eqs. (43)–(44)).
   - **Pilaftsis (`hep-ph/9901206`, Z. Phys. C 55, 275 (1992))** and **Grimus & Lavoura (`hep-ph/0207229`, PLB 546, 86 (2002))**: Credited for the foundational gauge-invariant, UV-finite $Z+H$ one-loop self-energy formula (Grimus–Lavoura Eq. (48) for all $M_i$, and its $M_i \gg m_{Z,h}$ limit Eq. (53)).
3. **Clear statement of what is new in Proposition 2:**
   - Explicit algebraic refutation of `2608.10062` End Matter ("Accidental symmetry of the texture-zero solution")'s emergent zero-mode projector $T = |\nu\rangle\langle\nu|$ ($[T, Q_Z] \neq 0$, $\{T, Y_h\} \neq 0$, $\{T, Y_\phi\} \neq 0$) invoked to claim evasion of Kersten–Smirnov and Moffat–Pascoli–Weiland.
   - All-order-in-$m_2/M_{12}$ one-loop quantitative evaluation on all five collider/intensity benchmarks of `2608.10062` Figs. 3–4 ($\delta m_\nu^{\rm 1L,EW} = 353.81\,\mathrm{eV}$ to $209.44\,\mathrm{MeV}$ [$209.45\,\mathrm{MeV}$ via $3\times 3$ SVD], $7.08\times 10^3$–$4.19\times 10^9 \times 0.05\,\mathrm{eV}$), the closed-form one-loop $(|M_1|, R_M)$ radiative-naturalness ceiling $|V_{\ell N_1}|^2_{\max}$, and the 3-generation rank-1 obstruction.
   - Independent quantitative audit of `arXiv:2604.06345v2` Eq. (16) (use of the $M_i \gg m_{Z,h}$ asymptotic kernel of Grimus–Lavoura Eq. (53) instead of Eq. (48), producing a spurious sign flip at $M_0 = 103.0089\,\mathrm{GeV}$ and `-641.7x` at $4\,\mathrm{GeV}$).

### Old vs. New Numbers (Proposition 2)
- All five `2608.10062` Figs. 3–4 benchmark masses and $(|M_1|, R_M)$ ceilings remain unchanged (`353.81 eV` to `209.44 MeV` analytic / `209.45 MeV` SVD), now supplemented by the explicit Dev–Pilaftsis Eq. (18)/(29) seesaw-limit comparison column in `verify.py`:
  - `Fig.3L (y2=10, |M1|=200, M2=1e6)`: `DP18 / all-ord = 1.016716`
  - `Fig.4  (y2=0.1, |M1|=10, M2=1e4)`: `DP18 / all-ord = 1.003070`
  - `Fig.4  (y2=0.1, |M1|=10, M2=1e6)`: `DP18 / all-ord = 1.000030`
  - `Fig.4  (y2=0.1, |M1|=10, M2=1e8)`: `DP18 / all-ord = 1.000000`
  - `Fig.3R (y2=1e-3, |M1|=10, M2=100)`: `DP18 / all-ord = 1.000035`

---

## Request 2: State Model Assumptions in Theorem 3's Headline Claim and Redo the Blennow et al. Comparison on Equal Statistical Terms

> **Reviewer request:** *Please state the assumptions of Theorem 3 in its headline claim: the ceiling on U^2 uses rank-one mixing of a quasi-degenerate, symmetry-protected pair with one common mass (as your proof says), so it is not unconditional, and the '20.5% tighter' comparison sets your 90% CL single-channel bound against the 95% CL global fit of Blennow et al., so it should be removed or redone on equal terms.*

### Changes Made
1. **Explicit model assumptions in the headline claim:**
   - Removed every `"unconditional"` characterization of the Theorem 3 $U^2(M_N)$ ceiling from the title, `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`.
   - Stated explicitly in the opening sentence of Theorem 3 in `## Result` that the flavor-fraction identities and $U^2(M_N)$ ceilings hold specifically in the **minimal symmetry-protected $2\mathrm{N}$ type-I seesaw with a single quasi-degenerate pseudo-Dirac pair of common mass $M_N$ ($\mu \ll 1$) and rank-one active–sterile mixing ($\Theta_{\alpha 2} \simeq i\Theta_{\alpha 1}$, $|\operatorname{Im}\omega| \gg 1$, saturating $|\eta_{\alpha\beta}| = \sqrt{\eta_{\alpha\alpha}\eta_{\beta\beta}}$)** — and are *not* unconditional across general non-degenerate $2\mathrm{N}$ or $3\mathrm{N}$ seesaw textures.
2. **Removal of the mismatched `'20.5% tighter'` claim & equal-CL recomputation:**
   - Inspected `arXiv:2306.01040` (`Draft.tex` + `Figs/BS_2NSS.pdf` vector coordinates + Table 6): Blennow et al.'s "95% CL" threshold in Table 4 ($\operatorname{Tr}\eta < 2.9\times 10^{-4}$ NO, $< 6.0\times 10^{-4}$ IO) lies at $1-\mathrm{CL} = 0.0455$ ($2\sigma$, $95.45\%$ CL, $\Delta\chi^2 = 4.0$ for 1 dof), and Table 6 converts 90% CL cLFV limits via Gaussian-in-BR $\sigma_{\rm BR} = \mathrm{BR}_{90}/1.64485$.
   - Digitized the combined 2021–2022 profile negative log-likelihood curve $-\ln\lambda_p(\mathcal{B})$ from MEG II 2025 Fig. 3 (`arXiv:2504.15711`, `NLLCurve.pdf`, 256 vector points represented via 20 knots in `verify.py` to $< 2.52\times 10^{-4}$ max absolute error) and evaluated equal-CL bounds at 95% CL Wilks ($-2\ln\lambda_p = 3.8415$), $2\sigma$/95.45% CL Wilks ($-2\ln\lambda_p = 4.0000$), FC+systematics-scaled $2\sigma$ ($-2\ln\lambda_p = 4.1830$), and Blennow-style $2\sigma$ Gaussian-in-BR ($\mathcal{B}_{2\sigma} = (2/1.64485)\,\mathcal{B}_{90}$), for both `ATM tables` and `ATM IC23`, both NO and IO, and both full-$3\sigma$-box marginalization and Blennow's fixed-bfp-angle protocol.

### Old vs. New Numbers (Theorem 3, $M_N \gg M_W$ vs. Blennow et al. Table 4: NO `2.9e-4`, IO `6.0e-4`)

| Setting / Convention | Old (`#12584`) | New (Revised `SOLUTION.md` & `verify.py`) | Comparison vs. Blennow Table 4 |
| :--- | :--- | :--- | :--- |
| MEG II 90% CL FC (`BR < 1.500e-13`) | `\|eta_emu\| < 6.5613e-6`; `ATM tables` IO `Tr(eta) < 4.7691e-4` (**improperly called "20.5% tighter"** vs. Blennow 95% CL) | Retained only as published 90% CL FC benchmark; **"20.5% tighter" removed** | Not directly compared to Blennow's $2\sigma$ bound |
| **Equal-CL 95% CL NLL** (`BR < 2.017e-13`, `\|eta_emu\| < 7.6091e-6`) | *Not computed* | `ATM tables`: NO `3.3822e-4`, IO `5.5307e-4`; `ATM IC23`: NO `3.4014e-4`, IO `1.3478e-3` | `ATM tables` NO **16.6% weaker**, IO **7.8% tighter**; `ATM IC23` NO **17.3% weaker**, IO **2.25× weaker** |
| **Equal-CL $2\sigma$ (95.45%) NLL** (`BR < 2.098e-13`, `\|eta_emu\| < 7.7594e-6`, matching Blennow `1-CL = 0.0455`) | *Not computed* | `ATM tables`: NO `3.4490e-4`, IO `5.6399e-4`; `ATM IC23`: NO `3.4685e-4`, IO `1.3744e-3` | `ATM tables` NO **18.9% weaker**, IO **6.0% tighter**; `ATM IC23` NO **19.6% weaker**, IO **2.29× weaker** |
| **Equal-CL $2\sigma$ NLL + FC/sys** (`BR < 2.190e-13`, `\|eta_emu\| < 7.9287e-6`) | *Not computed* | `ATM tables`: NO `3.5243e-4`, IO `5.7630e-4`; `ATM IC23`: NO `3.5442e-4`, IO `1.4044e-3` | `ATM tables` NO **21.5% weaker**, IO **4.0% tighter**; `ATM IC23` NO **22.2% weaker**, IO **2.34× weaker** |
| **Equal-CL $2\sigma$ Gaussian-in-BR** (`BR < 1.824e-13`, `\|eta_emu\| < 7.2351e-6`, Blennow Table 6 method) | *Not computed* | `ATM tables`: NO `3.2160e-4`, IO `5.2588e-4`; `ATM IC23`: NO `3.2342e-4`, IO `1.2815e-3` | `ATM tables` NO **10.9% weaker**, IO **12.4% tighter**; `ATM IC23` NO **11.5% weaker**, IO **2.14× weaker** |
| **Fixed NuFIT 7.0 `ATM tables` bfp angles, free $\delta_{\rm CP}$** ($2\sigma$ NLL, matching Blennow's fixed-angle protocol) | *Not computed* | NO `2.5838e-4`, IO `2.7790e-4` | NO **10.9% tighter**, IO **53.7% tighter** |

---

## Request 3: Present Theorem 4's $^{76}\mathrm{Ge}$ Half-Life Upper Limits as Conditional on Exact $^{136}\mathrm{Xe}$ Cancellation and on Chosen NMEs

> **Reviewer request:** *Please present the 76Ge half-life upper limits of Theorem 4 as conditional on exact cancellation in 136Xe and on the chosen nuclear matrix elements, not as general limits, since your own scan shows Delta ranging from 0.0017 to 0.135 under a 10% shift of the Xe matrix element alone.*

### Changes Made
1. **Clear separation of unconditional algebraic results vs. conditional $^{76}\mathrm{Ge}$ lifetime benchmarks:**
   - Restructured Theorem 4 in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results` so the **unconditional, NME-independent algebraic identities** (all-orders $3+2$ $3\times 3$ Wronskian identity, general partial-cancellation trade-off inequality $|\bar{m}_{\beta\beta}^{(Y)}| \ge \max(0, \Delta_{Y|X}|m_{\beta\beta}| - |D_Y/D_X||\bar{m}_{\beta\beta}^{(X)}|)$, and universal $n$-RHN high-mass factorization $\rho_Y \bar{m}_{\beta\beta}^{(X)} - \rho_X \bar{m}_{\beta\beta}^{(Y)} = (\rho_Y - \rho_X) m_{\beta\beta}$) are cleanly separated from the numerical $^{76}\mathrm{Ge}$ half-life upper limits.
   - Explicitly stated right in the headline `## Result` that $T_{1/2}^{0\nu}(^{76}\mathrm{Ge}) \le 2.038\times 10^{30}\,\mathrm{yr}$ ($M_I \ge 2\,\mathrm{GeV}$) and $\le 5.805\times 10^{29}\,\mathrm{yr}$ ($\bar{M} = 0.70\,\mathrm{GeV}$) are **NOT general limits**, but hold **only conditionally on BOTH (a) exact cancellation $\bar{m}_{\beta\beta}^{\rm Xe} = 0$ in $^{136}\mathrm{Xe}$ and (b) the central Dekens et al. (`2402.07993`) shell-model $\chi$EFT NMEs**.
2. **Prominent NME sensitivity, zero-crossing, and partial-cancellation diagnostics:**
   - Reported in the headline `## Result`, `## Derivation`, and `verify.py` the full uncorrelated $\pm 10\%$ $\mathcal{M}_{\rm Xe}(0)$ scan, its zero crossing ($\rho_{\rm Xe} = \rho_{\rm Ge}$), and the experimental $^{136}\mathrm{Xe}$ partial-cancellation thresholds required to guarantee any positive $^{76}\mathrm{Ge}$ residual at all.

### Old vs. New Numbers & Diagnostics (Theorem 4)

| Quantity | Old (`#12584`) | New (Revised `SOLUTION.md` & `verify.py`) |
| :--- | :--- | :--- |
| Central conditional $T_{1/2}^{\max}(^{76}\mathrm{Ge})$ (`M_I >= 2 GeV` / `M_bar = 0.70 GeV`) | Presented as `"imposing T1/2(76Ge) <= 2.038e30 yr ... and <= 5.805e29 yr"` | Explicitly framed as **double-conditional benchmarks** (exact $\bar{m}_{\beta\beta}^{\rm Xe}=0$ **and** Dekens shell-model NMEs): `2.038e30 yr` / `5.805e29 yr` |
| Uncorrelated $\pm 10\%$ shift of $\mathcal{M}_{\rm Xe}(0)$ alone (holding Ge & SD NMEs fixed) | Mentioned only in `verify.py` output (`Delta = 0.00170` / `0.13505`), no corresponding $T_{1/2}^{\max}$ or zero crossing | Prominently reported in `## Result` & `verify.py`: `-10%` (`M_Xe=2.430`) $\implies \Delta_{\rm Ge|Xe} = 0.13505$, conditional $T_{1/2}^{\max} = 4.968\times 10^{29}\,\mathrm{yr}$; `+10%` (`M_Xe=2.970`) $\implies \Delta_{\rm Ge|Xe} = 0.00170$, conditional $T_{1/2}^{\max} = 3.149\times 10^{33}\,\mathrm{yr}$ |
| Zero crossing ($\rho_{\rm Xe} = \rho_{\rm Ge}$) | *Not computed* | **$\mathcal{M}_{\rm Xe}^{\rm zero}(0) = 2.9633$ (`+9.75%` shift)** $\implies \Delta_{\rm Ge|Xe} = 0$, conditional $T_{1/2}^{\max}(^{76}\mathrm{Ge}) \to \infty$ |
| Partial-cancellation $^{136}\mathrm{Xe}$ threshold for guaranteed $|\bar{m}_{\beta\beta}^{\rm Ge}| > 0$ | *Not computed* | Universal $M_I \ge 2\,\mathrm{GeV}$: **$m_{\rm exp}^{\rm Xe} < 1.196\,\mathrm{meV} \iff T_{1/2}(^{136}\mathrm{Xe}) > 4.168\times 10^{29}\,\mathrm{yr}$**; peak $\bar{M}=0.70\,\mathrm{GeV}$: **$m_{\rm exp}^{\rm Xe} < 2.394\,\mathrm{meV} \iff T_{1/2}(^{136}\mathrm{Xe}) > 1.040\times 10^{29}\,\mathrm{yr}$** (KamLAND-Zen 800 `39.61 meV` / `3.8e26 yr` yields **zero** standalone $^{76}\mathrm{Ge}$ lower bound) |

---

## Additional Primary-Source & Numerical Accuracy Fixes Caught During Revision

1. **Corrected NuFIT 6.1 IO $\delta_{\rm CP}$ range and $f_\mu = 0$ history (Theorem 3):**
   - *Old (`#12584`):* Erroneously stated NuFIT 6.1 had $\delta_{\rm CP} \in [195^\circ, 366^\circ]$ and used $\delta = 0^\circ$ as a NuFIT 6.1 IO witness for $f_\mu = 0$.
   - *New (verified directly against `v61.tbl-parameters.pdf` and `2410.05380`):* NuFIT 6.1 IO actually has $\delta_{\rm CP} \in [202^\circ, 347^\circ]$ (`IC23 without SK`) and $[203^\circ, 335^\circ]$ (`IC24 with SK`). Both NuFIT 6.0 variants allowed $f_\mu(\mathrm{IO}) = 0$ (witness verified at $\sin^2\theta_{12}=0.340226, \delta=335^\circ \implies f_\mu = 1.92\times 10^{-33}$); in NuFIT 6.1, `IC24 with SK` already lifted $f_\mu^{\min}(\mathrm{IO})$ strictly above zero (certified via outward-rounded interval B&B in `verify.py` to $[4.569\times 10^{-5}, 4.577\times 10^{-5}]$), while `IC23 without SK` still allowed $f_\mu(\mathrm{IO}) = 0$ (witness verified at $\sin^2\theta_{12}=0.326620, \delta=347^\circ \implies f_\mu = 1.91\times 10^{-33}$). NuFIT 7.0 is accurately credited as the first release strictly closing $f_\mu(\mathrm{IO}) = 0$ and $f_\tau(\mathrm{IO}) = 0$ in **both** official analysis variants.
2. **Updated `#11245` MEG II reference value in `## Comparison with known results`:**
   - *Old (`#12584`):* Quoted `#11245`'s pre-revision value $\sqrt{U_e^2 U_\mu^2} < 1.27\times 10^{-5}$.
   - *New:* Updated to `#11245`'s accepted `revision-2` value $\sqrt{U_e^2 U_\mu^2} < 1.31\times 10^{-5}$ (with real-photon $\alpha(0)$).
3. **Eliminated floating-point cancellation in dipole loop function $G_\gamma(x)$ near $x = 1$ (Theorem 3, `verify.py`):**
   - *Old (`#12584`):* Evaluated $G_\gamma(x) = x(1 - 6x + 3x^2 + 2x^3 - 6x^2 \ln x)/(4(1-x)^4)$ down to $|x-1| = 10^{-6}$, suffering catastrophic cancellation near $x = 1$ (e.g., returning $2 G_\gamma(0.9999) = 3.2875$ instead of $0.2500$).
   - *New:* Implemented the analytic 5th-order Taylor expansion of $G_\gamma(1+t)$ (Alonso et al., `arXiv:1209.2679` Eq. (A.9), truncation error $< 2\times 10^{-15}$) for $|x - 1| < 10^{-2}$ with unit assertions at $x = 1$ and $x = 1 + 10^{-4}$.
4. **Primary-source equation, section, table, and figure reference audit:**
   - Verified every internal citation against the opened LaTeX sources and PDFs, fixing misnumbered labels from `#12584`: `2608.10062` Eq. (8), Eq. (15), Figs. 3–4, and End Matter ("Accidental symmetry of the texture-zero solution"); `2604.06345v2` Eq. (16); `hep-ph/0207229` Eq. (48) (all-$M_i$) vs Eq. (53) ($M_i \gg m_{Z,h}$); `0705.3221` Eqs. (43)–(44); `2612.38394` Secs. III–IV (Eqs. 3–8); `1209.2679` Eq. (A.9); `1908.02302` App. B; `2306.01040` Eq. (2.28); `2402.07993` Eq. (3.17), Sec. 4.2, Table 6; and `2407.10560` Eqs. (5.1)–(5.2), Fig. 9.
5. **Source-list hygiene (`## Sources`):**
   - Added all newly read primary sources (`1209.4051`, `1212.3808`, `1712.07611`, `0705.3221`, `hep-ph/9901206`, `1209.2679`, `#12584`) and removed three references cited in `#12584` that were not needed or opened in this revision (`2507.07345`, `2407.10717`, `2101.09255`). Every source listed in `## Sources` was directly opened and verified.
