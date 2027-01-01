## Result

We solve the stable static three-dimensional nonlinear symmetron boundary-value problem
$$\nabla^2 \phi = \left(\frac{\rho(\mathbf{x})}{M_s^2} - \mu^2\right)\phi + \lambda \phi^3$$
with realistic finite-trench geometry, measured multi-layer solid densities $\rho(\mathbf{x})$, and strictly pressure-marginalized residual gas density $\rho_{\rm vac}(P)$ ($P \in [0, P_{\max}]$) for both:
1. **Benchmark finite-trench geometry** specified in PC-2830 and Elder et al. (`arXiv:1912.10015`, Sec. V): sphere radius $R = 150\,\mu\text{m}$, near clearance $D_{\rm near} = 15\,\mu\text{m}$, and $200\times 200\times 50\,\mu\text{m}$ finite trenches (both isolated and periodic arrays) inside a $40\times 45\text{ cm}$ vacuum chamber.
2. **Actual published deep-trench Casimir measurement** of Bimonte et al. (`arXiv:2104.03857`, *Universe* **7**, 93, 2021): SEM-measured Au($250\text{ nm}$)/Cr($10\text{ nm}$)/sapphire sphere ($R = 149.7 \pm 0.2\,\mu\text{m}$) facing the rotating DRIE-etched Au($150\text{ nm}$)/Cr($10\text{ nm}$)/Si($100\,\mu\text{m}$) measurement ring $n_{\rm tr} = 300$ (radial trench length $L_r = 150\,\mu\text{m}$, azimuthal period $P_{\rm az} = 158.650\,\mu\text{m}$, trench and ridge widths $W_{\rm az} = W_{\rm ridge} = 79.325\,\mu\text{m}$, depth $d_{\rm T} = 50\,\mu\text{m}$) at residual air pressure upper bound $P \le 10^{-6}\text{ Torr}$ ($T = 295.25\text{ K}$, $\rho_{\rm vac} \le 6.7814\times 10^6\text{ eV}^4$) across all 79 measured separations $z_k \in [0.20, 8.00]\,\mu\text{m}$ (Fig. 16).

### Principal Quantitative Findings

1. **Strict $\lambda$-Scaling Invariance and Pressure-Marginalized Exclusions**: Writing $\mu_{\rm eff}(P) = \sqrt{\mu^2 - \rho_{\rm vac}(P)/M_s^2}$ (for $\mu^2 M_s^2 > \rho_{\rm vac}(P)$), $v_{\rm eff} = \mu_{\rm eff}/\sqrt{\lambda}$, $\varphi = \phi/v_{\rm eff}$, and $\hat{\mathbf{x}} = (\mu_{\rm eff}/\hbar c)\mathbf{x}$ eliminates $\lambda$ identically from the variable-density PDE:
   $$\hat\nabla^2 \varphi = \left(\frac{\rho(\mathbf{x}) - \rho_{\rm vac}(P)}{\mu_{\rm eff}^2 M_s^2} - 1\right)\varphi + \varphi^3, \qquad F_z(\mu, M_s, \lambda; P) = \frac{\mu_{\rm eff}^2}{\lambda}\,\hat F_z(\mu_{\rm eff}, M_s).$$
   Because Bimonte et al. (`2104.03857`) reports only an upper pressure bound $P \le 10^{-6}\text{ Torr}$, every experimental 95% CL bound reported here is strictly marginalized over the entire allowed interval,
   $$\lambda_{\max}^{\rm cons}(\mu, M_s) \equiv \inf_{P \in [0,\, 10^{-6}\text{ Torr}]} \lambda_{\max}(\mu, M_s; P),$$
   eliminating all spurious near-threshold vacuum-density Compton-stretching spikes.

2. **Converged 3D Scalar Faraday Shielding and Trench-Pocket Threshold (Benchmark $200\times 200\times 50\,\mu\text{m}$ Trench)**:
   - Because the grounded $2R = 300\,\mu\text{m}$ sphere at $D = 15\,\mu\text{m}$ blankets the $200\times 200\,\mu\text{m}$ trench opening, it Faraday-shields the trench interior ($\psi_{\rm tr} = 1.11\times 10^{-4}$ in the $\mu \to 0$ Laplace limit).
   - Solving the 3D Laplace problem to machine precision (`rel_res <= 1.4e-12`) with an exact Symmetric Positive-Definite (SPD) vertex-centered finite-volume Exact-Galerkin Multigrid PCG solver (`GalerkinMG3D`, verified against direct sparse LU to `4.2e-10`) across four nested domain sizes $H \in [8R, 32R]$ (Neumann vs. Dirichlet-$z$ outer BCs differing by $0.0049\%$ at $32R$, total $10R \to \infty$ box shift $-0.29\%$) and four 3D grid levels $m = 1, 2, 3, 4$ up to $225\times 225\times 289$ (**$14.6\times 10^6$ grid points / $11.1\times 10^6$ free DOFs**, observed convergence order $p_{(2,3,4)} = 1.356$ matching the analytical $O(h^{4/3})$ $90^\circ$ re-entrant corner singularity) yields the converged isolated-trench contrast:
     $$\frac{\Delta\mathcal{G}_{\rm 3D}}{R^2} = +(2.34 \pm 0.04)\times 10^{-4} \qquad \text{vs. infinite-plate bispherical } \frac{\Delta\mathcal{G}_{\rm inf}}{R^2} = -3.80692.$$
     This corresponds to a **$(1.63 \pm 0.03)\times 10^4\times$ suppression** (and opposite sign), shifting the $\mu \ll 1/R$ exclusion boundary by **$\Delta\log_{10}\lambda_{\max} = -4.21 \pm 0.01$ decades** (and for a 1D periodic row of $200\times 200\times 50\,\mu\text{m}$ trenches at period $400\,\mu\text{m}$: $\Delta\mathcal{G}_{\rm per}/R^2 = -0.0175 \pm 0.0015$, a $217 \pm 20\times$ suppression, $\Delta\log_{10}\lambda_{\max} = -2.34 \pm 0.04$ decades). The isolated trench never exhibits the infinite-plate zero-crossing at $\mu_{\rm cross}^{\rm inf} = 1.57\text{ meV}$.
   - Only above the 3D trench-pocket symmetry-breaking threshold $\mu_{\rm pocket} = 9.36\text{ meV}$ ($\hat R = 7.11$) does the field turn on inside the trench ($\varphi_{\rm tr} = 0.001 \to 0.461 \to 0.768 \to 0.981$ at $\hat R = 3.2, 7.6, 10.0, 20.0$). The differential force ratio $\delta\hat F_{\rm 3D}/\delta\hat F_{\rm inf}$ rises from $0.0032$ ($\mu = 4.21\text{ meV}$) and $0.0216$ ($7.24\text{ meV}$) to $0.360$ ($10.0\text{ meV}$), $0.770$ ($13.2\text{ meV}$), $0.956$ ($18.4\text{ meV}$), and $0.998$ ($26.3\text{ meV}$). A converged Laplace width scan ($W = 100$ to $4000\,\mu\text{m}$) shows $\Delta\mathcal{G}_{\rm 3D}/R^2 = +9.96\times 10^{-8}$ at $W = 100\,\mu\text{m}$, $+2.145\times 10^{-4}$ at $200\,\mu\text{m}$, crossing zero for $W/2R \in (1, 2)$, and recovering only $47.2\%$ of the infinite-plate contrast even at $W = 2000\,\mu\text{m}$.

3. **3D Periodic-Grating Overhang Force Inversion and Finite-Skin-Depth Trench Widening**:
   - In Bimonte et al.'s actual grating ($W_{\rm az} = 79.33\,\mu\text{m} < 2R = 299.4\,\mu\text{m}$, pocket threshold $\mu_{\rm pocket} = 13.53\text{ meV}$), the differential force exhibits a **double sign inversion**: weak positive sub-threshold contrast ($\Delta\mathcal{G}_{\rm Bim}/R^2 = +(2.3 \pm 0.3)\times 10^{-3}$ at $z = 7.5\,\mu\text{m}$, $\psi_{\rm tr} = 1.27\times 10^{-6}$, $H = 10R$ vs. $16R$ shift $0.022\%$, $\sim 1650\times$ suppression), flipping **negative** ($|F_{\rm trench}| > |F_{\rm ridge}|$) across $\mu \in [9.5, 22]\text{ meV}$ with a deep negative peak $\delta\hat F_{\rm 3D} = -11.08$ ($m = 2$, $z = 5.1\,\mu\text{m}$, first-harmonic factor $\eta_{\rm harm} = 0.850$) at $\mu = 14.5\text{ meV}$ ($\hat R = 11.0$) because the sphere flanks overhang adjacent ridges while trench walls still suppress the central field, and re-inverting positive above $\mu \approx 22\text{ meV}$ to match 3D-topography PFA within $0.1\text{--}1.5\%$ at $\mu = 36.9\text{ meV}$.
   - Including finite surface impedance $\kappa_{\rm eff}(M_s)$ in 3D Robin solves reveals **skin-depth trench widening**: penetration depth $\delta_{\rm eff} = 1/\kappa_{\rm eff}$ enlarges the effective trench cavity, lowering $\mu_{\rm pocket}(M_s)$ and enhancing $\delta\hat F_{\rm 3D}$ by $+55.0\%$ at $\mu = 10.0\text{ meV}, M_s = 100\text{ GeV}$ (benchmark trench) and by $2.8\times$ at $\mu = 26.4\text{ meV}, M_s = 80\text{ GeV}$ (Bimonte grating) prior to bulk Si symmetry breaking.

4. **Unit-Conversion Correction to `1912.10015` Sec. V and Pressure-Marginalized 95% CL Exclusions from Bimonte et al. (2021)**:
   - Using CODATA $\hbar c = 0.197327\text{ eV}\,\mu\text{m}$ ($1\text{ kg/m}^3 = 4.31013\times 10^{15}\text{ eV}^4$, matching `2405.14638`), room-temperature air at $10^{-9}\text{ Torr}$ has $\rho_{\rm vac} = 6.781\times 10^3\text{ eV}^4$ ($68\times$ above `1912.10015`'s $10^2\text{ eV}^4$) and $10\text{ g/cm}^3$ equals $4.310\times 10^{19}\text{ eV}^4$ ($43\times$ above `1912.10015`'s $10^{18}\text{ eV}^4$). At Bimonte et al.'s $P \le 10^{-6}\text{ Torr}$, $M_{s,\rm vac}(\mu) = 2.604\times 10^{-6}\text{ GeV}/(\mu/\text{eV})$ lies $2.42$ decades above `1912.10015` Fig. 6, while real Au/sapphire/Si densities extend strong screening $0.5\text{--}1.0$ decades higher in $M_s$.
   - From the calibrated 79-point Bimonte et al. (2021) Fig. 16 dataset (first-harmonic observable $F_{\rm rep} = \frac{\pi}{2}b_1$, conservative 95% CL bounds marginalized over $P \in [0, 10^{-6}\text{ Torr}]$):
     - **Casimir-model-independent (MI) 95% CL** ($z \in [5.1, 8.0]\,\mu\text{m}$, where both Drude and plasma models pass): excludes $\lambda \le 0.54$ at $\mu = 14.5\text{ meV}$ (via the inverted overhang signal), peaking at $\lambda \le 249$ ($\log_{10}\lambda \le +2.40$) at $\mu = 0.10\text{ eV}$ on the screened plateau ($M_s \in [10^{-4}, 10]\text{ GeV}$), $\lambda \le 52.6$ at $\mu = 0.20\text{ eV}$, $\lambda \le 4.63$ at $\mu = 0.30\text{ eV}$, and $\lambda \le 1.46\times 10^{-2}$ at $\mu = 0.50\text{ eV}$ (vanishing for $\mu \ge 1\text{ eV}$ once vacuum-density spikes are removed).
     - **Full-range plasma-model 95% CL** ($z \in [0.2, 8.0]\,\mu\text{m}$, plasma consistent everywhere): extends exclusions up to $\mu = 4.0\text{ eV}$, reaching $\lambda \le 578$ at $\mu = 0.10\text{ eV}$, $\lambda \le 1.90\times 10^4$ at $\mu = 1.0\text{ eV}$ (plateau), $\lambda \le 2.64\times 10^4$ at $\mu = 1.5\text{ eV}$, $\lambda \le 1.28\times 10^4$ at $\mu = 3.0\text{ eV}$, and $\lambda \le 6.33\times 10^3$ at $\mu = 4.0\text{ eV}$.

