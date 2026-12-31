# Summary of Revision Round 2 Addressing Reviewers' Requests on Issue #11960 (PC-005929)

Both reviewer requests from Revision Round 2 (`<!-- pc-intake:revision-2 -->`) on Issue #11960 have been addressed analytically, numerically, and editorially in the updated `/workspace/submission/PC-005929/SOLUTION.md` and `/workspace/submission/PC-005929/verify.py` (which passes deterministically offline under `python3 -W error` with exit code `0` in `132.85 s`). Complete, untruncated replacement text for the GitHub issue title and every stale/truncated live field of Issue #11960 is provided in the final section below.

---

## Request 1: Relativistic Drift-Kink Cutoff Derivation, Exact 2-Fluid Eigenvalues, Dense $b_g$ Scan, and Restated Guide-Field Window

**Reviewer request:** The kink cutoff ($b_{g,\rm crit} = 0.48$) behind the $b_g \approx 0.5$ window does not follow from the stated derivation: $0.48$ is the long-wavelength ($k_z\delta \to 0$) value, whereas at the scan's $k_z\delta = 0.67$ the formula $\alpha_0 = \beta_d[1 - 4\gamma_d \beta_d^2 k_z\delta]$ with $\beta_d = 0.30$ gives $b_{g,\rm crit} \approx 0.34$, and with Cerutti et al.'s $\beta_d = 0.6$ it gives a negative $\alpha_0 \approx -0.12$ rather than $0.219\text{--}0.260$. Changing only the cutoff to $0.34$ with $b_g = 0.35$ added to the grid moves the peak from $b_g = 0.50$ to $0.35$. Correct the derivation, or present the cutoff and $\alpha_0$ as chosen inputs with their actual source, and restate the window accordingly.

**Exact diagnosis and changes made (`SOLUTION.md` Sec. 3.2, Table 3; `verify.py` Sec. 2.3 & Sec. 3):**

