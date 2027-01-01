# Revision Summary (`CHANGES.md`) — Response to Reviewers' Requests on Issue #12770

This document details point-by-point how each of the three reviewer requests on Issue #12770 (`PC-2654`) has been addressed in this revision.

---

## Request 1: Correct the sign of the heat-flux term in Eq. (6) (and Result section)

> *"1. Please correct the sign of the heat-flux term in Eq. (6) (also in the Result section): for a closed or periodic domain the balance is d/dt ∫s_rel = −∫(Pi-D/T) − ∫q·∇(1/T), not +∫q·∇(1/T), as follows from your own preceding expression −∫(Pi-D − ∇·q)/T."*

### Changes Made
- **Corrected Eq. (6) in both `## Result` and `## Derivation` (Sec. 3) of `SOLUTION.md`:**
  - **Old:** $\frac{d}{dt}\int_\Omega s_{s,\mathrm{rel}}\,d^3x = -\int_\Omega \frac{\mathrm{Pi\text{-}D}_s}{T_s}\,d^3x + \int_\Omega \mathbf{q}_s\cdot\nabla\!\left(\frac{1}{T_s}\right)d^3x$.
  - **New:** $\frac{d}{dt}\int_\Omega s_{s,\mathrm{rel}}\,d^3x = -\frac{d}{dt}\int_\Omega s_{sM}\,d^3x = -\int_\Omega \frac{\mathrm{Pi\text{-}D}_s - \nabla\cdot\mathbf{q}_s}{T_s}\,d^3x = -\int_\Omega \frac{\mathrm{Pi\text{-}D}_s}{T_s}\,d^3x - \int_\Omega \mathbf{q}_s\cdot\nabla\!\left(\frac{1}{T_s}\right)d^3x$.
  - Added the explicit local balance $\partial_t s_{sM} + \nabla\cdot(s_{sM}\mathbf{u}_s + \mathbf{q}_s/T_s) = \mathrm{Pi\text{-}D}_s/T_s + \mathbf{q}_s\cdot\nabla(1/T_s)$ and physical interpretation (down-gradient heat transport $\mathbf{q}_s\cdot\nabla T_s < 0 \implies \mathbf{q}_s\cdot\nabla(1/T_s) > 0$ increases $S_{sM}$ and drives $S_{s,\mathrm{rel}}$ more negative).
- **Added explicit analytical and direct 2D3V PIC sign verification (`verify.py` Parts 3a and 4f, `pic2d3v.py`, `analyze.py`, and Table 5):**
  - Analytical 2D periodic-$x$/no-flux-$y$ test in `verify.py` Part 3a confirms $-\int (\mathrm{Pi\text{-}D} - \nabla\cdot\mathbf{q})/T = -\int (\mathrm{Pi\text{-}D}/T) - \int \mathbf{q}\cdot\nabla(1/T) = -7.841196751348201$ to `0.00e+00`, while rejecting the erroneous `+` sign (`-5.493369498152690`, error `2.348`).
  - Direct evaluation across all 20 production PIC runs confirms discrete integration by parts to $\le 4.4\times 10^{-16}$ and demonstrates empirically that `-dS_{iM}/dt` tracks the corrected RHS (`-int Pi-D/T - int q·∇(1/T)`) far better than the wrong `+` sign, especially on strong temperature-gradient runs:
    - `C2_asym_B`: $r = +0.994$ (correct `-`) vs $r = -0.948$ (wrong `+`)
    - `C1_asym_n`: $r = +0.958$ (correct `-`) vs $r = -0.928$ (wrong `+`)
    - `A5_lowBi`: $r = +0.984$ (correct `-`) vs $r = -0.490$ (wrong `+`)
    - `A1_lowbeta`: $r = +0.987$ (correct `-`) vs $r = +0.374$ (wrong `+`)
    - `R0_base`: $r = +0.937$ vs $+0.699$; `D1_ppc96`: $r = +0.968$ vs $+0.859$.

---

## Request 2: Publish the production simulation and analysis code, run parameters, and per-run outputs

> *"2. Please publish the production simulation and analysis code behind Tables 1–5 and the power-law fits (including pic2d3v.py and run_sweep.py), with run parameters and per-run outputs, because verify.py runs a different, smaller simulation (64×32 grid, mi/me = 9, 12 particles per cell, four runs) that does not reproduce the tables (for example −0.066 against −0.233 for the low-beta electron EDR value)."*

