# Revision Summary for PC-007133 (Issue #15095)

This document summarizes all point-by-point revisions made to `SOLUTION.md` and `verify.py` in response to the three reviewer requests on GitHub Issue `#15095`. Every revised number is reproduced by [`verify.py`](verify.py) (exit code `0`, runtime `61.72 s`).

---

## Point 1: Pitch-Angle-Preserving Synchrotron Cooling (Theorems 2a, 2b, 2c, Theorem 3 Cooling Integral, and Benchmarks)

**Reviewer request:** In a magnetically dominated upstream ($U_{\rm rad} \ll U_B$), synchrotron losses in a uniform field conserve $v_\parallel$, so pairs cool to $\gamma_\parallel = (1 - v_\parallel^2/c^2)^{-1/2}$ rather than $1$, and the hot enthalpy does not vanish as $\ell_{\rm up} \to \infty$ (at $\gamma_0 = 100, \ell_{\rm up} = 1000$ this residual exceeds the old bound by about an order of magnitude). Either include pitch angles (or justify fast pitch-angle scattering) or withdraw the bound.

**Changes implemented:**
1. **Withdrew the vanishing $\mathcal{O}(\frac{\alpha}{\gamma_0\ell_{\rm up}}\ln\frac{\gamma_0\ell_{\rm up}}{\alpha})$ bound for $U_{\rm rad} \ll U_B$ without scattering** and restricted the old isotropic-cooling bound strictly to regimes with isotropic IC drag ($\ell_{\rm rad,Th} \gg 1$) or external pitch-angle scattering ($\nu_{\rm scatt} \gg \nu_{\rm syn}$). We also demonstrated that self-generated scattering cannot be assumed in a laminar $\sigma_h > 1$ upstream because the 1D cooled distribution $f(u_\parallel) \propto (1+u_\parallel^2)^{-3/2}$ is both Penrose-stable and firehose-stable ($P_\parallel - P_\perp \ll 2 U_B$).
2. **Derived the covariant 2D $(\gamma', \gamma_\parallel)$ synchrotron + isotropic KN-IC ODEs** from Landau–Lifshitz synchrotron reaction and covariant Compton drag, proving $d\beta_\parallel/dt = -b_{\rm IC}(\gamma)\beta_\parallel/\gamma$ (conserving $\beta_\parallel$ identically for all $\gamma \ge 1$ when $b_{\rm IC} = 0$) and introducing the exact gyrotropic Alfvén-speed magnetization $\sigma_{h,\rm eff} = [2U_B - (P_\parallel - P_\perp)]/(e + P_\parallel)$ alongside $\sigma_{h,\rm iso}$. Verified the vectorized 2D cooling integrator in `verify.py` against `scipy.integrate.solve_ivp(..., method='Radau')` (`max integral rel err = 2.1e-12` pure syn, `6.1e-5` mixed, `4.5e-3` KN-IC).
3. **Proved the repaired Theorem 2a two-term upper bound** using Chebyshev's integral inequality on correlated ballistic capture $P_{\rm cap}(\zeta, \mu_0) = \max(0, 1 - \zeta\beta_0\mu_0)$, explicitly separating the non-vanishing parallel-streaming residual floor $\frac{c_{\rm res}(\gamma_0)}{\gamma_0} f_{\rm up, N}^{\rm ball}(\tau_{\rm in}; \alpha/\beta_0)$ ($c_{\rm res} \to 0.8326$ for $H_{\rm iso}$; $1.3562$ for $H_\parallel$) from the vanishing transverse excess.
4. **Repaired Theorem 2c (dropped the cold-pair assumption for $U_{\rm rad} \ll U_B$):** Computed the 1D parallel-streaming Dirac–Møller annihilation rate ratio $\eta_{\rm ann}^{\rm 1D} = a_{\rm ann}^{\rm 1D}/a_{\rm ann}^{\rm cold} \ge 0.807231$ (verified independently via Gauss–Legendre and `dblquad`) and bounded the $\Delta y_{\rm cool} = \ell_B^{-3/4} y_{\rm cap}$ cooling boundary layer ($\mathcal{O}(\ell_B^{-1/4})$), proving no-scattering 1D Riccati floors $\sigma_{e,\rm up}^{\rm 1D} \ge 0.8985\,\sigma_{e,\rm floor}^{\rm cold}$ and $\sigma_{h,\rm pair}^{\rm 1D,\parallel} \ge 0.3813\,\sigma_{e,\rm floor}^{\rm cold}$.
5. **Upgraded Suite 2, Suite 4, and Suite 5** to use the covariant 2D pitch-angle cooling solver, gyrotropic $\sigma_{h,\rm eff}$, and conservative 1D annihilation rate $a_{\rm ann}^{\rm 1D}$, plus an explicit $U_{\rm rad,up} = 0$ sensitivity check on NGC 1068.

| Quantity | Old (isotropic syn, #15095) | New (covariant 2D pitch-angle) | Notes |
| :--- | :---: | :---: | :--- |
| Thm 2a $\mathcal{E}_{\rm hot}$ at $\gamma_0=100, \ell_B=10^3$ | num $4.06\times 10^{-5} \le$ bnd $1.33\times 10^{-4}$ | ISO $1.93\times 10^{-3} \le 3.01\times 10^{-3}$; PAR $3.15\times 10^{-3} \le 4.78\times 10^{-3}$ | Exceeds old bnd by $14.5\times$ (ISO) / $23.7\times$ (PAR) |
| Thm 2a $\mathcal{E}_{\rm hot}$ at $\gamma_0=100, \ell_B=10^6$ | bnd $2.18\times 10^{-7}$ (vanishes) | ISO $1.88\times 10^{-3} \le 2.70\times 10^{-3}$; PAR $3.08\times 10^{-3} \le 4.40\times 10^{-3}$ | Finite non-vanishing parallel floor |
| Thm 2c annihilation floor prefactor ($U_{\rm rad}\ll U_B$) | $1.000\,\sigma_{e,\rm floor}^{\rm cold}$ (cold-pair) | $\sigma_e \ge 0.8985\,\sigma_{e,\rm floor}^{\rm cold}$; $\sigma_{h,\rm pair}^{\rm 1D,\parallel} \ge 0.3813\,\sigma_{e,\rm floor}^{\rm cold}$ | $\eta_{\rm ann}^{\rm 1D} = 0.807231$, $H_\parallel \le 3\pi/4$ |
| M87* p-only: $w_{\rm I}/2U_B$, $\sigma_{h,\rm up}$ | $5.04\times 10^{-6}$, $781.9$ | $1.09\times 10^{-5}$ ($\langle\gamma_{\rm arr}\rangle=3.91$), $\sigma_{h,\rm eff}=778.1$ | Neutrons still $117\times$ larger ($1.27\times 10^{-3}$) |
| M87* p+prim: $w_{\rm I}/2U_B$, $\sigma_{h,\rm up}$ | $7.04\times 10^{-4}$, $251.5$ | $1.01\times 10^{-3}$ ($\langle\gamma_{\rm arr}\rangle=1.37$), $\sigma_{h,\rm eff}=233.4$ | Neutrons still $3.2\times$ larger ($3.27\times 10^{-3}$) |
| NGC 1068 ($s=2$): $\sigma_{e,\rm up}$, $\sigma_{h,\rm pair}$, $\sigma_{h,\rm tot}$ | $249.4$, $280.8$, $90.3$ | $226.5$, $247.3$, $85.9$ (with X-ray IC: $\langle\gamma_{\rm arr}\rangle=1.012$) | At $U_{\rm rad,up}=0$: $\langle\gamma_{\rm arr}\rangle=1.194$, $\sigma_{h,\rm pair}=169.5$, $\sigma_{h,\rm tot}=72.6$ |

---

## Point 2: Withdrawal / Re-Establishment of $\sigma_h$ Floors, Resolution Convergence, and Explicit Parameter Domains

**Reviewer request:** Withdraw or re-establish the floors $\sigma_h \ge 70.5$ and $\sigma_h \ge 20.0$ (96-point grid minima attained at its edge; counterexamples $\sigma_h \approx 69$ at $E_{\rm ext} = 3\,\mathrm{keV}, \ell_{\rm ext} = 100, \ell_B = 10^{-6}$, and $\approx 29\text{--}36$ depending on resolution, $\approx 13$ for $H = 0.01\,y_{\rm cap}$, at $E_{\rm ext} = 100\,\mathrm{keV}, \ell_{\rm ext} = 1000$). State the exact parameter domain and remove `'all physically realizable layers'`.

**Changes implemented:**
1. **Withdrew the 96-point grid-edge floors ($\sigma_h \ge 70.5$ and $\sigma_h \ge 20.0$) and removed all occurrences of `'all physically realizable layers'`.** Every bound now states its exact hypotheses ($H \ge \beta_{\rm in} L$ vs. $H = 0.01\,y_{\rm cap}$, $\kappa_{\rm up} \le \kappa_{\rm in}$, $f_{\rm cas} \le 0.25$ with explicit $f_{\rm cas}^{-1}$ scaling, $\beta_{\rm in} = 0.1$, and external-field domain).
2. **Proved a grid-free, scale-invariant $\ell_B = 0$ hadronic-coupled pure-QED hot-pair floor** by optimizing $f_{p\gamma}(s_0, \tau_{\rm in})\,\mathcal{E}_{\rm hot}^{\rm KN}(s_0, \tau_{\rm in})$ over all $(s_0, \tau_{\rm in})$ directly (eliminating $E_{\rm ext}, \ell_{\rm ext}, \ell_B$): $\sigma_{h,\rm hot}^{\rm KN} \ge 31.12$ ($H \ge y_{\rm cap}$), $\ge 18.41$ ($H = 0.01\,y_{\rm cap}$), and $\ge 9.86$ ($H \to 0$) at $f_{\rm cas} = 0.25$ (verified to match graybody continuous optimization at $\ell_B = 0$ across $10\,\mathrm{eV}\text{--}30\,\mathrm{keV}$ to $< 0.8\%$).
3. **Resolved the $100\,\mathrm{keV}$ resolution drift** by adding a dedicated near-threshold cascade-photon grid ($\epsilon_\gamma \in 2 + [10^{-3}, 1]$ plus $[3, 10^{12}]$) and verifying medium-vs-fine resolution convergence to **$\le 0.25\%$** at all 7 test points (and $\le 0.36\%$ up to $N_\epsilon = 640, N_y = 240, N_\mu = 32$).
4. **Reproduced all reviewer counterexamples and reported converged global minima (from a 3016-point dense scan + continuous refinement) across explicit domains $\mathcal{D}_1$ ($E_{\rm ext} \le 10\,\mathrm{keV}$) and $\mathcal{D}_3$ ($E_{\rm ext} \le 100\,\mathrm{keV}$):**

| Parameter Point / Explicit Domain ($f_{\rm cas}=0.25$) | Old (#15095) | New Fast-scatt | New 2D PA (ballistic) | New 2D PA (drift+$g_{\rm geom}$) | Conv. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Grid-free $\ell_B = 0$ hot-pair KN floor ($H \ge y_{\rm cap}$) | — | $31.12$ ($31.02$ GB) | $31.12$ | — | Exact 1D |
| Grid-free $\ell_B = 0$ hot-pair KN floor ($H = 0.01\,y_{\rm cap}$) | — | $18.41$ ($18.26$ GB) | $18.41$ | — | Exact 1D |
| $\mathcal{D}_1$ ($E_{\rm ext}\le 10\,\mathrm{keV}, \ell_B\ge 10^{-6}, \ell_{\rm ext}\le 10^3$, $H=y_{\rm cap}$) | $70.5$ (edge) | $52.41$ (at $\ell_{\rm ext}=316$) | $51.07$ | $51.97$ | $0.16\%$ |
| $\mathcal{D}_1$ ($E_{\rm ext}\le 10\,\mathrm{keV}, \ell_B\ge 10^{-6}, \ell_{\rm ext}\le 10^3$, $H=0.01\,y_{\rm cap}$) | $20.0$ (edge) | $19.04$ (at $\ell_{\rm ext}=316$) | $19.03$ | $19.13$ | $0.25\%$ |
| $\mathcal{D}_1$ magnetically dominated ($U_B \ge U_{\rm ext}$, $H=y_{\rm cap}$) | — | $90.14$ | $90.83$ | $63.46$ | $0.25\%$ |
| Reviewer pt: $3\,\mathrm{keV}, \ell_{\rm ext}=100, \ell_B=10^{-6}, H=y_{\rm cap}$ | unsampled | $69.14$ | $66.06$ | $66.81$ | $0.13\%$ |
| Reviewer pt: $100\,\mathrm{keV}, \ell_{\rm ext}=10^3, \ell_B=10^{-6}, H=y_{\rm cap}$ | unsampled | $24.55$ | $13.04$ | $17.26$ | $0.24\%$ |
| Reviewer pt: $100\,\mathrm{keV}, \ell_{\rm ext}=10^3, \ell_B=10^{-6}, H=0.01\,y_{\rm cap}$ | unsampled | $11.58$ | $8.35$ | $10.46$ | $0.14\%$ |

*(Note: Suite 2 now uses the exact KA08 cross section $62.1\,\mu\mathrm{b}$ instead of the previous rounded $60\,\mu\mathrm{b}$, a $3.5\%$ tightening where $f_{p\gamma} < 1$.)*

---

## Point 3: Repair of Theorem 5 (Exact Linearized Delay Kernel $\partial q_{\rm cap}/\partial\sigma_e$)

**Reviewer request:** The linearized delay kernel is the derivative $\partial q_{\rm cap}(y; \sigma_e)/\partial\sigma_e$, not $q_{\rm cap}$ itself, and when opacities or spectrum shape depend on $\sigma_e$ this derivative need not be positive, decreasing, or convex. Prove those properties for the derivative or restrict the theorem to feedback that only rescales $q_{\rm cap}$.

**Changes implemented:**
1. **Re-derived the exact linearization of the 1D advective-annihilation PDE** in Section 6, obtaining the true linearized delay kernel $K_{\rm lin}(t) \propto q_\sigma(v_{\rm in} t)\,A(v_{\rm in} t)$ where $q_\sigma(y) \equiv \partial q_{\rm cap}(y;\sigma_e)/\partial\sigma_e|_{\sigma_e^*}$ and $A(y) = \exp(-\frac{2a_{\rm ann}}{v_{\rm in}}\int_0^y n^*(y')\,dy')$.
2. **Proved the Annihilation Convexity Lemma:** $A''(y) = \frac{2a_{\rm ann}}{v_{\rm in}^2}A(y)[q_{\rm cap}^* + a_{\rm ann}(n^*)^2] \ge 0$, so $A(y)$ is automatically positive, decreasing, and convex for all $a_{\rm ann} \ge 0$.
3. **Restricted Theorem 5 strictly to the proved sufficient regime:** Feedback that either rescales $q_{\rm cap}(y;\sigma_e) = \Phi(\sigma_e)\bar{q}(y)$ ($\Phi'(\sigma_e^*) > 0$) or has $\sigma_e$-independent opacities $\kappa_{\rm in}(\epsilon), \kappa_{\rm up}(\epsilon)$ with pointwise monotone photon-flux sensitivity $\partial F_0(\epsilon;\sigma_e)/\partial\sigma_e|_{\sigma_e^*} \ge 0$.
4. **Constructed and verified an explicit opacity-shift counterexample** proving why the restriction is essential: for $q_{\rm cap}(y;\sigma_e) = \Phi(\sigma_e)\kappa(\sigma_e)e^{-\kappa(\sigma_e)y}$ with $\Phi \propto \sigma_e^{\mathcal{G}}$ and $\kappa \propto \sigma_e^{-2\mathcal{G}}$, $q_{\rm cap}$ is completely monotone (positive, decreasing, convex) for every $\sigma_e > 0$, yet $K_{\rm lin}(t) = (2\omega_0 t - 1)\omega_0 e^{-\omega_0 t}$ changes sign and yields $\hat{K}_{\rm lin}(s) = (1 - s/\omega_0)/(1 + s/\omega_0)^2$, triggering a Hopf limit cycle at $\mathcal{G}_c = 2$ even with $\tau_{\rm layer} = 0$ (verified in `verify.py` Suite 6: stable ratio `1.000` at $\mathcal{G} = 1.5$, limit-cycle ratio `1.520` at $\mathcal{G} = 2.8$).
5. **Directly computed and verified $K_{\rm lin}(y) \propto (\partial q_{\rm cap}/\partial\sigma_e) A(y)$ for NGC 1068 Mode B** (Suite 6): confirmed that $K_{\rm lin}$ differs from $q_{\rm cap}$ by $26.5\%$, verified the Annihilation Lemma ($A(L) = 0.9918, A' < 0, A'' > 0$), empirically verified that $K_{\rm lin}$ remains positive, decreasing, and convex ($\min\mathrm{Re}[\hat{K}_{\rm lin}] = 0, \max\mathrm{Im}[\hat{K}_{\rm lin}] = 0$) because external coronal X-rays dominate $\kappa_{\rm up}$, and confirmed nonlinear 1D PDE stability ($\sigma_e^* = 6.22\times 10^4$, ratio `1.000`, vs. `17.7x` Hopf cycle with dead zone $y_{\min} = 2.0\,y_{\rm cap}$).
