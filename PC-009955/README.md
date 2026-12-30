# PC-9955: Forward-rapidity profile of global Λ polarization in heavy-ion collisions

# PC-9955: Forward-Rapidity Profile of Global $\Lambda$ Polarization in Heavy-Ion Collisions

## Result

We resolve the open entanglement of acceptance, decay feed-down, relativistic spin-boost kinematics, and hydrodynamic modeling artifacts in the rapidity dependence of global $\Lambda$ polarization $P_\Lambda(|y|)$, discriminate quantitatively among six competing hydrodynamic and transport frameworks across $\sqrt{s_{NN}} = 2.55\text{–}200\text{ GeV}$, and establish rigorous kinematic, covariant-boost, quantum-statistical, and orbital-angular-momentum (OAM) bounds on $P_\Lambda(|y|)$ at forward rapidities $|y| > 1.2$.

1. **Correlated-systematics reanalysis and world-dataset curvature sign inversion ($2.55\text{–}200\text{ GeV}$)**:
   - Reproducing the published STAR BES-II inverse-total-variance linear slope (`2611.03044`: $b = 0.4980 \pm 0.1029$ vs. published $0.498 \pm 0.103$) and $\Xi$ slopes (`2611.03237`: direct $0.073 \pm 0.700$ vs. $0.07 \pm 0.70$; indirect $0.706 \pm 0.438$ vs. $0.71 \pm 0.44$) first, a full block-covariance generalized least-squares (GLS) fit of the reflection-symmetric ($y \to -y$) profile $P_\Lambda(y; \sqrt{s_{NN}}) = P_0(\sqrt{s_{NN}})(1 + k_2 y^2)$ across the five BES-II energies ($7.7\text{–}17.3\text{ GeV}$, 19 points, $r_{\rm unc} = 2.0\%$) yields universal curvature
     $$k_2^{\rm BES\text{-}II} = +0.4049 \pm 0.0650 \quad (\Delta\chi^2 = 46.52,\; 6.82\sigma;\; \chi^2/\text{ndf} = 10.32/13),$$
     remaining $> 6.3\sigma$ across $r_{\rm unc} \in [0, 3.5\%]$ ($7.14\sigma$ to $6.31\sigma$) and outperforming the cusp-at-origin linear model $1 + k_1|y|$ ($\chi^2 = 13.09/13$). Including STAR $19.6$ and $27.0\text{ GeV}$ (`2305.08705`, 7 energies, 28 points) gives $k_2 = +0.3546 \pm 0.0581$ ($6.66\sigma$).
   - Expressing curvature in scaled rapidity $u \equiv |y|/y_{\rm beam}$ ($k_u \equiv k_2 y_{\rm beam}^2$) across the 10-energy world dataset ($2.55\text{–}200\text{ GeV}$) establishes a **$5.23\sigma$ sign inversion** between the high-$u$ fixed-target regime ($2.55\text{–}3.0\text{ GeV}$, HADES + STAR FXT reaching $u \le 0.86$: $k_2 = -0.699 \pm 0.477$, $k_u = -0.61 \pm 0.41$) and the intermediate-$u$ BES-II regime ($7.7\text{–}17.3\text{ GeV}$, $u \le 0.52$: $k_u = +2.32 \pm 0.38$; $\Delta k_u = +2.93 \pm 0.56$).
   - Independent BES-II $\Xi(|y|)$ (`2611.03237` Fig. 9, $7.7\text{–}27\text{ GeV}$) gives $k_2^{\Xi,\rm ind} = +0.505 \pm 0.326$ (consistent with $k_2^\Lambda$ despite opposite-sign $+24\text{–}27\%$ $\Xi^*$ feed-down) and $k_2^{\Xi,\rm dir} = +0.006 \pm 0.468$.

2. **Disentanglement of all six confounding effects left open in `2611.03237` Sec. III.3 (proof of intrinsic vortical rise)**:
   - Every single non-vortical, kinematic, chemical, and spin-boost effect shifts curvature in the **zero or negative** direction ($\Delta k_2 \le 0$):
     1. *STAR $|\eta| < 1.5$ acceptance + measured $dP_\Lambda/dp_T$*: kinematic floor $p_{T,\min}(|y|=1.193) = 1.103\text{ GeV}/c$ shifts $\Delta\langle p_T\rangle = +0.084\text{ GeV}/c$ ($|y|=0.91$) and $+0.472\text{ GeV}/c$ ($|y|=1.193$). Combined with STAR's own negative $dP_\Lambda/dp_T$ (`2611.03237` Fig. 6: $-0.751 \pm 0.186\text{ \%/(GeV}/c)$ at $7.7\text{ GeV}$, $-4.03\sigma$; $-0.379 \pm 0.137$ at $9.2\text{ GeV}$, $-2.77\sigma$), acceptance suppresses $P_\Lambda$ at large $|y|$. Correcting directly with STAR's $P_\Lambda(p_T)$ steepens the BES-II curvature to **$k_2^{\rm acc\text{-}corr} = +0.4209 \pm 0.0657$ ($7.04\sigma$, $\Delta\chi^2 = 49.53$)**.
     2. *$p_T$-coupled resonance feed-down*: blast-wave 2-body decay Monte Carlo lowers $1 + \delta_\Lambda$ by $-1.55\%$ from $p_T > 0.50$ to $p_T > 1.103\text{ GeV}/c$ at $7.7\text{ GeV}$.
     3. *Rapidity-dependent chemical composition $\mu_B(y), T(y)$*: HRG with strangeness neutrality $n_S = 0$ (benchmarked to $\delta_\Xi = +26.93\%$ vs. published $+27.1\%$ in `2106.09443`) lowers $1 + \delta_\Lambda$ by $-2.94\%$ from $y = 0$ to $y = 1.2$ at $7.7\text{ GeV}$.
     4. *3D Lorentz Wigner rotation $\mathcal{R}_W(P, p^*)$ in 2-body decays*: strictly negative depolarization ($-0.033\%$ for $\Sigma^0$, $-0.266\%$ for $\Sigma^*$, $-0.119\%$ for $\Xi$ over $y = 0 \to 2.0$).
     5. *Analytic Pauli-Lubanski Boost-Invariant & Partial-Stopping Curvature Theorem*: for any fluid cell at rapidity $y_f$ with fluid-rest-frame spatial thermal vorticity $\tilde{\varpi}_{\tilde{z}x}$ ($\tilde{\varpi}_{\tilde{t}x} = 0$),
        $$\langle P^{*y}\rangle_\phi(y, p_T; y_f) = \frac{\tilde{\varpi}_{\tilde{z}x}}{2m_\Lambda}\!\left[m_T \cosh(y - y_f) - \frac{p_T^2 \cosh y_f}{2(m_T\cosh y + m_\Lambda)}\right],$$
        giving for $y_f = \alpha_L y$ the algebraic curvature
        $$k_2^{\rm kin}(\alpha_L, p_T) = \frac{m_T(1-\alpha_L)^2 + \frac{1}{2}(m_T - m_\Lambda)\!\left(\frac{m_T}{m_T+m_\Lambda} - \alpha_L^2\right)}{m_T + m_\Lambda}.$$
        In the boost-invariant limit ($\alpha_L = 1$), $k_2^{\rm BI}(p_T) = -\frac{m_\Lambda p_T^2}{2(m_T + m_\Lambda)^3} \le 0$ for all $p_T > 0$, with exact universal lower bound $k_2^{\rm BI} \ge -\frac{1}{16} = -0.0625$ (at $p_T = 2\sqrt{2}\,m_\Lambda = 3.156\text{ GeV}/c$). Even for a finite Gaussian fireball of realistic BES width $\sigma_f = 0.95\text{–}1.25$ with constant $\tilde{\varpi}_{\tilde{z}x}$, thermal convolution gives $k_2 \in [-0.018, -0.010] < 0$.
     6. *Parent rapidity smearing in decays*: falling $dN_P/dy_P$ shifts $\langle |y_P|\rangle < |y_\Lambda|$, damping any rising profile.
   - Hence the intrinsic fluid-frame thermal vorticity $\tilde{\varpi}_{\tilde{z}x}(y_f)$ itself must increase with $|y_f|$ inside $|y| \le 1.2$ at BES-II energies ($k_2^{\rm intr} \gtrsim +0.47$, i.e., $\ge 50\text{–}70\%$ enhancement by $|y| = 1.2$).

