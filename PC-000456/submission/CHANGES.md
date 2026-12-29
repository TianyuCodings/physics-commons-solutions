# Revision Summary for PC-000456 (Issue `#11868`, `pc-intake:revision-1`)

This document details every change made in `/workspace/submission/PC-000456/SOLUTION.md` and `/workspace/submission/PC-000456/verify.py` in direct response to the three numbered reviewer requests on GitHub issue `#11868` (`OpenRSI-Foundation/physics-commons`), together with additional numerical precision corrections identified during our direct audit of the primary figures and TeX/XML sources.

---

## Response to Reviewer Requests

### Reviewer Request 1: Redo the central $B_2$ spin-lattice comparison at the couplings that belong to $1.8$ and $2.65\text{ GPa}$

> **Reviewer comment**: *"Please redo the central B2 spin-lattice comparison at the couplings that belong to 1.8 and 2.65 GPa: your own J(P) formulas give alpha of about 0.667-0.675 and 0.696-0.700 there, while the 4.11x and >8.86x threshold ratios are taken between alpha of about 0.69-0.70 and 0.77-0.78 (roughly 4 GPa or more at the upper end), so the 4.4x-10x stiffening factors do not follow (a rough extrapolation of your own threshold points suggests about 1.5x)."*

**What was wrong in the previous draft**:
- In Part I of the previous draft, $\lambda_{B_2}^{\mathrm{crit}}(\alpha)$ was evaluated across $\bar{\alpha} = 0.6891 \to 0.7758$ (from eyeballed points on the dashed blue series-expansion curve of Boos et al. 2019 Fig. 2a) and $\alpha = 0.70 \to 0.77$ (Boos Fig. S1 to Xi et al. 2023 Fig. 3a), producing threshold ratios of $4.11\times$ and $>8.86\times$ and required stiffening factors of $>4.37\times$ to $>10.04\times$.
- However, under both published linear $J(P), J_D(P)$ parameterizations, $\alpha = 0.775$ is not reached until **$P = 4.18\text{ GPa}$** (Guo et al. 2020/2025) to **$4.64\text{ GPa}$** (Shi et al. 2022), far outside the $1.8\text{--}2.65\text{ GPa}$ window of Cui et al. (2025).

**How it was fixed**:
- We now evaluate the entire Part I comparison strictly at the couplings belonging to $1.8$ and $2.65\text{ GPa}$:
  - **Shi et al. (2022, `PMC9050886`)**: $J_D(P) = 81.5 - 5.13 P\text{ K}$, $J(P) = 51.345 - 1.43 P\text{ K}$ ($J(0)/J_D(0) = 0.63$) $\implies \alpha(1.8\text{ GPa}) = 0.6749 \to \alpha(2.65\text{ GPa}) = 0.7003$, with $\bar{J}_D(1.8)/\bar{J}_D(2.65) = 1.0642$.
  - **Guo et al. (2020, 2025, 2026)**: $J_D(P) = 75.0 - 8.3 P\text{ K}$, $J(P) = 46.7 - 3.7 P\text{ K}$ $\implies \alpha(1.8\text{ GPa}) = 0.6667$ (inside the DS phase, below $\alpha_{c1} = 0.675(2)$) $\to \alpha(2.65\text{ GPa}) = 0.6961$, with $\bar{J}_D(1.8)/\bar{J}_D(2.65) = 1.1331$.
  - We also evaluate the pure-EP sub-window from Boos's $D=10$ iPEPS EP onset $\alpha_{c1}^{\mathrm{EP}} = 0.6770 \to \alpha_{\mathrm{Shi}}(2.65\text{ GPa}) = 0.7003$.
