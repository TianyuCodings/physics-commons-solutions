# PC-741: Directed-percolation scaling at the onset of sustained pipe and channel turbulence

## Result

We establish a unified hydrodynamic and field-theoretic renormalization-group (RG) mechanism resolving why pressure-driven wide plane Poiseuille (channel) flow diverges from the $(2+1)$-dimensional directed-percolation (DP) universality class, in sharp contrast to $180^\circ$-rotation-symmetric planar shear flows (plane Couette and Waleffe flow) and $(1+1)$D straight pipe flow.

1. **Hydrodynamic symmetry classification from depth-averaged incompressible Navier–Stokes equations**:
   - In **wide plane Poiseuille flow (pPf)**, the imposed streamwise pressure gradient breaks the $180^\circ$ spanwise rotation symmetry $S: [u_x,u_y,u_z](x,y,z)\mapsto[-u_x,-u_y,u_z](-x,-y,z)$ (and its 2D depth-averaged projection $S_2$). Excess turbulent wall drag $-c_f\rho\,\mathbf{e}_x$ ($c_f > 0$) balanced by laminar Darcy wall friction $\gamma_0 = 3/\mathrm{Re}$ and 2D incompressibility $\nabla_\perp\cdot\bar{\mathbf{U}} = 0$ produces an $O(q^0)$, non-analytic 2D potential-dipole large-scale flow (LSF) at all scales $\ell \gg \ell_{\rm Darcy} \sim 50\text{--}100\,h$ and times $t \gg \gamma_0^{-1} \sim 220\text{--}233\,h/U_{\rm cl}$:
     $$\widehat{\bar{U}}_x(\mathbf{q}) = -g_0\,\frac{q_z^2}{q_x^2+q_z^2}\,\widehat{\rho}(\mathbf{q}), \qquad \widehat{\bar{U}}_z(\mathbf{q}) = +g_0\,\frac{q_x q_z}{q_x^2+q_z^2}\,\widehat{\rho}(\mathbf{q}), \qquad g_0 = \frac{c_f}{\gamma_0} > 0,$$
     reproducing the $r^{-2}$ irrotational dipolar far field measured in large-domain DNS by Kashyap, Duguet & Chantry (2020). Local Reynolds-number modulation $+\kappa \bar{U}_x \rho$ ($\kappa > 0$) generates a zero-derivative non-local cubic vertex $+\lambda\,\tilde{\rho}\rho(\mathcal{K}*\rho)$ in Reggeon Field Theory (RFT) with $\lambda = \kappa g_0 > 0$ and $\widehat{\mathcal{K}}(\mathbf{q}) = q_z^2/(q_x^2+q_z^2)$, possessing the same engineering scaling dimension as standard DP ($[\lambda] = [u_1] = \mu^{2-d/2}$, upper critical dimension $d_c = 4$).
   - In **$S$-symmetric planar flows (plane Couette and Waleffe flow)**, $S_2$ symmetry forbids both the monopolar drag force (yielding a quadrupolar far field $|\bar{\mathbf{U}}| \sim r^{-3}$, $\widehat{\bar{\mathbf{U}}} \sim O(q^1)\widehat{\rho}$) and linear $\tilde{\rho}\rho\bar{U}_x$ feedback. The leading $S_2$-allowed LSF couplings carry at least two derivatives ($O(q^2)$), scaling as $\mu^{-d/2}$ ($\mu^{-2}$ at $d_c=4$, $\mu^{-1}$ at $d=2$), so $(2+1)$D DP is symmetry-protected.
   - In **straight pipe flow** ($d_\perp = 0$), 1D mass conservation fixes the cross-sectionally averaged velocity $\bar{U}_x \equiv U_{\rm bulk}$ identically, leaving only exponentially screened radial-profile wake interactions ($l_c = 12 D$, Lemoult et al. 2024) that are strictly RG-irrelevant at $d_c = 4$.

2. **One-loop field-theoretic RG in $d = 4 - \epsilon$ (and massive $d=2$ Callan–Symanzik)**:
   - Coupling the dipolar vertex $+\lambda\,\tilde{\rho}\rho(\mathcal{K}*\rho)$ to anisotropic RFT ($\zeta \equiv D_\parallel/D_\perp \equiv s^2$) is multiplicatively closed at one loop: neither $\mathcal{K}(\mathbf{q}_1+\mathbf{q}_2)$ in $\Gamma_{12}$ nor any non-local momentum dependence in the noise vertex $\Gamma_{21}$ is generated at one loop.
   - All five anisotropic one-loop angular integrals on $S^3$ ($d_\parallel = 1, d_\perp = 3$) evaluate in elementary closed rational form in $s = \sqrt{D_\parallel/D_\perp}$:
     $$I_0(s) = \frac{1}{s},\quad I_1(s) = \frac{s+2}{(s+1)^2},\quad I_2(s) = \frac{s^2+3s+1}{(s+1)^3},\quad J_\parallel(s) = -\frac{4s^2}{(s+1)^3},\quad J_\perp(s) = \frac{4}{3(s+1)^3}.$$
   - **Linear instability of the DP fixed point**: At $(g^* = \epsilon s/3,\, w^* = 0)$, the dipolar coupling is strictly IR-relevant with universal eigenvalue
     $$y_w = +\frac{\epsilon}{3} + O(\epsilon^2) > 0,$$
     independent of $s$, invariant under constant kernel shifts $\mathcal{K} \to \mathcal{K} + c$, and identical across uniaxial $(1,3)$, symmetric $(2,2)$, and physical 2D $(1,1)$ massive Callan–Symanzik schemes.
   - **One-loop Cauchy–Schwarz no-go theorem**: Because $I_0(s)I_2(s) - I_1(s)^2 = \dfrac{1}{s(s+1)^4} > 0$ for all $s > 0$, any putative fixed point with $w \neq 0$ satisfies $\left.dg/d\ell\right|_{dw/d\ell=0} = -\langle (g + w\mathcal{K})^2/e^2\rangle < 0$, ruling out all finite perturbative $w \neq 0$ fixed points at one loop.
   - **Fluctuation-induced subcritical runaway and anisotropy**: Every $w_0 > 0$ trajectory drives $g(\ell)$ negative at a finite RG scale $\ell_{\rm cross}$ while $g(\ell) + w(\ell) > 0$ (producing an angularly selective instability for spanwise-extended modes with $q_\perp^2/q^2 < |g|/w$), followed by finite-scale blowup $g(\ell) \sim -s_*/[3(\ell_* - \ell)]$, $w(\ell) \sim C(\ell_* - \ell)^{-2/3}$, while the diffusivity ratio $s(\ell) = \sqrt{D_\parallel/D_\perp}$ strictly decreases ($ds/d\ell = -\frac{ws}{3(s+1)^3} < 0$) to a finite limit $s_* < s_0$.

3. **Non-perturbative $(2+1)$D stochastic PDE verification at $d = 2$**:
   - Direct simulations of the minimal $(2+1)$D dipolar RFT Langevin equation using the Dornic–Chaté–Muñoz absorbing-state integrator with strictly positive bare stabilization $u_1 + \lambda\widehat{\mathcal{K}}(\mathbf{q}) \ge u_1 = 0.1 > 0$ confirm that: (i) the deterministic ($\sigma = 0$) PDE has a homogeneous continuous transition at $a = 0$ with zero instability; (ii) pure $(2+1)$D DP and $S_2$-symmetric Couette quadrupolar LSF ($O(q^2)$) controls remain continuous, non-hysteretic, and isotropic ($P_x/P_z \approx 0.8\text{--}1.3$); (iii) **both** the neutral dipolar kernel ($\widehat{\mathcal{K}}(\mathbf{0}) = 1/2$, identical mean-field equation to pure DP) and the constant-pressure-gradient dipolar kernel ($\widehat{\mathcal{K}}(\mathbf{0}) = 1$, negative global feedback) exhibit a **fluctuation-induced discontinuous, hysteretic transition to spanwise-extended laminar-turbulent bands** ($P_x/P_z \approx 4\times 10^3$ at $L=64$ and $\approx 2\times 10^4$ at $L=128$) at control parameters strictly below the pure DP threshold $a_c^{\rm DP}$, converging under timestep refinement and sharpening with system size.

