# Location, Critical Structure, and Global Phase Diagram of the Hessian Spectral-Edge Transition Inside the KHGPS Glass Phase (PC-004415)

## Result

For the zero-temperature KHGPS model with Hamiltonian
$$E(\mathbf{x}) = \sum_{i=1}^{N}\left(\frac{x_i^4}{24} + \frac{\kappa_i}{2}x_i^2 - h x_i\right) + \sum_{1 \le i < j \le N} J_{ij} x_i x_j, \qquad J_{ij} \stackrel{\text{i.i.d.}}{\sim} \mathcal{N}\!\left(0, \frac{J^2}{N}\right),$$
and bare stiffness density $P(\kappa) = (\alpha + 1)w^{-(\alpha+1)}(\kappa - \kappa_{\min})^\alpha$ on $[\kappa_{\min}, \kappa_{\max}]$ ($\kappa_{\min} > 0$, $w \equiv \kappa_{\max} - \kappa_{\min} > 0$, $r \equiv \kappa_{\max}/\kappa_{\min} > 1$, $\alpha > -1$), we determine analytically and numerically (via an L-stable, power-law-tail continuum $T=0$ full-RSB Parisi–Fokker–Planck PDE solver, an exact 1D+1D boundary-layer reduction, singularity-free replica-symmetric quadrature, and direct finite-$N$ ground-state Hessian diagonalization) the complete location, termination, critical spectral behavior, and parameter dependence of the Hessian spectral-edge transition line $\Lambda(J, h) = 1 - J^2\int P(a)/(a - a_{\min})^2\,da = 0$ inside the full-RSB glass phase:

1. **Glass-phase criterion & self-organized fractional pseudogap (all $-1 < \alpha < \alpha_0(r)$):**
   Inside the marginally stable full-RSB glass phase, the lower GOE–DIAG line $\Lambda = 0$ coincides identically with the double-well onset $J^2\chi = \kappa_{\min}$ ($m_{\min} \equiv \kappa_{\min} - J^2\chi = 0$) across the **entire** normalizable range $-1 < \alpha < \alpha_0(r)$ (where $\alpha_0(r) = \frac{r-1}{r-2}$ for $r > 2$ and $+\infty$ for $1 < r \le 2$)—not merely $\alpha > -1/2$. The reason is a **self-organized fractional pseudogap** on $J^2\chi = \kappa_{\min}$ for every $-1 < \alpha < 1/2$: as $t \equiv \frac{1}{2}J^2(q_{\mathrm{EA}} - q) \to 0^+$, the Parisi breaking function diverges marginally as $\gamma(t) \simeq c_*(\alpha)\,t^{-2/3}$, driving the Fokker–Planck cavity-field density to vanish at the origin as
   $$P_{m=0}(q_{\mathrm{EA}}, y) \sim |y|^{\theta_*(\alpha)}, \qquad P_m(q_{\mathrm{EA}}, 0) \sim m^{\frac{3}{2}\theta_*(\alpha)}, \qquad \theta_*(\alpha) > 0 \quad (-1 < \alpha < \tfrac{1}{2}),$$
   where existence of a fixed point $(c_*(\alpha), \theta_*(\alpha))$ of the Sommers–Dupont marginality map $R(c, \alpha) = c$ is proved analytically (Theorem 1), and **uniqueness** is verified numerically across all tested $\alpha \in [-1^+, +0.40]$ via a dense scan showing strictly decreasing $R(c, \alpha) - c$ ($\max \partial_c(R - c) \le -0.6365 < 0$, single zero crossing). For $\alpha \ge 1/2$, $\gamma(t) \sim t^{-(5-2\alpha)/6}$ is sub-marginal and $\theta_*(\alpha) = 0$. This raises the diagonal stiffness edge exponent on the glass-phase $\Lambda = 0$ line from its replica-symmetric value $\nu_{\mathrm{RS}} = \frac{3}{2} + \alpha$ to
   $$\nu_{\mathrm{fRSB}}(\alpha) = \frac{3}{2} + \alpha + \frac{3}{2}\theta_*(\alpha) > 1 \qquad \forall\,\alpha \in (-1, \tfrac{1}{2}),$$
   reaching $\nu_{\mathrm{fRSB}}(-1^+) = 1.0951 > 1$ ($\theta_*(-1^+) = 0.39670$, $c_*(-1^+) = 0.07935$ on the fine grid). Consequently:
   - $\int P(a)/(a - \kappa_{\min})^2\,da$ converges on $J^2\chi = \kappa_{\min}$ for **every** $\alpha > -1$ (including $-1 < \alpha \le -1/2$, where $h_{\mathrm{sp}} = \infty$ and no RS special point exists).
   - Right on the glass-phase $\Lambda = 0$ line for $-1 < \alpha < 1/2$, the critical Hessian density of states is anomalous and shifted relative to the RS special point: $\rho_{\mathcal{M}}(\lambda) \sim \lambda^{1/\nu_{\mathrm{fRSB}}(\alpha)}$, $\mathcal{D}(\omega) \sim \omega^{1 + 2/\nu_{\mathrm{fRSB}}(\alpha)}$. For uniform stiffnesses ($\alpha = 0$), $\theta_*(0) = 0.09637$, $\nu_{\mathrm{fRSB}}(0) = 1.6446$, giving $\mathcal{D}(\omega) \sim \omega^{2.2161}$ (versus $\omega^{7/3} \approx \omega^{2.3333}$ at the RS special point).

2. **Curve location in the $(J, h)$ plane, sharp corner at $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$, and finite zero-field termination:**
   - For every $\alpha \in (-1/2, \alpha_0(r))$ where the RS special point $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$ exists with $h_{\mathrm{sp}} > 0$, the glass-phase line $J_{\mathrm{GD}}(h)$ leaves $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$ downward and to the **left** ($J_c(h) < J_{\mathrm{RS},m=0}(h) < J_{\mathrm{GD}}(h) \le J_{\mathrm{sp}}$), descending into a **finite zero-field endpoint** $(J_{\mathrm{end}}(\alpha, r), h = 0)$ strictly inside the glass phase ($J_c(0) < J_{\mathrm{end}} < J_{\mathrm{sp}}$), contradicting the rightward-curving $J \to \infty$ qualitative sketch in Fig. 1 of Pettinari, Lerner & Düring (arXiv:2611.27564).
   - For $\alpha \in (1/2, \alpha_0(r))$ (the only regime where an RS $\Lambda = 0$ line exists), the full $\Lambda = 0$ curve has a sharp **slope discontinuity (corner)** at $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$: at $r = 10$, $(dJ/dh)_{m=0} = +1.6496$ vs $(dJ/dh)_{\mathrm{RS},\Lambda=0} = +1.2209$ (jump $-0.4286$) at $\alpha = 0.60$, and $+2.6094$ vs $+1.1114$ (jump $-1.4980$) at $\alpha = 0.80$, with linear scaling $m_{\min} \propto (h - h_{\mathrm{sp}})^1$ on the RS side (linearity ratios $1.9990$ and $1.9975$).
   - For the canonical benchmark $(\alpha = 0, \kappa_{\min} = 0.1, \kappa_{\max} = 1.0, r = 10)$, two-sided continuum convergence ($K = 24 \to 64$, midpoint tail coming up vs asymptotic power-law tail coming down) brackets the zero-field endpoint tightly to
     $$J_{\mathrm{end}}(0, r=10) \in [0.16315, 0.16347] \quad \big(0.16331 \pm 0.00016,\; q_{\mathrm{EA}} \in [0.01559, 0.01591]\big),$$
     strictly below the Crank–Nicolson sawtooth-biased value $0.16375 \pm 0.00007$ reported in Issue #13611.
   - For $-1 < \alpha \le -1/2$, $h_{\mathrm{sp}} = \infty$, yet the glass-phase $\Lambda = 0$ line **still exists** from a finite zero-field endpoint $(J_{\mathrm{end}}(\alpha, r), 0)$ up to arbitrarily large $h > 0$ (e.g., at $\alpha = -0.60, r = 10$: $J_{\mathrm{end}} = 0.17417$ at $K=36$; $J_{\mathrm{GD}}(h=0.03) = 0.17502$ at $K=28$).

3. **Dependence on $\alpha$ and on $[\kappa_{\min}, \kappa_{\max}]$ — exact scale invariance and double non-monotonicity:**
   - Exact scale invariance reduces $[\kappa_{\min}, \kappa_{\max}]$ to $\kappa_{\min}$ and the single ratio $r = \kappa_{\max}/\kappa_{\min}$; rescaling by $w = \kappa_{\max} - \kappa_{\min}$ maps all transition lines for a given $\alpha$ to level sets $\mathcal{S}_\alpha(J/w, h/w^{3/2}) = (r - 1)^{-1}$.
   - **$J_{\mathrm{end}}(\alpha, r)/\kappa_{\min}$ is non-monotonic in BOTH $r$ and $\alpha$:**
     - As a function of $r$ (at $\alpha = 0$): $J_{\mathrm{end}}/\kappa_{\min}$ diverges as $\sim \sqrt{r/\ln r}$ for $r \to \infty$, attains a minimum $1.3027$ near $r^* \approx 3.0$, and rises toward the finite $\alpha$-independent pure-quartic $m \equiv 0$ constant $1/\bar{\chi}_0 \in [2.410, 2.603]$ (two-sided $K = 90$ continuum bracket; extrapolated $\approx 2.55$) as $r \to 1^+$.
     - As a function of $\alpha$ (at $r = 10$, $\kappa_{\min} = 0.1$): $J_{\mathrm{end}}/\kappa_{\min}$ decreases from $2.1828$ at $\alpha_0 = 1.125$ through $1.8952$ ($\alpha = 0.60$) and $1.6350$ ($\alpha = 0.00$, $K=36$) to a **global minimum** $1.6053$ near $\alpha \approx -0.25$, then **rises** across $\alpha = -0.50$ ($1.6710$), $-0.75$ ($1.9283$), and $-0.90$ ($2.2773$) toward the exact $\alpha \to -1^+$ limit $1/\bar{\chi}_0 \approx 2.55$. Meanwhile, the zero-field RS instability $J_c(0)$ decreases monotonically with $\alpha$ from $0.21828$ at $\alpha_0 = 1.125$ down to the exact limit $\lim_{\alpha \to -1^+} J_c(0) = \kappa_{\min}/2 = 0.05000$ (verified at $\alpha = -0.999$: $J_c(0) = 0.050075$).

4. **Global phase diagram for $J^2\chi > \kappa_{\max}$ (gap re-opening, broad gapped DIAG-RSB regime, and exponentially large asymptotic re-entrant GOE transition $J_{\mathrm{GD},2}$):**
   - When $J^2\chi$ exceeds $\kappa_{\max}$ (at $J = J_{\max}(h)$: e.g., at $h = 0, \alpha = 0$, $J_{\max}/\kappa_{\min} = 3.3156, 4.3772, 6.0734$ for $r = 1.2, 1.5, 2.0$), every oscillator becomes a double well ($m < 0$). The diagonal support lower edge lifts strictly above $J^2\chi$ to $a_{\min} = 3 J^2\chi - 2\kappa_{\max} > J^2\chi$, **re-opening a strictly positive spectral gap $\lambda_{\min} > 0$** immediately above $J_{\max}(h)$.
   - For any $r > 1$, the flat upper stiffness edge $P(\kappa_{\max}) = (\alpha + 1)/w > 0$ combined with the double-well linear pseudogap $P(y) \sim c_m|y|$ produces a universal **gapped DIAG-RSB** regime $J_{\max}(h) < J < J_{\mathrm{GD},2}(h)$ with $P(a) \sim (a - a_{\min})^2$ for $a - a_{\min} \ll w$, $\rho_{\mathcal{M}}(\lambda) \sim (\lambda - \lambda_{\min})^2$, and $\Lambda > 0$.
   - For $w \ll a - a_{\min} \ll J$, the **entire normalized** $\kappa$ distribution ($\int_0^w P_\delta(\delta\kappa)\,d(\delta\kappa) = 1$) contributes, yielding $P(a) \simeq \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} J^{-2}(a - a_{\min})$ independent of $\alpha$. Consequently, as $J/w \to \infty$ (with $J \gg \kappa_{\max}$),
     $$\Lambda(J) = 1 - \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}\left[\ln\!\left(\frac{J}{w}\right) + H_{\alpha+1} - 1 + \ln\!\left(\frac{1}{2}\sqrt{\frac{3}{2\bar{\chi}_{\mathrm{KH}}}}\right)\right] - C_{\mathrm{bulk}}^{\mathrm{KH}} + o(1) \longrightarrow -\infty,$$
     with **no** factor of $(\alpha + 1)$ multiplying $\ln(J/w)$; all $\alpha$-dependence enters at $O(1)$ through the harmonic number $H_{\alpha+1} = \psi(\alpha + 2) + \gamma_E$.
   - Here the bulk is governed by the **distinct** pure-quartic double-well SK model ($\kappa \equiv 0, J = 1, h = 0$) with constants $\bar{\chi}_{\mathrm{KH}} = 0.2718$ ($1/\bar{\chi}_{\mathrm{KH}} = 3.680$ at $K = 96$, $> 40\%$ above $1/\bar{\chi}_0 \approx 2.55$), $\bar{q}_{\mathrm{EA}}^{\mathrm{KH}} = 9.420$, $\bar{\Delta}_{\mathrm{DW}} = 0.9036$, and $\bar{\lambda}_{\min}^{\mathrm{KH}} = 0.4632$. Exact rescaling of the $t \to 0^+$ double-well boundary layer onto the universal Ising SK scaling solution (Pankov, arXiv:cond-mat/0512253; $\alpha_{\mathrm{SK}} = 0.301047$, $c_{\mathrm{SK}} = 0.453213$) yields the exact marginality identity
     $$\bar{c}_0 = \frac{\alpha_{\mathrm{SK}}\,\bar{\Delta}_{\mathrm{DW}}}{6\,\bar{\chi}_{\mathrm{KH}}} \approx 0.1668, \qquad \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} = \frac{2}{9}\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}} \approx 0.06045.$$
   - Because this asymptotic logarithmic slope ($\frac{2}{9}\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}} \approx 0.0605$) is small while $1 - C_{\mathrm{bulk}}^{\mathrm{KH}} \approx 0.96$, the gapped DIAG-RSB regime is **vastly broader** than indicated by coarse-$K$ discretizations: our $K$-refinement audit at $r = 1.5$ shows that negative values of $\Lambda_{\mathrm{edge}}$ at moderate $J/w = O(10\text{--}100)$ (e.g., $\Lambda = -1.029$ at $J = 2.60, K = 22$ without tail substepping) are a **finite-$K$ pseudogap-floor artifact** ($P_{\mathrm{full}}(0) > 0$) that flips sign to $\Lambda = +0.138$ ($K = 48$) and $+0.721$ (asymptotic $t^{-1/2}$ tail). In the continuum limit ($K \to \infty$), $\Lambda(J)$ stays positive throughout moderate $J/w$ (at $r = 1.5$: $\Lambda = +0.7706, +0.7213, +0.6714$ at $J/w = 17, 52, 100$) and crosses zero asymptotically only at an **exponentially large coupling ratio** $J_{\mathrm{GD},2}/w \sim e^{15.8 - (H_{\alpha+1} - 1)} \sim O(10^6\text{--}10^7)$ (for $\alpha = 0$), scaling with $\alpha$ as $e^{-(H_{\alpha+1} - 1)}$. For any fixed $J > \kappa_0/\bar{\chi}_0$ as $r \to 1^+$ ($w \to 0$), $\Lambda(J) \to -\infty$ once $r - 1$ becomes exponentially small, reconciling the homogeneous Kühn–Horstmann limit ($r = 1$) where $\Lambda = -\infty$ for all $J \ne \kappa_0/\bar{\chi}_0$.

