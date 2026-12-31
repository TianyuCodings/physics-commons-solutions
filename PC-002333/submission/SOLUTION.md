# Transverse phase coherence and stability of a 2D self-bound dipolar stripe liquid: Hartree bounds, equilibrium-density multi-seed Ewald-DMC, and dual-start coherence

## Result

For the 2D untrapped dipolar Bose Hamiltonian of Staudinger et al. (*Phys. Rev. A* **108**, 033303, 2023), $\hat{H} = -\frac{\hbar^2}{2m}\sum_i \nabla_i^2 + \sum_{i<j}[\frac{C_{dd}}{4\pi}\frac{1 - 3\sin^2\theta \cos^2\phi_{ij}}{r_{ij}^3} + \frac{A}{r_{ij}^{12}}]$ ($\theta>\arcsin(1/\sqrt{3})$; units $r_0, E_0, A=E_0 C_h^{12}$), exact Hartree identities, pure-VMC upper bounds ($N=24$), and 381 matched-$dt$ multi-seed / dual-start ($\eta_s=0$) Ewald-DMC runs give four results:

1. **Exact Hartree variational upper bound & heuristic vdW (large-$d$ undecided):** Longitudinal Fourier positivity $\tilde{V}(k_x,b)>0$ ($\forall k_x, b>0, \theta<\pi/2$) and finite-width convexity prove an uncorrelated product of isolated stripes has energy $e_{\rm iso}(\nu)+\Delta e_{\rm H}(d)$ with $\Delta e_{\rm H}(d)=\frac{\pi^2}{3}\cos^2\theta\,\nu d^{-2}+\frac{2\pi^4}{15}\cos^2\theta\,\nu\sigma_y^2 d^{-4}+O(d^{-6})>0$. As a **variational upper bound** on $e_{\rm array}(d)$, this cannot prove $e_{\rm array}(d)>e_{\rm iso}$. For rigid 1D lines without exchange, Fourier positivity gives a conditional lower bound $+O(d^{-2})-S_{\max}O(d^{-3})$, while Luttinger-liquid vdW ($I_{\rm vdW}(\theta)=\frac{2}{3}+\frac{2}{5}\sin^4\theta$, $|\Delta e_{\rm vdW}|/\Delta e_{\rm H}\le 1.28\times 10^{-5}$ at $\nu=3, K=10, d=11.7$) is a **heuristic perturbative estimate** of longitudinal density fluctuations only; **large-$d$ stability in 2D is undecided analytically**.
2. **Equilibrium $\nu^*$ & matched-$dt$ arrays ($\theta=1.08, C_h=0.33$):** Scanning $\nu=1.0$–$6.0\,r_0^{-1}$ at $L_x=8.0$ ($R_m=3.5, dt=0.0025, n=4$–$6$) resolves an isolated-stripe minimum $\nu^*=3.36(9)\,r_0^{-1}$ (discrete $\nu=3.0$: $e_{\rm iso}=-0.07252(122)\,E_0$, $y_{\rm pure}=4.08\,r_0$; $-4.4\sigma$ vs. $\nu=2.0$, $-3.9\sigma$ vs. $5.0$, $-4.0\sigma$ vs. $6.0$; confirmed at $L_x=12.0$ with minimum at $\nu=3.5$). At $\nu=3.0$ ($n=6$), $e_{\rm array}(d)$ decreases strictly monotonically across $d=6,8,12,16,20,24\,r_0$, exceeding $e_{\rm iso}(3.0)$ by $+0.08466(131)$ [$+64.4\sigma$], $+0.03708(166)$ [$+22.4\sigma$], $+0.01308(164)$ [$+8.0\sigma$], $+0.00951(142)$ [$+6.7\sigma$], $+0.00745(176)$ [$+4.2\sigma$], $+0.00555(176)\,E_0$ [$+3.2\sigma$] (all 22 sampled $(\nu,d)$ arrays for $\nu\in[2,4], d\in[6,24]$ exceed $e_{\rm iso}(3.0)$). No bound minimum appears over the computed cells ($d\le 24\,r_0$). At $\theta=1.12$ ($L_x=6.4$), $e_{\rm iso}$ deepens to $-0.2792(36)$ at $\nu=5.0$ before rising at $6.25$; fixed-$\nu=1.88,2.50$ arrays are unresolved vs. $e_{\rm iso}(\nu)$ but lie above $e_{\rm iso}(5.0)$.
3. **Dual-start coherence & IMS (#9964) audit:** For $\tau_{\rm th}>d^2/8$, $M=1$ $f_{\rm Leggett}^{\rm rel}$ declines from $0.749(20)/0.763(29)$ ($d=12$, str/uni) to $0.412(148)/0.503(211)$ ($d=24$) at $\nu=2.0$, and $0.915(4)/0.898(26)$ to $0.526(101)/0.752(37)$ at $\nu=3.0$. In $M=2$ ($\nu=2.0, n=3$), both $B-K_{\rm cut}$ and $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle$ are negative across $d=12$–$24$.
4. **Conditional decoupling & OBDM bias:** Decoupling ($f_\perp\le f_{\rm Leggett}(d)\to 0$) is conditional on $d\to\infty$ expansion (not proved analytically); box-constrained $d=12$–$16$ arrays remain bridged ($f_{\rm Leggett}^{\rm rel}\approx 0.75$–$0.92$). Mixed-DMC OBDM ($0.935$) violates the pure Cauchy–Schwarz bound ($\le 0.739$) at $d=24$.

## Claim

partial result

## Which open part

Addresses both open parts of PC-2333 (after #4735 and #9964) with corrected analytic scoping, equilibrium-$\nu^*$ multi-seed DMC, and dual-start coherence:
1. **Multi-stripe vs. isolated-stripe stability:** Establishes exact Fourier positivity and finite-width Hartree convexity as a **variational upper bound** on $e_{\rm array}(d)$ (not a lower bound), a conditional rigid-1D-line lower bound, and a heuristic Luttinger vdW estimate ($I_{\rm vdW}=\frac{2}{3}+\frac{2}{5}\sin^4\theta$)—stating that **large-$d$ asymptotics are not decided analytically**. Locates the isolated-stripe zero-pressure minimum at $\theta=1.08, C_h=0.33$ ($\nu^*=3.36(9)\,r_0^{-1}$; $e_{\rm iso}(3.0)=-0.07252(122)\,E_0$, confirmed at $L_x=12$) and shows via matched-$dt$ multi-seed DMC ($n=6$) that $e_{\rm array}(d)>e_{\rm iso}(3.0)$ monotonically across $d=6$–$24\,r_0$ ($+64.4\sigma$ to $+3.2\sigma$; all 22 sampled $(\nu,d)$ arrays exceed $e_{\rm iso}(3.0)$), excluding binding over the computed cells ($d\le 24\,r_0$). At $\theta=1.12$, $\nu=2.5$ is not the minimum ($e_{\rm iso}$ drops to $\nu=5.0$).
2. **Transverse coherence:** Dual starts converge for $\tau_{\rm th}>d^2/8$ at $\nu=2.0$ and $\nu=3.0$ ($M=1, d=12$–$24$), with $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle<0$ in $M=2$. Open: rigorous 2D large-$d$ correlation lower bound ($d>24\,r_0$) and unbiased worm-PIMC $f_\perp$ for bridged arrays.

## Derivation

### 1. Two-Body Bound-State Threshold and Dimer Energetics (Module 1)

In dipolar units ($\hbar = m = r_0 = E_0 = 1$, $D = C_{dd}/(4\pi) = 1$), the two-body relative Hamiltonian (reduced mass $\mu = m/2$) is
$$\hat{H}_{\rm rel} = -\nabla_{\mathbf{r}}^2 + \frac{1 - 3\sin^2\theta \cos^2\phi}{r^3} + \frac{C_h^{12}}{r^{12}}.$$
Expanding the even-parity ground state in $\psi(r,\phi) = \frac{1}{r}\sum_{m=0}^{M-1} g_m(u) \chi_{2m}(\phi)$ with logarithmic coordinate $u = \ln(r/r_{\min})$ and orthonormal harmonics $\chi_0 = (2\pi)^{-1/2}$, $\chi_{2m} = \pi^{-1/2}\cos(2m\phi)$ ($m \ge 1$), the angular coupling $\cos^2\phi$ is tridiagonal ($C_{0,0}=\frac{1}{2}$, $C_{0,1}=\frac{1}{2\sqrt{2}}$, $C_{m,m}=\frac{1}{2}$, $C_{m,m+1}=\frac{1}{4}$ for $m\ge 1$), yielding a symmetric banded matrix of half-bandwidth $M$ whose lowest eigenvalue is obtained via LAPACK `eigvals_banded`.

1. **Benchmark against pure perpendicular dipoles ($\theta = 0, C_h = 0$):** The exact zero-energy radial solution is $\psi_0(r) = K_0(2/\sqrt{r})$, giving 2D $s$-wave scattering length $a_0/r_0 = e^{2\gamma} = 3.172219\ldots$ (Macia et al. 2011, `arXiv:1105.5914`). The log-grid finite-difference operator annihilates $K_0(2/\sqrt{r})$ with relative residual $5.52\times 10^{-6}$.
2. **Two-body bound-state threshold $C_{h,2}(\theta)$:** Imposing a zero-slope Neumann outer boundary condition ($\partial_r \psi|_{r_{\max}} = 0$ at $r_{\max} = 10^4\,r_0$) locates the zero-energy 2D dimer threshold:
   - $\theta = 1.00$ rad: $C_{h,2}/r_0 = 0.28933$ (Staudinger et al. 2023 Fig. 6 gas–liquid boundary $\approx 0.289$)
   - $\theta = 1.04$ rad: $C_{h,2}/r_0 = 0.33275$ (Fig. 6 $\approx 0.333$)
   - $\theta = 1.06$ rad: $C_{h,2}/r_0 = 0.35429$ (Fig. 6 $\approx 0.354$)
   - $\theta = 1.08$ rad: $C_{h,2}/r_0 = 0.37556$ (Fig. 6 $\approx 0.376$)
   - $\theta = 1.11$ rad: $C_{h,2}/r_0 = 0.40672$ (Fig. 6 $\approx 0.407$)

   This quantitatively confirms Sánchez-Baena's (2025, `arXiv:2504.02485`) observation that Staudinger et al.'s strictly-2D gas–liquid boundary coincides with the two-body dimer threshold $C_{h,2}(\theta)$.
3. **Dimer energies at $C_h = 0.33\,r_0$:** Solving in a Dirichlet box $r_{\max} = 10^4\,r_0$ yields $E_2 = -8.032\times 10^{-7}\,E_0$ ($E_2/2 = -4.016\times 10^{-7}\,E_0$) at $\theta = 1.08$, $-7.647\times 10^{-5}\,E_0$ at $\theta = 1.10$, $-8.493\times 10^{-4}\,E_0$ at $\theta = 1.12$, $-3.858\times 10^{-3}\,E_0$ at $\theta = 1.14$, $-1.106\times 10^{-2}\,E_0$ at $\theta = 1.16$, and $-4.436\times 10^{-2}\,E_0$ at $\theta = 1.20$. At $\theta = 1.06$, the dimer binding is exponentially smaller than $r_{\max}=10^4$ confinement ($E_2 = +4.38\times 10^{-8}\,E_0$). Throughout $\theta \in [1.06, 1.12]$, dimer binding is $10^3$–$10^5\times$ weaker than isolated single-stripe many-body binding.

---

### 2. Exact Inter-Stripe Hartree Identities (Variational Upper Bound), Conditional 1D-Line Lower Bound, and Heuristic van der Waals Estimate (Module 2)

Consider two particles separated by longitudinal displacement $x$ along the stripe axis (in-plane dipole projection $\hat{\mathbf{x}}$) and transverse separation $b > 0$ along $\hat{\mathbf{y}}$. We carefully distinguish what is proved as an exact identity or **variational upper bound** from what is conditional or heuristic, explicitly addressing why asymptotic large-$d$ stability in the 2D continuum is **not decided** by these analytic arguments.

#### Proposition 1 (Exact Longitudinal Fourier Positivity & Product-State Hartree Upper Bound)
For every $k_x \in \mathbb{R}$, $b > 0$, $\theta \in [0, \pi/2)$, and $A \ge 0$, the exact longitudinal Fourier transform of the pair potential is
$$\tilde{V}(k_x, b) \equiv \int_{-\infty}^\infty e^{-i k_x x} V(x, b)\,dx = \frac{2D}{b^2}\Big[\cos^2\theta\,(|k_x|b)K_1(|k_x|b) + \sin^2\theta\,(k_x b)^2 K_0(|k_x|b)\Big] + \frac{2\sqrt{\pi}A}{\Gamma(6)}\left(\frac{|k_x|}{2b}\right)^{11/2} K_{11/2}(|k_x|b) > 0.$$

**Proof.** Rewrite the dipolar kernel identically as
$$\frac{1 - 3\sin^2\theta\,(x^2/r^2)}{r^3} = \frac{\cos^2\theta}{r^3} - \sin^2\theta\,\frac{\partial^2}{\partial x^2}\left(\frac{1}{r}\right), \qquad r = \sqrt{x^2 + b^2},$$
using $\partial_x^2(r^{-1}) = (2x^2 - b^2)/r^5 = (3x^2/r^2 - 1)/r^3$ and $1 - \sin^2\theta = \cos^2\theta$. Applying Basset's integral $\int_{-\infty}^\infty e^{-i k_x x}(x^2+b^2)^{-\nu}\,dx = \frac{2\sqrt{\pi}}{\Gamma(\nu)}\left(\frac{|k_x|}{2b}\right)^{\nu - 1/2} K_{\nu - 1/2}(|k_x|b)$ for $\nu = \frac{1}{2}, \frac{3}{2}, 6$ and integrating $-\partial_x^2$ by parts ($\mathcal{F}[-\partial_x^2(r^{-1})] = +2 k_x^2 K_0(|k_x|b)$) yields the expression above. Because $K_\nu(z) > 0$ for all $z > 0$ and $\lim_{z\to 0^+} z K_1(z) = 1$, $\lim_{z\to 0^+} z^2 K_0(z) = 0$, every term is non-negative and the first is strictly positive for $\theta < \pi/2$. $\square$

**Corollaries and variational scope:**
1. **Direct Hartree energy of identical (in-phase) profiles:** For any two uncorrelated stripes with identical longitudinal profiles $\rho_1(x) = \rho_2(x)$, the direct Hartree interaction $\frac{1}{2\pi}\int |\hat{\rho}(k_x)|^2 \tilde{V}(k_x, b)\,dk_x > 0$ is strictly positive at all $b > 0$ (extending #9964's $k_x = 0$ integral to all $k_x \in \mathbb{R}$).
2. **Staggered periodic 1D chains (repulsive above $(b/a)_c$, attractive below):** For two maximally staggered periodic 1D chains of spacing $a = 1/\nu$ shifted by $a/2$, Poisson summation gives the dipolar inter-chain energy per particle
   $$e_{\rm stag}^{\rm dd}(b; a) = \frac{2D}{a b^2}\left[\cos^2\theta + 2\sum_{m=1}^\infty (-1)^m \Big(\cos^2\theta\,z_m K_1(z_m) + \sin^2\theta\,z_m^2 K_0(z_m)\Big)\right], \qquad z_m = \frac{2\pi m b}{a}.$$
   Its unique zero $u_c(\theta) = (b/a)_c(\theta)$ ($(b/a)_c(1.08) = 0.70140$, $(b/a)_c(1.12) = 0.74694$, $(b/a)_c(1.20) = 0.84463$) separates strict repulsion ($b/a > (b/a)_c$; e.g., Bragg ratio $2.20\times 10^{-60}$ at $b/a = 23.4$) from **strict attraction** ($b/a < (b/a)_c$; e.g., $F_{\rm stag}(0.50, 1.08) = -0.22357 < 0$). This concretely shows that anti-phase longitudinal density waves of wavelength $a > d/(b/a)_c(\theta)$ lower the inter-stripe dipolar energy.
3. **Finite-width Hartree convexity — variational UPPER bound on $e_{\rm array}(d)$:** Forming an **uncorrelated product trial state** $\Psi_{\rm prod}$ of non-overlapping isolated-stripe ground states (linear density $\nu$, transverse RMS half-width $\sigma_y < d/2$) on an infinite periodic array of spacing $d$, averaging $\tilde{V}(0, m d + y_1 - y_2) = 2D\cos^2\theta/(m d + y_1 - y_2)^2$ over i.i.d. stripe profiles and summing over $m \ge 1$ yields
   $$e_{\rm array}(d; \nu) \le \frac{\langle \Psi_{\rm prod} | \hat{H} | \Psi_{\rm prod} \rangle}{N} = e_{\rm iso}(\nu) + \Delta e_{\rm H}^{\rm (array)}(d; \nu),$$
   $$\Delta e_{\rm H}^{\rm (array)}(d; \nu) = \frac{\pi^2}{3}\cos^2\theta\,(\nu r_0)\left(\frac{r_0}{d}\right)^2 E_0 + \frac{2\pi^4}{15}\cos^2\theta\,(\nu r_0)\frac{\sigma_y^2}{r_0^2}\left(\frac{r_0}{d}\right)^4 E_0 + O(d^{-6}) > 0.$$
   By strict convexity of $z \mapsto z^{-2}$ (Jensen's inequality), finite transverse width strictly increases $\Delta e_{\rm H}$ over zero-width lines (evaluating at $\theta = 1.08, \nu = 3.0, \sigma_y = 4.08\,r_0$ to $+0.02217, +0.01076, +0.00638, +0.00424\,E_0$ at $d = 12, 16, 20, 24\,r_0$).
   **Critical variational direction:** By the Rayleigh–Ritz principle, evaluating $\hat{H}$ on $\Psi_{\rm prod}$ gives an **upper bound** on the true array ground-state energy $e_{\rm array}(d; \nu)$, **not a lower bound**. It therefore **cannot** prove $e_{\rm array}(d; \nu) > e_{\rm iso}(\nu)$. Decomposing the true correlated array energy as $e_{\rm array}(d; \nu) - e_{\rm iso}(\nu) = \Delta e_{\rm H}^{\rm (array)}(d; \nu) + \Delta e_{\rm corr+exch}(d; \nu)$, any putative large-$d$ bound state would have to arise from negative inter-stripe correlations, transverse polarization, or particle exchange overcoming $+O(d^{-2})$ Hartree repulsion.

#### Proposition 2 (Conditional Rigid-1D-Line Correlation Lower Bound — Scope Limit in 2D)
To show precisely what Fourier positivity *can* and *cannot* bound from below, consider an idealized model of $M$ strictly 1D parallel lines fixed at $y_m = m d$ with no inter-line particle exchange ($N_m = \nu L_x$ bosons per line) and arbitrary correlated quantum state $\Psi$. Writing the inter-line interaction in longitudinal Fourier space,
$$\hat{V}_{\rm inter} = \frac{1}{2 L_x} \sum_{m \ne m'} \sum_{k_x} \tilde{V}(k_x, |m-m'|d)\,\hat{\rho}_m(k_x)\hat{\rho}_{m'}(-k_x),$$
the $k_x = 0$ mode gives $+\frac{\pi^2}{3} D\cos^2\theta\,\nu d^{-2}$ per particle (as $M \to \infty$), while for every $k_x \ne 0$, positivity $\tilde{V}(k_x, b) > 0$ (Proposition 1) and the operator inequality $\mathrm{Re}[\hat{\rho}_m(k_x)\hat{\rho}_{m'}(-k_x)] \ge -\frac{1}{2}(|\hat{\rho}_m(k_x)|^2 + |\hat{\rho}_{m'}(k_x)|^2)$ yield, together with $\langle\Psi|\hat{H}_m|\Psi\rangle \ge E_{\rm iso}^{\rm (1D\text{-}line)}(N_m)$ and Fourier inversion $\int_{-\infty}^\infty \frac{dk_x}{2\pi}\tilde{V}(k_x, b) = V(0, b) = D/b^3 + A/b^{12}$,
$$e_{\rm array}^{\rm (1D\text{-}lines)}(d) - e_{\rm iso}^{\rm (1D\text{-}line)} \ge \frac{\pi^2}{3}\frac{D\cos^2\theta\,\nu}{d^2} - S_{\max}\left(\frac{\zeta(3) D}{d^3} + \frac{\zeta(12) A}{d^{12}}\right), \qquad S_{\max} \equiv \sup_{k_x \ne 0} S_{\rm avg}(k_x),$$
where $S_m(k_x) = \frac{1}{N_m}\langle|\hat{\rho}_m(k_x)|^2\rangle$ is the intra-line static structure factor (verified directly against real-space periodic sums in Module 2; e.g., for $S_{\max} = 2, \theta = 1.08, \nu = 3.0$, this lower bound is positive for $d > 1.10\,r_0$).

**Why this does NOT decide the unconstrained 2D continuum:** Extending this bound to the true 2D Hamiltonian requires three unproved ingredients: (i) controlling transverse particle excursions and bosonic exchange across the valley (which in Qingyun Qian's #9964 IMS partition introduce a negative kinetic cut penalty $-K_{\rm cut}$ and fluctuating transverse separations $b_{ij} = |y_i - y_j|$), (ii) controlling transverse dipole polarization / width distortion, and (iii) proving an *a priori* $N$-independent upper bound $S_{\rm intra}(k_x) \le S_{\max}$ ruling out macroscopic longitudinal clustering or staggered-droplet waves at $k_x \sim 1/d$ (cf. Corollary 1b).

#### Heuristic Perturbative Estimate (Luttinger-Liquid van der Waals Scaling)
As a **heuristic, non-rigorous large-$d$ estimate** of long-wavelength longitudinal density-density correlations only (not a lower bound), we evaluate the leading $O(\tilde{V}^2)$ RPA/Casimir–Polder energy between rigid 1D Luttinger-liquid stripes of sound velocity $v_s$ and Luttinger parameter $K$ ($\hbar v_s K = \pi\hbar^2 \nu / m$, Matsubara response $\chi_0(q, i\omega) = -\frac{K}{\pi\hbar}\frac{v_s q^2}{\omega^2 + v_s^2 q^2}$). For a pair at separation $b$,
$$\frac{\Delta E_{\rm vdW}^{\rm (pair)}(b)}{L} = -\frac{\hbar}{2}\int_{-\infty}^\infty \frac{dq}{2\pi}\int_{-\infty}^\infty \frac{d\omega}{2\pi}\tilde{V}(q, b)^2 \chi_0(q, i\omega)^2 = -\frac{K^2}{8\pi^2\hbar v_s}\int_{-\infty}^\infty \frac{dq}{2\pi} |q|\,\tilde{V}(q, b)^2.$$
Substituting $z = |q|b$ produces the dimensionless integral $I_{\rm vdW}(\theta) = \int_0^\infty z[\cos^2\theta\,z K_1(z) + \sin^2\theta\,z^2 K_0(z)]^2 dz$. The exact Weber–Schafheitlin moments $\int_0^\infty z^3 K_1^2 dz = \frac{2}{3}$, $\int_0^\infty z^4 K_1 K_0 dz = \frac{2}{3}$, and $\int_0^\infty z^5 K_0^2 dz = \frac{16}{15}$ yield the closed form
$$I_{\rm vdW}(\theta) = \frac{2}{3}\cos^4\theta + \frac{4}{3}\cos^2\theta\sin^2\theta + \frac{16}{15}\sin^4\theta = \frac{2}{3} + \frac{2}{5}\sin^4\theta,$$
and summing $\sum_{m=1}^\infty m^{-6} = \zeta(6) = \pi^6/945$ gives the perturbative array estimate
$$\Delta e_{\rm vdW}^{\rm (array)}(d) = -\frac{\pi^2}{1890}\left(\frac{2}{3} + \frac{2}{5}\sin^4\theta\right)\frac{K^3}{(\nu r_0)^2}\left(\frac{r_0}{d}\right)^6 E_0.$$
Comparing this perturbative estimate against the product-state Hartree term gives $|\Delta e_{\rm vdW}|/\Delta e_{\rm H} = \frac{I_{\rm vdW}(\theta)}{630\cos^2\theta}\frac{K^3}{(\nu r_0)^3}(r_0/d)^4$, which at $\theta = 1.08, d = 11.70\,r_0, K = 10$ is $4.33\times 10^{-5}$ ($\nu = 2.0$) and $1.28\times 10^{-5}$ ($\nu = 3.0$). While this heuristic scaling suggests that long-wavelength 1D longitudinal density fluctuations are far too weak to overcome $+c_{\rm H}/d^2$, it neglects transverse fluctuations, higher-order correlations, and inter-stripe exchange. **Accordingly, asymptotic large-$d$ stability ($d \to \infty$) is not decided by Proposition 1, Proposition 2, or this Luttinger-liquid estimate.**

---

### 3. Ewald Summation, Smooth-Jastrow Variance Audit, and Exact Pinned-to-Unpinned IMS Bound (Module 3)

1. **2D dipolar Ewald & 1D periodic image kernels:** Splitting $v_{dd}(\mathbf{r}) = \cos^2\theta / r^3 - \sin^2\theta\,\partial_x^2(1/r)$ via Ewald parameter $\alpha$, the 2D image sum is $\alpha$-independent to $1.91\times 10^{-17}$, converges at $L_y = 100$ to the exact 1D periodic image sum plus Hartree tail ($+2.444\times 10^{-5}$ vs. exact $+2.436\times 10^{-5}$), and is tabulated on an upsampled bilinear grid with max error $1.13\times 10^{-6}$. For a 1D periodic box of length $L_x$, the exact longitudinal self-image term is $\frac{1}{2}v_{\rm self}(L_x) = (1 - 3\sin^2\theta)\zeta(3)/L_x^3$ ($-0.003131\,E_0$ at $L_x = 8.0$, $-0.000928\,E_0$ at $L_x = 12.0$, verified to $< 10^{-6}$). Comparing arrays and isolated stripes at matched $L_x$ cancels this self-image term identically.
2. **Smooth-Jastrow variance audit & numerical verification:** Widening the quintic switching window of the exact-2-body-cusp anisotropic pair Jastrow to $R_m = 3.5\,r_0$ ($R_{\rm in} = 0.50 R_m$) at $\theta = 1.08$ cuts the $\phi = 90^\circ$ two-body local-energy spike $13.5\times$ from $4.804\,E_0$ ($R_m = 1.7$) to $0.355\,E_0$. The $N=6$ local-energy routine (including $\kappa_y$ and $\eta_s$) passes finite-difference gradient and local-energy audits to $1.80\times 10^{-10}$ and $5.13\times 10^{-6}$, and the forward-walking pure density estimator reproduces the 1D Mathieu benchmark ($f_{\rm Leg}^{\rm DMC} = 0.7227$ vs. exact $0.6949$ at $\varepsilon=0.25$; $0.0636$ vs. $0.0689$ at $\varepsilon=1.00$). All production DMC runs (`run_qmc_production.py`, Numba kernel verified against pure-NumPy `eval_ewald` to relative error $5.68\times 10^{-14}$ and live-spot-checked by pure-NumPy DMC in `verify.py` Module 4) use UNR drift/time-step projection, two-stage thermalization, and independent multi-seed ensembles whose standard errors are computed directly across seeds.
3. **Exact pinned-to-unpinned IMS bound (correction to #9964 usage):** Let $\hat{H}_\varepsilon = \hat{H}_0 - \varepsilon\sum_{i=1}^N \cos(Q y_i)$ on an $M$-stripe periodic cell, with unpinned ground state $\Psi_0$ (energy $E_{\rm array}(0)$) and pinned ground state $\Psi_\varepsilon$ (energy $E_\varepsilon$). Since $\Psi_0$ is translationally invariant along $y$, $\langle\Psi_0|\sum_i \cos(Q y_i)|\Psi_0\rangle = 0$, so Rayleigh–Ritz gives $E_\varepsilon/N \le e_{\rm array}(0)$. Applying Qingyun Qian's (#9964) IMS strip-cutting bound to $\langle\Psi_\varepsilon|\hat{H}_0|\Psi_\varepsilon\rangle/N = E_\varepsilon/N + \varepsilon\langle\cos Qy\rangle_{\Psi_\varepsilon}$ gives the exact pinned-to-unpinned lower bound
   $$e_{\rm array}(0) - e_{\rm strip} \ge B(\Psi_\varepsilon) - K_{\rm cut}(\Psi_\varepsilon) - \varepsilon\langle\cos Qy\rangle_{\Psi_\varepsilon}.$$

---

### 4. Equilibrium Linear Density $\nu^*$, Pure VMC Upper Bounds, and Matched-$dt$ Multi-Seed Ewald-DMC Stability (Modules 4 & 5)

1. **Strict pure-VMC Rayleigh–Ritz upper bounds ($N=24$, zero DMC bias, Module 4):** Pure VMC establishes strictly negative isolated-stripe energy upper bounds across Staudinger et al.'s striped-liquid regime: $-0.01069(201)\,E_0$ ($\theta=1.06, C_h=0.33$), $-0.03407(207)\,E_0$ ($\theta=1.08, C_h=0.33$; $8.5\times 10^4\times$ deeper than the dimer $E_2/2 = -4.02\times 10^{-7}\,E_0$), $-0.06392(567)$, $-0.12568(460)$, $-0.13648(750)\,E_0$ ($\theta = 1.10, 1.12, 1.14$), and $-0.08995(773)\,E_0$ ($C_h = 0.29, \theta = 1.06$).
2. **Determination of the isolated-stripe zero-pressure linear density $\nu^*$ at $\theta = 1.08, C_h = 0.33$ (Module 5a):**
   Scanning $\nu = N/L_x \in [1.0, 6.0]\,r_0^{-1}$ at fixed $L_x = 8.0\,r_0$ (matched $dt = 0.0025$, $R_m = 3.5\,r_0$, $W = 240$, $n = 4$–$6$ independent seeds/point, so $\frac{1}{2}v_{\rm self}(8.0) = -0.003131\,E_0$ is identical across all points) cleanly resolves an interior single-stripe energy minimum:

   | $\nu/r_0^{-1}$ ($N$, $n$) | $e_{\rm iso}^{\rm DMC}/E_0$ ($L_x=8.0$) | Inter-seed SD | $y_{\rm rms}^{\rm pure}/r_0$ | Kurtosis | $L_x=12.0$ ($n=3$) $e_{\rm iso}$ ($e - \frac{1}{2}v_{\rm self}$) |
   |---:|---:|---:|---:|---:|---:|
   | $1.0$ ($8$, $4$) | $-0.04642 \pm 0.00172$ | $0.00344$ | $3.33$ | $4.47$ | — |
   | $1.5$ ($12$, $6$) | $-0.05940 \pm 0.00076$ | $0.00185$ | $3.64$ | $3.85$ | $-0.05334(87)$ ($-0.05242$) |
   | $2.0$ ($16$, $6$) | $-0.06526 \pm 0.00110$ | $0.00270$ | $3.80$ | $3.89$ | $-0.06212(261)$ ($-0.06119$) |
   | $2.5$ ($20$, $6$) | $-0.07072 \pm 0.00115$ | $0.00281$ | $3.74$ | $3.59$ | $-0.06549(256)$ ($-0.06456$) |
   | **$3.0$ ($24$, $6$)** | **$-0.07252 \pm 0.00122$** | **$0.00299$** | **$4.08$** | **$3.12$** | $-0.06735(16)$ ($-0.06642$) |
   | **$3.5$ ($28$, $6$)** | **$-0.06941 \pm 0.00101$** | **$0.00247$** | **$4.66$** | **$2.91$** | **$-0.06981(113)$ ($-0.06888$)** |
   | $4.0$ ($32$, $6$) | $-0.07073 \pm 0.00070$ | $0.00170$ | $4.77$ | $2.79$ | $-0.06681(64)$ ($-0.06588$) |
   | $4.5$ ($36$, $4$) | $-0.06781 \pm 0.00127$ | $0.00255$ | $5.07$ | $2.68$ | — |
   | $5.0$ ($40$, $4$) | $-0.06663 \pm 0.00086$ | $0.00173$ | $5.27$ | $2.49$ | — |
   | $6.0$ ($48$, $4$) | $-0.06189 \pm 0.00235$ | $0.00469$ | $5.60$ | $2.37$ | — |

   A weighted quadratic fit to $e_{\rm iso}(\nu)$ over $\nu \in [2.0, 4.5]$ locates the zero-longitudinal-pressure minimum at $\nu^* = 3.36 \pm 0.09\,r_0^{-1}$ ($e(\nu^*) = -0.07158\,E_0$, positive curvature $a = +0.00299\,E_0 r_0^2$). The deepest sampled point at $L_x = 8.0$ ($\nu = 3.0$, $e_{\rm iso} = -0.07252 \pm 0.00122\,E_0$, unimodal Gaussian-like profile with $y_{\rm pure} = 4.08\,r_0$, kurtosis $3.12$) lies strictly below both the stretched branch ($\nu = 2.0$: $-4.4\sigma$) and the compressed single-stripe branch ($\nu = 5.0$: $-3.9\sigma$; $\nu = 6.0$: $-4.0\sigma$). Above $\nu \approx 3.5$, a single stripe widens ($y_{\rm pure} \to 5.60\,r_0$) and flattens (kurtosis $3.12 \to 2.37$), and at $\nu = 6.0$ ($R_m = 2.7, dt = 0.0015, n=3$), splitting into two separated $\nu = 3.0$ stripes ($d_0 = 20$) lowers the energy from $-0.06374(254)$ to $-0.06668(204)\,E_0$. At the larger box length $L_x = 12.0$ ($n=3$/point), the minimum persists right at $\nu = 3.5\,r_0^{-1}$ ($-0.06981(113)\,E_0$, turning upward to $-0.06681(64)$ at $\nu = 4.0$), and after subtracting the exact 1D self-image shift $\frac{1}{2}v_{\rm self}(L_x)$, the minimum energies match closely ($-0.06939\,E_0$ at $L_x=8.0$ vs. $-0.06888\,E_0$ at $L_x=12.0$). Systematics at $\nu = 3.0$ confirm convergence in $dt = 0.0010$ ($e_{\rm iso} = -0.07118(198)\,E_0$, $n=4$) and guiding envelope $\kappa_y = 0.06$ ($-0.06927(94)\,E_0$, stationary $y_{\rm rms} = 4.03 \to 4.07\,r_0$).

3. **Matched-$dt$ multi-seed periodic array vs. isolated stripe AT equilibrium $\nu = 3.0$ and across the 2D $(\nu, d)$ grid ($\theta = 1.08, C_h = 0.33, L_x = 8.0$, Module 5b):**

   | $d/r_0$ | $dt$ | Seeds $n$ | $e_{\rm array}/E_0$ ($\nu=3.0$) | Inter-seed SD | $e(d) - e_{\rm iso}(3.0)/E_0$ | Significance | Product Hartree UB | $S(0,2\pi/d)$ |
   |---:|---:|---:|---:|---:|---:|---:|---:|---:|
   | $6.0$ | $0.0025$ | $6$ | $+0.01214 \pm 0.00049$ | $0.00120$ | $+0.08466 \pm 0.00131$ | $+64.4\sigma$ | $+0.17202$ | $1.07$ |
   | $8.0$ | $0.0025$ | $6$ | $-0.03545 \pm 0.00112$ | $0.00275$ | $+0.03708 \pm 0.00166$ | $+22.4\sigma$ | $+0.06941$ | $1.29$ |
   | $12.0$ | $0.0025$ | $6$ | $-0.05944 \pm 0.00109$ | $0.00267$ | $+0.01308 \pm 0.00164$ | $+8.0\sigma$ | $+0.02217$ | $1.66$ |
   | $16.0$ | $0.0025$ | $6$ | $-0.06301 \pm 0.00073$ | $0.00179$ | $+0.00951 \pm 0.00142$ | $+6.7\sigma$ | $+0.01076$ | $2.52$ |
   | $20.0$ | $0.0025$ | $6$ | $-0.06507 \pm 0.00126$ | $0.00309$ | $+0.00745 \pm 0.00176$ | $+4.2\sigma$ | $+0.00638$ | $5.10$ |
   | $24.0$ | $0.0025$ | $6$ | $-0.06697 \pm 0.00127$ | $0.00310$ | $+0.00555 \pm 0.00176$ | $+3.2\sigma$ | $+0.00424$ | $8.30$ |
   | $\infty$ | $0.0025$ | $6$ | $-0.07252 \pm 0.00122$ | $0.00299$ | $0$ ($y_{\rm pure}=4.08\,r_0$) | — | $0$ | — |
   | $24.0$ vs. $\infty$ | $0.0010$ | $4$ | $-0.06790(97)$ vs. $-0.07118(198)$ | $0.0019 / 0.0040$ | $+0.00328 \pm 0.00220$ | $+1.5\sigma$ | $+0.00424$ | — |

   At the equilibrium linear density $\nu = 3.0$, $e_{\rm array}(d)$ decreases **strictly monotonically** across all six finite spacings $d = 6, 8, 12, 16, 20, 24\,r_0$ and lies statistically above $e_{\rm iso}(3.0)$ at every spacing ($+64.4\sigma$ down to $+3.2\sigma$ at $d = 24.0$). To rule out an array lowering its energy by adjusting its linear density $\nu \ne 3.0$, we also mapped 16 additional multi-seed array points across $\nu \in \{2.0, 2.5, 3.5, 4.0\}$ and $d \in \{6, 8, 12, 16, 20, 24\}$ ($L_x = 8.0$):
   - $\nu = 2.0$ ($n=4$): $e_{\rm array}(6,8,12,16,20,24) = -0.04874(144), -0.06150(46), -0.06349(53), -0.06155(49), -0.05914(143), -0.06498(191)\,E_0$ (all $+3.3\sigma$ to $+12.6\sigma$ above $e_{\rm iso}(3.0)$).
   - $\nu = 2.5$ ($n=4$): $e_{\rm array}(12,16,24) = -0.06186(137), -0.06262(102), -0.06677(201)\,E_0$ ($+5.8\sigma, +6.2\sigma, +2.4\sigma$ above $e_{\rm iso}(3.0)$).
   - $\nu = 3.5$ ($n=4$): $e_{\rm array}(12,16,20,24) = -0.05587(90), -0.06112(77), -0.06390(120), -0.06526(83)\,E_0$ ($+11.0\sigma, +7.9\sigma, +5.0\sigma, +4.9\sigma$ above $e_{\rm iso}(3.0)$, and $+10.0\sigma, +6.5\sigma, +3.5\sigma, +3.2\sigma$ above $e_{\rm iso}(3.5)$).
   - $\nu = 4.0$ ($n=3$): $e_{\rm array}(12,16,24) = -0.04786(116), -0.05879(150), -0.06419(53)\,E_0$ ($+14.7\sigma, +7.1\sigma, +6.3\sigma$ above $e_{\rm iso}(3.0)$).
   **Scope of the numerical exclusion:** Across all 22 sampled $(\nu, d)$ periodic-array points ($\nu \in [2.0, 4.0]$, $d \in [6, 24]\,r_0$, $L_x = 8.0$) at $\theta = 1.08, C_h = 0.33$, no multi-stripe bound minimum below $e_{\rm iso}(\nu^*)$ appears. Because asymptotic large-$d$ repulsion is not proved analytically (Section 2), this exclusion is restricted to the computed finite cells and spacing range $d \le 24\,r_0$.

4. **Second parameter point $\theta = 1.12, C_h = 0.33$ ($L_x = 6.4, dt = 0.0010, R_m = 2.2, n = 4$, Module 5c):**
   Scanning $\nu = 1.25$–$6.25\,r_0^{-1}$ reveals that $\nu = 2.50$ ($e_{\rm iso} = -0.25520(434)\,E_0$) is **not** the isolated-stripe minimum at $\theta = 1.12$ (which sits on Staudinger et al.'s striped-to-homogeneous phase boundary): $e_{\rm iso}(\nu)$ deepens from $-0.20650(1038)$ ($\nu=1.25$) $\to -0.25385(466)$ ($1.88$) $\to -0.25520(434)$ ($2.50$) $\to -0.27239(628)$ ($3.12$) $\to -0.26957(477)$ ($3.75$) $\to -0.27917(355)\,E_0$ ($\nu = 5.00$, $y_{\rm pure} = 2.67\,r_0$) before turning upward to $-0.26356(468)\,E_0$ at $\nu = 6.25$. Comparing fixed-$\nu$ arrays at $\nu = 1.88$ and $\nu = 2.50$ across $d = 6, 8, 12, 16, 20\,r_0$ yields energies between $-0.2328$ and $-0.2684\,E_0$—statistically unresolved relative to $e_{\rm iso}(\nu)$ at the same fixed $\nu$ ($-1.2\sigma$ to $+1.5\sigma$, except $+3.1\sigma$ at $\nu=1.88, d=16$), though every sampled array point lies above the deeper isolated ribbon $e_{\rm iso}(5.0) = -0.27917(355)\,E_0$ ($+0.9\sigma$ to $+7.7\sigma$). We therefore restrict our resolved equilibrium-$\nu^*$ array-repulsion finding strictly to $\theta = 1.08, C_h = 0.33$.

5. **Isolated 1D stripe vs. 2D periodic square box across Staudinger et al.'s phase diagram ($N=16, n=4$, Module 5d):**

   | $(C_h, \theta)$ | $dt$, $R_m$ ($n=4$) | $e_{\rm 1\text{-}str}/E_0$ ($y_{\rm pure}$) | $e_{\rm 2D\text{-}box}/E_0$ ($S_q$) | $\Delta = e_{\rm 1\text{-}str} - e_{\rm 2D\text{-}box}$ | Staudinger HNC |
   |---|---|---:|---:|---:|---:|
   | $(0.33, 1.06)$ | $0.0025, 3.20$ | $-0.02463(49)$ ($3.74$) | $-0.01474(17)$ ($1.07$) | $-0.00989(52)$ ($-18.9\sigma$) | $-0.012$ |
   | $(0.33, 1.08)$ | $0.0025, 3.50$ | $-0.06491(88)$ ($3.82$) | $-0.06135(169)$ ($1.92$) | $-0.00356(191)$ ($-1.9\sigma$)$^*$ | $-0.049$ |
   | $(0.33, 1.10)$ | $0.0018, 2.50$ | $-0.15278(369)$ ($2.22$) | $-0.13947(110)$ ($1.97$) | $-0.01330(385)$ ($-3.5\sigma$) | $-0.114$ |
   | $(0.33, 1.12)$ | $0.0010, 2.20$ | $-0.26158(598)$ ($2.13$) | $-0.25030(221)$ ($1.93$) | $-0.01128(638)$ ($-1.8\sigma$) | $-0.208$ |
   | $(0.33, 1.16)$ | $0.0007, 1.45$ | $-0.55831(868)$ ($1.54$) | $-0.58256(612)$ ($1.27$) | $+0.02425(1062)$ ($+2.3\sigma$) | $-0.485$ |
   | $(0.33, 1.24)$ | $0.0005, 1.00$ | $-1.43485(6295)$ ($1.21$) | $-1.45466(551)$ ($0.78$) | $+0.01980(6319)$ ($+0.3\sigma$) | — |
   | $(0.29, 1.06)$ | $0.0012, 1.40$ | $-0.31204(1465)$ ($1.66$) | $-0.24288(747)$ ($2.18$) | $-0.06916(1644)$ ($-4.2\sigma$) | — |

   $^*$At $(0.33, 1.08)$, the $N=16$ ($\nu=2.0$) `1-str` comparison is $-1.9\sigma$ while the equilibrium-$\nu^*$ stripe ($N=24, \nu=3.0$: $-0.07252(122)\,E_0$) beats the 2D square box by $-0.01117(208)\,E_0$ ($-5.4\sigma$). Isolated 1D stripes beat the 2D square box cleanly across the striped-liquid regime ($\theta = 1.06, 1.08, 1.10$ at $C_h = 0.33$, and $\theta = 1.06$ at $C_h = 0.29$), whereas at $\theta = 1.16$ (inside Staudinger's homogeneous-liquid region) the 2D box drops below the $N=16$ stripe ($+2.3\sigma$); the prior single-seed $\theta = 1.24$ crossover claim remains withdrawn ($+0.3\sigma$).

---

### 5. Dual-Start Coherence Convergence ($\nu = 2.0$ and $\nu = 3.0$), IMS (#9964) Audit, and QMC Diagnostics (Module 6)

1. **Transverse diffusive mixing timescale:** With $\eta_s = 0$ and weak pinning $\varepsilon = 0.010$, redistributing bosons across $d/2$ requires $\tau_{\rm diff} = d^2/8 = 18, 32, 50, 72$ at $d = 12, 16, 20, 24\,r_0$. Thermalizing past $\tau_{\rm diff}$ ($\tau_{\rm th} = 33.5, 55.0, 70.0, 85.0$) yields starting-state-consistent pure observables from both striped `[str]` and uniform `[uni]` starts in $M = 1$ cells ($L_x = 6.0, \varepsilon = 0.010, \eta_s = 0, n = 3$/point) at **both** $\nu = 2.0$ ($N=12$) and equilibrium $\nu = 3.0$ ($N=18$):

   | $d/r_0$ | Init ($\tau_{\rm th}$) | $\nu = 2.0$: $e_{\rm unpin}$ | $f_{\rm Leggett}^{\rm rel}$ ($\nu=2.0$) | $\mathrm{CS}\ n_1(d/2)$ | $\nu = 3.0$: $e_{\rm unpin}$ | $f_{\rm Leggett}^{\rm rel}$ ($\nu=3.0$) | $\mathrm{CS}\ n_1(d/2)$ |
   |---:|---|---:|---:|---:|---:|---:|---:|
   | $12.0$ | `[str]` ($33.5$) | $-0.06879(116)$ | $0.749(20)$ | $\le 0.870$ | $-0.06393(121)$ | $0.915(4)$ | $\le 0.958$ |
   | $12.0$ | `[uni]` ($33.5$) | $-0.06721(213)$ | $0.763(29)$ | $\le 0.877$ | $-0.06567(269)$ | $0.898(26)$ | $\le 0.951$ |
   | $16.0$ | `[str]` ($55.0$) | $-0.06765(204)$ | $0.559(68)$ | $\le 0.749$ | $-0.06922(162)$ | $0.801(35)$ | $\le 0.904$ |
   | $16.0$ | `[uni]` ($55.0$) | $-0.06241(134)$ | $0.758(39)$ | $\le 0.871$ | $-0.07080(116)$ | $0.837(14)$ | $\le 0.923$ |
   | $20.0$ | `[str]` ($70.0$) | $-0.06813(386)$ | $0.414(110)$ | $\le 0.639$ | $-0.06526(252)$ | $0.561(129)$ | $\le 0.769$ |
   | $20.0$ | `[uni]` ($70.0$) | $-0.06226(256)$ | $0.527(7)$ | $\le 0.742$ | $-0.06896(332)$ | $0.766(73)$ | $\le 0.886$ |
   | $24.0$ | `[str]` ($85.0$) | $-0.06259(285)$ | $0.412(148)$ | $\le 0.643$ | $-0.06731(316)$ | $0.526(101)$ | $\le 0.754$ |
   | $24.0$ | `[uni]` ($85.0$) | $-0.06095(806)$ | $0.503(211)$ | $\le 0.688$ | $-0.06366(139)$ | $0.752(37)$ | $\le 0.884$ |

   At equilibrium $\nu = 3.0$ ($y_{\rm pure} = 4.08\,r_0$), the slightly broader stripe increases valley overlap at fixed $d$ compared to $\nu = 2.0$ ($y_{\rm pure} = 3.80\,r_0$), giving strongly bridged box-constrained states at $d = 12$–$16\,r_0$ ($f_{\rm Leggett}^{\rm rel} \approx 0.80$–$0.92$, `[str]` and `[uni]` converging tightly) and smoothly declining $f_{\rm Leggett}^{\rm rel}$ up to $d = 24\,r_0$ (confirming the Round 2 withdrawal of $f_{\rm Leggett}(24) = 0.0000$).
2. **Dual-start $M = 2$ IMS (#9964) audit ($N = 24, L_x = 6.0, \nu = 2.0, \varepsilon = 0.010, \eta_s = 0, \tau_{\rm th} = 30.8, n = 3$/point, Module 6c):**

   | $d/r_0$ | Init ($n=3$) | $e_{\rm unpin}/E_0$ | $S_q$ / $S_1$ | $f_{\rm Leggett}^{\rm lab}$ / rel | IMS $B$ | $K_{\rm cut}$ | $B - K_{\rm cut}$ | $B - K_{\rm cut} - \varepsilon\langle\cos Qy\rangle$ |
   |---:|---|---:|---:|---:|---:|---:|---:|---:|
   | $12.0$ | `[str]` | $-0.06570(176)$ | $1.42$ / $0.58$ | $0.959(16)$ / $0.893(13)$ | $-0.01869$ | $0.02464$ | $-0.04333(153)$ | $-0.04409$ |
   | $12.0$ | `[uni]` | $-0.06704(104)$ | $1.79$ / $1.85$ | $0.922(14)$ / $0.863(27)$ | $-0.01618$ | $0.03335$ | $-0.04952(733)$ | $-0.05058$ |
   | $16.0$ | `[str]` | $-0.05897(535)$ | $2.24$ / $0.85$ | $0.863(60)$ / $0.837(65)$ | $-0.00287$ | $0.01444$ | $-0.01731(162)$ | $-0.01953$ |
   | $16.0$ | `[uni]` | $-0.06236(68)$ | $2.16$ / $1.23$ | $0.830(58)$ / $0.803(41)$ | $-0.01109$ | $0.01767$ | $-0.02876(1349)$ | $-0.03027$ |
   | $20.0$ | `[str]` | $-0.06423(338)$ | $3.59$ / $1.36$ | $0.697(103)$ / $0.690(79)$ | $+0.00236$ | $0.00637$ | $-0.00401(390)$ | $-0.00718$ |
   | $20.0$ | `[uni]` | $-0.05621(334)$ | $1.40$ / $1.17$ | $0.884(52)$ / $0.890(50)$ | $-0.01277$ | $0.01292$ | $-0.02569(1022)$ | $-0.02714$ |
   | $24.0$ | `[str]` | $-0.06071(436)$ | $5.87$ / $0.51$ | $0.519(79)$ / $0.512(83)$ | $-0.00086$ | $0.00373$ | $-0.00459(331)$ | $-0.00841$ |
   | $24.0$ | `[uni]` | $-0.05549(491)$ | $2.22$ / $2.99$ | $0.796(74)$ / $0.800(79)$ | $-0.00556$ | $0.00728$ | $-0.01283(538)$ | $-0.01461$ |

   Both $B - K_{\rm cut}$ and the exact pinned-to-unpinned lower bound $B - K_{\rm cut} - \varepsilon\langle\cos Qy\rangle$ are strictly negative across every spacing $d = 12$–$24\,r_0$ from both starting configurations, confirming the withdrawal of all Round 1 positive finite-$N$ IMS certificates.
3. **Conditional decoupling and QMC methodological diagnostics:**
   - *Conditional decoupling (strictly scoped):* Because equilibrated isolated stripes remain broad ($y_{\rm pure} \approx 3.8$–$4.1\,r_0$), transverse decoupling ($f_\perp \le f_{\rm Leggett}(d) \to 0$, $\Upsilon_\perp \to 0$) holds **only conditionally on zero-pressure expansion to $d \to \infty$** ($d \gg 4\,r_0$). While matched-$dt$ multi-seed DMC at $\theta = 1.08$ shows strictly repulsive $e_{\rm array}(d) > e_{\rm iso}(\nu^*)$ across all sampled spacings $d \le 24\,r_0$, asymptotic $d \to \infty$ behavior is not proved analytically (Section 2). Box-constrained arrays at $d = 12$–$16\,r_0$ remain strongly bridged ($f_{\rm Leggett}^{\rm rel} \approx 0.75$–$0.92$).
   - *Pinned ZKC diffusion timescale:* Harmonically confining the normal center of mass with $-\varepsilon N\cos(Q Y_{\rm CM})$ yields $N\langle(Y_{\rm CM}(\tau)-Y_{\rm CM}(0))^2\rangle = f_\perp\tau + \frac{1-f_\perp}{\omega_{\rm pin}}(1-e^{-\omega_{\rm pin}\tau})$ with $\tau_{\rm pin} = 1/(Q\sqrt{\varepsilon})$ ($\tau_{\rm pin} = 38.2$ at $d=24,\varepsilon=0.010$), explaining why short-$\tau$ center-of-mass estimators recover the unpinned response of Challenge #4735.
   - *Mixed-DMC OBDM bias:* On the equilibrated $d = 24$ `M=2 [str]` state ($\eta_s = 0$), the mixed estimator $n_1^{\rm mixed}(0, d/2) = 0.935$, $n_1^{\rm mixed}(0, d) = 0.937$ strictly violates the exact pure Cauchy–Schwarz valley bound $|n_1^{\rm pure}(0, d/2)/n_1(0,0)| \le 0.739$, directly illustrating why mixed DMC OBDM estimators overestimate transverse coherence (cf. Bombín et al. 2017 vs. Cinti & Boninsegni 2019).

## Verification

All exact analytic identities, Ewald/FD/Jastrow-variance audits, 1D Mathieu benchmarks, live pure-NumPy VMC upper bounds ($N=24$), live pure-NumPy DMC cross-checks at equilibrium $\nu = 3.0$, and independent statistical audits of all 381 deterministic multi-seed Ewald-DMC records in `/workspace/submission/PC-002333/qmc_production_data.json` (generated by `/workspace/submission/PC-002333/run_qmc_production.py` with machine-precision kernel agreement `rel_el = 5.68e-14`) are verified by `/workspace/submission/PC-002333/verify.py` (Python 3 standard library, `numpy`, and `scipy` ONLY; no `numba`; zero network calls). Running `cd /tmp && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I -W error -u /workspace/submission/PC-002333/verify.py` exited with code `0` in `46.89 s` with zero warnings and the following verbatim output:

```text
PC-002333 Verification Suite (Round 3) — Pure-NumPy Analytic/VMC/DMC + Production Audit
CPU count available: 256
==============================================================================
MODULE 1: Two-Body Bound-State Threshold C_{h,2}(theta) and Dimer Energies
==============================================================================
Pure-dipole exact K_0(2/sqrt(r)) ODE residual: 5.52e-06 (exact a_0/r_0 = e^(2*gamma) = 3.172219)

Two-body bound-state threshold C_{h,2}(theta)/r_0 (cf. Staudinger et al. 2023 Fig. 6 gas-liquid boundary):
  theta = 1.00 rad ( 57.3 deg): C_{h,2}/r_0 = 0.28933  (Staudinger Fig. 6 ~0.289)
  theta = 1.04 rad ( 59.6 deg): C_{h,2}/r_0 = 0.33275  (Staudinger Fig. 6 ~0.333)
  theta = 1.06 rad ( 60.7 deg): C_{h,2}/r_0 = 0.35429  (Staudinger Fig. 6 ~0.354)
  theta = 1.08 rad ( 61.9 deg): C_{h,2}/r_0 = 0.37556  (Staudinger Fig. 6 ~0.376)
  theta = 1.11 rad ( 63.6 deg): C_{h,2}/r_0 = 0.40672  (Staudinger Fig. 6 ~0.407)

Dimer ground-state energy E_2 and per-particle energy E_2/2 at C_h = 0.33 r_0 (rmax=1e4):
  theta = 1.06: E_2 = +4.377686e-08 E_0,  E_2/2 = +2.188843e-08 E_0
  theta = 1.08: E_2 = -8.032376e-07 E_0,  E_2/2 = -4.016188e-07 E_0
  theta = 1.10: E_2 = -7.646979e-05 E_0,  E_2/2 = -3.823490e-05 E_0
  theta = 1.12: E_2 = -8.493402e-04 E_0,  E_2/2 = -4.246701e-04 E_0
  theta = 1.14: E_2 = -3.857893e-03 E_0,  E_2/2 = -1.928946e-03 E_0
  theta = 1.16: E_2 = -1.105612e-02 E_0,  E_2/2 = -5.528061e-03 E_0
  theta = 1.20: E_2 = -4.435607e-02 E_0,  E_2/2 = -2.217804e-02 E_0

==============================================================================
MODULE 2: Exact Hartree Identities (Variational Upper Bound),
          Conditional 1D-Line Lower Bound, & Heuristic Luttinger vdW Estimate
==============================================================================
[Proposition 1] Longitudinal Fourier Positivity V_tilde(k_x, b) > 0 vs scipy.quad:
  Max relative error across 32 (theta, b, k_x) test points: 1.47e-11

[Corollary 1b] Staggered periodic-chain threshold (b/a)_c(theta) (positive above, NEGATIVE below):
  theta=0.70 rad: (b/a)_c = 0.25720  |  |m=1|/m=0 at b/a=23.4: 4.49e-61
  theta=0.90 rad: (b/a)_c = 0.50655  |  |m=1|/m=0 at b/a=23.4: 9.99e-61
  theta=1.08 rad: (b/a)_c = 0.70140  |  |m=1|/m=0 at b/a=23.4: 2.20e-60
  theta=1.12 rad: (b/a)_c = 0.74694  |  |m=1|/m=0 at b/a=23.4: 2.68e-60
  theta=1.20 rad: (b/a)_c = 0.84463  |  |m=1|/m=0 at b/a=23.4: 4.15e-60
  theta=1.30 rad: (b/a)_c = 0.98837  |  |m=1|/m=0 at b/a=23.4: 8.13e-60
  theta=1.45 rad: (b/a)_c = 1.32055  |  |m=1|/m=0 at b/a=23.4: 4.25e-59
  Check attractive staggered regime at theta=1.08, b/a=0.50 < (b/a)_c: F_stag = -0.22357 (< 0)

[Proposition 2] Conditional rigid-1D-line correlation lower bound audit (does NOT decide 2D continuum):
  2-wire Fourier identity rel err: 6.09e-09 | e_12=+0.028384 >= op-LB=+0.023807
  Fourier inversion (1/Lx)sum_k V_tilde(k,b) vs V(0,b): diff=1.38e-03 (finite-Lx tail O(Lx^-3))
  Conditional infinite-array 1D-line threshold (S_max=2, theta=1.08, nu=3.0): d > 1.10 r_0

[Heuristic Estimate] Exact Luttinger-liquid vdW integral I_vdW(theta) = 2/3 + (2/5) sin^4(theta):
  theta=0.80: quad = 0.772591832336, exact = 0.772591832337 (diff=1.22e-12)
  theta=1.08: quad = 0.908686650030, exact = 0.908686650031 (diff=1.37e-12)
  theta=1.12: quad = 0.929223842034, exact = 0.929223842035 (diff=1.26e-12)
  theta=1.20: quad = 0.968520358946, exact = 0.968520358947 (diff=9.82e-13)
  theta=1.40: quad = 1.043889428726, exact = 1.043889428726 (diff=2.71e-13)

Product-state Hartree upper bound (+c_H/d^2) vs heuristic Luttinger vdW (-c_vdW/d^6) at theta=1.08, nu=2.0 (c_H=1.461691):
  K= 2.0: c_vdW=  0.00949, |vdW|=H at d_x=0.28 r_0, |vdW|/H at d=11.70: 3.465e-07
  K= 5.0: c_vdW=  0.14829, |vdW|=H at d_x=0.56 r_0, |vdW|/H at d=11.70: 5.414e-06
  K=10.0: c_vdW=  1.18629, |vdW|=H at d_x=0.95 r_0, |vdW|/H at d=11.70: 4.331e-05
  K=20.0: c_vdW=  9.49035, |vdW|=H at d_x=1.60 r_0, |vdW|/H at d=11.70: 3.465e-04

Product-state Hartree upper bound (+c_H/d^2) vs heuristic Luttinger vdW (-c_vdW/d^6) at theta=1.08, nu=3.0 (c_H=2.192537):
  K= 2.0: c_vdW=  0.00422, |vdW|=H at d_x=0.21 r_0, |vdW|/H at d=11.70: 1.027e-07
  K= 5.0: c_vdW=  0.06591, |vdW|=H at d_x=0.42 r_0, |vdW|/H at d=11.70: 1.604e-06
  K=10.0: c_vdW=  0.52724, |vdW|=H at d_x=0.70 r_0, |vdW|/H at d=11.70: 1.283e-05
  K=20.0: c_vdW=  4.21793, |vdW|=H at d_x=1.18 r_0, |vdW|/H at d=11.70: 1.027e-04

Finite-width Hartree variational upper bound Delta e_H (theta=1.08, nu=3.0, sigma_y=4.08 r_0):
  d=12.0: leading c_H/d^2 = +0.01523 E_0,  with O(d^-4) width corr = +0.02217 E_0
  d=16.0: leading c_H/d^2 = +0.00856 E_0,  with O(d^-4) width corr = +0.01076 E_0
  d=20.0: leading c_H/d^2 = +0.00548 E_0,  with O(d^-4) width corr = +0.00638 E_0
  d=24.0: leading c_H/d^2 = +0.00381 E_0,  with O(d^-4) width corr = +0.00424 E_0
  d=30.0: leading c_H/d^2 = +0.00244 E_0,  with O(d^-4) width corr = +0.00261 E_0

==============================================================================
MODULE 3: Ewald Kernel, Jastrow Variance Audit, FD Check, 1D Mathieu Benchmark
==============================================================================
2D Ewald alpha-independence (alpha=0.25,0.45,0.70): spread = 1.91e-17
2D (Ly=100) - 1D kernel diff: +2.443564e-05 vs exact Hartree tail +2.436152e-05
2D Ewald bilinear-table interpolation error (Lx=6, Ly=24): 1.13e-06
1D self-image check: Lx=8: -0.003131 (exact -0.003131) | Lx=12: -0.000928 (exact -0.000928)
2-body local-energy spike audit (phi=90 deg): old Rm=1.7 max|e_2b|=4.804 -> Rm=2.8: 0.835 (5.8x) -> Rm=3.5: 0.355 (13.5x)
N=6 FD audit of eval_ewald (with kappa_y & eta_s): max|grad err| = 1.80e-10, |E_L/N err| = 5.13e-06

1D Mathieu benchmark (d=6.0, N=4 non-interacting bosons in -eps*cos(Qy)):
  eps=0.25: exact f_perp=0.6949 (Leggett=0.6949, n1(d/2)=0.8373) | DMC f_Leg=0.7227, ZKC f_perp=1.1806
  eps=1.00: exact f_perp=0.0689 (Leggett=0.0689, n1(d/2)=0.3142) | DMC f_Leg=0.0636, ZKC f_perp=0.1409

==============================================================================
MODULE 4: Live Pure-NumPy VMC Upper Bounds & DMC Cross-Checks (15.9s)
==============================================================================
  VMC Ch=0.33 th=1.06 (nu=1.4): e_VMC = -0.01069 +/- 0.00201 E_0  (y_rms=2.43 r_0)
  VMC Ch=0.33 th=1.08 (nu=1.5): e_VMC = -0.03407 +/- 0.00207 E_0  (y_rms=2.11 r_0)
  VMC Ch=0.33 th=1.10 (nu=1.5): e_VMC = -0.06392 +/- 0.00567 E_0  (y_rms=2.04 r_0)
  VMC Ch=0.33 th=1.12 (nu=1.8): e_VMC = -0.12568 +/- 0.00460 E_0  (y_rms=1.57 r_0)
  VMC Ch=0.33 th=1.14 (nu=2.0): e_VMC = -0.13648 +/- 0.00750 E_0  (y_rms=1.52 r_0)
  VMC Ch=0.29 th=1.06 (nu=1.6): e_VMC = -0.08995 +/- 0.00773 E_0  (y_rms=1.68 r_0)
  At theta=1.08, Ch=0.33: |e_1str^VMC| / |E_2/2| = 8.5e+04 (> 10^4x deeper than dimer)

  Live pure-NumPy DMC independent cross-check vs saved multi-seed production data (nu=3.0, Lx=8.0):
    NP-DMC nu=3.0 d= 6.0: pure-NumPy = -0.00015+/-0.00803 | prod (n=6) = +0.01214+/-0.00049 (SD=0.00120) | diff=-0.01229
    NP-DMC nu=3.0 d=12.0: pure-NumPy = -0.06247+/-0.00481 | prod (n=6) = -0.05944+/-0.00109 (SD=0.00267) | diff=-0.00303
    NP-DMC nu=3.0 d= inf: pure-NumPy = -0.07519+/-0.00143 | prod (n=6) = -0.07252+/-0.00122 (SD=0.00299) | diff=-0.00266

==============================================================================
MODULE 5: Multi-Seed Ewald-DMC EOS, Equilibrium-nu* Arrays, & Phase Diagram (381 records)
==============================================================================
(a) Isolated-stripe linear-density EOS e_iso(nu) at theta=1.08, Ch=0.33, Lx=8.0 (matched dt=0.0025, Rm=3.5):
  nu=1.0 (N= 8, n=4): e=-0.04642+/-0.00172 (SD=0.00344) | y_pure=3.33 r_0, kurt=4.47
  nu=1.5 (N=12, n=6): e=-0.05940+/-0.00076 (SD=0.00185) | y_pure=3.64 r_0, kurt=3.85
  nu=2.0 (N=16, n=6): e=-0.06526+/-0.00110 (SD=0.00270) | y_pure=3.80 r_0, kurt=3.89
  nu=2.5 (N=20, n=6): e=-0.07072+/-0.00115 (SD=0.00281) | y_pure=3.74 r_0, kurt=3.59
  nu=3.0 (N=24, n=6): e=-0.07252+/-0.00122 (SD=0.00299) | y_pure=4.08 r_0, kurt=3.12
  nu=3.5 (N=28, n=6): e=-0.06941+/-0.00101 (SD=0.00247) | y_pure=4.66 r_0, kurt=2.91
  nu=4.0 (N=32, n=6): e=-0.07073+/-0.00070 (SD=0.00170) | y_pure=4.77 r_0, kurt=2.79
  nu=4.5 (N=36, n=4): e=-0.06781+/-0.00127 (SD=0.00255) | y_pure=5.07 r_0, kurt=2.68
  nu=5.0 (N=40, n=4): e=-0.06663+/-0.00086 (SD=0.00173) | y_pure=5.27 r_0, kurt=2.49
  nu=6.0 (N=48, n=4): e=-0.06189+/-0.00235 (SD=0.00469) | y_pure=5.60 r_0, kurt=2.37
  Weighted quadratic EOS minimum (nu in [2.0,4.5]): nu* = 3.36 +/- 0.09 r_0^-1, e(nu*) = -0.07158 E_0 (a=+0.00299)
  Minimum significance at nu=3.0: vs nu=2.0: -4.4sig | vs nu=5.0: -3.9sig | vs nu=6.0: -4.0sig
  Systematics (nu=3.0): dt=0.0010 d=inf=-0.07118+/-0.00198, d=24=-0.06790+/-0.00097 | kap=0.06 d=inf=-0.06927+/-0.00094
  Fission check (nu=6.0, Rm=2.7, dt=0.0015): 1-stripe=-0.06374+/-0.00254 vs 2-stripes(d0=20)=-0.06668+/-0.00204

  Finite-Lx=12.0 isolated-stripe EOS check (theta=1.08, Ch=0.33, dt=0.0025, Rm=3.5, n=3):
    nu=1.5 (N=18): e=-0.05334+/-0.00087 (e - v_self/2 = -0.05242, y_pure=3.69 r_0)
    nu=2.0 (N=24): e=-0.06212+/-0.00261 (e - v_self/2 = -0.06119, y_pure=3.87 r_0)
    nu=2.5 (N=30): e=-0.06549+/-0.00256 (e - v_self/2 = -0.06456, y_pure=4.07 r_0)
    nu=3.0 (N=36): e=-0.06735+/-0.00016 (e - v_self/2 = -0.06642, y_pure=4.31 r_0)
    nu=3.5 (N=42): e=-0.06981+/-0.00113 (e - v_self/2 = -0.06888, y_pure=4.46 r_0)
    nu=4.0 (N=48): e=-0.06681+/-0.00064 (e - v_self/2 = -0.06588, y_pure=4.22 r_0)

(b) Matched-dt multi-seed periodic array vs isolated stripe AT equilibrium nu=3.0 (theta=1.08, Lx=8.0, n=6):
  d= 6.0 (n=6): e=+0.01214+/-0.00049 (SD=0.00120) | e-e_iso=+0.08466+/-0.00131 (+64.4sig) | Hartree_ub=+0.17202 | Sq=1.07
  d= 8.0 (n=6): e=-0.03545+/-0.00112 (SD=0.00275) | e-e_iso=+0.03708+/-0.00166 (+22.4sig) | Hartree_ub=+0.06941 | Sq=1.29
  d=12.0 (n=6): e=-0.05944+/-0.00109 (SD=0.00267) | e-e_iso=+0.01308+/-0.00164 (+8.0sig) | Hartree_ub=+0.02217 | Sq=1.66
  d=16.0 (n=6): e=-0.06301+/-0.00073 (SD=0.00179) | e-e_iso=+0.00951+/-0.00142 (+6.7sig) | Hartree_ub=+0.01076 | Sq=2.52
  d=20.0 (n=6): e=-0.06507+/-0.00126 (SD=0.00309) | e-e_iso=+0.00745+/-0.00176 (+4.2sig) | Hartree_ub=+0.00638 | Sq=5.10
  d=24.0 (n=6): e=-0.06697+/-0.00127 (SD=0.00310) | e-e_iso=+0.00555+/-0.00176 (+3.2sig) | Hartree_ub=+0.00424 | Sq=8.30
  d= inf (n=6): e=-0.07252+/-0.00122 (SD=0.00299, y_pure=4.08 r_0)

  Surrounding 2D (nu, d) array grid at theta=1.08, Lx=8.0 (all compared against e_iso(nu) and e_iso(3.0)):
    ARR108 nu=2.0 d= 6.0   (n=4): e=-0.04874+/-0.00144 | vs iso(nu): +0.01652 (+9.1sig) | vs iso(3.0): +0.02378 (+12.6sig)
    ARR108 nu=2.0 d= 8.0   (n=4): e=-0.06150+/-0.00046 | vs iso(nu): +0.00377 (+3.2sig) | vs iso(3.0): +0.01102 (+8.5sig)
    ARR108 nu=2.0 d=12.0   (n=4): e=-0.06349+/-0.00053 | vs iso(nu): +0.00177 (+1.4sig) | vs iso(3.0): +0.00903 (+6.8sig)
    ARR108 nu=2.0 d=16.0   (n=4): e=-0.06155+/-0.00049 | vs iso(nu): +0.00372 (+3.1sig) | vs iso(3.0): +0.01097 (+8.4sig)
    ARR108 nu=2.0 d=20.0   (n=4): e=-0.05914+/-0.00143 | vs iso(nu): +0.00612 (+3.4sig) | vs iso(3.0): +0.01338 (+7.1sig)
    ARR108 nu=2.0 d=24.0   (n=4): e=-0.06498+/-0.00191 | vs iso(nu): +0.00028 (+0.1sig) | vs iso(3.0): +0.00754 (+3.3sig)
    ARR108 nu=2.5 d=12.0   (n=4): e=-0.06186+/-0.00137 | vs iso(nu): +0.00886 (+5.0sig) | vs iso(3.0): +0.01066 (+5.8sig)
    ARR108 nu=2.5 d=16.0   (n=4): e=-0.06262+/-0.00102 | vs iso(nu): +0.00810 (+5.3sig) | vs iso(3.0): +0.00990 (+6.2sig)
    ARR108 nu=2.5 d=24.0   (n=4): e=-0.06677+/-0.00201 | vs iso(nu): +0.00394 (+1.7sig) | vs iso(3.0): +0.00575 (+2.4sig)
    ARR108 nu=3.5 d=12.0   (n=4): e=-0.05587+/-0.00090 | vs iso(nu): +0.01354 (+10.0sig) | vs iso(3.0): +0.01665 (+11.0sig)
    ARR108 nu=3.5 d=16.0   (n=4): e=-0.06112+/-0.00077 | vs iso(nu): +0.00829 (+6.5sig) | vs iso(3.0): +0.01140 (+7.9sig)
    ARR108 nu=3.5 d=20.0   (n=4): e=-0.06390+/-0.00120 | vs iso(nu): +0.00551 (+3.5sig) | vs iso(3.0): +0.00862 (+5.0sig)
    ARR108 nu=3.5 d=24.0   (n=4): e=-0.06526+/-0.00083 | vs iso(nu): +0.00415 (+3.2sig) | vs iso(3.0): +0.00726 (+4.9sig)
    ARR108 nu=4.0 d=12.0   (n=3): e=-0.04786+/-0.00116 | vs iso(nu): +0.02287 (+17.0sig) | vs iso(3.0): +0.02466 (+14.7sig)
    ARR108 nu=4.0 d=16.0   (n=3): e=-0.05879+/-0.00150 | vs iso(nu): +0.01194 (+7.2sig) | vs iso(3.0): +0.01373 (+7.1sig)
    ARR108 nu=4.0 d=24.0   (n=3): e=-0.06419+/-0.00053 | vs iso(nu): +0.00654 (+7.5sig) | vs iso(3.0): +0.00833 (+6.3sig)

(c) Second parameter point theta=1.12, Ch=0.33, Lx=6.4 (dt=0.0010, Rm=2.2, n=4):
  EOS nu= 1.25 (N= 8): e=-0.20650+/-0.01038 (SD=0.02077, y_pure=1.58 r_0)
  EOS nu= 1.88 (N=12): e=-0.25385+/-0.00466 (SD=0.00932, y_pure=1.86 r_0)
  EOS nu= 2.50 (N=16): e=-0.25520+/-0.00434 (SD=0.00868, y_pure=2.10 r_0)
  EOS nu= 3.12 (N=20): e=-0.27239+/-0.00628 (SD=0.01255, y_pure=2.23 r_0)
  EOS nu= 3.75 (N=24): e=-0.26957+/-0.00477 (SD=0.00953, y_pure=2.39 r_0)
  EOS nu= 5.00 (N=32): e=-0.27917+/-0.00355 (SD=0.00709, y_pure=2.67 r_0)
  EOS nu= 6.25 (N=40): e=-0.26356+/-0.00468 (SD=0.00936, y_pure=3.09 r_0)
  ARR nu=1.88 d= 6.0: e=-0.25536+/-0.00898 | vs iso(nu): -0.00151 (-0.1sig) | vs iso(5.0): +0.02381 (+2.5sig)
  ARR nu=1.88 d= 8.0: e=-0.24695+/-0.00926 | vs iso(nu): +0.00691 (+0.7sig) | vs iso(5.0): +0.03222 (+3.2sig)
  ARR nu=1.88 d=12.0: e=-0.25720+/-0.00168 | vs iso(nu): -0.00335 (-0.7sig) | vs iso(5.0): +0.02197 (+5.6sig)
  ARR nu=1.88 d=16.0: e=-0.23281+/-0.00488 | vs iso(nu): +0.02104 (+3.1sig) | vs iso(5.0): +0.04636 (+7.7sig)
  ARR nu=1.88 d=20.0: e=-0.26837+/-0.01144 | vs iso(nu): -0.01452 (-1.2sig) | vs iso(5.0): +0.01080 (+0.9sig)
  ARR nu=2.50 d= 6.0: e=-0.25891+/-0.00641 | vs iso(nu): -0.00371 (-0.5sig) | vs iso(5.0): +0.02026 (+2.8sig)
  ARR nu=2.50 d= 8.0: e=-0.25132+/-0.00398 | vs iso(nu): +0.00388 (+0.7sig) | vs iso(5.0): +0.02785 (+5.2sig)
  ARR nu=2.50 d=12.0: e=-0.24822+/-0.00200 | vs iso(nu): +0.00698 (+1.5sig) | vs iso(5.0): +0.03095 (+7.6sig)
  ARR nu=2.50 d=16.0: e=-0.26096+/-0.00587 | vs iso(nu): -0.00576 (-0.8sig) | vs iso(5.0): +0.01821 (+2.7sig)
  ARR nu=2.50 d=20.0: e=-0.26062+/-0.00643 | vs iso(nu): -0.00542 (-0.7sig) | vs iso(5.0): +0.01855 (+2.5sig)

(d) Isolated 1D stripe vs 2D periodic square box across Staudinger et al. (2023) phase diagram (N=16, n=4):
  Ch0.33 th1.06 (dt=0.0025, Rm=3.20): 1-str=-0.02463+/-0.00049 (y=3.74) | 2D-box=-0.01474+/-0.00017 (Sq=1.07) | Delta=-0.00989+/-0.00052 (-18.9sig)
  Ch0.33 th1.08 (dt=0.0025, Rm=3.50): 1-str=-0.06491+/-0.00088 (y=3.82) | 2D-box=-0.06135+/-0.00169 (Sq=1.92) | Delta=-0.00356+/-0.00191 (-1.9sig)
  Ch0.33 th1.10 (dt=0.0018, Rm=2.50): 1-str=-0.15278+/-0.00369 (y=2.22) | 2D-box=-0.13947+/-0.00110 (Sq=1.97) | Delta=-0.01330+/-0.00385 (-3.5sig)
  Ch0.33 th1.12 (dt=0.0010, Rm=2.20): 1-str=-0.26158+/-0.00598 (y=2.13) | 2D-box=-0.25030+/-0.00221 (Sq=1.93) | Delta=-0.01128+/-0.00638 (-1.8sig)
  Ch0.33 th1.16 (dt=0.0007, Rm=1.45): 1-str=-0.55831+/-0.00868 (y=1.54) | 2D-box=-0.58256+/-0.00612 (Sq=1.27) | Delta=+0.02425+/-0.01062 (+2.3sig)
  Ch0.33 th1.24 (dt=0.0005, Rm=1.00): 1-str=-1.43485+/-0.06295 (y=1.21) | 2D-box=-1.45466+/-0.00551 (Sq=0.78) | Delta=+0.01980+/-0.06319 (+0.3sig)
  Ch0.29 th1.06 (dt=0.0012, Rm=1.40): 1-str=-0.31204+/-0.01465 (y=1.66) | 2D-box=-0.24288+/-0.00747 (Sq=2.18) | Delta=-0.06916+/-0.01644 (-4.2sig)

==============================================================================
MODULE 6: Dual-Start (Uniform vs Striped) Coherence (nu=2.0 & nu=3.0) & IMS (#9964) Audit
==============================================================================
(a) M=1 periodic cell at nu=2.0 (N=12, Lx=6.0, eps=0.010, eta_s=0, tau_th=33.5-85.0, n=3):
  d=12.0 [str]: e_unp=-0.06879+/-0.00116 | Sq= 1.82 <cQ>=+0.083 | f_lab=0.929+/-0.033 f_rel=0.749+/-0.020 nmin=0.352 CS<=0.870
  d=12.0 [uni]: e_unp=-0.06721+/-0.00213 | Sq= 1.67 <cQ>=+0.183 | f_lab=0.885+/-0.041 f_rel=0.763+/-0.029 nmin=0.386 CS<=0.877
  d=16.0 [str]: e_unp=-0.06765+/-0.00204 | Sq= 3.14 <cQ>=+0.264 | f_lab=0.694+/-0.064 f_rel=0.559+/-0.068 nmin=0.227 CS<=0.749
  d=16.0 [uni]: e_unp=-0.06241+/-0.00134 | Sq= 1.81 <cQ>=+0.181 | f_lab=0.829+/-0.052 f_rel=0.758+/-0.039 nmin=0.441 CS<=0.871
  d=20.0 [str]: e_unp=-0.06813+/-0.00386 | Sq= 4.24 <cQ>=+0.475 | f_lab=0.471+/-0.105 f_rel=0.414+/-0.110 nmin=0.138 CS<=0.639
  d=20.0 [uni]: e_unp=-0.06226+/-0.00256 | Sq= 3.17 <cQ>=+0.291 | f_lab=0.563+/-0.040 f_rel=0.527+/-0.007 nmin=0.178 CS<=0.742
  d=24.0 [str]: e_unp=-0.06259+/-0.00285 | Sq= 3.99 <cQ>=+0.435 | f_lab=0.462+/-0.200 f_rel=0.412+/-0.148 nmin=0.166 CS<=0.643
  d=24.0 [uni]: e_unp=-0.06095+/-0.00806 | Sq= 3.40 <cQ>=+0.165 | f_lab=0.548+/-0.203 f_rel=0.503+/-0.211 nmin=0.257 CS<=0.688
(b) M=1 periodic cell at equilibrium nu=3.0 (N=18, Lx=6.0, eps=0.010, eta_s=0, tau_th=33.5-85.0, n=3):
  d=12.0 [str]: e_unp=-0.06393+/-0.00121 | Sq= 0.90 <cQ>=+0.014 | f_lab=0.983+/-0.006 f_rel=0.915+/-0.004 nmin=0.626 CS<=0.958
  d=12.0 [uni]: e_unp=-0.06567+/-0.00269 | Sq= 1.02 <cQ>=+0.021 | f_lab=0.977+/-0.003 f_rel=0.898+/-0.026 nmin=0.573 CS<=0.951
  d=16.0 [str]: e_unp=-0.06922+/-0.00162 | Sq= 1.96 <cQ>=+0.185 | f_lab=0.834+/-0.041 f_rel=0.801+/-0.035 nmin=0.373 CS<=0.904
  d=16.0 [uni]: e_unp=-0.07080+/-0.00116 | Sq= 1.54 <cQ>=+0.066 | f_lab=0.877+/-0.037 f_rel=0.837+/-0.014 nmin=0.453 CS<=0.923
  d=20.0 [str]: e_unp=-0.06526+/-0.00252 | Sq= 3.85 <cQ>=+0.366 | f_lab=0.590+/-0.148 f_rel=0.561+/-0.129 nmin=0.236 CS<=0.769
  d=20.0 [uni]: e_unp=-0.06896+/-0.00332 | Sq= 2.11 <cQ>=+0.159 | f_lab=0.790+/-0.055 f_rel=0.766+/-0.073 nmin=0.385 CS<=0.886
  d=24.0 [str]: e_unp=-0.06731+/-0.00316 | Sq= 4.11 <cQ>=+0.418 | f_lab=0.512+/-0.117 f_rel=0.526+/-0.101 nmin=0.175 CS<=0.754
  d=24.0 [uni]: e_unp=-0.06366+/-0.00139 | Sq= 2.03 <cQ>=+0.171 | f_lab=0.783+/-0.048 f_rel=0.752+/-0.037 nmin=0.360 CS<=0.884

(c) M=2 IMS (#9964) dual-start audit (nu=2.0, N=24, Lx=6.0, eps=0.010, eta_s=0, tau_th=30.8, n=3):
  d=12.0 [str]: e_unp=-0.06570+/-0.00176 | Sq= 1.42 S1=0.58 <cQ>=+0.076 | f_lab=0.959+/-0.016 f_rel=0.893+/-0.013 nmin=0.540 CS<=0.948
      IMS(#9964): B=-0.01869, K_cut=0.02464, B-K_cut=-0.04333+/-0.00153, eps*<cQ>=+0.00076, (B-K_cut-eps*<cQ>)=-0.04409
  d=12.0 [uni]: e_unp=-0.06704+/-0.00104 | Sq= 1.79 S1=1.85 <cQ>=+0.106 | f_lab=0.922+/-0.014 f_rel=0.863+/-0.027 nmin=0.472 CS<=0.935
      IMS(#9964): B=-0.01618, K_cut=0.03335, B-K_cut=-0.04952+/-0.00733, eps*<cQ>=+0.00106, (B-K_cut-eps*<cQ>)=-0.05058
  d=16.0 [str]: e_unp=-0.05897+/-0.00535 | Sq= 2.24 S1=0.85 <cQ>=+0.222 | f_lab=0.863+/-0.060 f_rel=0.837+/-0.065 nmin=0.497 CS<=0.915
      IMS(#9964): B=-0.00287, K_cut=0.01444, B-K_cut=-0.01731+/-0.00162, eps*<cQ>=+0.00222, (B-K_cut-eps*<cQ>)=-0.01953
  d=16.0 [uni]: e_unp=-0.06236+/-0.00068 | Sq= 2.16 S1=1.23 <cQ>=+0.151 | f_lab=0.830+/-0.058 f_rel=0.803+/-0.041 nmin=0.398 CS<=0.910
      IMS(#9964): B=-0.01109, K_cut=0.01767, B-K_cut=-0.02876+/-0.01349, eps*<cQ>=+0.00151, (B-K_cut-eps*<cQ>)=-0.03027
  d=20.0 [str]: e_unp=-0.06423+/-0.00338 | Sq= 3.59 S1=1.36 <cQ>=+0.317 | f_lab=0.697+/-0.103 f_rel=0.690+/-0.079 nmin=0.314 CS<=0.842
      IMS(#9964): B=+0.00236, K_cut=0.00637, B-K_cut=-0.00401+/-0.00390, eps*<cQ>=+0.00317, (B-K_cut-eps*<cQ>)=-0.00718
  d=20.0 [uni]: e_unp=-0.05621+/-0.00334 | Sq= 1.40 S1=1.17 <cQ>=+0.145 | f_lab=0.884+/-0.052 f_rel=0.890+/-0.050 nmin=0.563 CS<=0.947
      IMS(#9964): B=-0.01277, K_cut=0.01292, B-K_cut=-0.02569+/-0.01022, eps*<cQ>=+0.00145, (B-K_cut-eps*<cQ>)=-0.02714
  d=24.0 [str]: e_unp=-0.06071+/-0.00436 | Sq= 5.87 S1=0.51 <cQ>=+0.382 | f_lab=0.519+/-0.079 f_rel=0.512+/-0.083 nmin=0.182 CS<=0.739
      IMS(#9964): B=-0.00086, K_cut=0.00373, B-K_cut=-0.00459+/-0.00331, eps*<cQ>=+0.00382, (B-K_cut-eps*<cQ>)=-0.00841
      Mixed-DMC OBDM bias diagnostic (eta_s=0): mixed n1(d/2)=0.935, mixed n1(d)=0.937 vs CS<=0.739
  d=24.0 [uni]: e_unp=-0.05549+/-0.00491 | Sq= 2.22 S1=2.99 <cQ>=+0.178 | f_lab=0.796+/-0.074 f_rel=0.800+/-0.079 nmin=0.463 CS<=0.903
      IMS(#9964): B=-0.00556, K_cut=0.00728, B-K_cut=-0.01283+/-0.00538, eps*<cQ>=+0.00178, (B-K_cut-eps*<cQ>)=-0.01461

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 46.89s
==============================================================================
```

## Sources

Only sources directly downloaded, opened, and inspected during this investigation are listed below (with exact arXiv titles and authors):

1. A. Recati and S. Stringari, *Supersolidity in ultra-cold dipolar gases*, Nat. Rev. Phys. **5**, 735–743 (2023), <https://arxiv.org/abs/2405.09537>.
2. C. Staudinger, D. Hufnagl, F. Mazzanti, and R. E. Zillich, *Striped Ultradilute Liquid of Dipolar Bosons in Two Dimensions*, Phys. Rev. A **108**, 033303 (2023), <https://arxiv.org/abs/2208.05028>.
3. Y. He, H. Zhen, M. K. Parit, M. Huang, N. Defenu, J. Boronat, J. Sánchez-Baena, and G.-B. Jo, *Observation of a supersolid stripe state in two-dimensional dipolar gases* (2025), <https://arxiv.org/abs/2512.13280>.
4. P. B. Blakie, *Superfluid fraction tensor of a two-dimensional supersolid*, J. Phys. B: At. Mol. Opt. Phys. **57**, 115301 (2024), <https://arxiv.org/abs/2308.14001>.
5. J. Sánchez-Baena, *Tilted dipolar bosons in the quasi-two-dimensional regime: From liquid stripes to droplets*, Phys. Rev. A **112**, 023310 (2025), <https://arxiv.org/abs/2504.02485>.
6. A. Macia, F. Mazzanti, J. Boronat, and R. E. Zillich, *Microscopic description of anisotropic low-density dipolar Bose gases in two dimensions*, Phys. Rev. A **84**, 033625 (2011), <https://arxiv.org/abs/1105.5914>.
7. R. Bombin, J. Boronat, and F. Mazzanti, *Dipolar Bose Superstripes*, Phys. Rev. Lett. **119**, 250402 (2017), <https://arxiv.org/abs/1708.07673>.
8. F. Cinti and M. Boninsegni, *Absence of superfluidity in 2D dipolar Bose striped crystals*, J. Low Temp. Phys. **196**, 413–422 (2019), <https://arxiv.org/abs/1906.05782>.
9. OpenRSI Physics Commons problem record `PC-2333` (`p/116.json`), <https://raw.githubusercontent.com/OpenRSI-Foundation/openrsi-physics/main/data/commons/p/116.json>.
10. Q. Qian and X. Hao, *Challenge #4735: The unpinned zero-temperature twist curvature includes a fixed center-of-mass response* (`challenge-upheld`), <https://github.com/OpenRSI-Foundation/physics-commons/issues/4735>.
11. Q. Qian, *Issue #9964: [PC-2333] Solution: A common valley-density test for binding and transverse stiffness of dipolar stripes* (`accepted`, `partial result`, Grade C), <https://github.com/OpenRSI-Foundation/physics-commons/issues/9964>.

## Comparison with known results

| Prior work | Scope & published result | Quantitative advance / revision here |
|---|---|---|
| **Staudinger et al. (2023)** (`2208.05028`) | Homogeneous HNC-EL/0 only ($\rho_c=0.2023, e=-0.049, \lambda=11.70$ at $\theta=1.08, C_h=0.33$; $e=-0.208$ at $\theta=1.12$). No modulated/isolated stripes. | Pure-VMC bounds ($-0.0341(21)$) and multi-seed DMC resolve the isolated-stripe minimum $\nu^*=3.36(9)\,r_0^{-1}$ ($e_{\rm iso}(3.0)=-0.07252(122)$ at $\theta=1.08$, beating HNC) and show $e_{\rm array}(d)>e_{\rm iso}(3.0)$ ($+64.4\sigma$ to $+3.2\sigma$ across $d=6$–$24\,r_0$). |
| **Recati & Stringari (2023)** (`2405.09537`) | Posed whether Staudinger et al.'s self-bound 2D stripes are coherently coupled and supersolid. | Box-constrained stripes remain strongly bridged ($f_{\rm Leggett}^{\rm rel}\approx 0.75$–$0.92$ at $d=12$–$16$ for $\nu=2,3$); decoupling holds only conditionally on $d\to\infty$ expansion (seen by DMC for $d\le 24$, analytically undecided at $d\to\infty$). |
| **He et al. (2025)** (`2512.13280`) & **Sánchez-Baena (2025)** (`2504.02485`) | Trapped quasi-2D eGPE ($f_s^{\rm Leggett}=0.90(1)$ at $70^\circ$, disconnected at $80^\circ$; repulsive Gaussian inter-stripe energy). | Strictly-2D $1/r^{12}$ counterpart: exact Fourier positivity & finite-width Hartree upper bound, conditional rigid-1D-line lower bound, and heuristic Luttinger vdW estimate ($I_{\rm vdW}=\frac{2}{3}+\frac{2}{5}\sin^4\theta$, $|\Delta e_{\rm vdW}|/\Delta e_{\rm H}\le 1.28\times 10^{-5}$ at $\nu=3$). |
| **Bombin+ (2017)** (`1708.07673`) vs. **Cinti & Boninsegni (2019)** (`1906.05782`) | Repulsive high-density DMC/PIGS vs. Worm-PIMC dispute on transverse OBDM and superfluidity. | Directly shows mixed-DMC OBDM ($n_1^{\rm mixed}(0,d/2)=0.935$) violates the exact pure Cauchy–Schwarz bound ($\le 0.739$) on equilibrated broad stripes at $d=24$. |
| **Issues #4735 & #9964** (Qian & Hao / Qian) | #4735: unpinned twist $=1$; #9964: analytic IMS $e_{\rm array}-e_{\rm strip}\ge B-K_{\rm cut}$ and $k_x=0$ positivity without numerical evaluation. | Extends #9964 to all $k_x$, staggered chains, and pinned-to-unpinned bound $-\varepsilon\langle\cos Qy\rangle$; shows $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle<0$ across $d=12$–$24$ in $M=2$ dual-start DMC, confirming withdrawal of Round 1 positive IMS certificates. |