## Claim

partial result

## Which open part

This contribution addresses the **wide plane Poiseuille (channel) flow** half of PC-000741—specifically determining how the $1/r^2$ incompressible 2D dipolar large-scale flow modifies the asymptotic $(2+1)$D directed-percolation transition—and provides the unified symmetry-and-RG criterion separating channel flow from plane Couette/Waleffe flow and straight pipe flow.

What remains open (and why this is a `partial result` rather than a `full solution`):
- **Plane Poiseuille flow**: Our RG proof is perturbative at one loop (two-loop $O(w^2)$ diagrams can generate higher non-local vertices $\mathcal{K}(\mathbf{q}_1)\mathcal{K}(\mathbf{q}_2)$), and our non-perturbative $d=2$ SPDE verification studies the minimal depth-averaged scalar-activity dipolar RFT rather than full 3D Navier–Stokes DNS. In full 3D channel flow, oblique band orientation ($\theta \approx 40^\circ$, two mirror species $X_\pm$) and deterministic downstream-tip streak generation arise from 3D wall-normal shear advection and local inflectional tip instability (Marensi, Yalnız & Hof 2023; Zhang & Tao 2023; Mukund et al. 2025) beyond a single 2D scalar field; determining whether full 3D Navier–Stokes DNS at extreme aspect ratios ($L_x, L_z \gg 10^3\,h$, $t \gg 10^6$) realizes a first-order jump, a two-step transition, or a distinct non-DP critical point at $\mathrm{Re}_c \approx 650\text{--}700$ remains open computationally.
- **Straight pipe flow**: Direct 3D Navier–Stokes DNS or direct laboratory observation inside Lemoult et al.'s (2024) $\sim 0.05\%$ ($\Delta\mathrm{Re} \approx 1.02$) asymptotic DP scaling window above $\mathrm{Re}_c \approx 2040.22$ remains open; our framework clarifies structurally why pipe flow has no relevant long-range dipolar LSF ($d_\perp = 0$).

## Derivation

### 1. Depth-Averaged Incompressible Navier–Stokes Derivation of the Dipolar LSF Vertex

Consider incompressible Newtonian flow between rigid parallel plates at $y = \pm h$ (non-dimensionalized by half-gap $h$ and laminar centerline velocity $U_{\rm cl}$, with $\mathrm{Re} = U_{\rm cl} h/\nu$ and parabolic laminar base flow $U_L(y) = 1 - y^2$, bulk velocity $U_b = 2/3$). Define the depth-averaged horizontal perturbation velocity $\bar{\mathbf{U}}(x,z,t) = \frac{1}{2}\int_{-1}^{1} [u_x - U_L(y),\, u_z]\,dy$ and scalar coarse-grained turbulent activity $\rho(x,z,t) \ge 0$. Integrating $\nabla\cdot\mathbf{u} = 0$ over $y \in [-1,1]$ with no-slip boundary conditions $u_y|_{y=\pm 1} = 0$ gives the divergence-free 2D constraint
$$\nabla_\perp \cdot \bar{\mathbf{U}} \equiv \partial_x \bar{U}_x + \partial_z \bar{U}_z = 0.$$
Depth-averaging the horizontal Navier–Stokes momentum equations in the far field where the wall-normal profile relaxes to the lowest no-slip Poiseuille mode $u_\perp(x,y,z,t) \approx \frac{3}{2}(1-y^2)\bar{\mathbf{U}}(x,z,t)$ yields:
- **Darcy wall friction**: $\frac{1}{2\mathrm{Re}}\int_{-1}^1 \partial_y^2\left[\frac{3}{2}(1-y^2)\bar{\mathbf{U}}\right] dy = -\gamma_0 \bar{\mathbf{U}}$ with $\gamma_0 = 3/\mathrm{Re} > 0$.
- **Depth-averaged laminar advection speed**:
  $$c_{\rm adv} = \frac{1}{2}\int_{-1}^1 (1 - y^2)\cdot\frac{3}{2}(1 - y^2)\,dy = \frac{4}{5} = 0.800\,U_{\rm cl}.$$
  This agrees closely with measured streamwise convection velocities of transitional pPf bands near $\mathrm{Re} = 655\text{--}700$: $v_p = 0.80\,U_{\rm cl}$ (Shimizu & Manneville 2019), $0.836\,U_{\rm cl}$ (Tao, Eckhardt & Xiong 2018), $0.847\,U_{\rm cl}$ (Xu & Song 2022), and $0.8667\,U_{\rm cl}$ (Zhang & Tao 2023).

In a frame comoving at speed $v_p$ ($\Delta c \equiv c_{\rm adv} - v_p$), the linearized depth-averaged momentum equation forced by the coarse-grained turbulent body force $\mathbf{F}_{\rm turb}$ is
$$(\partial_t + \Delta c\,\partial_x + \gamma_0 - \mathrm{Re}^{-1}\nabla_\perp^2)\bar{\mathbf{U}} = -\nabla_\perp \bar{p} + \mathbf{F}_{\rm turb}, \qquad \nabla_\perp \cdot \bar{\mathbf{U}} = 0.$$