### Changes Made
- **Published the complete production codebase and all 20 per-run outputs in the submission directory:**
  - `pic2d3v.py`: Complete, self-contained 2D3V electromagnetic PIC solver (Numba-accelerated Yee FDTD + Boris pusher + exact 1st-order Esirkepov current deposition with two-segment specular wall splitting + 2-pass divergence-preserving binomial current filter, zero Poisson cleaning) and macro-grid diagnostic suite (Wishart-bias-corrected 3-way decomposition, heat-flux tensor $\mathbf{Q}_s$, whitened $k$-NN thermal entropy flux $\boldsymbol{\mathcal{J}}_{s,\mathrm{th}}$, global Eq. 6 budget, and control-volume Eq. 7 budget).
  - `run_sweep.py`: Production sweep driver executing all 20 runs (`ppc_bg = 48` baseline—50% higher than the prior `ppc_bg = 32`—plus `D1_ppc96` at `ppc_bg = 96`, `D2_hires` at $192\times 96$, `D3_mr25` at $m_i/m_e=25$, and two new parameter points `A7_lowBe` and `B2b_Bg15`).
  - `analyze.py`: Pure-NumPy/SciPy analysis script that reads `outputs/*.json` and reproduces every number in Tables 1–5, all 1D & joint 2D power-law fits, Eq. (6) global sign checks, and Eq. (7) control-volume budgets.
  - `outputs/*.json` (20 per-run files) and `outputs/manifest.json`: Full run configurations, conservation invariants, flux time series, and all diagnostic time slices.
- **Upgraded `verify.py` (strictly stdlib + `numpy` + `scipy`, no `numba`, no network, runs in `98.82 s`):**
  - **Part 4** directly loads all 20 published files from `outputs/`, checks conservation across every run ($\max|\Delta U| = 0.93\%$, $\max|\nabla\cdot\mathbf{B}| = 6.8\times 10^{-13}$, $\max|\text{Gauss}| = 1.2\times 10^{-12}$), and independently recomputes and asserts Tables 1–5, power-law fits, and Eq. (6)–(7) budgets against `SOLUTION.md`.
  - **Part 5a** executes the exact same 1st-order Esirkepov algorithm in pure NumPy (no Poisson cleaning) on three full-resolution production runs (`R0_base`, `B3_Bg20`, `C2_asym_B`, $128\times 64$, `ppc_bg = 48`, $m_i/m_e = 16$) through `flux_ts[1]` (`28–33` steps), reproducing `outputs/*.json` energies and reconnected fluxes to $0.00\times 10^0\text{–}8.88\times 10^{-16}$ with exact Esirkepov Gauss error $\le 6.0\times 10^{-14}$.
  - **Part 5b** retains a fast 4-case standalone reduced-grid (`48x24`, $m_i/m_e=9$, `ppc=16`) pure-NumPy Esirkepov physics trend check, explicitly labeled as a qualitative runtime sanity check distinct from the 20 production runs verified in Parts 4 and 5a.
- **Note on refreshed production numbers:** Re-running the full suite with exact Esirkepov deposition, $1.5\times$ baseline particle count (`ppc_bg=48`, Wishart-bias-corrected $t=0$ noise floor $\le 0.0057\,k_B$ vs prior $0.010\text{–}0.012\,k_B$), uniform Savitzky–Golay rate detection, and longer high-$\beta$ run times (`t_end = 36–42`) shifted individual table entries cleanly (e.g., `A1_lowbeta` active-window $s_{e,\mathrm{EDR}}$ `-0.233 -> -0.162`, peak `-0.194`, developed `-0.259`; `R0_base` $s_{e,\mathrm{EDR}}$ `-0.077 -> -0.074`, $s_{i,\mathrm{EDR}}$ `-0.133 -> -0.134`), with `D1_ppc96` (`ppc=96`) matching `R0_base` within `3%–5%`.

---

## Request 3: Revise unsupported conclusions relative to the tables

> *"3. Please revise conclusions that your tables do not support: exhaust ion |s| is not monotonic in guide field (0.105, 0.118, 0.087, 0.075); the rate ratio is not monotonic in beta (electrons 0.29 at βe = 0.40, 0.37 at 0.50); the B_g = 2 EDR electron value falls from 0.222 to 0.168 at the last stage; the other species' beta also matters strongly (ion EDR 0.133 to 0.071 when only βe changes); and Eq. (7) is not confirmed while ΔΣ_flux is unevaluated, since the mixing terms alone (0.302, 0.201) are 2–3 times the measured exhaust values (0.110, 0.098)."*

