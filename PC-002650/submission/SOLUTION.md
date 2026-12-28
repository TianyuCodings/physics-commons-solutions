## Result

We construct a four-population asymmetric collisionless Vlasov–Maxwell current-sheet equilibrium family $\mathcal{E}(b, \rho, \theta, \beta_1, \tau_1, \tau_2, \tau_h, L/d_{i1})$ with an explicitly enforced kinetic existence bound, prove five analytical theorems characterizing the competing macroscopic X-line orientation criteria based on the asymmetric reconnection-rate (Cassak & Shay 2007), hybrid-outflow (Swisdak & Drake 2007), and diamagnetic-suppression (Swisdak et al. 2003, 2010) scalings, compute linear oblique two-fluid Hall/kinetic-Alfvén (KAW) + electron-inertia drift-tearing eigenvalues via mapped Chebyshev spectral collocation with free-space Robin outer boundary conditions cross-checked against outer ideal-MHD $\Delta'(\alpha, k)$ matching, quantitatively compare the resulting diagnostic framework against the 3D particle-in-cell (PIC) simulation of Liu et al. (2018), and map the near-bisector ($|\alpha - \theta/2| \le 5^\circ$) parameter regimes.

Let $b \equiv B_2/B_1 \in (0, 1]$, $\rho \equiv n_2/n_1 > 0$, shear angle $\theta \in (0, \pi]$, upstream plasma beta $\beta_1 \equiv 2\mu_0 P_1/B_1^2$ (with $P_2 = P_1 + (B_1^2 - B_2^2)/(2\mu_0)$ fixed by 1D total pressure balance), temperature ratios $\tau_k \equiv T_{ik}/T_{ek}$, and upstream side-1 ion inertial length $d_{i1} \equiv \sqrt{m_i/(\mu_0 n_1 e^2)}$. Angles $\alpha \in (0, \theta)$ are measured from $\mathbf{B}_1$ toward $\mathbf{B}_2$, with bisector deviation $\delta \equiv \alpha - \theta/2$.

1. **Four-Population Asymmetric Vlasov–Maxwell Equilibrium Family and Kinetic Existence Domain ($\theta \in (0, \pi)$)**:
   In the bisector frame $\mathbf{B}_1 = B_1(\sin\frac{\theta}{2}, \cos\frac{\theta}{2}, 0)$, $\mathbf{B}_2 = B_2(-\sin\frac{\theta}{2}, \cos\frac{\theta}{2}, 0)$, the strictly positive canonical distribution $f_s(H_s, p_{xs}, p_{ys}) > 0$ built from two $\mathrm{erf}$-switched background populations and two $\mathrm{erf}$-switched drifting Maxwellian sheet populations yields the non-separable pseudopotential
   $$P_{zz}(A_x, A_y) = \left[P_1 + P_{h1} e^{A_y/A_h}\right] S(A_x) + \left[P_2 + P_{h2} e^{A_y/A_h}\right]\left(1 - S(A_x)\right), \qquad S(A_x) = \frac{1}{2}\left[1 + \mathrm{erf}\!\left(\frac{A_x - A_{x0}}{A_w}\right)\right],$$
   and satisfies quasineutrality $n_i(z) \equiv n_e(z)$ with zero electrostatic potential $\Phi(z) \equiv 0$ **if and only if**
   $$\frac{A_w}{d_{i1}} > \sqrt{2\max(T_{i1}, T_{i2}, T_{ih})} \iff \frac{L}{d_{i1}} > \frac{L_{\min}}{d_{i1}} \equiv \frac{\sqrt{2\max(T_{i1}, T_{i2}, T_{ih})}}{c_w \bar{b}\cos(\theta/2)}, \qquad \bar{b} \equiv \frac{1+b}{2}$$
   (in normalized units $B_1 = n_1 = \mu_0 = m_i = L = 1$, where $d_{i1}$ denotes $d_{i1}/L$). Whenever $L/d_{i1} > L_{\min}/d_{i1}$, direct 64-point 3D Gauss–Hermite quadrature and multi-point phase-space evaluation verify strict finiteness and positivity $f_s > 0$, quasineutrality $|n_i - n_e|/n_0 \le 9.4\times 10^{-16}$, Ampère residuals $\le 1.4\times 10^{-13}$ (asserted $< 10^{-12}$), total pressure balance $\le 8.9\times 10^{-13}$ (asserted $< 10^{-11}$), and finite-difference 1D3V Vlasov PDE residuals $\le 1.2\times 10^{-8}$ (asserted $< 2\times 10^{-8}$; $\le 5.7\times 10^{-11}$ on the three Block 1 benchmark equilibria). For $L/d_{i1} \le L_{\min}/d_{i1}$ (e.g., $L_{\min} = 2.24\,d_{i1}$ at $b=0.4, \rho=10, \theta=90^\circ$ and $L_{\min} = 22.89\,d_{i1}$ at $\theta=150^\circ$ with default $c_w$, or $L_{\min} = 5.52\,d_{i1}$ even at $c_w = 0.50$), no $\Phi \equiv 0$ distribution exists in this family (`verify.py` raises `ValueError` rather than evaluating `NaN`), and any thinner-sheet tearing calculation is strictly a **fluid-pressure-profile scan** (requiring a nonzero ambipolar potential $\Phi(z) \neq 0$ or different velocity-space structure to be realized kinetically). At $\theta = \pi$ ($B_y \equiv 0$), a no-go lemma proves no single-valued smooth $f_s(H_s, p_{ys})$ with $\Phi \equiv 0$ supports $B_1 \neq B_2$.

2. **Analytical Macroscopic Theorems (Theorems 1–5)**:
   Setting $u \equiv \sin\alpha/\sin(\theta - \alpha) \in (0, \infty)$, the bare asymmetric reconnection electric field $E_M(\alpha)$, hybrid Alfvén outflow speed $v_{A,\rm out}(\alpha)$, and inverse diamagnetic suppression factor $D_*(\alpha) \propto \Lambda_*(\alpha)^{-2}$ (with $\Lambda_*(\alpha) \equiv v_*(\alpha)/v_{A,\rm out}(\alpha) = \kappa_* b\sin\theta/\sqrt{D_*(\alpha)}$ and $\kappa_* \equiv \frac{c_*}{4}(d_{i1}/L)\Delta\beta$) each satisfy a closed-form quartic $P(u) = 0$ with a **unique positive real root** for all $(b, \rho, \theta) \in (0, \infty)^2 \times (0, \pi)$ (Theorem 1). For $\theta \in (0, \pi)$:
   - **Necessary and Sufficient Bisector Conditions (Theorem 2)**:
     $$\alpha_{\rm rate} = \frac{\theta}{2} \iff \alpha_* = \frac{\theta}{2} \iff \rho = b^2 \;(v_{A1} = v_{A2}), \qquad \alpha_{\rm out} = \frac{\theta}{2} \iff \rho = 1 \;(n_1 = n_2,\ \text{independent of } b).$$
     In the wedge $b^2 < \rho < 1$, $\alpha_{\rm rate} < \theta/2$ and $\alpha_{\rm out} > \theta/2$ tilt in opposite directions.
   - **Sharp Global Deviation Bounds (Theorem 3)**: For all $(b, \rho) \in (0, \infty)^2$ and $\theta \in (0, \pi]$,
     $$\left|\alpha_{\rm rate} - \frac{\theta}{2}\right| < \frac{1}{2}\arcsin\!\left(\frac{1}{2}\sin\theta\right) \le 15^\circ, \qquad \left|\alpha_* - \frac{\theta}{2}\right| < \frac{1}{2}\arcsin\!\left(\frac{1}{2}\sin\theta\right) \le 15^\circ,$$
     $$\left|\alpha_{\rm out} - \frac{\theta}{2}\right| \le \frac{1}{2}\arcsin\!\left(\frac{|\sqrt{\rho} - 1|}{\sqrt{\rho} + 1}\sin\theta\right) < \frac{\min(\theta, \pi - \theta)}{2}.$$
     Thus $\alpha_{\rm rate}$ and $\alpha_*$ are capped at $15^\circ$ even at infinite asymmetry, whereas $\alpha_{\rm out}$ can exceed $15^\circ$ and approach $\min(\theta, \pi-\theta)/2$ at extreme $\rho$.
   - **Odd-Parity Perturbative Expansions (Theorem 4)**: Side-swap symmetry $(b, \rho, \delta) \mapsto (b^{-1}, \rho^{-1}, -\delta)$ forces all even-order terms in $(\epsilon_b, \epsilon_\rho) = (\ln b, \ln\rho)$ to vanish identically:
     $$\delta_{\rm rate} = \frac{\sin\theta}{4(5+\cos\theta)}\ln\!\left(\frac{b^2}{\rho}\right) + O(\epsilon^3), \qquad \delta_{\rm out} = -\frac{\sin\theta}{8}\ln\rho + O(\epsilon^3), \qquad \delta_* = -\frac{\sin\theta}{4(3-\cos\theta)}\ln\!\left(\frac{b^2}{\rho}\right) + O(\epsilon^3),$$
     with closed-form $O(\epsilon^3)$ corrections verified to $O(\epsilon^5)$ residual.
   - **Bisector-Crossing Law and Oblique Survival Window (Theorem 5)**: Within the heuristic diamagnetically modified rate model $E_M^{\rm eff}(\alpha) = E_M(\alpha)\max(0, 1 - \Lambda_*(\alpha)^2)$, the maximizer $\alpha_{\rm rate}^{\rm eff}(\kappa_*)$ sweeps monotonically from $\alpha_{\rm rate}$ to $\alpha_*$, crossing $\theta/2$ for every $(b, \rho, \theta)$ at $\Lambda_*(\theta/2) = 1/\sqrt{3} \approx 0.577350$. For $1 \le \Lambda_*(\theta/2) < \sqrt{D_*(\alpha_*)/D_*(\theta/2)}$, the bisector is quenched while an oblique window centered on $\alpha_*$ survives (e.g., at $b=0.4, \rho=10, \theta=90^\circ$ and $\Lambda_*(\theta/2)=1$, the active window is $[45.00^\circ, 66.85^\circ]$ peaking at $54.54^\circ$, with cutoff ratios $\kappa_{*,c}(\alpha_*)/\kappa_{*,c}(\theta/2) = 1.0684$ and $\kappa_{*,c}(\alpha_*)/\kappa_{*,c}(\alpha_{\rm rate}) = 1.2344$). Because the effective diamagnetic factor $c_*$ is an uncalibrated order-unity free constant, $\alpha_{\rm rate}^{\rm eff}(\kappa_*)$ bounds the nonlinear angle within $[\alpha_{\rm rate}, \alpha_*]$ rather than fixing it uniquely a priori.

3. **Near-Bisector ($|\alpha - \theta/2| \le 5^\circ$) Parameter Envelopes**:
   - **Universal Shear Envelope**: For all $(b, \rho) \in (0, \infty)^2$, $\alpha_{\rm rate}$, $\alpha_*$, and all $\alpha_{\rm rate}^{\rm eff}(\kappa_*)$ stay within $\pm 5^\circ$ of $\theta/2$ whenever $\theta \le 20.32^\circ$ or $\theta \ge 159.68^\circ$ ($\sin\theta \le 2\sin 10^\circ$).
   - **Worst-Case Shear ($\theta = 90^\circ$)**: Pure magnetic asymmetry ($\rho = 1$) requires $b \ge 0.4065$ ($\alpha_{\rm rate}$) and $b \ge 0.5774$ ($\alpha_*$), while $\alpha_{\rm out} \equiv 45^\circ$. Pure density asymmetry ($b = 1$) requires $\rho \le 9.746$ ($\alpha_{\rm rate}$), $\rho \le 3.432$ ($\alpha_*$), and $\rho \le 2.028$ ($\alpha_{\rm out}$). Along $\rho = 1/b^2$, $|\delta| \le 5^\circ$ requires $b \ge 0.6254$ ($\alpha_{\rm rate}$) and $b \ge 0.6827$ ($\alpha_{\rm out}$).
   - **Linear Drift-Tearing on Pressure-Bumped Equilibria**: Because the zero-drift pressure peak $\alpha_P$ shifts by $+9.24^\circ$ already at $b = 0.9, \theta = 90^\circ$, keeping $\alpha_P$ within $\pm 5^\circ$ of $\theta/2$ requires weak magnetic asymmetry ($b \gtrsim 0.96$).

4. **Linear Oblique Two-Fluid Hall/KAW Drift-Tearing on $\mathcal{E}$ Under Free-Space Robin BCs (Vlasov-Verified Kinetic Benchmarks vs. Thin-Sheet Fluid-Profile Scans)**:
   Solving the global 3-field two-fluid Hall/KAW + electron-inertia + constant-$\omega_*(z_s)$ eigenvalue problem on $\mathcal{E}$ with **free-space exponential-decay Robin outer boundary conditions** ($\psi'(\pm Z_{\max}) \pm k\psi(\pm Z_{\max}) = 0$, $\Phi'(\pm Z_{\max}) \pm k\Phi(\pm Z_{\max}) = 0$, eliminating conducting-wall distortion at low $k$ and verified to $\le 5.5\times 10^{-5}$ against large-domain Dirichlet runs at $Z_{\max} = 120\text{--}200$), adaptive local inner-layer scaling from $d_e(z_s) = d_{e1}/\sqrt{n_0(z_s)}$, $k^2$-factored eigenvalue scaling, Boyd $N$-drift filtering, two-grid convergence assertions on every bare and drifted peak, and explicit comparison between the Vlasov fluid drift (`vlasov_fluid`, $\Delta\omega_* \propto P_0'/B_M$) and compressible $\nabla\beta$ drift (`grad_beta`, $\Delta\omega_* \propto (1+\beta)P_0'/B_M$) reveals a sharp **large-$\Delta'$ ($k \to 0$) mass-ratio and drift-closure threshold**:
   - In unbounded free space, as $k \to 0$, $\Delta'(\alpha, k) \sim C(\alpha)/k \to +\infty$ and $\gamma_0(\alpha, k) \sim k\,v_{\rm tear}(\alpha)$ with $v_{\rm tear}(\alpha) \propto (m_e/m_i)^{1/6}(d_{i1}/L)$, matching the $(d_{i1}/L)$ scaling of $\frac{1}{2}|\Delta v_*(\alpha)|$. Consequently:
     - Whenever $v_{\rm tear}(\alpha) > \frac{1}{2}|\Delta v_*(\alpha)|$ on the low-density side 1 ($z_s > 0$), a long-wavelength ($k \sim 2\times 10^{-3}\text{--}3\times 10^{-2}$) oblique tearing band breaks through below $\theta/2$ **even in thick Vlasov-valid sheets**. This occurs under `vlasov_fluid` at reduced mass ratios ($m_i/m_e = 25, 100$) on high-$\rho$ magnetopause sheets (`Mod-shear MP 90d`, `Subsolar MP 150d`, `Flank MP 60d`, and `Liu 2018 E`).
     - Raising $m_i/m_e$ to the realistic proton–electron value $1836$ reduces $v_{\rm tear}$ by $(1836/100)^{1/6} \approx 1.62\times$ (verified numerically at $1.665\times$ on `Mod-shear MP 90d`), pushing $v_{\rm tear} < \frac{1}{2}|\Delta v_*^{\rm vf}|$ and quenching the side-1 breakthrough so **both** `vlasov_fluid` and `grad_beta` agree identically at the zero-drift surface $\alpha_P$.
     - Under the compressible `grad_beta` closure, the $(1+\beta)$ factor already pushes $\frac{1}{2}|\Delta v_*^{\rm gb}| > v_{\rm tear}$ at all tested mass ratios ($m_i/m_e = 25, 100, 1836$), pinning every benchmark on $\mathcal{E}$ strictly to $\alpha_P$ (via the ultra-long-wavelength free-space band $k < k_c(\alpha_P) = 0.0317$ on `Subsolar MP 150d`, where $\gamma_D(\alpha_P)$ drops to $1.89\times 10^{-8}$ at $m_i/m_e=100$ and $4.50\times 10^{-9}$ at $m_i/m_e=1836$).
   - **Table 1 — Vlasov-Verified Kinetic Benchmarks** (Block 7A, $\beta_1 = 0.5$, $m_i/m_e = 100$; **every** row satisfies $L/d_{i1} > L_{\min}/d_{i1}$ and passes 64-point 3D Gauss–Hermite verification with $|n_i-n_e|/n_0 \le 9.4\times 10^{-16}$ and $f_i, f_e > 0$; all angles in degrees):

