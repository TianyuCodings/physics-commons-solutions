# PC-4625: Nucleation-limited conversion of neutron stars to ud quark stars and two-family compact-star coexistence

# Nucleation-Limited Conversion of Neutron Stars to $ud$ Quark Stars and Two-Family Coexistence (PC-4625)

## Result

We compute flavor-conserving up–down quark matter ($ud$QM) nucleation rates $\Gamma(P, T, Y_L)$ for **both** cold ($T=0$) quantum tunneling and hot proto-neutron star (PNS; $T \sim 20\text{--}70\,\mathrm{MeV}$, $Y_L \in [0, 0.35]$) thermal activation across six published covariant relativistic mean-field (RMF) hadronic equations of state (`SFHo`, `SFHx`, `DD2`, `GM1`, `SFHoY*`, `DD2Y`, plus Ren & Zhang's `HM1` benchmark) coupled to perturbative-QCD-corrected $ud$QM ($a_4 \in [0.70, 1.00]$, effective bag constant $B_{\rm eff}$ inside the $A_{\min} \ge 300$ nuclear-stability window). Our main answer to PC-4625 is **conditionally yes, with a substantially reshaped parameter window governed by hot PNS thermal activation rather than cold tunneling**:

1. **Resolution of the zero-inertia artifact in cold tunneling (Ren & Zhang, `2006.09604`):** Including the relativistic domain-wall inertia $M_{\rm wall}(R) = 4\pi \sigma_s R^2$ alongside Iida–Sato's hydrodynamic inertia $M_{\rm hydro}(R) = 4\pi \rho_H (1 - n_Q/n_H)^2 R^3$ eliminates the unphysical Klein-paradox energy floor $E_{\min} > 0$ identically ($U(R) - 2 M_{\rm tot}(R) \le 0$ for all $R \ge 0$) and yields the closed-form thin-wall Euclidean bounce action
   $$S_E = S_4^{\rm Coleman}\,\mathcal{F}(\eta_{\rm hw}), \qquad S_4^{\rm Coleman} = \frac{27\pi^2\sigma_s^4}{2\hbar c (\Delta\mathcal{P})^3}, \qquad \eta_{\rm hw} = \frac{3\rho_H(1 - n_Q/n_H)^2}{\Delta\mathcal{P}},$$
   $$\mathcal{F}(\eta) = \frac{16}{\pi}\int_0^1 x^2 \sqrt{(1-x)\,[1 + (1 + 2\eta)x]}\,dx,$$
   which smoothly interpolates from Coleman's $O(4)$ thin-wall limit $\mathcal{F}(0)=1$ at $n_H = n_Q$ to the Lifshitz–Kagan hydrodynamic limit $\mathcal{F}(\eta) \sim \frac{5}{8}\sqrt{2\eta}$ as $\eta \to \infty$. At $T=0, B_{\rm eff}=52\,\mathrm{MeV\,fm^{-3}}, a_4=1.0$, this removes the spurious divergence on nuclear EOSs that cross $n_H = n_Q$ (`SFHo`: $336.2 \to 31.2\,\mathrm{MeV\,fm^{-2}}$; `SFHx`: $469.2 \to 30.2\,\mathrm{MeV\,fm^{-2}}$) and lowers $\sigma_{\rm crit}(1.4\,M_\odot, 13.8\,\mathrm{Gyr})$ by $2.3\text{--}3.2\times$ incompressible ($2.4\text{--}3.4\times$ compressible) even on non-crossing EOSs (`DD2`: $124.8 \to 39.0$ incompressible / $37.1$ compressible; `GM1`: $85.9 \to 38.1 / 36.0\,\mathrm{MeV\,fm^{-2}}$).

2. **Hot PNS thermal activation dominates cold tunneling and rules out low $\sigma_s$ ($\lesssim 35\text{--}85\,\mathrm{MeV\,fm^{-2}}$):** The quantum-to-thermal crossover temperature $T_{\rm co} \approx 2.6\text{--}10.9\,\mathrm{MeV}$ ($Y_\nu=0$) and $0.9\text{--}3.8\,\mathrm{MeV}$ ($Y_L=0.25$) for $\sigma_s \in [25, 100]\,\mathrm{MeV\,fm^{-2}}$ lies far below hot PNS core temperatures ($T_c \approx 26\text{--}70\,\mathrm{MeV}$). Across the full PNS birth–heating–deleptonization–cooling track at $a_4=1.00, B_{\rm eff}=54\,\mathrm{MeV\,fm^{-3}}$, surviving $1.4\,M_\odot$ PNS birth raises the lower bound on $\sigma_s$ from $26.9\text{--}34.1\,\mathrm{MeV\,fm^{-2}}$ (cold) to **$58.3\text{--}67.3\,\mathrm{MeV\,fm^{-2}}$** (full-volume frozen-flavor) and **$74.2\text{--}82.8\,\mathrm{MeV\,fm^{-2}}$** (full-volume Coulomb-minimized saddle-point), ruling out the quark-vacuum estimate $\sigma_{s0} \approx 20\,\mathrm{MeV\,fm^{-2}}$ of Holdom, Ren & Zhang (`1707.06610`) for two-family coexistence. Unlike strange quark matter (SQM), the **just-deleptonized hot PNS stage** $t_{\rm delep}$ ($S/N_B=1.5, Y_\nu=0$) becomes the strictest $1.4\,M_\odot$ survival bottleneck on `SFHo` ($62.1$ vs $58.9\,\mathrm{MeV\,fm^{-2}}$ frozen; $82.8$ vs $66.7\,\mathrm{MeV\,fm^{-2}}$ saddle-point). Wide two-family coexistence windows survive at moderate-to-large $\sigma_s$: e.g., at $B_{\rm eff}=54\,\mathrm{MeV\,fm^{-3}}, a_4=1.00$, $[62.1, 301.1]$ (`SFHo`), $[63.9, 183.7]$ (`SFHx`), $[67.3, 127.6]$ (`DD2`), and $[58.3, 110.4]\,\mathrm{MeV\,fm^{-2}}$ (`GM1`) in frozen-flavor (and $[82.8, 334.2]$, $[80.4, 207.6]$, $[81.0, 145.0]$, $[74.2, 150.9]\,\mathrm{MeV\,fm^{-2}}$ in Coulomb-minimized saddle-point).

3. **Purely thermally driven coexistence at intermediate $a_4$ and off-center shell-locking closure at low $a_4$:** Perturbative QCD corrections ($a_4 < 1$) lower the nuclear-stability window $B_{\rm eff} \propto a_4$ and raise $M_{\max}^{ud\rm QS} \propto B_{\rm eff}^{-1/2}$ from $2.08\,M_\odot$ ($a_4=1.00$) to $2.52\,M_\odot$ ($a_4=0.70$), but reduce $n_{Q^*}(P) \propto a_4^{1/4}(P+B_{\rm eff})^{3/4}$, inducing high-pressure re-hadronization ($n_H(P) > n_{Q^*}(P)$):
   - Cold quantum two-family coexistence vanishes already at $a_4 \le 0.95$ (`SFHx`), $a_4 \le 0.90$ (`SFHo`), $a_4 \le 0.85$ (`GM1`), and $a_4 \le 0.80$ (`DD2`).
   - Across an intermediate **purely thermally driven regime** ($0.75 \lesssim a_4 \lesssim 0.92$ on `SFHo`), hot PNS thermal nucleation keeps a wide coexistence window open even though cold tunneling predicts zero window: at $a_4 = 0.85, B_{\rm eff}=44.74\,\mathrm{MeV\,fm^{-3}}$ ($M_{\max}^{ud\rm QS} = 2.27\,M_\odot$), `SFHo` admits $40.5 < \sigma_s < 181.4\,\mathrm{MeV\,fm^{-2}}$ (frozen) and $60.4 < \sigma_s < 211.9\,\mathrm{MeV\,fm^{-2}}$ (saddle-point), simultaneously satisfying GW170817 ($\tilde\Lambda_{\rm SFHo-SFHo}=355\text{--}357 \in [70,720]$, whereas pure $ud$QS–$ud$QS gives $974\text{--}1030 > 720$), NICER canonical radii ($R_{1.4}^{\rm SFHo}=11.92\,\mathrm{km}$), and massive pulsars ($R_{2.0}^{ud\rm QS}=12.91\,\mathrm{km}$, stable baryon-mass-conserving remnant $M_{\rm rem}=1.967\,M_\odot$, $E_{\rm conv}=+0.59\times 10^{53}\,\mathrm{erg}$).
   - At strong pQCD corrections ($a_4 \le 0.75$ on `SFHx`, $a_4 \le 0.70$ on `SFHo`), re-hadronization pushes nucleation out of the core into an identical outer shell ($r_{\rm pk} \approx 7.3\text{--}9.9\,\mathrm{km}$) in both $1.4\,M_\odot$ and $2.0\,M_\odot$ stars, locking $\sigma_{\rm crit}(2.0\,M_\odot) = \sigma_{\rm crit}(1.4\,M_\odot)$ and closing the coexistence window completely ($\Delta\sigma_s = 0$) in both frozen-flavor and Coulomb-minimized saddle-point treatments. Near the upper edge of the low-$a_4$ window ($B_{\rm eff}=39.0, a_4=0.70$), $2.0\,M_\odot$ `SFHo` conversion even becomes macroscopically endothermic ($E_{\rm conv} = -0.16\times 10^{53}\,\mathrm{erg}$).

4. **Hyperonic EOS inversion relative to SQM:** Incorporating hyperons (`SFHoY*`—abbreviated `SFHoY` in `verify.py` output—and `DD2Y`) with Holdom–Ren–Zhang's constituent strange mass $m_{sv} = 548\,\mathrm{MeV}$ produces the opposite effect to SQM two-family scenarios: hyperons soften the core and penalize inherited strangeness, completely closing the coexistence window on `SFHoY*` at all tested $a_4 \in \{1.00, 0.85, 0.70\}$ in both frozen-flavor and saddle-point treatments, and closing frozen-flavor coexistence on `DD2Y` for $a_4 \le 0.85$ (while saddle-point strangeness shedding preserves $[55.6, 84.3]\,\mathrm{MeV\,fm^{-2}}$ on `DD2Y` at $a_4=0.85$).

Because non-perturbative QCD does not yet uniquely fix $\sigma_s$ (effective-model estimates span $\sim 5\text{--}165\,\mathrm{MeV\,fm^{-2}}$), the coexistence question remains conditional on whether $\sigma_s$ falls inside these mapped windows; however, any model predicting $\sigma_s \lesssim 35\text{--}60\,\mathrm{MeV\,fm^{-2}}$ is incompatible with nucleonic $1.4\,M_\odot$ survival through PNS birth.

## Claim

improvement of the published record

## Which open part

PC-4625 is listed as `partially_resolved (E3)` based on Ren & Zhang (`2006.09604`), which computed only cold ($T=0$) quantum tunneling with hydrodynamic inertia $M_{\rm hydro}$ alone and left open the full finite-$(P, T, Y_L)$ nucleation problem and its implications for two-family coexistence. Specifically, this work resolves four previously open components of the problem statement:

1. **Cold quantum tunneling across the $n_H = n_Q$ density crossing:** Eliminating the zero-inertia singularity ($C_M \to 0$) in Ren & Zhang (`2006.09604`) via relativistic domain-wall inertia $M_{\rm wall}(R) = 4\pi \sigma_s R^2$, restoring realistic nuclear EOSs (`SFHo`, `SFHx`, `DD2`, `GM1`) that `2006.09604` discarded or distorted.
2. **Hot proto-neutron star thermal activation at finite $(T, Y_L)$:** Computing $\Gamma_{\rm th}(P, T, Y_L)$ across the full PNS evolutionary track ($t_0 \to t_{T_{\max}} \to t_{\rm delep} \to t_{\rm cool} \to \text{cold}$) with full proper-volume radial integration, both frozen-flavor and strong-chemical-equilibrium Coulomb-minimized saddle-point compositions, and Langer–Csernai–Kapusta–Venugopalan–Vischer prefactors.
3. **Perturbative QCD ($a_4 \le 1$) and hyperonic EOS parameter-space mapping:** Determining quantitatively where two-family coexistence is allowed, where it is purely thermally driven, and where high-pressure re-hadronization (off-center shell locking) or hyperonic softening closes it completely.
4. **Macroscopic conversion stability and 2024–2026 multimessenger consistency:** Evaluating baryon-mass-conserving $ud$QS remnants $M_{ud\rm QS}(M_B)$, conversion energies $E_{\rm conv}$, GW170817 binary tidal deformabilities $\tilde\Lambda$, and NICER/massive-pulsar radius–mass compatibility, alongside a complete systematic sensitivity budget (timescale, prefactor, gluons, compressibility, finite-$T$ MRE curvature tension, Debye screening, and cold inertia prescriptions).

## Derivation

### 1. Hadronic and $ud$QM Equations of State

We implement six published covariant RMF hadronic EOSs at arbitrary $(n_B, T, Y_L)$:
- **`SFHo` and `SFHx`** (Steiner, Hempel & Fischer, ApJ 774, 17, 2013 [`1207.2184`]; covariant Lagrangian in Steiner et al. [`nucl-th/0410066`], using the published ApJ 2013 / O2scl parameter tables including the nonlinear $\sigma\text{--}\omega\text{--}\rho$ coupling $f(\sigma, \omega^2) = \sum_{i=1}^6 a_i \sigma^i + \sum_{j=1}^3 b_j \omega^{2j}$ and its Legendre-transform $+\,g_\rho^2 \rho^2 \omega\,(\partial f/\partial \omega)$ contribution to energy density).
- **`DD2`** (Typel et al., PRC 81, 015803, 2010 [`0908.2344`], density-dependent meson–nucleon couplings $\Gamma_i(n_B)$ with rearrangement self-energy $\Sigma_R$ ensuring thermodynamic consistency).
- **`GM1`** (Glendenning & Moszkowski, PRL 67, 2414, 1991; saturation fit $n_0=0.153\,\mathrm{fm}^{-3}$, $B/A=-16.3\,\mathrm{MeV}$, $K=300\,\mathrm{MeV}$, $M^*/M=0.70$, $J=32.5\,\mathrm{MeV}$ as in Bombaci et al. [`1102.1665`, `1601.04559`]).
- **Hyperonic extensions `SFHoY*` (abbreviated `SFHoY` in `verify.py` output) and `DD2Y`** (Fortin, Oertel & Providência, PASA 35, e044, 2018 [`1711.09427`] Table 1, using SU(6) vector couplings with universal SU(2) isospin $\rho$-coupling $g_{\rho N} I_3$ for $\Sigma^\pm$, the full baryon octet $\{n, p, \Lambda, \Sigma^-, \Sigma^0, \Sigma^+, \Xi^-, \Xi^0\}$, and the hidden-strangeness $\phi$ meson).
- **`HM1`** (Ren & Zhang [`2006.09604`] Eq. 23), $n(P) = (0.4 + 0.0019 P)(1 - e^{-0.4 P^{0.3}}) - 0.04$, retained solely as a cold benchmark against `2006.09604`.

For cold ($T=0$) beta-equilibrated stars, uniform core matter is matched continuously in $\varepsilon(P)$ to the 4-piece SLy/BPS crust of Read et al. (PRD 79, 124032, 2009 [`0812.2163`] Table II), starting uniform `SFHx` above its liquid-gas spinodal plateau ($n_B \ge 0.105\,\mathrm{fm}^{-3}$). All six RMF models satisfy the Euler identity $\varepsilon + P - Ts = n_B (\mu_n + Y_L \mu_\nu)$ to $\le 3.2\times 10^{-10}\,\mathrm{MeV}$ and the Gibbs–Duhem relation $n_B (dg_H/dP_H) = 1$ to $\le 3.5\times 10^{-8}$ at $T=35\,\mathrm{MeV}, Y_L=0.25$.

For finite-$T$, pQCD-corrected $ud$QM (generalizing Holdom, Ren & Zhang [`1707.06610`] and Zhang & Mann [`2009.07182`] to finite $T$), each massless quark flavor $f \in \{u, d\}$ with $N_c = 3$ and perturbative factor $a_4 = 1 - 2\alpha_s/\pi \in (0, 1]$ has grand-canonical pressure (in $\hbar = c = 1$ units)
$$P_f(\mu_f, T) = \frac{a_4}{4\pi^2}\mu_f^4 + \frac{a_4}{2} T^2 \mu_f^2 + \frac{7\pi^2}{60}\!\left(1 - \frac{50\alpha_s}{21\pi}\right) T^4,$$
with $n_f = \partial P_f/\partial \mu_f$, $s_f = \partial P_f/\partial T$, $\varepsilon_f = -P_f + T s_f + \mu_f n_f$, supplemented by $\mathcal{O}(\alpha_s)$ thermal gluons $P_g = \frac{8\pi^2}{45}(1 - \frac{15\alpha_s}{4\pi}) T^4$, photons, leptons ($e^\pm, \mu^\pm, \nu_e, \bar\nu_e$), and effective bag constant $B_{\rm eff}$. When hadronic matter contains hyperons ($Y_s > 0$), inherited strange quarks in frozen-flavor droplets are evaluated with Holdom–Ren–Zhang's constituent strange mass $m_{sv} = 548\,\mathrm{MeV}$ (`1707.06610`), consistent with the $ud$QM bulk-stability hypothesis.

Bulk absolute stability of $ud$QM relative to $^{56}\mathrm{Fe}$ ($\varepsilon_{\min} = 3\sqrt{2\pi}\chi_0^{3/4}(B_{\rm eff}/a_4)^{1/4} \le 930\,\mathrm{MeV}$, $\chi_0 = (2/3)^{4/3} + (1/3)^{4/3}$) gives $B_{\rm eff}^{\max}(a_4) = 56.51\,a_4\,\mathrm{MeV\,fm^{-3}}$. Stability of ordinary nuclei against decay into $ud$QM nuggets ($A_{\min} \ge 300$, minimizing bulk + surface $4\pi R^2 \sigma_{s0}$ + Coulomb $\frac{3}{5}\alpha_{\rm em} Z^2/R$ over $Z/A$) fixes $B_{\rm eff}^{\min}(a_4, \sigma_{s0})$, reproducing $49.82\,\mathrm{MeV\,fm^{-3}}$ at $a_4=1, \sigma_{s0}=20\,\mathrm{MeV\,fm^{-2}}$ (`2006.09604`) and scaling linearly down to $[33.11, 39.56]\,\mathrm{MeV\,fm^{-3}}$ at $a_4=0.70$.

### 2. Unified Relativistic Wall + Hydrodynamic Quantum Tunneling ($T = 0$)

In the thin-wall spherical droplet description with potential $U(R) = 4\pi \sigma_s R^2 - \frac{4\pi}{3}\Delta\mathcal{P}\,R^3$ (where $\Delta\mathcal{P} = P_{Q^*}(g_{Q^*}=g_H) - P_H$ for compressible droplets or $n_{Q^*}(P_H)(g_H - g_{Q^*})$ in the incompressible limit), the relativistic Euclidean Lagrangian of an expanding quark bubble of radius $R(\tau)$ carries **both** the Lorentz-invariant scalar domain-wall rest mass $M_{\rm wall}(R) = 4\pi \sigma_s R^2$ (Coleman 1977) and the displaced-fluid hydrodynamic kinetic mass $M_{\rm hydro}(R) = 4\pi \rho_H (1 - n_Q/n_H)^2 R^3$ (Lifshitz & Kagan 1972; Iida & Sato [`nucl-th/9808056`]):
$$M_{\rm tot}(R) = M_{\rm wall}(R) + M_{\rm hydro}(R) = 4\pi \sigma_s R^2 + C_M R^3, \qquad C_M = 4\pi \rho_H \left(1 - \frac{n_Q}{n_H}\right)^2.$$
In the relativistic Hamilton–Jacobi / WKB action of Iida & Sato (`nucl-th/9808056`) and Ren & Zhang (`2006.09604`), the Euclidean momentum is $p_E(R) = \sqrt{[2 M(R) + E - U(R)][U(R) - E]}$, requiring $E \ge E_{\min} = \max_{R \ge 0}[U(R) - 2 M(R)]$.

- **Diagnosis of Ren & Zhang's artifact:** Omitting $M_{\rm wall}$ leaves $U(R) - 2 M_{\rm hydro}(R) = 4\pi\sigma_s R^2 - (C_P + 2 C_M) R^3 > 0$ for $R < 4\pi\sigma_s/(C_P+2C_M)$, producing a spurious floor
  $$E_{\min}^{\rm hydro} = U_{\max}\left(\frac{C_P}{C_P + 2 C_M}\right)^2 > 0, \qquad C_P = \frac{4\pi}{3}\Delta\mathcal{P}.$$
  As $n_H(P) \to n_Q(P)$, $C_M \to 0 \implies E_{\min}^{\rm hydro} \to U_{\max}$ and the tunneling action $A(E_0) \to 0$ identically, causing unphysical instantaneous conversion for every nuclear EOS whose density crosses $n_Q(P)$ (including `SFHo` and `SFHx`). Even when $n_H$ never crosses $n_Q$ (`DD2`, `GM1`), $E_{\min}^{\rm hydro}$ removes roughly half of the potential barrier and inflates $\sigma_{\rm crit}$ by $2.3\text{--}3.2\times$ incompressible ($2.4\text{--}3.4\times$ compressible).
- **Closed-form thin-wall resolution:** Restoring $M_{\rm wall}(R) = 4\pi \sigma_s R^2$ gives
  $$U(R) - 2 M_{\rm tot}(R) = -4\pi \sigma_s R^2 - (C_P + 2 C_M) R^3 \le 0 \quad \forall R \ge 0 \implies E_{\min} \equiv 0.$$
  Evaluating the $E=0$ Euclidean bounce action $S_E = \frac{2}{\hbar c}\int_0^{R_0} \sqrt{2 M_{\rm tot}(R) U(R) - U(R)^2}\,dR$ with turning radius $R_0 = 3\sigma_s/\Delta\mathcal{P}$ and dimensionless variable $x = R/R_0 \in [0, 1]$ factors analytically into
  $$S_E = S_4^{\rm Coleman}\,\mathcal{F}(\eta_{\rm hw}), \qquad S_4^{\rm Coleman} = \frac{27\pi^2 \sigma_s^4}{2\hbar c (\Delta\mathcal{P})^3}, \qquad \eta_{\rm hw} = \frac{C_M}{C_P} = \frac{3\rho_H(1 - n_Q/n_H)^2}{\Delta\mathcal{P}},$$
  $$\mathcal{F}(\eta_{\rm hw}) = \frac{16}{\pi}\int_0^1 x^2 \sqrt{(1-x)\,[1 + (1 + 2\eta_{\rm hw}) x]}\,dx.$$
  At $\eta_{\rm hw} = 0$ ($n_H = n_Q$), $\mathcal{F}(0) = \frac{16}{\pi}\int_0^1 x^2 \sqrt{1 - x^2}\,dx = 1$, recovering Coleman's $O(4)$ thin-wall action identically; as $\eta_{\rm hw} \to \infty$, $\mathcal{F}(\eta_{\rm hw}) \sim \frac{16}{\pi}\sqrt{2\eta_{\rm hw}}\int_0^1 x^{5/2}(1-x)^{1/2}\,dx = \frac{5}{8}\sqrt{2\eta_{\rm hw}}$, recovering the Lifshitz–Kagan hydrodynamic bounce identically. Since $\mathcal{F}(\eta_{\rm hw}) \ge 1$ everywhere, $S_E \ge S_4^{\rm Coleman}$ is a strict lower bound across all density crossings. Using the relativistic enthalpy $w_H = \rho_H + P_H$ in $M_{\rm hydro}$ shifts $\sigma_{\rm crit}$ by $< 0.01\,\mathrm{MeV\,fm^{-2}}$, while Bohr-quantized zero-point energy $E_0 > 0$ (`WH_WKB`) shifts $\sigma_{\rm crit}$ by $0.8\text{--}1.1\,\mathrm{MeV\,fm^{-2}}$ across the nucleonic RMF EOSs ($0.80\,\mathrm{MeV\,fm^{-2}}$ on `SFHo` at $B_{\rm eff}=54$, and $0.9\text{--}1.1\,\mathrm{MeV\,fm^{-2}}$ at $B_{\rm eff}=52$).

### 3. Finite-$T$, Finite-$Y_L$ Thermal Activation in Hot Proto-Neutron Stars

At finite temperature $T$ and lepton fraction $Y_L$, the thermal nucleation rate per unit volume is
$$\Gamma_{\rm th}(P, T, Y_L) = \Gamma_0 \exp\!\left(-\frac{W_*}{T}\right), \qquad \Gamma_0 = \frac{\kappa}{2\pi}\Omega_0,$$
using the Langer–Csernai–Kapusta–Venugopalan–Vischer prefactor (Bombaci et al. [`0910.4109`, `1601.04559`]; Guerrini et al. [`2610.00699`]) with $\Omega_0 = \frac{2}{3\sqrt{3}}(\sigma_s/T)^{3/2}(R_*/\xi_Q)^4$, $\xi_Q = 0.7\,\mathrm{fm}$, $\kappa = \frac{16\sigma_s\eta}{3 R_*^3(\Delta w)^2}$, and Danielewicz nuclear shear viscosity $\eta = 7.6\times 10^{26}\,(T/\mathrm{MeV})^{-2}(n_H/0.16\,\mathrm{fm}^{-3})^2\,\mathrm{MeV\,fm^{-1}\,s^{-1}}$.

We evaluate both physically bounding droplet-composition regimes:
1. **Frozen-flavor ($Q^*$) nucleation** (Bombaci et al. [`1601.04559`]): the droplet inherits local bulk hadronic flavor fractions $Y_u = 1+Y_p, Y_d = 2-Y_p$ (plus hyperonic $Y_s$ if present) and lepton fractions $(Y_e, Y_\mu, Y_\nu)$, yielding $R_* = 2\sigma_s/\Delta\mathcal{P}$ and $W_* = \frac{16\pi\sigma_s^3}{3(\Delta\mathcal{P})^2}$ with compressible driving pressure $\Delta\mathcal{P} = P_{Q^*}(g_{Q^*}=g_H, T) - P_H$.
2. **Strong-chemical-equilibrium saddle-point nucleation** (Guerrini et al. [`2404.06463`, `2506.00139`, `2610.00699`]): local flavor fluctuations / interfacial exchange minimize $W$ at $\mu_B^{Q^*} = \mu_n^H$, $\mu_C^{Q^*} + \mu_e^{Q^*} = \mu_C^H + \mu_e^H$, $\mu_\nu^{Q^*} = \mu_\nu^H$, with self-consistent electrostatic minimization (`saddle_min`):
   $$\mu_e^{Q^*} = \mu_e^H + \frac{8}{5}\pi\alpha_{\rm em} R_*^2 \Delta n_C, \qquad (P_{Q^*} - P_H) + \frac{4}{15}\pi\alpha_{\rm em}(\Delta n_C)^2 R_*^2 = \frac{2\sigma_s}{R_*},$$
   $$W_* = -\frac{4\pi}{3}R_*^3(P_{Q^*} - P_H) + 4\pi \sigma_s R_*^2 - \frac{16}{15}\pi^2 \alpha_{\rm em}(\Delta n_C)^2 R_*^5,$$
   interpolating between local (`LCN`, $\Delta n_C = 0$) and unscreened global (`GCN`, $\mu_e^{Q^*} = \mu_e^H$) charge neutrality.

Equating $W_*/T \approx S_E$ gives the analytic quantum-to-thermal crossover scaling
$$T_{\rm co} \approx \frac{32\hbar c\,\Delta\mathcal{P}}{81\pi\,\sigma_s\,\mathcal{F}(\eta_{\rm hw})}\,\frac{\ln(\tau V \Gamma_0)}{\ln(\tau V \Gamma_{0,q})} \sim 1\text{--}11\,\mathrm{MeV} \ll T_{c,{\rm PNS}}.$$

To capture off-center nucleation peaks under high-pressure re-hadronization, we integrate the local rate over the full curved-spacetime stellar proper volume along each isentropic TOV snapshot at conserved baryonic mass $M_B$:
$$\tau_{\rm star}^{-1}(\sigma_s) = \int_0^R 4\pi r^2 \left(1 - \frac{2Gm(r)}{r c^2}\right)^{-1/2} \Gamma_{\rm th}\!\big(P(r), T(r), Y_L\big)\,dr.$$
We track five evolutionary stages (following Guerrini et al. [`2610.00699`] plus post-deleptonization): $t_0$ ($S/N_B=1.5, Y_L=0.35$), $t_{T_{\max}}$ ($S/N_B=2.0, Y_L=0.25$), $t_{\rm delep}$ ($S/N_B=1.5, Y_\nu=0$), $t_{\rm cool}$ ($S/N_B=1.0, Y_\nu=0$), and cold ($T=0, Y_\nu=0$). Coexistence requires a single $\sigma_s$ satisfying $\tau_{\rm star}(1.4\,M_\odot) > \tau_{\rm PNS}$ ($10\,\mathrm{s}$) at every hot stage AND $\tau_q(1.4\,M_\odot) > 13.8\,\mathrm{Gyr}$ when cold, while $\tau(2.0\,M_\odot) < 10\,\mathrm{s}$ during at least one hot PNS stage (or $< 1\,\mathrm{yr}$ cold): $\sigma_{\rm lo} = \max(\sigma_{1.4}^{\rm cold}, \sigma_{1.4}^{t_{T_{\max}}}, \sigma_{1.4}^{t_{\rm delep}}) < \sigma_s < \max(\sigma_{2.0}^{\rm cold}, \sigma_{2.0}^{t_{T_{\max}}}, \sigma_{2.0}^{t_{\rm delep}}) = \sigma_{\rm hi}$.

### 4. Finite-$T$ MRE Curvature Tension and Systematic Sensitivity

Adding the Multiple-Reflection-Expansion (MRE) massless-quark curvature potential (Iida & Sato [`nucl-th/9808056`] Eq. 72, extended to finite $T$ via the closed-form Sommerfeld integral $\int_0^\infty T[\ln(1+e^{-(k-\mu)/T}) + \ln(1+e^{-(k+\mu)/T})]\,dk = \frac{\mu^2}{2} + \frac{\pi^2 T^2}{6}$),
$$\Omega_{\rm curv}(R) = 8\pi \gamma_{\rm MRE} R, \qquad \gamma_{\rm MRE} = \frac{1}{8\pi^2 \hbar c}\sum_{q=u,d}\!\left(\mu_q^2 + \frac{\pi^2}{3}T^2\right),$$
yields the closed-form critical radius and barrier $R_* = (\sigma_s + \sqrt{\sigma_s^2 + 2\gamma_{\rm MRE}\Delta\mathcal{P}})/\Delta\mathcal{P}$, $W_* = \frac{4\pi}{3}\sigma_s R_*^2 + \frac{16\pi}{3}\gamma_{\rm MRE} R_*$. At `SFHo` $1.4\,M_\odot$ (`tDelep`, $B_{\rm eff}=54, a_4=1$), $\gamma_{\rm MRE} = 17.00\,\mathrm{MeV\,fm^{-1}}$ lowers bare $\sigma_{\rm crit}$ by $-6.86\,\mathrm{MeV\,fm^{-2}}$ ($60.98 \to 54.13\,\mathrm{MeV\,fm^{-2}}$). All other numerical/model conventions (PNS timescale $1\,\mathrm{ms}\to 100\,\mathrm{s}$: $+1.35$; prefactor $T^4$ vs CKVV: $-1.03$; thermal gluons OFF: $-0.80$; full-star volume vs $V_{\rm core}$: $+1.13$; incompressible vs compressible $\Delta\mathcal{P}$: $-3.06$) shift $\sigma_{\rm crit}$ by only $\sim 1\text{--}3\,\mathrm{MeV\,fm^{-2}}$; the dominant physical uncertainty is the droplet-composition/electrostatics prescription (`frozen_comp` $60.98$ vs `saddle_LCN` $65.18$, `saddle_min` $81.43$, `saddle_GCN` $87.18\,\mathrm{MeV\,fm^{-2}}$, with Debye length $\lambda_D(e) = 10.11\,\mathrm{fm}$, $R_*/\lambda_D(e) = 0.47$).

## Verification

All analytic identities, EOS thermodynamic consistency checks, cold TOV/tidal benchmarks, cold quantum rates, full-volume hot PNS scans, $a_4$ phase diagrams, hyperonic inversions, conversion remnants, GW170817 $\tilde\Lambda$ comparisons, and sensitivity shifts are reproduced from scratch by the standalone script `verify.py` (Python 3 stdlib, `numpy`, `scipy` only, zero network access). Running `python3 -W error verify.py` (verified from `/tmp`) passes all assertions with zero warnings and exits with code `0` in `152.36 s`. Concise excerpt of `verify.py` stdout:

```text
[SECTION 1] EOS Thermodynamic Consistency, Cold TOV & Nuclear Stability Window
  SFHo  | Euler=7.2e-12 MeV, GD=2.2e-08 | Mmax=2.054 Msun | R1.4=11.92 km, L1.4=297.8, MB1.4=1.546 | R(2.00)=10.96 km, MB(2.00)=2.349
  SFHx  | Euler=3.2e-10 MeV, GD=2.6e-08 | Mmax=2.123 Msun | R1.4=11.92 km, L1.4=412.6, MB1.4=1.550 | R(2.00)=11.51 km, MB(2.00)=2.343
  DD2   | Euler=7.0e-13 MeV, GD=3.5e-08 | Mmax=2.417 Msun | R1.4=13.23 km, L1.4=685.0, MB1.4=1.531 | R(2.00)=13.15 km, MB(2.00)=2.296
  GM1   | Euler=1.5e-11 MeV, GD=2.6e-08 | Mmax=2.362 Msun | R1.4=13.99 km, L1.4=947.8, MB1.4=1.526 | R(2.00)=13.54 km, MB(2.00)=2.283
  SFHoY | Euler=2.3e-12 MeV, GD=1.7e-08 | Mmax=1.752 Msun | R1.4=11.92 km, L1.4=296.4, MB1.4=1.546 | R(1.73)=10.97 km, MB(1.73)=1.973
  DD2Y  | Euler=3.2e-12 MeV, GD=1.7e-08 | Mmax=2.034 Msun | R1.4=13.23 km, L1.4=682.2, MB1.4=1.531 | R(2.00)=12.14 km, MB(2.00)=2.301

[SECTION 2] Unified Relativistic Wall+Hydro Bounce vs Ren-Zhang (2020) Hydro-Only WKB
  Exact identities: F(0)=1.000000000000, F(1e6)/[(5/8)sqrt(2e6)]=1.000001, |S_E(quad)-S_4*F|/S_E=3.57e-16, E_min(wall+hydro)=0 identically
  EOS    Cross? | RZ(hydro,1.4) | WH_inc(1.4) WH_WKB(1.4) WH_cmp(1.4) | WH_cmp(2.0)
  HM1    False  |          51.4 |        44.6        46.4        42.1 |        61.4
  SFHo   True   |         336.2 |        28.5        29.4        31.2 |        54.7
  SFHx   True   |         469.2 |        27.7        28.6        30.2 |        39.5
  DD2    False  |         124.8 |        39.0        40.1        37.1 |        53.1
  GM1    False  |          85.9 |        38.1        39.2        36.0 |        47.3

[SECTION 3] Full 5-stage PNS + cold evolution on SFHo (B_eff=54.0, a4=1.00; tau_PNS=10 s, full proper volume):
    t0(S=1.5, YL=0.35)     | Tc14=28.8, Yp14=0.291, Tc20=47.9 | frozen: 1.4= 34.8, 2.0=180.6 | saddle_min: 1.4= 38.7, 2.0=200.4
    tTmax(S=2.0, YL=0.25)  | Tc14=41.3, Yp14=0.224, Tc20=69.9 | frozen: 1.4= 58.9, 2.0=301.1 | saddle_min: 1.4= 66.7, 2.0=334.2
    tDelep(S=1.5, Ynu=0)   | Tc14=37.9, Yp14=0.095, Tc20=55.8 | frozen: 1.4= 62.1, 2.0=174.9 | saddle_min: 1.4= 82.8, 2.0=222.2
    tCool(S=1.0, Ynu=0)    | Tc14=26.0, Yp14=0.077, Tc20=38.0 | frozen: 1.4= 43.9, 2.0=124.9 | saddle_min: 1.4= 64.1, 2.0=173.4
    cold(T=0, Ynu=0)       | Tc14= 0.0, Yp14=0.081, Tc20= 0.0 | frozen: 1.4= 27.9, 2.0= 52.6

[SECTION 4] Perturbative QCD (a4 <= 1) Full-Volume Phase Diagram (SFHo & SFHx & DD2 & GM1, mid-window B_eff)
  EOS = SFHo:
    a4=1.00, B=53.17 (MmaxQS=2.08) | C14=29.3 C20=53.5 | T14=60.4(1.4) T20=302.0(1.2) | D14=63.6(1.9) D20=176.0(1.6) | [63.6, 302.0] (+238.5)
    a4=0.85, B=44.74 (MmaxQS=2.27) | C14=23.3 C20=22.6 | T14=38.8(1.4) T20=181.4(1.2) | D14=40.5(4.9) D20= 82.7(1.6) | [40.5, 181.4] (+140.8)
    a4=0.75, B=39.13 (MmaxQS=2.43) | C14=20.5 C20=19.9 | T14=27.9(7.4) T20= 67.2(1.2) | D14=30.5(7.9) D20= 30.5(9.4) | [30.5,  67.2] ( +36.6)
    a4=0.70, B=36.33 (MmaxQS=2.52) | C14=19.4 C20=18.8 | T14=24.5(8.5) T20= 24.5(9.4) | D14=27.2(8.5) D20= 27.1(9.6) | [27.2,  27.1] (  -0.0)
  SFHo full-volume saddle_min:
    a4=1.00: [84.1, 335.1] (+251.0) | a4=0.85: [60.4, 211.9] (+151.6) | a4=0.70: [38.3, 38.3] (-0.0, r_pk=7.3-9.3 km)
  SFHx: a4=0.85 -> [45.3, 107.2] (+61.9); a4=0.75 -> [32.0, 32.0] (-0.0)
  DD2 : a4=0.85 -> [55.0,  93.4] (+38.4); a4=0.70 -> [38.6, 48.1] (+9.6)
  GM1 : a4=0.85 -> [46.7,  78.2] (+31.5); a4=0.70 -> [31.0, 33.5] (+2.6)

[SECTION 5] Hyperonic EOS Inversion (m_sv = 548 MeV)
  SFHoY (Mmax=1.752): B=54(a4=1.0) frz:[46.8,46.8] sad:[63.9,63.9] | B=45(0.85) frz:[35.0,35.0] sad:[49.1,49.1] | B=39(0.70) frz:[20.4,20.4] sad:[30.8,30.7]
  DD2Y  (Mmax=2.034): B=54(a4=1.0) frz:[56.9,120.7](+63.8) sad:[71.3,173.3](+102.0) | B=45(0.85) frz:[44.0,44.1](+0.1) sad:[55.6,84.3](+28.7) | B=39(0.70) frz:[25.7,25.7] sad:[36.6,36.5]

[SECTION 6] Conversion Remnants & GW170817 Lambda_tilde (90% HPD: 70-720)
  udQS(B=44.74, a4=0.85): Mmax=2.274, R1.4=12.03, L1.4=907, R2.0=12.91 | SFHo2.0->M=1.967 (R=12.89), E_conv=+0.59e53 erg
  udQS(B=39.00, a4=0.70): Mmax=2.435, R1.4=12.66, L1.4=1273, R2.0=13.72 | SFHo2.0->M=2.009 (R=13.72), E_conv=-0.16e53 erg
  GW170817 (q=1.00..0.73): SFHo-SFHo=355-357, SFHx-SFHx=483-491 | udQS-udQS(0.85)=974-1030 | udQS(0.85)-SFHo=613-694

[SECTION 7] Sensitivity Budget (SFHo 1.4 Msun, tDelep, B=54, a4=1): baseline = 60.98 MeV/fm^2
  tau(1ms->100s): 59.90->61.25 (+1.35) | T^4: 59.96 (-1.03) | no-gluons: 60.18 (-0.80) | full-vol: 62.12 (+1.13)
  incomp dP: 57.92 (-3.06) | MRE curv (gamma=17.00): 54.13 (-6.86) | saddle LCN/min/GCN: 65.18/81.43/87.18 (|dW/dR|=9.1e-07)
  Cold 1.4 (13.8 Gyr): bounce(rho_H)=27.88, bounce(w_H)=27.88, Bohr-WKB(E0>0)=28.68 MeV/fm^2
ALL ASSERTIONS PASSED. Total runtime: 152.36 s.
```

## Sources

Every source listed below was directly downloaded and inspected in full (LaTeX source or PDF):

1. B. Holdom, J. Ren, and C. Zhang, *Quark matter may not be strange*, Phys. Rev. Lett. **120**, 222001 (2018), https://arxiv.org/abs/1707.06610, DOI: `10.1103/PhysRevLett.120.222001`.
2. J. Ren and C. Zhang, *Quantum nucleation of up-down quark matter and astrophysical implications*, Phys. Rev. D **102**, 083003 (2020), https://arxiv.org/abs/2006.09604, DOI: `10.1103/PhysRevD.102.083003`.
3. C. Zhang, *Probing up-down quark matter via gravitational waves*, Phys. Rev. D **101**, 043003 (2020), https://arxiv.org/abs/1908.10355, DOI: `10.1103/PhysRevD.101.043003`.
4. C. Zhang and R. B. Mann, *Unified interacting quark matter and its astrophysical implications*, Phys. Rev. D **103**, 063018 (2021), https://arxiv.org/abs/2009.07182, DOI: `10.1103/PhysRevD.103.063018`.
5. C.-J. Xia, J.-F. Xu, G.-X. Peng, and R.-X. Xu, *Interface effects of quark matter: light-quark nuggets and compact stars*, Phys. Rev. D **106**, 034016 (2022), https://arxiv.org/abs/2205.10610, DOI: `10.1103/PhysRevD.106.034016`.
6. C. Zhang and J. Ren, *Hybrid stars may have an inverted structure*, Phys. Rev. D **108**, 063012 (2023), https://arxiv.org/abs/2211.12043, DOI: `10.1103/PhysRevD.108.063012`.
7. Z. Cao and L.-W. Chen, *Neutron Star versus Quark Star in the Multimessenger Era*, Phys. Rev. D **114**, 083022 (2026), https://arxiv.org/abs/2308.16783, DOI: `10.1103/4fr7-xqxt`.
8. W.-L. Yuan and A. Li, *Two-flavor color superconducting quark stars may not exist*, Astrophys. J. **966**, 3 (2024), https://arxiv.org/abs/2312.17102, DOI: `10.3847/1538-4357/ad354f`.
9. T. E. Restrepo, J.-L. Kneur, C. Providência, and M. B. Pinto, *Comparing strange and non-strange quark stars within resummed QCD at NLO*, Phys. Rev. D **112**, 054013 (2025), https://arxiv.org/abs/2501.14935, DOI: `10.1103/7x41-j7mv`.
10. S.-P. Wang, Z.-Y. Lu, Z.-J. Ma, R.-Y. Yang, J.-F. Xu, and X. Fu, *Probing the nonstrange quark star equation of state with compact stars and gravitational waves*, Phys. Rev. D **112**, 094036 (2025), https://arxiv.org/abs/2510.24396, DOI: `10.1103/d7pv-1dqt`.
11. C. Zhang, *Is Hadron–Quark Conversion Slow Enough to Stabilize Hybrid Stars?* (Dec 2026), https://arxiv.org/abs/2612.25286.
12. K. Iida and K. Sato, *Quantum nucleation of two-flavor quark matter in neutron stars*, Prog. Theor. Phys. **98**, 277 (1997), https://arxiv.org/abs/astro-ph/9705211, DOI: `10.1143/PTP.98.277`.
13. K. Iida and K. Sato, *Effects of hyperons on the dynamical deconfinement transition in cold neutron star matter*, Phys. Rev. C **58**, 2538 (1998), https://arxiv.org/abs/nucl-th/9808056, DOI: `10.1103/PhysRevC.58.2538`.
14. I. Bombaci, D. Logoteta, P. K. Panda, C. Providência, and I. Vidaña, *Quark matter nucleation in hot hadronic matter*, Phys. Lett. B **680**, 448 (2009), https://arxiv.org/abs/0910.4109, DOI: `10.1016/j.physletb.2009.09.039`.
15. I. Bombaci, D. Logoteta, C. Providência, and I. Vidaña, *Effects of quark matter nucleation on the evolution of proto-neutron stars*, Astron. Astrophys. **528**, A71 (2011), https://arxiv.org/abs/1102.1665, DOI: `10.1051/0004-6361/201015783`.
16. I. Bombaci, D. Logoteta, I. Vidaña, and C. Providência, *Quark matter nucleation in neutron stars and astrophysical implications*, Eur. Phys. J. A **52**, 58 (2016), https://arxiv.org/abs/1601.04559, DOI: `10.1140/epja/i2016-16058-5`.
17. B. W. Mintz, E. S. Fraga, G. Pagliara, and J. Schaffner-Bielich, *Nucleation of quark matter in protoneutron star matter*, Phys. Rev. D **81**, 123012 (2010), https://arxiv.org/abs/0910.3927, DOI: `10.1103/PhysRevD.81.123012`.
18. L. F. Palhares and E. S. Fraga, *Droplets in the cold and dense linear sigma model with quarks*, Phys. Rev. D **82**, 125018 (2010), https://arxiv.org/abs/1006.2357, DOI: `10.1103/PhysRevD.82.125018`.
19. M. Guerrini, G. Pagliara, A. Drago, and A. Lavagno, *Thermal fluctuations of matter composition and quark nucleation in compact stars*, Astrophys. J. **974**, 45 (2024), https://arxiv.org/abs/2404.06463, DOI: `10.3847/1538-4357/ad67cc`.
20. M. Guerrini, G. Pagliara, A. Lavagno, and A. Drago, *Role of thermal fluctuations in nucleation of three-flavor quark matter*, Universe **11**, 258 (2025), https://arxiv.org/abs/2506.00139, DOI: `10.3390/universe11080258`.
21. M. Guerrini, G. Pagliara, L. Passarella, and A. Drago, *Coexistence of strange quark stars and neutron stars: metastability and nucleation in proto-neutron stars*, Phys. Rev. D **114**, 094048 (2026), https://arxiv.org/abs/2610.00699, DOI: `10.1103/4bjg-kkn5`.
22. A. W. Steiner, M. Hempel, and T. Fischer, *Core-collapse supernova equations of state based on neutron star observations*, Astrophys. J. **774**, 17 (2013), https://arxiv.org/abs/1207.2184, DOI: `10.1088/0004-637X/774/1/17` (published O2scl `SFHo`/`SFHx` parameter tables).
23. A. W. Steiner, M. Prakash, J. M. Lattimer, and P. J. Ellis, *Isospin asymmetry in nuclei and neutron stars*, Phys. Rept. **411**, 325 (2005), https://arxiv.org/abs/nucl-th/0410066, DOI: `10.1016/j.physrep.2005.02.004`.
24. S. Typel, G. Röpke, T. Klähn, D. Blaschke, and H. H. Wolter, *Composition and thermodynamics of nuclear matter with light clusters*, Phys. Rev. C **81**, 015803 (2010), https://arxiv.org/abs/0908.2344, DOI: `10.1103/PhysRevC.81.015803`.
25. M. Fortin, M. Oertel, and C. Providência, *Hyperons in hot dense matter: what do the constraints tell us for equation of state?*, Publ. Astron. Soc. Aust. **35**, e044 (2018), https://arxiv.org/abs/1711.09427, DOI: `10.1017/pasa.2018.32`.
26. M. Dutra et al., *Relativistic mean-field hadronic models under nuclear matter constraints*, Phys. Rev. C **90**, 055203 (2014), https://arxiv.org/abs/1405.3633, DOI: `10.1103/PhysRevC.90.055203`.
27. J. S. Read, B. D. Lackey, B. J. Owen, and J. L. Friedman, *Constraints on a phenomenologically parameterized neutron-star equation of state*, Phys. Rev. D **79**, 124032 (2009), https://arxiv.org/abs/0812.2163, DOI: `10.1103/PhysRevD.79.124032`.

## Comparison with known results

- **Versus Ren & Zhang (`2006.09604`) — the benchmark setting PC-4625 to E3:**
  - `2006.09604` computed only cold ($T=0, Y_\nu=0$) quantum tunneling with hydrodynamic inertia $M_{\rm hydro}$ alone and $a_4 = 1$, concluding that standard nuclear EOSs crossing $n_H = n_Q$ convert instantaneously regardless of $\sigma_s$ and requiring custom stiff EOSs (`HM1`) with $\sigma_s \sim 45\text{--}60\,\mathrm{MeV\,fm^{-2}}$.
  - Our unified wall+hydrodynamic bounce $S_E = S_4^{\rm Coleman}\mathcal{F}(\eta_{\rm hw})$ proves that `2006.09604`'s divergence is an artifact of omitting $M_{\rm wall} = 4\pi \sigma_s R^2$: cold tunneling on realistic nuclear EOSs (`SFHo`, `SFHx`, `DD2`, `GM1`) is finite everywhere and actually lowers cold $\sigma_{\rm crit}(1.4\,M_\odot)$ to $27\text{--}39\,\mathrm{MeV\,fm^{-2}}$ at $B_{\rm eff}=52$.
  - However, solving the previously untreated **hot PNS thermal activation problem** reverses the net conclusion at low $\sigma_s$: thermal activation during PNS birth ($T_c \sim 30\text{--}70\,\mathrm{MeV} \gg T_{\rm co}$) raises the true $1.4\,M_\odot$ survival bound to $58\text{--}83\,\mathrm{MeV\,fm^{-2}}$ at $a_4=1$ ($40\text{--}60\,\mathrm{MeV\,fm^{-2}}$ at $a_4=0.85$), ruling out $\sigma_{s0} \approx 20\,\mathrm{MeV\,fm^{-2}}$ (`1707.06610`) while opening a wide two-family window at moderate-to-large $\sigma_s$ across all four nucleonic RMF EOSs (`SFHo`, `SFHx`, `DD2`, `GM1`).
- **Versus Guerrini et al. (`2404.06463`, `2506.00139`, `2610.00699`) and Bombaci et al. (`0910.4109`, `1102.1665`, `1601.04559`):**
  - Bombaci et al. and Guerrini et al. (`2610.00699`) analyzed hot PNS thermal nucleation for **3-flavor SQM** (or non-self-bound hybrid stars in `2404.06463`), explicitly excluding the self-bound $ud$QM region and omitting cold quantum tunneling (`2610.00699` Sec. VI). For SQM on `SFHo-HΔ`, Guerrini et al. (`2610.00699`) found $\sigma_{\rm crit} \gtrsim 67\,\mathrm{MeV\,fm^{-2}}$ set solely at $t_{T_{\max}}$, with hyperons facilitating SQM nucleation.
  - Our $ud$QM calculation establishes three sharp qualitative differences between $ud$QM and SQM two-family scenarios: (i) in $ud$QM, the just-deleptonized stage $t_{\rm delep}$ competes with and on `SFHo` exceeds $t_{T_{\max}}$ as the strictest $1.4\,M_\odot$ survival bottleneck (by $+16.1\,\mathrm{MeV\,fm^{-2}}$ under `saddle_min`); (ii) hyperons (`SFHoY*`, `DD2Y` with $m_{sv}=548\,\mathrm{MeV}$) *inhibit* rather than promote $ud$QM conversion, closing the two-family window completely on `SFHoY*` and for frozen-flavor `DD2Y` at $a_4 \le 0.85$; and (iii) for pQCD-corrected $ud$QM ($a_4 \in [0.75, 0.90]$), high-pressure re-hadronization eliminates cold coexistence while preserving a purely thermally driven coexistence window down to $a_4 \approx 0.71\text{--}0.76$, below which off-center shell locking closes coexistence completely.
- **Versus 2023–2026 $ud$QS EOS & Bayesian studies (`2308.16783`, `2501.14935`, `2510.24396`, `2612.25286`) and earlier Physics Commons submissions:**
  - Zero earlier GitHub submissions existed for PC-4625 (`[PC-4625]`/`[PC-004625]`). Recent multimessenger studies such as Cao & Chen (`2308.16783`, Sept 2026) showed Bayesian preference for two-family NS–$ud$QS coexistence over pure $ud$QSs assuming nucleation is sufficiently suppressed, without computing nucleation rates. Our computation supplies the missing dynamical bridge, identifying $a_4 \approx 0.85, B_{\rm eff} \approx 45\,\mathrm{MeV\,fm^{-3}}$ with soft nucleonic EOS (`SFHo`) and $41\text{--}60 \lesssim \sigma_s \lesssim 181\text{--}212\,\mathrm{MeV\,fm^{-2}}$ as the joint nucleationally open and multimessenger-viable sweet spot.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-146 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
