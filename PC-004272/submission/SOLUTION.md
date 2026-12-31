# PC-4272: Material-specific explanation of the separation of d-wave pairing strength and $T_c$ in underdoped cuprates

## Result

Starting directly from the published *ab initio* downfolded single-band extended-Hubbard Hamiltonians ($t_1\dots t_9$, $U$, $V_1\dots V_9$, and interlayer hoppings $t_0^l\dots t_4^l$, with zero fitted material parameters) of hole-doped $\mathrm{CaCuO_2}$, $\mathrm{HgBa_2CuO_4}$ (Hg1201), $\mathrm{Bi_2Sr_2CaCu_2O_8}$ (Bi2212), and $\mathrm{Bi_2Sr_2CuO_6}$ (Bi2201) from Schmid et al. (`arXiv:2303.06672`) and Morée et al. (`arXiv:2206.01510`), we compute the $d$-wave pairing amplitude $F_{\mathrm{in}}(\delta)$, the in-plane and $c$-axis superfluid phase stiffness $D_{s,\parallel}(\delta,T)$ and $D_{s,\perp}(\delta,T)$, the London penetration depth $\lambda_{ab}^{-2}(0,\delta)$, and the phase-fluctuation transition temperature $T_c(\delta)$ within $2\times 2$ extended-Hubbard cellular dynamical mean-field theory (ED-CDMFT) using Lanczos exact diagonalization at $T=0$ and Boltzmann–Lehmann exact diagonalization at $T>0$, coupled to classical XY Monte Carlo and layered Kosterlitz–Thouless renormalization-group (RG) phase-ordering thresholds (`cond-mat/0502556`, `cond-mat/0010360`, `cond-mat/0609287`). All quantities are computed on momentum-grid-converged meshes ($N_{k,\mathrm{DMFT}}=24$ with exact $C_{4v}$ symmetry, $128\times 64$ stiffness at $T\le 0.015\,|t_1|$ and $96\times 48$ at $T\ge 0.025\,|t_1|$, and $32\times 16$ $c$-axis meshes, with Anderson-accelerated inter-plaquette Fock convergence $<2\times 10^{-6}$).

Our calculations establish five quantitative results directly addressing PC-4272, together with explicit scope limits near half filling ($p < 0.04$) and at high temperature ($T > 0.056\,|t_1|$):

