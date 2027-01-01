# Summary of Revisions for PC-007085 (Issue #13004)

Every reviewer request on issue `#13004` has been investigated, recomputed from scratch, hardened through independent adversarial audits, verified with `python3 -W error submission/PC-007085/verify.py` (stdlib + `numpy` + `scipy` only, zero network, exit code `0`, zero warnings), and updated across `SOLUTION.md` and `verify.py`.

---

## Request 1 — Validate Galerkin torque coefficients against the 1D PDE up to attained warp amplitudes (or recompute thresholds with PDE-based / converged coefficients)

- **Root Cause Identified (Exact $2\Omega$ $\mathrm{He}_3$ Vertical Acoustic Resonance):**
  - In our previous submission, Block 2 showed at $\alpha=0.03, \beta_z=30, \mathrm{Pm}=1, \psi=0.25$ that the 1D PDE gave $Q_2 = 0.300$ (increasing with $\psi$) while the single-vertical-mode ($N_v = 1$, homologous $z' = H(\tau)z_0$) Galerkin solver gave $Q_2 = 0.203$ (decreasing with $\psi$).
  - We proved analytically and numerically that in an isothermal vertically stratified disk ($\rho_0 \propto e^{-z_0^2/2}$), odd vertical acoustic eigenmodes $\mathrm{He}_{2k+1}(z_0)$ have frequencies $\omega_{2k+1} = \sqrt{2k+2}\,\Omega$, placing the first non-homologous mode $\mathrm{He}_3 = z_0^3 - 3z_0$ at an **exact $2\Omega$ resonance** ($\omega_3 = 2\Omega$) with the quadratic $2\Omega$ warp forcing. Unlike unmagnetized Ogilvie–Latter disks ($v_{x,y} \propto z' = \mathrm{He}_1$), magnetized Sturm–Liouville horizontal velocities and Lorentz stresses project strongly onto $\mathrm{He}_3$, exciting it to amplitude $a_3 \propto |Q_3|\psi^2/\alpha$ and generating a positive viscous increment $\Delta Q_2 \propto +|Q_3|^2\psi^2/\alpha$.
- **Multi-Vertical-Mode Galerkin Convergence to Pure Unmodified 1D PDE ($C_q = 0$, $Q_{\rm nyq}$-Projected) & $\mathrm{He}_3$ Scaling Verification:**
  - Extending the Galerkin vertical basis from $N_v = 1$ to $N_v = 3, 5$ smooth Sturm–Liouville vertical modes (`solve_MHD_multimode` in Block 2) resolves the $2\Omega$ $\mathrm{He}_3$ resonance across parameter space and matches the pure unmodified Navier–Stokes 1D PDE ($C_q = 0$, with exact $Q_{\rm nyq}$ Nyquist projection and zero artificial Nyquist dissipation):
    - $(\alpha=0.03, \beta_z=30, \mathrm{Pm}=1)$ across $\psi = 0.05\text{–}0.30$ (**$0.2\%\text{–}0.6\%$** agreement; physical acoustic shock breaking $J\to 0$ sets in between $\psi=0.30$ and $0.325$ without shock capturing):
      - $\psi = 0.05$: PDE $Q_2 = 0.24417$ vs. old $N_v=1$ `0.23777` ($-2.6\%$) $\to$ new $N_v=5$ `0.24468` ($+0.2\%$).
      - $\psi = 0.15$: PDE $Q_2 = 0.27623$ vs. old $N_v=1$ `0.22477` ($-18.6\%$) $\to$ new $N_v=5$ `0.27794` ($+0.6\%$).
      - $\psi = 0.25$: PDE $Q_2 = 0.30054$ vs. old $N_v=1$ `0.20331` ($-32.4\%$) $\to$ new $N_v=5$ `0.30231` ($+0.6\%$).
      - $\psi = 0.30$: PDE $Q_2 = 0.30364$ vs. old $N_v=1$ `0.19121` ($-37.0\%$) $\to$ new $N_v=5$ `0.30446` ($+0.3\%$).
    - $(\alpha=0.03, \beta_z=100, \mathrm{Pm}=1)$: $N_v=5$ matches pure-NS PDE to **$+0.5\%\text{–}+0.8\%$** (vs. old $N_v=1$ $-13.0\%$ at $\psi=0.15$).
    - $(\alpha=0.01, \beta_z=30, \mathrm{Pm}=1)$: $N_v=5$ matches pure-NS PDE to **$-3.3\%\text{–}+1.0\%$** across $\psi \in [0.03, 0.22]$ (vs. old $N_v=1$ $-49.3\%$ at $\psi=0.22$).
  - Direct numerical scaling fit at $\beta_z = 30$ (Block 2, consistent $\mathrm{Pm}=1$ throughout) confirms $a_3 \propto \psi^{1.999}\alpha^{-1.012}$ and $\Delta Q_2 \propto \psi^{2.000}\alpha^{-1.057}$ (analytic: $\psi^2\alpha^{-1}$).
- **All Magnetized Tables A1 & A2 Recomputed Directly from the Shock-Capturing 1D Lagrangian MHD PDE (with Full Low-$\alpha$ $C_q$/Resolution/$\mathcal{D}_{\rm sh}$ Audit):**
  - Rather than relying on $N_v = 1$ Galerkin at all, we vectorized `MHD1DPDESolver`, applied exact $Q_{\rm nyq}$ Nyquist projection (zeroing the Nyquist mode with zero artificial Nyquist damping), and included grid-convergent von Neumann–Richtmyer shock-capturing bulk viscosity ($C_q = 3.5$, preserving $W = \mathcal{D}_{\rm visc+sh} + \mathcal{D}_{\rm res}$) on vertical domain $z_h = 3.5$ (disclosing the $\omega_3 = 2.014\Omega$ finite-domain shift and verifying offline threshold invariance at $z_h = 4.5$).
  - Every magnetized curve in Tables A1 and A2 is integrated directly from the 1D PDE **strictly past the maximum warp amplitude $\psi_{\max}$ attained in every global Kerr BVP** (`assert psi_max_ok <= p_end` AND non-vacuous Block 4 invariance assertions: monotonic PCHIP tail extension when $u(\psi)$ is still decreasing at $p_{\rm end}$, and 1-step $p_{\rm end}$ truncation when $u(\psi)$ turns around strictly inside $[0, p_{\rm end})$).
  - An expanded 18-run Block 2c audit across **all six** $(\alpha, \beta_z) \in \{0.03, 0.01, 0.005\} \times \{30, 100\}$ pairs and $(N_z, N_t, C_q) \in \{(20, 16, 2.0), (20, 16, 3.5), (32, 20, 3.5)\}$ explicitly quantifies $\mathcal{D}_{\rm sh}/(\mathcal{D}_{\rm visc}+\mathcal{D}_{\rm res})$ (which drops $\propto \Delta z_0^2$ under fixed-$C_q$ refinement) and $\theta_{\rm crit}$:
    - `(0.03, 30)`: `CONNECTED ALL` invariant ($\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.009/0.135$ at $32\times 20$).
    - `(0.03, 100)`: `60.0 deg` exact across all grids/$C_q$ ($\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.039/0.237$ at $32\times 20$).
    - `(0.01, 100)`: `35.0–40.0 deg` across grids/$C_q$ (baseline `40.0 deg`, $32\times 20$ `35.0 deg`, $\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.288/0.184$).
    - `(0.01, 30)`: high-tilt fold within `75.0–80.0 deg` (baseline `80.0 deg`, $32\times 20$ `75.0 deg`).
    - `(0.005, 30)`: high-tilt fold within `60.0–65.0 deg` (baseline `65.0 deg` matches $32\times 20$ `65.0 deg`).
    - `(0.005, 100)`: tight shock-resolution bracket of **`30.0–35.0 deg`** (baseline `35.0 deg`, $32\times 20$ $C_q=3.5$ `30.0 deg` with $\mathcal{D}_{\rm sh}/\mathcal{D}_{\rm phys} = 0.290/0.295$; $3.8\text{–}4.4\times$ above hydrodynamic $8.0^\circ$).
- **Old vs. New Table A1 Thresholds ($H/R = 0.005, a = 0.9375$):**

| Model | Old ($N_v = 1$ Galerkin) $\theta_{\rm crit}$ | New (Direct 1D PDE) $\theta_{\rm crit}$ | Change / Grid-$C_q$ Bracket |
|---|---|---|---|
| `MHD a=0.005 b_z=300` | $22.0^\circ$ | $18.0^\circ$ | $-4.0^\circ$ (offline grid-refined bracket $15^\circ\text{–}18^\circ$) |
| `MHD a=0.005 b_z=100` | $55.2^\circ$ | $35.0^\circ$ | $-20.2^\circ$ (shock-resolution bracket $30^\circ\text{–}35^\circ$; $3.8\text{–}4.4\times$ above hydro $8.0^\circ$) |
| `MHD a=0.005 b_z=30` | `CONNECTED ALL` | $65.0^\circ$ | high-tilt fold only (bracket $60^\circ\text{–}65^\circ$) |
| `MHD a=0.005 b_z=10` | *(not previously tabulated)* | `CONNECTED ALL` ($\le 84^\circ$) | newly verified connected |
| `MHD a=0.01 b_z=1000` | $15.0^\circ$ | $15.0^\circ$ | unchanged |
| `MHD a=0.01 b_z=300` | $26.0^\circ$ | $22.0^\circ$ | $-4.0^\circ$ |
| `MHD a=0.01 b_z=100` | $55.3^\circ$ | $40.0^\circ$ | $-15.3^\circ$ (bracket $35^\circ\text{–}40^\circ$; $3.2\text{–}3.6\times$ above hydro $11.1^\circ$) |
| `MHD a=0.01 b_z=30` | `CONNECTED ALL` | $80.0^\circ$ | high-tilt fold only (bracket $75^\circ\text{–}80^\circ$) |
| `MHD a=0.01 b_z=10` | `CONNECTED ALL` | `CONNECTED ALL` ($\le 84^\circ$) | unchanged |
| `MHD a=0.03 b_z=300` | $40.0^\circ$ | $40.0^\circ$ | unchanged |
| `MHD a=0.03 b_z=100` | $63.4^\circ$ | $60.0^\circ$ | $-3.4^\circ$ (exact across grids/$C_q$) |
| `MHD a=0.03 b_z=30` | `CONNECTED ALL` | `CONNECTED ALL` ($\le 84^\circ$) | unchanged (invariant across grids/$C_q$ and $\mathrm{Pm} \in [0.5, \infty]$) |
| `MHD a=0.03 b_z=10` | `CONNECTED ALL` | `CONNECTED ALL` ($\le 84^\circ$) | unchanged |
| `MHD a=0.10 b_z=30` | `CONNECTED ALL` | `CONNECTED ALL` ($\le 84^\circ$) | unchanged |
| `MHD a=0.10 b_z=10` | *(not previously tabulated)* | `CONNECTED ALL` ($\le 84^\circ$) | newly verified connected |

---

## Request 2 — Recompute Part B connected warps in the $H/R < 0.015$ regime and explicitly state that torn-disk geometries/radii are prescribed

- **All Part B Connected Warps Recomputed Strictly in $H/R < 0.015$:**
  - Replaced the previous `H/R = 0.03` warps (`Warp_Mag30_R266`, `Warp_Mag45_R399`) with genuine $H/R < 0.015$ magnetized BVP warps computed from Part A's 1D PDE torque curves (`assert hr_w < 0.015` enforced in `verify.py`), extending the radiative disk grid from $r_{\rm out} = 2500\,r_g$ to $r_{\rm out} = 15{,}000\,r_g$ ($r_{\rm out}/r_{\rm BP} = 2.53$ at $H/R = 0.005$, verified converged to $<0.5\%$ against $r_{\rm out} = 30{,}000\,r_g$ directly in `verify.py` and up to $60{,}000\,r_g$ offline):
    - `Warp_Mag30_H010` ($H/R=0.010, \alpha=0.03, \beta_z=30, 30^\circ$, $r_{\rm BP}=2137.7\,r_g$)
    - `Warp_Mag45_H010` ($H/R=0.010, \alpha=0.03, \beta_z=30, 45^\circ$, $r_{\rm BP}=2315.0\,r_g$)
    - `Warp_Mag45_H005` ($H/R=0.005, \alpha=0.03, \beta_z=30, 45^\circ$, $r_{\rm BP}=5937.5\,r_g$)
    - `Warp_Vis45_H010` ($H/R=0.010, \alpha=0.10, \beta_z=\infty, 45^\circ$, $r_{\rm BP}=967.8\,r_g$)
  - **BLR Latitude Quadrature Bug Fixed During Hardening:** Replaced the 3-point $\lambda \in \{-10^\circ, 0^\circ, +10^\circ\}$ rule (whose $\lambda = 0^\circ$ node sat on the flat-disk $|\sin\lambda|$ cusp, causing an $-11.0\%$ flat-disk error, and ran strictly parallel to the outer disk, bypassing outer-disk shadowing of the tilted inner sub-disk and inflating `Torn_45_R20` $L_{\rm BLR}$ by $+34\%\text{–}+38\%$) with an exact 6-bin midpoint rule ($\lambda \in \{\pm 2.5^\circ, \pm 7.5^\circ, \pm 12.5^\circ\}$, matching analytical flat $\sin^2 15^\circ = 0.0670$ to $0.10\%$ and $n_{\rm lat}=16$ torn-disk values to $0.29\%$), and replaced endpoint-weighted upper-BLR quadrature with the exact 3-bin midpoint rule ($7.5^\circ, 12.5^\circ, 17.5^\circ$).
  - **Old vs. New Connected-Warp Numbers (Key Physical Shift in True $H/R < 0.015$ Regime, with Full-Disk `r_emit_max = r_out`, Smooth 6-Azimuth $R_{1/2}$, and 12-Azimuth Precession Audit):**
    - Self-irradiation $L_{\rm irr}/L_{\rm bol}$: old `0.33%–0.71%` $\to$ new **`0.08%–0.54%`** (with $4\pi$ error cut to $\le 0.04\%$, clean separation from prescribed torn disks at `4.83%–7.82%`).
    - $4\pi$-averaged $K(2.2\,\mu\mathrm{m})$ excess: old `+6.3%–12.0%` $\to$ new **`+0.8%–+12.3%`** (`1.008` at $H/R=0.005$).
    - Smooth 6-azimuth-averaged 3D half-light radius $R_{1/2}(5100\,\text{\AA})/R_{1/2,\rm flat}$ at $i_{\rm obs}=20^\circ$ (eliminating discrete-ring stairstep quantization): old `1.160–1.345` $\to$ new **`1.001–1.032` across all four $H/R < 0.015$ connected warps** (since $r_{\rm BP} \gg 93.6\,r_g$), making $R_{1/2}$ inflation ($1.13\text{–}1.74\times$ in UV/optical) a clean signature of inner torn disks rather than connected $H/R < 0.015$ warps.
    - Multi-azimuth precession variability & lags (`Table B3`): reports both the $\phi_{\rm obs}=0^\circ$ symmetry-plane values (`lag = -180.0 deg`) and full 12-azimuth ranges at $i_{\rm obs}=20^\circ$ (`rms_EUV = 0.28–0.76`, `|lag(V-EUV)| = 136.2°–180.0°` on `Torn_45_R20`, `142.7°–180.0°` on `Torn_65_R20`, `80.6°–180.0°` on `Torn_45_R60`).
    - Type-1 ($i_{\rm obs}=20^\circ$, 12-azimuth avg) foreshortening and surrounding-gas reprocessing: $f_{\rm tor}(30^\circ) = 0.350\text{–}0.459$ ($1.40\text{–}1.84\times$ flat, vs. old `0.334–0.434`); with the corrected 6-bin midpoint BLR quadrature, connected warps give $L_{\rm ion}^{\rm BLR}/\text{flat} = 2.51\text{–}3.48\times$ and Type-1 EW boost $2.90\text{–}4.92\times$, while prescribed torn disks give $2.64\text{–}3.23\times$ cycle-avg (up to $4.18\times$ at $180^\circ$) and EW boost $4.30\text{–}5.80\times$ (up to $10.9\text{–}18.3\times$ at $180^\circ$).
- **Explicit Prescribed Torn-Disk Framing:**
  - Stated transparently across `## Result`, `## Claim`, `## Which open part`, `## Derivation`, `## Verification`, and `## Comparison with known results` that the Part B torn-disk geometries (`Torn_45_R20`, `Torn_65_R20`, `Torn_45_R60`) and tear radii ($R_{\rm tear} = 20, 60\,r_g$) are **prescribed** (motivated by existing toroidal/zero-net-flux GRMHD tearing simulations) rather than dynamically predicted by Part A's steady-state equilibrium BVP.

---

## Request 3 — Correct three factual/numerical statements (plus literature equation-number fixes)

1. **Raj, Nixon & Doğan (2021) Comparison (`## Comparison with known results` & Block 1 of `verify.py`):**
   - Removed the overclaimed "Matches hydro boundary quantitatively" statement and the inaccurate "4/18 tear; $\alpha=0.3$ stay connected" summary.
   - Added an explicit Block 1 benchmark at Raj et al.'s exact spin $a = \frac{2}{3}(4-\sqrt{10}) = 0.5585$ ($R_{\rm ISCO}=4.00\,r_g$), reporting exact asymptotic steady-state BVP outputs side by side with Raj et al.'s 5/18 unstable SPH runs (including Case E anomalous tilt-break at $\alpha=0.30, H/R=0.02, 60^\circ$): at $H/R=0.02$, our asymptotic solver gives $\theta_{\rm fold} = 40.0^\circ$ ($\alpha=0.03$), $84.0^\circ$ ($\alpha=0.10$), and $80.0^\circ$ ($\alpha=0.30$) vs. Raj et al.'s breaking at $30^\circ$ ($\alpha=0.03$) and $60^\circ$ ($\alpha=0.10, 0.30$).
   - Quantitatively explained the difference via (i) Raj et al.'s finite outer disk truncation $R_{\rm out} = 120\,r_g$ (comparable to or smaller than $r_{\rm BP}(10^\circ) = 99.0\text{–}242.1\,r_g$ and strictly inside $r_{\rm BP} = 164.0\text{–}351.9\,r_g$ at $30^\circ\text{–}60^\circ$ for $H/R=0.02$, now printed directly in Block 1; setting `r_out=120` compresses the warp and lowers $\theta_{\rm fold}$ to $12.0^\circ, 22.0^\circ, 50.0^\circ$ at $\alpha=0.03, 0.10, 0.30$), (ii) non-Keplerian Einstein-potential shear $q(r)\in[1.5,1.75]$ (verified in Block 1 with linearly interpolated Doğan $\psi_c$: at $\alpha=0.10$, $\psi_c$ drops from $2.714 \to 2.249$ at $q=1.60$, matching Raj et al. Fig. 4's $\sim 2.25$), and (iii) transient differential-precession overshoots and anomalous tilt-breaking outside steady-state BVP theory.
2. **Scope of "Connected across every tested $(H/R, a, \alpha)$" for $\beta_z \le 30$ (Expanded Table A2 & Linearly Interpolated Doğan $\psi_c$):**
   - Expanded Table A2 from 12 rows (only $\alpha=0.03, \beta_z=30$) to **54 rows**, testing all 6 $(a, H/R)$ combinations ($H/R \in \{0.05, 0.015, 0.005, 0.001\}, a \in \{0.50, 0.9375, 0.99\}$) across **all four $\alpha \in \{0.005, 0.01, 0.03, 0.10\}$** for **both $\beta_z = 30$ and $\beta_z = 10$** (plus Hydro $\alpha = 0.03$, where linearly interpolated $\psi_c = 0.368$ now cleanly resolves local Doğan instability at `th_inst = 34.4 deg` for $H/R=0.015$ before its `40.0 deg` fold).
   - Updated the statement to match the direct 1D PDE grid strictly: **$\beta_z = 10$** is connected ($\le 84^\circ$) across every tested $(H/R, a, \alpha)$ (all 24 grid points); **$\beta_z = 30$** is connected ($\le 84^\circ$) across every tested $(H/R, a)$ for $\alpha \ge 0.03$ ($\alpha=0.03, 0.10$), while $\alpha = 0.01$ and $0.005$ develop only high-tilt folds at $75^\circ\text{–}80^\circ$ and $60^\circ\text{–}65^\circ$, respectively.
3. **Exact $Q_2(0)$ Drop Ratios (`## Result`, `## Derivation`, Block 2 of `verify.py`):**
   - Replaced the inaccurate `"35–142x"` summary for $\beta_z = 100, 30, 10$ ($\mathrm{Pm}=1$) with exact ratios verified and asserted in Block 2 ($Q_2^{\rm hydro} = 8.3839$ at $\alpha = 0.03, q = 1.5$):
     - $\mathrm{Pm} = 1$: **$5.5\times$** ($\beta_z=100$, $Q_2=1.518$), **$34.9\times$** ($\beta_z=30$, $Q_2=0.240$), **$126.4\times$** ($\beta_z=10$, $Q_2=0.066$), and **$214.0\times$** ($\beta_z=3$, $Q_2=0.039$).
     - Ideal $\eta_m = 0$: **$5.6\times$** ($\beta_z=100$, $Q_2=1.495$), **$38.5\times$** ($\beta_z=30$, $Q_2=0.218$), **$142.7\times$** ($\beta_z=10$, $Q_2=0.059$), and **$240.7\times$** ($\beta_z=3$, $Q_2=0.035$).
4. **Additional Citation, Equation-Number, and Physical-Precision Corrections Caught During Audits:**
   - Speicher & Blaes (2025) $|\mathbf{n}_P\cdot\mathbf{n}_i|$ irradiation kernel: corrected from Eq. 20 to **Eq. (17)**, and clarified that $|\mathbf{n}_a\cdot\mathbf{n}_b|$ preserves reciprocity ($A_a F_{a\to b} = A_b F_{b\to a}$) while **violating photon-flux conservation / solid-angle closure** between ray occlusion and surface absorption (causing the $-10.97\%$ bolometric deficit).
   - Non-isothermal $\omega_3$ detuning formula: distinguished adiabatic perturbations on an isothermal background ($\omega_3 = \sqrt{1+3\gamma}\,\Omega$) from a hydrostatic adiabatic polytropic disk $p_0 \propto \rho_0^\gamma$ ($\omega_3 = \sqrt{6\gamma-2}\,\Omega$, both $>2\Omega$ for $\gamma > 1$).
   - Paris & Ogilvie (2018) nonlinear 1D MHD equations: corrected from "Eqs. 321–365" to **Eqs. (37)–(44)**.
   - Ogilvie & Latter (2013) total energy equation: corrected from "Eq. 746" to **Eq. (43)** (laminar **Eq. 80**).
   - Additional precision fixes: corrected $\kappa_1 = 1.1384$ (from `1.1390`), $4\pi$ conservation ceiling $\le 0.36\%$ (from `0.35%`, reflecting `Torn_45_R60`'s `0.352%`), Table B4 column labels `max_dv, max_sq, max_C2`, and restricted `## Sources` to the 12 primary papers directly downloaded and read during this revision (with foundational papers noted transparently separately).