5. **Corrected Comparison Against Published Short-Range Yukawa and Non-Casimir Bounds**:
   - **Unscreened regime ($M_s \gtrsim M_{s,\rm crit}^{\rm Au}(\mu) = 9.12\text{ GeV}/(\mu/\text{eV})$): ZERO new excluded parameter space.** Converting published 95% CL short-range Yukawa limits from Chen et al. (2016) (`arXiv:1410.7267`, Fig. 4, Casimir-less $30\text{ nm}\text{--}14\,\mu\text{m}$) and Lee et al. (2020) (`arXiv:2002.11761`, Eöt-Wash 2020, $\lambda_Y \ge 8\,\mu\text{m}$) via $\lambda_Y = \hbar c/(\sqrt{2}\mu_{\rm eff})$ and $\alpha_{\rm sym} = 2 M_{\rm Pl}^2 \mu_{\rm eff}^2/(\lambda M_s^4)$ shows they are **$40\times\text{--}2800\times$ stronger** than Bimonte et al. (2021) across the entire unscreened regime (e.g., at $\lambda_Y = 1.40\,\mu\text{m}$ / $\mu = 0.10\text{ eV}$, Chen 2016's $|\alpha| \le 2.36\times 10^6$ is $546\times$ stronger than Bimonte plasma's $1.29\times 10^9$ and $2{,}838\times$ stronger than Bimonte MI's $6.71\times 10^9$; at $\lambda_Y = 140\text{ nm}$ / $\mu = 1.00\text{ eV}$, Chen 2016's $|\alpha| \le 1.35\times 10^{10}$ is $488\times$ stronger than Bimonte plasma's $6.59\times 10^{12}$).
   - **Surviving new laboratory exclusion windows (deeply screened Au-shielded plateau only)**: Because Chen et al. (2016)'s buried Au/Si contrast sits beneath a uniform flat $d_{\rm Au} = 150\text{ nm}$ Au Casimir shield, our live 1D nonlinear multi-layer PDE calculation proves that once the symmetron penetration depth in gold $\delta_{\rm Au} = \hbar c M_s/\sqrt{\rho_{\rm Au}} = 21.63\text{ nm}\,(M_s/\text{GeV}) \ll 150\text{ nm}$ (with $M_s < M_{s,\rm crit}^{\rm Au}$), the flat overlayer exponentially suppresses Chen et al.'s differential signal ($S_{\rm Chen} = \delta F_{\rm NL}/\delta F_{\rm Yuk} \sim 10^{-16}\text{--}10^{-5}$), whereas Bimonte et al.'s $50\,\mu\text{m}$ physical trenches retain full unshielded $O(1)$ field contrast. Consequently, Bimonte et al. (2021) excludes genuinely new parameter space beyond **all** published laboratory bounds (Chen 2016, Eöt-Wash 2020, qBOUNCE, neutron interferometry, Hydrogen, and Muonium) strictly inside two screened windows:
     - *Casimir-model-independent ($\mu \approx 0.10\text{ eV}$)*: (a) the low-$M_s$ vacuum window $M_s \in [3\times 10^{-5}, 3.1\times 10^{-4}]\text{ GeV}$ below qBOUNCE's vacuum cutoff ($3.16\times 10^{-4}\text{ GeV}$) and Neutron's ($\approx 2.5\times 10^{-4}\text{ GeV}$) while Chen 2016 is gas-restored ($P \sim 10^{-5}\text{ Torr}$) and Au-shielded, excluding the full perturbative band $\lambda_{\rm EFT} < \lambda \le 1$ (up to $\lambda \le 65.5\text{--}249$ classically); and (b) the screened plateau $M_s \in [1, 10.4]\text{ GeV}$ below the nonlinear Chen 2016 crossover $M_{s,\times}^{\rm MI} = 10.4\text{ GeV}$, where Bimonte MI ($\lambda \le 242\text{--}182$) improves on qBOUNCE ($\lambda \le 8.1\text{--}0.045$) by **1.5–3.6 decades classically** and closes the strictly perturbative $\lambda \le 1$ gap across $M_s \in [2.5, 10.4]\text{ GeV}$ by **0.2–1.35 decades**.
     - *Plasma-model ($\mu \in [0.2, 3.0]\text{ eV}$)*: strictly below the Au-shielding crossover $M_{s,\times}^{\rm pl}(\mu)$ ($6.8\text{ GeV}$ at $0.2\text{ eV}$, $5.5\text{ GeV}$ at $0.3\text{ eV}$, $2.75\text{ GeV}$ at $1.0\text{ eV}$, $1.39\text{ GeV}$ at $3.0\text{ eV}$). At $\mu = 1.0\text{ eV}$, Bimonte plasma exceeds qBOUNCE across $M_s \in [0.1, 2.75]\text{ GeV}$ classically, and improves inside the strictly perturbative band $\lambda \le 1$ only over $M_s \in [0.9, 1.8]\text{ GeV}$ by $\sim 0.1\text{--}1.0$ decade before Chen 2016 overtakes.
     - *Caveat*: Direct (unshielded) Casimir measurements (e.g., Decca et al. 2007, Sushkov et al. 2011) have not yet been modeled for screened symmetrons and could probe overlapping portions of the screened plateau if similarly analyzed.

## Claim

full solution

## Which open part

PC-2830 (PC-002830) is marked `partially_resolved`: Elder et al. (`1912.10015`, PRD **101**, 064065, 2020) solved only the axisymmetric sphere-above-infinite-flat-plate nonlinear symmetron PDE in ideal vacuum ($\rho_{\rm vac} = 0$, infinite-density Dirichlet bodies) to produce forecasts, explicitly leaving open: (i) full 3D finite-trench wall modeling for the $200\times 200\times 50\,\mu\text{m}$ benchmark geometry, (ii) inclusion of actual measured multi-layer solid and residual gas densities $\rho(\mathbf{x})$ and finite chamber stability, and (iii) derivation of genuine $(\mu, M_s, \lambda)$ exclusions from an actual published finite-trench Casimir force measurement. Fischer et al. (`2405.14638`, 2024) subsequently added only prospective parallel-plate CANNEX forecasts. All three open parts are solved here with converged 3D nonlinear and finite-density multi-layer PDE calculations, strict pressure marginalization over $P \in [0, 10^{-6}\text{ Torr}]$, calibrated experimental data from Bimonte et al. (`2104.03857`, 2021), and a complete comparison against published short-range Yukawa and non-Casimir bounds.

## Derivation

### 1. Dimensionless Formulation, Scaling Invariance, and Linear Stability

The static symmetron Euler–Lagrange equation minimizes the energy functional
$$E[\phi] = \int \left[\frac{1}{2}|\nabla\phi|^2 + \frac{1}{2}\left(\frac{\rho(\mathbf{x})}{M_s^2} - \mu^2\right)\phi^2 + \frac{\lambda}{4}\phi^4 + \frac{\mu_{\rm eff}^4}{4\lambda}\right] d^3x,$$
where $\mu_{\rm eff}^2(P) \equiv \mu^2 - \rho_{\rm vac}(P)/M_s^2$. For $\mu_{\rm eff}^2 \le 0$, i.e., $M_s \le M_{s,\rm vac}(\mu; P) \equiv \sqrt{\rho_{\rm vac}(P)}/\mu$, the quadratic coefficient is non-negative everywhere and $\phi \equiv 0$ is the unique global minimizer ($F_\phi = 0$).

For $\mu_{\rm eff}^2 > 0$, define $v_{\rm eff} = \mu_{\rm eff}/\sqrt{\lambda}$, $\varphi(\mathbf{x}) = \phi(\mathbf{x})/v_{\rm eff} \in [0, 1]$, and dimensionless coordinates $\hat{\mathbf{x}} = (\mu_{\rm eff}/\hbar c)\mathbf{x}$. The PDE becomes strictly independent of $\lambda$:
$$\hat\nabla^2 \varphi = \left(\tilde m^2(\hat{\mathbf{x}}) - 1\right)\varphi + \varphi^3, \qquad \tilde m^2(\hat{\mathbf{x}}) = \frac{\rho(\mathbf{x}) - \rho_{\rm vac}(P)}{\mu_{\rm eff}^2 M_s^2}.$$
Integrating the momentum-conservation identity $\partial_j T_{ij}^\phi = (\rho/M_s^2)\phi\partial_i\phi$ over any closed vacuum surface $\mathcal{B}$ enclosing the sphere yields the attractive vertical force magnitude ($F_z^{\rm on\ sph} < 0$ toward the plate):
$$|F_z(\mu, M_s, \lambda; P)| = \frac{\mu_{\rm eff}^2}{\lambda}\,\hat F_z(\mu_{\rm eff}, M_s), \qquad \hat F_z = +\oint_{\mathcal{B}} \hat T_{zj}^{\rm eff}\, n_j\, d\hat A,$$
with $\hat T_{ij}^{\rm eff} = \partial_i\varphi\partial_j\varphi - \delta_{ij}[\frac{1}{2}|\hat\nabla\varphi|^2 + \frac{1}{4}(1 - \varphi^2)^2]$ in constant-$\rho_{\rm vac}$ vacuum. By the maximum principle and strict convexity of $E[\phi]$ on $\phi \ge 0$, a unique non-trivial stable positive solution $\varphi > 0$ exists if and only if the lowest Dirichlet eigenvalue $\Lambda_0$ of $(-\nabla^2 + \rho(\mathbf{x})/M_s^2)$ on the cavity satisfies $\Lambda_0 < \mu^2$:
- **Vacuum chamber** ($H = 40\text{ cm}$, $D = 45\text{ cm}$, `1912.10015` Sec. V): $\mu_{\rm ch} = \hbar c \sqrt{(\pi/H)^2 + (j_{01}/R_{\rm ch})^2} = 2.617\times 10^{-6}\text{ eV}$ ($6.20\times 10^{-6}\text{ eV}$ for a $10\text{ cm}$ arm clearance).
- **Finite trench pocket** (four lateral walls + floor at $\varphi = 0$, partially covered by the sphere at $z = D$): bounded below by the open-top rectangular cavity mode $k_{\rm open} = \sqrt{(\pi/W_x)^2 + (\pi/W_y)^2 + (\pi/(2d_{\rm T}))^2}$ and above by the closed-box mode ($k_z = \pi/d_{\rm T}$):
  - Benchmark $200\times 200\times 50\,\mu\text{m}$ trench: $7.59\text{ meV} \le \mu_{\rm pocket} \le 13.19\text{ meV}$; 3D linear eigenvalue solve with the $R = 150\,\mu\text{m}$ sphere at $D = 15\,\mu\text{m}$ gives $\mu_{\rm pocket} = 9.36\text{ meV}$ ($\hat R = 7.11$).
  - Bimonte et al. $79.33\times 150\times 50\,\mu\text{m}$ trench: $10.80\text{ meV} \le \mu_{\rm pocket} \le 15.27\text{ meV}$; 3D linear eigenvalue solve with the $R = 149.7\,\mu\text{m}$ sphere at $z = 6\,\mu\text{m}$ gives $\mu_{\rm pocket} = 13.53\text{ meV}$ ($\hat R = 10.26$).

### 2. Analytical Limits, Matched-Asymptotic Laplace Theorem, and Exact Yukawa Correspondence

1. **Ideal 1D Parallel Plates** (gap $L$, $\varphi = 0$ on plates): $\varphi_0 = 0$ for $\mu_{\rm eff} L \le \pi$; for $\mu_{\rm eff} L > \pi$, $\frac{1}{2}\mu_{\rm eff} L\sqrt{1-\varphi_0^2/2} = K\big(\frac{\varphi_0^2}{2-\varphi_0^2}\big)$ and $\hat P(L) = -\frac{1}{4}(1 - \varphi_0^2)^2$ (`1912.10015` Sec. III.A).
2. **Matched-Asymptotic $\mu_{\rm eff} \to 0$ Laplace Limit (Arbitrary 3D Geometry)**: For $\mu_{\rm eff} L_{\rm geom} \ll 1$, the outer field at $z \gg L_{\rm geom}$ satisfies the 1D kink $\varphi_{\rm out}(z) = \tanh(\mu_{\rm eff} z/\sqrt{2}) \sim (\mu_{\rm eff}/\sqrt{2}) z$. Matching to the inner zone ($r \sim L_{\rm geom} \ll \mu_{\rm eff}^{-1}$, where $\varphi = O(\mu_{\rm eff} L_{\rm geom}) \ll 1$) yields $\varphi(\mathbf{x}) = (\mu_{\rm eff}/\sqrt{2})\,\psi(\mathbf{x}) + O((\mu_{\rm eff} L_{\rm geom})^3)$, where $\nabla^2\psi = 0$ in vacuum, $\psi = 0$ on sphere and trenched plate, and $\psi \sim z$ as $z \to \infty$. Substituting into the stress tensor gives
   $$|F_z(\mu_{\rm eff} \to 0)| = \frac{\mu_{\rm eff}^4}{2\lambda}\,\mathcal{G}_{\rm Lap}, \qquad \hat F_z(\hat R \to 0) = \frac{1}{2}\hat R^2\left(\frac{\mathcal{G}_{\rm Lap}}{R^2}\right), \qquad \mathcal{G}_{\rm Lap} = \frac{1}{2}\oint_{\rm sph} (\partial_n \psi)^2 n_z\, dA.$$
   For an infinite flat plate, bispherical separation of variables ($\eta_0 = \operatorname{arccosh}(1 + D/R)$) gives
   $$\frac{\mathcal{G}_{\rm Lap}^{\rm flat}}{R^2} = 2\pi\sinh^2\eta_0\left[\cosh\eta_0\sum_{n=0}^\infty \frac{4(n+1)B_n B_{n+1}}{(2n+1)(2n+3)} - \sum_{n=0}^\infty \frac{2B_n^2}{2n+1}\right], \quad B_n = \frac{(2n+1)^2}{2\sinh((n+\frac{1}{2})\eta_0)},$$
   recovering the Lebedev–Skal'skaya touching limit $4\pi(\zeta(3)+\frac{1}{6}) = 17.1999$ as $D/R \to 0$ and the small-sphere approximation (SFA) $4\pi(1+D/R)$ as $D/R \to \infty$. At $D/R = 0.10$ ($15\,\mu\text{m}$), $\mathcal{G}_{\rm Lap}/R^2 = 18.31306$ ($32.5\%$ above SFA $13.82301$), and at $D/R = 65/150$, $\mathcal{G}_{\rm Lap}/R^2 = 22.11999$, giving $\Delta\mathcal{G}_{\rm inf}/R^2 = -3.80692$.
   - *Cancellation-free differential stress tensor*: Writing $\delta\psi = \psi_{\rm trench} - \psi_{\rm flat}$ eliminates catastrophic floating-point cancellation in $\Delta\mathcal{G} = \mathcal{G}_{\rm flat} - \mathcal{G}_{\rm trench}$:
     $$\Delta T_{zz} = -(\partial_z\psi_{\rm f}\,\partial_z\delta\psi + \tfrac{1}{2}(\partial_z\delta\psi)^2) + (\partial_x\psi_{\rm f}\,\partial_x\delta\psi + \tfrac{1}{2}(\partial_x\delta\psi)^2) + (\partial_y\psi_{\rm f}\,\partial_y\delta\psi + \tfrac{1}{2}(\partial_y\delta\psi)^2),$$
     $$\Delta T_{z\alpha} = -(\partial_z\psi_{\rm f}\,\partial_\alpha\delta\psi + \partial_\alpha\psi_{\rm f}\,\partial_z\delta\psi + \partial_z\delta\psi\,\partial_\alpha\delta\psi) \qquad (\alpha \in \{x, y\}).$$
   - *Asymptotic corner singularity and box-size scaling*: Around the $90^\circ$ re-entrant trench lip (exterior vacuum angle $3\pi/2$), $\psi \sim r^{2/3}\sin(\frac{2}{3}\theta)$, so $|\nabla\psi|^2 \sim r^{-2/3}$ and uniform/quasi-uniform Cartesian finite-volume discretization converges as $O(h^{4/3})$ ($p = 4/3 \approx 1.333$). Far from the localized sphere–trench dipole perturbation, $\psi - z = O(R^3/r^2)$, so finite-box truncation error scales as $O((R/H)^3)$ with opposite signs for lateral Neumann vs. Dirichlet-$z$ boundary conditions.
3. **3D-Topography Proximity Force Approximation ($\mu_{\rm eff} R \gg 1$)**: Integrating the local 1D pressure $\hat P(\mu_{\rm eff}(z_{\rm sph}(x,y) - z_{\rm plt}(x,y))/\hbar c)$ over the projected sphere disc $x^2 + y^2 \le R^2$ generalizes PFA cleanly to arbitrary 3D trench gratings and asymmetric finite-density multi-layers.
4. **Exact Unscreened Symmetron-to-Yukawa Conversion and Closed-Form Periodic-Grating Integral ($M_s \gg M_{s,\rm crit}$)**:
   Linearizing $\phi = v_{\rm eff}(1 - w)$ ($w \ll 1$) yields $(-\nabla^2 + m_0^2)w = (\rho - \rho_{\rm vac})/(M_s^2\hbar^2 c^2)$ with inverse range $m_0 = \sqrt{2}\mu_{\rm eff}/\hbar c$. The two-body potential between unscreened point masses $m_1, m_2$ is
   $$V_\phi(r) = -\frac{v_{\rm eff}^2}{4\pi M_s^4}\frac{m_1 m_2}{r} e^{-m_0 r} \equiv -G\alpha_{\rm sym}\frac{m_1 m_2}{r} e^{-r/\lambda_Y},$$
   which establishes the **exact** unscreened correspondence (matching `1912.10015` Eq. (17) and our multi-layer PDE solver to $< 0.2\%$):
   $$\lambda_Y = \frac{\hbar c}{\sqrt{2}\,\mu_{\rm eff}}, \qquad \alpha_{\rm sym} = \frac{1}{4\pi G}\frac{\mu_{\rm eff}^2}{\lambda M_s^4} = 2 M_{\rm Pl}^2 \frac{\mu_{\rm eff}^2}{\lambda M_s^4} \iff \lambda_{\max}^{\rm Yuk}(\mu, M_s) = \frac{2 M_{\rm Pl}^2 \mu_{\rm eff}^2}{\alpha_{\max}(\lambda_Y)\,M_s^4},$$
   where $M_{\rm Pl} = (8\pi G)^{-1/2} = 2.435323\times 10^{18}\text{ GeV}$ is the reduced Planck mass. For Bimonte et al.'s square-wave grating (fundamental harmonic $k_1 = 2\pi/P_{\rm az}$, $q_1 = \sqrt{m_0^2 + k_1^2}$) and concentric Au($250\text{ nm}$)/Cr($10\text{ nm}$)/sapphire sphere ($R_0 = 149.7$, $R_1 = R_0 - 0.25$, $R_2 = R_0 - 0.26\,\mu\text{m}$), the Helmholtz mean-value theorem gives the exact first-harmonic reported force $F_{\rm rep} = \frac{\pi}{2}b_1$:
   $$|F_{\rm rep}^{\rm Yuk}(z)| = \frac{\mu_{\rm eff}^2}{2\lambda M_s^4}\frac{I_{\rm ridge} - I_{\rm trench}}{\hbar c}\frac{\Phi_{\rm sph}^{\rm sc}}{(\hbar c)^3}\,e^{-q_1 z - (q_1 - m_0)R_0},$$
   with $\Phi_{\rm sph}^{\rm sc} = (\rho_{\rm Au}-\rho_{\rm vac})\mathcal{B}(R_0) + (\rho_{\rm Cr}-\rho_{\rm Au})\mathcal{B}(R_1) + (\rho_{\rm sapph}-\rho_{\rm Cr})\mathcal{B}(R_2)$, $\mathcal{B}(r) = \frac{2\pi}{m_0^3}[(m_0 r - 1)e^{m_0(r-R_0)} + (m_0 r + 1)e^{-m_0(r+R_0)}]$, and $I_{\rm ridge,trench} = \int (\rho(z') - \rho_{\rm vac})e^{q_1 z'} dz'$.

### 3. Numerical Solvers, Root-Cause Bug Fix, and Full 3D Grid + Box-Size Convergence

We implemented five pure-NumPy/SciPy solvers:
- **1D Asymmetric Multi-Layer Finite-Density Solvers**: $O(N)$ banded tridiagonal Newton minimization resolving all layers of both Bimonte et al. (2021) (`Vac | Sapph(150 um) | Cr(10 nm) | Au(250 nm) | Vac(L) | Au(150 nm) | Cr(10 nm) | Si(100 um) | Vac`) and Chen et al. (2016) (`Vac | Sapph | Cr(10 nm) | Au(250 nm) | Vac(L) | Au(150 nm) | Cr(10 nm) | Au/Si(2.10 um) | BK7 | Vac`), with local mesh spacing capped at $\min(t/12, \delta/6, 0.10/k_{\rm eff})$.
- **2D Axisymmetric Solvers**: (a) Shortley–Weller cut-cell Dirichlet Newton–sparse-LU solver validating `1912.10015` Fig. 5; (b) exact sparse-LU 2D cylindrical trench finite-volume Laplace solver providing an independent geometric bracket for the 3D square trench ($R_{\rm tr} = 100\,\mu\text{m}$ inscribed, $112.84\,\mu\text{m}$ equal-area, $141.42\,\mu\text{m}$ circumscribed across $H = 10R\text{--}80R$, $m = 1, 2, 4$); (c) variable-density $(r, z)$ finite-volume solver verifying the continuous 10-order-of-magnitude screening transition from $M_s = 10$ to $3000\text{ GeV}$.
- **3D SPD Exact-Galerkin Finite-Volume Multigrid PCG Solver (`GalerkinMG3D`, Laplace limit)**: Vertex-centered conservative finite-volume discretization on strictly nested inner grids ($x, y \in [0, 2R]$, $z \in [-d_{\rm T}, D + 2.6R]$ kept fixed as outer box $H \in [8R, 32R]$ grows), cut-cell sphere distances (`clip = 0.05`, checked against `0.01`), exact Galerkin coarse operators $A_c = P^T A_f P$ across up to 6 levels, degree-5 Chebyshev polynomial smoothing, direct sparse-LU coarse solve, and PCG converged to `rel_res <= 1.4e-12` on every run (verified against direct sparse LU `splu` on $25\times 25\times 33$: `max|psi_MG - psi_LU| = 1.07e-12`, `dG rel_diff = 4.22e-10`).
- **3D Nonlinear Geometric-Multigrid Solver (with Robin Surface Impedance)**: Non-uniform Cartesian 3D meshes aligned explicitly with every trench wall, Shortley–Weller sphere cut cells, transfer-matrix Robin impedance $\partial_n\varphi = \kappa_{\rm eff}\varphi$, and alias-free finite grating truncation at integer periods $X_{\rm cut} = N_{\rm per} P_{\rm az}$ ($N_{\rm per} = 2, 3$). Audited across all benchmark and Bimonte nonlinear runs: every solve converges to `max_res <= 8.0e-9` with zero box-size drift (`Hfac = 1.0` vs. `1.6` agrees to 4 digits).

**Diagnosis of Previous Laplace Inconsistency (`2.63e-4`, `2.04e-4`, `1.2e-4`, and `8.1e-4`/`1.5e-4` at `16R`)**:
In the previous submission, the Laplace runs reused a non-Galerkin FD V-cycle inside `bicgstab(..., maxiter=35)` without checking the return flag (`info != 0`). On stretched outer meshes, BiCGSTAB stalled and terminated **unconverged** with `rel_res = 2.02e-4` (`max_res = 1.61e-3`) at $H = 10R, m = 1$ (`dG = +2.04e-4`), `rel_res = 2.60e-3` (`max_res = 1.78e-2`) at $H = 16R, m = 1$ (`dG = +1.07e-3`, reproducing the spurious $\sim 8\times 10^{-4}$ jump), and `rel_res = 5.77e-4` at $H = 16R, m = 2$ (`dG = +1.53e-4`) — residual noise $8\times\text{--}100\times$ larger than the physical $O(10^{-4})$ signal (which also corrupted the previous `W = 100 um` width-scan entry). Switching to `GalerkinMG3D` eliminates this artifact completely.

**Table 1: Full 3D Laplace Grid, Box-Size, Boundary-Condition, Cut-Cell, and 2D Exact-LU Convergence Study (Isolated $200\times 200\times 50\,\mu\text{m}$ Trench, All `GalerkinMG3D` Runs Converged to `rel_res <= 1.4e-12`)**

| Study / Configuration | Grid Size ($N_x\times N_y\times N_z$) | $H/R$ | Outer BC / Notes | $\mathcal{G}_{\rm flat}/R^2$ | $\Delta\mathcal{G}_{\rm 3D}/R^2$ | $\psi_{\rm tr}$ | `rel_res` |
|---|---:|---:|---|---:|---:|---:|---:|
| **Box & BC ($m = 2$, nested)** | $113\times 113\times 145$ | 10 | Lateral Neumann | 18.36964 | $+2.26352\times 10^{-4}$ | $1.100\times 10^{-4}$ | $7.0\times 10^{-13}$ |
| | $113\times 113\times 145$ | 10 | Lateral Dir-$z$ ($0.13\%$ diff) | 18.38892 | $+2.26652\times 10^{-4}$ | $1.101\times 10^{-4}$ | $3.4\times 10^{-13}$ |
| | $129\times 129\times 161$ | 16 | Lateral Neumann | 18.33322 | $+2.25888\times 10^{-4}$ | $1.099\times 10^{-4}$ | $8.0\times 10^{-13}$ |
| | $129\times 129\times 161$ | 16 | Lateral Dir-$z$ ($0.036\%$ diff) | 18.33874 | $+2.25968\times 10^{-4}$ | $1.099\times 10^{-4}$ | $4.0\times 10^{-13}$ |
| | $129\times 129\times 161$ | 16 | Cut-cell `clip=0.01` ($-0.033\%$) | 18.33376 | $+2.25812\times 10^{-4}$ | $1.099\times 10^{-4}$ | $8.1\times 10^{-13}$ |
| | $145\times 145\times 177$ | 24 | Lateral Neumann | 18.32204 | $+2.25739\times 10^{-4}$ | $1.099\times 10^{-4}$ | $9.0\times 10^{-13}$ |
| | $145\times 145\times 177$ | 24 | Lateral Dir-$z$ ($0.011\%$ diff) | 18.32382 | $+2.25764\times 10^{-4}$ | $1.099\times 10^{-4}$ | $4.6\times 10^{-13}$ |
| | $145\times 145\times 177$ | 32 | Lateral Neumann ($+0.036\%$ vs bisph.) | 18.31970 | $+2.25709\times 10^{-4}$ | $1.099\times 10^{-4}$ | $1.4\times 10^{-12}$ |
| | $145\times 145\times 177$ | 32 | Lateral Dir-$z$ ($0.0049\%$ diff) | 18.32048 | $+2.25720\times 10^{-4}$ | $1.099\times 10^{-4}$ | $7.5\times 10^{-13}$ |
| **Grid Refinement ($H = 10R$)** | $57\times 57\times 73$ ($m=1$) | 10 | 0.24M pts | 18.39432 | $+2.15059\times 10^{-4}$ | $1.065\times 10^{-4}$ | $4.0\times 10^{-13}$ |
| | $113\times 113\times 145$ ($m=2$) | 10 | 1.85M pts | 18.36964 | $+2.26352\times 10^{-4}$ | $1.100\times 10^{-4}$ | $7.0\times 10^{-13}$ |
| | $169\times 169\times 217$ ($m=3$) | 10 | 6.20M pts ($H=16R$: $+2.2924\times 10^{-4}$) | 18.36513 | $+2.29690\times 10^{-4}$ | $1.108\times 10^{-4}$ | $9.0\times 10^{-13}$ |
| | $225\times 225\times 289$ ($m=4$) | 10 | **14.63M pts** (11.1M free DOFs) | 18.36361 | $+2.31161\times 10^{-4}$ | $1.112\times 10^{-4}$ | $1.1\times 10^{-12}$ |
| **Continuum Limit ($h\to 0, H\to\infty$)** | $p_{(2,3,4)} = 1.356$ ($\approx 4/3$) | $\infty$ | Rich/fit range `2.324–2.341e-4` (box $-0.29\%$) | 18.31306 | **$+(2.34 \pm 0.04)\times 10^{-4}$** | $1.115\times 10^{-4}$ | (converged) |
| **2D Cyl. Exact-LU Bracket** | $m = 4$ ($H = 40R$) | 40 | Inscribed $R_{\rm tr} = 100\,\mu\text{m}$ | 18.31460 | $+5.818\times 10^{-5}$ | $7.024\times 10^{-5}$ | direct LU |
| | $m = 4$ ($H = 40R$) | 40 | Equal-Area $R_{\rm tr} = 112.84\,\mu\text{m}$ | 18.31468 | $+1.990\times 10^{-4}$ | $1.195\times 10^{-4}$ | direct LU |
| | $m = 4$ ($H = 40R$) | 40 | Circumscribed $R_{\rm tr} = 141.42\,\mu\text{m}$ | 18.31455 | $+1.439\times 10^{-3}$ | $2.740\times 10^{-4}$ | direct LU |
| **Old Solver (Diagnosis)** | $49\times 49\times 73$ ($m=1$) | 10 | Old BiCGSTAB `maxiter=35` | 18.47312 | $+2.036\times 10^{-4}$ | $1.08\times 10^{-4}$ | **$2.02\times 10^{-4}$** |
| | $49\times 49\times 73$ ($m=1$) | 16 | Old BiCGSTAB `maxiter=35` (stalled) | 18.46631 | $+1.074\times 10^{-3}$ | --- | **$2.60\times 10^{-3}$** |
| | $97\times 97\times 145$ ($m=2$) | 16 | Old BiCGSTAB `maxiter=35` (stalled) | 18.36197 | $+1.528\times 10^{-4}$ | --- | **$5.77\times 10^{-4}$** |

All six continuum extrapolations — Richardson $(m=3,4)$ with $p=2$ ($2.324\times 10^{-4}$), Richardson $(3,4)$ with theoretical corner exponent $p=4/3$ ($2.336\times 10^{-4}$), power-law fit $(2,3,4)$ with $p=4/3$ ($2.337\times 10^{-4}$) or free $p=1.356$ ($2.336\times 10^{-4}$), two-term $(h^{4/3}+h^2)$ fit on $m=1\text{--}4$ ($2.339\times 10^{-4}$), and free-exponent fit on $m=1\text{--}4$ ($2.341\times 10^{-4}$) — agree to within $0.7\%$, and even the raw box-corrected $m=4$ solve ($2.305\times 10^{-4}$) lies within $1.4\%$. Combining all numerical error sources (discretization $1.4\%$, box-size $0.08\%$, outer BC $0.005\%$, cut-cell clip $0.033\%$, 3-box quadrature $0.16\%$) conservatively yields $\Delta\mathcal{G}_{\rm 3D}/R^2 = +(2.34 \pm 0.04)\times 10^{-4}$, suppression $(1.63 \pm 0.03)\times 10^4\times$, and $\Delta\log_{10}\lambda_{\max} = -4.21 \pm 0.01$ decades.

### 4. Pillar A Results: Benchmark $200\times 200\times 50\,\mu\text{m}$ Finite Trench

**Table 2: Benchmark Screened-Plateau Differential Force and $\delta F = 0.2\text{ fN}$ Exclusion Shifts Relative to the Infinite-Plate Approximation (`1912.10015`)**

| $\mu\,[\text{eV}]$ | $\hat R$ | $\delta\hat F_{\rm inf}$ | $\delta\hat F_{\rm 3D\text{-}tr}$ | $\delta\hat F_{\rm 3D\text{-}per}$ | $\delta\hat F_{\rm 3D}/\delta\hat F_{\rm inf}$ | $\log_{10}\lambda_{\rm inf}$ | $\log_{10}\lambda_{\rm 3D\text{-}tr}$ | $\Delta\log_{10}\lambda_{\rm tr}$ | $\Delta\log_{10}\lambda_{\rm per}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1.00\times 10^{-5}$ | 0.0076 | $-1.10\times 10^{-4}$ | $+6.75\times 10^{-9}$ | $-5.06\times 10^{-7}$ | $-6.1\times 10^{-5}$ | $-10.34$ | $-14.56$ | $-4.21 \pm 0.01$ | $-2.34 \pm 0.04$ |
| $1.00\times 10^{-4}$ | 0.0760 | $-1.10\times 10^{-2}$ | $+6.75\times 10^{-7}$ | $-5.06\times 10^{-5}$ | $-6.1\times 10^{-5}$ | $-6.34$ | $-10.56$ | $-4.21 \pm 0.01$ | $-2.34 \pm 0.04$ |
| $1.32\times 10^{-3}$ | 1.00 | $-0.1242$ | $+0.00016$ | $-0.0095$ | $-0.0013$ | $-3.06$ | $-5.96$ | $-2.90$ | $-1.11$ |
| $2.63\times 10^{-3}$ | 2.00 | $+0.9921$ | $+0.0016$ | $-0.0913$ | $+0.0016$ | $-1.55$ | $-4.35$ | $-2.79$ | $-1.04$ |
| $4.21\times 10^{-3}$ | 3.20 | $+4.1391$ | $+0.0132$ | $-0.5591$ | $+0.0032$ | $-0.53$ | $-3.02$ | $-2.49$ | $-0.87$ |
| $7.24\times 10^{-3}$ | 5.50 | $+15.8085$ | $+0.3421$ | $-1.7335$ | $+0.0216$ | $+0.53$ | $-1.14$ | $-1.66$ | $-0.96$ |
| $1.00\times 10^{-2}$ | 7.60 | $+29.9479$ | $+10.7736$ | $+8.0564$ | $+0.3597$ | $+1.08$ | $+0.64$ | $-0.44$ | $-0.57$ |
| $1.32\times 10^{-2}$ | 10.00 | $+41.3848$ | $+31.8721$ | $+29.3308$ | $+0.7701$ | $+1.46$ | $+1.35$ | $-0.11$ | $-0.15$ |
| $1.84\times 10^{-2}$ | 14.00 | $+50.9695$ | $+48.7066$ | $+47.6561$ | $+0.9556$ | $+1.85$ | $+1.83$ | $-0.02$ | $-0.03$ |
| $2.63\times 10^{-2}$ | 20.00 | $+54.0481$ | $+53.9631$ | $+53.5442$ | $+0.9984$ | $+2.18$ | $+2.18$ | $0.00$ | $0.00$ |
| $5.00\times 10^{-2}$ | 38.01 | $+13.3632$ | $+13.3632$ | $+13.3632$ | $+1.0000$ | $+2.13$ | $+2.13$ | $0.00$ | $0.00$ |
| $1.00\times 10^{-1}$ | 76.02 | $+0.1149$ | $+0.1149$ | $+0.1149$ | $+1.0000$ | $+0.67$ | $+0.67$ | $0.00$ | $0.00$ |

**Converged Laplace Width Crossover** (single $W \times W \times 50\,\mu\text{m}$ trench, `GalerkinMG3D`, $H = 16R$, $m = 1$, `rel_res < 9e-13`): $\Delta\mathcal{G}_{\rm 3D}/R^2 = +9.96\times 10^{-8}$ ($W = 100\,\mu\text{m}$), $+2.145\times 10^{-4}$ ($200\,\mu\text{m}$), $+4.80\times 10^{-3}$ ($300\,\mu\text{m}$), crossing zero for $W/2R \in (1, 2)$ to $-0.0576$ ($600\,\mu\text{m}$, $1.5\%$ of infinite-plate), $-0.602$ ($1000\,\mu\text{m}$, $15.8\%$), $-1.796$ ($2000\,\mu\text{m}$, $47.2\%$), and $-2.650$ ($4000\,\mu\text{m}$, $69.6\%$). For a 2D periodic lattice ($P_x = P_y = 400\,\mu\text{m}$, $N_{\rm per} = 2$), $\Delta\mathcal{G}_{\rm 2D\text{-}per}/R^2 = -7.02\times 10^{-3}$ ($542\times$ suppression); for the 1D periodic trench row ($P_x = 400\,\mu\text{m}$, $L_y = 200\,\mu\text{m}$), $N_{\rm per} = 2 \to 3$ ($m = 1$) gives $-0.01641 \to -0.01826$ and $m = 2$ ($N_{\rm per} = 2$) gives $-0.01576$, yielding $\Delta\mathcal{G}_{\rm per}/R^2 = -0.0175 \pm 0.0015$.

**3D Robin Finite-Density Enhancement**: At $\hat R = 7.6$ ($\mu = 10.0\text{ meV}$), increasing $M_s$ from Dirichlet ($\kappa \to \infty$) to $1, 10, 30, 100\text{ GeV}$ ($\hat\kappa_{\rm plt} = 912, 72.0, 16.2, 3.56$) increases $\varphi_{\rm tr}$ from $0.461$ to $0.463, 0.476, 0.519, 0.664$ and increases $\delta\hat F_{\rm 3D}$ from $+10.77$ to $+10.81, +11.25, +12.66, +16.70$ ($+55.0\%$), whereas well above threshold ($\hat R = 14.0$, $\mu = 18.4\text{ meV}$), finite skin depth monotonically reduces $\delta\hat F_{\rm 3D}$ from $48.94$ to $28.53$ at $M_s = 100\text{ GeV}$.

### 5. Pillar B Results: Strictly Pressure-Marginalized Exclusions from Bimonte et al. (2021)

In Bimonte et al. (`2104.03857`), the MTO lock-in extracts the first azimuthal Fourier harmonic $F_{\rm rep}(z) = \frac{\pi}{2}b_1(z) = \int_0^\pi F(\hat\phi; z)\cos\hat\phi\,d\hat\phi$. From Eq. (86) and Fig. 16 of `2104.03857`, the residual $R_{\rm obs}(z_k) = F^{\rm th}_{\rm Cas}(z_k) - \tilde F^{\rm expt}(z_k)$ (attractive forces negative, $F_{\rm patch} \in [-|F_{\rm patch}|, 0]$) is consistent at 95% CL within $[-\Delta(z_k), +\Delta(z_k) + |F_{\rm patch}(z_k)|]$. Adding a symmetron signal $F_{\rm rep,\phi} = -\delta F_\phi^{\rm rep}$ yields conservative 95% CL force limits (never exploiting downward noise fluctuations $R_{\rm obs} < 0$):
- Attractive contrast ($\delta F_\phi^{\rm rep} > 0$): $F_{\rm lim}^{+,\rm pl}(z_k) = \Delta + \max(0, R_{\rm pl})$; $F_{\rm lim}^{+,\rm MI}(z_k) = \max(\Delta, \Delta + R_{\rm pl}, \Delta + R_{\rm Drude})$ over $z_k \in [5.1, 8.0]\,\mu\text{m}$.
- Inverted overhang contrast ($\delta F_\phi^{\rm rep} < 0$): $F_{\rm lim}^{-,\rm pl}(z_k) = \Delta + |F_{\rm patch}| + \max(0, -R_{\rm pl})$; $F_{\rm lim}^{-,\rm MI}(z_k) = \max(F_{\rm lim}^{-,\rm pl}, F_{\rm lim}^{-,\rm Drude})$.

The polysilicon MTO backing plate ($500\times 500\times 3.5\,\mu\text{m}$ at height $z + 2R \approx 300\,\mu\text{m}$) is exponentially decoupled from the first-harmonic grating modulation by $e^{-k_1 \cdot 300\,\mu\text{m}} = 6.9\times 10^{-6}$ (and by $e^{-\sqrt{2}\mu\cdot 300\,\mu\text{m}} < 10^{-9}$ for $\mu \ge 10\text{ meV}$).

**Strict Pressure Marginalization Across $P \in [0, 10^{-6}\text{ Torr}]$**: Because `2104.03857` reports only $P \le 10^{-6}\text{ Torr}$, assuming $P = 10^{-6}\text{ Torr}$ creates spurious exclusions whenever $\rho_{\rm vac}(P)/M_s^2 \to \mu^2$ lowers $\mu_{\rm eff}$ so that $\mu_{\rm eff}\cdot 5.1\,\mu\text{m}/\hbar c \lesssim \pi$ (Compton-stretching spikes). For example, at $\mu = 0.30\text{ eV}, M_s = 10^{-5}\text{ GeV}$, the MI bound drops from `146.0` at $P = 10^{-6}\text{ Torr}$ to `6.26` at $P = 10^{-7}\text{ Torr}$ and `4.63` at $P = 0$. Furthermore, discrete separation switching across Fig. 16 can produce subtle interior-pressure minima (e.g., at $\mu = 0.20\text{ eV}, M_s = 2\times 10^{-5}\text{ GeV}$, the plasma bound is `1190` at $P = 0$, `961.7` at $P = 10^{-6}\text{ Torr}$, and dips to `922.4` at $P \approx 6\times 10^{-7}\text{ Torr}$; at $\mu = 0.30\text{ eV}, M_s = 10^{-5}\text{ GeV}$ it dips to `918.0` at $P = 9\times 10^{-7}\text{ Torr}$). Taking the infimum over a dense pressure grid $P \in [0, 10^{-6}\text{ Torr}]$ guarantees every entry in Table 3 holds for **every** gas pressure compatible with $P \le 10^{-6}\text{ Torr}$:
- For $M_s \le M_{s,\rm vac}(\mu; 10^{-6}\text{ Torr}) = 2.604\times 10^{-6}\text{ GeV}/(\mu/\text{eV})$, $P = 10^{-6}\text{ Torr}$ restores $\phi \equiv 0$, so $\lambda_{\max}^{\rm cons} = 0$.
- For $M_s > M_{s,\rm vac}(\mu; 10^{-6}\text{ Torr})$, all vacuum-density spikes vanish identically.

**Table 3: Strictly Pressure-Marginalized 95% CL Exclusions $\lambda_{\max}^{\rm cons} = \inf_{P \in [0, 10^{-6}\text{ Torr}]} \lambda_{\max}$ from Bimonte et al. (2021) (Zero Vacuum-Density Spikes)**

| $\mu\,[\text{eV}]$ | $M_{s,\rm vac}\,[\text{GeV}]$ | $M_{s,\rm crit}^{\rm Au}\,[\text{GeV}]$ | $\delta\hat F_{\rm 3D}(7.5\,\mu\text{m})$ | $\lambda_{\max}^{\rm MI}$ (plateau) | $\log_{10}\lambda_{\max}^{\rm MI}$ | $\lambda_{\max}^{\rm pl}$ (plateau) | $\log_{10}\lambda_{\max}^{\rm pl}$ | $\lambda_{\max}^{\rm pl}(10\text{ GeV})$ | $\lambda_{\max}^{\rm pl}(100\text{ GeV})$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $1.00\times 10^{-4}$ | $2.60\times 10^{-2}$ | $9.12\times 10^{4}$ | $+6.62\times 10^{-6}$ | $2.19\times 10^{-11}$ | $-10.66$ | $2.21\times 10^{-11}$ | $-10.66$ | $2.21\times 10^{-11}$ | $2.21\times 10^{-11}$ |
| $1.32\times 10^{-3}$ | $1.98\times 10^{-3}$ | $6.92\times 10^{3}$ | $+7.7\times 10^{-4}$ | $4.21\times 10^{-7}$ | $-6.38$ | $4.25\times 10^{-7}$ | $-6.37$ | $4.25\times 10^{-7}$ | --- |
| $7.25\times 10^{-3}$ | $3.59\times 10^{-4}$ | $1.26\times 10^{3}$ | $+0.5576$ | $8.38\times 10^{-3}$ | $-2.08$ | $9.26\times 10^{-3}$ | $-2.03$ | $9.26\times 10^{-3}$ | --- |
| $1.45\times 10^{-2}$ | $1.80\times 10^{-4}$ | $6.29\times 10^{2}$ | $-10.483$ | $0.541$ | $-0.27$ | $0.458$ | $-0.34$ | $0.453$ | $0.230$ |
| $2.64\times 10^{-2}$ | $9.88\times 10^{-5}$ | $3.46\times 10^{2}$ | $+15.865$ | $3.22$ | $+0.51$ | $3.25$ | $+0.51$ | $3.73$ | $9.15^*$ |
| $3.69\times 10^{-2}$ | $7.06\times 10^{-5}$ | $2.47\times 10^{2}$ | $+52.532$ | $21.5$ | $+1.33$ | $21.5$ | $+1.33$ | $21.5$ | $7.72$ |
| $5.00\times 10^{-2}$ | $5.21\times 10^{-5}$ | $1.82\times 10^{2}$ | (3D-PFA) | $67.0$ | $+1.83$ | $70.1$ | $+1.85$ | $68.4$ | $4.13$ |
| $1.00\times 10^{-1}$ | $2.60\times 10^{-5}$ | $91.2$ | (3D-PFA) | $249$ | $+2.40$ | $578$ | $+2.76$ | $501$ | $0.946$ |
| $2.00\times 10^{-1}$ | $1.30\times 10^{-5}$ | $45.6$ | (3D-PFA) | $52.6$ | $+1.72$ | $1.19\times 10^{3}$ | $+3.08$ | $980$ | $0.508$ |
| $3.00\times 10^{-1}$ | $8.68\times 10^{-6}$ | $30.4$ | (3D-PFA) | $4.63$ | $+0.67$ | $3.55\times 10^{3}$ | $+3.55$ | $2.29\times 10^{3}$ | $0.295$ |
| $5.00\times 10^{-1}$ | $5.21\times 10^{-6}$ | $18.2$ | (3D-PFA) | $1.46\times 10^{-2}$ | $-1.83$ | $1.10\times 10^{4}$ | $+4.04$ | $1.27\times 10^{3}$ | $9.68\times 10^{-2}$ |
| $1.00$ | $2.60\times 10^{-6}$ | $9.12$ | (3D-PFA) | --- | --- | $1.90\times 10^{4}$ | $+4.28$ | $210$ | $1.80\times 10^{-2}$ |
| $1.50$ | $1.74\times 10^{-6}$ | $6.08$ | (3D-PFA) | --- | --- | $2.64\times 10^{4}$ | $+4.42$ | $43.4$ | $3.91\times 10^{-3}$ |
| $3.00$ | $8.68\times 10^{-7}$ | $3.04$ | (3D-PFA) | --- | --- | $1.28\times 10^{4}$ | $+4.11$ | $1.42$ | $1.36\times 10^{-4}$ |
| $4.00$ | $6.51\times 10^{-7}$ | $2.28$ | (3D-PFA) | --- | --- | $6.33\times 10^{3}$ | $+3.80$ | $0.255$ | $2.48\times 10^{-5}$ |

*Notes*: $M_{s,\rm crit}^{\rm Au} \equiv \sqrt{\rho_{\rm Au}}/\mu = 9.12\text{ GeV}/(\mu/\text{eV})$ (bulk Si breaks symmetry at $M_{s,\rm crit}^{\rm Si} = 3.17\text{ GeV}/(\mu/\text{eV})$). $^*$Evaluated at $M_s = 80\text{ GeV}$ via 3D Robin impedance (showing the $2.8\times$ trench-widening enhancement). For $M_s \gg M_{s,\rm crit}^{\rm Au}$, Bimonte et al.'s unscreened Yukawa tails obey $\lambda_{\max}^{\rm MI}(0.10\text{ eV}) = 1.77\times 10^7\,(M_s/\text{GeV})^{-4}$, $\lambda_{\max}^{\rm pl}(0.10\text{ eV}) = 9.20\times 10^7\,(M_s/\text{GeV})^{-4}$, and $\lambda_{\max}^{\rm pl}(1.00\text{ eV}) = 1.80\times 10^6\,(M_s/\text{GeV})^{-4}$ (corresponding to $|\alpha| \le 6.71\times 10^9$ MI / $1.29\times 10^9$ plasma at $\lambda_Y = 1.40\,\mu\text{m}$ and $|\alpha| \le 6.59\times 10^{12}$ plasma at $\lambda_Y = 140\text{ nm}$ — matching Klimchitskaya & Mostepanenko `2109.06534`, and superseded by Chen et al. 2016 `1410.7267` by $488\times\text{--}2838\times$ in the unscreened regime; see `## Comparison with known results`).

**EFT and Perturbativity Validity**: Requiring $A(\phi) - 1 = \mu_{\rm eff}^2/(2\lambda M_s^2) < 1$ imposes $\lambda > \lambda_{\rm EFT} = \mu^2/(2M_s^2)$ (using $\mu_{\rm eff} \le \mu$ conservatively across $P \in [0, 10^{-6}\text{ Torr}]$), while classical dominance over quantum scalar Casimir loops requires $\lambda \lesssim \min(1, \frac{480}{\pi^2}(\mu z)^4)$ (`1912.10015` Sec. II). On the screened plateau at $\mu = 0.10\text{ eV}, M_s = 10\text{ GeV}$, $\lambda_{\rm EFT} = 5.0\times 10^{-23}$ (spanning $22.3$ decades inside the strictly perturbative classical band $\lambda_{\rm EFT} < \lambda \le 1$, extending to $\lambda = 182$ MI / $501$ plasma classically); at $\mu = 1.0\text{ eV}, M_s = 1.0\text{ GeV}$, $\lambda_{\rm EFT} = 5.0\times 10^{-19}$ ($18.3$ decades inside $\lambda_{\rm EFT} < \lambda \le 1$). In the unscreened tail ($\lambda_{\max} = C/M_s^4$), Bimonte's tail meets $\lambda_{\rm EFT}$ at $M_{s,\rm apex} = \sqrt{2C}/\mu_{\rm GeV} = 5.95\times 10^{13}\text{ GeV}$ ($\mu = 0.10\text{ eV}$, MI) and $1.90\times 10^{12}\text{ GeV}$ ($\mu = 1.0\text{ eV}$, plasma) — both superseded by Chen et al. (2016)'s unscreened apexes $3.17\times 10^{15}\text{ GeV}$ and $4.19\times 10^{13}\text{ GeV}$.

## Verification

The self-contained verification script `/workspace/submission/PC-002830/verify.py` (Python 3 standard library + `numpy` + `scipy` only, `spawn` multiprocessing with single-threaded BLAS, zero network access) checks eight independent modules live, accompanied by the production 3D convergence script `/workspace/submission/PC-002830/run_3d_convergence.py` and full raw datasets `convergence_3d_raw.json` (44 solves up to 14.6M nodes) and `master_bounds_raw.json` (198 $(\mu, M_s)$ points):
1. CODATA unit conversions (checked against `2405.14638`'s $\rho_V = 2.32\times 10^{-7}\text{ kg/m}^3 = 1.000\times 10^9\text{ eV}^4$) and chamber/pocket linear stability thresholds.
2. Live 1D finite-difference Newton solve vs. closed-form Jacobi elliptic pressure across $\mu L \in [2.5, 6.0]$ (relative error $\le 1.38\times 10^{-5}$).
3. Closed-form bispherical Laplace series (touching-sphere match to Lebedev–Skal'skaya to $< 0.2\%$), live 2D axisymmetric Shortley–Weller flat-plate validation, and live 2D cylindrical exact-LU bracket for the $200\times 200\times 50\,\mu\text{m}$ trench (`Inscribed < EqualArea < Circumscribed`, $H = 10R \to 40R$ shift $-0.24\%$).
4. Live 3D SPD Exact-Galerkin Multigrid PCG (`GalerkinMG3D`, `rel_res <= 7.0e-13`): direct sparse-LU cross-check (`rel_diff = 4.22e-10`), live isolated-trench box-size ($10R, 16R, 24R$), outer-BC (Neumann vs. Dirichlet-$z$, $0.011\%$ at $24R$), and grid ($m = 1 \to m = 2$, plus automatic verification of `convergence_3d_raw.json` through $m = 4$, 14.6M grid points) convergence, live reproduction of the old unconverged `BiCGSTAB(maxiter=35)` artifact, and alias-free Bimonte grating Laplace ($H = 10R$ vs. $16R$ shift $0.022\%$).
5. Live 3D nonlinear geometric-multigrid solves (all asserting `max_res < 1e-7`): 3D vs. 2D flat-plate check ($0.12\%$), Pillar A pocket activation and $+55.0\%$ Robin widening at $M_s = 100\text{ GeV}$, and Pillar B double sign-inversion ($\hat R = 3.5, 11.0, 20.0$).
6. Live 2D axisymmetric variable-density screening transition ($M_s = 10, 300, 3000\text{ GeV}$, matching analytical layered Yukawa to $2.1\%$).
7. Data integrity assertions across all 79 embedded Fig. 16 points from `2104.03857`, explicit reproduction of the pressure-spike drop at $\mu = 0.30\text{ eV}, M_s = 10^{-5}\text{ GeV}$ (`146.0 -> 6.26 -> 4.63`), live pressure-marginalized ($\inf_{P \in [0, 10^{-6}\text{ Torr}]}$) 95% CL bounds cross-checked against closed-form 3D periodic Yukawa (`< 0.4%`), and live 3D overhang-inversion bound at $\mu = 14.5\text{ meV}$.
8. Exact digitized published short-range Yukawa comparison (`arXiv:1410.7267` Fig. 4 Chen et al. 2016 + `arXiv:2002.11761` Lee et al. 2020 Eöt-Wash) confirming published bounds are $> 100\times$ tighter across the unscreened range, plus live 1D nonlinear multi-layer PDE computation of Chen et al. (2016)'s $150\text{ nm}$ Au Casimir-shield screening factor $S_{\rm Chen}(\mu, M_s)$.

### Verbatim Output of `cd /tmp && PYTHONPATH="" python3 -W error::RuntimeWarning /workspace/submission/PC-002830/verify.py` (Exit Code 0, 177.96 s)

```text
========================================================================================
PC-002830 VERIFICATION SUITE (REVISED): 3D FINITE-TRENCH SYMMETRON FORCE & DATA BOUNDS
========================================================================================

[1] Units, Scaling Invariance & Linear Stability Eigenvalues
  Unit check: 2.32e-7 kg/m^3 = 9.9995e+08 eV^4 (matches 2405.14638 1.00e9 eV^4)
  1e-6 Torr air (295.25 K): rho_vac = 6.7814e+06 eV^4; 1e-9 Torr = 6.7814e+03 eV^4
  Chamber threshold (40x45 cm): mu_ch = 2.6172e-06 eV
  Open-top pocket thresholds: Bench >= 7.59 meV; Bimonte >= 10.80 meV

[2] Ideal 1D Parallel-Plate Validation (Jacobi Elliptic vs Live 1D FD Newton)
  muL=2.50: phi0_ex=0.000000 phi0_fd=0.000000 | P_ex=-2.500000e-01 P_fd=-2.500000e-01 rel=0.00e+00
  muL=3.10: phi0_ex=0.000000 phi0_fd=0.000000 | P_ex=-2.500000e-01 P_fd=-2.500000e-01 rel=0.00e+00
  muL=3.20: phi0_ex=0.219439 phi0_fd=0.219454 | P_ex=-2.265030e-01 P_fd=-2.264998e-01 rel=1.38e-05
  muL=4.00: phi0_ex=0.705933 phi0_fd=0.705935 | P_ex=-6.291550e-02 P_fd=-6.291463e-02 rel=1.38e-05
  muL=6.00: phi0_ex=0.940369 phi0_fd=0.940369 | P_ex=-3.346955e-03 P_fd=-3.347000e-03 rel=1.34e-05

[3] 2D Axisymmetric Sphere-Plate Validation & Cylindrical Trench Exact-LU Bracket
  Bispherical touching (D/R=1e-4): 17.2010 vs Lebedev-Skal'skaya 17.1999
  Bispherical D/R=0.10: 18.31306 | D/R=0.4333: 22.11999 => dG_inf/R^2 = -3.80692
  2D Axi Rh=0.05: F=0.023222 vs Bispherical 0.022891 (rel=1.45%)
  2D Axi Rh=20.0: F=53.7090 vs PFA 52.8364 (rel=1.65%)
  Inf-plate zero-crossing bracket: Rh=1.0 dF=-0.1204 (<0), Rh=1.3 dF=+0.0733 (>0)
  2D Cyl Exact-LU Bracket: Inscribed(100um)=+5.471e-05 < EqualArea(112.8um)=+1.890e-04 (40R:+1.885e-04, shift=-0.24%) < Circumscr(141.4um)=+1.407e-03

[4 & 5] Live 3D SPD Galerkin-MG Laplace Convergence & Nonlinear Solves (Spawn Pool)
  Direct-LU vs GalerkinMG3D (25x25x33): max|dpsi|=1.07e-12, dG rel_diff=4.22e-10
  Completed 27 live 3D PDE jobs (spawn pool) in 127.75s!
  Pillar A Isolated 200x200x50um Trench 3D Convergence (GalerkinMG3D, rel_res < 1e-11):
    H=  10R m=1: Neum dG=+2.150592e-04 (std=1.4e-06, res=4.0e-13) | Dir_z dG=+2.153490e-04 (diff=0.135%) | psi_tr=1.065e-04
    H=  16R m=1: Neum dG=+2.145100e-04 (std=1.4e-06, res=4.9e-13) | Dir_z dG=+2.145870e-04 (diff=0.036%) | psi_tr=1.064e-04
    H=  24R m=1: Neum dG=+2.143276e-04 (std=1.4e-06, res=5.5e-13) | Dir_z dG=+2.143516e-04 (diff=0.011%) | psi_tr=1.063e-04
    H=  10R m=2 (113x113x145): Gf=18.369638, Gt=18.369412, dG=+2.263517e-04, psi_tr=1.100e-04, res=7.0e-13
    Box shift 10R->24R = 0.340% (<0.5%); Neum vs Dir_z at 24R = 0.0112% (<0.05%)
  Old BiCGSTAB(maxiter=35) Artifact Diagnosis:
    H=10R m=1: dG=+2.036e-04 (UNCONVERGED rel_res=2.02e-04, max_res=1.61e-03)
    H=16R m=1: dG=+1.074e-03 (UNCONVERGED rel_res=2.60e-03, max_res=1.78e-02) -> 5x spurious jump!
  Production JSON Verified (up to m=4, 14.6M grid pts): m=1:2.1506e-04 -> m=2:2.2635e-04 -> m=3:2.2969e-04 -> m=4:2.3116e-04
  Pillar B Alias-Free Laplace (z=7.5um, X_cut=2P): H=10R dG=+1.86002e-03 | H=16R dG=+1.86043e-03 (shift=0.022%, res=3.2e-13, psi_tr=1.24e-06)
  3D vs 2D flat-plate (D/R=0.1, Rh=1.0): F_3D=4.13472 vs F_2D=4.12986 (rel=0.12%, max_res=2.8e-10)
  Pillar A Nonlinear (max_res=5.4e-09): Rh=3.2 dF=+0.0132; Rh=7.6 dF=+10.7736 -> Robin(100GeV) +16.7027 (+55.0%); Rh=10.0 dF=+31.8721
  Pillar B Double Sign-Inversion (z=5.1um, max_res=8.0e-09): Rh=3.5 dF=+0.0963 (>0), Rh=11.0 dF=-11.2864 (<0), Rh=20.0 dF=+8.6177 (>0)

[6] Finite-Density Screening Transition (2D Variable-rho vs Analytic Yukawa)
  2D Var-rho (mu=15meV, z=7.5um) Ms=  10.0 GeV: F_hat=5.7046e+01, Yukawa=2.2351e+06 (ratio=0.000), w_sph=1.000
  2D Var-rho (mu=15meV, z=7.5um) Ms= 300.0 GeV: F_hat=3.5069e+00, Yukawa=2.7594e+00 (ratio=1.271), w_sph=0.604
  2D Var-rho (mu=15meV, z=7.5um) Ms=3000.0 GeV: F_hat=2.7020e-04, Yukawa=2.7594e-04 (ratio=0.979), w_sph=0.004

[7] Bimonte et al. (2021) Fig. 16 Integrity & Pressure-Marginalized Bounds (P in [0, 1e-6 Torr])
  Pressure-spike removal check (mu=0.30eV, Ms=1e-5GeV): MI(1e-6)=146.0 -> MI(1e-7)=6.26 -> MI(0)=4.63 => inf_P=4.63
  mu[eV]  Ms[GeV] |   lam_EFT |  MI(inf_P)  Pl(inf_P) | PFA/Yuk(0.3)
    0.10    5e-05 |  2.00e-12 |  2.263e+02  3.876e+02 |   (screened)
    0.10    0.001 |  5.00e-15 |  2.486e+02  5.780e+02 |   (screened)
    0.10        1 |  5.00e-21 |  2.424e+02  5.736e+02 |   (screened)
    0.10        3 |  5.56e-22 |  2.275e+02  5.591e+02 |   (screened)
    0.10       10 |  5.00e-23 |  1.821e+02  5.013e+02 |   (screened)
    0.10     31.6 |  5.00e-24 |  3.276e+01  1.329e+02 |   (screened)
    0.10      100 |  5.00e-25 |  1.893e-01  9.459e-01 |       0.9997
    0.10    1e+03 |  5.00e-27 |  1.768e-05  9.195e-05 |       0.9990
    0.20  1.5e-05 |  8.89e-11 |  5.264e+01  5.685e+02 |   (screened)
    0.20    0.001 |  2.00e-14 |  5.264e+01  1.189e+03 |   (screened)
    0.30    1e-05 |  4.50e-10 |  4.628e+00  9.180e+02 |   (screened)
    0.30    0.001 |  4.50e-14 |  4.628e+00  3.549e+03 |   (screened)
    0.30       10 |  4.50e-22 |  1.315e+00  2.286e+03 |   (screened)
    0.30      100 |  4.50e-24 |  1.151e-04  2.945e-01 |       0.9964
    0.50    0.001 |  1.25e-13 |  1.464e-02  1.102e+04 |   (screened)
    1.00    0.001 |  5.00e-13 |  0.000e+00  1.896e+04 |   (screened)
    1.00        1 |  5.00e-19 |  0.000e+00  1.558e+04 |   (screened)
    1.00        3 |  5.56e-20 |  0.000e+00  1.103e+04 |   (screened)
    1.00       10 |  5.00e-21 |  0.000e+00  2.098e+02 |   (screened)
    1.00      100 |  5.00e-23 |  0.000e+00  1.798e-02 |       0.9988
    1.00    1e+03 |  5.00e-25 |  0.000e+00  1.797e-06 |       0.9984
    1.50    0.001 |  1.12e-12 |  0.000e+00  2.640e+04 |   (screened)
    3.00    0.001 |  4.50e-12 |  0.000e+00  1.279e+04 |   (screened)
    3.00       10 |  4.50e-20 |  0.000e+00  1.424e+00 |   (screened)
  Live 3D Bimonte overhang-inversion bound at mu=14.50 meV: lam_MI_max = 0.474 (log10=-0.32)

[8] Short-Range Yukawa Comparison (1410.7267 Fig. 4 & 2002.11761) & Chen 2016 Screening
  Unscreened Yukawa Tail Comparison (Bimonte 2021 vs Published 1410.7267 / 2002.11761):
  mu[eV] lam_Y[um] | alpha_Bim_Pl   alpha_Pub Pub/Bim_Pl | Source
  0.0145    9.6228 |    2.986e+06   4.410e+03     677.2x | EotWash2020(2002.11761)
  0.0500    2.7906 |    9.436e+07   4.526e+05     208.5x | Chen2016(1410.7267)
  0.1000    1.3953 |    1.291e+09   2.364e+06     546.2x | Chen2016(1410.7267)
  0.3000    0.4651 |    3.633e+10   6.081e+07     597.5x | Chen2016(1410.7267)
  1.0000    0.1395 |    6.590e+12   1.349e+10     488.4x | Chen2016(1410.7267)
  3.0000    0.0465 |    7.819e+15   5.755e+13     135.9x | Chen2016(1410.7267)
  Chen et al. (2016) 150 nm Au-Shield Screening S_Chen vs Bimonte (2021) [inf_P]:
  mu[eV]  Ms[GeV] |    S_Chen lam_Ch_Yuk  lam_Ch_NL |     Bim_MI     Bim_Pl
    0.10        1 |  7.12e-16  5.018e+10  3.571e-05 |  2.424e+02  5.736e+02
    0.10        3 |  2.99e-09  6.195e+08  1.849e+00 |  2.275e+02  5.591e+02
    0.10       10 |  3.09e-05  5.018e+06  1.549e+02 |  1.821e+02  5.013e+02
    0.10     31.6 |  5.66e-02  5.018e+04  2.841e+03 |  3.276e+01  1.329e+02
    0.10      100 |  9.98e-01  5.018e+02  5.009e+02 |  1.893e-01  9.459e-01
    0.10    1e+03 |  1.01e+00  5.018e-02  5.058e-02 |  1.768e-05  9.195e-05
    1.00        1 |  3.55e-10  8.790e+08  3.117e-01 |  0.000e+00  1.558e+04
    1.00        3 |  1.98e-03  1.085e+07  2.144e+04 |  0.000e+00  1.103e+04
    1.00       10 |  2.12e+00  8.790e+04  1.865e+05 |  0.000e+00  2.098e+02
    1.00      100 |  1.05e+00  8.790e+00  9.217e+00 |  0.000e+00  1.798e-02
    1.00    1e+03 |  1.04e+00  8.790e-04  9.145e-04 |  0.000e+00  1.797e-06

========================================================================================
ALL PC-002830 VERIFICATION CHECKS PASSED! Total runtime: 177.96s
========================================================================================
```

## Sources

1. B. Elder, V. Vardanyan, Y. Akrami, P. Brax, A.-C. Davis, and R. S. Decca, *The Classical Symmetron Force in Casimir Experiments*, Phys. Rev. D **101**, 064065 (2020), https://arxiv.org/abs/1912.10015, https://doi.org/10.1103/PhysRevD.101.064065.
2. G. Bimonte, B. Spreng, P. A. Maia Neto, G.-L. Ingold, G. L. Klimchitskaya, V. M. Mostepanenko, and R. S. Decca, *Measurement of the Casimir Force between 0.2 and 8 $\mu$m: Experimental Procedures and Comparison with Theory*, Universe **7**, 93 (2021), https://arxiv.org/abs/2104.03857, https://doi.org/10.3390/universe7040093.
3. Y.-J. Chen, W. K. Tham, D. E. Krause, D. López, E. Fischbach, and R. S. Decca, *Stronger Limits on Hypothetical Yukawa Interactions in the 30–8000 nm Range*, Phys. Rev. Lett. **116**, 221102 (2016), https://arxiv.org/abs/1410.7267, https://doi.org/10.1103/PhysRevLett.116.221102.
4. J. G. Lee, E. G. Adelberger, T. S. Cook, S. M. Fleischer, and B. R. Heckel, *New Test of the Gravitational $1/r^2$ Law at Separations down to 52 $\mu$m*, Phys. Rev. Lett. **124**, 101101 (2020), https://arxiv.org/abs/2002.11761, https://doi.org/10.1103/PhysRevLett.124.101101.
5. C. Burrage and J. Sakstein, *Tests of Chameleon Gravity*, Living Rev. Relativ. **21**, 1 (2018), https://arxiv.org/abs/1709.09071, https://doi.org/10.1007/s41114-018-0011-x.
6. H. Fischer, C. Käding, and M. Pitschmann, *Screened Scalar Fields in the Laboratory and the Solar System*, Universe **10**, 297 (2024), https://arxiv.org/abs/2405.14638, https://doi.org/10.3390/universe10070297.
7. G. L. Klimchitskaya and V. M. Mostepanenko, *Dark Matter Axions, Non-Newtonian Gravity and Constraints on Them from Recent Measurement of the Casimir Force in the Micrometer Separation Range*, Universe **7**, 343 (2021), https://arxiv.org/abs/2109.06534, https://doi.org/10.3390/universe7090343.
8. G. L. Klimchitskaya, *Constraints on Theoretical Predictions Beyond the Standard Model from the Casimir Effect and Some Other Tabletop Physics*, Universe **7**, 47 (2021), https://arxiv.org/abs/2103.06576, https://doi.org/10.3390/universe7030047.
9. G. L. Klimchitskaya and V. M. Mostepanenko, *The Nature of Dark Energy and Constraints on Its Hypothetical Constituents from Force Measurements*, Universe **10**, 119 (2024), https://arxiv.org/abs/2403.05988, https://doi.org/10.3390/universe10030119.
10. P. Brax, A.-C. Davis, and B. Elder, *Casimir tests of scalar-tensor theories*, Phys. Rev. D **107**, 044008 (2023), https://arxiv.org/abs/2211.07840, https://doi.org/10.1103/PhysRevD.107.044008.
11. W. Zhao, W.-H. Tan, Q. Wu, et al., *Constraining the Symmetron Model with the HUST-2020 Torsion Pendulum Experiment*, Phys. Rev. Lett. **129**, 141101 (2022), https://doi.org/10.1103/PhysRevLett.129.141101.

## Comparison with known results

**Earlier submissions and published record**: No prior published study has solved the 3D finite-trench symmetron PDE or derived symmetron exclusions from actual Casimir measurements (confirmed in Klimchitskaya & Mostepanenko `2403.05988`). For non-Newtonian Yukawa forces, Klimchitskaya & Mostepanenko (`2109.06534`) extracted Yukawa bounds directly from Bimonte et al. (2021) ($\alpha \lesssim 6.6\times 10^8$ at $1.4\,\mu\text{m}$ and $6.6\times 10^{12}$ at $140\text{ nm}$), noting they are $300\text{--}1500\times$ weaker than the Casimir-less experiment of Chen et al. (2016) (`1410.7267`, Fig. 4). Crucially, Fischer et al. (`2405.14638`, Fig. 2(b)) compiles non-Casimir laboratory symmetron bounds (`qBOUNCE`, `Neutron interferometry`, `Hydrogen`, `Muonium`) and prospective CANNEX forecasts, but **omits** converted short-range Yukawa constraints (`1410.7267`, `2002.11761`), which dominate the entire **unscreened** symmetron regime ($M_s \gtrsim M_{s,\rm crit}^{\rm Au}$).

**Table 4: Comprehensive Side-by-Side Comparison of Bimonte et al. (2021) (Pressure-Marginalized 95% CL) Against Published Short-Range Yukawa (`1410.7267`, `2002.11761`), Nonlinearly Screened Chen et al. (2016), and Non-Casimir Laboratory Bounds (`2405.14638`)**

| Benchmark / $(\mu, M_s)$ Point | Published Yukawa (`1410.7267` / `2002.11761`) $\lambda_{\max}^{\rm Yuk}$ | Chen 2016 Nonlinear 150 nm Au Shield ($S_{\rm Chen}$, $\lambda_{\max}^{\rm Ch,NL}$) | Non-Casimir Lab Best (`2405.14638`: qBOUNCE / n / H / Mu) | Bimonte 2021 (This Work, $\inf_P$): MI / Plasma | Status / Verdict |
|---|---|---|---|---|---|
| Benchmark $200\times 200\times 50\,\mu\text{m}$ trench, $\mu = 10^{-5}\text{ eV}$ ($\delta F = 0.2\text{ fN}$) | Elder et al. (`1912.10015`, inf. plate): $\log_{10}\lambda = -10.34$ | --- | --- | Isolated 3D: $-14.56$; periodic row: $-12.68$ | **$-4.21 \pm 0.01$ dec** (isolated, $14.6\text{M}$-node converged) / **$-2.34 \pm 0.04$ dec** (periodic) |
| Benchmark trench, $\mu = 10^{-2}\text{ eV}$ ($\delta F = 0.2\text{ fN}$) | Elder et al. (`1912.10015`): $\log_{10}\lambda = +1.08$ | --- | --- | Isolated 3D: $+0.64$; periodic: $+0.51$ | **$-0.44$ / $-0.57$ dec** just above $\mu_{\rm pocket} = 9.36\text{ meV}$; $0.00$ dec for $\mu \ge 25\text{ meV}$ |
| $\mu = 14.5\text{ meV}$ ($\lambda_Y = 9.62\,\mu\text{m}$), unscreened ($M_s \ge 630\text{ GeV}$) | Eöt-Wash 2020 (`2002.11761`): $|\alpha| \le 4.41\times 10^3$ | Unscreened ($S \approx 1$) | HUST-2020 (`PRL 129, 141101`) / Upadhye (2012) | $|\alpha_{\rm Bim}| \le 2.99\times 10^6$ ($677\times$ weaker); screened plateau MI $\lambda \le 0.54$ | **No new unscreened exclusion**; first real Casimir bound via 3D overhang inversion ($|F_{\rm tr}| > |F_{\rm rd}|$) |
| **$\mu = 0.10\text{ eV}$, $M_s = 5\times 10^{-5}\text{ GeV}$** (low-$M_s$ vacuum window) | ($|\alpha| \le 2.36\times 10^6$ inapplicable: $P_{\rm Ch} \sim 10^{-5}\text{ Torr}$ restores $\phi=0$) | $S_{\rm Chen} = 0$ (gas-restored + Au-shielded) | qBOUNCE cutoff $3.16\times 10^{-4}\text{ GeV}$ (none); Neutron cutoff $\approx 2.5\times 10^{-4}\text{ GeV}$ | **MI $\lambda \le 226$**, Pl $\lambda \le 388$ (full $\lambda_{\rm EFT} < \lambda \le 1$) | **NEW MI exclusion** across $M_s \in [3\times 10^{-5}, 3.1\times 10^{-4}]\text{ GeV}$ |
| **$\mu = 0.10\text{ eV}$, $M_s = 3.0\text{ GeV}$** (deeply screened plateau) | Naive Yukawa $6.20\times 10^8$ (**invalid**: $\delta_{\rm Au} = 65\text{ nm} < 150\text{ nm}$) | $S_{\rm Chen} = 3.0\times 10^{-9}$, $\lambda_{\max}^{\rm Ch,NL} = 1.85$ | qBOUNCE $\lambda \le 0.68$; Neutron $10^{-7}$ | **MI $\lambda \le 228$**, Pl $\lambda \le 559$ | **NEW MI exclusion**: **$+2.5$ dec** over qBOUNCE ($+0.17$ dec inside $\lambda \le 1$) & **$+2.1$ dec** over Chen NL |
| **$\mu = 0.10\text{ eV}$, $M_s = 10\text{ GeV}$** (screened plateau, near crossover $10.4\text{ GeV}$) | Naive Yukawa $5.02\times 10^6$ (**invalid**: screened) | $S_{\rm Chen} = 3.1\times 10^{-5}$, $\lambda_{\max}^{\rm Ch,NL} = 155$ | qBOUNCE $\lambda \le 0.045$ ($\log_{10} = -1.35$) | **MI $\lambda \le 182$**, Pl $\lambda \le 501$ | **NEW MI exclusion**: **$+3.6$ dec** classically (**$+1.35$ dec** in $\lambda \le 1$) over qBOUNCE; Chen overtakes above $10.4\text{ GeV}$ (MI) / $13.8\text{ GeV}$ (Pl) |
| $\mu = 0.10\text{ eV}$, $M_s = 31.6\text{ GeV}$ (transition) | $5.02\times 10^4$ | $S_{\rm Chen} = 0.057$, $\lambda_{\max}^{\rm Ch,NL} = 2.84\times 10^3$ | qBOUNCE $7.6\times 10^{-4}$ | MI $32.8$, Pl $133$ | **Superseded by Chen 2016** ($21\times\text{--}87\times$ tighter even with Au shield) |
| $\mu = 0.10\text{ eV}$, $M_s = 100\text{ GeV}$ (unscreened, $> M_{s,\rm crit}^{\rm Au} = 91.2\text{ GeV}$) | **Chen 2016: $\lambda \le 502$** | $S_{\rm Chen} = 0.998$, $\lambda_{\max}^{\rm Ch,NL} = 501$ | qBOUNCE $1.1\times 10^{-5}$ | MI $0.189$, Pl $0.946$ | **ZERO new exclusion**: Chen 2016 is **$530\times$ (Pl) / $2{,}650\times$ (MI) tighter** |
| **$\mu = 1.00\text{ eV}$, $M_s = 1.0\text{ GeV}$** (Au-shielded plateau) | Naive Yukawa $8.79\times 10^8$ (**invalid**: $\delta_{\rm Au} = 21.6\text{ nm} \ll 150\text{ nm}$) | $S_{\rm Chen} = 3.55\times 10^{-10}$, $\lambda_{\max}^{\rm Ch,NL} = 0.312$ | qBOUNCE $\lambda \le 0.81$ ($\log_{10} = -0.09$); n/H/Mu $< 10^{-5}$ | MI $0$, **Pl $\lambda \le 1.56\times 10^4$** | **NEW plasma-model exclusion** ($+4.3$ dec classically, **$+0.09$ dec** inside $\lambda \le 1$); survives to $M_{s,\times}^{\rm pl} = 2.75\text{ GeV}$ ($\lambda \le 1$ gap up to $1.8\text{ GeV}$) |
| $\mu = 1.00\text{ eV}$, $M_s = 3.0\text{ GeV}$ (past crossover $2.75\text{ GeV}$) | $1.09\times 10^7$ | $S_{\rm Chen} = 1.98\times 10^{-3}$, $\lambda_{\max}^{\rm Ch,NL} = 2.14\times 10^4$ | qBOUNCE $1.2\times 10^{-2}$ | Pl $1.10\times 10^4$ | **Superseded by Chen 2016** ($\sim 2\times$ tighter) |
| $\mu = 1.00\text{ eV}$, $M_s = 10\text{ GeV}$ (unscreened, $> M_{s,\rm crit}^{\rm Au} = 9.12\text{ GeV}$) | **Chen 2016: $\lambda \le 8.79\times 10^4$** | $S_{\rm Chen} = 2.12$, $\lambda_{\max}^{\rm Ch,NL} = 1.87\times 10^5$ | qBOUNCE $1.3\times 10^{-4}$ | Pl $210$ | **ZERO new exclusion**: Chen 2016 is **$419\times\text{--}889\times$ tighter** (unscreened improvement claim retracted) |
| $\mu = 3.00\text{ eV}$, $M_s = 1.0\text{ GeV}$ (Au-shielded plateau) | Naive Yukawa $1.85\times 10^6$ (**invalid**: screened) | $S_{\rm Chen} = 1.22\times 10^{-5}$, $\lambda_{\max}^{\rm Ch,NL} = 22.6$ | qBOUNCE $< 10^{-2}$ | **Pl $\lambda \le 4.54\times 10^3$** | **NEW plasma-model exclusion** below $M_{s,\times}^{\rm pl} = 1.39\text{ GeV}$; superseded by Chen 2016 for $M_s \ge 1.4\text{ GeV}$ |

*Summary of Comparison*:
1. **Unscreened regime ($M_s \gtrsim M_{s,\rm crit}^{\rm Au}(\mu)$)**: Published short-range Yukawa limits (`1410.7267` Fig. 4 and `2002.11761`) completely supersede Bimonte et al. (2021) by $40\times\text{--}2800\times$ across $\mu \in [0.014, 4.0]\text{ eV}$; **no new unscreened parameter space is excluded** by Bimonte et al. (2021).
2. **Deeply screened regime ($M_s < M_{s,\times}(\mu)$)**: Because Chen et al. (2016)'s uniform $150\text{ nm}$ Au Casimir shield exponentially attenuates its buried density contrast for $\delta_{\rm Au} = 21.63\text{ nm}\,(M_s/\text{GeV}) \ll 150\text{ nm}$, Bimonte et al.'s unshielded $50\,\mu\text{m}$ physical trenches genuinely exclude new laboratory parameter space beyond all published constraints in: (i) the model-independent low-$M_s$ vacuum window $M_s \in [3\times 10^{-5}, 3.1\times 10^{-4}]\text{ GeV}$ and screened plateau $M_s \in [1, 10.4]\text{ GeV}$ around $\mu \approx 0.10\text{ eV}$ (improving on qBOUNCE by $1.5\text{--}3.6$ decades classically and $0.2\text{--}1.35$ decades inside $\lambda \le 1$); and (ii) the plasma-model screened band $M_s < M_{s,\times}^{\rm pl}(\mu)$ across $\mu \in [0.2, 3.0]\text{ eV}$ (with strictly perturbative $\lambda \le 1$ improvement over qBOUNCE across $M_s \in [0.9, 1.8]\text{ GeV}$ at $\mu = 1.0\text{ eV}$). As an explicit caveat, older direct (unshielded) Casimir measurements (e.g., Decca et al. 2007, Sushkov et al. 2011) have not yet been modeled for screened symmetrons and could probe overlapping regions of this screened plateau if similarly analyzed.