1. **Grid-converged microscopic separation of $F_{\mathrm{in}}(\delta)$, $D_s(\delta)$, and $T_c(\delta)$ for $p \gtrsim 0.04\text{–}0.05$:**
   - **Momentum-grid convergence:** Evaluating $D_s = J_x(A_x)/A_x$ at $A_x=0.01$ on coarse grids such as $48\times 12$ produces large oscillations in weakly gapped optimal/overdoped states ($-15.43\%$ in Hg1201 $\mu=5.45$, $+11.80\%$ in Hg1201 $\mu=5.15$, $-5.48\%$ in $\mathrm{CaCuO_2}$ $\mu=5.75$), matching the discretization sensitivity noted in the Supplementary Material of Wang et al. (`arXiv:2611.39040`). Converging to $N_{k,\mathrm{DMFT}}=24$ and $128\times 64$ agrees with $N_{k,\mathrm{DMFT}}=32$ within $0.02\%$ and with $192\times 96$ within $\le 0.14\%$ across all stress-tested points (and at $T=0.025\,|t_1|$, $96\times 48$ matches $128\times 64$ within $0.04\%$), removing artificial stiffness dips in Hg1201 and $\mathrm{CaCuO_2}$.
   - **Benchmarks against `2303.06672` and `2611.39040`:** Retaining the full *ab initio* off-site Coulomb interactions $V_1\dots V_9$ in $\mathrm{CaCuO_2}$ reproduces the Schmid et al. Table II variational Monte Carlo (mVMC) $F_{\mathrm{SC}}^\infty(\delta)$ curve across all eight dopings $\delta \in [0.028, 0.247]$ with $\mathrm{RMSE} = 0.0161$, improving by **$2.70\times$** over the $V=0$ Hubbard baseline ($\mathrm{RMSE} = 0.0434$). On the generic $V=0$ Hubbard benchmark ($U/t=8, t'=-0.3t, t''=0.2t$), our converged $D_s(p)$ agrees with the 24-orbital iNORG benchmark of Wang et al. (`arXiv:2611.39040`, Fig. 1) within $7.3\text{–}14.8\%$ across $p \in [0.04, 0.16]$.
   - **Gauge-covariant current-vertex backflow cancellation:** Near optimal doping ($p \approx 0.10\text{–}0.14$), $D_s^{\mathrm{twist}}/(Z_{\mathrm{an}} D_{\mathrm{Drude}}) = 0.78\text{–}0.86$. Moving into the reliable underdoped regime ($p \approx 0.05\text{–}0.08$), $F_{\mathrm{in}}(0)$ remains near its maximum ($97.6\%$ of peak at $p=0.053$ in $\mathrm{CaCuO_2}$; $100\%$ of peak at $p=0.054$ in Hg1201; $99.2\%$ of peak at $p=0.076$ in Bi2212) and the naive dressed-bubble stiffness $D_s^{\mathrm{bubble}}$ remains high ($0.208\text{–}0.263$), while gauge-covariant current-vertex backflow cancellation suppresses $D_s^{\mathrm{twist}}$ strongly: $D_s^{\mathrm{twist}}/D_s^{\mathrm{bubble}}$ falls from $0.810$ ($p=0.157$) to $0.514$ ($p=0.053$) in $\mathrm{CaCuO_2}$ ($D_s(0)$ drops to $51.6\%$ of its peak), from $0.821$ ($p=0.157$) to $0.553$ ($p=0.054$) in Hg1201 ($54.9\%$ of peak), and from $0.757$ ($p=0.148$) to $0.587$ ($p=0.076$) in Bi2212 ($73.6\%$ of peak).
   - **Verified peak-doping hierarchy (without undetermined $p_{\mathrm{peak}}(T_c^{\mathrm{MF}})$):** Because Boltzmann–Lehmann excited-state truncation becomes unreliable above $T = 0.056\,|t_1|$ (partition-function coverage in the default truncation drops from $95.2\%$ at $T=0.056$ to $79.3\%$ at $T=0.090$), underdoped mean-field transition temperatures ($T_c^{\mathrm{MF}} > 0.056\,|t_1|$, i.e. $>339\text{ K}$ in $\mathrm{CaCuO_2}$, $>354\text{ K}$ in Hg1201, $>293\text{ K}$ in Bi2212, $>342\text{ K}$ in Bi2201) are **strictly lower bounds**, so $p_{\mathrm{peak}}(T_c^{\mathrm{MF}})$ is **undetermined** and omitted from the hierarchy. Over all computed dopings (and identically over $p \ge 0.04$), all four *ab initio* cuprates obey:
     $$p_{\mathrm{peak}}\!\big(F_{\mathrm{in}}(0)\big) = p_{\mathrm{peak}}\!\big(T_c^{\mathrm{BKT}}\big) < p_{\mathrm{peak}}\!\big(T_c^{\mathrm{XY}}\big) < p_{\mathrm{peak}}\!\big(T_c^{\mathrm{low\text{-}\mu_v}}\big) \le p_{\mathrm{peak}}\!\big(D_s(0)\big).$$
     Specifically:
     - **Bare 2D-BKT ($r_{\mathrm{BKT}}=\pi/2$)** peaks at the **exact same doping** as $F_{\mathrm{in}}(0)$ in all four materials ($\mathrm{CaCuO_2}$ $0.075$, Hg1201 $0.054$, Bi2212 $0.100$, Bi2201 $0.082$), confirming that bare $\frac{\pi}{8}D_s(T_c)$ produces no rightward peak shift on these *ab initio* Hamiltonians.
     - **Parameter-free classical XY ($T_c^{\mathrm{XY}}$)** shifts the peak rightward in all four materials on the refined doping mesh: $\mathrm{CaCuO_2}$ $0.075 \to 0.092$ ($219.5 \to 230.0\text{ K}$, $+4.8\%$, with a flat dome top across $0.092\text{–}0.107$), Hg1201 $0.054 \to 0.078$ ($196.9 \to 236.3\text{ K}$), Bi2212 $0.100 \to 0.112$ ($162.7 \to 165.8\text{ K}$, a modest $+1.9\%$ / $\Delta p = +0.012$ shift on the newly inserted $\mu=6.60$ point; without $\mu=6.60$ the coarse-grid XY peak sat at $p=0.100$ nearly tied with $p=0.124$ at $161.7\text{ K}$), and Bi2201 $0.082 \to 0.109$ ($191.6 \to 210.4\text{ K}$).
     - **Phenomenological reduced vortex-core energy sensitivity ($T_c^{\mathrm{low\text{-}\mu_v}}$, assumed $\mu_v = 1.0\,J$):** Clearly separated from the parameter-free XY baseline (and treated as an explicit phenomenological assumption, not a prediction of `cond-mat/0609287`), this assumption shifts peaks further rightward to $\mathrm{CaCuO_2}$ $p=0.107$ ($165.1\text{ K}$), Hg1201 $p=0.101$ ($168.6\text{ K}$), Bi2212 $p=0.124$ ($112.7\text{ K}$), and Bi2201 $p=0.135$ ($144.0\text{ K}$).
     - **$T=0$ stiffness $D_s(0)$ (over all computed dopings):** Peaks at $\mathrm{CaCuO_2}$ $p=0.148$ ($0.2289$, $174.3\,\mu\mathrm{m}^{-2}$, flat plateau over $0.137\text{–}0.157$), Hg1201 $p=0.137$ ($0.2649$, $70.5\,\mu\mathrm{m}^{-2}$, smoothly declining through $0.2627$ at $p=0.157$ and $0.2334$ at $p=0.185$), Bi2212 $p=0.148$ ($0.1658$, $45.4\,\mu\mathrm{m}^{-2}$), and Bi2201 $p=0.135$ ($0.2111$, $41.9\,\mu\mathrm{m}^{-2}$).

2. **Near-half-filling ($p < 0.04$) multi-seed bistability in $N_b=6$, grand-potential branch selection, and explicit scope limit:**
   - **Withdrawal of earlier finite-bath-removal claims:** Our earlier Revision-1 statements claiming that the $N_b=4$ near-half-filling superconductivity at $p \approx 0$ is proved to be a finite-bath artifact and that expanding the antinodal bath to $N_b=6$ removes it (collapsing Bi2212 $\mu=8.00$ and $\mathrm{CaCuO_2}$ $\mu=7.65$ uniquely to the Mott insulator and eliminating $\mathrm{CaCuO_2}$ $\mu=7.35$ bistability) are **withdrawn**. Starting the same $N_b=6$ ($N_{k,\mathrm{DMFT}}=24$) solver from both normal/Mott seeds and superconducting seeds reveals **genuine multi-branch coexistence** in both Bi2212 and $\mathrm{CaCuO_2}$:
     - **Bi2212 at $\mu=8.00$ ($N_b=6$):** Seeding from the decoupled-$K=M$ Mott state ($e_M = +0.89, V_M = 0.000$) with small pairing $W_1=W_2=0.004$ stays locally trapped on the decoupled $V_M=0$ saddle manifold of the $K=M$ bath fit ($\partial\Delta_M/\partial V_M = 0$ at $V_M=0$, where the $K=M$ fit cost is $9\times$ worse than the coupled $e_M < 0$ state) and decays monotonically toward the Mott insulator ($p_{\mathrm{lat}}=-0.0035, F_{\mathrm{in}} \to 0, D_s=0$, Potthoff self-energy-functional grand potential per site $\omega_{\mathrm{SFT}} = -5.881965\,|t_1|$). However, seeding either from the neighboring Bi2212 $\mu=7.85$ superconducting state, from the coupled-$K=M$ normal state ($e_M=-0.20, V_M=0.465$) with the same tiny perturbation $W_1=W_2=0.004$, or by perturbing `Mott(VM=0)` to finite $V_M=0.25$ with $W=0.004$ converges cleanly to a **second, superconducting fixed point**: $W_1=+0.2196, W_2=+0.2283, e_M=-0.25, V_M=0.403$, $p_{\mathrm{imp}}=+0.0165, p_{\mathrm{lat}}=+0.0132, F_{\mathrm{in}}=0.0611, D_s=0.02837$, $\omega_{\mathrm{SFT}} = -5.886968\,|t_1|$.
     - **$\mathrm{CaCuO_2}$ at $\mu=7.65$ and $\mu=7.35$ ($N_b=6$):** At $\mu=7.65$, the coupled $e_M>0$ Mott state ($e_M=+1.44, V_M=0.173, p_{\mathrm{lat}}=-0.0030, \omega_{\mathrm{SFT}}=-5.816255$) is a genuine local attractor (stable against both $V_M$ perturbations and $W_1=W_2=0.005$), whereas seeding from the $e_M<0$ normal branch with $W_1=W_2=0.005$ grows spontaneously to a superconducting fixed point (`SC(eM<0)`: $W_1=+0.1821, W_2=+0.2197, e_M=-0.26, V_M=0.320, p_{\mathrm{lat}}=+0.0050, F_{\mathrm{in}}=0.0617, D_s=0.02186, \omega_{\mathrm{SFT}}=-5.818530$). At $\mu=7.35$, two distinct superconducting branches coexist (`SC(eM<0)`: $p_{\mathrm{lat}}=+0.0290, F_{\mathrm{in}}=0.0961, D_s=0.06923, \omega_{\mathrm{SFT}}=-5.530157$ vs `SC(eM>0)`: $p_{\mathrm{lat}}=+0.0253, F_{\mathrm{in}}=0.0896, D_s=0.05752, \omega_{\mathrm{SFT}}=-5.528563$).
   - **Grand-potential branch selection ($\omega_{\mathrm{SFT}}$ cross-checked by thermodynamic integration $\omega_{\mathrm{TI}}$):** Evaluating the exact Potthoff SFT + inter-plaquette Fock grand potential per site $\omega_{\mathrm{SFT}}$ (verified to $\le 5.2\times 10^{-10}$ against exact non-interacting and anomalous BCS Hartree–Fock limits and to $\le 1.8\times 10^{-11}$ in Matsubara quadrature) and independently cross-checking via thermodynamic integration $\Delta\omega_{\mathrm{TI}}(\mu) = \Delta\omega_{\mathrm{SFT}}(\mu_{\mathrm{Mott}}) + \int_{\mu}^{\mu_{\mathrm{Mott}}} (p_{\mathrm{NM}}(\mu') - p_{\mathrm{SC}}(\mu'))\,d\mu'$ from the common Mott limit (on consistent $96\times 48, \beta=80$ grids) shows unambiguously that the **superconducting `SC(eM<0)` branch has lower grand potential** at both contested points:
     - **Bi2212 $\mu=8.00$:** $\Delta\omega_{\mathrm{SFT}}(\mathrm{SC}-\mathrm{Mott}_{V_M=0}) = -0.005003\,|t_1|$ ($-2.26\text{ meV/site}$); 8-point thermodynamic integration from $\mu=8.20$ gives $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{lat}}) = -0.001229\,|t_1|$ and $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{imp}}) = -0.000881\,|t_1|$ vs `Mott(VM=0)` (and $-0.001573$ / $-0.001404\,|t_1|$ vs coupled `NORM(eM<0)`), all strictly negative. Against `Mott(VM=0)`, SC crosses above Mott at $\mu_c^{\mathrm{SFT}} = 8.1627$ under $\omega_{\mathrm{SFT}}$ and slightly earlier at $\mu_c^{\mathrm{TI}}(n_{\mathrm{lat}}) = 8.1078$ ($p_{\mathrm{lat}}\approx +0.0027$) / $\mu_c^{\mathrm{TI}}(n_{\mathrm{imp}}) = 8.0914$ under $\omega_{\mathrm{TI}}$ (while beating coupled `NORM(eM<0)` under both metrics all the way to its continuous closure at $\mu = 8.20$).
     - **$\mathrm{CaCuO_2}$ $\mu=7.65$:** $\Delta\omega_{\mathrm{SFT}}(\mathrm{SC}_{e_M<0}-\mathrm{Mott}_{e_M>0}) = -0.002275\,|t_1|$ ($-1.19\text{ meV/site}$); thermodynamic integration from $\mu=7.80$ gives $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{lat}}) = -0.000382\,|t_1|$ and $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{imp}}) = -0.000258\,|t_1|$ vs `Mott(eM>0)` (and $-0.000487$ / $-0.000456\,|t_1|$ vs `NORM(eM<0)`), all strictly negative. Even at $\mu=7.70$ ($p_{\mathrm{lat}}=+0.0011$), `SC(eM<0)` still wins under **both** $\omega_{\mathrm{SFT}}$ ($-0.001079$) and $\omega_{\mathrm{TI}}$ ($-0.000083 / -0.000017$ vs `Mott(eM>0)`, $-0.000156$ vs `NORM(eM<0)`), before closing continuously to Mott at $\mu = 7.80$ ($p_{\mathrm{lat}} = -0.0037$).
     - **Origin of the $4\text{–}6\times$ SFT-vs-TI magnitude gap:** Because CDMFT optimizes bath parameters by Matsubara hybridization fitting rather than enforcing exact SFT stationarity $\nabla_{\mathbf{x}_{\mathrm{bath}}}\omega_{\mathrm{SFT}} = 0$ (`0806.2690`, Sec. 5.4 & 6.2), $-\frac{d\omega_{\mathrm{SFT}}}{d\mu}$ underestimates $n_{\mathrm{lat}}$ by a larger non-stationarity residual on the SC branch ($+0.0247$ in Bi2212 $8.00\to 8.05$ and $+0.0199$ in $\mathrm{CaCuO_2}$ $7.65\to 7.70$, arising from both fixed-bath $\frac{1}{4}\mathrm{Tr}[(G_{\mathrm{loc}}-G'_{\mathrm{cl}})\partial_\mu\Sigma_{\mathrm{cl}}]$ and bath-parameter drift $\sum_a (\partial_{x_a}\omega_{\mathrm{SFT}})(dx_a/d\mu)$) than on the Mott branch ($+0.0033$ in Bi2212, $+0.0020$ in $\mathrm{CaCuO_2}$). Integrating this $\sim 0.02$ SC-vs-Mott non-stationarity excess over $\Delta\mu = 0.20$ ($0.15$) quantitatively explains why $|\Delta\omega_{\mathrm{SFT}}|$ is $\sim 4\times$ ($6\times$) larger than $|\Delta\omega_{\mathrm{TI}}|$ and why $\mu_c^{\mathrm{SFT}}$ lies slightly higher than $\mu_c^{\mathrm{TI}}$, while both methods unanimously select SC at Bi2212 $\mu=8.00$ and $\mathrm{CaCuO_2}$ $\mu=7.65, 7.70$.
   - **What $N_b=6$ actually changes vs. what persists (and why):** Comparing matched lattice doping right near $p_{\mathrm{lat}} \approx 0$ shows that expanding $N_b=4 \to 6$ **substantially reduces—but does NOT eliminate—near-half-filling pairing and finite-bath Mott offsets**:
     1. The Mott-edge doping offset $|p_{\mathrm{lat}}|$ shrinks $3\text{–}4\times$ ($-0.0105 \to -0.0035$ in Bi2212; $-0.0157 \to -0.0030$ in $\mathrm{CaCuO_2}$).
     2. At matched $p_{\mathrm{lat}} = +0.0004$ in Bi2212 ($N_b=6$ $\mu=8.13$ vs $N_b=4$ $\mu=8.00$), the $N_b=6$ SC branch still has $F_{\mathrm{in}} = 0.0358, D_s = 0.00831$—reduced by **$-51.2\%$** in $F_{\mathrm{in}}$ and **$-69.6\%$** in $D_s$ relative to $N_b=4$ ($0.0733, 0.0273$), not zero (favored over `Mott(VM=0)` under $\omega_{\mathrm{SFT}}$ by $-0.000813\,|t_1|$ and over coupled `NORM(eM<0)` under both $\omega_{\mathrm{SFT}}$ and $\omega_{\mathrm{TI}}$, while $\omega_{\mathrm{TI}}$ vs decoupled `Mott(VM=0)` turns marginally positive $+0.000118/+0.000179$ above $\mu_c^{\mathrm{TI}} = 8.091\text{–}8.108$, where $p_{\mathrm{lat}} \approx +0.0027\text{–}0.0044$ and $F_{\mathrm{in}} \approx 0.042\text{–}0.047$). In $\mathrm{CaCuO_2}$ at matched $p_{\mathrm{lat}} = +0.0011$ ($N_b=6$ $\mu=7.70$ vs $N_b=4$ $\mu=7.35$ strong-seed branch), the `SC(eM<0)` branch remains favored under **both** $\omega_{\mathrm{SFT}}$ ($-0.001079\,|t_1|$) and $\omega_{\mathrm{TI}}$ ($-0.000083 / -0.000017$) with $F_{\mathrm{in}} = 0.0475, D_s = 0.01234$—reduced by **$-51.4\%$** in $F_{\mathrm{in}}$ and **$-70.6\%$** in $D_s$ relative to $N_b=4$ ($0.0978, 0.0420$).
     3. Physically, the residual $p_{\mathrm{lat}} \approx 0$ pairing and bistability in $N_b=6$ reflect three intertwined factors: (a) $N_b=6$ still has only **one** bath pole in the $K=M$ channel, allowing two locally stable bath topologies ($e_M < 0$ vs $e_M > 0$ / $V_M=0$) whose competition creates first-order-like coexistence analogous to finite-bath SFT/VCA Mott hysteresis (`0808.2364`); (b) uniform non-magnetic $2\times 2$ CDMFT omits long-range antiferromagnetic (AFM) and stripe order, which in both Schmid et al. (`2303.06672` Appendix D) and $N_b=8$ ED-CDMFT (`cond-mat/0508205`, `1906.06409`) are essential to kill $d$SC before half filling; and (c) the *ab initio* off-site repulsion $V_1$ screens the effective local repulsion ($U_{\mathrm{eff}} \approx U - V_1 = 6.24\,|t_1|$ in $\mathrm{CaCuO_2}$, $7.33\,|t_1|$ in Bi2212), placing these Hamiltonians near the lower edge of the paramagnetic Mott coexistence window where non-magnetic $2\times 2$ CDMFT is sensitive to bath truncation (`1602.02278`, `1906.06409`).
   - **Doping identity and finite-doping confirmation ($p \ge 0.05$):** We confirm algebraically and numerically that periodized and cluster-trace lattice dopings are identical ($|\langle G_{\mathrm{per}}\rangle - \frac{1}{4}\mathrm{Tr}\,G_{\mathrm{loc}}| = 6.94\times 10^{-18}$, so $p_{\mathrm{per}} \equiv p_{\mathrm{lat}}$). At finite doping ($\mathrm{CaCuO_2}$ $\mu=7.05, p_{\mathrm{lat}}=+0.0552$), both Mott+$0.005$ and SC seeds converge to the **unique** SC fixed point ($F_{\mathrm{in}}=0.0964, D_s=0.09513$), and $\mu=7.05 \to 6.55$ ($p_{\mathrm{lat}}=0.0552 \to 0.0979$) confirms that pairing-vs-stiffness separation persists in $N_b=6$ ($F_{\mathrm{in}}: 0.0964 \to 0.0909$ [$-5.7\%$], while $D_s$ surges $+67.5\%$, $0.09513 \to 0.15939$), while revealing a $16\text{–}32\%$ finite-bath shift in absolute amplitudes between $N_b=4$ and $N_b=6$. Accordingly, **all quantitative underdoped $D_s(p)$ and $T_c(p)$ claims remain strictly limited to $p \gtrsim 0.04\text{–}0.05$**; $p < 0.04$ points are retained solely as near-half-filling diagnostics, and determining whether the residual $p=0$ pairing vanishes completely at $N_b \ge 8$ or continuous-bath CT-QMC on these *ab initio* extended-Hubbard Hamiltonians without AFM remains open.

3. **Opposite dual role of *ab initio* off-site Coulomb repulsion $V_{ij}$ (absent from `2611.39040`):**
   Comparing full $\mathrm{CaCuO_2}$ ($V_1\dots V_9$) against $\mathrm{CaCuO_2}(V=0)$ and matched-doping $(\alpha,\xi)$ scaling ($\xi: 0 \to 1.2$ at $\alpha=1.2, p_{\mathrm{lat}}\approx 0.095\text{–}0.097$) confirms on converged grids that $V_{ij}$ acts in **opposite directions** on pairing amplitude and phase stiffness:
   - $V_{ij}$ **suppresses $F_{\mathrm{in}}(0)$ by $22.6\text{–}26.8\%$** (peak $0.1636 \to 0.1267$; matched-doping $\xi: 0 \to 1.2$: $0.1407 \to 0.1030$) and **shifts the $F_{\mathrm{in}}$ peak downward** ($p = 0.107 \to 0.075$) via the static anomalous Fock repulsion $\Sigma^{12}_{01}(\infty) = -0.0490\,|t_1|$.
   - Simultaneously, $V_{ij}$ **enhances peak $D_s(0)$ by $+26.3\%$** ($0.1812 \to 0.2289$; matched-doping $\xi: 0 \to 1.2$: $+27.0\%$, $0.1127 \to 0.1431$) and **raises peak $T_c^{\mathrm{3D\text{-}XY}}$ by $+15.5\%$** ($199.2 \to 230.0\text{ K}$; $T_c^{\mathrm{low\text{-}\mu_v}}$ by $+13.9\%$, $144.9 \to 165.1\text{ K}$) via Mott-screening relief ($U_{\mathrm{eff}} \approx U - V_1$, lifting double occupancy by $+51.6\%$, $0.0225 \to 0.0341$) and normal Fock hopping enhancement ($\Sigma^{11}_{01}(\infty) = -0.3190\,|t_1|$).

4. **Material-specific stiffness hierarchy, interlayer coupling, and falsifiable $\mathrm{CaCuO_2}$ predictions:**
   - The converged clean $T=0$ peak inverse squared penetration depths strictly follow the experimental material hierarchy: $\mathrm{CaCuO_2}$ ($174.3\,\mu\mathrm{m}^{-2}$) $>$ Hg1201 ($70.5\,\mu\mathrm{m}^{-2}$) $>$ Bi2212 ($45.4\,\mu\mathrm{m}^{-2}$) $>$ Bi2201 ($41.9\,\mu\mathrm{m}^{-2}$).
   - For **Hg1201** ($U/|t_1|=7.35, N_\ell=1$), converged $\lambda_{ab}^{-2}(0,p)$ tracks Panagopoulos et al. (`cond-mat/0304043`) smoothly within $0.93\text{–}2.03\times$ across all seven dopings $p \in [0.075, 0.230]$ ($51.1$ vs $26.6\,\mu\mathrm{m}^{-2}$ at $p=0.075$; $69.0$ vs $38.1\,\mu\mathrm{m}^{-2}$ at $p=0.160$; $40.0$ vs $43.2\,\mu\mathrm{m}^{-2}$ at $p=0.230$). At $p=0.137\text{–}0.157$, the dimensionless Uemura ratio $T_c^{\mathrm{2D\text{-}XY}}/J_\parallel(0) = 0.437\text{–}0.418$ matches the experimental ratio $T_c^{\exp}/J_0^{\exp} = 0.425$ at $p=0.160$ within $2.8\%$.
   - For **Bi2212** ($U/|t_1|=9.36, N_\ell=2, t_0^l=-0.098\text{ eV}$), the larger $U/|t_1|$ and smaller $|t_1|$ reduce the per-plane physical stiffness $D_{s,\mathrm{phys}} = |t_1| D_s$ by **$2.16\times$** at $p=0.16$ ($1.93\times$ at $p=0.08$) relative to Hg1201 (comparing with $2.74\times$ experimentally at $p=0.16$). Converged $32\times 16$ $C_{4v}$ bilayer response gives $\eta_{\mathrm{bi}} = D_{s,\perp}^{\mathrm{bi}}/D_{s,\parallel} = 0.05316$ at $p=0.124$ (Josephson length $\xi_J/a = 3.07$), for which classical bilayer-XY Monte Carlo yields $r_{\mathrm{bi}} = 1.0350$ (**$+15.9\%$** above 2D XY, not a factor of $2$), giving $T_c^{\mathrm{bi\text{-}XY},\max} = 165.8\text{ K}$ ($T_c^{\mathrm{low\text{-}\mu_v},\max} = 112.7\text{ K}$ vs experimental $87.2\text{ K}$). Overdoped Bi2212 matches Anukool et al. (`arXiv:0906.1993`) within $0.70\text{–}1.45\times$ ($p=0.182\text{–}0.207$) and optimal doping within $2.32\times$ ($38.9\,\mu\mathrm{m}^{-2}$ at the upper apical-O bound $\alpha=\xi=1.10$, and $34.1\,\mu\mathrm{m}^{-2}$ at $p=0.1405$ under $N_b=6$).
   - For **infinite-layer $\mathrm{CaCuO_2}$** ($t_0^l = -0.053\text{ eV}, d = 3.18\,\text{\AA}$), where bulk doping-resolved penetration depth is unmeasured, we obtain falsifiable predictions at $p=0.122$: $c$-axis stiffness anisotropy $\eta = D_{s,\perp}/D_{s,\parallel} = 0.00647$ (giving a $+22.2\%$ 3D-XY Monte Carlo boost $r_{\mathrm{3D}} = 1.0909$, and a $1.347\times$ boost in layered 3D-XY RG), penetration-depth anisotropy $\lambda_c/\lambda_{ab} = 15.1$, and clean $N_b=4$ in-plane $\lambda_{ab}^{-2}(0) = 165.3\,\mu\mathrm{m}^{-2}$ ($\lambda_{ab}(0) = 77.8\text{ nm}$, or $\sim 104\text{ nm}$ after the empirical $\sim 1.8\times$ clean-cluster/bath factor).

5. **Quantitative diagnosis of the remaining clean-cluster residual and the underdoped Bi2212 empirical BKT-bound violation:**
   - Across $\mathrm{CaCuO_2}$, Hg1201, and optimally doped Bi2212, clean $N_b=4$ $2\times 2$ ED-CDMFT + classical XY overestimates optimal $\lambda_{ab}^{-2}(0)$ ($1.81\text{–}2.32\times$) and $T_c^{\max}$ ($1.90\text{–}2.46\times$) by a consistent $\sim 1.8\text{–}2.5\times$ (with $\sim 20\text{–}25\%$ attributable to the $N_b=4 \to 6$ finite-bath discretization and the remainder to longer-range AF/stripe correlations beyond $2\times 2$, disorder, and microscopic $d$-wave vortex-core physics; $\sim 5.4\times$ in disordered Bi2201 vs Khasanov et al. `arXiv:0806.1907`, $\lambda_{ab}^{-2}(0) = 7.8\,\mu\mathrm{m}^{-2}, T_c=35\text{ K}$).
   - Auditing Anukool et al.'s (`arXiv:0906.1993`) Bi2212 data shows that at $p = 0.105$ and $p = 0.124$, the measured ratios $T_c^{\exp}/J_0^{\exp} = 4.881$ and $2.293$ **exceed** the bare single-plane BKT upper bound $\pi/2 = 1.571$ (and at $p=0.105$, even the fully locked bilayer bare BKT bound $\pi = 3.142$), proving quantitatively that the observed $25\times$ underdoped suppression of bulk $\lambda_{ab}^{-2}(0)$ in Bi2212 cannot be accounted for by any spatially uniform 2D/bilayer phase-fluctuation theory.

---

## Claim

partial result

---

## Which open part

Physics Commons problem **PC-4272** (posed in Schmid et al., *Phys. Rev. X* **13**, 041036 (2023), `arXiv:2303.06672`, Sec. V and Appendix K) asks for a material-specific calculation of $T_c(\delta)$ and the superfluid phase stiffness $D_s(\delta)$ starting directly from *ab initio* downfolded electronic Hamiltonians of cuprates (specifically $\mathrm{CaCuO_2}$ and sister cuprates), a quantitative explanation of how underdoped suppression of phase stiffness and $T_c$ coexists with the large zero-temperature $d$-wave pair amplitude $F_{\mathrm{SC}}(\delta)$ peaking at $\delta \approx 0.05\text{–}0.10$, and a quantitative test against experimental $T_c$ and penetration-depth data.

Specifically, the published record left four linked gaps that this work directly addresses:
1. **Schmid et al. (`2303.06672`)** solved the *ab initio* extended-Hubbard Hamiltonians strictly at $T=0$ for $F_{\mathrm{SC}}^\infty(\delta)$ and ground-state energies without computing $D_s(\delta,T)$, $\lambda_{ab}^{-2}(0,\delta)$, or finite-$T$ $T_c(\delta)$.
2. **Sakai et al. (`2508.01297`)** performed a phenomenological ARPES/STM-QPI fit for a single optimally doped Bi2212 sample ($T_c=90\text{ K}$) and did not compute $T_c(\delta)$ or superfluid stiffness (as confirmed by upheld GitHub Challenge Issue `#8041`).
3. **Wang et al. (`2611.39040`)** computed $D_s(p,T)$ and bare 2D-BKT $T_c^{\mathrm{BKT}} = \frac{\pi}{8}D_s(T_c)$ solely on two generic $V=0$ Hubbard models ($U/t=8, t'=t''=0$ and $U/t=8, t'=-0.3t, t''=0.2t$), omitting material-specific *ab initio* parameters, off-site Coulomb repulsion $V_1\dots V_9$, interlayer coupling $t_\perp$, classical XY / layered 3D-XY renormalization, and any benchmark against the *ab initio* $F_{\mathrm{SC}}^\infty(\delta)$ curve of `2303.06672`.
4. **Bacq-Labreuil et al. (`2410.10019`)** and **Simard et al. (`1906.06409`)** remained strictly at $T=0$ (and `1906.06409` used generic $V=0$ Hubbard models without in-plane vertex corrections).

We close the material-specific extended-Hubbard ($t_1\dots t_9, U, V_1\dots V_9, t_\perp$) finite-$T$ stiffness and phase-ordering gap on converged momentum grids across $\mathrm{CaCuO_2}$, Hg1201, Bi2212, and Bi2201 for $p \gtrsim 0.04\text{–}0.05$, while explicitly characterizing near-half-filling ($p < 0.04$) multi-branch coexistence and grand-potential stability in $N_b=4$ and $N_b=6$ and delineating the remaining finite-bath, beyond-plaquette AFM/stripe, disorder, and inhomogeneity residuals. The work is classified as a **partial result** rather than a full solution because: (i) in non-magnetic $2\times 2$ ED-CDMFT, expanding $N_b=4 \to 6$ halves residual $p_{\mathrm{lat}} \approx 0$ pairing ($-51\%$ in $F_{\mathrm{in}}$, $-70\%$ in $D_s$) without eliminating near-half-filling pairing or bistability (leaving complete $p\to 0$ suppression under $N_b\ge 8$/CT-QMC and/or AFM/stripe order open, alongside a $16\text{–}32\%$ $N_b=4\to 6$ finite-bath shift at finite doping); (ii) Boltzmann–Lehmann truncation limits underdoped $T_c^{\mathrm{MF}}$ to lower bounds above $T = 0.056\,|t_1|$ and leaves parameter-free XY peak shifts modest in Bi2212 ($\Delta p = +0.012$) compared to the phenomenological reduced-$\mu_v$ sensitivity test; (iii) clean $2\times 2$ CDMFT omits disorder and microscopic $d$-wave vortex-core physics, and underdoped Bi2212's $25\times$ collapse of $\lambda_{ab}^{-2}(0)$ at $p \le 0.124$ violates uniform 2D/bilayer BKT bounds; and (iv) bulk $\lambda_{ab}(0,\delta)$ for hole-doped $\mathrm{CaCuO_2}$ awaits experimental measurement.

---

## Derivation

### 1. Published *Ab Initio* Extended-Hubbard Hamiltonians and Interlayer Couplings

We adopt verbatim the single-band antibonding $\mathrm{Cu}\,3d_{x^2-y^2}\text{--}\mathrm{O}\,2p_\sigma$ extended-Hubbard Hamiltonians derived via MACE ($GW$+LRFB + cRPA + c$GW$) in Morée et al. (`arXiv:2206.01510`, Tables I–II and Appendix B) and solved at $T=0$ by Schmid et al. (`arXiv:2303.06672`, Tables I, V, VI, and S1):
$$\mathcal{H} = \sum_{i,j,\sigma} t_{ij}\, c_{i\sigma}^\dagger c_{j\sigma} + U\sum_i n_{i\uparrow}n_{i\downarrow} + \frac{1}{2}\sum_{i\neq j} V_{ij}\, n_i n_j + \mathcal{H}_\perp,$$
retaining all nine in-plane hopping and Coulomb shells ($t_1\dots t_9$, $V_1\dots V_9$ up to $\mathbf{R}=(3,3)$) and interlayer hoppings $t_0^l\dots t_4^l$ (Table 1). To quantify apical-oxygen and doping-screening uncertainties published in `2303.06672` and `2206.01510`, we also evaluate $\mathrm{CaCuO_2}$ at $\delta=0.0$ screening ($U=4.482, t_1=-0.521, V_1=1.044, t_0^l=-0.059\text{ eV}$), $\mathrm{CaCuO_2}$ with scaled $(\alpha U, \xi V)$ matching Fig. 9a of `2303.06672`, Bi2212 at its apical-O uncertainty bounds $\alpha=\xi\in\{0.95, 1.10\}$, and Bi2201 at Table VI $d_{\mathrm{Oap}}^z=2.53\,\text{\AA}$ ($U=3.994, t_1=-0.513, V_1=0.837, V_2=0.447\text{ eV}$).

| Compound | $N_\ell$ | $U/|t_1|$ | $t_1$ (eV) | $t_2$ (eV) | $t_3$ (eV) | $U$ (eV) | $V_1$ (eV) | $V_2$ (eV) | $t_0^l$ (eV) | $d$ (nm) | $C_{\mathrm{mat}}$ ($\mu\mathrm{m}^{-2}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\mathrm{CaCuO_2}$** | $\infty$ | 8.10 | $-0.5214$ | $0.1322$ | $-0.0467$ | $4.221$ | $0.969$ | $0.539$ | $-0.053$ | $0.3180$ | $761.7$ |
| **Hg1201** | $1$ | 7.35 | $-0.5441$ | $0.1112$ | $-0.0434$ | $3.999$ | $1.002$ | $0.596$ | $0$ | $0.9500$ | $266.1$ |
| **Bi2212** | $2$ | 9.36 | $-0.4516$ | $0.1345$ | $-0.0528$ | $4.226$ | $0.915$ | $0.518$ | $-0.098$ | $0.7664$ | $273.8$ |
| **Bi2201** | $1$ | 8.34 | $-0.5266$ | $0.1402$ | $-0.0424$ | $4.393$ | $1.030$ | $0.602$ | $0$ | $1.2310$ | $198.7$ |

*Table 1: Key published ab initio parameters from `2303.06672` / `2206.01510` (all nine shells $t_1\dots t_9, V_1\dots V_9$ and Bi2212 $t_0^l\dots t_4^l$ are included in `verify.py`). The London conversion factor is $C_{\mathrm{mat}} = \frac{\mu_0 e^2 |t_1|}{\hbar^2 d}$ with $\frac{\mu_0 e^2}{\hbar^2}(1\,\text{eV})(1\,\text{nm})^{-1} = 464.5906\,\mu\mathrm{m}^{-2}\,\text{nm/eV}$ (Eq. S6 of `2611.39040`), so $\lambda_{ab}^{-2} = C_{\mathrm{mat}}\,D_{s,\parallel}/|t_1|$.*

### 2. Extended-Hubbard $2\times 2$ Cellular DMFT, $C_{4v}$ Symmetry, and Bath Architecture ($N_b=4, 5, 6$)

We partition the square lattice into $2\times 2$ plaquettes ($\boldsymbol{\rho}_0=(0,0), \boldsymbol{\rho}_1=(1,0), \boldsymbol{\rho}_2=(0,1), \boldsymbol{\rho}_3=(1,1)$) and split the Coulomb interactions into:
1. **Non-perturbative intra-plaquette correlations ($U, V_1, V_2$):** All four cluster sites carry on-site $U$, nearest-neighbor $V_1$ on the four plaquette bonds, and next-nearest-neighbor $V_2$ on the two diagonals directly inside $\mathcal{H}_{\mathrm{imp}}$.
2. **Self-consistent inter-plaquette Fock self-energy ($V_1\dots V_9$ across cluster boundaries):**
   $$\Sigma^{\mathrm{Fock},11}_{ij}(\mathbf{k}) = -\sum_{\mathbf{R}\neq \mathbf{0}} V(\mathbf{R}+\boldsymbol{\rho}_j-\boldsymbol{\rho}_i)\,e^{-i\mathbf{k}\cdot\mathbf{R}}\,\chi_{ji}(\mathbf{R}), \qquad \Sigma^{\mathrm{Fock},12}_{ij}(\mathbf{k}) = +\sum_{\mathbf{R}\neq \mathbf{0}} V(\mathbf{R}+\boldsymbol{\rho}_j-\boldsymbol{\rho}_i)\,e^{-i\mathbf{k}\cdot\mathbf{R}}\,F_{ij}(\mathbf{R}),$$
   computed self-consistently from the lattice Green's function $G(\mathbf{k}, i\omega_n)$ (uniform Hartree shifts are absorbed into $\mu$).

Exploiting Nambu particle-hole conservation $N_{\mathrm{Nambu}} = \sum_p (n_{p\uparrow} + 1 - n_{p\downarrow})$ and $\mathbb{Z}_2\times\mathbb{Z}_2$ plaquette translation symmetry ($K \in \{0, X, Y, M\}$) block-diagonalizes the cluster-bath Hilbert space:
- **Production $N_b=4$ solver (16 spin-orbitals; $T=0$ and $T>0$):** One bath orbital per cluster momentum $K \in \{0, X, Y, M\}$, with antinodal hybridization
  $$\Delta_{X,11}(i\omega) = \frac{V_X^2}{i\omega - e_X} + \frac{W_X^2}{i\omega + e_X}, \qquad \Delta_{X,12}(i\omega) = V_X W_X\!\left(\frac{1}{i\omega - e_X} - \frac{1}{i\omega + e_X}\right).$$
  At $T=0$ we compute the ground state in $(N_{\mathrm{Nambu}}=8, K=0)$ and 65-step Lanczos continued fractions. At $T>0$ we perform Boltzmann–Lehmann exact diagonalization across $N_{\mathrm{Nambu}}\in\{6,7,8,9,10\}$ and all $K\in\{0,1,2,3\}$, retaining states with Boltzmann weight $p_m \ge w_{\mathrm{cut}}$ ($4\text{–}8\times 10^{-4}$). Because the number of thermally populated states grows rapidly above $T = 0.056\,|t_1|$ (Section 4c audit: $43$ states with $p_m \ge 10^{-3}$ at $T=0.056$ vs $88$ at $T=0.090$), finite-$T$ calculations are capped at $T_{\max} = 0.056\,|t_1|$; any doping still superconducting at $T_{\max}$ is reported strictly as a lower bound $T_c^{\mathrm{MF}} > 0.056\,|t_1|$.
- **Exact $C_{4v}$ 8-fold BZ reduction:** At $\mathbf{A}=\mathbf{0}$, the $d$-wave Nambu Green's function transforms covariantly under all 8 operations of $C_{4v}$ (site permutations plus anomalous sign flip under $x\leftrightarrow y$). Folding the reduced BZ onto the irreducible $1/8$th wedge $0 < k_y \le k_x < \pi/2$ enables $N_{k,\mathrm{DMFT}}=24$ ($24\times 24$ reduced BZ) with only $78$ irreducible $k$-points (and $c$-axis $N_{k,xy}=32$ with $136$ points).
- **Diagnostic $N_b=5$ (18 spin-orbitals) and $N_b=6$ (20 spin-orbitals, $T=0$) solvers:** Adding a second bath orbital at $K=0$ ($N_b=5$) tests the non-superconducting $K=0$ channel, whereas adding a second independent bath orbital in **each** antinodal channel $K=X, Y$ ($N_b=6$, checking both $(N_{\mathrm{Nambu}}=10, K=0)$ and $(10, M)$ ground-state sectors—and verified separately against $N_{\mathrm{Nambu}} \in \{9,11\}$) yields
  $$\Delta_{X,11}^{(N_b=6)}(i\omega) = \sum_{\alpha=1}^2\!\left(\frac{V_{X\alpha}^2}{i\omega - e_{X\alpha}} + \frac{W_{X\alpha}^2}{i\omega + e_{X\alpha}}\right), \qquad \Delta_{X,12}^{(N_b=6)}(i\omega) = \sum_{\alpha=1}^2 V_{X\alpha} W_{X\alpha}\!\left(\frac{1}{i\omega - e_{X\alpha}} - \frac{1}{i\omega + e_{X\alpha}}\right).$$
  This allows a normal Mott insulator's lower and upper Hubbard bands ($e_{X1} > 0 > e_{X2}$) to be represented with $W_{X1} = W_{X2} = 0$, removing the mechanical one-pole $K=X,Y$ hybridization constraint of $N_b=4$. However, $N_b=6$ still retains a **single** bath pole in the $K=M=(\pi,\pi)$ channel ($\Delta_M(i\omega) = V_M^2/(i\omega - e_M)$), which admits distinct locally stable fits ($e_M < 0$ coupled to the lower Hubbard band vs $e_M > 0$ or $V_M = 0$ coupled to / decoupled from the upper Hubbard band) and thereby supports multi-branch coexistence near half filling.

### 3. Potthoff Self-Energy Functional Theory (SFT) Grand Potential & Thermodynamic Integration

To decide rigorously between coexisting normal/Mott and superconducting fixed points at fixed chemical potential $\mu$, we evaluate the $T=0$ grand potential per site $\omega_{\mathrm{SFT}} = \Omega_{\mathrm{SFT}}/4$ using Potthoff's Self-Energy Functional Theory (`cond-mat/0301137`, `cond-mat/0306278`; Sénéchal `0806.2690`, Sec. 4–6) extended to include the self-consistent inter-plaquette Fock Luttinger–Ward functional $\Phi_{\mathrm{inter}}^{\mathrm{Fock}}[G]$:

1. **Exact Luttinger–Ward decomposition:** Because the full interaction splits into intra-plaquette ($U, V_1, V_2$, treated exactly in the cluster-bath reference system $H'$) and inter-plaquette ($V_1\dots V_9$, treated in the Hartree–Fock conserving approximation $\Phi_{\mathrm{inter}}^{\mathrm{Fock}}[G] = \frac{1}{2 N_{\mathbf{k}}}\sum_{\mathbf{k}} \mathrm{Tr}[\Sigma^{\mathrm{Fock}}(\mathbf{k})\mathcal{G}(\mathbf{k})]$), the Legendre-transformed functional $F[\Sigma] = \Phi[G] - \mathrm{Tr}[\Sigma G]$ separates cleanly into $F_{\mathrm{cl}}[\Sigma_{\mathrm{cl}}] - \frac{1}{2 N_{\mathbf{k}}}\sum_{\mathbf{k}} \mathrm{Tr}[\Sigma^{\mathrm{Fock}}(\mathbf{k})\mathcal{G}(\mathbf{k})]$. Substituting $F_{\mathrm{cl}}[\Sigma_{\mathrm{cl}}]$ from the cluster-bath reference system $H'$ (whose decoupled-bath grand potential $\Omega_{\mathrm{bath}} = \sum_{\alpha=1}^{N_b} 2 e_\alpha \theta(-e_\alpha)$ must be subtracted) yields the exact SFT + inter-plaquette Fock grand potential per plaquette:
   $$\Omega_{\mathrm{SFT}} = \big(\Omega'_{\mathrm{phys}} - \Omega_{\mathrm{bath}}\big) - \int_0^\infty \frac{d\omega}{\pi}\!\left[\frac{1}{N_{\mathbf{k}}}\sum_{\mathbf{k}} \mathrm{Re}\ln\det\!\Big(G_{\mathrm{lat}}^{-1}(\mathbf{k}, i\omega)\,G'_{\mathrm{cl}}(i\omega)\Big)\right] - \frac{1}{2 N_{\mathbf{k}}}\sum_{\mathbf{k}}\mathrm{Tr}\!\big[\Sigma^{\mathrm{Fock}}(\mathbf{k})\,\mathcal{G}(\mathbf{k})\big],$$
   where $\mathcal{G}(\mathbf{k}) = G_{\mathrm{lat}}(\mathbf{k}, \tau=0^-) - \frac{1}{2}\mathbb{I}_8$ is the equal-time Nambu expectation matrix entering `eval_inter_fock_c4v`.
2. **Nambu particle-hole shift:** In our down-spin particle-hole representation ($d_{p} = c_{p\downarrow}^\dagger$), the operator $H'_{\mathrm{code}}$ differs from the physical grand Hamiltonian $H'_{\mathrm{phys}} = H' - \mu N_{\mathrm{cl}}$ by the exact constant shift $H'_{\mathrm{phys}} = H'_{\mathrm{code}} - 4\mu + \sum_{\alpha=1}^{N_b} e_\alpha$ (where $\mathrm{Tr}(t_c) = 0$). Combining this shift with $-\Omega_{\mathrm{bath}} = -\sum_\alpha 2 e_\alpha \theta(-e_\alpha)$ gives the remarkably clean identity:
   $$\Omega'_{\mathrm{phys}} - \Omega_{\mathrm{bath}} = E_0^{\mathrm{code}} - 4\mu + \sum_{\alpha=1}^{N_b} |e_\alpha|,$$
   with $\sum_\alpha |e_\alpha| = |e_0| + |e_M| + 2|e_X|$ for $N_b=4$ and $|e_0| + |e_M| + 2|e_{X1}| + 2|e_{X2}|$ for $N_b=6$.
3. **Analytic convergence & exact verification:** Because $\frac{1}{N_{\mathbf{k}}}\sum_{\mathbf{k}} H(\mathbf{k}) = h_{\mathrm{cc}}$ and $\frac{1}{N_{\mathbf{k}}}\sum_{\mathbf{k}} \Sigma^{\mathrm{Fock}}(\mathbf{k}) = 0$, the integrand $\frac{1}{N_{\mathbf{k}}}\sum_{\mathbf{k}} \mathrm{Re}\ln\det[G_{\mathrm{lat}}^{-1}(\mathbf{k}, i\omega) G'_{\mathrm{cl}}(i\omega)]$ decays as $O(\omega^{-2})$ as $\omega \to \infty$ with no linear divergence. We integrate over $\omega \in (0,\infty)$ using three-segment Gauss–Legendre quadrature ($[0, 0.5]$, $[0.5, 6.0]$, and $[6.0, \infty)$ via $u = 6/\omega$, 24 nodes per segment), which agrees with 40 nodes per segment to $\le 1.8\times 10^{-11}$ on interacting Bi2212 SC and Mott states (Section `4b-4`) and reproduces exact non-interacting ($U=V=0$, arbitrary SC baths) and anomalous BCS Hartree–Fock ($U=0, V_1=-2.5$) grand potentials to $\le 5.2\times 10^{-10}$ (Section `1a-sft`).
4. **Thermodynamic integration cross-check ($\omega_{\mathrm{TI}}$) and non-stationarity audit:** As emphasized by Sénéchal (`0806.2690`, Sec. 5.4 & 6.2), CDMFT fixes bath parameters by hybridization fitting rather than enforcing exact SFT stationarity $\partial \Omega_{\mathrm{SFT}}/\partial \mathbf{x}_{\mathrm{bath}} = 0$, so
   $$\frac{d\omega_{\mathrm{SFT}}}{d\mu} = -n_{\mathrm{lat}} + \frac{1}{4}\mathrm{Tr}\!\left[(G_{\mathrm{loc}} - G'_{\mathrm{cl}})\frac{\partial\Sigma_{\mathrm{cl}}}{\partial\mu}\right] + \sum_a \frac{\partial\omega_{\mathrm{SFT}}}{\partial x_a}\frac{dx_a}{d\mu}$$
   carries a finite-bath non-stationarity residual proportional to $G_{\mathrm{loc}} - G'_{\mathrm{cl}}$ (both fixed-bath $\partial_\mu\Sigma_{\mathrm{cl}}$ mismatch and bath-parameter drift along the CDMFT trajectory). In our $N_b=6$ solutions, this residual is $+0.0247$ on the Bi2212 SC branch ($8.00\to 8.05$, vs $+0.0033$ on Mott) and $+0.0199$ on the $\mathrm{CaCuO_2}$ SC branch ($7.65\to 7.70$, vs $+0.0020$ on Mott), which quantitatively accounts for $|\Delta\omega_{\mathrm{SFT}}|$ being $\sim 4\times$ (Bi2212) and $\sim 6\times$ ($\mathrm{CaCuO_2}$) larger than $|\Delta\omega_{\mathrm{TI}}|$. To ensure our branch decision cannot be an artifact of this residual, we independently cross-check every Mott-vs-SC coexistence window by **exact thermodynamic integration** of $\frac{\partial \omega}{\partial \mu} = -n = -(1 - p)$ from a common Mott endpoint $\mu_{\mathrm{Mott}}$ ($\mu=8.20$ in Bi2212, $\mu=7.80$ in $\mathrm{CaCuO_2}$) on consistent $96\times 48, \beta=80$ grids:
   $$\Delta\omega_{\mathrm{TI}}(\mu) = \big[\omega_{\mathrm{SC}}(\mu) - \omega_{\mathrm{NM}}(\mu)\big]_{\mathrm{TI}} = \Delta\omega_{\mathrm{SFT}}(\mu_{\mathrm{Mott}}) + \int_{\mu}^{\mu_{\mathrm{Mott}}} \big(p_{\mathrm{NM}}(\mu') - p_{\mathrm{SC}}(\mu')\big)\,d\mu',$$
   evaluated using both $n_{\mathrm{lat}}$ and $n_{\mathrm{imp}}$ and against both the $e_M > 0 / V_M=0$ Mott branch and the $e_M < 0$ normal branch (where $\Delta\omega_{\mathrm{SFT}}(\mu_{\mathrm{Mott}}) \equiv 0$).

### 4. Converged Matsubara Quadrature, Gauge-Covariant Stiffness, and Anderson Fock Acceleration

High-frequency Matsubara sums are evaluated without truncation bias by summing explicitly up to $\omega_{\mathrm{cut}}$, treating the static asymptote $\Sigma_\infty = \operatorname{Re}\Sigma(i\cdot 10^3|t_1|)$ analytically via $-\frac{1}{2}\tanh(\frac{\beta}{2}E_{\mathbf{k}\alpha})$, and integrating the remaining $O(\omega_n^{-2})$ tail on $u=\omega_{\mathrm{cut}}/\omega \in (0,1]$ by Gauss–Legendre quadrature. At $T=0$ ($\beta_{\mathrm{eval}}=80$), $\omega_{\mathrm{cut}}=2.0, n_{\mathrm{GL}}=14$ agrees with $\omega_{\mathrm{cut}}=12.0, n_{\mathrm{GL}}=24$ to $|\Delta p_{\mathrm{lat}}| = 5.18\times 10^{-6}$ and $|\Delta D_s| = 4.83\times 10^{-8}$; at $T>0$, $\omega_{\mathrm{cut}}=3.0, n_{\mathrm{GL}}=14$ covers all bath-fitting frequencies ($\omega_n \le 3.0$) explicitly and reuses the converged finite-$T$ self-energy directly for stiffness evaluation.

Following Wang et al. (`arXiv:2611.39040`), we compute $D_{s,\parallel} = \left.\frac{\partial J_x}{\partial A_x}\right|_{A_x=0}$ at $A_x = 0.01$ with Peierls phases $t_{ij} \to t_{ij} e^{-iA_x(r_{ix}-r_{jx})}$, gauge-covariant cluster self-energy twist
$$\Sigma_{ij}(i\omega_n; A_x) = V_i(A_x)\,\Sigma_{ij}(i\omega_n; 0)\,V_j^\dagger(A_x), \qquad V_i(A_x) = \exp\!\left(-i\tau_3 A_x \rho_{ix}\right),$$
and full self-consistent reconvergence of $\Sigma^{\mathrm{Fock}}(\mathbf{k}; A_x)$ via Anderson acceleration (residual $< 2\times 10^{-6}$). Exploiting exact $k_y \to -k_y$ reflection symmetry at finite $A_x$ (verified to $1.47\times 10^{-15}$) halves the $k$-grid cost without approximation, enabling production stiffness grids of **$128\times 64$** at $T \le 0.015\,|t_1|$ and **$96\times 48$** at $T \ge 0.025\,|t_1|$. Out-of-plane stiffness $D_{s,\perp}$ uses $32\times 16$ $C_{4v}$ meshes ($N_{k_z}=16$ for infinite-layer $\mathrm{CaCuO_2}$; $16\times 16$ Nambu bilayer matrix with $t_0^l\dots t_4^l$ for Bi2212).

Our $d$-wave pairing amplitude $F_{\mathrm{in}} = 4\sqrt{2}\,|\langle c_{0\uparrow}c_{1\downarrow}\rangle|$ matches the normalization of Schmid et al. (`2303.06672`, Eqs. 2–3), so $F_{\mathrm{in}}$ is directly comparable to $F_{\mathrm{SC}}^\infty = \sqrt{\bar{P}_d^\infty}$. Regarding doping definitions, periodizing the cluster Green's function gives $G_{\mathrm{per}}(\mathbf{k}, i\omega_n) = \frac{1}{4}\sum_{i,j} e^{-i\mathbf{k}\cdot(\boldsymbol{\rho}_i-\boldsymbol{\rho}_j)} G_{ij}(\mathbf{k}, i\omega_n)$; because the off-diagonal phase factors integrate to zero over the full Brillouin zone by crystal translation invariance, the periodized lattice filling equals the cluster-trace lattice filling identically ($p_{\mathrm{per}} \equiv p_{\mathrm{lat}}$, verified numerically to $6.94\times 10^{-18}$ on a $32\times 32$ full-BZ mesh).

### 5. Phase-Ordering Thresholds: Bare BKT, Classical XY Monte Carlo, and Vortex-Core Sensitivity

Mapping $J_\parallel(T) = \frac{1}{4} D_{s,\parallel}(T)$ and $\eta = D_{s,\perp}/D_{s,\parallel}$ onto $\mathcal{H}_{\mathrm{XY}} = -J_\parallel\sum_{\langle ij\rangle_\parallel}\cos(\theta_i-\theta_j) - J_\perp\sum_{\langle ij\rangle_\perp}\cos(\theta_i-\theta_j)$, we evaluate $T_c = \frac{r_{\mathrm{eff}}}{4} D_{s,\parallel}(T_c)$ under three clearly distinguished levels:
1. **Bare 2D-BKT (`2611.39040` baseline):** $r_{\mathrm{BKT}} = \pi/2 = 1.5708$.
2. **Parameter-free classical XY (directly verified by internal Monte Carlo):**
   - Single-layer 2D XY ($N_\ell=1$: Hg1201, Bi2201): $r_{\mathrm{2D}} = 0.89294(8)$ (`cond-mat/0502556`; internal checkerboard Metropolis + over-relaxation MC: $0.9030$).
   - Coupled-bilayer XY ($N_\ell=2$: Bi2212 at converged $\eta_{\mathrm{bi}} = 0.05316$): internal Weber–Minnhagen finite-size extrapolation at $\eta_{\mathrm{bi}} = 0.053$ gives $r_{\mathrm{bi}} = 1.0350$ ($+15.9\%$ above 2D XY; used directly as $r_{\mathrm{XY}} = 1.0350$).
   - Anisotropic 3D XY ($N_\ell=\infty$: $\mathrm{CaCuO_2}$ at converged $\eta = 0.00647$): internal aspect-ratio-preserving Binder crossing $(12,12,4)$ vs $(24,24,8)$ at $\eta=0.006$ gives $r_{\mathrm{3D}} = 1.0909$ ($+22.2\%$ above 2D XY; used as $r_{\mathrm{XY}} = 1.0900$; isotropic $\eta=1$ check gives $2.1844$ vs `cond-mat/0010360` $2.20184$). Integrating Eqs. (10)–(13) of Benfatto, Castellani, and Giamarchi (`cond-mat/0609287`) at $\eta = 0.0065$ yields $T_{\mathrm{KT}}/J(0) = 1.0898$ and $T_c/J(0.0065) = 1.4682$ ($1.347\times$ boost).
3. **Phenomenological reduced vortex-core energy sensitivity ($T_c^{\mathrm{low\text{-}\mu_v}}$):** In the Kosterlitz RG formulation reviewed in `cond-mat/0609287`, the vortex-core energy $\mu_v$ enters the fugacity $g_u = 2\pi e^{-\beta \mu_v}$ as a phenomenological parameter that depends on microscopic core physics (while `0609287` itself infers $\mu_v > \mu_{\mathrm{XY}}$ in layered YBCO to explain the absence of a sharp BKT jump, reducing $\mu_v$ below the classical XY value $\mu_v^{\mathrm{XY}} \approx \frac{\pi^2}{4}J$ increases vortex proliferation). Solving 1-loop Kosterlitz RG gives $r_{\mathrm{KRG}}(\frac{\pi^2}{4}J) = 0.8534$ (within $4.4\%$ of 2D XY MC $0.8929$) and $r_{\mathrm{KRG}}(1.0\,J) = 0.5031$. We report $T_c^{\mathrm{low\text{-}\mu_v}}$ using $r_{\mathrm{eff}} = 0.5031 \times (r_{\mathrm{XY}}/0.8929)$ strictly as a **phenomenological sensitivity test** of an assumed reduced core energy $\mu_v = 1.0\,J$, separated from the parameter-free classical XY results.

---

## Verification

All calculations, exactness checks (including Potthoff SFT+Fock exactness on non-interacting and anomalous BCS-HF systems), grid-convergence scans, classical XY Monte Carlo runs, $T=0$ tables, experimental tests, $N_b=4$ vs $N_b=6$ multi-seed bistability sweeps, unassisted cross-seed convergence tests, grand-potential ($\omega_{\mathrm{SFT}}$ & $\omega_{\mathrm{TI}}$) branch decisions and SFT non-stationarity audits, Boltzmann–Lehmann thermal audits, and finite-$T$ domes are independently reproduced from scratch by `/workspace/submission/PC-004272/verify.py` (Python 3, stdlib + `numpy` + `scipy` only, zero network calls, zero external files). Running `(cd /tmp && python3 -W error /workspace/submission/PC-004272/verify.py)` completes with **exit code 0**, zero warnings, and wall time **195.5 s** (173.6 s unified parallel pool on 10 workers), verifying every fixed-point residual (59 $T=0$ points: max residual $2.25\times 10^{-4}$; 49 $N_b=6$ multi-branch points: max residual $1.4\times 10^{-4}$; 6 unassisted $N_b=6$ cross-seed runs; 155 finite-$T$ points across 39 doping curves: median residual $1.53\times 10^{-4}$, max $1.82\times 10^{-3}$).

### 1. Exactness, Symmetry, Quadrature, Momentum-Grid Convergence, and Classical XY MC

| Verification Check | Verified Quantity | Result |
| :--- | :--- | :--- |
| Non-interacting & decoupled exactness (`1a`) | $N_b=4$ ($U=V=0$); $N_b=6$ ($U=V=0$); $N_b=6_{\mathrm{dec}}$ vs $N_b=4$ ($U=8,V_1=1.8,V_2=1$) | $\max|\Sigma|=1.328\times 10^{-13}$; $3.924\times 10^{-12}$; $\max|\Delta G|=1.213\times 10^{-11}$ |
| Potthoff SFT + Fock exactness (`1a-sft`) | $U=V=0$ ($N_b=4, 6$); anomalous BCS-HF ($\max|\Sigma^{12}|=0.119$) | $|\Delta\omega|=5.17\times 10^{-10}$, $5.16\times 10^{-10}$; $|\Delta\omega|=4.14\times 10^{-10}$ |
| SFT quadrature convergence (`4b-4`) | Bi2212 $\mu=8.00$ ($n_{\mathrm{GL}}=24$ vs $40$ per segment) | $|\Delta\omega_{\mathrm{SC}}|=1.26\times 10^{-11}$, $|\Delta\omega_{\mathrm{Mott}}|=1.82\times 10^{-11}$ |
| Exact $k_y/k_x$ reflection symmetry (`1b`) | Hg1201 $\mu=5.45$ ($48\times 24$ sym vs full) | $|\Delta D_s^{\mathrm{twist}}| = 1.47\times 10^{-15}$ |
| Layered 3D-XY & Kosterlitz RG (`1c`, `0609287`) | $T_{\mathrm{KT}}/J(0)$, $T_c/J(0.0065)$; $r_{\mathrm{KRG}}(\frac{\pi^2}{4}J)$, $r_{\mathrm{KRG}}(1.0\,J)$ | $1.0898$, $1.4682$ ($1.347\times$); $0.8534$, $0.5031$ |
| Matsubara GL-tail quadrature (`1d`) | $\omega_{\mathrm{cut}}=2.0$ ($n_{\mathrm{GL}}=14$) vs $12.0$ ($24$) | $|\Delta p_{\mathrm{lat}}| = 5.18\times 10^{-6}$, $|\Delta D_s| = 4.83\times 10^{-8}$ |
| $K=0$ bath check (`1f-a`, $\mathrm{CaCuO_2}$ $\mu=6.00$) | $N_b=4 \to 5$ ($96\times 48$) | $F_{\mathrm{in}}: 0.1220\to 0.1201$ ($1.5\%$); $D_s: 0.1593\to 0.1592$ ($0.1\%$) |
| Classical XY Monte Carlo (`1f-b`) | 2D / Bi2212 bi ($\eta=0.053$) / $\mathrm{CaCuO_2}$ 3D ($\eta=0.006$) / iso 3D | $0.9030$ / $1.0350$ ($+15.9\%$) / $1.0909$ ($+22.2\%$) / $2.1844$ |
| Normal-state gauge invariance (`1g`, $128\times 64$) | $\mathrm{CaCuO_2}$ $(D_{s,\parallel}, D_{s,\perp})$; Bi2212 $(D_{s,\parallel}, D_{s,\perp})$ | $(-2.5\times 10^{-5}, 9.30\times 10^{-9})$; $(-2.2\times 10^{-5}, -1.24\times 10^{-18})$ |

#### Momentum-Grid Convergence Study (`1e`)

| Test Case | $48\times 12$ | $64\times 32$ | $96\times 48$ | $128\times 64$ | $192\times 96$ (ref) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Hg1201 $\mu=5.45$ ($N_{k,\mathrm{DMFT}}=12$) | $0.21633$ ($-15.43\%$) | $0.25583$ ($+0.01\%$) | $0.25663$ ($+0.32\%$) | $0.25567$ ($-0.05\%$) | $0.25581$ |
| Hg1201 $\mu=5.15$ ($N_{k,\mathrm{DMFT}}=12$) | $0.26582$ ($+11.80\%$) | $0.24288$ ($+2.15\%$) | $0.23978$ ($+0.84\%$) | $0.23788$ ($+0.04\%$) | $0.23777$ |
| $\mathrm{CaCuO_2}$ $\mu=5.75$ ($N_{k,\mathrm{DMFT}}=12$) | $0.22020$ ($-5.48\%$) | $0.23101$ ($-0.84\%$) | $0.23310$ ($+0.05\%$) | $0.23297$ ($-0.00\%$) | $0.23298$ |
| Hg1201 $\mu=5.45$ ($N_{k,\mathrm{DMFT}}=24$) | $0.22560$ ($-14.17\%$) | $0.26395$ ($+0.42\%$) | $0.26418$ ($+0.51\%$) | **$0.26266$ ($-0.07\%$)** | $0.26285$ |
| Hg1201 $\mu=5.15$ ($N_{k,\mathrm{DMFT}}=24$) | $0.26220$ ($+12.51\%$) | $0.23763$ ($+1.97\%$) | $0.23498$ ($+0.83\%$) | **$0.23339$ ($+0.14\%$)** | $0.23305$ |
| $\mathrm{CaCuO_2}$ $\mu=5.75$ ($N_{k,\mathrm{DMFT}}=24$) | $0.21454$ ($-5.47\%$) | $0.22603$ ($-0.41\%$) | $0.22707$ ($+0.05\%$) | **$0.22695$ ($-0.00\%$)** | $0.22696$ |
| Finite-$T$ Hg1201 $\mu=5.45$, $T=0.015$ | $0.22980$ ($-10.61\%$) | $0.25861$ ($+0.60\%$) | $0.25760$ ($+0.21\%$) | **$0.25706$** (ref) | — |
| Finite-$T$ Hg1201 $\mu=5.45$, $T=0.025$ | $0.15306$ ($-6.34\%$) | $0.16290$ ($-0.32\%$) | **$0.16349$ ($+0.04\%$)** | $0.16342$ (ref) | — |

*Additional convergence checks (`1e`): (i) $N_{k,\mathrm{DMFT}} = 24 \to 32$ on $128\times 64$ changes $D_s$ by only $0.02\%$ (Hg1201 $\mu=5.45$: $0.26266 \to 0.26260$; $\mathrm{CaCuO_2}$ $\mu=5.75$: $0.22695 \to 0.22691$); (ii) $c$-axis mesh $N_{k,xy} \times N_{k_z}$: $\mathrm{CaCuO_2}$ $\mu=5.95$ goes $12\times 16=0.001521$ ($+8.35\%$) $\to 24\times 16=0.001405$ ($+0.05\%$) $\to 32\times 16=0.001404$; Bi2212 $\mu=6.45$ goes $12\times 16=0.008745$ ($+1.17\%$) $\to 24\times 16=0.008634$ ($-0.12\%$) $\to 32\times 16=0.008644$.*

### 2. Quantitative Benchmarks vs `2611.39040` and `2303.06672` (`Section 2`)

- **Generic Hubbard benchmark (`2a`, $U/t=8, t'=-0.3t, t''=0.2t, V=0$) vs Wang et al. (`2611.39040` iNORG Fig. 1):** $p=0.04$: $0.091$ vs $0.085$ ($+7.3\%$); $p=0.07$: $0.136$ vs $0.150$ ($-9.3\%$); $p=0.08$: $0.149$ vs $0.173$ ($-14.1\%$); $p=0.10$: $0.171$ vs $0.201$ ($-14.8\%$); $p=0.13$: $0.193$ vs $0.220$ ($-12.4\%$); $p=0.16$: $0.204$ vs $0.225$ ($-9.5\%$).
- ***Ab initio* $\mathrm{CaCuO_2}$ $F_{\mathrm{SC}}(\delta)$ (`2b`) vs Schmid et al. (`2303.06672` Table II):**

| $\delta$ | Schmid mVMC $F_{\mathrm{SC}}^\infty$ | Extended-Hubbard $F_{\mathrm{in}}$ (diff) | $V=0$ $F_{\mathrm{in}}$ (diff) | Extended-Hubbard $D_s(0)$ |
| :---: | :---: | :---: | :---: | :---: |
| 0.028 | 0.118 | **0.122** ($+0.004$) | 0.151 ($+0.033$) | 0.0884 |
| 0.045 | 0.137 | **0.123** ($-0.014$) | 0.156 ($+0.019$) | 0.1087 |
| 0.087 | 0.133 | **0.125** ($-0.008$) | 0.162 ($+0.029$) | 0.1734 |
| 0.101 | 0.132 | **0.122** ($-0.010$) | 0.163 ($+0.031$) | 0.1921 |
| 0.125 | 0.116 | **0.108** ($-0.008$) | 0.161 ($+0.045$) | 0.2187 |
| 0.167 | 0.088 | **0.070** ($-0.018$) | 0.148 ($+0.060$) | 0.2092 |
| 0.208 | 0.062 | **0.043** ($-0.019$) | 0.120 ($+0.058$) | 0.1331 |
| 0.247 | 0.040 | **0.010** ($-0.030$) | 0.093 ($+0.053$) | 0.0446 |
| **RMSE** | — | **0.0161** | **0.0434** ($2.70\times$ worse) | — |

- **Double-occupancy energy $E_U(\delta)$ (`2c`) vs Schmid Table IV:** $E_U(\delta) = 0.2174 - 0.2349\,\delta - 0.6702\,\delta^2\text{ eV}$ (matching Schmid Table IV's linear slope $-0.2249$ within $4.4\%$ and reproducing its convex $c_2 < 0$ curvature: $0.3412 - 0.2249\,\delta - 1.4749\,\delta^2\text{ eV}$).
- **Static Fock signature & dual opposite role of $V_{ij}$ (`2d`, `2e`):** At $\mathrm{CaCuO_2}$ ($\mu=6.55, p_{\mathrm{lat}}=0.075$), $\Sigma^{11}_{01}(\infty) = -0.3190\,|t_1|$ and $\Sigma^{12}_{01}(\infty) = -0.0490\,|t_1|$. At fixed $\alpha=1.2$ and matched doping ($p_{\mathrm{lat}} = 0.095 \to 0.097$), ramping $\xi = 0.0 \to 0.6 \to 1.2$ drives $F_{\mathrm{in}}$ **down** ($0.1407 \to 0.1157 \to 0.1030$, $-26.8\%$) while driving $D_s$ **up** ($0.1127 \to 0.1205 \to 0.1431$, $+27.0\%$) and double occupancy **up** ($0.0225 \to 0.0277 \to 0.0341$, $+51.6\%$). Varying $\alpha = 0.8 \to 1.0 \to 1.2$ at $\xi=1.0$ reproduces Mott stiffness suppression ($D_s: 0.3237 \to 0.2005 \to 0.1204$; $Z_{\mathrm{an}}: 0.399 \to 0.241 \to 0.160$) alongside gap growth ($\Delta_{\mathrm{sc}}: 51.9 \to 110.2 \to 128.4\text{ meV}$).

### 3. Near-Half-Filling ($p < 0.04$) Multi-Seed Bistability, Grand-Potential Decision, and Thermal Audit (`Section 4`)

- **Doping identity (`4a`):** At Bi2212 $\mu=8.00$ ($32\times 32$ full BZ), $|\langle G_{\mathrm{per}}(\mathbf{k}, i\omega_0)\rangle - \frac{1}{4}\mathrm{Tr}\,G_{\mathrm{loc}}(i\omega_0)| = 6.94\times 10^{-18}$, proving $p_{\mathrm{per}} \equiv p_{\mathrm{lat}}$ identically.
- **$N_b=4$ branch/seed sensitivity with $\omega_{\mathrm{SFT}}$ (`4a`):**
  - Bi2212 $\mu=8.00$: `NORM` ($p_{\mathrm{lat}}=-0.0105, \omega_{\mathrm{SFT}}=-5.879383$) vs `TINY_SEED`/`STRG_SEED`/`SC_CONT` ($p_{\mathrm{lat}}=+0.0004, F_{\mathrm{in}}=0.0733, D_s=0.0273, \omega_{\mathrm{SFT}}=-5.883003$, $\Delta\omega=-0.003619$).
  - $\mathrm{CaCuO_2}$ $\mu=7.65$: `NORM` ($p_{\mathrm{lat}}=-0.0157, \omega_{\mathrm{SFT}}=-5.812634$) vs `TINY_SEED` ($F_{\mathrm{in}}=0.0162, \Delta\omega=-0.000058$) vs `STRG_SEED` ($F_{\mathrm{in}}=0.0317, \Delta\omega=-0.000198$).
  - $\mathrm{CaCuO_2}$ $\mu=7.35$: `NORM` ($p_{\mathrm{lat}}=-0.0103, \omega_{\mathrm{SFT}}=-5.511536$) vs `TINY_SEED`/`SC_CONT` ($p_{\mathrm{lat}}=+0.0076, F_{\mathrm{in}}=0.1087, D_s=0.0574, \omega_{\mathrm{SFT}}=-5.521531, \Delta\omega=-0.009995$) vs `STRG_SEED` ($p_{\mathrm{lat}}=+0.0012, F_{\mathrm{in}}=0.0978, D_s=0.0420, \omega_{\mathrm{SFT}}=-5.518556, \Delta\omega=-0.007020$): $\omega_{\mathrm{SFT}}$ selects the `SC_CONT`/`TINY_SEED` branch.

#### A. Unassisted $N_b=6$ Cross-Seed & Local-Stability Runs (`4b-1`, $N_{k,\mathrm{DMFT}}=24$, $96\times 48$ stiffness)

| Test Run | Seed $\to$ Final $(W_1, W_2)$ | $p_{\mathrm{lat}}$ | $F_{\mathrm{in}}$ | $D_s$ | $e_M, V_M$ | $\omega_{\mathrm{SFT}}$ ($|t_1|$) | Outcome |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `Bi2212_8.00_from_7.85SC` | $(+0.2541, +0.2984) \to (+0.2195, +0.2282)$ | $+0.0132$ | $0.0611$ | $0.02835$ | $-0.25, 0.403$ | **$-5.886966$** | Converges to SC branch (reproduces reviewer) |
| `Bi2212_8.00_from_MottVM0` | $(+0.0040, +0.0040) \to (+0.0036, +0.0030)$ | $-0.0035$ | $0.0009$ | $0.00000$ | $+0.89, 0.000$ | $-5.881966$ | Locally stable Mott (higher $\omega_{\mathrm{SFT}}$ by $+0.00500$) |
| `Bi2212_8.00_from_NORMneg` | $(+0.0040, +0.0040) \to (+0.2197, +0.2284)$ | $+0.0133$ | $0.0611$ | $0.02837$ | $-0.25, 0.403$ | **$-5.886970$** | Tiny seed on $e_M<0$ normal grows to same SC |
| `CaCuO2_7.65_from_MottPos` | $(+0.0050, +0.0050) \to (+0.0038, +0.0042)$ | $-0.0030$ | $0.0012$ | $0.00001$ | $+1.44, 0.173$ | $-5.816256$ | Locally stable Mott (higher $\omega_{\mathrm{SFT}}$ by $+0.00228$) |
| `CaCuO2_7.65_from_NORMneg` | $(+0.0050, +0.0050) \to (+0.1822, +0.2197)$ | $+0.0050$ | $0.0618$ | $0.02188$ | $-0.26, 0.320$ | **$-5.818531$** | Tiny seed on $e_M<0$ normal grows to `SC(eM<0)` |
| `CaCuO2_7.05_from_MottPos` | $(+0.0050, +0.0050) \to (+0.2644, +0.4136)$ | $+0.0552$ | $0.0964$ | $0.09511$ | $+0.65, 0.621$ | **$-5.247842$** | Unique SC fixed point at finite doping ($p \ge 0.05$) |

#### B. Full $N_b=6$ Bi2212 Coexistence & Grand-Potential Decision (`4b-2`, $N_{k,\mathrm{DMFT}}=24$)

| $\mu$ | SC $p_{\mathrm{imp}}$ | SC $p_{\mathrm{lat}}$ | $F_{\mathrm{in}}$ | $D_s$ | $\omega_{\mathrm{SFT}}(\mathrm{SC})$ | Mott($V_M=0$) $p_{\mathrm{lat}}$ | $\omega_{\mathrm{SFT}}(\mathrm{Mott})$ | $\Delta\omega_{\mathrm{SFT}}(\mathrm{SC}-\mathrm{M})$ | Winner |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 7.85 | $+0.0278$ | $+0.0293$ | 0.0708 | 0.04577 | $-5.743410$ | $-0.0038$ | $-5.731838$ | $-0.011572$ | **SC** |
| **8.00** | **$+0.0165$** | **$+0.0132$** | **0.0611** | **0.02837** | **$-5.886968$** | **$-0.0035$** | **$-5.881965$** | **$-0.005003$** | **SC** |
| 8.05 | $+0.0124$ | $+0.0085$ | 0.0546 | 0.02147 | $-5.935192$ | $-0.0034$ | $-5.931976$ | $-0.003216$ | **SC** |
| 8.10 | $+0.0080$ | $+0.0035$ | 0.0448 | 0.01360 | $-5.983623$ | $-0.0034$ | $-5.981978$ | $-0.001645$ | **SC** |
| **8.13** | **$+0.0051$** | **$+0.0004$** | **0.0358** | **0.00831** | **$-6.012790$** | **$-0.0034$** | **$-6.011977$** | **$-0.000813$** | **SC** |
| 8.15 | $+0.0032$ | $-0.0018$ | 0.0266 | 0.00446 | $-6.032278$ | $-0.0034$ | $-6.031975$ | $-0.000303$ | **SC** |
| 8.16 | $+0.0022$ | $-0.0029$ | 0.0199 | 0.00244 | $-6.042037$ | $-0.0034$ | $-6.041974$ | $-0.000063$ | **SC** |
| 8.17 | $+0.0012$ | $-0.0040$ | 0.0078 | 0.00037 | $-6.051808$ | $-0.0033$ | $-6.051973$ | $+0.000165$ | **Mott** |
| 8.20 | $+0.0009$ | $-0.0042$ | 0.0002 | 0.00000 | $-6.081813$ | $-0.0033$ | $-6.081970$ | $+0.000157$ | **Mott** |

*Bi2212 crossings vs `Mott(VM=0)`: $\mu_c^{\mathrm{SFT}} = 8.1627$, $\mu_c^{\mathrm{TI}}(n_{\mathrm{lat}}) = 8.1078$, $\mu_c^{\mathrm{TI}}(n_{\mathrm{imp}}) = 8.0914$ (at $\mu=8.13$ [$p_{\mathrm{lat}}=+0.0004$], $\Delta\omega_{\mathrm{SFT}} = -0.000813$ favors SC, while $\Delta\omega_{\mathrm{TI}}$ vs `Mott(VM=0)` is $+0.000118/+0.000179$ and vs coupled `NORM(eM<0)` remains $<0$). Consistent $96\times 48, \beta=80$ thermodynamic integration ($\mu=8.20 \to 8.00$, 8-pt): vs `Mott(VM=0)` gives $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{lat}}) = -0.001229$, $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{imp}}) = -0.000881$; vs `NORM(eM<0)` gives $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{lat}}) = -0.001573$, $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{imp}}) = -0.001404$ (all strictly $< 0$, confirming SC wins). Non-stationarity audit ($8.00 \to 8.05$): SC $-\Delta\omega_{\mathrm{SFT}}/\Delta\mu = 0.9645$ vs $n_{\mathrm{lat}}=0.9891$ (residual $+0.0247$) vs Mott $1.0002$ vs $1.0035$ ($+0.0033$), quantitatively explaining the $4\times$ SFT-vs-TI magnitude gap. At finite doping in Bi2212 $N_b=6$: $\mu=7.65$ `SC(eM<0)` ($p_{\mathrm{lat}}=+0.0493, F_{\mathrm{in}}=0.0766, D_s=0.06734, \omega_{\mathrm{SFT}}=-5.554640$) beats `SC(eM>0)` ($\omega_{\mathrm{SFT}}=-5.552845$); at optimal $\mu=6.45$, $p_{\mathrm{lat}}=+0.1405, F_{\mathrm{in}}=0.0616, D_s=0.12462$ ($\lambda_{ab}^{-2}=34.1\,\mu\mathrm{m}^{-2}$).*

#### C. Full $N_b=6$ $\mathrm{CaCuO_2}$ Multi-Branch Coexistence & Grand-Potential Decision (`4b-3`, $N_{k,\mathrm{DMFT}}=24$)

| $\mu$ | `SC(eM<0)` $p_{\mathrm{lat}}$ | $F_{\mathrm{in}}$ | $D_s$ | $\omega_{\mathrm{SFT}}(\mathrm{SC}_{e_M<0})$ | `SC(eM>0)` $p_{\mathrm{lat}}$ | $F_{\mathrm{in}}$ | $\omega_{\mathrm{SFT}}(\mathrm{SC}_{e_M>0})$ | NORM $p_{\mathrm{lat}}$ | $\omega_{\mathrm{SFT}}(\mathrm{NM})$ | Winner |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 7.35 | $+0.0290$ | 0.0961 | 0.06923 | **$-5.530157$** | $+0.0253$ | 0.0896 | $-5.528563$ | $+0.0023$ | $-5.516073$ | **SC($e_M<0$)** |
| 7.50 | $+0.0170$ | 0.0851 | 0.04759 | **$-5.673397$** | $+0.0110$ | 0.0720 | $-5.671292$ | $-0.0028$ | $-5.665789$ | **SC($e_M<0$)** |
| 7.60 | $+0.0089$ | 0.0717 | 0.03085 | **$-5.769921$** | $+0.0014$ | 0.0445 | $-5.767589$ | $-0.0035$ | $-5.766004$ | **SC($e_M<0$)** |
| **7.65** | **$+0.0050$** | **0.0617** | **0.02186** | **$-5.818530$** | — | — | — | **$-0.0030$** | **$-5.816255$** | **SC($e_M<0$)** |
| **7.70** | **$+0.0011$** | **0.0475** | **0.01234** | **$-5.867381$** | — | — | — | **$-0.0029$** | **$-5.866302$** | **SC($e_M<0$)** |
| 7.75 | $-0.0029$ | 0.0204 | 0.00215 | **$-5.916482$** | — | — | — | $-0.0028$ | $-5.916338$ | **SC($e_M<0$)** |
| 7.80 | $-0.0037$ | 0.0002 | 0.00000 | $-5.966382$ | — | — | — | $-0.0026$ | $-5.966367$ | **Mott** |

*$\mathrm{CaCuO_2}$ thermodynamic integration cross-check ($\mu=7.80 \to 7.65$): vs `Mott(eM>0)` (including endpoint offset $\Delta\omega(7.80)=-0.000015$) gives $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{lat}}) = -0.000382$, $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{imp}}) = -0.000258$; vs `NORM(eM<0)` gives $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{lat}}) = -0.000487$, $\Delta\omega_{\mathrm{TI}}(n_{\mathrm{imp}}) = -0.000456$ (all strictly $< 0$, confirming `SC(eM<0)` wins). At $\mu=7.70$ ($p_{\mathrm{lat}}=+0.0011$), `SC(eM<0)` still wins under all TI metrics ($-0.000083/-0.000017$ vs `Mott(eM>0)`, $-0.000156$ vs `NORM(eM<0)`). Non-stationarity audit ($7.65 \to 7.70$): SC $-\Delta\omega_{\mathrm{SFT}}/\Delta\mu = 0.9770$ vs $n_{\mathrm{lat}}=0.9970$ (residual $+0.0199$) vs Mott $1.0009$ vs $1.0030$ ($+0.0020$), quantitatively explaining the $6\times$ SFT-vs-TI magnitude gap. At finite doping ($p \ge 0.05$), $\mathrm{CaCuO_2}$ $N_b=6$ yields a unique SC fixed point confirming pairing-vs-stiffness separation: $\mu=7.05$ ($p_{\mathrm{lat}}=+0.0552, F_{\mathrm{in}}=0.0964, D_s=0.09513$) $\to$ $\mu=6.55$ ($p_{\mathrm{lat}}=+0.0979, F_{\mathrm{in}}=0.0909$ [$-5.7\%$], $D_s=0.15939$ [$+67.5\%$]).*