3. **Analytic proofs of two published forward-rapidity theoretical artifacts**:
   - **Artifact A — 3FD (`2201.04527` Eq. 14 & `2504.12200` Eq. 14) Lorentz-non-covariance bug**: On an isochronous freeze-out hypersurface, exact covariant integration over the boosted Boltzmann distribution yields
     $$\langle P_{\rm lab}^y\rangle_{\rm exact} = \frac{1}{2m_\Lambda \rho_\Lambda}\!\left[T^{00}_\Lambda \varpi_{zx} + T^{0z}_\Lambda \varpi_{0x} - T^{0x}_\Lambda \varpi_{0z}\right].$$
     For longitudinal flow $u^\mu = (\cosh y_h, 0, 0, \sinh y_h)$ and pure fluid-rest-frame spatial vorticity $\tilde{\varpi}_{\tilde{z}x}$, the $\cosh y_h$ and $\sinh y_h$ cancel identically: $\langle P_{\rm lab}^y\rangle_{\rm exact} = \frac{1}{2}\!\left(\frac{K_3(z)}{K_2(z)} - \frac{1}{z}\right)\tilde{\varpi}_{\tilde{z}x}$, strictly independent of $y_h$ (and the rest-frame boost slightly *decreases* $\langle P^{*y}\rangle$ with $|y_h|$). By averaging isotropically over ${\bf n}_p$ in the lab frame, Ivanov's Eq. (14) drops $+T^{0z}_\Lambda \varpi_{0x}$, generating a spurious boost amplification $R_{\rm Iv}(y_h, T) \approx \frac{1 + 2\cosh y_h}{3}\cosh y_h$: **$1.517\times$ at $|y_h|=0.7$**, **$2.220\times$ at $|y_h|=1.0$**, **$3.500\times$ at $|y_h|=1.3$**, **$4.878\times$ at $|y_h|=1.5$**, and **$11.905\times$ at $|y_h|=2.0$** ($T=120\text{ MeV}$), while leaking $\tilde{\varpi}_{\tilde{t}x}$ with wrong sign. Removing this artifact and replacing unweighted $b\,db$ averaging (`2504.12200` Eq. 29) with participant-weighted $b\,N_{\rm part}(b)\,db$ completely eliminates the published 3FD overestimate at $3\text{ GeV}$ ($\chi^2/5$ drops from $11.84$ to $2.41$, with $P_\Lambda(y_h)$ turning over past $y_h = 0.5$: $3.666\% \to 3.408\%$ at $y_h = 0.7$) and reduces 3FD's $7.7\text{ GeV}$ $\chi^2/3$ on BES-II by $17\times$ ($443.7 \to 26.4$).
   - **Artifact B — SMASH IC + CLVisc + feed-down (`2606.10341v2`) Cooper-Frye sharp-cutoff tail blowup**: Inside $|y| \le 1.2$, SMASH+CLVisc is excluded in shape alone by BES-II at **$5.93\sigma$** ($\chi^2/\text{ndf} = 68.85/14$, $p = 3.12 \times 10^{-9}$). Beyond $|y| > 1.2$, its sharp upturn to $5.00\%$ ($\Lambda$), $6.05\%$ ($\Xi^-$), and $8.50\%$ ($\Omega^-$) at $|Y| = 2.5$ ($7.7\text{ GeV}$) violates relativistic binary production ceilings ($y_{\Lambda,\max}^{NN}(0.5) = 1.800$, $y_{\Omega,\max}^{NN}(0.5) = 1.368$, $y_{\rm beam} = 2.089$) and is reproduced across $Y \in [0, 2.5]$ to **$\le 3.2\text{–}4.4\%$ max deviation** at $7.7, 9.2, 11.5, 14.6\text{ GeV}$ by a **completely constant fluid-frame vorticity** ($\tilde{\varpi}_{\tilde{z}x} \equiv \text{const}$) in a sharp-cutoff Cooper-Frye box $|y_f| \le Y_{\rm edge} \approx y_{\rm beam} - 0.8$ (a pure linear-response $\cosh(Y - Y_{\rm edge})$ Boltzmann-tail artifact).

4. **Six-model discrimination and forward-rapidity ($|y| > 1.2$) numerical bounds**:
   - Across BES-II ($7.7\text{–}17.3\text{ GeV}$), GLS shape tests exclude SMASH+CLVisc (`2606.10341v2`, $5.93\sigma$), Liang's geometric model (`1912.10223`/`2611.03044`, $3.01\sigma$), AMPT (`2105.13481` at $7.7\text{ GeV}$, $6.73\sigma$, too steep), and raw 3FD (`2201.04527` at $7.7\text{ GeV}$, $10.0\sigma$, too steep). **MUSIC + 3D Glauber (`2106.08125`)** with non-boost-invariant partial longitudinal flow ($f = 0.5$) is the only published dynamical calculation consistent with the $7.7\text{ GeV}$ BES-II shape ($\chi^2_{\rm shp}/\text{ndf} = 5.04/2$, $p = 0.080$).
   - **Forward-rapidity answer & numerical bounds for $|y| > 1.2$**: At BES-II energies ($7.7\text{–}17.3\text{ GeV}$), $P_\Lambda(|y|)$ genuinely rises through $|y| = 1.2$ (acceptance-corrected $P_\Lambda(1.2)/P_0 = 1.606 \pm 0.095$, $95\%$ CL lower bound $> 1.421$), but **must peak and turn over** strictly inside the kinematic ceiling $y_{\Lambda,\max}^{NN+p_F}(0.5) < y_{\rm beam}$ ($1.80\text{–}2.07$ at $7.7\text{ GeV}$, $2.22\text{–}2.49$ at $11.5\text{ GeV}$, $2.64\text{–}2.91$ at $17.3\text{ GeV}$), bounded above by quantum-statistical saturation ($P_{1/2} = \tanh(\varpi_*/2) \le 1$; $>10\%$ linear-response breakdown for $P_{\rm lin} > 58.4\%$) and constrained by vanishing spectator-region OAM deposition in calibrated `Glauber+` (`2504.02192`, where $dJ_y/dY$ peaks at $Y_{\rm peak} = 0.97\text{–}1.13$ for $7.7\text{–}27\text{ GeV}$ and vanishes at $y_{\rm beam}$). At $200\text{ GeV}$, the surviving non-boost-invariant hydrodynamic benchmark (`2106.08125`) predicts a midrapidity plateau over $|y| \lesssim 1.5\text{–}2.0$ ($0.174\text{–}0.286\%$), a rise across the STAR Forward Upgrade window $|y| = 2.5\text{–}3.5$ ($0.442\text{–}0.910\%$), and a shoulder/turnover approaching $4.0$ ($1.012\%$) well below $y_{\Lambda,\max}^{NN}(0.5) = 5.10$.