## Claim

full solution

## Which open part

This resolves the entirety of **PC-004415** (*Location of the change in Hessian spectral edge inside the KHGPS glass phase*), which was left open in Pettinari, Lerner & Düring (arXiv:2611.27564, Sec. II A & Fig. 1, where the glass-phase $\Lambda = 0$ line was only conjectured to coincide with $J^2\chi = \kappa_{\min}$ and qualitatively sketched), and resolves four open analytical and numerical gaps remaining after the prior Physics Commons submission Issue #13611:
1. Proving the existence (and verifying numerically the uniqueness) of the self-organized fractional pseudogap $\theta_*(\alpha) > 0$ on $J^2\chi = \kappa_{\min}$ for $-1 < \alpha < 1/2$ and computing the resulting anomalous shift of the critical VDoS exponent $\mathcal{D}(\omega) \sim \omega^{1 + 2/\nu_{\mathrm{fRSB}}(\alpha)}$.
2. Extending the glass-phase equivalence $\Lambda = 0 \iff J^2\chi = \kappa_{\min}$ to $-1 < \alpha \le -1/2$ (refuting the claimed $\alpha > -1/2$ cutoff) and establishing the double non-monotonicity of $J_{\mathrm{end}}(\alpha, r)$ (minimum near $\alpha \approx -0.25$ at $r = 10$ and near $r^* \approx 3.0$ at $\alpha = 0$).
3. Determining the global phase diagram for $J^2\chi > \kappa_{\max}$ (spectral gap re-opening at $J_{\max}$, broad gapped DIAG-RSB regime, asymptotic $\alpha$-independent logarithmic slope $\frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} = \frac{2}{9}\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}}$ with $O(1)$ harmonic-number shift $H_{\alpha+1}$ governing the exponentially large asymptotic re-entrant transition $J_{\mathrm{GD},2}/w \sim 10^6\text{--}10^7$, and quantitative separation of the two distinct pure-quartic constants $1/\bar{\chi}_0 \approx 2.55$ vs $1/\bar{\chi}_{\mathrm{KH}} \approx 3.65\text{--}3.68$).
4. Eliminating the Crank–Nicolson Nyquist sawtooth bias in the full-RSB PDE solver via L-stable SDIRK2 + asymptotic power-law tail substepping, obtaining a two-sided continuum bracket $J_{\mathrm{end}}(0, r=10) = 0.16331 \pm 0.00016$, converged high-field branches ($h/h_{\mathrm{sp}} \in [0.50, 0.95]$), and converged $\alpha > 1/2$ corner slope jumps at $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$ via singularity-free $\theta/x$ RS quadrature.

## Derivation

### 1. Exact $T = 0$ Full-RSB Parisi–Fokker–Planck Equations and Spectral-Edge Resolvent

In a zero-temperature ground state $\mathbf{x}^*$, the Hessian $\mathcal{M}_{ij} = J_{ij} + a_i\delta_{ij}$ ($a_i = \kappa_i + \frac{1}{2}(x_i^*)^2$) has limiting Stieltjes transform $g(z) = \lim_{N\to\infty}\frac{1}{N}\mathrm{Tr}(z I - \mathcal{M})^{-1}$ obeying the deformed-Wigner (Pastur) equation (Bouchbinder et al., arXiv:2012.11558; Pettinari et al., arXiv:2611.27564):
$$z(\zeta) = \zeta + J^2 \int_{a_{\min}}^{a_{\max}} \frac{P(a)}{\zeta - a}\,da, \qquad \zeta \equiv z - J^2 g(z), \qquad \Lambda \equiv z'(a_{\min}) = 1 - J^2 \int_{a_{\min}}^{a_{\max}} \frac{P(a)}{(a - a_{\min})^2}\,da.$$
For $\Lambda < 0$, $z'(\zeta) = 0$ has a unique root $\zeta_* < a_{\min}$, yielding a square-root (GOE-like) spectral edge $\rho_{\mathcal{M}}(\lambda) \sim (\lambda - \lambda_{\min})^{1/2}$ with $\lambda_{\min} = z(\zeta_*)$. For $\Lambda > 0$, $z(\zeta)$ is strictly increasing on $(-\infty, a_{\min}]$, pinning the edge at $\zeta_* = a_{\min}$ with $\lambda_{\min} = z(a_{\min})$ and a DIAG-like tail inherited from $P(a)$. Because the zero-temperature susceptibility is $\chi = -g(0)$, setting $z = 0$ gives the exact identity $\zeta(0) = J^2\chi$ and $z(J^2\chi) = 0$ whenever $J^2\chi \le a_{\min}$.