- **Boltzmann–Lehmann thermal truncation audit (`4c`, $\mathrm{CaCuO_2}$ $\mu=6.55, p=0.075$):** The number of eigenstates with Boltzmann weight $p_m \ge 10^{-3}$ rises from $24$ ($T=0.035, 212\text{ K}$; default `k_map` partition-function coverage $99.64\%$) to $32$ ($T=0.045, 272\text{ K}$; $98.31\%$), $43$ ($T=0.056, 339\text{ K}$; $95.21\%$), $68$ ($T=0.070, 424\text{ K}$; $89.28\%$), and $88$ ($T=0.090, 545\text{ K}$; $79.33\%$). Thus underdoped $T_c^{\mathrm{MF}}$ above $T = 0.056\,|t_1|$ cannot be reliably extracted with default ED thermal truncation and is reported strictly as a lower bound.

### 4. Converged $T=0$ and Finite-$T$ Domes, Stiffness Decomposition, and Experimental Tests (`Sections 3 & 5`)

#### A. $\mathrm{CaCuO_2}$ Full Extended-Hubbard Converged Dome (`*` denotes $p<0.04$ $N_b=4$ Mott-boundary diagnostic regime)

| $\mu$ | $p_0^{\mathrm{lat}}$ | $p_T^{\mathrm{lat}}$ | $F_{\mathrm{in}}(0)$ | $\Delta_{\mathrm{sc}}$ (meV) | $Z_{\mathrm{an}}$ | $D_s(0)$ | $D_s^{\mathrm{tw}}/D_s^{\mathrm{bu}}$ | $D_s^{\mathrm{tw}}/(Z D_0)$ | $\lambda_{ab}^{-2}$ ($\mu\mathrm{m}^{-2}$) | $T_c^{\mathrm{MF}}$ | $T_c^{\mathrm{BKT}}$ | $T_c^{\mathrm{3D\text{-}XY}}$ | $T_c^{\mathrm{low\text{-}\mu_v}}$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 7.35$^*$ | 0.008 | 0.008 | 0.1087 | 173.4 | 0.144 | 0.0574 | 0.263 | 0.39 | 43.7 | $>339\text{ K}$ | 136.0 K | 94.5 K | 53.3 K |
| 7.05$^*$ | 0.027 | 0.027 | 0.1218 | 170.0 | 0.162 | 0.0870 | 0.387 | 0.53 | 66.3 | $>339\text{ K}$ | 203.5 K | 143.0 K | 80.9 K |
| 6.80 | 0.053 | 0.052 | 0.1236 | 155.7 | 0.176 | 0.1182 | 0.514 | 0.67 | 90.0 | $>339\text{ K}$ | 245.7 K | 182.8 K | 108.1 K |
| 6.55 | 0.075 | 0.075 | **0.1267** | 138.4 | 0.200 | 0.1574 | 0.626 | 0.79 | 119.9 | $>339\text{ K}$ | **274.2 K** | 219.5 K | 136.5 K |
| 6.35 | 0.092 | 0.091 | 0.1246 | 125.6 | 0.219 | 0.1796 | 0.687 | 0.82 | 136.8 | 329 K | 267.9 K | **230.0 K** | 153.4 K |
| 6.15 | 0.107 | 0.107 | 0.1195 | 110.2 | 0.241 | 0.2005 | 0.736 | 0.84 | 152.7 | 264 K | 234.7 K | 221.2 K | **165.1 K** |
| 5.95 | 0.122 | 0.122 | 0.1099 | 92.4 | 0.265 | 0.2170 | 0.772 | 0.84 | 165.3 | 254 K | 200.3 K | 187.2 K | 160.7 K |
| 5.75 | 0.137 | 0.136 | 0.0960 | 73.8 | 0.287 | 0.2270 | 0.797 | 0.81 | 172.9 | 202 K | 186.6 K | 177.3 K | 157.5 K |
| 5.62 | 0.148 | 0.147 | 0.0863 | 63.2 | 0.299 | **0.2289** | 0.806 | 0.79 | **174.3** | 200 K | 183.7 K | 173.6 K | 152.3 K |
| 5.50 | 0.157 | 0.157 | 0.0767 | 54.0 | 0.308 | 0.2269 | 0.810 | 0.77 | 172.9 | 197 K | 176.9 K | 164.9 K | 138.3 K |
| 4.90 | 0.219 | 0.224 | 0.0353 | 24.2 | 0.304 | 0.1134 | 0.673 | 0.40 | 86.4 | 130 K | 126.9 K | 118.5 K | 101.5 K |