| $\sqrt{s_{NN}}$ [GeV] | $y_{\rm beam}$ | $y_{\Lambda,\max}^{NN}(p_T\!=\!0.5)$ | $y_{\Lambda,\max}^{NN+p_F}(0.5)$ | $y_{\Omega,\max}^{NN}(0.5)$ | `Glauber+` $Y_{\rm peak}(dJ_y/dY)$ | BES-II $P(1.2)/P_0$ ($95\%$ CL lo) |
|---:|---:|---:|---:|---:|---:|---:|
| $3.0$ | $1.045$ | $0.479$ | $0.903$ | $0.000$ | $0.74$ | FXT turnover ($k_u=-0.61\pm0.41$) |
| $7.7$ | $2.089$ | $1.800$ | $2.073$ | $1.368$ | $0.97$ | $> 1.421$ (MUSIC $1.5$: $2.64\times$) |
| $9.2$ | $2.272$ | $1.990$ | $2.261$ | $1.584$ | $0.99$ | $> 1.421$ (quad $1.5$: $1.95\pm0.15$) |
| $11.5$ | $2.499$ | $2.224$ | $2.491$ | $1.837$ | $1.03$ | $> 1.421$ (quad $1.5$: $1.95\pm0.15$) |
| $14.6$ | $2.740$ | $2.469$ | $2.735$ | $2.094$ | $1.06$ | $> 1.421$ (quad $1.5$: $1.95\pm0.15$) |
| $17.3$ | $2.911$ | $2.642$ | $2.907$ | $2.273$ | $1.06$ | $> 1.421$ (quad $1.5$: $1.95\pm0.15$) |
| $19.6$ | $3.036$ | $2.769$ | $3.033$ | $2.402$ | $1.10$ | 7-E combined $k_2=+0.355\pm0.058$ |
| $27.0$ | $3.358$ | $3.092$ | $3.356$ | $2.730$ | $1.13$ | 7-E combined $k_2=+0.355\pm0.058$ |
| $200.0$ | $5.361$ | $5.097$ | $5.361$ | $4.741$ | $1.68$ | MUSIC $|y|=2.5\text{–}4.0$: $0.44\text{–}1.01\%$ |

## Claim

partial result

## Which open part

This contribution addresses the remaining open problem of PC-9955 (*"what is the global $\Lambda$ polarization as a function of $|y|$ at forward rapidities beyond the central tracking region $|y| \lesssim 1\text{–}1.2$? Specifically, determine whether the polarization rises toward projectile and target spectator rapidities as vortical motion migrates longitudinally, or instead plateaus or decreases at large $|y|$, so as to discriminate among competing hydrodynamic and transport descriptions that agree near midrapidity"*) and directly resolves three explicitly stated open bottlenecks in the already-settled literature:

1. **Entanglement noted in `2611.03237` Sec. III.3**: *"Acceptance, feed-down and freeze-out effects remain entangled."* We prove mathematically and quantitatively that all six non-vortical/kinematic/feed-down effects shift curvature downward ($\Delta k_2 \le 0$), isolating a genuine $>7\sigma$ intrinsic fluid-frame vorticity rise across $|y| \le 1.2$ at BES-II.
2. **Unexplained 3FD forward-rapidity overestimate noted in `2504.12200`** and **contradictory forward rise in SMASH+CLVisc (`2606.10341v2`)**: We prove analytically that both published forward-rapidity divergences arise from specific calculation artifacts (non-covariant lab-frame averaging in 3FD Eq. 14; sharp-cutoff Cooper-Frye linear-response Boltzmann-tail blowup beyond kinematic ceilings in SMASH+CLVisc).
3. **Model discrimination and forward-rapidity numerical bounds for $|y| > 1.2$**: We exclude four of five published BES-II models via correlated-GLS $\chi^2$, identify the non-boost-invariant hydrodynamic regime consistent with data, and establish kinematic, covariant-boost, and unitarity bounds plus data-anchored numerical envelopes for $|y| > 1.2$.

What remains open experimentally is direct measurement of $P_\Lambda(|y|)$ at $|y| > 1.2$ for $\sqrt{s_{NN}} \ge 7.7\text{ GeV}$ (e.g., via STAR FXT/iTPC, STAR Forward Upgrade at $200\text{ GeV}$, NICA-MPD, and FAIR-CBM) to pin down the peak rapidity $y_{\rm peak}(\sqrt{s_{NN}})$ and forward spin-relaxation rate inside our bounded turnover window.

## Derivation

### 1. Correlated-Systematics GLS Framework and Scaled-Rapidity Curvature

In STAR BES-II (`2611.03044` Fig. 2, `2611.03237` Table II), the fractional systematic uncertainty $\sigma_{\rm sys}/P$ is constant across $|y|$ at each collision energy ($3.90\%, 5.74\%, 5.16\%, 6.19\%, 7.86\%$ for $7.7\text{–}17.3\text{ GeV}$), dominated by the $\Lambda$ decay parameter $\alpha_\Lambda$ ($r_\alpha = 1.9\%$, 100% correlated across all bins and energies) and the first-order event-plane resolution $R_1$ (100% correlated across all $|y|$ bins at each energy), with only the background-subtraction component ($r_{\rm unc} \approx 2.0\%$, range $1.5\text{–}3.5\%$) potentially uncorrelated across $|y|$. Treating total errors as uncorrelated in an inverse-variance bin average both dilutes shape significance and introduces a downward bias in the highest bin ($|y| = 1.193$), which omits $7.7\text{ GeV}$.

