# PC-004645: Continuous-Polydispersity 1RSB Replica and Franz–Parisi State-Following Estimates for the Glass Close Packing Density of 3D $D^{-3}$ Hard Spheres

## Result

We study the three-dimensional ($d=3$) frictionless hard-sphere model with fixed diameters drawn from $P(D) = C D^{-3}$ on $[D_{\min}, D_{\min}/\alpha]$ with $\alpha = 0.45$ (mean-normalized support $D_{\min} = 0.725$, $D_{\max} = 29/18 \approx 1.6111111111$, polydispersity $\Delta = 0.2292996442$, $\langle D^3 \rangle = 841/720 \approx 1.1680555556$) on the homogeneous amorphous branch under the thermodynamic-limit-first prescription ($N \to \infty$ at each equilibrated parent density $\phi_{\text{eq}}$ before extrapolating $\phi_{\text{eq}}$ to the upper end of the homogeneous amorphous branch).

1. **Status of the limiting prescription on the homogeneous amorphous branch (Q1 remains open).**
   - Because the PC-004645 problem statement already restricts preparation to the homogeneous amorphous branch, this submission does **not** prove or disprove whether the thermodynamic-limit-first prescription on that restricted branch defines a unique finite-dimensional glass close packing density $\phi_{\text{GCP}}$ in $d=3$.
   - Within the restricted homogeneous amorphous branch itself, two non-perturbative finite-dimensional questions remain open: (a) whether the configurational entropy $s_{\text{conf}}(\phi_{\text{eq}})$ vanishes at a sharp Kauzmann density $\phi_K$ in $d=3$ or is avoided (allowing the metastable amorphous liquid branch to extend smoothly to a pressure divergence or crossover/spinodal limit), and (b) whether Gardner marginality ($\phi_G(\phi_{\text{eq}}) < \phi_j(\phi_{\text{eq}})$) and finite-dimensional protocol sensitivity leave a residual spread in $\phi_j^\infty(\phi_{\text{eq}})$ under isotropic compression.

2. **Model-dependent quantitative estimates for the J-line $\phi_j(\phi_{\text{eq}})$ and putative $\phi_{\text{GCP}}$ (Q2).**
   Combining (i) a continuous-polydispersity small-cage 1RSB replica theory with species-dependent cage profile $A(D)$ and a prior-constrained Kullback–Leibler (KL) intra-basin diameter-permutation regularization, (ii) a mixing-entropy-free 3D continuous-polydispersity 1RSB Franz–Parisi planted state-following calculation (yielding the closed-form 1RSB compression index $d_{\text{eff}}^{\text{1RSB-FP}} = 2.404324907151$ and algebraic isostaticity $\langle z \rangle = 6$ within the 1RSB equations), (iii) a polydispersity-invariant complexity shift identity within the small-cage 1RSB functional ($\Sigma_0^{\text{sp}}(\phi) - \Sigma_1^{\text{sp}}(\phi) = 2.482816872435$), and (iv) a free-volume tangent estimate $\phi_j^{\text{FV}}(\phi_{\text{eq}}; f_r) = \phi_{\text{eq}} / \bigl(1 - 3(1-f_r)/Z_{\text{liq}}(\phi_{\text{eq}})\bigr)$ whose underlying tangent inequality is checked only numerically within our approximate scalar 1RSB glass equation of state, we obtain the following **model-dependent estimates** (none of which is a proved mathematical bound on the true $d=3$ system):
   - **Extrapolation reference from published swap-MC simulations ($\phi_{\text{GCP}} \gtrsim 0.697\text{--}0.700$, model- and assumption-dependent):** Published homogeneous-amorphous J-line measurements reach $\phi_J^\infty(\phi_{\text{eq}} = 0.635) = 0.68548(2)$ (Ozawa, Berthier, & Coslovich, 2017) and $\varphi_{\text{IJ}}^\infty(\phi_{\text{eq}} = 0.643) = 0.690(1)$ (Jin & Yoshino, 2021) via finite-size scaling, and $\phi_j(\phi_{\text{eq}} = 0.655) = 0.697(1)$ (Berthier et al., 2016 PNAS; Ozawa et al., 2017, rounded to $\simeq 0.7$ in text; $0.695$ in Jin & Yoshino, 2021) at $N=1000$. Treating $\approx 0.697\text{--}0.700$ as a lower reference floor for $\phi_{\text{GCP}}$ rests on four unproved assumptions: (a) small/non-negative finite-size shift from $N=1000$ to $N \to \infty$ at $\phi_{\text{eq}} = 0.655$, (b) monotonic non-decreasing $\phi_j^\infty(\phi_{\text{eq}})$ above $\phi_{\text{eq}} = 0.655$, (c) existence of the homogeneous amorphous branch above $0.655$ up to an endpoint $\phi_{\text{end}} > 0.655$, and (d) compression-protocol consistency.
   - **Model-dependent Kauzmann-endpoint estimates ($\phi_{\text{GCP}} = \phi_j^\infty(\phi_K)$, assuming a sharp Kauzmann endpoint $\phi_K$ exists):** Spanning our species-dependent 1RSB Franz–Parisi estimate $\phi_j^{\text{FP,sp}}$ to the zero-rattler free-volume tangent estimate $\phi_j^{\text{FV}}(0)$:
     - *Conditioned on the Berthier et al. (2017) extrapolated $\phi_K \approx 0.680$ ($Z_K \approx 45$):*
       - Empirical swap-MC modified-BMCSL EOS (`modBMCSL`, $Z = 45.08$): **$[0.71501,\; 0.72848]$** (`FP_eqc` $= 0.71805$, `Iso` $= 0.72337$, `FV(f_r=0.10)` $= 0.72333$, `FV(f_r=0.05)` $= 0.72589$).
       - Analytic BMCSL EOS ($c_3 = 0.50$, $Z = 49.06$): **$[0.71202,\; 0.72429]$** (`FP_eqc` $= 0.71479$, `Iso` $= 0.72394$, `FV(f_r=0.05)` $= 0.72194$).
       - Analytic PY-compressibility EOS ($c_3 = 0.75$, $Z = 57.26$): **$[0.70706,\; 0.71760]$**.
       - Combined model-dependent estimate range at $\phi_K = 0.680$: **$[0.707,\; 0.728]$** across all three EOS closures ($[0.707,\; 0.724]$ for analytic BMCSL–PY-c). For comparison, naive linear extrapolation of Jin & Yoshino's empirical J-line fit ($\varphi_{\text{IJ}} = 0.51\,\varphi_{\text{eq}} + 0.36$) gives $0.7068$ at $\phi_K = 0.680$.
     - *Conditioned on the Ozawa, Parisi, & Berthier (2018) generalized Frenkel–Ladd extrapolation $Z_K \approx 41.45$* ($\phi_K \approx 0.6688$ under `modBMCSL`): **$[0.70648,\; 0.72097]$** under `modBMCSL` (linear J-line extrapolation: $0.7011$).
     - *Self-consistent 1RSB + KL diameter-permutation estimates* (solving $\Sigma_1^{\text{sp}}(\phi_K) + s_{\text{mix}}^{\text{res}}(\phi_K) = 0$ across $\sigma_D^2 \in [\frac{4}{3}A, 4A]$):
       - `modBMCSL` ($\phi_K^{\text{KL}} \in [0.67916,\; 0.69139]$): **$[0.71436,\; 0.73667]$**.
       - Analytic `BMCSL` ($\phi_K^{\text{KL}} \in [0.68529,\; 0.69835]$): **$[0.71582,\; 0.73575]$**.
       - Analytic `PY-comp` ($\phi_K^{\text{KL}} \in [0.67240,\; 0.68473]$): **$[0.70146,\; 0.72067]$**.
       - Combined self-consistent model-dependent range across all three EOS closures: **$[0.7015,\; 0.7367]$** ($[0.7015,\; 0.7358]$ for analytic BMCSL–PY-c), remaining below $\phi_{\text{FCC}} = 0.740480$ throughout.
   - **Avoided-Kauzmann scenario (model scaling):** If $s_{\text{conf}}(\phi_{\text{eq}})$ never vanishes and the homogeneous amorphous liquid branch persists to an intrinsic pressure divergence $Z_{\text{liq}}(\phi_{\text{eq}}) \to \infty$ as $\phi_{\text{eq}} \to \phi_{\text{div}}^-$, the free-volume tangent scaling $\phi_j^{\text{FV}}(\phi_{\text{eq}}; 0) - \phi_{\text{eq}} = 3\phi_{\text{eq}}/(Z_{\text{liq}}(\phi_{\text{eq}}) - 3) \to 0$ collapses the jamming gap to zero ($\phi_{\text{GCP}} = \phi_{\text{div}}$). Along the analytic BMCSL closure, $\phi_j^{\text{FV}}(\phi_{\text{eq}}; 0)$ reaches $\phi_{\text{FCC}}$ only at $\phi_{\text{eq}} = 0.70559$ and $\phi_{\text{cryst}}^{\text{AlB}_2 + \text{FCC}}$ at $\phi_{\text{eq}} = 0.73636$.
   - **Explicit assumptions behind every estimate:** All quantitative ranges above depend on (i) the existence and value of $\phi_K$, (ii) the chosen liquid EOS (`modBMCSL`, `BMCSL`, or `PY-comp`) and its extrapolation beyond $\phi_{\text{eq}} = 0.655$, (iii) the small-cage Gaussian 1RSB two-body contact approximation, (iv) omission of full-RSB / Gardner phase corrections between $\phi_G(\phi_{\text{eq}})$ and $\phi_j(\phi_{\text{eq}})$, (v) the cage-variance and KL diameter-variance ansatz $\sigma_D^2 \in [\frac{4}{3}A, 4A]$, and (vi) the free-volume tangent inequality verified only numerically within our approximate scalar 1RSB glass EOS (and neglecting the nonzero rattler fraction $f_r > 0$, which lowers $\phi_j^{\text{FV}}$ by $\sim 0.002\text{--}0.005$ at $f_r = 0.05\text{--}0.10$).