*At $\mathrm{CaCuO_2}$ $\delta=0.0$ screening ($p_{\mathrm{lat}}=0.120$, `3a`), stronger $U/|t_1|=8.60$ reduces $D_s(0)$ to $0.1695$ ($\lambda_{ab}^{-2}=129.0\,\mu\mathrm{m}^{-2}$). In $\mathrm{CaCuO_2}(V=0)$, $F_{\mathrm{in}}$ peaks higher at $0.1636$ ($p=0.107$), both $T_c^{\mathrm{BKT}}$ ($232.6\text{ K}$) and $T_c^{\mathrm{3D\text{-}XY}}$ ($199.2\text{ K}$) peak at $p=0.107$, $T_c^{\mathrm{low\text{-}\mu_v}}$ peaks at $144.9\text{ K}$ ($p=0.147$), and $D_s(0)$ peaks at $0.1812$ ($p=0.191$, $138.0\,\mu\mathrm{m}^{-2}$).*

#### B. Cross-Material Converged Summary Across All Four *Ab Initio* Cuprates (all computed dopings = $p \ge 0.04$)

| Material | $p(F_{\mathrm{in}}^{\max})$ ($F_{\mathrm{in}}^{\max}$) | $p(T_c^{\mathrm{BKT},\max})$ ($T_c^{\mathrm{BKT},\max}$) | $p(T_c^{\mathrm{XY},\max})$ ($T_c^{\mathrm{XY},\max}$) | $p(T_c^{\mathrm{low\text{-}\mu_v},\max})$ ($T_c^{\mathrm{low\text{-}\mu_v},\max}$) | $p(D_s^{\max})$ ($\lambda_{ab}^{-2,\max}$) | Exp. $T_c^{\mathrm{opt}}$ | Exp. $\lambda_{ab}^{-2}(0,\mathrm{opt})$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\mathrm{CaCuO_2}$** | $0.075$ ($0.1267$) | $0.075$ ($274.2\text{ K}$) | **$0.092$ ($230.0\text{ K}$)** | $0.107$ ($165.1\text{ K}$) | $0.148$ ($174.3\,\mu\mathrm{m}^{-2}$) | $\sim 110\text{ K}$ ($\delta\approx 0.12$) | unmeasured (pred: $77.8\text{ nm}$ clean; $\gamma_\lambda=15.1$) |
| **Hg1201** | $0.054$ ($0.1352$) | $0.054$ ($301.8\text{ K}$) | **$0.078$ ($236.3\text{ K}$)** | $0.101$ ($168.6\text{ K}$) | $0.137$ ($70.5\,\mu\mathrm{m}^{-2}$) | $96\text{ K}$ ($p=0.16$) | $38.1\,\mu\mathrm{m}^{-2}$ (`0304043`; peak $45.6$) |
| **Bi2212** | $0.100$ ($0.1075$) | $0.100$ ($200.5\text{ K}$) | **$0.112$ ($165.8\text{ K}$)**$^\dagger$ | $0.124$ ($112.7\text{ K}$) | $0.148$ ($45.4\,\mu\mathrm{m}^{-2}$) | $87.2\text{ K}$ ($p=0.16$) | $17.0\,\mu\mathrm{m}^{-2}$ (`0906.1993`; peak $23.9$) |
| **Bi2201** | $0.082$ ($0.1222$) | $0.082$ ($274.7\text{ K}$) | **$0.109$ ($210.4\text{ K}$)** | $0.135$ ($144.0\text{ K}$) | $0.135$ ($41.9\,\mu\mathrm{m}^{-2}$) | $10\text{–}40\text{ K}$ ($35\text{ K}$) | $7.8\,\mu\mathrm{m}^{-2}$ (`0806.1907`) |