| Benchmark ($b, \rho, \theta$) | $L/d_{i1}$ ($L_{\min}$) | $\theta/2$ | $\alpha_{\rm rate}$ | $\alpha_{\rm out}$ | $\alpha_*$ | $\alpha_{\rm tear}^{(0)}$ ($\gamma_0, k_0$) | $\alpha_{\rm tear}^{\rm vf}$ ($\gamma_D^{\rm vf}, k$) | $\alpha_{\rm tear}^{\rm gb}$ ($\gamma_D^{\rm gb}$) | $\alpha_P$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Symmetric ($1.0, 1.0, 90^\circ$) | $2.0$ ($1.57$) | $45.0$ | $45.0$ | $45.0$ | $45.0$ | $45.0$ ($3.36\times 10^{-4}, 0.08$) | $45.0$ ($3.36\times 10^{-4}, 0.076$) | $45.0$ ($3.36\times 10^{-4}$) | $45.0$ |
| Mild asymm ($0.8, 2.0, 90^\circ$) | $2.5$ ($1.75$) | $45.0$ | $41.8$ | $40.3$ | $50.0$ | $26.4$ ($3.46\times 10^{-4}, 0.24$) | $57.8$ ($9.66\times 10^{-5}, 0.044$) | $57.8$ ($9.66\times 10^{-5}$) | $57.8$ |
| Equal-$n$ ($0.5, 1.0, 90^\circ$) | $4.5$ ($3.31$) | $45.0$ | $41.1$ | $45.0$ | $51.1$ | $31.7$ ($7.52\times 10^{-4}, 0.69$) | $63.5$ ($3.33\times 10^{-5}, 0.020$) | $63.5$ ($3.33\times 10^{-5}$) | $63.5$ |
| Equal-$v_A$ ($0.5, 0.25, 90^\circ$) | $9.0$ ($6.63$) | $45.0$ | $45.0$ | $54.5$ | $45.0$ | $32.7$ ($3.09\times 10^{-4}, 0.69$) | $63.5$ ($6.10\times 10^{-5}, 0.020$) | $63.5$ ($6.10\times 10^{-5}$) | $63.5$ |
| Mod-shear MP ($0.4, 10, 90^\circ$) | $3.0$ ($2.24$) | $45.0$ | $36.3$ | $36.2$ | $56.2$ | $29.1$ ($1.09\times 10^{-3}, 0.69$) | $22.9$ ($3.27\times 10^{-5}, 0.0071$) | $65.6$ ($1.61\times 10^{-6}$) | $65.6$ |
| Subsolar MP ($0.4, 10, 150^\circ$) | $30.0$ ($22.89$) | $75.0$ | $70.2$ | $71.4$ | $79.9$ | $58.1$ ($1.69\times 10^{-4}, 2.85$) | $51.6$ ($1.50\times 10^{-6}, 0.0023$) | $95.9$ ($1.89\times 10^{-8}$) | $95.9$ |
| Flank MP ($0.5, 5.0, 60^\circ$) | $2.0$ ($1.54$) | $30.0$ | $24.3$ | $22.3$ | $39.2$ | $18.9$ ($1.45\times 10^{-3}, 0.60$) | $14.2$ ($1.97\times 10^{-4}, 0.026$) | $43.8$ ($1.03\times 10^{-5}$) | $43.8$ |
| Opposite dens ($0.5, 0.2, 90^\circ$) | $10.0$ ($7.41$) | $45.0$ | $45.6$ | $56.0$ | $44.1$ | $32.7$ ($2.63\times 10^{-4}, 0.69$) | $63.5$ ($6.78\times 10^{-5}, 0.020$) | $63.5$ ($6.78\times 10^{-5}$) | $63.5$ |

   Under free-space Robin BCs, the symmetric benchmark peaks cleanly at the bisector $\alpha = \theta/2 = 45.0^\circ$ ($k_0 = 0.08$, $\gamma_0 = 3.36\times 10^{-4}$). At realistic mass ratio $m_i/m_e = 1836$ inside the Vlasov-valid domain, **both** `vlasov_fluid` and `grad_beta` agree identically at $\alpha_P$: Mild asymm ($L = 2.5\,d_{i1}$, $\alpha_P = 57.8^\circ$, $\gamma_D = 2.364\times 10^{-5}, k = 0.0221$), Mod-shear MP ($L = 3.0\,d_{i1}$, $\alpha_P = 65.6^\circ$, $\gamma_D = 3.883\times 10^{-7}, k = 0.0060$), and Subsolar MP ($L = 30.0\,d_{i1}$, $\alpha_P = 95.9^\circ$, $\gamma_D = 4.501\times 10^{-9}, k = 0.0006$, all converged directly by the global spectral solver to relative error $\le 2.3\times 10^{-3}$).

   - **Table 2 — Thin-Sheet Fluid-Pressure-Profile Scans** (Block 7B; $L/d_{i1} \le L_{\min}/d_{i1}$ — **no $\Phi \equiv 0$ Vlasov equilibrium exists**; evaluated purely on the 1D MHD force-balanced fluid profiles $(B_x, B_y, P_0, n_0)$ to test thin-sheet, mass-ratio, and drift-closure sensitivity):

| Fluid-Profile Scan ($b, \rho, \theta$) | $L/d_{i1}$ ($L_{\min}$) | $m_i/m_e$ | $\alpha_{\rm tear}^{(0)}$ ($\gamma_0, k_0$) | $\alpha_{\rm tear}^{\rm vf}$ ($\gamma_D^{\rm vf}, k$) | $\alpha_{\rm tear}^{\rm gb}$ ($\gamma_D^{\rm gb}$) | $\alpha_P$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Equal-$n$ ($0.5, 1.0, 90^\circ$) | $2.0$ ($3.31$) | $100$ | $31.7$ ($3.68\times 10^{-3}, 0.69$) | $63.5$ ($1.54\times 10^{-4}, 0.033$) | $63.5$ ($1.54\times 10^{-4}$) | $63.5$ |
| Equal-$v_A$ ($0.5, 0.25, 90^\circ$) | $2.0$ ($6.63$) | $100$ | $32.7$ ($5.92\times 10^{-3}, 0.69$) | $63.5$ ($9.80\times 10^{-4}, 0.047$) | $63.5$ ($9.80\times 10^{-4}$) | $63.5$ |
| Mod-shear MP ($0.4, 10, 90^\circ$) | $2.0$ ($2.24$) | $100$ | $27.7$ ($2.47\times 10^{-3}, 0.69$) | $22.9$ ($7.06\times 10^{-5}, 0.010$) | $65.6$ ($3.55\times 10^{-6}$) | $65.6$ |
| Subsolar MP ($0.4, 10, 150^\circ$) | $2.0$ ($22.89$) | $100$ | $56.8$ ($2.72\times 10^{-2}, 3.35$) | $52.8$ ($7.27\times 10^{-4}, 0.116$) | $95.9$ ($3.36\times 10^{-6}$) | $95.9$ |
| Opposite dens ($0.5, 0.2, 90^\circ$) | $2.0$ ($7.41$) | $100$ | $32.7$ ($6.22\times 10^{-3}, 0.69$) | $63.5$ ($1.30\times 10^{-3}, 0.056$) | $63.5$ ($1.30\times 10^{-3}$) | $63.5$ |
| Mod-shear MP ($0.4, 10, 90^\circ$) | $1.0$ ($2.24$) | $1836$ | $29.1$ ($2.29\times 10^{-3}, 0.69$) | $65.6$ ($3.39\times 10^{-6}, 0.012$) | $65.6$ ($3.39\times 10^{-6}$) | $65.6$ |
| Subsolar MP ($0.4, 10, 150^\circ$) | $1.0$ ($22.89$) | $1836$ | $58.1$ ($3.02\times 10^{-2}, 3.35$) | $95.9$ ($3.36\times 10^{-6}, 0.0044$) | $95.9$ ($3.36\times 10^{-6}$) | $95.9$ |

   Again, at $m_i/m_e = 100$ the high-$\rho$ sheets (`Mod-shear MP 90d` and `Subsolar MP 150d`) split between low-$k$ side-1 breakthrough under `vlasov_fluid` ($22.9^\circ$ and $52.8^\circ$) and $\alpha_P$-pinning under `grad_beta` ($65.6^\circ$ and $95.9^\circ$), whereas at $m_i/m_e = 1836$ both drift closures agree at $\alpha_P$ (note that in a finite box with $k_{\min} > k_c(\alpha_P) = 0.0317$, the $\alpha_P$ mode on Subsolar MP $150^\circ$ is stabilized).

5. **Quantitative Comparison with the 3D PIC Run of Liu et al. (2018) and Narrowed Two-Stage Diagnostic Framework**:
   For the 3D PIC parameters of Liu et al. (2018, `arXiv:1805.07774`, PMC6196328: $b = 0.62, \rho = 3, \theta = 82.9^\circ, m_i/m_e = 25$, initial thickness $L = 0.8\,d_i$, localized 3D perturbation in a primary $4{,}096 \times 4{,}096 \times 384$-cell VPIC grid with $200$ particles/cell, periodic in $x, y$ and conducting/reflecting in $z$), the freely developing laminar 3D X-line selects $\theta_{\rm box} \approx -13^\circ$, i.e. $\alpha_{\rm PIC} \approx 43^\circ$ ($43.3^\circ$ from $\mathbf{B}_1$ at $-56.3^\circ$). By contrast:
   - Macroscopic asymptotic criteria give $\theta/2 = 41.45^\circ$, $\alpha_{\rm rate} = 36.24^\circ$, $\alpha_{\rm out} = 34.70^\circ$, and $\alpha_* = 49.52^\circ$. Thus $\alpha_{\rm PIC} \approx 43^\circ$ lies inside the diamagnetically modified macroscopic interval $[\alpha_{\rm rate}, \alpha_*] = [36.24^\circ, 49.52^\circ]$ slightly above the bisector, corresponding to $\Lambda_*(\theta/2) = 0.6756\text{--}0.6939$ ($c_* = 1.22\text{--}1.44$ at $L = 0.8\,d_i$ or $3.06\text{--}3.14$ at $L = 2.0\,d_i$), which cannot be predicted a priori while $c_*$ remains uncalibrated.
   - Linear two-fluid drift-tearing on our Vlasov-valid equilibrium $\mathcal{E}$ ($L = 2.0\,d_{i1} > L_{\min} = 1.65\,d_{i1}$, $m_i/m_e = 25$) under free-space Robin BCs splits across the two drift closures: `grad_beta` lands at $\alpha_P = 57.68^\circ$ ($\approx 15^\circ$ above $\alpha_{\rm PIC}$, matching the hard-wall value of $\approx 58^\circ$), whereas `vlasov_fluid` breaks through at low $k$ ($k = 0.026\text{--}0.033$) on side 1 at $20.98^\circ$ ($\approx 22^\circ$ below $\alpha_{\rm PIC}$)—and thinning $\mathcal{E}$ to $L = 0.8\,d_i$ keeps the same split ($20.98^\circ$ vs. $57.68^\circ$) because both $v_{\rm tear}$ and $\Delta v_*$ scale as $d_{i1}/L$. Switching to a monotonic-pressure uniform-$T$ asymmetric $\tanh$ sheet removes $\alpha_P$ altogether ($10.36^\circ\text{--}22.54^\circ$). Thus linear 1D tearing onset is strongly profile-, closure-, and mass-ratio-dependent and misses the nonlinear 3D angle selected from a localized finite-amplitude perturbation in Liu et al. (2018) by $15^\circ\text{--}22^\circ$ on either side.
   - Accordingly, we formulate our two-stage classification strictly as a **regime-bounding diagnostic framework** rather than a parameter-free predictive criterion: spontaneous infinitesimal onset in pressure-bumped kinetic sheets probes local $\alpha_{\rm tear}^{\rm drift}$ (sensitive to the drift closure, mass ratio $m_i/m_e$, and outer boundary conditions), whereas developed nonlinear 3D reconnection (such as Liu et al. 2018) erases the local equilibrium peak and operates within the macroscopic bracket $[\alpha_{\rm rate}, \alpha_*]$ (with the specific angle inside that bracket requiring calibration of $c_*$ and nonlinear kinetic effects against 3D PIC simulations).

---

## Claim

partial result