3. **Side remark on the unrestricted equilibrium model (crystalline coexistence and geometric context).**
   As a side remark about the *unrestricted* equilibrium hard-sphere model (without PC-004645's restriction to the homogeneous amorphous branch), the fixed distribution $P(D) \propto D^{-3}$ on $[D_{\min}, D_{\min}/0.45]$ is geometrically and stoichiometrically compatible with hexagonal $\text{AlB}_2$ crystal formation: the optimal binary $\text{AlB}_2$ diameter ratio $\gamma^* = \sqrt{7/3}-1 = 0.5275252317$ lies strictly inside $(0.45, 1)$ with bulk packing fraction $\phi_{\text{AlB}_2}^* = \frac{\pi(1 + 2(\sqrt{7/3}-1)^3)}{3\sqrt{3}} = 0.7821117798 > \phi_{\text{FCC}} = \frac{\pi}{3\sqrt{2}} = 0.7404804897$, and the differential small-to-large abundance ratio at $\gamma^*$ is $(\gamma^*)^{-2} = 3.593466 > 2$. In the thermodynamic limit $N \to \infty$, co-monotone phase separation of the fixed $P(D)$ into $\text{AlB}_2$ and fractionated FCC achieves $\phi_{\text{cryst}}^{\text{AlB}_2 + \text{FCC}} = 0.7618426824 > \phi_{\text{FCC}}$ (consistent with partial $\text{AlB}_2$ crystallization observed at $\phi = 0.648$ in Coslovich, Ozawa, & Berthier, 2018), illustrating why the PC-004645 restriction to the homogeneous amorphous branch is physically necessary. For geometric reference, the maximum local density of four mutually tangent spheres with radii in $[0.45, 1]$ inside the tetrahedron of their centers is $\delta_{\max}^{\text{simplex}}(0.45) = 0.8053755149$ (at $(1, 1, 0.45, 0.45)$, versus Rogers' monodisperse simplex density $0.7796355700$).

## Claim

partial result

## Which open part

PC-004645 asks two open questions for the 3D $P(D) \propto D^{-3}$, $D_{\min}/D_{\max} = 0.45$ hard-sphere model restricted to the homogeneous amorphous branch under the thermodynamic-limit-first prescription: (Q1) whether this limiting prescription defines a finite-dimensional glass close packing density $\phi_{\text{GCP}}$, and (Q2) what its value or a controlled bound on it is.

- **What this submission addresses (Q2, model-dependent estimates):** We derive and solve a continuous-polydispersity small-cage 1RSB replica theory (generalizing Parisi & Zamponi, 2010 and Biazzo et al., 2009 to continuous $P(D)$ with species-dependent $A(D)$ and KL diameter-permutation regularization) and a mixing-entropy-free 3D continuous-polydispersity 1RSB Franz–Parisi planted state-following calculation (generalizing Rainone et al., 2015 to 3D continuous polydispersity). We prove algebraic identities within these 1RSB equations ($d_{\text{eff}}^{\text{1RSB-FP}} = 2.404324907151$, $\Sigma_0^{\text{sp}} - \Sigma_1^{\text{sp}} = 2.482816872435$, and $\langle z \rangle = 6$), benchmark the J-line against all published swap-MC data across $\phi_{\text{eq}} \in [0.598, 0.655]$ using both empirical (`modBMCSL`) and analytic (`BMCSL`, `PY-comp`) liquid EOS closures, and produce transparent, assumption-indexed model estimates for $\phi_{\text{GCP}}$.
- **What remains open:** Both **(Q1)** (whether a sharp Kauzmann endpoint $\phi_K$ exists or is avoided on the restricted homogeneous amorphous branch in $d=3$, and whether the double limit yields a unique protocol-independent $\phi_{\text{GCP}}$) and **rigorous, model-independent bounds for (Q2)** (including non-perturbative control of full-RSB / Gardner corrections and finite-dimensional fluctuations beyond 1RSB) remain open.

## Derivation

### 1. Moments and Continuous Liquid Equation-of-State Closures

For $P(D) = C D^{-3}$ on $[D_{\min}, D_{\max}]$ with $\alpha = D_{\min}/D_{\max} = 0.45$, enforcing $\int_{D_{\min}}^{D_{\max}} P(D)\,dD = 1$ and $\langle D \rangle = 1$ gives
$$D_{\min} = \frac{1+\alpha}{2} = 0.725, \qquad D_{\max} = \frac{1+\alpha}{2\alpha} = \frac{29}{18} \approx 1.6111111111, \qquad C = \frac{2 D_{\min}^2}{1-\alpha^2}.$$
The higher moments and dimensionless ratios evaluate in closed form to
$$\langle D^2 \rangle = \frac{(1+\alpha)\ln(1/\alpha)}{2(1-\alpha)} = 1.0525783268, \qquad \Delta = \sqrt{\langle D^2\rangle - 1} = 0.2292996442,$$
$$\langle D^3 \rangle = \frac{(1+\alpha)^2}{4\alpha} = \frac{841}{720} \approx 1.1680555556, \qquad O_1 = \frac{\langle D\rangle\langle D^2\rangle}{\langle D^3\rangle} = 0.9011372120, \qquad O_2 = \frac{\langle D^2\rangle^3}{\langle D^3\rangle^2} = 0.8547444145.$$
(Note: some simulation papers on this model — Berthier et al., 2016 PRL; Berthier et al., 2017 PNAS; Ozawa et al., 2017 — use $\alpha = 0.4492$, which gives $\Delta = 0.229805$ and shifts $Z_{\text{BMCSL}}(0.655)$ by only $-0.021$, i.e., $0.05\%$, whereas Berthier et al., 2016 PNAS, Ozawa et al., 2018, and Jin & Yoshino, 2021 use $\alpha = 0.45$ directly.)

