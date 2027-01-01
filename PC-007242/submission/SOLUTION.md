# Solution to PC-007242 (PC-7242): Absence of a Common Magnetic Crossover Scale in the Large-$N$ 2D Yukawa–SYK Strange Metal

## Result

**The holographic coincidence of Ahn et al. (`arXiv:2611.22985`) fails in the microscopic large-$N$ two-dimensional Yukawa–Sachdev–Ye–Kitaev (2D-YSYK) strange metal.** For weak perpendicular magnetic fields ($B \to 0$) at fixed coupling, the thermodynamic crossover temperature $T_{\mathrm{th}}(B)$ (defined from a fractional departure $\delta_{\mathrm{th}}$ of the entropy $S(T,B)$ or $C_V(T,B)/T$ from its $B=0$ temperature law) and the transport crossover temperature $T_{\mathrm{tr}}(B)$ (defined from a fractional departure $\delta_{\mathrm{tr}}$ of $\rho_{xx}(T,B)$ or $B\cot\Theta_H(T,B)$ from its $B \to 0$ temperature law) **scale differently with $B$**, and their ratio vanishes logarithmically as $B \to 0$:

$$
\frac{T_{\mathrm{th}}(B)}{T_{\mathrm{tr}}(B)}
= \frac{X_*(\delta_{\mathrm{th}})\,u_*(\delta_{\mathrm{tr}})}{2\pi^2}\,\frac{\Gamma_{\mathrm{tr}}(T_{\mathrm{tr}})/T_{\mathrm{tr}}}{\mathcal{Z}(T_{\mathrm{th}})}
\;\sim\; \frac{X_*(\delta_{\mathrm{th}})\,u_*(\delta_{\mathrm{tr}})}{\pi}\,\frac{\ln\ln(a_0/\omega_c)}{\ln(\Lambda_b/\omega_c)}
\;\longrightarrow\; 0 \qquad (B \to 0).
$$

Here $\omega_c = eB/(2\pi\hbar^2\mathcal{N}_0) \propto B$ is the cyclotron frequency (with $\mathcal{N}_0$ the Fermi-level density of states per spin and flavor), $a_0 = \pi s_f \mathcal{N}_0^2 g'^2$ is the boson Landau-damping scale, $\Lambda_b = c^2\Lambda_q^2/(\pi a_0)$ is the boson ultraviolet energy scale, $\lambda = \mathcal{N}_0 g'^2/(4\pi c^2)$ is the dimensionless Yukawa coupling, and $u_*(\delta_{\mathrm{tr}})$, $X_*(\delta_{\mathrm{th}})$ are $\mathcal{O}(1)$ threshold constants independent of $B$.

Concretely, in the clean-potential ($v = 0$) quantum-critical large-$N$ 2D-YSYK model on a generic (anisotropic/lattice) smooth Fermi surface—such as the 2D square lattice $\varepsilon_{\mathbf{k}} = -2t(\cos k_x + \cos k_y)$ away from the Van Hove point—with fixed-length or $\phi^4$-stabilized thermal boson mass $\Delta(T)^2 \simeq \pi a_0 T\, W_0(y/\pi)/y \sim \pi a_0 T \frac{\ln\ln(a_0/T)}{\ln(a_0/T)}$ ($y = \ln\frac{a_0 e^{\gamma_E}}{2\pi T}$):

1. **Transport crossover scale (semiclassical orbital magnetotransport, $k=0$):** For any chosen threshold $0 < \delta_{\mathrm{tr}} < |\mathrm{sat}_{\rho/H}|$ below the Fermi-surface geometric magnetoresistance/Hall-angle saturation limit, both $\rho_{xx}$ and $B\cot\Theta_H$ depart from their $B \to 0$ laws when $\omega_c / \Gamma_{\mathrm{tr}}(T) = u_*(\delta_{\mathrm{tr}})$, where the real-axis scattering rate $\Gamma_{\mathrm{tr}}(T) \sim 2\pi\lambda T \ln\ln(a_0/T)$ is completely insensitive to the logarithmically diverging marginal-Fermi-liquid (MFL) effective mass $m^*(T)/m \sim \lambda\ln(\Lambda_b/T)$:
   $$
   T_{\mathrm{tr}}(B) \simeq \frac{\omega_c}{2\pi\lambda\,u_*(\delta_{\mathrm{tr}})\,\ln\!\left(\frac{2}{\pi}\frac{\ln(a_0/\omega_c)}{\ln\ln(a_0/\omega_c)}\right)} \propto \frac{B}{\ln\ln(1/B)}.
   $$
   (In the fixed-ratio critical-boson regime $\Delta(T)^2 = c_\Delta a_0 T$ where $\rho_{xx}(T,0)$ is strictly $T$-linear, $T_{\mathrm{tr}}(B) \propto B$ strictly without any $\ln\ln$ factor.)
2. **Thermodynamic crossover scale (quantum Landau-level quantization / Lifshitz–Kosevich, $k=1$):** Smooth ($k=0$) orbital Landau diamagnetism and Zeeman Pauli paramagnetism produce only $\Delta_{\mathrm{sm}} S/S_0 \propto \frac{\omega_c^2}{E_F T}\frac{\ln\ln(a_0/T)}{\ln^2(a_0/T)}$, reaching $\delta_{\mathrm{th}}$ only at $T_{\mathrm{sm}} \propto B^2 \ln\ln(1/B)/\ln^2(1/B)$; smooth $B^2$-detuning of the quantum critical point enters only at $T_{\mathrm{det}} \propto B^2/\ln(1/B)$. Consequently, $S(T,B)$ and $C_V(T,B)/T$ first depart from their $B=0$ MFL laws at the de Haas–van Alphen (dHvA) quantization scale $X(T,B) = 2\pi^2 T \mathcal{Z}(T)/\omega_c = X_*(\delta_{\mathrm{th}})$, where the Matsubara mass-renormalization factor $\mathcal{Z}(T) = 1 + \lambda\ln(c^2\Lambda_q^2/\Delta(T)^2) \sim \lambda\ln(\Lambda_b/T)$ **retains** the full MFL effective-mass logarithm:
   $$
   T_{\mathrm{th}}(B) \simeq \frac{X_*(\delta_{\mathrm{th}})\,\omega_c}{2\pi^2\lambda\,\ln(\Lambda_b/\omega_c)} \propto \frac{B}{\ln(1/B)}.
   $$
3. **Planckian-ratio control and fraction-threshold discontinuity:** The scale ratio $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B)$ is directly proportional to the effective Planckian dissipation ratio $\alpha_{\mathrm{Pl}}(T) = \frac{\hbar}{k_B T \tau_{\mathrm{tr}}^*(T)} = \frac{\Gamma_{\mathrm{tr}}(T)}{T\,m^*(T)/m} \sim \frac{2\pi\ln\ln(a_0/T)}{\ln(\Lambda_b/T)} \to 0$. Moreover, raising $\delta_{\mathrm{tr}}$ above the semiclassical saturation bound $|\mathrm{sat}_{\rho/H}|$ causes $T_{\mathrm{tr}}(B)$ to jump discontinuously from the semiclassical scale $\propto B/\ln\ln(1/B)$ to the Shubnikov–de Haas (SdH, $k=1$) scale $\propto B/\ln(1/B)$, so changing the chosen fraction alters the $B$-scaling law itself rather than merely a constant.
4. **No $B^{2/3}$ scaling, fate of the intermediate-$T$ superlinear-$\cot\Theta_H$ window, and complete $B \to 0$ classification:** Unlike the holographic $T_{\min} \propto B^{2/3}\log^{1/3}(1/B)$, every weak-$B$ magnetic crossover in large-$N$ 2D-YSYK scales linearly in $B$ up to logarithmic factors (or quadratically in $B$ for smooth diamagnetism/QCP-detuning). In particular, the intermediate-temperature superlinear-$\cot\Theta_H$ window ($0.1t \lesssim T \lesssim t$) of Valentinis et al. (`arXiv:2511.01030`) terminates on cooling at the $B$-independent band-structure scale $T_{\mathrm{cr}} \sim |\mu|/2$ already present in the $B \to 0$ law $[B\cot\Theta_H]_0(T)$, so $T_{\mathrm{cr}}$ is **not** $T_{\mathrm{tr}}(B)$; deriving the true $\mathcal{O}(B^2)$ field-induced departure from $[B\cot\Theta_H]_0(T)$ and $\rho_{xx}(T,0)$ across this window (Section 3.1) shows that both vanish uniformly as $\mathcal{O}((eBt)^2/\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})^2) \to 0$ as $B \to 0$, so weak fields never end the superlinear window and the true $T_{\mathrm{tr}}(B)$ always lies below $|\mu|/2$ in the low-$T$ MFL regime ($T_{\mathrm{tr}}(B) \propto B/\ln\ln(1/B)$, item 1). In the presence of finite potential disorder $v \neq 0$ (`arXiv:2203.04990`), weak fields $\omega_c \ll \Gamma_{\mathrm{el}} = 2\pi\mathcal{N}_0 v^2$ end neither law. Only on a fine-tuned strictly isotropic parabolic band ($\varepsilon_{\mathbf{k}} = k^2/2m$, $v = 0$, where $\cot\Theta_H \propto \rho_{xx}$ has no superlinear law) does the $k=0$ magnetoresistance saturate below any fixed $\delta_{\mathrm{tr}} > 0$ as $T \to 0$, pushing $T_{\mathrm{tr}}(B)$ onto the $k=1$ SdH scale $\propto B/\ln(1/B)$ so that $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B)$ approaches a $B$-independent constant on the oscillation envelope; any nonzero Fermi-surface anisotropy destroys this fine-tuned coincidence for $\delta_{\mathrm{tr}} < |\mathrm{sat}_{\rho/H}|$.

## Claim

full solution

## Which open part

This resolves the open question posed in Physics Commons problem PC-007242 (PC-7242) and raised in the Discussion of Ahn et al. (`arXiv:2611.22985`):

> *For weak fields, is the ratio $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B)$ independent of $B$, so that changing the chosen fractions only changes a constant? Or do the two temperatures vary differently with $B$? If the field ends only one of the two laws, the coincidence fails.*

Prior literature computed 2D-YSYK magnetotransport only to $\mathcal{O}(B^1)$ on the square lattice (`arXiv:2511.01030`), analyzed semiclassical off-shell transport without finite-$B$ thermodynamics in an SYK-island MFL (`arXiv:1712.05026`), or analyzed Landau-level cyclotron resonance and LDOS oscillations on a parabolic band without deriving or comparing $T_{\mathrm{tr}}(B)$ and $T_{\mathrm{th}}(B)$ for $\rho_{xx}$, $\cot\Theta_H$, $S$, and $C_V/T$ (`arXiv:2308.01956`). Here we derive both $T_{\mathrm{tr}}(B)$ and $T_{\mathrm{th}}(B)$ directly from the large-$N$ 2D-YSYK Schwinger–Dyson, Luttinger–Ward, and Kubo equations across all weak-field regimes of the model (including the exact $\mathcal{O}(B^2)$ and all-orders semiclassical field-induced departure across the intermediate-$T$ square-lattice superlinear-$\cot\Theta_H$ window), and verify every asymptotic law, coefficient, and nonlinear backreaction term numerically.

## Derivation

### 1. Large-$N$ 2D-YSYK Model in a Perpendicular Magnetic Field