*$^\dagger$In Bi2212, the parameter-free XY dome top is nearly flat across $p=0.100$ ($162.7\text{ K}$), $p=0.112$ ($165.8\text{ K}$), and $p=0.124$ ($161.7\text{ K}$), so the rightward XY shift ($\Delta p = +0.012, +3.1\text{ K}$) is modest; $T_c^{\mathrm{low\text{-}\mu_v}}$ uses the phenomenological assumption $\mu_v = 1.0\,J$. In all four materials, underdoped $T_c^{\mathrm{MF}}$ values are lower bounds ($>293\text{–}354\text{ K}$), so $p(T_c^{\mathrm{MF},\max})$ is undetermined.*

#### C. Point-by-Point Experimental Penetration-Depth Comparisons & BKT-Bound Audit (`3b`, `3c`)

- **Hg1201 vs Panagopoulos et al. (`cond-mat/0304043`):**
  $p=0.075$: $51.1$ vs $26.6\,\mu\mathrm{m}^{-2}$ ($1.92\times$, $T_c^{\exp}/J_0^{\exp}=0.330$);
  $p=0.090$: $57.9$ vs $29.2\,\mu\mathrm{m}^{-2}$ ($1.98\times$, $0.346$);
  $p=0.150$: $70.1$ vs $34.6\,\mu\mathrm{m}^{-2}$ ($2.03\times$, $0.463$);
  $p=0.160$: $69.0$ vs $38.1\,\mu\mathrm{m}^{-2}$ ($1.81\times$, $0.425$);
  $p=0.185$: $61.9$ vs $45.6\,\mu\mathrm{m}^{-2}$ ($1.36\times$, $0.340$);
  $p=0.200$: $54.6$ vs $43.9\,\mu\mathrm{m}^{-2}$ ($1.24\times$, $0.330$);
  $p=0.230$: $40.0$ vs $43.2\,\mu\mathrm{m}^{-2}$ ($0.93\times$, $0.234$).
