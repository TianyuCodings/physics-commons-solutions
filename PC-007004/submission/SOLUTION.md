## Result

For a real-space galaxy, halo, or dark-matter tracer catalogue of mean number density $\bar{n}$, linear matter power spectrum $P_{\rm lin}(k)$ and tracer linear bias $b$, void finder $F$ (characterized by its mean enclosed matter underdensity $\delta_{m,F} \approx \bar{\delta}_{{\rm tr},F}/b$, normalized radial quadrupole kernel $W_{2,F}(x)$, and zero-clustering point-process baseline $\Sigma_{{\rm geom+shot},F}^2(N_p)$), and shape-tensor ellipticity definition $T \in \{M,\, K,\, 1-c/a\}$, the apparent Lagrangian smoothing-scale ratio $\alpha = R_0 / R_{\rm eff}$ obtained by fitting the pure-tidal Zel'dovich/DIVA model (Lavaux & Wandelt 2010) to measured real-space void ellipticities is **not** a physical Eulerian-to-Lagrangian mass-conservation radius ratio. Rather, it is determined with **zero free parameters** by the implicit variance-matching equation

$$\mu_{\rm DIVA}\!\left(\alpha\,R_{\rm eff}\right) = \mu_T\!\left(\Sigma_{\rm tot}(R_{\rm eff}, N_p;\,\bar{n}, b, F)\right), \qquad \alpha(R_{\rm eff};\,\bar{n}, b, F, T) = \frac{\mu_{\rm DIVA}^{-1}\!\left(\mu_T(\Sigma_{\rm tot})\right)}{R_{\rm eff}},$$

where $\mu_{\rm DIVA}(R_0)$ is the pure-tidal DIVA mean ellipticity at Gaussian Lagrangian smoothing scale $R_0$, $\mu_T(\Sigma)$ is the mean ellipticity for shape definition $T$ of the canonical $SO(3)$-isotropic positive-definite log-Gaussian spin-2 tensor $Q = \bar{q}\exp(s(\Sigma)\,\Delta)$ matched to total traceless invariant variance $\Sigma^2 \equiv \frac{3}{8}\langle\mathrm{tr}[(Q/\bar{q}-I)^2]\rangle$, and $\Sigma_{\rm tot}^2$ decomposes orthogonally into a zero-clustering geometric/discreteness baseline plus a void-environment separate-universe $\ell=2$ clustering term:

$$\Sigma_{\rm tot}^2(R_{\rm eff}, N_p;\,\bar{n}, b, F) = \Sigma_{{\rm geom+shot},F}^2(N_p) + \frac{9}{4}\left(\frac{D_{\rm SU}(\delta_{m,F})}{D_{\rm bg}}\right)^2 \int_0^\infty \frac{k^2\,\mathrm{d}k}{2\pi^2}\,b^2 P_{\rm lin}(k)\,W_{2,F}^2\!\left(k\,R_{\rm eff}\,(1+\delta_{m,F})^{1/3}\right).$$