We consider the standard large-$N$ two-dimensional Yukawa–SYK model of $N$ flavors of spinful ($s_f = 2$) fermions $\psi_{i\sigma}(\mathbf{r})$ coupled to $N$ flavors of real electrically neutral scalar bosons $\phi_\ell(\mathbf{r})$ by spatially random complex Yukawa interactions $g'_{ij\ell}(\mathbf{r})$ and optional spatially random potential disorder $v_{ij}(\mathbf{r})$ (`arXiv:2103.08615`, `arXiv:2203.04990`, `arXiv:2308.01956`, `arXiv:2406.07608`, `arXiv:2511.01030`):

$$
\mathcal{S} = \int d\tau \int d^2\mathbf{r}\left\{
\sum_{i=1}^N \sum_{\sigma=\uparrow,\downarrow} \psi_{i\sigma}^\dagger \!\left[\partial_\tau + \varepsilon(-i\nabla - e\mathbf{A}) - \mu - \sigma h\right]\!\psi_{i\sigma}
+ \frac{1}{2}\sum_{\ell=1}^N \phi_\ell\!\left(-\partial_\tau^2 - c^2\nabla^2 + m_{b,0}^2\right)\!\phi_\ell
+ \mathcal{L}_{\mathrm{int}}[\phi]
\right\}
$$
$$
+ \int d\tau \int d^2\mathbf{r}\left[
\frac{1}{N}\sum_{i,j,\ell=1}^N \sum_\sigma g'_{ij\ell}(\mathbf{r})\,\psi_{i\sigma}^\dagger \psi_{j\sigma}\phi_\ell
+ \frac{1}{\sqrt{N}}\sum_{i,j=1}^N \sum_\sigma v_{ij}(\mathbf{r})\,\psi_{i\sigma}^\dagger \psi_{j\sigma}
\right],
$$