- **Bi2212 vs Anukool et al. (`arXiv:0906.1993`):**
  $p=0.105$: $41.0$ vs $2.8\,\mu\mathrm{m}^{-2}$ ($14.65\times$, **$T_c^{\exp}/J_0^{\exp}=4.881 > \pi$**);
  $p=0.124$: $44.5$ vs $7.1\,\mu\mathrm{m}^{-2}$ ($6.27\times$, **$T_c^{\exp}/J_0^{\exp}=2.293 > \pi/2$**);
  $p=0.153$: $42.9$ vs $14.5\,\mu\mathrm{m}^{-2}$ ($2.96\times$, $1.251$);
  $p=0.160$: $39.5$ vs $17.0\,\mu\mathrm{m}^{-2}$ ($2.32\times$, $1.072$);
  $p=0.182$: $28.9$ vs $19.9\,\mu\mathrm{m}^{-2}$ ($1.45\times$, $0.879$);
  $p=0.188$: $26.0$ vs $23.0\,\mu\mathrm{m}^{-2}$ ($1.13\times$, $0.741$);
  $p=0.194$: $23.1$ vs $23.5\,\mu\mathrm{m}^{-2}$ ($0.98\times$, $0.702$);
  $p=0.207$: $16.8$ vs $23.9\,\mu\mathrm{m}^{-2}$ ($0.70\times$, $0.623$).
  At Bi2212's published apical-oxygen bounds (`2303.06672`), $\lambda_{ab}^{-2}(0)$ spans $48.3\,\mu\mathrm{m}^{-2}$ ($\alpha=\xi=0.95$) to $38.9\,\mu\mathrm{m}^{-2}$ ($\alpha=\xi=1.10$).
- **Bi2201 vs Khasanov et al. (`arXiv:0806.1907`):** Clean $2\times 2$ $N_b=4$ theory gives peak $\lambda_{ab}^{-2}(0) = 41.9\,\mu\mathrm{m}^{-2}$ ($44.3\,\mu\mathrm{m}^{-2}$ at $d_{\mathrm{Oap}}^z=2.53\,\text{\AA}$, $p=0.147$, Table VI of `2303.06672`), the lowest of all four compounds, compared to $7.8\,\mu\mathrm{m}^{-2}$ ($T_c=35\text{ K}$) in disordered $(\mathrm{Bi,Pb})_2(\mathrm{Sr,La})_2\mathrm{CuO}_{6+\delta}$.

### 5. Verbatim Output of `python3 -W error /workspace/submission/PC-004272/verify.py` (Executed from `/tmp`)