**Case A: Plane Poiseuille flow ($S$-broken by imposed pressure gradient).**
Because turbulent patches have higher wall shear stress than laminar Poiseuille flow, the leading coarse-grained force is a monopolar streamwise drag $\mathbf{F}_{\rm turb} = -c_f \rho\,\mathbf{e}_x$ ($c_f > 0$). Transforming to Fourier space $(\mathbf{q},\omega)$ with $\mathbf{q} = (q_x, q_z)$ and eliminating $\widehat{\bar{p}}$ via $\mathbf{q}\cdot\widehat{\bar{\mathbf{U}}} = 0$ gives
$$\widehat{\bar{U}}_x(\mathbf{q},\omega) = -\frac{c_f}{\gamma_0 - i\omega + i\Delta c\,q_x + \mathrm{Re}^{-1} q^2}\,\frac{q_z^2}{q_x^2 + q_z^2}\,\widehat{\rho}(\mathbf{q},\omega), \qquad \widehat{\bar{U}}_z(\mathbf{q},\omega) = +\frac{c_f}{\gamma_0 - i\omega + i\Delta c\,q_x + \mathrm{Re}^{-1} q^2}\,\frac{q_x q_z}{q_x^2 + q_z^2}\,\widehat{\rho}(\mathbf{q},\omega).$$
Because $\gamma_0 = 3/\mathrm{Re} > 0$ is a strictly positive friction mass, the viscous, comoving-advective, and unsteady terms become negligible for
$$\ell \gg \ell_{\rm visc} = \frac{2\pi}{\sqrt{\mathrm{Re}\,\gamma_0}} = \frac{2\pi}{\sqrt{3}}\,h \approx 3.63\,h, \qquad \ell \gg \ell_{\rm Darcy} = \frac{2\pi|\Delta c|}{\gamma_0} \approx 0\text{--}97.8\,h, \qquad t \gg \tau_D = \gamma_0^{-1} = \frac{\mathrm{Re}}{3} \approx 218\text{--}233\,h/U_{\rm cl}.$$
For comparison, saturated isolated pPf band lifetimes already reach $\tau = 5.9\times 10^3$ to $9.1\times 10^4\,h/U_{\rm cl}$ at $\mathrm{Re} = 650\text{--}670$ (Wu & Song 2026), two orders of magnitude longer than $\tau_D$. In the asymptotic infrared (IR) regime ($\ell \gg \ell_{\rm Darcy}$, $t \gg \tau_D$), $\bar{\mathbf{U}}$ is adiabatically slaved to $\rho$ via the $O(q^0)$ 2D potential dipole
$$\widehat{\bar{U}}_x(\mathbf{q}) = -g_0\,\widehat{\mathcal{K}}(\mathbf{q})\,\widehat{\rho}(\mathbf{q}), \qquad \widehat{\mathcal{K}}(\mathbf{q}) \equiv \frac{q_z^2}{q_x^2 + q_z^2}, \qquad g_0 = \frac{c_f}{\gamma_0} > 0.$$
For a localized turbulent spot $\rho(\mathbf{r}) = Q\,\delta(\mathbf{r})$, inverting the Fourier transform gives the irrotational far field
$$\bar{U}_x(\mathbf{r}) = -\frac{g_0 Q}{2\pi}\,\frac{\cos 2\phi}{r^2}, \qquad \bar{U}_z(\mathbf{r}) = -\frac{g_0 Q}{2\pi}\,\frac{\sin 2\phi}{r^2},$$
with streamwise retardation upstream/downstream ($\phi = 0,\pi$: $\bar{U}_x < 0$) and spanwise bypass acceleration on the flanks ($\phi = \pm\pi/2$: $\bar{U}_x > 0$), matching Kashyap, Duguet & Chantry (2020) (measured decay exponent $\alpha(\bar{U}_x) = 1.94\text{--}1.98$, dipolar energy fraction $\hat{f}_1 > 0.8$).

Since local turbulent proliferation increases with local Reynolds number $\mathrm{Re}_{\rm loc} = \mathrm{Re}(1 + \bar{U}_x/U_b)$ (Wu & Song 2026 measure $|d\ln\tau/d\ln\mathrm{Re}| = 88.9\text{--}91.6$ at $\mathrm{Re} = 650\text{--}670$), the leading coupling of $\bar{\mathbf{U}}$ to the RFT activity $\rho$ is the local growth-rate modulation $+\kappa\bar{U}_x\rho$ ($\kappa > 0$), yielding the non-local damping term $-\lambda\,\rho(\mathcal{K}*\rho)$ in $\partial_t\rho$ with $\lambda = \kappa g_0 > 0$. By contrast, the advection coupling $\bar{\mathbf{U}}\cdot\nabla\rho$ carries an extra spatial derivative and scales as $\mu^{1-d/2}$, which is RG-irrelevant at $d_c = 4$. The zero-mode value $\widehat{\mathcal{K}}(\mathbf{0})$ encodes the global driving condition: $\widehat{\mathcal{K}}(\mathbf{0}) = 0$ for constant mass flux (CMF), $\widehat{\mathcal{K}}(\mathbf{0}) = 1$ for constant pressure gradient (CPG), and $\widehat{\mathcal{K}}(\mathbf{0}) = 1/2$ for a neutral diagnostic control with zero global shift relative to local DP.

**Case B: $S$-symmetric planar flows (plane Couette and Waleffe flow).**
Both pCf and Wf preserve $S$, whose depth-averaged projection is $S_2: (\bar{U}_x,\bar{U}_z)(x,z)\mapsto(-\bar{U}_x,\bar{U}_z)(-x,z)$ with $\rho(x,z)\mapsto+\rho(-x,z)$. Under $S_2$, the monopolar force $-c_f\rho\,\mathbf{e}_x$ is forbidden; the leading allowed force is the divergence of a Reynolds-stress tensor $\mathbf{F}_{\rm turb} = \nabla_\perp\cdot\boldsymbol{\sigma}(\rho) \sim O(q^1)\rho$, producing a quadrupolar far field $|\bar{\mathbf{U}}| \sim r^{-3}$, $\widehat{\bar{\mathbf{U}}} \sim O(q^1)\widehat{\rho}$ (confirmed in DNS for both pCf and Wf by Kashyap et al. 2020: $\alpha = 2.97\text{--}3.02$, $\hat{f}_2 > 0.9$, $\hat{f}_1 < 0.02$). Moreover, $S_2$ simultaneously forbids the linear coupling $\tilde{\rho}\rho\bar{U}_x$. The leading $S_2$-invariant couplings ($\tilde{\rho}\rho\,\partial_x\bar{U}_x$ and $\tilde{\rho}\,\bar{\mathbf{U}}\cdot\nabla\rho$) therefore carry at least two powers of $q$ once $\bar{\mathbf{U}} \sim O(q^1)\rho$ is eliminated, giving canonical coupling dimension $[\lambda_{\rm pCf}] = [u_1]\mu^{-2} = \mu^{-d/2}$ ($-2$ at $d_c = 4$ and $-1$ at $d = 2$): strictly RG-irrelevant.

**Case C: Straight circular pipe flow ($d_\perp = 0$).**
In 1D, incompressibility $\partial_x\bar{U}_x = 0$ enforces $\bar{U}_x(x,t) \equiv U_{\rm bulk}$ everywhere; radial profile blunting decays exponentially with $l_c = 12\,D$ (Lemoult et al. 2024), so all local puff-interaction operators scale with negative dimension $y_{\alpha\beta\gamma} = 2(2-\alpha-\gamma)-\beta\gamma < 0$ at $d_c = 4$, leaving $(1+1)$D DP intact.

---

### 2. One-Loop Field-Theoretic RG of Dipolar-LSF-Coupled Reggeon Field Theory

We analyze the Janssen–De Dominicis response-field action in $d = 4 - \epsilon$ spatial dimensions, decomposing $\mathbf{q} = (q_\parallel, \mathbf{q}_\perp) \in \mathbb{R}^{d_\parallel} \times \mathbb{R}^{d_\perp}$ with primary physical continuation $(d_\parallel = 1,\, d_\perp = 3 - \epsilon)$ (and cross-checking symmetric $(2,2)$ and fixed-dimension 2D $(1,1)$):
$$\mathcal{S}[\tilde{\rho},\rho] = \int d^d x\,dt\,\Big[\tilde{\rho}\big(\partial_t + r - D_\parallel\partial_\parallel^2 - D_\perp\nabla_\perp^2\big)\rho + u_1\,\tilde{\rho}\rho^2 - u_2\,\tilde{\rho}^2\rho + \lambda\,\tilde{\rho}\rho(\mathcal{K}*\rho)\Big],$$
where $\widehat{\mathcal{K}}(\mathbf{q}) = q_\perp^2/(q_\parallel^2 + q_\perp^2) = \sin^2\theta$. The bare two-point and three-point vertex functions are
$$\Gamma_{11}^{(0)}(\mathbf{p},\omega) = -i\omega + E(\mathbf{p}) + r, \qquad \Gamma_{12}^{(0)}(\mathbf{q}_1,\mathbf{q}_2) = 2u_1 + \lambda\big[\widehat{\mathcal{K}}(\mathbf{q}_1) + \widehat{\mathcal{K}}(\mathbf{q}_2)\big], \qquad \Gamma_{21}^{(0)}(\mathbf{p}_1,\mathbf{p}_2) = -2u_2,$$
with $E(\mathbf{q}) \equiv D_\parallel q_\parallel^2 + D_\perp q_\perp^2 = D_\perp q^2 e(\theta)$, $e(\theta) \equiv \zeta\cos^2\theta + \sin^2\theta$, and diffusivity anisotropy ratio $\zeta \equiv D_\parallel/D_\perp \equiv s^2 > 0$. Define dimensionless couplings (with $K_4 = S_4/(2\pi)^4 = 1/(8\pi^2)$)
$$g \equiv \frac{u_1 u_2 K_4}{D_\perp^2}, \qquad w \equiv \frac{\lambda u_2 K_4}{D_\perp^2}.$$