where $\nabla \times \mathbf{A} = B\hat{\mathbf{z}}$, $h = \frac{1}{2} g_s \mu_B B$ is the Zeeman energy, and disorder averages satisfy $\overline{g'_{ij\ell}(\mathbf{r}) g'^*_{i'j'\ell'}(\mathbf{r}')} = g'^2 \delta(\mathbf{r}-\mathbf{r}')\delta_{ii'}\delta_{jj'}\delta_{\ell\ell'}$ (complex $g'$ suppresses pairing so the normal strange-metal phase extends to $T \to 0$) and $\overline{v_{ij}(\mathbf{r}) v^*_{i'j'}(\mathbf{r}')} = v^2 \delta(\mathbf{r}-\mathbf{r}')\delta_{ii'}\delta_{jj'}$. To stabilize a genuine $T=0$ quantum critical point (QCP) against the first-order condensation instability of the unstabilized $m_{b,0}^2$ action (`arXiv:2103.08615` Sec. II.A; `arXiv:2511.01030` App. A.3), the boson sector carries either the standard large-$N$ fixed-length constraint $D(\tau=0,\mathbf{r}=0) = \gamma^{-1}$ (`arXiv:2103.08615` Sec. VIII, Eq. (8.13)) or a quartic scalar self-interaction $\frac{u}{4N}(\sum_\ell \phi_\ell^2)^2$ (cf. `arXiv:2406.07608`).

In the $N \to \infty$ saddle-point limit, spatial disorder averaging makes both the fermion self-energy $\Sigma_\sigma(i\omega_n)$ and boson polarization $\Pi(i\Omega_m)$ strictly spatially local (`arXiv:2308.01956` Sec. II):

$$
\Sigma_\sigma(i\omega_n) = v^2 G_{\mathrm{loc},\sigma}(i\omega_n; B) + g'^2 T\sum_{\Omega_m} G_{\mathrm{loc},\sigma}(i\omega_n - i\Omega_m; B)\,D_{\mathrm{loc}}(i\Omega_m; B),
$$
$$
\Pi(i\Omega_m; B) = -g'^2 T\sum_{\omega_n}\sum_\sigma G_{\mathrm{loc},\sigma}(i\omega_n; B)\,G_{\mathrm{loc},\sigma}(i\omega_n + i\Omega_m; B),
$$
$$
G_{\mathrm{loc},\sigma}(i\omega_n; B) = \mathrm{Tr}_{\mathrm{orb}}\!\left[\frac{1}{i\omega_n + \mu + \sigma h - \Sigma_\sigma(i\omega_n) - H_{\mathrm{orb}}(\mathbf{A})}\right]_{\mathbf{r},\mathbf{r}},
\qquad
D_{\mathrm{loc}}(i\Omega_m; B) = \int_{|\mathbf{q}|<\Lambda_q}\frac{d^2q}{(2\pi)^2}\frac{1}{\Omega_m^2 + c^2 q^2 + \Delta^2 - \bar{\Pi}(i\Omega_m; B)},
$$

where $\bar{\Pi}(i\Omega_m; B) \equiv \Pi(i\Omega_m; B) - \Pi(0; B)$ and $\Delta(T,B)^2$ is determined by $T\sum_{\Omega_m} D_{\mathrm{loc}}(i\Omega_m; B) = \gamma_c^{-1}$ (fixed-length QCP) or $\Delta^2 = m_{b,0}^2 - \Pi(0;T,B) + \frac{u}{2} D_{\mathrm{loc}}(\tau=0;T,B)$ ($\phi^4$ QCP). In both cases the saddle point is stationary with respect to the Luttinger–Ward grand potential density $\Omega/(NV)$:

$$
\frac{\Omega}{NV} = -T\sum_{\omega_n,\sigma}\left[\frac{1}{V}\mathrm{Tr}_{\mathrm{orb}}\ln\!\left(H_{\mathrm{orb}}(\mathbf{A}) - \mu - \sigma h - i\omega_n + \Sigma_\sigma\right) + \Sigma_\sigma G_{\mathrm{loc},\sigma}\right]
+ \frac{T}{2}\sum_{\Omega_m}\int_{|\mathbf{q}|<\Lambda_q}\frac{d^2q}{(2\pi)^2}\ln\!\left(\Omega_m^2 + c^2 q^2 + \Delta^2 - \bar{\Pi}\right) - \frac{\Delta^2 + \Pi(0)}{2\gamma_c},
$$

where the interaction functional $\Phi_{\mathrm{LW}} = \frac{1}{2} T\sum_{\Omega_m}\Pi(i\Omega_m)D_{\mathrm{loc}}(i\Omega_m) + \frac{v^2}{2} T\sum_{\omega_n,\sigma} G_{\mathrm{loc},\sigma}^2$ cancels identically against the $+\frac{1}{2} T\sum \Pi D$ term at the saddle point (with $-\frac{v^2}{2}T\sum G_{\mathrm{loc}}^2$ included when $v \neq 0$).

### 2. Closed-Form Analytic Continuation: Real-Axis Scattering Rate vs. Matsubara Effective Mass

At $B = 0$ and $v = 0$ (clean potential), for a smooth Fermi surface with finite Fermi-level density of states $\mathcal{N}_0$, the $z=2$ Landau-damped polarization is $\bar{\Pi}(i\Omega_m) = -a_0 |\Omega_m|$ with $a_0 = \pi s_f \mathcal{N}_0^2 g'^2$, and the fixed-length critical boson mass satisfies Esterlis et al. (`arXiv:2103.08615`, Sec. VIII Eq. (8.20) and App. B Eq. (B.9)):

$$
\Delta(T)^2 \simeq \pi a_0 T\,\frac{W_0(y/\pi)}{y} \;\sim\; \pi a_0 T\,\frac{\ln\ln(a_0/T)}{\ln(a_0/T)}, \qquad y = \ln\!\left(\frac{a_0 e^{\gamma_E}}{2\pi T}\right),
$$

with $W_0$ the principal Lambert-$W$ branch. The Matsubara fermion self-energy for $\omega_n = (2n+1)\pi T > 0$ reduces to the finite sum (`arXiv:2103.08615`, Sec. VIII Eq. (8.21))

$$
\Sigma(i\omega_n, T) = -i\pi\lambda T\left[\ln\!\left(\frac{c^2\Lambda_q^2}{\Delta(T)^2}\right) + 2\sum_{m=1}^{n}\ln\!\left(\frac{\Omega_m^2 + a_0\Omega_m + c^2\Lambda_q^2}{\Omega_m^2 + a_0\Omega_m + \Delta(T)^2}\right)\right], \qquad \lambda = \frac{\mathcal{N}_0 g'^2}{4\pi c^2}.
$$

Factoring the two quadratics $\Omega_m^2 + a_0\Omega_m + A = (2\pi T)^2(m + r_{+,A})(m + r_{-,A})$ with $r_{\pm,A} = \frac{a_0 \pm \sqrt{a_0^2 - 4A}}{4\pi T}$ and using $\sum_{m=1}^n \ln(m+r) = \ln\Gamma(n+1+r) - \ln\Gamma(1+r)$ with $n+1 = \frac{1}{2} + \frac{\omega_n}{2\pi T}$, the unique Carlsonian analytic continuation ($i\omega_n \to z$, $\mathrm{Im}\,z > 0$, $u(z) = \frac{1}{2} - \frac{iz}{2\pi T}$) is closed-form:

$$
\Sigma^R(z, T) = -i\pi\lambda T\left[\ln\!\left(\frac{c^2\Lambda_q^2}{\Delta(T)^2}\right) + 2\sum_{\sigma=\pm}\ln\frac{\Gamma(u(z) + r_{\sigma,\Lambda})\,\Gamma(1 + r_{\sigma,\Delta})}{\Gamma(1 + r_{\sigma,\Lambda})\,\Gamma(u(z) + r_{\sigma,\Delta})}\right],
$$

where $r_{\pm,\Lambda} = r_{\pm, c^2\Lambda_q^2}$ and $r_{\pm,\Delta} = r_{\pm,\Delta^2}$. Evaluating this single closed-form expression in three limits exposes the fundamental separation between transport and thermodynamics:

1. **First Matsubara frequency ($z = i\omega_0 = i\pi T$, controlling quantum thermodynamics and zero-field entropy):** Here $u(i\pi T) = 1$, so the $\ln\Gamma$ sum vanishes identically, giving
   $$
   \tilde{\omega}_0(T) = \omega_0 - \mathrm{Im}\,\Sigma(i\omega_0, T) = \pi T\,\mathcal{Z}(T), \qquad
   \mathcal{Z}(T) = 1 + \lambda\ln\!\left(\frac{c^2\Lambda_q^2}{\Delta(T)^2}\right) \;\simeq\; \lambda\ln\!\left(\frac{\Lambda_b}{T}\frac{\ln(a_0/T)}{\ln\ln(a_0/T)}\right) \;\sim\; \lambda\ln\!\left(\frac{\Lambda_b}{T}\right).
   $$
   In the $B = 0$ free energy (`arXiv:2103.08615`, Sec. VIII Eqs. (8.28)–(8.29) and App. B.5), combining the free-fermion $F_1 = -\frac{\pi^2}{6}s_f\mathcal{N}_0 T^2$ with the singular $z=2$ boson contribution $F_2(T) - F_2(0) \simeq -\frac{a_0 T^2}{24 c^2}\ln(c^2\Lambda_q^2/\Delta(T)^2)$ using the identity $\frac{a_0}{24 c^2} = \frac{\pi^2}{6} s_f \mathcal{N}_0 \lambda$ yields the unified form
   $$
   \frac{\Omega_0(T) - \Omega_0(0)}{NV} \simeq -\frac{\pi^2}{6} s_f \mathcal{N}_0 T^2 \mathcal{Z}(T), \qquad
   \frac{S_0(T)}{NV} \simeq \frac{\pi^2}{3} s_f \mathcal{N}_0 T \mathcal{Z}(T), \qquad
   \frac{C_{V,0}(T)}{NVT} \simeq \frac{\pi^2}{3} s_f \mathcal{N}_0 \mathcal{Z}(T).
   $$
2. **Real-axis effective mass ($z = \omega \to 0$, $\mathrm{Re}\,\Sigma^R$):** Differentiating $\Sigma^R(z,T)$ at $z=0$ ($u = \frac{1}{2}$) and taking $T \ll a_0, c\Lambda_q$ ($|r_{\pm,\Lambda}|, r_{+,\Delta} \gg 1$, $r_{-,\Delta} \simeq \frac{\Delta^2}{2\pi a_0 T} \ll 1$, $\psi(\frac{1}{2}) = -\gamma_E - 2\ln 2$) yields
   $$
   \frac{m^*(T)}{m} = 1 - \left.\frac{\partial\,\mathrm{Re}\,\Sigma^R(\omega,T)}{\partial\omega}\right|_{\omega=0}
   = 1 + \lambda\left[\ln\!\left(\frac{c^2\Lambda_q^2}{2\pi a_0 T}\right) + \gamma_E + 2\ln 2 + \mathcal{O}(r_{-,\Delta})\right] \;\sim\; \lambda\ln\!\left(\frac{\Lambda_b}{T}\right).
   $$
3. **Real-axis transport scattering rate ($z = \omega = xT \in \mathbb{R}$, $\mathrm{Im}\,\Sigma^R$):** Because $\mathrm{Re}(u(\omega) - 1) = -\frac{1}{2}$, Stirling's asymptotic $\ln\frac{\Gamma(u+R)}{\Gamma(1+R)} = (u-1)\ln R + \mathcal{O}(R^{-1})$ applied to the three large roots ($r_{+,\Lambda}, r_{-,\Lambda}, r_{+,\Delta}$) produces $-\ln\frac{c^2\Lambda_q^2}{(2\pi T)^2} + \ln\frac{a_0}{2\pi T}$, which **cancels $\ln(c^2\Lambda_q^2)$ identically**. Applying Euler's reflection formula $|\Gamma(\frac{1}{2} - \frac{ix}{2\pi})|^2 = \frac{\pi}{\cosh(x/2)}$ to the remaining small root $r_{-,\Delta} \to 0$ gives
   $$
   \Gamma(\omega, T) = -2\,\mathrm{Im}\,\Sigma^R(\omega, T) = 2\pi\lambda T\left[L_1(T) + \ln\cosh\!\left(\frac{\omega}{2T}\right) + \mathcal{O}\!\left(\frac{\Delta(T)^2}{a_0 T}\right)\right],
   $$
   $$
   L_1(T) \equiv \ln\!\left(\frac{2 a_0 T}{\Delta(T)^2}\right) \;\simeq\; \ln\!\left(\frac{2}{\pi}\frac{\ln(a_0/T)}{\ln\ln(a_0/T)}\right) \;\sim\; \ln\ln\!\left(\frac{a_0}{T}\right).
   $$

Thus $\Gamma(\omega, T)/T \sim 2\pi\lambda\ln\ln(a_0/T)$ is completely independent of the UV cutoff $\Lambda_q$ and grows only double-logarithmically, whereas $\mathcal{Z}(T) \sim m^*(T)/m \sim \lambda\ln(\Lambda_b/T)$ grows logarithmically. Consequently, the effective Planckian dissipation ratio vanishes as $T \to 0$:
$$
\alpha_{\mathrm{Pl}}(T) \equiv \frac{\Gamma_{\mathrm{tr}}(T)}{T\,m^*(T)/m} \;\sim\; \frac{2\pi\ln\ln(a_0/T)}{\ln(\Lambda_b/T)} \;\longrightarrow\; 0.
$$

### 3. Finite-$B$ Magnetotransport and $T_{\mathrm{tr}}(B)$

Because the spatially random Yukawa coupling $g'_{ij\ell}(\mathbf{r})$ is $\delta$-correlated in space, both Maki–Thompson and Aslamazov–Larkin vertex corrections to the Kubo current–current correlator vanish **identically at all magnetic fields $B$** (`arXiv:2308.01956`, Sec. II.F.2–3, Eqs. (2.46)–(2.48)): under spatial inversion $\mathbf{r} \to -\mathbf{r}$ (a $C_2$ rotation in 2D), the perpendicular magnetic field $\mathbf{B} = B\hat{\mathbf{z}}$ is invariant while the current operator inverts $\mathbf{J} \to -\mathbf{J}$, forcing every vertex-insertion bubble with local disorder lines to vanish. This holds identically for both continuum Landau levels and the 2D square-lattice Hofstadter Hamiltonian.

In the low-temperature ($T \ll E_F, |\mu|/2$) semiclassical ($k = 0$) regime before Landau-level oscillations turn on ($\omega_c \ll E_F$), evaluating the zero-vertex-correction Kubo–Bastin bubble with local self-energy $\Sigma^R(\omega, T)$ reduces to the off-shell Chambers tube integral (`arXiv:1712.05026` Sec. IV.A Eq. (4.11), generalized to arbitrary $C_4$-symmetric Fermi-surface geometry):

$$
\sigma_{xx}(T, B) + i\sigma_{xy}(T, B) = \frac{e^2 s_f \mathcal{N}_0}{2}\int_{-\infty}^{\infty} d\omega\,\big(-n_F'(\omega)\big)\sum_{m \equiv 1\,(\mathrm{mod}\,4)}\frac{|v_m|^2}{\Gamma(\omega, T) - i m \omega_c},
$$

where $v_m = \frac{1}{T_{\mathrm{orb}}}\int_0^{T_{\mathrm{orb}}} [v_x(t) + i v_y(t)] e^{-im\phi_c(t)} dt$ are the cyclotron-angle Fourier harmonics of the Fermi-contour velocity ($v_m \in \mathbb{R}$ by $C_4$ and reflection symmetry, with $\omega_c = eB / m_{\mathrm{cyc}}$ and $m_{\mathrm{cyc}} = 2\pi\hbar^2\mathcal{N}_0$). Crucially, $\mathrm{Re}\,\Sigma^R(\omega, T)$—and hence the diverging effective mass $m^*(T)/m \sim \lambda\ln(\Lambda_b/T)$—**drops out identically** of the DC semiclassical conductivity (`arXiv:1712.05026` Sec. IV.A, `arXiv:2308.01956`), because the frequency derivative $\partial_\omega \mathrm{Re}\,\Sigma^R$ cancels between the quasiparticle residue $Z$ in the Green's functions and the renormalized cyclotron frequency $\omega_c^* = Z\omega_c$ and scattering rate $\Gamma^* = Z\Gamma$.

Defining the Fermi-contour harmonic moments $S_p \equiv \sum_{m \equiv 1\,(\mathrm{mod}\,4)} m^p |v_m|^2$ and dimensionless Kohler variable $u \equiv \omega_c / \Gamma_{\mathrm{tr}}(T)$ (with $\Gamma_{\mathrm{tr}}(T) = \langle \Gamma(\omega,T)^{-1}\rangle^{-1}$), inverting the conductivity tensor gives $\rho_{xx} = \sigma_{xx}/(\sigma_{xx}^2 + \sigma_{xy}^2)$ and $B\cot\Theta_H = B\sigma_{xx}/\sigma_{xy}$:

- **Small-$u$ expansion ($u \ll 1$):**
  $$
  \frac{\rho_{xx}(T,B) - \rho_{xx}(T,0)}{\rho_{xx}(T,0)} = c_{\rho,\mathrm{lat}}\,u^2 + \mathcal{O}(u^4), \qquad c_{\rho,\mathrm{lat}} = \frac{S_2}{S_0} - \left(\frac{S_1}{S_0}\right)^2 > 0,
  $$
  $$
  \frac{B\cot\Theta_H(T,B) - [B\cot\Theta_H]_0(T)}{[B\cot\Theta_H]_0(T)} = c_{H,\mathrm{lat}}\,u^2 + \mathcal{O}(u^4), \qquad c_{H,\mathrm{lat}} = \frac{S_3}{S_1} - \frac{S_2}{S_0},
  $$
  up to small $\mathcal{O}(L_1^{-2})$ MFL frequency-dispersion corrections.
- **Large-$u$ semiclassical saturation ($u \gg 1$, before $k=1$ SdH):** Because $\sigma_{xx} \simeq \frac{e^2 s_f \mathcal{N}_0 S_{-2}}{2\omega_c^2}\langle\Gamma\rangle$ and $\sigma_{xy} \simeq \frac{e^2 s_f \mathcal{N}_0 S_{-1}}{2\omega_c}$, the lattice-geometry and MFL frequency-dispersion saturations factorize identically:
  $$
  \frac{\rho_{xx}(u\to\infty)}{\rho_{xx}(0)} = \left(1 + \mathrm{sat}_{\rho,\mathrm{lat}}\right)\!\left(1 + \mathrm{sat}_{\rho,\mathrm{MFL}}(T)\right), \qquad
  \mathrm{sat}_{\rho,\mathrm{lat}} = \frac{S_0 S_{-2}}{S_{-1}^2} - 1 > 0, \qquad
  \mathrm{sat}_{\rho,\mathrm{MFL}}(T) = \langle\Gamma\rangle\langle\Gamma^{-1}\rangle - 1,
  $$
  and $\mathrm{sat}_{H,\mathrm{lat}} = \frac{S_1 S_{-2}}{S_0 S_{-1}} - 1$.

For any generic anisotropic Fermi surface ($v_m \neq 0$ for some $m \neq 1$, so $c_{\rho,\mathrm{lat}}, \mathrm{sat}_{\rho,\mathrm{lat}} > 0$) and any chosen fraction $0 < \delta_{\mathrm{tr}} < |\mathrm{sat}_{\rho/H,\mathrm{lat}}|$, the departure condition $|\Delta\rho_{xx}/\rho_{xx}| = \delta_{\mathrm{tr}}$ or $|\Delta(B\cot\Theta_H)/(B\cot\Theta_H)| = \delta_{\mathrm{tr}}$ fixes a $B$-independent root $u = u_*(\delta_{\mathrm{tr}}) = \mathcal{O}(1)$ (for small $\delta_{\mathrm{tr}}$, $u_* \simeq \sqrt{\delta_{\mathrm{tr}}/|c_{\mathrm{lat}}|}$), giving

$$
\Gamma_{\mathrm{tr}}(T_{\mathrm{tr}}) = \frac{\omega_c}{u_*(\delta_{\mathrm{tr}})} \quad\Longrightarrow\quad
T_{\mathrm{tr}}(B) \simeq \frac{\omega_c}{2\pi\lambda\,u_*(\delta_{\mathrm{tr}})\,\ln\!\left(\frac{2}{\pi}\frac{\ln(a_0/\omega_c)}{\ln\ln(a_0/\omega_c)}\right)} \propto \frac{B}{\ln\ln(1/B)}.
$$

Defining $T_{\mathrm{tr}}(B)$ instead via the local logarithmic derivative $\left|\frac{d\ln\rho_{xx}(T,B)}{d\ln T} - \frac{d\ln\rho_{xx}(T,0)}{d\ln T}\right| = \Delta n$ yields $\left|-u F'_\rho(u)/F_\rho(u)\right| = \Delta n$, which again fixes $u = u_{*,n}(\Delta n) = \mathcal{O}(1)$ and the **same** $B/\ln\ln(1/B)$ scaling. Conversely, if $\delta_{\mathrm{tr}}$ is chosen **above** the semiclassical saturation limit $|\mathrm{sat}_{\rho/H,\mathrm{lat}}|$ (as $B \to 0$, $\mathrm{sat}_{\rho,\mathrm{MFL}}(T) \to 0$), the $k=0$ departure never reaches $\delta_{\mathrm{tr}}$, so $T_{\mathrm{tr}}(B)$ drops discontinuously to the $k=1$ Shubnikov–de Haas scale derived in Section 5 below ($\propto B/\ln(1/B)$).

#### 3.1. Field-Induced Departure in the Intermediate-$T$ Square-Lattice Superlinear-$\cot\Theta_H$ Window (`arXiv:2511.01030`)

In Valentinis et al. (`arXiv:2511.01030`, Sec. III.B & App. I.2), the nearest-neighbor square lattice $\varepsilon_{\mathbf{k}} = -2t(\cos k_x + \cos k_y)$ at fixed chemical potential $\mu < 0$ (or fixed density $n < 0.5$) exhibits a superlinear $B \to 0$ inverse Hall angle $[B\cot\Theta_H]_0(T) \propto T^\alpha$ ($1 < \alpha \lesssim 1.45$) concomitant with $T$-linear $\rho_{xx}(T,0)$ in an intermediate, **$B$-independent** temperature window $T_{\mathrm{cr}} \lesssim T \lesssim T_{\mathrm{cl}}$ ($T_{\mathrm{cr}} \sim |\mu|/2 \sim 0.1t$, $T_{\mathrm{cl}} \sim t$). Because $T_{\mathrm{cr}} \sim |\mu|/2$ is already a feature of the $B \to 0$ curve $[B\cot\Theta_H]_0(T)$—where thermal smearing across the Van Hove energy $\epsilon = 0$ mixes electron-like ($\epsilon < 0$) and hole-like ($\epsilon > 0$) shells of opposite Hall sign—it is **not** $T_{\mathrm{tr}}(B)$. We now derive the true **field-induced** departure from $[B\cot\Theta_H]_0(T)$ and $\rho_{xx}(T,0)$ inside this window and test whether it can apply as $B \to 0$.

For weak-to-moderate coupling ($\Gamma \ll t$, where the superlinear window is strongest), generalizing the Chambers integral over all energy shells $\epsilon \in (-4t, 4t)$ gives (verified directly against exact finite-$T$ Hofstadter Kubo–Bastin diagonalization in Module 8):

$$
\sigma_{xx}(T, B) + i\sigma_{xy}(T, B) = \frac{e^2 s_f}{2}\int_{-4t}^{4t} d\epsilon\,\big(-n_F'(\epsilon - \mu)\big)\,\mathcal{N}_0(\epsilon)\sum_{m \equiv 1\,(\mathrm{mod}\,4)}\frac{|v_m(\epsilon)|^2}{\Gamma(\epsilon - \mu, T) + i\,\mathrm{sgn}(\epsilon)\,m\,\omega_c(\epsilon)},
$$

where $\omega_c(\epsilon) = eB/m_{\mathrm{cyc}}(\epsilon)$ with $m_{\mathrm{cyc}}(\epsilon) = 2\pi\hbar^2\mathcal{N}_0(\epsilon)$ (for $\epsilon < 0$, $\mathrm{sgn}(\epsilon) = -1$ gives electron-like cyclotron orbits; for $\epsilon > 0$, $\mathrm{sgn}(\epsilon) = +1$ gives opposite hole-like orbits). Expanding in weak $B$ yields

$$
\sigma_{xx}(T, B) = s_f e^2\left[\mathcal{I}_0(T) - (eB)^2 \mathcal{I}_2(T) + \mathcal{O}(B^4)\right], \qquad
\frac{\sigma_{xy}(T, B)}{B} = s_f e^3\left[\mathcal{I}_1(T) - (eB)^2 \mathcal{I}_3(T) + \mathcal{O}(B^4)\right],
$$
$$
\mathcal{I}_p(T) = \int_{-4t}^{4t} d\epsilon\,\big(-n_F'(\epsilon - \mu)\big)\,\frac{M_p(\epsilon)}{\Gamma(\epsilon - \mu, T)^{p+1}},
\qquad
M_p(\epsilon) \equiv \frac{1}{2}\mathcal{N}_0(\epsilon)\,(-\mathrm{sgn}\,\epsilon)^p\frac{S_p(\epsilon)}{m_{\mathrm{cyc}}(\epsilon)^p}.
$$

Writing the cyclotron derivative along constant-energy contours as $D_B \equiv (\mathbf{v}_{\mathbf{k}} \times \hat{\mathbf{z}})\cdot\nabla_{\mathbf{k}} = v_y\partial_{k_x} - v_x\partial_{k_y}$ (which satisfies $\nabla_{\mathbf{k}}\cdot(\mathbf{v}_{\mathbf{k}}\times\hat{\mathbf{z}}) = 0$, hence is anti-Hermitian on every energy shell) expresses all four moments identically in momentum space ($v_+ \equiv v_x + i v_y$):

$$
M_p(\epsilon) = \frac{1}{2}\int_{\mathrm{BZ}}\frac{d^2k}{(2\pi)^2}\,\delta(\epsilon - \varepsilon_{\mathbf{k}})\,\mathrm{Re}\!\left[v_+^*(\mathbf{k})\,(i D_B)^p v_+(\mathbf{k})\right], \qquad p = 0, 1, 2, 3.
$$

Specifically, $M_0(\epsilon) = \Phi_{(0)}^{xx}(\epsilon)$ and $M_1(\epsilon) = -\frac{3}{2\pi^2}\Phi_{(1)}^{xy}(\epsilon)$ reproduce the $B \to 0$ transport functions of `arXiv:2511.01030` Sec. III.B, while $M_2(\epsilon) = \int_{\mathrm{BZ}}\frac{d^2k}{(2\pi)^2}\delta(\epsilon - \varepsilon_{\mathbf{k}})(D_B v_x)^2$. Three exact properties follow immediately:
1. **Exact particle–hole parity:** Under $\mathbf{k} \to \mathbf{k} + (\pi, \pi)$, $\varepsilon_{\mathbf{k}} \to -\varepsilon_{\mathbf{k}}$, $v_+ \to -v_+$, and $D_B \to -D_B$, hence $M_p(-\epsilon) = (-1)^p M_p(\epsilon)$ for all $p \ge 0$ ($M_0, M_2$ are even; $M_1, M_3$ are odd).
2. **Van Hove regularity:** Because $v_+(\mathbf{k})$ vanishes at the saddle points $(\pi, 0)$ and $(0, \pi)$, the logarithmic divergence of $\mathcal{N}_0(\epsilon)$ at $\epsilon = 0$ is completely cancelled: $M_0(\epsilon)$ and $M_2(\epsilon)$ remain finite and smooth with exact limits $M_0(0) = \frac{4t}{\pi^2} \approx 0.405285\,t$ and $M_2(0) = \frac{16t^3}{3\pi^2} \approx 0.540380\,t^3$, while $M_1(\epsilon)$ and $M_3(\epsilon)$ vanish continuously as $\mathcal{O}(\epsilon\ln(1/|\epsilon|))$.
3. **Finite $\mathcal{O}(B^2)$ departure coefficients:** Inverting $\sigma_{ij}(T,B)$ gives the **field-induced** fractional departures from the $B \to 0$ laws $\rho_{xx}(T,0) = (s_f e^2 \mathcal{I}_0(T))^{-1}$ and $[B\cot\Theta_H]_0(T) = \mathcal{I}_0(T)/(e\mathcal{I}_1(T))$:
   $$
   \frac{\rho_{xx}(T, B) - \rho_{xx}(T, 0)}{\rho_{xx}(T, 0)} = C_\rho(T)\,(eB)^2 + \mathcal{O}(B^4), \qquad
   C_\rho(T) = \frac{\mathcal{I}_2(T)}{\mathcal{I}_0(T)} - \left(\frac{\mathcal{I}_1(T)}{\mathcal{I}_0(T)}\right)^2,
   $$
   $$
   \frac{B\cot\Theta_H(T, B) - [B\cot\Theta_H]_0(T)}{[B\cot\Theta_H]_0(T)} = C_H(T)\,(eB)^2 + \mathcal{O}(B^4), \qquad
   C_H(T) = \frac{\mathcal{I}_3(T)}{\mathcal{I}_1(T)} - \frac{\mathcal{I}_2(T)}{\mathcal{I}_0(T)}.
   $$
   Crucially, at $T \gtrsim |\mu|/2$ inside the superlinear window, although thermal averaging across $\epsilon = 0$ suppresses $\mathcal{I}_1(T) \propto |\mu|/(T\Gamma^2)$ (which produces the superlinear $B \to 0$ law $[B\cot\Theta_H]_0(T) \propto T\Gamma(T)/|\mu|$), the odd moment $\mathcal{I}_3(T)$ suffers the **exact same** $\mathcal{O}(|\mu|/T)$ electron–hole cancellation. Thus the factor of $\mu$ cancels identically in $\mathcal{I}_3(T)/\mathcal{I}_1(T)$, leaving both $C_\rho(T)\Gamma_{\mathrm{tr}}(T)^2$ and $C_H(T)\Gamma_{\mathrm{tr}}(T)^2$ smooth, $\mathcal{O}(t^2)$ functions throughout $[T_{\mathrm{cr}}, T_{\mathrm{cl}}]$ (with no $1/|\mu|$ enhancement). Beyond small $\Gamma/t$, the exact bipartite sublattice transformation $\psi_{x,y} \to (-1)^{x+y}\psi_{x,y}$ of the nearest-neighbor Hofstadter Hamiltonian maps $H_{\mathrm{Hof}}(B) \to -H_{\mathrm{Hof}}(B)$ and $\mathbf{v} \to -\mathbf{v}$ at every $B$, proving non-perturbatively in $\Gamma/t$ that $\sigma_{xy}^{(1)}(T)$ and $\sigma_{xy}^{(3)}(T)$ are both odd in $\mu$ while $\sigma_{xx}^{(0)}(T)$ and $\sigma_{xx}^{(2)}(T)$ are both even in $\mu$; hence $C_H(T)$ remains strictly finite as $\mu \to 0$ at any finite $\Gamma/t$ as well. (If a next-nearest-neighbor hopping $t' \neq 0$ breaks bipartite symmetry—absent in `arXiv:2511.01030`—then $M_1(\epsilon)$ and $M_3(\epsilon)$ no longer share a symmetry-enforced zero, so $C_H(T)$ diverges only at an isolated $B = 0$ Hall sign-reversal temperature where $[B\cot\Theta_H]_0(T)$ itself already has a pole; everywhere inside a fixed-sign superlinear window $[T_{\mathrm{cr}}, T_{\mathrm{cl}}]$ bounded away from any $R_H = 0$ pole, $\mathcal{I}_1(T)$ is nonvanishing and the field-induced departure still vanishes uniformly as $\mathcal{O}(B^2) \to 0$ as $B \to 0$.) (Subleading smooth $\mathcal{O}(B^2)$ shifts of $\Sigma$, $\Delta^2$, and fixed-density $\mu(n,T,B)$ enter at $\mathcal{O}((eB)^2/t^2)$ or $\mathcal{O}((eB)^2/(|\mu|t)) \ll (eBt/\Gamma)^2$, while $k \ge 1$ quantum oscillations are $\mathcal{O}(e^{-c|\mu|/B})$.)

**Consequence as $B \to 0$:** Because $T_{\mathrm{cr}} \sim |\mu|/2 > 0$ is fixed and $B$-independent at fixed coupling and filling ($\mu \neq 0$), the field-induced departure throughout the entire superlinear-$\cot\Theta_H$ window $[T_{\mathrm{cr}}, T_{\mathrm{cl}}]$ is uniformly bounded by
$$
\sup_{T \in [T_{\mathrm{cr}}, T_{\mathrm{cl}}]}\left|\frac{B\cot\Theta_H(T, B) - [B\cot\Theta_H]_0(T)}{[B\cot\Theta_H]_0(T)}\right|
= \mathcal{O}\!\left(\frac{(eBt)^2}{\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})^2}\right) \;\longrightarrow\; 0 \qquad (B \to 0),
$$
and identically for $|\Delta\rho_{xx}/\rho_{xx}|$. Therefore, for weak fields $B \ll B_{\mathrm{cr}}(\delta_{\mathrm{tr}}) \sim \sqrt{\delta_{\mathrm{tr}}}\,\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})/(et)$, a magnetic field **never** induces an $\mathcal{O}(\delta_{\mathrm{tr}})$ departure inside the superlinear-$\cot\Theta_H$ window: on cooling, the zero-field superlinear law already ends at the $B$-independent band-structure scale $T_{\mathrm{cr}} \sim |\mu|/2$ (entering the low-$T$ MFL regime where $[B\cot\Theta_H]_0(T) \propto \Gamma_{\mathrm{tr}}(T) \sim T\ln\ln(1/T)$), and the actual weak-field $T_{\mathrm{tr}}(B)$ occurs only far below $|\mu|/2$ at the low-$T$ MFL Chambers scale $T_{\mathrm{tr}}(B) \propto B/\ln\ln(1/B)$ derived above.

### 4. Finite-$B$ Thermodynamics and $T_{\mathrm{th}}(B)$

To determine every channel through which $B$ modifies $S(T,B) = -\partial_T \Omega(T,B)$ and $C_V(T,B)/T = -\partial_T^2 \Omega(T,B)$, we decompose the Landau-level fermion determinant and local Green's function via the Euler–Maclaurin / Poisson resummation identity (exact for a parabolic band $\varepsilon \in [0, W]$ with Landau levels $E_n = (n+\frac{1}{2})\omega_c$, $W = M\omega_c$, and generalizing via Onsager quantization to arbitrary closed Fermi pockets):

$$
\omega_c \sum_{n=0}^{M-1}\ln\!\left(\left(n+\tfrac{1}{2}\right)\omega_c - z\right) - \int_0^W d\varepsilon\,\ln(\varepsilon - z)
= \omega_c\left[\mathcal{R}\!\left(\frac{W-z}{\omega_c}\right) + \mathcal{R}\!\left(\frac{z}{\omega_c}\right) + \ln\!\left(1 + q(z)\right)\right],
$$

where $\mathcal{R}(x) \equiv \ln\Gamma(\frac{1}{2}+x) - (x\ln x - x + \frac{1}{2}\ln 2\pi) = -\frac{1}{24 x} + \frac{7}{2880 x^3} - \cdots$ is the smooth Euler–Maclaurin remainder and $q(z) \equiv \exp\!\left(2\pi i\,\mathrm{sgn}(\mathrm{Im}\,z)\,z/\omega_c\right)$ generates all quantum-oscillation harmonics $k \ge 1$. Because the Luttinger–Ward grand potential is **stationary** at the large-$N$ saddle point ($\delta\Omega/\delta G = \delta\Omega/\delta\Sigma = \delta\Omega/\delta D = \delta\Omega/\delta\Pi = \partial\Omega/\partial\Delta^2 = 0$), first-order variations in the self-consistent fields drop out of $\Delta\Omega(T,B) = \Omega(T,B) - \Omega(T,0)$ identically (Hellmann–Feynman theorem). We examine all three channels:

1. **Smooth ($k = 0$) orbital Landau diamagnetism and Zeeman Pauli paramagnetism:** Expanding $\mathcal{R}(x) = -\frac{1}{24x} + \mathcal{O}(x^{-3})$ and shifting $\mu \to \mu + \sigma h$ yields, for constant density of states $\mathcal{N}_0$ on $[0, W]$ with $\mu = W/2 = E_F$:
   $$
   \frac{\Delta\Omega_{\mathrm{sm}}^{(2)}(T,B)}{NV} = s_f \mathcal{N}_0 \left(\frac{\omega_c^2}{24} - \frac{h^2}{2}\right) I(T), \qquad
   I(T) \equiv T\sum_{\omega_n} \mathrm{Re}\!\left[\frac{1}{\mu + i\tilde{\omega}_n} + \frac{1}{W - \mu - i\tilde{\omega}_n}\right],
   $$
   preserving the Landau–Pauli ratio $\chi_{\mathrm{Landau}}(T) = -\frac{1}{3}\chi_{\mathrm{Pauli}}(T)$ (for $g_s = 2, m = m_e$) identically in the interacting large-$N$ MFL. Unlike a Fermi liquid where $I(T) - I(0) \propto T^2$, in the fixed-length 2D-YSYK QCP the sum rule $T\sum_{\Omega_m} D_{\mathrm{loc}}(i\Omega_m; T) = \gamma_c^{-1}$ cancels the $\mathcal{O}(T\ln\ln(1/T))$ shift of $\Sigma(i\omega_n, T)$ at fixed $\omega_n \gg T$, leaving a residual thermal shift $-\mathrm{Im}\Sigma(i\omega_n, T) - (-\mathrm{Im}\Sigma(i\omega_n, 0)) \simeq +\lambda\frac{\Delta(T)^2}{a_0}\ln(1 + a_0/\omega_n)$. Consequently, $I(T) - I(0) \propto -\frac{\Delta(T)^2}{a_0 E_F} \sim -\frac{T}{E_F}\frac{\ln\ln(a_0/T)}{\ln(a_0/T)}$, so $dI/dT \propto -\frac{1}{E_F}\frac{\ln\ln(a_0/T)}{\ln(a_0/T)} \to 0$ (consistent with the third law of thermodynamics), and
   $$
   \frac{\Delta_{\mathrm{sm}} S}{S_0} \propto \frac{\omega_c^2}{E_F T}\frac{\ln\ln(a_0/T)}{\ln^2(a_0/T)}, \qquad
   \frac{\Delta_{\mathrm{sm}}(C_V/T)}{C_{V,0}/T} \propto \frac{\omega_c^2}{E_F T}\frac{\ln\ln(a_0/T)}{\ln^3(a_0/T)},
   $$
   which reach $\delta_{\mathrm{th}}$ only at $T_{\mathrm{sm}}(B) \propto B^2 \ln\ln(1/B)/\ln^2(1/B)$ (and the same $B^2$ scaling for Zeeman $h^2$ or generic band curvature $\rho''(\mu)$).
2. **Smooth $\mathcal{O}(B^2)$ QCP detuning:** Smooth shifts $\delta G_{\mathrm{sm}}(i\omega_n; B) = \mathcal{O}(\omega_c^2/E_F^2)$ shift $\gamma_c^{-1}(B) - \gamma_c^{-1}(0) = \mathcal{O}((\omega_c/E_F)^2)$ (or $\delta\Pi_{\mathrm{sm}}(0;B) = \mathcal{O}((\omega_c/E_F)^2)$ in the $\phi^4$ model). Balancing this against the thermal restoring term $\frac{T}{4\pi c^2}\ln(a_0/T)$ detunes the QCP only at $T_{\mathrm{det}}(B) \propto B^2/\ln(1/B) \ll B/\ln(1/B)$.
3. **Quantum Landau-level quantization ($k \ge 1$, Lifshitz–Kosevich / de Haas–van Alphen):** The oscillatory term in $\Delta\Omega$ is
   $$
   \frac{\Delta\Omega_{\mathrm{osc}}(T,B)}{NV} = -s_f \mathcal{N}_0 \omega_c T \sum_{\omega_n} \mathrm{Re}\ln\!\left(1 + q(i\omega_n + \mu - \Sigma(i\omega_n))\right)
   = -2 s_f \mathcal{N}_0 \omega_c T \sum_{n=0}^{\infty}\sum_{k=1}^{\infty} \frac{(-1)^{k-1}}{k}\,R_s(k)\cos\!\left(2\pi k \frac{\mathcal{A}_F}{2\pi eB}\right) e^{-2\pi k \tilde{\omega}_n(T)/\omega_c},
   $$
   where $\mathcal{A}_F$ is the extremal Fermi-pocket area (giving $\mathcal{A}_F/(2\pi eB) = \mu/\omega_c$ on a parabolic band) and $R_s(k) = \cos(\pi k g_s m_{\mathrm{cyc}} / (2m_e))$ is the Zeeman spin-splitting factor. For weak fields at the onset of departure ($X \equiv 2\pi\tilde{\omega}_0(T)/\omega_c = 2\pi^2 T \mathcal{Z}(T)/\omega_c \gtrsim 1$), the sum is overwhelmingly dominated by $n = 0$ and $k = 1$:
   $$
   \frac{\Delta\Omega_{\mathrm{osc}}^{(1)}(T,B)}{NV} \simeq -2 s_f \mathcal{N}_0 \omega_c T\,\mathcal{C}(B)\,e^{-X(T,B)}, \qquad
   \mathcal{C}(B) \equiv R_s(1)\cos\!\left(\frac{\mathcal{A}_F}{eB} - 2\pi\gamma_B - \pi\right),
   $$
   where $\gamma_B = \frac{1}{2} - \frac{\phi_B}{2\pi}$ is the Onsager phase (so $\mathcal{C}(B) = R_s(1)\cos(\mathcal{A}_F/(eB))$ for trivial Berry phase $\phi_B = 0$, $\gamma_B = 1/2$). Differentiating with respect to $T$ (with $T\frac{dX}{dT} = X[1 + \mathcal{O}(1/\ln(\Lambda_b/T))]$) and normalizing by $S_0(T)/(NV) \simeq \frac{\pi^2}{3} s_f \mathcal{N}_0 T \mathcal{Z}(T)$ and $C_{V,0}(T)/(NVT) \simeq \frac{\pi^2}{3} s_f \mathcal{N}_0 \mathcal{Z}(T)$ gives:
   $$
   \frac{S_{\mathrm{osc}}^{(1)}(T,B)}{S_0(T)} \simeq -12\,\mathcal{C}(B)\left(1 - \frac{1}{X}\right) e^{-X}, \qquad
   \frac{C_{V,\mathrm{osc}}^{(1)}(T,B)/T}{C_{V,0}(T)/T} \simeq +12\,\mathcal{C}(B)\,(X - 2)\,e^{-X}.
   $$
   Setting the oscillation envelope equal to $\delta_{\mathrm{th}}$ fixes a $B$-independent root $X = X_*(\delta_{\mathrm{th}})$ (e.g., at $\delta_{\mathrm{th}} = 0.05$: $X_{*,S} = 5.270233$ and $X_{*,C_V} = 7.112285$), yielding
   $$
   \frac{2\pi^2 T_{\mathrm{th}}\,\mathcal{Z}(T_{\mathrm{th}})}{\omega_c} = X_*(\delta_{\mathrm{th}})
   \quad\Longrightarrow\quad
   T_{\mathrm{th}}(B) \simeq \frac{X_*(\delta_{\mathrm{th}})\,\omega_c}{2\pi^2\lambda\,\ln(\Lambda_b/\omega_c)} \propto \frac{B}{\ln(1/B)}.
   $$
   (At fine-tuned spin-zero or node fields where $\mathcal{C}(B) = 0$, the $k=2$ harmonic and quadratic $k=\pm 1$ backreaction take over with exponent $2X$, yielding the same $B/\ln(1/B)$ scaling with $X_* \to X_*/2$.)
4. **Nonlinear finite-$B$ boson-mass backreaction and self-regulation:** Beyond first order in $e^{-X}$, the oscillatory fermion Green's function $\delta G_{\mathrm{osc}}(i\omega_0) \propto e^{-X}$ shifts the static polarization by $\delta\Pi_{\mathrm{osc}}(0) = -4\pi a_0 T \mathcal{C}(B) e^{-X}$, shifting the self-consistent boson thermal mass in the fixed-length gap equation to
   $$
   \Delta(T,B)^2 \simeq \pi a_0 T\,\frac{\ln\!\left(\frac{2\pi a_0 T}{\Delta(T,B)^2}\right)}{\ln(a_0/T)} + 4\pi a_0 T\,\mathcal{C}(B)\,e^{-X(T,B)}.
   $$
   Crucially, this backreaction does **not** trigger a premature thermodynamic instability above $T_{\mathrm{th}}(B)$: for $\mathcal{C}(B) > 0$, $\Delta^2$ increases, shifting $\mathcal{Z}(T)$ by only $-\mathcal{O}(\frac{\ln\ln}{\ln}) \to 0$; for $\mathcal{C}(B) < 0$, the logarithmic restoring force self-regulates $\Delta(T,B)^2 > 0$ smoothly (never condensing at finite $T$), pinning $\ln\frac{2\pi a_0 T}{\Delta^2} \simeq 4|\mathcal{C}(B)|e^{-X}\ln(a_0/T)$ when $4|\mathcal{C}|e^{-X} > \frac{\ln\ln}{\ln}$, so that $\mathcal{Z}(T,B)/\mathcal{Z}(T,0) \simeq 1 + 4|\mathcal{C}(B)|e^{-X}$. Thus even in the deep nonlinear regime, $\delta_{\mathrm{br}} S / S_0 \sim X e^{-X}$ remains exponentially small until $X = \mathcal{O}(1)$, leaving $T_{\mathrm{th}}(B) \propto B/\ln(1/B)$ strictly intact.

### 5. Ratio $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B)$ and All Weak-Field ($B \to 0$) Regimes

Dividing $T_{\mathrm{th}}(B)$ by $T_{\mathrm{tr}}(B)$ gives the central scaling law:

$$
\frac{T_{\mathrm{th}}(B)}{T_{\mathrm{tr}}(B)}
= \frac{X_*(\delta_{\mathrm{th}})\,u_*(\delta_{\mathrm{tr}})}{2\pi^2}\,\frac{\Gamma_{\mathrm{tr}}(T_{\mathrm{tr}})/T_{\mathrm{tr}}}{\mathcal{Z}(T_{\mathrm{th}})}
\;\simeq\; \frac{X_*(\delta_{\mathrm{th}})\,u_*(\delta_{\mathrm{tr}})}{\pi}\,\frac{\ln\ln(a_0/\omega_c)}{\ln(\Lambda_b/\omega_c)}
\;\longrightarrow\; 0 \qquad (B \to 0).
$$

We summarize every distinct weak-field ($B \to 0$) regime of the large-$N$ 2D-YSYK model:

| Weak-field ($B \to 0$) regime of large-$N$ 2D-YSYK | $T_{\mathrm{tr}}(B)$ ($\rho_{xx}, B\cot\Theta_H$) | $T_{\mathrm{th}}(B)$ ($S, C_V/T$) | $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B)$ as $B \to 0$ | Coincidence? |
| :--- | :--- | :--- | :--- | :--- |
| **Generic anisotropic/lattice FS at QCP** ($v=0$, $\delta_{\mathrm{tr}} < \lvert\mathrm{sat}_{\rho/H}\rvert$) | $\propto B / \ln\ln(1/B)$ | $\propto B / \ln(1/B)$ | $\propto \frac{\ln\ln(1/B)}{\ln(1/B)} \to 0$ | **Fails** |
| **Fixed-ratio critical boson** ($\Delta^2 = c_\Delta a_0 T$, strictly $T$-linear $\rho_{xx}$) | $\propto B$ | $\propto B / \ln(1/B)$ | $\propto 1/\ln(1/B) \to 0$ | **Fails** |
| **Generic lattice FS with high threshold** ($\delta_{\mathrm{tr}} > \lvert\mathrm{sat}_{\rho/H}\rvert$) | Jumps discontinuously to SdH $\propto B / \ln(1/B)$ | $\propto B / \ln(1/B)$ | Threshold-dependent jump in scaling law | **Fails** (fraction changes scaling law) |
| **Finite potential disorder** ($v \neq 0$, $\omega_c \ll \Gamma_{\mathrm{el}} = 2\pi\mathcal{N}_0 v^2$) | Never reaches $\delta_{\mathrm{tr}}$ ($\le c_{\mathrm{lat}}\omega_c^2/\Gamma_{\mathrm{el}}^2$) | Never reaches $\delta_{\mathrm{th}}$ ($\sim e^{-\pi\Gamma_{\mathrm{el}}/\omega_c}$) | Neither law ended by weak $B$ | **Fails** |
| **Fine-tuned isotropic parabolic band** ($\varepsilon_{\mathbf{k}} = k^2/2m$, $v = 0$, no superlinear $\cot\Theta_H$) | $k=0$ MR saturates $\to 0$; SdH $\propto B/\ln(1/B)$ | dHvA $\propto B/\ln(1/B)$ | $\to X_{*,S}(\delta_{\mathrm{th}})/X_{*,\mathrm{SdH}}(\delta_{\mathrm{tr}})$ (constant on envelope) | Fine-tuned exception only ($\sigma_{xx},\sigma_{xy}$ still break at $B/\ln\ln(1/B)$) |

**Remark on the intermediate-$T$ superlinear-$\cot\Theta_H$ window (`arXiv:2511.01030`):** As proved in Section 3.1, the square-lattice superlinear-$\cot\Theta_H$ window ($0.1t \lesssim T \lesssim t$) does **not** form a separate $B \to 0$ row in the table above. Its lower edge $T_{\mathrm{cr}} \sim |\mu|/2$ is a $B$-independent band-structure crossover already present in $[B\cot\Theta_H]_0(T)$, whereas the true field-induced fractional departure inside $[T_{\mathrm{cr}}, T_{\mathrm{cl}}]$ vanishes uniformly as $\mathcal{O}((eBt)^2/\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})^2) \to 0$ as $B \to 0$. Consequently, at any fixed coupling and non-zero $\mu$, weak fields never terminate the superlinear window; on cooling, the system exits that window at $|\mu|/2$ into the low-$T$ MFL regime before any $\mathcal{O}(\delta_{\mathrm{tr}})$ field-induced departure occurs, and the square-lattice model falls squarely into Row 1 above ($T_{\mathrm{tr}}(B) \propto B/\ln\ln(1/B) \ll |\mu|/2$, $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B) \propto \ln\ln(1/B)/\ln(1/B) \to 0$). (Only at non-asymptotic intermediate fields $B \gtrsim B_{\mathrm{cr}}(\delta_{\mathrm{tr}}) \sim \sqrt{\delta_{\mathrm{tr}}}\,\Gamma_{\mathrm{tr}}(T_{\mathrm{cr}})/(et)$ does $T_{\mathrm{tr}}(B)$ reach into $T \gtrsim |\mu|/2$, where it scales linearly in $B$ while $T_{\mathrm{th}}(B) \propto B/\ln(1/B)$ still sits parametrically lower.)

