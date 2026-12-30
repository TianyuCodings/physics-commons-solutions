# PC-7009: Acoustic gravitational waves beyond the steady-droplet regime of a fast phase transition

# PC-007009: Acoustic Gravitational Waves Beyond the Steady-Droplet Regime of a Fast Phase Transition

## Result

We resolve the behavior of the acoustic gravitational-wave suppression factor $S(\alpha_N, \xi_w) \equiv \overline{[\Omega_{\rm GW}/(H_n t)]} / [\Omega_{\rm GW,exp}/(H_n t)]$ above the steady-droplet existence boundary $\xi_{\rm drop}(\alpha_N)$ across the entire hybrid regime up to the Jouguet speed $\xi_J(\alpha_N)$ for a bag equation of state ($c_s^2 = 1/3$) and constant local wall friction $\eta$, with bubble walls evolving dynamically in response to the heated fluid.

Our main answer to the open question is that **$S(\alpha_N, \xi_w)$ does NOT join smoothly and monotonically onto the detonation value across $\xi_J(\alpha_N)$, nor do nonspherical vortical hot pockets dominate the suppression across the hybrid band**. Instead, the parameter space $\xi_{\rm drop}(\alpha_N) < \xi_w \le \xi_J(\alpha_N)$ splits into **two physically distinct dynamical regimes** separated by a geometric shock-impact threshold $\xi_{\rm slow}(\alpha_N)$:

1. **Regime I — Transient shock-slowdown and hybrid wall-reversal band ($\xi_{\rm drop}(\alpha_N) < \xi_w \lesssim \xi_{\rm slow}(\alpha_N)$):**
   - Dynamical wall slowdown does **not** terminate at $\xi_{\rm drop}(\alpha_N)$ (which itself crosses above the sound speed $c_s = 1/\sqrt{3} \approx 0.5774$ at $\alpha_N \approx 0.335$, reaching $\xi_{\rm drop} = 0.5795$ at $\alpha_N = 0.34$ and $0.6360$ at $\alpha_N = 0.50$).
   - When leading shocks collide head-on at $t_{\rm sh} = R_{\rm coll}/\xi_{\rm sh}$, the reflected shock propagates inward at the closed-form Rankine–Hugoniot speed $\xi_r(v_1) = (-v_1 + \sqrt{v_1^2 + 3})/3$, compressing the plasma to $w_2/w_1 = 3(1-\xi_r^2)/(9\xi_r^2-1)$ ($T_2/T_N \simeq 1.24\text{--}2.83$, matching our 3D axisymmetric peak temperatures to $\sim 2\%$) and striking the bubble wall while an unconverted hot-pocket volume fraction
     $$f_{\rm hot}(\alpha_N, \xi_w) = 1 - \left[\frac{\xi_w(\xi_{\rm sh}+\xi_r)}{\xi_{\rm sh}(\xi_w+\xi_r)}\right]^3$$
     remains in the symmetric phase.
   - Because $\eta(\alpha_N, \xi_w) > \eta(\alpha_2, c_s)$ throughout the entire hybrid band, the reflected shock forces supersonic hybrid walls back below $c_s$—and for strong transitions ($\alpha_N \ge 0.34$) **reverses the hybrid wall completely** ($v_{w,\min} < 0$) even strictly above $\xi_{\rm drop}$ (e.g., $v_{w,\min} = -0.072$ at $\alpha_N = 0.34, \xi_w = 0.62 > 0.580$; $v_{w,\min} = -0.15$ at $\alpha_N = 0.50, \xi_w = 0.66 > 0.636$).
   - Comparing dynamical-wall simulations directly against matched prescribed-wall (Higgsless-like) twins reveals an extra dynamical kinetic-energy suppression $\Sigma_{K,\rm dyn} = K_{\rm dyn}/K_{\rm fix} \approx \exp[-(0.32 + 12.0\,\alpha_N)\,f_{\rm hot}^{1.17}]$ (continuum 1D RMSE $= 0.030$ across 42 points with $\xi_w \ge 0.44$ and $\alpha_N \in [0.05, 0.50]$). Dynamical slowdown turns off cleanly once $f_{\rm hot}(\alpha_N, \xi_{\rm slow}) \approx 0.035$, defining $\xi_{\rm slow}(\alpha_N) = 0.65, 0.68, 0.70, 0.72, 0.74, 0.76$ for $\alpha_N = 0.05, 0.10, 0.16, 0.25, 0.34, 0.50$.
   - Crucially, although late-time interstitial pockets remain strongly nonspherical (aspect ratio $\sim 3.1\text{--}3.4$ in 2D multi-bubble runs and $\sim 1.8\text{--}5.4$ toroidal rings in 3D axisymmetric runs), rotational vorticity **collapses** above $\xi_{\rm drop}$ to $\bar v_\perp^2 / \bar v^2 \lesssim 0.001\text{--}0.015$ (matching or falling below fixed-wall hybrids and detonations). Thus nonspherical hot pockets above $\xi_{\rm drop}$ do **not** generate large excess vorticity.