- We replaced the eyeballed series-expansion points and the $\alpha = 0.77$ Xi et al. comparison with an exact vector-coordinate extraction of **Boos et al. (2019) Fig. 2(a)** (separating the primary solid-black iPEPS boundaries from the dashed-blue SE boundaries), **Fig. S1** ($w \to 0$ extrapolated iPEPS energies at $\alpha = 0.700$ with their $1\sigma$ error bars), **Fig. 1(b,c)**, and **Fig. S2**, plus $N=20$ Lanczos ED at the four exact couplings $\alpha \in \{0.6667, 0.6749, 0.6961, 0.7003\}$ (replacing the old $\alpha = 0.65, 0.70, 0.77$ grid).
- The corrected $1.8 \to 2.65\text{ GPa}$ threshold ratios and required elastic stiffening factors $K_{\mathrm{req}} = K(2.65)/K(1.8)$ are:
  - **Shi $J(P)$ ($0.6749 \to 0.7003$)**: $\lambda_{B_2}^{\mathrm{crit}} = 1.129 \to 0.669$ (**$1.69\times$**, **$K_{\mathrm{req}} > 1.80\times$**); direct Boos Fig. 2(a) iPEPS $\delta_c$ ratio $0.1197 \to 0.0856$ (**$1.40\times$**, **$K_{\mathrm{req}} > 1.49\times$**).
  - **EP onset $\to$ Shi $2.65\text{ GPa}$ ($0.6770 \to 0.7003$)**: $\lambda_{B_2}^{\mathrm{crit}} = 0.879 \to 0.669$ (**$1.31\times$**, **$K_{\mathrm{req}} > 1.40\times$**; even at Boos Fig. S1 $+1\sigma$, $1.15\times$ and $K_{\mathrm{req}} > 1.22\times$); direct iPEPS $\delta_c$ ratio $0.1170 \to 0.0856$ (**$1.37\times$**, **$K_{\mathrm{req}} > 1.45\times$**).
  - **Guo $J(P)$ ($0.6667 \to 0.6961$)**: $\lambda_{B_2}^{\mathrm{crit}} = 1.807 \to 0.714$ (**$2.53\times$**, **$K_{\mathrm{req}} > 2.87\times$**); direct iPEPS $\delta_c$ ratio $0.1498 \to 0.0915$ (**$1.64\times$**, **$K_{\mathrm{req}} > 1.85\times$**).
- All stale ratios ($4.11\times$, $>8.86\times$, $>8.0\times$, $>4.37\times$, $>10.04\times$) have been removed from `SOLUTION.md` and `verify.py`. (A clearly labeled one-sentence secondary sensitivity note records what happens if nonlinear $J_D(P)$ softening pushed $\alpha(2.65\text{ GPa})$ near the 3D EP–AFM boundary $\alpha_{c2}(\mathrm{3D}) \approx 0.745$: iPEPS $\delta_c(0.745) = 0.0401$, giving a $2.92\times\text{--}2.99\times$ drop—reinforcing, never reversing, the main result.)

---

### Reviewer Request 2: Restate the conclusion to match the corrected numbers, support thresholds below $\alpha = 0.69$, and state that the calibrated model shows no FP phase at either pressure

> **Reviewer comment**: *"Please restate the conclusion to match the corrected numbers, giving support for the thresholds below alpha = 0.69 and saying that the quoted couplings (0.16-0.29) lie below your FP thresholds throughout this window, so the model as calibrated shows no FP phase at either pressure rather than an observed EP-to-FP sequence."*