**Proof of the fine-tuned parabolic-band exception:** On a strictly circular parabolic band ($\varepsilon_{\mathbf{k}} = k^2/2m$, $v = 0$), only $m = 1$ contributes ($c_{\rho,\mathrm{lat}} = 0$), so $k=0$ magnetoresistance arises purely from the frequency dispersion of $\Gamma(\omega, T) = 2\pi\lambda T[L_1(T) + \ln\cosh(\omega/2T)]$. Using the exact thermal moments under $w(x) = \frac{1}{4}\operatorname{sech}^2(x/2)$—namely $\langle\ln\cosh(x/2)\rangle = 1 - \ln 2 \approx 0.30685282$ and $\operatorname{Var}_w(\ln\cosh(x/2)) = 1 - \pi^2/12 \approx 0.17753297$—the $k=0$ magnetoresistance saturates at $\mathrm{sat}_{\rho,\mathrm{MFL}}(T) = \langle\Gamma\rangle\langle\Gamma^{-1}\rangle - 1 \simeq \frac{1-\pi^2/12}{[\ln\ln(a_0/T)]^2} \to 0$. Thus for any fixed $\delta_{\mathrm{tr}} > 0$ at sufficiently small $B$, $\rho_{xx}$ never reaches $\delta_{\mathrm{tr}}$ at $k=0$ and instead departs only via $k=1$ SdH oscillations in Guo et al. (`arXiv:2308.01956`, Eq. (2.52)). Closing the real-frequency contour of $\int dx\,w(x)\exp\!\left[2\pi i(xT - \Sigma^R(xT))/\omega_c\right]$ in the upper half-plane picks up the double pole of $w(x)$ at $x_0 = i\pi$ ($z = i\omega_0$), giving the exact Cauchy residue $4 X' e^{-X}$ with the **same** Matsubara exponent $X = 2\pi^2 T\mathcal{Z}(T)/\omega_c$ as dHvA thermodynamics ($X' = \frac{2\pi^2 T}{\omega_c}(1 - \partial_z\Sigma^R|_{i\pi T})$). (In $\rho_{xx} = \sigma_{xx}/(\sigma_{xx}^2+\sigma_{xy}^2)$ at $\omega_c \gg \Gamma$, evaluating the Landau-level Kubo–Bastin Hall formula of `arXiv:2012.00763` App. A and `arXiv:2308.01956` Eq. (2.53) shows that $\sigma_{xy}^{(k=1)}/\sigma_{xy}^{(k=0)}$ is suppressed relative to $\sigma_{xx}^{(k=1)}/\sigma_{xx}^{(k=0)}$ by $\mathcal{O}((\Gamma/\omega_c)^2)$, as verified directly in Module 6.) Because $\cot\Theta_H \propto \rho_{xx} \propto T\ln\ln(1/T)$ has no superlinear law on a parabolic band, and any nonzero Fermi-surface anisotropy restores $\mathrm{sat}_{\rho,\mathrm{lat}} > 0$ and re-opens the $B/\ln\ln(1/B)$ vs. $B/\ln(1/B)$ separation for all $\delta_{\mathrm{tr}} < |\mathrm{sat}_{\rho/H,\mathrm{lat}}|$, this coincidence is non-generic.