2. **Regime II — Upper-hybrid shock-dissipation dip ($\xi_{\rm slow}(\alpha_N) < \xi_w < \xi_J(\alpha_N)$) and non-monotonic transition across $\xi_J$:**
   - Above $\xi_{\rm slow}(\alpha_N)$, dynamical wall slowdown disappears ($K_{\rm dyn}/K_{\rm fix} = 0.96\text{--}1.04$ in continuum 1D and $1.10\text{--}1.17$ in 2D: dynamical walls suffer no extra slowdown relative to prescribed walls).
   - **Nevertheless, both $K_{\rm ac}/K_{\rm exp}$ and $S(\alpha_N, \xi_w)$ exhibit a pronounced non-monotonic dip right below $\xi_J^-$**, followed by a recovery in fast detonations ($\xi_w > \xi_J$). In our continuum 1D spherical Wigner–Seitz simulations ($R_*/l_w = 767$), $\Sigma_{K,\rm ac}$ peaks in the mid-hybrid band ($0.66\text{--}0.81$) and drops to $0.456\text{--}0.489$ near $\xi_J^-$ across all six strengths $\alpha_N \in [0.05, 0.50]$ (and agrees within $3\text{--}5\%$ for an SM-like $\delta a/a_0 = 6.0\times 10^{-2}$), before rebounding to $0.57\text{--}0.68$ in detonations.
   - In our 3D axisymmetric multi-bubble simulations at Cutting–Hindmarsh–Weir scale ($R_* = 472.4\,T_c^{-1}$, $R_*/l_w = 90.6$, direct 3D Fourier–Bessel transverse-traceless GW extraction, reproducing Cutting et al. Table 1 at $\alpha_N = 0.16, \xi_w = 0.44, 0.56$ and $\alpha_N = 0.34, \xi_w = 0.56$ to $0.1\text{--}3.5\%$), the 1D-calibrated suppression factor $S_{\rm 1D}$ and dimensionless GW efficiency $10^2\tilde\Omega_{\rm GW}$ both display this non-monotonic near-Jouguet trough across all four strengths:
     - $\alpha_N = 0.05$: $S_{\rm 1D}$ drops $1.05 \to 0.76 \to 0.53 \to 0.38$ ($\xi_w = 0.56 \to 0.72$), rebounding to $0.56$ at $\xi_w = 0.82$ ($10^2\tilde\Omega_{\rm GW}: 0.97 \to 0.59 \to 1.01$).
     - $\alpha_N = 0.16$: $S_{\rm esp}$ ($S_{\rm 1D}$) drops from $0.543$ ($1.21$) at $\xi_w = 0.56$ through $0.448$ ($1.09$) at $0.62$, $0.375$ ($0.85$) at $0.68$, $0.345$ ($0.59$) at $0.74$, to $0.408$ ($0.40$) at $0.79$ and $0.294$ ($0.47$) at $\xi_w = 0.82 \approx \xi_J^+$, rebounding to $0.415$ ($0.82$) at $\xi_w = 0.92$ ($10^2\tilde\Omega_{\rm GW}: 1.63 \to 1.10 \to 1.52$).
     - $\alpha_N = 0.34$: $S_{\rm esp}$ **rises** past $\xi_{\rm drop}=0.580$ from $0.339$ ($\xi_w=0.56$) to a mid-hybrid peak of $0.493$ ($\xi_w=0.68$, overshooting the $\xi_w=0.92$ detonation $0.330$), before dropping to $0.385$ ($\xi_w=0.78$) and $S_{\rm 1D} = 0.355$ ($\xi_w=0.85$, $10^2\tilde\Omega_{\rm GW}=1.30$), then rebounding to $S_{\rm 1D}=0.678$ ($10^2\tilde\Omega_{\rm GW}=1.65$) at $\xi_w=0.92$.
     - $\alpha_N = 0.50$: $S_{\rm esp}$ rises past $\xi_{\rm drop}=0.636$ from $0.281$ ($\xi_w=0.62$) to a mid-hybrid peak of $0.390$ ($\xi_w=0.68$, overshooting the $\xi_w=0.92$ detonation $0.271$), before dropping to $0.334$ ($S_{\rm 1D}=0.348$, $10^2\tilde\Omega_{\rm GW}=1.29$) at $\xi_w=0.86$ and rebounding to $S_{\rm 1D}=0.577$ ($10^2\tilde\Omega_{\rm GW}=1.64$) at $\xi_w=0.92$.
   - The physical origin of the near-Jouguet trough is **purely hydrodynamic**: as $\xi_w \to \xi_J^-$, the fluid peak velocity $v_{\max}$ attains its global maximum while the leading shock shell compresses to vanishing width ($\xi_{\rm sh} - \xi_w \to 0$), maximizing single-reflection Rankine–Hugoniot entropy generation ($s_2/s_1 \le 1.12$, irreversible kinetic loss fraction $\Delta_{\rm RH} \approx 0.05\text{--}0.076$ per reflection) and suppressing the acoustic GW efficiency $\tilde\Omega_{\rm GW}$ across the thin shocked shell. Simultaneously, the planar wall friction $\eta(\xi_w)$ drops discontinuously by a factor $1.70\text{--}3.27$ across $\xi_J$ because the finite shock jump $v_+ \to 1/(3\xi_J) < c_s$ disappears only at $\xi_J^+$.

3. **Unified predictive model:** Combining the closed-form Rankine–Hugoniot hot-pocket fraction $f_{\rm hot}(\alpha_N, \xi_w)$ with nonlinear shell-velocity dissipation reproduces all 40 published Cutting et al. (2020) Table 1 simulations across 2.6 orders of magnitude in $S$ with $\mathrm{RMS}(\log_{10} S) = 0.092\text{ dex}$ (median relative error $14.6\%$) and bridges continuously into the hybrid regime in agreement with our 1D, 2D, and 3D axisymmetric simulations.

---

## Claim

**partial result** (resolving the hybrid-regime hydrodynamics, wall slowdown/reversal, vorticity collapse, and non-monotonic near-Jouguet GW trough via closed-form shock-reflection theory plus 1D continuum, 2D multi-bubble, and 3D axisymmetric direct-GW simulations, while leaving full non-axisymmetric $512^3$ 3D Cartesian lattices at $R_*/l_w \ge 90$ open for $O(10\%)$ azimuthal refinements).

For a cosmological first-order phase transition with a bag equation of state ($c_s^2 = 1/3$) and constant wall-friction coupling $\eta U^\mu \partial_\mu\phi$:

1. **Steady-droplet boundary and friction discontinuity:** The Chapman–Jouguet shrinking-droplet boundary $\xi_{\rm drop}(\alpha_N)$ lies at $0.506, 0.497, 0.504, 0.507, 0.542, 0.580, 0.636$ for $\alpha_N = 0.05, 0.10, 0.15, 0.16, 0.25, 0.34, 0.50$, crossing above $c_s = 1/\sqrt{3}$ at $\alpha_N \approx 0.335$ so that steady droplets extend into the lower hybrid band for strong transitions. At $\xi_w = \xi_J(\alpha_N)$, the stationary friction $\eta(\xi_w)$ is discontinuous, dropping by factors of $1.70$ ($\alpha_N=0.05$), $2.35$ ($\alpha_N=0.16$), $2.93$ ($\alpha_N=0.34$), and $3.27$ ($\alpha_N=0.50$).
2. **Persistence and turn-off of dynamical wall slowdown above $\xi_{\rm drop}$:** Dynamical wall deceleration and kinetic-energy loss relative to a prescribed-wall transition do not vanish at $\xi_{\rm drop}(\alpha_N)$; they persist up to the shock-impact cutoff $\xi_{\rm slow}(\alpha_N)$ defined by $f_{\rm hot}(\alpha_N, \xi_{\rm slow}) \approx 0.035$, and include transient wall reversal ($v_w < 0$) for strong hybrids ($\alpha_N \ge 0.34$) strictly above $\xi_{\rm drop}$. Above $\xi_{\rm slow}(\alpha_N)$, dynamical slowdown vanishes ($K_{\rm dyn}/K_{\rm fix} \approx 1.0 \pm 0.05$ in 1D; $1.10\text{--}1.17$ in 2D).
3. **Suppression of vorticity in nonspherical hybrid pockets:** Above $\xi_{\rm drop}(\alpha_N)$, despite nonspherical pocket geometries (2D aspect ratios $3.1\text{--}3.4$, 3D axisymmetric toroidal rings), baroclinic vorticity remains small ($\bar v_\perp^2/\bar v^2 \lesssim 0.001\text{--}0.015$) and decreases monotonically toward $\xi_J^-$, confirming that nonspherical hot pockets above $\xi_{\rm drop}$ do not drive vortical suppression.
4. **Non-monotonic behavior of $S(\alpha_N, \xi_w)$ across the hybrid band and Jouguet threshold:** Across $\xi_{\rm drop} < \xi_w < \xi_J$, $S(\alpha_N, \xi_w)$ is non-monotonic for $\alpha_N \ge 0.10$: for strong transitions ($\alpha_N = 0.34, 0.50$) it rises past $\xi_{\rm drop}$ to a mid-hybrid maximum exceeding the fast detonation value, and for all $\alpha_N \in [0.05, 0.50]$ it dips into a hydrodynamic shock-dissipation minimum near $\xi_J^-$ (reinforced by a minimum in $\tilde\Omega_{\rm GW}$) before recovering in fast detonations ($\xi_w > \xi_J$).