#### 2.1 One-Loop Diagrams and Multiplicative Closure

1. **Self-energy $\Sigma(\mathbf{p},\omega)$**:
   $$\Sigma(\mathbf{p},\omega) = u_2 \int \frac{d^d q}{(2\pi)^d}\,\frac{2u_1 + \lambda\big[\widehat{\mathcal{K}}(\mathbf{q}+\mathbf{p}/2) + \widehat{\mathcal{K}}(\mathbf{q}-\mathbf{p}/2)\big]}{-i\omega + 2E(\mathbf{q}) + \frac{1}{2}E(\mathbf{p}) + 2r}.$$
   Expanding in $\omega$, $r$, and $\mathbf{p}$ (verified against the unshifted loop momentum $\mathbf{k} = \mathbf{q}+\mathbf{p}/2$ to confirm zero surface-term discrepancy in dimensional regularization), the UV $1/\epsilon$ poles give:
   - Wavefunction renormalization: $Z_\phi = 1 - \frac{1}{2\epsilon}(g I_0 + w I_1)$.
   - Diffusivities:
     $$Z_{D_\parallel} = 1 - \frac{1}{4\epsilon}(g I_0 + w I_1) - \frac{w}{8\zeta\epsilon}J_\parallel, \qquad Z_{D_\perp} = 1 - \frac{1}{4\epsilon}(g I_0 + w I_1) - \frac{w}{8\epsilon}J_\perp,$$
     where for $n = 0,1,2$ and normalized polar averages $\langle F(\theta)\rangle_{S^3} = \frac{4}{\pi}\int_0^{\pi/2} F(\theta)\sin^2\theta\,d\theta$,
     $$I_n(s) \equiv \left\langle \frac{\sin^{2n}\theta}{e(\theta)^2}\right\rangle_{S^3}, \qquad J_\parallel(s) \equiv \left\langle \frac{2\sin^2\theta(4\cos^2\theta - 1)}{e(\theta)}\right\rangle_{S^3}, \qquad J_\perp(s) \equiv \left\langle \frac{2\cos^2\theta(1 - \frac{4}{3}\sin^2\theta)}{e(\theta)}\right\rangle_{S^3}.$$

2. **Cubic interaction vertex $\Gamma_{12}(\mathbf{q}_1,\mathbf{q}_2)$**:
   The one-loop triangle diagram sums the two external-leg permutations with large internal loop momentum $\mathbf{k} \gg \mathbf{q}_1, \mathbf{q}_2$:
   $$\Gamma_{12}^{(1)}(\mathbf{q}_1,\mathbf{q}_2) = -2u_2 \int \frac{d^d k}{(2\pi)^d}\,\frac{1}{4[E(\mathbf{k})+r]^2}\Big[\Gamma_{12}^{(0)}(\mathbf{q}_2,-\mathbf{k})\,\Gamma_{12}^{(0)}(\mathbf{k},-\mathbf{k}) + (\mathbf{q}_1 \leftrightarrow \mathbf{q}_2)\Big].$$
   Since $\Gamma_{12}^{(0)}(\mathbf{q}_2,-\mathbf{k}) = 2u_1 + \lambda\widehat{\mathcal{K}}(\mathbf{q}_2) + \lambda\widehat{\mathcal{K}}(\mathbf{k})$ and $\Gamma_{12}^{(0)}(\mathbf{k},-\mathbf{k}) = 2u_1 + 2\lambda\widehat{\mathcal{K}}(\mathbf{k})$ (using even parity $\widehat{\mathcal{K}}(-\mathbf{k}) = \widehat{\mathcal{K}}(\mathbf{k})$), the external-momentum dependence factorizes strictly into the two bare structures $1$ and $\widehat{\mathcal{K}}(\mathbf{q}_1) + \widehat{\mathcal{K}}(\mathbf{q}_2)$—no $\widehat{\mathcal{K}}(\mathbf{q}_1+\mathbf{q}_2)$ or $\widehat{\mathcal{K}}(\mathbf{q}_1)\widehat{\mathcal{K}}(\mathbf{q}_2)$ pole is generated at one loop! Extracting the UV poles yields
   $$u_{1,\mathrm{eff}} = u_1 - \frac{1}{\epsilon}\big(2 u_1 g I_0 + 3 u_1 w I_1 + \lambda w I_2\big), \qquad \lambda_{\mathrm{eff}} = \lambda\left[1 - \frac{1}{\epsilon}\big(g I_0 + w I_1\big)\right].$$
   Crucially, because the non-local factor $\lambda\widehat{\mathcal{K}}(\mathbf{q}_i)$ attaches to only one external leg of the triangle, its one-loop vertex screening $-g I_0/\epsilon$ is **half as strong** as the local DP screening $-2g I_0/\epsilon$ of $u_1$. Simultaneously, the pure dipolar loop generates a local counterterm $-\lambda w I_2/\epsilon$ in $u_1$ (driving bare $g$ negative when $w$ grows).

3. **Noise vertex $\Gamma_{21}(\mathbf{p}_1,\mathbf{p}_2)$**:
   The one-loop triangle for $\Gamma_{21}$ contains two $\Gamma_{21}^{(0)} = -2u_2$ vertices and a single $\Gamma_{12}^{(0)}(\mathbf{k}-\mathbf{p}_1, \mathbf{p}_1+\mathbf{p}_2-\mathbf{k})$ vertex whose both $\rho$-legs are internal. In the UV limit $k \gg p_1, p_2$, this vertex approaches $2(u_1 + \lambda\widehat{\mathcal{K}}(\mathbf{k}))$, independent of external momenta. Thus no non-local noise vertex is generated at one loop, and
   $$u_{2,\mathrm{eff}} = u_2\left[1 - \frac{2}{\epsilon}\big(g I_0 + w I_1\big)\right].$$

#### 2.2 Elementary Closed-Form Evaluation of All Five Angular Integrals