Inside the $T \to 0$ full-RSB glass phase (Folena & Urbani, arXiv:2106.16221; restoring the factor of $2$ in the nonlinear Burgers drift of their Eq. (9) arising from $\partial_h[(f')^2] = 2 f' f''$, and correcting the sign in front of the double-well replicon term in their Eq. (12)), the Parisi order parameter is $q(\gamma)$ on $\gamma = \beta x \in [0, \gamma_{\max}]$ with $q_0 \le q \le q_{\mathrm{EA}}$, effective stiffness $m = \kappa - J^2\chi \in [m_{\min}, m_{\min} + w]$, and coupled backward-Burgers / forward-Fokker–Planck PDEs for $M_\kappa(q, y) = \partial_y\Phi_\kappa(q, y)$ and cavity-field density $P_\kappa(q, y)$:
$$\partial_q M_\kappa = -\frac{J^2}{2}\big[M_\kappa'' + 2\gamma(q) M_\kappa M_\kappa'\big], \qquad M_\kappa(q_{\mathrm{EA}}, y) = x^*(m, y), \tag{1}$$
$$\partial_q P_\kappa = +\frac{J^2}{2}\big[P_\kappa'' - 2\gamma(q)(M_\kappa P_\kappa)'\big], \qquad P_\kappa(q_0, y) = \mathcal{N}(h, J^2 q_0), \tag{2}$$
where $x^*(m, y) = \arg\min_x \left(\frac{1}{24}x^4 + \frac{m}{2}x^2 - y x\right)$. Stationarity yields
$$B(q) \equiv \mathbb{E}_\kappa\!\int P_\kappa(q, y)\,M_\kappa(q, y)^2\,dy = q \quad \forall\,q \in [q_0, q_{\mathrm{EA}}], \qquad \chi = \mathbb{E}_\kappa\!\int P_\kappa(q_{\mathrm{EA}}, y)\,\frac{dy}{m + \frac{1}{2}x^*(m, y)^2}. \tag{3}$$
Differentiating $B(q)$ twice along (1)–(2) via integration by parts gives the exact Sommers–Dupont identities:
$$B'(q) = J^2\,\mathbb{E}\big[(M_\kappa')^2\big] = 1 - \lambda_R(q), \qquad B''(q) = \frac{J^4}{2}\Big[2\gamma(q)\,\mathbb{E}\big[(M_\kappa')^3\big] - \mathbb{E}\big[(M_\kappa'')^2\big]\Big]. \tag{4}$$
On the continuous full-RSB band $q \in [q_0, q_{\mathrm{EA}}]$, $B(q) \equiv q$ enforces exact marginal stability $\lambda_R(q) \equiv 0$ and the explicit Parisi function
$$\gamma(q) = \frac{\mathbb{E}\big[(M_\kappa''(q, y))^2\big]}{2\,\mathbb{E}\big[(M_\kappa'(q, y))^3\big]}. \tag{5}$$

### 2. Theorem 1: Self-Organized Fractional Pseudogap on $J^2\chi = \kappa_{\min}$ and Complete $\alpha > -1$ Equivalence

Consider the boundary layer $t \equiv \frac{1}{2}J^2(q_{\mathrm{EA}} - q) \to 0^+$ right on $m_{\min} = 0$ ($J^2\chi = \kappa_{\min}$). Because $x^*(m, y) = m^{1/2}\hat{x}(y/m^{3/2})$ and $x^*(0, y) = (6y)^{1/3}$, diffusive smoothing $\partial_t M = M_{yy} + 2\gamma(t) M M_y$ acts on the natural similarity scales $y \sim t^{1/2}$, $m \sim t^{1/3}$, $M \sim t^{1/6}$. Defining $\mu = m t^{-1/3}$ and $z = y t^{-1/2}$:

- **Scaling of $\gamma(t)$ across $\alpha > -1$:** In the similarity variables, $(M_y)^3 = t^{-1}(\partial_z\mathcal{M})^3$, $(M_{yy})^2 = t^{-5/3}(\partial_{zz}\mathcal{M})^2$, and $m^\alpha dm\,dy = t^{(2\alpha+5)/6}\mu^\alpha d\mu\,dz$. At large $\mu \gg 1$ ($|z| \lesssim \mu^{3/2}$), $\int dz\,(M_y)^3 \sim \mu^{-3/2}$ and $\int dz\,(M_{yy})^2 \sim \mu^{-7/2}$.
  - For $\alpha > 1/2$: $\mathbb{E}[(M')^3] \to I_3(q_{\mathrm{EA}}) < \infty$ is UV-dominated while $\mathbb{E}[(M'')^2] \sim t^{(2\alpha - 5)/6}$ (for $1/2 < \alpha < 5/2$), so $\gamma(t) \sim C(\alpha)\,t^{-(5 - 2\alpha)/6}$. The dimensionless Fokker–Planck drift coupling $c(t) \equiv t^{2/3}\gamma(t) \sim t^{(2\alpha - 1)/6} \to 0$ is **irrelevant**, so $P_m(q_{\mathrm{EA}}, 0)$ stays strictly finite ($\theta_*(\alpha) = 0$) and $P(a) \sim (a - \kappa_{\min})^{\alpha + 3/2}$.
  - For $-1 < \alpha < 1/2$: **both** $\mathbb{E}[(M')^3]$ and $\mathbb{E}[(M'')^2]$ are IR-dominated by the boundary layer $\mu = O(1)$, so their ratio is **strictly marginal**:
    $$\gamma(t) \simeq c_*(\alpha)\,t^{-2/3} \qquad \Longleftrightarrow \qquad q_{\mathrm{EA}} - q(\gamma) \sim \gamma^{-3/2}. \tag{6}$$
    (At $\alpha = 1/2$, $\mathbb{E}[(M')^3]$ diverges logarithmically as $\ln(1/t)$, giving $c(t) \sim [\ln(1/t)]^{-1} \to 0$ and $\theta_*(1/2) = 0$.)

- **Exact 1D+1D boundary-layer reduction, existence proof, and numerical uniqueness:** Setting $\gamma(t) = c\,t^{-2/3}$ ($c > 0$), substitute $M(t, m, y) = t^{1/6}\mathcal{M}_c(\mu, z)$ and $P(t, m, y) = t^{\theta/2}\mathcal{P}_c(\mu, z)$. At $\mu = 0$ ($m = 0$), the coupled PDEs reduce to two exact 1D ODEs:
  $$\mathcal{M}_0'' + \left(\frac{z}{2} + 2c\mathcal{M}_0\right)\mathcal{M}_0' - \frac{1}{6}\mathcal{M}_0 = 0, \qquad \mathcal{M}_0(0) = 0, \quad \mathcal{M}_0(z) \sim (6z)^{1/3}, \tag{7}$$
  $$\Phi_0'' - \left(\frac{z}{2} + 2c\mathcal{M}_0\right)\Phi_0' + \left(\frac{\theta_0(c)}{2} - 2c\mathcal{M}_0'\right)\Phi_0 = 0, \qquad \Phi_0'(0) = 0, \quad \Phi_0(z) \sim z^{\theta_0(c)}. \tag{8}$$
  Multiplying (8) by the Sturm–Liouville weight $w(z) = \exp\!\left(-\frac{z^2}{4} - 2c\int_0^z \mathcal{M}_0(u)\,du\right)$ yields the self-adjoint eigenvalue problem $-\frac{1}{w}(w\Phi_0')' + 2c\mathcal{M}_0'\Phi_0 = \frac{\theta_0(c)}{2}\Phi_0$. Setting $\psi = \sqrt{w}\,\Phi_0$ transforms it to a 1D Schrödinger operator $-\psi'' + V_{\mathrm{eff}}(z; c)\psi = \frac{\theta_0(c)}{2}\psi$ with $V_{\mathrm{eff}}(z; c) = \frac{1}{4}(\frac{z}{2} + 2c\mathcal{M}_0)^2 - \frac{1}{4} + c\mathcal{M}_0'$. Since $\mathcal{M}_0(z) > 0$ and $\mathcal{M}_0'(z) > 0$ on $(0, \infty)$, $V_{\mathrm{eff}}(z; c) > V_{\mathrm{eff}}(z; 0) = \frac{z^2}{16} - \frac{1}{4}$ strictly for all $c > 0$, proving $\theta_0(c) > 0$ for all $c > 0$ with $\theta_0(0) = 0$ and exact analytical initial slope (integrating (8) against $e^{-z^2/4}$ at $O(c)$):
  $$\theta_0'(0) = \frac{4}{\sqrt{\pi}}\,6^{-2/3}\Gamma\!\left(\frac{1}{6}\right) = \frac{4\cdot 6^{1/3}\Gamma(7/6)}{\sqrt{\pi}} = 3.80439334\ldots \tag{9}$$
  Because $m$ enters Eqs. (1)–(2) only parametrically, exact scale invariance maps the entire 2D $(\mu, z)$ profile to a **single** 1D $m = 1$ PDE in $s = y/\sqrt{1+t}$ and $\sigma = \ln(1+t)$: $M_1(t, y) = (1+t)^{1/6}\tilde{M}(\sigma, s)$ and $P_1(t, y) = (1+t)^{\theta_0/2}\tilde{P}(\sigma, s)$ with $\tilde{M}(0, s) = x^*(1, s)$ and $\tilde{P}(\infty, s) = \Phi_0(s)$. Changing variables to $w = t^{1/3} = \mu^{-1}$, the Sommers–Dupont ratio (5) evaluates to
  $$R(c, \alpha) = \frac{\int_0^\infty w^{\frac{5 - 2\alpha - 3\theta_0(c)}{2} - 1}(1+w^3)^{\frac{3\theta_0(c) - 7}{6}} A_2(w)\,dw}{2\int_0^\infty w^{\frac{1 - 2\alpha - 3\theta_0(c)}{2} - 1}(1+w^3)^{\frac{3\theta_0(c) - 3}{6}} A_3(w)\,dw}, \tag{10}$$
  where $A_2 = \int_0^\infty \tilde{P}(\partial_{ss}\tilde{M})^2\,ds$ and $A_3 = \int_0^\infty \tilde{P}(\partial_s\tilde{M})^3\,ds$.
  - For $w \to \infty$ ($\mu \to 0$), both integrands scale as $w^{-(\alpha+2)}$, converging for every $\alpha > -1$ and recovering $R(c, -1^+) = A_2(\infty)/(2 A_3(\infty)) \equiv R_0(c)$ (where $A_3(\infty)$ itself diverges as $\theta_0(c) \uparrow 1$, at $c_{\mathrm{crit}}(-1^+) = 0.15250$).
  - For $w \to 0^+$ ($\mu \to \infty$), the denominator converges iff $3\theta_0(c) < 1 - 2\alpha$, i.e., $c < c_{\mathrm{crit}}(\alpha)$ where $\theta_0(c_{\mathrm{crit}}(\alpha)) = (1 - 2\alpha)/3 \in (0, 1)$.
  - **Existence (analytical) vs. uniqueness (numerical observation):** As $c \to 0^+$, $R(c, \alpha) \to R(0^+, \alpha) > 0$ so $R(c, \alpha) - c > 0$; as $c \uparrow c_{\mathrm{crit}}(\alpha)$, the denominator diverges while the numerator remains finite, so $R(c, \alpha) \to 0^+$ and $R(c, \alpha) - c \to -c_{\mathrm{crit}}(\alpha) < 0$. By continuity and the Intermediate Value Theorem, there **exists** at least one fixed point $c_*(\alpha) \in (0, c_{\mathrm{crit}}(\alpha))$ solving $R(c, \alpha) = c$ for every $\alpha \in (-1, 1/2)$. Note that $R(c, \alpha)$ is **not** decreasing in $c$ for $\alpha \lesssim 0$ (our numerical evaluation shows $\partial_c R > 0$ at small $c$, reaching $\partial_c R \approx +0.3635$ as $\alpha \to -1^+$, before turning downward near $c_{\mathrm{crit}}(\alpha)$), so the Intermediate Value Theorem alone establishes existence rather than uniqueness. We therefore state **uniqueness as a numerical observation** over all tested $\alpha \in \{-1^+, -0.90, -0.75, -0.60, -0.50, -0.25, 0.00, +0.25, +0.40\}$: a dense 30-point grid scan across $(0, c_{\mathrm{crit}}(\alpha))$ in `verify.py` Suite 2 verifies that $\max_c \partial_c R(c, \alpha) \le +0.3635 < 1$ in every case, so $g_\alpha(c) \equiv R(c, \alpha) - c$ is strictly decreasing ($\partial_c g_\alpha \le -0.6365 < 0$) and has exactly one zero crossing.

- **Consequence for $P(a)$, $\Lambda = 0$, and the critical VDoS:** Since $P(0, m, y) = m^{3\theta_*/2}\mathcal{F}(y/m^{3/2})$ with $\mathcal{F}(u) \sim u^{\theta_*}$ at large $u$, the cumulative distribution of $\tilde{a} = a - \kappa_{\min} = m + \frac{1}{2}x^*(m, y)^2$ scales as
  $$G(\tilde{a}) \propto \int_0^{\tilde{a}} m^\alpha dm \int_{|y| \lesssim (\tilde{a}-m)^{3/2}} P(0, m, y)\,dy \propto \tilde{a}^{\alpha + \frac{5}{2} + \frac{3}{2}\theta_*(\alpha)} \implies P(a) \sim (a - \kappa_{\min})^{\nu_{\mathrm{fRSB}}(\alpha)},$$
  with $\nu_{\mathrm{fRSB}}(\alpha) = \frac{3}{2} + \alpha + \frac{3}{2}\theta_*(\alpha)$. For $\alpha \ge -1/2$, $\nu_{\mathrm{fRSB}}(\alpha) > 1$ holds strictly analytically (from $\theta_*(\alpha) > 0$ on $[-1/2, 1/2)$ and $\nu_{\mathrm{fRSB}} = \frac{3}{2} + \alpha \ge 2$ for $\alpha \ge 1/2$); for $-1 < \alpha < -1/2$, numerically solving the reduced boundary-layer equations (7)–(10) gives $\theta_*(-1^+) = 0.39670$, so $\nu_{\mathrm{fRSB}}(-1^+) = 1.0951 > 1$, with $\nu_{\mathrm{fRSB}}(\alpha)$ increasing monotonically across $(-1, 1/2)$. Thus $(a - \kappa_{\min})^{-2}P(a) \sim (a - \kappa_{\min})^{\nu_{\mathrm{fRSB}} - 2}$ is **integrable at $a_{\min} = \kappa_{\min}$ for every $\alpha > -1$**:
  - For $J^2\chi < \kappa_{\min}$ ($m_{\min} > 0$): $a_{\min} = \kappa_{\min} > J^2\chi$, $\gamma_{\max} < \infty$, and $\Lambda < \lambda_R(q_{\mathrm{EA}}) = 0$ strictly (GOE-RSB).
  - At $J^2\chi = \kappa_{\min}$ ($m_{\min} = 0$): $a_{\min} = J^2\chi$ and integrability ($\nu_{\mathrm{fRSB}} > 1$) ensures $\Lambda = \lambda_R(q_{\mathrm{EA}}) = 0$ for **all** $\alpha > -1$. On this line, the Pastur resolvent gives $\rho_{\mathcal{M}}(\lambda) \sim \lambda^{1/\nu_{\mathrm{fRSB}}}$ and $\mathcal{D}(\omega) = 2\omega\rho_{\mathcal{M}}(\omega^2) \sim \omega^{1 + 2/\nu_{\mathrm{fRSB}}(\alpha)}$ (for $\alpha < 1/2$, where $1 < \nu_{\mathrm{fRSB}} < 2$; for $\alpha \ge 1/2$, $\nu_{\mathrm{fRSB}} \ge 2$ and $\mathcal{D}(\omega) \sim \omega^2$).
  - For $\kappa_{\min} < J^2\chi < \kappa_{\max}$ ($m_{\min} < 0 < m_{\max}$): double wells ($m < 0$) lift $a_{\min} = J^2\chi$ and contribute a strictly positive finite shock/TLS anomaly $\Delta_{\mathrm{DW}} > 0$ to $\lambda_R(q_{\mathrm{EA}}) = 1 - J^2 I_{2,\mathrm{intra}} - J^2\Delta_{\mathrm{DW}} = 0$, giving $\Lambda = 1 - J^2 I_{2,\mathrm{intra}} = J^2\Delta_{\mathrm{DW}} > 0$ (gapless $\omega^4$ DIAG-RSB).

### 3. Theorem 2: Zero-Field RS Instability, Exact Corner Slope Jump at $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$, and Finite Zero-Field Termination

**Zero-field RS instability $J_c(0)$ and its exact $\alpha \to -1^+$ limit:** At $h = 0$ in the RS phase ($m_{\min} \ge 0$), $\mathbb{Z}_2$ symmetry sets $x^* = 0$ and $q = 0$, so $V''_{\mathrm{eff}}(x^*) = m_{\min} + \delta\kappa$ with $\delta\kappa = \kappa - \kappa_{\min} \in [0, w]$. Defining $I_k(m_{\min}) \equiv \int_0^w \frac{\alpha+1}{w^{\alpha+1}} u^\alpha (m_{\min} + u)^{-k}\,du$, the continuous (GOE) RS–RSB threshold $\lambda_R = 1 - J^2 I_2(m_{\min}) = 0$ combined with $m_{\min} = \kappa_{\min} - J^2 I_1(m_{\min})$ reads (for $-1 < \alpha < \alpha_0(r)$):
$$m_{\min} + \frac{I_1(m_{\min})}{I_2(m_{\min})} = \kappa_{\min}, \qquad J_c(0) = \frac{1}{\sqrt{I_2(m_{\min})}}.$$
As $\alpha \to -1^+$, $P(\delta\kappa) \to \delta(\delta\kappa)$ weakly, so for any fixed $m_{\min} > 0$, $I_1(m_{\min}) \to m_{\min}^{-1}$ and $I_2(m_{\min}) \to m_{\min}^{-2}$. Substituting into the threshold equation gives $m_{\min} + m_{\min} = \kappa_{\min} \implies m_{\min} = \kappa_{\min}/2$, and hence
$$\lim_{\alpha \to -1^+} J_c(0) = \frac{\kappa_{\min}}{2} \qquad (= 0.05000 \text{ for } \kappa_{\min} = 0.1),$$
matching the exact Wigner semicircle instability $\kappa_{\min} - 2 J = 0$ of the homogeneous harmonic Hessian $\kappa_{\min} I + J_{\mathrm{GOE}}$. (For $\alpha \ge \alpha_0(r)$ with $r > 2$, $m_{\min} = 0$ is reached first while $\lambda_R \ge 0$, giving $J_c(0) = \sqrt{\frac{\alpha}{\alpha+1}\kappa_{\min} w}$.)

**Exact corner slope jump for $\alpha > 1/2$:** In the RS phase ($m_{\min} > 0$, $h > 0$), $x^*(m, H) \approx H/m$ near $H = 0$, so $P_{\mathrm{RS}}(a) \sim m_{\min} P_H(0)\,(a - \kappa_{\min})^{\alpha + 1/2}$:
- For $-1 < \alpha \le 1/2$, $\Lambda_{\mathrm{RS}} \equiv -\infty$ everywhere inside $m_{\min} > 0$; no RS $\Lambda = 0$ line exists. (For $-1 < \alpha \le -1/2$, $\lambda_R^{\mathrm{RS}} = -\infty$ even at $m_{\min} = 0$, so $h_{\mathrm{sp}} = \infty$ and the glass-phase $\Lambda = 0$ line never meets the RS–RSB line; it runs from $(J_{\mathrm{end}}, 0)$ up to $h \to \infty$ inside the glass phase.)
- For $\alpha \in (1/2, \alpha_0(r))$, differentiating $I_{2,\mathrm{edge}}^{\mathrm{RS}}(m_{\min}) = \mathbb{E}[(\delta\kappa + \frac{1}{2}x^*(m_{\min}+\delta\kappa, H)^2)^{-2}]$ with respect to $m_{\min}$ at $m_{\min} = 0^+$ yields a finite strictly positive derivative $C_2(\alpha) = \partial_{m_{\min}} I_{2,\mathrm{edge}}|_{0^+} > 0$ (diverging as $(\alpha - 1/2)^{-1}$ as $\alpha \to \frac{1}{2}^+$). Expanding $\Lambda_{\mathrm{RS}} = 0$ and $m_{\min} = -A_J\delta J + A_h\delta h$ ($A_J, A_h > 0$) around $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$ yields:
  $$m_{\min} \propto (h - h_{\mathrm{sp}})^1, \qquad \left.\frac{dJ}{dh}\right|_{\mathrm{RS},\Lambda=0} = \frac{J_{\mathrm{sp}}^2 C_2 A_h - \partial_h\Lambda|_0}{J_{\mathrm{sp}}^2 C_2 A_J + \partial_J\Lambda|_0} \;<\; \frac{A_h}{A_J} = \left.\frac{dJ}{dh}\right|_{m_{\min}=0}^{\mathrm{RS}},$$
  creating a sharp slope discontinuity (corner) at $(J_{\mathrm{sp}}, h_{\mathrm{sp}})$. To evaluate all RS integrals without $m \to 0$ or $\delta\kappa \to 0$ quadrature bias, we change variables via $H = m x + x^3/6$ ($dH = (m + x^2/2)dx$), mapping $\chi$ and $q$ to non-singular $x$-integrals and $I_2$, $I_{2,\mathrm{edge}}$ to non-singular angular integrals via $x = \sqrt{2m}\tan\theta$ and $x = \sqrt{2\delta\kappa}\tan\phi$, and eliminate Picard slowing by solving $\sigma^2 = (\kappa_{\min} - m_{\min})\,q(h,\sigma)/\chi(h,\sigma)$ via 1D Brent root finding in $\ln\sigma$.

**Finite zero-field termination & double non-monotonicity:** Exact rescaling $(x, y, m, J, h, q, \chi, \gamma) = (s^{1/2}\hat{x}, s^{3/2}\hat{y}, s\hat{m}, s\hat{J}, s^{3/2}\hat{h}, s\hat{q}, s^{-1}\hat{\chi}, s^{-2}\hat{\gamma})$ leaves (1)–(3) strictly invariant. Choosing $s = w = \kappa_{\max} - \kappa_{\min}$ maps $m \in [0, w]$ onto $\hat{m} \in [0, 1]$, reducing all transition lines to level sets $\mathcal{S}_\alpha(J/w, h/w^{3/2}) = (r - 1)^{-1}$. At $h = 0$:
- At $J = J_c(0)$ ($\alpha < \alpha_0$), $J^2\chi < \kappa_{\min}$; at large $J \gg \kappa_{\max}$, $J^2\chi \sim \bar{\chi}_{\mathrm{KH}} J \to \infty$ linearly. By continuity, there exists a finite zero-field endpoint $J_{\mathrm{end}}(\alpha, r) > J_c(0)$.
- As $r \to 1^+$ (homogeneous limit $w \to 0$) **or** as $\alpha \to -1^+$ (stiffness density concentrating at $\kappa_{\min}$), the support $m \in [0, w]$ collapses onto $m \equiv 0$, mapping the transition point directly onto the **pure-quartic $m \equiv 0$ problem** ($J = 1, h = 0, m \equiv 0$):
  $$\lim_{r \to 1^+} \frac{J_{\mathrm{end}}(\alpha, r)}{\kappa_{\min}} = \lim_{\alpha \to -1^+} \frac{J_{\mathrm{end}}(\alpha, r)}{\kappa_{\min}} = \frac{1}{\bar{\chi}_0} \in [2.410, 2.603] \quad (\text{extrapolated } \approx 2.55).$$
  Because $J_{\mathrm{end}}(0, r)/\kappa_{\min} \sim \sqrt{r/\ln r} \to \infty$ as $r \to \infty$ and drops to $1.3027$ at $r = 3.0$, $J_{\mathrm{end}}/\kappa_{\min}$ is non-monotonic in $r$. Likewise, at $r = 10$, because $J_{\mathrm{end}}(\alpha_0)/\kappa_{\min} = 2.1828$, $J_{\mathrm{end}}(0)/\kappa_{\min} = 1.6331 \pm 0.0016$, and $J_{\mathrm{end}}(-1^+)/\kappa_{\min} \approx 2.55$, $J_{\mathrm{end}}(\alpha, r)$ is **strictly non-monotonic in $\alpha$** (with a global minimum $1.6053\,\kappa_{\min}$ near $\alpha \approx -0.25$).

### 4. Theorem 3: Global Double-Well Phase Diagram for $J^2\chi > \kappa_{\max}$

When $J > J_{\max}(h)$ so that $S \equiv J^2\chi > \kappa_{\max}$, **every** oscillator has $m = \kappa - S < 0$ (double well). At $y = 0^\pm$, the global minimum jumps to $x^*(m, 0^\pm) = \pm\sqrt{6|m|}$, so the minimum diagonal stiffness is attained at $\kappa = \kappa_{\max}, y = 0^\pm$:
$$a_{\min} = \kappa_{\max} + \frac{1}{2}\big(6(S - \kappa_{\max})\big) = 3 J^2\chi - 2\kappa_{\max} \;>\; J^2\chi. \tag{11}$$
1. **Immediate spectral gap re-opening at $J_{\max}(h)$:** Because $z(S) = 0$ and $z'(S) = 1 - J^2 I_{2,\mathrm{intra}} = J^2\Delta_{\mathrm{DW}} > 0$ while $a_{\min} > S$, the Pastur function $z(\zeta)$ strictly increases to the right of $\zeta = S$, forcing $\lambda_{\min} = \max_{\zeta \in [S, a_{\min}]} z(\zeta) > 0$ strictly for **all** $J > J_{\max}(h)$.
2. **Gapped DIAG-RSB regime ($J_{\max} < J < J_{\mathrm{GD},2}$):** Writing $\delta\kappa \equiv \kappa_{\max} - \kappa \in [0, w]$, the bare stiffness density is $P_\delta(\delta\kappa) = \frac{\alpha+1}{w}(1 - \delta\kappa/w)^\alpha$ with $\int_0^w P_\delta(\delta\kappa)\,d(\delta\kappa) = 1$. Expanding $x^*(m, y) = \operatorname{sgn}(y)(\sqrt{6|m|} + |y|/(2|m|) + \dots)$ gives
   $$a(\kappa, y) - a_{\min} = 2\,\delta\kappa + b(\kappa)\,|y| + O(y^2/|m|^2), \qquad b(\kappa) = \sqrt{\frac{3}{2(S - \kappa)}}.$$
   At $h = 0$, the double-well cavity-field density (full-line normalized: $\int_{-\infty}^\infty P_\kappa(q_{\mathrm{EA}}, y)\,dy = 1$) has a universal linear pseudogap $P_\kappa(q_{\mathrm{EA}}, y) \simeq c_\kappa|y|$. For $\epsilon = a - a_{\min} \ll w$, only $\delta\kappa \in [0, \epsilon/2]$ contributes, where $P_\delta(\delta\kappa) \simeq (\alpha + 1)/w$:
   $$G(\epsilon) \simeq 2 \int_0^{\epsilon/2} \frac{\alpha+1}{w}\,d(\delta\kappa) \int_0^{(\epsilon - 2\delta\kappa)/b} c_{\kappa_{\max}} y\,dy = \frac{\alpha+1}{6 w}\,\frac{c_{\kappa_{\max}}}{b^2}\,\epsilon^3 \implies P(a) \sim (a - a_{\min})^2 \qquad (\epsilon \ll w,\; \forall\,r > 1,\; \alpha > -1). \tag{12}$$
   Because $(a - a_{\min})^2 / (a - a_{\min})^2 = O(1)$ is integrable at $a_{\min}$, $\Lambda = z'(a_{\min})$ stays finite and strictly positive just above $J_{\max}$ (continuously joining $\Lambda(J_{\max}) = J_{\max}^2\Delta_{\mathrm{DW}} > 0$). Thus the system enters a **gapped DIAG-RSB** phase with $\rho_{\mathcal{M}}(\lambda) \sim (\lambda - \lambda_{\min})^2$.
3. **Exact matched-asymptotic narrow-width expansion ($J \gg \kappa_{\max}$, $J/w \to \infty$) and exact SK boundary-layer identity:** For $J \gg \kappa_{\max}$, rescaling $(x, y, m, \chi) = (J^{1/2}\bar{x}, J^{3/2}\bar{y}, J\bar{m}, J^{-1}\bar{\chi})$ maps the bulk to the **pure-quartic double-well SK model** ($\kappa \equiv 0, J = 1, h = 0$) with universal constants $\bar{\chi}_{\mathrm{KH}}$ ($S \simeq \bar{\chi}_{\mathrm{KH}} J$, $b \simeq \sqrt{3/(2\bar{\chi}_{\mathrm{KH}} J)}$ uniformly across $\delta\kappa \in [0, w]$), $\bar{q}_{\mathrm{EA}}^{\mathrm{KH}}$, $\bar{\Delta}_{\mathrm{DW}}$, $\bar{\lambda}_{\min}^{\mathrm{KH}}$, and full-line linear pseudogap $P_\kappa(q_{\mathrm{EA}}, y) \simeq \bar{c}_0 J^{-3}|y|$ for $|y| \ll J^{3/2}$.
   - **Why $(\alpha + 1)$ does NOT multiply $\ln(J/w)$:** For $w \ll \epsilon = a - a_{\min} \ll J$, the **entire normalized** distribution $P_\delta(\delta\kappa)$ contributes:
     $$G(\epsilon) \simeq 2 \int_0^w P_\delta(\delta\kappa)\,d(\delta\kappa)\int_0^{(\epsilon - 2\delta\kappa)/b} \bar{c}_0 J^{-3} y\,dy = \frac{2}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} J^{-2}\big[\epsilon^2 - 4\langle\delta\kappa\rangle\epsilon + 4\langle(\delta\kappa)^2\rangle\big],$$
     so $P(a) \simeq \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} J^{-2}(a - a_{\min})$ independent of $\alpha$, whose $da/(a - a_{\min})^2$ integral produces $\frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}\ln(J/w)$ without any $(\alpha + 1)$ factor.
   - **Exact inner–outer matching (including the exact $O(1)$ $\alpha$-dependence):** Splitting the $y$-integral at an intermediate cutoff $y_* = J^{3/2}\bar{y}_*$ with $w/b \ll y_* \ll J^{3/2}$, the inner region $0 < y < y_*$ evaluates explicitly at each fixed $\delta\kappa > 0$ to
     $$\int_0^{y_*} \frac{y\,dy}{(2\delta\kappa + b y)^2} = \frac{1}{b^2}\left[\ln\!\left(\frac{b y_*}{2\delta\kappa}\right) - 1 + O\!\left(\frac{w}{b y_*}\right)\right].$$
     Using $2 J^2 (\bar{c}_0 J^{-3}) / b^2 = \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}$, setting $\delta\kappa = w u$ with $P_u(u) = (\alpha+1)(1-u)^\alpha$, and using $\int_0^1 P_u(u)\,du = 1$ together with the Beta-derivative identity $-\int_0^1 (\alpha+1)(1-u)^\alpha \ln u\,du = \psi(\alpha + 2) + \gamma_E \equiv H_{\alpha+1}$, the inner integral yields
     $$\mathcal{I}_{< y_*}(J) = \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}\left[\ln\!\left(\frac{J}{w}\right) + \ln\bar{y}_* + H_{\alpha+1} - 1 + \ln\!\left(\frac{1}{2}\sqrt{\frac{3}{2\bar{\chi}_{\mathrm{KH}}}}\right)\right] + o(1).$$
     Adding the outer bulk integral $\mathcal{I}_{> y_*}(J) = 2\int_{\bar{y}_*}^\infty \bar{P}(\bar{y})/(\bar{a}(\bar{y}) - \bar{a}(0))^2\,d\bar{y} = -\frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}\ln\bar{y}_* + C_{\mathrm{bulk}}^{\mathrm{KH}} + o(1)$ cancels $\ln\bar{y}_*$ identically and yields the exact narrow-width asymptotic expansion
     $$J^2 \int_{a_{\min}}^{a_{\max}} \frac{P(a)}{(a - a_{\min})^2}\,da = \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}\left[\ln\!\left(\frac{J}{w}\right) + H_{\alpha+1} - 1 + \ln\!\left(\frac{1}{2}\sqrt{\frac{3}{2\bar{\chi}_{\mathrm{KH}}}}\right)\right] + C_{\mathrm{bulk}}^{\mathrm{KH}} + o(1) \longrightarrow +\infty. \tag{13}$$
   - **Exact Pankov SK boundary-layer identity for $\bar{c}_0$ and asymptotic location of $J_{\mathrm{GD},2}$:** In the pure-quartic double-well SK bulk ($\kappa \equiv 0, J = 1$), the $t \to 0^+$ jump $M(q_{\mathrm{EA}}, 0^\pm) = \pm x_0$ with $x_0 = \sqrt{6\bar{\chi}_{\mathrm{KH}}}$ maps the boundary layer $y \sim \sqrt{t}$ onto the universal Ising SK scaling solution (Pankov, arXiv:cond-mat/0512253) via $M(t, y) = x_0 F(y/\sqrt{t})$, $P_{\mathrm{full}}(t, y) = \bar{c}_0\sqrt{t}\,\Phi(y/\sqrt{t})$ ($\Phi(z) \sim |z|$), and $\gamma(t) = (c_{\mathrm{SK}}/x_0)t^{-1/2}$. Evaluating the double-well contribution to marginal stability $\lambda_R(t \to 0^+) = 1 - I_{2,\mathrm{intra}} - \bar{\Delta}_{\mathrm{DW}} = 0$ gives
     $$\bar{\Delta}_{\mathrm{DW}} = 2\int_0^\infty (\bar{c}_0\sqrt{t}\,\Phi(z))\left(\frac{x_0}{\sqrt{t}} F'(z)\right)^2\sqrt{t}\,dz = \frac{\bar{c}_0 x_0^2}{\alpha_{\mathrm{SK}}} = \frac{6\bar{\chi}_{\mathrm{KH}}\bar{c}_0}{\alpha_{\mathrm{SK}}} \implies \bar{c}_0 = \frac{\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}}}{6\bar{\chi}_{\mathrm{KH}}}, \qquad \frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} = \frac{2}{9}\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}}, \tag{14}$$
     where $\alpha_{\mathrm{SK}} = 0.301047$ ($c_{\mathrm{SK}} = 0.453213$) is the exact Ising SK pseudogap slope. With $\bar{\chi}_{\mathrm{KH}} = 0.2718$ and $\bar{\Delta}_{\mathrm{DW}} = 0.9036$ ($K = 96$), Eq. (14) yields $\bar{c}_0 = 0.1668$ and $\frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}} = 0.06045$. Setting $\Lambda = 0$ in Eq. (13) with $C_{\mathrm{bulk}}^{\mathrm{KH}} \approx 0.037$ predicts $\ln(J_{\mathrm{GD},2}/w) \approx 15.8 - (H_{\alpha+1} - 1)$, i.e., a finite but exponentially large re-entrant gapped DIAG $\to$ GOE coupling $J_{\mathrm{GD},2}/w \sim O(10^6\text{--}10^7)$ at $\alpha = 0$ (shifting by the $O(1)$ factor $e^{-(H_{\alpha+1} - 1)}$ with $\alpha$). As $r \to 1^+$ ($w \to 0$) at any fixed $J > \kappa_0/\bar{\chi}_0$, $\Lambda(J)$ becomes negative once $r - 1$ is exponentially small, collapsing the gapped DIAG-RSB strip onto the homogeneous limit $J_{\mathrm{end}}^{\mathrm{hom}} = \kappa_0/\bar{\chi}_0$.

### 5. Quantitative Numerical Results

#### Table 1 — 2D Self-Similar Pseudogap Exponents on $J^2\chi = \kappa_{\min}$ and Dense Monotonicity Scan of $R(c, \alpha) - c$

| $\alpha$ | $c_*(\alpha)$ (coarse) | $c_*(\alpha)$ (fine) | $\theta_*(\alpha)$ (fine) | $\nu_{\mathrm{RS}}$ | $\nu_{\mathrm{fRSB}}(\alpha)$ | Critical $\mathcal{D}(\omega)$ on $\Lambda=0$ | $\max_c \partial_c R$ | $\max_c \partial_c(R-c)$ | Crossings |
|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| $-1^+$ | $0.07931$ | $0.07935$ | $0.39670$ | $0.500$ | $1.0951$ | $\omega^{2.8264}$ | $+0.3635$ | $-0.6365$ | $1$ |
| $-0.90$ | $0.07338$ | $0.07353$ | $0.36005$ | $0.600$ | $1.1401$ | $\omega^{2.7543}$ | $+0.3004$ | $-0.6996$ | $1$ |
| $-0.75$ | $0.06451$ | $0.06476$ | $0.30735$ | $0.750$ | $1.2110$ | $\omega^{2.6515}$ | $+0.2535$ | $-0.7465$ | $1$ |
| $-0.60$ | $0.05582$ | $0.05610$ | $0.25827$ | $0.900$ | $1.2874$ | $\omega^{2.5535}$ | $+0.2164$ | $-0.7836$ | $1$ |
| $-0.50$ | $0.05015$ | $0.05042$ | $0.22757$ | $1.000$ | $1.3414$ | $\omega^{2.4910}$ | $+0.1930$ | $-0.8070$ | $1$ |
| $-0.25$ | $0.03638$ | $0.03660$ | $0.15749$ | $1.250$ | $1.4862$ | $\omega^{2.3457}$ | $+0.1246$ | $-0.8754$ | $1$ |
| $0.00$ | $0.02329$ | $0.02343$ | $0.09637$ | $1.500$ | $1.6446$ | $\omega^{2.2161}$ (RS: $\omega^{7/3}$) | $+0.0265$ | $-0.9735$ | $1$ |
| $+0.25$ | $0.01107$ | $0.01112$ | $0.04390$ | $1.750$ | $1.8159$ | $\omega^{2.1014}$ | $-0.1238$ | $-1.1238$ | $1$ |
| $+0.40$ | $0.00427$ | $0.00428$ | $0.01653$ | $1.900$ | $1.9248$ | $\omega^{2.0391}$ | $-0.2586$ | $-1.2586$ | $1$ |
| $\ge 0.50$ | $0$ | $0$ | $0$ | $\frac{3}{2}+\alpha$ | $\frac{3}{2}+\alpha \ge 2$ | $\omega^{2}$ | — | — | — |

*Coarse grid: $N_s = 240, K_u = 120, S_{\max} = 18, u_{\max} = 3.8$; fine grid: $N_s = 360, K_u = 200, S_{\max} = 22, u_{\max} = 4.4$. Dense uniqueness scan: 30 points on $c \in [0.002, 0.148]$ ($c_{\mathrm{crit}}(-1^+) = 0.15250$).*

#### Table 2 — Non-Monotonic Zero-Field Endpoint $J_{\mathrm{end}}(\alpha, r=10)$ ($\kappa_{\min} = 0.1, \kappa_{\max} = 1.0$; $K = 36, N_{y/2} = 160, N_m = 32$, power-law tail)

| $\alpha$ | $J_c(0)$ (RS) | $J_{\mathrm{end}}$ (full-RSB) | $J_{\mathrm{end}}/\kappa_{\min}$ | $J_{\mathrm{sp}}$ (RS) | $h_{\mathrm{sp}}$ (RS) | $q_{\mathrm{EA}}(h=0)$ | $\lambda_R(K/2)$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| $-1^+$ | $0.05000$ ($\kappa_{\min}/2$) | $[0.241, 0.260]$* | $[2.41, 2.60]$* | $\infty$ | $\infty$ | — | $0$ |
| $-0.90$ | $0.05759$ | $0.22773$ | $2.2773$ | $\infty$ | $\infty$ | $1.269$ | $+0.0001$ |
| $-0.75$ | $0.06976$ | $0.19283$ | $1.9283$ | $\infty$ | $\infty$ | $6.568\times 10^{-1}$ | $+0.0002$ |
| $-0.60$ | $0.08268$ | $0.17417$ | $1.7417$ | $\infty$ | $\infty$ | $3.353\times 10^{-1}$ | $+0.0002$ |
| $-0.50$ | $0.09159$ | $0.16710$ | $1.6710$ | $\infty$ | $\infty$ | $2.117\times 10^{-1}$ | $+0.0003$ |
| $-0.35$ | $0.10522$ | $0.16167$ | $1.6167$ | $0.20220$ | $1.544\times 10^{-1}$ | $1.035\times 10^{-1}$ | $+0.0003$ |
| $-0.25$ | $0.11439$ | **$0.16053$** | **$1.6053$** | $0.17955$ | $7.049\times 10^{-2}$ | $6.280\times 10^{-2}$ | $+0.0003$ |
| $-0.10$ | $0.12811$ | $0.16149$ | $1.6149$ | $0.16887$ | $2.952\times 10^{-2}$ | $2.831\times 10^{-2}$ | $+0.0003$ |
| $0.00$ | $0.13714$ | $0.16350$ ($0.16331 \pm 0.00016$†) | $1.6350$ ($1.6331$†) | $0.16762$ | $1.783\times 10^{-2}$ | $1.595\times 10^{-2}$ | $+0.0003$ |
| $+0.15$ | $0.15039$ | $0.16811$ | $1.6811$ | $0.16985$ | $8.593\times 10^{-3}$ | $6.175\times 10^{-3}$ | $+0.0003$ |
| $+0.30$ | $0.16316$ | $0.17422$ | $1.7422$ | $0.17493$ | $4.006\times 10^{-3}$ | $2.046\times 10^{-3}$ | $+0.0003$ |
| $+0.60$ | $0.18667$ | $0.18952$ | $1.8952$ | $0.18960$ | $5.679\times 10^{-4}$ | $9.001\times 10^{-5}$ | $+0.0003$ |
| $+0.90$ | $0.20656$ | $0.20669$ | $2.0669$ | $0.20669$ | $9.299\times 10^{-6}$ | $7.035\times 10^{-8}$ | $+0.0004$ |
| $+1.125$ | $0.21828$ | $0.21828$ | $2.1828$ | $0.21828$ | $0$ | $0$ | $0$ |

*\*$\alpha \to -1^+$ limit from two-sided $K = 40 \to 90$ pure-quartic $m \equiv 0$ bracket: midpoint tail (coming up) $2.327 \to 2.373 \to 2.410$ ($c(K-1) = 0.07949$), exact-$c$ tail (coming down) $2.617 \to 2.610 \to 2.603$, bracketing $1/\bar{\chi}_0 \in [2.410, 2.603]$ (extrapolated $\approx 2.55$). For $J_c(0)$, $\alpha = -0.990 \to 0.050738$, $\alpha = -0.999 \to 0.050075 \to \kappa_{\min}/2 = 0.050000$.*
*†Two-sided continuum bracket at $\alpha = 0, r = 10$: midpoint tail (coming up) $0.163026$ ($K=24$) $\to 0.163089$ ($K=36$) $\to 0.163123$ ($K=48$) $\to 0.163151$ ($K=64$, $\lambda_R(K) = -0.0221$); asymptotic power-law tail (`exact-tail`, coming down) $0.163579$ ($K=24$) $\to 0.163505$ ($K=36$) $\to 0.163466$ ($K=48$, $\lambda_R(K) = +0.0017$), giving $J_{\mathrm{end}} = 0.16331 \pm 0.00016$.*

#### Table 3 — Converged Finite-Field Glass-Phase Curves $(J_{\mathrm{GD}}(h), h)$ at $r = 10$ ($\kappa_{\min} = 0.1, \kappa_{\max} = 1.0$; $K = 28, N_{y/2} = 120, N_m = 28$)

- **$\alpha = 0.60$** ($J_{\mathrm{sp}} = 0.1896015$, $h_{\mathrm{sp}} = 5.6786\times 10^{-4}$, $q_{\mathrm{sp}} = 1.0240\times 10^{-4}$):
  - $h/h_{\mathrm{sp}} = 0.00$: $J_{\mathrm{GD}} = 0.189519$, $q_0 = 0$, $q_{\mathrm{EA}} = 9.027\times 10^{-5}$, $\lambda_R = +0.0005$
  - $h/h_{\mathrm{sp}} = 0.50$: $J_c = 0.188559 < J_{\mathrm{RS},m=0} = 0.189156 < J_{\mathrm{GD}} = 0.189529$, $q_0 = 7.820\times 10^{-5}$, $q_{\mathrm{EA}} = 9.258\times 10^{-5}$, $\lambda_R = +0.0006$
  - $h/h_{\mathrm{sp}} = 0.70$: $J_c = 0.189035 < J_{\mathrm{RS},m=0} = 0.189325 < J_{\mathrm{GD}} = 0.189546$, $q_0 = 9.099\times 10^{-5}$, $q_{\mathrm{EA}} = 9.531\times 10^{-5}$, $\lambda_R = +0.0006$
  - $h/h_{\mathrm{sp}} = 0.80$: $J_c = 0.189244 < J_{\mathrm{RS},m=0} = 0.189416 < J_{\mathrm{GD}} = 0.189558$, $q_0 = 9.556\times 10^{-5}$, $q_{\mathrm{EA}} = 9.719\times 10^{-5}$, $\lambda_R = +0.0006$
  - $h/h_{\mathrm{sp}} = 0.85$: $J_c = 0.189342 < J_{\mathrm{RS},m=0} = 0.189462 < J_{\mathrm{GD}} = 0.189565$, $q_0 = 9.743\times 10^{-5}$, $q_{\mathrm{EA}} = 9.822\times 10^{-5}$, $\lambda_R = +0.0006$
  - $h/h_{\mathrm{sp}} = 0.90$: $J_c = 0.189435 < J_{\mathrm{RS},m=0} = 0.189508 < J_{\mathrm{GD}} = 0.189573$, $q_0 = 9.913\times 10^{-5}$, $q_{\mathrm{EA}} = 9.941\times 10^{-5}$, $\lambda_R = +0.0005$
  - $h/h_{\mathrm{sp}} = 0.95$: $J_c = 0.189522 < J_{\mathrm{RS},m=0} = 0.189555 < J_{\mathrm{GD}} = 0.189600$, $q_0 = 1.016\times 10^{-4}$, $q_{\mathrm{EA}} = 1.017\times 10^{-4}$, $\lambda_R = +0.0027$
- **$\alpha = 0.00$** ($J_{\mathrm{sp}} = 0.1676196$, $h_{\mathrm{sp}} = 1.7827\times 10^{-2}$, $q_{\mathrm{sp}} = 2.4090\times 10^{-2}$):
  - $h/h_{\mathrm{sp}} = 0.00$: $J_{\mathrm{GD}} = 0.163554$, $q_0 = 0$, $q_{\mathrm{EA}} = 1.602\times 10^{-2}$, $\lambda_R = +0.0004$
  - $h/h_{\mathrm{sp}} = 0.10$: $J_c = 0.145012 < J_{\mathrm{RS},m=0} = 0.155286 < J_{\mathrm{GD}} = 0.163551$, $q_0 = 6.767\times 10^{-3}$, $q_{\mathrm{EA}} = 1.604\times 10^{-2}$, $\lambda_R = +0.0009$
  - $h/h_{\mathrm{sp}} = 0.20$: $J_c = 0.149572 < J_{\mathrm{RS},m=0} = 0.156337 < J_{\mathrm{GD}} = 0.163581$, $q_0 = 1.046\times 10^{-2}$, $q_{\mathrm{EA}} = 1.615\times 10^{-2}$, $\lambda_R = +0.0008$
  - $h/h_{\mathrm{sp}} = 0.30$: $J_c = 0.153155 < J_{\mathrm{RS},m=0} = 0.157722 < J_{\mathrm{GD}} = 0.163677$, $q_0 = 1.307\times 10^{-2}$, $q_{\mathrm{EA}} = 1.639\times 10^{-2}$, $\lambda_R = +0.0010$
  - $h/h_{\mathrm{sp}} = 0.50$: $J_c = 0.158733 < J_{\mathrm{RS},m=0} = 0.160743 < J_{\mathrm{GD}} = 0.164257$, $q_0 = 1.671\times 10^{-2}$, $q_{\mathrm{EA}} = 1.753\times 10^{-2}$, $\lambda_R = +0.0016$
  - $h/h_{\mathrm{sp}} = 0.70$: $J_c = 0.162980 < J_{\mathrm{RS},m=0} = 0.163657 < J_{\mathrm{GD}} = 0.164738$, $q_0 = 1.893\times 10^{-2}$, $q_{\mathrm{EA}} = 1.897\times 10^{-2}$, $\lambda_R = +0.0011$
- **$\alpha = -0.60$** (new regime, $h_{\mathrm{sp}} = \infty$):
  - $h = 0.00$: $J_{\mathrm{GD}} = 0.174518$, $q_0 = 0$, $q_{\mathrm{EA}} = 3.380\times 10^{-1}$, $\lambda_R = +0.0003$
  - $h = 0.01$: $J_c = 0.105600 < J_{\mathrm{RS},m=0} = 0.127748 < J_{\mathrm{GD}} = 0.174492$, $q_0 = 1.196\times 10^{-1}$, $q_{\mathrm{EA}} = 3.377\times 10^{-1}$, $\lambda_R = +0.0007$
  - $h = 0.03$: $J_c = 0.126815 < J_{\mathrm{RS},m=0} = 0.138242 < J_{\mathrm{GD}} = 0.175019$, $q_0 = 2.335\times 10^{-1}$, $q_{\mathrm{EA}} = 3.421\times 10^{-1}$, $\lambda_R = +0.0013$

*(By $\mathbb{Z}_2$ symmetry, $J_{\mathrm{GD}}(h) - J_{\mathrm{GD}}(0) = O(h^2)$ at small $h$; the $3\times 10^{-6}$ to $2.6\times 10^{-5}$ offset between $h = 0$ and the smallest $h > 0$ point at $\alpha = 0.00, -0.60$ reflects the shrinking tail interval $q_{\mathrm{EA}} - q_0$ at fixed $K = 28$, well inside the $O(10^{-4})$ $K$-discretization width.)*

#### Table 4 — Stiffness-Interval Diagram ($h = 0, \alpha = 0, \kappa_{\min} = 0.1$; $J_{\mathrm{GD},1}$ at $K = 32, N_{y/2} = 140, N_m = 32$; $J_{\max}$ at $K = 40, N_{y/2} = 180, N_m = 24$) and $K$-Refinement Audit of Gapped DIAG-RSB

| $r = \kappa_{\max}/\kappa_{\min}$ | $J_{\mathrm{GD},1}/\kappa_{\min}$ ($J^2\chi = \kappa_{\min}$) | $J_{\max}/\kappa_{\min}$ ($J^2\chi = \kappa_{\max}$, gap opens) | $q_{\mathrm{EA}}$ at $J_{\mathrm{GD},1}$ | $\lambda_R(K/2)$ at $J_{\mathrm{GD},1}$ | Continuum $J_{\mathrm{GD},2}$ from Eq. (13)–(14) |
|---:|---:|---:|---:|---:|---|
| $1.0^+$ | $[2.410, 2.603]$ ($\approx 2.55$) | $\to J_{\mathrm{GD},1}$ | — | $0$ | collapses onto $1/\bar{\chi}_0$ as $r \to 1^+$ |
| $1.2$ | $2.2248$ | $3.3156$ | $1.465$ | $-0.0002$ | asymptotic $J_{\mathrm{GD},2}/w \sim O(10^6\text{--}10^7)$ |
| $1.5$ | $1.8262$ | $4.3772$ | $1.006$ | $-0.0001$ | asymptotic $J_{\mathrm{GD},2}/w \sim O(10^6\text{--}10^7)$* |
| $2.0$ | $1.5063$ | $6.0734$ | $5.889\times 10^{-1}$ | $-0.0000$ | asymptotic $J_{\mathrm{GD},2}/w \sim O(10^6\text{--}10^7)$ |
| $3.0$ | **$1.3027$** | — | $2.299\times 10^{-1}$ | $+0.0002$ | — |
| $5.0$ | $1.3442$ | — | $6.620\times 10^{-2}$ | $+0.0003$ | — |
| $10.0$ | $1.6353$ | — | $1.598\times 10^{-2}$ | $+0.0003$ | — |
| $20.0$ | $2.0903$ | — | $4.825\times 10^{-3}$ | $+0.0003$ | — |
| $50.0$ | $2.9774$ | — | $1.187\times 10^{-3}$ | $+0.0003$ | — |

*\*Direct $K$-refinement audit at $r = 1.5$ ($\kappa_{\min} = 0.1, \kappa_{\max} = 0.15, w = 0.05$): at $J = 2.60$ ($J/w = 52$), a coarse constant-$g$ tail gives $\Lambda_{\mathrm{edge}} = -1.02924$ at $K = 22$ due to the finite-$K$ pseudogap floor $P_{\mathrm{full}}(0) > 0$, flipping sign to $+0.13767$ at $K = 48$ and $+0.72125$ with asymptotic $t^{-1/2}$ tail substepping (`exact-SK-tail`, $K = 48, p_q = 3.0$). Across $J = 0.85, 2.60, 5.00$ ($J/w = 17, 52, 100$) with asymptotic $t^{-1/2}$ tail substepping, the system remains strictly in the gapped DIAG-RSB phase with $(\lambda_{\mathrm{gap}}, \Lambda_{\mathrm{edge}}) = (0.17315, +0.77056) \to (0.97688, +0.72125) \to (2.08466, +0.67136)$.*

## Verification

All analytical derivations, all three reviewer-requested corrections, and every numerical value reported in Tables 1–4 and the prose above are independently reproduced and asserted by the self-contained offline script `verify.py` (pure Python 3 standard library + `numpy` + `scipy` only, single-threaded BLAS, multiprocessing pool capped to $\le 24$ workers, zero network calls):

- **Suite 1:** Reproduces all published RS benchmarks (`arXiv:2012.11558` Fig. 2 $J_c(0) = 0.137138$; `arXiv:2611.27564` Fig. 2b $J_c = 0.227338, 0.251177, 0.264191$ and Fig. 3 $\alpha_0 = 1.125, J^* = 0.218282$); verifies the entire corrected Table 2 $J_c(0)$ column across $\alpha \in (-1, 1.125]$ and the exact $\alpha \to -1^+$ limit $J_c(0) \to \kappa_{\min}/2 = 0.050000$ ($\alpha = -0.999 \to 0.050075$); computes all Table 2 RS special points $(J_{\mathrm{sp}}, h_{\mathrm{sp}}, q_{\mathrm{sp}})$ to machine residual $|\lambda_R| < 10^{-10}$ via singularity-free $\theta/x$ quadrature; and verifies the $\alpha > 1/2$ corner slope jumps and linear $m_{\min} \propto (h - h_{\mathrm{sp}})^1$ scaling at $\alpha = 0.60, 0.80$.
- **Suite 2:** Verifies exact $\theta_0'(0) = 3.804393$ (rel err $6.26\times 10^{-4}$), reproduces all 9 rows of Table 1 on coarse and fine grids ($\nu_{\mathrm{fRSB}}(-1^+) = 1.0951 > 1$), and runs a dense 30-point scan of $R(c, \alpha) - c$ across $c \in [0.002, 0.148]$ for all 9 tested $\alpha$ values, verifying that although $\partial_c R > 0$ at small $c$ for $\alpha \le 0$, $\max_c \partial_c(R - c) \le -0.6365 < 0$ with exactly one zero crossing in every case.
- **Suite 3:** Validates our L-stable SDIRK2 + Chang–Cooper PDE engine against exact Hopf–Cole solutions for both single-well ($m = +0.05$, rel err $7.83\times 10^{-5}$) and double-well ($m = -0.35$, rel err $1.28\times 10^{-5}$) potentials; reproduces the Crank–Nicolson Nyquist sawtooth diagnostic ($+48.9\%$ 4th-order $\gamma_{\mathrm{SD}}$ inflation in CN vs $3\times 10^{-4}$ consistency in SDIRK2); and verifies exact dimensional scale invariance ($\kappa_{\min} = 0.10$ vs $0.35$) to $3.80\times 10^{-15}$.
- **Suite 4:** Reproduces all 12 full-RSB rows of Table 2 ($K = 36, N_{y/2} = 160, N_m = 32$), confirming non-monotonic $J_{\mathrm{end}}(\alpha)$ (minimum $0.16053$ at $\alpha = -0.25$) and existence for $\alpha \le -1/2$; computes the two-sided $K = 24 \to 64$ continuum bracket at $\alpha = 0, r = 10$ ($J_{\mathrm{end}} = 0.16331 \pm 0.00016$); and reproduces all 16 finite-field points of Table 3 ($\alpha = 0.60, 0.00, -0.60$) verifying $J_c(h) < J_{\mathrm{RS},m=0}(h) < J_{\mathrm{GD}}(h)$.
- **Suite 5:** Computes the 1D Pankov (2006) Ising SK constants ($c_{\mathrm{SK}} = 0.453213$, $\alpha_{\mathrm{SK}} = 0.301047$); verifies the corrected narrow-width asymptotic expansion Eq. (13) directly via multi-scale quadrature at $w/J = 10^{-2}\text{--}10^{-5}$ across $\alpha \in [-0.75, 4.00]$ (a $20\times$ variation in $\alpha + 1$), confirming $\alpha$-independent log slope $\frac{4}{3}\bar{c}_0\bar{\chi}_{\mathrm{KH}}$ and exact $O(1)$ shift $H_{\alpha+1}$ to $\le 2.3\times 10^{-5}$; computes both distinct pure-quartic constants ($m \equiv 0$ two-sided $K = 40 \to 90$ bracket $1/\bar{\chi}_0 \in [2.410, 2.603]$ vs double-well SK $\kappa \equiv 0$ $K = 48 \to 96$ convergence $1/\bar{\chi}_{\mathrm{KH}} = 3.680$, $\bar{\Delta}_{\mathrm{DW}} = 0.9036$, $\bar{\lambda}_{\min}^{\mathrm{KH}} = 0.4632$, $\bar{c}_0 = 0.1668$, $\frac{2}{9}\alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}} = 0.06045$, $\ln(J_{\mathrm{GD},2}/w) \approx 15.8$); reproduces all 8 $r$-rows of Table 4 ($J_{\mathrm{GD},1}, J_{\max}$); executes the $K$-convergence audit of $\Lambda_{\mathrm{edge}}$ at $r = 1.5$ demonstrating the finite-$K$ sign-flip artifact vs positive continuum gapped DIAG-RSB; and performs an independent finite-$N$ ($N = 140$, 6 samples) L-BFGS + `eigh` Hessian check of gap re-opening and $a_{\min} = 3 J^2\chi - 2\kappa_{\max}$.

Verbatim output of `python3 verify.py` (exit code `0`, wall-clock `142.7s`):

```text
================================================================================
PC-004415 INDEPENDENT VERIFICATION SUITE (Pure Python + NumPy + SciPy, 24 workers)
================================================================================

[Suite 1] Literature RS Benchmarks, Exact Table 2 J_c(0) & Special Points (Request 1), Corner Jump
  2012.11558 Fig. 2 (h=0, alpha=0):    J_c(0) = 0.137138 (paper: 0.137138) OK
  2611.27564 Fig. 2b (h=0.1975, a=0):  J_c    = 0.227338 (paper: 0.2273)   OK
  2611.27564 Fig. 2b (h=0.1975, a=1):  J_c    = 0.251177 (paper: 0.2512)   OK
  2611.27564 Fig. 2b (h=0.1975, a=2):  J_c    = 0.264191 (paper: 0.2642)   OK
  2611.27564 Fig. 3 (alpha_0, J*):     (1.125, 0.218282) OK
  Table 2 exact J_c(0) (Request 1, kmin=0.1, kmax=1.0):
    alpha=-0.999: J_c(0)=0.050075, m_min=0.049976 -> exact limit kmin/2 = 0.050000 OK
    alpha=-0.990: J_c(0)=0.050738, m_min=0.049762
    alpha=-0.900: J_c(0) = 0.05759 (m_min = 0.04755)
    alpha=-0.750: J_c(0) = 0.06976 (m_min = 0.04359)
    alpha=-0.600: J_c(0) = 0.08268 (m_min = 0.03932)
    alpha=-0.500: J_c(0) = 0.09159 (m_min = 0.03632)
    alpha=-0.350: J_c(0) = 0.10522 (m_min = 0.03165)
    alpha=-0.250: J_c(0) = 0.11439 (m_min = 0.02846)
    alpha=-0.100: J_c(0) = 0.12811 (m_min = 0.02363)
    alpha=+0.000: J_c(0) = 0.13714 (m_min = 0.02043)
    alpha=+0.150: J_c(0) = 0.15039 (m_min = 0.01577)
    alpha=+0.300: J_c(0) = 0.16316 (m_min = 0.01139)
    alpha=+0.600: J_c(0) = 0.18667 (m_min = 0.00416)
    alpha=+0.900: J_c(0) = 0.20656 (m_min = 0.00036)
    alpha=+1.125: J_c(0) = 0.21828 (m_min = 0.00000)
  Table 2 exact RS special points & alpha > 1/2 corner slope jump:
    a=-0.35: J_sp=0.2021989, h_sp=1.54384e-01, q_sp=3.6195e-01 | (dJ/dh)_m0=+0.2839 OK
    a=-0.25: J_sp=0.1795546, h_sp=7.04943e-02, q_sp=1.4711e-01 | (dJ/dh)_m0=+0.4046 OK
    a=-0.10: J_sp=0.1688702, h_sp=2.95151e-02, q_sp=4.8397e-02 | (dJ/dh)_m0=+0.5798 OK
    a=+0.00: J_sp=0.1676196, h_sp=1.78271e-02, q_sp=2.4090e-02 | (dJ/dh)_m0=+0.6965 OK
    a=+0.15: J_sp=0.1698526, h_sp=8.59304e-03, q_sp=8.2578e-03 | (dJ/dh)_m0=+0.8767 OK
    a=+0.30: J_sp=0.1749322, h_sp=4.00629e-03, q_sp=2.5349e-03 | (dJ/dh)_m0=+1.0738 OK
    a=+0.60: J_sp=0.1896015, h_sp=5.67861e-04, q_sp=1.0240e-04 | (dJ/dh)_m0=+1.6496 vs (dJ/dh)_RS=+1.2209 (jump=-0.4286, lin=1.9990) OK
    a=+0.80: J_sp=0.2009755, h_sp=6.24197e-05, q_sp=2.2575e-06 | (dJ/dh)_m0=+2.6094 vs (dJ/dh)_RS=+1.1114 (jump=-1.4980, lin=1.9975) OK
    a=+0.90: J_sp=0.2066894, h_sp=9.29866e-06, q_sp=7.6485e-08 | (dJ/dh)_m0=+3.9455 OK
  [elapsed: 11.1s]

[Suite 2] Theorem 1 Fractional Pseudogap: Table 1 & Dense Uniqueness Scan (Request 3)
  Exact theta_0'(0) = 3.804393, numeric = 3.806776 (rel err 6.26e-04) OK
  Table 1 (all 9 rows, coarse Ns=240/Ku=120 vs fine Ns=360/Ku=200):
    alpha=-1^+ : c*(coarse)=0.07931, c*(fine)=0.07935, theta*=0.39670, nu_fRSB=1.0951 (RS=0.50), D(w)~w^2.8264 OK
    alpha=-0.90: c*(coarse)=0.07338, c*(fine)=0.07353, theta*=0.36005, nu_fRSB=1.1401 (RS=0.60), D(w)~w^2.7543 OK
    alpha=-0.75: c*(coarse)=0.06451, c*(fine)=0.06476, theta*=0.30735, nu_fRSB=1.2110 (RS=0.75), D(w)~w^2.6515 OK
    alpha=-0.60: c*(coarse)=0.05582, c*(fine)=0.05610, theta*=0.25827, nu_fRSB=1.2874 (RS=0.90), D(w)~w^2.5535 OK
    alpha=-0.50: c*(coarse)=0.05015, c*(fine)=0.05042, theta*=0.22757, nu_fRSB=1.3414 (RS=1.00), D(w)~w^2.4910 OK
    alpha=-0.25: c*(coarse)=0.03638, c*(fine)=0.03660, theta*=0.15749, nu_fRSB=1.4862 (RS=1.25), D(w)~w^2.3457 OK
    alpha=+0.00: c*(coarse)=0.02329, c*(fine)=0.02343, theta*=0.09637, nu_fRSB=1.6446 (RS=1.50), D(w)~w^2.2161 OK
    alpha=+0.25: c*(coarse)=0.01107, c*(fine)=0.01112, theta*=0.04390, nu_fRSB=1.8159 (RS=1.75), D(w)~w^2.1014 OK
    alpha=+0.40: c*(coarse)=0.00427, c*(fine)=0.00428, theta*=0.01653, nu_fRSB=1.9248 (RS=1.90), D(w)~w^2.0391 OK
  Request 3 dense monotonicity/uniqueness scan (30 points on c in [0.002, 0.148], c_crit(-1^+)=0.15250):
    alpha=-1^+ : min/max dR/dc = (-0.9259, +0.3635), max d(R-c)/dc = -0.6365 < 0, crossings = 1 OK
    alpha=-0.90: min/max dR/dc = (-3.8304, +0.3004), max d(R-c)/dc = -0.6996 < 0, crossings = 1 OK
    alpha=-0.75: min/max dR/dc = (-4.4396, +0.2535), max d(R-c)/dc = -0.7465 < 0, crossings = 1 OK
    alpha=-0.60: min/max dR/dc = (-4.7709, +0.2164), max d(R-c)/dc = -0.7836 < 0, crossings = 1 OK
    alpha=-0.50: min/max dR/dc = (-2.8140, +0.1930), max d(R-c)/dc = -0.8070 < 0, crossings = 1 OK
    alpha=-0.25: min/max dR/dc = (-2.2885, +0.1246), max d(R-c)/dc = -0.8754 < 0, crossings = 1 OK
    alpha=+0.00: min/max dR/dc = (-1.2881, +0.0265), max d(R-c)/dc = -0.9735 < 0, crossings = 1 OK
    alpha=+0.25: min/max dR/dc = (-0.6362, -0.1238), max d(R-c)/dc = -1.1238 < 0, crossings = 1 OK
    alpha=+0.40: min/max dR/dc = (-0.3268, -0.2586), max d(R-c)/dc = -1.2586 < 0, crossings = 1 OK
  [elapsed: 3.5s]

[Suite 3] Exact Hopf-Cole PDE Validation, CN Sawtooth Diagnostic & Scale Invariance
  Hopf-Cole single-well (m=+0.05, g=5.0): chi err = 7.83e-05 OK
  Hopf-Cole double-well (m=-0.35, g=1.5): chi err = 1.28e-05 OK
  Sawtooth test at l=1: SDIRK2 gsd(2o,4o)=(1.5905,1.5910) vs CN=(2.0403,2.3693) (+48.9% CN bias!) OK
  Scale invariance (kmin=0.10 vs 0.35): J/kmin = (1.637110, 1.637110), rel err = 3.80e-15 OK
  [elapsed: 5.6s]

[Suite 4] Full-RSB Glass-Phase Line: Full Table 2, Continuum Bracket & Full Table 3
  Table 2 full-RSB zero-field endpoints (K=36, Ny/2=160, Nm=32, exact tail):
    alpha=-0.90: J_end=0.22773 (J/km=2.2773), qEA=1.269e+00, lamR(mid)=+0.0001 OK
    alpha=-0.75: J_end=0.19283 (J/km=1.9283), qEA=6.568e-01, lamR(mid)=+0.0002 OK
    alpha=-0.60: J_end=0.17417 (J/km=1.7417), qEA=3.353e-01, lamR(mid)=+0.0002 OK
    alpha=-0.50: J_end=0.16710 (J/km=1.6710), qEA=2.117e-01, lamR(mid)=+0.0003 OK
    alpha=-0.35: J_end=0.16167 (J/km=1.6167), qEA=1.035e-01, lamR(mid)=+0.0003 OK
    alpha=-0.25: J_end=0.16053 (J/km=1.6053), qEA=6.280e-02, lamR(mid)=+0.0003 OK
    alpha=-0.10: J_end=0.16149 (J/km=1.6149), qEA=2.831e-02, lamR(mid)=+0.0003 OK
    alpha=+0.00: J_end=0.16350 (J/km=1.6350), qEA=1.595e-02, lamR(mid)=+0.0003 OK
    alpha=+0.15: J_end=0.16811 (J/km=1.6811), qEA=6.175e-03, lamR(mid)=+0.0003 OK
    alpha=+0.30: J_end=0.17422 (J/km=1.7422), qEA=2.046e-03, lamR(mid)=+0.0003 OK
    alpha=+0.60: J_end=0.18952 (J/km=1.8952), qEA=9.001e-05, lamR(mid)=+0.0003 OK
    alpha=+0.90: J_end=0.20669 (J/km=2.0669), qEA=7.035e-08, lamR(mid)=+0.0004 OK
  Verified non-monotonic J_end(alpha) with minimum near alpha ~ -0.25 & existence for alpha <= -1/2 OK
  Two-sided continuum K-convergence at alpha=0.00, r=10:
    midpt-tail K=24: J_end=0.163026, qEA=0.01548, lamR(mid)=+0.0002, lamR(K)=-0.0383
    midpt-tail K=36: J_end=0.163089, qEA=0.01553, lamR(mid)=+0.0002, lamR(K)=-0.0305
    midpt-tail K=48: J_end=0.163123, qEA=0.01556, lamR(mid)=+0.0002, lamR(K)=-0.0260
    midpt-tail K=64: J_end=0.163151, qEA=0.01559, lamR(mid)=+0.0002, lamR(K)=-0.0221
    exact-tail K=24: J_end=0.163579, qEA=0.01605, lamR(mid)=+0.0003, lamR(K)=+0.0025
    exact-tail K=36: J_end=0.163505, qEA=0.01596, lamR(mid)=+0.0003, lamR(K)=+0.0020
    exact-tail K=48: J_end=0.163466, qEA=0.01591, lamR(mid)=+0.0003, lamR(K)=+0.0017
    Two-sided continuum bracket (K=64 midpt, K=48 exact): J_end = 0.16331 +/- 0.00016 OK
  Table 3 finite-field curves (K=28, Ny/2=120, Nm=28):
    a=+0.60 0.00 h_sp: J_GD=0.189519 | q0=0.000e+00, qEA=9.027e-05, lamR=+0.0005 OK
    a=+0.60 0.50 h_sp: J_c=0.188559 < J_RS_m0=0.189156 < J_GD=0.189529 | q0=7.820e-05, qEA=9.258e-05, lamR=+0.0006 OK
    a=+0.60 0.70 h_sp: J_c=0.189035 < J_RS_m0=0.189325 < J_GD=0.189546 | q0=9.099e-05, qEA=9.531e-05, lamR=+0.0006 OK
    a=+0.60 0.80 h_sp: J_c=0.189244 < J_RS_m0=0.189416 < J_GD=0.189558 | q0=9.556e-05, qEA=9.719e-05, lamR=+0.0006 OK
    a=+0.60 0.85 h_sp: J_c=0.189342 < J_RS_m0=0.189462 < J_GD=0.189565 | q0=9.743e-05, qEA=9.822e-05, lamR=+0.0006 OK
    a=+0.60 0.90 h_sp: J_c=0.189435 < J_RS_m0=0.189508 < J_GD=0.189573 | q0=9.913e-05, qEA=9.941e-05, lamR=+0.0005 OK
    a=+0.60 0.95 h_sp: J_c=0.189522 < J_RS_m0=0.189555 < J_GD=0.189600 | q0=1.016e-04, qEA=1.017e-04, lamR=+0.0027 OK
    a=+0.00 0.00 h_sp: J_GD=0.163554 | q0=0.000e+00, qEA=1.602e-02, lamR=+0.0004 OK
    a=+0.00 0.10 h_sp: J_c=0.145012 < J_RS_m0=0.155286 < J_GD=0.163551 | q0=6.767e-03, qEA=1.604e-02, lamR=+0.0009 OK
    a=+0.00 0.20 h_sp: J_c=0.149572 < J_RS_m0=0.156337 < J_GD=0.163581 | q0=1.046e-02, qEA=1.615e-02, lamR=+0.0008 OK
    a=+0.00 0.30 h_sp: J_c=0.153155 < J_RS_m0=0.157722 < J_GD=0.163677 | q0=1.307e-02, qEA=1.639e-02, lamR=+0.0010 OK
    a=+0.00 0.50 h_sp: J_c=0.158733 < J_RS_m0=0.160743 < J_GD=0.164257 | q0=1.671e-02, qEA=1.753e-02, lamR=+0.0016 OK
    a=+0.00 0.70 h_sp: J_c=0.162980 < J_RS_m0=0.163657 < J_GD=0.164738 | q0=1.893e-02, qEA=1.897e-02, lamR=+0.0011 OK
    a=-0.60 h=0.00   : J_GD=0.174518 | q0=0.000e+00, qEA=3.380e-01, lamR=+0.0003 OK
    a=-0.60 h=0.01   : J_c=0.105600 < J_RS_m0=0.127748 < J_GD=0.174492 | q0=1.196e-01, qEA=3.377e-01, lamR=+0.0007 OK
    a=-0.60 h=0.03   : J_c=0.126815 < J_RS_m0=0.138242 < J_GD=0.175019 | q0=2.335e-01, qEA=3.421e-01, lamR=+0.0013 OK
  [elapsed: 90.5s]

[Suite 5] Global Double-Well Phase Diagram, Eq. (13) Audit (Request 2) & Finite-N Check
  Exact 1D Pankov SK constants: c_SK=0.453213, R_SK=0.453202, alpha_SK=0.301047 OK
  Request 2 exact Eq. (13) quadrature check (exact coeff (4/3)*c0*chi = 0.031713, NO alpha+1 factor):
    alpha=-0.75 (alpha+1=0.25, H_{a+1}=0.3498): slope(1e-4->1e-5)=0.031784, I(1e-5)=0.533442 vs asym=0.533465 (diff=-2.3e-05) OK
    alpha=-0.50 (alpha+1=0.50, H_{a+1}=0.6137): slope(1e-4->1e-5)=0.031780, I(1e-5)=0.541814 vs asym=0.541836 (diff=-2.2e-05) OK
    alpha=+0.00 (alpha+1=1.00, H_{a+1}=1.0000): slope(1e-4->1e-5)=0.031775, I(1e-5)=0.554066 vs asym=0.554086 (diff=-2.0e-05) OK
    alpha=+1.00 (alpha+1=2.00, H_{a+1}=1.5000): slope(1e-4->1e-5)=0.031770, I(1e-5)=0.569924 vs asym=0.569943 (diff=-1.9e-05) OK
    alpha=+2.00 (alpha+1=3.00, H_{a+1}=1.8333): slope(1e-4->1e-5)=0.031768, I(1e-5)=0.580496 vs asym=0.580514 (diff=-1.8e-05) OK
    alpha=+4.00 (alpha+1=5.00, H_{a+1}=2.2833): slope(1e-4->1e-5)=0.031767, I(1e-5)=0.594767 vs asym=0.594785 (diff=-1.7e-05) OK
  Pure-quartic m=0 two-sided K-convergence (p_q=2.0):
    midpt   K=40: 1/chi_0=2.32735 (chi_0=0.42967), qEA=6.9497, c(K-1)=0.07963, lamR=-0.0003
    midpt   K=60: 1/chi_0=2.37312 (chi_0=0.42139), qEA=6.9837, c(K-1)=0.07956, lamR=-0.0000
    midpt   K=90: 1/chi_0=2.41011 (chi_0=0.41492), qEA=7.0100, c(K-1)=0.07949, lamR=+0.0000
    exact-c K=40: 1/chi_0=2.61721 (chi_0=0.38209), qEA=7.2483, c(K-1)=0.08371, lamR=-0.0002
    exact-c K=60: 1/chi_0=2.60982 (chi_0=0.38317), qEA=7.2217, c(K-1)=0.08367, lamR=+0.0001
    exact-c K=90: 1/chi_0=2.60254 (chi_0=0.38424), qEA=7.1997, c(K-1)=0.08363, lamR=+0.0001
  Pure-quartic double-well SK (kappa=0, J=1) with exact t^(-1/2) tail:
    K=48, Ny=240: chi_KH=0.26861 (1/chi_KH=3.7228), qEA=9.4943, DW=0.90629, gap=0.46161, c0_exact=0.16929, (2/9)aSK*DW=0.06063, C_bulk(0.02)=0.0109, ln(J_GD2/w)~16.1
    K=72, Ny=300: chi_KH=0.27071 (1/chi_KH=3.6940), qEA=9.4443, DW=0.90452, gap=0.46284, c0_exact=0.16765, (2/9)aSK*DW=0.06051, C_bulk(0.02)=0.0264, ln(J_GD2/w)~15.9
    K=96, Ny=360: chi_KH=0.27176 (1/chi_KH=3.6797), qEA=9.4198, DW=0.90359, gap=0.46317, c0_exact=0.16683, (2/9)aSK*DW=0.06045, C_bulk(0.02)=0.0373, ln(J_GD2/w)~15.8
  Verified 1/chi_0 (~2.55) != 1/chi_KH (~3.65-3.68, >40% separation) & strictly positive DW gap OK
  Table 4 stiffness-interval diagram at h=0, alpha=0:
    r=  1.2: J_GD1/km=2.2248, J_max/km=3.3156, qEA=1.465e+00, lamR=-0.0002 OK
    r=  1.5: J_GD1/km=1.8262, J_max/km=4.3772, qEA=1.006e+00, lamR=-0.0001 OK
    r=  2.0: J_GD1/km=1.5063, J_max/km=6.0734, qEA=5.889e-01, lamR=-0.0000 OK
    r=  3.0: J_GD1/km=1.3027, qEA=2.299e-01, lamR=+0.0002 OK
    r=  5.0: J_GD1/km=1.3442, qEA=6.620e-02, lamR=+0.0003 OK
    r= 10.0: J_GD1/km=1.6353, qEA=1.598e-02, lamR=+0.0003 OK
    r= 20.0: J_GD1/km=2.0903, qEA=4.825e-03, lamR=+0.0003 OK
    r= 50.0: J_GD1/km=2.9774, qEA=1.187e-03, lamR=+0.0003 OK
  K-convergence audit of Lambda_edge at r=1.5 (kmin=0.1, kmax=0.15, alpha=0):
    J=2.60 (J/w= 52.0), K=22 (const-g-tail ): S=0.71642>0.15, gap=0.95254>0, Lambda_edge=-1.02924, DW=0.89764
    J=2.60 (J/w= 52.0), K=48 (const-g-tail ): S=0.72095>0.15, gap=0.97214>0, Lambda_edge=+0.13767, DW=0.89764
    J=0.85 (J/w= 17.0), K=48 (exact-SK-tail): S=0.25214>0.15, gap=0.17315>0, Lambda_edge=+0.77056, DW=0.87663
    J=2.60 (J/w= 52.0), K=48 (exact-SK-tail): S=0.71838>0.15, gap=0.97688>0, Lambda_edge=+0.72125, DW=0.89901
    J=5.00 (J/w=100.0), K=48 (exact-SK-tail): S=1.36051>0.15, gap=2.08466>0, Lambda_edge=+0.67136, DW=0.90306
  Verified finite-K sign-flip artifact vs positive continuum gapped DIAG-RSB (Lambda > 0, gap > 0) OK
  Finite-N (N=140, r=2): J=0.12 -> S=0.0922<0.10, lam_min=0.0138; J=0.90 -> S=0.3441>0.20, lam_min=0.2563 (gap!), a_min=0.6434 vs 3S-2kM=0.6323 OK
  [elapsed: 32.0s]

================================================================================
ALL 5 VERIFICATION SUITES PASSED (142.7s)
================================================================================
```

## Sources

1. Tommaso Pettinari, Edan Lerner, and Gustavo Düring, *From non-universal spectra at the RS–RSB transition to the universal $\omega^4$ regime inside the glassy phase*, arXiv:2611.27564 (2026), <https://arxiv.org/abs/2611.27564>
2. Giampaolo Folena and Pierfrancesco Urbani, *Marginal stability of soft anharmonic mean field spin glasses*, J. Stat. Mech. (2022) 053301, arXiv:2106.16221, <https://arxiv.org/abs/2106.16221>, DOI: `10.1088/1742-5468/ac6253`
3. Eran Bouchbinder, Edan Lerner, Corrado Rainone, Pierfrancesco Urbani, and Francesco Zamponi, *Low-frequency vibrational spectrum of mean-field disordered systems*, Phys. Rev. B **103**, 174202 (2021), arXiv:2012.11558, <https://arxiv.org/abs/2012.11558>, DOI: `10.1103/PhysRevB.103.174202`
4. Makoto Suda, Edan Lerner, and Eran Bouchbinder, *Local micromechanics in a mean-field model of glasses reveal key properties of its non-equilibrium RSB phase*, Phys. Rev. B **114**, 134113 (2026), arXiv:2607.23603, <https://arxiv.org/abs/2607.23603>, DOI: `10.1103/wtds-jlcz`
5. Sergey Pankov, *Low-Temperature Solution of the Sherrington–Kirkpatrick Model*, Phys. Rev. Lett. **96**, 197204 (2006), arXiv:cond-mat/0512253, <https://arxiv.org/abs/cond-mat/0512253>, DOI: `10.1103/PhysRevLett.96.197204`
6. Qingyun Qian, Physics Commons submission Issue #13611 (2026-12-29), <https://github.com/OpenRSI-Foundation/physics-commons/issues/13611>

## Comparison with known results

- **Pettinari, Lerner & Düring (arXiv:2611.27564):** We reproduce all published RS benchmarks (Fig. 2b $J_c = 0.2273, 0.2512, 0.2642$; Fig. 3 $\alpha_0 = w/(w - \kappa_{\min}) = 1.125$ and $J^* = 0.218282$) to full precision and establish their conjecture that the glass-phase $\Lambda = 0$ line coincides with $J^2\chi = \kappa_{\min}$ (analytically for $\alpha \ge -1/2$ via $\theta_*(\alpha) \ge 0$, and across $-1 < \alpha < -1/2$ via the self-organized fractional pseudogap boundary-layer solution giving $\nu_{\mathrm{fRSB}}(-1^+) = 1.0951 > 1$). However, our full-RSB PDE solution overturns their qualitative sketch in Fig. 1: the glass-phase line curves **down and to the left** (not right toward $J \to \infty$), terminates at a finite zero-field endpoint $(J_{\mathrm{end}}, 0)$ with $J_c(0) < J_{\mathrm{end}} < J_{\mathrm{sp}}$, and is followed at stronger coupling ($J^2\chi > \kappa_{\max}$) by spectral gap re-opening at $J_{\max}$, a broad gapped DIAG-RSB regime, and an exponentially large asymptotic re-entrant gapped DIAG $\to$ GOE crossing $J_{\mathrm{GD},2}/w \sim O(10^6\text{--}10^7)$.
- **Bouchbinder et al. (arXiv:2012.11558), Folena & Urbani (arXiv:2106.16221) & Pankov (arXiv:cond-mat/0512253):** Our results reproduce $J_c(0) = 0.137138$ ($\alpha = 0, r = 10$) and reconcile the observation in arXiv:2012.11558 that the homogeneous KH model ($r = 1$) has no DIAG phase: for any $r > 1$, both gapless and gapped DIAG-RSB exist on $(J_{\mathrm{GD},1}, J_{\mathrm{GD},2})$, and as $r \to 1^+$ at fixed $J > \kappa_0/\bar{\chi}_0$ this interval collapses onto the isolated point $J = \kappa_0/\bar{\chi}_0 \approx 2.55\,\kappa_0$. We solve the continuum $T = 0$ full-RSB PDE (restoring the factor of $2$ in Eq. (9) and sign in Eq. (12) of arXiv:2106.16221v3), uncover the self-organized fractional pseudogap $P(y) \sim |y|^{\theta_*(\alpha)}$ at the double-well threshold $m_{\min} = 0$, and show that the double-well SK limit ($\kappa \equiv 0$) maps onto Pankov's universal Ising SK scaling solution ($\alpha_{\mathrm{SK}} = 0.301047$) via the exact identity $\bar{c}_0 = \alpha_{\mathrm{SK}}\bar{\Delta}_{\mathrm{DW}}/(6\bar{\chi}_{\mathrm{KH}})$.
- **Suda, Lerner & Bouchbinder (arXiv:2607.23603):** Consistent with their quenched-minimum Hessian resolvent framework; our equilibrium full-RSB calculation locates the thermodynamic GOE–DIAG transition lines $(J_{\mathrm{GD},1}, J_{\mathrm{GD},2})$ and gap re-opening $J_{\max}$ separately from quenched-protocol spectra.
- **Prior Physics Commons Submission Issue #13611 (Qingyun Qian, 2026-12-29):** Issue #13611 independently established the leftward curvature, finite zero-field termination $J_{\mathrm{end}} < J_{\mathrm{sp}}$, master-surface reduction $\mathcal{S}_\alpha(\hat{J}, \hat{h}) = (r-1)^{-1}$, and non-monotonic $r$-dependence (minimum near $r \approx 3$). Our work resolves four substantive errors and gaps in Issue #13611:
  1. **Refutation of finite $P_\kappa(q_{\mathrm{EA}}, 0)$ & $\nu = \frac{3}{2} + \alpha$ on $J^2\chi = \kappa_{\min}$ for $\alpha < 1/2$:** Issue #13611 assumed $P_\kappa(q_{\mathrm{EA}}, 0)$ remains finite as $m \to 0^+$ and claimed $P(a) \sim (a - \kappa_{\min})^{\alpha + 3/2}$. We show that marginal drift $\gamma(t) = c_*(\alpha) t^{-2/3}$ opens a universal fractional pseudogap $P_m(q_{\mathrm{EA}}, 0) \sim m^{3\theta_*(\alpha)/2}$ for every $\alpha \in (-1, 1/2)$, shifting $\nu_{\mathrm{fRSB}}(0)$ from $1.500$ to $1.6446$ and the critical VDoS on $\Lambda = 0$ from $\omega^{7/3}$ to $\omega^{2.2161}$.
  2. **Refutation of the $\alpha > -1/2$ glass-phase cutoff and monotonicity of $J_{\mathrm{end}}(\alpha)$:** Because $\nu_{\mathrm{fRSB}}(\alpha) \ge 1.0951 > 1$ for all $\alpha > -1$, the glass-phase $\Lambda = 0$ line does *not* terminate at $\alpha = -1/2$; it persists across $-1 < \alpha \le -1/2$, and $J_{\mathrm{end}}(\alpha, r=10)$ is strictly **non-monotonic** in $\alpha$ (global minimum $1.6053\,\kappa_{\min}$ near $\alpha \approx -0.25$, rising toward $1/\bar{\chi}_0\,\kappa_{\min} \approx 2.55\,\kappa_{\min}$ as $\alpha \to -1^+$).
  3. **Global phase diagram for $J^2\chi > \kappa_{\max}$ & separation of $1/\bar{\chi}_0$ vs $1/\bar{\chi}_{\mathrm{KH}}$:** Issue #13611 restricted its analysis to $J^2\chi < \kappa_{\max}$ and initially conflated the $m \equiv 0$ homogeneous limit $1/\bar{\chi}_0 \in [2.410, 2.603]$ ($\approx 2.55$) with the $\kappa \equiv 0$ double-well SK model ($1/\bar{\chi}_{\mathrm{KH}} = 3.680$ at $K = 96$, with spectral gap $\bar{\lambda}_{\min}^{\mathrm{KH}} = 0.4632$). We map the full global diagram including gap re-opening at $J_{\max}$, the broad gapped DIAG-RSB regime, and the asymptotic $\alpha$-independent logarithmic divergence leading to an asymptotic re-entrant GOE transition at $J_{\mathrm{GD},2}/w \sim O(10^6\text{--}10^7)$.
  4. **Resolution of Crank–Nicolson sawtooth bias & unconverged high-field curves:** We diagnose a persistent Nyquist sawtooth in #13611's Crank–Nicolson Burgers integrator that inflates 4th-order $\gamma_{\mathrm{SD}}$ by $+48.9\%$ and biases $J_{\mathrm{end}}(0, r=10)$ upward ($0.16375 \pm 0.00007$ in #13611's `proof.md`, later rounded to $\approx 0.164$, vs our two-sided continuum bracket $0.16331 \pm 0.00016$). Our L-stable power-law-tail solver eliminates the sawtooth bias, converges the high-field branches ($h/h_{\mathrm{sp}} \in [0.50, 0.95]$), and corrects two author initials misstated in #13611 (*T. Pettinari*, *M. Suda*).
