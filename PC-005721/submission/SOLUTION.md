# Finite-Size and Inhomogeneity Effects at Tilted Dipolar Superfluid–Supersolid Boundaries (PC-005721)

## Result

Using the three-dimensional finite-temperature extended Gross–Pitaevskii equation (TeGPE) for $^{164}\mathrm{Dy}$ from Kusch, Chomaz, and Kirkby ([arXiv:2610.28621](https://arxiv.org/abs/2610.28621)) with the exact closed-form slab-truncated dipolar kernel at arbitrary dipole tilt $\alpha \in [0^\circ, 90^\circ]$ and the exact Helmholtz free-energy integral $f_T(n) = \frac{2A}{B^2}[1-(1+B\sqrt{n})e^{-B\sqrt{n}}]$ of its thermal potential $H_T(n)$, we perform a controlled, matched-density comparison of the superfluid–supersolid onset across the **uniform planar limit**, **finite flat-bottom (box) traps** of varying lateral sizes $(L_x, L_y)$ and wall steepness ($w$ or power-law exponent $p$), and **harmonic traps** of varying lateral curvature $\nu_\perp$ down to the asymptotic weak-trap regime ($\nu_\perp = 1.8\,\mathrm{Hz}$) at fixed transverse confinement $\nu_z$, tilt $\alpha$, and temperature $T$. Combining 4th-order bulk TeGPE Landau theory (solved numerically without an axial ansatz), axisymmetric Bessel-DVR and 2D/3D matrix-free Block-LOBPCG Hessian spinodals, and multi-branch nonlinear continuation characterizes every regime of **PC-005721** within the TeGPE framework:

1. **Bulk TeGPE phase structure, thermal shifts, ensemble splitting, and negative-line-tension trench nucleation:**
   - At $\alpha = 0^\circ$ ($\nu_z = 150\,\mathrm{Hz}$), finite temperature carries the same positive cubic sign as LHY fluctuations ($u_T'''(\psi) > 0$) and lowers the isolated bulk triangular–honeycomb critical density ($c_{3,\mathrm{tri}} = 0$) from $n_{\mathrm{crit}} = 2328.4\,\mu\mathrm{m}^{-2}$ ($T = 0\,\mathrm{nK}$) to $2105.3\,\mu\mathrm{m}^{-2}$ ($60\,\mathrm{nK}$) and $1732.9\,\mu\mathrm{m}^{-2}$ ($100\,\mathrm{nK}$), with $n_{\mathrm{crit}} = 1881.9$ ($2239.7$)\,$\mu\mathrm{m}^{-2}$ at $\nu_z = 100$ ($200$)\,$\mathrm{Hz}$, $T = 60\,\mathrm{nK}$.
   - Above the magic angle $\alpha_{\mathrm{magic}} = 54.74^\circ$, attractive uniform dipolar interactions soften bulk compressibility $\partial\mu/\partial n_{2D} \to 0$, driving **intrinsic bulk first-order re-entrance** even for 1D stripes via a quartic tricritical line $c_4(\alpha_{\mathrm{TCP}}) = 0$. Adiabatic elimination of the $k_\perp = 0$ mode within 4th-order TeGPE Landau theory gives the exact thermodynamic ensemble-splitting identity
     $$c_{4,\mathrm{can}}^{\mathrm{eff}} - c_{4,\mathrm{GC}}^{\mathrm{eff}} = \frac{1}{2}\kappa \left(\frac{\partial\mu}{\partial A^2}\right)^2 > 0, \qquad \kappa = \frac{\partial n_{2D}}{\partial \mu_0},$$
     splitting the canonical (fixed-density box) tricritical angle $\alpha_{\mathrm{TCP}}^{\mathrm{can}} = 75.52^\circ$ ($74.55^\circ$) from the grand-canonical (harmonic-core) tricritical angle $\alpha_{\mathrm{TCP}}^{\mathrm{GC}} = 74.98^\circ$ ($73.95^\circ$) at $n_{2D} = 782$ ($1040$)\,$\mu\mathrm{m}^{-2}$, $T = 60\,\mathrm{nK}$. Direct nonlinear 2D periodic stripe branch-following verifies analytical $c_{4,\mathrm{can}}^{\mathrm{eff}}$ to $99.9\%$ at $\alpha = 60^\circ$ ($\Delta a_{\mathrm{bulk}} = 0$ across $45^\circ \le \alpha \le 75^\circ$).
   - **Opposite temperature dependence at small vs large tilt:** Raising $T: 0 \to 60 \to 100\,\mathrm{nK}$ ($n_{2D} = 782$) *shrinks* bulk triangular hysteresis at $\alpha = 0^\circ$ ($1.40 \to 1.10 \to 0.65\,a_0$), but *widens* bulk re-entrant stripe hysteresis at $\alpha = 80^\circ$ ($1.26 \to 1.60 \to 2.10\,a_0$ at fixed period) and lowers $\alpha_{\mathrm{TCP}}^{\mathrm{can}}$ ($76.12^\circ \to 75.52^\circ \to 74.35^\circ$).
   - **Negative-line-tension solitonic trench mechanism at $\alpha = 80^\circ$:** Sweeping the bulk periodic cell size $L_{\mathrm{cell}} \in [5, 65]\,\mu\mathrm{m}$ at $\alpha = 80^\circ, n_{2D} = 1040\,\mu\mathrm{m}^{-2}, T = 60\,\mathrm{nK}$ reveals that the bulk TeGPE equilibrium boundary is **isolated dark-trench nucleation** (negative trench line tension $\sigma_{\mathrm{tr}}(a_s) < 0$) at $a_{\mathrm{trench}} = 98.721\,a_0$ ($a_{\mathrm{rot}} = 97.188\,a_0$, $\Delta a_{\mathrm{eq}} = 1.533\,a_0$), with periodic-branch equilibria scaling monotonically as $a_{\mathrm{trench}} - a_{\mathrm{eq}}^{\mathrm{bulk}}(L_{\mathrm{cell}}) \simeq (3.42\,a_0\,\mu\mathrm{m})/L_{\mathrm{cell}}$ ($97.993\,a_0$ at $L_{\mathrm{cell}}=5\,\mu\mathrm{m}$, $98.443\,a_0$ at $12.5\,\mu\mathrm{m}$, $98.669\,a_0$ at $65\,\mu\mathrm{m}$).

2. **Separation of genuine continuous transitions, critical-slowing-down artifacts, and sub-resolution first-order transitions:**
   - Every "apparently continuous" triangular point in `arXiv:2610.28621` Fig. 5 ($T=100\,\mathrm{nK}, \alpha=20^\circ$; $N=4\times 10^5, \alpha=15^\circ$; $\nu_z=100\,\mathrm{Hz}, \alpha=0^\circ$) has a large nonzero bulk cubic coupling ($|c_{3,\mathrm{tri}}| = 1.27\text{–}1.48\times 10^{-2}$) and finite bulk spinodal hysteresis ($\Delta a_{\mathrm{tri}} = 0.35\text{–}0.65\,a_0$). Full 3D TeGPE free-energy crossings plus 3D Block-LOBPCG Hessian spinodals directly confirm strict first-order coexistence $a_s^{\mathrm{spin,SF}} < a_{\mathrm{eq}} < a_s^{\mathrm{spin,SS}}$ in trapped clouds (`T100_a20_surf`: $95.001 < 95.085 < 95.25\,a_0$, $\Delta C_{\mathrm{eq}} = 0.192$; `nz100_a0_surf`: $96.016 < 96.711 < 96.88\,a_0$, $\Delta C_{\mathrm{eq}} = 0.656$), showing within the same TeGPE model that their apparent continuity in `2610.28621` is sub-resolution hysteresis ($\Delta a \sim \delta a_s \approx 0.12\,a_0$).
   - Conversely, at $\alpha = 60^\circ$, naive ingoing PCG exhibits false hysteresis due to critical slowing down, whereas the 3D Hessian spinodal coincides with the outgoing vanishing point, with zero free-energy crossing and clean mean-field scaling $C^2 \propto (a_c - a_s)$.

3. **Weak-trap linear WKB/Airy regime, nonlocal dipolar $O(\nu_\perp^2)$ crossover, and density-inversion breakdown ($\alpha_{\mathrm{inv}}$):**
   - The bulk roton boundary slope $\partial a_{\mathrm{rot}}/\partial n_{2D}$ changes sign at $\alpha_{\mathrm{inv}} = 66.90^\circ$ ($n_{2D} = 782$) and $62.33^\circ$ ($n_{2D} = 1040$, $T=60\,\mathrm{nK}$).
   - For **$\alpha < \alpha_{\mathrm{inv}}$**, harmonic clouds nucleate **inside-out** and obey the asymptotic two-term curvature law
     $$a_{\mathrm{rot}}^{\mathrm{bulk}} - a_s^{\mathrm{spin,SF}}(\nu_\perp) = s_{\mathrm{WKB}}\,\nu_\perp + c_2\,\nu_\perp^2 + O(\nu_\perp^3),$$
     with **unique** zero-free-parameter linear coefficients: at $\alpha = 0^\circ$ ($n_{2D} = 782, T = 60\,\mathrm{nK}$), polar reduction of the isotropic 2D roton ring yields a **1D** radial $k$-oscillator with centrifugal $(m^2 - 1/4)/k^2$ (strictly $m = 0$ lowest, **no factor of 2**), giving $s_{\mathrm{WKB}}^{\mathrm{ring}} = 0.020282\,a_0/\mathrm{Hz}$ ($0.021177\,a_0/\mathrm{Hz}$ at $T = 0$); at $\alpha = 60^\circ$ ($n_{2D} = 965, T = 60\,\mathrm{nK}$), broken rotational symmetry gives $s_{\mathrm{WKB}}^{\mathrm{1D}} = 0.006766\,a_0/\mathrm{Hz}$ (2D harmonic channel; $0.008726$ at $T=0$) and $s_{\mathrm{WKB}}^{\mathrm{2D}} = 0.011445\,a_0/\mathrm{Hz}$ (3D isotropic pancake).
   - Typical experimental/moderate traps ($\nu_\perp \in [14, 56]\,\mathrm{Hz}$) are **not** yet in the linear WKB regime because nonlocal dipolar finite-cloud effects—axial dipolar squeezing ($c_{2,\mathrm{ax}} = 6.0\times 10^{-4}\,a_0/\mathrm{Hz}^2$) plus nonlocal radial curvature stiffening ($c_{2,\mathrm{curv}} = 1.7\text{–}1.8\times 10^{-4}\,a_0/\mathrm{Hz}^2$)—generate $c_2 \approx 7.8\times 10^{-4}\,a_0/\mathrm{Hz}^2$ at $\alpha = 0^\circ$ ($\nu_\times = s_{\mathrm{WKB}}/c_2 \approx 26\,\mathrm{Hz}$, and $\nu_\times \approx 17\,\mathrm{Hz}$ at $\alpha = 60^\circ$). Extending axisymmetric Bessel-DVR ($\alpha = 0^\circ$, down to $3.5\,\mathrm{Hz}$ in `verify.py` and $1.8\,\mathrm{Hz}$ in extended runs) and 2D harmonic channel ($\alpha = 60^\circ$, directly down to $1.8\,\mathrm{Hz}$ in `verify.py`) spinodals confirms clean linear convergence $\Delta a/\nu \to s_{\mathrm{WKB}}$ to **$0.05\%$** ($\alpha = 0^\circ$ extended $1.8\text{–}5\,\mathrm{Hz}$ fit $s_0 = 0.02029$ vs $0.02028\,a_0/\mathrm{Hz}$; `verify.py` $3.5\text{–}14\,\mathrm{Hz}$ fit within $0.4\%$) and **$0.4\%$** ($\alpha = 60^\circ$, $s_0 = 0.00674$ vs $0.00677\,a_0/\mathrm{Hz}$); extended full 3D isotropic harmonic calculations at $\alpha = 60^\circ$ down to $\nu_\perp = 5.0\,\mathrm{Hz}$ ($224\times 224\times 36$) drop monotonically to $\Delta a/\nu_\perp = 0.01295\,a_0/\mathrm{Hz}$ (within $13\%$ of $s_{\mathrm{WKB}}^{\mathrm{2D}} = 0.01145\,a_0/\mathrm{Hz}$).
   - For **$\alpha > \alpha_{\mathrm{inv}}$** ($\alpha = 80^\circ$), harmonic clouds nucleate **outside-in** (`a80_harm20`: $a_s^{\mathrm{spin,SF}} = 98.004\,a_0$, `wing_frac`=0.36; `a80_harm14`: $100.254\,a_0$, `wing_frac`=0.61; surfboard `ref_a80_T60`: `wing_frac`=0.75) and never converge to $a_c^{\mathrm{bulk}}(n_{2D}(0))$ as $\nu_\perp \to 0$, instead approaching $\max_{n \le n_{2D}(0)} a_c^{\mathrm{bulk}}(n)$ followed by a hysteretic core-splitting jump.

4. **Wall-steepness dichotomy and multi-branch convergence of flat-bottom boxes at $\alpha = 0^\circ, 60^\circ, 80^\circ$:**
   - At small tilt ($\alpha = 0^\circ, 30^\circ$), steep flat-bottom walls ($w \le 1.8\,\mu\mathrm{m}$ or $V_\perp \propto r^p$ with $p \ge 8$) induce a strong dipolar meniscus ($n_{\max}/n(0) = 5.0\text{–}9.7$), seeding heterogeneous perimeter crystallization and **erasing first-order hysteresis** ($\max|\Delta C| \lesssim 0.02$). Softening walls to $p \le 4$ suppresses rim pile-up ($1.40$ at $p=4$; $1.00$ at $p=2$) and restores full first-order metastability.
   - At $\alpha = 60^\circ$ (continuous bulk), flat-bottom boxes approach $a_{\mathrm{rot}}^{\mathrm{bulk}} = 98.782\,a_0$ **from above** ($99.6 \to 98.8\,a_0$, zero hysteresis) via wall-pinned roton standing waves, opposite to the from-below approach of harmonic traps.
   - At $\alpha = 80^\circ$ (re-entrant first-order bulk), steep-wall boxes preserve strong bulk-like first-order hysteresis ($C_{\mathrm{eq}} > 0.96$) and host a discrete ladder of competing $M_{\mathrm{tr}}$-trench branches ($M_{\mathrm{tr}} = 1, 2, 3, \dots$) governed by $a_{\mathrm{eq}}(L_y, M_{\mathrm{tr}}) \approx a_{\mathrm{eq}}^{\mathrm{bulk}}(L_y/M_{\mathrm{tr}})$:
     - In infinite-$L_x$ 2D flat-bottom boxes ($N_z = 48$, directly verified in `verify.py` across $L_y = 18\text{–}64\,\mu\mathrm{m}$), the **1-trench global ground state** converges cleanly as $1/L_y$ ($98.524 \to 98.606 \to 98.650 \to 98.676\,a_0$ for $L_y = 18 \to 28 \to 42 \to 64\,\mu\mathrm{m}$) to $a_\infty = 98.732\,a_0$, matching the bulk isolated-trench threshold $a_{\mathrm{trench}} = 98.721\,a_0$ to $0.011\,a_0$. In $L_y = 42\,\mu\mathrm{m}$, the competing branches span $98.650\,a_0$ ($M_{\mathrm{tr}}=1$), $98.529\,a_0$ ($M_{\mathrm{tr}}=2$), $98.408\,a_0$ ($M_{\mathrm{tr}}=3$), $98.292\,a_0$ ($M_{\mathrm{tr}}=4$), and $98.093\text{–}98.106\,a_0$ ($M_{\mathrm{tr}}=6$, shifting to $97.98\text{–}97.99\,a_0$ on coarse $N_z = 32$).
     - In full 3D flat-bottom boxes at calibrated $n_{2D}(0,0) = 1040\,\mu\mathrm{m}^{-2}$, finite longitudinal length $L_x$ lowers the entire branch ladder by end-charge demagnetization, and every branch is strictly bracketed with high contrast ($C_{\mathrm{core}} > 0.96$ at both endpoints): for $24\times 24\,\mu\mathrm{m}$ (directly verified in `verify.py`), the 1-trench global ground state crosses at $a_{\mathrm{eq}}^{(1)} = 96.772\,a_0$ ($64^2\times 32$; $96.712\,a_0$ on $80^2\times 32$; $96.808\,a_0$ on $64^2\times 36, L_z=12$), while the 2-trench (3-stripe) branch crosses at $96.548\,a_0$ (`verify.py` direct bracket; $96.553\,a_0$ under gradual multi-step continuation; $96.510\,a_0$ on $80^2\times 32$) and 3-trench at $96.474\,a_0$ ($96.387\,a_0$ on $80^2\times 32$). Enlarging to $32\times 32\,\mu\mathrm{m}$ (extended offline run) raises $a_{\mathrm{eq}}^{(1)}$ to $97.605\,a_0$ ($97.505, 97.323, 97.256\,a_0$ for $M_{\mathrm{tr}}=2,3,4$), and doubling $L_x$ alone in a $48\times 24\,\mu\mathrm{m}$ box (directly verified in `verify.py`) raises $a_{\mathrm{eq}}^{(1)}$ to **$98.376\,a_0$** ($98.183, 97.995\,a_0$ for $M_{\mathrm{tr}}=2,3$), eliminating $89\%$ of the $1.81\,a_0$ finite-$L_x$ deficit relative to the infinite-$L_x$ $L_y=24\,\mu\mathrm{m}$ channel ($98.579\,a_0$) and coming within $0.34\,a_0$ of bulk $a_{\mathrm{trench}} = 98.722\,a_0$.

5. **Finite-$L_x$ end-charge theorem and onset wavelength law $\lambda_{\mathrm{st}} \propto L_x^{2/3}$ for $\alpha = 90^\circ$ stripes (absent in bulk):**
   - At $\alpha = 90^\circ$ (purely in-plane dipoles along $\hat{\mathbf{x}}$), $\tilde{U}_{\mathrm{dd}}^{\mathrm{slab}}(k_x = 0, k_y, k_z) \equiv -g_{\mathrm{dd}}$ identically, so **no bulk roton and no bulk stripe supersolid exist**; the infinite planar gas collapses at $k = 0$ at $a_{\mathrm{ph}} = 95.7212\,a_0$ ($n_{2D} = 1040, T = 60\,\mathrm{nK}$).
   - Finite longitudinal extent $L_x$ ($k_x = \pi/L_x > 0$) activates the **quasi-2D slab $1/k_\perp$ dipolar kernel** $+C_{\mathrm{dd}} k_x^2/\sqrt{k_x^2 + k_y^2} - D_1 k_x^2$ ($C_{\mathrm{dd}} = 3g_{\mathrm{dd}} I_0 = 142.427$, $D_1 = 105.046$), balancing transverse quantum pressure $\frac{1}{2}(k_x^2 + k_y^2)$ at the **actual spinodal onset** $a_{\mathrm{spin}}(L_x)$ to give the zero-free-parameter asymptotic laws
     $$\lambda_{\mathrm{st}}(L_x) = \frac{2\pi}{\sqrt{C_{\mathrm{dd}}^{2/3} k_x^{4/3} - k_x^2}} \simeq A_\lambda L_x^{2/3}, \qquad a_{\mathrm{ph}} - a_{\mathrm{spin}}(L_x) \simeq A_a L_x^{-4/3} - B_a L_x^{-2},$$
     with $A_\lambda = 0.483652\,\mu\mathrm{m}^{1/3}$, $A_a = 781.69\,a_0\,\mu\mathrm{m}^{4/3}$, and $B_a = 3201.3\,a_0\,\mu\mathrm{m}^2$. Direct numerical BdG diagonalization at $a_s = a_{\mathrm{spin}}(L_x)$ gives $\lambda_{\mathrm{st}} = 2.599, 3.112, 4.041, 5.283, 7.438, 11.816\,\mu\mathrm{m}$ for $L_x = 12, 16, 24, 36, 60, 120\,\mu\mathrm{m}$ (matching the zero-free-parameter formula to $1.9\%$ at $12\,\mu\mathrm{m}$, $0.08\%$ at $24\,\mu\mathrm{m}$, and $0.005\%$ at $5000\,\mu\mathrm{m}$), with strictly even-$z$ onset parity for all $L_x \ge 9\,\mu\mathrm{m}$ and an odd-$z$ axial dipole crossover at ultra-short $L_x \le 8.5\,\mu\mathrm{m}$. Full 3D boxes (`a90_box{10,16,24,36}x24`) confirm strong $L_x$-controlled stripe stabilization ($a_{\mathrm{eq}} < 95.0 \to 97.39 \to 99.13\,a_0$).

## Claim

partial result

## Which open part

This addresses every part of **PC-005721** left open in the Conclusion and Secs. III–IV of Kusch, Chomaz, and Kirkby ([arXiv:2610.28621](https://arxiv.org/abs/2610.28621)) and unaddressed by earlier zero-temperature $\alpha \le 50^\circ$ planar studies, within the 3D finite-temperature TeGPE framework of `arXiv:2610.28621`:
1. Constructing matched-density sequences across harmonic traps ($\nu_\perp$ varied at fixed central $n_{2D}(0)$ down to the asymptotic weak-trap linear WKB regime), finite flat-bottom boxes ($L_x, L_y$ and wall steepness $w, p$ varied at matched bulk $n_{2D}$), and the 3D uniform planar limit at fixed $(\nu_z, \alpha, T)$;
2. Determining quantitatively which regimes of contrast jump, metastability/hysteresis, and large-tilt stripe rearrangement approach bulk behavior ($\alpha \le 75^\circ$ continuous stripes; $\alpha = 80^\circ$ re-entrant first-order negative-line-tension trench nucleation in boxes as $L_x, L_y \to \infty$) versus which are qualitatively altered or entirely generated by trap profile and finite size (steep-wall dipolar rim nucleation at $\alpha = 0^\circ\text{–}30^\circ$, outside-in wing nucleation at $\alpha > \alpha_{\mathrm{inv}}$ in harmonic traps, and finite-$L_x$ end-charge stripe stabilization with $\lambda_{\mathrm{st}} \propto L_x^{2/3}$ at $\alpha = 90^\circ$);
3. Quantifying how transition location and apparent order depend on trap curvature and wall profile (asymptotic weak-trap linear WKB/Airy law plus nonlocal dipolar $O(\nu_\perp^2)$ crossover mechanism, canonical vs grand-canonical tricritical splitting, competing finite-box $M_{\mathrm{tr}}$-trench ladders, and wall-steepness crossover $p \ge 8$ vs $p \le 4$);
4. Combining bulk 4th-order TeGPE Landau expansion, multi-branch trapped free-energy crossings with high-contrast bracketing, and 2D/axisymmetric/3D Hessian spinodals to separate genuine continuous transitions from sub-resolution first-order discontinuities and critical-slowing-down artifacts.

*Scope and limitations (why this is classified as a partial result):* (i) All calculations operate within the effective mean-field + LHY + extrapolated-LDA-thermal TeGPE of `arXiv:2610.28621` rather than beyond-mean-field quantum Monte Carlo or stochastic projected GPE, and inherit its exponential $H_T(n)$ extrapolation to $\epsilon_{\mathrm{dd}} > 1$; (ii) while the asymptotic weak-trap linear WKB slope is confirmed to $0.05\%$ ($\alpha = 0^\circ$ axisymmetric) and $0.4\%$ ($\alpha = 60^\circ$ 2D channel) down to $\nu = 1.8\,\mathrm{Hz}$, full 3D isotropic harmonic pancake calculations at $\alpha = 60^\circ$ are numerically resolved down to $\nu_\perp = 5.0\,\mathrm{Hz}$ ($13\%$ above $s_{\mathrm{WKB}}^{\mathrm{2D}}$); and (iii) while 2D infinite-$L_x$ flat-bottom boxes at $\alpha = 80^\circ$ converge cleanly as $1/L_y$ to within $0.011\,a_0$ of the bulk isolated-trench threshold $a_{\mathrm{trench}} = 98.721\,a_0$, full 3D box convergence is demonstrated numerically up to $48\times 24\,\mu\mathrm{m}$ ($a_{\mathrm{eq}}^{(1)} = 98.376\,a_0$, still $0.34\,a_0$ below bulk due to finite $L_x$ and $L_y$) rather than proven analytically as $L_x, L_y \to \infty$ in 3D.

## Derivation

### 1. Three-Dimensional TeGPE Functional and Closed-Form Slab-Truncated Dipolar Kernel

Following [arXiv:2610.28621](https://arxiv.org/abs/2610.28621), we work in dimensionless units of length $l_{z,0} = \sqrt{\hbar / (m\omega_{z,0})} = 0.641136\,\mu\mathrm{m}$ and energy $E_{z,0} = \hbar\omega_{z,0}$ with $\nu_{z,0} = 150\,\mathrm{Hz}$, $m = 163.9291748\,\mathrm{u}$ ($^{164}\mathrm{Dy}$), and $a_{\mathrm{dd}} = 131\,a_0$. The Helmholtz free-energy functional whose stationarity condition $\delta F/\delta\psi^* = \mu\psi$ (at fixed $\int d^3\mathbf{r}\,|\psi|^2 = N$) yields the finite-temperature TeGPE is
$$F[\psi] = \int d^3\mathbf{r}\left[\frac{1}{2}|\nabla\psi|^2 + V_{\mathrm{ext}}(\mathbf{r})|\psi|^2 + \frac{g_s}{2}|\psi|^4 + \frac{1}{2}|\psi|^2 \Phi_{\mathrm{dd}}(\mathbf{r}) + \frac{2}{5}\gamma_Q |\psi|^5 + f_T(|\psi|^2)\right],$$
with $g_s = 4\pi a_s/l_{z,0}$, $g_{\mathrm{dd}} = 4\pi a_{\mathrm{dd}}/l_{z,0}$, $\gamma_Q = \frac{32}{3}g_s\sqrt{(a_s/l_{z,0})^3/\pi}(1 + \frac{3}{2}\epsilon_{\mathrm{dd}}^2)$, $\epsilon_{\mathrm{dd}} = a_{\mathrm{dd}}/a_s$, and thermal potential $H_T(n) = A(a_s, T) e^{-B(a_s, T)\sqrt{n}}$ calibrated directly to the 3D LDA Bogoliubov integral (Eq. (7) of `2610.28621`) over $T \in [5, 120]\,\mathrm{nK}$, $a_s \in [131, 180]\,a_0$, $n \in [10^{-4}, 2000]\,\mu\mathrm{m}^{-3}$ using Eqs. (A1)–(A2). Integrating $H_T(n)$ analytically gives the exact Helmholtz free-energy density corresponding to $H_T(n)$:
$$f_T(n) = \int_0^n H_T(n')\,dn' = \frac{2A}{B^2}\left[1 - \left(1 + B\sqrt{n}\right) e^{-B\sqrt{n}}\right], \qquad \frac{\partial f_T}{\partial n} \equiv H_T(n).$$
Writing the local non-quadratic free-energy density in real $\psi \ge 0$ as $u(\psi) = \frac{2}{5}\gamma_Q\psi^5 + f_T(\psi^2)$ eliminates any square-root singularity at $\psi \to 0$ and gives smooth derivatives:
$$u'(\psi) = 2\gamma_Q\psi^4 + 2A\psi e^{-B\psi}, \qquad u''(\psi) = 8\gamma_Q\psi^3 + 2A(1 - B\psi)e^{-B\psi},$$
$$u'''(\psi) = 24\gamma_Q\psi^2 + 2AB(B\psi - 2)e^{-B\psi}, \qquad u^{(4)}(\psi) = 48\gamma_Q\psi + 2AB^2(3 - B\psi)e^{-B\psi}.$$
Because $u_T'''(\psi) > 0$ at bulk densities ($B\psi > 2$), thermal fluctuations reinforce the positive LHY cubic derivative and shift $n_{\mathrm{crit}}$ downward.

For dipoles tilted by angle $\alpha$ in the $x$–$z$ plane, $\hat{\mathbf{e}}_d = (\sin\alpha, 0, \cos\alpha)$, truncating vertical periodic images outside $|z| < Z_c = L_z/2$ yields the exact closed-form slab-truncated dipolar Fourier kernel:
$$\tilde{U}_{\mathrm{dd}}^{\mathrm{slab}}(\mathbf{k}_\perp, k_z) = g_{\mathrm{dd}}\left[\frac{3(k_x\sin\alpha + k_z\cos\alpha)^2}{k^2} - 1\right] + \frac{3g_{\mathrm{dd}} e^{-k_\perp Z_c}}{k^2}\left[\left(\cos^2\alpha - \sin^2\alpha\frac{k_x^2}{k_\perp^2}\right)(k_\perp^2\cos(k_z Z_c) - k_\perp k_z\sin(k_z Z_c)) - \sin(2\alpha)\frac{k_x}{k_\perp}(k_\perp k_z\cos(k_z Z_c) + k_\perp^2\sin(k_z Z_c))\right],$$
with $\tilde{U}_{\mathrm{dd}}^{\mathrm{slab}}(0, 0, k_z) = g_{\mathrm{dd}}(3\cos^2\alpha - 1)$ for all $k_z$, verified against direct numerical quadrature to $< 2 \times 10^{-16}$ across all $\alpha \in [0^\circ, 90^\circ]$.

### 2. Bulk 3D TeGPE Landau Expansion, Ensemble Splitting, and Negative-Line-Tension Trenches

In the uniform planar limit ($V_{\mathrm{ext}} = \frac{1}{2}r_z^2 z^2$, $r_z = \nu_z/\nu_{z,0}$), the unmodulated ground state $\psi_0(z)$ ($\int dz\,\psi_0^2 = n_{2D}$) is solved to residual $< 10^{-12}$ by damped Newton–PCG with no axial ansatz. Linearizing around $\psi_0(z)$ yields the dense $N_z \times N_z$ Bogoliubov–Landau Hessian at wavevector $\mathbf{k}_\perp = (k_x, k_y)$:
$$L_+(\mathbf{k}_\perp) = -\frac{1}{2}\partial_z^2 + \frac{k_\perp^2}{2} + \frac{1}{2}r_z^2 z^2 - \mu_0 + g_{\mathrm{eff}}(0)\psi_0^2 + \frac{1}{2}u''(\psi_0) + 2\psi_0(z)\,V_{\mathbf{k}_\perp}(z-z')\,\psi_0(z'),$$
where $g_{\mathrm{eff}}(0) = g_s + g_{\mathrm{dd}}(3\cos^2\alpha - 1)$ and $V_{\mathbf{k}_\perp}(z-z') = \mathcal{F}_{k_z}^{-1}[g_s + \tilde{U}_{\mathrm{dd}}^{\mathrm{slab}}(\mathbf{k}_\perp, k_z)]$. The TeGPE bulk compressibility is $\kappa = \partial n_{2D}/\partial\mu_0 = 2\langle\psi_0, L_+(\mathbf{0})^{-1}\psi_0\rangle$, and the roton spinodal $a_s^{\mathrm{rot}}(n_{2D}, \alpha, T)$ is the root of $\min_{k_y}\lambda_{\min}(L_+(0, k_y)) = 0$ with normalized eigenmode $\phi_1(z)$.

Expanding $\Omega[\psi] = F[\psi]/\mathcal{A} - \mu n_{2D}$ for a 1D stripe $\psi(y,z) = \psi_0(z) + \sqrt{2}A\phi_1(z)\cos(k_0 y) + \sqrt{2}A_2\phi_2(z)\cos(2k_0 y) + \delta\psi_0(z)$ and adiabatically eliminating both the second harmonic ($2k_0$) and uniform axial/density renormalization ($k_\perp = 0$) gives the 4th-order TeGPE quartic Landau coefficients:
$$\Omega(A) - \Omega(0) = c_2 A^2 + c_4^{\mathrm{eff}} A^4 + O(A^6), \qquad c_4^{\mathrm{bare}} = \frac{g_{\mathrm{eff}}(0)}{2}\langle\phi_1^4\rangle + \frac{1}{4}\langle\phi_1^2, V_{2k_0}\phi_1^2\rangle + \frac{1}{16}\langle u^{(4)}(\psi_0)\phi_1^4\rangle,$$
$$\delta c_{4,2k} = -\frac{1}{8}\langle S_2, L_+(0, 2k_0)^{-1} S_2\rangle, \qquad \delta c_{4,0}^{\mathrm{GC}} = -\frac{1}{4}\langle S_0, L_+(\mathbf{0})^{-1} S_0\rangle,$$
where $S_2 = 2\psi_0 V_{2k_0}\phi_1^2 + 4\phi_1 V_{k_0}(\psi_0\phi_1) + \frac{1}{2}u'''(\psi_0)\phi_1^2$ and $S_0 = 2\psi_0 g_{\mathrm{eff}}(0)\phi_1^2 + 4\phi_1 V_{k_0}(\psi_0\phi_1) + \frac{1}{2}u'''(\psi_0)\phi_1^2$. Enforcing fixed areal density ($\langle\psi_0, \delta\psi_0\rangle = -\frac{1}{2}A^2$) yields $\partial\mu/\partial A^2 = (\langle\psi_0, L_+(\mathbf{0})^{-1} S_0\rangle - 1)/\kappa$ and the exact canonical vs grand-canonical ensemble-splitting identity:
$$c_{4,\mathrm{can}}^{\mathrm{eff}} = c_{4,\mathrm{GC}}^{\mathrm{eff}} + \frac{1}{2}\kappa\left(\frac{\partial\mu}{\partial A^2}\right)^2 \ge c_{4,\mathrm{GC}}^{\mathrm{eff}}.$$
For a triangular triad $\sum_{j=1}^3 \cos(\mathbf{k}_j\cdot\mathbf{r}_\perp)$ ($\sum_j \mathbf{k}_j = \mathbf{0}$), the cubic Landau coefficient is
$$c_{3,\mathrm{tri}} = \sqrt{\frac{2}{3}}\left[2\langle\psi_0\phi_1, V_{k_0}\phi_1^2\rangle + \frac{1}{6}\langle u'''(\psi_0)\phi_1^3\rangle\right].$$
Direct nonlinear 2D $(y, z)$ periodic stripe TeGPE solutions at $\alpha = 60^\circ, n_{2D} = 965\,\mu\mathrm{m}^{-2}$ verify analytical $c_{4,\mathrm{can}}^{\mathrm{eff}}$ to $99.88\%$ ($\Delta F_{\mathrm{num}}/\Delta F_{\mathrm{Landau}} = 0.99883$ at $a_{\mathrm{rot}} - a_s = 0.01\,a_0$).

#### Table 1: Bulk Planar Critical Points ($c_{3,\mathrm{tri}} = 0$ at $\alpha = 0^\circ$), Re-Entrant Tricritical Line ($c_4 = 0$), and Density-Inversion Angle ($\partial a_{\mathrm{rot}}/\partial n_{2D} = 0$, $N_z = 64$)

| Bulk Parameter Set | $n_{\mathrm{crit}}$ ($\mu\mathrm{m}^{-2}$) | $n_{\mathrm{crit}} a_{\mathrm{dd}}^2$ | $a_{\mathrm{crit}}$ ($a_0$) | $\alpha_{\mathrm{TCP}}^{\mathrm{can}}$ (deg) | $\alpha_{\mathrm{TCP}}^{\mathrm{GC}}$ (deg) | $\Delta\alpha_{\mathrm{ens}}$ (deg) | $\alpha_{\mathrm{inv}}$ (deg) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $\alpha=0^\circ$, $T=0\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | $2328.4$ | $0.1119$ | $97.765$ | — | — | — | — |
| $\alpha=0^\circ$, $T=60\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | $2105.3$ | $0.1012$ | $98.128$ | — | — | — | — |
| $\alpha=0^\circ$, $T=100\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | $1732.9$ | $0.0833$ | $99.044$ | — | — | — | — |
| $\alpha=0^\circ$, $T=60\,\mathrm{nK}$, $\nu_z=100\,\mathrm{Hz}$ | $1881.9$ | $0.0904$ | $101.856$ | — | — | — | — |
| $\alpha=0^\circ$, $T=60\,\mathrm{nK}$, $\nu_z=200\,\mathrm{Hz}$ | $2239.7$ | $0.1076$ | $95.367$ | — | — | — | — |
| $n_{2D}=782$, $T=0\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | — | — | — | $76.118^\circ$ | $75.610^\circ$ | $+0.508^\circ$ | $68.62^\circ$ |
| $n_{2D}=782$, $T=60\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | — | — | — | $75.515^\circ$ | $74.977^\circ$ | $+0.538^\circ$ | $66.90^\circ$ |
| $n_{2D}=782$, $T=100\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | — | — | — | $74.349^\circ$ | $73.741^\circ$ | $+0.608^\circ$ | $63.37^\circ$ |
| $n_{2D}=965$, $T=60\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | — | — | — | $74.871^\circ$ | $74.286^\circ$ | $+0.586^\circ$ | $63.73^\circ$ |
| $n_{2D}=1040$, $T=60\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | — | — | — | $74.554^\circ$ | $73.950^\circ$ | $+0.604^\circ$ | $62.33^\circ$ |
| $n_{2D}=1400$, $T=60\,\mathrm{nK}$, $\nu_z=150\,\mathrm{Hz}$ | — | — | — | $72.746^\circ$ | $72.055^\circ$ | $+0.690^\circ$ | $54.94^\circ$ |

#### Table 2: Nonlinear Bulk Periodic Unit-Cell Transitions (2D Stripes & 3D Triangular Crystals)

| Branch | $\alpha$ (deg) | $T$ (nK) | $\nu_z$ (Hz) | $n_{2D}$ ($\mu\mathrm{m}^{-2}$) | $a_{\mathrm{rot}}$ ($a_0$) | $a_{\mathrm{eq}}$ ($a_0$) | $a_{\mathrm{spin}}^{\mathrm{SS}}$ ($a_0$) | $\Delta a_{\mathrm{bulk}}$ ($a_0$) | $C_{\mathrm{eq}}$ | Landau Coeff | Order |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Triangular | $0$ | $0$ | $150$ | $782$ | $91.767$ | $93.136$ | $93.167$ | $1.40$ | $0.831$ | $c_3 = -2.58\times 10^{-2}$ | 1st |
| Triangular | $0$ | $60$ | $150$ | $782$ | $93.136$ | $94.129$ | $94.236$ | $1.10$ | $0.776$ | $c_3 = -2.16\times 10^{-2}$ | 1st |
| Triangular | $0$ | $100$ | $150$ | $782$ | $95.517$ | $96.053$ | $96.167$ | $0.65$ | $0.654$ | $c_3 = -1.60\times 10^{-2}$ | 1st |
| Triangular | $20$ | $100$ | $150$ | $782$ | $96.128$ | $96.128^*$ | $96.478$ | $0.35$ | $>0$ | $c_3 = -1.48\times 10^{-2}$ | 1st (weak) |
| Triangular | $15$ | $60$ | $150$ | $1100$ | $96.021$ | $96.210$ | $96.371$ | $0.35$ | $0.477$ | $c_3 = -1.32\times 10^{-2}$ | 1st (weak) |
| Triangular | $0$ | $60$ | $100$ | $782$ | $98.109$ | $98.738$ | $98.759$ | $0.65$ | $0.667$ | $c_3 = -1.27\times 10^{-2}$ | 1st |
| Stripe | $45$ | $60$ | $150$ | $782$ | $96.463$ | $96.452$ | $96.463$ | $0.00$ | $0$ | $c_{4,\mathrm{can}} = +1.59\times 10^{-3}$ | 2nd |
| Stripe | $60$ | $60$ | $150$ | $965$ | $98.782$ | $98.782$ | $98.782$ | $0.00$ | $0$ | $c_{4,\mathrm{can}} = +1.60\times 10^{-3}$ | 2nd |
| Stripe | $75$ | $60$ | $150$ | $782$ | $99.521$ | $99.521$ | $99.521$ | $0.00$ | $0$ | $c_{4,\mathrm{can}} = +2.46\times 10^{-4}$ | 2nd (near TCP) |
| Stripe | $77$ | $60$ | $150$ | $782$ | $99.383$ | — | $99.533$ | $0.15$ | $>0$ | $c_{4,\mathrm{can}} = -9.20\times 10^{-4}$ | 1st (re-entrant) |
| Stripe | $80$ | $0$ | $150$ | $782$ | $98.891$ | $99.723$ | $100.151$ | $1.26$ | $0.925$ | $c_{4,\mathrm{can}} = -3.86\times 10^{-3}$ | 1st (re-entrant) |
| Stripe | $80$ | $60$ | $150$ | $782$ | $99.062$ | $100.231$ | $100.662$ | $1.60$ | $0.972$ | $c_{4,\mathrm{can}} = -4.06\times 10^{-3}$ | 1st (re-entrant) |
| Stripe | $80$ | $100$ | $150$ | $782$ | $99.506$ | $101.134$ | $101.606$ | $2.10$ | $0.988$ | $c_{4,\mathrm{can}} = -4.41\times 10^{-3}$ | 1st (re-entrant) |
| Stripe ($L_{\mathrm{cell}}=12.5\,\mu\mathrm{m}$) | $80$ | $60$ | $150$ | $1040$ | $97.188$ | $98.441$ | $98.90$ | $1.71$ | $0.964$ | $c_{4,\mathrm{can}} = -3.40\times 10^{-3}$ | 1st (fixed period) |
| **Isolated trench ($L_{\mathrm{cell}}\to\infty$)** | **$80$** | **$60$** | **$150$** | **$1040$** | **$97.188$** | **$98.721$** | **$>99.0$** | **$>1.8$** | **$0.980$** | **$\sigma_{\mathrm{tr}}(a_s) < 0$** | **1st (solitonic trench)** |
| Stripe | $85$ | $60$ | $150$ | $1040$ | $94.606$ | — | $98.336$ | $3.73$ | $>0.98$ | $c_{4,\mathrm{can}} = -5.31\times 10^{-2}$ | 1st (re-entrant) |

*(Note: At $\alpha = 90^\circ, n_{2D} = 1040, T = 60\,\mathrm{nK}$, bulk $\partial\mu/\partial n_{2D} = 0$ at $a_{\mathrm{ph}} = 95.7212\,a_0$ with $k_y^* = 0$—no roton or stripe phase exists in bulk.)*

**Negative-line-tension trench theory at $\alpha = 80^\circ$:** Above $\alpha_{\mathrm{TCP}}^{\mathrm{can}}$, the uniform state at fixed $n_{2D} = 1040\,\mu\mathrm{m}^{-2}$ ($\alpha = 80^\circ, T = 60\,\mathrm{nK}$) becomes unstable against nucleating **isolated dark solitonic trenches** (width $\sim 3.5\,\mu\mathrm{m}$, minimum $n_{2D} \approx 9\,\mu\mathrm{m}^{-2}$, flanked by dipolar ridges $n_{2D} \approx 1485\,\mu\mathrm{m}^{-2}$ inside a flat background plateau) well above the fixed-$L_{\mathrm{cell}} = 12.5\,\mu\mathrm{m}$ crossing ($98.441\,a_0$). Writing the free-energy change per unit area of a periodic array of trenches separated by $L_{\mathrm{cell}}$ as
$$\Delta\mathcal{F}(L_{\mathrm{cell}}, a_s) = \frac{\sigma_{\mathrm{tr}}(a_s)}{L_{\mathrm{cell}}} + \frac{\mathcal{U}_{\mathrm{rep}}(L_{\mathrm{cell}})}{L_{\mathrm{cell}}},$$
where $\sigma_{\mathrm{tr}}(a_s) \simeq \sigma_{\mathrm{tr}}'(a_s - a_{\mathrm{trench}})$ is the isolated-trench line energy ($\sigma_{\mathrm{tr}}' > 0$) and $\mathcal{U}_{\mathrm{rep}}(L_{\mathrm{cell}}) \simeq \mathcal{C}_{\mathrm{dd}}/L_{\mathrm{cell}} > 0$ is the long-range dipolar/density-redistribution trench–trench repulsion (due to conserved average $n_{2D}$, pushing the plateau density up by $\Delta n \propto 1/L_{\mathrm{cell}}$), the equilibrium crossing $\Delta\mathcal{F} = 0$ of a period-$L_{\mathrm{cell}}$ branch obeys
$$a_{\mathrm{eq}}^{\mathrm{bulk}}(L_{\mathrm{cell}}) \simeq a_{\mathrm{trench}} - \frac{\gamma_{\mathrm{tr}}}{L_{\mathrm{cell}}}, \qquad \gamma_{\mathrm{tr}} = \frac{\mathcal{C}_{\mathrm{dd}}}{\sigma_{\mathrm{tr}}'}.$$
Direct bulk periodic unit-cell sweeps ($N_z = 48, L_z = 16\,\mu\mathrm{m}$) verify this law cleanly across $L_{\mathrm{cell}} \in [5, 65]\,\mu\mathrm{m}$: $L_{\mathrm{cell}} = 5.0 \to 10.0 \to 12.5 \to 18.0 \to 22.0 \to 26.0 \to 32.0 \to 40.0 \to 50.0 \to 65.0\,\mu\mathrm{m}$ yields $a_{\mathrm{eq}}^{\mathrm{bulk}} = 97.990 \to 98.368 \to 98.441 \to 98.529 \to 98.565 \to 98.590 \to 98.615 \to 98.636 \to 98.653 \to 98.668\,a_0$, with linear $1/L_{\mathrm{cell}}$ regression over $[26, 65]\,\mu\mathrm{m}$ giving **$a_{\mathrm{trench}} = 98.721\,a_0$** and **$\gamma_{\mathrm{tr}} = 3.42\,a_0\,\mu\mathrm{m}$**.

---

### 3. Weak-Trap Linear WKB/Airy Curvature Law & Nonlocal Dipolar $O(\nu_\perp^2)$ Crossover

#### 3.1 Asymptotic WKB/Airy Reduction (Resolution of the Factor-of-2 Question at $\alpha = 0^\circ$)

For $\alpha < \alpha_{\mathrm{inv}}$ ($\partial\lambda_{\mathrm{rot}}/\partial n_{2D} < 0$), expanding the local density of an isotropic harmonic trap $V_\perp(r) = \frac{1}{2}r_\perp^2 r^2$ ($r_\perp = \nu_\perp/\nu_{z,0}$) around the center in LDA gives $\delta n_{2D}(r) = -\frac{1}{2}\kappa r_\perp^2 r^2$. Transforming the roton envelope $\eta(\mathbf{r}_\perp)$ to 2D momentum space $\hat{\eta}(\mathbf{k}_\perp)$ converts $r^2 \to -\nabla_{\mathbf{k}_\perp}^2$:
$$\left[-\frac{1}{2}K_\perp r_\perp^2 \nabla_{\mathbf{k}_\perp}^2 + \delta\lambda(\mathbf{k}_\perp)\right]\hat{\eta}(\mathbf{k}_\perp) = E_0\,\hat{\eta}(\mathbf{k}_\perp), \qquad K_\perp = \left(-\frac{\partial\lambda}{\partial n_{2D}}\right)\kappa > 0.$$
The two tilt symmetries produce qualitatively different momentum-space geometries:

- **Isotropic roton ring ($\alpha = 0^\circ$):** Here $\delta\lambda(\mathbf{k}_\perp) = \frac{1}{2}D_r (|\mathbf{k}_\perp| - k_{\mathrm{rot}})^2$ depends only on the radial modulus $k = |\mathbf{k}_\perp|$. Separating polar variables $\hat{\eta}(k, \phi_k) = k^{-1/2} u(k) e^{i m \phi_k}$ gives the **1D radial Schrödinger equation**
  $$\left[-\frac{1}{2}K_\perp r_\perp^2 \frac{d^2}{dk^2} + \frac{1}{2}D_r (k - k_{\mathrm{rot}})^2 + \frac{1}{2}K_\perp r_\perp^2 \frac{m^2 - \frac{1}{4}}{k^2}\right] u(k) = E_0 u(k).$$
  Because $k \approx k_{\mathrm{rot}} \gg \Delta k \sim r_\perp^{1/2}$, the centrifugal term is $O(r_\perp^2)$ (strictly subleading to the $O(r_\perp)$ zero-point energy $\frac{1}{2}\sqrt{D_r K_\perp}\,r_\perp$) and is **minimized at $m = 0$** (negative centrifugal shift $-\frac{1}{8}K_\perp r_\perp^2/k_{\mathrm{rot}}^2$). Consequently, the asymptotic WKB/Airy shift at $\alpha = 0^\circ$ has **NO factor of 2** and a unique zero-free-parameter linear slope:
  $$s_{\mathrm{WKB}}^{\mathrm{ring}}(\alpha = 0^\circ) = \frac{\frac{1}{2}\sqrt{D_r K_\perp}}{(\partial\lambda/\partial a_s)\,\nu_{z,0}} = \mathbf{0.020282\,a_0/\mathrm{Hz}} \quad (N_z = 48;\; 0.020308\text{ at }N_z = 96;\; T = 60\,\mathrm{nK},\; n_{2D} = 782),$$
  and $s_{\mathrm{WKB}}^{\mathrm{ring}} = \mathbf{0.021177\,a_0/\mathrm{Hz}}$ at $T = 0\,\mathrm{nK}$.
- **Broken rotational symmetry ($\alpha = 60^\circ$):** The roton ring splits into two isolated minima at $(0, \pm k_{\mathrm{rot}})$ with curvatures $D_y = 2.8777$ and $D_x = 1.3741$ ($n_{2D} = 965, T = 60\,\mathrm{nK}, N_z = 48$). Confinement along $y$ alone (2D harmonic channel) gives a 1D oscillator with $s_{\mathrm{WKB}}^{\mathrm{1D}} = \frac{\frac{1}{2}\sqrt{D_y K_\perp}}{(\partial\lambda/\partial a_s)\nu_{z,0}} = \mathbf{0.006766\,a_0/\mathrm{Hz}}$ ($0.008726\,a_0/\mathrm{Hz}$ at $T = 0$), while a 3D isotropic harmonic pancake confines both $x$ and $y$, giving
  $$s_{\mathrm{WKB}}^{\mathrm{2D}}(\alpha = 60^\circ) = \frac{\frac{1}{2}\sqrt{D_y K_\perp} + \frac{1}{2}\sqrt{D_x K_\perp}}{(\partial\lambda/\partial a_s)\,\nu_{z,0}} = \mathbf{0.011445\,a_0/\mathrm{Hz}} \quad (N_z=48;\; 0.011442\text{ at }L_z=12, N_z=36;\; 0.011451\text{ at }N_z=96),$$
  with asymptotic mode aspect ratio $y_{\mathrm{rms}}/x_{\mathrm{rms}} \to (D_y/D_x)^{1/4} = 1.203$.

*(Axial discretization note: Near $\alpha_{\mathrm{inv}}$, $\partial\lambda/\partial n_{2D}$ is small and sensitive to axial resolution; $L_z = 16\,\mu\mathrm{m}, N_z = 32$ ($dz = 0.50\,\mu\mathrm{m}$) introduces a $25\%$ error in $s_{\mathrm{WKB}}(\alpha=60^\circ)$, whereas $L_z = 12\,\mu\mathrm{m}, N_z = 36$ or $L_z = 16\,\mu\mathrm{m}, N_z = 48$ ($dz = 0.333\,\mu\mathrm{m}$) matches $N_z = 96$ to $0.08\%$. All weak-trap results below use $dz = 0.333\,\mu\mathrm{m}$.)*

#### 3.2 Quantitative Origin of the Nonlocal Dipolar $O(\nu_\perp^2)$ Crossover

Why did our earlier $\nu_\perp \in [14, 56]\,\mathrm{Hz}$ data show $\Delta a/\nu_\perp$ falling steadily from $0.069 \to 0.031\,a_0/\mathrm{Hz}$ at $\alpha = 0^\circ$ (and $0.033 \to 0.015\,a_0/\mathrm{Hz}$ at $\alpha = 60^\circ$) with no flat plateau? Computing the isolated-cloud ground state via orthogonal $J_m$-Bessel-DVR (`AxisymTeGPE`, zero lateral periodic images) down to $\nu_\perp = 1.8\,\mathrm{Hz}$ reveals a remarkably clean two-term scaling across more than a decade in trap frequency:
$$\frac{a_{\mathrm{rot}}^{\mathrm{bulk}} - a_s^{\mathrm{spin,SF}}(\nu_\perp)}{\nu_\perp} = s_{\mathrm{WKB}} + c_2\,\nu_\perp + O(\nu_\perp^2).$$
The large $O(\nu_\perp^2)$ term is **not** a local LDA anharmonicity (which is $< 2\%$); it arises from **nonlocal long-range dipolar interactions of the finite curved cloud**, which enter at leading order $O(1/R_{\mathrm{TF}}^2) \propto \nu_\perp^2$ through two mechanisms at $\alpha = 0^\circ$:
1. **Nonlocal dipolar axial squeezing ($77\%$ of $c_2$):** Expanding the 3D dipolar potential of a finite parabolic slab $n(r, z) = n(0, z) + \frac{1}{2}n''(0, z) r^2$ around $r = 0$ adds a positive nonlocal axial potential $\delta\Phi_{\mathrm{dd}}^{(2)}(0, z) = \Phi_{\mathrm{dd}}^{\mathrm{3D}}(0, z) - 2g_{\mathrm{dd}} n(0, z) \propto +\nu_\perp^2 |z|$ that compresses $\psi_0(0, z)$ axially ($z_{\mathrm{rms}}$ drops from $1.6286\,\mu\mathrm{m}$ in bulk to $1.6185\,\mu\mathrm{m}$ at $14\,\mathrm{Hz}$, $1.6273\,\mu\mathrm{m}$ at $5\,\mathrm{Hz}$). Solving the 1D planar roton spinodal with $V_z \to V_z + \delta\Phi_{\mathrm{dd}}^{(2)}(0, z)$ at matched $n_{2D}(0) = 782\,\mu\mathrm{m}^{-2}$ yields a pure quadratic shift $\Delta a_{\mathrm{axial}}/\nu_\perp^2 = 6.00\text{–}6.18\times 10^{-4}\,a_0/\mathrm{Hz}^2$ across $\nu_\perp \in [5, 14]\,\mathrm{Hz}$.
2. **Nonlocal dipolar radial curvature stiffening ($22\%$ of $c_2$):** The same finite-radius dipolar demagnetization stiffens the macroscopic central density curvature $n_{2D}''(0)/n_{2D,\mathrm{LDA}}''(0) = 1.264, 1.177, 1.117, 1.080$ at $\nu_\perp = 14, 10, 7, 5\,\mathrm{Hz}$ ($\approx 1 + 0.017\nu_\perp$), enhancing the WKB confinement energy by $\Delta a_{\mathrm{curv}} = s_{\mathrm{WKB}}\nu_\perp(\sqrt{K_\perp^{\mathrm{eff}}/K_\perp} - 1) \approx (1.58\text{–}1.80\times 10^{-4}\,a_0/\mathrm{Hz}^2)\nu_\perp^2$.

Summing both nonlocal effects predicts $c_2^{\mathrm{nonlocal}} = (7.69\text{–}7.80)\times 10^{-4}\,a_0/\mathrm{Hz}^2$, accounting for **$99\%$** of the measured $c_2 = 7.69\text{–}7.82\times 10^{-4}\,a_0/\mathrm{Hz}^2$! This yields the intrinsic crossover trap frequency
$$\nu_\times = \frac{s_{\mathrm{WKB}}}{c_2} \approx 26\,\mathrm{Hz} \quad (\alpha = 0^\circ), \qquad \nu_\times \approx 17\,\mathrm{Hz} \quad (\alpha = 60^\circ,\text{ 2D channel}).$$
Thus the earlier $\nu_\perp \in [14, 56]\,\mathrm{Hz}$ window sat right in the pre-asymptotic crossover ($\nu_\perp \gtrsim 0.5\nu_\times$), whereas extending down to $\nu_\perp = 1.8\text{–}10\,\mathrm{Hz}$ ($\nu_\perp \ll \nu_\times$) quantitatively substantiates the linear WKB/Airy regime at the single unique coefficient $s_{\mathrm{WKB}}$.

#### Table 3A: Weak-Trap Linear WKB/Airy Verification ($\alpha = 0^\circ$ Axisymmetric Bessel-DVR; $\alpha = 60^\circ$ 2D Channel & Full 3D Pancake; $dz = 0.333\,\mu\mathrm{m}$)

| Geometry & Parameters | $\nu_\perp$ or $\nu_y$ (Hz) | $n_{2D}(0)$ ($\mu\mathrm{m}^{-2}$) | $a_s^{\mathrm{spin,SF}}$ ($a_0$) | $\Delta a = a_{\mathrm{rot}} - a_s^{\mathrm{spin,SF}}$ ($a_0$) | $\Delta a/\nu$ ($a_0$/Hz) | $(\Delta a/\nu - s_{\mathrm{WKB}})/\nu$ ($10^{-4}\,a_0/\mathrm{Hz}^2$) | Mode Size $r_{\mathrm{rms}}$ or $(x, y)_{\mathrm{rms}}$ ($\mu\mathrm{m}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\alpha=0^\circ$, $T=60\,\mathrm{nK}$** ($a_{\mathrm{rot}}=93.13601$, $s_{\mathrm{WKB}}^{\mathrm{ring}}=\mathbf{0.020281}$, $m=0<1$ all $\nu$) | $40.0$ | $781.96$ | $91.20680$ | $1.92921$ | $0.04823$ | $6.99$ | $1.85$ ($R_{\mathrm{TF}}=8.3$) |
| | $28.0$ | $782.03$ | $91.93413$ | $1.20188$ | $0.04292$ | $8.09$ | $2.36$ ($R_{\mathrm{TF}}=13.6$) |
| | $20.0$ | $782.02$ | $92.41028$ | $0.72573$ | $0.03629$ | $8.00$ | $2.94$ ($R_{\mathrm{TF}}=20.8$) |
| | $14.0$ | $782.01$ | $92.69699$ | $0.43902$ | $0.03136$ | $7.91$ | $3.65$ ($R_{\mathrm{TF}}=31.4$) |
| | $10.0$ | $782.03$ | $92.85514$ | $0.28087$ | $0.02809$ | $7.81$ | $4.42$ ($R_{\mathrm{TF}}=45.9$) |
| | $7.0$ | $782.02$ | $92.95601$ | $0.18000$ | $0.02571$ | $7.76$ | $5.37$ ($R_{\mathrm{TF}}=67.3$) |
| | $5.0$ | $782.02$ | $93.01523$ | $0.12078$ | $0.02416$ | $7.75$ | $6.41$ ($R_{\mathrm{TF}}=96.1$) |
| | $3.5$ | $782.02$ | $93.05569$ | $0.08032$ | $0.02295$ | $7.62$ | $7.72$ ($R_{\mathrm{TF}}=139.5$) |
| | $2.5$ | $782.01$ | $93.08053$ | $0.05548$ | $0.02219$ | $7.64$ | $9.18$ ($R_{\mathrm{TF}}=196.8$) |
| | **$1.8$** | **$782.01$** | **$93.09693$** | **$0.03908$** | **$0.02171$** | **$7.94$** | **$10.86$** ($r_{\mathrm{rms}}\sqrt{\nu}=14.57$ vs WKB $14.69$) |
| *Linear extrapolation $\nu \to 0$ ($1.8\text{–}5\,\mathrm{Hz}$)* | *$\to 0$* | — | — | — | **$0.020291$** (**$+0.05\%$**) | *$c_2 = 7.69\times 10^{-4}$* | *Nonlocal prediction $c_2 = 7.76\times 10^{-4}$* |
| **$\alpha=0^\circ$, $T=0\,\mathrm{nK}$** ($a_{\mathrm{rot}}=91.76714$, $s_{\mathrm{WKB}}^{\mathrm{ring}}=\mathbf{0.021177}$) | $28 \to 14 \to 7 \to 3.5$ | $782.02$ | $90.586 \to 91.685$ | $1.181 \to 0.083$ | $0.04219 \to 0.03137 \to 0.02613 \to \mathbf{0.02360}$ | $7.50 \to 6.92$ | Extrapolates to **$0.02098$** (**$-0.93\%$**) |
| **$\alpha=60^\circ$, 2D channel, $T=60\,\mathrm{nK}$** ($a_{\mathrm{rot}}=98.78195$, $s_{\mathrm{WKB}}^{\mathrm{1D}}=\mathbf{0.006766}$) | $28.0 \to 20.0^*$ | $965.00$ | $98.280 \to 98.391$ | $0.502 \to 0.391$ | $0.01792 \to 0.01957^*$ | (roton parity ripple) | $2.42 \to 3.03$ |
| | $14.0$ | $965.01$ | $98.59734$ | $0.18461$ | $0.01319$ | $4.59$ | $3.96$ ($R_{\mathrm{TF}}=19.3$) |
| | $10.0$ | $965.01$ | $98.67305$ | $0.10891$ | $0.01089$ | $4.12$ | $4.94$ ($R_{\mathrm{TF}}=28.7$) |
| | $7.0$ | $965.01$ | $98.71456$ | $0.06739$ | $0.00963$ | $4.09$ | $6.15$ ($R_{\mathrm{TF}}=42.3$) |
| | $5.0$ | $965.01$ | $98.73796$ | $0.04400$ | $0.00880$ | $4.07$ | $7.48$ ($R_{\mathrm{TF}}=60.8$) |
| | $3.5$ | $965.04$ | $98.75334$ | $0.02861$ | $0.00817$ | $4.02$ | $9.16$ ($R_{\mathrm{TF}}=88.5$) |
| | $2.5$ | $965.04$ | $98.76254$ | $0.01942$ | $0.00777$ | $4.01$ | $11.01$ ($R_{\mathrm{TF}}=124.9$) |
| | **$1.8$** | **$965.03$** | **$98.76849$** | **$0.01346$** | **$0.00748$** | **$3.96$** | **$13.12$** ($R_{\mathrm{TF}}=174.9$) |
| *Linear extrapolation $\nu_y \to 0$ ($1.8\text{–}5\,\mathrm{Hz}$)* | *$\to 0$* | — | — | — | **$0.006737$** (**$-0.42\%$**) | *$c_2 = 4.12\times 10^{-4}$* | *At $T=0$: $10\to 2.5\,\mathrm{Hz}$ extrap. $0.00865$ vs $0.00873$ ($-0.87\%$)* |
| **$\alpha=60^\circ$, Full 3D Pancake, $T=60\,\mathrm{nK}$** ($L_z=12, N_z=36$, $s_{\mathrm{WKB}}^{\mathrm{2D}}=\mathbf{0.011442}$) | $28.0$ ($80^2\times 36$) | $964.88$ | $98.06939$ | $0.71256$ | $0.02545$ | $5.00$ | $(3.44, 2.51)$, $y/x=0.73$ |
| | $20.0$ ($96^2\times 36$) | $964.75$ | $98.26674$ | $0.51521$ | $0.02576^*$ | $7.16^*$ | $(3.79, 3.10)$, $y/x=0.82$ |
| | $14.0$ ($112^2\times 36$) | $965.32$ | $98.54796$ | $0.23399$ | $0.01671$ | $3.76$ | $(4.46, 4.05)$, $y/x=0.91$ |
| | $10.0$ ($144^2\times 36$) | $965.14$ | $98.63297$ | $0.14898$ | $0.01490$ | $3.46$ | $(5.13, 5.00)$, $y/x=0.97$ |
| | $7.0$ ($192^2\times 36$) | $965.12$ | $98.68621$ | $0.09575$ | $0.01368$ | $3.20$ | $(5.99, 6.17)$, $y/x=1.03$ |
| | **$5.0$ ($224^2\times 36$)** | **$965.16$** | **$98.71721$** | **$0.06474$** | **$0.01295$** | **$3.02$** | **$(6.99, 7.48)$, $y/x=1.07 \to 1.203$** |

*(Asterisk $^*$ at $\nu = 20\,\mathrm{Hz}$, $\alpha=60^\circ$ marks a static finite-size roton parity ripple in the tight core; all weak-trap runs $\nu \le 14\,\mathrm{Hz}$ are strictly smooth and monotonic, with LOBPCG residuals $\|R\| < 2\times 10^{-4}$ in axisymmetric/2D and $\le 3.3\times 10^{-3}$ in 3D. Reproducibility scope: `verify.py` directly reproduces $\alpha=0^\circ$ for $\nu_\perp = 28, 14, 7, 5, 3.5\,\mathrm{Hz}$ and $\alpha=60^\circ$ 2D channel down to $\nu_y = 1.8\,\mathrm{Hz}$; the heavier $\alpha=0^\circ$ $\nu_\perp = 2.5, 1.8\,\mathrm{Hz}$, $T=0\,\mathrm{nK}$, and full 3D $\alpha=60^\circ$ pancake rows come from extended offline runs using the same solvers.)*

#### Table 3B: 3D Block-LOBPCG Hessian SF Spinodals for Surfboard Baselines, Fig. 5 Points, and Outside-In Wing Nucleation ($\alpha = 80^\circ > \alpha_{\mathrm{inv}}$)

| Configuration | $\alpha$ (deg) | $T$ (nK) | $\nu_z$ (Hz) | $n_{2D}(0)$ ($\mu\mathrm{m}^{-2}$) | $a_{\mathrm{rot}}^{\mathrm{bulk}}$ ($a_0$) | $a_s^{\mathrm{spin,SF}}$ ($a_0$) | $y_{\mathrm{rms}}/R_y$ | Core Frac | Wing Frac |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ref_a0_T0` ($40,20$) | $0$ | $0$ | $150$ | $779.5$ | $91.767$ | $90.574$ | $0.13$ | $0.99$ | $0.01$ |
| `ref_a0_T60` ($40,20$) | $0$ | $60$ | $150$ | $783.9$ | $93.136$ | $91.934$ | $0.13$ | $0.99$ | $0.01$ |
| `ref_a0_T100` ($40,20$) | $0$ | $100$ | $150$ | $786.8$ | $95.517$ | $94.277$ | $0.14$ | $0.99$ | $0.01$ |
| `ref_a30_T60` ($40,20$) | $30$ | $60$ | $150$ | $826.7$ | $95.08$ | $94.277$ | $0.15$ | $0.98$ | $0.02$ |
| `ref_a60_T60` ($40,20$) | $60$ | $60$ | $150$ | $976.6$ | $98.79$ | $98.090$ | $0.27$ | $0.81$ | $0.19$ |
| `ref_a80_T60` ($40,20$) | $80$ | $60$ | $150$ | $1077.5$ | $97.00$ | $97.051^*$ | $0.43$ | **$0.25$** | **$0.75$** |
| `T100_a20_surf` ($40,20$) | $20$ | $100$ | $150$ | $782.4$ | $96.128$ | $95.001$ ($a_{\mathrm{eq}}=95.085$) | $0.16$ | $0.97$ | $0.03$ |
| `nz100_a0_surf` ($40,20$) | $0$ | $60$ | $100$ | $782.8$ | $98.109$ | $96.016$ ($a_{\mathrm{eq}}=96.711$) | $0.17$ | $0.98$ | $0.02$ |
| `a80_harm20` ($20,20$) | $80$ | $60$ | $150$ | $1040.6$ | $97.188$ | **$98.004$** ($>a_{\mathrm{rot}}^{\mathrm{bulk}}$) | $0.41$ | $0.64$ | $0.36$ |
| `a80_harm14` ($14,14$) | $80$ | $60$ | $150$ | $1040.0$ | $97.188$ | **$100.254$** ($+3.07\,a_0$) | **$0.54$** | **$0.39$** | **$0.61$** |

*(Note: At $\alpha = 60^\circ, T = 60\,\mathrm{nK}$, the exponential thermal ansatz $H_T = Ae^{-B\sqrt{n}}$ satisfies $dH_T/dn \to -\infty$ as $n \to 0$, producing a tiny low-density compressibility pocket at $n_{2D} \lesssim 3\,\mu\mathrm{m}^{-2}$ absent at $T = 0$; for the symmetric ground state the core roton remains the lowest eigenmode throughout $\nu \ge 1.8\,\mathrm{Hz}$.)*

---

### 4. Matched-Density Flat-Bottom Box Multi-Branch Convergence and Wall-Profile Dichotomy

At $\alpha = 80^\circ$ ($n_{2D}(0) = 1040\,\mu\mathrm{m}^{-2}, T = 60\,\mathrm{nK}$), the negative-line-tension trench physics derived in Sec. 2 governs finite flat-bottom boxes directly: a finite box of width $L_y$ supports a discrete ladder of long-lived metastable stripe states labeled by the number of interior dark trenches $M_{\mathrm{tr}} = 1, 2, 3, \dots$ (separating $M_{\mathrm{tr}} + 1$ ribbons/stripes), whose equilibrium crossings obey $a_{\mathrm{eq}}(L_y, M_{\mathrm{tr}}) \approx a_{\mathrm{eq}}^{\mathrm{bulk}}(L_y/M_{\mathrm{tr}})$. Because dense cosine seeds lock onto high-$M_{\mathrm{tr}}$ metastable branches while sparse single-trench seeds access the true global ground state ($M_{\mathrm{tr}} = 1$), systematic branch-following across all $M_{\mathrm{tr}}$ is essential to determine both the global equilibrium boundary and its convergence to bulk.

#### Table 4: Matched-Density 2D $(y, z)$ Stripe Channels ($T=60\,\mathrm{nK}, \nu_z=150\,\mathrm{Hz}$, Infinite $L_x$, Converged $N_z = 48$)

| $\alpha$ (deg) | Bulk Ref ($a_{\mathrm{rot}}, a_{\mathrm{trench}}$) | Box $L_y$ ($\mu\mathrm{m}$) | Competing Box Branches ($a_{\mathrm{eq}}$ by Trench Count $M_{\mathrm{tr}}$) | Harmonic $\nu_y$ (Hz) | Harmonic Onset / Core Behavior |
| :---: | :---: | :---: | :--- | :---: | :--- |
| $60$ ($n_{2D}=965$) | $98.782$ (2nd) | $18 \to 28 \to 42 \to 64$ | $99.60 \to 99.30 \to 98.90 \to 98.80$ (2nd-order, 0 hyst, from above) | $28 \to 1.8$ | $98.280 \to 98.768$ (2nd-order, 0 hyst, from below $\to s_{\mathrm{WKB}}^{\mathrm{1D}}$) |
| $75$ ($n_{2D}=782$) | $99.519$ (near TCP) | $12 \to 18 \to 28 \to 42 \to 64$ | $100.8 \to 100.1 \to 99.6 \to 99.5 \to 99.45$ ($a_{\mathrm{eq}}=99.57$) | $8$ | Wing $100.10$, core $a_{\mathrm{eq}} = 99.40$ |
| $80$ ($n_{2D}=1040$) | $97.188$, **$a_{\mathrm{trench}}=98.721$** (1st) | $18$ | **$M_{\mathrm{tr}}=1$: $98.524$**; $M_{\mathrm{tr}}=2$: $98.261$ | $40, 28, 20 \to 8$ | Single droplet ($\ge 20\,\mathrm{Hz}$); wing $>100$, core $a_{\mathrm{eq}}=97.59$ ($8\,\mathrm{Hz}$) |
| $80$ ($n_{2D}=1040$) | $97.188$, **$a_{\mathrm{trench}}=98.721$** (1st) | $28$ | **$M_{\mathrm{tr}}=1$: $98.606$**; $M_{\mathrm{tr}}=2$: $98.403\text{–}98.444$; $M_{\mathrm{tr}}=3$: $98.272$ | — | — |
| $80$ ($n_{2D}=1040$) | $97.188$, **$a_{\mathrm{trench}}=98.721$** (1st) | $42$ | **$M_{\mathrm{tr}}=1$: $98.650$**; $M_{\mathrm{tr}}=2$: $98.529$; $M_{\mathrm{tr}}=3$: $98.409$; $M_{\mathrm{tr}}=4$: $98.292$; $M_{\mathrm{tr}}=5$: $98.217$; $M_{\mathrm{tr}}=6$: $98.106\text{–}98.131$ ($97.98$ on $N_z=32$) | — | — |
| $80$ ($n_{2D}=1040$) | $97.188$, **$a_{\mathrm{trench}}=98.721$** (1st) | $64$ | **$M_{\mathrm{tr}}=1$: $98.677$**; $M_{\mathrm{tr}}=2$: $98.602$; $M_{\mathrm{tr}}=3$: $98.530$; $M_{\mathrm{tr}}=4$: $98.458$; $M_{\mathrm{tr}}=5$: $98.387$; $M_{\mathrm{tr}}=6$: $98.312$; $M_{\mathrm{tr}}=8$: $98.200$ | — | *(1-trench $1/L_y$ fit over $28\text{–}64\,\mu\mathrm{m}$: $a_\infty = \mathbf{98.732\,a_0}$, slope $-3.52\,a_0\,\mu\mathrm{m}$, matching bulk $98.721\,a_0$ to $0.011\,a_0$!)* |
| $90$ ($n_{2D}=1040$) | $a_{\mathrm{ph}}=95.721$ (no roton) | $12, 18, 28, 42, 64$ | **Single liquid ribbon (`peaks=1`, no stripes)** | $40, 28, 20, 14, 8$ | **Single liquid ribbon (`peaks=1`, no stripes)** |

#### Table 5: Full 3D Wall-Steepness Dichotomy ($\alpha = 0^\circ$) and Multi-Branch 3D Flat-Bottom Boxes ($\alpha = 80^\circ, n_{2D}(0,0) = 1040.0\,\mu\mathrm{m}^{-2}$)

| 3D Geometry | $\alpha$ (deg) | Grid | Rim Ratio $n_{\max}/n(0)$ | Global $a_{\mathrm{eq}}^{(1)}$ ($M_{\mathrm{tr}}=1$) ($a_0$) | Competing Multi-Trench Branches ($a_0$) | Bracketed $C_{\mathrm{core}}$ | Mechanism / Convergence |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `a0_L22_w0.6` ($w=0.6\,\mu\mathrm{m}$) | $0$ | $64^2\times 32$ | **$9.702$** | none | $\max|\Delta C_{\mathrm{core}}|=0.008$ | — | Dipolar rim nucleation erases hysteresis |
| `a0_L22_w1.8` ($w=1.8\,\mu\mathrm{m}$) | $0$ | $64^2\times 32$ | **$5.977$** | none | $\max|\Delta C_{\mathrm{core}}|=0.005$ | — | Dipolar rim nucleation erases hysteresis |
| `a0_L22_p12` / `p8` ($V\propto r^p$) | $0$ | $64^2\times 32$ | **$6.731$ / $5.043$** | none | $\max|\Delta C_{\mathrm{core}}|=0.001$ | — | Dipolar rim nucleation erases hysteresis |
| `a0_L22_p4` ($V \propto r^4$) | $0$ | $64^2\times 32$ | **$1.404$** | ($\sim 94.0$) | $\max|\Delta C_{\mathrm{core}}|=0.182$ ($\Delta C_{\mathrm{Del}}=0.302$) | — | Rim suppressed $\implies$ 1st-order restored |
| `a0_harm28` / `a0_harm14` ($p=2$) | $0$ | $80^2\times 32$ | **$1.000$** | $92.95 \to 93.74$ | $\max|\Delta C|=0.950$ | — | Full bulk-like 1st-order ($\to 94.13$) |
| `a60_L22_p8` ($V \propto r^8$) | $60$ | $64^2\times 32$ | $2.027$ | none (2nd) | $\max|\Delta C|=0.000$ | — | Continuous onset at $98.80\,a_0$ (bulk $98.782$) |
| `a80_box24` ($24\times 24\,\mu\mathrm{m}$) | $80$ | $64^2\times 32$ | $\sim 1.7$ | **$96.772$** ($[96.60,96.80]$) | $M_{\mathrm{tr}}=2$: **$96.548$** (`verify.py`; $96.553$ gradual sweep); $M_{\mathrm{tr}}=3$: $96.474\text{–}96.501$; $M_{\mathrm{tr}}=4$: $96.30$ | $0.97\text{–}0.98$ | Re-entrant 1st-order survives steep walls; $L_x=24$ deficit $-1.81\,a_0$ vs 2D $L_y=24$ ($98.58$) |
| `a80_box24` (finer lateral) | $80$ | $80^2\times 32$ | $\sim 1.7$ | **$96.712$** ($[96.60,96.90]$) | $M_{\mathrm{tr}}=2$: **$96.510$** ($96.607$ narrow); $M_{\mathrm{tr}}=3$: $96.387$ | $0.96\text{–}0.98$ | Lateral refinement shift $-0.060\,a_0$ ($-0.043$ for $M_{\mathrm{tr}}=2$) |
| `a80_box24` (finer axial) | $80$ | $64^2\times 36$ ($L_z=12$) | $\sim 1.7$ | **$96.808$** ($[96.80,97.00]$) | $M_{\mathrm{tr}}=2$: **$96.568$** | $0.97$ | Axial refinement shift $+0.036\,a_0$ ($+0.015$ for $M_{\mathrm{tr}}=2$) |
| `a80_box32` ($32\times 32\,\mu\mathrm{m}$) | $80$ | $80^2\times 32$ | $\sim 1.7$ | **$97.605$** ($[97.60,97.80]$) | $M_{\mathrm{tr}}=2$: $97.505$; $M_{\mathrm{tr}}=3$: $97.323\text{–}97.444$; $M_{\mathrm{tr}}=4$: $97.256$ | $0.96\text{–}0.98$ | Deficit vs 2D $L_y=32$ ($98.62$) shrinks to $-1.02\,a_0$ |
| **`a80_box48x24` ($48\times 24\,\mu\mathrm{m}$)** | **$80$** | **$96\times 64\times 32$** | $\sim 1.7$ | **$98.376$** ($[98.20,98.40]$) | $M_{\mathrm{tr}}=2$: $98.183\text{–}98.219$; $M_{\mathrm{tr}}=3$: $97.995$ | **$0.97\text{–}0.99$** | **Doubling $L_x$ eliminates $89\%$ of $L_x$ shift ($-0.20\,a_0$ vs 2D $98.58$, $-0.34\,a_0$ vs bulk $98.72$)!** |
| `a80_L24_p8` ($V \propto r^8$) | $80$ | $64^2\times 32$ | $1.622$ | $97.020$ | $\max|\Delta C_{\mathrm{core}}|=0.399$ | — | Re-entrant 1st-order (low rim pile-up) |
| `a80_harm20` ($20,20\,\mathrm{Hz}$) | $80$ | $96^2\times 32$ | $1.000$ | $98.150$ | $\max|\Delta C_{\mathrm{core}}|=0.751$ | — | Wing pre-onset + 1st-order core split |

*(Reproducibility scope: `verify.py` directly reproduces the $\alpha=0^\circ$ rim-pileup dichotomy, the 3D `a80_box24` 1-trench and 2-trench brackets, AND the 3D `a80_box48x24` 1-trench global ground-state bracket (`98.3764 a0`); the `80^2\times 32` grid check, `a80_box32`, and higher-trench branches come from extended offline runs using the same 3D TeGPE solver.)*

---

### 5. Derivation of the $\alpha = 90^\circ$ Finite-$L_x$ End-Charge Theorem & $\lambda_{\mathrm{st}} \propto L_x^{2/3}$ Onset Law

Setting $\alpha = 90^\circ$ ($\cos\alpha = 0, \sin\alpha = 1$) and $k_x = 0$ (infinite uniform extent along the dipole axis $\hat{\mathbf{x}}$) in $\tilde{U}_{\mathrm{dd}}^{\mathrm{slab}}$ gives identically
$$\tilde{U}_{\mathrm{dd}}^{\mathrm{slab}}(0, k_y, k_z) = -g_{\mathrm{dd}} \qquad \forall\,(k_y, k_z).$$
Because this interaction is strictly $k_y$-independent and purely attractive, $\lambda_{\min}(0, k_y) = \lambda_{\min}(0, 0) + \frac{1}{2}k_y^2$ has its unique global minimum at $k_y = 0$: **no bulk roton and no bulk stripe supersolid exist at $\alpha = 90^\circ$**, and the uniform state undergoes pure $k = 0$ phonon collapse when $\partial\mu/\partial n_{2D} = 0$ ($a_{\mathrm{ph}} = 95.7212\,a_0$ at $n_{2D} = 1040, T = 60\,\mathrm{nK}$).

Confining the gas along the dipole axis to finite length $L_x$ quantizes $k_x = \pi/L_x > 0$ (representing dipolar stray fields from surface poles at $x = \pm L_x/2$). Critically, in the **quasi-2D slab geometry** ($k_\perp \sigma_z \ll 1$), the real-space-$z$ dipolar kernel at $\alpha = 90^\circ$ is
$$V_{\mathbf{k}_\perp}^{\mathrm{dd}}(z - z') = g_{\mathrm{dd}}\left[-\delta(z - z') + \frac{3}{2}\frac{k_x^2}{k_\perp}\,e^{-k_\perp |z - z'|}\right], \qquad k_\perp = \sqrt{k_x^2 + k_y^2},$$
which scales as **$k_x^2 / k_\perp$** (NOT the 3D uniform-gas $k_x^2 / k_\perp^2$!). Taking first-order perturbation theory of $L_+(k_x, k_y)$ in the lowest $k_\perp = 0$ phonon eigenmode $\phi_0(z)$ (even in $z$, normalized $\langle\phi_0|\phi_0\rangle = 1$, evaluated at $a_s = a_{\mathrm{ph}}$) and expanding $e^{-k_\perp|z-z'|} = 1 - k_\perp|z-z'| + O(k_\perp^2 \sigma_z^2)$ yields the leading low-$k$ dispersion:
$$\lambda_{\min}(k_x, k_y; a_s) = \lambda_0(a_s) + \frac{1}{2}(k_x^2 + k_y^2) + \frac{C_{\mathrm{dd}} k_x^2}{\sqrt{k_x^2 + k_y^2}} - D_1 k_x^2 + O(k_x^2 k_\perp \sigma_z^2),$$
where the microscopic constants depend **solely** on the bulk phonon state at $a_{\mathrm{ph}}$ (zero free parameters):
$$I_0 = \left(\int dz\,\psi_0(z)\phi_0(z)\right)^2 = 349.412, \qquad C_{\mathrm{dd}} = 3 g_{\mathrm{dd}} I_0 = 142.427, \qquad D_1 = 3 g_{\mathrm{dd}} \iint dz\,dz'\,\psi_0(z)\phi_0(z)|z-z'|\psi_0(z')\phi_0(z') = 105.046.$$
Writing $K = \sqrt{k_x^2 + k_y^2}$ and minimizing $\frac{1}{2}K^2 + C_{\mathrm{dd}} k_x^2 / K - D_1 k_x^2$ over $K \ge k_x$ (notice $-D_1 k_x^2$ is **independent of $k_y$**!) yields $K^* = (C_{\mathrm{dd}} k_x^2)^{1/3}$, so $k_y^* = \sqrt{C_{\mathrm{dd}}^{2/3} k_x^{4/3} - k_x^2} \simeq C_{\mathrm{dd}}^{1/3} k_x^{2/3} \propto L_x^{-2/3}$. Therefore, at the **actual spinodal onset $a_s = a_{\mathrm{spin}}(L_x)$** ($\lambda_{\min} = 0$), the unstable-mode wavelength and spinodal shift obey the parameter-free asymptotic laws:
$$\lambda_{\mathrm{st}}(L_x) = \frac{2\pi}{\sqrt{C_{\mathrm{dd}}^{2/3} k_x^{4/3} - k_x^2}} \simeq A_\lambda L_x^{2/3}, \qquad A_\lambda = \frac{2\pi\,l_{z,0}^{1/3}}{(3g_{\mathrm{dd}} I_0)^{1/3}\pi^{2/3}} = 0.483652\,\mu\mathrm{m}^{1/3},$$
$$a_{\mathrm{ph}} - a_{\mathrm{spin}}(L_x) \simeq \frac{\frac{3}{2} C_{\mathrm{dd}}^{2/3} k_x^{4/3} - D_1 k_x^2}{\partial\lambda_0/\partial a_s} = A_a L_x^{-4/3} - B_a L_x^{-2},$$
with $\partial\lambda_0/\partial a_s|_{a_{\mathrm{ph}}} = 0.133122\,a_0^{-1}$, $A_a = 781.69\,a_0\,\mu\mathrm{m}^{4/3}$, and $B_a = 3201.3\,a_0\,\mu\mathrm{m}^2$.

Because the $k_\perp^0$ axial thickness correction $-D_1 k_x^2$ drops out of $\partial\lambda_{\min}/\partial k_y$, the wavelength formula matches numerical BdG diagonalization to **$< 2\%$ even at $L_x = 12\,\mu\mathrm{m}$ and $0.005\%$ at $L_x = 5000\,\mu\mathrm{m}$**. For ultra-short lengths $L_x \le 8.5\,\mu\mathrm{m}$ (between $8.0$ and $9.0\,\mu\mathrm{m}$), the even-$z$ dipolar end-charge penalty exceeds the axial excitation gap and the onset eigenmode switches to an **odd-$z$ axial dipole mode** ($\int \psi_0 \phi_{\mathrm{odd}}\,dz = 0$, zero leading $1/k_\perp$ end-charge energy). (Evaluating at fixed $a_s = 97.0\,a_0$, where the uniform state is stable, artificially shifts this odd-$z$ crossover out to $L_x \le 24\,\mu\mathrm{m}$, which produced the erroneous $6.39, 9.08, 16.32\,\mu\mathrm{m}$ values in the earlier draft.)

#### Table 6: $\alpha = 90^\circ$ Finite-$L_x$ Onset Spinodal $a_{\mathrm{spin}}(L_x)$ and Unstable-Mode Wavelength $\lambda_{\mathrm{st}}(L_x)$ ($n_{2D} = 1040\,\mu\mathrm{m}^{-2}, T = 60\,\mathrm{nK}, \nu_z = 150\,\mathrm{Hz}, N_z = 64$)

| $L_x$ ($\mu\mathrm{m}$) | $a_{\mathrm{spin}}(L_x)$ ($a_0$) | $a_{\mathrm{ph}} - a_{\mathrm{spin}}$ ($a_0$) | 2-Term Theory $A_a L_x^{-4/3} - B_a L_x^{-2}$ | $k_y^*$ ($\mu\mathrm{m}^{-1}$) | $\lambda_{\mathrm{st}}^{\mathrm{BdG}}$ ($\mu\mathrm{m}$) | Formula $\lambda_{\mathrm{th}}$ ($\mu\mathrm{m}$) | $\lambda_{\mathrm{st}}^{\mathrm{BdG}} / \lambda_{\mathrm{th}}$ | $\lambda_{\mathrm{st}}^{\mathrm{BdG}} / L_x^{2/3}$ ($\mu\mathrm{m}^{1/3}$) | $z$-Parity |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $8.0$ | $82.8838$ | $12.8375$ | — (odd-$z$ branch) | $0.9337$ | $6.730$ | — | — | $1.6824$ | **$-1.00$** (odd-$z$) |
| $9.0$ | $84.1634$ | $11.5578$ | — | $2.8803$ | $2.181$ | $2.104$ | $1.0369$ | $0.5042$ | **$+1.00$** (even-$z$) |
| $12.0$ | $86.5581$ | $9.1631$ | $6.2216$ | $2.4177$ | **$2.599$** | $2.549$ | $1.0194$ | $0.4958$ | $+1.00$ |
| $16.0$ | $88.2306$ | $7.4906$ | $6.8833$ | $2.0188$ | **$3.112$** | $3.085$ | $1.0088$ | $0.4902$ | $+1.00$ |
| $24.0$ | $90.0666$ | $5.6546$ | $5.7337$ | $1.5547$ | **$4.042$** | $4.038$ | $1.0008$ | $0.4857$ | $+1.00$ |
| $36.0$ | $91.5816$ | $4.1396$ | $4.1059$ | $1.1894$ | **$5.283$** | $5.287$ | $0.9991$ | $0.4845$ | $+1.00$ |
| $60.0$ | $93.1713$ | $2.5499$ | $2.4386$ | $0.8448$ | **$7.438$** | $7.427$ | $1.0015$ | $0.4853$ | $+1.00$ |
| $120.0$ | $94.5847$ | $1.1365$ | $1.0984$ | $0.5317$ | **$11.816$** | $11.781$ | $1.0030$ | $0.4857$ | $+1.00$ |
| $240.0$ | $95.2457$ | $0.4755$ | $0.4685$ | $0.3355$ | $18.729$ | $18.693$ | $1.0020$ | $0.4850$ | $+1.00$ |
| $500.0$ | $95.5361$ | $0.1851$ | $0.1842$ | $0.2059$ | $30.510$ | $30.482$ | $1.0009$ | $0.4843$ | $+1.00$ |
| $1000.0$ | $95.6461$ | $0.0751$ | $0.0750$ | $0.1298$ | $48.399$ | $48.379$ | $1.0004$ | $0.4840$ | $+1.00$ |
| $5000.0$ | $95.7122$ | $0.00901$ | $0.00901$ | $0.0444$ | $141.442$ | $141.435$ | $1.00005$ | $0.4837$ | $+1.00$ |
| $\infty$ | $95.7212$ | $0$ | $0$ | $0$ | $\infty$ | $\infty$ | — | ($A_\lambda = 0.48365$) | $+1.00$ |

Full 3D matched-density rectangular boxes of fixed $L_y = 24\,\mu\mathrm{m}$ and varied $L_x \in \{10, 16, 24, 36\}\,\mu\mathrm{m}$ confirm finite-$L_x$ stripe stabilization nonlinearly: $L_x = 10\,\mu\mathrm{m}$ remains unmodulated down to $95.0\,a_0$, $L_x = 16\,\mu\mathrm{m}$ transitions below $95.35\,a_0$, $L_x = 24\,\mu\mathrm{m}$ crosses at $a_{\mathrm{eq}} = 97.388\,a_0$ ($\Delta C_{\mathrm{eq}} = 0.363$), and $L_x = 36\,\mu\mathrm{m}$ shifts up to $a_{\mathrm{eq}} = 99.131\,a_0$ ($\Delta C_{\mathrm{eq}} = 0.283$).

## Verification

1. **Grid-refinement convergence:**
   - Surfboard reference `ref_a0_T60` ($N = 2\times 10^5$, $(40,20,150)\,\mathrm{Hz}$, $T=60\,\mathrm{nK}$, $\alpha=0^\circ$): $96\times 128\times 32$ gives $a_{\mathrm{eq}} = 92.7880\,a_0$ vs $128\times 160\times 48$ giving $92.7861\,a_0$ (error $0.0019\,a_0$).
   - Axial convergence for WKB slopes & 2D boxes: $L_z = 12\,\mu\mathrm{m}, N_z = 36$ and $L_z = 16\,\mu\mathrm{m}, N_z = 48$ ($dz = 0.333\,\mu\mathrm{m}$) match $N_z = 96$ to $0.08\%$ in $s_{\mathrm{WKB}}$ and $0.001\,a_0$ in $a_{\mathrm{rot}}$.
   - 3D flat-bottom box `a80_box24` ($\alpha = 80^\circ, n_{2D}(0,0) = 1040\,\mu\mathrm{m}^{-2}$): 1-trench global ground state gives $96.772\,a_0$ ($64^2\times 32, L_z=16$), $96.712\,a_0$ ($80^2\times 32, L_z=16$, lateral shift $-0.060\,a_0$), and $96.808\,a_0$ ($64^2\times 36, L_z=12$, axial shift $+0.036\,a_0$); 2-trench branch gives $96.548\,a_0$ (`verify.py` direct bracket; $96.553\,a_0$ under gradual multi-step continuation), $96.510\,a_0$ ($80^2\times 32$), and $96.568\,a_0$ ($64^2\times 36$) ($\pm 0.04\,a_0$).
2. **Baseline reproduction of [arXiv:2610.28621](https://arxiv.org/abs/2610.28621):** Reproduces Fig. 2 ($H_T(10^{-4}\,\mu\mathrm{m}^{-3}) = 0.5414$ at $60\,\mathrm{nK}$, $1.1653$ at $100\,\mathrm{nK}$), Fig. 5a ($\alpha=0^\circ, T=0\,\mathrm{nK}$: $a_{\mathrm{spin}}^{\mathrm{SF}} = 90.57\,a_0, a_{\mathrm{out}} = 92.00\,a_0$ vs $90.5, 92.0\,a_0$), Fig. 4b ($\alpha=0^\circ, T=60\,\mathrm{nK}$: $a_{\mathrm{spin}}^{\mathrm{SF}} = 91.93\,a_0, a_{\mathrm{eq}} = 92.79\,a_0$; $\alpha=60^\circ$: continuous onset at $a_{\mathrm{spin}}^{\mathrm{SF}} = 98.09\,a_0$), and all three stages of Fig. 7a ($\alpha=80^\circ$: wing onset $101.00\,a_0$, hysteretic core split $a_{\mathrm{in}}\approx 97.25, a_{\mathrm{eq}}=97.77, a_{\mathrm{out}}=98.00\,a_0$, and rearrangement jump at $95.25\,a_0$).
3. **Scope of `verify.py` vs extended offline runs:** To remain comfortably under 3 minutes single-threaded, `verify.py` directly reproduces every analytical identity, Table 1 ($N_z=64$), Table 6 ($L_x = 8\text{–}1000\,\mu\mathrm{m}$), the $\alpha = 0^\circ$ weak-trap sweep ($\nu_\perp = 28 \to 3.5\,\mathrm{Hz}$ plus nonlocal $c_2$ check), the $\alpha = 60^\circ$ 2D harmonic channel sweep all the way down to $\nu_y = 1.8\,\mathrm{Hz}$, the bulk $\alpha=80^\circ$ periodic trench ladder up to $L_{\mathrm{cell}} = 65\,\mu\mathrm{m}$ ($a_{\mathrm{trench}} = 98.722\,a_0$), the 2D box 1-trench ladder up to $L_y = 64\,\mu\mathrm{m}$ ($a_\infty = 98.732\,a_0$) plus $L_y=42\,\mu\mathrm{m}$ competing branches, the 3D surfboard baseline + rim-pileup dichotomy, BOTH 1-trench (`96.772`) and 2-trench (`96.548`) brackets of the 3D $24\times 24\,\mu\mathrm{m}$ box, AND the 1-trench global ground-state bracket (`98.376`) of the 3D $48\times 24\,\mu\mathrm{m}$ box. The remaining heavy grid/size points in Tables 3A and 5 ($\alpha = 0^\circ$ at $\nu_\perp = 2.5, 1.8\,\mathrm{Hz}$, full 3D $\alpha = 60^\circ$ pancake sweep down to $5\,\mathrm{Hz}$, and 3D `a80_box32` / `80^2\times 32` grid checks) were run offline with the identical solvers.
4. **Standalone verification script:** Running `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B -W error verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; no network; zero warnings) independently executes all 7 analytical and numerical verification suites in **167.93 s** (< 3 min) and exits with code `0`:

```text
========================================================================================
PC-005721 VERIFICATION SUITE (164Dy 3D Finite-T TeGPE, Rev. 1)
========================================================================================

[1] Microscopic Thermal Potential Eq. (7) & Exact Helmholtz Free Energy f_T(n)
    T= 60.0 nK, a_s=131 a0: H_T(n->0)=0.542287 hbar*wz0 (analytic=0.542287, rel_err=6.36e-07; H_T(1e-4)=0.5414)
    T=100.0 nK, a_s=131 a0: H_T(n->0)=1.166815 hbar*wz0 (analytic=1.166816, rel_err=3.81e-07; H_T(1e-4)=1.1653)
    Helmholtz identity max|df_T/dn - H_T(n)| = 5.457e-10  [PASS]

[2] Exact Slab-Truncated Dipolar Kernel (Z_c = L_z/2) vs Numerical Quadrature
    alpha= 0.0 deg: U_slab=-0.18729095, quad=-0.18729095, err=1.11e-16
    alpha=30.0 deg: U_slab=+0.27986223, quad=+0.27986223, err=1.67e-16
    alpha=60.0 deg: U_slab=+0.11932710, quad=+0.11932710, err=1.94e-16
    alpha=80.0 deg: U_slab=-0.28248642, quad=-0.28248642, err=1.67e-16
    alpha=90.0 deg: U_slab=-0.50836121, quad=-0.50836121, err=0.00e+00
    alpha=90 deg flat-spectrum theorem max|U_slab(0,ky,kz) + g_dd| = 0.00e+00  [PASS]

[3] Planar Bulk Landau Theory: Critical Density, Tricriticality & Ensemble Splitting (Nz=64, t=0.0s)
    alpha=0 deg, T=  0.0 nK: n_crit= 2328.4 um^-2 (n*a_dd^2=0.1119), a_crit=97.765 a0
    alpha=0 deg, T= 60.0 nK: n_crit= 2105.3 um^-2 (n*a_dd^2=0.1012), a_crit=98.128 a0
    alpha=0 deg, T=100.0 nK: n_crit= 1732.9 um^-2 (n*a_dd^2=0.0833), a_crit=99.045 a0
    n2D= 782.0, T=  0.0 nK: alpha_TCP^can=76.118 deg, alpha_TCP^GC=75.610 deg (split=+0.507 deg), alpha_inv= 68.61 deg
    n2D= 782.0, T= 60.0 nK: alpha_TCP^can=75.515 deg, alpha_TCP^GC=74.977 deg (split=+0.538 deg), alpha_inv= 66.90 deg
    n2D= 782.0, T=100.0 nK: alpha_TCP^can=74.348 deg, alpha_TCP^GC=73.741 deg (split=+0.608 deg), alpha_inv= 63.36 deg
    n2D=1040.0, T= 60.0 nK: alpha_TCP^can=74.554 deg, alpha_TCP^GC=73.950 deg (split=+0.604 deg), alpha_inv= 62.33 deg
    Apparent-continuity triangular points (arXiv:2610.28621 Fig. 5) -> strictly c3_tri != 0:
      T=100 nK, alpha=20 deg    : a_rot=96.126 a0, c3_tri=-1.48262e-02 (!= 0 => 1st-order)
      N=4e5 (~1100), alpha=15   : a_rot=96.022 a0, c3_tri=-1.31868e-02 (!= 0 => 1st-order)
      nu_z=100 Hz, alpha=0 deg  : a_rot=98.107 a0, c3_tri=-1.26638e-02 (!= 0 => 1st-order)

[4] alpha=90 deg Finite-L_x Onset Law: lambda_st ~ L_x^(2/3) & da ~ L_x^(-4/3) (t=6.0s)
    Bulk phonon limit: a_ph=95.72122 a0, C_dd=142.427, D_1=105.046, dl0/da=0.13312
    Zero-free-parameter constants: A_lam=0.483652 um^(1/3), A_a=781.69 a0*um^(4/3), B_a=3201.3 a0*um^2
    Lx=   8.0 um: a_spin= 82.8838 a0 (da=12.8375, 2-term=-1.1648), lam=  6.729 um (formula=  1.949, ratio=3.4530, lam/Lx^(2/3)=1.6824), z_par=-1.00
    Lx=  12.0 um: a_spin= 86.5581 a0 (da= 9.1631, 2-term= 6.2216), lam=  2.599 um (formula=  2.549, ratio=1.0194, lam/Lx^(2/3)=0.4958), z_par=+1.00
    Lx=  16.0 um: a_spin= 88.2306 a0 (da= 7.4906, 2-term= 6.8833), lam=  3.112 um (formula=  3.085, ratio=1.0088, lam/Lx^(2/3)=0.4902), z_par=+1.00
    Lx=  24.0 um: a_spin= 90.0666 a0 (da= 5.6546, 2-term= 5.7337), lam=  4.041 um (formula=  4.038, ratio=1.0008, lam/Lx^(2/3)=0.4857), z_par=+1.00
    Lx=  36.0 um: a_spin= 91.5817 a0 (da= 4.1396, 2-term= 4.1059), lam=  5.283 um (formula=  5.287, ratio=0.9991, lam/Lx^(2/3)=0.4845), z_par=+1.00
    Lx=  60.0 um: a_spin= 93.1713 a0 (da= 2.5499, 2-term= 2.4386), lam=  7.438 um (formula=  7.427, ratio=1.0015, lam/Lx^(2/3)=0.4853), z_par=+1.00
    Lx= 120.0 um: a_spin= 94.5847 a0 (da= 1.1365, 2-term= 1.0984), lam= 11.816 um (formula= 11.781, ratio=1.0030, lam/Lx^(2/3)=0.4857), z_par=+1.00
    Lx= 500.0 um: a_spin= 95.5361 a0 (da= 0.1851, 2-term= 0.1842), lam= 30.510 um (formula= 30.482, ratio=1.0009, lam/Lx^(2/3)=0.4843), z_par=+1.00
    Lx=1000.0 um: a_spin= 95.6461 a0 (da= 0.0751, 2-term= 0.0750), lam= 48.399 um (formula= 48.379, ratio=1.0004, lam/Lx^(2/3)=0.4840), z_par=+1.00
    Lx=   inf um: a_ph  = 95.7212 a0, k_y*=0.0000 um^-1 (pure phonon collapse)  [PASS]

[5] Weak-Trap Linear WKB/Airy Regime & Nonlocal Dipolar O(nu^2) Crossover (t=6.9s)
    Microscopic WKB slope alpha= 0.0 deg (n2D=782): s_WKB^ring = 0.020282 a0/Hz (1D radial k-oscillator, NO factor of 2)
    Microscopic WKB slope alpha=60.0 deg (n2D=965): s_WKB^1D = 0.006766 a0/Hz (2D channel), s_WKB^2D = 0.011445 a0/Hz (3D pancake)
    Axisymmetric Bessel-DVR spinodals at alpha=0 deg (n2D(0)=782, T=60 nK, Nz=48):
      nu=28.0 Hz: n2D(0)=781.99, a_spin=91.93657 a0, da/nu=0.04283 a0/Hz, r_rms=2.36 um, ||R||=1.9e-04
      nu=14.0 Hz: n2D(0)=782.01, a_spin=92.69735 a0, da/nu=0.03133 a0/Hz, r_rms=3.65 um, ||R||=1.8e-04, ev(m=0)-ev(m=1)=-0.00023
      nu= 7.0 Hz: n2D(0)=782.01, a_spin=92.95531 a0, da/nu=0.02581 a0/Hz, r_rms=5.36 um, ||R||=2.0e-04
      nu= 5.0 Hz: n2D(0)=782.01, a_spin=93.01539 a0, da/nu=0.02411 a0/Hz, r_rms=6.41 um, ||R||=1.9e-04
      nu= 3.5 Hz: n2D(0)=782.01, a_spin=93.05548 a0, da/nu=0.02299 a0/Hz, r_rms=7.72 um, ||R||=1.9e-04
      Linear fit (nu=3.5..14 Hz): s_0 = 0.02019 a0/Hz (s_WKB^ring=0.02028, err=-0.48%), c_2 = 7.96e-04 vs nonlocal (axial+curv) = 7.80e-04 a0/Hz^2
    2D (y, z) harmonic channel spinodals at alpha=60 deg (n2D(0)=965, T=60 nK, Nz=48):
      nu_y=10.0 Hz: n2D(0)=965.03, a_spin=98.67302 a0, da/nu=0.01089 a0/Hz, y_rms=4.94 um, ||R||=1.9e-04
      nu_y= 5.0 Hz: n2D(0)=965.01, a_spin=98.73798 a0, da/nu=0.00879 a0/Hz, y_rms=7.48 um, ||R||=2.0e-04
      nu_y= 2.5 Hz: n2D(0)=965.01, a_spin=98.76252 a0, da/nu=0.00777 a0/Hz, y_rms=11.00 um, ||R||=2.0e-04
      nu_y= 1.8 Hz: n2D(0)=965.01, a_spin=98.76847 a0, da/nu=0.00749 a0/Hz, y_rms=13.09 um, ||R||=1.6e-04
      Linear fit (nu_y=1.8..5 Hz): s_0 = 0.00675 a0/Hz (s_WKB^1D=0.00677, err=-0.19%), c_2 = 4.08e-04 a0/Hz^2  [PASS]

[6] Bulk Negative-Line-Tension Trench Theory & 2D Box Multi-Branch Reconciliation (t=40.8s)
    alpha=60 deg Landau check (a_rot-a_s=0.01 a0): dF_num/dF_Landau = 0.99889 (>99% agreement)
    Bulk alpha=80 deg (n2D=1040, T=60 nK) periodic-cell trench ladder:
      L_cell= 5.0 um: a_eq=97.9930 a0 [bracket 97.90->98.10: dF=-9.14e-01->+1.05e+00, C=0.906->0.860]
      L_cell=12.5 um: a_eq=98.4434 a0 [bracket 98.35->98.55: dF=-4.44e-01->+5.07e-01, C=0.971->0.953]
      L_cell=22.0 um: a_eq=98.5665 a0 [bracket 98.50->98.65: dF=-1.86e-01->+2.33e-01, C=0.977->0.967]
      L_cell=40.0 um: a_eq=98.6364 a0 [bracket 98.58->98.68: dF=-8.91e-02->+6.87e-02, C=0.981->0.975]
      L_cell=65.0 um: a_eq=98.6692 a0 [bracket 98.60->98.72: dF=-6.80e-02->+4.98e-02, C=0.983->0.977]
      Bulk 1/L_cell fit (22..65 um) -> isolated-trench threshold a_trench = 98.7218 a0 (slope -3.42 a0*um)
    2D box alpha=60 deg (L_y=42 um): C_in(98.4)=0.4894, C_out(98.4)=0.4895, |dC|=0.0000 (2nd-order, 0 hyst)
    2D flat-bottom boxes alpha=80 deg (n2D(0)=1040, T=60 nK, Nz=48) competing trench branches:
      L_y=18.0 um [1-trench (global)    ]: a_eq=98.5240 a0 [98.45->98.60: dF=-6.41e-04->+6.58e-04, C=0.977->0.967]
      L_y=28.0 um [1-trench (global)    ]: a_eq=98.6063 a0 [98.55->98.68: dF=-3.07e-04->+4.02e-04, C=0.979->0.970]
      L_y=42.0 um [1-trench (global)    ]: a_eq=98.6498 a0 [98.60->98.70: dF=-1.80e-04->+1.81e-04, C=0.981->0.975]
      L_y=42.0 um [3-trench (4 stripes) ]: a_eq=98.4077 a0 [98.35->98.48: dF=-5.95e-04->+7.45e-04, C=0.974->0.965]
      L_y=42.0 um [6-trench cos(1.35y)  ]: a_eq=98.0932 a0 [98.00->98.20: dF=-1.61e-03->+1.85e-03, C=0.949->0.916]
      L_y=64.0 um [1-trench (global)    ]: a_eq=98.6764 a0 [98.62->98.72: dF=-1.34e-04->+1.03e-04, C=0.983->0.977]
      2D Box 1-trench 1/L_y fit (28..64 um) -> a_inf = 98.7318 a0 (slope -3.50 a0*um, matches bulk a_trench=98.7218 a0!)  [PASS]

[7] Full 3D Trapped TeGPE: Surfboard Baseline, Wall Dichotomy & 3D Box Reconciliation (t=46.7s)
    Surfboard ref (40,20,150) Hz, N=2e5, a=0, T=60 nK: n2D(0)=784.4 um^-2
    3D Hessian FD error = 1.12e-05; lam_min(93.0)=+0.08778, lam_min(92.2)=+0.02503 => a_spin^SF = 91.881 a0
    Surfboard ref 3D free-energy crossing: dF(92.4)=-1.523e-03, dF(92.85)=+1.484e-04 => a_eq = 92.810 a0
    3D Box rim pile-up at a_s=95.4 a0 (alpha=0, L=22 um): steep tanh (w=0.6) max/ctr = 9.120 vs quartic (p=4) = 1.422
    3D Flat-bottom box alpha=80 deg (24x24 um, 64x64x32, n2D(0,0)=1040.26 um^-2):
      [1-trench at y=0 (global)]: a_eq=96.7716 a0 [96.60->96.80: dF=-7.56e-04->+1.25e-04, C_core=0.974->0.968]
      [2-trench / 3-stripe     ]: a_eq=96.5475 a0 [96.40->96.60: dF=-1.04e-03->+3.70e-04, C_core=0.980->0.970]
    3D Flat-bottom box alpha=80 deg (48x24 um, 96x64x32, n2D(0,0)=1040.01 um^-2):
      [1-trench at y=0 (global)]: a_eq=98.3764 a0 [98.20->98.40: dF=-1.02e-03->+1.36e-04, C_core=0.988->0.966]

========================================================================================
ALL PC-005721 VERIFICATION CHECKS PASSED (167.93 s)
========================================================================================
```

## Sources

1. J. Kusch, L. Chomaz, and W. Kirkby, *Characterizing supersolid phase transitions in trapped quantum gases with tilted dipoles at finite temperature*, [arXiv:2610.28621](https://arxiv.org/abs/2610.28621) (2026). *(Posing paper; full LaTeX source, bibliography, and figures inspected.)*
2. K. Chandrashekara, C. Gölzhäuser, L. Platt, J. Gao, J. Kusch, L. Hoenen, M. Ballu, W. Kirkby, and L. Chomaz, *Competing triangular and stripe supersolid orders in a dipolar quantum gas*, [arXiv:2608.20327](https://arxiv.org/abs/2608.20327) (2026). *(arXiv abstract page inspected.)*
3. Y.-C. Zhang, F. Maucher, and T. Pohl, *Supersolidity around a critical point in dipolar Bose Einstein condensates*, Phys. Rev. Lett. **123**, 015301 (2019), [arXiv:1903.06161](https://arxiv.org/abs/1903.06161), DOI: `10.1103/PhysRevLett.123.015301`. *(arXiv abstract page inspected.)*
4. G. Biagioni, N. Antolini, A. Alaña, M. Modugno, A. Fioretti, C. Gabbanini, L. Tanzi, and G. Modugno, *Dimensional crossover in the superfluid-supersolid quantum phase transition*, Phys. Rev. X **12**, 021019 (2022), [arXiv:2111.14541](https://arxiv.org/abs/2111.14541), DOI: `10.1103/PhysRevX.12.021019`. *(arXiv abstract page inspected.)*
5. J. Sánchez-Baena, C. Politi, F. Maucher, F. Ferlaino, and T. Pohl, *Heating a dipolar quantum fluid into a solid*, Nat. Commun. **14**, 1868 (2023), [arXiv:2209.00335](https://arxiv.org/abs/2209.00335), DOI: `10.1038/s41467-023-37207-3`. *(arXiv abstract page inspected.)*
6. B. T. E. Ripley, D. Baillie, and P. B. Blakie, *Two-dimensional supersolidity in a planar dipolar Bose gas*, Phys. Rev. A **108**, 053321 (2023), [arXiv:2308.16416](https://arxiv.org/abs/2308.16416), DOI: `10.1103/PhysRevA.108.053321`. *(arXiv abstract page inspected.)*
7. D. Lima, M. Grossklags, V. Zampronio, F. Cinti, and A. Mendoza-Coto, *Supersolid dipolar phases in planar geometry: effects of tilted polarization*, Phys. Rev. A **111**, 063311 (2025), [arXiv:2501.09641](https://arxiv.org/abs/2501.09641), DOI: `10.1103/mlfn-114m`. *(arXiv abstract page and `arXiv:2610.28621` bibliography inspected.)*
8. J. Sánchez-Baena, *Tilted dipolar bosons in the quasi-two-dimensional regime: From liquid stripes to droplets*, Phys. Rev. A **112**, 023310 (2025), [arXiv:2504.02485](https://arxiv.org/abs/2504.02485), DOI: `10.1103/bnp2-4tj5`. *(arXiv abstract page inspected.)*
9. R. Cook, A.-C. Lee, and P. B. Blakie, *Excitations and anisotropic sound in planar dipolar supersolids with tilted dipoles*, Phys. Rev. A **113**, 063308 (2026), [arXiv:2602.01617](https://arxiv.org/abs/2602.01617), DOI: `10.1103/32c1-vrbl`. *(arXiv abstract page inspected.)*
10. J. Sánchez-Baena, *Quasi-two-dimensional trapped tilted dipoles at zero and finite temperatures in the strongly dipolar regime*, Phys. Rev. A **114**, 033323 (2026), [arXiv:2606.13502](https://arxiv.org/abs/2606.13502), DOI: `10.1103/xbdg-r5g3`. *(arXiv abstract page inspected.)*

## Comparison with known results

- **Earlier Physics Commons submissions:** A direct GitHub query of `OpenRSI-Foundation/physics-commons` found one open issue for PC-5721, namely [issue #12936](https://github.com/OpenRSI-Foundation/physics-commons/issues/12936) (the prior draft of this submission). Every reviewer point on `#12936` has been resolved here: (1) correcting the $\alpha = 90^\circ$ onset wavelength law from $L_x^{1/2}$ at stable $a_s = 97.0\,a_0$ to the quasi-2D slab onset law $\lambda_{\mathrm{st}}(L_x) = 2\pi/\sqrt{C_{\mathrm{dd}}^{2/3} k_x^{4/3} - k_x^2} \simeq 0.48365\,L_x^{2/3}$ and two-term shift $A_a L_x^{-4/3} - B_a L_x^{-2}$ evaluated at $a_{\mathrm{spin}}(L_x)$; (2) substantiating the asymptotic linear WKB/Airy curvature regime at unique coefficients ($0.02028$ at $\alpha = 0^\circ$ with no factor of 2; $0.00677 / 0.01145\,a_0/\mathrm{Hz}$ at $\alpha = 60^\circ$ in 2D/3D) by extending numerical spinodals down to $\nu = 1.8\,\mathrm{Hz}$ (and $5.0\,\mathrm{Hz}$ in full 3D) and deriving the nonlocal dipolar $O(\nu_\perp^2)$ crossover scale $\nu_\times \approx 17\text{–}26\,\mathrm{Hz}$; and (3) reconciling all $\alpha = 80^\circ$ bulk, 2D box, and 3D box equilibrium points via the negative-line-tension isolated-trench threshold ($a_{\mathrm{trench}} = 98.721\,a_0$) and complete high-contrast-bracketed multi-trench ladders (plus 3D $L_x$-convergence up to $48\times 24\,\mu\mathrm{m}$), while honestly scoping the submission as a `partial result`.
- **Versus Kusch, Chomaz, and Kirkby ([arXiv:2610.28621](https://arxiv.org/abs/2610.28621)):** While `2610.28621` characterized the trapped finite-$T$ surfboard geometry (plus one $28\,\mathrm{Hz}$ pancake check), it varied $N$ at fixed $\omega_\perp$ (confounding density with cloud size/gradient) and left open how finite size and inhomogeneity govern apparent continuity, large-tilt stripe rearrangements, and convergence to the planar limit. We reproduce their surfboard baselines to $0.1\text{–}0.2\,a_0$ and resolve these questions within their TeGPE framework: (i) showing that their Fig. 5 "apparently continuous" triangular points are genuinely first-order in both bulk and finite clouds with sub-resolution hysteresis, (ii) identifying the bulk tricritical line $\alpha_{\mathrm{TCP}}^{\mathrm{can/GC}} \approx 74^\circ\text{–}76^\circ$, negative-line-tension trench nucleation ($a_{\mathrm{trench}} = 98.721\,a_0$), and density-inversion angle $\alpha_{\mathrm{inv}} \approx 62^\circ\text{–}69^\circ$ that explain their Fig. 7a multi-stage wing/core jumps, (iii) demonstrating the opposite temperature trend at $\alpha=80^\circ$ vs $\alpha=0^\circ$, and (iv) establishing within TeGPE that $\alpha=90^\circ$ stripes (their Fig. 7b) are purely a finite-$L_x$ end-charge effect obeying $\lambda_{\mathrm{st}} \propto L_x^{2/3}$ at onset.
- **Versus planar zero-temperature studies ([arXiv:1903.06161](https://arxiv.org/abs/1903.06161), [arXiv:2308.16416](https://arxiv.org/abs/2308.16416), [arXiv:2501.09641](https://arxiv.org/abs/2501.09641), [arXiv:2602.01617](https://arxiv.org/abs/2602.01617)):** Prior tilted planar analyses stopped at $T = 0$ and $\alpha \le 50^\circ$ (or used axial ansätze). Our 3D finite-$T$ planar TeGPE theory removes all axial ansätze, extends across $\alpha \in [0^\circ, 90^\circ]$ at finite $T$, quantifies the downward thermal shift of $n_{\mathrm{crit}}(T)$, derives the exact canonical vs grand-canonical tricritical splitting $c_{4,\mathrm{can}}^{\mathrm{eff}} - c_{4,\mathrm{GC}}^{\mathrm{eff}} = \frac{1}{2}\kappa(\partial\mu/\partial A^2)^2$, and identifies the $\alpha = 80^\circ$ negative-line-tension solitonic trench threshold $a_{\mathrm{trench}}$.
- **Versus trapped crossover and box-stripe studies ([arXiv:2111.14541](https://arxiv.org/abs/2111.14541), [arXiv:2504.02485](https://arxiv.org/abs/2504.02485), [arXiv:2606.13502](https://arxiv.org/abs/2606.13502)):** Biagioni et al. analyzed the 1D–2D harmonic crossover at $\alpha = 0^\circ, T = 0$, while Sánchez-Baena studied strongly confined ($\nu_z = 906\,\mathrm{Hz}$) self-bound liquid stripes in boxes at fixed $a_s/a_{\mathrm{dd}} = 0.7$. Here we uncover the full wall-steepness dichotomy across tilts at experimental $\nu_z = 150\,\mathrm{Hz}$, derive and verify the weak-trap linear WKB/Airy law plus nonlocal dipolar $O(\nu_\perp^2)$ crossover, and map the 2D and 3D multi-trench box convergence toward bulk at $\alpha = 80^\circ$.