Substituting $t = \tan\theta \in [0,\infty)$ ($\cos^2\theta = (1+t^2)^{-1}$, $\sin^2\theta = t^2(1+t^2)^{-1}$, $e(\theta) = (t^2+s^2)(1+t^2)^{-1}$) converts the $S^3$ measure into rational integrals on $[0,\infty)$ generated from the elementary identity
$$G(a,b) \equiv \frac{4}{\pi}\int_0^\infty \frac{t^2\,dt}{(t^2+a^2)(t^2+b^2)} = \frac{2}{a+b} \qquad (a,b > 0).$$
Differentiating with respect to $a^2$ and $b^2$ ($\partial_{a^2} = \frac{1}{2a}\partial_a$) gives:
- $H_1(a,b) = G(a,b) = \frac{2}{a+b}$, $H_2(a,b) \equiv \frac{4}{\pi}\int_0^\infty \frac{t^2\,dt}{(t^2+a^2)^2(t^2+b^2)} = -\partial_{a^2}H_1 = \frac{1}{a(a+b)^2}$, $H_3(a,b) \equiv \frac{4}{\pi}\int_0^\infty \frac{t^2\,dt}{(t^2+a^2)^3(t^2+b^2)} = -\frac{1}{2}\partial_{a^2}H_2 = \frac{3a+b}{4a^3(a+b)^3}$.
- Setting $a = 1, b = s$:
  1. $I_0(s) = \frac{4}{\pi}\int_0^\infty \frac{t^2}{(t^2+s^2)^2}\,dt = \frac{1}{s}$.
  2. $I_1(s) = \frac{4}{\pi}\int_0^\infty \frac{t^4}{(t^2+1)(t^2+s^2)^2}\,dt = I_0(s) - H_2(s,1) = \frac{1}{s} - \frac{1}{s(s+1)^2} = \frac{s+2}{(s+1)^2}$.
  3. From $\partial_{a^2}\partial_{b^2}G(a,b) = \frac{1}{ab(a+b)^3}$, we obtain $\frac{4}{\pi}\int_0^\infty \frac{t^4}{(t^2+1)^2(t^2+s^2)^2}\,dt = \frac{1}{(s+1)^3}$ and therefore
     $$I_2(s) = \frac{4}{\pi}\int_0^\infty \frac{t^6}{(t^2+1)^2(t^2+s^2)^2}\,dt = I_1(s) - \frac{1}{(s+1)^3} = \frac{s^2+3s+1}{(s+1)^3}.$$
  4. Writing $t^4(3-t^2) = t^2[-(t^2+1)^2 + 5(t^2+1) - 4]$ gives
     $$J_\parallel(s) = 2\big[-H_1(1,s) + 5H_2(1,s) - 4H_3(1,s)\big] = 2\left[-\frac{2}{s+1} + \frac{5}{(s+1)^2} - \frac{s+3}{(s+1)^3}\right] = -\frac{4s^2}{(s+1)^3}.$$
  5. Writing $1 - \frac{1}{3}t^2 = \frac{4}{3} - \frac{1}{3}(t^2+1)$ gives
     $$J_\perp(s) = 2\left[\frac{4}{3}H_3(1,s) - \frac{1}{3}H_2(1,s)\right] = \frac{2}{3}\left[\frac{s+3}{(s+1)^3} - \frac{1}{(s+1)^2}\right] = \frac{4}{3(s+1)^3}.$$

Two exact algebraic identities follow immediately for all $s > 0$:
$$I_0(s)I_2(s) - I_1(s)^2 = \frac{(s^2+3s+1)(s+1) - s(s+2)^2}{s(s+1)^4} = \frac{1}{s(s+1)^4} > 0,$$
$$J_\parallel(s) - s^2 J_\perp(s) = -\frac{16 s^2}{3(s+1)^3} < 0.$$

#### 2.3 One-Loop IR RG Flow, Instability Eigenvalue, and Cauchy–Schwarz No-Go Theorem

Combining $Z_\phi^{-3/2} = 1 + \frac{3}{4\epsilon}(g I_0 + w I_1)$ with $Z_{D_\parallel}, Z_{D_\perp}$ and the bare-to-renormalized relations $g_0 = \mu^\epsilon[g + C_g/\epsilon]$, $w_0 = \mu^\epsilon[w + C_w/\epsilon]$, $\zeta_0 = \zeta[1 - \frac{w}{8\epsilon}(J_\parallel/\zeta - J_\perp)]$, we obtain the one-loop IR flow equations ($d/d\ell \equiv -\mu\partial_\mu$):
$$\frac{dg}{d\ell} = \epsilon g - \Big(3 g^2 I_0(s) + 4 g w I_1(s) + \frac{1}{4} g w J_\perp(s) + w^2 I_2(s)\Big) = \epsilon g - \frac{3}{s}g^2 - \frac{12s^2+36s+25}{3(s+1)^3}gw - \frac{s^2+3s+1}{(s+1)^3}w^2,$$
$$\frac{dw}{d\ell} = \epsilon w - w\Big(2 g I_0(s) + 2 w I_1(s) + \frac{1}{4} w J_\perp(s)\Big) = \epsilon w - w\left[\frac{2}{s}g + \frac{6s^2+18s+13}{3(s+1)^3}w\right],$$
$$\frac{ds}{d\ell} = \frac{w}{16 s}\big[J_\parallel(s) - s^2 J_\perp(s)\big] = -\frac{w s}{3(s+1)^3}.$$

**Proposition 1 (Universal instability of the DP fixed point).** At the DP fixed point $(g^* = \epsilon s/3,\, w^* = 0)$ (for any $s > 0$), the linearized stability matrix for $(g,w)$ is upper triangular with eigenvalues
$$y_g = \epsilon - 6 g^* I_0(s) = -\epsilon, \qquad y_w = \epsilon - 2 g^* I_0(s) = +\frac{\epsilon}{3} > 0.$$
Thus the dipolar LSF coupling is strictly IR-relevant at the DP fixed point, independent of $s$. Under any constant shift $\widehat{\mathcal{K}}(\mathbf{q}) \to \widehat{\mathcal{K}}(\mathbf{q}) + c$ (corresponding to CMF vs CPG vs neutral global feedback), $I_1 \to I_1 + c I_0$, $I_2 \to I_2 + 2c I_1 + c^2 I_0$, while $I_0$, $J_\parallel$, $J_\perp$, $y_w = +\epsilon/3$, and the determinant $I_0 I_2 - I_1^2$ are strictly invariant. (In the degenerate constant-kernel limit $\widehat{\mathcal{K}} \equiv c$, $I_0 I_2 - I_1^2 = 0$ and the single physical coupling $G = g + cw$ obeys the standard DP flow $dG/d\ell = \epsilon G - 3I_0 G^2$.)

**Proposition 2 (One-loop Cauchy–Schwarz no-go theorem).** No finite perturbative fixed point with $w \neq 0$ exists for any $s > 0$.
*Proof.* Setting $dw/d\ell = 0$ with $w \neq 0$ forces $\epsilon = 2g I_0 + (2I_1 + \frac{1}{4}J_\perp)w$. Substituting this into $dg/d\ell$ cancels the $J_\perp$ term identically and yields
$$\left.\frac{dg}{d\ell}\right|_{dw/d\ell = 0} = -\big(g^2 I_0 + 2 g w I_1 + w^2 I_2\big) = -\left\langle \frac{\big(g + w\widehat{\mathcal{K}}(\theta)\big)^2}{e(\theta)^2}\right\rangle_{S^3} < 0,$$
where strict negativity follows from the non-constancy of $\widehat{\mathcal{K}}(\theta) = \sin^2\theta$ (Cauchy–Schwarz determinant $I_0 I_2 - I_1^2 = [s(s+1)^4]^{-1} > 0$). Moreover, $ds/d\ell < 0$ for all $w > 0, s > 0$. $\square$

**Dimensional robustness.** The proof of Propositions 1 and 2 uses only the ratio $1/2$ between vertex renormalizations of $\lambda$ and $u_1$ and the strict Cauchy–Schwarz inequality $\mathrm{Var}_{e^{-2}}(\widehat{\mathcal{K}}) > 0$. In both the symmetric 4D continuation $(d_\parallel = 2, d_\perp = 2)$ and the fixed-dimension physical 2D $(d_\parallel = 1, d_\perp = 1)$ massive Callan–Symanzik scheme (where $I_0^{(2\mathrm{D})} = 1/s$, $I_1^{(2\mathrm{D})} = 1/(s+1)$, $I_2^{(2\mathrm{D})} = (2s+1)/[2(s+1)^2]$, and $I_0^{(2\mathrm{D})}I_2^{(2\mathrm{D})} - (I_1^{(2\mathrm{D})})^2 = [2s(s+1)^2]^{-1} > 0$), $y_w > 0$ and the Cauchy–Schwarz no-go hold identically.