**How it was fixed**:
1. **Direct thermodynamic-limit support below $\alpha = 0.69$** (no uncontrolled extrapolation):
   - From the exact vector paths of **Boos et al. (2019) Fig. 2(a)**, we extracted both low-$\alpha$ phase boundaries directly inside $\bar{\alpha} \in [0.6619, 0.6772]$:
     - The **6-point iPEPS DS–EPP boundary** ($\bar{\alpha} \in [0.6696, 0.6768]$) obeys the exact $A_2$-even parabola $\bar{\alpha}_{\mathrm{DS-EP}}(\delta) = 0.67699 - 0.45947\,\delta^2$ (max residual $1.9\times 10^{-4}$), determining $|\partial e_{\mathrm{EP}}/\partial\alpha| = 0.5746$ (matching Boos Fig. 1b $2|c_{\mathrm{NN}}^{\mathrm{EP}}| = 0.5870$ to $2.1\%$) and $\chi_{B_2}^{\mathrm{EP}} = 0.5280$, which confirms EP remains strictly undistorted ($\delta_{\mathrm{EP}}^* = 0$) for all $\lambda_{B_2} < (2\chi_{B_2}^{\mathrm{EP}})^{-1} = 0.947$.
     - The **7-point combined iPEPS+SE DS–FPP boundary** ($\bar{\alpha} \in [0.6619, 0.6772]$, where $e_{\mathrm{DS}} = -\frac{3}{8}\bar{J}_D$ is exact by Theorem 1 and Boos Fig. S5 verifies iPEPS/SE agreement on $e_{\mathrm{FP}}$ to $<10^{-5}\,\bar{J}_D$) obeys $\bar{\alpha}_{\mathrm{DS-FP}}(\delta) = 0.68011 - 0.05119\,\delta - 0.27428\,\delta^2$ (max residual $6.5\times 10^{-4}$). Crucially, it contains an explicit iPEPS data point **directly at $\alpha_{\mathrm{Guo}}(1.8\text{ GPa}) = 0.6667$** ($J'/J_2 = 0.5800, r_c = 0.7399, \delta_c = 0.1495$). Combined with Boos Fig. S1 at $\alpha = 0.700$ ($\Delta e_0 = 1.152 \pm 0.289 \times 10^{-3}\,\bar{J}_D$), this determines $|\partial e_{\mathrm{FP}}/\partial\alpha| = 0.6068$ (matching Fig. 1c $2|c_{\mathrm{NN}}^{\mathrm{FP}}| = 0.6170$ to $1.6\%$), $\Delta c_{\mathrm{FP}}^{(0)} = 0.1242$ (matching corrected Fig. 1c $\Delta c = +0.114$), and $\chi_{B_2}^{\mathrm{FP}}(0) = 0.3329$.
     - Directly from the iPEPS point $\delta_c = 0.1495$ at $\alpha = 0.6667$ and Hellmann–Feynman integration, we prove a **model-independent operator lower bound** $\lambda_{B_2}^{\mathrm{crit}}(0.6667) \ge 4\delta_c / \Delta c_{\mathrm{upper}} = 0.598$ even at the absolute quantum ceiling $\Delta c_{\mathrm{upper}} = 1$, and $\ge 1.633$ using Boos Fig. S2's $\Delta c \le 0.3661$.
   - We also ran $N=20$ Lanczos ED directly at $\alpha = 0.6667, 0.6749, 0.6961, 0.7003$, confirming exact DS insensitivity ($e_0 = -0.375000, \chi_{B_2} = 0$) at both $1.8\text{ GPa}$ couplings and smooth $\chi_{B_2} = 0.1391, 0.1317$ at $2.65\text{ GPa}$.
2. **Explicitly restated two-part conclusion** (in `## Result`, `## Which open part`, `## Derivation` Part I, and `## Comparison with known results`):
   - **(a) No FP phase at either pressure as calibrated**: Across the entire $1.8\text{--}2.65\text{ GPa}$ window, the DFT+$U$-calibrated couplings $\lambda_{B_2}(P) \in [0.161, 0.291]$ lie strictly below the thermodynamic-limit FP thresholds ($\lambda_{B_2}^{\mathrm{crit}} = 0.669\text{--}1.807$ in the saturating DS–FP+S1/S2 reconstruction, and still below even the large-contrast $-1\sigma$ sensitivity bound $0.298$ at $2.65\text{ GPa}$). We now explicitly state that **as calibrated, the model shows no spontaneous FP phase at either $1.8$ or $2.65\text{ GPa}$** (remaining in undistorted DS/EP throughout) rather than an observed EP-to-FP transition.
   - **(b) Opposite pressure sign even under constant upward rescaling**: Only if DFT+$U$ underestimated the overall scale of $\lambda_{B_2}$ by a constant factor large enough to cross the threshold could a spontaneous FP phase appear; and in that rescaled regime, because $\lambda_{B_2}(P)$ increases with pressure ($+5.5\%$ to $+12.4\%$, or $+3.7\%$ to $+10.4\%$ using the Raman upper bound on $K$) while $\lambda_{B_2}^{\mathrm{crit}}(\alpha(P))$ decreases ($1.31\times\text{--}2.53\times$), reversing the trend to obtain Cui et al.'s proposed low-$P$ FP $\to$ high-$P$ EP transition requires $K(2.65)/K(1.8) > 1.40\times\text{--}1.80\times$ (Shi; $>1.22\times$ at $+1\sigma$) or $>1.85\times\text{--}2.87\times$ (Guo), versus the observed $1.0084\text{--}1.0086\times$ (DFT+$U$) or $\le 1.0260\times$ (experimental Raman upper bound). Thus a rescaled spontaneous $B_2$ coupling would favor DS/EP (low $P$) $\to$ FP (high $P$) or a single phase throughout, not FP $\to$ EP.

---

### Reviewer Request 3: Correct the misstatement about Fogh et al. and Cederholm et al. on $Z_c \approx 1.2$

> **Reviewer comment**: *"Please correct the statement that Fogh et al. and Cederholm et al. assumed or speculated a uniform Z_c of about 1.2: Fogh et al. say their parameters are not corrected for Z_c, which to their knowledge had not been evaluated for this phase, and we found no such factor in Cederholm et al."*

**What was wrong in the previous draft**:
- Lines 13 and 291 of the previous `SOLUTION.md` stated that Fogh et al. (2024) and Cederholm et al. (2026) *"assumed"* or *"speculat[ed] a uniform $Z_c \approx 1.2$"*.

**Verified exact primary-source wording**:
- **Fogh et al. (2024, `arXiv:2406.17546`)**:
  - Main text (`scbohp_moreRefsIntegrated.tex`, line 128): *"We note that our deduced parameter values are not corrected for the quantum renormalization factor, $Z_c$, which to our knowledge has not been evaluated for the AFM phase of the SSM."*
  - Supplemental Material (`scbohpsm_refsIntegrated.tex`, Sec. S2C): *"Beyond the renormalization factor, $Z_c$, mentioned in the main text, which would alter the one-magnon branch energies (and hence the estimated $J$ and $J'$ values) by approximately 20\%, the spectrum of a frustrated quantum square-lattice system should show a weak two-magnon scattering continuum..."*
- **Cederholm et al. (2026, `PMC13224790`)**:
  - Full-text XML audit (`PMC13224790.xml`) confirms **zero mention** of $Z_c$, quantum renormalization, or a $1.2$ factor anywhere in the paper; they fit their $4.2\text{ GPa}$ INS spectra directly with linear spin-wave theory (`Sunny`).

**How it was fixed**:
- Every reference to Fogh et al. (2024) and Cederholm et al. (2026) in `## Result`, `## Derivation` (Part II, Sec. 1), and `## Comparison with known results` has been rewritten to quote Fogh et al.'s main text and SM Sec. S2C accurately and to state explicitly that Cederholm et al. (2026) do not mention $Z_c$ or apply quantum renormalization to their LSW fit.

---

## Additional Precision Fixes Caught During Direct Source Audit

1. **Boos et al. (2019) Fig. 1(c) intradimer correlation sign**:
   - Inspecting the exact PDF vector stream of `fig1.pdf` showed that the legend entry next to `0.035` is drawn with a **red dashed** line (`1 0 0 RG`, ferromagnetic / positive), not a minus sign. Thus in Boos Fig. 1(c), $c_1 = +0.149$ (red dotted) and $c_2 = +0.035$ (red dashed), giving $\Delta c_{\mathrm{FP}} = +0.114$ rather than the previous draft's `0.184` (from misreading `-0.035`). This agrees closely with the independent DS–FPP slope value $\Delta c_{\mathrm{FP}}^{(0)} = 0.1242$.
2. **Digitized pantograph phonon frequencies from Badrtdinov et al. (2020) Fig. 9**:
   - Replaced the previous rough visual readings (`199.5 -> 201.2 -> 202.3 cm^-1`, $K(2.65)/K(1.8) = 1.0110$) with direct pixel-axis digitization of `Fig9.png`:
     - DFT+$U$ fixed-magnetic-state FPP(a): $199.60$ ($0\text{ GPa}$ extrap.) $\to 201.20$ ($1.8\text{ GPa}$) $\to 202.06\text{ cm}^{-1}$ ($2.65\text{ GPa}$ extrap.), $K(2.65)/K(1.8) = 1.0086$ ($+0.86\%$);
     - DFT+$U$ FPP(b): $199.43 \to 201.06 \to 201.90\text{ cm}^{-1}$, $K(2.65)/K(1.8) = 1.0084$ ($+0.84\%$);
     - Experimental Raman upper bound (orange Bettler et al. 2020 curve in Fig. 9, which includes the magnetic-state frequency jump): $200.45 \to 203.04\text{ cm}^{-1}$, $K_{\mathrm{exp}}(2.65)/K_{\mathrm{exp}}(1.8) = 1.0260$ ($+2.60\%$).
3. **Shi et al. (2022) exact $J(0)$**:
   - Used $J(0) = 0.63 \times 81.5 = 51.345\text{ K}$ directly from Shi et al. (2022, `PMC9050886` Methods) rather than rounded `51.35 K`, refining the agreement between bare $J^{\mathrm{bare}}(5.5\text{ GPa}) = 43.04\text{ K}$ and Shi's $J(5.5\text{ GPa}) = 43.48\text{ K}$ from `1.03%` to `1.02%`.
4. **Prior submission & terminology hygiene**:
   - Updated `## Sources` and `## Comparison with known results` to record prior submission issue `#11868` (replacing the stale `total_count: 0`).
   - Replaced loose uses of "exact" / "ab-initio" / "refutation" in narrative claims where perturbative ($O(1/S)$) or DFT+$U$ inputs are used, reserving "exact" strictly for proved mathematical identities (Theorem 1, $p4g/D_{2d}$ characters, classical $\rho_s^{(0)}$, 1-magnon $h_{\mathrm{sat}}^{(1)}(g)=(1+g)^2$, and continuum Dirac spinon identities).

---

## Old vs. New Numbers Summary Table

| Quantity | Previous Draft (`#11868`) | Revised Submission | Source / Basis |
| :--- | :--- | :--- | :--- |
| $\alpha$ window evaluated for $1.8 \to 2.65\text{ GPa}$ | $0.6891 \to 0.7758$ (Boos 2a SE), $0.70 \to 0.77$ (Boos S1 $\to$ Xi 3a) | **$0.6749 \to 0.7003$** (Shi), **$0.6667 \to 0.6961$** (Guo), **$0.6770 \to 0.7003$** (EP onset $\to$ Shi) | Shi 2022 (`PMC9050886`), Guo 2020/2025 |
| Pressure where linear $J(P)$ hits $\alpha = 0.775$ | *(not stated)* | **$4.18\text{ GPa}$** (Guo) to **$4.64\text{ GPa}$** (Shi) | Shi 2022, Guo 2020/2025 |
| Pantograph stiffening $K(2.65)/K(1.8)$ | $1.0110$ ($+1.10\%$; Raman $\sim 1.025$) | **$1.0084\text{--}1.0086$** ($+0.84\%\text{--}0.86\%$ DFT+$U$); **$1.0260$** ($+2.60\%$ Raman upper bound) | Digitized Badrtdinov 2020 `Fig9.png` |
| $\bar{J}_D(1.8)/\bar{J}_D(2.65)$ (and softening %) | `1.0642` (stated `-6.4%`), `1.1331` (stated `-13.3%`) | **$1.0642$** (`-6.03%` drop), **$1.1331$** (`-11.75%` drop) | Exact $(J_D(2.65)-J_D(1.8))/J_D(1.8)$ |
| DFT+$U$ $\lambda_{B_2}(1.8 \to 2.65\text{ GPa})$ (Shi) | FPP(b) `0.1609->0.1693`, FPP(a) `0.2334->0.2457` (`+5.3%`) | FPP(b) **$0.1610 \to 0.1699$**, FPP(a) **$0.2337 \to 0.2466$** (**$+5.5\%$**; $+3.7\%$ w/ Raman ub) | Badrtdinov 2020 + Shi 2022 |
| DFT+$U$ $\lambda_{B_2}(1.8 \to 2.65\text{ GPa})$ (Guo) | FPP(b) `0.1781->0.1996`, FPP(a) `0.2585->0.2897` (`+12.1%`) | FPP(b) **$0.1782 \to 0.2003$**, FPP(a) **$0.2587 \to 0.2907$** (**$+12.4\%$**; $+10.4\%$ w/ Raman ub) | Badrtdinov 2020 + Guo 2020 |
| Boos Fig. 1(c) FP intradimer correlation $c_2$ & $\Delta c_{\mathrm{FP}}$ | $c_2 = -0.035$, $\Delta c_{\mathrm{FP}} = 0.184$ | **$c_2 = +0.035$** (red dashed), **$\Delta c_{\mathrm{FP}} = +0.114$** (consistent with DS–FPP $\Delta c_{\mathrm{FP}}^{(0)} = 0.1242$) | Exact PDF vector stream of `fig1.pdf` |
| EP $B_2$-susceptibility $\chi_{B_2}^{\mathrm{EP}}$ | *(neglected)* | **$\chi_{B_2}^{\mathrm{EP}} = 0.5280$** ($\delta_{\mathrm{EP}}^* = 0$ for $\lambda_{B_2} < 0.947$) | Exact iPEPS DS–EPP parabola (`fig2.pdf`) |
| $\Delta e_0(0.700)/\bar{J}_D$ (Boos Fig. S1) | `1.1e-3` (no uncertainty) | **$1.152 \pm 0.289 \times 10^{-3}$** ($w\to 0$ quadrature $1\sigma$) | Exact PDF vector stream of `figS1.pdf` |
| Model-independent bound at $\alpha = 0.6667$ | *(not provided)* | **$\lambda_{B_2}^{\mathrm{crit}}(0.6667) \ge 0.598$** ($\Delta c \le 1$), **$\ge 1.633$** ($\Delta c \le 0.366$) | iPEPS DS–FPP point $(0.5800, 0.7399)$ |
| $\lambda_{B_2}^{\mathrm{crit}}(1.8 \to 2.65\text{ GPa})$ (Sat. DS–FP+S1/S2) | `0.6748->0.1643` ($4.11\times$), `0.4188-><0.0473` ($>8.86\times$) | **Shi**: **$1.129 \to 0.669$** ($1.69\times$); **EP onset $\to$ Shi**: **$0.879 \to 0.669$** ($1.31\times$); **Guo**: **$1.807 \to 0.714$** ($2.53\times$) | Boos Fig. 2(a) + S1 + S2 |
| Direct Boos Fig. 2(a) iPEPS $\delta_c(1.8 \to 2.65)$ | *(mixed SE curve at $0.689\to 0.776$)* | **Shi**: $0.1197 \to 0.0856$ (**$1.40\times$**); **EP onset $\to$ Shi**: $0.1170 \to 0.0856$ (**$1.37\times$**); **Guo**: $0.1498 \to 0.0915$ (**$1.64\times$**) | Exact iPEPS curve in `fig2.pdf` |
| Required stiffening $K_{\mathrm{req}} = K(2.65)/K(1.8)$ for FP $\to$ EP | `>4.37x` to `>10.04x` | **Shi**: **$>1.40\times\text{--}1.80\times$** ($>1.22\times$ at $+1\sigma$); **Guo**: **$>1.85\times\text{--}2.87\times$** (vs. obs $1.0086\times$ / $\le 1.0260\times$) | Evaluated at $1.8 \to 2.65\text{ GPa}$ |
| Calibrated phase prediction in $1.8\text{--}2.65\text{ GPa}$ | Framed as favoring EP $\to$ FP | **No FP phase at either pressure as calibrated** ($\lambda_{B_2} \le 0.291 < \lambda_{B_2}^{\mathrm{crit}}$, even vs. $-1\sigma$ large-contrast $0.298$); rescaling upward yields DS/EP $\to$ FP or single phase, never FP $\to$ EP | Direct comparison across $1.8\text{--}2.65\text{ GPa}$ |
| $N=20$ ED $\chi_{B_2}(\alpha)$ grid | `0.65 (0), 0.70 (0.1322), 0.77 (0.0777)` | **`0.6667 (0), 0.6749 (0), 0.6961 (0.1391), 0.7003 (0.1317)`** | $N=20$ Lanczos ED at $1.8$ & $2.65\text{ GPa}$ |
| Bare $J^{\mathrm{bare}}(5.5\text{ GPa})$ vs. Shi $J(5.5)$ | `1.03%` (using rounded `51.35`) | **`1.02%`** (using exact `51.345`) | Shi 2022 (`PMC9050886`) |
| Characterization of Fogh 2024 & Cederholm 2026 on $Z_c$ | "assumed" / "speculating a uniform $Z_c \approx 1.2$" | Fogh main text: not corrected for $Z_c$ (unevaluated for SSM AFM); Fogh SM Sec. S2C: qualitative $\sim 20\%$ on $J, J'$; Cederholm: zero mention of $Z_c$ | Direct TeX/XML audit (`2406.17546`, `PMC13224790`) |
| Parts II & III numerical outputs | All unchanged (`Z_J, Z_D, Z_c`, bare couplings, `T_N = 10.83-11.36 K`, `T_N^QSL = 1.48-4.16 K`, `55.12 T`, Dirac bounds) | **Unchanged** (independently re-verified in `verify.py`) | Re-verified against all primary sources |