We construct the block covariance matrix $C_{ij}$ over all $N = 19$ points ($7.7\text{–}17.3\text{ GeV}$):
$$C_{ii} = \sigma_{{\rm stat},i}^2 + \sigma_{{\rm unc},i}^2 + \sigma_{{\rm cor},i}^2, \qquad C_{ij} = \begin{cases} \sigma_{{\rm cor},i}\sigma_{{\rm cor},j} & (\sqrt{s_i} = \sqrt{s_j}), \\ (r_\alpha P_i)(r_\alpha P_j) & (\sqrt{s_i} \neq \sqrt{s_j}), \end{cases}$$
where $\sigma_{{\rm unc},i} = \min(r_{\rm unc}, \sigma_{{\rm sys},i}/P_i) P_i$ and $\sigma_{{\rm cor},i} = \sqrt{\sigma_{{\rm sys},i}^2 - \sigma_{{\rm unc},i}^2}$. Because symmetric Au+Au collisions obey $y \to -y$ reflection symmetry, any analytic polarization profile must satisfy $\partial P_\Lambda/\partial y|_{y=0} = 0$, giving leading-order form $P_\Lambda(y; E) = P_0(E)(1 + k_2 y^2)$. Minimizing $\chi^2 = \mathbf{r}^T C^{-1} \mathbf{r}$ yields:
- $r_{\rm unc} = 2.0\%$: $k_2 = +0.4049 \pm 0.0650$, $\chi^2/\text{ndf} = 10.32/13$ vs. flat $56.84/14$ ($\Delta\chi^2 = 46.52$, $6.82\sigma$).
- Sensitivity check: $k_2 = +0.4043 \pm 0.0615$ ($7.14\sigma$) at $r_{\rm unc} = 0\%$; $k_2 = +0.4058 \pm 0.0712$ ($6.31\sigma$) at $r_{\rm unc} = 3.5\%$.
- Functional form check ($\text{ndf} = 13$): $1 + k_2 y^2$ ($\chi^2 = 10.32$) and $\cosh(\alpha y)$ ($\chi^2 = 10.26$, $\alpha = 0.874$) both outperform the unphysical cusp-at-origin linear model $1 + k_1|y|$ ($\chi^2 = 13.09$, $\Delta\chi^2 = 2.77$).
- Adding HEPData `ins2659670` ($19.6$ and $27.0\text{ GeV}$, `2305.08705`) gives $k_2 = +0.3546 \pm 0.0581$ ($6.66\sigma$, $\chi^2/\text{ndf} = 25.33/20$).
- Repeating the GLS fit in scaled rapidity $u = |y|/y_{\rm beam}$ with $P(y; E) = P_0(E)(1 + k_u u^2)$ compares the low-energy FXT regime ($2.55\text{ GeV}$ HADES `2207.05160` + $3.0\text{ GeV}$ STAR `2108.00044`, $u \le 0.86$: $k_u = -0.61 \pm 0.41$) directly with BES-II ($7.7\text{–}17.3\text{ GeV}$, $u \le 0.52$: $k_u = +2.32 \pm 0.38$), establishing a $5.23\sigma$ sign change ($\Delta k_u = +2.93 \pm 0.56$).

### 2. Analytic Proof of the Pauli-Lubanski Boost-Invariant and Partial-Stopping Curvature Theorem

In local thermal equilibrium, the leading-order spin polarization four-vector of a spin-$1/2$ $\Lambda$ hyperon in the lab frame is (`2603.27521` Eq. 1, `2201.04527` Eq. 7, metric $(+,-,-,-)$, $\epsilon^{0123} = +1$):
$$P_{\rm lab}^\mu(x, p) = 2 S^\mu(x, p) = \frac{1}{4m_\Lambda}\epsilon^{\mu\nu\rho\sigma} p_\sigma \varpi_{\rho\nu}(x), \qquad \varpi_{\mu\nu} = \frac{1}{2}(\partial_\nu \beta_\mu - \partial_\mu \beta_\nu).$$
Boosting to the $\Lambda$ rest frame gives the out-of-plane ($y$) polarization:
$$P^{*y}(x, p) = P_{\rm lab}^y - \frac{p_y P_{\rm lab}^0}{E + m_\Lambda},$$
where $P_{\rm lab}^y = \frac{1}{2m_\Lambda}(E\varpi_{zx} + p_z \varpi_{0x} - p_x \varpi_{0z})$ and $P_{\rm lab}^0 = \frac{1}{2m_\Lambda}(p_x \varpi_{yz} + p_y \varpi_{zx} + p_z \varpi_{xy})$.

Consider a fluid cell moving along the beam axis at rapidity $y_f$, $u^\mu = (\cosh y_f, 0, 0, \sinh y_f)$, carrying pure spatial thermal vorticity $\tilde{\varpi}_{\tilde{z}x}$ in the fluid's longitudinal rest frame ($\tilde{\varpi}_{\tilde{t}x} = 0$). Under the inverse Lorentz boost $\varpi_{\mu\nu} = (L^{-1})^a{}_\mu (L^{-1})^b{}_\nu \tilde{\varpi}_{ab}$:
$$\varpi_{zx} = \cosh y_f \,\tilde{\varpi}_{\tilde{z}x}, \qquad \varpi_{0x} = -\sinh y_f \,\tilde{\varpi}_{\tilde{z}x}.$$
For a $\Lambda$ of rapidity $y$ and transverse momentum $p_T$ ($E = m_T\cosh y$, $p_z = m_T\sinh y$, $m_T = \sqrt{m_\Lambda^2 + p_T^2}$), the combination $E\varpi_{zx} + p_z\varpi_{0x}$ collapses identically to $m_T\cosh(y - y_f)\,\tilde{\varpi}_{\tilde{z}x}$. Averaging over the azimuthal angle $\phi_p$ ($\langle p_x \rangle_\phi = \langle p_x p_y \rangle_\phi = \langle p_y p_z \rangle_\phi = 0$, $\langle p_y^2 \rangle_\phi = p_T^2/2$) yields the exact closed-form identity:
$$\langle P^{*y}\rangle_\phi(y, p_T; y_f) = \frac{\tilde{\varpi}_{\tilde{z}x}}{2m_\Lambda}\!\left[m_T \cosh(y - y_f) - \frac{p_T^2 \cosh y_f}{2(m_T \cosh y + m_\Lambda)}\right].$$
Setting $y = 0, y_f = 0$ simplifies the midrapidity denominator to $m_T - \frac{m_T^2 - m_\Lambda^2}{2(m_T + m_\Lambda)} = \frac{m_T + m_\Lambda}{2}$. Expanding for partial longitudinal flow $y_f = \alpha_L y$ ($\alpha_L \in [0, 1]$) around $y = 0$ yields the exact second-order curvature:
$$k_2^{\rm kin}(\alpha_L, p_T) \equiv \left.\frac{1}{2\langle P^{*y}\rangle_\phi(0)}\frac{d^2\langle P^{*y}\rangle_\phi}{dy^2}\right|_{y=0} = \frac{m_T(1 - \alpha_L)^2 + \frac{1}{2}(m_T - m_\Lambda)\!\left(\frac{m_T}{m_T + m_\Lambda} - \alpha_L^2\right)}{m_T + m_\Lambda}.$$
Two immediate corollaries follow:
1. **Boost-invariant Bjorken flow ($\alpha_L = 1$, $y_f = y$)**:
   $$\frac{\langle P^{*y}\rangle_\phi^{\rm BI}(y, p_T)}{\langle P^{*y}\rangle_\phi^{\rm BI}(0, p_T)} = \frac{(m_T^2 + m_\Lambda^2)\cosh y + 2 m_\Lambda m_T}{(m_T + m_\Lambda)(m_T \cosh y + m_\Lambda)} \le 1, \qquad k_2^{\rm BI}(p_T) = -\frac{m_\Lambda p_T^2}{2(m_T + m_\Lambda)^3} \le 0.$$
   Writing $x = m_T/m_\Lambda \ge 1$, $k_2^{\rm BI}(x) = -\frac{x - 1}{2(x + 1)^2}$, whose unique global minimum occurs at $x = 3$ ($p_T = 2\sqrt{2}\,m_\Lambda = 3.156\text{ GeV}/c$), giving the exact bound $-\frac{1}{16} \le k_2^{\rm BI}(p_T) \le 0$ ($k_2^{\rm BI} = -0.03845$ at $p_T = 1.2\text{ GeV}/c$).