**Asymptotic finite-scale runaway.** Because $dg/d\ell$ contains the negative term $-w^2 I_2$ while $w$ grows near DP as $w(\ell) \sim w_0 e^{\epsilon \ell/3}$, every trajectory with $w_0 > 0$ crosses $g(\ell_{\rm cross}) = 0$ at a finite scale $\ell_{\rm cross}$ while $w(\ell_{\rm cross}) > 0$ (hence $g + w > 0$). Immediately past $\ell_{\rm cross}$, the effective cubic coupling $g(\ell) + w(\ell)\widehat{\mathcal{K}}(\mathbf{q})$ becomes **negative for spanwise-extended modes** ($\widehat{\mathcal{K}}(\mathbf{q}) = q_\perp^2/q^2 < |g|/w$, i.e. $q_\perp \to 0$) while remaining **positive for streamwise-aligned modes** ($\widehat{\mathcal{K}} \to 1$), triggering an angularly selective fluctuation-induced first-order (subcritical) instability. In the asymptotic runaway approaching finite blowup scale $\ell_*$, balancing $dg/d\ell \approx -\frac{3}{s_*}g^2$ and $dw/d\ell \approx -\frac{2}{s_*}gw$ yields $g(\ell) \sim -\frac{s_*}{3(\ell_* - \ell)}$, $w(\ell) \sim C(\ell_* - \ell)^{-2/3}$, and a finite limiting anisotropy $s_* < s_0$ (spanwise spreading outpaces streamwise spreading since $\int^{\ell_*} w(\ell)\,d\ell < \infty$).

---

### 3. Non-Perturbative $(2+1)$D Stochastic PDE Mechanism at $d = 2$

To test the one-loop runaway non-perturbatively in physical $d = 2$, we simulate the minimal dipolar RFT Langevin equation stabilized by a quartic coupling $u_4 > 0$:
$$\partial_t \rho = D\nabla^2 \rho + a\rho - u_1\rho^2 - u_4\rho^3 - \lambda\,\rho(\mathcal{K}*\rho) + \sigma\sqrt{\rho}\,\eta(\mathbf{x},t), \qquad \langle\eta(\mathbf{x},t)\eta(\mathbf{x}',t')\rangle = \delta(\mathbf{x}-\mathbf{x}')\delta(t-t'),$$
using the absorbing-state-preserving split-step Dornic–Chaté–Muñoz Poisson–Gamma algorithm paired with spectral 2D FFT evaluation of $\mathcal{K}*\rho$. Crucially, we choose $u_1 = 0.1 > 0$, $u_4 = 0.05 > 0$, $\lambda = 6.0 > 0$, and $\widehat{\mathcal{K}}(\mathbf{q}) = \tilde{q}_z^2/(\tilde{q}_x^2 + \tilde{q}_z^2) \ge 0$ ($\tilde{q}_\alpha^2 = 4\sin^2(q_\alpha/2)$), so the bare cubic coefficient $u_1 + \lambda\widehat{\mathcal{K}}(\mathbf{q}) \ge 0.1 > 0$ is **strictly positive for every wavevector**. Thus the deterministic ($\sigma = 0$) PDE has no pattern-forming or subcritical instability whatsoever; any jump or banding must be strictly fluctuation-induced.

The real-space physical mechanism mirrors the RG instability directly: multiplicative noise shifts the local critical point upward by $\Delta a_c \propto \sigma^2 u_{\rm eff}$. Compact isotropic turbulent spots experience the angularly averaged dipolar damping $u_{\rm spot} = u_1 + \frac{1}{2}\lambda$ (threshold $a_c^{\rm DP}$), whereas spanwise-extended bands ($q_z \to 0$) cannot be bypassed by the incompressible 2D flow ($\widehat{\mathcal{K}}(q_x,0) = 0$) and experience only $u_{\rm band} = u_1 \ll u_{\rm spot}$, allowing self-sustained banded states to persist subcritically at $a_c^{\rm band} < a < a_c^{\rm DP}$ where isolated spots decay to the absorbing laminar state.

## Verification

All analytical identities, RG ODE trajectories, hydrodynamic parameters from primary sources, and $(2+1)$D SPDE tests are verified by `verify.py` (Python 3 stdlib + `numpy` + `scipy`, zero network access, runtime `28.74 s`, exit code `0`).

### 1. One-Loop RG Identities and Trajectories
- **4D Hessian & loop-momentum shift check**: Finite-difference verification of $q^2\partial_\parallel^2\widehat{\mathcal{K}}$ and $q^2\frac{1}{3}\sum_i\partial_{\perp,i}^2\widehat{\mathcal{K}}$ passes to max error $3.27\times 10^{-8}$; unshifted vs shifted one-loop self-energy UV log coefficients agree across $\zeta \in \{0.25,0.5,1,2,4\}$ to $5.55\times 10^{-17}$.
- **Closed-form rational integrals**: All five closed forms $I_0, I_1, I_2, J_\parallel, J_\perp$ agree with adaptive quadrature over $s \in [0.01, 10]$ to max relative error $6.09\times 10^{-13}$. Standard 1-loop DP exponents ($g^*=\epsilon/3$, $z=2-\epsilon/12$, $\nu_\perp = 1/2+\epsilon/16$, $\beta = 1-\epsilon/6$) are recovered at $w = 0, s = 1$.
- **Instability, shift invariance & dimensional robustness**: Numerical Jacobian at $(g^* = \epsilon s/3, w^* = 0)$ gives $(y_g, y_w) = (-\epsilon, +\epsilon/3)$ to $<10^{-10}$ for all tested $s$, invariant under $\widehat{\mathcal{K}} \to \widehat{\mathcal{K}} + c$; symmetric $(2,2)$ at $d=4$ and physical 2D $(1,1)$ massive Callan–Symanzik both satisfy $I_0 I_2 - I_1^2 > 0$ and $ds/d\ell < 0$.
- **RG ODE runaway ($\epsilon = 1$, $s_0 = 1$)**:

| Initial couplings $(g_0, w_0)$ | $\ell_{\rm cross}$ ($g=0$) | $w(\ell_{\rm cross})$ | $s(\ell_{\rm cross})$ | Blowup $\ell_*$ | $s_*$ | $-3g(\ell_*-\ell)/s$ | $w/(-g)^{2/3}$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Near DP $(1/3,\, 0.01)$ | $11.3250$ | $0.4176$ | $0.9478$ | $15.8316$ | $0.6245$ | $1.00000$ | $3.0419$ |
| Moderate $(0.2,\, 0.1)$ | $3.9820$ | $0.4202$ | $0.9616$ | $8.5215$ | $0.6330$ | $1.00000$ | $3.0669$ |
| Strong $(0.1,\, 0.5)$ | $0.5025$ | $0.5293$ | $0.9893$ | $4.8910$ | $0.6502$ | $1.00000$ | $3.1200$ |