```text
PC-004272 Verification Suite (Rev. 2 #11934 | workers=10, numpy=2.2.6)

==============================================================================
SECTION 1: EXACTNESS, SYMMETRY, QUADRATURE, GRID CONVERGENCE, & XY MC
==============================================================================
  [1a] Exactness: Nb=4 U=V=0 max|Sigma|=1.328e-13 | Nb=6 U=V=0 max|Sigma|=3.924e-12 | Nb=6(decoupled) vs Nb=4 (U=8,V1=1.8,V2=1.0) max|dG|=1.213e-11
  [1a-sft] SFT+Fock exactness: U=V=0 |dOm|(Nb=4)=5.17e-10, (Nb=6)=5.16e-10 | BCS-HF (max|S12|=0.119) |dOm|=4.14e-10
  [1b] Exact ky/kx symmetry check (Hg1201 mu=5.45, 48x24): |dDs_tw| = 1.47e-15
  [1c] Layered 3D-XY RG (0609287): T_KT/J(eta=0)=1.0898, T_c/J(eta=0.0065)=1.4682 (boost=1.347x)
       1-loop Kosterlitz RG: mu_v=(pi^2/4)J -> 0.8534 (exact 2D XY MC=0.8929); assumed mu_v=1.0*J -> 0.5031
  [1d] Matsubara GL-tail check: w_cut=2.0(gl=14) vs 12.0(gl=24) |dp_lat|=5.18e-06, |dDs|=4.83e-08 (6.5 vs 12.0: |dDs|=1.62e-10)
  [1f-a] K=0 bath check CaCuO2 (mu=6.00, intra V1,V2, 96x48):
         Nb=4: p_imp=0.1046, p_lat=0.1030 | F_in=0.1220, Ds=0.1593
         Nb=5: p_imp=0.1114, p_lat=0.0987 | F_in=0.1201, Ds=0.1592 (dF=1.5%, dDs=0.1%)

  [1e] Momentum-grid convergence study (unified parallel pool: 173.6s total):
       Hg1201 mu=5.45 (Nk_dmft=12): 48x12=0.21633(-15.43%) | 64x32=0.25583(+0.01%) | 96x48=0.25663(+0.32%) | 128x64=0.25567(-0.05%) | 192x96=0.25581(+0.00%)
       Hg1201 mu=5.15 (Nk_dmft=12): 48x12=0.26582(+11.80%) | 64x32=0.24288(+2.15%) | 96x48=0.23978(+0.84%) | 128x64=0.23788(+0.04%) | 192x96=0.23777(+0.00%)
       CaCuO2 mu=5.75 (Nk_dmft=12): 48x12=0.22020(-5.48%) | 64x32=0.23101(-0.84%) | 96x48=0.23310(+0.05%) | 128x64=0.23297(-0.00%) | 192x96=0.23298(+0.00%)
       Hg1201 mu=5.45 (Nk_dmft=24): 48x12=0.22560(-14.17%) | 64x32=0.26395(+0.42%) | 96x48=0.26418(+0.51%) | 128x64=0.26266(-0.07%) | 192x96=0.26285(+0.00%)
       Hg1201 mu=5.15 (Nk_dmft=24): 48x12=0.26220(+12.51%) | 64x32=0.23763(+1.97%) | 96x48=0.23498(+0.83%) | 128x64=0.23339(+0.14%) | 192x96=0.23305(+0.00%)
       CaCuO2 mu=5.75 (Nk_dmft=24): 48x12=0.21454(-5.47%) | 64x32=0.22603(-0.41%) | 96x48=0.22707(+0.05%) | 128x64=0.22695(-0.00%) | 192x96=0.22696(+0.00%)
       Hg1201 mu=5.45 (Nk_dmft=32, 128x64): p_lat=0.15702, F_in=0.07724, Ds=0.26260
       CaCuO2 mu=5.75 (Nk_dmft=32, 128x64): p_lat=0.13737, F_in=0.09619, Ds=0.22691
       Finite-T Hg1201 mu=5.45 T=0.015 (Nk_dmft=24): 48x12=0.22980(-10.61%) | 64x32=0.25861(+0.60%) | 96x48=0.25760(+0.21%) | 128x64=0.25706(+0.00%)
       Finite-T Hg1201 mu=5.45 T=0.025 (Nk_dmft=24): 48x12=0.15306(-6.34%) | 64x32=0.16290(-0.32%) | 96x48=0.16349(+0.04%) | 128x64=0.16342(+0.00%)
       c-axis CaCuO2 mu=5.95 (infinite): 12x16=0.001521(+8.35%) | 24x16=0.001405(+0.05%) | 32x16=0.001404(+0.00%)
       c-axis Bi2212 mu=6.45 (bilayer): 12x16=0.008745(+1.17%) | 24x16=0.008634(-0.12%) | 32x16=0.008644(+0.00%)

  [1f-b] Classical XY MC: 2D XY=0.9030 (exact 0.8929), Bi2212 bilayer(eta=0.053)=1.0350 (+15.9%), CaCuO2 3D-XY(eta=0.006)=1.0909 (+22.2%), iso 3D-XY=2.1844 (exact 2.2018)

Completed 59 converged T=0 points (Nk_dmft=24, 128x64, c-axis 32x16; max residual=2.25e-04).
  [1g] Normal-state gauge invariance (128x64): CaCuO2 Ds_par=-0.000025, Ds_perp=9.30e-09 | Bi2212 Ds_par=-0.000022, Ds_perp=-1.24e-18

==============================================================================
SECTION 2: PUBLISHED BENCHMARKS (arXiv:2611.39040 & arXiv:2303.06672)
==============================================================================
  [2a] Generic Hubbard (U=8, t'=-0.3, t''=0.2, V=0) vs Wang et al. (2611.39040) iNORG Fig. 1:
       p=0.04: iNORG=0.085 | ED-CDMFT=0.091 (+7.3%)
       p=0.07: iNORG=0.150 | ED-CDMFT=0.136 (-9.3%)
       p=0.08: iNORG=0.173 | ED-CDMFT=0.149 (-14.1%)
       p=0.10: iNORG=0.201 | ED-CDMFT=0.171 (-14.8%)
       p=0.13: iNORG=0.220 | ED-CDMFT=0.193 (-12.4%)
       p=0.16: iNORG=0.225 | ED-CDMFT=0.204 (-9.5%)

  [2b] Ab Initio CaCuO2 F_SC(delta) vs Schmid et al. (2303.06672) Table II:
       delta=0.028: Schmid=0.118 | ExtHubb F_in=0.122 (+0.004) | V=0 F_in=0.151 (+0.033) | Ds=0.0884
       delta=0.045: Schmid=0.137 | ExtHubb F_in=0.123 (-0.014) | V=0 F_in=0.156 (+0.019) | Ds=0.1087
       delta=0.087: Schmid=0.133 | ExtHubb F_in=0.125 (-0.008) | V=0 F_in=0.162 (+0.029) | Ds=0.1734
       delta=0.101: Schmid=0.132 | ExtHubb F_in=0.122 (-0.010) | V=0 F_in=0.163 (+0.031) | Ds=0.1921
       delta=0.125: Schmid=0.116 | ExtHubb F_in=0.108 (-0.008) | V=0 F_in=0.161 (+0.045) | Ds=0.2187
       delta=0.167: Schmid=0.088 | ExtHubb F_in=0.070 (-0.018) | V=0 F_in=0.148 (+0.060) | Ds=0.2092
       delta=0.208: Schmid=0.062 | ExtHubb F_in=0.043 (-0.019) | V=0 F_in=0.120 (+0.058) | Ds=0.1331
       delta=0.247: Schmid=0.040 | ExtHubb F_in=0.010 (-0.030) | V=0 F_in=0.093 (+0.053) | Ds=0.0446
       RMSE(ExtHubb V1..V9) = 0.0161 vs RMSE(V=0) = 0.0434 (improvement 2.70x)
  [2c] CaCuO2 E_U(delta) fit: 0.2174 + (-0.2349)*d + (-0.6702)*d^2 eV (Schmid Table IV: 0.3412 - 0.2249*d - 1.4749*d^2 eV)
  [2d] Static self-energy Sigma_inf in CaCuO2 (mu=6.55, p_lat=0.075): Sigma11_01(inf)=-0.3190|t1|, Sigma12_01(inf)=-0.0490|t1|

  [2e] CaCuO2 (alpha, xi) scaling (dual opposite role of V_ij vs Schmid Fig. 9a):
       a=0.8, xi=1.0 | p_lat=0.105 | F_in=0.0731 | Ds=0.3237 | Z=0.399 | Dsc= 51.9meV | docc=0.0663
       a=1.0, xi=1.0 | p_lat=0.107 | F_in=0.1195 | Ds=0.2005 | Z=0.241 | Dsc=110.2meV | docc=0.0441
       a=1.2, xi=1.0 | p_lat=0.081 | F_in=0.1067 | Ds=0.1204 | Z=0.160 | Dsc=128.4meV | docc=0.0326
       a=1.2, xi=0.0 | p_lat=0.095 | F_in=0.1407 | Ds=0.1127 | Z=0.166 | Dsc=109.6meV | docc=0.0225
       a=1.2, xi=0.6 | p_lat=0.092 | F_in=0.1157 | Ds=0.1205 | Z=0.164 | Dsc=116.9meV | docc=0.0277
       a=1.2, xi=1.2 | p_lat=0.097 | F_in=0.1030 | Ds=0.1431 | Z=0.176 | Dsc=121.7meV | docc=0.0341

==============================================================================
SECTION 3: CONVERGED T = 0 TABLES (Nk_dmft=24, 128x64, c-axis 32x16)
==============================================================================

  --- CaCuO2 (T=0; * denotes p < 0.04 Nb=4 Mott-boundary regime, see Sec. 4) ---
     mu | p_imp p_lat |   F_in Dsc_mV  Z_an |  Ds_tw  Ds_bu tw/bu tw/ZD |    Ds_z lam^-2
   7.35 | 0.013 0.008 | 0.1087  173.4 0.144 | 0.0574 0.2186 0.263  0.39 | 0.00046   43.7 *
   7.05 | 0.030 0.027 | 0.1218  170.0 0.162 | 0.0870 0.2246 0.387  0.53 | 0.00063   66.3 *
   6.80 | 0.046 0.053 | 0.1236  155.7 0.176 | 0.1182 0.2300 0.514  0.67 | 0.00087   90.0
   6.55 | 0.070 0.075 | 0.1267  138.4 0.200 | 0.1574 0.2513 0.626  0.79 | 0.00101  119.9
   6.35 | 0.085 0.092 | 0.1246  125.6 0.219 | 0.1796 0.2615 0.687  0.82 | 0.00112  136.8
   6.15 | 0.101 0.107 | 0.1195  110.2 0.241 | 0.2005 0.2725 0.736  0.84 | 0.00127  152.7
   5.95 | 0.119 0.122 | 0.1099   92.4 0.265 | 0.2170 0.2810 0.772  0.84 | 0.00140  165.3
   5.75 | 0.138 0.137 | 0.0960   73.8 0.287 | 0.2270 0.2848 0.797  0.81 | 0.00152  172.9
   5.62 | 0.149 0.148 | 0.0863   63.2 0.299 | 0.2289 0.2839 0.806  0.79 | 0.00159  174.3
   5.50 | 0.161 0.157 | 0.0767   54.0 0.308 | 0.2269 0.2800 0.810  0.77 | 0.00165  172.9
   4.90 | 0.211 0.219 | 0.0353   24.2 0.304 | 0.1134 0.1685 0.673  0.40 | 0.00137   86.4
   4.55 | 0.239 0.253 | 0.0040   11.8 0.254 | 0.0300 0.0890 0.337  0.13 | 0.00049   22.8

  --- CaCuO2_V0 (T=0; * denotes p < 0.04 Nb=4 Mott-boundary regime, see Sec. 4) ---
     mu | p_imp p_lat |   F_in Dsc_mV  Z_an |  Ds_tw  Ds_bu tw/bu tw/ZD |    Ds_z lam^-2
   2.20 | 0.031 0.029 | 0.1515  157.8 0.169 | 0.0697 0.1687 0.413  0.41 | 0.00070   53.1 *
   1.90 | 0.058 0.068 | 0.1613  142.5 0.183 | 0.1062 0.1688 0.629  0.58 | 0.00102   80.9
   1.60 | 0.101 0.107 | 0.1636  114.0 0.208 | 0.1491 0.1858 0.803  0.72 | 0.00126  113.6
   1.30 | 0.143 0.147 | 0.1587   87.1 0.247 | 0.1767 0.1935 0.913  0.74 | 0.00159  134.6
   1.00 | 0.191 0.191 | 0.1346   54.5 0.283 | 0.1812 0.1850 0.979  0.68 | 0.00193  138.0
   0.70 | 0.238 0.239 | 0.0930   26.9 0.277 | 0.1330 0.1306 1.019  0.53 | 0.00198  101.3

  --- Hg1201 (T=0; * denotes p < 0.04 Nb=4 Mott-boundary regime, see Sec. 4) ---
     mu | p_imp p_lat |   F_in Dsc_mV  Z_an |  Ds_tw  Ds_bu tw/bu tw/ZD |    Ds_z lam^-2
   7.10 | 0.028 0.026 | 0.1340  186.5 0.175 | 0.1028 0.2493 0.412  0.58 | 0.00000   27.3 *
   6.80 | 0.048 0.054 | 0.1352  161.4 0.205 | 0.1454 0.2630 0.553  0.70 | 0.00000   38.7
   6.50 | 0.074 0.078 | 0.1333  135.1 0.246 | 0.1995 0.2943 0.678  0.81 | 0.00000   53.1
   6.20 | 0.096 0.101 | 0.1231  112.2 0.281 | 0.2345 0.3131 0.749  0.85 | 0.00000   62.4
   5.70 | 0.139 0.137 | 0.0940   74.3 0.334 | 0.2649 0.3264 0.812  0.82 | 0.00000   70.5
   5.45 | 0.161 0.157 | 0.0773   58.4 0.355 | 0.2627 0.3199 0.821  0.78 | 0.00000   69.9
   5.15 | 0.186 0.185 | 0.0618   46.2 0.365 | 0.2334 0.2897 0.806  0.69 | 0.00000   62.1
   4.55 | 0.238 0.241 | 0.0249   28.9 0.334 | 0.1303 0.1907 0.683  0.45 | 0.00000   34.7

  --- Bi2212 (T=0; * denotes p < 0.04 Nb=4 Mott-boundary regime, see Sec. 4) ---
     mu | p_imp p_lat |   F_in Dsc_mV  Z_an |  Ds_tw  Ds_bu tw/bu tw/ZD |    Ds_z lam^-2
   8.00 | 0.004 0.000 | 0.0733  107.8 0.134 | 0.0273 0.1918 0.143  0.20 | 0.00117    7.5 *
   7.65 | 0.024 0.033 | 0.0962  128.9 0.137 | 0.0709 0.1932 0.367  0.51 | 0.00260   19.4 *
   7.05 | 0.066 0.076 | 0.1066  119.7 0.154 | 0.1221 0.2080 0.587  0.80 | 0.00477   33.4
   6.75 | 0.089 0.100 | 0.1075  105.0 0.175 | 0.1461 0.2165 0.675  0.86 | 0.00656   40.0
   6.60 | 0.102 0.112 | 0.1058   95.3 0.187 | 0.1558 0.2203 0.707  0.86 | 0.00759   42.6
   6.45 | 0.116 0.124 | 0.1019   84.2 0.200 | 0.1626 0.2224 0.731  0.85 | 0.00864   44.5
   6.15 | 0.145 0.148 | 0.0860   58.5 0.228 | 0.1658 0.2190 0.757  0.77 | 0.00972   45.4
   5.55 | 0.199 0.209 | 0.0272   15.5 0.229 | 0.0583 0.1113 0.524  0.28 | 0.00209   16.0
   5.25 | 0.222 0.243 | 0.0114    2.7 0.185 | 0.0017 0.0565 0.030  0.01 | 0.00008    0.5

  --- Bi2201 (T=0; * denotes p < 0.04 Nb=4 Mott-boundary regime, see Sec. 4) ---
     mu | p_imp p_lat |   F_in Dsc_mV  Z_an |  Ds_tw  Ds_bu tw/bu tw/ZD |    Ds_z lam^-2
   7.45 | 0.024 0.020 | 0.1143  175.4 0.154 | 0.0766 0.2230 0.343  0.49 | 0.00000   15.2 *
   6.75 | 0.077 0.082 | 0.1222  137.3 0.200 | 0.1572 0.2456 0.640  0.80 | 0.00000   31.2
   6.40 | 0.105 0.109 | 0.1163  112.1 0.234 | 0.1894 0.2606 0.727  0.84 | 0.00000   37.6
   6.05 | 0.136 0.135 | 0.0989   80.9 0.272 | 0.2111 0.2705 0.780  0.82 | 0.00000   41.9
   5.70 | 0.167 0.164 | 0.0737   52.9 0.298 | 0.2071 0.2605 0.795  0.75 | 0.00000   41.2
   5.35 | 0.196 0.197 | 0.0484   33.1 0.294 | 0.1500 0.2042 0.734  0.57 | 0.00000   29.8

  [3a] Interlayer predictions: CaCuO2 (p=0.122) eta=0.00647, lambda_ab(0)=77.8 nm (lam^-2=165.3 um^-2), lambda_c/lambda_ab=15.1
       Bi2212 (p=0.124) eta_bi=0.05316, Josephson length xi_J/a=3.07 (apical-O bounds: a095 lam^-2=48.3, a110 lam^-2=38.9 um^-2)
       CaCuO2 delta=0.0 screening (p_lat=0.120): Ds=0.1695, lam^-2=129.0 um^-2
       Bi2201 Table VI (d_Oap=2.53 A, p_lat=0.147): Ds=0.2290, lam^-2=44.3 um^-2

  [3b] Point-by-point Hg1201 lambda_ab^-2(0, p) vs Panagopoulos et al. (cond-mat/0304043):
       p=0.075: exp= 26.6 um^-2 (Tc=52.0K, Tc/J0=0.330) | theory= 51.1 um^-2 | ratio=1.92x
       p=0.090: exp= 29.2 um^-2 (Tc=60.0K, Tc/J0=0.346) | theory= 57.9 um^-2 | ratio=1.98x
       p=0.150: exp= 34.6 um^-2 (Tc=95.0K, Tc/J0=0.463) | theory= 70.1 um^-2 | ratio=2.03x
       p=0.160: exp= 38.1 um^-2 (Tc=96.0K, Tc/J0=0.425) | theory= 69.0 um^-2 | ratio=1.81x
       p=0.185: exp= 45.6 um^-2 (Tc=92.0K, Tc/J0=0.340) | theory= 61.9 um^-2 | ratio=1.36x
       p=0.200: exp= 43.9 um^-2 (Tc=86.0K, Tc/J0=0.330) | theory= 54.6 um^-2 | ratio=1.24x
       p=0.230: exp= 43.2 um^-2 (Tc=60.0K, Tc/J0=0.234) | theory= 40.0 um^-2 | ratio=0.93x

  [3c] Point-by-point Bi2212 lambda_ab^-2(0, p) vs Anukool et al. (arXiv:0906.1993) & BKT-bound audit:
       p=0.105: exp=  2.8 um^-2 (Tc=65.4K, Tc/J0=4.881) | theory= 41.0 um^-2 | ratio=14.65x
       p=0.124: exp=  7.1 um^-2 (Tc=77.9K, Tc/J0=2.293) | theory= 44.5 um^-2 | ratio=6.27x
       p=0.153: exp= 14.5 um^-2 (Tc=86.8K, Tc/J0=1.251) | theory= 42.9 um^-2 | ratio=2.96x
       p=0.160: exp= 17.0 um^-2 (Tc=87.2K, Tc/J0=1.072) | theory= 39.5 um^-2 | ratio=2.32x
       p=0.182: exp= 19.9 um^-2 (Tc=83.7K, Tc/J0=0.879) | theory= 28.9 um^-2 | ratio=1.45x
       p=0.188: exp= 23.0 um^-2 (Tc=81.6K, Tc/J0=0.741) | theory= 26.0 um^-2 | ratio=1.13x
       p=0.194: exp= 23.5 um^-2 (Tc=78.9K, Tc/J0=0.702) | theory= 23.1 um^-2 | ratio=0.98x
       p=0.207: exp= 23.9 um^-2 (Tc=71.3K, Tc/J0=0.623) | theory= 16.8 um^-2 | ratio=0.70x
       Per-plane D_{s,phys} ratio Hg1201/Bi2212 at p=0.16: theory=2.16x (at p=0.08: 1.93x; exp at p=0.16: 2.74x)

==============================================================================
SECTION 4: NEAR-HALF-FILLING BISTABILITY & SFT GRAND-POTENTIAL ANALYSIS
==============================================================================
  [4a] Nb=4 branch/seed sensitivity (Nk_dmft=24, with omega_SFT) & doping-identity audit:
       Doping identity check (Bi2212 mu=8.00, 32x32 full BZ): |<G_per(k,iw0)> - (1/4)Tr G_loc(iw0)| = 6.94e-18 => p_per == p_lat identically
       Bi2212 mu=8.00 (Nb=4):
         NORM     : p_imp=-0.0060 p_lat=-0.0105 Z=0.130 eX=-0.236 VX=0.519 om_SFT=-5.879383
         TINY_SEED: p_imp=+0.0040 p_lat=+0.0004 F_in=0.0733 Ds=0.0273 VX=0.519 WX=0.171 om_SFT=-5.883003 (dOm=-0.003619)
         STRG_SEED: p_imp=+0.0040 p_lat=+0.0004 F_in=0.0733 Ds=0.0273 VX=0.518 WX=0.171 om_SFT=-5.883002 (dOm=-0.003618)
         SC_CONT  : p_imp=+0.0040 p_lat=+0.0004 F_in=0.0733 Ds=0.0273 VX=0.171 WX=0.519
       CaCuO2 mu=7.65 (Nb=4):
         NORM     : p_imp=-0.0086 p_lat=-0.0157 Z=0.118 eX=-0.463 VX=0.543 om_SFT=-5.812634
         TINY_SEED: p_imp=-0.0083 p_lat=-0.0154 F_in=0.0162 Ds=0.0010 VX=0.542 WX=0.035 om_SFT=-5.812692 (dOm=-0.000058)
         STRG_SEED: p_imp=-0.0073 p_lat=-0.0144 F_in=0.0317 Ds=0.0038 VX=0.539 WX=0.073 om_SFT=-5.812832 (dOm=-0.000198)
       CaCuO2 mu=7.35 (Nb=4):
         NORM     : p_imp=-0.0072 p_lat=-0.0103 Z=0.125 eX=-0.160 VX=0.485 om_SFT=-5.511536
         TINY_SEED: p_imp=+0.0127 p_lat=+0.0076 F_in=0.1087 Ds=0.0574 VX=0.491 WX=0.300 om_SFT=-5.521531 (dOm=-0.009995)
         STRG_SEED: p_imp=+0.0083 p_lat=+0.0012 F_in=0.0978 Ds=0.0420 VX=0.521 WX=0.253 om_SFT=-5.518556 (dOm=-0.007020)
         SC_CONT  : p_imp=+0.0127 p_lat=+0.0076 F_in=0.1087 Ds=0.0574 VX=0.300 WX=0.491

  [4b-1] Nb=6 (Nk_dmft=24, 96x48 stiffness) UNASSISTED cross-seed & local-stability tests:
       Bi2212_8.00_from_7.85SC    it=27 d=1.6e-04 | p_lat=+0.0132 F_in=0.0611 Ds=0.02835 eM=-0.25 VM=0.403 om_SFT=-5.886966 | W:(+0.2541,+0.2984)->(+0.2195,+0.2282)
       Bi2212_8.00_from_MottVM0   it=16 d=1.4e-04 | p_lat=-0.0035 F_in=0.0009 Ds=0.00000 eM=+0.89 VM=0.000 om_SFT=-5.881966 | W:(+0.0040,+0.0040)->(+0.0036,+0.0030)
       Bi2212_8.00_from_NORMneg   it=30 d=1.4e-04 | p_lat=+0.0133 F_in=0.0611 Ds=0.02837 eM=-0.25 VM=0.403 om_SFT=-5.886970 | W:(+0.0040,+0.0040)->(+0.2197,+0.2284)
       CaCuO2_7.65_from_MottPos   it=16 d=5.3e-05 | p_lat=-0.0030 F_in=0.0012 Ds=0.00001 eM=+1.44 VM=0.173 om_SFT=-5.816256 | W:(+0.0050,+0.0050)->(+0.0038,+0.0042)
       CaCuO2_7.65_from_NORMneg   it=34 d=1.9e-04 | p_lat=+0.0050 F_in=0.0618 Ds=0.02188 eM=-0.26 VM=0.320 om_SFT=-5.818531 | W:(+0.0050,+0.0050)->(+0.1822,+0.2197)
       CaCuO2_7.05_from_MottPos   it=23 d=1.6e-04 | p_lat=+0.0552 F_in=0.0964 Ds=0.09511 eM=+0.65 VM=0.621 om_SFT=-5.247842 | W:(+0.0050,+0.0050)->(+0.2644,+0.4136)

  [4b-2] Nb=6 Bi2212 coexistence & grand-potential decision (Nk_dmft=24; max residual=1.4e-04):
            mu | SC p_imp SC p_lat   F_in      Ds      om_SC | Mott(VM=0) p    om_Mott |  dOm(SC-M) |   Winner
          7.85 |  +0.0278  +0.0293 0.0708 0.04577  -5.743410 |      -0.0038  -5.731838 |  -0.011572 |       SC
          8.00 |  +0.0165  +0.0132 0.0611 0.02837  -5.886968 |      -0.0035  -5.881965 |  -0.005003 |       SC
          8.05 |  +0.0124  +0.0085 0.0546 0.02147  -5.935192 |      -0.0034  -5.931976 |  -0.003216 |       SC
          8.10 |  +0.0080  +0.0035 0.0448 0.01360  -5.983623 |      -0.0034  -5.981978 |  -0.001645 |       SC
          8.13 |  +0.0051  +0.0004 0.0358 0.00831  -6.012790 |      -0.0034  -6.011977 |  -0.000813 |       SC
          8.15 |  +0.0032  -0.0018 0.0266 0.00446  -6.032278 |      -0.0034  -6.031975 |  -0.000303 |       SC
          8.16 |  +0.0022  -0.0029 0.0199 0.00244  -6.042037 |      -0.0034  -6.041974 |  -0.000063 |       SC
          8.17 |  +0.0012  -0.0040 0.0078 0.00037  -6.051808 |      -0.0033  -6.051973 |  +0.000165 |     Mott
          8.20 |  +0.0009  -0.0042 0.0002 0.00000  -6.081813 |      -0.0033  -6.081970 |  +0.000157 |     Mott
         -> Bi2212 crossings vs Mott(VM=0): mu_c^SFT = 8.1627, mu_c^TI(n_lat) = 8.1078, mu_c^TI(n_imp) = 8.0914 (at mu=8.13 [p_lat=+0.0004]: F_in=0.0358, Ds=0.00831, dOm_SFT=-0.000813, dOm_TI=+0.000118/+0.000179)
         -> Bi2212 TI cross-check (mu=8.20->8.00, 8-pt): vs Mott(VM=0) dOm_TI(n_lat)=-0.001229, dOm_TI(n_imp)=-0.000881 | vs NORM(eM<0) dOm_TI(n_lat)=-0.001573, dOm_TI(n_imp)=-0.001404 (ALL < 0 => SC wins)
         -> Bi2212 SFT non-stationarity (8.00->8.05): SC -dOm/dmu=0.9645 vs n_lat=0.9891 (res=+0.0247) | Mott -dOm/dmu=1.0002 vs n_lat=1.0035 (res=+0.0033)
         -> Bi2212 finite-doping Nb=6: mu=7.65 SC(eM<0) p_lat=+0.0493 F_in=0.0766 Ds=0.06734 om=-5.554640 (beats SC(eM>0) om=-5.552845) | mu=6.45 p_lat=+0.1405 F_in=0.0616 Ds=0.12462 (lam^-2=34.1 um^-2)

  [4b-3] Nb=6 CaCuO2 multi-branch coexistence & grand-potential decision (Nk_dmft=24):
            mu | SC(eM<0) p   F_in      Ds     om_neg | SC(eM>0) p   F_in     om_pos |  NORM p      om_NM |   Winner
          7.35 |    +0.0290 0.0961 0.06923  -5.530157 |    +0.0253 0.0896  -5.528563 | +0.0023  -5.516073 | SC(eM<0)
          7.50 |    +0.0170 0.0851 0.04759  -5.673397 |    +0.0110 0.0720  -5.671292 | -0.0028  -5.665789 | SC(eM<0)
          7.60 |    +0.0089 0.0717 0.03085  -5.769921 |    +0.0014 0.0445  -5.767589 | -0.0035  -5.766004 | SC(eM<0)
          7.65 |    +0.0050 0.0617 0.02186  -5.818530 |        ---    ---        --- | -0.0030  -5.816255 | SC(eM<0)
          7.70 |    +0.0011 0.0475 0.01234  -5.867381 |        ---    ---        --- | -0.0029  -5.866302 | SC(eM<0)
          7.75 |    -0.0029 0.0204 0.00215  -5.916482 |        ---    ---        --- | -0.0028  -5.916338 | SC(eM<0)
          7.80 |    -0.0037 0.0002 -0.00000  -5.966382 |        ---    ---        --- | -0.0026  -5.966367 |     Mott
         -> CaCuO2 TI cross-check (mu=7.80->7.65): vs Mott(eM>0)+off dOm_TI(n_lat)=-0.000382, dOm_TI(n_imp)=-0.000258 | vs NORM(eM<0) dOm_TI(n_lat)=-0.000487, dOm_TI(n_imp)=-0.000456 (ALL < 0 => SC(eM<0) wins)
         -> CaCuO2 TI at mu=7.70 [p_lat=+0.0011]: vs Mott(eM>0) dOm_TI=-0.000083/-0.000017, vs NORM(eM<0) -0.000156 (ALL < 0 => SC wins)
         -> CaCuO2 SFT non-stationarity (7.65->7.70): SC -dOm/dmu=0.9770 vs n_lat=0.9970 (res=+0.0199) | Mott -dOm/dmu=1.0009 vs n_lat=1.0030 (res=+0.0020)
         -> CaCuO2 finite-doping Nb=6 (unique SC): mu=7.05 p_lat=+0.0552 F_in=0.0964 Ds=0.09513 -> mu=6.55 p_lat=+0.0979 F_in=0.0909 (-5.7%) Ds=0.15939 (+67.5%)
  [4b-4] SFT quadrature audit (Bi2212 mu=8.00, n_gl=24 vs 40): |dOm_SC|=1.26e-11, |dOm_Mott|=1.82e-11

  [4c] Boltzmann-Lehmann thermal truncation audit (CaCuO2 mu=6.55, p=0.075):
       T=0.035 (  212K): states(p>=1e-3)= 24, default_kmap_Z_cov=0.9964
       T=0.045 (  272K): states(p>=1e-3)= 32, default_kmap_Z_cov=0.9831
       T=0.056 (  339K): states(p>=1e-3)= 43, default_kmap_Z_cov=0.9521
       T=0.070 (  424K): states(p>=1e-3)= 68, default_kmap_Z_cov=0.8928
       T=0.090 (  545K): states(p>=1e-3)= 88, default_kmap_Z_cov=0.7933

==============================================================================
SECTION 5: CONVERGED FINITE-TEMPERATURE DOMES (128x64 T<=0.015, 96x48 T>=0.025)
==============================================================================
Completed 155 converged finite-T points across 39 doping curves (median residual=1.53e-04, max=1.82e-03).

  === FINITE-T DOME: CaCuO2 (|t1|=6051 K, r_XY=1.0900; * denotes p<0.04 Nb=4 Mott-boundary regime) ===
     mu | p0_lat pT_lat | F_in(0)  Ds(0) |   Tc_MF | Tc_BKT   (K) |  Tc_XY   (K) | Tc_lowV | TcXY/J0
   7.35 |  0.008  0.008 |  0.1087 0.0574 | >  339K | 0.0225 136.0 | 0.0156  94.5 |  53.3K |   1.089 *
   7.05 |  0.027  0.027 |  0.1218 0.0870 | >  339K | 0.0336 203.5 | 0.0236 143.0 |  80.9K |   1.087 *
   6.80 |  0.053  0.052 |  0.1236 0.1182 | >  339K | 0.0406 245.7 | 0.0302 182.8 | 108.1K |   1.023
   6.55 |  0.075  0.075 |  0.1267 0.1574 | >  339K | 0.0453 274.2 | 0.0363 219.5 | 136.5K |   0.922
   6.35 |  0.092  0.091 |  0.1246 0.1796 |    329K | 0.0443 267.9 | 0.0380 230.0 | 153.4K |   0.847
   6.15 |  0.107  0.107 |  0.1195 0.2005 |    264K | 0.0388 234.7 | 0.0366 221.2 | 165.1K |   0.730
   5.95 |  0.122  0.122 |  0.1099 0.2170 |    254K | 0.0331 200.3 | 0.0309 187.2 | 160.7K |   0.570
   5.75 |  0.137  0.136 |  0.0960 0.2270 |    202K | 0.0308 186.6 | 0.0293 177.3 | 157.5K |   0.517
   5.62 |  0.148  0.147 |  0.0863 0.2289 |    200K | 0.0304 183.7 | 0.0287 173.6 | 152.3K |   0.501
   5.50 |  0.157  0.157 |  0.0767 0.2269 |    197K | 0.0292 176.9 | 0.0273 164.9 | 138.3K |   0.480
   4.90 |  0.219  0.224 |  0.0353 0.1134 |    130K | 0.0210 126.9 | 0.0196 118.5 | 101.5K |   0.691
    -> Peaks (all computed dopings = p>=0.04): F_in=0.1267@p=0.075 | Tc_BKT=274.2K@p=0.075 | Tc_XY=230.0K@p=0.092 | Tc_lowV=165.1K@p=0.107 | Ds(0)=0.2289@p=0.148

  === FINITE-T DOME: CaCuO2_V0 (|t1|=6051 K, r_XY=1.0900; * denotes p<0.04 Nb=4 Mott-boundary regime) ===
     mu | p0_lat pT_lat | F_in(0)  Ds(0) |   Tc_MF | Tc_BKT   (K) |  Tc_XY   (K) | Tc_lowV | TcXY/J0
   2.20 |  0.029  0.029 |  0.1515 0.0697 | >  339K | 0.0274 165.6 | 0.0190 114.7 |  64.8K |   1.089 *
   1.90 |  0.068  0.067 |  0.1613 0.1062 | >  339K | 0.0361 218.7 | 0.0271 163.8 |  97.3K |   1.019
   1.60 |  0.107  0.107 |  0.1636 0.1491 |    333K | 0.0384 232.6 | 0.0329 199.2 | 128.2K |   0.883
   1.30 |  0.147  0.147 |  0.1587 0.1767 |    264K | 0.0347 209.9 | 0.0310 187.3 | 144.9K |   0.701
   1.00 |  0.191  0.191 |  0.1346 0.1812 |    204K | 0.0291 176.0 | 0.0271 163.8 | 132.1K |   0.598
   0.70 |  0.239  0.245 |  0.0930 0.1330 |    143K | 0.0212 128.4 | 0.0199 120.3 | 103.9K |   0.598
    -> Peaks (all computed dopings = p>=0.04): F_in=0.1636@p=0.107 | Tc_BKT=232.6K@p=0.107 | Tc_XY=199.2K@p=0.107 | Tc_lowV=144.9K@p=0.147 | Ds(0)=0.1812@p=0.191

  === FINITE-T DOME: Hg1201 (|t1|=6314 K, r_XY=0.8929; * denotes p<0.04 Nb=4 Mott-boundary regime) ===
     mu | p0_lat pT_lat | F_in(0)  Ds(0) |   Tc_MF | Tc_BKT   (K) |  Tc_XY   (K) | Tc_lowV | TcXY/J0
   7.10 |  0.026  0.026 |  0.1340 0.1028 | >  354K | 0.0395 249.5 | 0.0229 144.6 |  81.7K |   0.891 *
   6.80 |  0.054  0.053 |  0.1352 0.1454 | >  354K | 0.0478 301.8 | 0.0312 196.9 | 114.1K |   0.858
   6.50 |  0.078  0.078 |  0.1333 0.1995 |    345K | 0.0468 295.3 | 0.0374 236.3 | 149.0K |   0.750
   6.20 |  0.101  0.100 |  0.1231 0.2345 |    276K | 0.0396 250.2 | 0.0363 229.3 | 168.6K |   0.619
   5.70 |  0.137  0.136 |  0.0940 0.2649 |    210K | 0.0313 197.4 | 0.0289 182.7 | 161.0K |   0.437
   5.45 |  0.157  0.156 |  0.0773 0.2627 |    207K | 0.0303 191.2 | 0.0275 173.5 | 145.0K |   0.418
   5.15 |  0.185  0.187 |  0.0618 0.2334 |    201K | 0.0279 176.5 | 0.0244 153.8 | 128.0K |   0.417
   4.55 |  0.241  0.244 |  0.0249 0.1303 |    125K | 0.0211 133.0 | 0.0188 118.8 |  99.7K |   0.577
    -> Peaks (all computed dopings = p>=0.04): F_in=0.1352@p=0.054 | Tc_BKT=301.8K@p=0.054 | Tc_XY=236.3K@p=0.078 | Tc_lowV=168.6K@p=0.101 | Ds(0)=0.2649@p=0.137

  === FINITE-T DOME: Bi2212 (|t1|=5241 K, r_XY=1.0350; * denotes p<0.04 Nb=4 Mott-boundary regime) ===
     mu | p0_lat pT_lat | F_in(0)  Ds(0) |   Tc_MF | Tc_BKT   (K) |  Tc_XY   (K) | Tc_lowV | TcXY/J0
   8.00 |  0.000  0.000 |  0.0733 0.0273 | >  293K | 0.0108  56.4 | 0.0071  37.1 |  20.9K |   1.036 *
   7.65 |  0.033  0.031 |  0.0962 0.0709 | >  293K | 0.0253 132.7 | 0.0178  93.2 |  53.8K |   1.004 *
   7.05 |  0.076  0.076 |  0.1066 0.1221 | >  293K | 0.0371 194.4 | 0.0279 146.2 |  90.5K |   0.914
   6.75 |  0.100  0.100 |  0.1075 0.1461 |    283K | 0.0383 200.5 | 0.0310 162.7 | 104.7K |   0.850
   6.60 |  0.112  0.112 |  0.1058 0.1558 |    230K | 0.0368 193.0 | 0.0316 165.8 | 109.6K |   0.812
   6.45 |  0.124  0.124 |  0.1019 0.1626 |    227K | 0.0361 189.3 | 0.0309 161.7 | 112.7K |   0.759
   6.15 |  0.148  0.148 |  0.0860 0.1658 |    173K | 0.0292 153.1 | 0.0269 141.0 | 109.2K |   0.649
   5.55 |  0.209  0.209 |  0.0272 0.0583 |    109K | 0.0187  98.0 | 0.0165  86.7 |  53.5K |   1.134
    -> Peaks (all computed dopings = p>=0.04): F_in=0.1075@p=0.100 | Tc_BKT=200.5K@p=0.100 | Tc_XY=165.8K@p=0.112 | Tc_lowV=112.7K@p=0.124 | Ds(0)=0.1658@p=0.148

  === FINITE-T DOME: Bi2201 (|t1|=6111 K, r_XY=0.8929; * denotes p<0.04 Nb=4 Mott-boundary regime) ===
     mu | p0_lat pT_lat | F_in(0)  Ds(0) |   Tc_MF | Tc_BKT   (K) |  Tc_XY   (K) | Tc_lowV | TcXY/J0
   7.45 |  0.020  0.020 |  0.1143 0.0766 | >  342K | 0.0311 190.3 | 0.0171 104.5 |  58.9K |   0.893 *
   6.75 |  0.082  0.082 |  0.1222 0.1572 | >  342K | 0.0449 274.7 | 0.0314 191.6 | 116.2K |   0.798
   6.40 |  0.109  0.109 |  0.1163 0.1894 |    267K | 0.0386 235.7 | 0.0344 210.4 | 136.3K |   0.727
   6.05 |  0.135  0.134 |  0.0989 0.2111 |    204K | 0.0307 187.7 | 0.0281 171.8 | 144.0K |   0.533
   5.70 |  0.164  0.165 |  0.0737 0.2071 |    199K | 0.0288 175.7 | 0.0253 154.8 | 123.9K |   0.489
   5.35 |  0.197  0.203 |  0.0484 0.1500 |    171K | 0.0224 136.6 | 0.0199 121.9 | 102.1K |   0.532
    -> Peaks (all computed dopings = p>=0.04): F_in=0.1222@p=0.082 | Tc_BKT=274.7K@p=0.082 | Tc_XY=210.4K@p=0.109 | Tc_lowV=144.0K@p=0.135 | Ds(0)=0.2111@p=0.135

==============================================================================
ALL VERIFICATION CHECKS PASSED! Total wall time: 195.5s
==============================================================================
```

