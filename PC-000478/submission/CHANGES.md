# Revision Summary for PC-000478 (Response to Issue #11872 Review)

We thank the reviewers for the careful, quantitative verification of our submission and for catching two genuine overclaims as well as an important missing reference (`arXiv:2509.18441`). Every point requested on Issue `#11872` has been reproduced verbatim, investigated deeply in both `SOLUTION.md` and `verify.py`, and addressed below with explicit retractions/restrictions and new quantitative results.

**Suggested Revised Issue Title (removing the retracted finite-$T$ $\alpha_z^{\rm crit}$ claim):**
> `[PC-478] Solution: UTe2: multiband Kubo dissection of B2u c-axis penetration depth, 7D Ishihara–Hayes–specific-heat trade-off, and Hosoi–Hayes Doppler scaling`

---

## Point 1: Retraction/Restriction of the $\alpha_z > \alpha_z^{\rm crit}$ Necessity Claim for $n_c \approx 2$

**Reviewer Request:**
> Retract or restrict the claim that $n_c$ near $2$ needs $\alpha_z$ above the critical value (title, abstract and result 1): with your own `verify.py` functions, the `WH_sym` $B_{2u}$ state with $\alpha_z = 0$, $(c_x, c_y, c_z) = (-0.09, 1.04, -0.59)$, $\alpha = 0.03$ and $r_{\rm band} = 2.42$ gives $(n_a, n_b, n_c) = (2.19, 2.11, 2.15)$ over $[0.05, 0.30]\,T_c$, so at most an asymptotic low-temperature statement within your approximation can be kept, and the quoted $n_c = 5.42\text{–}6.45$ should be attributed to the particular coefficients tested.

### Changes Made
1. **Exact Reproduction of Reviewer Counterexample 1 (CE1):**
   - Added directly to `verify.py` (`Part 2e`, lines 1096–1105) and `SOLUTION.md` (`Result 2`, `Derivation Sec. 2`, `Verification` table).
   - `WH_sym` $B_{2u}$ at $\alpha_z = 0$, $\alpha = 0.03$, $r_{\rm band} = 2.42$, $(c_x, c_y, c_z) = (-0.09, 1.04, -0.59)$ reproduces **$(n_a, n_b, n_c) = (2.19, 2.11, 2.15)$** over $[0.05, 0.30]\,T_c$ (with $\Delta\lambda(0.3\,T_c)/\lambda_0 = (0.202, 0.245, 0.465)$), confirming the reviewer's counterexample to two decimal places.
2. **Explicit Retraction & Restriction (Title, Abstract/Result, Derivation):**
   - **Before:** Claimed in the issue title, `Result 1`, and `Derivation Sec. 2` that for $\alpha_z = 0$, Christiansen et al.'s mechanism "cannot yield $n_c \approx 2$ ($n_c = 5.42\text{–}6.45$ over $[0.05,0.30]\,T_c$)" and that $n_c \approx 2$ requires $\alpha_z > \alpha_z^{\rm crit}$.
   - **After:** Retracted the finite-$T$ ($[0.05,0.30]\,T_c$) necessity claim everywhere. The $Immm$ nodal-velocity theorem and exact **two-sided** Lifshitz interval $(\alpha_z^{\rm crit,-}, \alpha_z^{\rm crit,+})$—$(-0.6642, +0.2893)$ / $(-0.8644, +0.2247)$ in Model C and $(-0.6024, +0.2839)$ / $(-0.3856, +0.3273)$ in Model WH\_sym—are now stated strictly as an **asymptotic $T \to 0$ theorem** ($\Delta\lambda_c(T) \propto T^4$ strictly inside the interval; $\propto T^2$ outside; proven in Part 3 to hold equally in the exact multiband BdG Kubo formula up to $<10^{-4}$ corrections at physical $\Delta_0$).
   - The previously quoted **$n_c = 5.42\text{–}6.45$** (`6.45`, `5.84` in Model C; `5.97`, `5.42` in Model WH\_sym) is now explicitly attributed to the **equal-coefficient $(c_x, c_y, c_z) = (1,1,1)$, $r_{\rm band} = 1$, $\alpha_z = 0$ benchmark**.