### 2. Quantitative Hydrodynamic Audit (Published Parameters)
- **Channel flow Darcy scales**: $c_{\rm adv} = 0.8000\,U_{\rm cl}$, $\ell_{\rm visc} = 3.63\,h$; at $\mathrm{Re} = 655\text{--}700$, $\tau_D = \mathrm{Re}/3 = 218.3\text{--}233.3\,h/U_{\rm cl}$ and $\ell_{\rm Darcy} = 0.0\,h$ (Shimizu & Manneville 2019, $v_p = 0.80$), $52.8\,h$ (Tao et al. 2018, $v_p = 0.836$), $64.5\,h$ (Xu & Song 2022, $v_p = 0.847$), and $97.8\,h$ (Zhang & Tao 2023, $v_p = 0.8667$).
- **Channel wall-drag & lifetime sensitivity**: Shimizu & Manneville (2019) transitional friction plateau $C_f = 4/19.47^2 = 0.010552$ (+18.6% above laminar $C_f^{\rm lam} = 0.008893$ at $\mathrm{Re} = 1200, \mathrm{Re}_b = 1012$); Wu & Song (2026) saturated isolated-band lifetime $\tau = \exp(0.13671\,\mathrm{Re} - 80.1794)$ gives $\tau = 5896.4\,h/U_{\rm cl}$ ($|d\ln\tau/d\ln\mathrm{Re}| = 88.86$) at $\mathrm{Re} = 650$ and $\tau = 90789.6\,h/U_{\rm cl}$ ($|d\ln\tau/d\ln\mathrm{Re}| = 91.60$) at $\mathrm{Re} = 670$.
- **Pipe flow benchmark**: Lemoult et al. (2024) SI fits give isolated crossing $\mathrm{Re}_\times = 2038.40$, $\tau_\times = 2.510\times 10^7\,D/U$ (vs the isolated-puff fits reviewed in Avila et al. 2023 Fig. 9a, giving $\mathrm{Re}_\times = 2036.67$, $\tau_\times = 1.830\times 10^7\,D/U$); the $0.05\%$ DP critical window above $\mathrm{Re}_c = 2040.22$ spans $\Delta\mathrm{Re} = 1.02$.

### 3. Non-Perturbative $(2+1)$D SPDE Results ($D = 0.25, u_4 = 0.05, \sigma = 1.5$)
Low-wavenumber anisotropy is quantified by $P_x/P_z \equiv \sum_{k_x=1}^{5}|\widehat{\rho}(k_x,0)|^2 / \sum_{k_z=1}^{5}|\widehat{\rho}(0,k_z)|^2$ (for spanwise-extended bands varying along $x$, $P_x/P_z \gg 1$; for isotropic DP, $P_x/P_z \approx 1$).

- **Deterministic control ($\sigma = 0$, `neutral_dip`, $\lambda = 6, u_1 = 0.1, L = 64$)**: Zero spatial instability (`spatial_std` $\le 2.31\times 10^{-3}$ for $a \in \{-0.2, 1.0, 2.0\}$); at $a = 2.0, \Delta t = 0.005$, $\langle\rho\rangle = 0.636983$ matches the homogeneous mean-field root $0.638584$ to $1.60\times 10^{-3}$.
- **Stochastic controls vs dipolar LSF ($\lambda = 6, u_1 = 0.1$, except `pure_dp` with $u_1 = 3.1, \lambda = 0$)**:

| Model & $(L,\Delta t)$ | $a$ | High IC ($\rho_0=1.0$) $\langle\rho\rangle$ | $P_x/P_z$ (hi) | Low IC ($\rho_0=0.03\text{--}0.05$) $\langle\rho\rangle$ | $P_x/P_z$ (lo) |
|---|---:|---:|---:|---:|---:|
| `pure_dp` $(64, 0.05)$ | $2.15$ | $0.0000$ | $0.0$ | $0.0000$ | $0.0$ |
| `pure_dp` $(64, 0.05)$ | $2.35$ | $0.0004$ | $1.2$ | $0.0000$ | $0.0$ |
| `pure_dp` $(64, 0.05)$ | $2.75$ | $0.2204$ | $0.8$ | $0.2248$ | $0.8$ |
| `quad_pcf` $(64, 0.05)$ [$O(q^2)$] | $2.50$ | $0.0000$ | $0.0$ | $0.0000$ | $0.0$ |
| `quad_pcf` $(64, 0.05)$ [$O(q^2)$] | $2.90$ | $0.0671$ | $0.9$ | $0.0645$ | $0.6$ |
| `quad_pcf` $(64, 0.05)$ [$O(q^2)$] | $3.30$ | $0.4076$ | $1.3$ | $0.4021$ | $1.2$ |
| `neutral_dip` $(64, 0.05)$ [$K(0)=0.5$] | $1.75$ | $0.0000$ | $0.0$ | $0.0000$ | $0.0$ |
| `neutral_dip` $(64, 0.05)$ [$K(0)=0.5$] | $1.95$ | $0.2963 \pm 0.0085$ | $3988.0$ | $0.0000$ | $0.0$ |
| `neutral_dip` $(64, 0.025)$ [$K(0)=0.5$] | $1.95$ | $0.3048 \pm 0.0076$ | $4604.9$ | $0.0000$ | $0.0$ |
| `neutral_dip` $(128, 0.05)$ [$K(0)=0.5$] | $1.95$ | $0.2806 \pm 0.0061$ | $19260.3$ | $0.0000$ | $0.0$ |
| `neutral_dip` $(128, 0.05)$ [$K(0)=0.5$] | $2.15$ | $0.3522 \pm 0.0033$ | $23782.0$ | $0.3471 \pm 0.0037$ | $25361.0$ |
| `cpg_dip` $(64, 0.05)$ [$K(0)=1.0$] | $2.05$ | $0.0002 \pm 0.0005$ | $1.2$ | $0.0000$ | $0.0$ |
| `cpg_dip` $(64, 0.05)$ [$K(0)=1.0$] | $2.25$ | $0.1917 \pm 0.0065$ | $2496.6$ | $0.0539 \pm 0.0273$ | $18.5$ |
| `cpg_dip` $(128, 0.05)$ [$K(0)=1.0$] | $2.25$ | $0.1760 \pm 0.0105$ | $6676.1$ | $0.1858 \pm 0.0059$ | $13412.2$ |

- **Real-space band structure** (`neutral_dip`, $L=64, a=2.05$, high IC): active area fraction ($\rho > 0.01$) is $0.1924$, with streamwise profile $\mathrm{std}_x(\bar{\rho}_z) = 0.7089$ ($\min = 0.0000$, $\max = 2.4609$, true laminar-turbulent band coexistence) vs spanwise profile $\mathrm{std}_z(\bar{\rho}_x) = 0.0210$ (ratio $33.7$).
- **Crossover scan at fixed mean-field $u_{\rm eff} = u_1 + 0.5\lambda = 3.1$** ($L = 64, a = 2.35$): as $\lambda$ increases from $0.0 \to 2.0 \to 4.0 \to 6.0$ ($u_1 = 3.1 \to 2.1 \to 1.1 \to 0.1$), the high-IC state crosses over from isotropic DP ($\langle\rho\rangle = 0.0027, P_x/P_z = 0.4$ at $\lambda = 0$; $0.0030, P_x/P_z = 0.7$ at $\lambda = 2$) to hysteretic anisotropic banding ($\text{hi} = 0.0723, P_x/P_z = 20.3$ vs $\text{lo} = 0.0042, P_x/P_z = 1.1$ at $\lambda = 4$) and deep banded coexistence ($\text{hi} = 0.4162, P_x/P_z = 5923.9$ at $\lambda = 6$), directly reflecting the shrinking RG crossover scale $\xi_{\rm cross}$ as $w_0/g_0 = \lambda/u_1$ grows.

## Sources

All sources listed below were downloaded and inspected directly:

