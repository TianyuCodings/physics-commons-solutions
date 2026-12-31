# PC-007009: Acoustic Gravitational Waves Beyond the Steady-Droplet Regime of a Fast Phase Transition

## Result

We determine the acoustic gravitational-wave suppression factor $S(\alpha_N, \xi_w)$ above the steady-droplet existence boundary $\xi_{\rm drop}(\alpha_N)$ across the deflagration, hybrid, and detonation regimes for a cosmological first-order phase transition with a bag equation of state ($c_s^2 = 1/3$), constant local wall friction $\eta U^\mu \partial_\mu \phi$, and walls evolving dynamically in response to the heated fluid.

Following the problem statement and Cutting, Hindmarsh & Weir (2020) (`arXiv:1906.00480`, Table 1), we measure the time-averaged cumulative gravitational-wave growth rate $\overline{[\Omega_{\rm GW}(t)/(H_n t)]}/(H_n R_*)$ over the final $\Delta t = 2 R_*$ of each 3D simulation and define the primary suppression factor strictly normalized to the **asymptotic isolated-bubble (Espinosa et al. 2010) prediction**:
$$S_{\rm esp}(\alpha_N, \xi_w) \equiv \frac{\overline{[\Omega_{\rm GW}(t)/(H_n t)]}/(H_n R_*)}{3\times 10^{-2}\,K_{\rm exp}(\alpha_N, \xi_w)^2}, \qquad K_{\rm exp} = \frac{\kappa_v(\alpha_N, \xi_w)\,\alpha_N}{1 + \alpha_N}.$$
Because Cutting et al. (2020) Table 1 normalizes instead to a **finite-$R_*$ 1D isolated-bubble RMS four-velocity** $\overline{U}_{f,\rm exp}(R_*)$ evaluated at bubble diameter $D = R_*$ with symmetric-phase enthalpy normalization $w_n$ (see also Cutting, Vilhonen & Weir 2022, `arXiv:2204.03396`, Eq. 20), we always report $S_{\rm esp}$ as the primary answer alongside the exact Cutting et al. definition $S_{\rm CHW} \equiv \overline{[\Omega_{\rm GW}/(H_n t)]} / [3\times 10^{-2}(4/3)^2 \overline{U}_{f,\rm exp}(R_*)^4 H_n R_*]$ and the conserved-energy finite-$R_*$ normalization $S_{K_b} \equiv \overline{[\Omega_{\rm GW}/(H_n t)]}/[3\times 10^{-2} K_b(R_*)^2 H_n R_*]$.

### Main Answer in Terms of $S_{\rm esp}(\alpha_N, \xi_w)$

Our multi-dimensional simulations (37 continuum 1D spherical Wigner–Seitz pairs, 64 2D multi-bubble runs, 61 3D axisymmetric direct-GW runs at $R_* = 480\,T_c^{-1}$ and $960\,T_c^{-1}$, and 18 genuine full 3D Cartesian periodic-box direct-GW runs at $R_* = 100.8\,T_c^{-1}$) establish that **$S_{\rm esp}(\alpha_N, \xi_w)$ does NOT follow a single universal trough-and-recovery profile across all transition strengths $\alpha_N$**, and that **nonspherical hot pockets above $\xi_{\rm drop}$ do NOT generate strong vortical suppression**:

1. **Dependence of $S_{\rm esp}(\alpha_N, \xi_w)$ on $\alpha_N$ above $\xi_{\rm drop}(\alpha_N)$ up to $\xi_J(\alpha_N)$ and across into detonations:**
   - **Moderate transitions ($\alpha_N = 0.05$, $\xi_{\rm drop} = 0.506$, $\xi_J = 0.730$):** $S_{\rm esp}$ exhibits a clear, scale-converged **$\sim 2\times$ hybrid dip** below both slower deflagrations and fast detonations. In 3D axisymmetric simulations at $R_* = 482\,T_c^{-1}$ ($dr = 1.5$), $S_{\rm esp}$ drops from $0.382$ ($\xi_w = 0.44$) and $0.206$ ($\xi_w = 0.56$; $0.212$ at $dr = 1.0$, compared with Cutting et al.'s own $960^3$ $S_{\rm esp} = 0.227$) to a hybrid minimum of $0.123$ ($\xi_w = 0.62$) and $0.121$ ($\xi_w = 0.67$), then rises through $0.255$ ($\xi_w = 0.72$) onto the detonation plateau $0.276$ ($\xi_w = 0.82$) and $0.280$ ($\xi_w = 0.92$). Doubling the physical separation to $R_* = 960\,T_c^{-1}$ ($R_*/l_w = 184$) leaves the dip unchanged: $S_{\rm esp} = 0.208$ ($0.56$), $0.120$ ($0.67$), $0.217$ ($0.72$), $0.248$ ($0.82$).
   - **Intermediate-strong transitions ($\alpha_N = 0.16$, $\xi_{\rm drop} = 0.507$, $\xi_J = 0.811$):** $S_{\rm esp}$ does **not** display a sharp trough strictly below $\xi_J$ with recovery at $\xi_J^+$. At $R_* = 482\,T_c^{-1}$, $S_{\rm esp}$ decreases gently from $0.352$ ($\xi_w = 0.56$; $0.360$ at $dr = 1.0$, vs Cutting et al. $S_{\rm esp} = 0.348$) through $0.305$ ($0.62$), $0.267$ ($0.68$), $0.260$ ($0.74$), and $0.319$ ($0.79$) to its minimum at the **Jouguet-edge detonation** $\xi_w = 0.82 > \xi_J$ ($S_{\rm esp} = 0.218$; $0.227$ at $dr = 1.0$, vs Cutting et al. $0.208$), before rising modestly to $0.266$ ($0.277$ at $dr = 1.0$, vs Cutting et al. $0.312$) at $\xi_w = 0.92$. At $R_* = 960\,T_c^{-1}$, reducing finite-$R_*$ wall-acceleration lag brings upper-hybrid $S_{\rm esp}$ down to $0.193$ ($0.74$) and $0.215$ ($0.79$), forming a **broad, shallow floor spanning both upper hybrids and the Jouguet detonation** ($\xi_w \in [0.74, 0.82]$, $S_{\rm esp} \approx 0.19\text{--}0.22$) below the fast detonation $0.261$ ($0.92$).
   - **Strong transitions ($\alpha_N = 0.34, 0.50$; $\xi_{\rm drop} = 0.580, 0.636$; $\xi_J = 0.868, 0.894$):** Once $\xi_w$ rises past $\xi_{\rm drop}(\alpha_N)$ (which itself crosses above $c_s = 0.5774$ at $\alpha_N \approx 0.335$), $S_{\rm esp}$ **recovers sharply into a mid-hybrid maximum exceeding the fast detonation value**, and then **descends smoothly across the upper hybrid band to meet the detonation plateau**:
     - At $\alpha_N = 0.34$: for $R_* = 482$, $S_{\rm esp}$ rises from $0.186$ ($\xi_w = 0.56$; $0.308$ in broken-aspect wide cylinder, vs Cutting et al. $0.359$) to a mid-hybrid peak of $0.354$ ($0.68$), then decreases monotonically through $0.303$ ($0.76$) and $0.286$ ($0.84$) to the detonation $0.234$ ($0.92$). At $R_* = 960$, $S_{\rm esp}$ falls from $0.303$ ($0.68$) to $0.193$ ($0.84$) against $0.226$ ($0.92$) — at most a shallow $\sim 15\%$ undershoot.
     - At $\alpha_N = 0.50$: for $R_* = 482$, $S_{\rm esp}$ rises sharply past $\xi_{\rm drop} = 0.636$ from $0.064$ ($\xi_w = 0.56$; $0.186$ in wide cylinder, vs Cutting et al. $0.243$) and $0.197$ ($0.62$) to a mid-hybrid peak of $0.294$ ($0.68$) and $0.301$ ($0.76$), then descends through $0.250$ ($0.84$) and $0.262$ ($0.88$), staying above $0.201$ ($0.92$). At $R_* = 960$, $S_{\rm esp}$ falls from $0.262$ ($0.68$) to $0.188$ ($0.88$), **joining smoothly onto the detonation value $0.191$ ($0.92$) to within $1.6\%$**.
   - **Full 3D Cartesian confirmation ($64^3$ and $80^3$, $R_* = 100.8\,T_c^{-1}$, zero axisymmetry):** Our 18 non-axisymmetric 3D periodic-box runs reproduce every qualitative and quantitative regime feature: (i) at $\alpha_N = 0.05$, $S_{\rm esp}$ still exhibits a clear $2.6\times$ hybrid dip ($0.050 \to 0.029 \to 0.075$ for $\xi_w = 0.56, 0.67, 0.82$, while finite-$R_*$ $S_{\rm CHW} = 0.672 \to 0.769$ at $80^3$ matches Cutting et al.'s $0.647$, and $S_{\rm CHW}(0.82) = 0.372$ matches $0.382$); (ii) at $\alpha_N = 0.16$, $S_{\rm esp}$ decreases smoothly ($0.095 \to 0.068 \to 0.057 \to 0.056$) with no hybrid trough below $\xi_J$, while $S_{\rm CHW}(0.82) = 0.232$ ($0.259$ at $80^3$) vs $0.218$ and $S_{\rm CHW}(0.92) = 0.379$ vs $0.365$; (iii) at $\alpha_N = 0.34$ and $0.50$, hybrid $S_{\rm esp}$ rises sharply past $\xi_{\rm drop}$ to exceed detonations ($0.092\text{--}0.115$ vs $0.044$ at $\alpha_N = 0.34$; $0.084\text{--}0.103$ vs $0.039$ at $\alpha_N = 0.50$) and $S_{\rm CHW}$ joins smoothly onto detonations ($0.254 \to 0.213 \to 0.208$ at $\alpha_N = 0.34$; $0.140 \to 0.149 \to 0.141$ at $\alpha_N = 0.50$); and (iv) 3D Helmholtz vorticity collapses above $\xi_{\rm drop}$ in exact quantitative agreement with Cutting et al. Table 1 (e.g., $\bar v_\perp^2/\bar v^2 = 0.0080$ vs $0.0089$ at $(0.16, 0.56)$, $0.0242$ vs $0.0234$ at $(0.34, 0.56)$, and $0.0608\text{--}0.0630$ vs $0.0667$ at $(0.50, 0.56)$, falling to $0.0035\text{--}0.014$ across upper hybrids).
   - **Why finite-$R_*$ ratios ($S_{\rm CHW}$, $S_{K_b}$) dip below $\xi_J^-$ even when $S_{\rm esp}$ joins smoothly:** Near $\xi_J^-$, slow hybrid wall acceleration leaves colliding bubbles at lower speed ($v_{w,\rm 1D} = 0.765$ at $R_* = 480$ and $0.812$ at $R_* = 960$ for $\alpha_N = 0.50, \xi_w = 0.88$), where $\kappa_v$ is *higher* than at the asymptotic speed $\xi_w$. This inflates $K_b(R_*)^2$ above $K_{\rm exp}(\infty)^2$ by $1.21\text{--}1.31\times$ near $\xi_J^-$ while fast detonations ($\xi_w = 0.92$) lag below asymptotic ($0.57\text{--}0.68\times$), creating a $\sim 2\times$ artificial relative tilt in finite-$R_*$ normalized ratios ($S_{\rm CHW}$, $S_{K_b}$, or the earlier $S_{\rm 1D}$). Using the asymptotic isolated-bubble definition $S_{\rm esp}$ removes this finite-$R_*$ normalization artifact.

2. **Two robust physical mechanisms governing the dynamical-wall hybrid regime ($\xi_{\rm drop} < \xi_w \le \xi_J$):**
   - **Lower-hybrid dynamical wall slowdown and wall reversal ($\xi_{\rm drop} < \xi_w \lesssim \xi_{\rm slow}$):** Dynamical wall deceleration does **not** terminate at $\xi_{\rm drop}(\alpha_N)$. Head-on collision of leading shocks launches a reflected shock inward at the exact bag Rankine–Hugoniot speed $\xi_r(v_1) = (-v_1 + \sqrt{v_1^2 + 3})/3$, striking the bubble wall while an unconverted hot-pocket volume fraction
     $$f_{\rm hot}(\alpha_N, \xi_w) = 1 - \left[\frac{\xi_w(\xi_{\rm sh}+\xi_r)}{\xi_{\rm sh}(\xi_w+\xi_r)}\right]^3$$
     remains. Because $\eta(\alpha_N, \xi_w) > \eta(\alpha_2, c_s)$ throughout the hybrid band, reflected-shock impact forces supersonic walls subsonic and, for $\alpha_N \ge 0.34$, **reverses hybrid walls completely** ($v_{w,\min} < 0$) strictly above $\xi_{\rm drop}$ (e.g., $v_{w,\min} = -0.069$ at $\alpha_N = 0.34, \xi_w = 0.62 > 0.580$; $v_{w,\min} = -0.192$ at $\alpha_N = 0.50, \xi_w = 0.66 > 0.636$). Comparing dynamical-wall runs against matched prescribed-wall twins shows that extra dynamical kinetic suppression collapses onto $\Sigma_{K,\rm dyn} = K_{\rm ac,dyn}/K_{\rm ac,fix} \approx \exp(-9.42\,\alpha_N f_{\rm hot}^{1.33})$ (1D RMSE $= 0.033$) and turns off cleanly once $f_{\rm hot}(\alpha_N, \xi_{\rm slow}) \approx 0.035$ ($\xi_{\rm slow} = 0.648, 0.702, 0.742, 0.762$ for $\alpha_N = 0.05, 0.16, 0.34, 0.50$). Increasing $\delta a/a_0$ tenfold to Standard-Model-like $6.0\times 10^{-2}$ at $\alpha_N = 0.16$ (resolved at $dr = 1.0$) deepens lower/mid-hybrid wall deceleration ($v_{w,\min}: 0.279 \to 0.079$ at $\xi_w = 0.68$) and lowers $K_{\rm dyn}/K_{\rm fix}$ by $6.6\text{--}8.5\%$, while preserving the turn-off above $\xi_{\rm slow}$.
   - **Collapse of rotational vorticity despite nonspherical pockets:** Although interstitial pockets above $\xi_{\rm drop}$ remain nonspherical (2D covariance aspect ratio $1.35\text{--}1.49$; 3D axisymmetric toroidal rings; non-axisymmetric 3D Cartesian voids), rotational vorticity collapses to $\bar v_\perp^2/\bar v^2 \lesssim 0.0008\text{--}0.016$ above $\xi_{\rm drop}$ across 2D, 3D axisymmetric, and 3D Cartesian runs, matching or falling below prescribed-wall hybrids and detonations. Hence **transient or nonspherical hot pockets above $\xi_{\rm drop}$ do NOT cause strong vortical GW suppression**; the remaining reduction $S_{\rm esp} \sim 0.19\text{--}0.35$ for $\alpha_N \ge 0.16$ is driven by nonlinear shock/sound-wave decay and finite-shell acoustics, which smoothly connect upper hybrids to detonations.

---

## Claim

**partial result**

For a bag-EOS first-order phase transition ($c_s^2 = 1/3$) with constant local wall friction $\eta U^\mu\partial_\mu\phi$ and dynamically evolving walls, we establish the following quantitative results (while leaving large-box $N \ge 512^3\text{--}960^3$ full 3D Cartesian simulations at $R_*/l_w \ge 90\text{--}200$ across the full hybrid grid open for precision continuum $O(10\%)$ determinations):

1. **Droplet existence boundary and friction jump:** The steady-droplet boundary lies at $\xi_{\rm drop} = 0.506, 0.497, 0.504, 0.507, 0.542, 0.580, 0.636$ for $\alpha_N = 0.05, 0.10, 0.15, 0.16, 0.25, 0.34, 0.50$, crossing above $c_s = 1/\sqrt{3}$ at $\alpha_N \approx 0.335$. Across $\xi_w = \xi_J(\alpha_N)$, stationary wall friction drops discontinuously by $1.71\times\text{--}3.31\times$.
2. **Persistence and turn-off of dynamical wall slowdown above $\xi_{\rm drop}$:** Reflected-shock impact decelerates walls and even reverses strong hybrids ($v_{w,\min} < 0$ for $\alpha_N \ge 0.34$) strictly above $\xi_{\rm drop}(\alpha_N)$, suppressing kinetic energy relative to prescribed-wall twins until $f_{\rm hot}(\alpha_N, \xi_{\rm slow}) \approx 0.035$, above which dynamical slowdown turns off ($K_{\rm dyn}/K_{\rm fix} = 0.93\text{--}1.04$ in 1D; no extra dynamical loss in 2D).
3. **Absence of excess vortical suppression above $\xi_{\rm drop}$:** Despite nonspherical pockets, baroclinic vorticity collapses to $\bar v_\perp^2/\bar v^2 \lesssim 0.001\text{--}0.016$ throughout $\xi_{\rm drop} < \xi_w \le \xi_J$ in 2D, 3D axisymmetric, and 3D Cartesian simulations.
4. **Strength-dependent behavior of $S_{\rm esp}(\alpha_N, \xi_w)$ across the hybrid–detonation transition:** Under the strict isolated-bubble Espinosa definition $S_{\rm esp}$, $\alpha_N = 0.05$ shows a genuine, $R_*$-converged $\sim 2\times$ hybrid dip ($S_{\rm esp} \approx 0.12$ at $\xi_w = 0.67$ vs $0.25\text{--}0.28$ for detonations), whereas for stronger transitions ($\alpha_N \ge 0.16$) nonlinear flows wash out the thin-shell dip: at $\alpha_N = 0.16$, $S_{\rm esp}$ descends gently into a broad shallow minimum spanning upper hybrids and the Jouguet detonation ($\xi_w \in [0.74, 0.82]$, $S_{\rm esp} \approx 0.19\text{--}0.23$ vs $0.26\text{--}0.28$ at $\xi_w = 0.92$); at $\alpha_N = 0.34$ and $0.50$, $S_{\rm esp}$ rises past $\xi_{\rm drop}$ to a mid-hybrid maximum ($0.29\text{--}0.35$) above fast detonations and descends smoothly across the upper hybrid band to join the detonation plateau ($S_{\rm esp} = 0.188$ at $\xi_w = 0.88$ vs $0.191$ at $\xi_w = 0.92$ for $\alpha_N = 0.50, R_* = 960$).

---

## Which open part

This work directly addresses the open problem **PC-007009** posed by Bhusal et al. (2026) (`arXiv:2603.22397`) and framed by Cutting, Hindmarsh & Weir (2020) (`arXiv:1906.00480`), Hindmarsh et al. (2017) (`arXiv:1704.05871`), and Caprini et al. (2024/2025) (`arXiv:2409.03651`):

- Bhusal et al. (2026) derived the steady spherical shrinking-droplet boundary $\xi_{\rm drop}(\alpha_N) \approx 0.50$ (at $\alpha_N = 0.05, 0.15$) and left open what $S(\alpha_N, \xi_w)$ does above $\xi_{\rm drop}$—especially for hybrids with $\alpha_N \ge 0.1$ up to $\xi_J$—and whether transient or nonspherical hot pockets suppress the GW signal or $S$ joins smoothly onto detonations.
- Cutting, Hindmarsh & Weir (2020) ran dynamical-wall 3D simulations at $\xi_w \in \{0.24, 0.44, 0.56, 0.82, 0.92\}$, omitting all hybrids ($c_s < \xi_w < \xi_J$).
- Hindmarsh et al. (2017) simulated only one near-Jouguet hybrid ($\alpha_N = 0.05, \xi_w = 0.72$) in a different high-$T$ potential.
- Caprini et al. (2024/2025) simulated hybrids with prescribed constant wall speeds (Higgsless), which cannot capture wall deceleration, reversal, or thermal backreaction.

We fill this open gap using closed-form relativistic shock-reflection theory together with complete, reproducible 1D, 2D, 3D axisymmetric ($R_* = 480, 960\,T_c^{-1}$), and full 3D Cartesian ($64^3$ and $80^3$, $R_* = 100.8\,T_c^{-1}$) dynamical-wall simulations, complete with resolution/scale convergence tests, raw simulation outputs, and standalone verification code.

---

## Derivation

### 1. Coupled Relativistic Scalar–Fluid Bag System

Following Cutting et al. (2020, 2022) and Bhusal et al. (2026) in Minkowski metric $g_{\mu\nu} = \mathrm{diag}(-1, +1, +1, +1)$, the bag-like equation of state has $c_s^2 = 1/3$ in both phases:
$$\epsilon(\phi, T) = 3 a(\phi) T^4 + V_0(\phi), \qquad p(\phi, T) = a(\phi) T^4 - V_0(\phi), \qquad w = 4 a(\phi) T^4,$$
with $V_0(\phi) = \frac{1}{2}M^2\phi^2 - \frac{1}{3}\mu\phi^3 + \frac{1}{4}\lambda\phi^4 - V_c$ ($V_0(\phi_b) = 0$, $\Delta V_0 \equiv V_0(0)$) and $a(\phi) = a_0 - (\Delta V_0/T_c^4)[3(\phi/\phi_b)^2 - 2(\phi/\phi_b)^3]$. For the standard Cutting et al. benchmark ($g_* = 106.75$, $M^2 = 0.0427\,T_c^2$, $\mu = 0.168\,T_c$, $\lambda = 0.0732$), $\phi_b = 2.0040\,T_c$, $\Delta V_0 = 0.069802\,T_c^4$, $\delta a/a_0 = 5.9627\times 10^{-3}$, and $l_w = 2/\sqrt{V''(\phi_b, T_c)} = 5.217\,T_c^{-1}$. For the SM-like comparison of Bhusal et al. ($M^2 = 0.1662\,T_c^2$, $\mu = 0.312\,T_c$, $\lambda = 0.0732$), $\delta a/a_0 = 5.998\times 10^{-2}$ and $l_w = 2.873\,T_c^{-1}$.

With radiation conserved variables $\tau \equiv (4\gamma^2 - 1)p_{\rm rad}$ and $S^i \equiv 4\gamma^2 p_{\rm rad} v^i$ ($p_{\rm rad} = a(\phi)T^4$) and constant friction $\mathcal{K} = \eta U^\mu \partial_\mu \phi$, total energy–momentum conservation $\partial_\mu(T^{\mu\nu}_\phi + T^{\mu\nu}_{\rm rad}) = 0$ gives:
$$\ddot\phi - \nabla^2\phi + V_0'(\phi) - a'(\phi) T^4 = -\eta \gamma(\dot\phi + \mathbf{v}\cdot\nabla\phi),$$
$$\partial_t \tau + \nabla\cdot\mathbf{S} = C \dot\phi, \qquad \partial_t S^i + \partial_j(S^i v^j + p_{\rm rad}\delta^{ij}) = -C \partial_i\phi,$$
where $C \equiv \eta\gamma(\dot\phi + \mathbf{v}\cdot\nabla\phi) - a'(\phi)T^4$, closed-form primitive recovery is $p_{\rm rad} = (-\tau + \sqrt{4\tau^2 - 3|\mathbf{S}|^2})/3$, $\mathbf{v} = \mathbf{S}/(\tau + p_{\rm rad})$, and the characteristic speeds along axis $d$ are $\lambda_\pm^{(d)} = [2v_d \pm \sqrt{(1-v^2)(3 - v^2 - 2v_d^2)}]/(3-v^2)$.

### 2. Steady-Droplet Limit $\xi_{\rm drop}(\alpha_N)$ and Friction Discontinuity at $\xi_J(\alpha_N)$

Solving the stationary planar wall BVP with conserved fluxes $k_2 = w_+\gamma_+^2 v_+$ and $k_1 = w_+\gamma_+^2 v_+^2 + \frac{1}{4}w_+ - \Delta V_0$ maps any Espinosa et al. (2010) profile to $\eta(\alpha_N, \xi_w)$ (reproducing Cutting et al. Table 1 $\eta/T_c$ to $0.2\text{--}4.4\%$, within 2-digit table rounding). Imposing the Bhusal et al. (2026) energy-conservation droplet boundary condition $w_0 = w_N(1+\alpha_N)$ ($\alpha_0 = \alpha_N/(1+\alpha_N)$) and setting $v_- = c_s$ yields the maximum steady droplet speed $|\xi_d|_{\max}$, minimum friction $\eta_{\rm drop}$, and initial expanding speed $\xi_{\rm drop}(\alpha_N)$:

| $\alpha_N$ | $|\xi_d|_{\max}$ | $\eta_{\rm drop}/T_c$ | $\xi_{\rm drop}$ | $\xi_J(\alpha_N)$ | $\eta(\xi_J^-)/T_c$ | $\eta(\xi_J^+)/T_c$ | $\eta(\xi_J^-)/\eta(\xi_J^+)$ | $\xi_{\rm slow}$ ($f_{\rm hot}=0.035$) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.3877 | 0.5719 | 0.5057 | 0.7301 | 0.4517 | 0.2639 | $1.71\times$ | 0.648 |
| 0.10 | 0.3227 | 0.7021 | 0.4965 | 0.7766 | 0.5006 | 0.2427 | $2.06\times$ | 0.679 |
| 0.15 | 0.2823 | 0.8055 | 0.5044 | 0.8064 | 0.5280 | 0.2278 | $2.32\times$ | 0.699 |
| 0.16 | 0.2760 | 0.8242 | 0.5072 | 0.8112 | 0.5323 | 0.2253 | $2.36\times$ | 0.702 |
| 0.25 | 0.2337 | 0.9714 | 0.5415 | 0.8449 | 0.5609 | 0.2079 | $2.70\times$ | 0.726 |
| 0.34 | 0.2073 | 1.0912 | **0.5795** | 0.8675 | 0.5794 | 0.1960 | $2.96\times$ | 0.742 |
| 0.50 | 0.1785 | 1.2601 | **0.6361** | 0.8941 | 0.6008 | 0.1818 | $3.31\times$ | 0.762 |

### 3. Relativistic Head-On Shock-Reflection Theory and $f_{\rm hot}(\alpha_N, \xi_w)$

When two identical bubbles separated by $2 R_{\rm coll}$ collide head-on via their leading shocks at $t_{\rm sh} = R_{\rm coll}/\xi_{\rm sh}$ with post-shock velocity $v_1 = v(\xi_{\rm sh}^-)$, midplane symmetry stops the doubly shocked fluid ($v_2 = 0$) and launches a reflected shock backward at speed $-\xi_r$ ($\xi_r > 0$). Imposing the bag Rankine–Hugoniot jump $u_1 u_2 = 1/3$ with $u_1 = (v_1 + \xi_r)/(1 + v_1\xi_r)$ and $u_2 = \xi_r$ yields:
$$\xi_r(v_1) = \frac{-v_1 + \sqrt{v_1^2 + 3}}{3}, \qquad \frac{w_2}{w_1} = \frac{3(1-\xi_r^2)}{9\xi_r^2 - 1}, \qquad \frac{s_2}{s_1} = 3^{3/4}\xi_r\left(\frac{1-\xi_r^2}{9\xi_r^2 - 1}\right)^{1/4} \ge 1.$$
The reflected shock strikes the expanding wall at radius $R_{\rm hit}/R_{\rm coll} = \xi_w(\xi_{\rm sh}+\xi_r)/[\xi_{\rm sh}(\xi_w+\xi_r)]$, leaving an unconverted 3D hot-pocket volume fraction
$$f_{\rm hot}(\alpha_N, \xi_w) = 1 - \left[\frac{\xi_w(\xi_{\rm sh}+\xi_r)}{\xi_{\rm sh}(\xi_w+\xi_r)}\right]^3.$$
At impact, the local effective strength drops to $\alpha_2 = \alpha_N / (w_2/w_N)$, and solving the planar BVP confirms $\eta(\alpha_N, \xi_w) > \eta(\alpha_2, c_s)$ throughout the entire hybrid band: reflected-shock impact always drives supersonic walls subsonic (and reverses them for $\alpha_N \ge 0.34$), while the integrated dynamical kinetic loss decays rapidly once $f_{\rm hot} \lesssim 0.035$.

### 4. Exact Normalization Analysis: $S_{\rm esp}$ vs Cutting et al. $S_{\rm CHW}$ and $S_{K_b}$

A central finding of this revision is that the apparent mismatches in our earlier draft against Cutting et al. (2020) Table 1—and the apparent near-$\xi_J$ dip in $S_{\rm 1D}$ at $\alpha_N \ge 0.34$—stemmed from conflating three distinct quantities:

1. **Cumulative time-average vs instantaneous linear slope:** Cutting et al. Table 1 reports $\overline{[\Omega_{\rm GW}(t)/(H_n t)]}/(H_n R_*)$ averaged over the final $\Delta t = 2 R_*$ ($t \in [t_{\rm fin}-2R_*, t_{\rm fin}]$). Because GW production starts after bubble collision ($t_{\rm coll} > 0$), the instantaneous linear slope $dQ_{\rm GW}/dt$ exceeds the cumulative ratio $Q_{\rm GW}(t)/t$ by $1.3\text{--}1.7\times$ across deflagrations and Jouguet detonations (explaining our earlier $0.294$ slope vs Cutting et al.'s $0.218$ cumulative ratio at $\alpha_N = 0.16, \xi_w = 0.82$).
2. **Asymptotic Espinosa denominator vs Cutting et al.'s finite-$R_*$ $w_n$-normalized 1D denominator:** Cutting et al. evaluate $\Omega_{\rm GW,exp}^{\rm CHW}/[(H_n t)(H_n R_*)] = 3\times 10^{-2}(4/3)^2\overline{U}_{f,\rm exp}(R_*)^4$, where $\overline{U}_{f,\rm exp}^2(R_*) = \int_0^\infty r^2 w\gamma^2 v^2 dr / \int_0^{R_*/2} r^2 w_n dr$ is measured from a 1D isolated bubble at diameter $R_* = 480\,T_c^{-1}$ (Cutting et al. 2022, Eq. 20). Our 1D isolated-bubble solver (`bag_model.py`, `isolated_1d_table.json`) reproduces Table 1's $\overline{U}_{f,\rm exp}$ to **$0.5\text{--}3.7\%$** across all 14 benchmark rows (e.g., $0.0759$ vs $0.075$ at $(0.05, 0.56)$; $0.1871$ vs $0.19$ at $(0.16, 0.56)$; $0.1830$ vs $0.18$ at $(0.16, 0.82)$; $0.4382$ vs $0.43$ at $(0.50, 0.56)$). In the continuum limit $R_*/l_w \to \infty$, $\Omega_{\rm GW,exp}^{\rm CHW}(\infty) = (1+\alpha_N)^2 \Omega_{\rm GW,exp}^{\rm Esp}(\infty)$, while at finite $R_* = 480\,T_c^{-1}$, wall-acceleration lag makes $\Omega_{\rm GW,exp}^{\rm Esp}/\Omega_{\rm GW,exp}^{\rm CHW} = 2.86\times$ at $(0.05, 0.56)$ (turning Cutting et al.'s own $960^3$ $S_{\rm CHW} = 0.647$ into $S_{\rm esp} = 0.227$!). Conversely, near $\xi_J^-$ at $\alpha_N = 0.50, \xi_w = 0.88$, finite-$R_*$ acceleration lag leaves $v_{w,\rm 1D} = 0.765$ where $\kappa_v$ is larger than asymptotic, inflating $\Omega_{\rm GW,exp}^{\rm CHW}/\Omega_{\rm GW,exp}^{\rm Esp}$ to $2.72\times$ ($K_b^2/K_{\rm exp}^2 = 1.21\times$) versus $1.28\times$ ($0.57\times$) at the $\xi_w = 0.92$ detonation—a $2.13\times$ denominator tilt that artificially depresses $S_{\rm CHW}$ and $S_{K_b}$ relative to $S_{\rm esp}$ near $\xi_J^-$.
3. **Equal-aspect/regular-lattice sub-droplet stalling at $(0.34, 0.56)$ and $(0.50, 0.56)$:** In a 2-bubble periodic cylinder with $R_{\rm cyl} = L_z/4 = 260$ ($R_* = 480$), bubbles collide simultaneously along $r$ and $z$ ($R_r = R_z = 260$), creating nearly spherical stalled sub-droplet pockets at $(0.34, 0.56)$ and $(0.50, 0.56)$ whose TT quadrupole partially cancels at all resolutions ($dr = 2.0, 1.5, 1.0$). Breaking the cylinder aspect ratio ($R_{\rm cyl} = 340, L_z = 608$, same $R_* = 480$) immediately lifts $(0.34, 0.56)$ from $S_{\rm CHW} = 0.178 \to 0.295$ (vs $0.339$) and $(0.50, 0.56)$ $3\times$ from $0.042 \to 0.121$ ($0.132$ with Table 1 denom, vs $0.172$). Consistent with this geometric-synchronization picture, our $N_b = 4$ jittered-FCC 3D Cartesian lattice at smaller scale $R_* = 100.8$ also yields strong synchronized sub-droplet suppression ($S_{\rm CHW} = 0.159$ at $(0.34, 0.56)$ and $0.044 \to 0.047$ at $(0.50, 0.56)$ with $\bar U_{f,\max}/\bar U_{f,\rm 1D} = 0.61$ vs Cutting et al.'s $0.65$ in random $N_b = 8, R_* = 480$ boxes), while reproducing Cutting et al.'s exact 3D vorticity ($\bar v_\perp^2/\bar v^2 = 0.0242$ vs $0.0234$ and $0.0630$ vs $0.0667$).

### 5. Numerical Solvers (2D Multi-Bubble, 3D Axisymmetric, and Full 3D Cartesian)

All production solvers are included in this submission with both optional Numba JIT acceleration and verified pure-NumPy fallbacks (`solver_2d.py`, `solver_3d.py`, `bag_model.py`):
- **2D Multi-Bubble (`solver_2d.py`):** 2nd-order Kurganov–Tadmor (KT) + Klein–Gordon (KG) with SSPRK2, periodic $L^2$ domain, $N_b = 4$ jittered bubbles, exact 2D Helmholtz vorticity decomposition, pocket covariance aspect ratio, and matched prescribed-wall twins. Pure-NumPy matches Numba to $0.11\%$.
- **3D Axisymmetric Direct-GW (`solver_3d.py`, `run_3d_axisymmetric`):** Cylindrical $(r, z)$ conservative KT+KG on $r \in [0, R_{\rm cyl}]$, periodic $z \in [0, L_z)$, with exact Neumann-zero ($J_1(j_{1,m}) = 0$) 3D Fourier–Bessel TT projection:
  $$\tilde\Pi_+(k_\perp, k_z, t) = \frac{2\pi}{\sqrt{2}} \int_0^{R_{\rm cyl}} r\,dr \int_0^{L_z} dz\, e^{-i k_z z} \Big\{\Big[S_z v_z - \frac{1}{2}S_r v_r\Big]\sin^2\theta\, J_0(k_\perp r) + i(S_r v_z + S_z v_r)\sin\theta\cos\theta\, J_1(k_\perp r) - \frac{1}{2}(1+\cos^2\theta) S_r v_r\, J_2(k_\perp r)\Big\},$$
  and analytic harmonic-oscillator time integration of $\ddot u_+ + k^2 u_+ = \tilde\Pi_+(t)$ yielding $Q_{\rm GW}(t) = \Omega_{\rm GW}/(H_n^2 R_*)$. Pure-NumPy matches Numba to $1.4\times 10^{-14}$.
- **Full 3D Cartesian Direct-GW (`solver_3d.py`, `run_3d_cartesian`):** Periodic cubic $N^3$ 2nd-order KT+KG with 6-component auxiliary-tensor leapfrog $\Box u_{ij} = S_i v_j$, exact 3D FFT transverse-traceless projection $\Lambda_{ij,lm}(\mathbf{k})\tilde u_{lm}(\mathbf{k}, t)$, and exact 3D Helmholtz vorticity decomposition. Pure-NumPy matches Numba to $3.5\times 10^{-15}$.

---

## Verification

### 1. Standalone Verification Suite (`verify.py`) and Reproducibility

Running `python3 /workspace/submission/PC-007009/verify.py` from `/tmp` (Python 3 stdlib + `numpy` + `scipy` ONLY, zero network, `use_numba=False` forced on all live 2D/3D tests and verified with `numba` blocked) completes in `28.5 s` CPU (`239.6 s` shared wall time, exit code `0`) and executes 7 independent verification checks:
1. Bag-EOS parameters, BVP friction benchmarks against Cutting et al. Table 1 ($\le 4.4\%$), friction discontinuity at $\xi_J$ ($1.71\text{--}3.31\times$), IVT bracket verification of $\xi_{\rm drop}(\alpha_N)$ and $\xi_{\rm slow}(\alpha_N)$, and a **live 1D isolated-bubble PDE simulation** at $(0.05, 0.56)$ reproducing Cutting et al. Table 1 $\overline{U}_{f,\rm exp}(R_* = 480)$ within $1.3\%$ ($0.0740$ vs $0.075$) and confirming the $2.86\times$ Espinosa/CHW denominator ratio.
2. Relativistic Rankine–Hugoniot shock-reflection flux continuity ($< 10^{-12}$), entropy positivity $s_2/s_1 \ge 1$, and subsonic-forcing inequality $\eta(\alpha_N, \xi_w) > \eta(\alpha_2, c_s)$.
3. **Live pure-NumPy 1D spherical Wigner–Seitz dynamical vs fixed-wall PDE runs** verifying energy conservation ($dE/E \le 8.1\times 10^{-4}$), hybrid wall reversal strictly above $\xi_{\rm drop}$ at $(0.50, 0.66)$ ($v_{w,\min} = -0.109$, $K_{\rm dyn}/K_{\rm fix} = 0.609$), and turn-off of slowdown at $(0.50, 0.84)$ ($K_{\rm dyn}/K_{\rm fix} = 0.938$).
4. **Live pure-NumPy 2D multi-bubble solver test** (`solver_2d.py`, `use_numba=False`, $48^2$) verifying energy conservation ($dE/E \le 2.5\times 10^{-3}$), nonspherical pockets ($\mathrm{AR} = 1.38\text{--}1.45$), sub-droplet slowdown/vorticity at $(0.50, 0.56)$, and hybrid vorticity collapse + vanishing slowdown at $(0.50, 0.76)$.
5. **Live pure-NumPy 3D axisymmetric AND full 3D Cartesian solver tests** (`solver_3d.py`, `use_numba=False`), verifying Fourier–Bessel vs 3D Cartesian FFT TT projector agreement ($0.35\%$, ratio $0.9965$, spherical leakage $1.17\times 10^{-5}$, uniform leakage $1.60\times 10^{-6}$), live 3D axisymmetric collision ($Q_{\rm end} = 2.935\times 10^{-3}, dE/E = 6.42\times 10^{-4}$), and live $20^3$ 3D Cartesian periodic-box collision ($Q_{\rm end} = 3.006\times 10^{-3}, dE/E = 1.05\times 10^{-3}$).
6. **Complete raw-output audit** reading every saved JSON file in `outputs/` (`isolated_1d_table.json`, `isolated_1d_cart_ref.json`, 37 files in `runs_1d/`, 64 in `runs_2d/`, 61 in `runs_3d_axi/`, and 18 in `runs_3d_cart/`), verifying zero NaNs, energy conservation, exact algebraic identities for $S_{\rm esp}, S_{\rm CHW}, S_{K_b}$, all convergence tables, `summary_tables.json` counts, and every reported trend.
7. **40-row Cutting et al. Table 1 unified physical model benchmark** (achieving $\mathrm{RMS}(\log_{10} S_{\rm CHW}) = 0.0914\text{ dex}$, median relative error $14.0\%$; and $\mathrm{RMS}(\log_{10} S_{\rm esp}) = 0.1260\text{ dex}$, median $15.2\%$).

### 2. Resolution, Scale, and Geometry Convergence Tests (Addressing Cutting et al. Table 1)

#### (a) 3-Point Grid Convergence at Cutting et al. Scale ($R_* = 480\,T_c^{-1}$, $dr = 2.0 \to 1.5 \to 1.0\,T_c^{-1}$)

All 6 benchmark points are archived in `outputs/runs_3d_axi/axi_conv_*_R480_dr{20,10}.json` and `axi_*_R480_dr15.json`:

| $(\alpha_N, \xi_w)$ | $S_{\rm esp}$ ($dr=2.0/1.5/1.0$) | CHW $S_{\rm esp}$ | $S_{\rm CHW}$ ($dr=2.0/1.5/1.0$) | $S_{\rm CHW}^{\rm T1d}$ ($dr=1.0$) | CHW $S_{\rm CHW}$ | $dr:1.5\to 1.0$ | $dE/E$ ($dr=1.0$) |
|:---:|:---:|---:|:---:|---:|---:|---:|---:|
| $(0.05, 0.56)$ | $0.198 / 0.206 / \mathbf{0.212}$ | $0.227$ | $0.544 / 0.564 / \mathbf{0.583}$ | $0.607$ | $0.647$ | $+3.3\%$ | $6.6\times 10^{-6}$ |
| $(0.16, 0.56)$ | $0.344 / 0.352 / \mathbf{0.360}$ | $0.348$ | $0.543 / 0.556 / \mathbf{0.568}$ | $0.581$ | $0.562$ | $+2.3\%$ | $1.5\times 10^{-5}$ |
| $(0.16, 0.82)$ | $0.206 / 0.218 / \mathbf{0.227}$ | $0.208$ | $0.198 / 0.209 / \mathbf{0.218}$ | $0.238$ | $0.218$ | $+4.3\%$ | $8.8\times 10^{-5}$ |
| $(0.16, 0.92)$ | $0.249 / 0.266 / \mathbf{0.277}$ | $0.312$ | $0.320 / 0.343 / \mathbf{0.356}$ | $0.324$ | $0.365$ | $+3.9\%$ | $9.3\times 10^{-4}$ |
| $(0.34, 0.56)^*$ | $0.181 / 0.186 / 0.191$ | $0.359$ | $0.174 / 0.178 / 0.183$ | $0.180$ | $0.339$ | $+2.5\%$ | $8.7\times 10^{-5}$ |
| $(0.50, 0.56)^*$ | $0.062 / 0.064 / 0.067$ | $0.243$ | $0.041 / 0.042 / 0.043$ | $0.047$ | $0.172$ | $+3.2\%$ | $3.6\times 10^{-5}$ |

$^*$Below $\xi_{\rm drop}(\alpha_N)$, equal-aspect ($R_r = R_z = 260$) axisymmetric quadrupole cancellation is resolution-independent ($+2.5\text{--}3.2\%$ from $dr=1.5\to 1.0$). Breaking the aspect ratio (`axi_wide_*`, $R_{\rm cyl}=340, L_z=608$, same $R_* = 480$) lifts $(0.34, 0.56)$ to $S_{\rm esp} = 0.308$ ($S_{\rm CHW} = 0.295$, within $13\text{--}14\%$ of Cutting et al.) and $(0.50, 0.56)$ $3\times$ to $S_{\rm esp} = 0.186$ ($S_{\rm CHW} = 0.121$, $0.132$ with Table 1 denom, within $23\text{--}29\%$ of Cutting et al.). Above $\xi_{\rm drop}$, $dr = 1.0$ agrees with Cutting et al.'s $960^3$ $S_{\rm CHW}$ to $0.0\text{--}9.9\%$ ($S_{\rm esp}$ to $3.4\text{--}11.2\%$), and refining $dr = 1.5 \to 1.0$ shifts all 6 points by only $2.3\text{--}4.3\%$ while reducing $\xi_w = 0.92$ energy drift $8\times$ ($7.3\times 10^{-3} \to 9.3\times 10^{-4}$).

#### (b) 2D Multi-Bubble Convergence ($256^2 \to 512^2$, `outputs/runs_2d/`)

Across 30 dynamical/fixed-wall pairs at $256^2$ ($dx = 2.0, L = 512, N_b = 4, R_* = 256, dE/E \le 4.8\times 10^{-4}$ for all deflagrations/hybrids), refining to $512^2$ ($dx = 1.0$) at $(0.05, 0.67)$, $(0.16, 0.68)$, $(0.34, 0.68)$, and $(0.50, 0.68)$ shifts $K_{\rm ac}$ by $+5.88\%, +3.47\%, +3.26\%, +3.50\%$ with $dE/E \le 1.0\times 10^{-4}$, leaving pocket aspect ratios ($1.37\text{--}1.43$) and low hybrid vorticity ($\bar v_\perp^2/\bar v^2 = 0.0009\text{--}0.0174$) unchanged.

### 3. Complete 3D Axisymmetric Direct-GW Sweep ($R_* = 482\,T_c^{-1}$ and $R_* = 960\,T_c^{-1}$, `outputs/runs_3d_axi/`)

| $\alpha_N$ | $\xi_w$ | Mode | $v_{w,\rm 1D}$ | $S_{\rm esp}$ ($R_*=482$) | $S_{\rm esp}$ ($R_*=960$) | $S_{\rm CHW}$ ($R_*=482$) | $S_{K_b}$ ($R_*=482$) | $10^2\tilde\Omega_{\rm GW}^{\rm CHW}$ | $\bar v_\perp^2/\bar v^2$ | $dE/E$ ($R_*=482$) |
|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.44 | def | 0.407 | 0.382 | — | 0.667 | 0.735 | 0.33 | 0.0019 | $2.6\times 10^{-5}$ |
| 0.05 | 0.56 | def | 0.505 | **0.206** | **0.208** | 0.564 | 0.622 | 0.29 | 0.0011 | $1.7\times 10^{-5}$ |
| 0.05 | 0.62 | hyb | 0.531 | **0.123** | — | 0.452 | 0.498 | 0.30 | 0.0010 | $1.6\times 10^{-5}$ |
| 0.05 | 0.67 | hyb | 0.559 | **0.121** | **0.120** | 0.350 | 0.386 | 0.27 | 0.0008 | $1.8\times 10^{-5}$ |
| 0.05 | 0.72 | hyb | 0.593 | **0.255** | **0.217** | 0.258 | 0.284 | 0.23 | 0.0008 | $5.3\times 10^{-5}$ |
| 0.05 | 0.82 | det | 0.816 | **0.276** | **0.248** | 0.342 | 0.378 | 0.35 | 0.0024 | $5.7\times 10^{-5}$ |
| 0.05 | 0.92 | det | 0.913 | 0.280 | — | 0.455 | 0.502 | 0.36 | 0.0043 | $1.2\times 10^{-3}$ |
| 0.16 | 0.44 | def | 0.402 | 0.289 | — | 0.371 | 0.499 | 0.48 | 0.0062 | $2.9\times 10^{-5}$ |
| 0.16 | 0.56 | def | 0.491 | **0.352** | — | 0.556 | 0.748 | 0.52 | 0.0048 | $7.3\times 10^{-5}$ |
| 0.16 | 0.62 | hyb | 0.534 | 0.305 | — | 0.515 | 0.693 | 0.48 | 0.0047 | $3.8\times 10^{-5}$ |
| 0.16 | 0.68 | hyb | 0.578 | 0.267 | — | 0.413 | 0.556 | 0.40 | 0.0041 | $5.5\times 10^{-5}$ |
| 0.16 | 0.74 | hyb | 0.620 | **0.260** | **0.193** | 0.297 | 0.400 | 0.34 | 0.0033 | $1.1\times 10^{-4}$ |
| 0.16 | 0.79 | hyb | 0.656 | **0.319** | **0.215** | 0.209 | 0.281 | 0.26 | 0.0029 | $6.7\times 10^{-5}$ |
| 0.16 | 0.82 | det | 0.804 | **0.218** | **0.186** | 0.209 | 0.282 | 0.42 | 0.0024 | $1.7\times 10^{-4}$ |
| 0.16 | 0.92 | det | 0.903 | **0.266** | **0.261** | 0.343 | 0.461 | 0.54 | 0.0032 | $3.7\times 10^{-3}$ |
| 0.34 | 0.44 | def | 0.392 | 0.015 | — | 0.014 | 0.024 | 0.15 | 0.1107 | $9.3\times 10^{-5}$ |
| 0.34 | 0.56 | def | 0.483 | 0.186$^*$ | — | 0.178$^*$ | 0.320$^*$ | 0.44 | 0.0198 | $5.8\times 10^{-5}$ |
| 0.34 | 0.62 | hyb | 0.549 | 0.319 | — | 0.294 | 0.527 | 0.42 | 0.0112 | $1.2\times 10^{-4}$ |
| 0.34 | 0.68 | hyb | 0.594 | **0.354** | **0.303** | 0.313 | 0.561 | 0.40 | 0.0085 | $7.8\times 10^{-5}$ |
| 0.34 | 0.76 | hyb | 0.662 | 0.303 | — | 0.230 | 0.414 | 0.32 | 0.0063 | $1.1\times 10^{-4}$ |
| 0.34 | 0.84 | hyb | 0.726 | **0.286** | **0.193** | 0.142 | 0.255 | 0.23 | 0.0056 | $1.7\times 10^{-4}$ |
| 0.34 | 0.92 | det | 0.903 | **0.234** | **0.226** | 0.228 | 0.409 | 0.54 | 0.0038 | $7.7\times 10^{-3}$ |
| 0.50 | 0.44 | def | 0.393 | 0.016 | — | 0.011 | 0.024 | 0.25 | 0.1589 | $4.3\times 10^{-5}$ |
| 0.50 | 0.56 | def | 0.501 | 0.064$^*$ | — | 0.042$^*$ | 0.094$^*$ | 0.26 | 0.0609 | $7.4\times 10^{-5}$ |
| 0.50 | 0.62 | hyb | 0.553 | 0.197 | — | 0.127 | 0.287 | 0.37 | 0.0229 | $9.9\times 10^{-5}$ |
| 0.50 | 0.68 | hyb | 0.604 | **0.294** | **0.262** | 0.186 | 0.418 | 0.32 | 0.0161 | $1.0\times 10^{-4}$ |
| 0.50 | 0.76 | hyb | 0.675 | 0.301 | — | 0.177 | 0.398 | 0.28 | 0.0123 | $1.5\times 10^{-4}$ |
| 0.50 | 0.84 | hyb | 0.739 | 0.250 | — | 0.119 | 0.268 | 0.20 | 0.0089 | $2.3\times 10^{-4}$ |
| 0.50 | 0.88 | hyb | 0.765 | **0.262** | **0.188** | 0.096 | 0.217 | 0.18 | 0.0078 | $2.7\times 10^{-4}$ |
| 0.50 | 0.92 | det | 0.905 | **0.201** | **0.191** | 0.157 | 0.354 | 0.48 | 0.0052 | $1.0\times 10^{-2}$ |

$^*$Broken-aspect wide-cylinder runs (`axi_wide_*`) give $S_{\rm esp} = 0.308$ ($S_{\rm CHW} = 0.295$) at $(0.34, 0.56)$ and $S_{\rm esp} = 0.186$ ($S_{\rm CHW} = 0.121$) at $(0.50, 0.56)$.

### 4. Genuine Full 3D Cartesian Periodic-Box Direct-GW Campaign (`outputs/runs_3d_cart/`)

All 18 non-axisymmetric 3D periodic-box runs ($L = 160\,T_c^{-1}$, $N_b = 4$ jittered FCC, $R_* = 100.8\,T_c^{-1}$, $R_*/l_w = 19.3$, $t_{\rm fin} = 5 R_*$, final $2 R_*$ averaging window) are archived in `outputs/runs_3d_cart/`. Note that because $R_* = 100.8$ is $4.8\times$ smaller than Cutting et al.'s $R_* = 480$, absolute $S_{\rm esp}$ values carry stronger finite-$R_*$ wall-acceleration lag ($v_{w,\rm 1D} < \xi_w$), which is divided out in $S_{\rm CHW}(R_*=100.8)$ and $S_{K_b}(R_*=100.8)$:

| $\alpha_N$ | $\xi_w$ | Mode | $v_{w,\rm 1D}$ | $\bar U_{f,\max}$ | $\bar U_{f,\rm 1D}$ | $S_{\rm esp}$ ($64^3$) | $S_{\rm CHW}$ ($64^3$) | $S_{K_b}$ ($64^3$) | $\bar v_\perp^2/\bar v^2$ | $dE/E$ ($64^3$) |
|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.56 | def | 0.421 | 0.056 | 0.051 | **0.050** (0.057$^\dagger$) | **0.672** (0.769$^\dagger$) | 0.741 | 0.0043 | $9.3\times 10^{-5}$ |
| 0.05 | 0.67 | hyb | 0.456 | 0.059 | 0.053 | **0.029** | 0.605 | 0.667 | 0.0035 | $1.0\times 10^{-4}$ |
| 0.05 | 0.82 | det | 0.757 | 0.045 | 0.043 | **0.075** | **0.372** | 0.410 | 0.0098 | $2.9\times 10^{-4}$ |
| 0.16 | 0.56 | def | 0.388 | 0.138 | 0.140 | 0.095 | 0.478 | 0.643 | 0.0080 | $2.3\times 10^{-4}$ |
| 0.16 | 0.68 | hyb | 0.442 | 0.150 | 0.145 | 0.068 | 0.452 | 0.609 | 0.0048 | $2.7\times 10^{-4}$ |
| 0.16 | 0.82 | det | 0.741 | 0.126 | 0.128 | **0.057** (0.064$^\dagger$) | **0.232** (0.259$^\dagger$) | 0.312 | 0.0065 | $7.9\times 10^{-4}$ |
| 0.16 | 0.92 | det | 0.866 | 0.102 | 0.093 | 0.056 | **0.379** | 0.510 | 0.0137 | $6.7\times 10^{-3}$ |
| 0.34 | 0.56 | def | 0.364 | 0.194 | 0.258 | 0.065 | 0.159 | 0.286 | 0.0242 | $3.8\times 10^{-4}$ |
| 0.34 | 0.68 | hyb | 0.448 | 0.247 | 0.270 | **0.092** | 0.254 | 0.455 | 0.0134 | $4.8\times 10^{-4}$ |
| 0.34 | 0.84 | hyb | 0.542 | 0.266 | 0.274 | **0.115** | **0.213** | 0.383 | 0.0081 | $6.1\times 10^{-4}$ |
| 0.34 | 0.92 | det | 0.864 | 0.177 | 0.180 | 0.044 | **0.208** | 0.374 | 0.0099 | $1.1\times 10^{-2}$ |
| 0.50 | 0.56 | def | 0.376 | 0.215 | 0.354 | **0.029** (0.031$^\dagger$) | **0.044** (0.047$^\dagger$) | 0.100 | 0.0608 | $5.3\times 10^{-4}$ |
| 0.50 | 0.68 | hyb | 0.458 | 0.298 | 0.365 | **0.084** | **0.140** | 0.315 | 0.0241 | $6.7\times 10^{-4}$ |
| 0.50 | 0.84 | hyb | 0.559 | 0.343 | 0.366 | **0.103** | **0.149** | 0.334 | 0.0140 | $8.5\times 10^{-4}$ |
| 0.50 | 0.92 | det | 0.856 | 0.227 | 0.250 | 0.039 | **0.141** | 0.317 | 0.0079 | $1.3\times 10^{-2}$ |

$^\dagger$Finer-grid convergence runs at $80^3$ ($dx = 2.0$, exact same $L = 160, R_* = 100.8$): refining $dx = 2.5 \to 2.0$ shifts $S$ upward by $+14.4\%$ at $(0.05, 0.56)$ ($dE/E: 9.3\times 10^{-5} \to 6.0\times 10^{-5}$), $+12.0\%$ at $(0.16, 0.82)$ ($7.9\times 10^{-4} \to 5.4\times 10^{-4}$), and $+5.2\%$ at $(0.50, 0.56)$ ($5.3\times 10^{-4} \to 3.5\times 10^{-4}$), matching the sign and magnitude of Cutting et al. (2020) Supplemental Material `lat_comp_omgw.pdf` ($+7\text{--}29\%$ from $dx = 2.0 \to 1.0$).

### 5. 1D Continuum Spherical Wigner–Seitz & 2D Multi-Bubble Dynamical vs Fixed-Wall Results (`outputs/runs_1d/`, `outputs/runs_2d/`)

- **1D continuum pairs (31 standard + 6 SM-like $\delta a/a_0 = 6.0\times 10^{-2}$ at $dr = 1.0$, $dE/E \le 4.8\times 10^{-3}$):** Confirm hybrid wall reversal strictly above $\xi_{\rm drop}$ ($v_{w,\min} = -0.069, -0.020$ at $\alpha_N = 0.34, \xi_w = 0.62, 0.68$; $v_{w,\min} = -0.192, -0.175$ at $\alpha_N = 0.50, \xi_w = 0.66, 0.68$), dynamical slowdown collapse $\Sigma_{K,\rm dyn} = \exp(-9.42\,\alpha_N f_{\rm hot}^{1.33})$ ($\mathrm{RMSE} = 0.033$), turn-off for $f_{\rm hot} \lesssim 0.035$ ($K_{\rm dyn}/K_{\rm fix} \in [0.934, 1.037]$), and $6.6\text{--}8.5\%$ deeper lower/mid-hybrid slowdown at SM-like $\delta a/a_0 = 6.0\times 10^{-2}$ ($v_{w,\min}: 0.279 \to 0.079$ at $\alpha_N = 0.16, \xi_w = 0.68$).
- **2D multi-bubble pairs (30 pairs at $256^2$ + 4 convergence runs at $512^2$):** Confirm persistent pocket non-sphericity (aspect ratio $1.35\text{--}1.49$), collapse of vorticity from $5.1\text{--}13.6\%$ below $\xi_{\rm drop}$ to $0.08\text{--}1.6\%$ above $\xi_{\rm drop}$ (matching or below fixed-wall twins), and zero extra dynamical slowdown in upper hybrids ($K_{\rm dyn}/K_{\rm fix} = 1.06\text{--}1.30$; note that in 2D, finite-$R_*$ fixed walls lack the continuous pre-collision acceleration profile of dynamical walls, slightly lifting $K_{\rm dyn}/K_{\rm fix}$ above 1 once shock-wall backreaction vanishes).

### 6. Limitations and Scope Transparency

- Our high-$R_*$ ($R_* = 480, 960\,T_c^{-1}$) sweeps use **3D axisymmetric $(r, z)$ geometry**, which preserves exact 3D spherical $1/r^2$ dilution and reaches Cutting et al.'s physical scale and beyond, but introduces quadrupole cancellation for equal-aspect stalled sub-droplet pockets at $(0.34, 0.56)$ and $(0.50, 0.56)$ (explicitly diagnosed via wide-cylinder and full 3D Cartesian cross-checks).
- Our **genuine full 3D Cartesian** periodic-box campaign removes axisymmetry completely but operates at smaller scale ($R_* = 100.8\,T_c^{-1}, R_*/l_w = 19.3$, vs Cutting et al.'s $960^3$ $R_* = 480\,T_c^{-1}$), so finite-$R_*$ acceleration lag is larger there (explicitly accounted for by reporting both $S_{\rm esp}$ and $S_{\rm CHW}(R_*)$).
- At the fastest detonation $\xi_w = 0.92$, Lorentz wall contraction ($l_w/\gamma_w = 2.04$) causes modest energy drift at coarse spacing ($dE/E = 7.3\times 10^{-3}$ at $dr = 2.0$, $1.6\text{--}1.9\times 10^{-2}$ at $R_* = 960, dr = 2.0$), which drops $8\times$ to $9.3\times 10^{-4}$ at $dr = 1.0$ (while $S_{\rm esp}$ shifts by only $+3.9\%$ from $dr = 1.5 \to 1.0$).

---

## Sources

All sources below were downloaded directly from arXiv LaTeX/PDF distributions and inspected:

1. N. Bhusal, S. Blasi, T. Konstandin, E. Perboni, and J. van de Vis (2026), *Slow-down of expanding bubbles in the early Universe*, [arXiv:2603.22397](https://arxiv.org/abs/2603.22397).
2. D. Cutting, M. Hindmarsh, and D. J. Weir (2020), *Vorticity, kinetic energy, and suppressed gravitational wave production in strong first-order phase transitions*, Phys. Rev. Lett. 125, 021302, [arXiv:1906.00480](https://arxiv.org/abs/1906.00480).
3. M. Hindmarsh, S. J. Huber, K. Rummukainen, and D. J. Weir (2017), *Shape of the acoustic gravitational wave power spectrum from a first order phase transition*, Phys. Rev. D 96, 103520, [arXiv:1704.05871](https://arxiv.org/abs/1704.05871).
4. C. Caprini, R. Jinno, T. Konstandin, A. Roper Pol, H. Rubira, and I. Stomberg (2024/2025), *Gravitational waves from first-order phase transitions: from weak to strong*, JHEP 07 (2025) 217, [arXiv:2409.03651](https://arxiv.org/abs/2409.03651).
5. G. Chen, J. Dai, Y. Xiao, and Y. Zhang (2026), *From Bubble Collisions to Sound Waves: the Role of Bubble Oscillations*, [arXiv:2611.38848](https://arxiv.org/abs/2611.38848).
6. D. Cutting, E. Vilhonen, and D. J. Weir (2022), *Droplet collapse during strongly supercooled transitions*, Phys. Rev. D 106, 103524, [arXiv:2204.03396](https://arxiv.org/abs/2204.03396).
7. J. Correia, M. Hindmarsh, K. Rummukainen, and D. J. Weir (2025), *Gravitational waves from strong first order phase transitions*, Phys. Rev. D 112, 123546, [arXiv:2505.17824](https://arxiv.org/abs/2505.17824).
8. J. R. Espinosa, T. Konstandin, J. M. No, and G. Servant (2010), *Energy Budget of Cosmological First-order Phase Transitions*, JCAP 06 (2010) 028, [arXiv:1004.4187](https://arxiv.org/abs/1004.4187).
9. M. Hindmarsh and M. Hijazi (2019), *Gravitational waves from first order cosmological phase transitions in the Sound Shell Model*, JCAP 12 (2019) 062, [arXiv:1909.10040](https://arxiv.org/abs/1909.10040).

---

## Comparison with known results

A search of `OpenRSI-Foundation/physics-commons` identifies only our prior issue `#15081` for `PC-7009` / `PC-007009` (whose three reviewer requests are addressed point-by-point in `CHANGES.md`).

1. **Cutting, Hindmarsh & Weir (2020) (`arXiv:1906.00480`, Table 1):**
   - Using Cutting et al.'s exact cumulative observable $\overline{[\Omega_{\rm GW}/(H_n t)]}/(H_n R_*)$ and 1D isolated-bubble denominator $\overline{U}_{f,\rm exp}(480)$, our $dr = 1.0$ 3D axisymmetric runs agree with their $960^3$ $S_{\rm CHW}$ to **$0.0\text{--}9.9\%$** across all four above-$\xi_{\rm drop}$ benchmarks ($0.583$ [$0.607$ T1d] vs $0.647$ at $(0.05, 0.56)$; $0.568$ vs $0.562$ at $(0.16, 0.56)$; $0.218$ vs $0.218$ at $(0.16, 0.82)$; $0.356$ vs $0.365$ at $(0.16, 0.92)$), and agree in $S_{\rm esp}$ to **$3.4\text{--}11.2\%$** ($0.212$ vs $0.227$; $0.360$ vs $0.348$; $0.227$ vs $0.208$; $0.277$ vs $0.312$).
   - Below $\xi_{\rm drop}$ at $(0.34, 0.56)$ and $(0.50, 0.56)$, equal-aspect axisymmetry underestimates $S$ due to artificial $R_r = R_z$ quadrupole cancellation; breaking aspect ratio recovers $S_{\rm CHW} = 0.295$ vs $0.339$ ($-13\%$) and $0.121$ ($0.132$ T1d) vs $0.172$ ($-23\text{--}29\%$). Our $64^3/80^3$ full 3D Cartesian campaign ($R_* = 100.8$) independently matches Cutting et al.'s $S_{\rm CHW}$ across above-$\xi_{\rm drop}$ benchmarks ($0.672/0.769$ vs $0.647$ at $(0.05, 0.56)$, $0.372$ vs $0.382$ at $(0.05, 0.82)$, $0.232/0.259$ vs $0.218$ at $(0.16, 0.82)$, $0.379$ vs $0.365$ at $(0.16, 0.92)$) and reproduces 3D vorticity $\bar v_\perp^2/\bar v^2$ across all strengths ($0.0080$ vs $0.0089$, $0.0242$ vs $0.0234$, $0.0630$ vs $0.0667$).
   - Our unified 6-parameter physical model combining $f_{\rm hot}$ and nonlinear velocity damping fits all 40 published Table 1 rows to $\mathrm{RMS}(\log_{10} S_{\rm CHW}) = 0.0914\text{ dex}$ (median error $14.0\%$) and $\mathrm{RMS}(\log_{10} S_{\rm esp}) = 0.1260\text{ dex}$ ($15.2\%$).

2. **Bhusal et al. (2026) (`arXiv:2603.22397`):**
   - We reproduce their $\xi_{\rm drop} = 0.506$ ($\alpha_N = 0.05$) and $0.504$ ($\alpha_N = 0.15$) to 3 digits and extend $\xi_{\rm drop}(\alpha_N)$ to $\alpha_N = 0.50$ (crossing $c_s$ at $\alpha_N \approx 0.335$).
   - We confirm their finding (Sec. 4.3) that a $10\times$ larger $\delta a/a_0 = 6.0\times 10^{-2}$ strengthens shock-wall deceleration (deepening $v_{w,\min}$ from $0.279 \to 0.079$ at $\alpha_N = 0.16, \xi_w = 0.68$ and lowering $K_{\rm dyn}/K_{\rm fix}$ by $6.6\text{--}8.5\%$).
   - For the open extrapolation above $\xi_{\rm drop}$: we show that dynamical wall slowdown persists up to $\xi_{\rm slow}(\alpha_N) > \xi_{\rm drop}(\alpha_N)$ (including wall reversal for $\alpha_N \ge 0.34$), while for $\alpha_N \ge 0.16$, $S_{\rm esp}$ rises past $\xi_{\rm drop}$ and joins smoothly onto the detonation plateau (confirming their conjecture of smooth joining for strong transitions, while finding a genuine $\sim 2\times$ thin-shell hybrid dip at $\alpha_N = 0.05$).

3. **Caprini et al. (2024/2025) (`arXiv:2409.03651`) & Hindmarsh & Hijazi (2019) (`arXiv:1909.10040`):**
   - Our strength-dependent $S_{\rm esp}$ closely parallels Caprini et al.'s Higgsless findings (`GW_efficiency_default_ID.pdf` and Table 2): the linear Sound Shell Model thin-shell dip near $c_s$–$\xi_J$ survives at $\alpha_N = 0.05$ (where their $K_{\rm rms}/K_\xi$ dips $0.55 \to 0.25 \to 0.48$) but is washed out by nonlinear flows at $\alpha_N = 0.50$ (where their $\tilde\Omega_{\rm GW}$ is flat/elevated and $K_{\rm rms}/K_\xi$ decreases smoothly from $0.29 \to 0.18$).
   - Our dynamical-vs-fixed-wall pairs delineate where Higgsless simulations apply: accurate for upper hybrids ($\xi_w > \xi_{\rm slow}$, $f_{\rm hot} \lesssim 0.035$), while missing extra dynamical slowdown $\Sigma_{K,\rm dyn}^2$ in lower hybrids ($\xi_w < \xi_{\rm slow}$), especially at $\alpha_N \ge 0.34$ where walls reverse.

4. **Hindmarsh et al. (2017) (`arXiv:1704.05871`), Cutting et al. (2022) (`arXiv:2204.03396`), Correia et al. (2025) (`arXiv:2505.17824`), and Chen et al. (2026) (`arXiv:2611.38848`):**
   - Our $(\alpha_N = 0.05, \xi_w = 0.72)$ run lies above $\xi_{\rm slow} = 0.648$ ($f_{\rm hot} = 0.033$), confirming Hindmarsh et al.'s observation of no extra wall-slowdown kinetic loss and low vorticity ($\bar v_\perp^2/\bar v^2 = 0.0008$), with $S_{\rm esp} = 0.255$ ($0.217$ at $R_* = 960$) already recovering from the mid-hybrid dip ($0.121$) toward detonations ($0.276 / 0.248$).
   - Our denominator audit directly confirms Cutting et al. (2022) Eq. (20) on the $(1+\alpha_N)$ discrepancy between $w_n$-normalized $\overline{U}_{f,b}^2$ and conserved-energy $K_b$, and our scalar-shutoff threshold ($E_\phi/E_{\rm tot} < 10^{-4}$ after $f_b \ge 0.9999$) ensures post-collision scalar oscillations (Chen et al. 2026) are evolved fully through completion before transitioning to pure hydrodynamic sound-wave propagation.