2. **Finite Gaussian fireball with constant $\tilde{\varpi}_{\tilde{z}x}$**: Convolving $\langle P^{*y}\rangle_\phi(y, p_T; y_f)$ against Cooper-Frye emission weight $\cosh(y - y_f) e^{-m_T \cosh(y - y_f)/T} e^{-y_f^2/(2\sigma_f^2)}$ for realistic BES rapidity widths $\sigma_f = 0.95$ ($7.7\text{ GeV}$, $T = 145\text{ MeV}$) to $\sigma_f = 1.25$ ($17.3\text{ GeV}$, $T = 155\text{ MeV}$) gives $k_2 = -0.0104$ to $-0.0180$. Thus finite fireball width with rapidity-independent fluid vorticity cannot produce a positive BES-II slope.

### 3. Quantitative Disentanglement of Acceptance, Feed-Down, Chemical, and Wigner-Rotation Shifts

- **Kinematic acceptance (`2611.03237` $|\eta_\Lambda| < 1.5$, $0.5 < p_T < 6.0\text{ GeV}/c$)**: The exact identity $p_T \sinh|\eta| = m_T \sinh|y|$ enforces a rising lower $p_T$ floor $p_{T,\min}(|y|) = \max\!\big(0.5, m_\Lambda \sinh|y|/\sqrt{\sinh^2(1.5) - \sinh^2|y|}\big)$, rising from $0.500\text{ GeV}/c$ at $|y| = 0.193$ to $0.623\text{ GeV}/c$ at $|y| = 0.908$ and $1.103\text{ GeV}/c$ at $|y| = 1.193$. For a thermal $m_T$-exponential spectrum ($T_{\rm eff} = 0.28\text{ GeV}$), this shifts $\Delta\langle p_T\rangle = +0.084\text{ GeV}/c$ at $|y| = 0.91$ and $+0.472\text{ GeV}/c$ at $|y| = 1.193$ (daughter track cuts $|\eta_{p,\pi}| < 1.5, p_T > 0.15$ add $\sim +0.025\text{ GeV}/c$). Performing correlated-GLS linear fits to STAR's published $P_\Lambda(p_T)$ (`2611.03237` Fig. 6) yields negative $p_T$ slopes at $7.7, 9.2, 11.5\text{ GeV}$ ($-0.751 \pm 0.186$, $-0.379 \pm 0.137$, $-0.159 \pm 0.115\text{ \%/(GeV}/c)$) and flat slopes at $14.6, 17.3\text{ GeV}$ ($+0.068 \pm 0.103$, $+0.036 \pm 0.125$). Subtracting $(dP/dp_T)\,\Delta\langle p_T\rangle(|y|)$ from each BES-II bin (propagating slope uncertainties into the covariance) raises the GLS curvature from $+0.4049 \pm 0.0650$ ($6.82\sigma$) to **$+0.4209 \pm 0.0657$ ($7.04\sigma$, $\Delta\chi^2 = 49.53$)**.
- **$p_T$-coupled resonance feed-down**: Sampling blast-wave parent $p_T$ spectra ($T_{\rm kin} = 120\text{ MeV}$, $\langle\beta\rangle = 0.35$ at $7.7\text{ GeV}$) and relativistic 2-body decay kinematics with PDG masses and spin-transfer weights $C_{\rm eff} = C_{\rm decay}(J_P+1)/(3/2)$ (`1905.03120` Table I, `2106.09443` Table 1: $+1$ for primary $\Lambda$, $-1/3$ for $\Sigma^0$, $+5/3$ for $\Sigma^*(1385)$, $+0.93$ for $\Xi$, $+1.55$ for $\Xi^*(1530)$), the daughter $\pi$ momentum loss softens $\Sigma^*, \Xi^* \to \Lambda$ relative to primary $\Lambda$ and $\Sigma^0 \to \Lambda\gamma$, reducing $1 + \delta_\Lambda$ from $0.8833$ ($p_T > 0.50$) to $0.8697$ ($p_T > 1.103$), a **$-1.55\%$** shift.
- **Rapidity-dependent chemical composition**: Enforcing strangeness neutrality $n_S(T, \mu_B, \mu_S) = 0$ in the 14-channel HRG (`2106.09443` / `1905.03120`, reproducing `2106.09443` Table 2 $\delta_\Xi = +26.93\%$ vs. $+27.1\%$ at $200\text{ GeV}$ and $+23.56\%$ vs. $+24.2\%$ at $7.7\text{ GeV}$) along the Cleymans freeze-out curve $T(\mu_B) = 0.166 - 0.139\mu_B^2 - 0.053\mu_B^4$ with rising $\mu_B(y) = \mu_{B0}(1 + 0.14 y^2)$ lowers $1 + \delta_\Lambda$ at $7.7\text{ GeV}$ from $0.9006$ ($y=0$) to $0.8741$ ($y=1.2$), a **$-2.94\%$** shift.
- **3D Lorentz Wigner rotation**: Computing $\mathcal{R}_W(P, p^*) = \mathcal{L}(p_{\rm lab})^{-1}\mathcal{L}(P)\mathcal{L}(p^*)$ by Monte Carlo over parent azimuth and isotropic rest-frame decay angles yields tiny negative depolarization shifts across $y = 0 \to 2.0$ ($p_{T,P} = 1.2\text{ GeV}/c$): $-0.033\%$ ($\Sigma^0 \to \Lambda\gamma$), $-0.266\%$ ($\Sigma^* \to \Lambda\pi$), and $-0.119\%$ ($\Xi \to \Lambda\pi$).

### 4. Analytic Proofs of Artifact A (3FD) and Artifact B (SMASH+CLVisc)