### 6. Scope of Proof and Unproved Assumptions

- **Proved within scope:** All results above are rigorously proved in the $N \to \infty$ saddle-point normal state of the 2D-YSYK model with complex spatially random Yukawa couplings $g'_{ij\ell}(\mathbf{r})$ (with or without potential disorder $v$ and Zeeman coupling $h$), for smooth non-singular Fermi surfaces away from Van Hove / Lifshitz singularities, in the weak-field regime $\omega_c \ll E_F, a_0, c\Lambda_q$.
- **Outside proved scope:** Finite-$N$ corrections beyond the $N = \infty$ saddle point, superconducting ordering below $T_c$ when $g'_{ij\ell}$ is restricted to be real (`arXiv:2406.07608`), fine-tuning directly onto a Van Hove singularity ($\mu = 0$ on the square lattice where $\mathcal{N}_0$ diverges logarithmically), and strong fields $\omega_c \gtrsim E_F$ (ultra-quantum limit).

## Verification

The standalone script `verify.py` (Python 3 standard library, `numpy`, and `scipy` only; runtime ~9–15 s single-threaded from `/tmp`; exit code 0) verifies every analytical formula and numerical table across eight modules:

1. **Module 1 — Analytic continuation & real-vs-Matsubara dichotomy:** Verifies the closed-form `loggamma` formula $\Sigma^R(z, T)$ against the finite Matsubara sum at $z = i\omega_n$ ($n \in \{0, 1, 5, 20\}$, $T = 10^{-3}$, $\lambda = 0.25$, $a_0 = 1$, $\Lambda_q = 4$) to maximum error `4.788e-16`. Confirms $\Gamma(0,T)/(2\pi\lambda T)$ converges monotonically to $L_1(T) = \ln(2a_0 T/\Delta^2)$ (`diff` shrinking from `+0.2322` at $T=10^{-2}$ to `+0.0929` at $T=10^{-10}$) while $m^*(T)/m$ tracks $1 + \lambda[\ln(\Lambda_q^2/(2\pi a_0 T)) + \gamma_E + 2\ln 2]$ (`7.4404` vs `7.4810` at $T=10^{-10}$, compared to $\mathcal{Z}_0 = 7.8291$).
2. **Module 2 — Square-lattice $C_4$ Chambers harmonics vs. microscopic Hofstadter Kubo–Bastin conductivity:** Computes the $C_4$ harmonic coefficients on $\varepsilon_{\mathbf{k}} = -2t(\cos k_x + \cos k_y)$ (4096-point contour quadrature):
   - $\mu = -0.2t$ ($n = 0.4455$): $\mathcal{N}_0 = 0.22210$, $m_{\mathrm{cyc}} = 1.39552$, $c_\rho = 2.4156$, $\mathrm{sat}_\rho = 36.04\%$, $c_H = -5.8484$, $\mathrm{sat}_H = -48.85\%$.
   - $\mu = -0.5t$ ($n = 0.3868$): $\mathcal{N}_0 = 0.17607$, $m_{\mathrm{cyc}} = 1.10627$, $c_\rho = 1.2710$, $\mathrm{sat}_\rho = 16.67\%$, $c_H = -2.7874$, $\mathrm{sat}_H = -27.30\%$.
   - $\mu = -1.0t$ ($n = 0.3083$): $\mathcal{N}_0 = 0.14191$, $m_{\mathrm{cyc}} = 0.89165$, $c_\rho = 0.5774$, $\mathrm{sat}_\rho = 6.93\%$, $c_H = -1.1948$, $\mathrm{sat}_H = -12.65\%$.
   - $\mu = -2.0t$ ($n = 0.1848$): $\mathcal{N}_0 = 0.10925$, $m_{\mathrm{cyc}} = 0.68644$, $c_\rho = 0.1374$, $\mathrm{sat}_\rho = 1.55\%$, $c_H = -0.2761$, $\mathrm{sat}_H = -3.04\%$.
   Directly diagonalizing the $60 \times 60$ Harper–Hofstadter Hamiltonian ($\Phi = 2\pi/60$, $\mu = -0.5t$, $\omega_c = 0.09466$) and evaluating the microscopic Kubo–Bastin formula confirms agreement with the $C_4$ Chambers series at $u = 0.50$ to `0.16%` in $\sigma_{xx}$ (`sxx_H/sxx_C = 0.99838`), `0.21%` in $|\sigma_{xy}|$ (`|sxy_H/sxy_C| = 0.99791`), `dMR` (`+0.10992` vs `+0.10796`), and `d(B cot Theta_H)` (`-0.19932` vs `-0.19970`).