3. **New Quantitative Physical Diagnosis & Experimental Discriminators:**
   - Explained *why* CE1 produces $n_c = 2.15$ over $[0.05, 0.30]\,T_c$ despite $v_{F,z} \equiv 0$ at every node: strong interband gap asymmetry ($r_{\rm band} = 2.42$) and small $|c_x| = 0.09$ produce a small-gap thermal-activation crossover on the secondary sheet.
   - Quantified two sharp experimental discriminators separating $\alpha_z = 0$ small-gap crossover from true off-plane nodal states ($\alpha_z > \alpha_z^{\rm crit,+}$):
     - **Ishihara et al. (2023) Fig. S7 $T_{\max}$ test:** Lowering the upper fit limit causes CE1's $n_c$ to drift strongly upward: **$2.15\,(0.30\,T_c) \to 2.40\,(0.20\,T_c) \to 2.96\,(0.10\,T_c) \to 5.51\,([0.015,0.05]\,T_c)$** (converged to $5.50$ on $160\times 128$), whereas true off-plane nodal states stay near $n_c \approx 2.0$ across $[0.05,0.30] \to [0.05,0.10]\,T_c$ (e.g., Model C $\alpha=0.15, \alpha_z=0.63$: $n_c = 2.05 \to 2.01 \to 1.92$).
     - **Totsuka et al. (2026, `arXiv:2601.08201`) clean-MSF specific-heat bound ($C/(\gamma T) = 0.06$ at $0.1\,T_c$, $\Delta C/(\gamma T_c) = 2.5$):** CE1 produces **$C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.316$** ($5.3\times$ the experimental ceiling, with weak-coupling $\Delta C_{\rm wc}/(\gamma T_c) = 0.54$), and even at the verified 7D $\alpha_z = 0$ Pareto benchmark (`Part 4c`), $C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.222$ ($3.7\times$ Totsuka) with $n_c: 2.30 \to 2.95$—versus **$0.019\text{–}0.038 \le 0.06$** for true off-plane nodal states.

---

## Point 2: Withdrawal of the $B_{2u}$ Mutual-Exclusion Result & Revision of Global Conclusions

**Reviewer Request:**
> Withdraw the $B_{2u}$ mutual-exclusion result between the Ishihara exponents and the Hayes oscillation, or prove it over the full joint parameter space: the `WH_sym` state with $\alpha = 1$, $\alpha_z = 0.376$, $(c_x, c_y, c_z) = (-0.808, 0.620, -0.268)$ and $r_{\rm band} = 3.83$ gives exponents $(2.06, 2.11, 2.18)$ and a positive oscillation ($+0.29$ on a $128\times 96$ mesh), and the conclusions that rest on this exclusion, including the statement that no single-component state satisfies all probes, need to be revisited.

### Changes Made
1. **Exact Reproduction of Reviewer Counterexample 2 (CE2):**
   - Added directly to `verify.py` (`Part 4b`, evaluated on the exact $128\times 96$ mesh!) and `SOLUTION.md` (`Result 3`, `Derivation Sec. 4`, `Verification` table).
   - `WH_sym` $B_{2u}$ at $\alpha = 1$, $\alpha_z = 0.376$, $(c_x, c_y, c_z) = (-0.808, 0.620, -0.268)$, $r_{\rm band} = 3.83$ reproduces **$(n_a, n_b, n_c) = (2.05, 2.11, 2.18)$** and positive Hayes oscillation **$\mathrm{Osc} = +0.232$** (`quad=(4,4,6)`) to **$+0.351$** (`quad=(6,6,8)`), fully confirming the reviewer's $+0.29$ result.
   - We also found an analogous joint realization in **Model C** ($\alpha = 1.00, \alpha_z = -0.18, r_{\rm band} = 0.20, \eta_{\rm sc} = 0.80, c = (-0.95, +0.12, -0.28)$) giving $n = (2.07, 1.85, 2.28)$ and $\mathrm{Osc} = +0.344$, proving the coexistence is generic across both published 4-band models.
2. **Explicit Withdrawal & Revised Global Conclusion:**
   - **Before:** Claimed an "Internal Mutual Exclusion Inside Single-Component $B_{2u}$ Between Ishihara (2023) $\Delta\lambda_a(T)$ and Hayes (2026) $\kappa_a(H,\theta)$" (`Result 2`) and stated in `Which open part` that "*no* single-component $D_{2h}$ irrep ... simultaneously satisfies Ishihara's MSF1 three-axis $n\approx 2$ [and] Hayes's $40\,\text{mK}/100\,\text{mT}$ $\kappa_a(\theta)$ minimum at $H\parallel b$".
   - **After:** The $B_{2u}$ mutual-exclusion claim is **completely withdrawn**. The opposite-sign behavior ($n_a = 4.39\text{–}6.36$ at $\alpha=1$ vs. $\mathrm{Osc} = -1.23\text{ to }-1.54$ at $\alpha=0$) is explicitly scoped to the equal-band $(1,1,1), r_{\rm band}=1$ benchmark (`Part 4a`). `Which open part` and `Result 3` now explicitly state that single-component, TRS-preserving $B_{2u}$ *can* reconcile {Theuss ultrasound, Ajeesh/Azari TRS, Matsumura 3-axis NMR, Hayes $\mathrm{Osc}>0$, and Ishihara $[0.05,0.30]\,T_c$ exponents} across the full 7D parameter space.