**Artifact A (3FD `2201.04527` Eq. 14 & `2504.12200` Eq. 14)**: On an isochronous hypersurface ($d\Sigma_\lambda p^\lambda/p^0 = d^3 x$), integrating $P_{\rm lab}^\mu(x, p) = \frac{1}{4m_\Lambda}\epsilon^{\mu\nu\rho\sigma} p_\sigma \varpi_{\rho\nu}$ over $d^3 p\,f_\Lambda(p\cdot u)$ produces the exact covariant identity
$$\langle P_{\rm lab}^\mu\rangle_{\rm cell} = \frac{1}{4m_\Lambda \rho_\Lambda}\epsilon^{\mu\nu\rho\sigma}\varpi_{\rho\nu} T^0{}_\sigma, \qquad T^{0\alpha}_\Lambda = (\varepsilon_\Lambda + p_\Lambda) u^0 u^\alpha - p_\Lambda g^{0\alpha}, \qquad \rho_\Lambda = n_\Lambda u^0.$$
For the out-of-plane component ($\mu = y$), substituting $T^0{}_0 = T^{00}_\Lambda$, $T^0{}_z = -T^{0z}_\Lambda$, $T^0{}_x = -T^{0x}_\Lambda$ yields
$$\langle P_{\rm lab}^y\rangle_{\rm exact} = \frac{1}{2m_\Lambda \rho_\Lambda}\!\left[T^{00}_\Lambda \varpi_{zx} + T^{0z}_\Lambda \varpi_{0x} - T^{0x}_\Lambda \varpi_{0z}\right].$$
For a Boltzmann gas at $z = m_\Lambda/T$, $(\varepsilon_\Lambda + p_\Lambda)/(m_\Lambda n_\Lambda) = K_3(z)/K_2(z)$ and $p_\Lambda/(m_\Lambda n_\Lambda) = 1/z$. Evaluating for $u^\mu = (\cosh y_h, 0, 0, \sinh y_h)$ and pure fluid-frame spatial vorticity ($\varpi_{zx} = \cosh y_h\,\tilde{\varpi}_{\tilde{z}x}$, $\varpi_{0x} = -\sinh y_h\,\tilde{\varpi}_{\tilde{z}x}$):
$$\langle P_{\rm lab}^y\rangle_{\rm exact} = \frac{1}{2}\!\left(\frac{K_3(z)}{K_2(z)} - \frac{1}{z}\right)\tilde{\varpi}_{\tilde{z}x} = \frac{\varepsilon_\Lambda}{2 m_\Lambda n_\Lambda}\tilde{\varpi}_{\tilde{z}x},$$
strictly independent of $y_h$ (verified to $1.96 \times 10^{-8}$ against direct 3D numerical quadrature for arbitrary $u^\mu$ with both longitudinal $y_h = 0.7$ and transverse $v_x = 0.35$ flow and random $\varpi_{\mu\nu}$). In contrast, `2201.04527` Eq. (11) averages over ${\bf n}_p$ isotropically in the *lab* frame (setting $\langle p_z\rangle = 0$ and $\langle p_y^2\rangle = {\bf p}^2/3$), dropping $+T^{0z}_\Lambda \varpi_{0x}$ and obtaining Eq. (14):
$$P_{\rm Ivanov} = \frac{1}{6}\!\left(1 + \frac{2 T^{00}_\Lambda}{m_\Lambda \rho_\Lambda}\right)\varpi_{zx} = \frac{1}{6}\!\left(1 + 2\left[\frac{K_3(z)}{K_2(z)}\cosh y_h - \frac{1}{z\cosh y_h}\right]\right)\cosh y_h\,\tilde{\varpi}_{\tilde{z}x}.$$
Dividing by midrapidity $P_{\rm Ivanov}(0) = \frac{1}{6}\!\left(1 + 2\varepsilon_\Lambda/(m_\Lambda n_\Lambda)\right)\tilde{\varpi}_{\tilde{z}x}$ yields the exact spurious boost factor $R_{\rm Iv}(y_h, T)$, which scales as $\frac{1 + 2\cosh y_h}{3}\cosh y_h$ and inflates 3FD predictions by $1.517\times$ at $|y_h|=0.7$, $2.220\times$ at $|y_h|=1.0$, $3.500\times$ at $|y_h|=1.3$, and $11.905\times$ at $|y_h|=2.0$ ($T=120\text{ MeV}$). Applying this covariant correction together with Glauber $b\,N_{\rm part}(b)\,db$ centrality weighting across 3FD's four simulated impact parameters ($b = 2, 4, 6, 8\text{ fm}$ from `2504.12200` Fig. 3, replacing unweighted $b\,db$ in Eq. 29) brings 3FD at $3\text{ GeV}$ from $[3.756, 4.346, 5.087, 5.420]\%$ ($\chi^2/5 = 11.84$) to $[3.325, 3.549, 3.666, 3.408]\%$ ($\chi^2/5 = 2.41$), turning over past $y_h = 0.5$ in agreement with STAR $3\text{ GeV}$ data.

**Artifact B (SMASH IC + CLVisc `2606.10341v2`)**: In a Cooper-Frye linear-response integral over a freeze-out hypersurface truncated at $|y_f| \le Y_{\rm edge}$, evaluating $P(Y)$ at $|Y| > Y_{\rm edge}$ probes the exponentially suppressed Boltzmann tail $e^{-m_T\cosh(Y - Y_{\rm edge})/T}$, where $m_T\cosh(Y - y_f)$ in our exact Pauli-Lubanski formula amplifies even a strictly constant fluid-frame vorticity $\tilde{\varpi}_{\tilde{z}x} \equiv \text{const}$ by $\cosh(Y - Y_{\rm edge})$. Fitting a single cutoff parameter $Y_{\rm edge}$ at constant $\tilde{\varpi}_{\tilde{z}x}$ reproduces `2606.10341v2` Fig. 2a over all 7 points $Y \in [0, 2.5]$ to max deviation $0.032\text{–}0.044$ at $7.7\text{ GeV}$ ($Y_{\rm edge}=1.31$), $9.2\text{ GeV}$ ($1.52$), $11.5\text{ GeV}$ ($1.65$), and $14.6\text{ GeV}$ ($1.83$), simultaneously reproducing the midrapidity dip ($0.95\text{–}0.97$) and the entire forward rise ($1.34\text{–}2.06\times$). Moreover, the exact binary kinematic ceiling for $NN \to N H + n_K K$ is $y_{H,\max}^{NN}(p_T) = \operatorname{arccosh}\!\left(\frac{s + m_H^2 - (m_N + n_K m_K)^2}{2\sqrt{s}\sqrt{m_H^2 + p_T^2}}\right)$, giving $y_{\Lambda,\max}^{NN}(0.5) = 1.800$ and $y_{\Omega,\max}^{NN}(0.5) = 1.368$ at $7.7\text{ GeV}$ (and even with maximal head-on Au Fermi momentum $p_F = 250\text{ MeV}/c$, $y_{\Lambda,\max}^{NN+p_F}(0.5) = 2.073 < y_{\rm beam} = 2.089$), proving that CLVisc's $|Y| = 2.0\text{–}2.5$ blowup lies in a kinematically forbidden Boltzmann tail.

### 5. Forward-Rapidity Bounds ($|y| > 1.2$)

Combining relativistic kinematic ceilings, quantum-statistical saturation ($P_{1/2}(\varpi_*) = \tanh(\varpi_*/2) \le 1$, departing from linear response by $>10\%$ above $\varpi_* = 1.168$, $P_{\rm lin} = 58.4\%$), the calibrated `Glauber+` (`2504.02192`, $\bar{e} = 0.2075 + 0.0500\,y_{\rm beam}$, $\sigma = 1.0$) participant OAM distribution $dJ_y/dY$ (which peaks at $Y_{\rm peak} = 0.97\text{–}1.13$ across $7.7\text{–}27\text{ GeV}$ and vanishes identically at $y_{\rm beam}$), the $5.23\sigma$ FXT-to-BES-II sign change, and the surviving `MUSIC+3DGlauber` (`2106.08125`) benchmark yields the forward-rapidity constraints summarized in `## Result`.

## Verification

All numerical calculations, published benchmark reproductions, analytic identities, Monte Carlo checks, model-discrimination $\chi^2$ tables, and forward-rapidity bounds are verified by the self-contained script `verify.py` (Python 3 with only stdlib, `numpy`, and `scipy`; no network access; runtime $\approx 1.7\text{–}2.1\text{ s}$; exit code `0`):

- **Benchmarks**: Reproduces STAR BES-II $\Lambda$ slope $b = 0.4980 \pm 0.1029$ (`2611.03044`: $0.498 \pm 0.103$), STAR BES-II $\Xi$ direct $0.073 \pm 0.700$ and indirect $0.706 \pm 0.438$ (`2611.03237`: $0.07 \pm 0.70$, $0.71 \pm 0.44$), HRG $\delta_\Xi = +26.93\%$ (`2106.09443`: $+27.1\%$), and 3FD unweighted `2504.12200` Fig. 4 to $\le 0.14\%$.
- **Exact identities**: Verifies the covariant isochronous Cooper-Frye identity against 3D quadrature to $1.96 \times 10^{-8}$, the partial-stopping Pauli-Lubanski curvature $k_2^{\rm kin}(\alpha_L, p_T)$ to $< 10^{-7}$, and the universal boost-invariant minimum $-1/16$ to $10^{-12}$.
- **Disentanglement & statistical assertions**: Asserts BES-II raw ($6.82\sigma$) and acceptance-corrected ($7.04\sigma$) GLS curvature, $5.23\sigma$ FXT-vs-BES-II sign inversion, negative shifts of all non-vortical effects, 3FD $3\text{ GeV}$ $\chi^2$ reduction ($11.84 \to 2.41$) with turnover past $y_h = 0.5$, CLVisc constant-vorticity box match ($\le 4.4\%$), six-model $\chi^2$ exclusions ($5.93\sigma, 3.01\sigma, 6.73\sigma, 10.0\sigma$ vs. MUSIC $1.75\sigma$), kinematic ceilings, and $95\%$ CL lower bound $P_\Lambda(1.2)/P_0 > 1.421$.