3. **Module 3 — Full nonlinear self-consistent finite-$B$ Matsubara 2D-YSYK thermodynamics:** Verifies the Euler-reflection Landau-level formulas for $G_{\mathrm{loc}}(z;B)$ and $\delta\mathrm{det}_B(z)$ against explicit Landau-level sums to `8.34e-16` and `3.51e-15`. Solves the fully coupled discrete finite-$B$ 2D-YSYK saddle-point equations ($g' = 4.0$, $\lambda = 0.20264$, $M = 4096$, tuned critical $\gamma_c^{-1} = 0.22745968$), confirming discrete Hellmann–Feynman stationarity to `rel_err = 8.65e-06`. At $T = 0.036$ ($X \approx 6.6$), full self-consistent $\Delta S$ matches explicit Lifshitz–Kosevich to `ratio = 1.0136` ($\mathcal{C} = +1$) and `0.9852` ($\mathcal{C} = -1$)—symmetric $\pm 1.4\%$ quadratic backreaction—and confirms both the oscillatory boson mass shift $\delta\Delta_{\mathrm{osc}}^2 \simeq +4\pi a_0 T \mathcal{C}(B) e^{-X}$ (`D2(B) = 6.6340e-2` vs `pred = 6.6243e-2` at $\mathcal{C}=+1, T=0.022$) and smooth self-regulation without condensation at $\mathcal{C} = -1, T = 0.010$ (`D2(0) = 1.2824e-2 -> D2(B) = 2.4664e-3`, `Z(0) = 2.226 -> Z(B) = 2.684`). Also verifies monotonic logarithmic decay of the smooth Landau/Pauli derivative $dI/dT$ (`[-0.01172, -0.00962, -0.008415]` at $T = [0.02, 0.01, 0.005]$).
4. **Module 4 — Square-lattice QCP crossover scales across 8 decades of $\omega_c$ ($\mu = -0.2t$, $\lambda = 0.25$, $\delta = 0.05$, $u_{*,\rho} = 0.158581$, $u_{*,H} = 0.096522$, $X_{*,S} = 5.270233$, $X_{*,C_V} = 7.112285$):**

| $\omega_c$ | $T_{\mathrm{tr},\rho}$ | $T_{\mathrm{tr},H}$ | $T_{\mathrm{th},S}$ | $T_{\mathrm{th},C_V}$ | $T_{\mathrm{th},S}/T_{\mathrm{tr},\rho}$ | Analytic pred. | Rel. err. | $\alpha_{\mathrm{Pl}}(T_{\mathrm{tr}})$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1.0e-02` | `2.5132e-02` | `4.2880e-02` | `7.1102e-04` | `9.8514e-04` | `0.028291` | `0.029431` | `-3.87%` | `1.01483` |
| `1.0e-03` | `2.2423e-03` | `3.8027e-03` | `6.0532e-05` | `8.3469e-05` | `0.026995` | `0.027911` | `-3.28%` | `0.90976` |
| `1.0e-04` | `2.0616e-04` | `3.4723e-04` | `5.2847e-06` | `7.2638e-06` | `0.025634` | `0.026413` | `-2.95%` | `0.82818` |
| `1.0e-05` | `1.9361e-05` | `3.2469e-05` | `4.6974e-07` | `6.4415e-07` | `0.024262` | `0.024940` | `-2.72%` | `0.75988` |
| `1.0e-06` | `1.8424e-06` | `3.0810e-06` | `4.2323e-08` | `5.7933e-08` | `0.022972` | `0.023570` | `-2.54%` | `0.70228` |
| `1.0e-07` | `1.7686e-07` | `2.9518e-07` | `3.8540e-09` | `5.2681e-09` | `0.021792` | `0.022326` | `-2.39%` | `0.65328` |
| `1.0e-08` | `1.7083e-08` | `2.8471e-08` | `3.5398e-10` | `4.8330e-10` | `0.020721` | `0.021203` | `-2.27%` | `0.61117` |
| `1.0e-09` | `1.6578e-09` | `2.7597e-09` | `3.2743e-11` | `4.4663e-11` | `0.019752` | `0.020190` | `-2.17%` | `0.57461` |

The local log-derivative criterion ($|\Delta d\ln\rho_{xx}/d\ln T| = 0.05$ vs. $|\Delta d\ln S/d\ln T| = 0.05$) exhibits the identical monotonic decay (`0.027425 -> 0.022963 -> 0.019624` at $\omega_c = 10^{-3}, 10^{-6}, 10^{-9}$). At $\mu = -0.5t$ ($\mathrm{sat}_{\rho,\mathrm{lat}} = 16.67\%$, total $k=0$ saturation $18.81\%$ at $u \gg 1$), raising $\delta_{\mathrm{tr}}$ from $0.05$ to $0.25$ at $\omega_c = 10^{-5}$ drops $T_{\mathrm{tr}}$ discontinuously by a factor of `28.9x` (`1.2704e-05` to `4.4023e-07`).

5. **Module 5 — Fixed-ratio critical boson ($\Delta^2 = 0.5 a_0 T$, strictly $T$-linear $\rho_{xx}$, $\mu = -0.2t$, $\delta = 0.05$):** Confirms $T_{\mathrm{tr},\rho}/\omega_c$ locks to the constant `2.29483` while $T_{\mathrm{th},S}/T_{\mathrm{tr},\rho}$ drops monotonically as $1/\ln(1/\omega_c)$ (`0.026925` at $\omega_c = 10^{-3}$ down to `0.014667` at $\omega_c = 10^{-9}$).
6. **Module 6 — Fine-tuned isotropic parabolic band ($v = 0$, QCP, `arXiv:2308.01956` Eq. (2.52)):** Verifies $\langle\ln\cosh(x/2)\rangle = 0.30685282 = 1 - \ln 2$ and $\operatorname{Var}_w(\ln\cosh(x/2)) = 0.17753297 = 1 - \pi^2/12$ to `< 1e-12`, confirms $k=0$ MFL magnetoresistance saturation decays monotonically from `3.020%` ($T=10^{-2}$) to `1.767%` ($T=10^{-10}$), confirms exact parabolic Landau-level Hall oscillation suppression $|d_{xy}/d_{xx}| = 0.00840$ vs. $(\Gamma/\omega_c)^2 = 0.01000$ at $\Gamma/\omega_c = 0.10$, verifies the Cauchy residue formula $4 X' e^{-X}$ to `ratio = 1.000065`, and confirms $T_{\mathrm{th},S}/T_{\mathrm{tr}}^{\mathrm{SdH}}$ stays in `0.9599 -> 0.9490` across $\omega_c \in [10^{-6}, 10^{-2}]$ (slowly approaching the $B$-independent limit $X_{*,S}/X_{*,\mathrm{SdH}} = 0.8490$).
7. **Module 7 — Finite potential disorder ($\Gamma_{\mathrm{el}} = 0.05$, $\omega_c = 10^{-3}$, $\omega_c/\Gamma_{\mathrm{el}} = 0.02$):** Confirms down to $T = 10^{-6}$ that $|\Delta\rho_{xx}/\rho_{xx}| \le 9.6224\times 10^{-4}$, $|\Delta(B\cot\Theta_H)/(B\cot\Theta_H)| \le 2.3301\times 10^{-3}$, and $|\Delta S_{\mathrm{osc}}|/S_0 \le 1.3351\times 10^{-66}$, proving weak $B$ ends neither law.
8. **Module 8 — Field-induced departure in the square-lattice intermediate-$T$ superlinear-$\cot\Theta_H$ window (`arXiv:2511.01030`, Section 3.1):**
   - Verifies the exact analytical Van Hove limits at $\epsilon = -10^{-3}t$: $M_0 = 0.405281$ vs. $4/\pi^2 = 0.405285$, $M_2 = 0.540387$ vs. $16/(3\pi^2) = 0.540380$, while $M_1 = 0.00176$ and $M_3 = -0.00541$ vanish continuously.
   - Compares exact finite-$T$ Hofstadter Kubo–Bastin diagonalization against all-orders finite-$T$ Chambers right inside the superlinear window ($\mu = -0.2t$, $T = 0.25t$, $\Gamma = 0.25t$): across $q \in \{50, 70, 90, 110\}$, $\sigma_{xx}^{\mathrm{Hof}}/\sigma_{xx}^{\mathrm{Ch}} \in [0.99853, 0.99919]$, `dMR` matches to `< 0.0002` (`+0.06146` vs `+0.06143` at $q=110$), and `d(B cot Theta_H)` agrees cleanly (`-0.07300` vs `-0.07559` at $q=110$), confirming $C_\rho = +21.8894$, $C_H = -32.7582$ as $B \to 0$.
   - Scans the full YSYK model ($\lambda = 0.10, a_0 = 4.0, \Lambda_q = 6.0, \mu = -0.2t$, $\delta = 0.05$): the $B \to 0$ local exponent $n_{\cot\Theta_H}(T)$ rises from `0.9591` ($T=0.01t$) into the superlinear window (`1.0878` at $T = 0.10t$, `1.2165` at $T = 0.20t$, `1.3549` at $T = 0.45t$) while $n_{\rho_{xx}}(T) \in [0.9453, 1.0005]$ and $C_\rho\Gamma_{\mathrm{tr}}^2 \in [+1.3052, +1.5416]$, $C_H\Gamma_{\mathrm{tr}}^2 \in [-3.2221, -2.1609]$ remain strictly $\mathcal{O}(1)$. Tracking the true field-induced $T_{\mathrm{tr},H}(B)$ and the maximum field-induced departure inside the superlinear window $[0.10t, 0.45t]$ (attained at $T = 0.10t$) proves that as $B \to 0$ the field-induced departure in the window decays strictly as $B^2$ while $T_{\mathrm{tr},H}(B)$ drops out of the superlinear window into the low-$T$ MFL regime (merging onto Row 1):

| $B$ | $T_{\mathrm{tr},H}(B)$ | $T_{\mathrm{tr},H}/\lvert\mu\rvert$ | $n_{\cot\Theta_H}^{(0)}\rvert_{T_{\mathrm{tr},H}}$ | $\max_{[0.1t,0.45t]}\lvert\Delta(B\cot\Theta_H)/[B\cot\Theta_H]_0\rvert$ | $T_{\mathrm{th},S}(B)$ | $T_{\mathrm{th},S}/T_{\mathrm{tr},H}$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `3.0e-02` | `2.1687e-01` | `1.0843` | `1.2303` | `1.763e-01` | `3.0224e-03` | `0.01394` |
| `1.0e-02` | `7.3447e-02` | `0.3672` | `1.0347` | `2.869e-02` | `9.4557e-04` | `0.01287` |
| `3.0e-03` | `2.0759e-02` | `0.1038` | `0.9589` | `2.717e-03` | `2.6597e-04` | `0.01281` |
| `1.0e-03` | `6.5807e-03` | `0.0329` | `0.9608` | `3.033e-04` | `8.3922e-05` | `0.01275` |
| `3.0e-04` | `1.8854e-03` | `0.0094` | `0.9666` | `2.731e-05` | `2.3795e-05` | `0.01262` |
| `1.0e-04` | `6.0639e-04` | `0.0030` | `0.9709` | `3.035e-06` | `7.5556e-06` | `0.01246` |
| `1.0e-05` | `5.7036e-05` | `0.0003` | `0.9773` | `3.035e-08` | `6.8778e-07` | `0.01206` |
| `1.0e-06` | `5.4327e-06` | `0.0000` | `0.9815` | `3.035e-10` | `6.3160e-08` | `0.01163` |

## Sources

Only sources directly downloaded and examined in full from their arXiv sources:

1. Yongjun Ahn, Matteo Baggioli, Hyun-Sik Jeong, and Keun-Young Kim, *"Strange-Metal Magnetotransport without a Strange-Metal Ground State"*, arXiv:2611.22985 (2026), https://arxiv.org/abs/2611.22985.
2. Davide Valentinis, Jörg Schmalian, Subir Sachdev, and Aavishkar A. Patel, *"Superlinear Hall angle and carrier mobility from non-Boltzmann magnetotransport in the spatially disordered Yukawa-Sachdev-Ye-Kitaev model on a square lattice"*, Phys. Rev. Research 8, 013299 (2026), arXiv:2511.01030, https://arxiv.org/abs/2511.01030.
3. Aavishkar A. Patel, John McGreevy, Daniel P. Arovas, and Subir Sachdev, *"Magnetotransport in a model of a disordered strange metal"*, Phys. Rev. X 8, 021049 (2018), arXiv:1712.05026, https://arxiv.org/abs/1712.05026.
4. Ilya Esterlis, Haoyu Guo, Aavishkar A. Patel, and Subir Sachdev, *"Large $N$ theory of critical Fermi surfaces"*, Phys. Rev. B 103, 235129 (2021), arXiv:2103.08615, https://arxiv.org/abs/2103.08615.
5. Aavishkar A. Patel, Haoyu Guo, Ilya Esterlis, and Subir Sachdev, *"Universal theory of strange metals from spatially random interactions"*, Science 381, 790 (2023), arXiv:2203.04990, https://arxiv.org/abs/2203.04990.
6. Haoyu Guo, Davide Valentinis, Jörg Schmalian, Subir Sachdev, and Aavishkar A. Patel, *"Cyclotron resonance and quantum oscillations of critical Fermi surfaces"*, Phys. Rev. B 109, 075162 (2024), arXiv:2308.01956, https://arxiv.org/abs/2308.01956.
7. Chenyuan Li, Davide Valentinis, Aavishkar A. Patel, Haoyu Guo, Jörg Schmalian, Subir Sachdev, and Ilya Esterlis, *"Strange metal and superconductor in the two-dimensional Yukawa-Sachdev-Ye-Kitaev model"*, Phys. Rev. Lett. 133, 186502 (2024), arXiv:2406.07608, https://arxiv.org/abs/2406.07608.
8. Erik E. Aldape, Tessa Cookmeyer, Aavishkar A. Patel, and Ehud Altman, *"Solvable Theory of a Strange Metal at the Breakdown of a Heavy Fermi Liquid"*, Phys. Rev. B 105, 235111 (2022), arXiv:2012.00763, https://arxiv.org/abs/2012.00763.
9. Jaewon Kim and Shubhayu Chatterjee, *"Theory of Linear Magnetoresistance in a Strange Metal"*, arXiv:2504.01059 (2025), https://arxiv.org/abs/2504.01059.
10. Yi-Li Wang, Young-Kwon Han, Xian-Hui Ge, and Sang-Jin Sin, *"Hall Angle of a Spatially Random Vector Model"*, Phys. Rev. B 112, 035121 (2025), arXiv:2501.07792, https://arxiv.org/abs/2501.07792.

## Comparison with known results

- **Contrast with holographic EMDA strange metals (`arXiv:2611.22985`):** In the holographic model of Ahn et al., a single relevant bulk magnetic deformation $X_B = B^2 Z_h/(k^2 C_h) \sim B^2/(k T^3)$ governs both horizon DC conductivities ($\rho_{xx}, \cot\Theta_H$) and horizon metric backreaction ($s \propto T^2$), enforcing a common crossover $T_{\min} \propto B^{2/3}\log^{1/3}(1/B)$ for both transport and thermodynamics up to a $B$-independent threshold constant. In the microscopic large-$N$ 2D-YSYK model, by contrast, transport and thermodynamics couple to $B$ through **different physical mechanisms and different energy scales**: semiclassical cyclotron precession compares $\omega_c$ against the UV-independent real-axis scattering rate $\Gamma_{\mathrm{tr}}(T) \propto T\ln\ln(1/T)$ (blind to $m^*/m$), whereas thermodynamics is protected at semiclassical order by Bohr–van Leeuwen cancellation / Luttinger–Ward stationarity and responds only at quantum Landau-level quantization where $\omega_c$ competes with the Matsubara thermal scale $2\pi^2 T\mathcal{Z}(T) \propto T\ln(1/T)$ (carrying the full MFL effective-mass divergence). As a result, $T_{\mathrm{th}}(B)/T_{\mathrm{tr}}(B) \propto \alpha_{\mathrm{Pl}}(T(B)) \sim \frac{\ln\ln(1/B)}{\ln(1/B)} \to 0$, and no $B^{2/3}$ scaling occurs.
- **Extension of Valentinis et al. (`arXiv:2511.01030`) and Patel et al. (`arXiv:1712.05026`):** Valentinis et al. computed square-lattice 2D-YSYK magnetotransport only to $\mathcal{O}(B^1)$ using $B=0$ propagators and compared the zero-field Hall crossover against thermodynamic variables across detuning; Patel et al. derived the off-shell $\mathcal{O}(B^2)$ and high-$B$ semiclassical magnetotransport of an SYK-island MFL without computing finite-$B$ entropy or specific heat. Here we extend square-lattice 2D-YSYK magnetotransport to arbitrary semiclassical $\omega_c/\Gamma$ both at low $T \ll |\mu|/2$ and across the intermediate-$T$ superlinear-$\cot\Theta_H$ window (verified directly against microscopic Hofstadter Kubo–Bastin diagonalization at $T=0$ and finite $T$), proving that the $B$-independent $|\mu|/2$ band-structure crossover is not a field-induced $T_{\mathrm{tr}}(B)$ and that weak fields never end the superlinear window as $B \to 0$, and combine it with the finite-$B$ Luttinger–Ward thermodynamics of the same model.
- **Extension of Guo et al. (`arXiv:2308.01956`), Esterlis et al. (`arXiv:2103.08615`), and Wang et al. (`arXiv:2501.07792`):** Guo et al. established the Landau-level large-$N$ 2D-YSYK formalism, vanishing of vertex corrections at all $B$, and Kubo conductivities on an isotropic parabolic band (and Wang et al. similarly obtained $\cot\Theta_H \propto T$ without superlinear Hall scaling in the parabolic-band spatially random vector-boson variant), while Esterlis et al. derived the $B=0$ MFL free energy and thermal boson mass $\Delta(T)^2$. Our closed-form `loggamma` analytic continuation of Esterlis's Matsubara self-energy unifies $\Gamma(\omega,T)$, $m^*(T)/m$, $\mathcal{Z}(T)$, and the Cauchy-residue SdH amplitude, while our full finite-$B$ Matsubara saddle-point solution establishes both the Lifshitz–Kosevich thermodynamic crossover formulas $S_{\mathrm{osc}}^{(1)}/S_0$, $(C_{V,\mathrm{osc}}^{(1)}/T)/(C_{V,0}/T)$ and the self-regulating nonlinear boson-mass backreaction $\delta\Delta_{\mathrm{osc}}^2 \simeq +4\pi a_0 T\mathcal{C}(B)e^{-X}$.
- **Consistency with Kim & Chatterjee (`arXiv:2504.01059`):** Consistent with their finding that pure 2D-YSYK without glassy density-wave domains exhibits quadratic weak-field magnetoresistance that saturates at high $\omega_c/\Gamma$ with $B/T$ (up to $\ln\ln$) scaling collapse, our derivation shows that precisely this semiclassical saturation creates both the $B/\ln\ln(1/B)$ vs. $B/\ln(1/B)$ separation at small $\delta_{\mathrm{tr}}$ and the discontinuous jump in $T_{\mathrm{tr}}(B)$ when $\delta_{\mathrm{tr}}$ exceeds the Fermi-surface saturation bound.
- **Earlier Physics Commons submissions check:** Querying the GitHub Issues API for `OpenRSI-Foundation/physics-commons` (`[PC-7242]` in title) on 2027-01-01 returned only Issue #13064 (the previous draft of this submission under review, whose single requested revision on the intermediate-$T$ superlinear-$\cot\Theta_H$ window is fully addressed in this revision).