To quantify liquid-EOS sensitivity at high density, we evaluate both the classical analytic PY/BMCSL contact pair-correlation hierarchy (as presented in Berthier et al., 2016 PNAS and 2017 PNAS, citing Boublík 1970 and Mansoori et al. 1971) and the empirical swap-MC modified BMCSL closure (`modBMCSL`):
$$g(D_1, D_2; \phi; c_3) = \frac{1}{1-\phi} + \frac{3}{2}\frac{H_{12}\xi_2}{(1-\phi)^2} + c_3 \frac{(H_{12}\xi_2)^2}{(1-\phi)^3}, \qquad H_{12} = \frac{2 D_1 D_2}{D_1 + D_2}, \qquad \xi_2 = \phi \frac{\langle D^2\rangle}{\langle D^3\rangle},$$
where $c_3 = 0$ is PY-virial, $c_3 = 1/2$ is continuous BMCSL, and $c_3 = 3/4$ is PY-compressibility. Evaluating the continuous virial integral $Z(\phi; c_3) = 1 + 4\phi \iint P(D_1)P(D_2)\frac{D_{12}^3}{\langle D^3\rangle} g(D_1, D_2; \phi; c_3)\,dD_1 dD_2$ (with $D_{12} = (D_1+D_2)/2$) gives the closed-form compressibility factor and excess entropy $s_{\text{ex}}(\phi; c_3) = -\int_0^\phi \frac{Z(\phi'; c_3)-1}{\phi'}\,d\phi'$:
$$Z(\phi; c_3) = 1 + (1 + 3 O_1)\frac{\phi}{1-\phi} + 3(O_1 + O_2)\frac{\phi^2}{(1-\phi)^2} + 4 c_3 O_2 \frac{\phi^3}{(1-\phi)^3},$$
$$s_{\text{ex}}(\phi; c_3) = -\bigl[(1+3O_1)I_1(\phi) + 3(O_1+O_2)I_2(\phi) + 4c_3 O_2 I_3(\phi)\bigr],$$
with $I_1 = -\ln(1-\phi)$, $I_2 = \frac{\phi}{1-\phi}+\ln(1-\phi)$, and $I_3 = -\ln(1-\phi)+\frac{3\phi^2-2\phi}{2(1-\phi)^2}$.

Crucially, direct swap-MC measurements on this model (Berthier et al., 2016 PRL; Berthier et al., 2017 PNAS, Appendix C, Table S2) show that for $\phi \ge 0.630$ the equilibrated 3D fluid pressure lies slightly **below** BMCSL ($Z_{\text{sim}}(0.643) = 34.0$ vs. $Z_{\text{BMCSL}} = 34.75$; $Z_{\text{sim}}(0.655) = 37.6$ vs. $Z_{\text{BMCSL}} = 38.72$). Berthier et al. (2016 PNAS; 2017 PNAS) fit this equilibrium branch with the phenomenological modified-BMCSL closure
$$Z_{\text{modBMCSL}}(\phi) = 1 + h(\phi)\bigl[Z_{\text{BMCSL}}(\phi) - 1\bigr], \qquad h(\phi) = 0.005 - \tanh\bigl[14(\phi - 0.79)\bigr],$$
which matches all eight $N=1000$ data points in Table S2 of Berthier et al. (2017 PNAS) across $\phi \in [0.598, 0.655]$ to within $\le 0.38$ (relative error $< 1.5\%$) and maps $Z_K \approx 45$ directly to $\phi_K \approx 0.680$ ($Z_{\text{modBMCSL}}(0.680) = 45.08$). In our replica and Franz–Parisi equations, we implement `modBMCSL` by scaling the contact pair correlation uniformly, $g_{\text{modBMCSL}}(D_1, D_2; \phi) = h(\phi)\,g_{\text{BMCSL}}(D_1, D_2; \phi)$, which satisfies the virial identity to $\le 1.5 \times 10^{-13}$. Because $h(\phi)$ is a phenomenological fit that turns negative above $\phi = 0.79$, we restrict `modBMCSL` to $\phi \le 0.74$ and report `modBMCSL`, analytic `BMCSL` ($c_3 = 0.50$), and analytic `PY-comp` ($c_3 = 0.75$) side by side to display EOS sensitivity explicitly.

### 2. Continuous-Polydispersity Small-Cage 1RSB Theory and Universal Shift Identity

Generalizing the Parisi–Zamponi (2010) and Biazzo et al. (2009) small-cage 1RSB molecular liquid theory to a continuous distribution $P(D)$ with species-dependent 1D positional cage variance $A(D)$ (so that pair relative gap variance between species $D, D'$ is $A(D) + A(D')$), the replicated molecular entropy per particle for $m$ replicas (omitting the fluid mixing entropy $s_{\text{mix}}^{\text{full}}$) is
$$S(m, [A]; \phi) = s_{\text{liq}}^{\text{no-mix}}(\phi) + \frac{d}{2}(m-1)\int P(D)\ln\bigl(2\pi e A(D)\bigr)\,dD + \frac{d}{2}\ln m + I(m)\iint P(D)P(D') K(D,D';\phi)\sqrt{A(D)+A(D')}\,dD\,dD',$$
where $d=3$, $s_{\text{liq}}^{\text{no-mix}}(\phi) = 1 - \ln\rho + s_{\text{ex}}(\phi)$ with $\rho = 6\phi/(\pi\langle D^3\rangle)$, the contact kernel is
$$K(D, D'; \phi) = \frac{1}{2}\rho \cdot 4\pi D_{12}^2 g(D, D'; \phi) = \frac{12\phi}{\langle D^3\rangle} D_{12}^2 g(D, D'; \phi),$$
and $I(m) = \int_{-\infty}^0 \Phi(y)^m\,dy - \int_0^\infty (1 - \Phi(y)^m)\,dy$ with $\Phi(y) = \frac{1}{2}\operatorname{erfc}(-y/\sqrt{2})$.

Stationarity $\delta S/\delta A(D) = 0$ gives the nonlinear integral equation
$$\frac{d(1-m)}{2 A(D)} = I(m) \int_{D_{\min}}^{D_{\max}} P(D') \frac{K(D, D'; \phi)}{\sqrt{A(D)+A(D')}}\,dD'.$$
Because $m$ factors out as a scalar scale, defining the $m$-independent cage profile $b(D)$ solving
$$\frac{d}{2 b(D)} = \int_{D_{\min}}^{D_{\max}} P(D') \frac{K(D, D'; \phi)}{\sqrt{b(D)+b(D')}}\,dD'$$
yields closed-form expressions at both equilibrium ($m \to 1^-$) and jamming ($m \to 0^+$, $A(D) = m\alpha(D)$):
- At $m = 1$: $I(1) = 0$, and integration by parts gives
  $$-I'(1) = -\int_{-\infty}^{\infty} \Phi(y)\ln\Phi(y)\,dy = \int_{-\infty}^{\infty} \frac{\phi(y)^2}{\Phi(y)}\,dy \equiv c_{\text{eq}} = 0.903197285569,$$
  yielding $A^{(1)}(D) = b(D)/c_{\text{eq}}^2$ and no-mix complexity $\Sigma_1^{\text{sp}}(\phi) = s_{\text{liq}}^{\text{no-mix}}(\phi) - \frac{3}{2}\int P(D)\ln\bigl(2\pi b(D)/c_{\text{eq}}^2\bigr)\,dD$.
- At $m \to 0^+$: $I(m) \sim \sqrt{\pi/(2m)}$, yielding $\alpha^{(0)}(D) = 2 b(D)/\pi$, algebraic isostaticity within the 1RSB equations,
  $$\langle z \rangle = \int P(D) z(D)\,dD = 2\iint P(D)P(D') K(D,D';\phi)\sqrt{b(D)+b(D')}\,dD\,dD' = 2d = 6$$
  (with strong species dependence $z(D_{\min}) = 4.4169$ to $z(D_{\max}) = 10.5954$ and cage-width ratio $\sqrt{b(D_{\min})/b(D_{\max})} = 2.3620$ at $\phi = 0.70$, BMCSL), and jamming complexity $\Sigma_0^{\text{sp}}(\phi) = s_{\text{liq}}^{\text{no-mix}}(\phi) - \frac{3}{2}\int P(D)\ln\bigl(4 b(D)/e\bigr)\,dD$.

**Proposition (Polydispersity-Invariant Complexity Shift within Small-Cage 1RSB).** Subtracting $\Sigma_1^{\text{sp}}(\phi)$ from $\Sigma_0^{\text{sp}}(\phi)$ cancels the species-dependent cage profile $b(D)$ identically for any positive symmetric contact kernel $K(D, D'; \phi)$:
$$\Sigma_0^{\text{sp}}(\phi) - \Sigma_1^{\text{sp}}(\phi) = \frac{3}{2}\Bigl[\ln\Bigl(\frac{\pi}{2}\Bigr) + 1 - 2\ln c_{\text{eq}}\Bigr] = 2.482816872435,$$
independent of $\phi$, $P(D)$, and the EOS closure (`modBMCSL`, `BMCSL`, or `PY-comp`). As validation, specializing our solver to $M=1$ with Carnahan–Starling ($c_3 = 0.50$) recovers Parisi & Zamponi (2010) ($\phi_K = 0.61761704$, $\phi_{\text{GCP}} = 0.68365796$), and specializing to a $M=2$ binary mixture ($r = 1.4, x = 1, \phi = 0.65$) reproduces the closed-form binary equations of Biazzo et al. (2009, Appendix) for $\delta = b_B/b_A = 2.0263331115$ and all four partial coordinations $z_{AA}, z_{AB}, z_{BA}, z_{BB}$ to $\le 1.7 \times 10^{-14}$.

**KL mixing-entropy regularization (model-dependent $\phi_K^{\text{KL}}$):** Setting $s_{\text{mix}}^{\text{res}} = 0$ (naive complete subtraction of $s_{\text{mix}}^{\text{full}}$) yields $\phi_K^{(0)} = 0.632106$ (`modBMCSL`), $0.634926$ (`BMCSL`), and $0.624843$ (`PY-comp`)—all contradicted by equilibrium swap-MC fluids up to $\phi_{\text{eq}} = 0.655$ (Berthier et al., 2016 PRL). Following Ozawa & Berthier (2017) and Ozawa, Parisi, & Berthier (2018), intra-basin diameter permutations leave a finite residual mixing entropy $s_{\text{mix}}^{\text{res}}(\phi) = \ln M_{\text{eff}}(\phi) \ge 0$, so $\Sigma_{\text{phys}}(\phi) = \Sigma_1^{\text{sp}}(\phi) + s_{\text{mix}}^{\text{res}}(\phi)$. Modeling the intra-basin diameter distribution around nominal diameter $D$ by the Gaussian-weighted prior $q(D'|D) = P(D')\exp\bigl[-(D'-D)^2/(2\sigma_D^2(D))\bigr]/Z_q(D)$ gives
$$s_{\text{mix}}^{\text{res}}(\phi) = \int P(D)\,D_{\text{KL}}\bigl(q(\cdot|D)\,\|\,P\bigr)\,dD = \int P(D)\Bigl[-\ln Z_q(D) - \mathbb{E}_{q(\cdot|D)}\frac{(D'-D)^2}{2\sigma_D^2(D)}\Bigr]\,dD.$$
Because shifting $D_i \to D_i + \delta D$ moves every contact gap by $-\delta D/2$, an isotropic 3D pair-Hessian gives diameter stiffness $k_D = \frac{1}{4}\sum_j k_{ij}$ versus single-axis positional stiffness $k_x = \frac{1}{3}\sum_j k_{ij}$, suggesting $\sigma_D^2(D) = \frac{4}{3}A^{(1)}(D)$, whereas a softer 1D single-gap variance ansatz $\sigma_D^2(D) = 4A^{(1)}(D)$ yields a smaller $s_{\text{mix}}^{\text{res}}$ (hence lower $\phi_K$). Treating $[\frac{4}{3}A, 4A]$ as a model-sensitivity bracket for $\sigma_D^2$, solving $\Sigma_1^{\text{sp}}(\phi_K) + s_{\text{mix}}^{\text{res}}(\phi_K) = 0$ yields:
- `modBMCSL`: $\phi_K^{\text{KL}} = 0.679161$ ($\sigma_D^2 = 4A$, $M_{\text{eff}}(\phi_d) = 2.74$, $M_{\text{eff}}(\phi_K) = 4.82$) to $0.691394$ ($\sigma_D^2 = \frac{4}{3}A$, $M_{\text{eff}}(\phi_d) = 4.30$, $M_{\text{eff}}(\phi_K) = 8.59$).
- `BMCSL` ($c_3 = 0.50$): $\phi_K^{\text{KL}} = 0.685286$ ($M_{\text{eff}}(\phi_K) = 5.48$) to $0.698352$ ($M_{\text{eff}}(\phi_K) = 10.43$).
- `PY-comp` ($c_3 = 0.75$): $\phi_K^{\text{KL}} = 0.672400$ ($M_{\text{eff}}(\phi_K) = 5.59$) to $0.684729$ ($M_{\text{eff}}(\phi_K) = 10.61$).

These zero-parameter model estimates overlap the simulation-extrapolated $\phi_K \approx 0.680$ ($Z_K \approx 45$, $M^* = 9.13$) of Berthier et al. (2017 PNAS) and are slightly above the generalized Frenkel–Ladd extrapolation $Z_K \approx 41.45$ ($\phi_K \approx 0.6688$ under `modBMCSL`, $M^\dagger \simeq 10\text{--}13$) of Ozawa, Parisi, & Berthier (2018).

### 3. Mixing-Entropy-Free 3D Franz–Parisi State Following and Free-Volume Tangent Estimate

To map an equilibrated parent density $\phi_{\text{eq}}$ to its compressed jamming density $\phi_j(\phi_{\text{eq}})$ without mixing-entropy ambiguity (since particle diameters remain strictly frozen during compression), we generalize the 1RSB Franz–Parisi planted state-following potential (Rainone et al., 2015) to 3D continuous polydispersity. Let $\eta \equiv 1 - (\phi_{\text{eq}}/\phi)^{1/3} \ge 0$ be the linear affine shrinkage, $A_c(D)$ the parent-to-glass-center positional variance, and $A_g(D)$ the intra-state positional variance of species $D$. Within the two-body small-cage 1RSB approximation, the Franz–Parisi free entropy per particle is
$$s_{\text{FP}}([A_g, A_c]; \eta) = \frac{d}{2}\int P(D)\Bigl[\ln A_g(D) + \frac{A_c(D)}{A_g(D)}\Bigr]\,dD + \iint P(D)P(D') K(D,D';\phi_{\text{eq}})\int_{-\infty}^{\infty} dh\,\Phi\Bigl(\frac{h}{s_c(D,D')}\Bigr)\ln\Phi\Bigl(\frac{h - \eta D_{12}}{s_g(D,D')}\Bigr)\,dD\,dD',$$
where $s_c(D,D') = \sqrt{A_c(D)+A_c(D')}$ and $s_g(D,D') = \sqrt{A_g(D)+A_g(D')}$.

1. **Equilibrium consistency ($\eta = 0$):** At $\eta = 0$ and $A_c(D) = A_g(D)$, the $\delta/\delta A_g$ condition holds identically, the $\delta/\delta A_c$ condition reduces to the equilibrium small-cage equation, and $-\phi_{\text{eq}}\,\partial s_{\text{FP}}/\partial\phi|_{\phi_{\text{eq}}} = Z_{\text{liq}}(\phi_{\text{eq}}) - 1$.
2. **Jamming limit ($A_g(D) = \varepsilon\, a(D)$, $\varepsilon \to 0^+$):** Using $\ln\Phi((h-\eta D_{12})/\sqrt{\varepsilon(a+a')}) \sim -\frac{(\eta D_{12}-h)_+^2}{2\varepsilon(a+a')}$ and $\int_0^\infty t^2\Phi(u-t)\,dt = J(u) \equiv \frac{1}{3}[(u^3+3u)\Phi(u) + (u^2+2)\phi(u)]$ with $3J(u) - uJ'(u) = 2K(u) \equiv 2[u\Phi(u) + \phi(u)]$, the $2N_q$ coupled stationarity equations for $(A_c(D), a(D), \eta_j)$ (with scale gauge $a(D_0) = 1$) are
   $$\frac{d}{2} = a(D)\int P(D') K(D,D';\phi_{\text{eq}})\frac{s_c(D,D')}{a(D)+a(D')} K(u_{DD'})\,dD',$$
   $$\frac{d}{2} = \frac{a(D)^2}{A_c(D)}\int P(D') K(D,D';\phi_{\text{eq}})\frac{s_c(D,D')^3}{(a(D)+a(D'))^2} J(u_{DD'})\,dD', \qquad u_{DD'} = \frac{\eta_j D_{12}}{s_c(D,D')},$$
   with jamming density $\phi_j^{\text{FP}}(\phi_{\text{eq}}) = \phi_{\text{eq}}/(1 - \eta_j)^3$. Multiplying the first equation by $2P(D)$ and integrating yields $\langle z \rangle = 2\iint P(D)P(D') K(D,D';\phi_{\text{eq}}) s_c(D,D') K(u_{DD'})\,dD\,dD' = 2d = 6$ for every $\phi_{\text{eq}}$ and $P(D)$ (at $\phi_{\text{eq}} = 0.680$, both `modBMCSL` and `BMCSL` give $z(D_{\min}) = 3.7030 < 4$, predicting rattler concentration in the small-sphere tail, and $z(D_{\max}) = 13.4133$).
3. **Closed-form 1RSB scalar compression index:** In the scalar equal-cage limit, dividing the two stationarity equations gives $J(u) = K(u)$, with unique positive root $a^* = 0.638833215804$ minimizing $J(a)/a$ at $\min_{a>0}[J(a)/a] = 1.247751496096$. Hence $\eta_j = [(Z_{\text{eq}}-1)\min(J/a)]^{-1}$, giving the asymptotic 1RSB compression index
   $$d_{\text{eff}}^{\text{1RSB-FP}} \equiv \lim_{Z_{\text{eq}}\to\infty} Z_{\text{eq}}\Bigl(1 - \frac{\phi_{\text{eq}}}{\phi_j^{\text{FP}}}\Bigr) = \frac{3}{\min_{a>0}[J(a)/a]} = 2.404324907151.$$
4. **Finite-pressure scalar 1RSB glass EOS and free-volume tangent estimate:** Solving the finite-pressure **scalar** 3D 1RSB Franz–Parisi equations across $\phi \in [\phi_{\text{eq}}, \phi_j)$ shows numerically (for both `modBMCSL` and `BMCSL` at $\phi_{\text{eq}} \in \{0.598, 0.643, 0.655, 0.680\}$) that $d_{\text{eff}}(\phi) \equiv Z_{\text{glass}}(\phi)(1 - \phi/\phi_j)$ increases monotonically from $2.414\text{--}2.423$ toward the Salsburg–Wood free-volume asymptote $d = 3$ (Parisi & Zamponi, 2010), and that $1/Z_{\text{glass}}(\phi) > (1-\phi/\phi_j)/3$ everywhere on $[\phi_{\text{eq}}, \phi_j)$. Evaluating the free-volume tangent relation $1/Z_{\text{glass}}(\phi_{\text{eq}}) \ge (1 - \phi_{\text{eq}}/\phi_j)/[3(1-f_r)]$ at $\phi = \phi_{\text{eq}}$ with $Z_{\text{glass}}(\phi_{\text{eq}}) = Z_{\text{liq}}(\phi_{\text{eq}})$ gives the closed-form **model-dependent free-volume tangent estimate**
   $$\phi_j^{\text{FV}}(\phi_{\text{eq}}; f_r) \equiv \frac{\phi_{\text{eq}}}{1 - \frac{3(1-f_r)}{Z_{\text{liq}}(\phi_{\text{eq}})}}.$$
   We emphasize two caveats: (i) the tangent inequality $1/Z_{\text{glass}}(\phi) \ge (1-\phi/\phi_j)/[3(1-f_r)]$ is checked **only numerically within our approximate scalar 1RSB glass EOS** (at $f_r = 0$), not proved for the true 3D hard-sphere glass; and (ii) in 3D simulations (Berthier et al., 2016 PNAS, Table 1), glasses undergo a Gardner crossover at $\phi_G(\phi_{\text{eq}}) < \phi_j(\phi_{\text{eq}})$ (e.g., $\phi_G = 0.684(1)$ vs. $\phi_j = 0.690(1)$ at $\phi_{\text{eq}} = 0.643$, and $\phi_G = 0.694(1)$ vs. $\phi_j = 0.697(1)$ at $\phi_{\text{eq}} = 0.655$), beyond which mean-field 1RSB breaks down and full-RSB modifies the glass EOS and jamming density (Rainone et al., 2015; Rainone & Urbani, 2016). Within our flat-wall scalar 1RSB expansion, the pure-$\psi^2$ replicon proxy $R_{\text{an}}(\phi)$ stays strictly below $1$ (climbing from $0.5000$ to $0.9676$), reflecting the fact that this flat-wall approximation misses the finite-pressure Gardner instability. In addition, the polydispersity-invariant shift identity defines an iso-complexity estimate $\Sigma_0^{\text{sp}}(\phi_j^{\text{iso}}) = \Sigma_1^{\text{sp}}(\phi_{\text{eq}})$, which lies close to $\phi_j^{\text{FV}}(\phi_{\text{eq}}; f_r \in [0, 0.10])$.

### 4. Quantitative J-Line Benchmarks and Model-Dependent $\phi_{\text{GCP}}$ Estimates

Table 1 summarizes our mixing-entropy-free 1RSB J-line predictions and model-dependent $\phi_{\text{GCP}}$ estimates from [verify.py](file:///workspace/submission/PC-004645/verify.py) (all verified at $\langle z \rangle = 6.000000$ within the 1RSB equations) against all seven published swap-MC J-line benchmarks:

| Parent $\phi_{\text{eq}}$ | EOS | $Z_{\text{liq}}$ | $\phi_j^{\text{FP,sp}}$ | $\phi_j^{\text{FP,eqc}}$ | $\phi_j^{\text{iso}}$ | $\phi_j^{\text{FV}}(0.10)$ | $\phi_j^{\text{FV}}(0.05)$ | $\phi_j^{\text{FV}}(0)$ | Published / Note |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| $0.59800$ | `modBMCSL` | $23.70$ | $0.66029$ | $0.66531$ | $0.68427$ | $0.67490$ | $0.67975$ | $0.68468$ | $0.670(1)$ [BCJPSZ16] |
| $0.60900$ | `modBMCSL` | $25.82$ | $0.66662$ | $0.67130$ | $0.68818$ | $0.68012$ | $0.68457$ | $0.68907$ | $0.672(1)$ [BCJPSZ16] |
| $0.61900$ | `modBMCSL` | $27.94$ | $0.67264$ | $0.67703$ | $0.69209$ | $0.68522$ | $0.68932$ | $0.69346$ | $0.677(1)$ [BCJPSZ16] |
| $0.63000$ | `modBMCSL` | $30.49$ | $0.67957$ | $0.68366$ | $0.69678$ | $0.69120$ | $0.69495$ | $0.69874$ | $0.682(1)$ [BCJPSZ16] |
| $0.63500$ | `modBMCSL` | $31.74$ | $0.68282$ | $0.68678$ | $0.69905$ | $0.69405$ | $0.69765$ | $0.70129$ | $0.68548(2)$ [OBC17 FSS] |
| $0.64300$ | `modBMCSL` | $33.83$ | $0.68815$ | $0.69192$ | $0.70286$ | $0.69876$ | $0.70215$ | $0.70556$ | $0.690(1)$ [BCJPSZ16/JY21 FSS] |
| $0.65500$ | `modBMCSL` | $37.22$ | $0.69646$ | $0.69996$ | $0.70900$ | $0.70623$ | $0.70931$ | $0.71242$ | $0.697(1)$ [BCJPSZ16/OBC17] |
| $0.66879$ ($Z_K = 41.45$) | `modBMCSL` | $41.45$ | **$0.70648$** | $0.70971$ | $0.71667$ | $0.71539$ | $0.71817$ | **$0.72097$** | OPB18 $Z_K$ extrap. |
| $0.68000$ ($\phi_K^{\text{emp}}$) | `modBMCSL` | $45.08$ | **$0.71501$** | $0.71805$ | $0.72337$ | $0.72333$ | $0.72589$ | **$0.72848$** | BCCNOY17 $\phi_K \approx 0.68$ |
| $0.67916$ ($\phi_K^{\text{KL},4A}$) | `modBMCSL` | $44.80$ | **$0.71436$** | $0.71741$ | $0.72286$ | $0.72272$ | $0.72530$ | **$0.72790$** | Self-cons. $\sigma_D^2 = 4A$ |
| $0.69139$ ($\phi_K^{\text{KL},4A/3}$) | `modBMCSL` | $48.81$ | **$0.72409$** | $0.72696$ | $0.73061$ | $0.73188$ | $0.73427$ | **$0.73667$** | Self-cons. $\sigma_D^2 = 4A/3$ |
| $0.68000$ ($\phi_K^{\text{emp}}$) | `BMCSL` ($0.50$) | $49.06$ | **$0.71202$** | $0.71479$ | $0.72394$ | $0.71960$ | $0.72194$ | **$0.72429$** | Analytic BMCSL at $0.68$ |
| $0.68529$ ($\phi_K^{\text{KL},4A}$) | `BMCSL` ($0.50$) | $51.69$ | **$0.71582$** | $0.71847$ | $0.72702$ | $0.72305$ | $0.72527$ | **$0.72751$** | Self-cons. $\sigma_D^2 = 4A$ |
| $0.69835$ ($\phi_K^{\text{KL},4A/3}$) | `BMCSL` ($0.50$) | $59.02$ | **$0.72539$** | $0.72778$ | $0.73499$ | $0.73183$ | $0.73379$ | **$0.73575$** | Self-cons. $\sigma_D^2 = 4A/3$ |
| $0.68000$ ($\phi_K^{\text{emp}}$) | `PY-comp` ($0.75$) | $57.26$ | **$0.70706$** | $0.70958$ | $0.71680$ | $0.71365$ | $0.71562$ | **$0.71760$** | Analytic PY-c at $0.68$ |
| $0.67240$ ($\phi_K^{\text{KL},4A}$) | `PY-comp` ($0.75$) | $52.96$ | **$0.70146$** | $0.70414$ | $0.71213$ | $0.70852$ | $0.71064$ | **$0.71277$** | Self-cons. $\sigma_D^2 = 4A$ |
| $0.68473$ ($\phi_K^{\text{KL},4A/3}$) | `PY-comp` ($0.75$) | $60.16$ | **$0.71059$** | $0.71301$ | $0.71978$ | $0.71690$ | $0.71878$ | **$0.72067$** | Self-cons. $\sigma_D^2 = 4A/3$ |

Every published simulation benchmark on $\phi_{\text{eq}} \in [0.598, 0.655]$ lies between $\phi_j^{\text{FP,sp}}$ and $\phi_j^{\text{FV}}(0)$ under `modBMCSL` and `BMCSL`, and within $\le 0.005$ of $\phi_j^{\text{FP,eqc}}$. Notably, however, on $[0.609, 0.655]$ the 1RSB Franz–Parisi curve has slope $d\phi_j^{\text{FP,sp}}/d\phi_{\text{eq}} = 0.649$, slightly steeper than the simulation slope $0.543$ from Berthier et al. (2016 PNAS) and the linear fit slope $0.510$ of Jin & Yoshino (2021). This systematic slope difference underscores that 1RSB state-following is an approximate model (omitting full-RSB / Gardner and finite-dimensional effects), and explains why linear extrapolation of the simulated J-line ($\varphi_{\text{IJ}} = 0.51\,\varphi_{\text{eq}} + 0.36$) yields slightly lower values ($0.7011$ at $\phi_K = 0.6688$, $0.7068$ at $\phi_K = 0.680$, $0.7126$ at $\phi_K = 0.6914$) than the 1RSB estimates.

### 5. Side Remark on the Unrestricted Equilibrium Model: $\text{AlB}_2$ / FCC Coexistence and Local Simplex Ceiling

As a side remark about the **unrestricted** equilibrium hard-sphere model (i.e., without PC-004645's restriction to the homogeneous amorphous branch), consider the hexagonal $\text{AlB}_2$ crystal (primitive vectors $\mathbf{v}_1 = (a,0,0)$, $\mathbf{v}_2 = (a/2, \frac{\sqrt{3}}{2}a, 0)$, $\mathbf{v}_3 = (0,0,c)$) with one large sphere of diameter $D_L$ at $(0,0,0)$ and two small spheres of diameter $D_S = \gamma D_L$ at $(\frac{1}{3}, \frac{1}{3}, \frac{1}{2})$ and $(\frac{2}{3}, \frac{2}{3}, \frac{1}{2})$. Non-overlap requires $a \ge \max(1, \sqrt{3}\gamma) D_L$, $c \ge D_L$, and $\frac{a^2}{3} + \frac{c^2}{4} \ge \frac{(1+\gamma)^2}{4} D_L^2$. The simultaneous triple-contact condition $a = c = D_L$ with $L$–$S$ contact yields the unique global maximum of $\phi_{\text{AlB}_2}(\gamma)$:
$$\gamma^* = \sqrt{\frac{7}{3}} - 1 = 0.5275252317 \in (0.45, 1), \qquad \phi_{\text{AlB}_2}^* = \frac{\pi\bigl(1 + 2(\sqrt{7/3}-1)^3\bigr)}{3\sqrt{3}} = 0.7821117798 > \phi_{\text{FCC}} = \frac{\pi}{3\sqrt{2}} = 0.7404804897,$$
with $\phi_{\text{AlB}_2}(\gamma) > \phi_{\text{FCC}}$ throughout $\gamma \in [0.48256216, 0.62338737]$. For $P(D) = C D^{-3}$ on $[D_{\min}, D_{\min}/0.45]$, pairing spheres at ratio $\gamma = D_S/D_L$ gives the differential small-to-large number-density ratio $P(\gamma D_L)\gamma / P(D_L) = \gamma^{-2}$, which equals $(\gamma^*)^{-2} = 3.593466 > 2$ at $\gamma^*$ (exceeding $\text{AlB}_2$'s $2:1$ stoichiometry).

In the thermodynamic limit $N \to \infty$, co-monotone pairing of the top quantile band $u_L(t) = 1 - f_L + t$ ($t \in [0, f_L]$) in $1:2$ stoichiometry with the bottom quantile band $u_S(t) = 2t$ into local $\text{AlB}_2$ domains, with the middle band $u \in [2f_L, 1-f_L]$ packed into fractionated FCC domains, achieves a unique optimal fixed-composition coexistence density at $f_L^* = 0.18265445$ ($D_L \in [1.228695, 1.611111]$, $D_S \in [0.725000, 0.861226]$, $\gamma \in [0.534557, 0.590055]$, $\text{AlB}_2$ volume share $58.5301\%$):
$$\phi_{\text{cryst}}^{\text{AlB}_2 + \text{FCC}} = 0.7618426824 > \phi_{\text{FCC}} = 0.7404804897.$$
Asymptotically as $N \to \infty$, partitioning $N$ spheres into $K(N) \sim N^{1/4}$ macroscopic crystal grains (each of linear size $\ell \sim (N/K)^{1/3} \sim N^{1/4}$) placed inside a single periodic box with $O(D_{\max})$ inter-grain buffers makes both the diameter-binning padding loss $O(1/K) = O(N^{-1/4})$ and the inter-grain interfacial volume fraction $O(D_{\max}/\ell) = O(N^{-1/4})$ vanish simultaneously, confirming that $\phi_{\text{cryst}}^{\text{AlB}_2 + \text{FCC}}$ is attained in the thermodynamic limit of single-box periodic packings. (We withdraw the earlier $N=900$ certificate because summing separate small subcell volumes does not verify a single periodic 900-sphere box, and at $N=900$ finite-size binning and interface overhead are non-negligible.) This crystalline coexistence explains the partial $\text{AlB}_2$ crystallization observed at $\phi = 0.648$ by Coslovich, Ozawa, & Berthier (2018) in unrestricted swap-MC runs and illustrates why PC-004645 explicitly restricts preparation to the homogeneous amorphous branch; it does **not** answer (Q1) for the restricted branch.

Finally, for purely local geometric context, maximizing the volume fraction of four mutually tangent spheres with radii in $[0.45, 1]$ inside the tetrahedron spanned by their centers via the van Oosterom–Strackee solid-angle formula yields $\delta_{\max}^{\text{simplex}}(0.45) = 0.8053755149$ at $(1, 1, 0.45, 0.45)$, compared to Rogers' monodisperse simplex value $0.7796355700$. This is strictly a local-simplex geometric ceiling, not a proved global 3D packing bound for unequal spheres.

## Verification

The self-contained verification script [verify.py](file:///workspace/submission/PC-004645/verify.py) uses only the Python 3 standard library, `numpy`, and `scipy` (no network), runs deterministically in **12.80 s**, exits with code `0`, and checks all equations, benchmarks, and microscopic consistency tests with assertions:

1. **Moments & liquid EOS validation (`[1]`):** Verifies closed-form moments ($D_{\min}, D_{\max}, \langle D^2\rangle, \Delta, \langle D^3\rangle, O_1, O_2$), virial-quadrature and thermodynamic-integration consistency across `PY-virial`, `modBMCSL`, `BMCSL`, and `PY-comp` to $\le 1.9 \times 10^{-13}$, and direct agreement of `modBMCSL` with all eight $N=1000$ swap-MC equilibrium pressures in Table S2 of Berthier et al. (2017 PNAS) to $\le 0.38$ (confirming $Z_{\text{sim}} < Z_{\text{BMCSL}}$ for $\phi \ge 0.630$).
2. **Universal 1RSB constants & $M=1, 2$ benchmarks (`[2]`):** Verifies $c_{\text{eq}} = 0.903197285569$ (IBP diff $1.1 \times 10^{-15}$), $a^* = 0.638833215804$, $d_{\text{eff}}^{\text{1RSB-FP}} = 2.404324907151$, $\Sigma_0 - \Sigma_1 = 2.482816872435$, monodisperse CS recovery of Parisi & Zamponi (2010) ($\phi_K = 0.61761704$, $\phi_{\text{GCP}} = 0.68365796$), and binary mixture ($r=1.4, x=1, \phi=0.65$) recovery of Biazzo et al. (2009) ($\delta = 2.0263331115$, partial coordination diff $\le 1.7 \times 10^{-14}$, $\langle z \rangle = 6$).
3. **Continuous small-cage 1RSB & KL regularization (`[3]`):** Verifies algebraic isostaticity $\langle z \rangle = 6.000000000000$, species profile $z(D_{\min}) = 4.4169$ to $z(D_{\max}) = 10.5954$, polydispersity-invariant shift $\Sigma_0^{\text{sp}} - \Sigma_1^{\text{sp}} = 2.482816872435$ for both `BMCSL` and `modBMCSL` (diff $8.9 \times 10^{-16}$), naive-subtraction failure ($\phi_K^{(0)} < 0.655$), and KL-regularized $\phi_K^{\text{KL}}$ across all four EOS closures.
4. **Franz–Parisi J-line & finite-pressure scalar glass EOS (`[4]`–`[5]`):** Solves the $2N_q = 96$ coupled species-dependent jamming equations across all 7 published parent densities and putative $\phi_K$ values ($\langle z \rangle = 6.000000$), compares the 1RSB slope ($0.649$) against the simulated slope ($0.543$), computes the empirical linear J-line extrapolation, and checks the Salsburg–Wood tangent inequality numerically along the approximate scalar 1RSB glass EOS for both `modBMCSL` and `BMCSL`.
5. **Unrestricted-model crystal geometry & simplex ceiling (`[6]`):** Checks all pairwise distances across all 27 periodic images in one single $3\times 3\times 3$ periodic FCC box ($N=108$, $\phi_{\text{FCC}} = 0.7404804897$, $\min r_{ij}/D_{ij} = 1.000000000000000$) and one single $3\times 3\times 3$ periodic $\text{AlB}_2^*$ box ($N=81$, $\phi_{\text{AlB}_2}^* = 0.7821117798$, $\min r_{ij}/D_{ij} = 1.000000000000000$), computes the continuum $N \to \infty$ fixed-$P(D)$ $\text{AlB}_2$ + FCC coexistence density ($0.7618426824$), and computes the 4-sphere tangent simplex ceilings ($0.7796355700$ monodisperse, $0.8053755149$ at $\alpha = 0.45$).
6. **Direct small-$N$ 3D microscopic consistency check (`[7]`):** Runs pure-`numpy`/`scipy` 3D Swap MC and L-BFGS-B harmonic jamming on $N = 64$ quantile spheres from $P(D) \propto D^{-3}, \alpha = 0.45$ at $\phi_{\text{eq}} \in \{0.450, 0.550\}$, checking moderate-density EOS agreement, Maxwell isostaticity on the non-rattler backbone ($\max|z_{\text{nr}} - (6 - 4/N_{\text{nr}})| = 0.0000$), strictly increasing coordination across diameter quartiles, and rattler concentration in the smallest-diameter quartile.

Execution output of `python3 /workspace/submission/PC-004645/verify.py` (exit code `0`):

```text
==============================================================================
PC-004645 VERIFICATION: 3D Hard Spheres, P(D) ~ D^{-3} on [D_min, D_min/0.45]
==============================================================================

[1] Model Moments & Continuous Liquid EOS Closures (alpha = 0.45, <D> = 1)
  D_min = 0.7250000000, D_max = 1.6111111111 (exact 29/18)
  <D^2> = 1.0525783268, polydispersity Delta = 0.2292996442 (alpha=0.4492 -> 0.229805)
  <D^3> = 1.1680555556 (exact 841/720)
  BMCSL ratios: O1 = 0.9011372120, O2 = 0.8547444145
  PY-virial (c3=0.00): Z(0.643)=24.7587, Z(0.655)=27.0183, Z(0.680)=32.6565, |Z_cl-Z_q|=1.0e-13, |s_cl-s_num|=0.0e+00
  modBMCSL (emp fit): Z(0.643)=33.8327, Z(0.655)=37.2223, Z(0.680)=45.0770, |Z_cl-Z_q|=1.5e-13, |s_cl-s_num|=0.0e+00
  BMCSL     (c3=0.50): Z(0.643)=34.7471, Z(0.655)=38.7169, Z(0.680)=49.0602, |Z_cl-Z_q|=1.6e-13, |s_cl-s_num|=0.0e+00
  PY-comp   (c3=0.75): Z(0.643)=39.7413, Z(0.655)=44.5662, Z(0.680)=57.2621, |Z_cl-Z_q|=1.9e-13, |s_cl-s_num|=1.8e-15
  vs BCCNOY17 Table S2 (N=1000, phi in [0.598, 0.655]): max|Z_modBMCSL - Z_sim| = 0.38, max|Z_BMCSL - Z_sim| = 1.12 (Z_sim < Z_BMCSL for phi >= 0.630)

[2] Universal 1RSB Constants, Monodisperse & Binary Benchmarks
  c_eq = int phi^2/Phi = -int Phi ln Phi = 0.903197285569 (IBP diff=1.1e-15)
  a* (unique root J(a)=K(a))             = 0.638833215804
  min_{a>0} [J(a)/a]                    = 1.247751496096
  d_eff^(1RSB-FP) = 3 / min[J(a)/a]      = 2.404324907151
  Universal shift Sigma_0 - Sigma_1      = 2.482816872435
  Monodisperse CS recovery (PZ10): phi_K = 0.61761704, phi_GCP = 0.68365796
  Binary r=1.4, x=1 recovery (BCPZ09): delta = 2.0263331115 (diff=0.0e+00), max|dz|=1.7e-14, <z>=6.000000000000

[3] Continuous-Polydispersity Small-Cage 1RSB & KL Mixing Regularization
  BMCSL species profile at phi=0.70: <z> = 6.000000000000, z(D_min)=4.4169, z(D_max)=10.5954, sqrt(b_min/b_max)=2.3620
  Polydispersity-invariant shift check: BMCSL diff=8.9e-16, modBMCSL diff=8.9e-16
  modBMCSL : naive phi_K^(0)=0.632106, phi_GCP^(0)=0.697724 | KL(4A) phi_K=0.679161 (M_d=2.74, M_K=4.82) | KL(4A/3) phi_K=0.691394 (M_d=4.30, M_K=8.59)
  BMCSL    : naive phi_K^(0)=0.634926, phi_GCP^(0)=0.700904 | KL(4A) phi_K=0.685286 (M_d=2.74, M_K=5.48) | KL(4A/3) phi_K=0.698352 (M_d=4.31, M_K=10.43)
  PY-comp  : naive phi_K^(0)=0.624843, phi_GCP^(0)=0.686855 | KL(4A) phi_K=0.672400 (M_d=3.00, M_K=5.59) | KL(4A/3) phi_K=0.684729 (M_d=4.74, M_K=10.61)
  PY-virial: naive phi_K^(0)=0.657380, phi_GCP^(0)=0.739819 | KL(4A) phi_K=0.717238 (M_d=2.24, M_K=4.84) | KL(4A/3) phi_K=0.733661 (M_d=3.44, M_K=9.15)
  Published Z_K -> phi_K (modBMCSL): OPB18 (Z_K=41.45) -> 0.66879; BCCNOY17 (Z_K=45.0) -> 0.67977

[4] Model-Dependent 3D Franz-Parisi J-Line, Iso-Complexity & Free-Volume Estimates
  --- modBMCSL ---
    BCJPSZ16=0.598 (0.59800, Z=23.70): FP_sp=0.66029 | FP_eqc=0.66531 | Iso=0.68427 | FV(0.10)=0.67490 | FV(0.05)=0.67975 | FV(0)=0.68468 | sim 0.670(1)
    BCJPSZ16=0.609 (0.60900, Z=25.82): FP_sp=0.66662 | FP_eqc=0.67130 | Iso=0.68818 | FV(0.10)=0.68012 | FV(0.05)=0.68457 | FV(0)=0.68907 | sim 0.672(1)
    BCJPSZ16=0.619 (0.61900, Z=27.94): FP_sp=0.67264 | FP_eqc=0.67703 | Iso=0.69209 | FV(0.10)=0.68522 | FV(0.05)=0.68932 | FV(0)=0.69346 | sim 0.677(1)
    BCJPSZ16=0.630 (0.63000, Z=30.49): FP_sp=0.67957 | FP_eqc=0.68366 | Iso=0.69678 | FV(0.10)=0.69120 | FV(0.05)=0.69495 | FV(0)=0.69874 | sim 0.682(1)
    OBC17_FSS=.635 (0.63500, Z=31.74): FP_sp=0.68282 | FP_eqc=0.68678 | Iso=0.69905 | FV(0.10)=0.69405 | FV(0.05)=0.69765 | FV(0)=0.70129 | FSS 0.68548(2)
    JY21_FSS=0.643 (0.64300, Z=33.83): FP_sp=0.68815 | FP_eqc=0.69192 | Iso=0.70286 | FV(0.10)=0.69876 | FV(0.05)=0.70215 | FV(0)=0.70556 | FSS 0.690(1)
    max_sim=0.655  (0.65500, Z=37.22): FP_sp=0.69646 | FP_eqc=0.69996 | Iso=0.70900 | FV(0.10)=0.70623 | FV(0.05)=0.70931 | FV(0)=0.71242 | sim 0.697(1)/0.695
    OPB18_ZK=41.45 (0.66879, Z=41.45): FP_sp=0.70648 | FP_eqc=0.70971 | Iso=0.71667 | FV(0.10)=0.71539 | FV(0.05)=0.71817 | FV(0)=0.72097 | OPB18 extrap
    BCC17_phiK=.68 (0.68000, Z=45.08): FP_sp=0.71501 | FP_eqc=0.71805 | Iso=0.72337 | FV(0.10)=0.72333 | FV(0.05)=0.72589 | FV(0)=0.72848 | BCCNOY17 extrap
      [Species FP z(D) at phi_eq=0.680 (modBMCSL): z(D_min)=3.7030, z(D_max)=13.4133, <z>=6.000000]
    KL4_phiK       (0.67916, Z=44.80): FP_sp=0.71436 | FP_eqc=0.71741 | Iso=0.72286 | FV(0.10)=0.72272 | FV(0.05)=0.72530 | FV(0)=0.72790 | KL(4A) self-cons
    KL43_phiK      (0.69139, Z=48.81): FP_sp=0.72409 | FP_eqc=0.72696 | Iso=0.73061 | FV(0.10)=0.73188 | FV(0.05)=0.73427 | FV(0)=0.73667 | KL(4A/3) self-cons
    [Slope check on [0.609, 0.655]: d(phi_j)/d(phi_eq) 1RSB FP_sp = 0.649 vs BCJPSZ16 sim = 0.543, JY21 fit = 0.510]
  --- BMCSL ---
    BCJPSZ16=0.598 (0.59800, Z=23.79): FP_sp=0.66001 | FP_eqc=0.66501 | Iso=0.68668 | FV(0.10)=0.67455 | FV(0.05)=0.67938 | FV(0)=0.68428 | sim 0.670(1)
    BCJPSZ16=0.609 (0.60900, Z=26.01): FP_sp=0.66616 | FP_eqc=0.67080 | Iso=0.69047 | FV(0.10)=0.67955 | FV(0.05)=0.68395 | FV(0)=0.68841 | sim 0.672(1)
    BCJPSZ16=0.619 (0.61900, Z=28.25): FP_sp=0.67199 | FP_eqc=0.67632 | Iso=0.69424 | FV(0.10)=0.68441 | FV(0.05)=0.68845 | FV(0)=0.69254 | sim 0.677(1)
    BCJPSZ16=0.630 (0.63000, Z=31.02): FP_sp=0.67866 | FP_eqc=0.68268 | Iso=0.69876 | FV(0.10)=0.69007 | FV(0.05)=0.69375 | FV(0)=0.69746 | sim 0.682(1)
    OBC17_FSS=.635 (0.63500, Z=32.39): FP_sp=0.68178 | FP_eqc=0.68565 | Iso=0.70094 | FV(0.10)=0.69275 | FV(0.05)=0.69627 | FV(0)=0.69982 | FSS 0.68548(2)
    JY21_FSS=0.643 (0.64300, Z=34.75): FP_sp=0.68687 | FP_eqc=0.69053 | Iso=0.70458 | FV(0.10)=0.69717 | FV(0.05)=0.70045 | FV(0)=0.70376 | FSS 0.690(1)
    max_sim=0.655  (0.65500, Z=38.72): FP_sp=0.69475 | FP_eqc=0.69810 | Iso=0.71041 | FV(0.10)=0.70410 | FV(0.05)=0.70705 | FV(0)=0.71002 | sim 0.697(1)/0.695
    BCC17_phiK=.68 (0.68000, Z=49.06): FP_sp=0.71202 | FP_eqc=0.71479 | Iso=0.72394 | FV(0.10)=0.71960 | FV(0.05)=0.72194 | FV(0)=0.72429 | BCCNOY17 extrap
      [Species FP z(D) at phi_eq=0.680 (BMCSL): z(D_min)=3.7030, z(D_max)=13.4133, <z>=6.000000]
    KL4_phiK       (0.68529, Z=51.69): FP_sp=0.71582 | FP_eqc=0.71847 | Iso=0.72702 | FV(0.10)=0.72305 | FV(0.05)=0.72527 | FV(0)=0.72751 | KL(4A) self-cons
    KL43_phiK      (0.69835, Z=59.02): FP_sp=0.72539 | FP_eqc=0.72778 | Iso=0.73499 | FV(0.10)=0.73183 | FV(0.05)=0.73379 | FV(0)=0.73575 | KL(4A/3) self-cons
  --- PY-comp ---
    BCJPSZ16=0.598 (0.59800, Z=26.61): FP_sp=0.65250 | FP_eqc=0.65717 | Iso=0.67578 | FV(0.10)=0.66554 | FV(0.05)=0.66974 | FV(0)=0.67400 | sim 0.670(1)
    BCJPSZ16=0.609 (0.60900, Z=29.24): FP_sp=0.65899 | FP_eqc=0.66332 | Iso=0.68003 | FV(0.10)=0.67096 | FV(0.05)=0.67478 | FV(0)=0.67864 | sim 0.672(1)
    BCJPSZ16=0.619 (0.61900, Z=31.92): FP_sp=0.66514 | FP_eqc=0.66917 | Iso=0.68424 | FV(0.10)=0.67620 | FV(0.05)=0.67969 | FV(0)=0.68322 | sim 0.677(1)
    BCJPSZ16=0.630 (0.63000, Z=35.24): FP_sp=0.67215 | FP_eqc=0.67587 | Iso=0.68925 | FV(0.10)=0.68228 | FV(0.05)=0.68544 | FV(0)=0.68863 | sim 0.682(1)
    OBC17_FSS=.635 (0.63500, Z=36.89): FP_sp=0.67543 | FP_eqc=0.67901 | Iso=0.69166 | FV(0.10)=0.68515 | FV(0.05)=0.68817 | FV(0)=0.69121 | FSS 0.68548(2)
    JY21_FSS=0.643 (0.64300, Z=39.74): FP_sp=0.68077 | FP_eqc=0.68415 | Iso=0.69568 | FV(0.10)=0.68987 | FV(0.05)=0.69267 | FV(0)=0.69550 | FSS 0.690(1)
    max_sim=0.655  (0.65500, Z=44.57): FP_sp=0.68902 | FP_eqc=0.69210 | Iso=0.70208 | FV(0.10)=0.69724 | FV(0.05)=0.69975 | FV(0)=0.70227 | sim 0.697(1)/0.695
    BCC17_phiK=.68 (0.68000, Z=57.26): FP_sp=0.70706 | FP_eqc=0.70958 | Iso=0.71680 | FV(0.10)=0.71365 | FV(0.05)=0.71562 | FV(0)=0.71760 | BCCNOY17 extrap
    KL4_phiK       (0.67240, Z=52.96): FP_sp=0.70146 | FP_eqc=0.70414 | Iso=0.71213 | FV(0.10)=0.70852 | FV(0.05)=0.71064 | FV(0)=0.71277 | KL(4A) self-cons
    KL43_phiK      (0.68473, Z=60.16): FP_sp=0.71059 | FP_eqc=0.71301 | Iso=0.71978 | FV(0.10)=0.71690 | FV(0.05)=0.71878 | FV(0)=0.72067 | KL(4A/3) self-cons
  Empirical linear J-line extrapolation (JY21: 0.51*phi_eq + 0.36): at 0.66879 -> 0.70108, at 0.680 -> 0.70680, at 0.69139 -> 0.71261

[5] Finite-Pressure Scalar 1RSB Glass EOS & Numerical SW Tangent Check
  modBMCSL phi_eq=0.598 -> phi_j=0.666099: Z_g(0)=23.6968==Z_eq, d_eff: 2.4227->2.9164, min(1/Z-tan)=2.10e-06>0, R_an: 0.5000->0.9676<1
  modBMCSL phi_eq=0.643 -> phi_j=0.692482: Z_g(0)=33.8327==Z_eq, d_eff: 2.4176->2.9164, min(1/Z-tan)=1.43e-06>0, R_an: 0.5000->0.9676<1
  modBMCSL phi_eq=0.655 -> phi_j=0.700474: Z_g(0)=37.2223==Z_eq, d_eff: 2.4164->2.9164, min(1/Z-tan)=1.30e-06>0, R_an: 0.5000->0.9676<1
  modBMCSL phi_eq=0.680 -> phi_j=0.718484: Z_g(0)=45.0770==Z_eq, d_eff: 2.4144->2.9164, min(1/Z-tan)=1.06e-06>0, R_an: 0.5000->0.9676<1
  BMCSL    phi_eq=0.598 -> phi_j=0.665792: Z_g(0)=23.7927==Z_eq, d_eff: 2.4226->2.9164, min(1/Z-tan)=2.09e-06>0, R_an: 0.5000->0.9676<1
  BMCSL    phi_eq=0.643 -> phi_j=0.691076: Z_g(0)=34.7471==Z_eq, d_eff: 2.4172->2.9164, min(1/Z-tan)=1.39e-06>0, R_an: 0.5000->0.9676<1
  BMCSL    phi_eq=0.655 -> phi_j=0.698593: Z_g(0)=38.7169==Z_eq, d_eff: 2.4160->2.9164, min(1/Z-tan)=1.24e-06>0, R_an: 0.5000->0.9676<1
  BMCSL    phi_eq=0.680 -> phi_j=0.715186: Z_g(0)=49.0602==Z_eq, d_eff: 2.4137->2.9164, min(1/Z-tan)=9.72e-07>0, R_an: 0.5000->0.9676<1

[6] Side Remark (Unrestricted Model): AlB2/FCC Bulk Geometry & Local Simplex Ceiling
  Single 3x3x3 FCC cell (N=108)          = 0.7404804897, min(r/D) = 1.000000000000000
  gamma* = sqrt(7/3) - 1                 = 0.5275252317 (> alpha = 0.45)
  Single 3x3x3 AlB2* cell (N=81)         = 0.7821117798, min(r/D) = 1.000000000000000
  AlB2 beats FCC on gamma in [0.48256216, 0.62338737]; (gamma*)^-2 = 3.593466 > 2
  N->inf fixed-P(D) AlB2+FCC coexistence = 0.7618426824 > phi_FCC
    f_L = 0.18265445, D_S in [0.725000, 0.861226], D_L in [1.228695, 1.611111]
    gamma in [0.534557, 0.590055], AlB2 sphere-volume share = 0.585301
  Avoided-Kauzmann BMCSL FV(0) crossings: phi_FCC at phi_eq=0.70559, phi_AlB2+FCC at phi_eq=0.73636
  4-sphere tangent simplex (mono Rogers) = 0.7796355700
  4-sphere tangent simplex (alpha=0.45)  = 0.8053755149 at (1, 1, 0.45, 0.45)

[7] Direct Pure-NumPy/SciPy 3D Microscopic Check (N = 64, exact P(D) ~ D^{-3}, alpha = 0.45)
  phi_eq=0.450: Z_MC=8.84+/-0.32 (BMCSL=8.49) | phi_j(N=64)=0.64350+/-0.00228 | max|z_nr-z_Max|=0.0000 | fr=0.068
    z(D) quartiles = [3.56, 5.04, 5.58, 7.94] (strictly increasing), fr(D) quartiles = [0.208, 0.021, 0.042, 0.0]
  phi_eq=0.550: Z_MC=17.12+/-0.75 (BMCSL=16.52) | phi_j(N=64)=0.64645+/-0.00366 | max|z_nr-z_Max|=0.0000 | fr=0.073
    z(D) quartiles = [3.85, 4.21, 5.9, 8.04] (strictly increasing), fr(D) quartiles = [0.167, 0.125, 0.0, 0.0]
  Direct 3D microscopic check completed in 11.24s.

==============================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: 12.80s
==============================================================================
```

## Sources

Every source listed below was downloaded and opened directly in full text (arXiv source `.tex` or GitHub API issue JSON):

1. D. Pan, Y. Wang, H. Yoshino, J. Zhang, and Y. Jin, *"A review on shear jamming"*, *Physics Reports* **1038**, 1–18 (2023), <https://arxiv.org/abs/2306.13416>, DOI: `10.1016/j.physrep.2023.10.002` (posed source; Sec. II).
2. Y. Jin and H. Yoshino, *"A jamming plane of sphere packings"*, *PNAS* **118** (14), e2021794118 (2021), <https://arxiv.org/abs/2003.10814>, DOI: `10.1073/pnas.2021794118` (progress source; Main text Jamming-plane item (ii), Table 1, SI Table S1 & Fig. S9).
3. L. Berthier, D. Coslovich, A. Ninarello, and M. Ozawa, *"Equilibrium sampling of hard spheres up to the jamming density and beyond"*, *Phys. Rev. Lett.* **116**, 238002 (2016), <https://arxiv.org/abs/1511.06182>, DOI: `10.1103/PhysRevLett.116.238002`.
4. L. Berthier, P. Charbonneau, Y. Jin, G. Parisi, B. Seoane, and F. Zamponi, *"Growing timescales and lengthscales characterizing vibrations of amorphous solids"*, *PNAS* **113** (30), 8397–8401 (2016), <https://arxiv.org/abs/1511.04201>, DOI: `10.1073/pnas.1607730113`.
5. M. Ozawa, L. Berthier, and D. Coslovich, *"Exploring the jamming transition over a wide range of critical densities"*, *SciPost Phys.* **3**, 027 (2017), <https://arxiv.org/abs/1705.10156>, DOI: `10.21468/SciPostPhys.3.4.027`.
6. L. Berthier, P. Charbonneau, D. Coslovich, A. Ninarello, M. Ozawa, and S. Yaida, *"Configurational entropy measurements in extremely supercooled liquids that break the glass ceiling"*, *PNAS* **114** (43), 11356–11361 (2017), <https://arxiv.org/abs/1704.08257>, DOI: `10.1073/pnas.1706860114`.
7. M. Ozawa and L. Berthier, *"Does the configurational entropy of polydisperse particles exist?"*, *J. Chem. Phys.* **146**, 014502 (2017), <https://arxiv.org/abs/1609.07979>, DOI: `10.1063/1.4972525`.
8. M. Ozawa, G. Parisi, and L. Berthier, *"Configurational entropy of polydisperse supercooled liquids"*, *J. Chem. Phys.* **149**, 154501 (2018), <https://arxiv.org/abs/1805.06017>, DOI: `10.1063/1.5040975`.
9. L. Berthier, M. Ozawa, and C. Scalliet, *"Perspective: Configurational entropy of glass-forming liquids"*, *J. Chem. Phys.* **150**, 160902 (2019), <https://arxiv.org/abs/1902.07679>, DOI: `10.1063/1.5091961`.
10. D. Coslovich, M. Ozawa, and L. Berthier, *"Local order and crystallization of dense polydisperse hard spheres"*, *J. Phys.: Condens. Matter* **30**, 144004 (2018), <https://arxiv.org/abs/1801.09638>, DOI: `10.1088/1361-648X/aab0c9`.
11. G. Parisi and F. Zamponi, *"Mean-field theory of hard sphere glasses and jamming"*, *Rev. Mod. Phys.* **82**, 789–845 (2010), <https://arxiv.org/abs/0802.2180>, DOI: `10.1103/RevModPhys.82.789`.
12. I. Biazzo, F. Caltagirone, G. Parisi, and F. Zamponi, *"Theory of Amorphous Packings of Binary Mixtures of Hard Spheres"*, *Phys. Rev. Lett.* **102**, 195701 (2009), <https://arxiv.org/abs/0903.5099>, DOI: `10.1103/PhysRevLett.102.195701`.
13. C. Rainone, P. Urbani, H. Yoshino, and F. Zamponi, *"Following the Evolution of Hard Sphere Glasses in Infinite Dimensions under External Perturbations: Compression and Shear Strain"*, *Phys. Rev. Lett.* **114**, 015701 (2015), <https://arxiv.org/abs/1411.0826>, DOI: `10.1103/PhysRevLett.114.015701`.
14. C. Rainone and P. Urbani, *"Following the evolution of glassy states under external perturbations: the full replica symmetry breaking solution"*, *J. Stat. Mech.* **2016**, 053302 (2016), <https://arxiv.org/abs/1512.00341>, DOI: `10.1088/1742-5468/2016/05/053302`.
15. M. Ozawa, T. Kuroiwa, A. Ikeda, and K. Miyazaki, *"Jamming Transition and Inherent Structures of Hard Spheres and Disks"*, *Phys. Rev. Lett.* **109**, 205701 (2012), <https://arxiv.org/abs/1207.6925>.
16. A. B. Hopkins, F. H. Stillinger, and S. Torquato, *"Densest binary sphere packings"*, *Phys. Rev. E* **85**, 021130 (2012), <https://arxiv.org/abs/1111.4917>, DOI: `10.1103/PhysRevE.85.021130`.
17. D. de Laat, F. M. de Oliveira Filho, and F. Vallentin, *"Upper bounds for packings of spheres of several radii"*, *Forum of Mathematics, Sigma* **2**, e23 (2014), <https://arxiv.org/abs/1206.2608>, DOI: `10.1017/fms.2014.24`.
18. P. K. Bommineni, N. R. Varela-Rosales, M. Klement, and M. Engel, *"Complex Crystals from Size-disperse Spheres"*, *Phys. Rev. Lett.* **122**, 128005 (2019), <https://arxiv.org/abs/1811.00061>, DOI: `10.1103/PhysRevLett.122.128005`.
19. C. Anzivino, M. Casiulis, T. Zhang, A. S. Moussa, S. Martiniani, and A. Zaccone, *"Estimating random close packing in polydisperse and bidisperse hard spheres via an equilibrium model of crowding"*, *J. Chem. Phys.* **158**, 044901 (2023), <https://arxiv.org/abs/2301.09599>, DOI: `10.1063/5.0137111`.
20. H. Kim and A. Ikeda, *"A replica theory for the dynamic glass transition of hard spheres with continuous polydispersity"*, <https://arxiv.org/abs/2405.07416> (2024).
21. OpenRSI Physics Commons Issue #7327 (accepted partial result for PC-4645): <https://github.com/OpenRSI-Foundation/physics-commons/issues/7327>.

## Comparison with known results

- **Prior Physics Commons submissions:** Issue #7327 (<https://github.com/OpenRSI-Foundation/physics-commons/issues/7327>, accepted `partial result`) audited and repaired a compression-timeout bug in an archived C++ solver and reported converged finite-size jamming benchmarks at $N = 128, 256$ ($\phi_{\text{eq}} \in [0.500, 0.620]$), explicitly leaving thermodynamic-limit $\phi_{\text{GCP}}$ and Kauzmann behavior open. Our work is complementary, developing continuous-polydispersity 1RSB replica and 3D Franz–Parisi state-following estimates for the high-$\phi_{\text{eq}}$ J-line and putative $\phi_{\text{GCP}}$ endpoint.
- **Published simulation and theoretical results for the $P(D) \propto D^{-3}$ ($\alpha = 0.45$ / $0.4492$) model:**
  - *Simulation J-line & FSS benchmarks:* Berthier et al. (2016 PNAS, `arXiv:1511.04201`, Table 1) reported $(\phi_{\text{eq}}, \phi_j, \phi_G)$ across six parent densities from $0.598 \to 0.670(1)$ up to $0.655 \to 0.697(1)$ ($\phi_G = 0.694(1)$). Ozawa, Berthier, & Coslovich (2017, `arXiv:1705.10156`, Sec. VI.2 & Table 1) performed finite-size scaling from $N = 150$ to $8000$, establishing $\phi_J^\infty(\phi_{\text{eq}} = 0.4) = 0.65698(9)$ and $\phi_J^\infty(0.635) = 0.68548(2)$, and reaching $\phi_J = 0.697 \simeq 0.7$ at $\phi_{\text{eq}} = 0.655$ ($N=1000$). Jin & Yoshino (2021, `arXiv:2003.10814`, Table 1, Table S1, Fig. S9) established $\varphi_d = 0.594(1)$, $\varphi_J = 0.655(1)$, $\varphi_{\text{IJ}}^\infty(0.643) = 0.690(1)$, $\varphi_{\text{IJ}}^{\max,\text{ath}}(0.655) = 0.695$ ($N=1000$), and the empirical fit $\varphi_{\text{IJ}}(\varphi_{\text{eq}}) = 0.51\varphi_{\text{eq}} + 0.36$ for $\varphi_{\text{eq}} \ge 0.60$, leaving $\varphi_{\text{GCP}}$ open as reiterated by Pan et al. (2023, `arXiv:2306.13416`, Sec. II).
  - *Configurational entropy & Kauzmann extrapolations:* Berthier et al. (2017 PNAS, `arXiv:1704.08257`) measured four proxies for $s_{\text{conf}}$ and extrapolated $\phi_K \approx 0.68$ ($Z_K \approx 45$ under `modBMCSL`); Ozawa, Parisi, & Berthier (2018, `arXiv:1805.06017`) measured $S_{\text{conf}}$ via generalized Frenkel–Ladd with diameter swaps, obtaining $M^\dagger \simeq 10\text{--}13$ and extrapolating $Z_K \approx 41.45$ ($\phi_K \approx 0.6688$ under `modBMCSL`), while noting that an avoided Kauzmann transition remains compatible with the data (Berthier, Ozawa, & Scalliet, 2019, `arXiv:1902.07679`).
  - *Replica & packing literature:* Parisi & Zamponi (2010, `arXiv:0802.2180`) solved monodisperse CS in $d=3$ ($\phi_K = 0.6176$, $\phi_{\text{GCP}} = 0.6836$); Biazzo et al. (2009, `arXiv:0903.5099`) treated binary mixtures; H. Kim & A. Ikeda (`arXiv:2405.07416`) formulated $d\to\infty$ continuous-polydispersity replica theory for the dynamic transition $\hat{\phi}_d$; Anzivino et al. (2023, `arXiv:2301.09599`) estimated $\phi_{\text{RCP}}$ (not $\phi_{\text{GCP}}$).
  - *Crystallization in the unrestricted model (side remark):* Coslovich, Ozawa, & Berthier (2018, `arXiv:1801.09638`) reported occasional partial $\text{AlB}_2$ crystallization at $\phi = 0.648$ in $N=1000$ swap-MC runs; Bommineni et al. (2019, `arXiv:1811.00061`) observed Laves, $\text{AB}_{13}$, and Frank–Kasper crystals in Gaussian size-disperse hard spheres; Hopkins, Stillinger, & Torquato (2012, `arXiv:1111.4917`) mapped binary $\text{AlB}_2$ packings, and de Laat, de Oliveira Filho, & Vallentin (2014, `arXiv:1206.2608`) derived SDP upper bounds for discrete multi-radius packings.
- **What is new in this submission:**
  1. **Continuous-polydispersity small-cage 1RSB solution for the $P(D) \propto D^{-3}, \alpha = 0.45$ model:** Solves the continuous species-dependent cage functional $A(D)$ (verified against both Parisi–Zamponi monodisperse and Biazzo et al. binary benchmarks to machine precision), proves the polydispersity-invariant complexity shift $\Sigma_0^{\text{sp}}(\phi) - \Sigma_1^{\text{sp}}(\phi) = 2.482816872435$ within the small-cage 1RSB functional, shows quantitatively why naive mixing-entropy subtraction fails ($\phi_K^{(0)} < 0.655$), and introduces a zero-parameter KL intra-basin diameter-permutation regularization giving model estimates $\phi_K^{\text{KL}} \in [0.6792, 0.6914]$ (`modBMCSL`) and $[0.6724, 0.6984]$ (`PY-comp`–`BMCSL`).
  2. **Mixing-entropy-free 3D continuous-polydispersity 1RSB Franz–Parisi state-following J-line and model-dependent $\phi_{\text{GCP}}$ estimates:** Solves the $2N_q$-coupled species-dependent jamming equations ($\langle z \rangle = 6$), derives the scalar 1RSB compression index $d_{\text{eff}}^{\text{1RSB-FP}} = 2.404324907151$, benchmarks against all seven published swap-MC J-line points (explicitly incorporating the empirical `modBMCSL` EOS alongside analytic `BMCSL` and `PY-comp` and diagnosing the 1RSB vs. simulation slope difference), and presents assumption-explicit model estimates for $\phi_{\text{GCP}}$ ($[0.707, 0.728]$ at $\phi_K = 0.680$ and $[0.7015, 0.7367]$ self-consistently across all three EOS closures).
  3. **Unrestricted-model bulk coexistence side remark:** Computes the thermodynamic-limit fixed-$P(D)$ $\text{AlB}_2$ + FCC coexistence density $\phi_{\text{cryst}}^{\text{AlB}_2 + \text{FCC}} = 0.7618426824 > \phi_{\text{FCC}}$ (with single-box $3\times 3\times 3$ periodic checks for bulk $\text{AlB}_2^*$ and FCC) as geometric context for why PC-004645 restricts preparation to the homogeneous amorphous branch.