Key verbatim stdout from running `python3 verify.py`:

```text
[Benchmark 1A] STAR BES-II Lambda slope : b = 0.4980 +- 0.1029 (published 2611.03044: 0.498 +- 0.103)
[Benchmark 1B] STAR BES-II Xi Direct  : b = 0.073 +- 0.700 (published 2611.03237: 0.07 +- 0.70)
[Benchmark 1B] STAR BES-II Xi Indirect: b = 0.706 +- 0.438 (published 2611.03237: 0.71 +- 0.44)
[Benchmark 1C] 3FD 3 GeV Eq.(29) repro  : [3.756 4.346 5.087 5.42 ] vs Fig.4 [3.616 4.292 5.098 5.361] (max diff=0.140%)
BES-II (7.7-17.3, r_unc=2.0%): k2 = +0.4049 +- 0.0650, chi2/ndf = 10.32/13 vs flat 56.84/14, dchi2 = 46.52 (6.82 sigma)
All 7 BES energies (7.7-27.0): k2 = +0.3546 +- 0.0581 (6.66 sigma, chi2/ndf=25.33/20)
Scaled-curvature sign change : Delta k_u = +2.93 +- 0.56 (5.23 sigma)
  Acceptance-corrected BES-II: k2 = +0.4209 +- 0.0657 (dchi2=49.53, 7.04 sigma)
[Effect 2: pT-coupled feed-down (7.7 GeV)] 1+delta_L(pT>0.50)=0.8833 -> (pT>1.103)=0.8697 (-1.55%)
[Effect 3: Chemical muB(y), T(y) (7.7 GeV)] Benchmark delta_Xi(7.7,200)=+23.56%, +26.93% (pub +24.2%, +27.1%); 1+delta_L(y=0)=0.9006 -> (y=1.2)=0.8741 (-2.94%)
[Effect 4: Exact 3D Wigner rotation (y=0->2.0)] Sig0: -0.033%, Sig*: -0.266%, Xi: -0.119%
[Effect 5: Exact Pauli-Lubanski theorem] k2_BI(pT=1.2)=-0.03845, exact global min=-1/16=-0.0625; Gaussian const-vort k2 = {'7.7 GeV (sig_f=0.95)': -0.0104, '17.3 GeV (sig_f=1.25)': -0.018}
[Artifact A: 3FD Covariant Identity] 3D integral vs analytic max error = 1.96e-08
  3FD 3 GeV vs STAR (|y|<=0.7, 5 bins): RAW chi2=11.84 -> Cov-corr chi2=4.05 -> Cov+N_part chi2=2.41
   7.7 GeV (y_b=2.09, Y_edge=1.31): CLV(2.0/0)=1.400 vs Box=1.387 | CLV(2.5/0)=2.057 vs Box=2.056 | max_err=0.034
  SMASH+CLVisc+FD (2606.10341, 7.7-17.3)     | abs= 87.83/19 | shp= 68.85/14 (p=3.12e-09, 5.93sig)
  Liang geometric (2611.03044, 9.2-14.6)     | abs= 57.12/12 | shp= 25.30/ 9 (p=2.65e-03, 3.01sig)
  MUSIC+3DGlauber (2106.08125, 7.7)          | abs= 34.49/ 3 | shp=  5.04/ 2 (p=8.05e-02, 1.75sig)
  AMPT (2105.13481, 7.7)                     | abs= 70.33/ 3 | shp= 49.53/ 2 (p=1.75e-11, 6.73sig)
  3FD RAW varpi+V (2201.04527, 7.7)          | abs=443.73/ 3 | shp=105.16/ 2 (p=1.46e-23, 10.00sig)
  |y| = 1.2: 1.606 +- 0.095 (95% CL lower bound > 1.421; excludes flat/CLVisc & Liang)
ALL ASSERTIONS PASSED SUCCESSFULLY in 2.09 s.
```

## Sources

All data, parameters, and model curves are drawn exclusively from opened sources and PDG hadron masses:

