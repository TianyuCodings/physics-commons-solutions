# PC-9355: Symmetry- and Covariance-Audited Continuum $\Delta G$, One-Loop $\overline{\mathrm{MS}}$ Reanalysis of Polarized Gluon Pseudo-ITDs, and Convex Positivity Bounds on $\Delta g(x,\mu^2)$

## Result

A direct, physical-pion-mass ($M_\pi \approx 135\text{ MeV}$), multi-spacing ($a \to 0$) lattice QCD determination of the $x$-dependent proton gluon helicity PDF $\Delta g(x,\mu^2)$ does not yet exist in the published record through December 2026 and requires new leadership-class gauge-configuration simulations that cannot be substituted by reanalysis. However, combining all published raw lattice datasets—the 3-spacing CLQCD topological-current dataset (`arXiv:2512.24315`, Supplement Table III) and the 48-point HadStruc polarized gluon pseudo-ITD dataset (`arXiv:2207.08733`, Appendix C, Table V)—with the December 21, 2026 HVBM/$\overline{\mathrm{MS}}$ one-loop matching kernels (`arXiv:2612.35849`, `arXiv:2609.40205`, `arXiv:2612.35078`) and proved convex positivity theorems yields three rigorous quantitative improvements to the published record:

1. **Symmetry Audit, Like-for-Like Re-extrapolation, and Covariance Sensitivity of CLQCD Continuum $\Delta G$ (`arXiv:2512.24315`):**
   - By exact lattice parity and rotational symmetry, the temporal topological-current matrix element $\langle \vec{p}=0, s | K^t | \vec{p}=0, s \rangle = 0$ identically at every finite lattice spacing $a > 0$, while Coulomb gauge fixing ($\nabla \cdot \vec{A} = 0$) introduces a lab-frame 4-vector $n^\mu=(1,\vec{0})$ generating an exact three-form-factor decomposition $\langle p,s|K^\mu_{\mathrm{C.G.}}|p,s\rangle = 2S^\mu A(E,a) + 2n^\mu(n\cdot S)B(E,a) + 2p^\mu(n\cdot S)C(E,a)$ in which $\mathcal{O}(1/E^2)$ higher-twist corrections necessarily split ($c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$).
   - The published global fit ansatz (`arXiv:2512.24315`, Eq. (15) / Supplement Eq. (50)), **M0**: $\langle K^\mu \rangle_N = (S^\mu/E)(\Delta G + c_{\mathrm{h.t.}}/E^2) + c_a a^2$, violates exact lattice parity at $p=0$ for $\mu=t$: fitting a nonzero $+c_a a^2$ to the three exact-zero points $\langle K^t\rangle_N^{\mathrm{B}}(p=0) \in \{0.006(5), 0.004(7), 0.001(7)\}$ mechanically clamps $c_a \in [+0.69, +0.80]\text{ fm}^{-2}$ across all covariance models, suppressing the discretization slope. Simply deleting those 3 exact-zero points makes $c_a$ jump by $10.6\text{--}17.8\times$ (to $+8.52\text{--}13.58\text{ fm}^{-2}$) and drops `M0` by $-0.075$ to $-0.119$ in every covariance treatment.
   - **Strictly like-for-like comparison and covariance dependence (including d'Agostini/Peelle bias):** Because `arXiv:2512.24315` reported $0.231(17)_{\mathrm{stat}}(44)_{\mathrm{sys}}$ from Eq. (15) without publishing its full fit covariance, the parity-fix shift (`M0` $\to$ `M1`) and boost-breaking shift (`M0` $\to$ `M2`) must be measured **like-for-like within the same covariance matrix** across all five treatments of the shared per-ensemble renormalization factors $\bar{Z}_{11}^{\mathrm{lat}}(a)$ (3-loop total error, $M_p = 1.0\text{ GeV}$, $N = 24$):

     | Covariance / Error Model | `M0` Eq. (15) ($\chi^2/21$, $p$) | `M1` parity-only ($\chi^2/21$, $p$) | Like-for-like $\Delta(\text{M1}-\text{M0})$ | `M2` parity + $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ ($\chi^2/20$, $p$) | Like-for-like $\Delta(\text{M2}-\text{M0})$ | AICc $\mathcal{O}(a^2)$ `M1`–`M5` |
     | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
     | `tot_diag` (uncorrelated diagonal) | $0.2219(185)$ ($27.75$, $0.148$) | $0.1549(330)$ ($24.35$, $0.276$) | $-0.0670$ | **$0.1201(341)$** ($7.20$, $0.996$) | $-0.1019$ | $0.1152(411)$ |
     | `data_corr` (data-based shared-$Z$) | $0.2088(188)$ ($44.62$, $0.0019$) | $0.1555(457)$ ($45.61$, $0.0014$) | $-0.0533$ | **$0.1153(462)$** ($12.57$, $0.895$) | $-0.0935$ | $0.1134(494)$ |
     | `t0_iter` (fitted-value $t_0$ shared-$Z$) | $0.2382(195)$ ($51.76$, $0.0002$) | $0.1693(466)$ ($52.71$, $0.0002$) | $-0.0689$ | **$0.0884(463)$** ($12.71$, $0.889$) | $-0.1498$ | $0.0881(492)$ |
     | `nuis_lin` (linearized $Z$ profiling) | $0.2390(198)$ ($51.75$, $0.0002$) | $0.1702(469)$ ($52.71$, $0.0002$) | $-0.0688$ | **$0.0888(453)$** ($12.71$, $0.890$) | $-0.1502$ | — |
     | `nuis_bare` (exact nonlinear $Z_e$ profiling) | $0.2354(195)$ ($51.60$, $0.0002$) | $0.1707(414)$ ($52.71$, $0.0002$) | $-0.0647$ | **$0.0900(450)$** ($12.72$, $0.889$) | $-0.1454$ | $0.0894(474)$ |

   - **Two critical conclusions follow immediately:**
     1. **Parity-only `M1` is NOT a good fit under any shared-$Z$ covariance:** Under `data_corr`, `M0` gives $0.2088(188)$ ($\chi^2/\mathrm{dof}=44.62/21$, $p=0.0019$)—not the published $0.231$—and `M1` ($0.1555(457)$, $\chi^2/\mathrm{dof}=45.61/21$, $p=0.0014$) fits **no better** than `M0` (like-for-like shift $-0.0533$). The same holds under bias-free shared-$Z$ treatments (`t0_iter`: `M1` $= 0.1693(466)$, $\chi^2/\mathrm{dof}=52.71/21$, $p=0.0002$ vs. `M0` $51.76/21$; `nuis_bare`: `M1` $= 0.1707(414)$, $\chi^2/\mathrm{dof}=52.71/21$, $p=0.0002$). Accordingly, `M1` receives zero AICc weight ($w_{a^2} = 0.000$) in every covariance model.
     2. **Covariance dependence (d'Agostini/Peelle bias) and the first acceptable fit (`M2`):** Replacing the data-based shared-$Z$ covariance (`data_corr`) with the iterative fitted-value $t_0$ covariance (`t0_iter`, Ball et al. `arXiv:0912.2276`, avoiding d'Agostini/Peelle multiplicative bias) moves `M0` from $0.2088$ to $0.2382$, `M1` from $0.1555$ to **$0.1693$**, and `M2` from $0.1153$ to **$0.0884$** (confirmed independently by exact nonlinear bare-data profiling `nuis_bare`: `M0` $= 0.2354$, `M1` $= 0.1707$, `M2` $= 0.0900$). Across **every** covariance scheme, adding the physically required Coulomb-gauge boost-breaking higher-twist splitting $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ (**M2**) is what achieves a good fit ($p = 0.889\text{--}0.996$, detecting $c_{\mathrm{h.t.}}^t - c_{\mathrm{h.t.}}^i \approx +0.15\text{--}0.16\text{ GeV}^2$ at $4.14\sigma$ [`tot_diag`], $5.75\sigma$ [`data_corr`, $\Delta\chi^2=33.04$], and $5.99\text{--}6.00\sigma$ [`t0_iter`/`nuis_bare`, $\Delta\chi^2=40.00$]), giving $\Delta G^{\overline{\mathrm{MS}}}(10\text{ GeV}^2) = 0.088\text{--}0.120$ (`M2` / $\mathcal{O}(a^2)$ AICc average across covariance treatments, with `t0_iter` / `nuis_bare` bias-free averages $0.0881(492)$ / $0.0894(474)$ and `data_corr` $0.1134(494)$). The omitted RG-evolved 3-loop quark-singlet mixing term contributes an additional downward shift of $\approx -0.025$ ($R_{12}(10\text{ GeV}^2) = 0.2473$).
   - Evolving via 2-loop $\overline{\mathrm{MS}}$ singlet DGLAP to $\mu^2=4\text{ GeV}^2$ yields $\Delta G(4\text{ GeV}^2) = 0.156(40)$ (published `M0`), $0.060(39)$ (`M2`, `data_corr`), $0.038(39)$ (`M2`, `t0_iter`), and $0.039(38)$ (`M2`, `nuis_bare`). At $Q^2=10\text{ GeV}^2$, tension with JAMpol25's truncated moment $\int_{0.005}^{0.76}dx\,\Delta g = 0.44(14)$ widens from $1.41\sigma$ (published `M0`) to $2.20\sigma$ (`M2` / AICc `data_corr`) and $2.37\text{--}2.38\sigma$ (`M2` / AICc `t0_iter` & `nuis_bare`).

2. **Exact One-Loop $\overline{\mathrm{MS}}$ Matching Decomposition and Reanalysis of All 48 Published HadStruc Pseudo-ITD Points (`arXiv:2207.08733`, Table V) with Explicit Correlation Caveat:**
   - **Exact algebraic and perturbative identities (independent of lattice correlations):**
     - The exact algebraic identity $\nu(m_p^2/p_z^2)\nu^2 = m_p^2 z^2 \nu$ proves that the leading unsubtracted residual $b_1$ contamination in HadStruc's Method-II (`arXiv:2207.08733`, Section IV.B) does **not** vanish as $p_z\to\infty$ at fixed $z$, acting as a leading-momentum $\mathcal{O}(m_p^2 z^2)$ shift degenerate with $a_0$.
     - Decomposing the Dec 2026 one-loop $\overline{\mathrm{MS}}$ ratio matching kernel (`arXiv:2612.35849` Eqs. (39), (41), (50)–(51); `arXiv:2609.40205` Eqs. (113), (128); cross-checked to $\le 8.7\times 10^{-17}$ between direct Ioffe-time integration and Eq. (39)) proves that the perturbative breakdown of BMR's cross-normalized ratio at $z=1a\text{--}3a$ originates entirely in the **unpolarized denominator** $M_{00}^{\overline{\mathrm{MS}}}(0,z^2)$ ($\delta_{\mathrm{den}} = +45.6\%$ at $z=1a$, $+63.5\%$ at $z=2a$ under the JAM scale $\mu(z)=\max[m_c,2e^{-\gamma_E}/z]$), whereas the polarized numerator $\widetilde{M}_{00}/Z_L$ is well-behaved ($\delta_{\mathrm{num}}=-11.0\%$ at $z=1a$, $-8.0\%$ at $z=2a$). Comparing linearized ($1+\delta_{\mathrm{num}}-\delta_{\mathrm{den}}$) vs. unexpanded-ratio ($(1+\delta_{\mathrm{num}})/(1+\delta_{\mathrm{den}})$) matching reveals a $41\%$ difference already at $z=1a$ ($0.434$ vs. $0.611$) and a factor of $2$ at $z=2a$ ($0.285$ vs. $0.563$).
   - **Reanalysis of HadStruc Table V and explicit absence of public intra-ensemble correlations:**
     - All 48 points in HadStruc Table V (`arXiv:2207.08733`) originate from a **single** $32^3\times 64$ gauge ensemble ($a=0.094\text{ fm}$, $M_\pi=358\text{ MeV}$), and the collaboration did not publicly release the $48\times 48$ point-to-point covariance matrix (confirmed across `arXiv:2207.08733`, HEPData, `QCDHUB/database`, and `QCDHUB/JAMpol25`). Treating these single-ensemble points as independent yields abnormally small diagonal residual sums of squares—$\chi^2_{\mathrm{diag}}/\mathrm{dof} = 3.76/28 = 0.134$ for LO free-$B_0(z)$ on $z\in[2a,7a]$ (and $5.19/32 = 0.162$ for per-$z$ fits across $z\in[1a,8a]$)—directly diagnosing **strong positive intra-ensemble correlation** and showing that an uncorrelated error model is **not statistically adequate**. Accordingly, **no uncorrelated significance ($z$-score or $\Delta\chi^2$) is claimed** for either the $B_0(z)$ trend or the Method-I comparison.
     - Restricting strictly to **diagonal-weighted central-value trends** (with diagonal errors explicitly flagged as uncorrelated estimates rather than correlated uncertainties): fixed-$z$ separation across $z=1a,\dots,8a$ exhibits a strictly monotonic $-45.1\%$ central-value decline in the dominant $\mathcal{O}(m_p^2/p_z^2)$ contamination coefficient $B_0(z)$, from $0.6025$ at $z=1a$ to $0.3305$ at $z=8a$. Allowing $B_0(z)$ to vary freely per separation shifts the central LO estimate of $\langle x^2 \Delta g\rangle$ on $z\in[2a,7a]$ downward from $0.0202$ (constant-$B_0$ Method-I) to $0.0118$ (free-$B_0(z)$).
     - Applying JAM-scale RG-resummed singlet $N=3,5$ evolution and quark-singlet $\Delta\mathcal{I}_S$ mixing with free $B_0(z)$, correcting BMR Eq. (4.11) to the Dec 2026 one-loop $\overline{\mathrm{MS}}$ kernel shifts the central extracted moment $\langle x^2 \Delta g\rangle(\mu^2=4\text{ GeV}^2)$ upward by **$+42.1\%$ to $+68.8\%$**: on $z\in[2a,6a]$ from $0.0096$ (`diag=0.0026`, BMR printed) to **$0.0155$** (`diag=0.0043`, $\overline{\mathrm{MS}}$ linearized, $+60.7\%$) and **$0.0141$** (`diag=0.0041`, $\overline{\mathrm{MS}}$ unexpanded ratio, $+46.2\%$); on $z\in[1a,4a]$ from $0.0135$ (`diag=0.0041`) to **$0.0229$** (`diag=0.0064`, $+68.8\%$) and **$0.0193$** (`diag=0.0060`, $+42.1\%$). A synthetic separable Toeplitz correlation sensitivity diagnostic ($\mathrm{Corr}=\rho_z^{|\Delta z|}\rho_p^{|\Delta i_p|}$, illustrative only) shows that plausible positive correlations $(\rho_z,\rho_p)\sim(0.70\text{--}0.85, 0.50)$ bring $\chi^2/\mathrm{dof}$ into the realistic $0.5\text{--}1.1$ range, inflate moment uncertainties by $\sim 1.6\text{--}1.8\times$ relative to diagonal errors, and preserve the $+46\text{--}71\%$ $\overline{\mathrm{MS}}$ vs. BMR central-value shift.

3. **Exact Model-Independent Convex Positivity Theorems (Theorems 1–3) and Uncertainty-Propagated Lattice Cross-Consistency Test:**
   - **Theorem 1 (Neyman–Pearson Ceiling):** For $0 \le \Delta g(x) \le g(x)$ and $\int_0^1 \Delta g\,dx = \Delta G$, any strictly increasing weight $w(x)$ (including $x^n$ for $n>0$ and $x\sin(x\nu)$ for all $\nu \le \nu_{\mathrm{mono}} = 2.0287578$, the exact root of $\tan\nu=-\nu$) satisfies $\int_0^1 w(x)\Delta g(x)\,dx \le \int_{x_*(\Delta G)}^1 w(x)g(x)\,dx$ where $\int_{x_*}^1 g\,dx = \Delta G$.
   - **Theorem 2 (Integral Lower Bound on Negative-Helicity Deficit — Requalified with Full Uncertainty Propagation and $x$-Localization Caveat):** Under two-sided positivity $|\Delta g(x)| \le g(x)$, whenever $M_2 \equiv \langle x^2\Delta g\rangle > \mathcal{U}_2(\Delta G) \equiv \int_{x_*(\Delta G)}^1 x^2 g(x)\,dx$, every positivity-satisfying $\Delta g(x)$ must have total integrated negative helicity $\Delta G_- \equiv \int_{\{\Delta g<0\}}|\Delta g|\,dx \ge \mathcal{U}_2^{-1}(M_2) - \Delta G > 0$. **Crucially, three qualifications govern its application to current lattice data:**
     1. *Central-value sensitivity to $\Delta G$ model and $g(x)$ shape:* At $\mu^2 = 4\text{ GeV}^2$, comparing central values only with standard $g(x)$ ($\beta=5.5$, $\langle x\rangle_g=0.42$) yields $\mathcal{U}_2(0.060) = 0.0108$ (`M2` `data_corr`) and $\mathcal{U}_2(0.038) = 0.0079$ (`M2` `t0_iter`), giving positive central-value bounds $\Delta G_-^{\min} = 0.0307\text{--}0.0948$ (`M2` `data_corr`, rounded inputs `0.0312–0.0956`) or $0.0531\text{--}0.1171$ (`M2` `t0_iter`) against HadStruc's $M_2 = 0.0141\text{--}0.0193$. However, `M1`'s $\mathcal{U}_2(0.094) = 0.0143\text{--}0.0144$ (`data_corr`, or $\mathcal{U}_2(0.105)=0.0154$ for `t0_iter`) **already exceeds** HadStruc `[2a,6a]` $M_2 = 0.0141$ ($\Delta G_-^{\min} = 0$), and for the **hard** $g(x)$ benchmark ($\beta=4.5$, $\langle x^2 g\rangle = 0.0673$), the central `[M2 data_corr, HS 2-6a]` figure drops to **$0.0006$** (at rounded inputs `0.060, 0.0141`; **$0.0002$** unrounded).
     2. *Full uncertainty propagation shows current data do **NOT** statistically force $\Delta G_- > 0$:* Propagating CLQCD $\Delta G(4\text{ GeV}^2)$ errors ($0.060(39)$ for `M2` `data_corr`, $0.038(39)$ for `M2` `t0_iter`, $0.094(39)$ for `M1` `data_corr`) and HadStruc's diagonal $M_2$ errors ($0.0141(41)$ on `[2a,6a]`, $0.0193(60)$ on `[1a,4a]`, themselves likely underestimates without the full $48\times 48$ covariance) via deterministic Monte Carlo ($N = 200{,}000$) and first-order Gaussian propagation gives $z(M_2 - \mathcal{U}_2(\Delta G)) = +0.52\sigma$ (`M2 data_corr` + `[2a,6a]`, $P(\Delta G_-^{\min}>0)=72.2\%$, 68% CI $[0, 0.095]$) and $+1.11\sigma$ (`M2 data_corr` + `[1a,4a]`, $88.5\%$) for standard $g(x)$, $+0.00\sigma$ to $+0.61\sigma$ for hard $g(x)$, $-0.05\sigma$ to $+0.70\sigma$ for `M1`, and even for the lowest `M2 t0_iter` (`0.038(39)`), only $+0.87\sigma$ to $+1.37\sigma$ (standard $g$) / $+0.45\sigma$ to $+0.94\sigma$ (hard $g$). Across **every** standard, hard, and $+10\%$ NLO-relaxed scenario, the 95% lower bound on $\Delta G_-$ is **$0$**. Thus current lattice precision does not force negative gluon helicity (nor a $30\text{--}50\%$ lattice shift); Theorem 2 provides a sharp consistency benchmark that will become statistically decisive only once continuum/chiral uncertainties shrink.
     3. *No $x$-localization from Theorem 2:* Theorem 2 bounds only the **total** negative integral $\Delta G_- = \int_0^1 \max(0, -\Delta g(x))\,dx$ and **does NOT determine where in $x$ any negative helicity resides**. While the minimum-$\Delta G_-$ extremizer concentrates negative support toward $x \to 0^+$, constructive LP checks show that for $(\Delta G=0.060, M_2=0.0141)$ and standard $g(x)$, restricting $\Delta g(x) \ge 0$ everywhere on $[0, 0.20)$ and allowing negative helicity **only** on $[0.20, 1]$ remains feasible ($\min \Delta G_- = 0.0625$).
   - **Theorem 3 (Negative-Large-$x$ Exclusion Ceilings and Future Continuum Precision Targets):** Under $|\Delta g(x)|\le g(x)$ alone, any distribution with $\Delta g(x)\le 0$ for all $x \ge x_0$ obeys $M_2 \le \mathcal{M}_2^{\mathrm{neg}}(x_0) = \int_0^{x_0} x^2 g(x)\,dx$ and $M_4 \le \mathcal{M}_4^{\mathrm{neg}}(x_0) = \int_0^{x_0} x^4 g(x)\,dx$. At $\mu^2=4\text{ GeV}^2$, $\mathcal{M}_2^{\mathrm{neg}}(0.15) = 0.0176$ and $\mathcal{M}_2^{\mathrm{neg}}(0.20) = 0.0255$ (invariant to $\pm 1.5\%$ across soft/standard/hard $g(x)$), proving mathematically that **$\langle x^2\Delta g\rangle$ alone cannot model-independently exclude $\Delta g(x)\le 0$ for $x\ge 0.15$** if true $M_2 \approx 0.015$. By contrast, $\mathcal{M}_4^{\mathrm{neg}}(0.20) = 4.14\times 10^{-4}$ ($3.78\text{--}4.37\times 10^{-4}$ across shapes) is $4\times$ smaller than HadStruc's central $\overline{\mathrm{MS}}$ $M_4 = 1.62\times 10^{-3}$, establishing sharp $3\sigma$ ($5\sigma$) continuum precision targets for future physical-point lattice QCD: $\sigma(\langle x^4\Delta g\rangle) \le 4.0\times 10^{-4}$ ($2.4\times 10^{-4}$) to exclude $\Delta g(x)\le 0$ on $[0.20,1]$, and $\le 1.3\times 10^{-4}$ ($8\times 10^{-5}$) on $[0.30,1]$. Joint $(\Delta G, M_2, M_4)$ convex LP envelopes tighten the model-independent lower bound on $\Delta G_{[0.20,1]}$ under $0\le\Delta g\le g$ from $0.0585$ to $0.0988$ (for CLQCD published $\Delta G(4\text{ GeV}^2)=0.156$, requiring $\ge 63\%$ of $\Delta G$ at $x\ge 0.20$).

## Claim

improvement of the published record

## Which open part

PC-9355 asks to determine $\Delta g(x,\mu^2)$ from lattice QCD via pseudo-PDF or LaMET matching—controlling kinematic $\mathcal{O}(M_p^2/P_z^2)$ contamination, normalization, $a\to 0$ continuum extrapolation, and physical pion mass extrapolation—with sufficient precision at moderate to large $x$ to test the sign and large-$x$ shape favored by polarized global fits.

- **What remains open (and requires new lattice simulations):** Generating multi-spacing ($a\to 0$), physical-pion-mass ($M_\pi \approx 135\text{ MeV}$) lattice gauge-configuration measurements of nonlocal polarized gluon correlators—with full published point-to-point covariance matrices—to reconstruct $\Delta g(x,\mu^2)$ directly in $x$-space. As confirmed by Good & Lin (`arXiv:2611.26443`, Nov 2026), Egerer et al. (`arXiv:2207.08733`, single spacing $a=0.094\text{ fm}$, $M_\pi=358\text{ MeV}$) remains the only published $x$-dependent polarized gluon lattice dataset through December 2026, while the Oct 2026 workshop talk by Zhong (`Indico 2810`) reports an unpublished 3-spacing CLQCD LaMET study still above the physical pion mass.
- **Which open parts this work resolves/improves rigorously:**
  1. **Controlled continuum, symmetry, and covariance audit of $\Delta G$ (`arXiv:2512.24315`):** Identifies and corrects the parity-violating $+c_a a^2$ artifact and the $4.1\text{--}6.0\sigma$ Coulomb-gauge boost-breaking higher-twist splitting $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ in the only published multi-spacing continuum gluon helicity dataset, quantifies its covariance dependence (including d'Agostini/Peelle multiplicative bias via iterative $t_0$ and exact nonlinear bare-data $Z_e$ profiling), and estimates its omitted 3-loop quark-singlet mixing shift.
  2. **Kinematic $\mathcal{O}(M_p^2/P_z^2)$ contamination, normalization, and corrected one-loop $\overline{\mathrm{MS}}$ matching of HadStruc pseudo-ITDs (`arXiv:2207.08733`):** Proves non-decoupling of Method-II's $b_1$ residual term, isolates the unpolarized-denominator perturbative breakdown of BMR's ratio, executes the first full 48-point reanalysis under the Dec 2026 one-loop $\overline{\mathrm{MS}}$ kernel (`arXiv:2612.35849`) with quark-singlet mixing, and rigorously diagnoses the inadequacy of uncorrelated error models for single-ensemble HadStruc data lacking a public $48\times 48$ covariance matrix.
  3. **Model-independent large-$x$ sign & shape bounds and precision targets:** Proves exact convex positivity inequalities (Theorems 1–3) linking continuum $\Delta G$, $\overline{\mathrm{MS}}$ Mellin moments $(M_2, M_4)$, and truncated helicity $\Delta G_{[x_0,1]}$, demonstrates with full uncertainty propagation that current lattice precision does not yet statistically force $\Delta G_- > 0$, clarifies the non-localization of Theorem 2 in $x$, and derives sharp continuum precision targets for $\langle x^4\Delta g\rangle$ in future physical-point lattice calculations.

## Derivation

### 1. Exact Symmetry Decomposition, Continuum Re-extrapolation, and Covariance Audit of CLQCD $\Delta G$ (`arXiv:2512.24315`)

#### 1.1 Exact Lab-Frame Decomposition of Coulomb-Gauge $K^\mu_{\mathrm{C.G.}}$
In `arXiv:2512.24315`, the bare proton matrix elements of the Coulomb-gauge topological current $K^\mu(x) = \epsilon^{\mu\nu\rho\sigma}\mathrm{Tr}[A_\nu F_{\rho\sigma} - \frac{2}{3}ig_0 A_\nu A_\rho A_\sigma]$ (`arXiv:2512.24315`, Eq. (1)) are normalized by $2E$ as $\langle K^\mu\rangle_N = \bar{Z}_{11}^{\mathrm{lat}}\langle K^\mu\rangle_N^{\mathrm{B}}$ for longitudinal polarization $S^\mu = (p, 0, 0, E)$ with $p^\mu = (E, 0, 0, p)$ and $p\cdot S = 0$. Because Coulomb gauge ($\nabla\cdot\vec{A}=0$) preserves 3D spatial rotations and parity $P$ but breaks Lorentz boost invariance by singling out the lab-frame 4-vector $n^\mu = (1,\vec{0})$, the exact most general parity-conserving axial-vector matrix element at finite momentum $p$ and lattice spacing $a$ is
$$\langle p, s | K^\mu_{\mathrm{C.G.}} | p, s \rangle = 2 S^\mu A(E, a) + 2 n^\mu (n \cdot S) B(E, a) + 2 p^\mu (n \cdot S) C(E, a).$$
Using $n^t = 1$, $n^i = 0$, $n\cdot S = S^t = p$, $S^i = E$, $p^t = E$, and $p^i = p$, dividing by $2E$ yields the exact component relations
$$\langle K^t \rangle_N(p, a) = \frac{p}{E}\Big[A(E, a) + B(E, a) + E\,C(E, a)\Big] \equiv \frac{S^t}{E} F_t(E, a),$$
$$\langle K^i \rangle_N(p, a) = A(E, a) + \frac{p^2}{E}\,C(E, a) \equiv \frac{S^i}{E} F_i(E, a).$$

Two exact consequences follow immediately:
1. **Exact Lattice Parity Identity:** At $p = 0$, $S^t = 0$ and $\langle K^t \rangle_N(0, a) \equiv 0$ identically at **every** lattice spacing $a > 0$ (since $K^t$ is a $J^P = 0^-$ pseudoscalar under cubic rotations and parity while the proton at rest carries axial vector $\vec{S}$). Any symmetry-consistent discretization term for $\langle K^\mu \rangle_N$ must therefore carry the kinematic factor $S^\mu/E$ (vanishing for $\mu=t$ at $p=0$). By contrast, `arXiv:2512.24315` Eq. (15) (**M0**) writes $\langle K^\mu\rangle_N = (S^\mu/E)(\Delta G + c_{\mathrm{h.t.}}/E^2) + c_a a^2$, which evaluates to the nonzero constant $+c_a a^2$ at the three exact-zero points $\langle K^t\rangle_N^{\mathrm{B}}(p=0) \in \{0.006(5), 0.004(7), 0.001(7)\}$. Because these three points have uncertainties $4\text{--}6\times$ smaller than the nonzero matrix elements, they mechanically clamp $c_a \in [+0.69, +0.80]\text{ fm}^{-2}$, suppressing the steep $a^2$ decrease visible in $\langle K^i\rangle_N(p=0)$ ($0.231 \to 0.175 \to 0.163$ as $a = 0.1052 \to 0.0897 \to 0.0775\text{ fm}$).
2. **Exact Coulomb-Gauge Boost-Breaking Splitting:** In the infinite-momentum limit $E \to \infty$ (where $p^2/E = E - M^2/E$ and $B(E,0) = \mathcal{O}(M^2/E^2)$ by universality of Coulomb-gauge gluon spin, `arXiv:2404.00693`), both $F_t(E,0)$ and $F_i(E,0)$ converge to the same leading-twist $\Delta G$, but their $\mathcal{O}(1/E^2)$ higher-twist coefficients differ by $B_0 + M^2 C_0$, so $c_{\mathrm{h.t.}}^t \neq c_{\mathrm{h.t.}}^i$ is a physical requirement of Coulomb gauge fixing.

#### 1.2 Multiplicative Shared-$Z$ Covariance Treatments, d'Agostini/Peelle Bias, and Quark-Singlet Mixing
Each lattice spacing $a_e \in \{0.10524, 0.08973, 0.07753\}\text{ fm}$ ($e \in \{1, 2, 3\}$) shares a single multiplicative renormalization constant $\hat{Z}_e \equiv \bar{Z}_{11}^{\mathrm{lat}}(a_e) \pm \sigma_{Z,e}$ ($\sigma_{Z,e} = \sqrt{\sigma_{Z,\mathrm{stat},e}^2 + \sigma_{Z,\mathrm{sys},e}^2}$) across all momenta $p$ and both components $\mu \in \{t, i\}$. How this multiplicative shared-$Z$ uncertainty enters the fit strongly affects both central values and goodness of fit due to d'Agostini/Peelle normalization bias (D'Agostini 1994; Ball et al. `arXiv:0912.2276`). We therefore evaluate **M0** and six symmetry-consistent models **M1**–**M6** strictly like-for-like across five covariance/error treatments:
1. **`tot_diag` (uncorrelated diagonal errors):** $C_{\alpha\beta}^{\mathrm{diag}} = \delta_{\alpha\beta}\big[(\hat{Z}_{e(\alpha)}\sigma_{b,\alpha})^2 + (b_\alpha \sigma_{Z,e(\alpha)})^2\big]$, ignoring shared-$Z$ correlations.
2. **`data_corr` (data-based shared-$Z$ covariance):**
   $$C_{\alpha\beta}^{(\mathrm{data})} = \delta_{\alpha\beta}\big(\hat{Z}_{e(\alpha)}\sigma_{b,\alpha}\big)^2 + \delta_{e(\alpha), e(\beta)}\, b_\alpha b_\beta\, \sigma_{Z,e(\alpha)}^2 = \delta_{\alpha\beta}\big(\hat{Z}_{e(\alpha)}\sigma_{b,\alpha}\big)^2 + \delta_{e(\alpha), e(\beta)}\, y_\alpha y_\beta \left(\frac{\sigma_{Z,e(\alpha)}}{\hat{Z}_{e(\alpha)}}\right)^2.$$
   Because the multiplicative variance is proportional to the *noisy data* $y_\alpha = \hat{Z}_{e(\alpha)} b_\alpha$ rather than the model expectation $f_\alpha(\theta)$, `data_corr` is susceptible to d'Agostini/Peelle bias—particularly here because the relative $Z$ uncertainty is nearly twice as large on the coarser ensembles ($\sigma_Z/\hat{Z} = 11.6\%\text{--}11.8\%$) as on the finest ensemble ($6.8\%$).
3. **`t0_iter` (iterative fitted-value / Ball et al. $t_0$ shared-$Z$ covariance, `arXiv:0912.2276`):** Replaces $y_\alpha y_\beta$ in the multiplicative block by the iterated model predictions $f_\alpha^{(k)} f_\beta^{(k)}$,
   $$C_{\alpha\beta}^{(t_0)}(\theta^{(k)}) = \delta_{\alpha\beta}\big(\hat{Z}_{e(\alpha)}\sigma_{b,\alpha}\big)^2 + \delta_{e(\alpha), e(\beta)}\, f_\alpha^{(k)} f_\beta^{(k)} \left(\frac{\sigma_{Z,e(\alpha)}}{\hat{Z}_{e(\alpha)}}\right)^2,$$
   iterating GLS $\theta^{(k+1)} = \arg\min_\theta (y - f(\theta))^T [C^{(t_0)}(\theta^{(k)})]^{-1} (y - f(\theta))$ to convergence ($\|\theta^{(k+1)} - \theta^{(k)}\|_\infty < 10^{-13}$).
4. **`nuis_lin` (exact linearized multiplicative nuisance profiling):** Minimizes
   $$\chi^2_{\mathrm{nuis,lin}}(\theta, \delta_1, \delta_2, \delta_3) = \sum_\alpha \frac{\big[y_\alpha - f_\alpha(\theta)(1 + \delta_{e(\alpha)})\big]^2}{(\hat{Z}_{e(\alpha)}\sigma_{b,\alpha})^2} + \sum_{e=1}^3 \frac{\delta_e^2}{(\sigma_{Z,e}/\hat{Z}_e)^2},$$
   which by the Woodbury identity equals $(y-f(\theta))^T[C^{(t_0)}(f(\theta))]^{-1}(y-f(\theta))$ identically after analytically profiling over $\delta_e$, and agrees with `t0_iter` to $\le 0.0009$ across every model.
5. **`nuis_bare` (exact nonlinear bare-data Gaussian profiling of $Z_e$):** Works directly on the raw bare measurements $b_\alpha \pm \sigma_{b,\alpha}$ and independent renormalization factors $\hat{Z}_e \pm \sigma_{Z,e}$ with zero linearization and zero d'Agostini bias:
   $$\chi^2_{\mathrm{nuis,bare}}(\theta, Z_1, Z_2, Z_3) = \sum_\alpha \frac{\big[b_\alpha - f_\alpha(\theta)/Z_{e(\alpha)}\big]^2}{\sigma_{b,\alpha}^2} + \sum_{e=1}^3 \frac{(Z_e - \hat{Z}_e)^2}{\sigma_{Z,e}^2}.$$

Removing d'Agostini/Peelle bias (`data_corr` $\to$ `t0_iter` / `nuis_bare`) produces an opposite-sign shift between the poorly fitting models (`M0`, `M1`) and the well-fitting models (`M2`–`M6`): in `M0` and `M1` ($\chi^2/\mathrm{dof} \approx 52/21$), eliminating downward normalization bias raises $\Delta G$ (`M0`: $0.2088 \to 0.2382$ [`t0_iter`] / $0.2354$ [`nuis_bare`]; `M1`: $0.1555 \to 0.1693$ / $0.1707$), whereas in `M2` ($\chi^2/\mathrm{dof} = 12.7/20$), profiling $Z_e$ pulls the coarsest ensemble's $Z_1$ slightly upward ($+0.42\sigma$) and the finest ensemble's $Z_3$ slightly downward ($-0.30\sigma$), steepening $c_a$ from $+8.71\text{ fm}^{-2}$ to $+13.24\text{ fm}^{-2}$ (`t0_iter`) / $+12.96\text{ fm}^{-2}$ (`nuis_bare`) and shifting `M2` downward from $0.1153(462)$ to **$0.0884(463)$** (`t0_iter`) / **$0.0900(450)$** (`nuis_bare`). Within every covariance scheme, we perform small-sample Akaike Information Criterion ($\mathrm{AICc} = \chi^2 + 2k + \frac{2k(k+1)}{N-k-1}$, $N=24$) model averaging over **M1**–**M5** ($\mathcal{O}(a^2)$) and **M1**–**M6** (including linear $\mathcal{O}(a)$); in all four schemes, **M1** receives $w_{a^2} = 0.000$.

For the omitted quark-singlet mixing term (`arXiv:2512.24315` Supplement Section A, `eq:R12exp`–`eq:AMDmatrix`), we note a typographical leading `"1 +"` in the printed off-diagonal equations for $R_{12}$ and $R_{21}$ (which are $\mathcal{O}(a_s)$). Extracting the 2-loop anomalous dimensions from $\mu^2\frac{dR_{ij}}{d\mu^2} = \sum_k \gamma_{ik} R_{kj}$ with $a_s = \alpha_s/(4\pi)$ gives
$$\gamma_{11} = \beta_0 a_s + \beta_1 a_s^2, \qquad \gamma_{12} = 3 C_F a_s + \left(\frac{71}{3}C_A C_F - 9 C_F^2 - \frac{2}{3}C_F n_f\right) a_s^2, \qquad \gamma_{22} = -6 C_F n_f a_s^2,$$
which satisfies the exact 3-loop anomaly identity $\gamma_{22}^{(3)} = -2 n_f \gamma_{12}^{(2)}$ (`arXiv:2512.24315` Supplement Section A) identically for all $n_f$ (verified to $<10^{-12}$ in `verify.py`). Evolving $R_{12}$ from the BLM intermediate scale $\mu_i = e^{-5/6}\mu_{\mathrm{RI}} = 1.738\text{ GeV}$ ($\mu_{\mathrm{RI}}=4\text{ GeV}$, $L_\mu = -5/3$) to $\mu^2 = 10\text{ GeV}^2$ gives $R_{12}(10\text{ GeV}^2) = 0.2473$, yielding a quark-singlet mixing shift $(\bar{Z}_A^{\mathrm{lat}} - \bar{Z}_{11}^{\mathrm{lat}}) R_{12}\Delta\Sigma^{\mathrm{B}} \approx (0.80 - 1.03)(0.2473)(0.44) \approx -0.025$. Integrating the same 2-loop $(\Delta G, \Delta\Sigma)$ RG system across heavy-quark thresholds ($m_c=1.28\text{ GeV}$, $m_b=4.18\text{ GeV}$) with $\Delta\Sigma(10\text{ GeV}^2) = 0.35 \pm 0.08$ maps continuum $\Delta G(10\text{ GeV}^2)$ to $\mu^2 \in \{1.64, 4, 100\}\text{ GeV}^2$.

---

### 2. One-Loop $\overline{\mathrm{MS}}$ Matching Decomposition and Reanalysis of HadStruc Table V (`arXiv:2207.08733`)

#### 2.1 Exact Kinematic Structure of the $\mathcal{O}(m_p^2/p_z^2)$ Contamination
HadStruc (`arXiv:2207.08733`, Section II) constructs the BMR reduced pseudo-ITD (`arXiv:2112.02011`; `arXiv:2612.35849` Eq. (49)):
$$\widetilde{\mathfrak{M}}(\nu, z^2) \equiv i \frac{[\widetilde{M}_{00}(z,p_z)/(p_0 p_z)] / Z_L(z/a)}{M_{00}(z,p_z=0)/m_p^2} = \widetilde{\mathfrak{M}}_{\mathrm{LT}}(\nu, z^2) - \frac{m_p^2}{p_z^2}\nu\,\frac{\widetilde{\mathcal{M}}_{pp}(\nu, z^2)}{M_{00}(z, 0)/m_p^2}.$$
Expanding $\widetilde{\mathcal{M}}_{pp}(\nu, z^2) = \widetilde{\mathcal{M}}_{pp}(0, z^2) - \frac{1}{2}\widetilde{\mathcal{M}}_{pp}^{(2)}(z^2)\nu^2 + \mathcal{O}(\nu^4)$ and defining $B_0(z) \equiv -m_p^2\widetilde{\mathcal{M}}_{pp}(0, z^2)/[M_{00}(z,0)/m_p^2]$ and $B_1(z) \equiv -m_p^2\widetilde{\mathcal{M}}_{pp}^{(2)}(z^2)/[M_{00}(z,0)/m_p^2]$ gives the exact representation at fixed separation $z$ (using $\nu = z p_z$):
$$\frac{\widetilde{\mathfrak{M}}(p_z, z)}{\nu} = \frac{B_0(z)}{p_z^2} + \left[\frac{\widetilde{\mathfrak{M}}_{\mathrm{LT}}(\nu, z^2)}{\nu} - \frac{1}{2} B_1(z)\, z^2\right] + \mathcal{O}(z^4 p_z^2).$$
Two exact algebraic consequences follow:
1. $B_0(z)$ is an intrinsic function of $z^2$ (encoding both the short-distance evolution of $M_{00}(z,0)$ and the $z^2$-dependence of $\widetilde{\mathcal{M}}_{pp}(0, z^2)$); treating $B_0$ as $z$-independent across $z \in [2a, 7a]$ (HadStruc Method-I) forces any $z$-variation of $B_0(z)$ into the leading-twist moments $(a_0, a_1)$.
2. Because $\nu \frac{m_p^2}{p_z^2} \nu^2 = \frac{m_p^2}{p_z^2}(p_z z)^3 = m_p^2 z^2 \nu$, the first unsubtracted residual term in Method-II (`arXiv:2207.08733`, Section IV.B), $-\frac{1}{2}B_1(z) z^2 \nu$, is **linear in $p_z$** at fixed $z$: it is **not** suppressed by $1/p_z^2$ at fixed $z$ and is algebraically degenerate with a leading-twist $\mathcal{O}(m_p^2 z^2)$ power correction to $a_0$.

#### 2.2 One-Loop $\overline{\mathrm{MS}}$ Mellin Matching Identities and Ratio Convergence Diagnosis
The leading-twist polarized Ioffe-time distribution is $\mathcal{I}_p(\nu, \mu^2) = \int_0^1 dx\,x\sin(x\nu)\,\Delta g(x,\mu^2) = \sum_{k=0}^\infty \frac{(-1)^k}{(2k+1)!}\nu^{2k+1} M_{2k+2}[\Delta g]$, with $M_2[\Delta g] = \langle x^2 \Delta g\rangle$ ($n=1$) and $M_4[\Delta g] = \langle x^4 \Delta g\rangle$ ($n=3$). Using the HVBM/$\overline{\mathrm{MS}}$ one-loop polarized pseudo-kernels $C_{gg,pp}(x, z^2, \mu^2)$ and $C_{gq,pp}(x, z^2, \mu^2)$ of Monahan & Neumann (`arXiv:2612.35849`, Eqs. (39) and (41)) divided by $Z_L = 1 + \frac{\alpha_s C_A}{2\pi}\frac{1}{2}L_\mu$ (where $L_\mu \equiv \ln(z^2 \mu^2 e^{2\gamma_E}/4)$), and the one-loop $\overline{\mathrm{MS}}$ unpolarized $\nu=0$ denominator $M_{00}^{\overline{\mathrm{MS}}}(0, z^2)$ obtained by integrating `arXiv:2609.40205` Eqs. (113) and (128) over $x\in[0,1]$:
$$\frac{\widetilde{M}_{00}^{\overline{\mathrm{MS}}}(\nu, z^2)/(p_0 p_z Z_L)}{2} \Bigg|_{\nu^n} = M_{n+1}[\Delta g]\left\{1 + \frac{\alpha_s}{2\pi}\big(\mathcal{N}_L^{(n)} L_\mu + \mathcal{N}_F^{(n)}\big)\right\} + M_{n+1}[\Delta\Sigma]\,\frac{\alpha_s}{2\pi}\big(\mathcal{Q}_L^{(n)} L_\mu + \mathcal{Q}_F^{(n)}\big),$$
$$\frac{M_{00}^{\overline{\mathrm{MS}}}(0, z^2)}{2m_p^2} = \langle x_g\rangle(\mu^2)\left\{1 + \frac{\alpha_s}{2\pi}\left[C_A\left(\frac{5}{6}L_\mu + \frac{8}{3}\right) + C_F r(\mu)\left(-\frac{4}{3}L_\mu + \frac{4}{3}\right)\right]\right\}, \qquad r(\mu) = \frac{\langle x_\Sigma\rangle}{\langle x_g\rangle}.$$
At $n = 1$ ($\langle x^2 \Delta g\rangle$), exact integration yields the closed-form rational coefficients:
$$\mathcal{N}_L^{(1)} = \frac{7}{3}C_A = 7, \qquad \mathcal{N}_F^{(1)} = -\frac{5}{6}C_A = -\frac{5}{2}, \qquad \mathcal{Q}_L^{(1)} = -\frac{5}{12}C_F = -\frac{5}{9}, \qquad \mathcal{Q}_F^{(1)} = -\frac{1}{6}C_F = -\frac{2}{9}.$$
Subtracting the denominator coefficients reproduces the exact linearized $\overline{\mathrm{MS}}$ ratio kernel of `arXiv:2612.35849` Eqs. (50)–(51):
$$\mathcal{K}_{\mathrm{lin}}^{(1),\overline{\mathrm{MS}}} = \left(\frac{3}{2}C_A + \frac{4}{3}C_F r\right)L_\mu - \left(\frac{7}{2}C_A + \frac{4}{3}C_F r\right),$$
where $\frac{3}{2}C_A$ is the exact $C_A$ part of $-\Delta\gamma_{gg}^{(0)}(N=3)$ (the $-n_f/3$ terms cancel identically between numerator and denominator), and $-\frac{7}{2}C_A - \frac{4}{3}C_F r$ differs from BMR's printed Eq. (4.11) (`arXiv:2112.02011`, which has $-\frac{7}{3}C_A$ finite part and $N_c$ instead of $C_F$ on $\frac{4}{3}r L_\mu$) by the exact Monahan–Neumann shift $-\big[\frac{7}{6}N_c + \frac{4}{3}C_F r + \frac{4}{3}(N_c - C_F) r L_\mu\big]$. Direct numerical Ioffe-time convolution confirms agreement between `arXiv:2612.35849` Eq. (39) and Eqs. (50)–(51) to $8.7\times 10^{-17}$ at $\nu=0.5$ ($5.6\times 10^{-17}$ at $\nu=1.5, 3.0$) and with the Mellin series to $1.5\times 10^{-13}$ at $\nu=0.5$.

This exact decomposition exposes the physical origin of the ratio-scheme perturbative breakdown: at $z=1a$ ($\mu=2.357\text{ GeV}$, $L_\mu=0$, $\alpha_s=0.276$), $\delta_{\mathrm{num}}^{(1)} = -\frac{5}{2}\frac{\alpha_s}{2\pi} = -0.110$ is small, whereas $\delta_{\mathrm{den}}^{\overline{\mathrm{MS}}} = (\frac{8}{3}C_A + \frac{4}{3}C_F r)\frac{\alpha_s}{2\pi} = +0.456$ (rising to $+0.635$ at $z=2a$, $\mu=m_c=1.28\text{ GeV}$). Expanding $(1+\delta_{\mathrm{num}})/(1+\delta_{\mathrm{den}}) \approx 1+\delta_{\mathrm{num}}-\delta_{\mathrm{den}}$ drops the matching factor from $0.611$ to $0.434$ at $z=1a$ and from $0.563$ to $0.285$ at $z=2a$, explaining why linearized and unexpanded-ratio matching must both be tracked as a measure of $\mathcal{O}(\alpha_s^2)$ truncation uncertainty.

#### 2.3 Correlation Audit of HadStruc Table V (`arXiv:2207.08733`)
HadStruc Table V (`arXiv:2207.08733`, Appendix C) reports only marginal values $c_0(p,z)$, flow-time slopes $c_1(p,z)$, and within-point $\mathrm{cov}[c_0, c_1]$ for each of the 48 $(p,z)$ points computed on a **single** gauge ensemble; neither `arXiv:2207.08733` nor public repositories (HEPData, `QCDHUB/database`, `QCDHUB/JAMpol25`) release the $48\times 48$ point-to-point covariance matrix (which JAM+HadStruc `arXiv:2310.18179` and JAMpol25 `arXiv:2506.13616` used internally). Fitting Table V with diagonal weights yields $\chi^2_{\mathrm{diag}}/\mathrm{dof} = 3.76/28 = 0.134$ (LO free-$B_0(z)$, $z\in[2a,7a]$), $2.91/23 = 0.127$ ($\overline{\mathrm{MS}}$ ratio, $z\in[2a,6a]$), and $5.19/32 = 0.162$ (fixed-$z$ linear fits across $z\in[1a,8a]$). Because $\chi^2_{\mathrm{diag}}/\mathrm{dof} \ll 1$ directly diagnoses strong positive point-to-point correlations across $(p,z)$ on the same ensemble, diagonal-weighted fits provide unbiased central-value estimators of trends (such as the monotonic central-value decline of $B_0(z)$ from $0.6025$ to $0.3305$, the LO central-value drop $0.0202 \to 0.0118$, and the $+42\text{--}69\%$ matching shift from BMR to $\overline{\mathrm{MS}}$), **but cannot be used to assign frequentist significances ($z$-scores or $\Delta\chi^2$)**. To illustrate how unknown correlations affect fit uncertainties and $\chi^2/\mathrm{dof}$, `verify.py` Module `[2F]` evaluates a synthetic separable Toeplitz correlation model $\mathrm{Corr}((p_i,z_i),(p_j,z_j)) = \rho_z^{|z_i-z_j|}\rho_p^{|i_{p_i}-i_{p_j}|}$ (labeled strictly as a sensitivity diagnostic, not a measured covariance): plausible positive correlations $(\rho_z, \rho_p) \sim (0.70\text{--}0.85, 0.50)$ raise $\chi^2/\mathrm{dof}$ into the realistic $0.5\text{--}1.1$ range, inflate $\sigma(\langle x^2\Delta g\rangle)$ by $\sim 1.6\text{--}1.8\times$ (from $0.0041$ to $0.0068\text{--}0.0069$ on $[2a,6a]$), and leave the $\overline{\mathrm{MS}}$ vs. BMR upward central shift intact ($+46\%$ to $+71\%$).

---

### 3. Exact Model-Independent Convex Positivity Theorems (Theorems 1–3)

Let $g(x, \mu^2) \ge 0$ be the unpolarized gluon PDF at scale $\mu^2$ (with $\int_0^1 x g(x)\,dx = \langle x\rangle_g$). All three theorems below are proved mathematical identities for measurable functions $\Delta g \in L^1([0,1])$.

#### Theorem 1 (Sharp Neyman–Pearson Ceiling for Non-Negative $\Delta g$)
*Suppose $0 \le \Delta g(x) \le g(x)$ a.e. on $[0,1]$ and $\int_0^1 \Delta g(x)\,dx = \Delta G \in (0, \int_0^1 g\,dx)$. Let $w:[0,1]\to\mathbb{R}$ be strictly increasing, and let $x_*(\Delta G)\in(0,1)$ be the unique root of $\int_{x_*}^1 g(x)\,dx = \Delta G$. Then*
$$\int_0^1 w(x)\,\Delta g(x)\,dx \;\le\; \int_{x_*(\Delta G)}^1 w(x)\,g(x)\,dx,$$
*with equality if and only if $\Delta g(x) = g(x)\,\mathbf{1}_{[x_*(\Delta G), 1]}(x)$ a.e.*

**Proof.** Adding and subtracting $w(x_*)\Delta G = w(x_*)\int_{x_*}^1 g\,dx$:
$$\int_{x_*}^1 w(x)g(x)\,dx - \int_0^1 w(x)\Delta g(x)\,dx = \int_{x_*}^1 \underbrace{[w(x)-w(x_*)]}_{\ge 0}\underbrace{[g(x)-\Delta g(x)]}_{\ge 0}dx + \int_0^{x_*} \underbrace{[w(x_*)-w(x)]}_{\ge 0}\underbrace{\Delta g(x)}_{\ge 0}dx \ge 0.$$
This holds for every Mellin moment $w(x)=x^n$ ($n>0$) and for the Ioffe-time kernel $w_\nu(x)=x\sin(x\nu)$ whenever $\frac{d}{dx}[x\sin(x\nu)] = \sin(x\nu) + x\nu\cos(x\nu) > 0$ on $(0,1)$, i.e., for all $0 < \nu \le \nu_{\mathrm{mono}} = 2.0287578\dots$ (unique root of $\tan\nu = -\nu$ in $(\pi/2, \pi)$). $\square$

#### Theorem 2 (Exact Integral Lower Bound on Negative-Helicity Deficit $\Delta G_-$ — and Non-Localization in $x$)
*Suppose $|\Delta g(x)| \le g(x)$ a.e. on $[0,1]$, $\int_0^1 \Delta g(x)\,dx = \Delta G$, and $\int_0^1 x^2 \Delta g(x)\,dx = M_2$. Define the concave, strictly increasing ceiling $\mathcal{U}_2(G) \equiv \int_{x_*(G)}^1 x^2 g(x)\,dx$ for $G > 0$ (with $\mathcal{U}_2(G)=0$ for $G\le 0$) and the total negative-helicity integral $\Delta G_- \equiv \int_{\{x:\,\Delta g(x)<0\}} |\Delta g(x)|\,dx$. Whenever $M_2 > \mathcal{U}_2(\Delta G)$,*
$$\Delta G_- \;\ge\; \mathcal{U}_2^{-1}(M_2) - \Delta G \;>\; 0.$$

**Proof.** Decompose $\Delta g = \Delta g_+ - \Delta g_-$ with $\Delta g_\pm \ge 0$, $\Delta g_+ \Delta g_- = 0$, so $0 \le \Delta g_+ \le g$ and $\int_0^1 \Delta g_+\,dx = \Delta G + \Delta G_-$. Applying Theorem 1 to $\Delta g_+$ gives
$$M_2 = \int_0^1 x^2 \Delta g_+\,dx - \int_0^1 x^2 \Delta g_-\,dx \le \int_0^1 x^2 \Delta g_+\,dx \le \mathcal{U}_2(\Delta G + \Delta G_-).$$
Since $\mathcal{U}_2$ is strictly increasing on $(0, \int_0^1 g\,dx)$, inverting yields $\Delta G + \Delta G_- \ge \mathcal{U}_2^{-1}(M_2)$. $\square$

**Scope and Statistical Propagation:**
1. *No $x$-localization:* Because the proof discards $-\int_0^1 x^2 \Delta g_-\,dx \le 0$, Theorem 2 constrains **only the total integral** $\Delta G_- = \int_0^1 \Delta g_-(x)\,dx$ and does **not** determine where in $x$ the negative helicity resides. While saturating the minimum bound $\Delta G_- = \mathcal{U}_2^{-1}(M_2) - \Delta G$ forces $\int x^2 \Delta g_-\,dx \to 0$ (concentrating the extremizer's negative support at $x \to 0^+$), general feasible distributions with slightly larger $\Delta G_-$ can place their entire negative support at intermediate or large $x$ (verified constructively by LP in `verify.py` Module `[3E]`: for $\Delta G=0.060$, $M_2=0.0141$, and $g_{\mathrm{std}}$, setting $\Delta g(x)\ge 0$ on all of $[0, 0.20)$ and placing negative helicity solely on $[0.20, 1]$ is feasible with $\min \Delta G_- = 0.0625$).
2. *Full uncertainty propagation:* Using $\frac{d\mathcal{U}_2}{dG} = x_*(G)^2$, first-order Gaussian error propagation on the excess $M_2 - \mathcal{U}_2(\Delta G)$ has variance $\sigma_{M_2}^2 + x_*(\Delta G)^4 \sigma_{\Delta G}^2$, and full nonlinear distribution propagation is computed via deterministic Monte Carlo ($N = 200{,}000$) drawing $(\Delta G, M_2)$ from their independent Gaussian distributions and evaluating $\Delta G_-^{\min} = \max(0, \mathcal{U}_2^{-1}(\max(0, M_2)) - \Delta G)$. Across all standard, hard, and $+10\%$ NLO-relaxed $g(x)$ benchmarks, current lattice uncertainties give $z \le 1.37\sigma$ and 95% lower bound $\Delta G_-^{\min} = 0$ (even before accounting for the unquantified inflation of $\sigma_{M_2}$ from HadStruc's omitted intra-ensemble correlations).

#### Theorem 3 (Exact Negative-Large-$x$ Exclusion Ceilings and Convex LP Envelopes)
*Suppose $|\Delta g(x)| \le g(x)$ a.e. on $[0,1]$ and $\Delta g(x) \le 0$ a.e. on $[x_0, 1]$ for some $x_0 \in (0,1)$. Then for every $n \ge 1$ and every $\nu \in (0, \pi]$,*
$$M_n[\Delta g] \equiv \int_0^1 x^n \Delta g(x)\,dx \;\le\; \mathcal{M}_n^{\mathrm{neg}}(x_0) \equiv \int_0^{x_0} x^n g(x)\,dx, \qquad \mathcal{I}_p(\nu) \;\le\; \int_0^{x_0} x\sin(x\nu)\,g(x)\,dx.$$
*(Note: for $\nu > \pi/x_0$, $\sin(x\nu)$ changes sign on $[x_0,1]$, so a negative large-$x$ $\Delta g$ can contribute positively to $\mathcal{I}_p(\nu)$; only $\nu \le \pi$ and positive-weight moments $M_n$ provide universal sign-exclusion ceilings.)*

**Proof.** On $[0, x_0]$, $\Delta g(x) \le g(x)$ and $x^n \ge 0$ (and $x\sin(x\nu)\ge 0$ for $\nu\in(0,\pi]$); on $[x_0,1]$, $\Delta g(x) \le 0$ and the weight is non-negative, so $\int_{x_0}^1 w(x)\Delta g(x)\,dx \le 0$. $\square$

Finally, for any combination of moment constraints $(\Delta G, M_2, M_4)$, the sharpest model-independent bounds on the large-$x$ truncated helicity $\Delta G_{[x_0, 1]} = \int_{x_0}^1 \Delta g(x)\,dx$ are obtained by solving the exact convex linear program over $0 \le \Delta g \le g$ (or $|\Delta g| \le g$), whose strong duality ($\text{primal} - \text{dual} \le 1.21 \times 10^{-17}$) is verified numerically in `verify.py`. To test robustness against unpolarized $g(x)$ shape uncertainty and NLO positivity relaxation ($|\Delta g(x)| \le (1+\delta_{\mathrm{NLO}})g(x)$, $\delta_{\mathrm{NLO}}=0.10$), all bounds are evaluated across three $\mu^2=4\text{ GeV}^2$ benchmarks normalized to $\langle x\rangle_g = 0.42$: soft ($x g \propto x^{-0.10}(1-x)^{7.0}$, $\langle x^2 g\rangle = 0.0425$), standard ($x g \propto x^{-0.05}(1-x)^{5.5}$, $\langle x^2 g\rangle = 0.0536$), and hard ($x g \propto x^{+0.05}(1-x)^{4.5}$, $\langle x^2 g\rangle = 0.0673$).

## Verification

The standalone script [`verify.py`](./verify.py) (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, deterministic) was executed twice from `/tmp` with strict warnings-as-errors (`OMP_NUM_THREADS=4 python3 -W error verify.py`), producing byte-identical deterministic output and exiting with code `0` in `~3 s` with all assertions passing. Its complete verbatim stdout is reproduced below:

```text
==============================================================================
MODULE 1: SYMMETRY, CONTINUUM & COVARIANCE AUDIT OF CLQCD Delta G (2512.24315)
==============================================================================

[1A] Like-for-like covariance dependence: M0 (Eq. 15) vs M1 (parity-only) vs M2 (parity + boost-breaking):
     (3-loop Z_11, total Z error, M_p = 1.0 GeV, N = 24; published 2512.24315 Eq. 15 = 0.231(17)(44))
  tot_diag  | M0=0.2219(0.0185) [c2=27.75/21 p=0.1475] | M1=0.1549(0.0330) [c2=24.35/21 p=0.2762, d(M1-M0)=-0.0670] | M2=0.1201(0.0341) [c2= 7.20/20 p=0.996, d(M2-M0)=-0.1019]
  data_corr | M0=0.2088(0.0188) [c2=44.62/21 p=0.0019] | M1=0.1555(0.0457) [c2=45.61/21 p=0.0014, d(M1-M0)=-0.0533] | M2=0.1153(0.0462) [c2=12.57/20 p=0.895, d(M2-M0)=-0.0935]
  t0_iter   | M0=0.2382(0.0195) [c2=51.76/21 p=0.0002] | M1=0.1693(0.0466) [c2=52.71/21 p=0.0002, d(M1-M0)=-0.0689] | M2=0.0884(0.0463) [c2=12.71/20 p=0.889, d(M2-M0)=-0.1498]
  nuis_lin  | M0=0.2390(0.0198) [c2=51.75/21 p=0.0002] | M1=0.1702(0.0469) [c2=52.71/21 p=0.0002, d(M1-M0)=-0.0688] | M2=0.0888(0.0453) [c2=12.71/20 p=0.890, d(M2-M0)=-0.1502]
  nuis_bare | M0=0.2354(0.0195) [c2=51.60/21 p=0.0002] | M1=0.1707(0.0414) [c2=52.71/21 p=0.0002, d(M1-M0)=-0.0647] | M2=0.0900(0.0450) [c2=12.72/20 p=0.889, d(M2-M0)=-0.1454]

[1B] Parity-violation clamping diagnostic on CLQCD Eq. (15) [M0: (S^mu/E)(DG + c_ht/E^2) + c_a a^2]:
  tot_diag  | ALL 24 pts         : DG=0.2219(0.0185) c_ht=-0.0489(0.0248) c_a= +0.80(0.40) | c2/dof=27.75/21
  tot_diag  | drop ONLY Kt(p=0)  : DG=0.1467(0.0278) c_ht=-0.0327(0.0252) c_a= +8.52(2.16) | c2/dof=14.44/18
  tot_diag  | drop ALL p=0 (6pt) : DG=0.1414(0.0316) c_ht=-0.0043(0.0572) c_a= +7.75(2.44) | c2/dof=13.71/15
  data_corr | ALL 24 pts         : DG=0.2088(0.0188) c_ht=-0.0619(0.0178) c_a= +0.69(0.41) | c2/dof=44.62/21
  data_corr | drop ONLY Kt(p=0)  : DG=0.1237(0.0279) c_ht=-0.0432(0.0184) c_a=+10.78(2.48) | c2/dof=27.59/18
  data_corr | drop ALL p=0 (6pt) : DG=0.1129(0.0293) c_ht=+0.0127(0.0380) c_a= +9.70(2.56) | c2/dof=21.11/15
  t0_iter   | ALL 24 pts         : DG=0.2382(0.0195) c_ht=-0.0687(0.0183) c_a= +0.79(0.41) | c2/dof=51.76/21
  t0_iter   | drop ONLY Kt(p=0)  : DG=0.1214(0.0294) c_ht=-0.0447(0.0187) c_a=+13.17(2.76) | c2/dof=28.59/18
  t0_iter   | drop ALL p=0 (6pt) : DG=0.1115(0.0311) c_ht=+0.0162(0.0381) c_a=+11.33(2.80) | c2/dof=21.44/15
  nuis_bare | ALL 24 pts         : DG=0.2354(0.0195) c_ht=-0.0669(0.0187) c_a= +0.76(0.37) | c2/dof=51.60/21
  nuis_bare | drop ONLY Kt(p=0)  : DG=0.1166(0.0324) c_ht=-0.0441(0.0191) c_a=+13.58(3.02) | c2/dof=28.67/18
  nuis_bare | drop ALL p=0 (6pt) : DG=0.1078(0.0345) c_ht=+0.0146(0.0417) c_a=+11.58(3.11) | c2/dof=21.47/15

[1C] Symmetry-consistent continuum/IMF suite (M1..M6, obeying exact lattice parity <K^t>(p=0)=0):

  --- Covariance scheme: tot_diag (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---
    M1: Covariant 1/E^2 + common a^2      | DG=+0.1549(0.0330) drop_p0=-0.0169 | c2/dof=24.35/21 p=0.276 AICc= 31.6 w_a2=0.000 w_all=0.000
    M2: Sep 1/E^2 (t,i) + common a^2      | DG=+0.1201(0.0341) drop_p0=+0.0020 | c2/dof= 7.20/20 p=0.996 AICc= 17.3 w_a2=0.372 w_all=0.268
    M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)   | DG=+0.1198(0.0342) drop_p0=+0.0020 | c2/dof= 7.19/19 p=0.993 AICc= 20.5 w_a2=0.074 w_all=0.054
    M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2   | DG=+0.1202(0.0369) drop_p0=-0.0127 | c2/dof= 7.20/19 p=0.993 AICc= 20.5 w_a2=0.074 w_all=0.053
    M5: Sep 1/E (t,i) + common a^2        | DG=+0.1098(0.0466) drop_p0=-0.0122 | c2/dof= 6.69/20 p=0.998 AICc= 16.8 w_a2=0.479 w_all=0.346
    M6: Sep 1/E^2 (t,i) + linear O(a)     | DG=+0.0501(0.0580) drop_p0=+0.0076 | c2/dof= 7.12/20 p=0.996 AICc= 17.2 w_a2=0.000 w_all=0.279
    M2 boost-breaking HT splitting: c_ht^t=+0.1390(0.0502), c_ht^i=-0.0076(0.0263), diff=+0.1465(0.0354) [4.14 sigma, Delta chi2=17.16]
    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = 0.1152 +- 0.0407(stat+Z) +- 0.0051(model) = 0.1152(0.0411)
    AICc avg All    [M1..M6]: DG(10 GeV^2) = 0.0970 +- 0.0462(stat+Z) +- 0.0295(model) = 0.0970(0.0548)

  --- Covariance scheme: data_corr (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---
    M1: Covariant 1/E^2 + common a^2      | DG=+0.1555(0.0457) drop_p0=-0.0344 | c2/dof=45.61/21 p=0.001 AICc= 52.8 w_a2=0.000 w_all=0.000
    M2: Sep 1/E^2 (t,i) + common a^2      | DG=+0.1153(0.0462) drop_p0=-0.0208 | c2/dof=12.57/20 p=0.895 AICc= 22.7 w_a2=0.376 w_all=0.278
    M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)   | DG=+0.1186(0.0465) drop_p0=-0.0251 | c2/dof=12.22/19 p=0.876 AICc= 25.6 w_a2=0.089 w_all=0.066
    M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2   | DG=+0.1221(0.0487) drop_p0=-0.0504 | c2/dof=12.38/19 p=0.869 AICc= 25.7 w_a2=0.083 w_all=0.061
    M5: Sep 1/E (t,i) + common a^2        | DG=+0.1092(0.0522) drop_p0=-0.0425 | c2/dof=12.21/20 p=0.909 AICc= 22.3 w_a2=0.452 w_all=0.333
    M6: Sep 1/E^2 (t,i) + linear O(a)     | DG=+0.0492(0.0897) drop_p0=-0.0392 | c2/dof=12.69/20 p=0.890 AICc= 22.8 w_a2=0.000 w_all=0.262
    M2 boost-breaking HT splitting: c_ht^t=+0.1406(0.0396), c_ht^i=-0.0116(0.0199), diff=+0.1522(0.0265) [5.75 sigma, Delta chi2=33.04]
    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = 0.1134 +- 0.0492(stat+Z) +- 0.0042(model) = 0.1134(0.0494)
    AICc avg All    [M1..M6]: DG(10 GeV^2) = 0.0966 +- 0.0624(stat+Z) +- 0.0285(model) = 0.0966(0.0686)

  --- Covariance scheme: t0_iter (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---
    M1: Covariant 1/E^2 + common a^2      | DG=+0.1693(0.0466) drop_p0=-0.0197 | c2/dof=52.71/21 p=0.000 AICc= 59.9 w_a2=0.000 w_all=0.000
    M2: Sep 1/E^2 (t,i) + common a^2      | DG=+0.0884(0.0463) drop_p0=-0.0114 | c2/dof=12.71/20 p=0.889 AICc= 22.8 w_a2=0.390 w_all=0.288
    M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)   | DG=+0.0916(0.0468) drop_p0=-0.0153 | c2/dof=12.48/19 p=0.864 AICc= 25.8 w_a2=0.087 w_all=0.064
    M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2   | DG=+0.0958(0.0493) drop_p0=-0.0393 | c2/dof=12.55/19 p=0.861 AICc= 25.9 w_a2=0.084 w_all=0.062
    M5: Sep 1/E (t,i) + common a^2        | DG=+0.0856(0.0518) drop_p0=-0.0321 | c2/dof=12.47/20 p=0.899 AICc= 22.6 w_a2=0.439 w_all=0.324
    M6: Sep 1/E^2 (t,i) + linear O(a)     | DG=-0.0138(0.0900) drop_p0=-0.0162 | c2/dof=12.90/20 p=0.882 AICc= 23.0 w_a2=0.000 w_all=0.262
    M2 boost-breaking HT splitting: c_ht^t=+0.1469(0.0395), c_ht^i=-0.0115(0.0201), diff=+0.1585(0.0265) [5.99 sigma, Delta chi2=40.00]
    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = 0.0881 +- 0.0491(stat+Z) +- 0.0030(model) = 0.0881(0.0492)
    AICc avg All    [M1..M6]: DG(10 GeV^2) = 0.0614 +- 0.0625(stat+Z) +- 0.0449(model) = 0.0614(0.0769)

  --- Covariance scheme: nuis_bare (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---
    M1: Covariant 1/E^2 + common a^2      | DG=+0.1707(0.0414) drop_p0=-0.0190 | c2/dof=52.71/21 p=0.000 AICc= 59.9 w_a2=0.000 w_all=0.000
    M2: Sep 1/E^2 (t,i) + common a^2      | DG=+0.0900(0.0450) drop_p0=-0.0085 | c2/dof=12.72/20 p=0.889 AICc= 22.8 w_a2=0.389 w_all=0.287
    M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)   | DG=+0.0928(0.0452) drop_p0=-0.0118 | c2/dof=12.49/19 p=0.864 AICc= 25.8 w_a2=0.087 w_all=0.064
    M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2   | DG=+0.0969(0.0469) drop_p0=-0.0358 | c2/dof=12.56/19 p=0.860 AICc= 25.9 w_a2=0.084 w_all=0.062
    M5: Sep 1/E (t,i) + common a^2        | DG=+0.0869(0.0498) drop_p0=-0.0300 | c2/dof=12.48/20 p=0.899 AICc= 22.6 w_a2=0.440 w_all=0.325
    M6: Sep 1/E^2 (t,i) + linear O(a)     | DG=-0.0110(0.0863) drop_p0=-0.0084 | c2/dof=12.91/20 p=0.881 AICc= 23.0 w_a2=0.000 w_all=0.262
    M2 boost-breaking HT splitting: c_ht^t=+0.1479(0.0397), c_ht^i=-0.0113(0.0202), diff=+0.1592(0.0265) [6.00 sigma, Delta chi2=39.99]
    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = 0.0894 +- 0.0474(stat+Z) +- 0.0030(model) = 0.0894(0.0474)
    AICc avg All    [M1..M6]: DG(10 GeV^2) = 0.0631 +- 0.0601(stat+Z) +- 0.0442(model) = 0.0631(0.0746)

[1D] Single-component continuum fits, 2-loop Z_11 comparison & quark-singlet mixing:
  K^i-only (n=12) [data_corr]: DG=0.0953(0.0474), c_ht=+0.0033, c_a=+10.49 | c2/dof=2.10/9
  K^i-only (n=12) [t0_iter  ]: DG=0.0906(0.0465), c_ht=+0.0038, c_a=+11.24 | c2/dof=2.12/9
  K^i-only (n=12) [nuis_bare]: DG=0.0907(0.0458), c_ht=+0.0041, c_a=+11.18 | c2/dof=2.13/9
  K^t-only (n= 9) [data_corr]: DG=0.1902(0.0746), c_ht=+0.0748, c_a=+4.05 | c2/dof=2.89/6
  K^t-only (n= 9) [t0_iter  ]: DG=0.1852(0.0781), c_ht=+0.0793, c_a=+4.85 | c2/dof=3.06/6
  K^t-only (n= 9) [nuis_bare]: DG=0.1865(0.0801), c_ht=+0.0793, c_a=+4.52 | c2/dof=2.90/6
  M2 with 2-loop Z_11 [data_corr]: DG=0.1066(0.0382) | c2/dof=13.05/20 (2L-3L shift=-0.0087)
  M2 with 2-loop Z_11 [t0_iter  ]: DG=0.0875(0.0381) | c2/dof=13.13/20 (2L-3L shift=-0.0009)
  M2 with 2-loop Z_11 [nuis_bare]: DG=0.0881(0.0368) | c2/dof=13.14/20 (2L-3L shift=-0.0018)
  Quark-singlet mixing (BLM mu_RI=4 GeV -> mu_i=1.738 GeV): R_12(mu_i)=0.0611 -> R_12(10 GeV^2)=0.2473 -> shift ~ -0.0250

[1E] 2-loop MS-bar DGLAP evolution of continuum Delta G (Delta Sigma(10 GeV^2) = 0.35 +- 0.08):
  Verified exact anomalous-dimension identity gamma_22^(3) = -2 n_f gamma_12^(2) to <1e-12.
  CLQCD published M0 (2512.24315)      : 1.64->+0.079(0.035) | 4->+0.156(0.040) | 10->0.231(0.047) | 100->0.401(0.068) | vsJAM:1.41sig
  M0 Eq.15 (data_corr)                 : 1.64->+0.065(0.021) | 4->+0.138(0.018) | 10->0.209(0.019) | 100->0.371(0.032) | vsJAM:1.64sig
  M0 Eq.15 (t0_iter)                   : 1.64->+0.084(0.021) | 4->+0.162(0.018) | 10->0.238(0.019) | 100->0.411(0.033) | vsJAM:1.43sig
  M1 parity-only (tot_diag)            : 1.64->+0.029(0.028) | 4->+0.093(0.029) | 10->0.155(0.033) | 100->0.296(0.049) | vsJAM:1.98sig
  M1 parity-only (data_corr, poor fit) : 1.64->+0.029(0.035) | 4->+0.094(0.039) | 10->0.155(0.046) | 100->0.297(0.066) | vsJAM:1.93sig
  M1 parity-only (t0_iter, poor fit)   : 1.64->+0.038(0.035) | 4->+0.105(0.040) | 10->0.169(0.047) | 100->0.316(0.067) | vsJAM:1.83sig
  M2 boost-sep (tot_diag)              : 1.64->+0.006(0.028) | 4->+0.064(0.029) | 10->0.120(0.034) | 100->0.248(0.051) | vsJAM:2.22sig
  M2 boost-sep (data_corr)             : 1.64->+0.003(0.035) | 4->+0.060(0.039) | 10->0.115(0.046) | 100->0.241(0.067) | vsJAM:2.20sig
  M2 boost-sep (t0_iter)               : 1.64->-0.015(0.035) | 4->+0.038(0.039) | 10->0.088(0.046) | 100->0.204(0.067) | vsJAM:2.38sig
  M2 boost-sep (nuis_bare)             : 1.64->-0.014(0.034) | 4->+0.039(0.038) | 10->0.090(0.045) | 100->0.206(0.065) | vsJAM:2.38sig
  AICc O(a^2) [M1..M5] (data_corr)     : 1.64->+0.001(0.037) | 4->+0.059(0.042) | 10->0.113(0.049) | 100->0.238(0.071) | vsJAM:2.20sig
  AICc O(a^2) [M1..M5] (t0_iter)       : 1.64->-0.015(0.037) | 4->+0.038(0.042) | 10->0.088(0.049) | 100->0.203(0.071) | vsJAM:2.37sig
  AICc O(a^2) [M1..M5] (nuis_bare)     : 1.64->-0.014(0.036) | 4->+0.039(0.040) | 10->0.089(0.047) | 100->0.205(0.068) | vsJAM:2.37sig

==============================================================================
MODULE 2: DEC 2026 MS-BAR MATCHING & HADSTRUC 48-PT REANALYSIS (2207.08733)
==============================================================================

[2A] 2-loop alpha_s check: alpha_s(m_c=1.28)=0.3726 (2612.35849: 0.373), alpha_s(2 GeV)=0.2966, alpha_s(sqrt(10))=0.2463

[2B] Direct Ioffe-time cross-check: 2612.35849 Eq. (39) vs Eq. (50)-(51) vs Mellin series (L_mu=1.2, r=1.342):
  nu=0.5: Eq(50-51)=-0.020907023938 | Eq(39)=-0.020907023938 | |diff_12|=8.67e-17 | |diff_Mellin|=1.49e-13
  nu=1.5: Eq(50-51)=-0.056294009542 | Eq(39)=-0.056294009542 | |diff_12|=5.55e-17 | |diff_Mellin|=6.56e-12
  nu=3.0: Eq(50-51)=-0.075081755764 | Eq(39)=-0.075081755764 | |diff_12|=5.55e-17 | |diff_Mellin|=4.90e-08

[2C] Numerator vs Unpolarized-Denominator 1-loop breakdown at n=1 (JAM scale mu(z), <x_g>(2GeV)=0.420, r(2GeV)=1.381):
  z=1a (0.094fm) mu=2.357 L=+0.000 | d_num=-0.110 d_den_MS=+0.456 | C1_BMR=0.692 C1_MS_lin=0.434 C1_MS_rat=0.611
  z=2a (0.188fm) mu=1.280 L=+0.165 | d_num=-0.080 d_den_MS=+0.635 | C1_BMR=0.690 C1_MS_lin=0.285 C1_MS_rat=0.563
  z=3a (0.282fm) mu=1.280 L=+0.976 | d_num=+0.257 d_den_MS=+0.623 | C1_BMR=1.205 C1_MS_lin=0.634 C1_MS_rat=0.774
  z=4a (0.376fm) mu=1.280 L=+1.551 | d_num=+0.496 d_den_MS=+0.614 | C1_BMR=1.570 C1_MS_lin=0.882 C1_MS_rat=0.927
  z=6a (0.564fm) mu=1.280 L=+2.362 | d_num=+0.832 d_den_MS=+0.602 | C1_BMR=2.085 C1_MS_lin=1.231 C1_MS_rat=1.144

[2D] Fixed-z point-estimate separation c0(p,z)/nu = B_0(z)/p^2 + A_eff(z) across z=1a..8a:
     (Diagonal-weighted point estimates ONLY; full 48x48 covariance is not published, so no z-score is claimed)
  z=1a (0.094fm): B_0(z) = 0.6025 (diag_err=0.0431) | A_eff(z) = +0.0501 (diag_err=0.0184) | c2_diag=0.47/4
  z=2a (0.188fm): B_0(z) = 0.5573 (diag_err=0.0379) | A_eff(z) = +0.0303 (diag_err=0.0170) | c2_diag=0.24/4
  z=3a (0.282fm): B_0(z) = 0.5250 (diag_err=0.0354) | A_eff(z) = +0.0282 (diag_err=0.0156) | c2_diag=0.44/4
  z=4a (0.376fm): B_0(z) = 0.4796 (diag_err=0.0364) | A_eff(z) = +0.0195 (diag_err=0.0155) | c2_diag=0.50/4
  z=5a (0.470fm): B_0(z) = 0.4623 (diag_err=0.0422) | A_eff(z) = +0.0154 (diag_err=0.0173) | c2_diag=0.44/4
  z=6a (0.564fm): B_0(z) = 0.3999 (diag_err=0.0415) | A_eff(z) = +0.0020 (diag_err=0.0157) | c2_diag=0.89/4
  z=7a (0.658fm): B_0(z) = 0.3505 (diag_err=0.0432) | A_eff(z) = +0.0147 (diag_err=0.0172) | c2_diag=0.57/4
  z=8a (0.752fm): B_0(z) = 0.3305 (diag_err=0.0417) | A_eff(z) = -0.0005 (diag_err=0.0155) | c2_diag=1.64/4
  Central-value trend z=1a -> 8a: 0.6025 -> 0.3305 (-45.1%, strictly monotonic across all 8 z)
  Combined diagonal residual sum: chi2_diag/dof = 5.19/32 = 0.162 << 1 (confirms strong positive intra-ensemble correlation)

[2E] Global Moment Point Estimates from HadStruc Table V (mu_ref=2.0 GeV, <x_g>=0.420, <x^2 DeltaSigma>=0.050):
     (Diagonal-weighted fits; diag_err & chi2_diag/dof are NOT valid correlated significances)
  LO Method-I (const B0, z in [2a,7a]): <x^2 Dg>=+0.0202 (diag=0.0042), <x^4 Dg>=+0.00272 (diag=0.00063), c2_diag=39.24/33
  LO Free-B0(z)         (z in [2a,7a]): <x^2 Dg>=+0.0118 (diag=0.0045), <x^4 Dg>=+0.00084 (diag=0.00071), c2_diag=3.76/28 (c2_diag/dof=0.134 << 1)

  --- JAM-scale mu(z) + RG-evolved Free-B0(z), z in [1a, 4a] (N=24, diagonal weights) ---
    BMR_printed | <x^2 Dg>(4)=+0.0135 (diag=0.0041) [ +0.0% vs BMR] | <x^2 Dg>(10)=+0.0117 (0.0033) | <x^4 Dg>(4)=+0.00245 (0.00167) | c2_diag=5.66/18
    BMR_CFfixed | <x^2 Dg>(4)=+0.0156 (diag=0.0046) [+14.9% vs BMR] | <x^2 Dg>(10)=+0.0133 (0.0036) | <x^4 Dg>(4)=+0.00292 (0.00209) | c2_diag=4.88/18
    MSbar_lin   | <x^2 Dg>(4)=+0.0229 (diag=0.0064) [+68.8% vs BMR] | <x^2 Dg>(10)=+0.0191 (0.0051) | <x^4 Dg>(4)=+0.00548 (0.00334) | c2_diag=5.53/18
    MSbar_ratio | <x^2 Dg>(4)=+0.0193 (diag=0.0060) [+42.1% vs BMR] | <x^2 Dg>(10)=+0.0162 (0.0048) | <x^4 Dg>(4)=+0.00341 (0.00263) | c2_diag=4.49/18

  --- JAM-scale mu(z) + RG-evolved Free-B0(z), z in [2a, 6a] (N=30, diagonal weights) ---
    BMR_printed | <x^2 Dg>(4)=+0.0096 (diag=0.0026) [ +0.0% vs BMR] | <x^2 Dg>(10)=+0.0086 (0.0020) | <x^4 Dg>(4)=+0.00112 (0.00041) | c2_diag=3.42/23
    BMR_CFfixed | <x^2 Dg>(4)=+0.0115 (diag=0.0031) [+19.2% vs BMR] | <x^2 Dg>(10)=+0.0100 (0.0024) | <x^4 Dg>(4)=+0.00137 (0.00052) | c2_diag=3.02/23
    MSbar_lin   | <x^2 Dg>(4)=+0.0155 (diag=0.0043) [+60.7% vs BMR] | <x^2 Dg>(10)=+0.0132 (0.0035) | <x^4 Dg>(4)=+0.00196 (0.00074) | c2_diag=3.76/23
    MSbar_ratio | <x^2 Dg>(4)=+0.0141 (diag=0.0041) [+46.2% vs BMR] | <x^2 Dg>(10)=+0.0121 (0.0033) | <x^4 Dg>(4)=+0.00162 (0.00070) | c2_diag=2.91/23

  --- JAM-scale mu(z) + RG-evolved Free-B0(z), z in [2a, 7a] (N=36, diagonal weights) ---
    BMR_printed | <x^2 Dg>(4)=+0.0082 (diag=0.0022) [ +0.0% vs BMR] | <x^2 Dg>(10)=+0.0074 (0.0017) | <x^4 Dg>(4)=+0.00076 (0.00026) | c2_diag=5.24/28
    BMR_CFfixed | <x^2 Dg>(4)=+0.0098 (diag=0.0026) [+20.7% vs BMR] | <x^2 Dg>(10)=+0.0088 (0.0021) | <x^4 Dg>(4)=+0.00092 (0.00033) | c2_diag=4.78/28
    MSbar_lin   | <x^2 Dg>(4)=+0.0127 (diag=0.0037) [+56.3% vs BMR] | <x^2 Dg>(10)=+0.0111 (0.0029) | <x^4 Dg>(4)=+0.00122 (0.00045) | c2_diag=5.89/28
    MSbar_ratio | <x^2 Dg>(4)=+0.0120 (diag=0.0036) [+47.4% vs BMR] | <x^2 Dg>(10)=+0.0105 (0.0028) | <x^4 Dg>(4)=+0.00105 (0.00045) | c2_diag=4.54/28

[2F] Synthetic separable Toeplitz correlation sensitivity diagnostic (Corr = rho_z^|dz| * rho_p^|dip|):
     (DIAGNOSTIC ONLY -- illustrates error/chi2 sensitivity; true 48x48 HadStruc covariance is unavailable)
  rho_z=0.00, rho_p=0.00 | LO[2-7a] Free-B0: M2=0.0118(0.0045) c2= 3.76/28 (M-I c2=39.24/33) | MS_rat[2-6a]: M2=0.0141(0.0041) [+46.2% vs BMR, c2= 2.91/23]
  rho_z=0.50, rho_p=0.30 | LO[2-7a] Free-B0: M2=0.0118(0.0069) c2= 6.96/28 (M-I c2=24.66/33) | MS_rat[2-6a]: M2=0.0151(0.0062) [+51.8% vs BMR, c2= 4.98/23]
  rho_z=0.70, rho_p=0.50 | LO[2-7a] Free-B0: M2=0.0115(0.0077) c2=15.22/28 (M-I c2=30.73/33) | MS_rat[2-6a]: M2=0.0158(0.0069) [+58.8% vs BMR, c2=11.15/23]
  rho_z=0.85, rho_p=0.50 | LO[2-7a] Free-B0: M2=0.0102(0.0079) c2=30.90/28 (M-I c2=54.94/33) | MS_rat[2-6a]: M2=0.0160(0.0068) [+70.9% vs BMR, c2=22.62/23]

==============================================================================
MODULE 3: MODEL-INDEPENDENT CONVEX POSITIVITY BOUNDS (THEOREMS 1-3)
==============================================================================

[3A] Exact Ioffe-time monotonicity limit nu_mono (tan(nu) = -nu): nu_mono = 2.0287578

[3B] Theorem 1 verification (analytical Neyman-Pearson U_2(DG) vs LP & strong duality):
  DG=0.038: x_*=0.37994 | U2_ana=0.007946 vs U2_LP=0.007948 (rel=2.96e-04) | primal-dual=6.94e-18
  DG=0.060: x_*=0.34309 | U2_ana=0.010803 vs U2_LP=0.010806 (rel=3.07e-04) | primal-dual=1.04e-17
  DG=0.094: x_*=0.30582 | U2_ana=0.014357 vs U2_LP=0.014362 (rel=3.74e-04) | primal-dual=1.21e-17
  DG=0.156: x_*=0.26285 | U2_ana=0.019318 vs U2_LP=0.019326 (rel=4.16e-04) | primal-dual=3.47e-18
  DG=0.240: x_*=0.22594 | U2_ana=0.024291 vs U2_LP=0.024301 (rel=4.44e-04) | primal-dual=1.04e-17

[3C] Theorem 2 central-value sensitivity (WITHOUT uncertainties -- diagnostic reference only, mu^2=4 GeV^2):
  Soft (b=7.0)  | U2(0.038)=0.0059, U2(0.060)=0.0081, U2(0.094)=0.0106 | cen min DG_-: [M2_dc,2-6a]=0.0911, [M2_dc,1-4a]=0.2142, [M1_dc,2-6a]=0.0578, [M1_dc,1-4a]=0.1808, [M2_t0,2-6a]=0.1135
  Std  (b=5.5)  | U2(0.038)=0.0079, U2(0.060)=0.0108, U2(0.094)=0.0143 | cen min DG_-: [M2_dc,2-6a]=0.0307, [M2_dc,1-4a]=0.0948, [M1_dc,2-6a]=0.0000, [M1_dc,1-4a]=0.0614, [M2_t0,2-6a]=0.0531
  Hard (b=4.5)  | U2(0.038)=0.0102, U2(0.060)=0.0140, U2(0.094)=0.0187 | cen min DG_-: [M2_dc,2-6a]=0.0002, [M2_dc,1-4a]=0.0380, [M1_dc,2-6a]=0.0000, [M1_dc,1-4a]=0.0046, [M2_t0,2-6a]=0.0225
  Std +10% NLO  | U2(0.038)=0.0082, U2(0.060)=0.0112, U2(0.094)=0.0149 | cen min DG_-: [M2_dc,2-6a]=0.0257, [M2_dc,1-4a]=0.0840, [M1_dc,2-6a]=0.0000, [M1_dc,1-4a]=0.0506, [M2_t0,2-6a]=0.0480
  Rounded benchmark check (DG=0.060, M2=0.0141): Std g(x) -> 0.0312, Hard g(x) -> 0.0006 (unrounded 0.0602, 0.01407: 0.0307 / 0.0002)

[3D] Theorem 2 FULL uncertainty propagation (N=200,000 MC + linear Gaussian z-score for M2 - U2(DG) > 0):

  Unpolarized g(x) = Std  (b=5.5):
    M2(data_corr) + HS_rat[2-6a]  | DG=0.060(0.039) M2=0.0141(0.0041) | cen=0.0307 | z(M2-U2)=+0.52 | P(DG_->0)= 72.2% | 68%=[0.0000,0.0949] 95%LB=0.0000
    M2(data_corr) + HS_rat[1-4a]  | DG=0.060(0.039) M2=0.0193(0.0060) | cen=0.0948 | z(M2-U2)=+1.11 | P(DG_->0)= 88.5% | 68%=[0.0146,0.2080] 95%LB=0.0000
    M1(data_corr) + HS_rat[2-6a]  | DG=0.094(0.039) M2=0.0141(0.0041) | cen=0.0000 | z(M2-U2)=-0.05 | P(DG_->0)= 49.7% | 68%=[0.0000,0.0613] 95%LB=0.0000
    M1(data_corr) + HS_rat[1-4a]  | DG=0.094(0.039) M2=0.0193(0.0060) | cen=0.0614 | z(M2-U2)=+0.70 | P(DG_->0)= 77.3% | 68%=[0.0000,0.1736] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[2-6a]  | DG=0.038(0.039) M2=0.0141(0.0041) | cen=0.0531 | z(M2-U2)=+0.87 | P(DG_->0)= 83.9% | 68%=[0.0000,0.1173] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[1-4a]  | DG=0.038(0.039) M2=0.0193(0.0060) | cen=0.1171 | z(M2-U2)=+1.37 | P(DG_->0)= 93.6% | 68%=[0.0364,0.2294] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[2-6a]  | DG=0.105(0.040) M2=0.0141(0.0041) | cen=0.0000 | z(M2-U2)=-0.24 | P(DG_->0)= 42.3% | 68%=[0.0000,0.0500] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[1-4a]  | DG=0.105(0.040) M2=0.0193(0.0060) | cen=0.0499 | z(M2-U2)=+0.56 | P(DG_->0)= 72.8% | 68%=[0.0000,0.1623] 95%LB=0.0000

  Unpolarized g(x) = Hard (b=4.5):
    M2(data_corr) + HS_rat[2-6a]  | DG=0.060(0.039) M2=0.0141(0.0041) | cen=0.0002 | z(M2-U2)=+0.00 | P(DG_->0)= 51.9% | 68%=[0.0000,0.0507] 95%LB=0.0000
    M2(data_corr) + HS_rat[1-4a]  | DG=0.060(0.039) M2=0.0193(0.0060) | cen=0.0380 | z(M2-U2)=+0.61 | P(DG_->0)= 75.1% | 68%=[0.0000,0.1084] 95%LB=0.0000
    M1(data_corr) + HS_rat[2-6a]  | DG=0.094(0.039) M2=0.0141(0.0041) | cen=0.0000 | z(M2-U2)=-0.72 | P(DG_->0)= 25.6% | 68%=[0.0000,0.0168] 95%LB=0.0000
    M1(data_corr) + HS_rat[1-4a]  | DG=0.094(0.039) M2=0.0193(0.0060) | cen=0.0046 | z(M2-U2)=+0.07 | P(DG_->0)= 54.8% | 68%=[0.0000,0.0749] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[2-6a]  | DG=0.038(0.039) M2=0.0141(0.0041) | cen=0.0225 | z(M2-U2)=+0.45 | P(DG_->0)= 69.8% | 68%=[0.0000,0.0728] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[1-4a]  | DG=0.038(0.039) M2=0.0193(0.0060) | cen=0.0603 | z(M2-U2)=+0.94 | P(DG_->0)= 85.5% | 68%=[0.0034,0.1306] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[2-6a]  | DG=0.105(0.040) M2=0.0141(0.0041) | cen=0.0000 | z(M2-U2)=-0.96 | P(DG_->0)= 19.0% | 68%=[0.0000,0.0061] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[1-4a]  | DG=0.105(0.040) M2=0.0193(0.0060) | cen=0.0000 | z(M2-U2)=-0.11 | P(DG_->0)= 47.3% | 68%=[0.0000,0.0636] 95%LB=0.0000

  Unpolarized g(x) = Soft (b=7.0):
    M2(data_corr) + HS_rat[2-6a]  | DG=0.060(0.039) M2=0.0141(0.0041) | cen=0.0911 | z(M2-U2)=+1.12 | P(DG_->0)= 88.8% | 68%=[0.0149,0.1940] 95%LB=0.0000
    M2(data_corr) + HS_rat[1-4a]  | DG=0.060(0.039) M2=0.0193(0.0060) | cen=0.2142 | z(M2-U2)=+1.62 | P(DG_->0)= 95.5% | 68%=[0.0713,0.4427] 95%LB=0.0048
    M1(data_corr) + HS_rat[2-6a]  | DG=0.094(0.039) M2=0.0141(0.0041) | cen=0.0578 | z(M2-U2)=+0.70 | P(DG_->0)= 77.3% | 68%=[0.0000,0.1598] 95%LB=0.0000
    M1(data_corr) + HS_rat[1-4a]  | DG=0.094(0.039) M2=0.0193(0.0060) | cen=0.1808 | z(M2-U2)=+1.31 | P(DG_->0)= 91.4% | 68%=[0.0397,0.4125] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[2-6a]  | DG=0.038(0.039) M2=0.0141(0.0041) | cen=0.1135 | z(M2-U2)=+1.38 | P(DG_->0)= 93.9% | 68%=[0.0371,0.2163] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[1-4a]  | DG=0.038(0.039) M2=0.0193(0.0060) | cen=0.2365 | z(M2-U2)=+1.82 | P(DG_->0)= 97.5% | 68%=[0.0944,0.4671] 95%LB=0.0267
    M1(t0_iter)   + HS_rat[2-6a]  | DG=0.105(0.040) M2=0.0141(0.0041) | cen=0.0462 | z(M2-U2)=+0.55 | P(DG_->0)= 72.2% | 68%=[0.0000,0.1489] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[1-4a]  | DG=0.105(0.040) M2=0.0193(0.0060) | cen=0.1693 | z(M2-U2)=+1.20 | P(DG_->0)= 89.2% | 68%=[0.0268,0.4002] 95%LB=0.0000

  Unpolarized g(x) = Std +10% NLO:
    M2(data_corr) + HS_rat[2-6a]  | DG=0.060(0.039) M2=0.0141(0.0041) | cen=0.0257 | z(M2-U2)=+0.45 | P(DG_->0)= 69.5% | 68%=[0.0000,0.0865] 95%LB=0.0000
    M2(data_corr) + HS_rat[1-4a]  | DG=0.060(0.039) M2=0.0193(0.0060) | cen=0.0840 | z(M2-U2)=+1.05 | P(DG_->0)= 87.0% | 68%=[0.0087,0.1851] 95%LB=0.0000
    M1(data_corr) + HS_rat[2-6a]  | DG=0.094(0.039) M2=0.0141(0.0041) | cen=0.0000 | z(M2-U2)=-0.14 | P(DG_->0)= 46.2% | 68%=[0.0000,0.0528] 95%LB=0.0000
    M1(data_corr) + HS_rat[1-4a]  | DG=0.094(0.039) M2=0.0193(0.0060) | cen=0.0506 | z(M2-U2)=+0.62 | P(DG_->0)= 74.6% | 68%=[0.0000,0.1519] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[2-6a]  | DG=0.038(0.039) M2=0.0141(0.0041) | cen=0.0480 | z(M2-U2)=+0.82 | P(DG_->0)= 82.4% | 68%=[0.0000,0.1088] 95%LB=0.0000
    M2(t0_iter)   + HS_rat[1-4a]  | DG=0.038(0.039) M2=0.0193(0.0060) | cen=0.1063 | z(M2-U2)=+1.31 | P(DG_->0)= 92.9% | 68%=[0.0316,0.2078] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[2-6a]  | DG=0.105(0.040) M2=0.0141(0.0041) | cen=0.0000 | z(M2-U2)=-0.34 | P(DG_->0)= 38.4% | 68%=[0.0000,0.0418] 95%LB=0.0000
    M1(t0_iter)   + HS_rat[1-4a]  | DG=0.105(0.040) M2=0.0193(0.0060) | cen=0.0391 | z(M2-U2)=+0.47 | P(DG_->0)= 69.5% | 68%=[0.0000,0.1397] 95%LB=0.0000

[3E] Theorem 2 x-localization counterexample (g_std, DG=0.060, M2=0.0141):
     Forbidding ALL negative helicity on [0, x_loc) -- negative helicity allowed ONLY on [x_loc, 1]:
  Dg(x) >= 0 on [0, 0.00), neg allowed ONLY on [0.00, 1]: FEASIBLE (min DG_- = 0.0312)
  Dg(x) >= 0 on [0, 0.05), neg allowed ONLY on [0.05, 1]: FEASIBLE (min DG_- = 0.0321)
  Dg(x) >= 0 on [0, 0.10), neg allowed ONLY on [0.10, 1]: FEASIBLE (min DG_- = 0.0349)
  Dg(x) >= 0 on [0, 0.15), neg allowed ONLY on [0.15, 1]: FEASIBLE (min DG_- = 0.0420)
  Dg(x) >= 0 on [0, 0.20), neg allowed ONLY on [0.20, 1]: FEASIBLE (min DG_- = 0.0625)
  Dg(x) >= 0 on [0, 0.25), neg allowed ONLY on [0.25, 1]: INFEASIBLE

[3F] Theorem 3: Exact Negative-Large-x Exclusion Ceilings M2_neg(x0) & M4_neg(x0) (mu^2=4 GeV^2):
  x0=0.05 | M2_neg = [0.0035, 0.0029, 0.0023] | M4_neg = [0.000004, 0.000003, 0.000003]
  x0=0.10 | M2_neg = [0.0108, 0.0097, 0.0085] | M4_neg = [0.000048, 0.000045, 0.000041]
  x0=0.15 | M2_neg = [0.0184, 0.0176, 0.0164] | M4_neg = [0.000169, 0.000172, 0.000169]
  x0=0.20 | M2_neg = [0.0252, 0.0255, 0.0250] | M4_neg = [0.000378, 0.000414, 0.000437]
  x0=0.25 | M2_neg = [0.0307, 0.0326, 0.0335] | M4_neg = [0.000656, 0.000772, 0.000868]
  x0=0.30 | M2_neg = [0.0349, 0.0385, 0.0413] | M4_neg = [0.000968, 0.001220, 0.001454]
  x0=0.40 | M2_neg = [0.0399, 0.0470, 0.0539] | M4_neg = [0.001561, 0.002233, 0.002972]

[3G] Exact Joint (Delta G, M2, M4) Convex LP Envelopes for Large-x Truncated Helicity Delta G_{[x0,1]} (g_std, mu^2=4 GeV^2):
  Scenario: CLQCD pub (0.156) + HS MSbar_ratio (0.0141, 0.00162)
    x0=0.10 | (DG,M2) non-neg: [0.0843, 0.1560] | (DG,M2,M4) non-neg: [0.1272, 0.1560]
    x0=0.20 | (DG,M2) non-neg: [0.0585, 0.1560] | (DG,M2,M4) non-neg: [0.0988, 0.1560]
    x0=0.30 | (DG,M2) non-neg: [0.0197, 0.0994] | (DG,M2,M4) non-neg: [0.0309, 0.0872]
    x0=0.50 | (DG,M2) non-neg: [0.0000, 0.0076] | (DG,M2,M4) non-neg: [0.0000, 0.0065]
  Scenario: BDSSV24   (0.240) + HS MSbar_ratio (0.0141, 0.00162)
    x0=0.10 | (DG,M2) non-neg: [0.0768, 0.2400] | (DG,M2,M4) non-neg: [0.1114, 0.2400]
    x0=0.20 | (DG,M2) non-neg: [0.0357, 0.2343] | (DG,M2,M4) non-neg: [0.0457, 0.2075]
    x0=0.30 | (DG,M2) non-neg: [0.0009, 0.0994] | (DG,M2,M4) non-neg: [0.0092, 0.0892]
    x0=0.50 | (DG,M2) non-neg: [0.0000, 0.0076] | (DG,M2,M4) non-neg: [0.0000, 0.0076]

[3H] Quantitative 3-sigma / 5-sigma Future Physical-Point Continuum Lattice Precision Targets (mu^2=4 GeV^2):
  Exclude Dg<=0 on [0.10,1] | via M2 (3sig): <= 0.0018                   | via M4 (3sig): <= 0.00052     | via M4 (5sig): <= 0.00031
  Exclude Dg<=0 on [0.15,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00048     | via M4 (5sig): <= 0.00029
  Exclude Dg<=0 on [0.20,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00040     | via M4 (5sig): <= 0.00024
  Exclude Dg<=0 on [0.25,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00028     | via M4 (5sig): <= 0.00017
  Exclude Dg<=0 on [0.30,1] | via M2 (3sig): impossible (M2_ref <= ceil) | via M4 (3sig): <= 0.00013     | via M4 (5sig): <= 0.00008

ALL ASSERTIONS PASSED. Runtime: 2.94 s.
```

## Sources

Every source below was directly downloaded and inspected:

1. **G. D'Agostini**, *On the use of the covariance matrix to fit correlated data*, Nucl. Instrum. Meth. A **346**, 306–311 (1994), DOI: [10.1016/0168-9002(94)90719-6](https://doi.org/10.1016/0168-9002(94)90719-6).
2. **R. D. Ball, L. Del Debbio, S. Forte, A. Guffanti, J. I. Latorre, J. Rojo, M. Ubiali (NNPDF Collaboration)**, *Fitting Parton Distribution Data with Multiplicative Normalization Uncertainties*, JHEP **05** (2010) 075, DOI: [10.1007/JHEP05(2010)075](https://doi.org/10.1007/JHEP05(2010)075), [https://arxiv.org/abs/0912.2276](https://arxiv.org/abs/0912.2276) ($t_0$ iterative covariance prescription).
3. **Ian Balitsky, Wayne Morris, Anatoly Radyushkin**, *Polarized Gluon Pseudodistributions at Short Distances*, JHEP **02** (2022) 193, DOI: [10.1007/JHEP02(2022)193](https://doi.org/10.1007/JHEP02(2022)193), [https://arxiv.org/abs/2112.02011](https://arxiv.org/abs/2112.02011) (Section "Building reduced Ioffe-time pseudodistribution", JHEP Eq. (4.11)).
4. **Colin Egerer, Bálint Joó, Joseph Karpie, Nikhil Karthik et al. (HadStruc Collaboration)**, *Towards the determination of the gluon helicity distribution in the nucleon from lattice quantum chromodynamics*, Phys. Rev. D **106**, 094511 (2022), DOI: [10.1103/PhysRevD.106.094511](https://doi.org/10.1103/PhysRevD.106.094511), [https://arxiv.org/abs/2207.08733](https://arxiv.org/abs/2207.08733) (Sections II, IV.A–IV.B, V, Appendix C Table V, Appendix D, Table III).
5. **Tanjib Khan, Tianbo Liu, Raza Sabbir Sufian**, *Gluon helicity distribution in the nucleon from lattice QCD and machine learning*, [https://arxiv.org/abs/2211.15587](https://arxiv.org/abs/2211.15587).
6. **J. Karpie, R. M. Whitehill, W. Melnitchouk, C. Monahan et al. (JAM & HadStruc Collaborations)**, *Gluon helicity from global analysis of experimental data and lattice QCD Ioffe time distributions*, [https://arxiv.org/abs/2310.18179](https://arxiv.org/abs/2310.18179) (Section "Lattice QCD data").
7. **N. T. Hunt-Smith, C. Cocuzza, W. Melnitchouk, N. Sato et al. (JAM Collaboration)**, *On the resolution of the sign of gluon polarization in the proton*, [https://arxiv.org/abs/2403.08117](https://arxiv.org/abs/2403.08117).
8. **Zhuoyi Pang, Fei Yao, Jian-Hui Zhang**, *Total Gluon Helicity from Lattice without Effective Theory Matching*, [https://arxiv.org/abs/2404.00693](https://arxiv.org/abs/2404.00693).
9. **Talal Ahmed Chowdhury, Taku Izubuchi, Methun Kamruzzaman, Nikhil Karthik et al.**, *Polarized and unpolarized gluon PDFs: generative machine learning applications for lattice QCD matrix elements at short distance and large momentum*, Phys. Rev. D **111**, 074509 (2025), DOI: [10.1103/PhysRevD.111.074509](https://doi.org/10.1103/PhysRevD.111.074509), [https://arxiv.org/abs/2409.17234](https://arxiv.org/abs/2409.17234).
10. **C. Cocuzza, N. T. Hunt-Smith, W. Melnitchouk, N. Sato, A. W. Thomas (JAM Collaboration)**, *Global QCD analysis of spin PDFs in the proton with high-$x$ and lattice constraints*, Phys. Rev. D **112**, 114017 (2025), [https://arxiv.org/abs/2506.13616](https://arxiv.org/abs/2506.13616) (Table III and discussion of private 48-point lattice covariance eigenspace; verified also via public repo [https://github.com/QCDHUB/JAMpol25](https://github.com/QCDHUB/JAMpol25)).
11. **Chen Chen, Chunhua Zeng, Hongxin Dong, Liuming Liu et al. (CLQCD/LPC Collaboration)**, *Unpolarized gluon PDF of the nucleon from lattice QCD at physical point in the continuum limit*, [https://arxiv.org/abs/2510.26425](https://arxiv.org/abs/2510.26425).
12. **Dian-Jun Zhao, Long Chen, Hongxin Dong, Xiangdong Ji et al. (CLQCD Collaboration)**, *Total Gluon Helicity Contribution to the Proton Spin from Lattice QCD*, [https://arxiv.org/abs/2512.24315](https://arxiv.org/abs/2512.24315) (Main text Eqs. (1)–(15), Fig. 3; Supplemental Material Section A, Eq. (50), Table III).
13. **C. Alexandrou, M. Arratia, E. C. Aschenauer, A. Avkhadiev et al.**, *Precision QCD with the Electron-Ion Collider*, [https://arxiv.org/abs/2604.04765](https://arxiv.org/abs/2604.04765).
14. **Emanuele R. Nocera**, *Global analyses of helicity-dependent parton distribution functions*, [https://arxiv.org/abs/2607.24613](https://arxiv.org/abs/2607.24613) (`tables/tab_moments.tex`).
15. **Christopher Monahan, Tobias Neumann**, *Unpolarized quasi- and pseudo-distributions at one loop: gluon correlator decomposition, matching, and the region $|x|>1$*, [https://arxiv.org/abs/2609.40205](https://arxiv.org/abs/2609.40205) (Eqs. (113) and (128)).
16. **Shiyi Zhong (CUHK-Shenzhen)**, *Gluon Helicity Distribution of the Nucleon from Lattice QCD in Continuum Limit*, Sixth Chinese Lattice QCD Workshop (8–11 October 2026), [https://indico.itp.ac.cn/event/437/contributions/2810/](https://indico.itp.ac.cn/event/437/contributions/2810/).
17. **Alex NieMiera, Kai Ebira, William Good, Huey-Wen Lin**, *Towards Systematic Control of the Nucleon Gluon PDF with the Pseudo-PDF Method*, [https://arxiv.org/abs/2610.31597](https://arxiv.org/abs/2610.31597).
18. **William Good, Huey-Wen Lin**, *Review of Pion and Nucleon Gluon Parton Distribution Functions from Lattice QCD*, Particles **2026**, 9, 104, DOI: [10.3390/particles9040104](https://doi.org/10.3390/particles9040104), [https://arxiv.org/abs/2611.26443](https://arxiv.org/abs/2611.26443).
19. **Yao Ji, Jakob Schoenleber, Raza Sabbir Sufian, Sergey Syritsyn**, *One-loop leading-twist matching kernel for quasi and pseudo gluon GPDs for arbitrary Lorentz indices*, [https://arxiv.org/abs/2612.22533](https://arxiv.org/abs/2612.22533).
20. **Zhi-Fu Deng, Zhuoyi Pang, Wen-Jie Song, Jia-Lu Zhang, Jian-Hui Zhang**, *A Unified Operator Analysis for Gluon Distributions in LaMET with Renormalization-Group Improvement*, [https://arxiv.org/abs/2612.35078](https://arxiv.org/abs/2612.35078).
21. **Christopher J. Monahan, Tobias Neumann**, *One-loop matching of polarized quasi- and pseudo-distributions: gluon correlator decomposition and the $\gamma_5/\varepsilon$ scheme*, [https://arxiv.org/abs/2612.35849](https://arxiv.org/abs/2612.35849) (Eqs. (39), (41), (47)–(51)).

## Comparison with known results

- **Earlier submissions:** GitHub issue `#15205` on `OpenRSI-Foundation/physics-commons` is the prior version of this submission (with no other independent submissions for PC-9355). The present revision resolves all three reviewer comments from `#15205` (strictly like-for-like covariance comparisons and d'Agostini/Peelle bias audit on CLQCD, withdrawal of uncorrelated HadStruc significances and `'proves'` language, and full uncertainty propagation plus non-localization requalification for Theorem 2).
- **Comparison with CLQCD (`arXiv:2512.24315`):** Zhao et al. reported $\Delta G^{\overline{\mathrm{MS}}}(10\text{ GeV}^2) = 0.231(17)_{\mathrm{stat}}(44)_{\mathrm{sys}}$ using the parity-violating Eq. (15) ansatz (`M0`) with a single higher-twist parameter $c_{\mathrm{h.t.}}$. Measured **strictly like-for-like** within each covariance treatment of Table III:
  - Under `tot_diag`, `M0` gives $0.2219(185)$ ($\chi^2/\mathrm{dof}=27.75/21$), parity-only `M1` shifts this by $-0.0670$ to $0.1549(330)$ ($24.35/21$), and adding Coulomb-gauge boost-breaking splitting (`M2`) shifts `M0` by $-0.1019$ to $0.1201(341)$ ($7.20/20$, $p=0.996$, $4.14\sigma$ splitting).
  - Under data-based shared-$Z$ covariance (`data_corr`), `M0` gives $0.2088(188)$ ($44.62/21$, $p=0.0019$)—not the published $0.231$—and parity-only `M1` ($0.1555(457)$, $45.61/21$, $p=0.0014$, like-for-like shift $-0.0533$) is **not a good fit** (fitting no better than `M0`). Adding boost-breaking splitting (`M2`) is required to obtain a good fit ($12.57/20$, $p=0.895$, $\Delta\chi^2=33.04$, $5.75\sigma$), giving $0.1153(462)$ (like-for-like shift $-0.0935$ vs. `M0`) and an $\mathcal{O}(a^2)$ AICc average of $0.1134(494)$.
  - Avoiding d'Agostini/Peelle multiplicative bias via the iterative fitted-value $t_0$ shared-$Z$ covariance (`t0_iter`) moves `M0` to $0.2382(195)$ ($51.76/21$, $p=0.0002$), `M1` to $0.1693(466)$ ($52.71/21$, $p=0.0002$, still a poor fit, like-for-like shift $-0.0689$), and `M2` to **$0.0884(463)$** ($12.71/20$, $p=0.889$, $\Delta\chi^2=40.00$, $5.99\sigma$, like-for-like shift $-0.1498$ vs. `M0`, $\mathcal{O}(a^2)$ AICc average $0.0881(492)$)—independently corroborated by exact nonlinear bare-data $Z_e$ profiling (`nuis_bare`: `M0` $=0.2354(195)$, `M1` $=0.1707(414)$, `M2` $=0.0900(450)$, AICc $0.0894(474)$). Omitted 3-loop quark-singlet mixing adds an estimated $\approx -0.025$ shift.
- **Comparison with HadStruc (`arXiv:2207.08733`), Monahan & Neumann (`arXiv:2612.35849`), and JAMpol25 (`arXiv:2506.13616`):**
  - HadStruc (`arXiv:2207.08733`, Table III) reported LO Method-I fits with $a_0 = 0.051(13)$ (Fit-1) and $0.061(14)$ (Fit-2, implying $\langle x^2\Delta g\rangle \approx 0.022\text{--}0.026$). Our fixed-$z$ diagonal-weighted point estimates exhibit a strictly monotonic $-45.1\%$ central-value drop in $B_0(z)$ from $0.6025$ ($z=1a$) to $0.3305$ ($z=8a$), and freeing $B_0(z)$ shifts the central LO estimate of $\langle x^2\Delta g\rangle$ on $[2a,7a]$ downward from $0.0202$ to $0.0118$; however, because the full $48\times 48$ intra-ensemble covariance matrix is not publicly available and $\chi^2_{\mathrm{diag}}/\mathrm{dof} = 3.76/28 = 0.134 \ll 1$ demonstrates strong positive point-to-point correlations, no uncorrelated statistical significance is claimed for these shifts.
  - Monahan & Neumann (`arXiv:2612.35849`, Section "Ratio-normalized matching and lattice determinations") gave an illustrative multiplicative rescaling $F$ (Eq. (51)) at $z=1a\text{--}3a$. Our analysis extends Eq. (51) by performing the first full 48-point moment/RG-resummed reanalysis of HadStruc Table V, separating numerator ($\delta_{\mathrm{num}}=-11\%$) vs. unpolarized-denominator ($\delta_{\mathrm{den}}=+46\text{--}64\%$) convergence, comparing linearized vs. unexpanded-ratio matching, and including quark-singlet $\Delta\mathcal{I}_S$ mixing—finding a $+42.1\%$ to $+68.8\%$ upward central-value shift in $\langle x^2\Delta g\rangle(4\text{ GeV}^2)$ relative to BMR Eq. (4.11) used in JAM+HadStruc (`arXiv:2310.18179`) and JAMpol25 (`arXiv:2506.13616`), which remains $+46\text{--}71\%$ across synthetic Toeplitz correlation sensitivity checks.
- **Comparison with Global Polarized Fits (`arXiv:2506.13616`, `arXiv:2607.24613` Table 4):**
  - At $\mu^2 = 10\text{ GeV}^2$, JAMpol25 finds $\int_{0.005}^{0.76}dx\,\Delta g = 0.44(14)$, lying $1.41\sigma$ above CLQCD's published `M0` ($0.231(47)$), $2.20\sigma$ above our `data_corr` $\mathcal{O}(a^2)$ continuum average ($0.113(49)$), and $2.37\sigma$ above our bias-free `t0_iter` / `nuis_bare` averages ($0.088(49)$ / $0.089(47)$). At $\mu^2 = 100\text{ GeV}^2$, our 2-loop evolved `M2` / AICc continuum $\Delta G = 0.203\text{--}0.241$ (`t0_iter` through `data_corr`, uncertainty $\pm 0.067\text{--}0.071$) lies below BDSSV24 ($0.47(7)$) and JAMpol25 ($0.73(26)$), and is consistent with NNPDFpol2.0 ($0.29(68)$). While updating HadStruc's matching from BMR to one-loop $\overline{\mathrm{MS}}$ moves HadStruc's central $M_2$ upward toward or above the Theorem 1 ceiling $\mathcal{U}_2(\Delta G)$ for symmetry-corrected CLQCD central values, full uncertainty propagation (including $g(x)$ shape sensitivity and HadStruc's omitted correlations) shows that **current lattice precision does not statistically force $\Delta G_- > 0$** (all standard/hard $g(x)$ scenarios lie within $\le 1.37\sigma$ with 95% lower bound $0$), nor does Theorem 2 localize negative helicity to small $x$; resolving this test decisively awaits physical-point, multi-spacing lattice measurements with published covariance matrices.
