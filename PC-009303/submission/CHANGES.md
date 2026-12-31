# Revision Summary for Issue #15202 (PC-009303)

This revision directly addresses all three reviewer points from `pc-intake:revision-1` on Issue #15202. Every modified equation, threshold, spectrum, and Lyapunov audit is independently reproduced and asserted by `verify.py` (stdlib + `numpy` + `scipy` only, deterministic, no network, `-W error` clean, `< 3 min` runtime, exit code `0`).

---

## Reviewer Point 1
> *1. Please revise Result 5 and Derivation section 4: with your own `simulate_cpi`, a `1e-4` seed grows by a factor of only `1.00` at `mu5 = 3.04e-3`, `1.11` at `3.5e-3` and `1.8` at `5e-3`, so saturation does not occur down to the stated threshold. Please present `4g(u*)` as an upper bound on amplification (a necessary condition only) and give the saturation window from the computed growth with a stated saturation criterion.*

### What changed
- **Previous (`SOLUTION.md` Result 5 & Derivation Sec. 4):**
  - Presented $N_e^{\max} = 4 g(u_*)\,\gamma_{\rm CPI,0}/\Gamma_f$ ($u_* = 0.28466878$, $4 g(u_*) = 0.40726438$) as defining an "exact seed-dependent CPI ignition threshold" $\mu_{5,\rm ign} = 3.038\times 10^{-3}$ ($B'_0 = 10^{-4}$) and claimed $B'_0 = 10^{-4}$ saturates CPI across the window $3.0\times 10^{-3} < \mu_{5,0} < 1.34\times 10^{-2}$.
- **Revised (`SOLUTION.md` Result 5, Derivation Sec. 4c, Verification Sec. 3, and `verify.py` Module 5):**
  - Explicitly reformulated $4 g(u_*)\,\gamma_{\rm CPI,0}/\Gamma_f$ as a **strict upper bound on single-mode linear amplification** yielding a **necessary condition only** ($\mu_{5,0} > \mu_{5,\rm nec}$: $\mu_{5,\rm nec} = 3.038\times 10^{-3}$ for $B'_0 = 10^{-4}$, and $\mu_{5,\rm nec}^{\rm th} = 9.851\times 10^{-3}$ for the Rayleigh–Jeans thermal unstable-band seed), explaining all four mechanisms that reduce spectrally integrated nonlinear growth below the bound (unpolarized $E_-$ and $u > 1$ decay, spectral width/asynchronous peaking, $71.5\%$ flipping depletion of $\mu_{5,0}$ by $\tau_* = -\Gamma_f^{-1}\ln u_*$, and nonlinear anomaly backreaction).
  - Explicitly reproduced and asserted the reviewer's diagnostic points in `verify.py` for $B'_0 = 10^{-4}$: total RMS growth factor is **$1.00$** at $\mu_{5,0} = 3.04\times 10^{-3}$ ($B'_{\rm peak} = 1.00\times 10^{-4}$), **$1.11$** at $3.50\times 10^{-3}$ ($B'_{\rm peak} = 1.11\times 10^{-4}$), and **$1.78$** at $5.00\times 10^{-3}$ ($B'_{\rm peak} = 1.78\times 10^{-4}$); net RMS amplification $B'_{\rm peak}/B'_0 \ge 2$ requires $\mu_{5,0} \ge 5.38\times 10^{-3}$.
  - Stated two explicit nonlinear saturation criteria and computed the exact saturation thresholds directly from `simulate_cpi` via root-finding:
    - **Criterion S1** ($B'_{\rm peak}/B'_{\rm sat,0} \ge 0.50$ and $B'_{\rm peak}/B'_{\rm seed} \ge 2$, noting the $\Gamma_f = 0$ cap is $B'_{\rm peak}/B'_{\rm sat,0} \approx 0.69$):
      - Pre-existing $B'_0 = 10^{-4}$: **$\mu_{5,0} \ge 9.07\times 10^{-3}$** ($B'_{\rm peak} = 4.42\times 10^{-4}$, $4.42\times$ gain, $\eta_H^{\max} = 0.568$, $97.4\%$ helical).
      - $B_0 = 0$ Rayleigh–Jeans thermal floor: **$\mu_{5,0} \ge 1.41\times 10^{-2}$** ($B'_{\rm peak} = 6.86\times 10^{-4}$, $3.77\times 10^4\times$ gain, $\eta_H^{\max} = 0.327$, $100\%$ helical).
      - Pre-existing-seed advantage window: **$9.07\times 10^{-3} \le \mu_{5,0} < 1.41\times 10^{-2}$**.
    - **Criterion S2** (majority chirality-to-helicity conversion $\eta_H^{\max} \equiv \max_\tau \frac{\lambda_5}{2\mu_{5,0}}[H_B(\tau) - H_B(0)] \ge 0.50$, with backreaction onset $\eta_H^{\max} \ge 0.10$ at $1.07\times 10^{-2}$ for thermal):
      - Pre-existing $B'_0 = 10^{-4}$: **$\mu_{5,0} \ge 7.31\times 10^{-3}$** ($B'_{\rm peak} = 3.23\times 10^{-4}$, $3.23\times$ gain, $95.2\%$ helical).
      - $B_0 = 0$ Rayleigh–Jeans thermal floor: **$\mu_{5,0} \ge 1.92\times 10^{-2}$** ($B'_{\rm peak} = 1.12\times 10^{-3}$, $B'_{\rm peak}/B'_{\rm sat,0} = 0.599$, $100\%$ helical).
      - Pre-existing-seed advantage window: **$7.31\times 10^{-3} \le \mu_{5,0} < 1.92\times 10^{-2}$**.

---

## Reviewer Point 2
> *2. Please either derive the post-wall battery spectrum at the CPI wavenumber `k ~ k_mu mu5` and compare it with thermal fluctuations at that scale, or withdraw the conclusions about the battery seeding the CPI; the `1e-12` seed used is a hard-coded value, while your `B'_frz` refers to an eddy of width `20/T`.*

### What changed
- **Previous (`SOLUTION.md` Result 5, Verification Secs. 3 & 4, and `verify.py` Modules 5–6):**
  - Hard-coded `B'_seed = 1e-12` as a "post-wall C-flow battery seed" in `simulate_cpi` (and in the Check 6c $\Gamma_f$ sweep) and claimed a "two-stage battery $\to$ CME outcome" in which the $10^{-12}$ battery seed fails below $\mu_{5,0} = 1.34\times 10^{-2}$ and saturates CPI above $2\times 10^{-2}$, even though $B'_{\rm frz}(20)$ was computed on an eddy of width $L_{\rm sh} = 20/T \ll \lambda_{\rm CPI}$.
- **Revised (`SOLUTION.md` Result 4 & 5, Derivation Secs. 4a–4b, Verification Secs. 2–4, Comparison, and `verify.py` Modules 3–6):**
  - **Derived both the exact post-wall charge-flow battery spectrum and the exact Rayleigh–Jeans thermal magnetic spectrum at the CPI wavenumber $k_{\rm CPI} = k_{\mu,\rm EM}\mu_{5,0}$** (fiducial $\mu_{5,0} = 10^{-2} \implies k_{\rm CPI} = 4.9755\times 10^{-5}\,T$):
    - **Equilibrium thermal magnetic floor** (rigorously equilibrated by Johnson–Nyquist resistive noise on $\tau_{\rm eq} = (\eta_{\rm EM} k_{\rm CPI}^2)^{-1} = 5.96\times 10^{-4}\,\tau_{\rm perc} \ll \tau_{\rm perc}$):
      $$B'_{\rm th}(k) = \sqrt{\frac{30}{\pi^4 g_*}}\left(\frac{k}{T}\right)^{3/2} \implies B'_{\rm th}(k_{\rm CPI}) = 1.885\times 10^{-8}, \quad B'_{\rm th}(k_*) = 2.863\times 10^{-9}, \quad B'_{\rm th,band}(0,k_{\rm CPI}) = 1.088\times 10^{-8}.$$
    - **Post-wall charge-flow battery spectral projections across $v_w \in [0.05, 0.85]$:**
      1. Uniform-$v_\perp$ HTL quadrupole-screened frozen battery at $L_{\rm sh} = k_{\rm CPI}^{-1}$ ($\propto k_{\rm CPI}^3$): $B'_{\rm batt,quad}(k_{\rm CPI}) = (3.16\times 10^{-20}\text{--}4.88\times 10^{-19})$ ($\sim 10^{-11}\times B'_{\rm th}$).
      2. Causal Batchelor ($E_B \propto k^4$) infrared tail of space-filling $L_{\rm sh} = 20/T$ eddies ($\propto (k_{\rm CPI} L_{\rm sh})^{5/2}$): $B'_{\rm batt,eddy}(k_{\rm CPI}) = (1.31\times 10^{-19}\text{--}3.15\times 10^{-18})$ ($\sim 10^{-10}\times B'_{\rm th}$).
      3. Optimistic coherent wall-sheared surface-current sheet upper bound (wall-scale velocity step $v_\perp(z) = \frac{1}{2}v_{\max}\cdot\frac{1}{2}[1+\tanh(z/L_w)]$ modulated coherently at $k_\perp = k_{\rm CPI}$, ignoring Kolmogorov/viscous suppression): $B'_{\rm batt,sheet}(k_{\rm CPI}) = \eta_Y k_{\rm CPI}|\mathcal{I}_0|/v_w = (1.07\text{--}6.23)\times 10^{-14}$ ($B'_{\rm batt,sheet}/B'_{\rm th}(k_{\rm CPI}) = 5.65\times 10^{-7}\text{--}3.31\times 10^{-6}$, i.e., **5–6 orders of magnitude below thermal**; even the unphysical sign-flipping $L^1$ mathematical ceiling $(0.95\text{--}30.9)\times 10^{-13}$ remains $\ge 6.1\times 10^3\times$ below thermal).
  - **Explicitly withdrew all conclusions about the charge-flow battery seeding the CPI** and **completely eliminated the hard-coded `1e-12` seed** from `SOLUTION.md` and `verify.py`. Replaced the $B_0 = 0$ CPI initial condition in `simulate_cpi` (and the Check 6c $\Gamma_f$ sweep) with the exact parameter-free Rayleigh–Jeans thermal spectrum $E_{\pm,i}(0) = (k_{i+1}^3 - k_i^3)/(6\pi^2 \rho_0/T^4)$ (verified invariant to UV cutoff $k_{\max} \in [k_{5,0}, 2 k_{5,0}]$ to $2.25\times 10^{-6}$).

---

## Reviewer Point 3
> *3. Please correct the statement in Derivation section 2 that the free energy with the added `mu5^2` term is non-increasing when `mu5` is nonzero: for spatially varying `mu5` the charge-pressure, advection and `C5 mu B'` terms do not cancel (a 1D evaluation of your equations gives `dF/dtau > 0`). Either restrict the claim or supply a functional that works.*

### What changed
- **Previous (`SOLUTION.md` Derivation Secs. 1–2):**
  - The momentum equation included the charge osmotic pressure $-\frac{\rho_0}{\rho}\nabla(\frac{\rho'^2_{\rm el}}{2m_D^2})$ only, omitted the axial chemical osmotic pressure $-\frac{\rho_0}{\rho}\nabla(\frac{k_\mu}{2\lambda_5}\mu_5^2)$, and did not enforce the Debye–susceptibility Onsager relation between $m_D^2$ and $(N_Q, k_\mu, \lambda_5, C_5)$. Section 2 nonetheless asserted without qualification that adding $\frac{k_\mu}{2\lambda_5}\mu_5^2$ to $\mathcal{F}$ left $\mathrm{d}\mathcal{F}/\mathrm{d}\tau \le 0$ for $\mu_5 \neq 0$.
- **Revised (`SOLUTION.md` Result 1, Derivation Secs. 1–2, Verification Sec. 1, and `verify.py` Modules 1 & 2e):**
  - **Exact analytical diagnosis:** Derived the exact time-derivative identity for $\mathcal{F} = \mathcal{F}_0 + \int \frac{k_\mu}{2\lambda_5}\mu_5^2\,\mathrm{d}^3x$:
    $$\frac{\mathrm{d}\mathcal{F}}{\mathrm{d}\tau} = -\mathcal{D}_{\rm tot} + (1 - \delta_p)\int \mathbf{v}\cdot\nabla\!\left(\frac{k_\mu}{2\lambda_5}\mu_5^2\right)\mathrm{d}^3x + \left(\frac{k_\mu C_5}{\lambda_5} - \frac{N_Q C_{\rm flow} k_\mu^2}{m_D^2}\right)\int \mu(\mathbf{B}'\cdot\nabla\mu_5)\,\mathrm{d}^3x,$$
    pinpointing the exact uncompensated $\mu_5$ advection term and the charge-pressure CME + CSE ($C_5\mu\mathbf{B}'$) mismatch.
  - **Explicit restriction of the unmodified system ($\delta_p = 0$ or unmatched $m_D$):** Stated explicitly that $\mathrm{d}\mathcal{F}/\mathrm{d}\tau \le 0$ fails for generic spatially varying $\mu_5$ and holds only for $\mu_5 = 0$ (which already proves Theorem 1 eliminating the C-flow instability) or spatially uniform $\mu_5(\tau)$ with $\nabla\cdot\mathbf{v} = 0$.
  - **Thermodynamically consistent system & working Lyapunov functional:** Supplied the exact thermodynamic closure in Derivation Sec. 1—(i) retaining the complete grand-canonical osmotic pressure $-\frac{\rho_0}{\rho}\nabla\!\left(\frac{\rho'^2_{\rm el}}{2m_D^2} + \frac{k_\mu}{2\lambda_5}\mu_5^2\right)$ ($\delta_p = 1$) in the momentum equation, and (ii) enforcing the exact Debye–susceptibility Onsager relation $m_D^2 = N_Q k_\mu\lambda_5/C_5^2 = 2 N_Q k_\mu^2/C_\omega$ (verified identically to 12 digits for both SM $U(1)_Y$ and $U(1)_{\rm EM}$)—under which both indefinite residuals vanish identically and $\mathrm{d}\mathcal{F}/\mathrm{d}\tau = -\mathcal{D}_{\rm tot} \le 0$ holds unconditionally for arbitrary 3D spatially varying fields.
  - **Numerical verification in `verify.py` Module 2e:**
    - Reproduced $\mathrm{d}\mathcal{F}/\mathrm{d}\tau > 0$ on spatially varying 1D3V profiles ($N_x = 256$) for all three broken combinations ($\delta_p = 0$ with $m_D = 2 m_{D,\rm th}$: $+1.3318\times 10^{-4}$; $\delta_p = 0$ with exact $m_{D,\rm th}$: $+6.4734\times 10^{-6}$; $\delta_p = 1$ with $m_D = 2 m_{D,\rm th}$: $+1.2529\times 10^{-4}$), matching the analytic residual formula to $\le 6.78\times 10^{-19}$, and over 600 RK4 steps ($\delta_p = 0$: $\mathcal{F}$ rises from $2.096683\times 10^{-2}$ to $2.097852\times 10^{-2}$, $\mathrm{d}\mathcal{F}/\mathrm{d}\tau > 0$ on $92.7\%$ of steps).
    - Verified exact Lyapunov decay for the thermodynamically consistent system ($\delta_p = 1$, exact $m_{D,\rm th}$): $|\mathrm{d}\mathcal{F}/\mathrm{d}\tau + \mathcal{D}_{\rm tot}| = 1.59\times 10^{-19}$ instantaneously, and strict monotonic decrease across 600 nonlinear 1D3V RK4 steps ($\mathcal{F}: 2.096683\times 10^{-2} \to 2.081790\times 10^{-2}$, $\max\mathrm{d}\mathcal{F}/\mathrm{d}\tau = -7.574\times 10^{-5} < 0$, relative budget error $2.02\times 10^{-8}$).