### Point-by-Point Revisions
1. **Non-monotonic guide-field scaling of exhaust and IDR ions (Series B, Table 2):**
   - **Old:** Claimed increasing $B_g/B_0$ "monotonically lowers exhaust $|s_{i,\mathrm{rel}}/n_i|$" despite `(0.105, 0.118, 0.087, 0.075)`.
   - **New:** Added intermediate point `B2b_Bg15` ($B_g=1.5$), confirming the non-monotonicity as genuine physics across 5 points: exhaust $|s_{i,\mathrm{Exh}}| = (0.103, 0.107, 0.110, 0.095, 0.078)$ at $B_g/B_0 = (0.0, 0.5, 1.0, 1.5, 2.0)$ (and IDR $|s_{i,\mathrm{IDR}}| = (0.079, 0.090, 0.085, 0.072, 0.048)$). Explicitly explained via the competition between growing parallel anisotropy (`4.4% -> 31.4%` at $B_g=0\to 1$ while ions remain partially unmagnetized, $\rho_{i,g}/d_i \sim 0.7\text{–}1.4$) and stronger magnetization reducing total ion non-Maxwellianity at $B_g = 1.5\text{–}2.0$. Removed all monotonicity claims for ions (and noted electron EDR also peaks at $B_g=0.5$, `-0.146`, while exhaust $|s_{e,\mathrm{Exh}}|$ grows $3.5\times$ from `-0.021` to `-0.074`).
2. **Non-monotonic raw rate ratio vs $\beta$ (Series A, Table 1):**
   - **Old:** Claimed $|dE_{s,\mathrm{rel}}/dt|/|dE_{s,\mathrm{int}}/dt|$ "decays monotonically with $\beta_s$" despite `0.29` at $\beta_e=0.40$ vs `0.37` at $\beta_e=0.50$.
   - **New:** Explicitly state that the raw total rate ratio $r_{s,\mathrm{raw}}$ is **non-monotonic** (`0.30–0.62` for electrons, `0.41–0.58` for ions) because $T_s \times$ $k$-NN noise in $d(s_{\mathrm{HO}}/n)/dt$ reaches the upstream control floor above $\beta_e \ge 0.20$ and $\beta_i \ge 1.50$. Added the low-noise upstream-subtracted Gaussian ratio $r_{s,G}$ alongside $r_{s,\mathrm{raw}}$ in Table 1: $r_{e,G}$ drops from `0.15–0.19` ($\beta_e=0.03$) to `-0.01–0.05` (noise-floor-limited for $\beta_e \ge 0.20$), and $r_{i,G}$ drops from `0.32–0.34` ($\beta_i \le 0.15$) to `0.08–0.10` ($\beta_{\mathrm{tot}} \ge 1.0$), noting the residual `0.08` (`A4_highBe`) vs `0.10` (`C0_sym`) non-monotonicity honestly.
3. **Late-stage $B_g=2$ EDR electron drop (Table 4):**
   - **Old:** Claimed $|s_{e,\mathrm{rel}}/n_e|$ "grows monotonically across EDR, IDR, and exhaust into the developed stage ($\approx -0.165$ everywhere)" despite EDR falling `0.222 -> 0.168`.
   - **New:** Confirmed in our higher-PPC run (`B3_Bg20` Table 4): EDR electrons peak at Peak reconnection rate (`-0.165`) and **relax by $20\%$** to `-0.132` at Developed as X-line $E_\parallel$ declines, whereas IDR (`-0.007 -> -0.024 -> -0.066 -> -0.125`) and Exhaust (`-0.004 -> -0.032 -> -0.100 -> -0.175`) grow monotonically across all four stages. Revised `## Result` and `## Comparison with known results` to distinguish EDR peak-then-relax behavior from monotonic IDR/exhaust growth.