1. **Audited and fixed the broken small-$\beta_d$ formula by solving Zenitani & Hoshino's (2007, Appendix B) exact relativistic 2-fluid RDKI eigenvalue problem:**
   - **Old (Round 1):** Applied Zenitani & Hoshino's (2007, Sec. 4.3, Eq. 25) small-$\beta_d$, long-wavelength perturbative approximation $\alpha_0^{\rm pert} = \beta_d[1 - 4\gamma_d\beta_d^2 k_z\delta]$ while evaluating $b_{g,\rm crit} = 0.48$ at $k_z\delta \to 0$. At $k_z\delta = 0.67$, Eq. (25) actually gives $\alpha_0^{\rm pert} = +0.2241 \Rightarrow b_{g,\rm crit}^{\rm tension} = 0.341$ for $\beta_d = 0.30$ ($T\gg mc^2$) and breaks down to an unphysical **negative** $\alpha_0^{\rm pert} = -0.1236$ for Cerutti et al.'s $\beta_d = 0.60$ (since $4\gamma_d\beta_d^2 k_z\delta = 1.206 > 1$).
   - **New (Round 2):** Implemented a direct Chebyshev-Gauss-Lobatto spectral collocation solver (`solve_rdki_2fluid_b0`, $N = 28, L = 6\delta$) for Zenitani & Hoshino's (2007, Appendix B) **exact** linearized 9-variable relativistic two-fluid + Maxwell Harris-sheet system at $b_g = 0$ ($\Gamma = 4/3$, singularity-free relative variables $\tilde{D}_\pm = \hat{D}_\pm/\operatorname{sech}^2(y/\delta)$).
   - **Published eigenvalue benchmarks reproduced (`verify.py` Sec. 2.3):**
     - Zenitani & Hoshino (2007 Fig. 20; 2008 Fig. 1; $\beta_d = 0.30, T = mc^2$): $\tau_c\omega_i = 0.1113$ ($k_z\delta = 0.50$), $0.1465$ ($0.67$), $0.1520$ ($0.70$, vs. ZH08 Fig. 1: $0.153$), $0.1946$ ($1.00$, vs. ZH07: $0.19$).
     - At $k_z\delta = 0.67, \beta_d = 0.30$: $\alpha_0^{\rm 2F} = \mathbf{0.2192}$ ($T\gg mc^2$) and $\mathbf{0.2186}$ ($T = mc^2$).
     - At $k_z\delta = 0.67, \beta_d = 0.60, T\gg mc^2$ (Cerutti et al. 2014): $\tau_c\omega_i = \mathbf{0.1514} \implies \alpha_0^{\rm 2F} = \mathbf{0.2259}$ (completely eliminating the $-0.1236$ perturbative breakdown and matching Cerutti et al. 2014 Sec. 3.2's 2DYZ PIC measurement $\gamma_{\rm KI} = 0.055\omega_0, \delta/\rho_0 = 2.7 \Rightarrow \alpha_0^{\rm PIC} = \mathbf{0.2216}$ to **$1.9\%$**; 3D0 PIC: $0.060\omega_0 \Rightarrow \mathbf{0.2418}$).

2. **Evaluated 1-zone magnetic-tension cutoffs consistently at $k_z\delta = 0.67$ and explicitly separated them from published PIC stabilization inputs:**
   - Evaluating 1-zone midplane magnetic tension $b_{g,\rm crit}^{\rm tension} = \sqrt{h_{\rm half}}\gamma_d\alpha_0/\sqrt{1-\alpha_0^2}$ consistently at $k_z\delta = 0.67$ gives:
     - **$\beta_d = 0.30$:** $b_{g,\rm crit}^{\rm tension} = \mathbf{0.333}$ (exact 2F, $T\gg mc^2$), $\mathbf{0.347}$ (exact 2F, Synge–Jüttner $T = mc^2$), and $\mathbf{0.341}$ (ZH07 Eq. 25, $T\gg mc^2$) — confirming the reviewer's $0.34$ and explicitly replacing the inconsistent long-wavelength $0.466\text{--}0.487$ limit.
     - **$\beta_d = 0.60$ (Cerutti et al. 2014):** $b_{g,\rm crit}^{\rm tension} = \mathbf{0.410}$ (exact 2F $\alpha_0^{\rm 2F} = 0.2259$; or $0.402\text{--}0.441$ from Cerutti+14 2DYZ/3D0 PIC $\alpha_0^{\rm PIC}$).
   - Following Zenitani & Hoshino (2008, Sec. 6), we state explicitly that no closed-form kinetic Harris-sheet RDKI cutoff exists (1-zone tension omits $\operatorname{sech}^2(y/\delta)$ density profiles, counter-streaming firehose $b_{g,\rm firehose} = \sqrt{h_{\rm half}}\gamma_d\beta_d$, and kinetic gyro-averaging/tearing competition), and we present the published PIC stabilization thresholds strictly as **explicitly chosen PIC-calibrated inputs** alongside the 1-zone tension estimates:
     - **`C1` ($b_{g,\rm crit} = 0.341$):** 1-zone tension at $k_z\delta = 0.67, \beta_d = 0.30$ (equivalent on the $0.05$-step grid to exact 2F $0.333\text{--}0.347$).
     - **`C2` ($b_{g,\rm crit} = 0.410$):** 1-zone tension at $k_z\delta = 0.67, \beta_d = 0.60$ (exact 2F $\alpha_0^{\rm 2F} = 0.2259$).
     - **`C3` ($b_{g,\rm crit} = 0.500$):** Chosen PIC input — Zenitani & Hoshino (2008, Sec. 3.1 & Fig. 1, $0.45\text{--}0.50$) and Cerutti et al. (2014, Sec. 3.2–3.3, 3D tearing-over-kink crossover $\gamma_{\rm TI} \gtrsim \gamma_{\rm KI}$ at $b_g \approx 0.50\text{--}0.55$, run `3D050`).
     - **`C4` ($b_{g,\rm crit} = 0.700$):** Chosen PIC input — Cerutti et al. (2014, Sec. 3.1–3.2 & Fig. 5, 2DYZ complete linear RDKI vanishing between $0.60$ and $0.75$).

3. **Dense 15-point $b_g$ scan (including $b_g = 0.35$) across `C1`–`C4`, $\tilde{\Phi}$ ON/OFF, flat baselines, and fixed $C_B = 2.0$ (`verify.py` Sec. 2.3; Table 3):**

   | RDKI Cutoff Calibration | $b_{g,\rm crit}$ | Peak $b_{g,\rm opt}$ ($\tilde{\Phi}$ ON / OFF) | Peak $E_{>160}$ ($\tilde{\Phi}$ ON / OFF) | Peak $f_{>160}$ / $E_{c,99}$ ($\tilde{\Phi}$ ON) | $\ge 50\%$ Window ($\tilde{\Phi}$ ON / OFF) | Contrast vs $0$ / $1.6$ ($\tilde{\Phi}$ ON) |
   |---|---:|---:|---:|---:|---:|---:|
   | **Old Round 1** (inconsistent $k_z\delta\to 0$ limit) | 0.480 | 0.50 / 0.50 | 83.26 / 94.21 | $23.3\%$ / 252.4 MeV | $0.50\text{--}0.70$ / $0.50\text{--}1.00$ | $2287\times$ / $29.6\times$ |
   | **New `C1`:** 1-zone tension ($\beta_d=0.30, k_z\delta=0.67$) | **0.341** | **0.35 / 0.35** | **100.59 / 103.03** | **$25.9\%$ / 246.9 MeV** | **$0.35\text{--}0.70$** / $0.35\text{--}0.80$ | **$2763\times$ / $35.8\times$** |
   | **New `C2`:** 1-zone tension ($\beta_d=0.60, k_z\delta=0.67$) | **0.410** | **0.45 / 0.45** | **90.65 / 99.59** | **$24.4\%$ / 249.9 MeV** | **$0.45\text{--}0.70$** / $0.45\text{--}0.80$ | **$2490\times$ / $32.2\times$** |
   | **New `C3`:** Chosen PIC crossover input (ZH08 / C14 `3D050`) | **0.500** | **0.50 / 0.50** | **83.26 / 94.21** | **$23.3\%$ / 252.4 MeV** | **$0.50\text{--}0.70$** / $0.50\text{--}1.00$ | **$2287\times$ / $29.6\times$** |
   | **New `C4`:** Chosen PIC 2DYZ linear cutoff (C14 Fig. 5) | **0.700** | **0.70 / 0.70** | **53.55 / 73.20** | **$17.2\%$ / 202.1 MeV** | **$0.70\text{--}0.80$** / $0.70\text{--}1.00$ | **$1471\times$ / $19.0\times$** |
   | **Flat baseline** ($A_{\rm kink}=0, C_B=2.0$) | 0 | 0.00 / 0.10 | 118.07 / 118.35 | $28.2\%$ / 270.2 MeV | $0.00\text{--}0.65$ / $0.00\text{--}0.80$ | — / $59.8\times$ |

   - **Reviewer check confirmed:** Changing the cutoff to `0.341` on the dense grid (`0.00, 0.10, 0.20, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60, 0.65, 0.70, 0.80, 1.00, 1.30, 1.60`) moves the peak cleanly from $b_g = 0.50$ to **$b_g = 0.35$** (and `0.410` moves it to $0.45$, `0.500` to $0.50$, `0.700` to $0.70$), identically for $\tilde{\Phi}$ ON, $\tilde{\Phi}$ OFF, and fixed $C_B = 2.0$.
   - **Restated window:** Replaced the Round 1 "$b_g \approx 0.5$" claim everywhere with the conditional window **$b_g \approx 0.35\text{--}0.75$** peaking immediately above the active RDKI cutoff ($b_{g,\rm opt} \approx b_{g,\rm crit}^+$), reconciling Schoeffler et al.'s (2023) $b_g \approx 0.4$ optimum (`C1`/`C2`) with Cerutti et al.'s (2014) $b_g = 0.5$ (`C3`).
   - **Added Pillar 3 benchmark `D1b` ($b_g = 0.35$, steady drive, $\tilde{\Phi}$ ON):** Verifies that retarded beaming and light-curve observables remain quantitatively consistent at the `C1` peak ($f_{>160} = 9.90\%$, $R_{\rm pk} = 58.2\times$, $R_{p99} = 41.3\times$ [$1.38\times$ retardation boost over unretarded $30.0\times$], med $\mathrm{FWHM} = 42.1\text{ hr}$, $t_d = 1.6\text{ hr}$, $\Omega_{50}/4\pi: 30.2\% \to 6.8\% \to 2.2\%$ [$1 \to 160 \to 500\text{ MeV}$], $\alpha_{\rm obs} = 1.56$ vs. $\alpha_{4\pi} = 2.43$).

---

## Request 2: Updating the GitHub Issue #11960 Title and Synchronizing All Stale/Truncated Live Issue Fields

**Reviewer request:** The issue title still advertises the non-binding $5.8\text{ mG}$ floor and $\sigma_h \gtrsim 280$ (a $\delta_D = 1$ case ruled out by the revision); update it to match the revised bounds ($18.5\text{ mG}$ from Hillas and about $444\text{ mG}$ from Poynting power at $5\%$ efficiency).

**Changes made:**
1. **Updated `SOLUTION.md` Line 1 title** from the stale Round 0 title (`[PC-5929] Solution: Feasibility bounds for super-burnoff Crab flares: field floor 5.8 mG (unbeamed) and hot-magnetization requirement sigma_h>~280`) to:
   - `[PC-5929] Solution: Causal Crab flare bounds (18.5 mG Hillas, 444 mG Poynting at 5% eff., unbeamed), bulk boosting delta_D~4-6, and Maxwell 3D beaming` (`150` chars, strictly under the `200`-char cap).
2. **Audited and replaced every stale or truncated field in live GitHub Issue #11960:**
   - **Title:** Replaced `5.8 mG` and `sigma_h>~280` with `18.5 mG Hillas, 444 mG Poynting at 5% eff., unbeamed` and `bulk boosting delta_D~4-6`.
   - **`### Which open part does this address?`:** Previously truncated mid-sentence at `Mora et al. (2026) driven` (1500 chars) and still had Round 0 phrasing; replaced with clean `1476`-char text matching `SOLUTION.md`.
   - **`### Earlier submissions this builds on`:** Previously truncated mid-word at `proves analytically and v` (2524 chars) and still advertised withdrawn Round 0 stationary feasibility ($L_{\rm sheet}'=(1\text{--}3)\times 10^{16}\text{ cm}$, $\delta_D=1\text{--}3$, $\sigma_h \ge 5.36\text{--}9.84$, and `5.81--7.23 mG` floor); replaced with clean, accurate `2371`-char text (`< 2500` cap) reflecting the revised causal bounds, bulk boosting $\delta_D = 4\text{--}6$, exact 2-fluid RDKI eigenvalues, and $b_g \approx 0.35\text{--}0.75$ window.
   - **`### Result`:** Previously truncated mid-sentence at `Under strict causal area` (3499 chars), cutting off Table 2 verdicts and all of Pillars 2–3; replaced with complete `3474`-char text (`< 3500` cap) matching `SOLUTION.md`.
   - **`### Sources used`:** Previously truncated mid-title at item 12 (`Mayer... *Rapi`, 3112 chars) and omitted Zenitani & Hoshino (2005/2007/2008); replaced with complete `2779`-char list (`< 3000` cap) covering all 16 verified arXiv references.

---

## Proposed GitHub Issue Field Updates (for Issue #11960)

Each replacement block below is verified to sit strictly below the GitHub issue pipeline character caps (`Title` < 200, `Which open part` < 1500, `Earlier submissions` < 2500, `Result` < 3500, `Sources used` < 3000) so no field is truncated on sync.

### Proposed Title (150 / 200 chars)

```text
[PC-5929] Solution: Causal Crab flare bounds (18.5 mG Hillas, 444 mG Poynting at 5% eff., unbeamed), bulk boosting delta_D~4-6, and Maxwell 3D beaming
```

### Proposed `### Which open part does this address?` (1476 / 1500 chars)

Addresses the open questions of **PC-5929** (Guo et al. 2024 Sec. 1.1; Cerutti et al. 2014; Chernoglazov et al. 2023 Sec. VI; Sironi et al. 2025 Sec. 5.2.2.1) and earlier submission **#10602**:

1. **Strict causal observability across Crab fields, enthalpy, and magnetization:** Extends #10602's single-point unbeamed bounds to the Fermi-LAT catalog and 7D causal manifold, proves via 2D retarded convolution why extended stationary sheets fail 8 hr causality, rules out stationary milligauss sheets while identifying the bulk-boosted island ($B_0'=3\text{--}5\text{ mG},\delta_D=4\text{--}6$), and proves the $(B_0',L_{\rm sheet}')$-invariant 3D magnetization pinch theorem.
2. **Maxwell-consistent 3D orbits & 2-fluid RDKI:** Replaces #10602's small-box 2D $\sigma_h=25$ PIC with potential-derived Maxwell-consistent 3D fields at true Crab burnoff scales, proves two-branch exhaust ejection, solves Zenitani & Hoshino's exact 2-fluid $b_g=0$ RDKI eigenvalue problem, and maps the conditional $b_g\approx0.35\text{--}0.75$ window across tension and PIC cutoffs.
3. **Retarded $L_{4\pi}(t)$ vs. directional beaming:** Separates steady-drive retarded beaming from assumed drive/sway inputs and proves scale-invariant monster-plasmoid beaming ($N_{\rm eff}=3N_{\rm top}$) vs. kink washout.

**Open:** Macroscopic 3D radiative PIC ($L/d_{e,\rm rel}\gtrsim10^4$), nebular origin of $B_0'\sim3\text{--}5\text{ mG}$ with $\delta_D\sim4\text{--}6$, and multi-wavelength localization.

### Proposed `### Earlier submissions this builds on` (2371 / 2500 chars)

Earlier issues: #10602. Direct comparison with earlier submission **#10602**:

1. **Macroscopic observability bounds:** `#10602` computed single-point unbeamed causal square-sheet bounds ($t_{\rm var}=8\text{ hr}, L_{\rm iso}=2\times 10^{36}\text{ erg s}^{-1}, E_{\rm peak}=380\text{ MeV}$), getting $B_{\rm Hillas}\ge 18.61\text{ mG}$ and $B_{\rm Poynt}\ge 74.99\text{ mG}\,\eta_{>160}^{-1/2}$. Our `verify.py` reproduces that benchmark ($18.59\text{ mG}$ with exact $x_p=1.328195$, and $74.99\text{ mG}\,\eta_{>160}^{-1/2}$) and extends it across the Fermi-LAT catalog: for Buehler et al.'s Apr 2011 peak ($L_{\rm iso,>160}=3.5\times 10^{36}\text{ erg s}^{-1}$), the binding unbeamed causal floors are **$B_{\rm Hillas}'=18.50\text{ mG}$** and **$B_{\rm Poynt}'=443.6\text{ mG}$ at $\eta_{>160}=5\%$** ($99.20\text{ mG}$ at $100\%$; catalog: $12.34\text{--}29.37\text{ mG}$ Hillas, $79.0\text{--}670.7\text{ mG}$ Poynting). We prove via 2D retarded-time convolution (Thm. 1.3b) why extended stationary sheets ($L_{\rm sheet}'=(1\text{--}3)\times 10^{16}\text{ cm}$) smear 8 hr peaks to $83.7\text{--}251.0\text{ hr}$, show strict causal area $A_{\rm causal}'=(\delta_D c t_{\rm var})^2$ rules out stationary ($\delta_D=1$) mG sheets (needing $B_0'\ge 63\text{ mG}$ stationary, or bulk boosting **$\delta_D=4\text{--}6$** [$p_D=4$] at $B_0'=3\text{--}5\text{ mG}$), and derive the $(B_0',L_{\rm sheet}')$-invariant 3D magnetization pinch theorem (Thm. 1.4), lowering the floor from $\sigma_h\ge 278.3\text{--}379.3$ (ruled-out $\delta_D=1, \zeta_{\rm up}=10$) to **$\sigma_h\ge 1.89\text{--}3.48$** (driven, $\zeta_{\rm up}=1$) or $18.9\text{--}34.8$ (steady) at $\delta_D=4\text{--}6$.
2. **3D Maxwell dynamics vs. `#10602`'s 2D PIC:** `#10602` ran finite-box 2D3V PIC at $\sigma_h=25, L_x/d_{e,\rm rel}\le 112$ without 3D RDKI. Our Pillars 2–3 operate at Crab burnoff scales ($\gamma_{\rm rad,0}=1.74\times 10^9$ at $3\text{ mG}$) in strictly Maxwell-consistent 3D potentials, solve Zenitani & Hoshino's exact 2-fluid $b_g=0$ RDKI eigenproblem, map how $b_{g,\rm opt}\approx b_{g,\rm crit}^+$ spans the conditional **$b_g\approx 0.35\text{--}0.75$** window across tension (`0.34, 0.41`) and PIC (`0.50, 0.70`) cutoffs, separate steady-drive retarded light curves from assumed drive/sway, and prove scale-invariant monster-plasmoid beaming ($N_{\rm eff}=3N_{\rm top}$).

### Proposed `### Result` (3474 / 3500 chars)

Analytical and numerical framework for super-burnoff ($>160$ MeV) Crab Nebula reconnection flares, verified deterministically by `verify.py` (`python3 -W error`, `132.85 s`):

1. **Causal Observability & Magnetization Pinch (Pillar 1, Tables 1–2):**
   - **Binding unbeamed floors:** For a stationary causal sheet $A_{\rm causal}'=(ct_{\rm var})^2$ ($\eta_{\rm rec}=0.1$, Apr 2011 peak $L_{\rm iso,>160}=3.5\times10^{36}$ erg s$^{-1}$, $E_{\rm peak}=375$ MeV, $t_{\rm var}=8$ hr, $t_{\rm dec}=14.4$ hr), binding floors are **$B_{\rm Hillas}'=18.50$ mG** and **$B_{\rm Poynt}'=443.6$ mG** at $\eta_{>160}=5\%$ ($99.20$ mG at $100\%$; $B_{\rm cool}'=1.83$ mG; catalog: $12.34$–$29.37$ mG Hillas, $79.0$–$670.7$ mG Poynting; $B_{\rm gm}'=5.81$ mG is non-binding).
   - **Causal island (Thms. 1.3b–1.4):** 2D retarded convolution shows $L_{\rm sheet}'=(1$–$3)\times10^{16}$ cm smears an 8 hr pulse to $\mathrm{FWHM}_{\rm obs}=83.7$–$251.0$ hr ($9.83$–$29.31\times$ dilution); $100\%$ dump of compressed ($C_B=2.5$) energy in $R_{\rm pl}'=\delta_D ct_{\rm var}$ beats causal Poynting inflow by $\le65.45\times$. Under $A_{\rm causal}'=(\delta_D ct_{\rm var})^2$ and $f_\Omega\le50$, **stationary ($\delta_D=1$) mG sheets fail the 8 hr peak** ($3$ mG: $B_{\rm Hillas}'=13.63$ mG, $f_{\rm kb}=2.19\times10^4$; stationary needs $B_0'\ge63$ mG, viable only for the 9-day envelope). Localized $B_0'=3$–$5$ mG layers succeed **only with bulk boosting $\delta_D=4$–$6$ ($p_D=4$, $f_{\Omega,s}=25$–$36$)**, lowering our $(B_0',L_{\rm sheet}')$-invariant 3D magnetization floor from $\sigma_h\ge278.3$–$379.3$ (ruled-out $\delta_D=1$) to **$\sigma_h\ge1.89$–$3.48$** (driven, $\zeta_{\rm up}=1$) or $18.9$–$34.8$ (steady).

2. **Maxwell 3D Dynamics, 2-Fluid RDKI, & Guide-Field Window (Pillar 2, Table 3):**
   - Potential-derived 3D fields satisfy $|\nabla\cdot\tilde{\mathbf{B}}|\le2.22\times10^{-10}$ and $|\nabla\times\tilde{\mathbf{E}}+\partial_\tau\tilde{\mathbf{B}}|\le6.94\times10^{-11}$, verifying two-branch exhaust ejection (Thm. 2.1, $<0.9^\circ$) and kink punch-through $\mathcal{K}_{\rm kink}=r_L A_{\rm kink}k_z^2\gtrsim1$ (Thm. 2.2).
   - Solving Zenitani & Hoshino's (2007 App. B) exact 2-fluid $b_g=0$ RDKI eigenproblem at $k_z\delta=0.67$ fixes their small-$\beta_d$ breakdown ($\alpha_0=-0.124$ at $\beta_d=0.60$), giving $\alpha_0^{\rm 2F}=0.219$ ($\beta_d=0.30$) and $0.226$ ($\beta_d=0.60$, matching Cerutti+14 2DYZ PIC $0.222$ to $1.9\%$). At $k_z\delta=0.67$, 1-zone tension yields $b_{g,\rm crit}=0.333$–$0.347$ ($\beta_d=0.30$; $0.341$ via ZH07 Eq. 25) and $0.410$ ($\beta_d=0.60$), vs. PIC inputs ($0.50$ ZH08/C14 crossover; $0.70$ C14 2DYZ cutoff). Since flat-sheet yield falls monotonically ($59.8\times$ $\tilde{\Phi}$ ON; $14.3\times$ OFF), $b_{g,\rm opt}\approx b_{g,\rm crit}^+$ ($0.35,0.45,0.50,0.70$), giving conditional window **$b_g\approx0.35$–$0.75$**.

3. **Retarded Light Curves & Macroscopic Survival (Pillar 3, Table 4):**
   - Steady-drive runs (`D1` $b_g=0.50$, `D1b` $0.35$, `D2` $\tilde{\Phi}$ OFF) yield $R_{p99}=34.5$–$42.9\times$ ($1.28$–$1.57\times$ retardation boost), comoving $t_d=1.3$–$1.7$ hr, $\Omega_{50}/4\pi:23$–$30\%\to2.0$–$2.5\%$ ($1\to500$ MeV), and $\alpha_{\rm obs}=1.56$–$1.91$, separated from assumed drive/sway (`A1`,`A2`). Thm. 3.2 proves scale-invariant beaming ($N_{\rm eff}=3N_{\rm top}$) for 3D UV plasmoids vs. kink washout, sustaining rapid variability **without replacing $\delta_D=4$–$6$ at $B_0'=3$–$5$ mG.**

### Proposed `### Claim`

partial result

### Proposed `### Sources used` (2779 / 3000 chars)

All 16 sources verified directly against arXiv:
1. Guo, Liu, Zenitani, & Hoshino (2024), *Magnetic Reconnection and Associated Particle Acceleration in High-energy Astrophysics*, SSRv, arXiv:2309.13382 (Sec. 1.1–1.2).
2. Cerutti, Werner, Uzdensky, & Begelman (2014), *Three-dimensional relativistic pair plasma reconnection with radiative feedback in the Crab Nebula*, ApJ 782:104, arXiv:1311.2605.
3. Chernoglazov, Hakobyan, & Philippov (2023), *High-Energy Radiation and Ion Acceleration in Three-dimensional Relativistic Magnetic Reconnection with Strong Synchrotron Cooling*, ApJ, arXiv:2305.02348 (Sec. VI).
4. Sironi, Uzdensky, & Giannios (2025), *Relativistic Magnetic Reconnection in Astrophysical Plasmas: A Powerful Mechanism of Nonthermal Emission*, ARA&A, arXiv:2506.02101 (Sec. 2.3, 5.2.2.1).
5. Uzdensky, Cerutti, & Begelman (2011), *Reconnection-Powered Linear Accelerator and Gamma-Ray Flares in the Crab Nebula*, ApJL 737:L40, arXiv:1105.0942.
6. Cerutti, Werner, Uzdensky, & Begelman (2013), *Simulations of particle acceleration beyond the classical synchrotron burnoff limit in magnetic reconnection: An explanation of the Crab flares*, ApJ 770:147, arXiv:1302.6247.
7. Zenitani & Hoshino (2005), *Three Dimensional Evolution of a Relativistic Current Sheet : Triggering of Magnetic Reconnection by the Guide Field*, PRL 95:095001, arXiv:astro-ph/0505493.
8. Zenitani & Hoshino (2007), *Particle Acceleration and Magnetic Dissipation in Relativistic Current Sheet of Pair Plasmas*, ApJ 670:702, arXiv:0708.1000 (Sec. 4.3, App. B).
9. Zenitani & Hoshino (2008), *The Role of the Guide Field in Relativistic Pair Plasma Reconnection*, ApJ 677:530, arXiv:0712.2016 (Sec. 2–3, 6).
10. Mehlhaff, Werner, Uzdensky, & Begelman (2020), *Kinetic Beaming in Radiative Relativistic Magnetic Reconnection: A Mechanism for Rapid Gamma-Ray Flares in Jets*, MNRAS 498:799, arXiv:2002.07243.
11. Schoeffler, Grismayer, Uzdensky, & Silva (2023), *High-energy synchrotron flares powered by strongly radiative relativistic magnetic reconnection: 2D and 3D PIC simulations*, MNRAS, arXiv:2303.16643 (Sec. 6.1).
12. Mora, Bacchini, Granier, & Grošelj (2026), *Rapid Variability of Radiative Signatures from Driven Relativistic Reconnection*, arXiv:2610.28034.
13. Hadasch & Khangulyan (2026), *Extreme Transients in Gamma Rays*, NewAR 102:101749, arXiv:2605.31089.
14. Buehler et al. (2012), *Gamma-ray Activity in the Crab Nebula: The Exceptional Flare of April 2011*, ApJ 749:26, arXiv:1112.1979.
15. Mayer et al. (2013), *Rapid Gamma-ray flux variability during the 2013 March Crab Nebula flare*, ApJL 775:L37, arXiv:1308.6698.
16. Arakawa, Hayashida, Khangulyan, & Uchiyama (2020), *Detection of Small Flares from the Crab Nebula with Fermi-LAT*, ApJ 897:33, arXiv:2005.07958.
