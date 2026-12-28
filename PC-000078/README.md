# PC-78: Progenitors and emission of fast radio bursts

# PC-000078: Covariant Lorentz–Landau–Lifshitz Wave-Escape Bounds, Sub-Critical Drift Enhancement, Radiative Bistability, and Open-Field-Line Luminosity Ceilings for Magnetospheric Fast Radio Bursts

## Result

Within classical relativistic electrodynamics (covariant Lorentz–Landau–Lifshitz equations for test charges in a uniform local background magnetic field $\mathbf{B}_0 = B_0\hat{\mathbf{z}}$ and vacuum-eigenmode oblique plane electromagnetic waves propagating at angle $\theta_B \in (0,\pi)$ to $\mathbf{B}_0$, valid when $\omega_p \ll \omega$ and quantum parameter $\chi_{\rm QED} \ll 1$), we prove five analytical theorems and verify seven quantitative consequences at real Gaussian CGS magnetar parameters ($\nu = 1\,\mathrm{GHz}$ and $1.4\,\mathrm{GHz}$, $B_* = 2\times 10^{14}\text{--}10^{15}\,\mathrm{G}$, $P = 0.1\text{--}3.24\,\mathrm{s}$):

1. **Covariant Parallel-Momentum Decay Theorem (Theorem 1) and Wave-Energy Extraction Identity (Theorem 2) for X-Mode Waves:** For *any* X-mode waveform $\mathbf{E}_w(\phi) = E_0 f(\phi)\hat{\mathbf{y}}$, $\mathbf{B}_w(\phi) = \hat{\mathbf{k}}\times\mathbf{E}_w(\phi)$, the spacelike covector $n_\mu = (-\cos\theta_B, 0, 0, 1)$ satisfies $n_\mu F^{\mu\nu}(x) \equiv 0$ identically, annihilating the Lorentz force, field-derivative Landau–Lifshitz (LL) term, and quadratic LL term simultaneously. Consequently, the full covariant LL equation integrates in closed form in the perpendicular-propagation frame $K_\perp$ (boosted along $\mathbf{B}_0$ by $\beta_b = \cos\theta_B$, $\gamma_b = 1/\sin\theta_B$, with $u_z' = (u_z - \gamma\cos\theta_B)/\sin\theta_B$):
   $$u_z'(\tau) = u_{z0}' \exp\!\left(-I_\tau(\tau)\right), \qquad I_\tau(\tau) \equiv \int_0^\tau \frac{P_{\rm rad}(\tau')}{m_e c^2}\,d\tau' \ge 0$$
   (verified numerically to relative error $2.00\times 10^{-11}$ against direct Lab and $K_\perp$ integrations). Whenever $I_\tau \gg 1$, radiation reaction collapses *every* initial outflow Lorentz factor $\gamma_p$ onto the unique global radiative attractor $u_z' \to 0$ ($\beta_z \to \cos\theta_B$, $\gamma_\parallel \to 1/\sin\theta_B$). Exact parallel momentum conservation ($m_e c \Delta u_z' + \Delta P_{\rm rad,z}' \equiv 0$) gives the lab-frame wave energy extracted over a pulse of Lorentz-invariant phase duration $\Delta\phi = \omega T_{\rm lab}$ as
   $$\Delta E_{\rm wave}^{\rm lab} = \frac{1}{\sin\theta_B}\left(\Delta E_{\rm rad}' + m_e c^2 \Delta\gamma'\right)$$
   (verified against direct lab work $\int q\mathbf{v}\cdot\mathbf{E}_w\,dt$ to $2.17\times 10^{-6}$). Without radiation reaction ($I_\tau \equiv 0$, $u_z' \equiv u_{z0}'$, $\gamma_0' = \sqrt{1+(u_{z0}')^2} = \gamma_p(1-\beta_p\cos\theta_B)/\sin\theta_B$), the 3D oblique motion is isomorphic to 2D perpendicular static motion with rescaled $(\tilde{a}_0, \tilde{b}) = (a_0/\gamma_0',\, \omega_B/(\gamma_0'\omega\sin\theta_B))$ (Theorem 3, verified to $1.17\times 10^{-7}$), leaving the Lorentz-invariant field-dominance parameter $\eta \equiv \tilde{a}_0/\tilde{b} = E_0\sin\theta_B/B_0$ strictly independent of $\gamma_p$.