3. **New Full 7D Thermodynamic & Amplitude Trade-Off Map (Replacing Mutual Exclusion):**
   - Exploring the full 7D parameter space $(c_x, c_y, c_z, \alpha, \alpha_z, r_{\rm band}, \eta_{\rm sc})$ reveals that joint Ishihara + Hayes solutions fall into two distinct physical regimes, each incurring a verified quantitative trade-off:
     - **Regime A (multiband small-gap crossover):** Achieves $n\approx 2.1$, $\mathrm{Osc} > 0$, and realistic $\Delta\lambda(0.3\,T_c)/\lambda_0$, at the cost of excessive low-$T$ specific heat and upward $T_{\max}$ drift:
       - CE2 (`WH_sym`): $C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.356$ (**$5.9\times$** Totsuka's $0.06$), $\Delta C_{\rm wc} = 0.60$, $n_a: 2.05\to 2.28\to 2.80\to 5.38$, $n_c: 2.18\to 2.42\to 2.99\to 5.71$.
       - Lower-$C_{0.1}$ `WH_sym` Regime A ($\alpha=0.47,\alpha_z=0.31,r=1.98,\eta=0.94$): $n=(1.85,1.84,2.19)$, $\mathrm{Osc}=+0.295$, $C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.2290$ (**$3.8\times$** Totsuka), $n_{\rm lo}=(4.81, 1.68, 4.39)$.
       - Model C Regime A: $n=(2.07,1.85,2.28)$, $\mathrm{Osc}=+0.344$, $C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.3043$ (**$5.1\times$** Totsuka), $n_{\rm lo}=(5.79, 1.91, 6.26)$.
     - **Regime B (strong-coupling freeze-out + quasi-line node):** E.g., `WH_sym` ($\alpha=0.74,\alpha_z=0.50,r=1.17,\eta=1.82, c=(-0.08,+0.07,+0.99)$) satisfies $C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.0144 \le 0.06$ and $\mathrm{Osc}=+1.299$, **but** crushes $\Delta\lambda_{a,c}(0.3\,T_c)/\lambda_0 = (0.0016, 0.0045)$ ($20\times\text{–}40\times$ below Ishihara's $\sim 0.03, 0.16\text{–}0.21$) and forces $f_a=0.01, f_b=0.00$.
     - **Verified 7D Pareto benchmarks (`Part 4c`):** With realistic Ishihara amplitudes ($\Delta\lambda_a\ge 0.02, \Delta\lambda_c\ge 0.04$), $\alpha \ge 0.50$ Pareto-minimum specific heats stay at $C_{\rm el}(0.1\,T_c)/(\gamma T) = 0.167$ (`WH_sym`) and $0.306$ (`Model C`) (both still with $\mathrm{Osc} < 0$ and strong $T_{\max}$ drift), compared to $0.019$ (`WH_sym`) and $0.026$ (`Model C`) for true off-plane nodal states ($\alpha_z > \alpha_z^{\rm crit,+}$, $\mathrm{Osc} = -1.67\text{ to }-1.70$).
   - The remaining genuine single-component contradictions are now cleanly separated from the Ishihara–Hayes trade-off: namely, (a) the direct bulk contradiction between Hayes's true $b$-axis nodes and Hosoi's $b$-axis pseudo-nodes ($H_c^*=247.5\,\text{mT}$, $188\times\text{–}210\times$ suppression), and (b) the empty-set Josephson little-group intersection between Li (2025) and Gu (2025).

---

## Point 3: Engagement with `arXiv:2509.18441` & Exact Multiband BdG Kubo Superfluid Stiffness

**Reviewer Request:**
> Discuss `arXiv:2509.18441`, which reports $T^2$ behaviour along the antinodal and cylindrical ($c$) axes for single-component $B_{2u}$ arising from the interorbital paramagnetic current, and either include that contribution in your multiband superfluid density or state clearly that your no-go and exponent results hold only for the intraband formula and revise the novelty claims accordingly.

### Changes Made
1. **Direct Literature Integration & Priority Credit:**
   - Downloaded and inspected the full LaTeX source and PDF of **Akuzawa, Tei, Ohashi, Fujimoto, and Mizushima (`arXiv:2509.18441`, Sept 2025 / Mar 2026)**.
   - Added prominently to `Result 1`, `Which open part`, `Derivation Sec. 3`, `Verification`, `Sources`, and `Comparison with known results`.
   - Revised our novelty claims cleanly: we explicitly credit Akuzawa et al. (`2509.18441`) with **priority** for first demonstrating bulk single-component $B_{2u}$ $c$-axis exponent reduction toward $T^2$ on a cylindrical $\mathrm{UTe}_2$ Fermi surface (and suppression of Majorana surface-state contributions in UTe$_2$'s large-$\kappa$ extreme type-II limit).
2. **Full Implementation of the Exact Multiband BdG Kubo Superfluid Stiffness (`verify.py` Part 3):**
   - Rather than merely restricting our results to the intraband formula, we implemented the **exact multiband BdG Kubo superfluid stiffness** $K_{\rm dia} + K_{\rm para}$ (`2509.18441` Eqs. 22–26), verified normal-state gauge invariance ($K_{\rm dia} + K_{\rm para} = +8.60\times 10^{-8}$ at $\Delta=0, T=0.25, 36^3$), and decomposed it in **both** the orbital basis and the Bloch-band eigenbasis:
     - **Dissection of Akuzawa et al.'s 2-orbital model (`Part 3b`, $96^3$ effective BZ):** Reproduces their exact orbital-basis split ($n_\lambda = 2.39$; $J_c[\epsilon_0]$ gives $n=4.37$, $J_c[f_{x,y}]$ gives $n=1.95$), and proves that **$99.98\%$ of $\Delta K_c^{\rm para}$ is strictly intraband** ($|\Delta K_{\rm inter}/\Delta K_{\rm tot}| = 5.62\times 10^{-4}$). Because their $B_{2u}$ pairing $\mathbf{d}=\Delta_0(\sin k_c c, 0, \sin k_a a)$ has $\alpha_z = 1 > \alpha_z^{\rm crit,+}$, its off-plane point nodes at $(0, 0.3128\pi, \pm\pi/c)$ carry nonzero **intraband** velocity $v_c^{\rm intra} = +0.4434\,Wc$ entirely from the intraband projection of $J_c[f_x]$ (`fx`: $-1.02\times 10^{-3}, n=1.93$; $k_z\approx\pm\pi$ accounts for **$84.1\%$** of $\Delta K_c^{\rm para}$ with $n=2.25$). By contrast, $J_c[f_y]$ is purely interband at $k_c = 0, 2\pi/c$ ($v_c^{\rm intra}=0$), contributing only $-3.52\times 10^{-5}$ ($29\times$ smaller) with **$n=3.95$**, and the $k_z\approx 0, 2\pi$ region gives **$n=5.26$**. Removing the $k_c=\pm\pi/c$ nodes ($\alpha_z=0$) eliminates $T^2$ scaling ($n_\lambda=3.32$, `fxy` $n=3.73$, $|\Delta K_{\rm inter}/\Delta K_{\rm tot}|=2.16\times 10^{-4}$), and adding Christiansen-style $\rho_2$ ($\tau_y$) interband pairing ($c_{\rho_2}=0.5$, full $8\times 8$ BdG) leaves $n=3.69$ and $|\Delta K_{\rm inter}/\Delta K_{\rm tot}|=2.73\times 10^{-3}$.
     - **Analytic Proof & Realistic 4-Band UTe$_2$ Bounds (`Part 3c`):** Proved analytically that true interband thermal contributions at $\mathcal{M}_z$-protected nodes scale as $\Delta K_{cc}^{\rm inter}(T) \propto (T/\Delta_0)^4 (\Delta_0 / \Delta E_{\rm band})^2$, and verified via exact FS-transverse 4-band BdG Kubo integration from $\Delta_0=15\,\text{meV}$ down to physical $\Delta_0 = 0.35\,\text{meV}$ ($T_c=2.1\,\text{K}$) that $|\Delta K_{\rm inter}/\Delta K_{\rm intra}| \le 9.90\times 10^{-7}$ in Model C and $\le 8.57\times 10^{-5}$ in Model WH\_sym (for both $I_4$ and $\rho_1$ pairing matrices). Thus our asymptotic theorem and superfluid-density bounds hold in the **exact multiband BdG Kubo formalism**, not merely the intraband approximation.

---

## Additional Clean-Ups
- **Exact arXiv Titles in `## Sources`:** Fixed the two bibliographic title mismatches flagged by the automated arXiv check on Issue `#11872` (`arXiv:2502.07955` and `arXiv:2505.19615`), verified all 21 cited arXiv record titles directly against the arXiv API, and removed two papers not directly opened in this revision.
- **Verification Script Hygiene:** `/workspace/submission/PC-000478/verify.py` uses Python 3 stdlib + `numpy` + `scipy` only, makes zero network calls, runs independently from `/tmp`, and passes every assertion with exit code `0` in `147.5 s`.