4. **Strong cross-species $\beta$ coupling (Series A, Table 1):**
   - **Old:** Emphasized own-species $\beta_s$ fits alone without quantifying cross-species dependence (missing ion EDR `0.133 -> 0.071` when only $\beta_e$ changed).
   - **New:** Added `A7_lowBe` ($\beta_{i1}=0.50, \beta_{e1}=0.03$) to form a complete orthogonal 3-point sweep in $\beta_e \in \{0.03, 0.10, 0.50\}$ at fixed $\beta_i=0.50$ alongside the 3-point $\beta_i \in \{0.10, 0.50, 1.50\}$ sweep at fixed $\beta_e=0.10$, and performed joint 2D power-law regressions $|s_{s,\mathrm{rel}}/n_s| \propto \beta_{i1}^{p_i}\beta_{e1}^{p_e}$:
     - Ions: $\beta_{i1}^{-0.637\pm 0.061}\beta_{e1}^{-0.186\pm 0.064}$ (EDR, $R^2=0.973$), $\beta_{i1}^{-0.679\pm 0.039}\beta_{e1}^{-0.216\pm 0.040}$ (IDR, $R^2=0.991$), $\beta_{i1}^{-0.564\pm 0.037}\beta_{e1}^{-0.203\pm 0.039}$ (Exhaust, $R^2=0.988$); at fixed $\beta_{i1}=0.50$, raising $\beta_{e1}$ $16.7\times$ cuts $|s_{i,\mathrm{EDR}}|$ by $2.0\times$ (`-0.150 -> -0.134 -> -0.075`).
     - Electrons: $\beta_{i1}^{-0.358\pm 0.111}\beta_{e1}^{-0.853\pm 0.116}$ (EDR, $R^2=0.956$), $\beta_{i1}^{-0.131\pm 0.064}\beta_{e1}^{-0.745\pm 0.067}$ (IDR, $R^2=0.974$), $\beta_{i1}^{-0.367\pm 0.076}\beta_{e1}^{-0.529\pm 0.079}$ (Exhaust, $R^2=0.962$); at fixed $\beta_{e1}=0.10$, raising $\beta_{i1}$ $15\times$ cuts $|s_{e,\mathrm{EDR}}|$ by $2.4\times$ (`-0.102 -> -0.074 -> -0.042`).
     Explained physically via total-$\beta$ compressibility, reconnection rate $R_{\mathrm{pk}}$, and current-sheet pressure partition $f_s = \beta_s/\beta_{\mathrm{tot}}$.
5. **Direct evaluation of $\Delta\Sigma_{s,\mathrm{flux}}$ and coarse-graining resolution of Eq. (7) (Sec. 3, Tables 3 & 3B):**
   - **Old:** Claimed Eq. (7) was confirmed from rank ordering alone while leaving $\Delta\Sigma_{s,\mathrm{flux}}$ unevaluated despite $\Delta S_{\mathrm{mix}}^{\mathrm{CS}} = (0.302, 0.201)$ being $2\text{–}3\times$ larger than measured exhaust $|s_{i,\mathrm{Exh}}| = (0.110, 0.098)$.
   - **New:**
     1. Directly evaluated $\Delta\Sigma_{s,\mathrm{flux}}$ from particle data via whitened $k$-NN thermal entropy flux $\boldsymbol{\mathcal{J}}_{s,\mathrm{th}} = \mathbf{q}_s/T_s + \boldsymbol{\mathcal{J}}_{s,\mathrm{th,rel}}$, together with $\Delta\tilde{s}_{sM}^{\mathrm{meas}}$, $\Delta\Sigma_{s,\mathrm{unsteady}}$, and $\Delta\Sigma_{s,\mathrm{cg}}$ (Table 3B). In outflow-active antiparallel runs, $\Delta\Sigma_{i,\mathrm{flux}}$ is $O(1\text{–}3)$ (`+1.165` in `R0_base`, `+2.501` in `C2_asym_B`, `+3.140` in `C3_asym_mp`, dominated by $\mathbf{q}_i/T_i$) and strongly suppressed ($38\text{–}100\times$) under guide field (`-0.010` in `B3_Bg20`, `+0.083` in `C4_asym_mp_Bg`); in `C0_sym` and `C1_asym_n`, high-$\beta$ suppression stalls reconnection ($N_{\mathrm{out}} < 0$), so steady Cassak–Shay outflow does not form.
     2. Proved the exact coarse-graining mixing identity (Eq. 8): spatial/velocity coarse-graining cancels $\Delta S_{\mathrm{mix},n}^{\mathrm{CS}} \equiv D_{\mathrm{KL}}(\eta\|\phi)$ identically and reduces $\Delta S_{\mathrm{mix},T}^{\mathrm{CS}}$ by the Jensen–Shannon velocity overlap $J(\hat{f}_1,\hat{f}_2;\eta)$ down to the zero-drift isotropic coarse-grained floor $D_{\mathrm{KL}}^{\mathrm{cg,iso}}$ (`0.044` for `C1_asym_n`, `0.035` for `C2_asym_B`, `0.000` for `C3_asym_mp`).
     3. Explicitly withdrew the overclaim that Eq. (7) is confirmed as a zero-flux predictor, reframing $\Delta S_{\mathrm{mix}}^{\mathrm{CS}}$ accurately as a fine-grained Liouville upper bound while documenting the full closed control-volume budget in Table 3B.