2. **Closed-Form Sub-Critical Relativistic Guiding-Center Cross Section ($\eta < 1/2$, $\tilde{b} \gg 1$) and Non-Monotonic $\gamma_p$ Optimum (Theorem 4):** In the sub-critical regime $\eta = E_0\sin\theta_B/B_0 < 1/2$ where $B^2 - E^2 = B_0^2(1 + 2\eta\sin\phi) > 0$ at all phases, leading-order adiabatic drift yields the closed-form lab-frame wave-attenuation cross section:
   $$\frac{\sigma_{\rm drift}^{\rm lab}(\eta,\gamma_p,\theta_B)}{\sigma_T} = \left(\frac{\omega_p}{\omega_B}\right)^2 \left[ F(\eta) + (u_{z0}')^2 G(\eta) \right] \left(1 + O(\tilde{b}^{-2})\right),$$
   with $\omega_p = \gamma_p(1-\beta_p\cos\theta_B)\omega$,
   $$F(\eta) = \frac{1}{\sqrt{1 - 4\eta^2}\left(1 + \sqrt{1 - 4\eta^2}\right)} + \frac{1}{2(1 - 4\eta^2)^{3/2}} = 1 + \frac{9}{2}\eta^2 + O(\eta^4),$$
   $$G(\eta) = F(\eta) - {}_2F_1\!\left(\frac{5}{4},\frac{7}{4};2;4\eta^2\right) = \frac{1}{8}\eta^2 + O(\eta^4) > 0$$
   (verified against full covariant LL integrations to $1.05\times 10^{-5}$ at $\tilde{b}=600$ and $\le 8.22\times 10^{-3}$ across $u_{z0}' \in \{-3,0,5\}$). Both $F(\eta)$ and $G(\eta)$ diverge as $\frac{1}{2}(1-4\eta^2)^{-3/2}$ as $\eta \to 1/2^-$. Crucially, the lab optical depth per unit length $d\tau_{\rm eff}/dr = n_{\rm lab}(1-\beta_p\cos\theta_B)\sigma_{\rm drift}^{\rm lab}$ is **non-monotonic in $\gamma_p$**: in the linear limit ($\eta\to 0$) it minimizes at $\gamma_{p,\rm opt}^{\rm lin} = 14.133 \simeq \sqrt{2}/\theta_B$ (for $\theta_B = 0.1$) and grows as $\gamma_p^2\theta_B^6$ for $\gamma_p \gg 1/\theta_B$; at finite $\eta < 1/2$, the $(u_{z0}')^2 G(\eta)$ term sharpens the optimum toward $\gamma_p = 1/\sin\theta_B$ ($u_{z0}' = 0$) and drives $\gamma_p^4$ growth at large $\gamma_p$.

3. **Complex-Time WKB Adiabatic Breakdown Boundary, Two-Sided $\gamma_p$ Corridor, and $10^{14}\times$ Sub-Critical Radiative Bistability (Theorem 5):** The local gyrophase advance in the drift rest frame is $d\psi_L/d\phi = \tilde{b}(1 + 2\eta\sin\phi)$, giving the complex-time WKB non-adiabatic action
   $$S_{\rm WKB}(\eta, \tilde{b}) = 2\tilde{b}\left[\operatorname{arccosh}\!\left(\frac{1}{2\eta}\right) - \sqrt{1 - 4\eta^2}\right] \xrightarrow{\eta\to 1/2^-} \frac{4\sqrt{2}}{3}\,\tilde{b}\,(1 - 2\eta)^{3/2}$$
   (single-trough non-adiabatic heating verified to follow $\Delta\gamma \propto \exp(-S_{\rm WKB})$ with fitted slopes $-0.934$ at $\tilde{b}=50$ and $-0.974$ at $\tilde{b}=200$ versus $-1.000$). Because $\tilde{b} = b_\perp/\gamma_0'$ decreases for *both* $\gamma_p \ll 1/\sin\theta_B$ and $\gamma_p \gg 1/\sin\theta_B$, near-critical waves ($\eta = 0.4506 < 1/2$ at $r = 3\times 10^9\,\mathrm{cm}$, $B_*=10^{15}\,\mathrm{G}$, $L_{\rm iso}=3.77\times 10^{39}\,\mathrm{erg\,s^{-1}}$, $\nu=1\,\mathrm{GHz}$, $\theta_B=0.1$) exhibit a **two-sided transparency corridor** centered on $\gamma_p = 10$ ($\sigma_{\rm LL}/\sigma_T = 7.188\times 10^{-6}$), while increasing $\gamma_p$ to $300\text{--}1000$ lowers $S_{\rm WKB}$ from $63.71$ to $4.24\text{--}1.27$ and triggers a **$1.58\times 10^{14}$-fold** opacity jump ($\sigma_{\rm LL}/\sigma_T = 1.139\times 10^9\text{--}5.279\times 10^9$). Moreover, seeding a hot transverse particle ($u_{y0}' = 1500$) at the *same* optimal $\gamma_p = 10$ ($u_{z0}' = 0$) locks onto a **bistable sub-critical hot radiative attractor** with $\sigma_{\rm LL}/\sigma_T = 2.294\times 10^9$ — a **$3.19\times 10^{14}$-fold** hysteresis jump above the cold drift branch at identical wave and field parameters.

4. **Direct Quantitative Refutation of Qu, Kumar & Zhang (2022)'s Non-RR Conservatism Claim and Discovery of the High-$L$ Radiation-Pressure Surfing Reversal:** At real CGS magnetar parameters ($r = 3\times 10^9\,\mathrm{cm}$, $B_* = 10^{15}\,\mathrm{G}$, $L_{\rm iso} = 10^{42}\,\mathrm{erg\,s^{-1}}$, $\nu = 1\,\mathrm{GHz}$, $\theta_B = 0.1\,\mathrm{rad}$, $\eta = 7.339$, $\chi_{\rm rms} = 1.6\times 10^{-4} \ll 1$), radiation reaction collapses $u_z'$ to $|u_z'| < 10^{-22}$ in $t_{\rm cool} = 0.030\text{--}0.032\,\mu\mathrm{s} \ll T_{\rm FRB} \sim 1\,\mathrm{ms}$, locking $\sigma_{\rm eff}^{\rm lab}/\sigma_T \in [1.55, 1.80]\times 10^9$ **independently of $\gamma_p \in [1, 3000]$**. In contrast, omitting radiation reaction artificially preserves $u_{z0}'$, causing the plasma-rest-frame cross section $\sigma_{\rm QKZ}^{(p)}/\sigma_T$ to drop to $4.227\times 10^7$ ($\gamma_p = 1000$) and $1.623\times 10^6$ ($\gamma_p = 3000$); thus including exact LL radiation reaction **increases** the scattering cross section by **$36.7\times$** at $\gamma_p = 1000$ and **$954\times$** at $\gamma_p = 3000$, directly disproving the claim in Qu, Kumar & Zhang (2022) that omitting radiation reaction is a conservative upper limit on scattering. Across the 5-phase ensemble luminosity ladder ($L_{\rm iso} = 10^{40}\text{--}10^{45}\,\mathrm{erg\,s^{-1}}$ at $r=3\times 10^9\,\mathrm{cm}$), while the $K_\perp$ time-averaged cross section $\sigma_t/\sigma_T$ declines monotonically from $2.68\times 10^9$ to $8.35\times 10^7$ following Beloborodov's $L^{-3/8}$ trend, once $a_0 > \gamma_{\rm rad}'$ ($L_{\rm iso} \ge 10^{44}\,\mathrm{erg\,s^{-1}}$), forward radiation-pressure surfing drives the phase-to-time dilation factor $\langle d(\omega' t')/d\phi \rangle$ from $1.09$ ($10^{43}$) to **$12.02$** ($10^{44}$) and **$127.93$** ($10^{45}$), **reversing** the true lab-frame wave-attenuation cross section $\sigma_{\rm eff}^{\rm lab} = \sigma_t \langle dT/d\phi\rangle$ back up from $2.23\times 10^8\,\sigma_T$ ($10^{43}$) to **$2.86\times 10^9\,\sigma_T$** ($10^{44}$) and **$1.07\times 10^{10}\,\sigma_T$** ($10^{45}$).

5. **O-Mode Ponderomotive Transverse Breakout, Broadband Synchrotron Breit–Wheeler Pair-Avalanche Ceiling, and Confrontation with Observed FRBs:** For oblique O-mode waves, unscreened $E_z' = -E_0'\sin\phi$ drives transverse ponderomotive breakout above $\zeta_O \equiv a_0^2/b_\perp > 1$, yielding a **$2.34\times 10^7$ to $1.74\times 10^{12}$-fold** O/X opacity contrast across the sub-critical window ($L_{\rm iso} = 10^{38}\text{--}3.77\times 10^{39}\,\mathrm{erg\,s^{-1}}$ at $r=3\times 10^9\,\mathrm{cm}$), naturally filtering magnetospheric escape to pure X-mode (consistent with FRB 20221022A's $>95\%$ linear polarization), while at $\eta > 1/2$ ($L_{\rm iso}=10^{42}$) *both* modes choke ($\sigma_X = 1.26\times 10^9\,\sigma_T$, $\sigma_O = 5.09\times 10^7\,\sigma_T$). Evaluating the irreducible supercritical optical-depth floor $d\tau_{\rm eff}/dr \ge n_{\rm lab}(1-\cos\theta_B)\sigma_{\rm eff}^{\rm lab}$ and the broadband synchrotron-spectrum Breit–Wheeler ($\gamma\gamma \to e^+e^-$) pair-avalanche gain $\mathcal{G}_{\rm syn}(\mathcal{M}=1)$ at $r=3\times 10^9\,\mathrm{cm}$ ($B_*=10^{15}\,\mathrm{G}$, $P=3\,\mathrm{s}$, $\theta_B=0.1$, $T_{\rm FRB}=1\,\mathrm{ms}$) separates the observed FRB ladder quantitatively:
   - **SGR 1935+2154** ($B_*=2\times 10^{14}\,\mathrm{G}$, $P=3.24\,\mathrm{s}$, $L_{\rm iso}=6\times 10^{37}\,\mathrm{erg\,s^{-1}}$, $1.4\,\mathrm{GHz}$ at $r = 0.5\,R_{\rm LC} = 7.7\times 10^9\,\mathrm{cm}$): $E_c' = 6.94\times 10^{-5}\,\mathrm{MeV} \ll m_e c^2 \implies K_{\rm BW}^{\rm syn} = 0$ (no pair avalanche) and direct multiplicity ceiling $\mathcal{M}_{\rm crit}^{\rm dir} = 6.87\times 10^8$, explaining clean magnetospheric escape.
   - **Extragalactic magnetospheric FRBs ($L_{\rm iso} \ge 10^{42}\,\mathrm{erg\,s^{-1}}$, e.g., FRB 20221022A with $R_{\star,\rm obs}\lesssim 3\times 10^9\,\mathrm{cm}$):** Supercritical propagation at $r = 3\times 10^9\,\mathrm{cm}$, $\theta_B = 0.1$ produces $E_c' = 9.73\,\mathrm{MeV}$ and $\mathcal{G}_{\rm syn}(\mathcal{M}=1) = 9.31$ ($\mathcal{M}_{\rm aval} = 0.11 < 1$, dropping to $\mathcal{M}_{\rm aval} = 5.3\times 10^{-3}\text{--}1.8\times 10^{-2}$ at $L_{\rm iso} = 10^{44}\text{--}10^{45}\,\mathrm{erg\,s^{-1}}$), self-igniting a pair avalanche even at bare Goldreich–Julian density regardless of $\gamma_p$. Pure open-field-line escape of a $10^{42}\,\mathrm{erg\,s^{-1}}$ burst therefore requires staying sub-critical ($\eta < 1/2$) through the light cylinder, governed by the exact dipole ceiling
     $$L_{\rm sub}(R_{\rm LC}) = \frac{L_{\rm sd}}{8\sin^2\theta_B} = \frac{c B_*^2 R_*^6}{8 R_{\rm LC}^4 \sin^2\theta_B},$$
     demanding either ultra-tight alignment $\theta_B < 0.00680\,\mathrm{rad}$ ($0.390^\circ$) at $r = 3\times 10^9\,\mathrm{cm}$ or a rapidly spinning magnetar $P < 0.1641\,\mathrm{s}$ (at $B_*=10^{15}\,\mathrm{G}$, $\theta_B=0.1$), whereas hyper-luminous bursts ($L_{\rm iso}\sim 10^{44}\text{--}10^{46}\,\mathrm{erg\,s^{-1}}$, e.g., FRB 20220610A) require either millisecond-period newborn magnetars ($L_{\rm sd} \gtrsim 8\sin^2\theta_B L_{\rm iso}$) or non-static evacuated/co-accelerating magnetospheric explosion pulses rather than steady dipolar open field lines.

## Claim

partial result

## Which open part

PC-000078 asks: (i) which progenitor populations produce extragalactic FRBs, (ii) what physical process generates their coherent radio emission and allows it to escape, and (iii) whether source activity, environments, and selection effects explain the repeater versus apparent non-repeater dichotomy.

Following the 2025 dual observational confirmation of a magnetospheric emission site for FRB 20221022A (S-shaped RVM polarization swing over $2.5\,\mathrm{ms}$ in Mckinven et al. 2025; scintillation size bound $R_{\star,\rm obs} \lesssim 3\times 10^4\,\mathrm{km} = 3\times 10^9\,\mathrm{cm}$ in Nimmo et al. 2025), the sharpest open theoretical bottleneck in part (ii) has been the **magnetospheric wave-escape controversy**: Beloborodov (2021, 2022) argued that ultrastrong FRB waves ($E_0 > B_{\rm bg}$) are choked at $r \sim 10^9\text{--}10^{10}\,\mathrm{cm}$ by radiation-reaction-limited resonant scattering and $\gamma\gamma$ pair avalanches, whereas Qu, Kumar & Zhang (2022) argued that FRBs with $L_{\rm iso} \gtrsim 10^{42}\,\mathrm{erg\,s^{-1}}$ escape along open field lines when magnetospheric plasma streams outward at $\gamma_p \gtrsim 10^2\text{--}10^3$ at small angle $\theta_B \lesssim 0.1\,\mathrm{rad}$ — explicitly omitting radiation reaction under the assumption that doing so gives a conservative upper limit on scattering.

This work resolves the single-particle relativistic electrodynamics of that open escape controversy across the full $(\eta, a_0, b_\perp, \gamma_p, \theta_B)$ parameter space for both X-mode and O-mode waves with full covariant Landau–Lifshitz radiation reaction, and translates these bounds into quantitative magnetospheric escape ceilings and polarization-filtering constraints across the observed FRB luminosity ladder. The primary microphysical coherent emission mechanism (e.g., curvature bunches vs. coherent inverse Compton vs. stimulated scattering in magnetospheric explosion pulses) and the full population synthesis of repeaters versus apparent one-offs (parts (i) and (iii)) remain open.

## Derivation

### 1. Exact Covariant Setup and Lorentz Boost to $K_\perp$

Work in Gaussian CGS units with metric signature $(+,-,-,-)$, 4-velocity $u^\mu = dx^\mu/(c\,d\tau) = (\gamma,\mathbf{u})$ ($u_\mu u^\mu = 1$), and field tensor $F^{0i} = -E_i$, $F^{i0} = E_i$, $F^{ij} = -\epsilon_{ijk} B_k$. Define the normalized field tensor $\hat{F}^{\mu\nu} \equiv (q/m_e c) F^{\mu\nu}$ (units $\mathrm{s}^{-1}$, taking $q=+e$ without loss of generality since $P_{\rm rad}$ and $\sigma$ are charge-sign invariant) and radiation-reaction timescale $\tau_0 \equiv \frac{2 r_e}{3 c} = \frac{2 e^2}{3 m_e c^3} \approx 6.2664\times 10^{-24}\,\mathrm{s}$. The exact covariant Landau–Lifshitz equation (Landau & Lifshitz, *The Classical Theory of Fields*, §76) is
$$\frac{du^\mu}{d\tau} = \hat{F}^{\mu\nu} u_\nu + \tau_0 \left[ c\,(\partial_\lambda \hat{F}^{\mu\nu}) u^\lambda u_\nu + \hat{F}^{\mu\nu} \hat{F}_{\nu\lambda} u^\lambda + \left(\hat{F}_{\alpha\beta} u^\beta \hat{F}^{\alpha\lambda} u_\lambda\right) u^\mu \right]. \tag{1}$$
Because $a^\mu \equiv \hat{F}^{\mu\nu} u_\nu$ is orthogonal to $u^\mu$ ($u_\mu a^\mu = 0$), its invariant squared norm is spacelike: $-a_\alpha a^\alpha = \mathbf{a}^2 - (a^0)^2 \ge 0$, and the exact Lorentz-invariant Larmor radiated power is $P_{\rm rad}(\tau) = m_e c^2 \tau_0 (-a_\alpha a^\alpha) \ge 0$. Note $u_\mu \frac{du^\mu}{d\tau} \equiv 0$ identically, preserving $u_\mu u^\mu = 1$.

Consider a uniform background magnetic field $\mathbf{B}_0 = B_0 \hat{\mathbf{z}}$ ($\omega_B \equiv e B_0/(m_e c)$) and a vacuum-eigenmode plane electromagnetic wave (valid where $\omega_p \ll \omega$) propagating at oblique angle $\theta_B \in (0,\pi)$ to $\mathbf{B}_0$, with wave 4-vector $k^\mu = (\omega/c)(1, \sin\theta_B, 0, \cos\theta_B)$ and invariant phase $\phi \equiv k_\mu x^\mu = \omega t - (\omega/c)(x\sin\theta_B + z\cos\theta_B)$. The two orthogonal linear eigenmodes with arbitrary envelope/waveform $f(\phi)$ are:
- **X-mode:** $\mathbf{E}_w = E_0 f(\phi)\hat{\mathbf{y}}$, $\mathbf{B}_w = E_0 f(\phi)(-\cos\theta_B\hat{\mathbf{x}} + \sin\theta_B\hat{\mathbf{z}})$.
- **O-mode:** $\mathbf{E}_w = E_0 f(\phi)(\cos\theta_B\hat{\mathbf{x}} - \sin\theta_B\hat{\mathbf{z}})$, $\mathbf{B}_w = E_0 f(\phi)\hat{\mathbf{y}}$.

Apply a Lorentz boost along $\mathbf{B}_0 = B_0\hat{\mathbf{z}}$ with velocity $\beta_b = \cos\theta_B$ and Lorentz factor $\gamma_b = 1/\sin\theta_B$ into the **perpendicular-propagation frame $K_\perp$** (where $k_z' = 0$, $k_x' = \omega'/c$, $\omega' = \omega\sin\theta_B$, $\phi = \omega'(t' - x'/c)$):
1. The background magnetic field is strictly invariant: $\mathbf{B}_0' = B_0\hat{\mathbf{z}}$.
2. The wave electric amplitude transforms as $E_0' = E_0\sin\theta_B$, leaving the dimensionless wave strength parameter Lorentz invariant:
   $$a_0' = \frac{e E_0'}{m_e c \omega'} = \frac{e E_0}{m_e c \omega} = a_0. \tag{2}$$
3. The dimensionless cyclotron frequency in $K_\perp$ is $b_\perp \equiv \omega_B / \omega' = \omega_B/(\omega\sin\theta_B)$, and the dimensionless radiation-reaction parameter is $\varepsilon_{\rm rad}' \equiv \tau_0 \omega' = \tau_0\omega\sin\theta_B$.
4. The Lorentz-invariant field-amplitude ratio is
   $$\eta \equiv \frac{a_0}{b_\perp} = \frac{E_0'}{B_0} = \frac{E_0\sin\theta_B}{B_0}, \tag{3}$$
   which enters the electromagnetic invariants directly:
   - **X-mode:** $\mathbf{E}' = (0, E_0' f(\phi), 0)$, $\mathbf{B}' = (0, 0, B_0 + E_0' f(\phi))$, so $B^2 - E^2 = B_0^2[1 + 2\eta f(\phi)]$ and $\mathbf{E}\cdot\mathbf{B} = 0$. Electric-dominated wave troughs ($E^2 > B^2$) occur for sinusoidal $f(\phi)=\sin\phi$ if and only if $\eta > 1/2$.
   - **O-mode:** $\mathbf{E}' = (0, 0, -E_0' f(\phi))$, $\mathbf{B}' = (0, E_0' f(\phi), B_0)$, so $B^2 - E^2 = B_0^2 > 0$ at all phases, while $\mathbf{E}\cdot\mathbf{B} = -B_0 E_0' f(\phi) \neq 0$.
5. A plasma particle initially streaming along $\mathbf{B}_0$ in the lab frame with velocity $\beta_p\hat{\mathbf{z}}$ and Lorentz factor $\gamma_p$ enters $K_\perp$ with parallel 4-velocity and initial Lorentz factor
   $$u_{z0}' = \frac{\gamma_p(\beta_p - \cos\theta_B)}{\sin\theta_B}, \qquad \gamma_0' = \sqrt{1 + (u_{z0}')^2} = \frac{\gamma_p(1 - \beta_p\cos\theta_B)}{\sin\theta_B} = \frac{D_p}{\sin\theta_B} = \cosh(\xi_p - \xi_b) \ge 1, \tag{4}$$
   where $D_p \equiv \gamma_p(1 - \beta_p\cos\theta_B)$ is the plasma-rest-frame Doppler factor ($\omega_p = D_p\omega$), $\tanh\xi_p = \beta_p$, and $\tanh\xi_b = \cos\theta_B$. Crucially, $\gamma_0'(\gamma_p,\theta_B)$ is non-monotonic in $\gamma_p$: it achieves its unique minimum $\gamma_0' = 1$ ($u_{z0}' = 0$, $D_{p,\min} = \sin\theta_B$) at $\gamma_p = 1/\sin\theta_B$, and grows linearly as $\gamma_0' \approx \frac{1}{2}\gamma_p\theta_B$ for $\gamma_p \gg 1/\theta_B$.

---

### 2. Proof of Theorems 1, 2, and 3 (X-Mode Covariant Decay, Wave Extraction, and RR-Free Isomorphism)

#### Theorem 1 (Exact Covariant Parallel-Momentum Decay)
For an arbitrary X-mode wave $E_y(\phi) = E_0 f(\phi)$ in the lab frame, the field tensor components satisfy $F^{30} = E_z = 0 = \cos\theta_B F^{00}$, $F^{31} = -B_y = 0 = \cos\theta_B F^{01}$, $F^{32} = B_x = -E_0 f(\phi)\cos\theta_B = \cos\theta_B(-E_y) = \cos\theta_B F^{02}$, and $F^{33} = 0 = \cos\theta_B F^{03}$. Defining the constant spacelike covector $n_\mu \equiv (-\cos\theta_B, 0, 0, 1)$, we have
$$n_\mu \hat{F}^{\mu\nu}(x) = -\cos\theta_B\,\hat{F}^{0\nu}(x) + \hat{F}^{3\nu}(x) \equiv 0 \quad \forall\,\nu \in \{0,1,2,3\},\;\forall\,x. \tag{5}$$
Equivalently, in $K_\perp$, $\hat{F}'^{3\nu} \equiv 0$ identically. Contracting Eq. (1) with $n_\mu$ annihilates the Lorentz term $n_\mu\hat{F}^{\mu\nu}u_\nu$, the field-derivative LL term $n_\mu(\partial_\lambda\hat{F}^{\mu\nu})u^\lambda u_\nu = \partial_\lambda(n_\mu\hat{F}^{\mu\nu})u^\lambda u_\nu$, and the quadratic LL term $n_\mu\hat{F}^{\mu\nu}\hat{F}_{\nu\lambda}u^\lambda$ simultaneously. Only the radiative damping term survives:
$$\frac{d(n_\mu u^\mu)}{d\tau} = -\frac{P_{\rm rad}(\tau)}{m_e c^2}\,(n_\mu u^\mu). \tag{6}$$
Since $n_\mu u^\mu = u_z - \gamma\cos\theta_B = (\sin\theta_B)\,u_z'$, integrating Eq. (6) over proper time $\tau$ yields the exact closed-form identity
$$u_z'(\tau) = u_{z0}' \exp\!\left(-I_\tau(\tau)\right), \qquad I_\tau(\tau) \equiv \int_0^\tau \frac{P_{\rm rad}(\tau')}{m_e c^2}\,d\tau' = \int_0^{t'} \frac{P_{\rm rad}(t'')}{\gamma'(t'') m_e c^2}\,dt'' \ge 0. \tag{7}$$
Because $I_\tau(\tau)$ is strictly non-decreasing and Lorentz invariant, whenever $I_\tau \gg 1$ over the FRB pulse duration, $u_z' \to 0$ exponentially regardless of $u_{z0}'$, locking the particle onto the unique global radiative attractor $u_z' = 0 \iff \beta_z = \cos\theta_B$ ($\gamma_\parallel = 1/\sin\theta_B$).

#### Theorem 2 (Exact Wave-Energy Extraction Identity and Lab Optical Depth)
In the lab frame, the static magnetic field $\mathbf{B}_0$ does zero work, so the energy extracted from the electromagnetic wave by one particle over a finite pulse of invariant phase duration $\Delta\phi = \omega T_{\rm lab}$ is the work of $\mathbf{E}_w$: $\Delta E_{\rm wave}^{\rm lab} = c\int q (\mathbf{u}\cdot\mathbf{E}_w)\,d\tau$. Because $u_y = u_y'$ and $E_y = E_y'/\sin\theta_B$,
$$\Delta E_{\rm wave}^{\rm lab} = \frac{1}{\sin\theta_B} c \int q E_y' u_y'\,d\tau = \frac{1}{\sin\theta_B}\left(\Delta E_{\rm rad}' + m_e c^2 \Delta\gamma'\right), \tag{8}$$
up to the $O(\varepsilon_{\rm rad}')$ Schott/non-damping LL boundary terms (which vanish for a pulse starting and ending in vacuum). Equivalently, inverse-boosting the emitted radiation 4-momentum $dP_{\rm rad}'^\mu/d\tau = (P_{\rm rad}/c)u'^\mu$ from $K_\perp$ to the lab frame gives $\Delta E_{\rm rad}^{\rm lab} + m_e c^2 \Delta\gamma_{\rm lab} - \sin^{-1}\theta_B(\Delta E_{\rm rad}' + m_e c^2 \Delta\gamma') = \cot\theta_B(c\Delta P_{\rm rad,z}' + m_e c^2 \Delta u_z') \equiv 0$, because Eq. (6) implies $m_e c \frac{du_z'}{d\tau} + \frac{dP_{\rm rad,z}'}{d\tau} \equiv 0$ identically.

As the pulse front advances by lab distance $dr$ along $\hat{\mathbf{k}}$, particles streaming upstream with lab density $n_{\rm lab}$ and velocity $\beta_p\hat{\mathbf{z}}$ cross the pulse front at flux $n_{\rm lab}(1 - \beta_p\cos\theta_B)\,dr$ per unit area, and every swept particle traverses the identical invariant phase interval $\Delta\phi = \omega T_{\rm lab}$. With lab pulse fluence $S_{\rm lab} T_{\rm lab} = \frac{c E_0^2}{8\pi}\frac{\Delta\phi}{\omega} = \frac{\varepsilon_{\rm rad}' m_e c^2 a_0^2 \Delta\phi}{2\sigma_T \sin\theta_B}$, the exact fractional wave-energy attenuation per unit lab distance is
$$\frac{d\tau_{\rm eff}}{dr} = n_{\rm lab}(1 - \beta_p\cos\theta_B)\,\sigma_{\rm eff}^{\rm lab}, \qquad \frac{\sigma_{\rm eff}^{\rm lab}}{\sigma_T} = \frac{2\left(\Delta E_{\rm rad}' + m_e c^2 \Delta\gamma'\right)}{\varepsilon_{\rm rad}' m_e c^2 a_0^2 \Delta\phi}. \tag{9}$$
In steady state on the $u_z'=0$ radiative attractor ($\Delta\gamma' \approx 0$), Eq. (9) reduces to $\sigma_{\rm eff}^{\rm lab}/\sigma_T = 2\Delta I_t/(\varepsilon_{\rm rad}' a_0^2 \Delta\phi) = (\sigma_t/\sigma_T)\langle d(\omega' t')/d\phi \rangle$, where $\sigma_t = \langle P_{\rm rad}\rangle_{t'}/\langle S'\rangle$ is the $K_\perp$ time-averaged cross section and $d(\omega' t')/d\phi = \gamma'/\kappa'$ is the forward-surfing time-dilation factor.

#### Theorem 3 (Exact RR-Free 3D-to-2D Isomorphism)
Set $\tau_0 = 0$ in $K_\perp$ for X-mode. Defining the light-cone variable $\kappa' \equiv \gamma' - u_x' = \frac{1}{\omega'}\frac{d\phi}{d\tau}$, the exact Lorentz equations become $u_z' \equiv u_{z0}' = \mathrm{const}$ and
$$\frac{d\kappa'}{d\phi} = -b_\perp \frac{u_y'}{\kappa'}, \qquad \frac{du_y'}{d\phi} = a_0 f(\phi) - b_\perp \frac{u_x'}{\kappa'}, \qquad u_x' = \frac{1 + (u_y')^2 + (u_{z0}')^2 - (\kappa')^2}{2\kappa'}. \tag{10}$$
Dividing all transverse 4-velocity components by $\gamma_0' = \sqrt{1+(u_{z0}')^2}$—i.e., $(\tilde{\kappa},\tilde{u}_x,\tilde{u}_y,\tilde{\gamma}) \equiv (\kappa',u_x',u_y',\gamma')/\gamma_0'$—satisfies $\tilde{\gamma}^2 - \tilde{u}_x^2 - \tilde{u}_y^2 = 1$ and transforms Eq. (10) identically into the 2D perpendicular static ($\gamma_p = 1$, $u_z' = 0$) system with rescaled parameters
$$\tilde{a}_0 = \frac{a_0}{\gamma_0'}, \qquad \tilde{b} = \frac{b_\perp}{\gamma_0'} = \frac{\omega_B}{\gamma_0'\omega'} = \frac{\omega_B}{\omega_p}, \qquad \frac{\tilde{a}_0}{\tilde{b}} = \frac{a_0}{b_\perp} = \eta. \tag{11}$$
Because $d/d(\omega'\tau) = \kappa'\,d/d\phi = \gamma_0'\tilde{\kappa}\,d/d\phi$, every 4-acceleration component scales as $(\gamma_0')^2$, so the radiated power scales as $P_{\rm rad} = (\gamma_0')^4 P_{\rm rad}^{(\perp)}(\tilde{a}_0,\tilde{b})$.

---

### 3. Proof of Theorem 4 (Closed-Form Sub-Critical Relativistic Drift Cross Section)

Consider $\eta = E_0\sin\theta_B/B_0 < 1/2$ and $\tilde{b} \gg 1$ with sinusoidal wave $f(\phi) = \sin\phi$ and weak cooling ($I_\tau \ll 1$). At every phase $\phi$, the $\mathbf{E}'\times\mathbf{B}'$ drift velocity $\beta_E(\phi) = E_y'/B_z' = \eta\sin\phi/(1+\eta\sin\phi)$ is strictly subluminal, giving the leading-order guiding-center trajectory in rescaled variables:
$$\tilde{u}_{x,E}(\phi) = \frac{\eta\sin\phi}{\sqrt{1+2\eta\sin\phi}}, \qquad \tilde{\gamma}_E(\phi) = \frac{1+\eta\sin\phi}{\sqrt{1+2\eta\sin\phi}}, \qquad \tilde{\kappa}_E(\phi) = \frac{1}{\sqrt{1+2\eta\sin\phi}}. \tag{12}$$
Substituting $\tilde{\kappa}_E(\phi)$ into the first relation of Eq. (10) determines the $O(\tilde{b}^{-1})$ polarization drift:
$$\tilde{u}_y(\phi) = -\frac{\tilde{\kappa}_E}{\tilde{b}}\frac{d\tilde{\kappa}_E}{d\phi} = -\frac{1}{2\tilde{b}}\frac{d}{d\phi}\!\left(\frac{1}{1+2\eta\sin\phi}\right) = \frac{\eta\cos\phi}{\tilde{b}(1+2\eta\sin\phi)^2}. \tag{13}$$
In $K_\perp$, the exact dimensionless invariant squared acceleration is $a_{\rm sq} \equiv (-a_\mu a^\mu)/(\omega')^2 = (a_y')^2 + (u_y')^2 b_\perp(b_\perp + 2 a_0\sin\phi)$. Since $\tilde{a}_y = \tilde{\kappa}\,d\tilde{u}_y/d\phi = O(\tilde{b}^{-1})$ while $\tilde{u}_y \tilde{b} = O(1)$, the leading-order invariant squared acceleration is
$$a_{\rm sq}(\phi) = (\gamma_0')^4 \left[\frac{\eta^2\cos^2\phi}{(1+2\eta\sin\phi)^3} + O(\tilde{b}^{-2})\right]. \tag{14}$$
Now evaluate the wave-extracted energy in Eq. (8) over a pulse (or secularly per cycle) in the weak-cooling regime $I_\tau \ll 1$: by Eq. (7), $\Delta u_z' = -u_{z0}' I_\tau$, so once the wave ramps down (or secularly on the flat top), the kinetic energy lost from parallel motion is $m_e c^2\Delta\gamma' = m_e c^2 (u_{z0}'/\gamma_0')\Delta u_z' = -m_e c^2 \frac{(u_{z0}')^2}{\gamma_0'} I_\tau$. Combining $\Delta E_{\rm rad}'$ and $m_e c^2\Delta\gamma'$ in Eq. (9) gives the exact integrand weight
$$\frac{\gamma'(\phi) - (u_{z0}')^2/\gamma_0'}{\kappa'(\phi)} = \frac{1}{(\gamma_0')^2}\left[ \frac{1}{\tilde{\kappa}_E(\phi)} + (\gamma_0')^2 \left(\frac{\tilde{\gamma}_E(\phi)}{\tilde{\kappa}_E(\phi)} - \frac{1}{\tilde{\kappa}_E(\phi)}\right) \right] = \frac{1 + \eta\sin\phi + (u_{z0}')^2(1 + \eta\sin\phi - \sqrt{1+2\eta\sin\phi})}{(\gamma_0')^2}. \tag{15}$$
Multiplying Eqs. (14) and (15), substituting $\eta^2/a_0^2 = b_\perp^{-2}$ and $(\gamma_0')^2/b_\perp^2 = \tilde{b}^{-2} = (\omega_p/\omega_B)^2$, and averaging over $\phi \in [0, 2\pi]$ yields
$$\frac{\sigma_{\rm drift}^{\rm lab}(\eta, \gamma_p, \theta_B)}{\sigma_T} = \left(\frac{\omega_p}{\omega_B}\right)^2 \left[ F(\eta) + (u_{z0}')^2 G(\eta) \right] \left(1 + O(\tilde{b}^{-2})\right), \tag{16}$$
where the two dimensionless integrals evaluate in closed form for all $0 \le \eta < 1/2$ (setting $u = 2\eta < 1$):
1. Splitting $1+\eta\sin\phi = \frac{1}{2} + \frac{1}{2}(1+u\sin\phi)$ and integrating by parts gives
   $$F(\eta) \equiv \frac{1}{\pi}\int_0^{2\pi}\frac{\cos^2\phi\,(1+\eta\sin\phi)}{(1+2\eta\sin\phi)^3}\,d\phi = \frac{1}{2\pi}\int_0^{2\pi}\frac{\cos^2\phi}{(1+u\sin\phi)^2}\,d\phi + \frac{1}{2\pi}\int_0^{2\pi}\frac{\cos^2\phi}{(1+u\sin\phi)^3}\,d\phi$$
   $$= \frac{1}{\sqrt{1 - 4\eta^2}\left(1 + \sqrt{1 - 4\eta^2}\right)} + \frac{1}{2(1 - 4\eta^2)^{3/2}} = 1 + \frac{9}{2}\eta^2 + O(\eta^4). \tag{17}$$
2. Expanding $(1 + u\sin\phi)^{-5/2}$ in a binomial series and integrating term-by-term with $\frac{1}{\pi}\int_0^{2\pi}\cos^2\phi\sin^{2m}\phi\,d\phi = (1/2)_m/(2)_m$ cancels $(1/2)_m$ identically, giving
   $$H(\eta) \equiv \frac{1}{\pi}\int_0^{2\pi}\frac{\cos^2\phi}{(1+2\eta\sin\phi)^{5/2}}\,d\phi = \sum_{m=0}^\infty \frac{(5/4)_m (7/4)_m}{(2)_m\,m!}(4\eta^2)^m = {}_2F_1\!\left(\frac{5}{4},\frac{7}{4};2;4\eta^2\right) = 1 + \frac{35}{8}\eta^2 + O(\eta^4), \tag{18}$$
   and hence
   $$G(\eta) \equiv F(\eta) - H(\eta) = \frac{1}{8}\eta^2 + \frac{105}{128}\eta^4 + O(\eta^6) > 0 \quad (\forall\,\eta \in (0, 1/2)). \tag{19}$$
Both $F(\eta)$ and $G(\eta)$ diverge as $\frac{1}{2}(1-4\eta^2)^{-3/2}$ as $\eta \to 1/2^-$. Notice the physical meaning of $(u_{z0}')^2 G(\eta)$: for $\eta \ll 1$, $(u_{z0}')^2 G(\eta) \approx \frac{1}{8}(u_{z0}')^2 \eta^2$, which equals $\frac{1}{8}(E_0\cos\theta_B/B_0)^2$ for static plasma ($\gamma_p = 1$, $u_{z0}' = -\cot\theta_B$) and $\frac{1}{8}(D_p E_0/B_0)^2 = \frac{1}{8}(E_{w,p}/B_0)^2$ for fast outflows ($\gamma_p \gg 1/\theta_B$, $u_{z0}' \approx \frac{1}{2}\gamma_p\theta_B$). Only at $\gamma_p = 1/\sin\theta_B$ ($u_{z0}' = 0$) does this nonlinear outflow enhancement vanish.

In the linear limit ($\eta \to 0$), Eq. (9) with Eq. (16) gives $d\tau_{\rm drift}/dr \propto (1-\beta_p\cos\theta_B) D_p^2 = D_p^3/\gamma_p \approx (1+\gamma_p^2\theta_B^2)^3/(8\gamma_p^4)$ for $\gamma_p \gg 1$, $\theta_B \ll 1$. Differentiating $(1+x^2)^3/x^4$ with respect to $x = \gamma_p\theta_B$ yields $(x^2 - 2)(x^2 + 1)^2 = 0$, proving a unique minimum at $\gamma_{p,\rm opt}^{\rm lin} = \sqrt{2}/\theta_B$ (exact numerical minimum $14.133$ vs. $14.142$ at $\theta_B = 0.1$) and quadratic growth $d\tau_{\rm drift}/dr \propto \gamma_p^2\theta_B^6$ for $\gamma_p > \sqrt{2}/\theta_B$, before hitting Doppler-shifted cyclotron resonance $\omega_p = \omega_B$ ($\tilde{b} = 1$) at $\gamma_{p,\rm res} \approx 2\omega_B/(\theta_B^2\omega)$. At finite $\eta$, $(u_{z0}')^2 G(\eta)$ drives even steeper $\gamma_p^4$ growth for $\gamma_p \gg 1/\theta_B$.

---

### 4. Proof of Theorem 5 (Complex-Time WKB Adiabatic Breakdown and Sub-Critical Bistability)

In the instantaneous $\mathbf{E}'\times\mathbf{B}'$-drift rest frame at phase $\phi$ ($\eta < 1/2$), the electric field vanishes and the pure magnetic field is $B_{\rm rest}(\phi) = \sqrt{(B')^2 - (E')^2} = B_0\sqrt{1+2\eta f(\phi)}$, so the proper-time cyclotron frequency is $\omega_{B,\rm rest}(\phi) = \omega_B\sqrt{1+2\eta f(\phi)}$. Using $d\phi/d\tau = \omega'\kappa_E'(\phi) = \omega'\gamma_0'/\sqrt{1+2\eta f(\phi)}$, the exact local gyrophase advance per unit wave phase $\phi$ is
$$\frac{d\psi_L}{d\phi} = \frac{\omega_{B,\rm rest}(\phi)}{d\phi/d\tau} = \tilde{b}\left[1 + 2\eta f(\phi)\right]. \tag{20}$$
For a sinusoidal trough $f(-\frac{\pi}{2} + z) = -\cos z$, the complex turning point where $B_{\rm rest} = 0$ lies on the imaginary axis at $z_* = i y_*$ with $\cosh y_* = 1/(2\eta)$. Integrating Eq. (20) to the Stokes turning point yields the exact Landau–Zener / WKB non-adiabatic action governing violation of magnetic moment invariance ($\Delta\gamma_{\rm non-ad} \propto \exp(-S_{\rm WKB})$):
$$S_{\rm WKB}(\eta,\tilde{b}) = 2\left|\operatorname{Im}\int_0^{z_*} \tilde{b}(1 - 2\eta\cos z)\,dz\right| = 2\tilde{b}\left[\operatorname{arccosh}\!\left(\frac{1}{2\eta}\right) - \sqrt{1 - 4\eta^2}\right]. \tag{21}$$
Setting $\delta = 1 - 2\eta \ll 1$ gives $\operatorname{arccosh}(1/(1-\delta)) - \sqrt{2\delta - \delta^2} = \frac{2\sqrt{2}}{3}\delta^{3/2} + O(\delta^{5/2})$, proving the asymptotic breakdown boundary
$$S_{\rm WKB}(\eta,\tilde{b}) \simeq \frac{4\sqrt{2}}{3}\,\tilde{b}\,(1 - 2\eta)^{3/2} \lesssim S_c = O(1) \quad \Longleftrightarrow \quad \eta_{\rm break}(\tilde{b}) \simeq \frac{1}{2} - \left(\frac{3 S_c}{4\sqrt{2}}\right)^{2/3} \tilde{b}^{-2/3}. \tag{22}$$
Because $\tilde{b} = b_\perp/\gamma_0'$ peaks at $\gamma_p = 1/\sin\theta_B$ and drops as $2 b_\perp/(\gamma_p\theta_B)$ for $\gamma_p \gg 1/\theta_B$, an over-fast outflow reduces $S_{\rm WKB}$ below the breakdown threshold even when $\eta < 1/2$. Once a charge leaves the cold guiding-center manifold (either via $S_{\rm WKB} \lesssim 4$ or via an initial transverse Lorentz factor $u_\perp' \gg 1$), its relativistic Larmor frequency drops to $\omega_B/\gamma'$, enabling repeating Airy stationary-phase resonances near $\beta_x' \approx 1$ even at $\eta < 1/2$. These sustain a **bistable hot radiative attractor** at $u_z' = 0$ ($\sigma_{\rm LL} \sim 10^9\,\sigma_T$, Check 5 in `verify.py`), separated by a $>10^{14}$-fold hysteresis gap from the cold drift manifold.

---

### 5. Supercritical ($\eta > 1/2$) Radiation-Reaction Attractor, Surfing Reversal, O-Mode Breakout, and Magnetospheric Escape Ceilings

1. **Supercritical $\gamma_p$-Collapse and Irreducible Floor:** When $\eta > 1/2$, particles undergo repeating wave-Larmor resonances in $K_\perp$, accelerating rapidly to $\gamma_{\rm rad}' \sim 2\text{--}5\times 10^4$ (for $L_{\rm iso} = 10^{40}\text{--}10^{43}\,\mathrm{erg\,s^{-1}}$ at $r=3\times 10^9\,\mathrm{cm}$, $\theta_B=0.1$, $\nu=1\,\mathrm{GHz}$), with Larmor-averaged cross section $\sigma_t/\sigma_T \simeq (\gamma_{\rm rad}')^2(\frac{3}{2} + 2/\eta^2)$ and classical validity verified directly via the invariant quantum parameter $\chi_{\rm QED} = (\hbar\omega'/(m_e c^2))\sqrt{a_{\rm sq}} \le 1.2\times 10^{-3} \ll 1$. The cooling time $t_{\rm cool} = (\omega\,dI_\tau/d\phi)^{-1} \sim 0.03\,\mu\mathrm{s}$ (at $L_{\rm iso}=10^{42}\,\mathrm{erg\,s^{-1}}$) is $\sim 3\times 10^4$ times shorter than a $1\,\mathrm{ms}$ FRB, driving $u_z' \to 0$ by Theorem 1. Consequently, $\sigma_{\rm eff}^{\rm lab}$ becomes strictly independent of $\gamma_p$, and Eq. (9) yields the **irreducible supercritical optical-depth floor** as $\gamma_p \to \infty$:
   $$\frac{d\tau_{\rm eff}}{dr} = n_{\rm lab}(1 - \beta_p\cos\theta_B)\,\sigma_{\rm eff}^{\rm lab} \;\ge\; n_{\rm lab}(1 - \cos\theta_B)\,\sigma_{\rm eff}^{\rm lab} \approx \frac{1}{2}\theta_B^2\,n_{\rm lab}\,\sigma_{\rm eff}^{\rm lab}. \tag{23}$$
2. **Radiation-Pressure Surfing Reversal ($a_0 > \gamma_{\rm rad}'$):** When $a_0 \lesssim \gamma_{\rm rad}'$ ($L_{\rm iso} \le 10^{43}\,\mathrm{erg\,s^{-1}}$ at $r=3\times 10^9\,\mathrm{cm}$), particles execute quasi-closed Larmor orbits with $\langle d(\omega' t')/d\phi\rangle = \langle\gamma'/\kappa'\rangle \approx 1.0\text{--}1.1$, so $\sigma_{\rm eff}^{\rm lab} \approx \sigma_t$ declines with $L_{\rm iso}$. Once $a_0 \gg \gamma_{\rm rad}'$ ($L_{\rm iso} \ge 10^{44}\,\mathrm{erg\,s^{-1}}$, $a_0 \ge 7.6\times 10^4$), radiation pressure pushes particles forward along $+\hat{\mathbf{k}}'$, driving $\langle dT/d\phi\rangle = 12.02$ ($10^{44}$) and $127.93$ ($10^{45}$). Because each swept particle remains inside the finite pulse $\Delta\phi = \omega T_{\rm lab}$ for $\langle dT/d\phi\rangle$ times longer in $K_\perp$ time, the true wave-attenuation cross section $\sigma_{\rm eff}^{\rm lab} = \sigma_t\langle dT/d\phi\rangle$ reverses its decline and rises to $2.86\times 10^9\,\sigma_T$ ($10^{44}$) and $1.07\times 10^{10}\,\sigma_T$ ($10^{45}$).
3. **O-Mode Ponderomotive Breakout:** In $K_\perp$ for O-mode ($\mathbf{E}' = -E_0' f(\phi)\hat{\mathbf{z}}$, $\mathbf{B}' = E_0' f(\phi)\hat{\mathbf{y}} + B_0\hat{\mathbf{z}}$), parallel oscillations $u_z' \sim a_0$ experience a ponderomotive $\mathbf{v}_z'\times\mathbf{B}_w'$ force $a_x' \sim a_0 u_z' \sim a_0^2$, driving transverse momentum $u_\perp' \sim a_0^2/b_\perp$. For $\zeta_O \equiv a_0^2/b_\perp = a_0\eta \ll 1$, motion stays 1D along $\mathbf{B}_0$ with $\sigma_O \sim \sigma_T/(\gamma_0')^2$; once $\zeta_O \gtrsim 1$, magnetic confinement breaks and $\sigma_O$ surges toward $\sim a_0^2\sigma_T$ (Check 6: $2.34\times 10^7$ to $1.74\times 10^{12}$ times larger than X-mode inside $\eta < 1/2$).
4. **Broadband Synchrotron Breit–Wheeler Pair-Avalanche Threshold:** In $K_\perp$, electrons on the $u_z'=0$ attractor radiate synchrotron/nonlinear-Compton photons beamed into the $x'$–$y'$ plane (isotropic in azimuth $\psi$) with power-weighted critical energy $E_c' = \frac{3}{2}\gamma'\chi_{\rm QED} m_e c^2$ and normalized synchrotron energy spectrum $p_E(x) = \frac{9\sqrt{3}}{8\pi} F_{\rm syn}(x)$ ($x = E/E_c'$, $F_{\rm syn}(x) = x\int_x^\infty K_{5/3}(t)\,dt$, $\int_0^\infty p_E(x)\,dx = 1$). Because photons in the $x'$–$y'$ plane collide at random azimuths $\Delta\psi$ with $\langle 1 - \cos\Delta\psi\rangle = 1$, the number of $e^+e^-$ pairs created per seed electron across the $K_\perp$ pulse slab thickness $\Delta x' = \min(c T_{\rm FRB}/\sin\theta_B, r)$ at upstream density $n_\perp = \mathcal{M} n_{\rm GJ}(1-\beta_p\cos\theta_B)/\sin\theta_B$ is estimated as
   $$\mathcal{G}_{\rm syn}(\mathcal{M}) = \frac{1}{2} n_\perp \sigma_T \Delta x' \left(\frac{\Delta E_{\rm rad}'}{E_c'}\right)^2 K_{\rm BW}^{\rm syn}\!\left(\frac{E_c'}{m_e c^2}\right), \tag{24}$$
   where $K_{\rm BW}^{\rm syn}(\xi) = \iint_0^\infty \frac{p_E(x_1)}{x_1}\frac{p_E(x_2)}{x_2}\,\Phi_{\rm BW}^{\rm plane}(\xi^2 x_1 x_2)\,dx_1\,dx_2$ integrates the exact Breit–Wheeler cross section over all azimuthal collision angles and photon pairs. Self-igniting pair avalanches occur whenever $\mathcal{G}_{\rm syn}(\mathcal{M}) \gtrsim 1 \iff \mathcal{M} \gtrsim \mathcal{M}_{\rm aval} \equiv 1/\mathcal{G}_{\rm syn}(1)$.
5. **Exact Dipole Light-Cylinder Sub-Critical Ceiling:** For a dipolar field $B_0(r) = B_*(R_*/r)^3$ and wave field $E_0(r) = \sqrt{2 L_{\rm iso}/(c r^2)}$, the sub-critical condition $\eta(r) = E_0(r)\sin\theta_B(r)/B_0(r) < 1/2$ yields the exact luminosity ceiling
   $$L_{\rm iso} < L_{\rm sub}(r, B_*, \theta_B) = \frac{c B_*^2 R_*^6}{8 r^4 \sin^2\theta_B(r)}. \tag{25}$$
   Evaluating Eq. (25) at the light cylinder $R_{\rm LC} = c P/(2\pi)$ and recognizing the dipole spin-down luminosity $L_{\rm sd} \equiv c B_*^2 R_*^6 / R_{\rm LC}^4$ yields the exact identity
   $$L_{\rm sub}(R_{\rm LC}) = \frac{L_{\rm sd}}{8\sin^2\theta_B(R_{\rm LC})}. \tag{26}$$
   Because both $E_0(r)$ and the wind toroidal field $B_\phi(r) \approx B_0(R_{\rm LC}) R_{\rm LC}/r$ scale as $r^{-1}$ outside $R_{\rm LC}$, $E_0/B_\phi = \sqrt{2 L_{\rm iso}/L_{\rm sd}}$ remains constant throughout the magnetar wind, making $L_{\rm sub}(R_{\rm LC})$ the bottleneck for sub-critical magnetospheric escape.

### Explicit Scope and Assumptions
- Test-particle electrodynamics in vacuum eigenmodes ($\omega_p \ll \omega$, neglecting collective wave dispersion, filamentation, and induced Compton/Brillouin scattering, which provide *additional* opacity channels analyzed by Ishizaki & Ioka 2024 and Nishiura & Ioka 2026).
- Uniform local $\mathbf{B}_0$ over individual wavelengths/Larmor radii ($\lambda \sim 30\,\mathrm{cm} \ll r_L \ll r \sim 10^9\,\mathrm{cm}$).
- Classical Landau–Lifshitz radiation reaction (verified explicitly across all runs via $\chi_{\rm QED} \le 1.2\times 10^{-3} \ll 1$).
- Equation (24) is a slab-averaged synchrotron-spectrum Breit–Wheeler pair-avalanche estimate assuming azimuthal isotropy of emitted photons in the $x'$–$y'$ Larmor plane (appropriate for $u_z' = 0$ and $\gamma' \sim \gamma_{\rm rad}'$, while noting that at $L_{\rm iso} \ge 10^{44}\,\mathrm{erg\,s^{-1}}$ forward surfing narrows azimuthal beaming along $+\hat{\mathbf{x}}'$, which can modify the geometric prefactor of Eq. (24) while direct scattering already reaches $\sigma_{\rm eff}^{\rm lab} \sim 10^{10}\,\sigma_T$, $\mathcal{M}_{\rm dir} = 1.1\times 10^4$).

## Verification

`/workspace/submission/PC-000078/verify.py` (Python 3, using only standard library, `numpy`, and `scipy`, zero network access) independently verifies all seven analytical and numerical pillars with strict assertions:
- **CHECK 1:** Direct Lab-frame vs. $K_\perp$-frame full covariant LL Lorentz invariance, Theorem 1 ($u_z'(\tau) = u_{z0}'\exp(-I_\tau)$), Theorem 2 ($\Delta E_{\rm wave}^{\rm lab} = (\Delta E_{\rm rad}' + m_e c^2\Delta\gamma')/\sin\theta_B$), and Theorem 3 (RR-free 3D-to-2D isomorphism).
- **CHECK 2:** Taylor coefficients and full numerical verification of Theorem 4 ($\sigma_{\rm drift}^{\rm lab}/\sigma_T = (\omega_p/\omega_B)^2[F(\eta) + (u_{z0}')^2 G(\eta)]$) across $\eta \in \{0.10, 0.25, 0.35\}$ and $u_{z0}' \in \{-3, 0, 5\}$, plus non-monotonic minimum $\gamma_{p,\rm opt}^{\rm lin} = \sqrt{2}/\theta_B$.
- **CHECK 3:** Asymptotic match of $S_{\rm WKB}(\eta,\tilde{b})$ as $\eta\to 1/2^-$ and direct verification of the single-trough Landau–Zener exponential law $\Delta\gamma \propto \exp(-S_{\rm WKB})$ at $\tilde{b} = 50$ and $\tilde{b} = 200$.
- **CHECK 4:** Real-CGS ($\nu = 1\,\mathrm{GHz}$, $r = 3\times 10^9\,\mathrm{cm}$, $B_*=10^{15}\,\mathrm{G}$, $L_{\rm iso}=10^{42}\,\mathrm{erg\,s^{-1}}$, $\theta_B=0.1$) direct integration across $\gamma_p \in \{1, 10, 100, 1000, 3000\}$ verifying $u_z' \to 0$, $\gamma_p$-independence of $\sigma_{\rm LL}$, classicality $\chi_{\rm QED} \ll 1$, and $36.7\times\text{--}954\times$ enhancement over RR-free Qu, Kumar & Zhang (2022).
- **CHECK 5:** Real-CGS sub-critical ($\eta = 0.4506 < 1/2$) two-sided $\gamma_p$ corridor and $3.19\times 10^{14}$-fold hot-seed radiative bistability.
- **CHECK 6:** Real-CGS O-mode ponderomotive breakout ($\zeta_O > 1$) and $2.34\times 10^7\text{--}1.74\times 10^{12}\times$ O/X opacity contrast.
- **CHECK 7:** 5-phase ensemble-averaged real-CGS luminosity ladder ($10^{40}\text{--}10^{45}\,\mathrm{erg\,s^{-1}}$), radiation-pressure surfing reversal ($\langle dT/d\phi\rangle = 127.93$ at $10^{45}$), exact synchrotron-spectrum Breit–Wheeler kernel $K_{\rm BW}^{\rm syn}$ and pair-avalanche threshold $\mathcal{M}_{\rm aval}$, SGR 1935+2154 benchmark escape, and light-cylinder sub-critical ceiling $L_{\rm sub}(R_{\rm LC}) = L_{\rm sd}/(8\sin^2\theta_B)$.

Exact verbatim output of `python3 /workspace/submission/PC-000078/verify.py`:

```text
========================================================================================
PC-000078 VERIFICATION SUITE: COVARIANT LORENTZ-LANDAU-LIFSHITZ FRB ESCAPE BOUNDS
========================================================================================

[CHECK 1] Exact Covariant Theorems (Theorem 1 & Theorem 2)
  Lab <-> K_perp Lorentz invariance: rel_err(u_z') = 5.59e-08, rel_err(I_tau) = 1.73e-10
  Theorem 1 [u_z'=u_z0'*exp(-I_tau)]: u_z0'=2.926125 -> u_z'=1.088046, pred=1.088046, rel_err=2.00e-11
  Theorem 2 [W_lab=(I_t'+dgam')/sin(th)]: W_lab=1217.985865, RHS=1217.983222, rel_err=2.17e-06
  Theorem 3 [RR-free 3D<->2D isomorphism]: rel_err(kappa/gam0')=1.17e-07, rel_err(I_t/gam0'^4)=3.36e-07

[CHECK 2] Closed-Form Sub-Critical X-Mode Drift Formula: sigma/sigma_T = (omega_p/omega_B)^2 [F(eta) + u_z0'^2 G(eta)]
  Taylor coefficients at eta=1e-3: F2=4.50002000 (exact 4.50000000), G2=0.12500195 (exact 0.12500000)
    eta    uz0  b_til |      num/lin     F+uz^2*G   rel_err
   0.10    0.0  600.0 |    1.0471024    1.0470914  1.05e-05
   0.25    0.0  600.0 |    1.3886499    1.3886025  3.42e-05
   0.35    0.0  600.0 |    2.1900689    2.1897217  1.59e-04
   0.10   -3.0  189.7 |    1.0603492    1.0602347  1.08e-04
   0.25   -3.0  189.7 |    1.5759134    1.5752290  4.34e-04
   0.10    5.0  117.7 |    1.0839201    1.0836005  2.95e-04
   0.25    5.0  117.7 |    1.9097629    1.9070094  1.44e-03
   0.35    5.0  117.7 |    5.1534287    5.1113911  8.22e-03
  Linear dtau/dr ~ D_p^3/gamma_p minimum at theta_B=0.1: gamma_p_opt=14.133 (asymptotic sqrt(2)/theta_B=14.142)

[CHECK 3] Complex-Time WKB Non-Adiabatic Law: Delta_gamma_non-ad ~ exp(-S_WKB)
  Sinusoidal WKB asymptotics at 1-2*eta=1e-4: S_WKB=1.88570294e-06, (4*sqrt(2)/3)*delta^(3/2)=1.88561808e-06, rel_err=4.50e-05
  b_tilde     eta 1-2*eta |    S_WKB   Delta_gam
     50.0  0.4800   0.040 |    1.084  8.8714e-01
     50.0  0.4700   0.060 |    2.009  4.0915e-01
     50.0  0.4600   0.080 |    3.119  1.5132e-01
     50.0  0.4400   0.120 |    5.831  1.0816e-02
  -> b_tilde=50: fitted slope d(ln Delta_gam)/d(S_WKB) = -0.9340 (exact WKB prediction: -1.0000)
    200.0  0.4900   0.020 |    1.521  9.0103e-01
    200.0  0.4800   0.040 |    4.337  7.5252e-02
    200.0  0.4700   0.060 |    8.034  1.9192e-03
    200.0  0.4600   0.080 |   12.475  2.2197e-05
  -> b_tilde=200: fitted slope d(ln Delta_gam)/d(S_WKB) = -0.9735 (exact WKB prediction: -1.0000)

[CHECK 4] Real-CGS (nu=1 GHz) Supercritical Refutation of Qu+2022 Non-RR Conservatism
  r=3e9 cm, B*=1e15 G, L_iso=1e42 erg/s, nu=1 GHz, theta_B=0.1 rad:
  B0=3.704e+04 G, E0=2.723e+06 G, eta=7.339, a0=7621.2, b_perp=1038.5, eps_perp=3.931e-15
   gam_p     uz0 |  sig_LL/sT sig_QKZ/sT    LL/QKZ |    g_rms     uz_end  t_c(us)   chi_rms
       1   -9.97 |  1.561e+09  9.261e+08  1.69e+00 |  42606.5  -2.08e-23   0.0316  1.60e-04
      10   -0.00 |  1.769e+09  7.083e+10  2.50e-02 |  46619.6  -2.38e-28   0.0295  1.73e-04
     100    4.95 |  1.802e+09  2.634e+09  6.84e-01 |  47986.9   2.95e-24   0.0297  1.73e-04
    1000   50.04 |  1.551e+09  4.227e+07  3.67e+01 |  42222.3   6.85e-23   0.0322  1.65e-04
    3000  150.12 |  1.548e+09  1.623e+06  9.54e+02 |  44184.9   2.20e-23   0.0318  1.55e-04

[CHECK 5] Real-CGS Sub-Critical Two-Sided gamma_p Corridor & 10^14x Radiative Bistability
  r=3e9 cm, B*=1e15 G, L_iso=3.77e39 erg/s, nu=1 GHz, theta_B=0.1 rad -> eta=0.4506 < 0.5
   gam_p     uz0   b_til  S_WKB |   sig_LL/sT     g_rms     uz_end
       1   -9.97   103.7   6.36 |   1.728e-02      11.3  -9.97e+00
      10   -0.00  1038.5  63.71 |   7.188e-06       1.1  -1.68e-03
     100    4.95   205.5  12.61 |   1.225e-03       5.6   4.95e+00
     300   15.00    69.1   4.24 |   5.279e+09   21485.7   8.23e+00
    1000   50.04    20.8   1.27 |   1.139e+09   10046.6   3.23e+01
  HOT SEED at exact same optimal gam_p=10 (uz0=0, uy0=1500): sig_LL/sT=2.294e+09, g_rms=14267.2
  Bistability jump (hot/cold at gam_p=10): 3.19e+14x; Fast-outflow jump (gp=1000/gp=10): 1.58e+14x

[CHECK 6] Real-CGS O-Mode Ponderomotive Breakout (zeta_O = a0^2/b_perp > 1) & X/O Filtering
     L_iso    eta      a0   zeta_O |   sig_X/sT   sig_O/sT       O/X
  1.00e+38  0.073    76.2      5.6 |  9.503e-07  2.227e+01  2.34e+07
  1.00e+39  0.232   241.0     55.9 |  1.222e-06  6.928e+04  5.67e+10
  3.77e+39  0.451   467.9    210.9 |  7.188e-06  1.254e+07  1.74e+12
  1.00e+42  7.339  7621.2  55930.4 |  1.261e+09  5.088e+07  4.04e-02

[CHECK 7] Ensemble-Averaged (5 phases) Luminosity Ladder, Surfing Reversal & Pair-Avalanche Ceiling
  Synchrotron spectrum normalization check: 1.000000 (exact: 1.000000)
  K_BW_syn(0.5 MeV)=2.7160e-02, K_BW_syn(10 MeV)=5.8442e-01, K_BW_syn(5000 MeV)=3.7336e-02

  r=3e9 cm, B*=1e15 G, P=3 s, nu=1 GHz, theta_B=0.1 rad, T_FRB=1 ms (gam_p -> inf floor):
     L_iso    eta |  sig_t/sT  sig_p/sT  dT/dp |     g_rms  Ec(MeV)  tc(us) |    M_dir  G_syn(1)   M_aval
   1.0e+40   0.73 |  2.68e+09  2.68e+09   1.00 |   22520.4     0.79  1.3182 |  4.4e+04  5.45e-02  1.8e+01
   1.0e+41   2.32 |  1.51e+09  1.52e+09   1.01 |   28230.8     2.87  0.3094 |  7.7e+04  6.33e-01  1.6e+00
   1.0e+42   7.34 |  1.48e+09  1.62e+09   1.10 |   43854.1     9.73  0.0312 |  7.2e+04  9.31e+00  1.1e-01
   1.0e+43  23.21 |  2.04e+08  2.23e+08   1.09 |   23180.0     2.95  0.0085 |  5.3e+05  1.32e+02  7.6e-03
   1.0e+44  73.39 |  2.38e+08  2.86e+09  12.02 |  433979.4   261.56  0.0009 |  4.1e+04  1.89e+02  5.3e-03
   1.0e+45 232.07 |  8.35e+07  1.07e+10 127.93 | 3064646.5  6096.94  0.0002 |  1.1e+04  5.55e+01  1.8e-02

  Benchmark SGR 1935+2154 (B*=2e14 G, P=3.24 s, R_LC=1.546e+10 cm, L_sd=2.10e+34 erg/s):
    At r=7.7e9 cm (0.5 R_LC), L=6e37 erg/s, 1.4 GHz, th=0.1: eta=1.87, sig/sT=6.057e+06
    E_c'=6.944e-05 MeV << 0.511 MeV -> K_BW_syn=0.0e+00 (ZERO pair avalanche!)
    tau_GJ(M=1)=1.456e-09 -> M_crit^dir=6.87e+08 (transparent up to M ~ 10^8!)

  Exact Light-Cylinder Sub-Critical Ceiling L_sub(R_LC) = L_sd / (8 sin^2 theta_B):
    B*=1e15 G, P=3.0 s  (R_LC=1.431e+10 cm, L_sd=7.141e+35): L_sub(th=pi/4)=1.785e+35, L_sub(th=0.1)=8.956e+36 erg/s
    B*=1e15 G, P=0.1 s  (R_LC=4.771e+08 cm, L_sd=5.784e+41): L_sub(th=pi/4)=1.446e+41, L_sub(th=0.1)=7.255e+42 erg/s
    Sub-critical angle ceiling at r=3e9 cm (B*=1e15 G, L=1e42 erg/s): theta_B < 0.00680 rad (0.390 deg)
    Required spin period for sub-critical R_LC escape (B*=1e15 G, th=0.1, L=1e42): P < 0.1641 s (eta(R_LC)=0.500000)

========================================================================================
ALL ASSERTIONS PASSED IN 97.70 s.
========================================================================================
```

## Sources

1. Lorimer, D. R. et al. (2007), "A bright millisecond radio burst of extragalactic origin," *Science* 318, 777, https://arxiv.org/abs/0709.4301
2. Cordes, J. M. & Chatterjee, S. (2019), "Fast Radio Bursts: An Extragalactic Enigma," *Annu. Rev. Astron. Astrophys.* 57, 417, https://arxiv.org/abs/1906.05878
3. Rafiei-Ravandi, M. et al. (2020), "Characterizing fast radio bursts through statistical cross-correlations," *Phys. Rev. D* 102, 023528, https://arxiv.org/abs/1912.09520
4. CHIME/FRB Collaboration (2020), "A bright millisecond-duration radio burst from a Galactic magnetar," *Nature* 587, 54, https://arxiv.org/abs/2005.10324, DOI: `10.1038/s41586-020-2863-y`
5. Bochenek, C. D. et al. (2020), "A fast radio burst associated with a Galactic magnetar," *Nature* 587, 59, https://arxiv.org/abs/2005.10828, DOI: `10.1038/s41586-020-2872-x`
6. Beloborodov, A. M. (2021), "Can a strong radio burst escape the magnetosphere of a magnetar?," *ApJL* 922, L7, https://arxiv.org/abs/2108.07881
7. Beloborodov, A. M. (2022), "Scattering of ultrastrong electromagnetic waves by magnetized particles," *Phys. Rev. Lett.* 128, 255003, https://arxiv.org/abs/2108.05464
8. Qu, Y., Kumar, P. & Zhang, B. (2022), "Transparency of fast radio burst waves in magnetar magnetospheres," *MNRAS* 515, 2020, https://arxiv.org/abs/2204.10953
9. Zhang, B. (2023), "The Physics of Fast Radio Bursts," *Rev. Mod. Phys.* 95, 035005, https://arxiv.org/abs/2212.03972
10. Beloborodov, A. M. (2023), "Monster Radiative Shocks in the Perturbed Magnetospheres of Neutron Stars," *ApJ* 959, 34, https://arxiv.org/abs/2210.13509
11. CHIME/FRB Collaboration (2021), "The First CHIME/FRB Fast Radio Burst Catalog," *ApJS* 257, 59, https://arxiv.org/abs/2106.04352; Pleunis, Z. et al. (2021), https://arxiv.org/abs/2106.04356; CHIME/FRB Collaboration (2023), https://arxiv.org/abs/2301.08762
12. Ryder, S. D. et al. (2023), "A luminous fast radio burst that probes the Universe at redshift 1," *Science* 382, 294–299, https://arxiv.org/abs/2210.04680, DOI: `10.1126/science.adf2678` (FRB 20220610A at $z \approx 1.016$, burst energy $\sim 2\times 10^{42}\,\mathrm{erg}$)
13. Pearlman, A. B. et al. (2025; online 2024), "Multiwavelength constraints on the origin of a nearby repeating fast radio burst source in a globular cluster," *Nature Astronomy* 9, 111–127, https://arxiv.org/abs/2308.10930, DOI: `10.1038/s41550-024-02386-6`
14. Mckinven, R. et al. (2025), "A pulsar-like swing in the polarisation position angle of a nearby fast radio burst," *Nature*, https://arxiv.org/abs/2402.09304
15. Nimmo, K. et al. (2025), "Magnetospheric origin of a fast radio burst constrained using scintillation," *Nature*, https://arxiv.org/abs/2406.11053
16. Shah, V. et al. (2025), "A repeating fast radio burst source in the outskirts of a quiescent galaxy," *ApJL* 979, L21, https://arxiv.org/abs/2410.23374; Eftekhari, T. et al. (2025), *ApJL* 979, L22, https://arxiv.org/abs/2410.23336
17. Ishizaki, W. & Ioka, K. (2024), *Phys. Rev. E*, https://arxiv.org/abs/2404.15689; Nishiura, R., Kamijima, S. F. & Ioka, K. (2025), https://arxiv.org/abs/2510.12869; Nishiura, R. & Ioka, K. (2026), *Phys. Rev. D*, https://arxiv.org/abs/2601.18865; Nishiura, R. & Ioka, K. (2026), https://arxiv.org/abs/2609.36114
18. Beniamini, P. & Kumar, P. (2025), "Can repeating and non-repeating FRBs be drawn from the same population?," https://arxiv.org/abs/2506.09138
19. CHIME/FRB Collaboration (2025), "FRB 20250316A: A Brilliant and Nearby One-Off Fast Radio Burst Localized to 13 parsec Precision," *ApJL* 989, L48, https://arxiv.org/abs/2506.19006
20. CHIME/FRB Collaboration (2026), "The Second CHIME/FRB Catalog of Fast Radio Bursts," https://arxiv.org/abs/2601.09399
21. Qu, Y., Zhang, B. & Kumar, P. (2026), "Polarization Angle Orthogonal Jumps in Fast Radio Bursts," *ApJ* 997, 37, https://arxiv.org/abs/2504.07449
22. Beloborodov, A. M. (2026), "Radio precursors of monster shocks: a mechanism for fast radio bursts from SGR 1935+2154," https://arxiv.org/abs/2606.10189; Beloborodov, A. M. & Demidov, I. (2026), "A mechanism for fast radio bursts and their narrow spectra," https://arxiv.org/abs/2609.21076

## Comparison with known results

### Prior Physics Commons Submissions
Web searches across `OpenRSI-Foundation/physics-commons` (GitHub repository, issues, and `OpenPhysics-Bench/physics-commons-tasks` on Hugging Face) using queries `"OpenRSI-Foundation/physics-commons" "PC-000078" OR "PC-78" OR "fast radio burst"`, `site:github.com "OpenRSI-Foundation/physics-commons" "PC-000078" OR "PC-78" OR "submissions"`, and `"OpenRSI-Foundation/physics-commons/issues" OR "OpenPhysics-Bench" "PC-000078" OR "PC-78" OR "fast radio"` found **no prior submission** for PC-000078.

### Comparison with Best Published Literature (2021–2026)

| Aspect | Prior Best Published Results | This Work (New Verified Advances) |
| :--- | :--- | :--- |
| **Oblique X-mode radiation reaction & relativistic outflow** | Beloborodov (2021 `2108.07881`; 2022 `2108.05464`) solved $E_0 > B_{\rm bg}$ with radiation reaction in static/center-of-momentum plasma ($K_0$, $\bar{u}_z = 0$). Qu, Kumar & Zhang (2022 `2204.10953`) added relativistic outflow $\gamma_p \gtrsim 10^2\text{--}10^3$ at $\theta_B \lesssim 0.1$ but explicitly omitted radiation reaction, asserting that omitting RR gives a conservative upper limit on scattering. | Proves the **exact covariant parallel-momentum decay theorem** $u_z'(\tau) = u_{z0}'\exp(-I_\tau)$ (Theorem 1) and exact wave-extraction identity (Theorem 2). Directly integrates exact covariant LL at real CGS $1\,\mathrm{GHz}$ parameters ($r=3\times 10^9\,\mathrm{cm}$, $L_{\rm iso}=10^{42}\,\mathrm{erg\,s^{-1}}$, $\theta_B=0.1$), proving $u_z' \to 0$ in $t_{\rm cool} = 0.030\,\mu\mathrm{s} \ll T_{\rm FRB}$ and **refuting** Qu+2022's non-RR conservatism claim: including RR *increases* the cross section by $36.7\times$ ($\gamma_p=1000$) and $954\times$ ($\gamma_p=3000$), locking optical depth onto the $\gamma_p$-independent floor $n_{\rm lab}(1-\cos\theta_B)\sigma_{\rm eff}^{\rm lab}$. |
| **Sub-critical ($\eta < 1/2$) large-amplitude X-mode scattering** | Literature used linear suppression $\sigma \approx (\omega_p/\omega_B)^2\sigma_T$ up to the $E_0 \sim B_{\rm bg}$ transition. | Derives the **closed-form relativistic guiding-center cross section** $\sigma_{\rm drift}^{\rm lab}/\sigma_T = (\omega_p/\omega_B)^2[F(\eta)+(u_{z0}')^2 G(\eta)]$ (Theorem 4, verified to $1.05\times 10^{-5}$), revealing both the $(1-4\eta^2)^{-3/2}$ singularity at $\eta \to 1/2^-$ and the $(u_{z0}')^2 G(\eta)$ enhancement that makes optical depth **non-monotonic in $\gamma_p$** (minimized near $\gamma_p \sim 1/\sin\theta_B$, growing as $\gamma_p^2\text{--}\gamma_p^4$ above it). |
| **Finite-$\tilde{b}$ adiabatic breakdown & sub-critical bistability** | Sharp transition assumed at $E_0' = B_0/2$ (or $B_0$) without finite-$\tilde{b}$ WKB boundary or sub-critical hysteresis. | Derives the exact complex-time WKB action $S_{\rm WKB}(\eta,\tilde{b}) = 2\tilde{b}[\operatorname{arccosh}(1/2\eta)-\sqrt{1-4\eta^2}]$ (Theorem 5, exponential slope verified to $-0.974$ vs. $-1.000$), proving a **two-sided $\gamma_p$ transparency corridor** around $1/\sin\theta_B$ and discovering a **$3.19\times 10^{14}$-fold sub-critical radiative bistability** at $\eta = 0.4506 < 1/2$ triggered by either fast outflow ($\gamma_p \ge 300$) or pre-existing hot pairs ($u_{y0}'=1500$). |
| **Hyper-luminous FRBs ($L_{\rm iso} \ge 10^{44}\,\mathrm{erg\,s^{-1}}$)** | Beloborodov (2021 `2108.07881`) derived $\sigma_{\rm sc} \propto L^{-3/8}$ declining monotonically with $L_{\rm iso}$. | Confirms that $K_\perp$ time-averaged $\sigma_t$ follows the $L^{-3/8}$ decline ($2.68\times 10^9 \to 8.35\times 10^7\,\sigma_T$), but discovers that for $a_0 > \gamma_{\rm rad}'$ ($L_{\rm iso}\ge 10^{44}\,\mathrm{erg\,s^{-1}}$) forward radiation-pressure surfing inflates $\langle dT/d\phi\rangle = 12.02\text{--}127.93$, **reversing** the true lab-frame wave-attenuation cross section $\sigma_{\rm eff}^{\rm lab} = \sigma_t\langle dT/d\phi\rangle$ up to $1.07\times 10^{10}\,\sigma_T$. |
| **O-mode breakout & observational FRB ladder** | Qu, Zhang & Kumar (2022, 2026) found O-mode can have slightly lower cross section than X-mode in supercritical regions; Nimmo+2025 & Mckinven+2025 established magnetospheric origin for FRB 20221022A ($R_{\star,\rm obs}\lesssim 3\times 10^9\,\mathrm{cm}$, $>95\%$ linear polarization). | Quantifies O-mode ponderomotive transverse breakout at $\zeta_O = a_0^2/b_\perp > 1$ ($2.34\times 10^7\text{--}1.74\times 10^{12}\times$ O/X opacity contrast inside $\eta < 1/2$, while both modes choke at $\eta > 1/2$) and combines synchrotron-spectrum Breit–Wheeler pair-avalanche slab estimates ($\mathcal{M}_{\rm aval} = \infty$ for SGR 1935+2154 vs. $\mathcal{M}_{\rm aval} = 0.11\text{--}5.3\times 10^{-3} < 1$ for $L_{\rm iso}=10^{42}\text{--}10^{45}\,\mathrm{erg\,s^{-1}}$) with the exact light-cylinder ceiling $L_{\rm sub}(R_{\rm LC}) = L_{\rm sd}/(8\sin^2\theta_B)$, sharply separating Galactic-like magnetospheric escape, tightly aligned / fast-spin extragalactic magnetospheric FRBs (FRB 20221022A: $\theta_B < 0.39^\circ$ at $r=3\times 10^9\,\mathrm{cm}$ or $P < 0.164\,\mathrm{s}$), and hyper-luminous cosmological FRBs requiring millisecond newborn magnetars or co-accelerating explosion pulses. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-046 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