We construct and numerically verify a four-population $\Phi \equiv 0$ asymmetric collisionless Vlasov–Maxwell equilibrium family $\mathcal{E}$ with an explicitly enforced kinetic existence bound $A_w/d_{i1} > \sqrt{2\max T_i}$; prove five analytical theorems (quartic uniqueness, necessary and sufficient bisector conditions, sharp global bounds, $O(\epsilon^3)$ perturbative expansions, and the $\Lambda_*(\theta/2) = 1/\sqrt{3}$ bisector-crossing law of the heuristic $1 - \Lambda_*^2$ diamagnetic rate model) for the competing macroscopic criteria; delineate the near-bisector ($|\alpha - \theta/2| \le 5^\circ$) parameter regions; compute converged free-space (Robin BC) two-fluid Hall/KAW + electron-inertia + constant-$\omega_*(z_s)$ linear oblique drift-tearing spectra separately on Vlasov-verified kinetic benchmarks and on thinner fluid-pressure-profile scans (exposing both the $(1+\beta)$ drift-closure sensitivity and the $(m_e/m_i)^{1/6}$ large-$\Delta'$ mass-ratio threshold); and perform a head-to-head comparison against the 3D PIC simulation of Liu et al. (2018) that quantifies the profile, thickness, boundary-condition, and closure dependence of linear onset as well as the uncalibrated freedom in $c_*$.

What remains open and is **not** proved here:
1. A parameter-free predictive criterion fixing the nonlinear 3D X-line orientation inside $[\alpha_{\rm rate}, \alpha_*]$: in our nonlinear closure $E_M^{\rm eff} = E_M(1 - \Lambda_*^2)$, the effective diamagnetic coefficient $c_*$ (and the effective nonlinear exhaust thickness $L_{\rm eff}/d_{i1}$) remain uncalibrated free parameters, and kinetic/Hall/pressure-tensor contributions to the 2D/3D nonlinear reconnection rate peak (as in Liu et al. 2018) are not captured by the Cassak–Shay scaling alone.
2. Spontaneous 3D nonlinear kinetic PIC simulations initialized specifically on Vlasov–Maxwell equilibria $\mathcal{E}$ (across high-asymmetry, high-$\Delta\beta$ regimes where $\alpha_{\rm rate}, \alpha_{\rm out}, \alpha_*, \alpha_P$ separate by $17.5^\circ\text{--}29.4^\circ$, and up to $38.5^\circ\text{--}44.3^\circ$ including side-1 bare/drifted tearing $\alpha_{\rm tear}^{(0)}, \alpha_{\rm tear}^{\rm vf}$) to determine whether and on what timescale a spontaneously tearing sheet reorients from $\alpha_{\rm onset}$ toward the nonlinear rate maximum.
3. Self-consistent asymmetric Vlasov equilibria with nonzero ambipolar electrostatic potential $\Phi(z) \neq 0$ (Belmont et al. 2012) required for thin kinetic current sheets with $L/d_{i1} \le L_{\min}/d_{i1}$.
4. Fully kinetic linear Vlasov–Landau oblique tearing stability (retaining electron Landau resonance, $\eta_e = d\ln T_e/d\ln n$, finite-Larmor-radius ion kinetics, and spatially varying $\omega_*(z)$ across the resonant layer) in place of the two-fluid Hall/KAW + constant-$\omega_*(z_s)$ closure used here.

---

## Which open part

Problem PC-002650 asks for: (1) a predictive criterion for the selected 3D X-line orientation angle $\alpha$ for a specified family of asymmetric kinetic current-sheet equilibria with current profile and species distributions specified; (2) the range of asymmetries and magnetic shears where $\alpha$ stays near $\theta/2$; and (3) an explanation of systematic deviations from $\theta/2$ via the competing reconnection-rate, outflow-speed, and tearing-growth criteria.

This work directly addresses:
- Specification and numerical verification (3D velocity moments, strict positivity, Ampère's law, pressure balance, and 1D3V Vlasov PDE residuals) of a four-population $\Phi \equiv 0$ asymmetric kinetic Vlasov–Maxwell equilibrium family $\mathcal{E}$, together with its sharp thickness threshold $L_{\min}/d_{i1}$ and an antiparallel ($\theta = \pi$) no-go lemma.
- Analytical classification, global bounds, and near-bisector ($|\alpha - \theta/2| \le 5^\circ$) phase boundaries for the Cassak–Shay rate ($\alpha_{\rm rate}$), Swisdak–Drake outflow ($\alpha_{\rm out}$), and diamagnetically modified rate ($\alpha_{\rm rate}^{\rm eff}, \alpha_*$) criteria.
- Converged free-space (Robin BC) spectral computations of two-fluid Hall/KAW linear oblique drift-tearing on both Vlasov-verified equilibria ($L > L_{\min}$) and thin fluid-pressure profiles ($L \le L_{\min}$), isolating the mechanisms behind systematic deviations from $\theta/2$: local $n_0(z_s)^{-3/2}$ amplification on the low-density side, zero-drift pinning at $\alpha_P = \alpha_\beta > \theta/2$ on pressure-bumped profiles, large-$\Delta'$ ($k\to 0$) side-1 breakthrough controlled by $v_{\rm tear} \propto (m_e/m_i)^{1/6}(d_{i1}/L)$ versus $\frac{1}{2}|\Delta v_*|$, and sensitivity to profile monotonicity and the $(1+\beta)$ drift factor.
- Quantitative reconciliation with the published 3D PIC simulation of Liu et al. (2018), clarifying why linear drift-tearing onset on $\mathcal{E}$ ($21.0^\circ$ under free-space `vlasov_fluid` or $57.7^\circ$ under `grad_beta`) differs from their freely developing nonlinear 3D X-line ($\sim 43^\circ$) and delineating what remains uncalibrated ($c_*$) and open for future 3D PIC tests on Vlasov-valid asymmetric equilibria.

---

## Derivation

### 4.1 Geometry and Rotated Reconnection Coordinates

Consider a planar 1D current sheet varying along $z \in (-\infty, +\infty)$, separating two uniform asymptotic upstream plasmas:
- Side 1 ($z \to +\infty$, stronger field): magnetic field $\mathbf{B}_1$ of magnitude $B_1$, density $n_1$, species temperatures $T_{i1}, T_{e1}$ ($\tau_1 = T_{i1}/T_{e1}$), total pressure $P_1 = n_1(T_{i1} + T_{e1}) = \beta_1 B_1^2/(2\mu_0)$.
- Side 2 ($z \to -\infty$, weaker field): magnetic field $\mathbf{B}_2$ of magnitude $B_2 = b B_1$ ($b \in (0, 1]$ without loss of generality), density $n_2 = \rho n_1$ ($\rho > 0$), species temperatures $T_{i2}, T_{e2}$ ($\tau_2 = T_{i2}/T_{e2}$), and total pressure fixed by 1D force balance:
  $$P_2 = P_1 + \frac{B_1^2 - B_2^2}{2\mu_0} = \frac{B_1^2}{2\mu_0}\left(\beta_1 + 1 - b^2\right), \qquad \beta_2 \equiv \frac{2\mu_0 P_2}{B_2^2} = \frac{\beta_1 + 1 - b^2}{b^2}, \qquad \Delta\beta \equiv \beta_2 - \beta_1 = \frac{1 - b^2}{b^2}(1 + \beta_1).$$

Let $\theta \in (0, \pi]$ be the magnetic shear angle between $\mathbf{B}_1$ and $\mathbf{B}_2$. Orient the reference Cartesian $(x, y, z)$ frame with $+\hat{\mathbf{y}}$ along the angle bisector of $\mathbf{B}_1$ and $\mathbf{B}_2$:
$$\mathbf{B}_1 = B_1\left(\sin\frac{\theta}{2},\; \cos\frac{\theta}{2},\; 0\right), \qquad \mathbf{B}_2 = B_2\left(-\sin\frac{\theta}{2},\; \cos\frac{\theta}{2},\; 0\right).$$
For any candidate X-line direction $\hat{\mathbf{M}}(\alpha)$ inside the shear sector $\alpha \in (0, \theta)$ measured from $\mathbf{B}_1$ toward $\mathbf{B}_2$, define $\delta \equiv \alpha - \theta/2 \in (-\theta/2, +\theta/2)$ and the right-handed triad $(\hat{\mathbf{L}}(\alpha), \hat{\mathbf{M}}(\alpha), \hat{\mathbf{N}} = \hat{\mathbf{z}})$:
$$\hat{\mathbf{M}}(\alpha) = (-\sin\delta,\; \cos\delta,\; 0), \qquad \hat{\mathbf{L}}(\alpha) = \hat{\mathbf{M}}(\alpha) \times \hat{\mathbf{z}} = (\cos\delta,\; \sin\delta,\; 0).$$
Projecting $\mathbf{B}_1$ and $\mathbf{B}_2$ onto $(\hat{\mathbf{L}}, \hat{\mathbf{M}})$ yields
$$\mathbf{B}_1 \cdot \hat{\mathbf{L}} = +B_1 \sin\alpha \equiv +B_{L1} > 0, \qquad \mathbf{B}_2 \cdot \hat{\mathbf{L}} = -B_2 \sin(\theta - \alpha) \equiv -B_{L2} < 0,$$
$$\mathbf{B}_1 \cdot \hat{\mathbf{M}} = B_1 \cos\alpha \equiv B_{M1}, \qquad \mathbf{B}_2 \cdot \hat{\mathbf{M}} = B_2 \cos(\theta - \alpha) \equiv B_{M2}.$$
Because $\mathbf{B}_1\cdot\hat{\mathbf{L}} > 0 > \mathbf{B}_2\cdot\hat{\mathbf{L}}$, the reconnecting component $B_L(z; \alpha) \equiv \mathbf{B}(z)\cdot\hat{\mathbf{L}}(\alpha)$ reverses sign at a unique resonant surface $z_s(\alpha)$ whenever $\alpha \in (0, \theta)$. Under side swap $(1 \leftrightarrow 2)$, $(b, \rho, \alpha, \delta) \mapsto (b^{-1}, \rho^{-1}, \theta - \alpha, -\delta)$.

---

### 4.2 Four-Population Asymmetric Vlasov–Maxwell Current-Sheet Equilibrium Family

We adopt dimensionless units $B_1 = 1$, $n_1 = 1$, $\mu_0 = 1$, $m_i = 1$, and sheet length scale $L = 1$ (so $v_{A1} = 1$, normalized species mass $\mu_i = 1$, $\mu_e = m_e/m_i$, and normalized charge $q_s = \sigma_s / d_{i1}$ with $\sigma_i = +1, \sigma_e = -1$, where $d_{i1}$ denotes the dimensionless ratio $d_{i1}/L$).

Writing $\mathbf{A}(z) = (A_x(z), A_y(z), 0)$ with $B_x = -A_y'$, $B_y = A_x'$, and setting $\Phi(z) \equiv 0$, the stationary 1D3V collisionless Vlasov equation
$$v_z \frac{\partial f_s}{\partial z} + \frac{q_s}{\mu_s}(\mathbf{v} \times \mathbf{B}(z)) \cdot \frac{\partial f_s}{\partial \mathbf{v}} = 0$$
has three single-particle constants of motion: $H_s = \frac{1}{2}\mu_s(v_x^2 + v_y^2 + v_z^2)$, $p_{xs} = \mu_s v_x + q_s A_x(z)$, and $p_{ys} = \mu_s v_y + q_s A_y(z)$.

For $\theta \in (0, \pi)$, $B_{y1} = \cos(\theta/2) > 0$ and $B_{y2} = b\cos(\theta/2) > 0$ have the same sign, so $A_x(z)$ increases strictly monotonically from $-\infty$ to $+\infty$ and separates side 1 ($A_x \to +\infty$) from side 2 ($A_x \to -\infty$), while $A_y(z) \to -\infty$ on both sides with a maximum at $z = 0$ where $B_x(0) = -A_y'(0) = 0$. We construct $f_s(H_s, p_{xs}, p_{ys})$ as the sum of four strictly positive canonical populations:
$$f_s(H_s, p_{xs}, p_{ys}) = \sum_{k \in \{1, 2, h1, h2\}} n_k \left(\frac{\mu_s}{2\pi T_{sk}}\right)^{3/2} \exp\!\left(-\frac{H_s - u_{ysk} p_{ys} + \frac{1}{2}\mu_s u_{ysk}^2}{T_{sk}}\right) g_{sk}(p_{xs}),$$
with:
- **Background populations** ($k = 1, 2$): $u_{ys1} = u_{ys2} = 0$, upstream temperatures $T_{e1} = P_1/(n_1(1+\tau_1))$, $T_{i1} = \tau_1 T_{e1}$, $T_{e2} = P_2/(n_2(1+\tau_2))$, $T_{i2} = \tau_2 T_{e2}$, and canonical switches
  $$g_{s1}(p_{xs}) = \frac{1}{2}\left[1 + \mathrm{erf}\!\left(\frac{\sigma_s p_{xs} - p_0}{\Delta_{p,s1}}\right)\right], \qquad g_{s2}(p_{xs}) = \frac{1}{2}\left[1 - \mathrm{erf}\!\left(\frac{\sigma_s p_{xs} - p_0}{\Delta_{p,s2}}\right)\right].$$
- **Sheet populations** ($k = h1, h2$): $T_{eh} = \frac{1}{2}(T_{e1} + T_{e2})$, $T_{ih} = \tau_h T_{eh}$, Harris-type drifts $u_{ysh} = \sigma_s d_{i1} T_{sh}/A_h$ (so $q_s u_{ysh}/T_{sh} = +1/A_h$ for both species), densities $n_{hk} = P_{hk}/(T_{ih} + T_{eh})$, and switches $g_{s,h1} = \frac{1}{2}[1 + \mathrm{erf}((\sigma_s p_{xs} - p_0)/\Delta_{p,sh})]$, $g_{s,h2} = \frac{1}{2}[1 - \mathrm{erf}((\sigma_s p_{xs} - p_0)/\Delta_{p,sh})]$.

**Velocity-Space Convolution, Quasineutrality, and Kinetic Existence Bound**:
Changing variables $(v_x, v_y) \mapsto (p_{xs}, p_{ys})$ and applying the Gaussian Weierstrass identity
$$\int_{-\infty}^{\infty} \frac{dp}{\sqrt{2\pi}\sigma} \exp\!\left(-\frac{(p - a)^2}{2\sigma^2}\right) \mathrm{erf}\!\left(\frac{p - p_0}{\Delta}\right) = \mathrm{erf}\!\left(\frac{a - p_0}{\sqrt{\Delta^2 + 2\sigma^2}}\right)$$
with $\sigma_{sk} = \sqrt{\mu_s T_{sk}}$ and $\sigma_s q_s A_x = A_x / d_{i1}$ (species-independent), we choose $p_0 = A_{x0}/d_{i1}$ and
$$\Delta_{p,sk} = \sqrt{\left(\frac{A_w}{d_{i1}}\right)^2 - 2\mu_s T_{sk}}.$$
This parameter is real and strictly positive for both ions ($\mu_i = 1$) and electrons ($\mu_e = m_e/m_i \ll 1$) if and only if
$$\frac{A_w}{d_{i1}} > \sqrt{2\max(T_{i1}, T_{i2}, T_{ih}, \mu_e T_{e1}, \mu_e T_{e2}, \mu_e T_{eh})} \iff \frac{L}{d_{i1}} > \frac{L_{\min}}{d_{i1}} \equiv \frac{\sqrt{2\max_k(\mu_s T_{sk})}}{c_w \bar{b}\cos(\theta/2)}, \qquad \bar{b} \equiv \frac{1+b}{2},$$
i.e., the magnetic flux across the switch scale $A_w = c_w \bar{b}\cos(\theta/2) L$ must strictly exceed the maximum ion thermal gyroradius flux $\sqrt{2} B_1 \rho_{Li,\max}$. Under this condition, $n_i(z) \equiv n_e(z) \equiv n_0(z)$ holds identically with $\Phi(z) \equiv 0$:
$$n_0(z) = \left[n_1 + n_{h1} e^{A_y/A_h}\right] S(A_x) + \left[n_2 + n_{h2} e^{A_y/A_h}\right](1 - S(A_x)), \qquad S(A_x) = \frac{1}{2}\left[1 + \mathrm{erf}\!\left(\frac{A_x - A_{x0}}{A_w}\right)\right],$$
and the species current densities satisfy $J_{x,s} = \partial P_{zz,s}/\partial A_x$, $J_{y,s} = \partial P_{zz,s}/\partial A_y$ with $P_{zz} = P_{zz,i} + P_{zz,e}$. Ampère's law reduces to the 2D conservative system
$$\frac{d^2 A_x}{dz^2} = -\frac{\partial P_{zz}}{\partial A_x}, \qquad \frac{d^2 A_y}{dz^2} = -\frac{\partial P_{zz}}{\partial A_y},$$
with first integral $\frac{1}{2}B^2 + P_{zz}(A_x, A_y) = P_{\rm tot} = P_1 + \frac{1}{2} = P_2 + \frac{1}{2}b^2$. Fixing $A_x(0) = A_y(0) = A_y'(0) = 0$, $A_h = \bar{b}\sin(\theta/2)$, $A_w = c_w \bar{b}\cos(\theta/2)$ with default $c_w = \max(0.08, \min(0.5, 0.45\cot(\theta/2)))$, and $A_{x0} = \frac{1}{2}(1-b)A_w$, two-parameter shooting on $(P_{h1}, P_{h2}) > 0$ matches $\mathbf{B}(\pm\infty) = \mathbf{B}_{1,2}$ to $\le 2.1\times 10^{-11}$. Because $P_1 - P_2 = -\frac{1}{2}(1 - b^2)$ is independent of $\beta_1$ and $\rho$, the magnetic profile $(B_x, B_y)$, the pressure shape $P_0(z) - P_1$, the pressure peak $z_P$, and $\Delta'(\alpha, k)$ depend solely on $(b, \theta)$, while $\rho$ and $\beta_1$ enter through $n_0(z)$, $P_0(z)$, $\kappa_c(z)$, $\omega_{*s}(z)$, and the kinetic existence threshold $L_{\min}/d_{i1}$.

When $L/d_{i1} \le L_{\min}/d_{i1}$, $\Delta_{p,ik}$ becomes imaginary and no $\Phi \equiv 0$ distribution exists in this family. Even raising $c_w$ at $\theta = 150^\circ, b = 0.4, \rho = 10$ from its default $0.1206$ ($L_{\min} = 22.89\,d_{i1}$) to $c_w = 0.50$ only reduces $L_{\min}$ to $5.52\,d_{i1}$ (still well above $2\,d_{i1}$). Thus thin sub-ion-gyroradius asymmetric current sheets cannot be represented by $\Phi \equiv 0$ erf-switched Maxwellians and physically require a self-consistent ambipolar electrostatic potential $\Phi(z) \neq 0$ (Belmont et al. 2012). Accordingly, `verify.py` enforces $A_w/d_{i1} > \sqrt{2\max_k(\mu_s T_{sk})}$ inside `eval_f_s` and `verify_vlasov_3d_moments` (raising `ValueError`), and any thin-sheet scan with $L \le L_{\min}$ is strictly classified as a **fluid-pressure-profile scan** on the 1D MHD force-balanced profiles $(B_x, B_y, P_0, n_0)$.

**Lemma (No-Go for Single-Valued Smooth $\Phi \equiv 0$ Equilibria at $\theta = \pi$)**: At $\theta = \pi$, $B_y(z) \equiv 0 \implies A_x(z) \equiv 0$, so any single-valued smooth $f_s(H_s, p_{ys})$ with $\Phi \equiv 0$ produces a 1D potential $P_{zz}(A_y)$ governing $A_y'' = -P_{zz}'(A_y)$. Since $B_x = -A_y'$ reverses sign at $z_0$ ($A_y'(z_0) = 0$), the ODE is time-reversible under $z - z_0 \mapsto -(z - z_0)$, forcing $B_x(z_0 + \zeta) = -B_x(z_0 - \zeta)$ and $|B_{x1}| = |B_{x2}|$. Antiparallel asymmetric Vlasov equilibria therefore require either the $\theta \to \pi^-$ limit or piecewise branch invariants separating disconnected orbits across the neutral sheet.

---

### 4.3 Macroscopic Asymmetric Reconnection Rate, Outflow Speed, and Diamagnetic Suppression Scalings

Following the control-volume asymmetric reconnection scalings of Cassak & Shay (2007) and Swisdak & Drake (2007) in the $(\hat{\mathbf{L}}(\alpha), \hat{\mathbf{z}})$ plane of length $2L_{\rm rec}$ and thickness $\delta_{\rm tot}$ with fixed collisionless aspect ratio $R_0 = \delta_{\rm tot}/L_{\rm rec}$:
1. **Flux, volume, and mass conservation** ($E_M = v_{{\rm in},1} B_{L1} = v_{{\rm in},2} B_{L2}$) yield the flux-weighted outflow density and guide field:
   $$n_{\rm out}(\alpha) = \frac{n_1 B_{L2} + n_2 B_{L1}}{B_{L1} + B_{L2}}, \qquad B_{M,\rm out}(\alpha) = \frac{B_{M1} B_{L2} + B_{M2} B_{L1}}{B_{L1} + B_{L2}} = \frac{B_1 B_2 \sin\theta}{B_{L1}(\alpha) + B_{L2}(\alpha)} > 0,$$
   strictly positive for all $\alpha \in (0, \theta)$ even when $B_{M1}$ or $B_{M2}$ changes sign for $\theta > \pi/2$.
2. **Inflow-to-outflow energy flux balance** gives the hybrid Alfvén outflow speed (Swisdak & Drake 2007) and bare asymmetric reconnection electric field (Cassak & Shay 2007):
   $$v_{A,\rm out}(\alpha) = \left[\frac{B_{L1} B_{L2}(B_{L1} + B_{L2})}{\mu_0 m_i (n_1 B_{L2} + n_2 B_{L1})}\right]^{1/2}, \qquad E_M(\alpha) = R_0 \frac{B_{L1} B_{L2}}{B_{L1} + B_{L2}} v_{A,\rm out}(\alpha) = \frac{R_0}{\sqrt{\mu_0 m_i}} \left[\frac{B_{L1}^3 B_{L2}^3}{(B_{L1} + B_{L2})(n_1 B_{L2} + n_2 B_{L1})}\right]^{1/2}.$$
3. **Compressible $\nabla\beta$ Diamagnetic Drift and Heuristic Suppression Factor**:
   Following Swisdak et al. (2003, 2010) and Liu et al. (2025, Sec. 3.8.1), including $\mathbf{E}\times\mathbf{B}$ compressibility ($\nabla\cdot\mathbf{v}_E = -2 v_{Ez} B'/B$, or equivalently the guiding-center $\nabla B$ drift alongside $\nabla P$) yields the effective cross-species diamagnetic speed along $\hat{\mathbf{L}}(\alpha)$:
   $$v_{*,L}^{\rm eff} = \frac{B_M}{2\mu_0 e n}\frac{d\beta}{dz}.$$
   Averaging across a nonlinear reconnection layer of full thickness $2L$ with jump $\Delta\beta = \beta_2 - \beta_1$, $B_M \to B_{M,\rm out}(\alpha)$, $n \to n_{\rm out}(\alpha)$, and an **uncalibrated order-unity geometry factor** $c_* > 0$ gives the diamagnetic-to-Alfvénic ratio
   $$\Lambda_*(\alpha) \equiv \frac{v_*(\alpha)}{v_{A,\rm out}(\alpha)} = \frac{c_*}{4}\left(\frac{d_{i,\rm out}(\alpha)}{L}\right)\Delta\beta\,\frac{B_{M,\rm out}(\alpha)}{\sqrt{B_{L1}(\alpha) B_{L2}(\alpha)}} = \kappa_* \frac{b \sin\theta}{\sqrt{D_*(\alpha)}},$$
   where $\kappa_* \equiv \frac{c_*}{4}(d_{i1}/L)\Delta\beta = \frac{c_*}{4}(d_{i1}/L)\frac{1-b^2}{b^2}(1+\beta_1)$ is independent of $\alpha$, $s_1 \equiv \sin\alpha$, $s_2 \equiv \sin(\theta - \alpha)$, and
   $$D_*(\alpha) \equiv b s_1 s_2 (s_1 + b s_2)(b s_2 + \rho s_1).$$
   Modeling two-sided exhaust evacuation in the X-line drift frame via the harmonic mean of counter-propagating Alfvénic exhaust speeds $v_{A,\rm out} \pm v_*$ gives the heuristic modified reconnection rate
   $$E_M^{\rm eff}(\alpha) = E_M(\alpha)\,\max\!\left(0,\, 1 - \Lambda_*(\alpha)^2\right),$$
   which cuts off at $\Lambda_*(\alpha) = 1$. While the algebraic properties of $E_M(\alpha)$, $v_{A,\rm out}(\alpha)$, $D_*(\alpha)$, and $E_M^{\rm eff}(\alpha)$ proved in Sec. 4.4 follow directly from these formulas, the $1 - \Lambda_*^2$ functional form and the free constant $c_*$ (as well as the effective nonlinear exhaust thickness $L_{\rm eff}$ and kinetic/Hall rate corrections beyond Cassak–Shay) are phenomenological closures requiring calibration against 3D kinetic simulations.

---

### 4.4 Analytical Theorems for the Macroscopic Criteria (Theorems 1–5)

Setting $u(\alpha) \equiv s_1/s_2 = \sin\alpha/\sin(\theta - \alpha) \in (0, \infty)$ and defining $w_B(u) \equiv \frac{u}{u+b} \in (0, 1)$ and $w_\rho(u) \equiv \frac{\rho u}{\rho u + b} \in (0, 1)$, logarithmic differentiation yields:
$$\frac{d\ln E_M^2}{d\alpha} = (3 - w_B - w_\rho)\cot\alpha - (1 + w_B + w_\rho)\cot(\theta - \alpha),$$
$$\frac{d\ln v_{A,\rm out}^2}{d\alpha} = (1 + w_B - w_\rho)\cot\alpha - (1 - w_B + w_\rho)\cot(\theta - \alpha),$$
$$\frac{d\ln D_*}{d\alpha} = (1 + w_B + w_\rho)\cot\alpha - (3 - w_B - w_\rho)\cot(\theta - \alpha).$$
Using $\frac{\cot(\theta-\alpha) - \cot\alpha}{\cot(\theta-\alpha) + \cot\alpha} = \frac{\sin(2\delta)}{\sin\theta}$, $\sin\theta\cot\alpha = (1 + u\cos\theta)/u$, and $\sin\theta\cot(\theta-\alpha) = u + \cos\theta$, we obtain:

**Theorem 1 (Quartic Reduction and Global Uniqueness)**:
For all $(b, \rho) \in (0, \infty)^2$ and $\theta \in (0, \pi)$, the stationary points of $E_M(\alpha)$, $v_{A,\rm out}(\alpha)$, and $D_*(\alpha)$ are the positive real roots of the quartic polynomials
$$P_{\rm rate}(u) = 3\rho u^4 + 2\left[b(1+\rho) + \rho\cos\theta\right]u^3 + (b^2 - \rho)u^2 - 2b\left[1 + \rho + b\cos\theta\right]u - 3b^2 = 0,$$
$$P_{\rm out}(u) = \rho u^4 + 2b\rho u^3 + \left[(b^2 - \rho) + 2b(\rho - 1)\cos\theta\right]u^2 - 2bu - b^2 = 0,$$
$$P_*(u) = \rho u^4 + 2\left[b(1+\rho) - \rho\cos\theta\right]u^3 + 3(b^2 - \rho)u^2 - 2b\left[1 + \rho - b\cos\theta\right]u - b^2 = 0,$$
with $\alpha = \arctan\!\left(\frac{u\sin\theta}{1 + u\cos\theta}\right)$. Each objective is strictly unimodal on $(0, \theta)$ with a unique global maximum:
- *$P_{\rm out}$*: Sign sequence is $(+, +, \pm, -, -)$, so Descartes' rule of signs guarantees a unique positive root $u_{\rm out} > 0$.
- *$P_*$*: $c_4 = \rho > 0, c_0 = -b^2 < 0$. If $c_3 = 2[b + \rho(b - \cos\theta)] < 0$, then $b < \cos\theta < 1 \implies b^2 < b < \rho$ ($c_2 < 0$) and $1 - b\cos\theta > 0$ ($c_1 < 0$), giving $(+, -, -, -, -)$. If $c_1 > 0$, then $b > 1 + \rho > 1$ and $\cos\theta > 0 \implies c_2, c_3 > 0$, giving $(+, +, +, +, -)$. Otherwise $(+, +, \pm, -, -)$. In all cases Descartes' rule yields a unique positive root $u_* > 0$.
- *$P_{\rm rate}$*: Since $(1 + w_B + w_\rho)/(3 - w_B - w_\rho) \in (1/3, 3) > 0$, any critical point has $\cot\alpha$ and $\cot(\theta-\alpha)$ of the same sign, hence $|2\delta| < \pi/2$. On $|2\delta| < \pi/2$, $\sin(2\delta) = \frac{1 - w_B(\delta) - w_\rho(\delta)}{2}\sin\theta$ has strictly increasing LHS and strictly decreasing RHS (since $d\ln u/d\delta = \sin\theta/(\sin\alpha\sin(\theta-\alpha)) > 0$), ensuring a unique maximum. $\square$

**Theorem 2 (Necessary and Sufficient Bisector Conditions)**:
At $u = 1$ ($\alpha = \theta/2$), $P_{\rm rate}(1) = 4(\rho - b^2)\cos^2(\theta/2)$, $P_{\rm out}(1) = 4b(\rho - 1)\cos^2(\theta/2)$, and $P_*(1) = 4(b^2 - \rho)\cos^2(\theta/2)$. Hence for $\theta \in (0, \pi)$,
$$\alpha_{\rm rate} = \frac{\theta}{2} \iff \alpha_* = \frac{\theta}{2} \iff \rho = b^2 \;(v_{A1} = v_{A2}), \qquad \alpha_{\rm out} = \frac{\theta}{2} \iff \rho = 1 \;(n_1 = n_2),$$
with $\mathrm{sgn}(\delta_{\rm rate}) = \mathrm{sgn}(b^2 - \rho) = -\mathrm{sgn}(\delta_*)$ and $\mathrm{sgn}(\delta_{\rm out}) = \mathrm{sgn}(1 - \rho)$. When $\rho = 1$, $(s_1 + b s_2)$ cancels from $v_{A,\rm out}^2(\alpha) = b\sin\alpha\sin(\theta-\alpha)$. At $\theta = \pi$, all three maxima coincide at $\alpha = \pi/2$. $\square$

**Theorem 3 (Sharp Global Deviation Bounds)**:
From the fixed-point identities on $|2\delta| < \pi/2$:
$$\sin(2\delta_{\rm rate}) = \frac{1 - w_B - w_\rho}{2}\sin\theta, \qquad \sin(2\delta_*) = \frac{w_B + w_\rho - 1}{2}\sin\theta, \qquad \sin(2\delta_{\rm out}) = (w_B - w_\rho)\sin\theta.$$
Since $w_B + w_\rho \in (0, 2)$, $|1 - w_B - w_\rho|/2 < 1/2$, proving
$$|\delta_{\rm rate}| < \frac{1}{2}\arcsin\!\left(\frac{1}{2}\sin\theta\right) \le \frac{\pi}{12} = 15^\circ, \qquad |\delta_*| < \frac{1}{2}\arcsin\!\left(\frac{1}{2}\sin\theta\right) \le \frac{\pi}{12} = 15^\circ,$$
both sharp as $b \to 0, \rho \to \infty$ (where $E_M^2 \propto s_1 s_2^3$ and $D_* \propto s_1^3 s_2$). Maximizing $|w_B(u) - w_\rho(u)|$ over $u > 0$ gives the unique peak at $u = b/\sqrt{\rho}$ with value $|\sqrt{\rho}-1|/(\sqrt{\rho}+1)$, proving
$$|\delta_{\rm out}| \le \frac{1}{2}\arcsin\!\left(\frac{|\sqrt{\rho}-1|}{\sqrt{\rho}+1}\sin\theta\right) < \frac{\min(\theta, \pi - \theta)}{2}. \quad \square$$

**Theorem 4 (Odd-Parity Perturbative Expansions)**:
Let $b = e^{\epsilon_b}$, $\rho = e^{\epsilon_\rho}$, $c \equiv \cot(\theta/2)$. Side-swap symmetry $(\epsilon_b, \epsilon_\rho, \delta) \mapsto (-\epsilon_b, -\epsilon_\rho, -\delta)$ forces all even-order terms to vanish. Expanding $\ln u(\delta) = 2c\delta + \frac{2}{3}c(1+c^2)\delta^3 + O(\delta^5)$, $w(x) = (1+e^x)^{-1} = \frac{1}{2} - \frac{x}{4} + \frac{x^3}{48} + O(x^5)$ with $x_B = \epsilon_b - \ln u$, $x_\rho = \epsilon_b - \epsilon_\rho - \ln u$, and $\sin(2\delta) = 2\delta - \frac{4}{3}\delta^3 + O(\delta^5)$ gives
$$\delta_{\rm rate} = \delta_{1,\rm rate} + \delta_{3,\rm rate} + O(\epsilon^5), \qquad \delta_{1,\rm rate} = \frac{\sin\theta}{4(5+\cos\theta)}(2\epsilon_b - \epsilon_\rho),$$
$$\delta_{\rm out} = \delta_{1,\rm out} + \delta_{3,\rm out} + O(\epsilon^5), \qquad \delta_{1,\rm out} = -\frac{\sin\theta}{8}\epsilon_\rho,$$
$$\delta_* = \delta_{1,*} + \delta_{3,*} + O(\epsilon^5), \qquad \delta_{1,*} = -\frac{\sin\theta}{4(3-\cos\theta)}(2\epsilon_b - \epsilon_\rho),$$
with cubic corrections (where $x_{B1} = \epsilon_b - 2c\delta_1$, $x_{\rho 1} = \epsilon_b - \epsilon_\rho - 2c\delta_1$):
$$\delta_{3,\rm rate} = \frac{2}{5+\cos\theta}\left[\frac{4}{3}\delta_{1,\rm rate}^3 - \frac{\sin\theta}{2}\left(\frac{c(1+c^2)}{3}\delta_{1,\rm rate}^3 + \frac{x_{B1,\rm rate}^3 + x_{\rho 1,\rm rate}^3}{48}\right)\right],$$
$$\delta_{3,\rm out} = \frac{2}{3}\delta_{1,\rm out}^3 + \frac{\sin\theta}{96}\left(x_{B1,\rm out}^3 - x_{\rho 1,\rm out}^3\right),$$
$$\delta_{3,*} = \frac{2}{3-\cos\theta}\left[\frac{4}{3}\delta_{1,*}^3 + \frac{\sin\theta}{2}\left(\frac{c(1+c^2)}{3}\delta_{1,*}^3 + \frac{x_{B1,*}^3 + x_{\rho 1,*}^3}{48}\right)\right]. \quad \square$$

**Theorem 5 ($\Lambda_*(\theta/2) = 1/\sqrt{3}$ Bisector Crossing and Oblique Survival Window)**:
For active angles ($\Lambda_*(\alpha) < 1$), stationarity of $\ln E_M^{\rm eff} = \frac{1}{2}\ln E_M^2 + \ln(1 - \Lambda_*^2)$ with $\Lambda_*^2 \propto D_*^{-1}$ requires
$$\frac{d\ln E_M^2}{d\alpha} + \frac{2\Lambda_*(\alpha)^2}{1 - \Lambda_*(\alpha)^2}\frac{d\ln D_*}{d\alpha} = 0.$$
At $\alpha = \theta/2$, $(\ln D_*)'(\theta/2) = -(\ln E_M^2)'(\theta/2) = 2(w_B + w_\rho - 1)\cot(\theta/2)$, so for any $\rho \neq b^2$ and $\theta \in (0, \pi)$,
$$\left.\frac{d\ln E_M^{\rm eff}}{d\alpha}\right|_{\theta/2} = 0 \iff 1 - \frac{2\Lambda_*(\theta/2)^2}{1 - \Lambda_*(\theta/2)^2} = 0 \iff \Lambda_*(\theta/2) = \frac{1}{\sqrt{3}} \approx 0.57735027.$$
Hence $\alpha_{\rm rate}^{\rm eff}(\kappa_*)$ sweeps from $\alpha_{\rm rate}$ ($\kappa_* = 0$) across $\theta/2$ ($\Lambda_*(\theta/2) = 1/\sqrt{3}$) to $\alpha_*$ ($\kappa_* \to \kappa_{*,c}(\alpha_*)^-$), with an oblique survival window centered on $\alpha_*$ whenever $\kappa_{*,c}(\theta/2) \le \kappa_* < \kappa_{*,c}(\alpha_*)$ ($\kappa_{*,c}(\alpha_*)/\kappa_{*,c}(\theta/2) = \sqrt{D_*(\alpha_*)/D_*(\theta/2)} > 1$). $\square$

---

### 4.5 Near-Bisector ($|\alpha - \theta/2| \le 5^\circ$) Phase Envelopes

By Theorem 3, $\frac{1}{2}\arcsin(\frac{1}{2}\sin\theta) \le 5^\circ \iff \theta \le 20.32^\circ$ or $\theta \ge 159.68^\circ$, guaranteeing $|\delta_{\rm rate}|, |\delta_*|, |\delta_{\rm rate}^{\rm eff}| \le 5^\circ$ for all $(b, \rho)$. Within $20.32^\circ < \theta < 159.68^\circ$, solving $|\delta(\theta, b, \rho)| = 5^\circ$ via the quartics (Block 4 of `verify.py`) yields:
- At $\theta = 90^\circ$: pure magnetic asymmetry ($\rho = 1$) requires $b \ge 0.4065$ ($\alpha_{\rm rate}$) and $b \ge 0.5774$ ($\alpha_*$); pure density asymmetry ($b = 1$) requires $\rho \le 9.746$ ($\alpha_{\rm rate}$), $\rho \le 3.432$ ($\alpha_*$), and $\rho \le 2.028$ ($\alpha_{\rm out}$); along the coupled magnetopause curve $\rho = 1/b^2$, $|\delta| \le 5^\circ$ requires $b \ge 0.6254$ ($\alpha_{\rm rate}$) and $b \ge 0.6827$ ($\alpha_{\rm out}$).
- At $\theta = 150^\circ$: pure magnetic asymmetry requires $b \ge 0.1720$ ($\alpha_{\rm rate}$) and $b \ge 0.1889$ ($\alpha_*$); pure density asymmetry stays within $5^\circ$ for all $\rho$ for $\alpha_{\rm rate}$ and $\alpha_*$, and requires $\rho \le 5.326$ for $\alpha_{\rm out}$.

---

### 4.6 Linear Oblique Two-Fluid Hall/KAW Drift-Tearing Model, Free-Space Robin BCs, and Large-$\Delta'$ Threshold

For linear oblique perturbations $\propto \exp[i(k L - \omega t)]$ along $\hat{\mathbf{L}}(\alpha)$ (invariant along $\hat{\mathbf{M}}(\alpha)$), write $\delta\mathbf{B}_\perp = \nabla\psi\times\hat{\mathbf{M}}$ ($\delta B_z = i k \psi$, $\delta B_L = -\psi'$), incompressible streamfunction $\Phi$ ($\delta v_z = i k \Phi$, $\delta v_L = -\Phi'$), and out-of-plane perturbation $b_M = \delta B_M$.

**Outer Ideal-MHD Equation and Asymmetric $\Delta'(\alpha, k)$**:
Linearizing $\mathbf{J}\times\mathbf{B} - \nabla P = 0$ in the marginal ($\omega \to 0$) outer region yields
$$\psi''(z) - \left(k^2 + \frac{B_L''(z)}{B_L(z)}\right)\psi(z) = 0.$$
Near $z_s(\alpha)$ where $B_L(z_s) = 0$, $a_s \equiv B_L''(z_s)/B_L'(z_s)$ gives the Frobenius expansion $\psi(z_s + x) = 1 + a_s x\ln|x| + c_\pm x + O(x^2\ln|x|)$, defining $\Delta'(\alpha, k) \equiv c_+ - c_-$. In an unbounded planar current sheet where $B_L(z)$ approaches nonzero asymptotic constants $B_{L1} > 0$ and $-B_{L2} < 0$, $\psi \sim e^{\mp k z}$ as $z \to \pm\infty$, so $\Delta'(\alpha, k) \sim C(\alpha)/k \to +\infty$ as $k \to 0$ for **every** $\alpha \in (0, \theta)$, changing sign at a finite cutoff wavenumber $k_c(\alpha)$ where $\Delta'(\alpha, k_c) = 0$.

**Two-Fluid Hall/KAW + Electron-Inertia + Constant-$\omega_*(z_s)$ Closure with Free-Space Robin BCs**:
To model collisionless inner-layer reconnection across arbitrary guide fields $B_M(z)$ and density profiles $n_0(z)$, we adopt a 3-field two-fluid closure retaining ion vorticity with $n_0(z)$, electron inertia $d_e(z)^2 = d_{e1}^2/n_0(z)$, Hall/KAW coupling with compressibility factor $\kappa_c(z) \equiv 1 + B_M(z)^2/P_0(z)$, and **spatially constant** resonant-surface diamagnetic frequencies $\omega_{*i} = k v_{i0,L}(z_s)$ and $\omega_{*e} = k v_{e0,L}(z_s)$:
$$(\omega - \omega_{*i})\left[\frac{d}{dz}(n_0 \Phi') - k^2 n_0 \Phi\right] = -k\left[B_L(\psi'' - k^2\psi) - B_L''\psi\right],$$
$$(\omega - \omega_{*e})\left[\psi - \frac{d_{e1}^2}{n_0}(\psi'' - k^2\psi)\right] + k B_L \Phi - \frac{k d_{i1} B_L}{n_0} b_M = 0,$$
$$(\omega - \omega_{*i})\kappa_c(z) b_M + \frac{k d_{i1}}{n_0}\left[B_L(\psi'' - k^2\psi) - B_L''\psi\right] = 0.$$
Crucially, in the uniform asymptotic regions $|z| \ge Z_{\max}$ ($B_L'' \approx 0$, $n_0' \approx 0$), free-space perturbations decay exponentially as $e^{\mp k z}$, requiring **Robin outer boundary conditions**:
$$\psi'(z_s + Z_{\max}) + k\,\psi(z_s + Z_{\max}) = 0, \qquad \psi'(z_s - Z_{\max}) - k\,\psi(z_s - Z_{\max}) = 0$$
(and identically for $\Phi$). Imposing hard conducting walls $\psi(\pm Z_{\max}) = \Phi(\pm Z_{\max}) = 0$ at $Z_{\max} \sim 12$ severely corrupts low-$k$ ($k Z_{\max} \lesssim 2$) free-space tearing growth rates—suppressing the symmetric-sheet bisector mode ($k = 0.08$) and cutting off long-wavelength asymmetric modes—whereas eliminating the boundary nodes via the Robin relations on a sinh-Chebyshev grid (`Zmax = 22.0` for $k < 1.2$, analytical chain-rule $D_2$, row-equilibrated $L_{\rm vort}$, $k^2$-factored eigenvalue problem for $(\gamma_0/k)^2$, even $N$ placing a node at $z_s$, and Boyd $N$-drift filtering) reproduces unbounded large-box Dirichlet solutions (`Dir(Z = 120..200)`) to $\le 5.5\times 10^{-5}$ (Block 5d).

We explicitly note the physical limitations of this closure: (i) it replaces kinetic electron Landau damping, $\eta_e = d\ln T_e/d\ln n$ thermal forces, and finite-Larmor-radius ion kinetics by fluid inertia and $\kappa_c(z)$; (ii) evaluating $\omega_{*i}, \omega_{*e}$ as constants at $z_s$ ignores radial shear $\omega_*'(z_s)$ across the inner layer (allowing the $3M\times 3M$ complex system to reduce algebraically to the quadratic relation below); and (iii) two physically motivated fluid drift definitions exist for $v_{s0,L}(z_s)$:
- **`vlasov_fluid` drift** (equilibrium Vlasov species current velocity $v_{s0,L} = \sigma_s d_{i1} J_{s0,L}/n_0$): gives $\Delta\omega_*^{\rm vf} \equiv \omega_{*e} - \omega_{*i} = -k\frac{d_{i1}}{n_0(z_s) B_M(z_s)} P_0'(z_s)$.
- **`grad_beta` drift** (retaining compressible $\nabla B$ guiding-center drift $v_{s0,L}^{\rm gb} = \sigma_s d_{i1} (B_M/n_0) d(P_s/B^2)/dz$): gives $\Delta\omega_*^{\rm gb} = (1 + \beta(z_s))\Delta\omega_*^{\rm vf}$.

Because $\omega_{*i}, \omega_{*e}$ are constants in this closure, eliminating $\Phi$ and $b_M$ yields the algebraic dispersion relation in terms of the undrifted growth rate $\gamma_0(\alpha, k) > 0$:
$$\omega(\alpha, k) = \frac{\omega_{*e}(z_s) + \omega_{*i}(z_s)}{2} + i\,\operatorname{Re}\sqrt{\gamma_0(\alpha, k)^2 - \left(\frac{\Delta\omega_*(z_s, k)}{2}\right)^2}.$$
Two asymptotic regimes govern the competition between $\gamma_0(\alpha, k)$ and $\frac{1}{2}|\Delta\omega_*(\alpha, k)|$:
1. **Small-$\Delta'$ regime** ($\Delta' \delta_{\rm in} \ll 1$, moderate $k$): inner-layer integration gives
   $$\gamma_0(\alpha, k) \approx \frac{d_{e1} d_{i1}}{\pi} \frac{k B_L'(z_s)\Delta'(\alpha, k)}{n_0(z_s)^{3/2}\sqrt{1 + B_M(z_s)^2/P_0(z_s)}},$$
   whose $n_0(z_s)^{-3/2}$ factor strongly amplifies undrifted tearing on the low-density, strong-field side 1 ($z_s > 0$, $\alpha_{\rm tear}^{(0)} < \alpha_{\rm rate} < \theta/2$).
2. **Large-$\Delta'$ free-space limit ($k \to 0$) and Mass-Ratio Threshold**: As $k \to 0$ with $\Delta' \sim C/k \to \infty$, collisionless Hall/KAW tearing enters the large-$\Delta'$ regime where $\gamma_0(\alpha, k)$ becomes linear in $k$:
   $$\gamma_0(\alpha, k) \underset{k\to 0}{\sim} k\,v_{\rm tear}(\alpha), \qquad v_{\rm tear}(\alpha) \propto \left(\frac{m_e}{m_i}\right)^{1/6}\frac{d_{i1}}{L},$$
   which shares the same $d_{i1}/L$ thickness scaling as $\frac{1}{2}|\Delta v_*(\alpha)|$. Consequently, **off-$\alpha_P$ free-space breakthrough occurs whenever $v_{\rm tear}(\alpha) > \frac{1}{2}|\Delta v_*(\alpha)|$**—independent of $L/d_{i1}$, but sensitive to $(m_e/m_i)^{1/6}$ and the $(1+\beta)$ factor. At $b=0.4, \rho=10, \theta=90^\circ, L=3\,d_{i1}, \alpha=24^\circ$ (Block 5e), $v_{\rm tear}(100) = 1.481\times 10^{-2} > \frac{1}{2}|\Delta v_*^{\rm vf}| = 1.285\times 10^{-2} > v_{\rm tear}(1836) = 8.897\times 10^{-3}$ (ratio $1.665$ vs. $(1836/100)^{1/6} = 1.624$), while $\frac{1}{2}|\Delta v_*^{\rm gb}| = 3.388\times 10^{-2}$ exceeds both.

**Zero-Drift Pressure-Peak Identity and Free-Space Cutoff $k_c(\alpha_P)$**:
By 1D total pressure balance $P_0 + B^2/2 = P_{\rm tot}$, differentiating $\beta = 2P_0/B^2$ gives $d\beta/dz = (2/B^2)(1+\beta)dP_0/dz$. Consequently, **both** $\Delta\omega_*^{\rm vf}$ and $\Delta\omega_*^{\rm gb}$ vanish identically at the same interior pressure maximum $z_P \le 0$ and angle $\alpha_P = \theta/2 + \arctan(-B_x(z_P)/B_y(z_P)) \ge \theta/2$ (whenever $P_0(z)$ has an interior peak). Block 6 quantifies both $\Delta'(\alpha_P, k=0.1)$ and the free-space cutoff $k_c(\alpha_P)$: at high shear and asymmetry ($b \le 0.4, \theta \ge 120^\circ$ or $b \le 0.7, \theta = 150^\circ$), $k_c(\alpha_P)$ drops below $0.1$ (down to $k_c = 0.0317$ at $b = 0.4, \theta = 150^\circ$), restricting $\alpha_P$ tearing to ultra-long wavelengths ($k < 0.032$) with $\gamma_D(\alpha_P)$ suppressed by $10^3\text{--}10^4\times$ (and completely stabilized in any finite domain with $k_{\min} > k_c(\alpha_P)$). Combining this with the large-$\Delta'$ criterion produces the Table 1–2 behavior:
- Under `grad_beta`, $\frac{1}{2}|\Delta v_*^{\rm gb}| > v_{\rm tear}$ suppresses all off-$\alpha_P$ modes across all mass ratios ($m_i/m_e = 25, 100, 1836$), pinning every $\mathcal{E}$ benchmark to $\alpha_P$.
- Under `vlasov_fluid` at reduced $m_i/m_e = 100$, the three high-$\rho$ magnetopause benchmarks (`Mod-shear MP 90d`, `Subsolar MP 150d`, `Flank MP 60d`) satisfy $v_{\rm tear} > \frac{1}{2}|\Delta v_*^{\rm vf}|$ on side 1 and jump to low-$k$ side-1 breakthrough ($22.9^\circ, 51.6^\circ, 14.2^\circ$), whereas at realistic $m_i/m_e = 1836$, $(m_e/m_i)^{1/6}$ suppression returns them to $\alpha_P$ in full agreement with `grad_beta`.

---

### 4.7 Head-to-Head Comparison with the 3D PIC Simulation of Liu et al. (2018) and Narrowed Two-Stage Framework

Liu et al. (2018, `arXiv:1805.07774`, *J. Geophys. Res. Space Phys.* 123, 4908–4920, PMC6196328) performed a large-domain 3D kinetic PIC simulation (VPIC, primary grid $4{,}096 \times 4{,}096 \times 384$ cells with $200$ particles/cell, periodic in $x, y$ and conducting/reflecting in $z$, $m_i/m_e = 25$) of an asymmetric magnetopause current sheet with asymptotic parameters $b \approx 0.62$, $\rho = 3$, and shear $\theta = 82.9^\circ$ (in-plane reversal sector $\theta_{\rm box} \in [-56.3^\circ, +26.6^\circ]$, matching box-frame $\mathbf{B}_1 \propto (1.5, 1.0)$ and $\mathbf{B}_2 \propto (-0.5, 1.0)$ with $\sqrt{1.25/3.25} = 0.6202$ and $\arctan 1.5 + \arctan 0.5 = 82.88^\circ$). Crucially, their initial sheet differs from our $\mathcal{E}$ in three respects: (i) it is thinner ($L = 0.8\,d_i$, shifted to $z = 3\,d_i$); (ii) it uses a fluid-pressure-balanced asymmetric $\tanh$ magnetic profile with uniform total temperature $T_0 = T_i + T_e$ (fixing $\beta_1 = (1-b^2)/(\rho-1) = 0.3077$) rather than a $\Phi \equiv 0$ 4-population Vlasov equilibrium; and (iii) reconnection is initiated by a **localized finite-amplitude perturbation** in $(x, y)$ at the center of the domain rather than spontaneous 1D thermal noise. Their freely developing 3D X-line remains laminar and selects $\theta_{\rm box} \approx -13^\circ$, corresponding to $\alpha_{\rm PIC} \approx 43^\circ$ ($43.3^\circ$ from $\mathbf{B}_1$), matching the peak nonlinear reconnection rate of their companion rotated-plane 2D PIC runs.

Block 8 of `verify.py` directly compares our macroscopic criteria and free-space (Robin BC) linear two-fluid drift-tearing spectra across both our equilibrium $\mathcal{E}$ and two uniform-$T$ asymmetric $\tanh$ fluid profiles (one with constant box-frame $B_{y0}$, giving an interior pressure peak at $B_{x0} = 0 \implies \alpha_P = \arctan(1.5) = 56.31^\circ$, and one with monotonic density/pressure $n(z) = \frac{1+\rho}{2} + \frac{1-\rho}{2}\tanh(z/L)$ and $B_{y0}(z)$ from total pressure balance, which has $P_0'(z) < 0$ everywhere and **no** interior pressure peak):

**Table 3 — Liu et al. (2018) Comparison ($b = 0.62$, $\rho = 3$, $\theta = 82.9^\circ$, $m_i/m_e = 25$; 3D PIC $\alpha_{\rm PIC} \approx 43^\circ$, bisector $\theta/2 = 41.45^\circ$, $\alpha_{\rm rate} = 36.24^\circ$, $\alpha_{\rm out} = 34.70^\circ$, $\alpha_* = 49.52^\circ$)**:

| Initial Profile & Thickness | $\beta_1$ | Vlasov $\Phi\equiv 0$? | $\alpha_P$ | $\alpha_{\rm tear}^{(0)}$ ($\gamma_0$) | $\alpha_{\rm tear}^{\rm vf}$ ($\gamma_D^{\rm vf}, k$) | $\alpha_{\rm tear}^{\rm gb}$ ($\gamma_D^{\rm gb}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Our $\mathcal{E}$ ($L = 2.0\,d_{i1}$, $L_{\min} = 1.65$) | $0.500$ | **YES** (`qn=8e-16`) | $57.68^\circ$ | $25.43^\circ$ ($1.94\times 10^{-3}$) | $20.98^\circ$ ($3.83\times 10^{-4}, 0.033$) | $57.68^\circ$ ($1.02\times 10^{-4}$) |
| Our $\mathcal{E}$ ($L = 2.0\,d_{i1}$, $L_{\min} = 1.29$) | $0.308$ | **YES** (`qn=9e-16`) | $57.68^\circ$ | $25.43^\circ$ ($1.41\times 10^{-3}$) | $20.98^\circ$ ($2.50\times 10^{-4}, 0.026$) | $57.68^\circ$ ($9.35\times 10^{-5}$) |
| Our $\mathcal{E}$ ($L = 0.8\,d_{i1}$, $L_{\min} = 1.65$) | $0.500$ | NO (fluid scan) | $57.68^\circ$ | $24.48^\circ$ ($1.04\times 10^{-2}$) | $20.98^\circ$ ($2.36\times 10^{-3}, 0.076$) | $57.68^\circ$ ($5.38\times 10^{-4}$) |
| Our $\mathcal{E}$ ($L = 0.8\,d_{i1}$, $L_{\min} = 1.29$) | $0.308$ | NO (fluid scan) | $57.68^\circ$ | $25.43^\circ$ ($7.79\times 10^{-3}$) | $20.98^\circ$ ($1.56\times 10^{-3}, 0.065$) | $57.68^\circ$ ($4.95\times 10^{-4}$) |
| Uniform-$T$ $\tanh$, const $B_{y0}$ ($L = 2.0\,d_i$) | $0.308$ | NO (fluid) | $56.31^\circ$ | $44.77^\circ$ ($2.07\times 10^{-3}$) | $54.98^\circ$ ($1.96\times 10^{-3}, 0.308$) | $56.31^\circ$ ($1.95\times 10^{-3}$) |
| Uniform-$T$ $\tanh$, const $B_{y0}$ ($L = 0.8\,d_i$) | $0.308$ | NO (fluid) | $56.31^\circ$ | $36.41^\circ$ ($1.07\times 10^{-2}$) | $51.80^\circ$ ($9.66\times 10^{-3}, 0.374$) | $55.98^\circ$ ($9.45\times 10^{-3}$) |
| Uniform-$T$ $\tanh$, mono-$P$ ($L = 2.0\,d_i$) | $0.308$ | NO (fluid) | NONE | $19.69^\circ$ ($3.38\times 10^{-3}$) | $14.36^\circ$ ($1.60\times 10^{-3}, 0.098$) | $10.36^\circ$ ($8.52\times 10^{-4}$) |
| Uniform-$T$ $\tanh$, mono-$P$ ($L = 0.8\,d_i$) | $0.308$ | NO (fluid) | NONE | $26.54^\circ$ ($1.66\times 10^{-2}$) | $22.54^\circ$ ($8.20\times 10^{-3}, 0.170$) | $12.85^\circ$ ($3.35\times 10^{-3}$) |

Three clear conclusions emerge from Table 3:
1. **Why linear drift-tearing on $\mathcal{E}$ disagrees with Liu et al.'s $\approx 43^\circ$**: On Vlasov-valid $\mathcal{E}$ ($L = 2.0\,d_i, m_i/m_e = 25$) under free-space Robin BCs, linear drift-tearing brackets Liu et al.'s $43^\circ$ from opposite sides depending on the drift closure: `grad_beta` stays pinned at $\alpha_P = 57.68^\circ$ ($\approx 15^\circ$ above $\alpha_{\rm PIC}$, matching the hard-wall value of $\approx 58^\circ$), while the weaker `vlasov_fluid` drift allows long-wavelength ($k = 0.026\text{--}0.033$) side-1 breakthrough at $20.98^\circ$ ($\approx 22^\circ$ below $\alpha_{\rm PIC}$). Thinning $\mathcal{E}$ to Liu et al.'s $L = 0.8\,d_i$ scales growth rates up by $\sim 5\text{--}6\times$ while preserving the same $20.98^\circ$ vs. $57.68^\circ$ split (because both $v_{\rm tear}$ and $\Delta v_*$ scale as $d_{i1}/L$). Meanwhile, changing the initial profile topology from pressure-bumped ($\mathcal{E}$ or constant-$B_{y0}$ $\tanh$, $\alpha_P = 56.3^\circ\text{--}57.7^\circ$) to monotonic-pressure (`mono_P_unifT`, no $\alpha_P$) shifts linear onset down to $10.4^\circ\text{--}22.5^\circ$. Most fundamentally, Liu et al. (2018) seed reconnection with a localized finite-amplitude 3D perturbation and measure the **fully developed nonlinear laminar X-line**, not spontaneous 1D linear tearing onset.
2. **Comparison with our nonlinear macroscopic bracket**: Liu et al.'s selected $\alpha_{\rm PIC} \approx 43^\circ$ ($43.3^\circ$) falls squarely inside our diamagnetically modified macroscopic interval $[\alpha_{\rm rate}, \alpha_*] = [36.24^\circ, 49.52^\circ]$, $1.55^\circ\text{--}1.85^\circ$ above the bisector ($41.45^\circ$) and well above both bare $\alpha_{\rm rate} = 36.24^\circ$ and Swisdak–Drake $\alpha_{\rm out} = 34.70^\circ$. Within our heuristic $E_M^{\rm eff} = E_M(1 - \Lambda_*^2)$ model, $\alpha_{\rm rate}^{\rm eff}$ hits $43.0^\circ\text{--}43.3^\circ$ at $\Lambda_*(\theta/2) = 0.6756\text{--}0.6939$ ($\kappa_* = 0.9175\text{--}0.9424$), corresponding to $c_* = 1.40\text{--}1.44$ (at $L = 0.8\,d_i, \beta_1 = 0.308$), $c_* = 1.22\text{--}1.26$ (at $L = 0.8\,d_i, \beta_1 = 0.5$), or $c_* = 3.06\text{--}3.14$ (at $L = 2.0\,d_i, \beta_1 = 0.5$).
3. **Narrowed Scope of the Two-Stage Framework**: Because $c_*$ is an uncalibrated free constant (and because Liu et al.'s companion 2D nonlinear PIC rate curve itself peaks near $43^\circ$ due to kinetic/Hall/pressure-tensor physics beyond Cassak–Shay), our two-stage framework should **not** be claimed as a parameter-free predictive criterion. Rather, it is a **two-stage diagnostic and bounding framework**: (i) spontaneous linear onset in planar kinetic equilibria is controlled by local resonant-surface drift-tearing (sensitive to profile monotonicity, drift closure, outer boundary conditions, and mass ratio $m_i/m_e$); and (ii) fully developed nonlinear 3D reconnection consumes the initial local pressure bump and operates inside the macroscopic interval $[\alpha_{\rm rate}, \alpha_*]$ (capped within $\pm 15^\circ$ of $\theta/2$ for all asymmetries), with the specific angle inside $[\alpha_{\rm rate}, \alpha_*]$ requiring calibration of $c_*$ and nonlinear kinetic effects against 3D PIC simulations.

---

## Verification

All analytical theorems, Vlasov existence guards, 3D Gauss–Hermite velocity moments, near-bisector bounds, outer $\Delta'(\alpha, k)$ integrations, free-space Robin BC spectral two-fluid tearing eigenvalues (with Boyd $N$-drift filtering, two-grid convergence, and interior-$k$ assertions), and Liu et al. (2018) comparisons are independently reproduced and asserted in `verify.py` (Python 3, standard library + `numpy` + `scipy` only, deterministic, no network calls).

Summary of the 8 verification blocks in `verify.py` (all assertions pass with exit code `0` in `115.51 s`):
- **Block 1 (4-Population Vlasov–Maxwell Equilibrium, Existence Guard & 64-Point 3D Moments)**: Verified three kinetic regimes (unequal-temperature magnetopause $\tau_1=2, \tau_2=4, \tau_h=3$ at $L=10\,d_{i1} > 2.59$; high-shear MP $150^\circ$ at $L=50\,d_{i1} > 22.89$; extreme asymmetry $b=0.2, \rho=20, \theta=170^\circ$ at $L=125\,d_{i1} > 63.74$), achieving shooting errors $\le 1.2\times 10^{-15}$ ($B_x$) and $\le 2.1\times 10^{-11}$ ($B_y$), quasineutrality $\le 8.6\times 10^{-16}$, Ampère residuals $\le 1.4\times 10^{-13}$, pressure balance $\le 2.7\times 10^{-13}$, 1D3V Vlasov PDE residual $\le 5.7\times 10^{-11}$, and strict positivity $f_s > 0$ on a 5×5×5 velocity grid. Verified that invalid $L = 2.0\,d_{i1} \le L_{\min} = 2.24\,d_{i1}$ at $b=0.4, \rho=10, \theta=90^\circ$ raises `ValueError`, and checked $c_w = 0.50$ at $\theta = 150^\circ$ ($L_{\min} = 5.52\,d_{i1} > 2\,d_{i1}$).
- **Block 2 (Macroscopic Theorems 1–4)**: Verified unimodality and unique positive quartic roots across 378 $(b, \rho, \theta)$ configs (0 violations); max observed $|\delta_{\rm rate}| = 14.858846^\circ < 15^\circ$, $|\delta_*| = 14.952275^\circ < 15^\circ$; bisector conditions to $0.00\times 10^0$ rad; $O(\epsilon^3)$ perturbative expansions verified via $O(\epsilon^5)$ residual convergence.
- **Block 3 (Theorem 5)**: Verified $|\alpha_{\rm rate}^{\rm eff}(\kappa_{\rm cross}) - \theta/2| \le 1.15\times 10^{-8}$ rad at $\Lambda_*(\theta/2) = 1/\sqrt{3}$ across four asymmetric regimes, plus oblique survival windows and cutoff ratios.
- **Block 4 (Near-Bisector $|\alpha - \theta/2| \le 5^\circ$ Envelopes)**: Verified universal shear bounds $\theta \le 20.32^\circ$ and $\theta \ge 159.68^\circ$, and computed critical $b_c(\rho=1)$, $\rho_c(b=1)$, and $b_c(\rho = 1/b^2)$ thresholds across $\theta \in [20^\circ, 170^\circ]$.
- **Block 5 (Two-Fluid Hall/KAW Spectral Tearing Verification — Free-Space Robin BCs & All Vlasov-Valid)**: Verified Harris $\Delta'$ to $\le 2.07\times 10^{-4}$; Harris spectral convergence ($N=80\text{--}140$); small-$\Delta'$ Hall/KAW asymptotic matching ratios $0.99948, 0.99962, 0.99981$ at $B_g = 0, 1, 3$; Vlasov-valid asymmetric spectral convergence at $L = 3\,d_{i1}$ (`qn = 7.2e-16`, $N=110$ vs $130$, relative difference $7.09\times 10^{-9}$); Vlasov-valid $3M\times 3M$ vs $M\times M$ constant-$\omega_*(z_s)$ algebraic identity at $L = 3\,d_{i1}, \tau_1=2, \tau_2=4, \tau_h=3$ (`qn = 8.7e-16`, relative error $7.85\times 10^{-9}$ with $\omega = -0.0005063 + 0.0000538i$); marginal stability ($\Delta' = -0.9096 < 0 \implies \gamma_0 = 0$); free-space Robin BC agreement against `Dir(Z = 200)` (`Flank 60d`, relative error $3.60\times 10^{-6}$) and `Dir(Z = 120)` (`Liu18 E`, relative error $5.52\times 10^{-5}$); and the large-$\Delta'$ $k\to 0$ mass-ratio threshold (`v_tear(100)/v_tear(1836) = 1.665` vs. $18.36^{1/6} = 1.624$).
- **Block 6 ($\alpha_P \equiv \alpha_\beta$ Identity & Free-Space Cutoff $k_c(\alpha_P)$)**: Verified $|z_P - z_\beta| \le 1.8\times 10^{-14}$ across all 20 $(b, \theta)$ pairs and mapped both $\Delta'(\alpha_P, 0.1)$ and the free-space cutoff $k_c(\alpha_P)$ down to $k_c = 0.0265$.
- **Block 7A & 7B (Vlasov-Verified Kinetic Benchmarks vs. Thin-Sheet Fluid-Profile Scans)**: Reproduced Tables 1 and 2, asserting 64-point 3D Vlasov moment consistency (`qn < 1e-14`, $f_i, f_e > 0$) on every Block 7A kinetic benchmark (both $m_i/m_e = 100$ and realistic $m_i/m_e = 1836$, with zero asymptotic fallbacks), two-grid spectral convergence (`rel < 5e-3`) on every bare and drifted peak (`vlasov_fluid` and `grad_beta`), and strict interior-$k$ maxima ($0.00018 < k < 6.0$), while flagging every Block 7B run explicitly as `Vlasov = NO` ($L \le L_{\min}$).
- **Block 8 (Liu et al. 2018 Quantitative Comparison)**: Reproduced Table 3, macroscopic brackets, implied $c_*$ values for $43.0^\circ\text{--}43.3^\circ$, Vlasov-valid checks at $L = 2.0\,d_{i1}$ (`qn <= 9e-16`), fluid-profile thinning to $L = 0.8\,d_{i1}$, and two-grid converged interior-peak spectra on both pressure-bumped (`const_By_unifT`) and monotonic-pressure (`mono_P_unifT`) uniform-$T$ asymmetric $\tanh$ profiles.

Verbatim output of `python3 verify.py`:

```text
================================================================================================
PC-002650 STANDALONE VERIFICATION SUITE (REVISED)
================================================================================================

[BLOCK 1] 4-Population Vlasov-Maxwell Equilibrium, Existence Guard & 3D Velocity Moments
  Magnetopause (tau1=2, tau2=4) : L= 10.0 > Lmin= 2.59 | Ph=(0.25444,0.03856) By0=0.46896 | shoot=(2.2e-16,1.3e-12) | qn=7.3e-16 J=(5.3e-15,3.2e-15) P=2.7e-13 Vl=3.4e-11
  High-shear MP (th=150)        : L= 50.0 > Lmin=22.89 | Ph=(0.46711,0.07444) By0=0.17165 | shoot=(1.2e-15,6.6e-12) | qn=8.6e-16 J=(2.3e-14,1.8e-14) P=4.7e-14 Vl=5.7e-11
  Extreme asymm (b=0.2, th=170) : L=125.0 > Lmin=63.74 | Ph=(0.49810,0.01953) By0=0.04196 | shoot=(1.7e-16,2.1e-11) | qn=8.5e-16 J=(1.4e-13,1.9e-14) P=8.3e-14 Vl=5.1e-11
  Existence guard verified: b=0.4,rho=10,th=90 at L=2.0 d_i raises ValueError (A_w/di1=0.4455 <= 0.5000, L_min=2.24 d_i).
  High-shear cw sensitivity (b=0.4,rho=10,th=150): default cw=0.1206 => L_min=22.89 d_i; cw=0.50 => L_min=5.52 d_i (still > 2 d_i).

[BLOCK 2] Macroscopic Quartics, Uniqueness, Bisector Conditions, Bounds & Expansions
  Unimodality & Descartes uniqueness verified across 378 (b,rho,theta) configs (0 violations).
  Max observed |delta_rate| = 14.858846 deg (< 15 deg), |delta_star| = 14.952275 deg (< 15 deg).
  Max bound violations (rate, out, star) = (-1.09e-04, 2.22e-16, -7.33e-05).
  Exact bisector conditions (rho=b^2 for rate/star; rho=1 for out): max |delta| = 0.00e+00 rad.
  3rd-order (ln b, ln rho) O(eps^5) coeffs at th=90, eps=1e-01: rate=-0.01959, out=-0.02042, star=+0.33279
  3rd-order (ln b, ln rho) O(eps^5) coeffs at th=90, eps=1e-02: rate=-0.01965, out=-0.02037, star=+0.33798

[BLOCK 3] Universal Lambda*(theta/2) = 1/sqrt(3) Theorem & Oblique Diamagnetic Survival Windows
  Universal Lambda*(theta/2) = 1/sqrt(3) bisector crossing verified: max |a_eff - th/2| = 1.15e-08 rad.
  Subsolar MP (150d)    : bis=75.0 | rate=70.22 out=71.37 eff(.8)=77.69 eff(1.0)=79.86 star=79.94 | win(1.0)=[75.00,84.89] | kc*/kcb=1.0078 kc*/kcr=1.0308
  Mod-shear MP (90d)    : bis=45.0 | rate=36.33 out=36.23 eff(.8)=49.90 eff(1.0)=54.54 star=56.21 | win(1.0)=[45.00,66.85] | kc*/kcb=1.0684 kc*/kcr=1.2344
  Low-shear Flank (45d) : bis=22.5 | rate=16.93 out=15.06 eff(.8)=25.66 eff(1.0)=28.71 star=30.96 | win(1.0)=[22.50,37.89] | kc*/kcb=1.1318 kc*/kcr=1.4015
  Strong asymm (90d)    : bis=45.0 | rate=34.52 out=38.55 eff(.8)=50.33 eff(1.0)=55.28 star=57.66 | win(1.0)=[45.00,69.48] | kc*/kcb=1.0911 kc*/kcr=1.3452

[BLOCK 4] Near-Bisector (|alpha - theta/2| <= 5 deg) Phase Envelopes
  Universal all-(b,rho) <=5 deg shear window for rate & star: theta <= 20.32 deg or theta >= 159.68 deg.
  theta | max|d_r| | b_c(r=1) r b_c(r=1) * | r_c(b=1) r r_c(b=1) o r_c(b=1) * | b_c(r=1/b2) r b_c(r=1/b2) o
     20 |    4.92d |        ALL        ALL |        ALL      9.385        ALL |           ALL           ALL
     30 |    7.24d |     0.0915     0.3550 |        ALL      4.264        ALL |        0.2059           ALL
     45 |   10.35d |     0.2222     0.5240 |        ALL      2.729      5.039 |        0.4319        0.5695
     60 |   12.83d |     0.3150     0.5802 |     57.119      2.260      3.480 |        0.5400        0.6437
     90 |   15.00d |     0.4065     0.5774 |      9.746      2.028      3.432 |        0.6254        0.6827
    120 |   12.83d |     0.3864     0.4730 |     13.902      2.301      6.372 |        0.6060        0.6143
    150 |    7.24d |     0.1720     0.1889 |        ALL      5.326        ALL |        0.3435           ALL
    165 |    3.72d |        ALL        ALL |        ALL        ALL        ALL |           ALL           ALL
    170 |    2.49d |        ALL        ALL |        ALL        ALL        ALL |           ALL           ALL

[BLOCK 5] Linear Oblique Two-Fluid Hall/KAW Tearing Solver Verification (Vlasov-Valid)
  Harris Delta' (k=0.2): num=9.59960781, exact=9.60000000, rel_err=4.09e-05
  Harris Delta' (k=0.5): num=2.99964995, exact=3.00000000, rel_err=1.17e-04
  Harris Delta' (k=0.7): num=1.45684084, exact=1.45714286, rel_err=2.07e-04
  Harris spectral conv (Bg=1, k=0.5, di=0.2, mi/me=100): N80=0.0013502813, N100=0.0013502939, N120=0.0013502945, N140=0.0013502945
  Small-Delta' Hall/KAW match (Bg=0.0, k=0.85): num=1.76569618e-04, asymp=1.76661987e-04, ratio=0.99948
  Small-Delta' Hall/KAW match (Bg=1.0, k=0.85): num=1.24870859e-04, asymp=1.24918889e-04, ratio=0.99962
  Small-Delta' Hall/KAW match (Bg=3.0, k=0.85): num=8.83141936e-05, asymp=8.83309934e-05, ratio=0.99981
  Asymmetric spectral conv (b=0.4,rho=10,th=90,L=3d_i [qn=7.2e-16],a=45,k=0.3): N110=0.0000618735, N130=0.0000618735, rel=7.09e-09
  3Mx3M vs MxM constant-omega* identity (b=0.8,rho=2,th=90,tau=2/4/3,L=3d_i [qn=8.7e-16],a=57.64d,k=0.15): 3M=-0.0005063+0.0000538j, quad=-0.0005063+0.0000538j, rel_err=7.85e-09
  Marginal stability check (L=3d_i, a=65 deg, k=0.4): Delta'=-0.9096 < 0 => gamma0=0.0e+00 (exact 0).
  Free-space Robin BC check (Flank 60d, a=16.2d, k=0.03): Rob(Z16)=4.395759e-04, Rob(Z24)=4.395968e-04, Dir(Z200)=4.395952e-04 (rel=3.60e-06)
  Free-space Robin BC check (Liu18 E, a=21.5d, k=0.04):   Rob(Z16)=8.150614e-04, Rob(Z24)=8.150674e-04, Dir(Z120)=8.150224e-04 (rel=5.52e-05)
  Large-Delta' k->0 threshold (Mod-shear MP L=3d_i, a=24d): v_tear(100)=1.4813e-02 > 0.5|dv_vf|=1.2850e-02 > v_tear(1836)=8.8968e-03 (ratio=1.665 vs 18.36^(1/6)=1.624); 0.5|dv_gb|=3.3883e-02

[BLOCK 6] Zero-Drift Surface alpha_P == alpha_beta & Free-Space Cutoff k_c(alpha_P)
     b theta |     z_P  alpha_P  delta_P |  |zP-zB| | Dp(aP,0.1)  k_c(aP) | Band at k=0.1
   0.9    45 |  -0.649   29.81d   +7.31d |  2.8e-15 |    +4.4760   0.4409 | BROAD (k_c>0.1)
   0.9    90 |  -0.330   54.24d   +9.24d |  2.2e-16 |    +4.4225   0.4465 | BROAD (k_c>0.1)
   0.9   120 |  -0.188   69.18d   +9.18d |  1.1e-15 |    +4.0333   0.3881 | BROAD (k_c>0.1)
   0.9   150 |  -0.087   84.15d   +9.15d |  1.8e-14 |    +3.3146   0.2811 | BROAD (k_c>0.1)
   0.7    45 |  -0.909   31.87d   +9.37d |  1.1e-16 |    +3.0428   0.3177 | BROAD (k_c>0.1)
   0.7    90 |  -0.575   59.96d  +14.96d |  1.5e-14 |    +2.9839   0.3045 | BROAD (k_c>0.1)
   0.7   120 |  -0.325   74.93d  +14.93d |  1.1e-16 |    +1.7339   0.1826 | BROAD (k_c>0.1)
   0.7   150 |  -0.150   89.92d  +14.92d |  1.7e-16 |    -0.7669   0.0817 | LONG-WAVE ONLY (k_c<0.1)
   0.5    45 |  -1.177   33.24d  +10.74d |  0.0e+00 |    +1.7119   0.2266 | BROAD (k_c>0.1)
   0.5    90 |  -0.791   63.53d  +18.53d |  1.1e-16 |    +1.7253   0.2181 | BROAD (k_c>0.1)
   0.5   120 |  -0.445   78.62d  +18.62d |  5.6e-17 |    +0.1503   0.1063 | BROAD (k_c>0.1)
   0.5   150 |  -0.205   93.65d  +18.65d |  0.0e+00 |    -3.0973   0.0409 | LONG-WAVE ONLY (k_c<0.1)
   0.4    45 |  -1.382   34.10d  +11.60d |  2.2e-16 |    +1.1170   0.1878 | BROAD (k_c>0.1)
   0.4    90 |  -0.945   65.60d  +20.60d |  1.1e-16 |    +1.2431   0.1918 | BROAD (k_c>0.1)
   0.4   120 |  -0.530   80.79d  +20.79d |  1.1e-16 |    -0.2805   0.0876 | LONG-WAVE ONLY (k_c<0.1)
   0.4   150 |  -0.243   95.86d  +20.86d |  0.0e+00 |    -3.4515   0.0317 | LONG-WAVE ONLY (k_c<0.1)
   0.3    45 |  -1.707   35.36d  +12.86d |  4.4e-16 |    +0.5909   0.1517 | BROAD (k_c>0.1)
   0.3    90 |  -1.181   68.48d  +23.48d |  6.2e-15 |    +0.9149   0.1798 | BROAD (k_c>0.1)
   0.3   120 |  -0.657   83.84d  +23.84d |  0.0e+00 |    -0.3848   0.0795 | LONG-WAVE ONLY (k_c<0.1)
   0.3   150 |  -0.300   98.96d  +23.96d |  0.0e+00 |    -3.0940   0.0265 | LONG-WAVE ONLY (k_c<0.1)

[BLOCK 7A] Vlasov-Verified Kinetic Benchmarks (ALL L/di1 > L_min, beta1=0.5, mi/me=100)
  Benchmark               | L/di  Lmin      qn |  bis  rate   out  star | tear0       (g0,k0) | tD_vf        (gD_vf,k) | tD_gb  (gD_gb) |    aP
  Symmetric 90d           |  2.0  1.57 8.0e-16 | 45.0  45.0  45.0  45.0 |  45.0 3.36e-04 0.08 |  45.0 3.36e-04 0.0764 |  45.0 3.36e-04 |  45.0
  Mild asymm 90d          |  2.5  1.75 7.4e-16 | 45.0  41.8  40.3  50.0 |  26.4 3.46e-04 0.24 |  57.8 9.66e-05 0.0437 |  57.8 9.66e-05 |  57.8
  Equal-n (rho=1) 90d     |  4.5  3.31 8.1e-16 | 45.0  41.1  45.0  51.1 |  31.7 7.52e-04 0.69 |  63.5 3.33e-05 0.0204 |  63.5 3.33e-05 |  63.5
  Equal-vA (rho=b^2) 90d  |  9.0  6.63 8.0e-16 | 45.0  45.0  54.5  45.0 |  32.7 3.09e-04 0.69 |  63.5 6.10e-05 0.0204 |  63.5 6.10e-05 |  63.5
  Mod-shear MP 90d        |  3.0  2.24 7.2e-16 | 45.0  36.3  36.2  56.2 |  29.1 1.09e-03 0.69 |  22.9 3.27e-05 0.0071 |  65.6 1.61e-06 |  65.6
  Subsolar MP 150d        | 30.0 22.89 8.6e-16 | 75.0  70.2  71.4  79.9 |  58.1 1.69e-04 2.85 |  51.6 1.50e-06 0.0023 |  95.9 1.89e-08 |  95.9
  Flank MP 60d            |  2.0  1.54 9.4e-16 | 30.0  24.3  22.3  39.2 |  18.9 1.45e-03 0.60 |  14.2 1.97e-04 0.0259 |  43.8 1.03e-05 |  43.8
  Opposite dens 90d       | 10.0  7.41 8.6e-16 | 45.0  45.6  56.0  44.1 |  32.7 2.63e-04 0.69 |  63.5 6.78e-05 0.0204 |  63.5 6.78e-05 |  63.5

  Vlasov-verified realistic mass-ratio checks (mi/me = 1836, L/di1 > L_min):
  Mild asymm 90d     (L= 2.5d_i, qn=7.4e-16): tear0= 26.4d (g0=8.102e-05,k=0.24,rel=2.0e-04) | tD_vf= 57.8d (gD=2.364e-05,k=0.0221,rel=3.1e-06) | tD_gb= 57.8d (2.364e-05) | aP= 57.8d
  Mod-shear MP 90d   (L= 3.0d_i, qn=7.2e-16): tear0= 26.4d (g0=2.613e-04,k=0.60,rel=1.0e-08) | tD_vf= 65.6d (gD=3.883e-07,k=0.0060,rel=1.8e-03) | tD_gb= 65.6d (3.883e-07) | aP= 65.6d
  Subsolar MP 150d   (L=30.0d_i, qn=8.6e-16): tear0= 58.1d (g0=3.942e-05,k=2.85,rel=4.5e-09) | tD_vf= 95.9d (gD=4.501e-09,k=0.0006,rel=2.3e-03) | tD_gb= 95.9d (4.501e-09) | aP= 95.9d

[BLOCK 7B] Thin-Sheet Fluid-Pressure-Profile Scans (L=2 d_i, mi/me=100 & L=1 d_i, mi/me=1836)
  NOTE: Rows marked Vlasov=NO violate A_w/di1 > sqrt(2 max T_i) and are fluid-profile scans ONLY (no Phi=0 Vlasov f_s).
  Profile                 | L/di  Lmin Vl? | tear0       (g0,k0) | tD_vf        (gD_vf,k) | tD_gb  (gD_gb) |    aP
  Equal-n (rho=1) 90d     |  2.0  3.31  NO |  31.7 3.68e-03 0.69 |  63.5 1.54e-04 0.0329 |  63.5 1.54e-04 |  63.5
  Equal-vA (rho=b^2) 90d  |  2.0  6.63  NO |  32.7 5.92e-03 0.69 |  63.5 9.80e-04 0.0473 |  63.5 9.80e-04 |  63.5
  Mod-shear MP 90d        |  2.0  2.24  NO |  27.7 2.47e-03 0.69 |  22.9 7.06e-05 0.0102 |  65.6 3.55e-06 |  65.6
  Subsolar MP 150d        |  2.0 22.89  NO |  56.8 2.72e-02 3.35 |  52.8 7.27e-04 0.1164 |  95.9 3.36e-06 |  95.9
  Opposite dens 90d       |  2.0  7.41  NO |  32.7 6.22e-03 0.69 |  63.5 1.30e-03 0.0556 |  63.5 1.30e-03 |  63.5
  Mod-shear MP 90d (1836) |  1.0  2.24  NO |  29.1 2.29e-03 0.69 |  65.6 3.39e-06 0.0120 |  65.6 3.39e-06 |  65.6
  Subsolar MP 150d (1836) |  1.0 22.89  NO |  58.1 3.02e-02 3.35 |  95.9 3.36e-06 0.0044 |  95.9 3.36e-06 |  95.9

[BLOCK 8] Quantitative Comparison with 3D PIC Run of Liu et al. (2018, arXiv:1805.07774)
  Asymptotic (b=0.62, rho=3.0, theta=82.9 deg, PIC ~43 deg [theta_box ~ -13 deg in [-56.3, +26.6] deg]):
    Macroscopic: bis=41.45d | rate=36.24d | out=34.70d | star=49.52d
    EM_eff match at 43.0d: Lambda*(th/2)=0.6756, kappa_*=0.9175 => c_* = 1.40 (L=0.8,beta1=0.31) | 1.22 (L=0.8,beta1=0.5) | 3.06 (L=2.0,beta1=0.5)
    EM_eff match at 43.3d: Lambda*(th/2)=0.6939, kappa_*=0.9424 => c_* = 1.44 (L=0.8,beta1=0.31) | 1.26 (L=0.8,beta1=0.5) | 3.14 (L=2.0,beta1=0.5)
  Linear two-fluid drift-tearing on our family E (b=0.62, rho=3, theta=82.9d, mi/me=25):
    E(beta1=0.500, L=2.0d_i, Lmin=1.65, Vl(8e-16)): tear0=25.43d (1.94e-03) | tD_vf=20.98d (3.83e-04,k=0.033) | tD_gb=57.68d (1.02e-04) | aP=57.68d
    E(beta1=0.308, L=2.0d_i, Lmin=1.29, Vl(9e-16)): tear0=25.43d (1.41e-03) | tD_vf=20.98d (2.50e-04,k=0.026) | tD_gb=57.68d (9.35e-05) | aP=57.68d
    E(beta1=0.500, L=0.8d_i, Lmin=1.65, FLUID  ): tear0=24.48d (1.04e-02) | tD_vf=20.98d (2.36e-03,k=0.076) | tD_gb=57.68d (5.38e-04) | aP=57.68d
    E(beta1=0.308, L=0.8d_i, Lmin=1.29, FLUID  ): tear0=25.43d (7.79e-03) | tD_vf=20.98d (1.56e-03,k=0.065) | tD_gb=57.68d (4.95e-04) | aP=57.68d
  Linear two-fluid drift-tearing on asymmetric uniform-T tanh profiles (b=0.6202, rho=3, theta=82.88d, beta1=0.308, mi/me=25):
    const_By_unifT (L=2.0d_i, aP=56.31d): tear0=44.77d (2.07e-03) | tD_vf=54.98d (1.96e-03,k=0.308) | tD_gb=56.31d (1.95e-03,k=0.302)
    const_By_unifT (L=0.8d_i, aP=56.31d): tear0=36.41d (1.07e-02) | tD_vf=51.80d (9.66e-03,k=0.374) | tD_gb=55.98d (9.45e-03,k=0.381)
    mono_P_unifT   (L=2.0d_i, aP= NONE ): tear0=19.69d (3.38e-03) | tD_vf=14.36d (1.60e-03,k=0.098) | tD_gb=10.36d (8.52e-04,k=0.065)
    mono_P_unifT   (L=0.8d_i, aP= NONE ): tear0=26.54d (1.66e-02) | tD_vf=22.54d (8.20e-03,k=0.170) | tD_gb=12.85d (3.35e-03,k=0.100)

================================================================================================
ALL CHECKS PASSED SUCCESSFULLY in 115.51 s.
================================================================================================
```

---

## Sources

1. Liu, Y.-H., Hesse, M., Genestreti, K., Nakamura, R., Burch, J. L., Cassak, P. A., Bessho, N., Drake, J. F., Swisdak, M., et al. (2025). *"Ohm's Law, the Reconnection Rate, and Energy Conversion in Collisionless Magnetic Reconnection."* *Space Science Reviews*, **221**, 16. <https://arxiv.org/abs/2406.00875> | <https://pmc.ncbi.nlm.nih.gov/articles/PMC11811489/> (Sec. 3.8.1 and Fig. 25b).
2. Liu, Y.-H., Hesse, M., Li, T. C., Kuznetsova, M., & Le, A. (2018). *"Orientation and Stability of Asymmetric Magnetic Reconnection X Line."* *Journal of Geophysical Research: Space Physics*, **123**(6), 4908–4920. <https://doi.org/10.1029/2018JA025410> | <https://arxiv.org/abs/1805.07774> | <https://pmc.ncbi.nlm.nih.gov/articles/PMC6196328/> (Abstract, Sec. 2, and Sec. 5).
3. Swisdak, M., & Drake, J. F. (2007). *"Orientation of the reconnection X-line."* *Geophysical Research Letters*, **34**, L11106. <https://doi.org/10.1029/2007GL029815> | <https://arxiv.org/abs/0704.2758>.
4. Cassak, P. A., & Shay, M. A. (2007). *"Scaling of asymmetric magnetic reconnection: General theory and collisional simulations."* *Physics of Plasmas*, **14**, 102114. <https://doi.org/10.1063/1.2795630>.
5. Swisdak, M., Rogers, B. N., Drake, J. F., & Shay, M. A. (2003). *"Diamagnetic suppression of component magnetic reconnection at the magnetopause."* *Journal of Geophysical Research*, **108**(A5), 1218. <https://doi.org/10.1029/2002JA009726>.
6. Swisdak, M., Opher, M., Drake, J. F., & Alouani Bibi, F. (2010). *"The Vector Direction of the Interstellar Magnetic Field Outside the Heliosphere."* *The Astrophysical Journal*, **710**(2), 1769. <https://doi.org/10.1088/0004-637X/710/2/1769>.
7. Schreier, R., Swisdak, M., Drake, J. F., & Cassak, P. A. (2010). *"Three-dimensional simulations of the orientation and structure of reconnection X-lines."* *Physics of Plasmas*, **17**(11), 110704. <https://doi.org/10.1063/1.3494218>.
8. Belmont, G., Aunai, N., & Smets, R. (2012). *"Kinetic equilibrium for an asymmetric tangential layer."* *Physics of Plasmas*, **19**(2), 022108. <https://doi.org/10.1063/1.3685707>.
9. Hesse, M., Aunai, N., Zenitani, S., Kuznetsova, M., & Birn, J. (2013). *"Aspects of collisionless magnetic reconnection in asymmetric systems."* *Physics of Plasmas*, **20**, 061210. <https://doi.org/10.1063/1.4811467>.
10. Liu, Y.-H., Hesse, M., & Kuznetsova, M. M. (2015). *"Orientation of x lines in asymmetric magnetic reconnection—Mass ratio dependency."* *Journal of Geophysical Research: Space Physics*, **120**(9), 7331–7341. <https://doi.org/10.1002/2015JA021324> | <https://arxiv.org/abs/1504.03300>.
11. Aunai, N., Hesse, M., Lavraud, B., Dargent, J., & Smets, R. (2016). *"Orientation of the X-line in asymmetric magnetic reconnection."* *Journal of Plasma Physics*, **82**(4), 535820401. <https://doi.org/10.1017/S0022377816000647>.
12. Physics Commons Problem PC-002650, *Orientation angle of the reconnection X-line in asymmetric sheared magnetic fields*, <https://openrsi.foundation/openrsi-physics/#commons/p/PC-2650>.

---

## Comparison with known results

Several published simulation and analytical studies directly test X-line orientation selection in asymmetric sheared current sheets:
- **Macroscopic criteria**: Swisdak & Drake (2007) proposed maximizing the hybrid Alfvén outflow speed $v_{A,\rm out}(\alpha)$ derived from Cassak & Shay (2007); Hesse et al. (2013) argued that maximizing the available reconnecting magnetic energy selects the bisection angle $\theta/2$; and Swisdak et al. (2003, 2010) and Liu et al. (2025, Sec. 3.8.1) showed how cross-layer $\Delta\beta$ diamagnetic drifts couple directly to the shear angle and X-line orientation via the guide field $B_M$. Our Theorems 1–5 supply a unified closed-form characterization of these macroscopic criteria—proving quartic uniqueness, showing that $\alpha_{\rm rate}$ and $\alpha_*$ are universally capped at $15^\circ$ from $\theta/2$ (and equal $\theta/2$ iff $\rho = b^2$), whereas $\alpha_{\rm out}$ equals $\theta/2$ iff $\rho = 1$ and can exceed $15^\circ$ at extreme density ratios, and quantifying the $|\alpha - \theta/2| \le 5^\circ$ shear–asymmetry boundaries.
- **Published 3D and rotated-2D simulations**: Contrary to any suggestion that no 3D simulation tests X-line angle selection, 3D Hall-MHD simulations (Schreier et al. 2010), 2D hybrid rotated-plane scans (Aunai et al. 2016, finding peak rates near the bisector), and 3D kinetic PIC simulations (Liu et al. 2015, 2018) directly probe which angle a plasma selects. In particular, Liu et al. (2018) demonstrated in a large $4{,}096 \times 4{,}096 \times 384$-cell VPIC simulation ($200$ particles/cell, $b = 0.62, \rho = 3, \theta = 82.9^\circ, m_i/m_e = 25, L = 0.8\,d_i$, localized 3D perturbation) that the freely developing X-line remains laminar and aligns at $\theta_{\rm box} \approx -13^\circ$ ($\alpha_{\rm PIC} \approx 43^\circ$ from $\mathbf{B}_1$), tracking the angle of maximum nonlinear 2D reconnection rate rather than bare $\alpha_{\rm out} = 34.70^\circ$ or bare Cassak–Shay $\alpha_{\rm rate} = 36.24^\circ$, while forcing a non-optimal orientation in a narrow periodic box radiates secondary oblique tearing modes.
- **Kinetic equilibria, mass-ratio dependence, and what remains open**: Whereas Belmont et al. (2012) developed 1D kinetic equilibria for asymmetric tangential layers allowing a self-consistent ambipolar electric potential $\Phi(z) \neq 0$, our 4-population family $\mathcal{E}$ provides an explicit $\Phi \equiv 0$ equilibrium with verified 3D velocity moments above the threshold $L/d_{i1} > L_{\min}/d_{i1}$ (while proving that thinner high-shear layers lie outside the $\Phi \equiv 0$ family). Under free-space Robin outer BCs, our linear two-fluid drift-tearing analysis reveals a mass-ratio-dependent large-$\Delta'$ ($k \to 0$) threshold $v_{\rm tear} \propto (m_e/m_i)^{1/6}(d_{i1}/L)$ versus $\frac{1}{2}|\Delta v_*|$ (connecting directly to the mass-ratio sensitivity reported by Liu et al. 2015): on $\mathcal{E}$ at $b=0.62, \rho=3, \theta=82.9^\circ, m_i/m_e=25$, linear onset splits between $20.98^\circ$ (`vlasov_fluid`) and $57.68^\circ$ (`grad_beta`), missing Liu et al.'s nonlinear 3D X-line ($\sim 43^\circ$) by $15^\circ\text{--}22^\circ$ on either side, while our nonlinear $E_M^{\rm eff}$ model brackets $43^\circ$ within $[\alpha_{\rm rate}, \alpha_*] = [36.24^\circ, 49.52^\circ]$ only up to the uncalibrated free constant $c_*$. Systematic 3D kinetic PIC simulations initialized on verified asymmetric Vlasov equilibria in high-asymmetry, high-$\Delta\beta$ regimes (such as the Table 1 benchmarks where $\alpha_{\rm rate}, \alpha_{\rm out}, \alpha_*, \alpha_P$ diverge by $17.5^\circ\text{--}29.4^\circ$, and up to $38.5^\circ\text{--}44.3^\circ$ including side-1 bare/drifted tearing) remain necessary to calibrate $c_*$ and establish a parameter-free predictive law.