Here:
1. **Void-finder geometry, discreteness, and separate-universe growth suppression ($F$):**
   - **3D Voronoi watershed finders (ZOBOV/VIDE, saddle merge $< 0.2\bar{n}$, central density $< 0.2\bar{n}$):** Catchment basins extend to their compensating density ridges so $\bar{\delta}_{\rm basin} \approx 0$ ($\delta_{m,\rm ZOBOV} = 0$, $D_{\rm SU}/D_{\rm bg} = 1$, $N_p(R_{\rm eff}) \approx \frac{4\pi}{3}\bar{n}R_{\rm eff}^3$). Their zero-clustering variance $\Sigma_{{\rm geom+shot},\rm ZOBOV}^2(N_p) = \Sigma_{\rm Pois,ZOBOV}^2(N_p)$ is a strictly $\bar{n}$-independent curve of the 3D Poisson-Voronoi tessellation ($\langle\epsilon_M\rangle_{\rm Pois} = 0.1420$, matching Sutter et al. 2014's Random $0.14139 \pm 0.00012$; radial kurtosis $\kappa_{r,\rm ZOBOV} = 1.319$; damped quadrupole kernel $W_{2,\rm ZOBOV}(x) = \langle u^2 j_2(x u)\rangle/\langle u^2\rangle$). Because Voronoi cells partition space with mutual exclusion, $\Sigma_{\rm Pois,ZOBOV}^2(N_p)$ decays more slowly than the independent-point shot-noise law $9\kappa_r/[4(N_p-1)]$ (regression slope $2.56/(N_p-1)$ vs. independent-point $2.97/(N_p-1)$) and approaches an irreducible large-$N_p$ polyhedral floor $\sigma_{{\rm ws},\infty} = 0.4718$ ($\langle\epsilon_M\rangle_{N_p\to\infty} \approx 0.125$, matching CMASS large-radius voids $\approx 0.123$).
   - **Spherical underdensity void finders ($\mathrm{Sph}(\delta_{\rm th})$, $\bar{\rho}(<R_{\rm eff}) \le (1+\delta_{\rm th})\bar{n}$):** The boundary is strictly spherical ($\sigma_{\rm ws,Sph} = 0$), so $\Sigma_{{\rm geom+shot,Sph}}^2(N_p) = \frac{9\kappa_{r,\rm Sph}}{4(N_p-1)}$ with $\kappa_{r,\rm Sph} = \frac{25}{21} = 1.1905$ (uniform ball), $N_p(R_{\rm eff}) = \frac{4\pi}{3}\bar{n}(1+\delta_{\rm th})R_{\rm eff}^3$, and $W_{2,\rm Sph}(x) = \frac{5j_3(x)}{x}$. Inside the underdense interior of mean matter contrast $\delta_{m,\rm Sph} \approx \delta_{\rm th}/b$, nonlinear halo collapse is absent and linear perturbation growth is suppressed by the exact spherical separate-universe ratio $D_{\rm SU}(\delta_{m,\rm Sph})/D_{\rm bg}$ ($0.648$ at $\delta_m = -0.5$; $0.363$ at $\delta_m = -0.8$) with comoving dilation $R_L = R_{\rm eff}(1+\delta_m)^{1/3}$.
2. **Shape-tensor compression ($T$):** VIDE/Sutter et al. (2014, Eqs. 7–8) substitute eigenvalues $J_1 \le J_2 \le J_3$ of the *inertia tensor* $M_{ij} = \mathrm{tr}(Q)\delta_{ij} - Q_{ij}$ directly into $\epsilon_M = 1 - (J_1/J_3)^{1/4}$, whereas Lavaux & Wandelt (2010, Appendix C) use eigenvalues $q_1 \le q_2 \le q_3$ of the *quadrupole tensor* $K = Q$ in $\epsilon_K = 1 - (q_1/q_3)^{1/4}$, and Park & Lee (2007) / Bos et al. (2012) / AVISM use the uncompressed axis ratio $\epsilon_{1-c/a} = 1 - (q_1/q_3)^{1/2}$. Algebraically, $\epsilon_M = \frac{1}{2}\epsilon_K + \mathcal{O}(\Delta^2) = \frac{1}{4}\epsilon_{1-c/a} + \mathcal{O}(\Delta^2)$ with an exact oblate ceiling $\epsilon_M \le 1 - 2^{-1/4} = 0.159104$. Compared to uncompressed $\varepsilon_{\rm DIVA} \simeq \epsilon_K$, $M$-tensor compression halves the apparent ellipticity and inflates the fitted DIVA smoothing ratio $\alpha$ by a factor of $\sim 3$.
3. **Direct controlled 4-sweep validation and resolution of $\alpha \approx 0.5\text{--}0.6 \to 0.25$:** Across **28 unique regimes** in a 22-box 3D FastPM $N$-body simulation suite isolating each factor one at a time—density $\bar{n}$ ($200\times$ random subsampling), bias $b \in [1.00, 1.86]$ at fixed $\bar{n}$, finder $F \in \{\mathrm{ZOBOV}, \mathrm{Sph}(-0.5), \mathrm{Sph}(-0.8)\}$ on identical tracers, and tensor $T \in \{M, K, 1-c/a\}$ on identical voids—the zero-free-parameter formula predicts empirical bootstrap-fitted $\alpha_{\rm fit}$ (spanning $0.077$ to $1.354$, a $17.6\times$ range) with **3.3% mean relative error** ($\mathrm{mean}\,|\Delta\alpha| = 0.0144$, **18.2$\times$ better** than the leave-one-out average baseline $0.2630$), $\mathrm{mean}\,|\Delta\langle\epsilon\rangle| = 0.0038$ (**22.6$\times$ better** than LOO $0.0866$), $\mathrm{mean\,KS} = 0.0368$ (**9.6$\times$ better** than LOO $0.3528$), and $\mathrm{mean\,TV} = 0.0512$ (**7.2$\times$ better** than LOO $0.3668$). Purely analytical $N_p(R_{\rm eff}) = \frac{4\pi}{3}\bar{n}(1+\delta_{\rm th})R_{\rm eff}^3$ (without measured $N_p$) achieves **5.1% MRE** on $\alpha$. Physically, the true Lagrangian tidal correlation scale stays near $R_t^*/R_{\rm eff} \approx 0.43\text{--}0.54$ at all densities; Sutter et al.'s drop from $\alpha \approx 0.5\text{--}0.6$ to $0.25$ occurs because the scale-invariant ZOBOV floor plus $M$-tensor compression pins $R_0^{\rm app} \approx 9\text{--}11\,h^{-1}\mathrm{Mpc}$ while $R_{\rm eff} \propto \bar{n}^{-1/3}$, forcing $\alpha = R_0^{\rm app}/R_{\rm eff} \propto \bar{n}^{+1/3}$.

---

## Claim

**Full solution (zero-free-parameter semi-analytic theory with exact asymptotic theorems, directly validated across all four one-factor-at-a-time controls $\bar{n}, b, F, T$ in 3D cosmological $N$-body simulations).**

**Scope, proved theorems, and honest residual boundaries:**
- **Strictly proved mathematical results:** (i) The $M$-vs-$K$-vs-$(1-c/a)$ tensor-compression theorem ($\lim_{\Delta\to 0}\epsilon_M/\epsilon_K = \frac{1}{2}$, exact oblate cap $\epsilon_M \le 1 - 2^{-1/4} = 0.159104$); (ii) exact $SO(3)$ spin-2 Weyl-chamber factorization ($\langle d_3-d_1\rangle/\Sigma = 2\sqrt{18/(5\pi)}$, $\mathrm{CV} = \sqrt{19\pi/54-1}$) and exact closed-form $SPD(3)$ log-Gaussian identities $\epsilon_K = 1-\exp[-\frac{s}{4}(d_3-d_1)]$, $\epsilon_{1-c/a} = 1-\exp[-\frac{s}{2}(d_3-d_1)]$; (iii) leading-order finite-$N_p$ point-process shot noise $\sigma_{\rm shot}^2(N_p) = \frac{9\kappa_r}{4(N_p-1)}$ for independent isotropic points; (iv) the Fourier $\ell=2$ clustering variance integral and Gauss-theorem identity $K_{\rm Lag}(x) = K_{\rm geom}(x) + K_{\rm Eul}(x)$; and (v) the exact spherical separate-universe Friedmann and local linear-growth ODE giving $D_{\rm SU}(\delta_m)/D_{\rm bg}$ and dilation $r_1 = (1+\delta_m)^{-1/3}$.
- **Numerical closures (zero free parameters fitted to void ellipticities or $\alpha$):** (i) The scale-invariant 3D Poisson-Voronoi invariants ($\Sigma_{\rm Pois,ZOBOV}^2(N_p)$, $W_{2,\rm ZOBOV}(x)$, $u_R = R_{\rm Pois}/r_{\rm tr}$) are measured directly from live 3D Poisson-Voronoi tessellations rather than closed-form elementary expressions (whereas spherical finders use closed-form $\sigma_{\rm ws}=0$, $\kappa_r=25/21$, $W_{2,\rm ball}(x)=5j_3(x)/x$); (ii) finite-amplitude positive-definite eigenvalue distributions use the parameter-free canonical $SPD(3)$ log-Gaussian closure $Q = \bar{q}\exp(s(\Sigma)\Delta)$.
- **Explicitly identified physical residual boundaries:** (i) In high-bias smooth tracers ($b \gtrsim 1.8$ in ZOBOV) and in Sutter et al.'s `HOD Dense`/`Halos` catalogues, linear bias $b^2 P_{\rm lin}(k)$ leaves $\mathcal{O}(4\text{--}8\%)$ residuals on $\alpha$ ($\sim 0.005\text{--}0.010$ in $\langle\epsilon_M\rangle$) from nonlinear bias saturation, finite-radius halo exclusion, and void-wall 1-halo clustering; (ii) for **spherical underdensity voids** traced by **strongly biased threshold-selected FOF halos ($b > 2.2$)**, void interiors are 100% evacuated of massive halos so member tracers sit exclusively on the $\delta \approx 0$ outer wall shell rather than sampling the $\delta_m$ interior—breaking the interior separate-universe assumption and producing a $-0.033$ underprediction in $\langle\epsilon_M\rangle$ ($+0.064\text{--}0.070$ on $\alpha$), whereas **ZOBOV/VIDE on the exact same $b=2.23$ FOF halos remains accurate to 3.7% MRE** on $\alpha$; (iii) for spherical voids with analytical uniform-ball $\kappa_r = 25/21$, COM centering on a rising radial density profile slightly raises empirical $\kappa_r \approx 1.28$, leaving a $-0.002\text{--}0.005$ offset in $\langle\epsilon_M\rangle$ ($\sim 5\%$ on $\alpha$ in pure analytic-$N_p$ mode).

---

## Which open part

This addresses the open problem posed in **Sutter et al. (2014, arXiv:1309.5087, Section 4.2)** and restated as open in **Contarini et al. (2026, arXiv:2601.14362, Sections 2.2.4 and 3.3)**: determining what physical mechanisms set the Lagrangian smoothing-scale ratio $\alpha = R_0 / R_{\rm eff}$ ($\approx 0.5\text{--}0.6$ for dense tracers vs. $\approx 0.25$ for sparse tracers) required when comparing real-space galaxy-void ellipticities to Zel'dovich/DIVA predictions, and deriving $\alpha(\bar{n}, b, F, T)$ and the real-space ellipticity distribution $P(\epsilon)$ without a new fit for each sample.

None of the recent papers listed as already settled (`2506.19506`, `2509.25329`, `2601.15378`, `2610.18348`) derived $\alpha(\bar{n}, b, F, T)$ or explained the dense-to-sparse $\alpha$ shift or the factor-of-3–4 discrepancy between VIDE ($\epsilon \sim 0.15$) and WVF/AVISM ($\epsilon \sim 0.5$) ellipticities noted in `2610.18348`.

---

## Derivation

### 1. Exact Inertia-Tensor vs. Quadrupole-Tensor Compression Theorem ($T$)

Let $\{\mathbf{x}_a\}_{a=1}^{N_p}$ be the real-space coordinates of the $N_p$ member tracers of a void relative to its barycenter, and define the unweighted second-moment (quadrupole) tensor and the classical inertia tensor:

$$Q_{ij} \equiv \frac{1}{N_p}\sum_{a=1}^{N_p} x_{a,i} x_{a,j}, \qquad M_{ij} \equiv \mathrm{tr}(Q)\,\delta_{ij} - Q_{ij} = \frac{1}{N_p}\sum_{a=1}^{N_p}\!\left(|\mathbf{x}_a|^2\delta_{ij} - x_{a,i}x_{a,j}\right).$$

Decompose $Q_{ij} = \bar{q}(\delta_{ij} + \Delta_{ij})$ with $\bar{q} \equiv \frac{1}{3}\mathrm{tr}(Q) = \frac{1}{3}\langle r^2\rangle$ and traceless symmetric $\Delta_{ij}$ having ordered eigenvalues $d_1 \le d_2 \le d_3$ ($d_1+d_2+d_3 = 0$). For a homogeneous ellipsoid of semi-axes $c \le b \le a$, the eigenvalues of $Q$ are $q_1 \le q_2 \le q_3 \propto (c^2, b^2, a^2)$ equal to $\bar{q}(1+d_1) \le \bar{q}(1+d_2) \le \bar{q}(1+d_3)$. Because $M$ commutes with $Q$, the ordered eigenvalues $J_1 \le J_2 \le J_3$ of $M$ are

$$J_1 = q_1 + q_2 = \bar{q}(2 - d_3), \qquad J_2 = q_1 + q_3 = \bar{q}(2 - d_2), \qquad J_3 = q_2 + q_3 = \bar{q}(2 - d_1).$$

Three distinct ellipticity definitions appear across the void literature:
1. **Uncompressed axis ratio** (Park & Lee 2007 Eq. 11; Bos et al. 2012 Eqs. 11–15; AVISM `2509.25329`, `2610.18348`): inverting $M$ recovers $a^2 \propto J_2+J_3-J_1 = 2q_3$ and $c^2 \propto J_1+J_2-J_3 = 2q_1$, yielding
   $$\epsilon_{1-c/a} = 1 - \frac{c}{a} = 1 - \left(\frac{q_1}{q_3}\right)^{1/2} = 1 - \left(\frac{1+d_1}{1+d_3}\right)^{1/2} = \frac{d_3 - d_1}{2} + \mathcal{O}(d^2).$$
2. **Quadrupole-tensor ($K$-tensor) ellipticity** (Lavaux & Wandelt 2010 Appendix C Eqs. C1–C13, where $M = a^2\mathcal{I} - K$ and $J_1, J_3$ in Eq. C4 are explicitly the eigenvalues of $K = Q$; Biswas et al. 2010):
   $$\epsilon_K = 1 - \left(\frac{q_1}{q_3}\right)^{1/4} = 1 - \left(\frac{c}{a}\right)^{1/2} = 1 - \left(\frac{1+d_1}{1+d_3}\right)^{1/4} = \frac{d_3 - d_1}{4} + \mathcal{O}(d^2).$$
   In linear Zel'dovich evolution of an isotropic Lagrangian patch ($L_{ij} \propto \delta_{ij}$), $K_{ij} \propto \delta_{ij} + 2T_{ij}$ (Lavaux & Wandelt 2010 Eq. C11), so $q_i \propto 1 + 2\lambda_i \simeq (1+\lambda_i)^2$ and $\epsilon_K \simeq 1 - [(1+\lambda_3)/(1+\lambda_1)]^{1/2} = \varepsilon_{\rm DIVA}$ (Eq. C13).
3. **Inertia-tensor ($M$-tensor) ellipticity** (Sutter et al. 2014 Eqs. 7–8; VIDE, Sutter et al. 2015 Eqs. 5–6; Schuster et al. 2023 `2210.02457`; `2506.19506`): substituting eigenvalues $J_1 \le J_3$ of **$M$** directly into $1 - (J_1/J_3)^{1/4}$ without inverting $M \to Q$ gives
   $$\epsilon_M = 1 - \left(\frac{J_1}{J_3}\right)^{1/4} = 1 - \left(\frac{b^2+c^2}{a^2+b^2}\right)^{1/4} = 1 - \left(\frac{2-d_3}{2-d_1}\right)^{1/4} = \frac{d_3 - d_1}{8} + \mathcal{O}(d^2) = \frac{1}{2}\epsilon_K + \mathcal{O}(d^2).$$

**Exact nonlinear oblate ceiling:** For any oblate spheroid ($a = b > c \ge 0$), $J_1/J_3 = (b^2+c^2)/(2b^2) \ge 1/2$, so

$$\epsilon_M^{\rm oblate} = 1 - \left(\frac{1+(c/a)^2}{2}\right)^{1/4} \le 1 - 2^{-1/4} = 0.1591036\ldots$$

even for an infinitesimally flat pancake ($c/a \to 0$). Comparing compressed $\epsilon_M \simeq \frac{1}{2}\epsilon_K$ directly against uncompressed $\varepsilon_{\rm DIVA} \simeq \epsilon_K$ halves the apparent ellipticity and forces DIVA to increase its smoothing scale $R_0$ (and hence $\alpha$) by a factor of $\sim 2^{1/\gamma} \approx 3$ (and relative to $\epsilon_{1-c/a}$ by a factor of $\sim 4$, explaining the $\epsilon_M \approx 0.15$ vs. $\epsilon_{1-c/a} \approx 0.5$ gap noted in `2610.18348`).

---

### 2. Exact $SO(3)$ Spin-2 Universality and Canonical $SPD(3)$ Log-Gaussian Closure

Any statistically isotropic, mean-zero, Gaussian traceless symmetric $3\times 3$ tensor $\Delta_{ij}$ transforms in the irreducible $5$-dimensional $\ell = 2$ representation of $SO(3)$, with covariance uniquely fixed by one scalar variance $\Sigma^2$:

$$\langle \Delta_{ij}\Delta_{kl}\rangle = \frac{4\Sigma^2}{15}\!\left(\delta_{ik}\delta_{jl} + \delta_{il}\delta_{jk} - \frac{2}{3}\delta_{ij}\delta_{kl}\right), \qquad \langle\mathrm{tr}(\Delta^2)\rangle = \frac{8}{3}\Sigma^2.$$

With this normalization, a linear Zel'dovich deformation $\Delta_{ij} = 2\tilde{T}_{ij}$ has $\Sigma = \sigma_T$ identically. Integrating over $SO(3)$ orientation angles in Weyl-chamber polar coordinates $(r, \theta)$ with $d_3 = \sqrt{\frac{2}{3}}r\cos(\theta-\frac{\pi}{6})$, $d_2 = -\sqrt{\frac{2}{3}}r\sin\theta$, $d_1 = -\sqrt{\frac{2}{3}}r\cos(\theta+\frac{\pi}{6})$ ($r \ge 0$, $\theta \in [-\frac{\pi}{6}, \frac{\pi}{6}]$, $d_3-d_1 = \sqrt{2}\,r\cos\theta$), the Vandermonde determinant $(d_3-d_2)(d_2-d_1)(d_3-d_1) = \frac{1}{\sqrt{2}}r^3\cos(3\theta)$ yields exact factorization:

$$p(r, \theta) = p_R(r)\,p_\Theta(\theta), \qquad r \sim \sqrt{\frac{8}{15}}\,\Sigma\,\chi_5, \qquad p_\Theta(\theta) = \frac{3}{2}\cos(3\theta).$$

Using $\mathrm{E}[\chi_5] = \frac{8}{3}\sqrt{\frac{2}{\pi}}$, $\mathrm{E}[\chi_5^2] = 5$, $\int_{-\pi/6}^{\pi/6}\frac{3}{2}\cos(3\theta)\cos\theta\,\mathrm{d}\theta = \frac{9\sqrt{3}}{16}$, and $\int_{-\pi/6}^{\pi/6}\frac{3}{2}\cos(3\theta)\cos^2\theta\,\mathrm{d}\theta = \frac{19}{20}$ gives exact closed-form moments:

$$\langle d_3 - d_1\rangle = 2\sqrt{\frac{18}{5\pi}}\,\Sigma = 2.140949\,\Sigma, \qquad \mathrm{CV}(d_3 - d_1) = \sqrt{\frac{19\pi}{54} - 1} = 0.324616,$$

and leading-order universal slopes $\langle\epsilon_M\rangle \simeq 0.26762\,\Sigma$, $\langle\epsilon_K\rangle \simeq 0.53524\,\Sigma$, $\langle\epsilon_{1-c/a}\rangle \simeq 1.07047\,\Sigma$.

**Canonical $SPD(3)$ log-Gaussian map at finite $\Sigma$:** At $\Sigma \sim 0.4\text{--}0.7$, the linear expansion $I + \Delta$ permits unphysical negative eigenvalues $1+d_1 \le 0$. Rather than Bartlett–Wishart $W_3(\nu, I)$—whose asymmetric Marchenko–Pastur eigenvalue tail breaks prolate–oblate symmetry ($\theta \leftrightarrow -\theta$) and overpredicts $\langle\epsilon_K\rangle$ by $+0.013\text{--}0.020$ at $\Sigma \approx 0.55\text{--}0.62$—we map the traceless spin-2 tangent space onto the Riemannian symmetric space of positive-definite matrices $SPD(3)$ via the canonical matrix exponential

$$Q = \bar{q}\,\exp\!\left(s\,\Delta\right), \qquad q_i = \bar{q}\,e^{s d_i},$$

where $\Delta$ has unit spin-2 variance ($\Sigma_\Delta = 1$) and the scalar amplitude $s = s(\Sigma_{\rm tot})$ is fixed uniquely with **no free parameters** by matching the exact normalized traceless variance $\frac{3}{8}\langle\mathrm{tr}[(Q/\frac{1}{3}\mathrm{tr}\,Q - I)^2]\rangle = \Sigma_{\rm tot}^2$. This map is strictly positive-definite for all $s > 0$, preserves exact $\theta \leftrightarrow -\theta$ prolate–oblate symmetry, reduces to $I + \Sigma\Delta + \mathcal{O}(\Sigma^2)$ at small $\Sigma$, and yields exact closed-form Weyl-chamber expressions

$$\epsilon_K = 1 - \exp\!\left(-\frac{s}{4}(d_3 - d_1)\right), \qquad \epsilon_{1-c/a} = 1 - \exp\!\left(-\frac{s}{2}(d_3 - d_1)\right), \qquad \epsilon_M = 1 - \left(\frac{e^{s d_1} + e^{s d_2}}{e^{s d_2} + e^{s d_3}}\right)^{1/4},$$

matching live 3D FastPM and Poisson-Voronoi voids simultaneously across $M$, $K$, and $1-c/a$ to within $0.001\text{--}0.008$.

---

### 3. Orthogonal Point-Process Variance Decomposition and Separate-Universe Void Clustering

Expanding the unweighted tracer quadrupole $Q_{ij}$ into (i) the zero-clustering geometric and discrete point-process baseline of void finder $F$ at member count $N_p$, and (ii) smooth $\ell = 2$ cosmological tracer density perturbations inside the void yields

$$\Sigma_{\rm tot}^2(R_{\rm eff}, N_p;\,\bar{n}, b, F) = \Sigma_{{\rm geom+shot},F}^2(N_p) + \Sigma_{{\rm clust},F}^2(R_{\rm eff};\,b, \delta_{m,F}).$$

#### (a) Finite-$N_p$ Shot Noise and Sub-Poisson 3D Voronoi Watershed Baseline

For $N_p$ independent isotropic points with radial density $p(r)$ and radial kurtosis $\kappa_r \equiv \langle r^4\rangle/\langle r^2\rangle^2$, the single-point traceless tensor $Y_{ij}(\mathbf{x}) = x_i x_j - \frac{r^2}{3}\delta_{ij}$ satisfies $\mathrm{tr}(Y^2) = \frac{2}{3}r^4$. Sample centering removes $1$ degree of freedom, giving the exact leading-order independent-point shot-noise variance:

$$\sigma_{\rm shot}^2(N_p) = \frac{3}{8}\cdot\frac{9}{\langle r^2\rangle^2}\cdot\frac{\frac{2}{3}\langle r^4\rangle}{N_p - 1} = \frac{9\,\kappa_r}{4\,(N_p - 1)}.$$

- **Spherical void finders ($\mathrm{Sph}(\delta_{\rm th})$):** Because the boundary $r \le R_{\rm eff}$ is strictly spherical ($\sigma_{\rm ws,Sph} = 0$), $\Sigma_{{\rm geom+shot,Sph}}^2(N_p) = \frac{9\kappa_{r,\rm Sph}}{4(N_p-1)}$ with uniform-ball kurtosis $\kappa_{r,\rm Sph} = \frac{25}{21} = 1.1905$ and $N_p(R_{\rm eff}) = \frac{4\pi}{3}\bar{n}(1+\delta_{\rm th})R_{\rm eff}^3$. Live 3D Poisson spherical-void runs directly verify $\sigma_{\rm ws,Sph} = 0$ ($\Sigma_{\rm meas} = 0.4726$ vs. pure shot $0.4531$).
- **3D Voronoi watershed finders (ZOBOV/VIDE):** A homogeneous 3D Poisson point process of intensity $\bar{n}$ has only one length scale $r_{\rm tr} = \bar{n}^{-1/3}$, so the entire function $\Sigma_{\rm Pois,ZOBOV}^2(N_p)$ is strictly independent of $\bar{n}$. Crucially, our 24-box live 3D Poisson-Voronoi ensemble ($5{,}415$ voids across $N_p \in [5, 400]$) demonstrates that Voronoi catchment basins do **not** obey a constant floor plus independent-point $9\kappa_r/[4(N_p-1)]$: because Voronoi cells partition space with mutual exclusion (anti-correlation of cell centers inside a basin), the finite-$N_p$ regression has a **sub-Poisson slope** ($2.56/(N_p-1)$ overall vs. independent-point $9\kappa_r/4 = 2.97/(N_p-1)$) and asymptotes to a larger irreducible polyhedral shape floor $\sigma_{{\rm ws},\infty} = 0.4718$ ($\langle\epsilon_M\rangle_{N_p\to\infty} \approx 0.125$, matching CMASS large-radius voids $\approx 0.123$). Using the exact scale-invariant $\Sigma_{\rm Pois,ZOBOV}^2(N_p)$ eliminates the double-subtraction bias of approximating $\sigma_{\rm ws}^2 \approx \langle\Sigma_{\rm Pois}^2\rangle - \langle\sigma_{\rm shot}^2\rangle = 0.399^2$ (which artificially underpredicted large-$N_p$ cosmological voids below the Poisson level).

#### (b) Fourier $\ell=2$ Quadrupole Kernel and Exact Separate-Universe Void-Interior Growth Suppression

For a void with normalized radial profile $p_F(u = r/R_{\rm eff})$, a smooth local tracer density contrast $\delta_{\rm tr,loc}(\mathbf{x}) \equiv [n(\mathbf{x}) - n_0(r)]/n_0(r)$ perturbs the normalized traceless quadrupole by

$$\Delta_{ij}^{\rm Eul} = \frac{3}{\langle r^2\rangle_F}\int \mathrm{d}^3x\,p_F(r)\!\left(x_i x_j - \frac{r^2}{3}\delta_{ij}\right)\delta_{\rm tr,loc}(\mathbf{x}) = +3\int \frac{\mathrm{d}^3k}{(2\pi)^3}\,\tilde{T}_{ij}^{\rm tr,loc}(\mathbf{k})\,W_{2,F}(kR_{\rm eff}),$$

where $W_{2,F}(x) \equiv \langle u^2 j_2(x u)\rangle_F / \langle u^2\rangle_F$ ($W_{2,\rm ball}(x) = 5j_3(x)/x$ for a uniform ball; $W_{2,\rm ZOBOV}(x)$ computed directly from live 3D Poisson-Voronoi basins), and Gauss's theorem on $\delta_m = -\nabla\cdot\mathbf{\Psi}$ gives the exact integration-by-parts identity $K_{\rm Lag}(x) = K_{\rm geom}(x) + K_{\rm Eul}(x)$ with $K_{\rm Lag} = 30 j_2(x)/x^2$, $K_{\rm Eul} = 15 j_3(x)/x$, and $K_{\rm geom} = 15[2j_2(x)/x^2 - j_3(x)/x]$.

Evaluating $\Sigma_{{\rm clust},F}^2 = \frac{3}{8}\langle\mathrm{tr}[(\Delta^{\rm Eul})^2]\rangle$ requires the **void-environment** local tracer power spectrum $P_{\rm tr,loc}(k \mid \delta_{m,F})$, **not** the cosmic nonlinear Halofit power spectrum (whose high-$k$ enhancement originates in collapsed galaxy clusters $\delta \gg 1$ absent from void interiors). Inside a void of mean nonlinear matter contrast $\delta_{m,F} \approx \bar{\delta}_{{\rm tr},F}/b$:
1. Fluctuations evolve linearly/quasi-linearly (voids act as local open universes with $\Omega_{m,\rm loc} < \Omega_m$, preventing halo collapse).
2. By the **exact spherical separate-universe theorem**, a spherical region reaching final nonlinear contrast $\delta_m$ has local scale factor $a_{\rm loc}(t)$ governed by $\ddot{a}_{\rm loc} = -\frac{1}{2}\Omega_m H_0^2 a_{\rm loc}^{-2} + (1-\Omega_m)H_0^2 a_{\rm loc}$ with final comoving dilation $r_1(\delta_m) \equiv a_{\rm loc}(1) = (1+\delta_m)^{-1/3}$, and local linear perturbations $D_{\rm SU}(t)$ obey
   $$\ddot{D}_{\rm SU} + 2 H_{\rm loc}(t)\dot{D}_{\rm SU} - \frac{3}{2}\frac{\Omega_m H_0^2}{a_{\rm loc}(t)^3}\,D_{\rm SU} = 0, \qquad H_{\rm loc} \equiv \frac{\dot{a}_{\rm loc}}{a_{\rm loc}}.$$
   Solving this parameter-free ODE yields $D_{\rm SU}(\delta_m)/D_{\rm bg} = 1.000$ ($\delta_m=0$), $0.870$ ($\delta_m=-0.2$), $0.648$ ($\delta_m=-0.5$), $0.469$ ($\delta_m=-0.7$), and $0.363$ ($\delta_m=-0.8$). Mapping local comoving wavenumbers $k_L = r_1 k$ gives $P_{\rm loc}(k \mid \delta_m) = (D_{\rm SU}/D_{\rm bg})^2 r_1^3 P_{\rm lin}(r_1 k)$, so changing integration variable to $k_L$ yields the exact separate-universe clustering variance:

$$\Sigma_{{\rm clust},F}^2(R_{\rm eff};\,b, \delta_{m,F}) = \frac{9}{4}\left(\frac{D_{\rm SU}(\delta_{m,F})}{D_{\rm bg}}\right)^2 \int_0^\infty \frac{k^2\,\mathrm{d}k}{2\pi^2}\,b^2 P_{\rm lin}(k)\,W_{2,F}^2\!\left(k\,R_{\rm eff}\,(1+\delta_{m,F})^{1/3}\right).$$

This single parameter-free equation unifies both void finders simultaneously:
- For **ZOBOV/VIDE**, compensating ridges give $\bar{\delta}_{\rm basin} \approx 0$ ($\delta_m = 0 \implies D_{\rm SU}/D_{\rm bg} = 1$, $r_1 = 1$), recovering $\frac{9}{4}\int \frac{k^2\mathrm{d}k}{2\pi^2} b^2 P_{\rm lin}(k) W_{2,\rm ZOBOV}^2(kR_{\rm eff})$.
- For **Spherical voids** ($\delta_{\rm th} = -0.5$ or $-0.8$), $D_{\rm SU}(\delta_{\rm th}/b)/D_{\rm bg} < 1$ suppresses clustering by $\sim 0.75$ ($\delta_{\rm th}=-0.5$) and $\sim 0.50$ ($\delta_{\rm th}=-0.8$) relative to $P_{\rm lin}(R_{\rm eff})$, while eliminating the $\sim 60\%$ overprediction caused by inserting cosmic Halofit $P_{\rm NL}(k)$ inside empty spheres.
- Higher linear bias $b$ enters **positively** through $b^2 P_{\rm lin}(k)$ (and also makes $\delta_m = \delta_{\rm th}/b$ shallower in spherical voids, further raising $D_{\rm SU}$), **increasing** void ellipticity and **lowering** $\alpha$ at fixed $\bar{n}$—the exact opposite sign of Shoji & Lee (2012).

---

### 4. Standalone $R_{\rm eff}(\bar{n}, b)$ Prescription and Explicit Scaling of $\alpha(\bar{n}, b, F, T)$

When the void radius distribution $P(R_{\rm eff})$ is unknown and only $(\bar{n}, b, P_{\rm lin}(k))$ are specified, expanding the scale-invariant 3D Poisson-Voronoi radius quantiles $u_R = R_{\rm Pois}/\bar{n}^{-1/3}$ ($\mathrm{med}\,u_R = 2.022$) by the $1\sigma$ spherical void expansion factor gives

$$R_{\rm eff}(\bar{n}, b) = u_R\,\bar{n}^{-1/3}\left(1 + \frac{b\,\sigma_{\rm TH}(2.022\,\bar{n}^{-1/3})}{1.5}\right)^{1/2}.$$

Since DIVA-All obeys $\mu_{\rm DIVA}(R_0) \simeq c_{\rm DIVA}\,\sigma_G(R_0)$ with $\sigma_G(R_0) \propto R_0^{-\gamma}$ ($\gamma \approx 0.72$) on void scales, variance matching $\mu_{\rm DIVA}(\alpha R_{\rm eff}) = \mu_T(\Sigma_{\rm tot}) \simeq g_T\Sigma_{\rm tot}$ yields the explicit scaling law:

$$\alpha(\bar{n}, b, F, T) \simeq \frac{\sigma_G^{-1}\!\left(\frac{g_T}{c_{\rm DIVA}}\Sigma_{\rm tot}\right)}{R_{\rm char}(\bar{n}, b)} \propto \bar{n}^{+1/3}\left(1 + \frac{b\,\sigma_{\rm TH}(R_{\rm Pois})}{1.5}\right)^{-1/2} \left(\frac{c_{\rm DIVA}}{g_T\,\Sigma_{\rm tot}(\bar{n}, b, F)}\right)^{1/\gamma}.$$

Every dependence is transparent: (i) **density $\bar{n}$**: the ZOBOV floor pins $\Sigma_{\rm tot} \in [0.54, 0.63]$, fixing $R_0^{\rm app} \approx 9\text{--}11\,h^{-1}\mathrm{Mpc}$ for $M$-tensor voids while $R_{\rm char} \propto \bar{n}^{-1/3}$, forcing $\alpha \propto \bar{n}^{+1/3}$; (ii) **bias $b$**: raising $b$ increases both $R_{\rm char}$ and $\Sigma_{\rm clust}$, monotonically lowering $\alpha$; (iii) **finder $F$**: removing the watershed floor ($\sigma_{\rm ws,Sph}=0$) lowers $\Sigma_{\rm tot}$ at moderate/high $N_p$, sharply raising $\alpha$ relative to ZOBOV; (iv) **tensor $T$**: switching $M \to K$ doubles $g_T$ and cuts $\alpha$ by $\sim 2^{1/\gamma} \approx 3$.

---

## Verification

All analytical theorems, live 3D Poisson-Voronoi runs, live pure-NumPy/SciPy 3D 2LPT checks, 22-box 3D FastPM $N$-body 4-sweep OFAT benchmarks (`run_fastpm_ofat_suite.py` $\to$ `ofat_fastpm_results.npz`), 8-box real 3D FOF halo stress tests (`run_fof_halos.py` $\to$ `ofat_fof_halos.npz`), published literature comparisons (Sutter et al. 2014 & Park & Lee 2007) with explicit Plain-Average and Leave-One-Out-Average baselines, and the 6-step mechanism ablation are independently reproduced by `verify.py` (Python 3 stdlib + `numpy` + `scipy` ONLY, zero network calls, wall time `76.9s` under 4-thread BLAS, exit code `0`, printing `ALL VERIFICATION ASSERTIONS PASSED`).

### 1. Mathematical Theorems and Live 3D Poisson-Voronoi Calibration (`verify.py` Blocks 1–2)
- **Theorem 1A ($M$ vs. $K$):** $\lim_{\Delta\to 0}(\epsilon_M/\epsilon_K) = 0.500001$; oblate pancake ceiling $= 0.159104$ (exact $1-2^{-1/4}$).
- **Theorem 1B ($SO(3)$ spin-2 & $SPD(3)$ exponential map):** $\langle d_3-d_1\rangle/\Sigma = 2.14021$ (exact $2.14095$), $\mathrm{CV} = 0.32458$ (exact $0.32462$); $\max|\epsilon_{K,\rm mat} - (1-e^{-s(d_3-d_1)/4})| < 10^{-14}$.
- **Theorem 1C (Shot noise):** Max relative error across $N_p \in \{20, 50, 100\}$ is $2.00\%$ (uniform ball, $\kappa_r = 25/21$) and $3.22\%$ (thin shell, $\kappa_r = 1$).
- **Theorem 1D (IBP kernel identity):** $\max|K_{\rm geom} + K_{\rm Eul} - K_{\rm Lag}| = 6.66\times 10^{-16}$.
- **Theorem 1E (Separate-universe ODE):** $(D_{\rm SU}/D_{\rm bg},\, r_1) = (1.000, 1.000)$ at $\delta_m=0$, $(0.870, 1.077)$ at $-0.2$, $(0.648, 1.260)$ at $-0.5$, $(0.469, 1.494)$ at $-0.7$, $(0.363, 1.710)$ at $-0.8$.
- **Live 3D Poisson-Voronoi (`Block 2`):** At $\bar{n}=10^{-2}$ vs. $3\times 10^{-4}$ ($33\times$ span), $\mathrm{med}(R/r_{\rm tr}) = 2.040$ vs. $2.041$ and $\langle\epsilon_M\rangle = 0.1410$ vs. $0.1427$. Across 24 Poisson boxes ($5{,}415$ voids), $\langle\epsilon_M\rangle = 0.1420$ (Sutter Random $0.1414$), $\kappa_r = 1.319$, sub-Poisson regression $\Sigma_{\rm Pois}^2(N_p) = 0.1902 + 2.56/(N_p-1)$ ($2.56 < 9\kappa_r/4 = 2.97$), asymptotic floor $\sigma_{{\rm ws},\infty} = 0.4718$, and Poisson $\mathrm{Sph}(-0.5)$ confirms $\sigma_{\rm ws,Sph} = 0$ ($\Sigma_{\rm meas} = 0.4726$ vs. pure shot $0.4531$).

### 2. Live Pure-NumPy/SciPy 3D WMAP7 2LPT Mini-OFAT Check (`verify.py` Block 3)
Running 3D 2LPT boxes directly inside `verify.py` confirms all physical signatures live, including fitted $\alpha_{\rm fit}$:
- `DM Dense` ($n=4\times 10^{-3}, b=1$): ZOBOV $\alpha_M = 0.671$ (pred $0.593$), $\alpha_K = 0.221$ (pred $0.182$), $\langle\epsilon_M\rangle = 0.1468 > \langle\epsilon_{M,V}\rangle = 0.1354$, tidal peak $R_t^*/R_{\rm eff} = 0.54$ ($c_E = +0.40$); Spherical(-0.5) $\alpha_M = 0.814$ (pred $0.916$).
- `DM Sparse` ($n=3\times 10^{-4}, b=1$): ZOBOV $\alpha_M = 0.304$ (pred $0.305$), $\alpha_K = 0.101$ (pred $0.103$), $R_t^*/R_{\rm eff} = 0.53$ ($c_E = +0.31$); Spherical(-0.5) $\alpha_M = 0.383$ (pred $0.434$).
- `Bias2 Sparse` ($n=3\times 10^{-4}, b\approx 2$): ZOBOV $\alpha_M = 0.221$ (pred $0.232$), $\alpha_K = 0.072$ (pred $0.074$), $\langle\epsilon_M\rangle = 0.1602 > 0.1444$ (bias increases ellipticity and reduces $\alpha$), $R_t^*/R_{\rm eff} = 0.43$; Spherical(-0.5) $\alpha_M = 0.284$ (pred $0.307$).

### 3. Direct 4-Sweep Controlled 3D FastPM $N$-Body OFAT Test of $\alpha(\bar{n}, b, F, T)$ (`verify.py` Block 4)

Using 22 independent WMAP7 3D FastPM $N$-body realizations (12 dense boxes $L=130\,h^{-1}\mathrm{Mpc}, 128^3$; 10 large boxes $L=320\,h^{-1}\mathrm{Mpc}, 160^3$; 12 exact-linear-growth steps from $z=19 \to 0$, matching linear $P_{\rm lin}$ to $<2\%$ and Halofit at $k=0.21\,h\mathrm{Mpc}^{-1}$), we fit empirical $\alpha_{\rm fit}$ (with 200-resample bootstrap $1\sigma$ uncertainties) and evaluate our strictly **a priori zero-free-parameter** predictions across all four isolated OFAT sweeps (common 16-bin PDFs on $[0, 0.80]$):

#### Sweep A — Density $\bar{n}$ ONLY ($200\times$ random subsampling of DM, $b=1$, `ZOBOV`, both $M$ and $K$ tensors)

| Regime | $N_v$ | $\bar{n}$ | $\mathrm{med}\,R$ | $\langle\epsilon\rangle_{\rm obs}$ | $\langle\epsilon\rangle_{\rm prd}$ | $\alpha_{\rm fit} \pm \sigma_{\rm boot}$ | $\alpha_{\rm prd}$ | $\Delta\alpha$ | KS | TV |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $n=2\times 10^{-2}$ (ZOB, $M$) | 1772 | $2.0\times 10^{-2}$ | 9.44 | 0.1652 | 0.1696 | $0.889 \pm 0.012$ | 0.854 | $-0.035$ | 0.051 | 0.052 |
| $n=8\times 10^{-3}$ (ZOB, $M$) | 983 | $8.0\times 10^{-3}$ | 12.61 | 0.1582 | 0.1601 | $0.710 \pm 0.012$ | 0.697 | $-0.013$ | 0.013 | 0.023 |
| $n=3\times 10^{-3}$ (ZOB, $M$) | 436 | $3.0\times 10^{-3}$ | 17.62 | 0.1500 | 0.1521 | $0.559 \pm 0.013$ | 0.548 | $-0.011$ | 0.027 | 0.033 |
| $n=1\times 10^{-3}$ (ZOB, $M$) | 2364 | $1.0\times 10^{-3}$ | 23.82 | 0.1466 | 0.1474 | $0.427 \pm 0.005$ | 0.424 | $-0.003$ | 0.016 | 0.018 |
| $n=3\times 10^{-4}$ (ZOB, $M$) | 856 | $3.0\times 10^{-4}$ | 33.51 | 0.1437 | 0.1444 | $0.311 \pm 0.005$ | 0.309 | $-0.002$ | 0.009 | 0.022 |
| $n=1\times 10^{-4}$ (ZOB, $M$) | 321 | $1.0\times 10^{-4}$ | 44.97 | 0.1440 | 0.1450 | $0.228 \pm 0.006$ | 0.226 | $-0.002$ | 0.009 | 0.028 |
| $n=2\times 10^{-2}$ (ZOB, $K$) | 1772 | $2.0\times 10^{-2}$ | 9.44 | 0.2973 | 0.3081 | $0.274 \pm 0.005$ | 0.249 | $-0.026$ | 0.068 | 0.071 |
| $n=8\times 10^{-3}$ (ZOB, $K$) | 983 | $8.0\times 10^{-3}$ | 12.61 | 0.2867 | 0.2925 | $0.226 \pm 0.005$ | 0.215 | $-0.011$ | 0.025 | 0.034 |
| $n=3\times 10^{-3}$ (ZOB, $K$) | 436 | $3.0\times 10^{-3}$ | 17.62 | 0.2749 | 0.2792 | $0.184 \pm 0.006$ | 0.177 | $-0.007$ | 0.023 | 0.043 |
| $n=1\times 10^{-3}$ (ZOB, $K$) | 2364 | $1.0\times 10^{-3}$ | 23.82 | 0.2680 | 0.2712 | $0.145 \pm 0.002$ | 0.141 | $-0.004$ | 0.021 | 0.025 |
| $n=3\times 10^{-4}$ (ZOB, $K$) | 856 | $3.0\times 10^{-4}$ | 33.51 | 0.2652 | 0.2661 | $0.105 \pm 0.002$ | 0.104 | $-0.001$ | 0.022 | 0.034 |
| $n=1\times 10^{-4}$ (ZOB, $K$) | 321 | $1.0\times 10^{-4}$ | 44.97 | 0.2656 | 0.2671 | $0.077 \pm 0.003$ | 0.076 | $-0.001$ | 0.033 | 0.067 |

#### Sweep B — Bias $b$ ONLY (strictly fixed $\bar{n}=10^{-3}$ for controlled Lagrangian bias; strictly fixed $\bar{n}=1.5\times 10^{-4}$ for real 3D FOF halos)

| Regime | $N_v$ | $\bar{n}$ | $b_{\rm lin}$ | $\mathrm{med}\,R$ | $\langle\epsilon_M\rangle_{\rm obs}$ | $\langle\epsilon_M\rangle_{\rm prd}$ | $\alpha_{\rm fit} \pm \sigma_{\rm boot}$ | $\alpha_{\rm prd}$ | $\Delta\alpha$ | KS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $b=1.00$ (ZOB, $M$) | 2364 | $1.0\times 10^{-3}$ | 1.00 | 23.82 | 0.1466 | 0.1474 | $0.427 \pm 0.005$ | 0.424 | $-0.003$ | 0.016 |
| $b=1.28$ (ZOB, $M$) | 1870 | $1.0\times 10^{-3}$ | 1.28 | 25.33 | 0.1514 | 0.1528 | $0.384 \pm 0.005$ | 0.379 | $-0.005$ | 0.016 |
| $b=1.57$ (ZOB, $M$) | 1356 | $1.0\times 10^{-3}$ | 1.57 | 26.23 | 0.1540 | 0.1585 | $0.355 \pm 0.005$ | 0.340 | $-0.015$ | 0.041 |
| $b=1.86$ (ZOB, $M$) | 843 | $1.0\times 10^{-3}$ | 1.86 | 25.13 | 0.1639 | 0.1720 | $0.337 \pm 0.006$ | 0.313 | $-0.025$ | 0.064 |
| $b=1.00$ (Sph-0.5, $M$) | 967 | $1.0\times 10^{-3}$ | 1.00 | 21.67 | 0.1194 | 0.1143 | $0.585 \pm 0.008$ | 0.618 | $+0.032$ | 0.059 |
| $b=1.28$ (Sph-0.5, $M$) | 1028 | $1.0\times 10^{-3}$ | 1.28 | 23.33 | 0.1223 | 0.1190 | $0.528 \pm 0.007$ | 0.546 | $+0.019$ | 0.025 |
| $b=1.57$ (Sph-0.5, $M$) | 915 | $1.0\times 10^{-3}$ | 1.57 | 25.00 | 0.1286 | 0.1280 | $0.464 \pm 0.008$ | 0.467 | $+0.003$ | 0.016 |
| $b=1.86$ (Sph-0.5, $M$) | 802 | $1.0\times 10^{-3}$ | 1.86 | 26.67 | 0.1332 | 0.1382 | $0.417 \pm 0.008$ | 0.397 | $-0.020$ | 0.058 |
| FOF-DM (ZOB, $M$) | 337 | $1.5\times 10^{-4}$ | 1.02 | 40.22 | 0.1516 | 0.1457 | $0.240 \pm 0.006$ | 0.254 | $+0.014$ | — |
| FOF-LoM (ZOB, $M$) | 150 | $1.5\times 10^{-4}$ | 2.21 | 46.91 | 0.1547 | 0.1530 | $0.193 \pm 0.009$ | 0.196 | $+0.003$ | — |
| FOF-HiM (ZOB, $M$) | 162 | $1.5\times 10^{-4}$ | 2.23 | 48.32 | 0.1490 | 0.1531 | $0.202 \pm 0.007$ | 0.194 | $-0.008$ | — |
| *FOF-HiM (Sph-0.5, stress test)* | 109 | $1.5\times 10^{-4}$ | 2.23 | 40.78 | 0.1725 | 0.1400 | $0.181 \pm 0.008$ | 0.245 | $+0.064$ | — |

*(Note: On real 3D FOF halos at $b = 2.21\text{--}2.23$, ZOBOV achieves **3.7% MRE** on $\alpha$, whereas spherical voids show the wall-shell evacuation breakdown discussed in `## Claim`.)*

#### Sweep C — Void Finder $F$ ONLY (`ZOBOV` vs. `Sph-0.5` vs. `Sph-0.8` on the exact same tracers)

| Regime | $N_v$ | $\bar{n}$ | $b_{\rm lin}$ | $\mathrm{med}\,R$ | $\langle\epsilon_M\rangle_{\rm obs}$ | $\langle\epsilon_M\rangle_{\rm prd}$ | $\alpha_{\rm fit} \pm \sigma_{\rm boot}$ | $\alpha_{\rm prd}$ | $\Delta\alpha$ | KS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $n=2\times 10^{-2}$ ZOBOV ($M$) | 1772 | $2.0\times 10^{-2}$ | 1.01 | 9.44 | 0.1652 | 0.1696 | $0.889 \pm 0.012$ | 0.854 | $-0.035$ | 0.051 |
| $n=2\times 10^{-2}$ Sph-0.5 ($M$) | 1236 | $2.0\times 10^{-2}$ | 1.01 | 9.82 | 0.1152 | 0.1164 | $1.354 \pm 0.017$ | 1.336 | $-0.019$ | 0.034 |
| $n=2\times 10^{-2}$ Sph-0.8 ($M$) | 236 | $2.0\times 10^{-2}$ | 1.01 | 10.44 | 0.1218 | 0.1190 | $1.198 \pm 0.032$ | 1.234 | $+0.036$ | 0.034 |
| $n=8\times 10^{-3}$ ZOBOV ($M$) | 983 | $8.0\times 10^{-3}$ | 1.00 | 12.61 | 0.1582 | 0.1601 | $0.710 \pm 0.012$ | 0.697 | $-0.013$ | 0.013 |
| $n=8\times 10^{-3}$ Sph-0.5 ($M$) | 573 | $8.0\times 10^{-3}$ | 1.00 | 12.08 | 0.1155 | 0.1133 | $1.055 \pm 0.020$ | 1.081 | $+0.026$ | 0.033 |
| $n=8\times 10^{-3}$ Sph-0.8 ($M$) | 50 | $8.0\times 10^{-3}$ | 1.00 | 13.33 | 0.1205 | 0.1207 | $0.929 \pm 0.049$ | 0.927 | $-0.002$ | 0.070 |
| $b=1.57$ ZOBOV ($M$) | 1356 | $1.0\times 10^{-3}$ | 1.57 | 26.23 | 0.1540 | 0.1585 | $0.355 \pm 0.005$ | 0.340 | $-0.015$ | 0.041 |
| $b=1.57$ Sph-0.5 ($M$) | 915 | $1.0\times 10^{-3}$ | 1.57 | 25.00 | 0.1286 | 0.1280 | $0.464 \pm 0.008$ | 0.467 | $+0.003$ | 0.016 |
| $b=1.57$ Sph-0.8 ($M$) | 60 | $1.0\times 10^{-3}$ | 1.57 | 27.08 | 0.1407 | 0.1404 | $0.386 \pm 0.023$ | 0.387 | $+0.001$ | 0.070 |

#### Sweep D — Shape Tensor $T$ ONLY ($M$ vs. $K$ vs. $1-c/a$ on the exact same voids)

| Regime | $N_v$ | $\langle\epsilon\rangle_{\rm obs}$ | $\langle\epsilon\rangle_{\rm prd}$ | $\Delta\langle\epsilon\rangle$ | $\alpha_{\rm fit} \pm \sigma_{\rm boot}$ | $\alpha_{\rm prd}$ | $\Delta\alpha$ | KS | TV |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $n=8\times 10^{-3}$ ZOBOV $M$ | 983 | 0.1582 | 0.1601 | $+0.0020$ | $0.710 \pm 0.012$ | 0.697 | $-0.013$ | 0.013 | 0.023 |
| $n=8\times 10^{-3}$ ZOBOV $K$ | 983 | 0.2867 | 0.2925 | $+0.0058$ | $0.226 \pm 0.005$ | 0.215 | $-0.011$ | 0.025 | 0.034 |
| $n=8\times 10^{-3}$ ZOBOV $1-c/a$ | 983 | 0.4833 | 0.4919 | $+0.0085$ | $0.224 \pm 0.005$ | 0.212 | $-0.012$ | 0.033 | 0.045 |
| $n=8\times 10^{-3}$ Sph-0.5 $M$ | 573 | 0.1155 | 0.1133 | $-0.0023$ | $1.055 \pm 0.020$ | 1.081 | $+0.026$ | 0.033 | 0.045 |
| $n=8\times 10^{-3}$ Sph-0.5 $K$ | 573 | 0.2229 | 0.2119 | $-0.0110$ | $0.388 \pm 0.012$ | 0.426 | $+0.039$ | 0.075 | 0.098 |
| $n=8\times 10^{-3}$ Sph-0.5 $1-c/a$ | 573 | 0.3866 | 0.3727 | $-0.0139$ | $0.396 \pm 0.012$ | 0.429 | $+0.033$ | 0.070 | 0.101 |
| $n=3\times 10^{-4}$ ZOBOV $M$ | 856 | 0.1437 | 0.1444 | $+0.0007$ | $0.311 \pm 0.005$ | 0.309 | $-0.002$ | 0.009 | 0.022 |
| $n=3\times 10^{-4}$ ZOBOV $K$ | 856 | 0.2652 | 0.2661 | $+0.0009$ | $0.105 \pm 0.002$ | 0.104 | $-0.001$ | 0.022 | 0.034 |
| $n=3\times 10^{-4}$ ZOBOV $1-c/a$ | 856 | 0.4533 | 0.4548 | $+0.0015$ | $0.105 \pm 0.003$ | 0.104 | $-0.001$ | 0.015 | 0.041 |

*(For $1-c/a$, $\alpha$ is fitted against uncompressed Zel'dovich $1-(1+\lambda_1)/(1+\lambda_3)$.)*

#### Baseline Comparison Summary Across All OFAT Sweeps (Zero-Parameter Model vs. Plain Average & Leave-One-Out Average)

| Benchmark Set ($N_{\rm reg}$) | Model $|\Delta\langle\epsilon\rangle|$ | Plain / LOO $|\Delta\langle\epsilon\rangle|$ | Model KS | Plain / LOO KS | Model TV | Plain / LOO TV | Model $|\Delta\alpha|$ (MRE) | Plain / LOO $|\Delta\alpha|$ | Gain vs. LOO ($|\Delta\epsilon|$/KS/$|\Delta\alpha|$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sweep A1: Density $M$ (6) | **0.0018** | 0.0069 / 0.0083 | **0.0208** | 0.0456 / 0.0548 | **0.0292** | 0.0461 / 0.0554 | **0.0112 (1.7%)** | 0.1986 / 0.2383 | **4.6$\times$ / 2.6$\times$ / 21.3$\times$** |
| Sweep A2: Density $K$ (6) | **0.0044** | 0.0105 / 0.0126 | **0.0319** | 0.0559 / 0.0671 | **0.0457** | 0.0615 / 0.0738 | **0.0083 (3.8%)** | 0.0596 / 0.0715 | **2.9$\times$ / 2.1$\times$ / 8.6$\times$** |
| Sweep B1: Bias ZOB (4) | **0.0037** | 0.0050 / 0.0066 | **0.0343** | 0.0329 / 0.0439 | **0.0374** | 0.0363 / 0.0484 | **0.0120 (3.4%)** | 0.0299 / 0.0398 | **1.8$\times$ / 1.3$\times$ / 3.3$\times$** |
| Sweep B2: Bias Sph-0.5 (4) | **0.0035** | 0.0050 / 0.0067 | **0.0395** | 0.0312 / 0.0416 | **0.0505** | 0.0320 / 0.0427 | **0.0185 (3.6%)** | 0.0579 / 0.0772 | **1.9$\times$ / 1.1$\times$ / 4.2$\times$** |
| Sweep C: Finder (9) | **0.0020** | 0.0169 / 0.0190 | **0.0402** | 0.1399 / 0.1574 | **0.0569** | 0.1471 / 0.1655 | **0.0166 (2.0%)** | 0.2992 / 0.3366 | **9.4$\times$ / 3.9$\times$ / 20.3$\times$** |
| Sweep D: Tensor (9) | **0.0052** | 0.1093 / 0.1230 | **0.0329** | 0.3828 / 0.4307 | **0.0493** | 0.4209 / 0.4736 | **0.0153 (3.9%)** | 0.2195 / 0.2469 | **23.8$\times$ / 13.1$\times$ / 16.1$\times$** |
| **All 28 Unique Regimes** | **0.0038** | 0.0835 / 0.0866 | **0.0368** | 0.3402 / 0.3528 | **0.0512** | 0.3537 / 0.3668 | **0.0144 (3.3%)** | 0.2536 / 0.2630 | **22.6$\times$ / 9.6$\times$ / 18.2$\times$** |
| **All 25 $M$+$K$ Regimes** | **0.0033** | 0.0525 / 0.0546 | **0.0365** | 0.2730 / 0.2844 | **0.0499** | 0.2870 / 0.2990 | **0.0143 (3.1%)** | 0.2639 / 0.2749 | **16.4$\times$ / 7.8$\times$ / 19.2$\times$** |

Using pure analytical $N_p(R) = \frac{4\pi}{3}\bar{n}(1+\delta_{\rm th})R^3$ (no measured $N_p$ input) across 19 regimes spanning all four factors gives $\mathrm{mean}\,|\Delta\langle\epsilon\rangle| = 0.0053$ and $\mathrm{mean}\,|\Delta\alpha/\alpha| = \mathbf{5.1\%}$.

### 4. Published Literature Benchmarks with Explicit Plain-Average & LOO Baselines (`verify.py` Block 5)

#### (5A) Sutter et al. (2014) 7 VIDE $M$-tensor Samples (Exact Unified Zero-Parameter Formula — No Halofit, No PBS Parameter)

| Sample | $b$ | $\langle\epsilon_M\rangle_{\rm obs}$ | $\langle\epsilon_M\rangle_{\rm prd}$ | $\Delta\langle\epsilon_M\rangle$ | KS | TV | $\alpha_{\rm Sut}$ | $\alpha_G(\text{obs})$ | $\alpha_G(\text{prd})$ | $\Delta\alpha_G$ | Standalone $\alpha_M^{\rm ZOB}$ | Standalone $\alpha_K^{\rm ZOB}$ | Standalone $\alpha_M^{\rm Sph5}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DM Full | 1.00 | 0.1633 | 0.1558 | $-0.0075$ | 0.045 | 0.048 | 0.62 | 0.707 | 0.735 | $+0.027$ | 0.756 | 0.229 | 1.123 |
| DM Dense | 1.00 | 0.1567 | 0.1506 | $-0.0061$ | 0.044 | 0.045 | 0.49 | 0.568 | 0.594 | $+0.026$ | 0.611 | 0.192 | 0.887 |
| Halos Dense | 1.05 | 0.1478 | 0.1531 | $+0.0054$ | 0.056 | 0.062 | 0.51 | 0.599 | 0.555 | $-0.045$ | 0.565 | 0.178 | 0.809 |
| HOD Dense | 1.27 | 0.1541 | 0.1644 | $+0.0103$ | 0.082 | 0.084 | 0.52 | 0.598 | 0.543 | $-0.056$ | 0.529 | 0.157 | 0.720 |
| DM Sparse | 1.00 | 0.1478 | 0.1454 | $-0.0024$ | 0.039 | 0.049 | 0.26 | 0.307 | 0.312 | $+0.006$ | 0.309 | 0.103 | 0.423 |
| Halos Sparse | 1.54 | 0.1461 | 0.1523 | $+0.0062$ | 0.036 | 0.056 | 0.25 | 0.291 | 0.281 | $-0.009$ | 0.292 | 0.093 | 0.375 |
| HOD Sparse | 1.85 | 0.1494 | 0.1550 | $+0.0055$ | 0.032 | 0.061 | 0.23 | 0.254 | 0.250 | $-0.004$ | 0.258 | 0.080 | 0.316 |

- **Explicit Sutter+14 Baseline Comparison (`5A`):**
  - **Zero-param Model:** $\mathrm{mean}\,|\Delta\langle\epsilon_M\rangle| = 0.0062$, $\mathrm{KS} = 0.0479$, $\mathrm{TV} = 0.0579$, **$\mathrm{mean}\,|\Delta\alpha_G| = 0.0247$ (4.6% MRE)**.
  - **Plain Average Baseline:** $\mathrm{mean}\,|\Delta\langle\epsilon_M\rangle| = 0.0050$, $\mathrm{KS} = 0.0375$, $\mathrm{TV} = 0.0422$, $\mathrm{mean}\,|\Delta\alpha_G| = 0.1638$ (42.3% MRE).
  - **Leave-One-Out Average Baseline:** $\mathrm{mean}\,|\Delta\langle\epsilon_M\rangle| = 0.0059$, $\mathrm{KS} = 0.0437$, $\mathrm{TV} = 0.0492$, $\mathrm{mean}\,|\Delta\alpha_G| = 0.1911$ (49.3% MRE).
  - **Key transparency point:** On $P(\epsilon_M)$ across the 7 Sutter+14 VIDE samples alone, the total observed mean span is only $0.0172$ ($0.1461\text{--}0.1633$) precisely *because* the ZOBOV watershed floor + $M$-tensor compression pins all 7 samples into a narrow band; thus those 7 $P(\epsilon_M)$ histograms alone cannot separate a 3–4% zero-parameter model from their own average. By contrast, on $\alpha_G$ across those exact same 7 samples (span $0.453$), our zero-parameter model beats the LOO average by **7.7$\times$** (and beats LOO by **7.2$\times$–23.8$\times$** across all four metrics on the wide Block 4 OFAT benchmark). Standalone mode (no measured $P(R_{\rm eff})$) matches median void radii to **4.0%** and $\mathrm{mean}\,|\Delta\langle\epsilon_M\rangle| = 0.0072$.
- **Cross-Literature 12-Sample Published Benchmark (`5B`):** Combining all 7 Sutter+14 VIDE $M$-tensor samples ($0.1461\text{--}0.1633$), Sutter+14 Random ($0.1414$), and all 4 Park & Lee (2007) Table 1 Millennium Run Hoyle–Vogeley uncompressed $1-c/a$ bins ($\bar{\varepsilon}_{\rm PL} = 0.479, 0.447, 0.418, 0.384$ vs. observed $0.48, 0.43, 0.41, 0.36$) gives a published span of $0.339$: our zero-free-parameter predictions yield $\mathrm{mean}\,|\Delta\langle\epsilon\rangle| = \mathbf{0.0079}$, beating Plain Average ($0.1196$) and LOO Average ($0.1305$) by **16.6$\times$**.

### 5. 6-Step Mechanism Ablation (`verify.py` Block 6)

| Configuration | DM Full ($R=11.11$): $\Sigma$ | $\langle\epsilon\rangle$ | $R_0^{\rm app}$ | $\alpha$ | DM Sparse ($R=32.60$): $\Sigma$ | $\langle\epsilon\rangle$ | $R_0^{\rm app}$ | $\alpha$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1. Full model (Pois-ZOBOV($N_p$) + lin clust, $M$) | 0.596 | 0.1589 | 8.83 | **0.795** | 0.522 | 0.1380 | 10.77 | **0.330** |
| 2. Fix $M\to K$ tensor (Pois-ZOBOV + clust) | 0.596 | 0.2909 | 2.79 | **0.252** | 0.522 | 0.2555 | 3.80 | **0.117** |
| 3. Remove watershed floor (indep shot + cl, $M$) | 0.416 | 0.1091 | 14.48 | **1.303** | 0.316 | 0.0826 | 19.72 | **0.605** |
| 4. Pure clustering only ($M$-tensor) | 0.348 | 0.0909 | 17.80 | **1.602** | 0.173 | 0.0455 | 34.87 | **1.070** |
| 5. Pure clustering only (proper $K$-tensor) | 0.348 | 0.1728 | 7.78 | **0.701** | 0.173 | 0.0886 | 18.31 | **0.562** |
| 6. Pure Poisson ZOBOV (clust $= 0$, $M$-tensor) | 0.484 | 0.1274 | 11.96 | **1.077** | 0.493 | 0.1298 | 11.68 | **0.358** |

Removing $M$-tensor compression, the Voronoi watershed floor, and discrete shot noise (Row 5) collapses the $2.4\times$ density drop in $\alpha$ to a nearly scale-invariant physical Lagrangian clustering ratio $\alpha_{\rm phys} \in [0.56, 0.70]$ across a $33\times$ span in $\bar{n}$.

---

## Sources

All sources below were downloaded directly from arXiv and verified against their original LaTeX equations, tables, and figures:

- **Sutter, P. M., Lavaux, G., Hamaus, N., Wandelt, B. D., Weinberg, D. H., & Warren, M. S. (2014)**, *Sparse sampling, galaxy bias, and voids*, MNRAS 442, 462, <https://arxiv.org/abs/1309.5087> (Eqs. 1–10, Table 1, Section 4.2, `fig_numberfunc_1024.png`, `fig_ellipdist_1024.png`, `fig_ellipstderror_1024.png`, `fig_massvsvolume_1024.png`).
- **Sutter, P. M., Lavaux, G., Wandelt, B. D., Weinberg, D. H., & Warren, M. S. (2014b)**, *The dark matter of galaxy voids*, MNRAS 438, 3177, <https://arxiv.org/abs/1311.3301>.
- **Sutter, P. M., Lavaux, G., Wandelt, B. D., Weinberg, D. H., & Warren, M. S. (2014c)**, *Voids in the SDSS DR9: observations, simulations, and the impact of the survey mask*, MNRAS 442, 3127, <https://arxiv.org/abs/1310.7155>.
- **Sutter, P. M., Lavaux, G., Hamaus, N., Pisani, A., Wandelt, B. D., Warren, M., Villaescusa-Navarro, F., Zivick, P., Mao, Q., Thompson, B. B., Hawken, A., & Weinberg, D. H. (2015)**, *VIDE: The Void IDentification and Examination toolkit*, Astronomy & Computing 9, 1, <https://arxiv.org/abs/1406.1191> (Section 3, Eqs. 4–6).
- **Lavaux, G., & Wandelt, B. D. (2010)**, *Precision cosmology with voids: definition, methods, dynamics*, MNRAS 403, 1392, <https://arxiv.org/abs/0906.4101> (Eqs. 13–15, Section 5.3.2, Appendices A–C Eqs. C1–C13).
- **Park, D., & Lee, J. (2007)**, *Void Ellipticity Distribution as a Probe of Cosmology*, Phys. Rev. Lett. 98, 081301, <https://arxiv.org/abs/astro-ph/0610520> (Eqs. 1–11, Table 1).
- **Biswas, R., Alizadeh, E., & Wandelt, B. D. (2010)**, *Voids as a Precision Probe of Dark Energy*, Phys. Rev. D 82, 023002, <https://arxiv.org/abs/1002.0014> (Section IV, $R_{\rm smooth} = R_{\rm void}/4$).
- **Shoji, M., & Lee, J. (2012)**, *Voids in Redshift Space*, ApJ 757, 134, <https://arxiv.org/abs/1203.0869> (bias scaling $R_L^m = R_E^v(1+\delta_v/b_L)^{1/3}$ and finite-$N_{vg}$ MC fits).
- **Bos, E. G. P., van de Weygaert, R., Dolag, K., & Pettorino, V. (2012)**, *The darkness that shaped the void: dark energy and cosmic voids*, MNRAS 426, 440, <https://arxiv.org/abs/1205.4238> (Eqs. 11–15, halo vs. DM ellipticity evolution).
- **Schuster, N., Hamaus, N., Dolag, K., & Weller, J. (2023)**, *Why Cosmic Voids Matter: Nonlinear Structure & Linear Dynamics*, JCAP 05 (2023) 031, <https://arxiv.org/abs/2210.02457>; and **Schuster et al. (2025)**, *Why Cosmic Voids Matter: Pristine Evolution*, <https://arxiv.org/abs/2509.07092>.
- **Contarini, S., et al. (2026)**, *The era of precision cosmology with voids*, A&A Review, <https://arxiv.org/abs/2601.14362> (Sections 2.2.4 and 3.3).
- **Recent papers checked under already-settled:** <https://arxiv.org/abs/2506.19506> (PINOCCHIO vs. OpenGADGET3 VIDE), <https://arxiv.org/abs/2509.25329> (AVISM), <https://arxiv.org/abs/2601.15378> (BitVF), <https://arxiv.org/abs/2610.18348> (DESI DR1 AVISM $\varepsilon \sim 0.5$).
- **Standard cosmological utilities & numerical methods:** Eisenstein & Hu (1998), <https://arxiv.org/abs/astro-ph/9709112>; Tinker et al. (2008), <https://arxiv.org/abs/0803.2706>; Tinker et al. (2010), <https://arxiv.org/abs/1001.3162>; Takahashi et al. (2012), <https://arxiv.org/abs/1208.2701>; Li, Hu & Takada (2014), <https://arxiv.org/abs/1401.0518> (separate-universe power-spectrum response); Feng et al. (2016), <https://arxiv.org/abs/1603.00476> (FastPM kick/drift factors).

---

## Comparison with known results

1. **Park & Lee (2007) and Lavaux & Wandelt (2010):** Both modeled void shapes purely from the initial tidal tensor at a fixed Lagrangian scale, ignoring Voronoi watershed polyhedra, discrete $N_p^{-1}$ shot noise, and $M$-tensor compression. Our unified formula reduces to their predictions in the dense, uncompressed, non-watershed limit ($\sigma_{\rm ws}=0$, $N_p \to \infty$, $K$ or $1-c/a$ tensor), reproduces Park & Lee Table 1 to mean $|\text{err}| = 0.0126$, and quantifies precisely why Eulerian VIDE catalogues depart from pure tidal theory.
2. **Sutter et al. (2014, 2014b, 2014c) and Biswas et al. (2010):** Sutter et al. (2014) treated $\alpha = R_0/R_{\rm eff}$ as a free per-sample parameter and interpreted its drop from $0.5\text{--}0.6$ to $0.25$ as smaller dynamical void cores in sparse tracers; Biswas et al. (2010) adopted an ad-hoc $R_0 = \frac{1}{4}R_{\rm void}$. We demonstrate that the true Lagrangian tidal correlation scale stays constant at $R_t^*/R_{\rm eff} \approx 0.43\text{--}0.54$, while the fitted $\alpha$ is governed by $M$-tensor compression, the sub-Poisson 3D Voronoi watershed floor ($\sigma_{{\rm ws},\infty} = 0.4718$), separate-universe linear clustering, and $R_{\rm eff} \propto \bar{n}^{-1/3}$. Our model predicts $\alpha_G$ across all seven Sutter+14 samples with $\mathrm{mean}\,|\Delta\alpha_G| = 0.0247$ (7.7$\times$ better than LOO), and matches Biswas et al.'s $\alpha_K \approx 0.23\text{--}0.25$ for dense $K$-tensor ZOBOV voids (`DM Full` standalone $\alpha_K = 0.229$; FastPM $n=8\times 10^{-3}$ $\alpha_K = 0.226$).
3. **Shoji & Lee (2012):** Shoji & Lee predicted that higher tracer bias $b$ makes voids *more spherical* (raising $\alpha$) via $R_L^m = R_E^v(1+\delta_v/b_L)^{1/3}$. Our derivation and controlled fixed-$\bar{n}$ FastPM simulations (Sweep B1/B2 and real 3D FOF halos) confirm the **opposite** sign for unweighted real-space inertia tensors: higher $b$ increases $\Sigma_{\rm clust}$ and expands $R_{\rm eff}$, **increasing** $\langle\epsilon\rangle$ and **decreasing** $\alpha$ monotonically ($0.427 \to 0.337$ in ZOBOV, $0.585 \to 0.417$ in Spherical-0.5 across $b = 1.00 \to 1.86$).
4. **Bos et al. (2012), Schuster et al. (2023, 2025), and DESI DR1 (`2610.18348`):** Our variance decomposition quantitatively resolves why VIDE catalogues universally peak near $\epsilon_M \approx 0.15$ with nearly flat redshift evolution (the watershed floor + $M$-tensor compression + compensating shot noise as $R_{\rm eff}$ shrinks at higher $z$), whereas WVF and AVISM (`2610.18348`) report $\langle\epsilon_{1-c/a}\rangle \approx 0.50$ (exact factor of $\sim 3.5\text{--}4$ from $\epsilon_M \simeq \frac{1}{4}\epsilon_{1-c/a}$, confirmed directly in Sweep D: $0.1582 \to 0.4833$ on the exact same voids).
5. **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` confirmed only the initial submission of this work (issue `#15073`); this revision directly addresses both reviewer requests with a 22-box 3D FastPM $N$-body OFAT validation suite, real 3D FOF halo stress tests, improved zero-free-parameter theory (sub-Poisson Voronoi baseline, separate-universe ODE, canonical $SPD(3)$ log-Gaussian map), and explicit Plain-Average and Leave-One-Out-Average baselines throughout.