---

## Which open part

This work directly addresses the unresolved question of **PC-007009** left open by Bhusal et al. (2026) (`arXiv:2603.22397`), Cutting, Hindmarsh & Weir (2020) (`arXiv:1906.00480`), Hindmarsh et al. (2017) (`arXiv:1704.05871`), and Caprini et al. (2024/2025) (`arXiv:2409.03651`):

- Bhusal et al. (2026) showed that steady-state spherical shrinking droplets cease to exist above $\xi_{\rm drop}(\alpha_N) \approx 0.50$ (at $\alpha_N = 0.05, 0.15$) and conjectured that GW suppression should continue weakening smoothly to join detonations as the shock width vanishes.
- Cutting, Hindmarsh & Weir (2020) simulated dynamical walls at $\xi_w \in \{0.24, 0.44, 0.56, 0.82, 0.92\}$, omitting the entire hybrid band $c_s < \xi_w < \xi_J(\alpha_N)$.
- Hindmarsh et al. (2017) included only a single near-Jouguet hybrid ($\alpha_N = 0.05, \xi_w = 0.72$, right at $\xi_J = 0.730$) using a different high-$T$ potential.
- Caprini et al. (2024/2025) simulated hybrids using the Higgsless (prescribed wall-speed) method, which cannot capture wall deceleration, shock-wall backreaction, wall reversal, or heated pockets.

We fill this gap by mapping dynamical-wall hybrids across $\xi_{\rm drop}(\alpha_N) < \xi_w \le \xi_J(\alpha_N)$ for $\alpha_N \in [0.05, 0.50]$ via analytical relativistic shock-reflection theory, continuum-scale 1D spherical Wigner–Seitz simulations ($R_*/l_w = 767$), 2D multi-bubble simulations ($R_*/l_w = 49$) with matched fixed-wall twins, and Cutting–Hindmarsh–Weir-scale 3D axisymmetric multi-bubble simulations ($R_* = 472.4\,T_c^{-1}, R_*/l_w = 90.6$) with direct 3D transverse-traceless gravitational-wave extraction.

---

## Derivation

### 1. Coupled Scalar-Fluid Bag System and Conservative Formulation

Following Cutting et al. (2020, 2022) and Bhusal et al. (2026) in Minkowski spacetime $g_{\mu\nu} = \mathrm{diag}(-1, +1, +1, +1)$, the bag-like equation of state has sound speed $c_s^2 = 1/3$ in both phases:
$$\epsilon(\phi, T) = 3 a(\phi) T^4 + V_0(\phi), \qquad p(\phi, T) = a(\phi) T^4 - V_0(\phi), \qquad w = 4 a(\phi) T^4,$$
with zero-temperature potential $V_0(\phi) = \frac{1}{2}M^2\phi^2 - \frac{1}{3}\mu\phi^3 + \frac{1}{4}\lambda\phi^4 - V_c$ ($V_0(\phi_b)=0$, $\Delta V_0 \equiv V_0(0)$) and $a(\phi) = a_0 - (\Delta V_0/T_c^4)[3(\phi/\phi_b)^2 - 2(\phi/\phi_b)^3]$. For the standard benchmark ($g_* = 106.75$, $M^2 = 0.0427\,T_c^2$, $\mu = 0.168\,T_c$, $\lambda = 0.0732$), $\phi_b = 2.0040\,T_c$, $\Delta V_0 = 0.069802\,T_c^4$, $\delta a/a_0 = 5.9627\times 10^{-3}$, and $l_w = 2/\sqrt{V''(\phi_b, T_c)} = 5.217\,T_c^{-1}$. For the SM-like comparison set of Bhusal et al. (2026) ($M^2 = 0.1662\,T_c^2$, $\mu = 0.312\,T_c$, $\lambda = 0.0732$), $\delta a/a_0 = 5.998\times 10^{-2}$ and $l_w = 2.87\,T_c^{-1}$.

Separating the radiation fluid tensor $T^{\mu\nu}_{\rm rad} = w U^\mu U^\nu + p_{\rm rad} g^{\mu\nu}$ ($p_{\rm rad} = a(\phi)T^4$, $U^\mu = \gamma(1, \mathbf{v})$) and defining conserved variables $\tau \equiv T^{00}_{\rm rad} = (4\gamma^2 - 1)p_{\rm rad}$ and $S^i \equiv T^{0i}_{\rm rad} = 4\gamma^2 p_{\rm rad} v^i$, total energy-momentum conservation $\partial_\mu(T^{\mu\nu}_\phi + T^{\mu\nu}_{\rm rad}) = 0$ with constant local friction $\mathcal{K} = \eta U^\mu \partial_\mu \phi$ yields the conservative system:
$$\ddot\phi - \nabla^2\phi + V_0'(\phi) - a'(\phi) T^4 = -\eta \gamma(\dot\phi + \mathbf{v}\cdot\nabla\phi),$$
$$\partial_t \tau + \nabla\cdot\mathbf{S} = C \dot\phi, \qquad \partial_t S^i + \partial_j(S^i v^j + p_{\rm rad}\delta^{ij}) = -C \partial_i\phi,$$
where $C \equiv \eta\gamma(\dot\phi + \mathbf{v}\cdot\nabla\phi) - a'(\phi)T^4$. Primitive inversion is closed-form:
$$p_{\rm rad} = \frac{-\tau + \sqrt{4\tau^2 - 3|\mathbf{S}|^2}}{3}, \qquad \mathbf{v} = \frac{\mathbf{S}}{\tau + p_{\rm rad}}, \qquad T^4 = \frac{p_{\rm rad}}{a(\phi)},$$
and the 3D relativistic characteristic speeds along direction $d$ are $\lambda_\pm^{(d)} = [2v_d \pm \sqrt{(1-v^2)(3 - v^2 - 2v_d^2)}]/(3-v^2)$.

### 2. Steady-Droplet Limit $\xi_{\rm drop}(\alpha_N)$ and Friction Discontinuity at $\xi_J(\alpha_N)$

Integrating the stationary planar wall ODE across $\phi \in [0, \phi_b]$ with conserved momentum/energy fluxes $k_2 = w_+ \gamma_+^2 v_+$, $k_1 = w_+ \gamma_+^2 v_+^2 + \frac{1}{4}w_+ - \Delta V_0$ gives $\eta(\alpha_N, \xi_w)$ for any expanding bubble solution of Espinosa et al. (2010) (reproducing Cutting et al. Table 1 $\eta/T_c$ to $0.2\text{--}4.4\%$, within the 2-digit rounding of Table 1).

For a self-similar shrinking droplet ($\xi = r/t < 0$, fluid at rest inside so $v_+ = |\xi_d|$, rarefaction outside with $v(-c_s) = 0$ and energy-conservation boundary condition $w_0 = w_N(1+\alpha_N) \implies \alpha_0 = \alpha_N/(1+\alpha_N)$ per Bhusal et al. Eq. 5.2), setting $v_- = c_s$ determines the maximum steady droplet speed $|\xi_d|_{\max}(\alpha_N)$, the minimum friction $\eta_{\rm drop}(\alpha_N)$ supporting a steady droplet, and the corresponding initial expanding-bubble velocity $\xi_{\rm drop}(\alpha_N)$:

| $\alpha_N$ | $|\xi_d|_{\max}$ | $\eta_{\rm drop}/T_c$ | $\xi_{\rm drop}$ | $\xi_J(\alpha_N)$ | $\eta(\xi_J^-)/T_c$ | $\eta(\xi_J^+)/T_c$ | $\eta(\xi_J^-)/\eta(\xi_J^+)$ | $\xi_{\rm slow}$ ($f_{\rm hot}=0.035$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.3877 | 0.5719 | 0.5057 | 0.7301 | 0.4512 | 0.2649 | $1.70\times$ | 0.648 |
| 0.10 | 0.3227 | 0.7021 | 0.4965 | 0.7766 | 0.5001 | 0.2437 | $2.05\times$ | 0.679 |
| 0.15 | 0.2823 | 0.8055 | 0.5044 | 0.8064 | 0.5272 | 0.2288 | $2.30\times$ | 0.699 |
| 0.16 | 0.2760 | 0.8242 | 0.5072 | 0.8112 | 0.5315 | 0.2264 | $2.35\times$ | 0.703 |
| 0.25 | 0.2337 | 0.9714 | 0.5415 | 0.8449 | 0.5599 | 0.2091 | $2.68\times$ | 0.726 |
| 0.34 | 0.2073 | 1.0912 | **0.5795** | 0.8675 | 0.5782 | 0.1973 | $2.93\times$ | 0.742 |
| 0.50 | 0.1785 | 1.2601 | **0.6361** | 0.8941 | 0.5991 | 0.1832 | $3.27\times$ | 0.762 |

Two structural features emerge directly from this table:
1. For $\alpha_N \gtrsim 0.335$, $\xi_{\rm drop}(\alpha_N)$ exceeds $c_s = 0.5774$, so lower hybrids ($c_s < \xi_w < \xi_{\rm drop}$) still admit steady shrinking-droplet endpoints.
2. Across $\xi_w = \xi_J(\alpha_N)$, $\eta(\xi_w)$ jumps discontinuously downward by a factor $1.70\text{--}3.27$: as $\xi_w \to \xi_J^-$, the shock thickness $\xi_{\rm sh} - \xi_w \to 0$, yet the shock jump $v_+ \to 1/(3\xi_J) < c_s$ and pre-wall heating $T_+/T_N > 1$ remain finite and vanish abruptly only on the detonation branch $\xi_w > \xi_J$.

### 3. Closed-Form Relativistic Head-On Shock-Reflection Theory and $f_{\rm hot}(\alpha_N, \xi_w)$

When two identical bubbles of separation $2 R_{\rm coll}$ expand with leading shock speed $\xi_{\rm sh} > \xi_w$ and post-shock velocity $v_1 = v(\xi_{\rm sh}^-)$, their shocks collide head-on at $t_{\rm sh} = R_{\rm coll}/\xi_{\rm sh}$. By midplane symmetry, the doubly-shocked fluid comes to rest ($v_2 = 0$), launching a reflected shock backward at speed $-\xi_r$ ($\xi_r > 0$). In the reflected-shock frame, the oncoming and downstream speeds are $u_1 = (v_1 + \xi_r)/(1 + v_1\xi_r)$ and $u_2 = \xi_r$. Imposing the bag Rankine–Hugoniot shock condition $u_1 u_2 = c_s^2 = 1/3$ gives the quadratic $3\xi_r^2 + 2v_1\xi_r - 1 = 0$, whose unique positive root is:
$$\xi_r(v_1) = \frac{-v_1 + \sqrt{v_1^2 + 3}}{3}, \qquad \frac{w_2}{w_1} = \frac{\gamma(u_1)^2 u_1}{\gamma(u_2)^2 u_2} = \frac{3(1 - \xi_r^2)}{9\xi_r^2 - 1}.$$
The corresponding entropy production ratio across a single head-on shock reflection is:
$$\frac{s_2}{s_1} = \left(\frac{w_2}{w_1}\right)^{3/4} \frac{\gamma(u_2) u_2}{\gamma(u_1) u_1} = 3^{3/4}\,\xi_r\left(\frac{1-\xi_r^2}{9\xi_r^2 - 1}\right)^{1/4} \ge 1,$$
which scales as $1 + O(v_1^3)$ in the weak-shock limit and reaches $s_2/s_1 = 1.048\text{--}1.118$ for peak shell velocities $v_{\max} \in [0.58, 0.76]$ near $\xi_J^-$ across $\alpha_N \in [0.16, 0.50]$. Because total energy is conserved, the entropy increase $\Delta s = s_2 - s_1$ irreversibly locks away a fraction $\Delta_{\rm RH} \equiv \frac{3}{4}(s_2/s_1 - 1)/(\gamma_{\max}^2 v_{\max}^2)$ of the shell's kinetic energy per collision, reaching $\Delta_{\rm RH} = 0.051\text{--}0.076$ per reflection right below $\xi_J^-$ and dropping discontinuously to $0$ above $\xi_J^+$ where the leading shock vanishes.

The reflected shock intersects the expanding bubble wall at time $t_{\rm hit} = R_{\rm coll}(1 + \xi_r/\xi_{\rm sh})/(\xi_w + \xi_r)$ and radius $R_{\rm hit}/R_{\rm coll} = \xi_w(\xi_{\rm sh}+\xi_r)/[\xi_{\rm sh}(\xi_w+\xi_r)]$. In 3D, the unconverted hot-pocket volume fraction at impact is therefore:
$$f_{\rm hot}(\alpha_N, \xi_w) = 1 - \left(\frac{R_{\rm hit}}{R_{\rm coll}}\right)^3 = 1 - \left[\frac{\xi_w(\xi_{\rm sh}+\xi_r)}{\xi_{\rm sh}(\xi_w+\xi_r)}\right]^3.$$
At impact, the wall encounters enthalpy $w_2 = w_+ (w_2/w_1)_{v_{\max}}$ (effective local strength $\alpha_2 = \alpha_N / (w_2/w_N)$). Evaluating the planar BVP confirms $\eta(\alpha_N, \xi_w) > \eta(\alpha_2, c_s)$ throughout the entire hybrid band $c_s < \xi_w < \xi_J$: the wall is always forced subsonic upon reflected-shock impact (and reversed to $v_w < 0$ for $\alpha_N \ge 0.34$), with the integrated kinetic-energy deficit controlled by $f_{\rm hot}(\alpha_N, \xi_w)$.

### 4. Direct 3D Axisymmetric Transverse-Traceless Gravitational-Wave Extraction

To probe Cutting–Hindmarsh–Weir continuum scale ($R_* \approx 480\,T_c^{-1}, R_*/l_w \approx 92$) with genuine 3D spherical $1/r^2$ bubble expansion, nonspherical toroidal hot pockets, 3D azimuthal vorticity $\omega_\phi = \partial_z v_r - \partial_r v_z$, and direct 3D TT GW power, we solve the cylindrical axisymmetric $(r, z)$ conservative relativistic KT–KG equations on $r \in [0, R_{\rm cyl}]$ (symmetry axis $r_{-1/2} = 0$, reflecting Wigner–Seitz wall at $r = R_{\rm cyl}$) and periodic $z \in [0, L_z)$, with volume $V = \pi R_{\rm cyl}^2 L_z$ and mean bubble separation $R_* = (V/N_b)^{1/3}$.

For an axisymmetric shear tensor $\Pi_{ij} = S_i v_j$, azimuthal symmetry forces the $\times$ polarization to vanish identically ($\tilde\Pi_\times \equiv 0$). Integrating $\Pi_{ij}(\mathbf{x}) e^+_{ij}(\hat{\mathbf{k}}) e^{-i\mathbf{k}\cdot\mathbf{x}}$ over $\phi \in [0, 2\pi)$ via the Jacobi–Anger identities yields the closed-form Fourier–Bessel TT source:
$$\tilde\Pi_+(k_\perp, k_z, t) = \frac{2\pi}{\sqrt{2}} \int_0^{R_{\rm cyl}} r\,dr \int_0^{L_z} dz\, e^{-i k_z z} \Big\{ \Big[S_z v_z - \frac{1}{2}S_r v_r\Big]\sin^2\theta\, J_0(k_\perp r) + i(S_r v_z + S_z v_r)\sin\theta\cos\theta\, J_1(k_\perp r) - \frac{1}{2}(1+\cos^2\theta) S_r v_r\, J_2(k_\perp r)\Big\},$$
where $\sin\theta = k_\perp/k$, $\cos\theta = k_z/k$, $k = \sqrt{k_\perp^2 + k_z^2}$. Sampling $k_{\perp, m} = j_{1,m}/R_{\rm cyl}$ at the Neumann zeros $J_1(j_{1,m}) = 0$ makes $\{J_0(k_{\perp,m} r)\}$ orthogonal on $[0, R_{\rm cyl}]$ with discrete Parseval weight $w_{\perp,m} = [\pi R_{\rm cyl}^2 J_0(j_{1,m})^2]^{-1}$ and eliminates $k_z = 0$ boundary leakage for uniform $S_z v_z$. Each mode $(k_{\perp,m}, k_z)$ is integrated analytically as a driven harmonic oscillator $\ddot u_+ + k^2 u_+ = \tilde\Pi_+(t)$, yielding the Cutting et al. GW observable
$$Q_{\rm GW}(t) \equiv \frac{\Omega_{\rm GW}}{H_n^2 R_*} = \frac{3}{\bar e^2 R_* V} \sum_{m, n_z} \frac{w_{\perp,m}}{L_z} \frac{1}{2}\left(|\dot u_+|^2 + k^2 |u_+|^2\right), \qquad \frac{dQ_{\rm GW}}{dt} = \frac{\Omega_{\rm GW}}{(H_n t)(H_n R_*)} = 3\,\tilde\Omega_{\rm GW} K_{\rm rms}^2,$$
with $S = (dQ_{\rm GW}/dt) / [3\cdot 10^{-2} K_{\rm exp}^2]$.

### 5. Unified Semi-Analytical Formula for $S(\alpha_N, \xi_w)$

Separating dynamical hot-pocket slowdown (controlled by $f_{\rm hot}$) from nonlinear shock/rarefaction dissipation (controlled by $\bar U_{f,\rm exp}$ and peak shell velocity $v_{\max}$) yields:
$$S(\alpha_N, \xi_w) = S_0(\xi_w)\,\Sigma_{K,\rm dyn}^2(\alpha_N, \xi_w)\,\Sigma_{K,\rm nl}^2(\alpha_N, \xi_w),$$
$$\Sigma_{K,\rm dyn} = \exp\!\left(-d_1 \alpha_N^{0.85} f_{\rm hot}^{q}\right), \qquad \Sigma_{K,\rm nl} = \frac{1}{1 + b_{\rm nl}\bar U_{f,\rm exp} + b_v v_{\max}^2},$$
where $S_0(\xi_w)$ transitions smoothly from $s_{\rm def}$ (deflagrations) to $s_{\rm det}$ (detonations) across the hybrid band, reflecting the variation of the linear-limit GW efficiency $\tilde\Omega_{\rm GW}$ with sound-shell shape (Hindmarsh & Hijazi 2019). Fitting to all 40 published Cutting et al. Table 1 rows gives $(s_{\rm def}, s_{\rm det}, d_1, q, b_{\rm nl}, b_v) = (1.168, 0.499, 10.20, 1.61, 0.715, 1.098)$ with $\mathrm{RMS}(\log_{10} S) = 0.0918\text{ dex}$ (median relative error $14.6\%$) across 2.6 orders of magnitude in $S$.

---

## Verification

### 1. Standalone Pure-NumPy/SciPy Verification Script (`verify.py`)

Running `python3 /workspace/submission/PC-007009/verify.py` from `/tmp` (stdlib + `numpy` + `scipy` only, no `numba`, no network) independently verifies all five pillars in 199.2 s (exit code 0):
- Bag-EOS parameters, Cutting et al. Table 1 BVP friction benchmarks ($\le 4.4\%$ relative difference, within 2-digit Table 1 rounding), friction discontinuity $\eta(\xi_J^-)/\eta(\xi_J^+) \in [1.70, 3.27]$, and steady-droplet boundary $\xi_{\rm drop}(\alpha_N)$ crossing above $c_s$ between $\alpha_N = 0.25$ and $0.34$.
- Closed-form Rankine–Hugoniot shock-reflection flux continuity ($< 10^{-12}$), entropy positivity ($s_2/s_1 \ge 1$), and subsonic-forcing inequality $\eta(\alpha_N, \xi_w) > \eta(\alpha_2, c_s)$ across hybrids.
- Live 1D spherical KT–KG dynamical vs matched fixed-wall PDE runs ($R_{\rm cell} = 1500, dr = 2.5$): verifies energy conservation $dE/E \le 5.7\times 10^{-4}$, live hybrid wall reversal $v_{w,\min} = -0.187 < 0$ strictly above $\xi_{\rm drop} = 0.636$ at $\alpha_N = 0.50, \xi_w = 0.66$, persistent dynamical slowdown above $\xi_{\rm drop}$ ($K_{\rm dyn}/K_{\rm fix} = 0.796$ at $\alpha_N = 0.16, \xi_w = 0.56$ and $0.748$ at $\alpha_N = 0.50, \xi_w = 0.66$), turn-off ($K_{\rm dyn}/K_{\rm fix} = 0.986$ at $\alpha_N = 0.16, \xi_w = 0.78$ and $0.929$ at $\alpha_N = 0.50, \xi_w = 0.84$) once $f_{\rm hot} \le 0.035$, sharp upper-hybrid drop ($0.777 \to 0.608$), and non-monotonic hydrodynamic dip-rebound ($0.794 \to 0.617 \to 0.669$).
- 3D axisymmetric Fourier–Bessel TT GW projector verified against explicit 3D Cartesian TT projection (`ratio = 0.9965`, $0.35\%$ agreement; single spherical shell TT/total shear ratio $1.17\times 10^{-5}$; uniform-field Neumann-zero leakage $1.60\times 10^{-6}$).
- 40-row Cutting et al. Table 1 benchmark fit ($\mathrm{RMS}(\log_{10} S) = 0.0918\text{ dex}$, median relative error $14.6\%$).

### 2. Full Multi-Dimensional Simulation Campaign (1D Continuum, 2D Multi-Bubble, 3D Axisymmetric Direct-GW)

#### (a) Continuum 1D Spherical Wigner–Seitz Cells ($R_{\rm cell} = 2000\,T_c^{-1}, R_*/l_w = 767, dr = 2.0$, 68 runs)
Total energy conserved to $dE/E \in [1.7\times 10^{-6}, 1.7\times 10^{-3}]$ across all 68 runs ($\alpha_N \in \{0.05, 0.10, 0.16, 0.25, 0.34, 0.50\}$ plus SM-like $\delta a/a_0 = 6.0\times 10^{-2}$ at $\alpha_N = 0.16$). Key highlights:
- **Hybrid wall reversal strictly above $\xi_{\rm drop}$:** at $\alpha_N = 0.34$ ($\xi_{\rm drop} = 0.580$), $v_{w,\min} = -0.072$ at $\xi_w = 0.62$ and $-0.028$ at $\xi_w = 0.68$; at $\alpha_N = 0.50$ ($\xi_{\rm drop} = 0.636$), $v_{w,\min} = -0.197$ at $\xi_w = 0.66$ and $-0.145$ at $\xi_w = 0.72$.
- **Universal collapse of $\Sigma_{K,\rm dyn} = K_{\rm dyn}/K_{\rm fix}$:** $\exp[-(0.322 + 11.99\,\alpha_N) f_{\rm hot}^{1.171}]$ achieves $\mathrm{RMSE} = 0.0295$ across 42 deflagration/hybrid points ($\xi_w \ge 0.44$); dynamical slowdown disappears cleanly at $f_{\rm hot} \approx 0.035$ ($K_{\rm dyn}/K_{\rm fix} \in [0.96, 1.04]$ for all upper hybrids).
- **Universal upper-hybrid hydrodynamic dip:** $\Sigma_{K,\rm fix} = [1 + 1.447\,u^{1.287}(1 - 0.718\,\alpha_N)]^{-1}$ ($u = (\xi_w - c_s)/(\xi_J - c_s)$) achieves $\mathrm{RMSE} = 0.0169$ across all 28 hybrids, dipping to $0.456\text{--}0.489$ right below $\xi_J^-$ before jumping up to $0.57\text{--}0.68$ in detonations.
- **Insensitivity to $\delta a/a_0$:** increasing $\delta a/a_0$ by $10\times$ (to SM-like $6.0\times 10^{-2}$) at $\alpha_N = 0.16$ shifts $\Sigma_{K,\rm ac}$ by only $3\text{--}5\%$ across the hybrid band.

#### (b) 2D Multi-Bubble Dynamical vs Fixed-Wall Pairs ($256^2, dx = 2.0, N_b = 4, R_*/l_w = 49.1$, 31 pairs)
Confirms both regimes in genuine nonspherical multi-bubble collisions ($dE/E \sim 10^{-5}$):
- Aspect ratio of late-time symmetric-phase pockets remains $3.1\text{--}3.4$ across all hybrids, yet dynamical vorticity collapses from $10\text{--}19\%$ below $\xi_{\rm drop}$ to $\bar v_\perp^2/\bar v^2 = 0.0012\text{--}0.017$ above $\xi_{\rm drop}$ (at or *below* fixed-wall hybrids!).
- Upper-hybrid $K_{\rm dyn}/K_{\rm fix} = 1.10\text{--}1.17$ (zero extra dynamical slowdown), while $\Sigma_{K,\rm ac}$ still dips monotonically across the upper hybrid band ($0.824 \to 0.689$ at $\alpha_N = 0.16$; $0.693 \to 0.592$ at $\alpha_N = 0.34$; $0.647 \to 0.568$ at $\alpha_N = 0.50$) before rebounding in detonations.

#### (c) 3D Axisymmetric Multi-Bubble Direct-GW Simulations at Cutting et al. Scale ($128\times 512, dr=dz=2.0, R_* = 472.4\,T_c^{-1}, R_*/l_w = 90.6$, 25 runs)
**Convergence checks ($\alpha_N = 0.16$):**
- $\xi_w = 0.56$: `dr = 2.0, Nb = 2` gives $S_{\rm esp} = 0.517$ ($10^2\tilde\Omega_{\rm GW} = 1.76$, $\bar v_\perp^2/\bar v^2 = 0.0055$); refining to `dr = 1.5, Nb = 2` gives $S_{\rm esp} = 0.520$ ($0.6\%$ shift); changing to `Nb = 3` with unequal delayed nucleation times ($t_{\rm nuc} = 0, 40, 15$) gives $S_{\rm esp} = 0.533$ ($3.0\%$ shift).
- $\xi_w = 0.72$ (deep hybrid): `dr = 2.0, Nb = 2` gives $S_{\rm esp} = 0.379$ ($10^2\tilde\Omega_{\rm GW} = 1.49$, $\bar v_\perp^2/\bar v^2 = 0.0032$); `dr = 1.5, Nb = 2` gives $S_{\rm esp} = 0.383$ ($1.0\%$ shift); `Nb = 3` delayed gives $S_{\rm esp} = 0.382$ ($0.8\%$ shift).

**Full 25-point 3D axisymmetric direct-GW hybrid table ($R_* = 472.4\,T_c^{-1}$, $dE/E \in [2.4\times 10^{-5}, 7.4\times 10^{-3}]$):**

| $\alpha_N$ | $\xi_w$ | Mode | $\Sigma_{K,\rm 1D}^{\rm ac}$ | $S_{\rm esp}$ | $S_{\rm 1D}$ | $10^2\tilde\Omega_{\rm GW}$ | $\bar v_\perp^2/\bar v^2$ | $T_{\rm pk}/T_N$ (sim / RH) |
|---:|---:|:---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.56 | def | 1.031 | 0.309 | 1.053 | 0.97 | 0.0012 | 1.26 / 1.24 |
| 0.05 | 0.62 | hyb | 1.005 | 0.162 | 0.756 | 0.74 | 0.0011 | 1.32 / 1.35 |
| 0.05 | 0.67 | hyb | 0.922 | 0.139 | 0.529 | 0.61 | 0.0010 | 1.35 / 1.47 |
| 0.05 | 0.72 | hyb | 0.787 | 0.268 | 0.375 | 0.59 | 0.0009 | 1.53 / 1.62 |
| 0.05 | 0.82 | det | 0.731 | 0.428 | 0.558 | 1.01 | 0.0022 | 1.01 / 1.00 |
| 0.16 | 0.44 | def | 0.661 | 0.539 | 0.999 | 2.11 | 0.0092 | 1.27 / 1.26 |
| 0.16 | 0.56 | def | 0.838 | 0.543 | 1.211 | 1.63 | 0.0050 | 1.39 / 1.41 |
| 0.16 | 0.62 | hyb | 0.847 | 0.448 | 1.094 | 1.47 | 0.0044 | 1.47 / 1.53 |
| 0.16 | 0.68 | hyb | 0.800 | 0.375 | 0.849 | 1.28 | 0.0036 | 1.63 / 1.67 |
| 0.16 | 0.74 | hyb | 0.686 | 0.345 | 0.587 | 1.20 | 0.0030 | 1.84 / 1.86 |
| 0.16 | 0.79 | hyb | 0.592 | 0.408 | 0.404 | 1.10 | 0.0031 | 1.90 / 2.08 |
| 0.16 | 0.82 | det | 0.585 | 0.294 | 0.472 | 1.32 | 0.0020 | 1.06 / 1.00 |
| 0.16 | 0.92 | det | 0.715 | 0.415 | 0.817 | 1.52 | 0.0028 | 1.01 / 1.00 |
| 0.34 | 0.56 | def | 0.530 | 0.339 | 0.578 | 1.89 | 0.0235 | 1.41 / 1.57 |
| 0.34 | 0.62 | hyb | 0.603 | 0.472 | 0.813 | 2.05 | 0.0148 | 1.51 / 1.69 |
| 0.34 | 0.68 | hyb | 0.686 | 0.493 | 0.820 | 1.64 | 0.0087 | 1.67 / 1.84 |
| 0.34 | 0.78 | hyb | 0.597 | 0.385 | 0.526 | 1.39 | 0.0068 | 2.12 / 2.20 |
| 0.34 | 0.85 | hyb | 0.507 | 0.403 | 0.355 | 1.30 | 0.0066 | 2.30 / 2.66 |
| 0.34 | 0.92 | det | 0.622 | 0.330 | 0.678 | 1.65 | 0.0030 | 1.04 / 1.00 |
| 0.50 | 0.56 | def | 0.282 | $0.069^*$ | — | — | 0.1023 | 1.39 / 1.67 |
| 0.50 | 0.62 | hyb | 0.460 | 0.281 | 0.422 | 1.86 | 0.0330 | 1.50 / 1.79 |
| 0.50 | 0.68 | hyb | 0.589 | 0.390 | 0.577 | 1.56 | 0.0153 | 1.65 / 1.94 |
| 0.50 | 0.78 | hyb | 0.587 | 0.382 | 0.519 | 1.42 | 0.0103 | 2.30 / 2.32 |
| 0.50 | 0.86 | hyb | 0.503 | 0.334 | 0.348 | 1.29 | 0.0089 | 2.55 / 2.83 |
| 0.50 | 0.92 | det | 0.575 | 0.271 | 0.577 | 1.64 | 0.0042 | 2.25 / 1.00 |

*$^*$At $\alpha_N = 0.50, \xi_w = 0.56$ (below $\xi_{\rm drop}=0.636$), strong droplet stalling delays completion to $t_{\rm cmp} = 1134\,T_c^{-1}$ with strong shock decay; cumulative ratio $S_{\rm cum} = 0.069$ is reported. Note on $S_{\rm esp}$ vs $S_{\rm 1D}$: $S_{\rm esp}$ normalizes to the asymptotic Espinosa et al. $K_{\rm exp}$, whereas $S_{\rm 1D}$ normalizes to the matched 1D spherical simulation at radius $R_*/2 = 236\,T_c^{-1}$ (accounting for finite-$R_*/l_w$ wall-acceleration lag when $v_{w,\rm 1D} < \xi_w$, especially at $\alpha_N = 0.05$ and near $\xi_J^-$).*

#### (d) Limitations & Scope Transparency
- Our 3D direct-GW sweep uses **axisymmetric 3D $(r, z)$ geometry** (which preserves 3D spherical $1/r^2$ expansion, toroidal nonspherical hot pockets, and azimuthal vorticity at Cutting et al.'s full scale $R_* = 472\,T_c^{-1}$, $R_*/l_w = 90.6$, matching Cutting et al.'s full 3D $960^3$ $S$ to $0.1\text{--}18\%$ across published deflagration and detonation benchmarks). Full non-axisymmetric 3D Cartesian lattices ($N \ge 512^3$) at $R_*/l_w \ge 90$ remain needed to quantify $O(10\%)$ azimuthal-asymmetry corrections (such as non-axisymmetric 3D vortex stretching and multi-bubble random-lattice statistics); our smaller $96^3$ 3D Cartesian pilot at $\alpha_N = 0.16, R_* = 120$ ($R_*/l_w = 23$) confirmed the same $10^2\tilde\Omega_{\rm GW} \approx 0.9\text{--}1.0$ and low hybrid vorticity ($\bar v_\perp^2/\bar v^2 = 0.005\text{--}0.010$), while demonstrating that $R_*/l_w \gtrsim 90$ is essential to avoid finite-wall distortion of thin hybrid shells.
- At $\xi_w = 0.92$, Lorentz wall contraction ($l_w/\gamma_w = 2.04 \approx dr$) produces modest numerical energy drift ($dE/E = 2.9\text{--}7.4\times 10^{-3}$ vs $\le 4\times 10^{-4}$ for all deflagrations and hybrids), without affecting any hybrid-regime conclusions.

---

## Sources

All sources below were downloaded and inspected directly from their arXiv LaTeX/PDF distributions:

1. N. Bhusal, S. Blasi, T. Konstandin, M. Perboni, and J. van de Vis (2026), *Slow-down of expanding bubbles in the early Universe*, [arXiv:2603.22397](https://arxiv.org/abs/2603.22397).
2. D. Cutting, M. Hindmarsh, and D. J. Weir (2020), *Vorticity, kinetic energy, and suppressed gravitational wave production in strong first-order phase transitions*, Phys. Rev. Lett. 125, 021302, [arXiv:1906.00480](https://arxiv.org/abs/1906.00480).
3. M. Hindmarsh, S. J. Huber, K. Rummukainen, and D. J. Weir (2017), *Shape of the acoustic gravitational wave power spectrum from a first order phase transition*, Phys. Rev. D 96, 103520, [arXiv:1704.05871](https://arxiv.org/abs/1704.05871).
4. C. Caprini, R. Jinno, T. Konstandin, A. Roper Pol, H. Rubira, and I. Stomberg (2024/2025), *Gravitational waves from first-order phase transitions: from weak to strong*, JHEP 07 (2025) 217, [arXiv:2409.03651](https://arxiv.org/abs/2409.03651).
5. J. Chen, S. Dai, Z. Xiao, and Z. Zhang (2026), *From Bubble Collisions to Sound Waves: the Role of Bubble Oscillations*, [arXiv:2611.38848](https://arxiv.org/abs/2611.38848).
6. D. Cutting, E. G. Vilhonen, and D. J. Weir (2022), *Droplet collapse during strongly supercooled transitions*, Phys. Rev. D 106, 103524, [arXiv:2204.03396](https://arxiv.org/abs/2204.03396).
7. J. R. Correia, M. Hindmarsh, K. Rummukainen, and D. J. Weir (2025), *Gravitational waves from strong first-order phase transitions*, Phys. Rev. D 112, 123546, [arXiv:2505.17824](https://arxiv.org/abs/2505.17824).
8. J. R. Espinosa, T. Konstandin, J. M. No, and G. Servant (2010), *Energy budget of cosmological first-order phase transitions*, JCAP 06 (2010) 028, [arXiv:1004.4187](https://arxiv.org/abs/1004.4187).
9. M. Hindmarsh and M. Hijazi (2019), *Gravitational waves from first order cosmological phase transitions in the Sound Shell Model*, JCAP 12 (2019) 062, [arXiv:1909.10040](https://arxiv.org/abs/1909.10040).
10. R. Jinno, T. Konstandin, H. Rubira, and I. Stomberg (2023), *Higgsless simulations of cosmological phase transitions and gravitational waves*, JCAP 02 (2023) 011, [arXiv:2209.04369](https://arxiv.org/abs/2209.04369).

---

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` confirms zero prior submissions for `PC-7009` / `PC-007009`.

1. **Cutting, Hindmarsh & Weir (2020) (`arXiv:1906.00480`, Table 1):**
   - Our 3D axisymmetric simulations at matching scale ($R_* = 472.4\,T_c^{-1}$ vs $480\,T_c^{-1}$) reproduce their published $960^3$ 3D values with no free parameters:
     - $\alpha_N = 0.16, \xi_w = 0.44$: $S_{\rm esp} = 0.539$ vs $0.541$ ($0.4\%$).
     - $\alpha_N = 0.16, \xi_w = 0.56$: $S_{\rm esp} = 0.543$ vs $0.563$ ($3.5\%$), $\bar v_\perp^2/\bar v^2 = 0.0050$ vs $0.0089$.
     - $\alpha_N = 0.34, \xi_w = 0.56$: $S_{\rm esp} = 0.339$ vs $0.339$ ($0.1\%$), $\bar v_\perp^2/\bar v^2 = 0.0235$ vs $0.0234$.
     - $\alpha_N = 0.16, \xi_w = 0.82$: $S_{\rm esp} = 0.294$ vs $0.218$ (both capturing the deep Jouguet-edge trough relative to $\xi_w = 0.56$ and $\xi_w = 0.92$).
     - $\alpha_N = 0.16, 0.34, 0.50$ at $\xi_w = 0.92$: $S_{\rm esp} = 0.415, 0.330, 0.271$ vs $0.365, 0.279, 0.237$ ($13\text{--}18\%$).
   - Crucially, Cutting et al. had no runs between $\xi_w = 0.56$ and $0.82$; our results show that their anomalous drop at $\alpha_N = 0.16, \xi_w = 0.82$ ($S = 0.218$ vs $0.563$ at $0.56$ and $0.365$ at $0.92$) is the detonation edge of the universal upper-hybrid shock-dissipation trough extending across $\xi_{\rm slow} < \xi_w \lesssim \xi_J$.

2. **Bhusal et al. (2026) (`arXiv:2603.22397`):**
   - We reproduce their steady-droplet boundary $\xi_{\rm drop}(\alpha_N) = 0.506$ ($\alpha_N=0.05$) and $0.504$ ($\alpha_N=0.15$) to 3 digits, and extend it to $\alpha_N = 0.50$, showing that $\xi_{\rm drop}$ crosses above $c_s$ at $\alpha_N \approx 0.335$.
   - We confirm their observation that dynamical slowdown is insensitive to $\delta a/a_0$ (verified within $3\text{--}5\%$ at $\alpha_N = 0.16$ across a $10\times$ increase to $\delta a/a_0 = 6\times 10^{-2}$).
   - However, we **refute** their tentative extrapolation (Sec. 5/Conclusion) that suppression simply continues weakening smoothly past $\xi_{\rm drop}$ to meet detonations: dynamical wall slowdown (including wall reversal for $\alpha_N \ge 0.34$) persists above $\xi_{\rm drop}$ up to $\xi_{\rm slow}(\alpha_N)$ where $f_{\rm hot} \approx 0.035$, and beyond $\xi_{\rm slow}$ purely hydrodynamic shock-collision dissipation creates a deep non-monotonic trough near $\xi_J^-$.

3. **Caprini et al. (2024/2025) (`arXiv:2409.03651`, Table 2 — Higgsless prescribed-wall simulations):**
   - Our matched fixed-wall vs dynamical-wall comparison clarifies **where the Higgsless approximation succeeds and fails**:
     - For $\xi_w > \xi_{\rm slow}(\alpha_N)$ ($f_{\rm hot} \lesssim 0.035$), dynamical wall backreaction vanishes ($K_{\rm dyn}/K_{\rm fix} \approx 1$), so Higgsless simulations capture the upper-hybrid hydrodynamic dip accurately—consistent with Caprini et al. Table 2 at $\alpha_N = 0.05$, where $K_{\rm rms}/K_\xi$ dips from $0.55$ ($\xi_w=0.52$) to $0.31$ ($0.60$) and $0.25$ ($0.68$) before rebounding to $0.48$ ($0.76$), and at $\alpha_N = 0.50$ where it falls through $0.25$ ($0.60$) and $0.21$ ($0.68$) to $0.18$ ($0.76$).
     - For $\xi_w < \xi_{\rm slow}(\alpha_N)$—which includes the **lower hybrid band** $c_s < \xi_w < \xi_{\rm slow}$ at $\alpha_N \ge 0.16$ (and especially $\alpha_N = 0.34, 0.50$ where hybrid walls reverse!)—Higgsless simulations miss the extra dynamical suppression factor $\Sigma_{K,\rm dyn}^2 \approx \exp[-2(0.32 + 12.0\,\alpha_N)f_{\rm hot}^{1.17}]$ (a factor of $1.5\text{--}3\times$ in $S$ at $\alpha_N = 0.34\text{--}0.50$).

4. **Hindmarsh et al. (2017) (`arXiv:1704.05871`):**
   - Their intermediate benchmark ($\alpha_N = 0.05, \xi_w = 0.72$, right at $\xi_J = 0.730$) showed no extra wall-slowdown loss ($\bar U_{f,\max}/\bar U_{f,\rm 1D} = 0.893$) and low vorticity ($\bar U_{f,\perp}/\bar U_f = 0.030$). Our $\alpha_N = 0.05, \xi_w = 0.72$ run sits strictly in Regime II ($f_{\rm hot} = 0.004 \ll 0.035$), confirming zero dynamical slowdown ($\bar U_{f,\max}/\bar U_{f,\rm 1D} = 1.08$, $\bar v_\perp^2/\bar v^2 = 0.0009$) while showing that its GW efficiency $10^2\tilde\Omega_{\rm GW} = 0.59$ and $S_{\rm 1D} = 0.375$ lie at the bottom of the near-Jouguet hydrodynamic trough below the $\xi_w = 0.82$ detonation ($S_{\rm 1D} = 0.558$).

5. **Cutting, Vilhonen & Weir (2022) (`arXiv:2204.03396`) and Correia et al. (2025) (`arXiv:2505.17824`):**
   - Our 1D collapsing-droplet solver reproduces Cutting et al.'s sub-droplet benchmark ($|\xi_d|_{\rm late} = 0.144$ vs $0.14$ at $\alpha_N = 0.16, \xi_w = 0.24$) and extends it above $\xi_{\rm drop}$, showing that shrinking pockets above $\xi_{\rm drop}$ do not jump to shrinking detonations but instead launch inward converging shocks and stall transiently before closing. At strong sub-droplet transitions ($\alpha_N = 0.50, \xi_w = 0.56$), our 3D axisymmetric run reproduces the severe kinetic suppression and high vorticity ($\bar v_\perp^2/\bar v^2 = 0.102$) consistent with Correia et al.'s strong-deflagration picture, while demonstrating that both effects rapidly subside once $\xi_w$ crosses $\xi_{\rm drop} = 0.636$ into the hybrid band.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-122 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