1. Sipos, M. & Goldenfeld, N. (2011). *Directed percolation describes lifetime and growth of turbulent puffs and slugs*. Phys. Rev. E **84**, 035304(R). `https://arxiv.org/pdf/1101.5835`
2. Tao, J. J., Eckhardt, B. & Xiong, X. M. (2018). *Extended localized structures and the onset of turbulence in channel flow*. Phys. Rev. Fluids **3**, 011902(R). `https://arxiv.org/pdf/1709.07165`
3. Lemoult, G., Mukund, V., Shih, H.-Y., Linga, G., Mathiesen, J., Goldenfeld, N. & Hof, B. (2024). *Directed percolation and puff jamming near the transition to pipe turbulence* (and Supplementary Information). Nature Physics **20**, 1339–1345. `https://doi.org/10.1038/s41567-024-02513-0` · `https://guava.physics.ucsd.edu/~nigel/REPRINTS/2024/Lemoult%20NG%20DP%20and%20puff%20jamming%20in%20transitional%20pipe%20turbulence%20Nature%20Physics%202024.pdf`
4. Avila, M., Barkley, D. & Hof, B. (2023). *Transition to turbulence in pipe flow*. Annu. Rev. Fluid Mech. **55**, 575–602. `https://research-explorer.ista.ac.at/download/12682/12691/2023_AnnReviewFluidMech_Avila.pdf`
5. Chantry, M., Tuckerman, L. S. & Barkley, D. (2017). *Universal continuous transition to turbulence in a planar shear flow*. J. Fluid Mech. **824**, R1. `https://arxiv.org/abs/1704.03567`
6. Shimizu, M. & Manneville, P. (2019). *Bifurcations to turbulence in transitional channel flow*. Phys. Rev. Fluids **4**, 113903. `https://arxiv.org/abs/1808.06479`
7. Kashyap, P. V., Duguet, Y. & Chantry, M. (2020). *Far field of turbulent spots*. Phys. Rev. Fluids **5**, 094603. `https://arxiv.org/abs/2009.02108`
8. Klotz, L., Lemoult, G., Avila, K. & Hof, B. (2022). *The phase transition to turbulence in spatially extended shear flows*. Phys. Rev. Lett. **128**, 014502. `https://arxiv.org/abs/2111.14894`
9. Mukund, V., Paranjape, C. S., Sitte, M. P., Yalnız, G. & Hof, B. (2025). *Aging and memory of transitional turbulence*. Nature Communications **16**, 8447. `https://doi.org/10.1038/s41467-025-63044-7` · `https://arxiv.org/abs/2112.06537`
10. Xu, D. & Song, B. (2022). *Size-dependent transient nature of localized turbulence in transitional channel flow*. J. Fluid Mech. **950**, R3. `https://arxiv.org/abs/2209.15184`
11. Marensi, E., Yalnız, G. & Hof, B. (2023). *Dynamics and proliferation of turbulent stripes in plane-Poiseuille and plane-Couette flows*. J. Fluid Mech. **974**, A21. `https://arxiv.org/abs/2212.12406`
12. Zhang, M. & Tao, J. (2023). *Large-scale mean flow and inclination of isolated turbulent band in channel flow*. `https://arxiv.org/abs/2310.03238`
13. Gomé, S., Rivière, A., Tuckerman, L. S. & Barkley, D. (2024). *Phase transition to turbulence via moving fronts*. Phys. Rev. Lett. **132**, 264002. `https://arxiv.org/abs/2402.08829`
14. Wu, Y. & Song, B. (2026). *Lifetime of localized turbulence in transitional channel flow*. `https://arxiv.org/abs/2611.16263`
15. Mari, R., Bertin, E. & Nardini, C. (2022). *Absorbing phase transitions in systems with mediated interactions*. Phys. Rev. E **105**, L032602. `https://arxiv.org/abs/2105.15027`
16. Jocteur, T., Nardini, C., Bertin, E. & Mari, R. (2025). *Random organization criticality with long-range hydrodynamic interactions*. `https://arxiv.org/abs/2506.14330`

## Comparison with known results

- **Prior submissions on PC-000741**: There are **0 earlier submissions** for `[PC-741]` in the Physics Commons repository (`work/PC-000741/earlier_submissions.json`).
- **Versus Kashyap, Duguet & Chantry (2020)**: They discovered numerically that turbulent spots generate $r^{-2}$ dipolar far fields in $S$-broken flows (pPf, cPf) and $r^{-3}$ quadrupolar far fields in $S$-symmetric flows (pCf, Wf), without analyzing their critical field-theoretic impact. Here we derive the $O(q^0)$ dipolar coupling from depth-averaged Darcy–Navier–Stokes balance and prove at one-loop RG (and verify in $(2+1)$D SPDE) that this symmetry dichotomy directly splits the absorbing-state universality classes: $r^{-3}$ quadrupolar LSF is strictly RG-irrelevant (preserving $(2+1)$D DP in pCf and Wf, matching Chantry et al. 2017 and Klotz et al. 2022), whereas $r^{-2}$ dipolar LSF is strictly RG-relevant ($y_w = +\epsilon/3 > 0$) and destabilizes $(2+1)$D DP in pPf.
- **Versus Tao, Eckhardt & Xiong (2018), Shimizu & Manneville (2019), Mukund et al. (2025), and Wu & Song (2026)**: Those DNS and experimental studies documented that sustained localized turbulent bands persist in pPf down to $\mathrm{Re} \approx 650\text{--}700$, well below extrapolated $(2+1)$D DP thresholds ($\mathrm{Re} \approx 830$ reviewed in Tao et al. 2018 and Klotz et al. 2022; $\mathrm{Re}_2 \approx 1011$ in Shimizu & Manneville 2019), and linked stripe dynamics and aging to the surrounding large-scale flow, while leaving open whether $(2+1)$D DP is asymptotically violated or merely delayed. Our RG no-go theorem and $(2+1)$D SPDE simulations supply the missing field-theoretic mechanism: even after finite-time Darcy aging ($t \lesssim \tau_D \approx 230\,h/U_{\rm cl}$) relaxes and even under fixed pressure gradient ($K(0)=1$), the instantaneous $1/r^2$ dipolar bypass kernel destabilizes $(2+1)$D DP asymptotically and opens a fluctuation-induced subcritical banded regime below $a_c^{\rm DP}$.
- **Versus Lemoult et al. (2024) on straight pipe flow**: Lemoult et al. established by experiment, short-range RG, and point-puff extrapolation that all 1D puff interactions are RG-irrelevant at $d_c = 4$, yielding $(1+1)$D DP inside a $\sim 0.05\%$ ($\Delta\mathrm{Re} \approx 1.02$) critical window below a jammed puff phase. Our analysis places pipe flow and planar shear flows in a single RG hierarchy: 1D incompressibility eliminates the dipolar LSF mode altogether ($d_\perp = 0$), whereas opening a spanwise dimension ($d_\perp \ge 1$) in a pressure-driven channel activates the marginal-at-$d_c$, one-loop-relevant $q_z^2/q^2$ dipolar coupling.
- **Versus Mari, Bertin & Nardini (2022) and Jocteur et al. (2025)**: Those works studied long-range isotropic $1/r^\alpha$ interactions in *conserved* directed percolation (Random Organization Models) with passive-particle activation ($2P \to 2A$), yielding a continuous non-DP class with convex $\beta > 1$. Here we treat *non-conserved* Reggeon Field Theory (standard DP) with *anisotropic* incompressible 2D dipolar feedback $\widehat{\mathcal{K}}(\mathbf{q}) = q_z^2/q^2$ that preserves the absorbing state $\rho = 0$ strictly (no passive activation), yielding instead a one-loop Cauchy–Schwarz no-go theorem and fluctuation-induced discontinuous anisotropic banding.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-098 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