---

## Sources

Every source listed below was directly downloaded and opened in full:

1. M. T. Schmid, J.-B. Morée, R. Kaneko, Y. Yamaji, and M. Imada, *Superconductivity Studied by Solving Ab Initio Low-Energy Effective Hamiltonians for Carrier Doped $\mathrm{CaCuO_2}$, $\mathrm{Bi_2Sr_2CuO_6}$, $\mathrm{Bi_2Sr_2CaCu_2O_8}$, and $\mathrm{HgBa_2CuO_4}$*, Phys. Rev. X **13**, 041036 (2023), <https://arxiv.org/abs/2303.06672> (Tables I–VI, Table S1, Fig. 9a, Sec. III.A.1, Sec. V, Appendices D, G, K).
2. J.-B. Morée, M. Hirayama, M. T. Schmid, Y. Yamaji, and M. Imada, *Ab initio low-energy effective Hamiltonians for high-temperature superconducting cuprates $\mathrm{Bi_2Sr_2CuO_6}$, $\mathrm{Bi_2Sr_2CaCu_2O_8}$, $\mathrm{HgBa_2CuO_4}$ and $\mathrm{CaCuO_2}$*, Phys. Rev. B **106**, 235150 (2022), <https://arxiv.org/abs/2206.01510> (Tables I–II, Appendix B crystal spacings and interlayer hoppings).
3. S. Sakai, Y. Yamaji, F. Imoto, T. Tamegai, A. Kaminski, T. Kondo, Y. Kohsaka, T. Hanaguri, and M. Imada, *Unified description of cuprate superconductors by fractionalized electrons emerging from integrated analyses of photoemission spectra and quasiparticle interference*, Phys. Rev. X **16**, 011018 (2026), <https://arxiv.org/abs/2508.01297>.
4. OpenRSI Physics Commons Challenge Issue `#8041` (upheld, closed 2026-12-26), *[Challenge] PC-4272: settled[0] falsely claims arXiv:2508.01297 reproduces Bi2212 $T_c$ dome features*, <https://github.com/OpenRSI-Foundation/physics-commons/issues/8041>, and revision Issue `#11934`, <https://github.com/OpenRSI-Foundation/physics-commons/issues/11934>.
5. Y. Wang, J. Wang, P. Törmä, and K. Haule, *Superfluid Stiffness and the BKT Transition Temperature in Models for Cuprate Superconductors* (2026), <https://arxiv.org/abs/2611.39040> (Fig. 1 iNORG benchmark, gauge-covariant self-energy twist, Eq. S6, Supplementary Material $k$-mesh convergence analysis).
6. B. Bacq-Labreuil, B. Lacasse, A.-M. S. Tremblay, D. Sénéchal, and K. Haule, *Towards an ab initio theory of high-temperature superconductors: a study of multilayer cuprates*, Phys. Rev. X **15**, 021071 (2025), <https://arxiv.org/abs/2410.10019>.
7. O. Simard, C.-D. Hébert, A. Foley, D. Sénéchal, and A.-M. S. Tremblay, *Superfluid stiffness in cuprates: Effect of Mott transition and phase competition*, Phys. Rev. B **100**, 094506 (2019), <https://arxiv.org/abs/1906.06409> (Sec. IV Mott and AFM suppression of $d$SC at half filling for $U > U_c \sim 6t$).
8. M. Potthoff, *Self-energy-functional approach to systems of correlated electrons*, Eur. Phys. J. B **32**, 429 (2003), <https://arxiv.org/abs/cond-mat/0301137>, and *Self-energy-functional approach: Analytical results and the Mott-Hubbard transition*, Eur. Phys. J. B **36**, 335 (2003), <https://arxiv.org/abs/cond-mat/0306278> (SFT grand potential functional $\Omega[\Sigma]$).
9. D. Sénéchal, *An introduction to quantum cluster methods* (2008), <https://arxiv.org/abs/0806.2690> (Sec. 4–6, SFT grand potential for bath-coupled cluster impurity models and CDMFT non-stationarity residual).
10. M. Balzer, B. Kyung, D. Sénéchal, A.-M. S. Tremblay, and M. Potthoff, *First order Mott transition at zero temperature in two dimensions: Variational plaquette study*, Europhys. Lett. **85**, 17002 (2009), <https://arxiv.org/abs/0808.2364> (first-order coexistence window and $N_b=4 \to 8$ bath dependence in $2\times 2$ SFT/VCA).
11. S. S. Kancharla, B. Kyung, D. Sénéchal, M. Civelli, M. Capone, G. Kotliar, and A.-M. S. Tremblay, *Anomalous superconductivity and its competition with antiferromagnetism in doped Mott insulators*, Phys. Rev. B **77**, 184516 (2008), <https://arxiv.org/abs/cond-mat/0508205> ($N_b=8$ $2\times 2$ ED-CDMFT competition of AFM and $d$SC near half filling).
12. L. Fratino, P. Sémon, G. Sordi, and A.-M. S. Tremblay, *An organizing principle for two-dimensional strongly correlated superconductivity*, Sci. Rep. **6**, 22715 (2016), <https://arxiv.org/abs/1602.02278> (continuous-bath CT-QMC $2\times 2$ CDMFT showing $d$SC onset/disappearance at the first-order Mott transition).
13. C. Panagopoulos, T. Xiang, W. Anukool, J. R. Cooper, Y. S. Wang, and C. W. Chu, *Superfluid response in monolayer high-$T_c$ cuprates*, Phys. Rev. B **67**, 220502(R) (2003), <https://arxiv.org/abs/cond-mat/0304043> (Fig. 2a Hg1201 $\lambda_{ab}^{-2}(0,p)$ and $T_c(p)$).
14. W. Anukool, S. Barakat, C. Panagopoulos, and J. R. Cooper, *Effect of hole doping on the London penetration depth of Bi:2212 and Bi(Y):2212* [published as *Effect of Hole Doping on the London Penetration Depth of $\mathrm{Bi_{2.15}Sr_{1.85}CaCu_2O_{8+\delta}}$ and $\mathrm{Bi_{2.1}Sr_{1.9}Ca_{0.85}Y_{0.15}Cu_2O_{8+\delta}}$*], Phys. Rev. B **80**, 024516 (2009), <https://arxiv.org/abs/0906.1993> (Table I and Fig. 4a Bi2212 $\lambda_{ab}^{-2}(0,p)$ and $T_c(p)$).
15. R. Khasanov, T. Kondo, S. Strässle, D. O. G. Heron, A. Kaminski, H. Keller, S. L. Lee, and T. Takeuchi, *Evidence for competition between the superconducting and the pseudogap state in $(\mathrm{BiPb})_2(\mathrm{SrLa})_2\mathrm{CuO}_{6+\delta}$ from muon-spin rotation experiments*, Phys. Rev. Lett. **101**, 227002 (2008), <https://arxiv.org/abs/0806.1907> (Table I optimally doped Bi2201 $\lambda_{ab}^{-2}(0)$ and $T_c$).
16. M. Hasenbusch, *The two-dimensional XY model at the transition temperature: a high-precision Monte Carlo study*, J. Phys. A: Math. Gen. **38**, 5869 (2005), <https://arxiv.org/abs/cond-mat/0502556> (2D XY $T_{\mathrm{KT}}/J = 0.89294(8)$).
17. M. Campostrini, M. Hasenbusch, A. Pelissetto, P. Rossi, and E. Vicari, *Critical behavior of the three-dimensional XY universality class*, Phys. Rev. B **63**, 214503 (2001), <https://arxiv.org/abs/cond-mat/0010360> (isotropic 3D XY $T_c/J = 2.20184$).
18. L. Benfatto, C. Castellani, and T. Giamarchi, *Kosterlitz-Thouless behavior in layered superconductors: the role of the vortex-core energy*, Phys. Rev. Lett. **98**, 117008 (2007), <https://arxiv.org/abs/cond-mat/0609287> (Eqs. 10–13 layered 3D-XY RG equations and phenomenological vortex-core energy dependence).

---

## Comparison with known results

- **Prior Physics Commons submissions:** A check of the Physics Commons GitHub repository confirms one upheld Challenge Issue (`#8041`, correcting an earlier misstatement about `arXiv:2508.01297`) and one prior solution submission (`#11934`, which this revision round 2 updates by replacing the earlier single-seed $N_b=6$ Mott-collapse claim with a full multi-seed $N_b=6$ coexistence and Potthoff SFT + thermodynamic-integration grand-potential analysis, while retaining all grid-converged Revision-1 results and correcting the `arXiv:2508.01297` author list). Consistent with `#8041` and direct inspection of `paper_qpi_v11.tex`, Sakai et al. (`2508.01297`) fit a phenomenological two-component fermion model to ARPES/QPI spectra of a single optimally doped Bi2212 sample ($T_c=90\text{ K}$) without calculating $T_c(\delta)$ or superfluid stiffness.
- **Comparison with Schmid et al. (`arXiv:2303.06672`), Kancharla et al. (`cond-mat/0508205`), Balzer et al. (`0808.2364`), Fratino et al. (`1602.02278`), and Simard et al. (`1906.06409`):** Schmid et al. established the $T=0$ ground-state $F_{\mathrm{SC}}^\infty(\delta)$ in *ab initio* $\mathrm{CaCuO_2}$ peaking at $\delta\approx 0.045\text{–}0.10$ ($0.137$ at $0.045$; still $0.118$ at $0.028$) and falling rapidly to $0$ toward $\delta=0$ where AFM/Mott insulating order wins (Appendix D). In $2\times 2$ cluster theories of the 2D Hubbard model, Balzer et al. (`0808.2364`) showed that the $T=0$ paramagnetic Mott transition is first order with a wide finite-bath coexistence region ($U_{c1}=4.6, U_{c2}=6.35$ for $N_b=4$; $5.25, 6.37$ for $N_b=8$), Kancharla et al. (`cond-mat/0508205`) and Simard et al. (`1906.06409`, Sec. IV, $N_b=8$) showed that suppressing AFM lets $d$SC survive close to half filling up to the Mott boundary ($U > U_c \sim 6t$), and Fratino et al. (`1602.02278`, continuous-bath CT-QMC) showed $d$SC persists inside the metastable metallic side of the Mott transition before vanishing discontinuously into the insulator. Our converged $N_b=4$ extended-Hubbard ED-CDMFT reproduces Schmid Table II to $\mathrm{RMSE}=0.0161$ ($2.70\times$ better than $V=0$) for $p \ge 0.04$. Near half filling ($p < 0.04$), our multi-seed $N_b=6$ + Potthoff SFT grand-potential study shows that doubling the antinodal bath poles reduces the Mott-edge doping offset $3\text{–}4\times$ and halves residual $p_{\mathrm{lat}} \approx 0$ pairing ($-51\%$ in $F_{\mathrm{in}}$, $-70\%$ in $D_s$), **but does not remove near-half-filling pairing or branch bistability** (with `SC(eM<0)` remaining lower in both $\omega_{\mathrm{SFT}}$ and $\omega_{\mathrm{TI}}$ at Bi2212 $\mu=8.00$ and $\mathrm{CaCuO_2}$ $\mu=7.65$, consistent with the single $K=M$ bath pole, the omitted AFM/stripe competition, and the $V_1$-screened $U_{\mathrm{eff}} \approx U - V_1 = 6.24\text{–}7.33\,|t_1|$). Consequently, quantitative claims are restricted strictly to $p \gtrsim 0.04\text{–}0.05$.
- **Comparison with Wang et al. (`arXiv:2611.39040`):** Wang et al. introduced the gauge-covariant self-energy twist in $2\times 2$ cDMFT and evaluated $D_s(p,T)$ and bare 2D-BKT $T_c^{\mathrm{BKT}} = \frac{\pi}{8}D_s(T_c)$ on two generic $V=0$ Hubbard models ($U/t=8$), noting in their Supplementary Material that $A_x=0.01$ requires dense $k$-sampling in weakly gapped states. Our grid-converged calculation reproduces their Fig. 1 iNORG benchmark within $7.3\text{–}14.8\%$ and extends beyond `2611.39040` by:
  1. **Solving the material-specific *ab initio* extended-Hubbard Hamiltonians ($t_1\dots t_9, U, V_1\dots V_9, t_\perp$)** of $\mathrm{CaCuO_2}$, Hg1201, Bi2212, and Bi2201.
  2. **Isolating the opposite dual role of off-site repulsion $V_{ij}$:** $V_{ij}$ suppresses $F_{\mathrm{in}}$ by $22.6\text{–}26.8\%$ and shifts its peak downward while enhancing peak $D_s(0)$ by $+26.3\%$ and peak $T_c^{\mathrm{3D\text{-}XY}}$ by $+15.5\%$.
  3. **Computing microscopic $c$-axis / bilayer stiffness and classical XY Monte Carlo thresholds:** Demonstrating that bare $\frac{\pi}{8}D_s(T_c)$ BKT produces **zero** peak shift above $p(F_{\mathrm{in}}^{\max})$ in all four *ab initio* cuprates, whereas parameter-free classical XY MC (2D $0.8929$, Bi2212 bilayer $1.0350$ [$+15.9\%$], $\mathrm{CaCuO_2}$ 3D $1.0909$ [$+22.2\%$]) shifts $p_{\mathrm{opt}}$ rightward in all four materials (robustly in $\mathrm{CaCuO_2}$, Hg1201, Bi2201; modestly by $\Delta p = +0.012$ in Bi2212), with larger shifts requiring reduced vortex-core energy ($\mu_v = 1.0\,J$ sensitivity).
  4. **Quantifying the Hg1201 vs Bi2212 stiffness hierarchy and underdoped Bi2212 BKT bound:** Reproducing a $2.16\times$ per-plane stiffness suppression in Bi2212 vs Hg1201 at $p=0.16$ (experiment $2.74\times$), smoothly matching Hg1201 $\lambda_{ab}^{-2}(0,p)$ within $0.93\text{–}2.03\times$, predicting $\lambda_c/\lambda_{ab} = 15.1$ and clean $\lambda_{ab}(0) = 77.8\text{ nm}$ in $\mathrm{CaCuO_2}$, and proving via $T_c^{\exp}/J_0^{\exp} = 2.29\text{–}4.88 > \pi/2$ that Anukool et al.'s underdoped Bi2212 suppression lies outside uniform 2D/bilayer phase-fluctuation theory.
  5. **Moving beyond strictly $T=0$ order-parameter (`2410.10019`) and generic $V=0$ bubble-level (`1906.06409`) studies** by incorporating finite-$T$ stiffness depletion, Anderson-converged inter-plaquette Fock vertex backflow, and multi-seed $N_b=4 \to 6$ Potthoff SFT grand-potential diagnostics.
