# Revision Log for PC-000209 (Issue #11534 `revision-1`)

This revision addresses all three reviewer requests from Issue #11534 (`revision-1`) across `SOLUTION.md` and `verify.py`.

---

## Proposed Revised Issue Title
- **Before:** `[PC-209] Solution: Refutation of two 2026 hyperon-puzzle solutions and a mass bound M_max <= 1.91 Msun for linear-vector parity-doublet models`
- **After:** `[PC-209] Solution: Refutation of two 2026 hyperon-puzzle solutions and an m0-dependent mass bound for nucleonic linear-vector parity-doublet models`

---

## Point 1 — Correct Title and Headline Claims to an $m_0$-Dependent Bound & Scope the Chiral-Invariant-Mass Conclusion
**Reviewer request:**
> 1. Please correct the title and headline claims: 1.91 solar masses is your ceiling at m0 = 900 MeV only (your own table gives 3.43 at 750, 2.96 at 800, 2.46 at 850 and 2.03 at 890 MeV), so state the general result as an m0-dependent bound that falls below 2.01 solar masses only above about 891.5 MeV, and limit the statement that chiral-invariant-mass suppression alone cannot resolve the puzzle accordingly.

**Changes made:**
- **Modified sections:** Proposed issue title (above), `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation §2`, `## Verification`, `## Comparison with known results`), and `verify.py` (Section 2 header, full $m_0$-dependent table across $m_0 = 750\text{–}920\text{ MeV}$, and numerical crossover threshold calculations).
- **Before:** The issue title quoted `M_max <= 1.91 Msun` without specifying $m_0 = 900\text{ MeV}$; `## Which open part` stated broadly that "chiral-invariant-mass suppression alone cannot resolve PC-209" right after the $m_0 > 891.5\text{ MeV}$ bound without emphasizing that the general envelope permits $M_{\max} > 2.01\,M_\odot$ for $m_0 \le 891\text{ MeV}$.
- **After:**
  - Every headline statement presents the general bound explicitly as a monotonically decreasing **$m_0$-dependent ceiling** $M_{\max}^{\rm PDM,UB}(m_0)$ (on the converged `verify.py` grid—benchmarked to $<5\times 10^{-4}\,M_\odot$ against continuous-$u$ optimization and adaptive DOP853 TOV integration—under free-neutron crust matching at $0.5\,n_0$: **$3.429\,M_\odot$** at $750\text{ MeV}$, **$2.964$** at $800$, **$2.463$** at $850$, **$2.140$** at $880$, **$2.028$** at $890$, **$1.913$** at $900$, **$1.796$** at $910$, **$1.675\,M_\odot$** at $920\text{ MeV}$).
  - Numerical crossover thresholds $m_0^*$ are computed and tabulated for **$2.08\,M_\odot$**, **$2.01\,M_\odot$**, and **$2.00\,M_\odot$** under every low-density treatment:
    - $\chi$EFT@$1.0\,n_0$ ($P(n_0)\le 3.8\text{ MeV/fm}^3$): $873.5, 880.7, 881.7\text{ MeV}$
    - Realistic SLy4-like crust@$0.5\,n_0$ ($P(0.5\,n_0)=0.38\text{ MeV/fm}^3$): $885.0, 891.2, 892.0\text{ MeV}$
    - Free-neutron crust@$0.5\,n_0$ ($P(0.5\,n_0)=1.15\text{ MeV/fm}^3$): $885.4, 891.6, 892.5\text{ MeV}$
    - Uncrusted bounded-$u$ ($u\le 1.55\times 10^{-4}\text{ MeV}^{-2}$, $\epsilon_{\rm surf}=1\text{ MeV/fm}^3$): $887.5, 893.2, 894.0\text{ MeV}$
    - Pure uncrusted unbounded-$u$ envelope ($\epsilon_{\rm surf}=1\text{ MeV/fm}^3$): $908.3, 916.1, 917.2\text{ MeV}$
  - The exclusion of chiral-invariant-mass suppression alone in the general linear-vector PDM class is now strictly limited to **$m_0 > m_0^*$** (while clearly distinguishing this from Gao's specific Table VII models, which fail $2.01\,M_\odot$ across all $m_0 = 500\text{–}900\text{ MeV}$ due to their $\beta$-equilibrium error and soft Table VII scalar potential).

---

## Point 2 — Replace `'unconditionally'` / `'zero assumptions'` with Explicit Assumptions, Prove Sub-Causality Analytically, and Quantify Low-Density Crust Dependence
**Reviewer request:**
> 2. Please replace 'unconditionally' and 'zero assumptions' with the actual assumptions (or prove the bound without them): the envelope contains only positive-parity nucleons and leptons (no N*(1535) or hyperons), its sub-causality and m_min dominance are checked numerically on finite grids, and it is replaced below 0.5 n0 by your free-neutron crust, which matters because in our rerun of your functions with the envelope kept down to low density (surface at 1 MeV/fm^3) the m0 = 900 MeV ceiling became about 2.13 rather than 1.91 solar masses.

**Changes made:**
- **Modified sections:** `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation §2.1–2.3`, `## Verification`, `## Comparison with known results`) and `verify.py` (docstrings, `verify_analytical_subcausality_and_dPdm`, `eos_beta_with_Nstar`, `pdm_ub_tov_mass`, Section 2 output & Section 4 assertions).
- **Removed wording:** All occurrences of `"unconditionally"`, `"unconditional"`, `"zero assumptions"`, and `"first-principles"` were removed from both `SOLUTION.md` and `verify.py`.
- **New analytical proof (removing the finite-grid sub-causality assumption):** In `§2.2 Step 3`, we prove analytically via positive-definiteness of the composition Hessian $H\succ 0$ and the Schur-complement inequality on $\epsilon_{\rm ref}(n_B)=\min_{x_p\in[0,1/2]} f(n_B,x_p)$ that $0 < c_s^2(n_B;m_N,C_\omega,u) \le n_B f_{nn}/f_n < 1$ for every $n_B>0, m_N>0, C_\omega\ge 0, u\ge 0$ (explicitly covering the $x_p=0$ pure-neutron boundary, proton-onset continuity, and the muon threshold without $0/0$ division). Because pointwise suprema preserve monotonicity and the $1$-Lipschitz property, both $P_{\rm env}^{(2D)}(\epsilon;m_0)$ and $P_{\rm env}(\epsilon;m_0)$ satisfy $0\le\Delta P/\Delta\epsilon\le 1$ analytically, proving $P_{\rm act}(\epsilon)\le P_{\rm env}^{(2D)}(\epsilon;m_0)$ (including across Maxwell-constructed first-order phase transitions) without any finite-grid sub-causality check.
- **Explicit assumptions & new numerical audits (`§2.1`, `§2.2 Step 5`, `§2.3`, `verify.py` Section 2):**
  1. **Positive-parity nucleons and leptons only (and no isovector scalar $\delta$ meson):** Stated explicitly in `## Result`, `§2.1`, and `## Comparison`. We also added `eos_beta_with_Nstar` to test including $N^*(1535)$ at its chiral-restored lower mass bound $m_{N,-}=m_0$ ($\sigma=0$): for all $m_0\in[850,900]\text{ MeV}$ (covering the entire exclusion region), adding $N^*$ strictly lowers $P_{\rm env}$ ($\max[P_{\rm env}(N+N^*)-P_{\rm env}(N)] = 0.00\text{ MeV/fm}^3$, softening by up to $-85.2\text{ MeV/fm}^3$), whereas at $m_0=750,800\text{ MeV}$ it can slightly raise $P_{\rm env}$ by $+17.3\text{–}27.9\text{ MeV/fm}^3$ at $\epsilon\sim 5870\text{–}6000\text{ MeV/fm}^3$.
  2. **Finite-grid $m_{\min}$ dominance, $u$-supremum, and TOV monotonicity:** Explicitly labeled as numerically verified on finite grids (expanded to all $m_0\in\{750,800,850,880,890,900\}\text{ MeV}$, $m_N\in[m_{\min},939]\text{ MeV}$, $\epsilon\ge 1\text{ MeV/fm}^3$, and converged $u$ grids: max excess $= 0.00$, plus verification of the closed-form Hessian derivative $(\partial P_{\rm ref}/\partial m_N)_{\epsilon,u}/n_s \le -1.43\times 10^{-4} < 0$ across parameter space including $64$ pure-neutron $x_p=0$ points, and explicit TOV softening stress tests at $m_0=900\text{ MeV}$).
  3. **Low-density crust-matching dependence & direct reproduction of the reviewer's $\sim 2.13\,M_\odot$ rerun:**
     - Verified directly that Gao's Table VII models lie strictly below our analytic free-neutron crust for all $\epsilon\le\epsilon_{\rm cc}=76.86\text{ MeV/fm}^3$ ($P_{\rm Gao}(0.5\,n_0)=0.093\text{–}0.425 < P_{\rm free\,n}(0.5\,n_0)=1.147\text{ MeV/fm}^3$), and compared against a realistic SLy4-like crust ceiling $P(0.5\,n_0)=0.38\text{ MeV/fm}^3$ ($1.908$ vs. $1.913\,M_\odot$ at $m_0=900\text{ MeV}$).
     - Reproduced the reviewer's uncrusted rerun explicitly: keeping the unbounded-$u$ envelope down to surface $\epsilon_{\rm surf}=1.0\text{ MeV/fm}^3$ gives **$M_{\max}(900) = 2.128\,M_\odot$** ($R=33.9\text{ km}, P_c=8.6\text{ MeV/fm}^3$) on $n_B\ge 0.01\,n_0$ and **$2.160\,M_\odot$** ($R=38.0\text{ km}, P_c=5.4\text{ MeV/fm}^3$) on $n_B\ge 10^{-4}\,n_0$ (rising to **$2.316\,M_\odot$**, $R=79.8\text{ km}, P_c=0.88\text{ MeV/fm}^3$ at $\epsilon_{\rm surf}=0.01\text{ MeV/fm}^3$), shifting $m_0^*(2.01)$ from $891.6\text{ MeV}$ to $916.1\text{ MeV}$.
     - Diagnosed the physical mechanism: taking $\sup_{u\ge 0}$ at sub-saturation density selects $u_{\rm opt}(n_B)\propto n_B^{-2/3}\to\infty$ ($S_0\to\infty$, alongside artificial $\Delta V=0$ and $m_N=m_{\min}<939\text{ MeV}$), generating a giant sub-saturation $\Gamma\approx 4/3$ polytrope ($P_{\rm env}(76.86)=4.00\text{ MeV/fm}^3$). Capping $u\le 1.55\times 10^{-4}\text{ MeV}^{-2}$ (corresponding to $S_0\le 35.7\text{–}36.9\text{ MeV}$ at $\lambda_{\omega\rho}=0$ and exceeding Gao's Table VII $g_\rho^2/m_\rho^2\le 1.45\times 10^{-4}\text{ MeV}^{-2}$) **without any crust replacement** ($\epsilon_{\rm surf}=1\text{ MeV/fm}^3$) already restores $M_{\max}(900)=1.926\,M_\odot$ ($m_0^*(2.01)=893.2\text{ MeV}$).

---

## Point 3 — Correct Hyperon Potentials Attributed to Gao (Table VIII vs. Recomputed Values)
**Reviewer request:**
> 3. Please correct the hyperon potentials attributed to Gao: Table VIII of arXiv:2602.12503 prints U_Lambda from -141.87 to -48.94 MeV and U_Xi from -133.81 to -68.93 MeV, whereas the ranges you quote (-140.9 to -48.9 and -139.6 to -68.6 MeV) are your recomputed values and should be labelled as such, with the difference noted.

**Changes made:**
- **Modified sections:** `SOLUTION.md` (`## Result`, `## Derivation §1.3`, `## Verification`, `## Comparison with known results`) and `verify.py` (Section 1 `GAO_TAB8_PRINTED` comparison, HVH diagnostic, and Section 4 assertion).
- **Before:** `SOLUTION.md §1.3` attributed our recomputed Eq. (65) ranges (`U_Lambda in [-140.9, -48.9] MeV`, `U_Xi in [-139.6, -68.6] MeV`, previously mislabeled Eq. (64)) directly to Gao's Table VIII without printing Table VIII's verbatim numbers or explaining the discrepancy.
- **After:**
  - Verified Table VIII and the hyperon-potential equation number (`eq_Ypotential` = **Eq. (65)**, since Eq. (64) is $P_{\rm total}=-\Omega_{\rm total}$) directly from the LaTeX source of `arXiv:2602.12503v1` (`main.tex` lines 945–970) and quoted Gao's verbatim Table VIII values:
    - $U_\Lambda^{\rm Tab.VIII} = -141.87, -120.19, -99.31, -77.03, -48.94\text{ MeV}$ (range $[-141.87, -48.94]\text{ MeV}$),
    - $U_\Sigma^{\rm Tab.VIII} = +80, +64.15, +48.98, +32.88, +13.98\text{ MeV}$ (range $[+13.98, +80]\text{ MeV}$),
    - $U_\Xi^{\rm Tab.VIII} = -133.81, -118.73, -104.41, -88.61, -68.93\text{ MeV}$ (range $[-133.81, -68.93]\text{ MeV}$).
  - Separately labeled our recomputed values from solving the Table VII SNM $\sigma$-gap equation and literally evaluating Eq. (65) ($U_\Lambda \in [-140.91, -48.91]\text{ MeV}$, $U_\Sigma \in [+13.95, +80.08]\text{ MeV}$, $U_\Xi \in [-139.58, -68.64]\text{ MeV}$).
  - Diagnosed and verified both causes of the difference (tabulated in `§1.3` and asserted in `verify.py`):
    1. For $U_\Xi$, Gao subtracted the PDG $\Xi$ mass ($1318\text{ MeV}$) instead of the model's predicted vacuum mass $m_\Xi(f_\pi)=1324.64, 1322.38, 1320.33, 1318.82, 1318.25\text{ MeV}$ (Table IV), shifting $U_\Xi$ upward by $+6.64, +4.38, +2.33, +0.82, +0.25\text{ MeV}$.
    2. Using the 2-decimal rounded scalar-potential parameters from Table VII in the SNM gap equation slightly shifts $\sigma_{\rm sat}$ relative to HVH saturation $\sqrt{k_{F0}^2 + m_N(\sigma_{\rm sat})^2} + V_{\omega N} = 923\text{ MeV}$ ($0.03\text{–}1.0\text{ MeV}$ shift). Evaluating HVH saturation and subtracting $1318\text{ MeV}$ reproduces every entry of Table VIII to $\le 0.07\text{ MeV}$.
  - Reported required SU(6)-violating vector ratios $x_{\omega\Lambda}, x_{\omega\Xi}$ computed from both Gao's printed Table VIII (for both Gao's stated $U_\Xi = -20\text{ MeV}$ and $U_\Xi = -18\text{ MeV}$: $x_{\omega\Lambda} = 1.57\text{–}1.62$, $x_{\omega\Xi} = 1.28\text{–}2.67$ [$-20$] / $1.30\text{–}2.77$ [$-18$]) and our recomputed Eq. (65) potentials ($x_{\omega\Lambda} = 1.57\text{–}1.61$, $x_{\omega\Xi} = 1.35\text{–}2.75$).

---

## Additional Verification & Citation Cleanups
- **Sources & equation hygiene (`## Sources`, `§1`, `§3`):** Verified all 10 listed sources and all cited equation/section numbers directly from opened LaTeX sources / HTML / arXiv abstracts; corrected `arXiv:2602.12503v1` hyperon-potential citation from Eq. (64) to Eq. (65), replaced PDF page numbers with invariant section/equation citations, corrected missing first author on `arXiv:2501.09881` (**Asanosuke Jinno**, Koichi Murase, Yasushi Nara) and verbatim title of `arXiv:2612.14979`, removed casual `exact` wording and machine-local paths, and omitted `PMC11343204` because the PMC endpoint returned an anti-bot CAPTCHA gate and was not opened.
- **Prior-submission record (`## Comparison with known results`):** Updated the GitHub search note to reference Issue #11534 (this submission's prior version) accurately.
- **Clean verification execution:** Ran `python3 -W error verify.py` from an isolated working directory — exit code `0`, zero warnings, runtime `118.22 s` (< 3 min limit), reproducing every number in `SOLUTION.md` and `CHANGES.md` verbatim.
