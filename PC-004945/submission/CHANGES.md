# Changes in Revision of PC-004945 (Issue #12906)

## Reviewer Request Addressed

> **Request 1 (from issue #12906):** "Please withdraw or redo the Class 2B statement that O(1) backreaction occurs inside a valid EFT (summary table, Sec. 3.2, comparison item (d) and verify.py). The value rho_fl = c_D m_in^4 is computed on an unchanged trajectory and comes out at 267 to 2230 times the field's kinetic energy K, although you note that the throat potential is much smaller than K, and it is carried by momenta of order 1e15 M_s (keeping only k < M_s in your formula gives rho_fl/K of about 1e-27 at lambda_s = 100). This shows that the calculation leaves the EFT, not that a backreaction has been computed within it, so any revised value should conserve energy and state its momentum cutoff."

---

## Summary of Changes

### 1. Withdrawal & Complete Rederivation of Class 2B Backreaction and EFT Analysis
Updated **Summary Table (`## Result`)**, **Section 3.2**, **`## Verification`**, **Comparison item (d)** (and the Brax `1203.4812` comparison bullet (iii)), and **`verify.py` (`run_section2_dilaton` & new `solve_eddp_hartree`)**:

- **Withdrew the false claim** that Class 2B achieves $\mathcal{O}(1)$ backreaction inside a valid EFT at TeV-scale $M_s$, and removed the old `verify.py` assertion `assert ... rho_K > 1.0`.
- **Derived exact explicit-cutoff Born energy density** $\rho_{\delta\phi}^{\rm(Born)}(k < \Lambda_{\rm UV}) = c_D(q_{\rm cut}) m_{\rm in}^4$ ($q_{\rm cut} = \Lambda_{\rm UV} t_c$):
  - For $k_{\rm peak} \gg \Lambda_{\rm UV}$, derived the closed-form identity $\rho_{\delta\phi}^{\rm(Born)}(k < \Lambda_{\rm UV})/K \simeq \frac{3\Sigma^2}{4\pi^2 v_{\rm hit}^4}(\Lambda_{\rm UV}/M_{\rm Pl})^2$ (independent of $\lambda_s$).
  - Derived the global maximum over all $M_s$ at the universal point $q_* = \arg\max_q[q^{-4/3}c_D(q)] = 0.2237$ ($C_* = 1.9913\times 10^{-2}$).
- **Exposed throat perturbative unitarity failure ($|V_{\rm eff}^{(4)}(0)| > 1$) & proved universal valid-EFT no-go identity:**
  - Expanding the canonicalized throat potential $V_{\rm eff}(\phi) = \frac{1}{2}m_{\rm in}^2\phi^2 - \frac{1}{24}\frac{m_{\rm in}^2}{\phi_{\rm cross}^2}\phi^4 + \dots$ gives $|V_{\rm eff}^{(4)}(0)| = (m_{\rm in}/\phi_{\rm cross})^2$ and establishes the strict threshold hierarchy $M_{s,\rm unit} > M_{s,\rm CW} \gtrsim M_{s,\rm EFT}$.
  - Proved the exact algebraic identity $\rho_{\delta\phi}^{\rm(Born)}(k < \Lambda_{\rm UV})/K \le 2c_D(\infty)|V_{\rm eff}^{(4)}(0)|\eta_D^2 = 0.01615|V_{\rm eff}^{(4)}(0)|\eta_D^2$, showing that rapid non-adiabatic throat crossing ($\eta_D < 1$) inside a perturbatively unitary throat EFT ($|V_{\rm eff}^{(4)}(0)| \le 1$) can never produce $\mathcal{O}(1)$ backreaction.
- **Implemented exact energy-conserving coupled Hartree/Bogoliubov solver (`solve_eddp_hartree`) with explicit momentum cutoffs:**
  - Conserves total energy $E_{\rm tot} = \frac{1}{2}\dot{\bar\phi}^2 + V_{\rm eff}(\bar\phi) + \rho_{\delta\phi}(k < \Lambda_{\rm UV})$ to $E_{\rm err} < 10^{-8}$ and Bogoliubov unitarity to $< 10^{-11}$.
  - Verified unperturbed crossing inside/near EFT ($M_s = 2.44\times 10^8, 1.82\times 10^8\,\mathrm{GeV}$, $\Lambda_{\rm UV} = M_s$) matching the cutoff Born integral to $< 0.1\%$.
  - Verified at broken-EFT TeV scale ($M_s = 2.44\,\mathrm{TeV}, A_2 = 10^{30}$) that:
    - Cutting at $k < M_s$ exposes an unrenormalized, $\ln\Lambda_{\rm UV}$-sensitive 1-loop vacuum polarization barrier (elastic reflection at $s_{\min} = 5.334$ / $8.439$, matching the analytical sudden-limit prediction $5.332$ / $8.439$, shifting to $4.315$ / $5.915$ at $0.1 M_s$ / $10 M_s$) caused by $|V_{\rm eff}^{(4)}(0)| \sim 10^{37} \gg 1$, rather than valid-EFT particle production.
    - Formal uncutoff extrapolation ($[0.01/t_c, 8/t_c]$) enforces $E_{\rm fl}/K < 1$ (`0.9028` / `0.9951`, with $k_{\rm IR}$ sensitivity to `0.4934` at $k_{\rm IR} = 8\times 10^{-4}/t_c$), carried entirely by super-cutoff modes $k_{\rm peak} \sim 2.4\text{--}4.3\times 10^{14} M_s$, confirming complete EFT breakdown rather than valid-EFT backreaction.
- **Reclassified Class 2B in Comparison item (d):** Moved Class 2B out of item (d) and paired it with Class 1B in item (c) (throat-crossing EFT breakdown with strictly negligible valid-EFT backreaction).

### 2. Consistency Audit & Fixes Across Other Classes and References
- **Class 1B (`## Result`, Sec. 2.2, `verify.py`):** Applied the same explicit momentum cutoff ($k < M$) and throat unitarity diagnostic ($|V_{\rm eff}^{(4)}(0)| = 3(m_{\rm in}/\phi_c)^2$) for full consistency with Class 2B, replacing the uncutoff quote `7.02e-8` at $M = 10^4\,\mathrm{GeV}$ with the EFT-cutoff value `1.63e-26` (global max `1.39e-20`, unitarity-safe $\le 2.29\times 10^{-22}$), and refined continuous $q_{\rm peak} = 0.66579$ (previously discrete grid value `0.66527`).
- **Class 3B & 3C (`## Result`, Secs. 4.3–4.4):** Explicitly stated the momentum integration windows (`[0.05 k_D, 12 k_D]` and `[0.04 k_ex, 12 k_ex]`) and clarified that the energy-conserving Hartree values $E_{\rm fl}/K \approx 0.78\text{--}0.83$ in the strong-backreaction regime represent formal extrapolations signaling simultaneous onset of dissipation and EFT breakdown (matching `1310.5149` Sec. V.C).
- **Converged Class 2B Fourier integral (`verify.py`):** Replaced truncated `quad(..., 200)` with piecewise-linear Filon cosine quadrature on $s \in [0, 5000]$, eliminating tail truncation (`q_pk`: `0.36731` $\to$ `0.36892`, ODE vs Born error improved from `2.62e-3` to `9.48e-4`, ~50x faster).
- **Corrected bibliographic errors in `## Sources` & section citations:** Verified all primary sources directly from arXiv LaTeX/metadata and fixed three corrupted entries from the previous submission:
  - `1607.07877`: fixed title (*Quartic Chameleons: Safely Scale-Free in the Early Universe*) and page (`104049`, was `104047`).
  - `2206.02130`: fixed author (`H. Chen`, was `Y.-C. Chen`) and title (*Towards a unified interpretation of the early Universe in $R^2$-corrected dark energy model of $F(R)$ gravity*).
  - `2603.28881`: fixed author (`S. Sevillano Muñoz`, was `D. Sevillano Muñoz`) and added full PRD 114, 043541 (2026) citation.
  - Corrected `1203.4812` section citation from `Sec. II.3` to `Sec. II.C` and added `hep-th/9401069` (Damour & Polyakov 1994, cited inline in Sec. 3.2 with journal DOI).
- **Final polish & assertions:** Standardized `## Claim` to `full solution` (moving the scope caveat to `## Result`), added an explicit `E_err < 1e-7` energy-conservation assertion and printout across all 10 Class 3B Ratra-Peebles Hartree runs in `verify.py` (max `2.46e-8`), removed a local `file://` path link inside `SOLUTION.md`, and stated the exact thermodynamic precision ($\le 2.6\times 10^{-3}$) of the smooth lattice-QCD-inspired crossover parameterization.

---

## Old vs. New Numbers Table

| Quantity (at $\phi_i = 0.01 M_{\rm Pl}$) | Previous Submission | Revised Submission | Notes |
| :--- | :--- | :--- | :--- |
| **Class 2B:** $\rho_{\delta\phi}/K$ at $\lambda_s = 100, A_2 = 10^{30}$ ($M_s = 2.44\,\mathrm{TeV}$) | `267` (claimed valid-EFT BR; uncutoff, fixed trajectory) | **`1.00e-27`** (Born, $k < M_s$); **`2.00e-31`** ($k < M_{\rm eff}$); formal uncutoff Hartree **`0.9028 < 1`** ($E_{\rm err} = 5.85\times 10^{-9}$, $k_{\rm peak} = 2.38\times 10^{14}M_s$) | Old value violated energy conservation & used $k \sim 10^{15}M_s$; throat also has $\lvert V_{\rm eff}^{(4)}(0)\rvert = 5.77\times 10^{36}$ |
| **Class 2B:** $\rho_{\delta\phi}/K$ at $\lambda_s = 170, A_2 = 10^{30}$ ($M_s = 2.44\,\mathrm{TeV}$) | `2.23e3` (claimed valid-EFT BR; uncutoff, fixed trajectory) | **`1.00e-27`** (Born, $k < M_s$); **`6.92e-32`** ($k < M_{\rm eff}$); formal uncutoff Hartree **`0.9951 < 1`** ($E_{\rm err} = 6.36\times 10^{-9}$, $k_{\rm peak} = 4.29\times 10^{14}M_s$) | Throat has $\lvert V_{\rm eff}^{(4)}(0)\rvert = 1.39\times 10^{38}$ and fixed-bg $k_{\rm peak} = 1.95\times 10^{15}M_s \approx 1.95 M_{\rm Pl}$ |
| **Class 2B:** Global $\max_{M_s} \rho_{\delta\phi}(k < M_s)/K$ ($\lambda_s = 1, 100, 170$) | *(not computed)* | **`6.34e-21`**, **`2.94e-18`**, **`5.97e-18`** | Peaks universally at $q_* = 0.2237$; unitarity-safe ($M_s \ge M_{s,\rm unit}$) strictly $\le$ **`8.31e-23`** |
| **Class 2B:** Throat unitarity threshold $M_{s,\rm unit}$ ($\lvert V_{\rm eff}^{(4)}(0)\rvert = 1$) | *(omitted)* | **`3.26e7`**, **`3.26e9`**, **`5.54e9 GeV`** ($\lambda_s = 1, 100, 170$) | Strictly exceeds $M_{s,\rm EFT} =$ `9.92e6`, `2.14e8`, `3.04e8 GeV` |
| **Class 2B:** Hartree $k < M_s$ at $M_s = 2.44\times 10^8\,\mathrm{GeV}$ ($\lambda_s = 100$) | *(not computed)* | **`2.146e-18`** (unperturbed, $E_{\rm err} = 0.00$; Born `2.147e-18`) | Energy-conserving Hartree confirms zero valid-EFT backreaction |
| **Class 2B:** Hartree $k < M_s$ at $M_s = 2.44\,\mathrm{TeV}$ ($\lambda_s = 100, 170$) | *(not computed)* | Elastic 1-loop barrier reflection at $s_{\min} =$ **`5.334`**, **`8.439`** ($E_{\rm err} \le 3.8\times 10^{-14}$; analytic sudden limit `5.332`, `8.439`) | Shifts with $\Lambda_{\rm UV}$ (`4.315` at $0.1 M_s$, `5.915` at $10 M_s$), confirming 1-loop EFT breakdown |
| **Class 2B:** Spectrum $q_{\rm peak}$, $c_D(\infty)$, ODE err | `0.36731`, `8.0749e-3`, `2.62e-3` ($s_{\max} = 200$) | **`0.36892`**, **`8.0761e-3`**, **`9.48e-4`** ($s_{\max} = 5000$) | Eliminated $s = 200$ tail truncation |
| **Class 1B:** $\rho_{\delta\phi}/K$ at $M = 10^4\,\mathrm{GeV}$ | `7.02e-8` (uncutoff) | **`1.63e-26`** ($k < M$; global max **`1.39e-20`**; unitarity-safe $\le$ **`2.29e-22`**) | Consistent explicit cutoff $k < M$; $M_{\rm unit}^{\rm(1B)} = 4.18\times 10^7\,\mathrm{GeV}$, $q_{\rm peak} = 0.66579$ |