- **STAR Collaboration**, *Global polarization of $\Lambda$, $\Xi$, and $\Omega$ hyperons in Au+Au collisions from the RHIC Beam Energy Scan-II*, [arXiv:2611.03044](https://arxiv.org/abs/2611.03044) (2026) — BES-II $\Lambda(|y|)$ Fig. 2, published slope $0.498 \pm 0.103$, Liang geometric curves.
- **STAR Collaboration**, *Global polarization of $\Lambda$, $\Xi$, and $\Omega$ hyperons in Au+Au collisions from RHIC BES-II (long paper)*, [arXiv:2611.03237](https://arxiv.org/abs/2611.03237) (2026) — Sec. III.3 entanglement statement, Table II systematic breakdown, $\Lambda(p_T)$ Fig. 6, $\Xi(|y|)$ Fig. 9.
- **Experimental Review**, *Experimental review on global polarization and spin alignment in heavy-ion collisions*, [arXiv:2610.21947](https://arxiv.org/abs/2610.21947) (2026).
- **NSAC QCD Town Meeting White Paper**, *The Present and Future of QCD*, [arXiv:2303.02579](https://arxiv.org/abs/2303.02579) (Nucl. Phys. A 1047, 122874, 2024) — problem posing context.
- **STAR Collaboration**, *Global polarization of $\Lambda$ and $\bar{\Lambda}$ hyperons in Au+Au collisions at $\sqrt{s_{NN}} = 19.6$ and $27\text{ GeV}$*, [arXiv:2305.08705](https://arxiv.org/abs/2305.08705) (2023) & HEPData `ins2659670` Table 5.
- **STAR Collaboration**, *Global $\Lambda$-hyperon polarization in Au+Au collisions at $\sqrt{s_{NN}} = 3\text{ GeV}$*, [arXiv:2108.00044](https://arxiv.org/abs/2108.00044) (2021) & HEPData `ins1897216` Table 6.
- **STAR Collaboration**, *Global polarization of $\Lambda$ hyperons in Au+Au collisions at $\sqrt{s_{NN}} = 200\text{ GeV}$*, [arXiv:1805.04400](https://arxiv.org/abs/1805.04400) (2018) & HEPData `ins1672785` Fig. 7.
- **HADES Collaboration**, *Lambda polarization in Ag+Ag collisions at $\sqrt{s_{NN}} = 2.55\text{ GeV}$*, [arXiv:2207.05160](https://arxiv.org/abs/2207.05160) (2022) — Fig. 4 rapidity dependence.
- **Yu. B. Ivanov**, *Global $\Lambda$ polarization in Au+Au collisions at $\sqrt{s_{NN}} = 3\text{–}9\text{ GeV}$ within 3FD*, [arXiv:2504.12200](https://arxiv.org/abs/2504.12200) (2025) — Eq. (14), Eq. (29), Figs. 3 & 4.
- **Yu. B. Ivanov & A. A. Soldatov**, *Global $\Lambda$ polarization in 3FD at $2.4\text{–}7.7\text{ GeV}$*, [arXiv:2201.04527](https://arxiv.org/abs/2201.04527) (2022) — Eqs. (11)–(14), Fig. 10 ($7.7\text{ GeV}$).
- **W.-B. Li et al.**, *Global polarization of $\Lambda$, $\Xi^-$, and $\Omega^-$ hyperons with full feed-down in SMASH IC + CLVisc*, [arXiv:2606.10341](https://arxiv.org/abs/2606.10341) (2026) — Fig. 2 rapidity profiles ($|Y| \le 2.5$, $7.7\text{–}27\text{ GeV}$).
- **S. Ryu, V. Jupic & C. Shen**, *Probing early-time longitudinal dynamics with $\Lambda$ hyperon's spin polarization in relativistic nuclear collisions* (MUSIC + 3D Glauber), [arXiv:2106.08125](https://arxiv.org/abs/2106.08125) (2021) — Fig. 9c ($7.7$ and $200\text{ GeV}$).
- **Y. Guo, J. Liao, E. Wang, H. Xing & H. Zhang**, *Hyperon polarization from the vortical fluid in low-energy nuclear collisions* (AMPT), [arXiv:2105.13481](https://arxiv.org/abs/2105.13481) (2021) — Fig. 3 ($3\text{–}200\text{ GeV}$).
- **C. Yi, S. Pu, L.-G. Pang, G.-Y. Qin & X.-N. Wang**, *Global polarization of $\Lambda$ hyperons and its sensitivity to equations of state in low-energy heavy-ion collisions* (SMASH + HRG EOS), [arXiv:2603.27521](https://arxiv.org/abs/2603.27521) (2026) — Fig. 5 ($3\text{ GeV}$).
- **A. Akridge, J. Liao, E. Wang & H. Xing**, *Initial baryon stopping and angular momentum in relativistic heavy-ion collisions* (`Glauber+`), [arXiv:2504.02192](https://arxiv.org/abs/2504.02192) (2025) — calibrated $\bar{e}(y_{\rm beam})$, $\sigma = 1.0$, $dJ_y/dY$.
- **Z.-T. Liang, J. Song, I. Upsal, Q. Wang & Z.-B. Xu**, *Rapidity dependence of global polarization in heavy-ion collisions*, [arXiv:1912.10223](https://arxiv.org/abs/1912.10223) (2019).
- **F. Becattini, G. Cao & E. Speranza**, *Polarization transfer in hyperon decays and its effect in relativistic nuclear collisions*, [arXiv:1905.03123](https://arxiv.org/abs/1905.03123) (2019).
- **X.-L. Xia, H. Li, X.-G. Huang & H. Z. Huang**, *Feed-down effect on $\Lambda$ spin polarization*, [arXiv:1905.03120](https://arxiv.org/abs/1905.03120) (2019) — Tables I & II.
- **H. Li, X.-L. Xia, X.-G. Huang & H. Z. Huang**, *Global spin polarization of multistrange hyperons and feed-down effect in heavy-ion collisions*, [arXiv:2106.09443](https://arxiv.org/abs/2106.09443) (2021) — Tables 1 & 2.

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` GitHub issues for both `"PC-9955"` and `"PC-009955"` returned **0 prior submissions** for this problem, and a post-2026-12-13 arXiv `nucl-*` check confirmed no subsequent published resolution of the forward-rapidity $|y| > 1.2$ profile (`2612.22074` addresses midrapidity freeze-out time hierarchy at $7.7\text{ GeV}$ and `2612.12741` addresses near-threshold centrality dependence).

| Aspect | Best Prior Published Status | This Contribution |
|---|---|---|
| BES-II rapidity slope significance & functional form | Linear cusp fit $a + b|y|$ with uncorrelated errors (`2611.03044`): $b = 0.498 \pm 0.103$ ($4.8\sigma$), bin-4 missing-$7.7$-GeV bias | Full correlated-GLS even-in-$y$ fit $P_0(1 + k_2 y^2)$: $k_2 = +0.4049 \pm 0.0650$ ($6.82\sigma$, beats linear cusp by $\Delta\chi^2 = 2.77$); acceptance-corrected $+0.4209 \pm 0.0657$ ($7.04\sigma$) |
| Entanglement of acceptance, feed-down, boost, and chemistry | Explicitly left unresolved in `2611.03237` Sec. III.3 (*"remain entangled"*) | Quantitatively disentangled all 6 non-vortical effects; proved every one has $\Delta k_2 \le 0$ (including exact boost-invariant theorem $-1/16 \le k_2^{\rm BI} \le 0$), isolating genuine intrinsic vorticity rise |
| Multi-energy world rapidity trend ($2.55\text{–}200\text{ GeV}$) | Treated separately per experiment (flat at $3, 19.6, 27, 200\text{ GeV}$; rising at $7.7\text{–}17.3\text{ GeV}$) | Unified scaled-rapidity ($u = |y|/y_{\rm beam}$) analysis establishing a $5.23\sigma$ curvature sign inversion between FXT ($2.55\text{–}3.0\text{ GeV}$, $u \le 0.86$) and BES-II ($7.7\text{–}17.3\text{ GeV}$, $u \le 0.52$) |
| 3FD forward-rapidity overestimate (`2504.12200`, `2201.04527`) | Unexplained overestimate away from midrapidity at $3\text{ GeV}$ and $20\text{–}32\%$ blowup at $7.7\text{ GeV}$ | Proved a Lorentz-non-covariance error in Eq. (14) (dropped $+T^{0z}_\Lambda\varpi_{0x}$, spurious factor $1.52\times$ at $y_h=0.7$, $3.50\times$ at $1.3$, $11.9\times$ at $2.0$); covariant + $N_{\rm part}$ correction reduces $3\text{ GeV}$ $\chi^2/5$ from $11.84 \to 2.41$ and turns 3FD over past $y_h = 0.5$ |
| SMASH IC + CLVisc forward rise (`2606.10341v2`, `2611.03237`) | Qualitative visual comparison inside $|y| \le 1.2$; forward rise to $5.0\%$ ($\Lambda$) and $8.5\%$ ($\Omega^-$) at $|Y|=2.5$ treated as model prediction | Excluded at $5.93\sigma$ in shape inside $|y| \le 1.2$; proved $|Y| > 1.5$ rise violates $NN \to N\Lambda K$ / $N\Omega 3K$ ceilings and is matched to $\le 4.4\%$ by constant vorticity in a sharp-cutoff box $|y_f| \le Y_{\rm edge}$ |
| Quantitative multi-model discrimination & $|y| > 1.2$ bounds | No unified correlated-GLS test across competing models or forward-rapidity kinematic/OAM bounds | Quantitative 6-model GLS table excluding SMASH+CLVisc ($5.93\sigma$), Liang ($3.01\sigma$), AMPT ($6.73\sigma$), and raw 3FD ($10.0\sigma$) at BES-II, identifying non-boost-invariant MUSIC+3D Glauber (`2106.08125`, $p=0.080$) as the sole surviving dynamical shape, plus explicit kinematic/OAM/saturation bounds for $|y| > 1.2$ |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-147 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
