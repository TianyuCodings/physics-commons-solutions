# PC-8941: Static critical scaling with massless up and down quarks and a physical strange quark

# Quantitative Constraints on Static Chiral Critical Scaling in $(2+1)$-Flavor QCD (PC-8941)

## Result

We establish four quantitative theoretical and statistical constraints on the static universality class of the continuum, infinite-volume chiral phase transition in $(2+1)$-flavor QCD at $\mu=0$ (massless $u, d$ quarks and physical $m_s$), directly anchored to the published 6-loop massive zero-momentum (MZM) and 5-loop $3d$-$\overline{\mathrm{MS}}$ perturbative series (`hep-ph/0307036`, `1309.5446`), conformal bootstrap spectra (`1407.6195`, `2209.02837`), precision 3D $O(4)$ Monte Carlo exponents (`1108.0491`, `2112.03783`), Widom-Griffiths magnetic equations of state and finite-size scaling functions (`2304.01710`, `2610.10350`), and published lattice QCD datasets (`1903.04801`, `2105.09842`, `2403.09390`, `2602.23118`, `2609.36010`):

1. **Perturbative RG non-Borel-summability, Padé-Borel pole obstruction, and unitarity audit of the putative 3D $U(2)_L\times U(2)_R/U(2)_V$ fixed point (plus Eq. (A1) erratum of `1309.5446`):**
   - Across a 45-point conformal-Borel resummation grid ($b\in\{2,3,4,5,6,8,10,12,15\}$, $\alpha\in\{-1,0,1,2,3\}$) of the 6-loop MZM $\beta$-functions, **100% (45/45)** of converged roots lie strictly **outside** the instanton Borel-summability domain $2u + v \ge 0$, at median $(u^*, v^*) = (-3.338, 5.301)$ with $u^* + v^*/2 = -0.685$ (range $[-1.034, -0.544]$). Consequently, the rank-2 instanton ($\Phi\propto\mathbb{I}_2$) places an unmapped positive-real-axis singularity at $t_+ = 17.55$ (range $[11.64, 22.12]$), mapped inside the conformal unit disk to $Y(t_+) = 0.3286$ (range $[0.2698, 0.3676]$), accompanied by $4352\times$ term cancellation at 6 loops in $\eta_t$ ($2439.28$ vs. $-0.5605$).
   - **55.6% (25/45)** of 6-loop MZM and **97.8% (44/45)** of 5-loop MZM approximants yield **complex-conjugate stability-matrix eigenvalues** $\omega_\pm$ ($|\mathrm{Im}\,\omega| = 0.609$ median at 6 loops), which are prohibited in a reflection-positive (unitary) 3D CFT such as thermal $\mu=0$ QCD. Independent Padé-Borel resummation (validated as pole-free on $O(8)$, $u^*=1.305$) yields **0/15 pole-free stable fixed points** in 6-loop MZM (12/15 obstructed by explicit positive-real-axis poles at $(-3.448, 5.296)$; `[3/3]` at $b=2$ yields an unstable saddle).
   - In 5-loop $3d$-$\overline{\mathrm{MS}}$, the conformal-Borel root straddles the Borel boundary ($u^*+v^*/2 = +0.032$, range $[-0.240, +0.114]$, 24.4% outside at 5 loops and 45.8% at 4 loops), with 15.6% (5 loops) and 75.0% (4 loops) complex stability eigenvalues; Padé-Borel `[3/2]` finds a pole-free, real-eigenvalue fixed point inside the Borel cone at $(-0.466, 1.154)$ ($u^*+v^*/2 = +0.111$, $\eta_{[2/1],[1/2]} = 0.137\text{--}0.157$, $\nu_{[3/2]} = 0.830$), while `[4/1]` and `[2/3]` find no $v>0$ fixed point and `[2/2]` has positive poles.
   - We also identify a typographical sign error in Eq. (A1) of Pelissetto & Vicari (`1309.5446`): the $u v^4$ coefficient is printed as $+0.000956991$ (yielding $\eta = -2.7791$ at the benchmark MZM root), whereas $-0.000956991$ restores $\eta = +0.1082$ (median $0.1181$, IQR $[0.1169, 0.1198]$, matching `1309.5446` Eq. (21): $\eta = 0.12(1)$).

2. **Conformal-bootstrap and RG $U_A(1)$-breaking crossover exponents and lattice falsification criterion:**
   - Identifying $\det\Phi + \det\Phi^\dagger = \frac{1}{2}(\phi_1^2-\phi_2^2) = O^{(4)}_{11}$ with the $ST$ representation of $O(4)\times O(2)$ (`hep-ph/0307036` App. A, `cond-mat/0408130` App. C), the Nakayama-Ohtsuki bootstrap spectrum (`1407.6195` Table IV, confirmed by `2209.02837`) gives $y_{U_A(1)} = 3 - \Delta_{ST} = 2.170(30)$, refining the thermal crossover exponent from the rough estimate $\phi \approx 1.3$ (`1309.5446`) to
     $$\phi_{U_A(1)} = \frac{3-\Delta_{ST}}{3-\Delta_{SS}} = 1.486(64) \quad [\text{MZM: } 1.46(18),\; \overline{\mathrm{MS}}\text{: } 1.52(30)],$$
     and yielding a $\nu$-independent quark-mass crossover exponent with $1.4\%$ uncertainty:
     $$\psi_{U_A(1)} \equiv \frac{y_{U_A(1)}}{y_h} = \frac{3-\Delta_{ST}}{3-\Delta_\phi} = 0.8879(125), \qquad \frac{1}{\psi_{U_A(1)}} = 1.126(16).$$
   - Via the restored-phase chiral Ward identity, the renormalization-group-invariant susceptibility ratio $R_A(T) \equiv (\chi_\pi - \chi_\delta)/\chi_\pi = \chi_{\rm disc}/(\chi_{\rm conn}+\chi_{\rm disc})$ grows toward $T_c^0$ as $R_A(t) \sim R_A(T_{\rm ref})(t_{\rm ref}/t)^{\phi_{U_A(1)}}$, forcing crossover from any putative $U(2)\times U(2)$ regime to 3D $O(4)$ (or first order) below $H_{\rm cross} = (z_0 t_{\rm ref})^{\Delta} R_A(T_{\rm ref})^{1/\psi_{U_A(1)}}$. Opening even a pre-asymptotic $U(2)\times U(2)$ window at $H \in [1/240, 1/160]$ requires $R_A(153\,\mathrm{MeV}) \lesssim 0.03\text{--}0.10$; conversely, any nonzero $R_A(T_c^0) > 0$ excludes $U(2)\times U(2)$ as the asymptotic infrared class.

3. **Unified multi-dataset statistical discrimination and $H^3$ regular-term bias audit on published lattice QCD data:**
   - On the infinite-volume extrapolated improved order parameter $M_0(T,H)$ (`2602.23118` Table I, $N_\tau=8$ HISQ, $H=1/27,1/40,1/80$), pure leading Widom-Griffiths fits fail for every universality class ($\chi^2/6 \ge 29.22$, $p \le 10^{-4}$), and omitting the leading nonvanishing regular term $r_{H^3} H^3$ shifts the profile-likelihood $1/\delta$ upward by **$+0.0275$** (from $0.1921 \pm 0.0210$ to $0.2196 \pm 0.0225$ under $O(2)$ WG)—a false-positive systematic bias **exceeding the entire $0.0187$ separation** between 3D $O(4)$ ($1/\delta = 0.2088$) and 3D $U(2)\times U(2)$ bootstrap ($1/\delta = 0.2275$).
   - Including $r_{H^3} H^3$ ($+6.22\%$ at $H=1/27$, falling to $+0.32\%$ at $H=1/80$) shifts $T_c^{N_\tau=8}$ to $144.4\text{--}144.6$ MeV (matching `2609.36010`'s $144.4(4)$ MeV) and $z_0 \approx 1.54$ (matching `2508.19337`'s $1.52$), rejects 3D $Z(2)$ at $>3.4\sigma$ ($\chi^2/5 = 21.84$, $p = 0.0006$), while leaving $O(4)$ ($\chi^2/5 = 7.41\text{--}7.95$), $U(2)\times U(2)$ ($\chi^2/5 = 9.61\text{--}9.84$), and $O(2)$ ($\chi^2/5 = 13.94$, or $9.20$ with corrections to scaling) statistically unresolved. Joint fits to `2403.09390` Table III ($H\le 1/40$ with $\mathcal{O}(H)$ regular terms: $\chi^2/2 \in [1.09, 2.07]$ across all classes) and `2105.09842` Table 3 (twisted-mass Wilson: $\chi^2/8 \in [15.14, 16.96]$ for $O(4), O(2), U(2)\times U(2)$) confirm that published lattice datasets cannot yet separate continuum $O(4)$ from $U(2)\times U(2)$.

4. **Staggered $O(4)\to O(2)$ taste-breaking RG crossover law, FSS amplification on $M$, and $3\sigma/5\sigma$ Fisher thresholds:**
   - Combining Hasenbusch (`2112.03783`) and Hasenbusch-Vicari (`1108.0491`, $Y_{2,O(4)} = 1.8145(5)$), the staggered spin-2 taste-breaking perturbation $Q_{2,\rm stag}$ breaking $O(4)\to O(2)$ has RG crossover exponents
     $$\phi_{\rm taste} = \nu_{O(4)} Y_{2,O(4)} = 1.35755(52), \qquad \psi_{\rm taste} = \frac{Y_{2,O(4)}}{y_{h,O(4)}} = 0.73110(20).$$
   - Calibrated to HotQCD HISQ RMS pion splittings (`1903.04801`: $M_{\rm RMS} = 400, 300, 200$ MeV at $N_\tau = 6, 8, 12$; empirical $\Delta M^2 \propto N_\tau^{-2.72}$), the dimensionless taste-crossover parameter $\Xi_{\rm taste}(N_\tau, H) = [\Delta M^2(N_\tau)/M_{\pi,\rm phys}^2](H_{\rm phys}/H)^{\psi_{\rm taste}}$ grows by **$4.94\times$** when $H$ decreases from $1/27$ to $1/240$ at fixed $N_\tau$ ($\Xi_{\rm taste} = 3.94 \to 19.45$ on $N_\tau=8$; $\Xi_{\rm taste} = 4.39$ at $N_\tau=12, H=1/160$). Direct staggered HISQ scaling in the uncontaminated $O(4)$ regime ($\Xi_{\rm taste} \lesssim 0.3$) at $H = 1/160$ requires $N_\tau \ge 32$ (empirical $\alpha_s^2 a^2$) to $48$ (asymptotic $a^2$), absent chiral fermions or explicit $u_{\rm taste}$-crossover fits.
   - Differentiating $M = M_\ell - H\chi_\ell$ amplifies the leading `2610.10350` finite-size correction on $M_\ell$ by $1 + 2/(1-1/\delta) = 3.5291\times$, giving $\delta M/M = -0.0157\,z_{L,b}^{4.962}$ (agreeing with `2602.23118` Table I's $-0.0202(35)$ at $H=1/80$ within $1.29\sigma$) and requiring $L = N_\sigma/N_\tau \ge 1.74\,H^{-0.4029}$ ($L \ge 13.5$ at $H=1/160$, $15.8$ at $1/240$) for $|\delta M_{\rm FSS}/M| \le 0.1\%$.
   - Single-temperature three-mass intersection $B_{12}=B_{23}$ at $1/H = (80, 160, 240)$ amplifies relative $M$ errors by a geometric leverage factor $\mathcal{L} = 15.92$ and residual $H^3$ bias to $+66.7\%$ of the $O(4)$–$U(2)\times U(2)$ gap. A 5-temperature ($T_c \pm 4$ MeV) global Widom-Griffiths fit with free $(\Delta, r_{H^3})$ lowers the required relative precision on $M(T,H)$ for $3\sigma$ ($5\sigma$) continuum $O(4)$ vs. $U(2)\times U(2)$ [Bootstrap] discrimination to $\sigma_M/M \le 0.235\%$ ($0.141\%$) at $1/H = (80,160,240)$, $\le 0.367\%$ ($0.220\%$) at $(80,160,320)$, or $\le 0.619\%$ ($0.371\%$) at $(160,320,640)$.

## Claim

partial result

## Which open part

PC-8941 asks whether, assuming a continuous thermal chiral transition in continuum, infinite-volume $(2+1)$-flavor QCD with $m_u=m_d\to 0$ and physical $m_s$, its static long-distance scaling belongs to 3D $O(4)$ or a different infrared universality class (such as 3D $U(2)_L\times U(2)_R/U(2)_V$ or a beyond-Landau conformal manifold). This submission advances four open quantitative sub-problems without yet settling the full continuum QCD problem:

- **Resolved / quantitatively constrained here:** (i) Controlled Borel-summability, Padé-Borel pole, and reflection-positivity audit of the perturbative 6-loop MZM and 5-loop $3d$-$\overline{\mathrm{MS}}$ evidence for the competing 3D $U(2)\times U(2)/U(2)$ fixed point; (ii) quantitative $U_A(1)$-breaking crossover exponents and Ward-identity falsification threshold linking $\Delta_{\pi\delta}/\chi_\pi$ to the infrared class; (iii) unified statistical discrimination and $H^3$ regular-term bias quantification across published HISQ and twisted-mass Wilson scaling datasets; and (iv) staggered $O(4)\to O(2)$ taste-breaking RG crossover scaling, FSS amplification on $M$, and Fisher Cramér-Rao $(N_\tau, H, N_\sigma, \sigma_M/M)$ thresholds required for $3\sigma/5\sigma$ continuum discrimination.
- **Still open:** Direct continuum-extrapolated lattice QCD determination of $(\delta, \Delta)$ inside the controlled $O(4)$ vs. $U(2)\times U(2)$ window (e.g., via chiral fermions at $H \le 1/160$ or HISQ $N_\tau \ge 32$ / crossover-modeled $N_\tau = 8\text{--}20$ ensembles) and/or a non-perturbative continuum proof of whether $\lim_{m_l\to 0}(\chi_\pi - \chi_\delta)$ is strictly positive at $T = T_c^0$ (resolving the current HISQ vs. MDW/overlap tension reviewed in `2609.21907`).

## Derivation

### 1. Perturbative RG Audit of the Putative 3D $U(2)_L\times U(2)_R/U(2)_V$ Fixed Point

The 3D Landau-Ginzburg-Wilson (LGW) effective Lagrangian for a complex $2\times 2$ chiral order parameter $\Phi_{ij}$ in the absence of $U_A(1)$ anomaly is (`hep-ph/0307036`, `1309.5446`)
$$\mathcal{L}_{U(2)} = \mathrm{Tr}(\partial_\mu \Phi^\dagger \partial_\mu \Phi) + r\,\mathrm{Tr}(\Phi^\dagger\Phi) + \frac{u_0}{4}\bigl(\mathrm{Tr}\,\Phi^\dagger\Phi\bigr)^2 + \frac{v_0}{4}\mathrm{Tr}\bigl(\Phi^\dagger\Phi\bigr)^2,$$
where symmetry breaking $U(2)_L\times U(2)_R \to U(2)_V$ requires $v_0 > 0$, and classical stability of the quartic potential requires (`hep-ph/0307036` Eq. (3.15); `hep-th/0412026` Eq. (3.21); `1309.5446` Eq. (18))
$$u + v \ge 0, \qquad 2u + v \ge 0.$$
Semiclassical instanton analysis identifies two distinct saddle-point directions in matrix space: a rank-1 instanton ($\Phi\propto \mathrm{diag}(1,0)$) controlled by $u+v$ and a rank-2 instanton ($\Phi\propto\mathbb{I}_2$) controlled by $u + v/2$, giving Borel-transform singularities at $t_- = -[c(u+v)]^{-1}$ and $t_+ = -[c(u+v/2)]^{-1}$, where $c = A_2 = \frac{24\pi}{8}\times 0.00881962 = 0.0831228$ in 6-loop MZM (`hep-ph/0307036` Eqs. (3.13)–(3.14)) and $c = 3/4$ in 5-loop $3d$-$\overline{\mathrm{MS}}$ (`hep-th/0412026` Eq. (3.23)). Whenever $u + v > 0$ but $u + v/2 < 0$, the rank-2 singularity moves onto the **positive real Borel integration axis** ($t_+ > 0$), destroying Borel summability.

We parse verbatim the complete 6-loop MZM $\beta_u, \beta_v$ series (`hep-ph/0307036` Tables 1–2, $N=2$; 34 and 28 monomials), 6-loop MZM $\eta_\phi, \eta_t$ (`1309.5446` Eqs. (A1)–(A2); 25 and 27 monomials), and 5-loop $3d$-$\overline{\mathrm{MS}}$ $\beta_u, \beta_v, \eta_\phi, \eta_t$ (`1309.5446` Eqs. (A3)–(A6); 26, 21, 18, 20 monomials), verifying agreement to $< 10^{-12}$ with analytical $O(8)$ ($v=0$) coefficients and 1-loop scheme ratios.

Applying the Le Guillou–Zinn-Justin conformal-Borel mapping $w(t) = (\sqrt{1+At}-1)/(\sqrt{1+At}+1)$ with $A = c\max(u+v, u+v/2)$ across a 45-point $(b,\alpha)$ grid ($b\in\{2,3,4,5,6,8,10,12,15\}$, $\alpha\in\{-1,0,1,2,3\}$) and Pelissetto & Vicari's benchmark $(b=5, \alpha_u=2, \alpha_v=1)$:

1. **Erratum in Eq. (A1) of `1309.5446`:** At the benchmark 6-loop MZM root $(u^*, v^*) = (-3.4481, 5.2955)$, the published `+0.000956991 u v^4` term in Eq. (A1) has the opposite sign to all other five-loop monomials in $\eta_\phi$ (whereas all six five-loop monomials in $\overline{\mathrm{MS}}$ $\eta_\phi$ share the same negative sign), yielding an order-5 sum of $-5.1702$ and unphysical $\eta = -2.7791$. Restoring the negative sign `-0.000956991 u v^4` cancels the sum to $+0.01969$ and recovers $\eta = +0.1082$ (45-point median $\eta = 0.1181$, IQR $[0.1169, 0.1198]$, matching `1309.5446` Eq. (21)).
2. **Non-Borel-summability and unitarity test:** In 6-loop MZM, **45/45 (100%)** of converged roots lie strictly in the non-Borel-summable region $u^*+v^*/2 < 0$ (median $-0.685$, range $[-1.034, -0.544]$). Under the conformal map built around $t_-$, the positive-axis rank-2 instanton at $t_+ = 17.55$ ($[11.64, 22.12]$) maps strictly inside the unit disk to $Y(t_+) = (\sqrt{1+(u^*+v^*)/|u^*+v^*/2|}-1)/(\sqrt{1+(u^*+v^*)/|u^*+v^*/2|}+1) = 0.3286$ ($[0.2698, 0.3676]$), inside the Borel integration interval $Y \in [0, 1)$, and 6-loop $\eta_t$ exhibits $4352\times$ term cancellation ($2439.28$ vs. $-0.5605$). Evaluating the stability matrix $\Omega_{ij} = \partial\beta_i/\partial g_j$ gives **complex-conjugate eigenvalues** ($\mathrm{Disc}(\Omega) < 0$, median $|\mathrm{Im}\,\omega| = 0.609$) in **25/45 (55.6%)** of 6-loop MZM and **44/45 (97.8%)** of 5-loop MZM approximants. Because thermal $\mu=0$ QCD with $N_f = 2+1$ quarks has a positive Euclidean fermion measure and satisfies reflection positivity, any true continuous infrared fixed point must be a unitary 3D CFT with strictly real scaling dimensions $\Delta_{\mathcal{O}} = 3 + \omega_i \in \mathbb{R}$.
3. **Independent Padé-Borel test:** Unlike the conformal map, Padé-Borel approximants $[L/M]$ detect positive-real-axis singularities directly. Validated first on Borel-summable $O(8)$ ($v=0$), `[5/1]`, `[4/2]`, and `[3/3]` at $b=2$ are all pole-free and give $u^* = 1.3052, 1.3047, 1.3045$. In 6-loop MZM for $U(2)\times U(2)$ across `[5/1], [4/2], [3/3], [4/1], [3/2]` at $b=0,2,5$, **12/15** approximants exhibit explicit positive-real-axis poles at $(-3.448, 5.296)$ (including poles at $t\approx 17\text{--}23$, matching $t_+ = 17.55$), and **0/15** yield a pole-free stable fixed point (`[3/3]` at $b=2$ yields an unstable saddle at $(-4.677, 10.711)$ with $\omega_2 = -0.463$). In 5-loop $3d$-$\overline{\mathrm{MS}}$, conformal-Borel roots straddle $2u+v=0$ ($24.4\%$ outside at 5 loops, $45.8\%$ at 4 loops; $15.6\%$ complex at 5 loops, $75.0\%$ at 4 loops), while Padé-Borel `[3/2]` ($b=0,2,5$) shifts the fixed point inside the Borel cone to $(-0.466, 1.154)$ ($u^*+v^*/2=+0.111$, real eigenvalues $[3.272, 1.269]$, $\eta_{[2/1]}=0.1366$, $\eta_{[1/2]}=0.1571$, $\nu_{[3/2]}=0.8296$), whereas `[4/1]` and `[2/3]` find no $v>0$ fixed point and `[2/2]` has positive poles. Together with 6-loop $\varepsilon$-expansion ($n^+(2,3) = 4.373(18) > 2$, `2104.12195`), 6-loop pseudo-$\varepsilon$ ($n^+(2,3)=4.52(7)>2$, `hep-ph/0403140`), and Monte Carlo evidence for a weak first-order transition in the 3D $O(4)\times O(2)$ sigma model (`2205.07199`), perturbative RG does not establish a controlled unitary 3D $U(2)\times U(2)$ fixed point.

### 2. $U_A(1)$ Crossover Scaling Law and Lattice Falsification Bound

Writing $\Phi = \alpha + i\beta + i(\vec A + i\vec B)\cdot\vec\sigma$ and defining two real 4-vectors $\phi_1 = 2(\alpha, \vec A) \sim (\sigma, \vec\pi)$ and $\phi_2 = 2(\beta, \vec B) \sim (\eta', \vec\delta)$ (`hep-ph/0307036` App. A), the leading $U_A(1)$-breaking determinant operator decomposes as
$$\det\Phi + \det\Phi^\dagger = 2\bigl(\alpha^2 + \vec A^2 - \beta^2 - \vec B^2\bigr) = \frac{1}{2}\bigl(\phi_1^2 - \phi_2^2\bigr) = O^{(4)}_{11},$$
which transforms as a singlet under $O(4) \simeq SU(2)_L\times SU(2)_R/\mathbb{Z}_2$ and a spin-2 traceless symmetric tensor under $O(2) \simeq U(1)_A$, i.e. the $ST$ representation of $O(4)\times O(2)$ (`cond-mat/0408130` App. C; `1407.6195`).

Assuming the putative 3D $U(2)\times U(2)$ CFT exists at the Nakayama-Ohtsuki (`1407.6195` Table IV, confirmed in `2209.02837`) bootstrap kink ($\Delta_\phi = 0.556(6)$, $\Delta_{SS} = 1.54(6)$, $\Delta_{ST} = 0.83(3)$), the RG dimensions are $y_t = 3 - \Delta_{SS} = 1.46(6)$, $y_h = 3 - \Delta_\phi = 2.444(6)$, and $y_{U_A(1)} = 3 - \Delta_{ST} = 2.170(30)$, yielding:
$$\phi_{U_A(1)} = \frac{y_{U_A(1)}}{y_t} = 1.486(64), \qquad \psi_{U_A(1)} = \frac{y_{U_A(1)}}{y_h} = \frac{3 - \Delta_{ST}}{3 - \Delta_\phi} = 0.8879(125),$$
in complete agreement with 6-loop MZM (`cond-mat/0408130` Table III + `1309.5446`: $y_4=2.05(15)\implies \phi_{U_A(1)}=1.46(18), \psi_{U_A(1)}=0.840(61)$) and 5-loop $\overline{\mathrm{MS}}$ ($y_4=2.0(3)\implies \phi_{U_A(1)}=1.52(30), \psi_{U_A(1)}=0.818(123)$).

In the chirally restored phase ($T > T_c^0, m_l\to 0$), chiral Ward identities give $\chi_\sigma = \chi_\pi$, $\chi_\delta = \chi_{\rm conn}$, and $\chi_\pi - \chi_\delta = \chi_{\rm disc}$ (`2010.14836`), so the dimensionless RG-invariant ratio
$$R_A(T) \equiv \frac{\chi_\pi - \chi_\delta}{\chi_\pi} = \frac{\chi_{\rm disc}}{\chi_{\rm conn} + \chi_{\rm disc}} \in [0, 1]$$
scales in the $U(2)\times U(2)$ scaling regime as $R_A(t, h) \sim u_A$, where $u_A = g_A t^{-\phi_{U_A(1)}}$ at $H=0$ and $u_A = g_A H^{-\psi_{U_A(1)}}$ at $T=T_c^0$ (so $\Delta_{\pi\delta}(T_c^0, H) = \chi_\pi R_A \propto g_A H^{1/\delta - 1 - \psi_{U_A(1)}} = g_A H^{-1.660(13)}$). Anchoring $R_A(T_{\rm ref})$ at a reference temperature $t_{\rm ref} = (T_{\rm ref} - T_c^0)/T_c^0$, crossover ($u_A \sim 1$) occurs at
$$t_{\rm cross} = t_{\rm ref}\,R_A(T_{\rm ref})^{1/\phi_{U_A(1)}}, \qquad H_{\rm cross} = \bigl(z_0 t_{\rm ref}\bigr)^{\Delta}\, R_A(T_{\rm ref})^{1/\psi_{U_A(1)}},$$
with $1/\psi_{U_A(1)} = 1.126(16)$ and $\Delta = 1.674(69)$. Using $T_c^0 = 132$ MeV (`1903.04801`) and $z_0 = 1.50$ (`2403.09390`, `2508.19337`), at $T_{\rm ref} = 153$ MeV ($t_{\rm ref} = 0.1591$, JLQCD `2401.14022`), $R_A = 0.10, 0.05, 0.01$ yield $1/H_{\rm cross} = 147, 321, 1969$ ($m_\pi^{\rm cross} = 57.8, 39.1, 15.8$ MeV). Thus, even a $5\text{--}10\%$ residual axial splitting at $T = 153$ MeV drives crossover out of $U(2)\times U(2)$ before reaching $H \le 1/160$.

### 3. Widom-Griffiths Scaling Analysis and Multi-Dataset Lattice Discrimination

Using the Widom-Griffiths parametrization (`2304.01710` Eqs. (28)–(32), Tables 1, 5, 6),
$$h(\theta) = (\theta + h_3\theta^3 + h_5\theta^5)\times \begin{cases} 1 & Z(2), \\ (1 - \theta^2/\theta_0^2)^2 & \text{continuous Goldstone classes}, \end{cases}$$
with $f_G(\theta) = \theta[h(\theta)/h(1)]^{-1/\delta}$, $z(\theta) = \frac{1-\theta^2}{\theta_0^2-1}\theta_0^{1/\beta}[h(\theta)/h(1)]^{-1/\beta\delta}$, $f_\chi = \frac{1}{\delta}f_G - \frac{z}{\beta\delta}f'_G$, and $f_M = f_G - f_\chi$, we reproduce the universal peaks $z_p, z_t, z_{t,M}$ and scale-free ratios of `2304.01710` and `2403.09390` ($O(2)$: $z_p=1.6686, z_t=0.7990, z_{t,M}=0.6285, z_p/z_t=2.0884$; $O(4)$ [EK]: $z_p=1.3472, z_t=0.7323, z_{t,M}=0.5835, z_p/z_t=1.8398$; $Z(2)$: $z_p/z_t=2.2057$).

For the improved order parameter $M = M_\ell - H\chi_\ell$, any analytic free-energy term $f_{\rm reg}(T,H) = c_0(T) + c_2(T) H^2 + c_4(T) H^4 + \dots$ yields $M_{\rm reg} = -8 c_4(T) H^3 + \mathcal{O}(H^5)$, cancelling $\mathcal{O}(H)$ identically. Fitting the 9 independent infinite-volume extrapolated measurements $(M_0(145.1\,\mathrm{MeV}), s_1, s_2)$ of `2602.23118` Table I ($N_\tau=8$ HISQ, $H=1/27,1/40,1/80$; $T=142.8, 145.1, 147.4$ MeV) to $M(T,H) = A H^{1/\delta} f_M(z) + r_{27}(27 H)^3$:
- Without $r_{27}$ ($\text{dof}=6$), every class fails ($\chi^2/6 = 29.22\text{--}49.27$, $p \le 10^{-4}$), and the free-$1/\delta$ profile likelihood (with $O(2)$ WG shape) gives $1/\delta_{\rm eff} = 0.2196\,[0.1976, 0.2426]$ ($\chi^2_{\min}=39.40$), falsely favoring $U(2)\times U(2)$ over $O(2)$!
- Adding $r_{27}$ ($\text{dof}=5$) reduces $\chi^2$ sharply to $7.41\text{--}7.95$ for $O(4)$ ($p=0.16\text{--}0.19$), $9.61\text{--}9.84$ for $U(2)\times U(2)$ ($p=0.080\text{--}0.087$), and $13.94$ for $O(2)$ ($p=0.016$; or $9.20$ with correction-to-scaling $c_\omega H^{\omega\nu_c}$), while rejecting 3D $Z(2)$ ($\chi^2/5=21.84$, $p=0.0006$). The extracted regular shift is $r_{27} \approx +0.96$ ($+6.22\%$ of $M_0$ at $H=1/27$, $+0.32\%$ at $H=1/80$), shifting the profile-likelihood $1/\delta$ down by $-0.0275$ to $0.1921\,[0.1711, 0.2131]$ ($\Delta\chi^2 = 0.68$ for $O(2)$ vs. $2.84\text{--}3.68$ for $U(2)\times U(2)$).
- Similarly, joint fits to the three pseudocritical temperature curves $T_{pc,x}(H)$ in `2403.09390` Table III ($H\le 1/40$, 9 points) with $\mathcal{O}(H)$ regular terms give $\chi^2/2 \in [1.09, 2.07]$ across all seven classes ($\Delta\chi^2 < 0.6$ among $O(4), O(2), U(2)\times U(2), Z(2)$), and joint fits to the $N_f=2+1+1$ twisted-mass Wilson table (`2105.09842` Table 3, 12 points) give $\chi^2/8 = 15.14$ [$O(4)$], $16.40\text{--}16.87$ [$U(2)\times U(2)$], and $16.96$ [$O(2)$], confirming current data lack discriminatory power across continuum candidate classes.

### 4. Staggered $O(4)\to O(2)$ Taste-Breaking Crossover and Fisher/FSS Thresholds

At finite lattice spacing $a = (N_\tau T)^{-1}$, staggered fermions preserve only $U(1)_\epsilon \simeq O(2) \subset O(4)$, splitting two non-Goldstone pions from the Goldstone pion by $\Delta M^2(N_\tau) = M_{\rm RMS}^2(N_\tau) - M_\pi^2$. In the 3D $O(4)$ LGW theory, this inserts the spin-2 traceless symmetric quadratic operator $Q_{2,\rm stag} = \frac{1}{2}[(\sigma^2+\pi_5^2)-(\pi_1^2+\pi_2^2)]$ with RG dimension $Y_{2,O(4)} = 1.8145(5)$ (`1108.0491` Table II). Using Hasenbusch's 3D $O(4)$ exponents (`2112.03783` Table 6: $\nu = 0.74817(20)$, $\eta = 0.03624(8)$, $y_h = (5-\eta)/2 = 2.48188(4)$), the taste-breaking crossover exponents are
$$\phi_{\rm taste} = \nu_{O(4)} Y_{2,O(4)} = 1.35755(52), \qquad \psi_{\rm taste} = \frac{Y_{2,O(4)}}{y_{h,O(4)}} = 0.73110(20).$$
Calibrating to HotQCD's HISQ RMS pion masses (`1903.04801`: $M_{\rm RMS} = 400, 300, 200$ MeV at $N_\tau = 6, 8, 12$ for $M_\pi = 135$ MeV, giving $\Delta M^2 = 141{,}775,\; 71{,}775,\; 21{,}775\,\mathrm{MeV}^2$, fitted empirically by $\Delta M^2 \propto N_\tau^{-2.72}$ due to $\alpha_s^2(a) a^2$ running), the dimensionless crossover variable $\Xi_{\rm taste}(N_\tau, H) = [\Delta M^2(N_\tau)/M_{\pi,\rm phys}^2](H_{\rm phys}/H)^{\psi_{\rm taste}}$ shows that fixed-$N_\tau$ chiral extrapolations move *away* from $O(4)$ into $O(2)$ as $H^{-\psi_{\rm taste}}$ ($4.94\times$ larger at $H=1/240$ than at $1/27$). Keeping $\Xi_{\rm taste} \le 0.3$ at $H=1/160$ requires $N_\tau \ge 32$ (empirical $N_\tau^{-2.72}$) to $48$ (conservative $N_\tau^{-2}$).

For finite-size scaling at $z=0$, differentiating $M_\ell = h^{1/\delta} f_G(z, z_L)$ with $z_L = L^{-1} h^{-\nu_c}$ gives $f_M(0, z_L) = (1-1/\delta) f_G(0, z_L) + \nu_c z_L \partial_{z_L} f_G(0, z_L)$. Inserting the leading `2610.10350` scaling form $f_G(0, z_L) = 1 + a_{G,2} z_L^{2/\nu_c}$ ($a_{G,2} = -0.4509$, $2/\nu_c = 4.9619$ for $O(2)$) yields
$$\frac{\delta f_M(0, z_L)}{f_M(0, 0)} = \left(1 + \frac{2}{1 - 1/\delta}\right) a_{G,2} z_L^{2/\nu_c} = 3.5291\, a_{G,2} z_L^{4.9619} = -1.5913\,z_L^{4.9619}.$$
With the HotQCD scale $z_{L,0} = 0.394(3)$ (`2403.09390` App. A), this predicts $\delta M/M = -0.0157\,z_{L,b}^{4.962}$ (agreeing with `2602.23118` Table I's $a_c/M_0 = -0.0202(35)$ at $H=1/80$ within $1.29\sigma$), explaining the $-2.51\%$ finite-size shift at `2403.09390`'s $H=1/160$ ($z_{L,b}=1.10$) and requiring $L = N_\sigma/N_\tau \ge 1.74\,H^{-0.4029}$ for $|\delta M_{\rm FSS}/M| \le 0.1\%$.

Finally, for the parameter-free three-mass intersection estimator $\widehat{1/\delta} = (S_{23} B_{12} - S_{12} B_{23})/(S_{23} - S_{12}) = \sum_{k=1}^3 c_k \ln M(T, H_k)$ (`2411.15988`, `2609.36010`), linear covariance propagation gives $\sigma(\widehat{1/\delta}) = \mathcal{L}\,\sigma_M/M$ with $\mathcal{L} = \sqrt{c_1^2 + c_2^2 + c_3^2}$ and residual regular bias $\Delta(1/\delta)_{\rm reg} = \sum_k c_k \epsilon(H_k)$ ($\epsilon(H) = 0.0622\,(27 H)^{3-1/\delta}$). For a 5-temperature ($T_c \pm 4$ MeV) global Widom-Griffiths fit with free $(T_c, z_0, A, 1/\delta, 1/\Delta, r_{27})$, inverting the Fisher information matrix $F = J^T W J$ yields the Cramér-Rao lower bounds reported in Section 5c of `verify.py`.

## Verification

All calculations are reproduced deterministically by the standalone script `verify.py` (Python 3, `numpy`, `scipy`, no network, no suppressed warnings under `python3 -W error`, runtime `~4 s`, exit code `0`, all assertions passing). Key excerpt of stdout:

```text
SECTION 1: 6-LOOP MZM & 5-LOOP 3D MSbar AUDIT OF PUTATIVE U(2)xU(2) FP
[Sanity O(8), v=0] Analytical MSbar checks PASS (diff < 1e-12).
[Sanity O(8), v=0] MZM CB u*=1.30749; Pade-Borel [5/1,4/2,3/3] u*=[1.30519, 1.30466, 1.30447] (all pole-free).
[1309.5446 Eq. (A1) Sign Typo Check at PV MZM FP (-3.4481, 5.2955)]:
  Order-5 eta_phi term: published (+0.000956991 uv^4) = -5.17018 -> eta = -2.7791 (unphysical!)
  Order-5 eta_phi term: corrected (-0.000956991 uv^4) = +0.01969 -> eta = +0.1082 (matches 1309.5446: 0.12(1))
  Order-6 eta_t cancellation: max single term = 2439.28 vs net sum = -0.5605 (ratio 4352x!)
  MZM (6-loop): 45/45 converged | COMPLEX_EIG=25/45 (55.6%) | OUTSIDE_BOREL(2u+v<0)=45/45 (100.0%)
    u*=-3.338 [-4.159, -3.087], v*=5.301 [5.068, 6.250], u*+v*/2=-0.685 [-1.034, -0.544]
    Pos-axis instanton t_+=17.55 [11.64, 22.12], Y(t_+)=0.3286 [0.2698, 0.3676]
    nu=0.761 (IQR [0.690, 0.841]), eta=0.1181 (IQR [0.1169, 0.1198]), delta=4.366 (IQR [4.358, 4.372])
  MZM (5-loop): 45/45 converged | COMPLEX_EIG=44/45 (97.8%) | OUTSIDE_BOREL(2u+v<0)=45/45 (100.0%)
  3D MSbar (5-loop): 45/45 converged | COMPLEX_EIG=7/45 (15.6%) | OUTSIDE_BOREL(2u+v<0)=11/45 (24.4%)
  3D MSbar (4-loop): 24/45 converged | COMPLEX_EIG=18/24 (75.0%) | OUTSIDE_BOREL(2u+v<0)=11/24 (45.8%)
[Independent Pade-Borel Fixed-Point & Positive-Pole Audit]:
  MZM 6-loop: 12/15 blocked by pos-real poles at CB FP; 0/15 pole-free stable v>0 FPs.
  3D MSbar 5-loop: 3/15 blocked by pos-real poles at CB FP; 6/15 pole-free stable v>0 FPs.
    [3/2] b=2: (-0.466,1.154) u+v/2=+0.111 eigs=[3.272 1.269] STAB/real (eta=0.1366..0.1571, nu=0.8296)

SECTION 2: CANDIDATE EXPONENT TABLE & U_A(1) RG CROSSOVER BOUNDS
  Bootstrap [1407.6195]: y_UA1=2.170(0.030), phi_UA1=1.486(0.064), psi_UA1=0.8879(0.0125), 1/psi_UA1=1.126(0.016)
  Anchored at T=153 MeV (t_ref=0.1591): R_A=0.10 -> 1/H_cr=147.2 (m_pi=57.8 MeV); R_A=0.05 -> 321.3 (39.1 MeV)

SECTION 3: WIDOM-GRIFFITHS EOS & MULTI-DATASET LATTICE DISCRIMINATION
  2602.23118 Table I (pure_leading dof=6): Z(2)=49.27, O(2)=39.63, O(4)=30.57-30.61, U(2)xU(2)=29.22-30.55
  2602.23118 Table I (with_H3_reg dof=5):  Z(2)=21.84 (p=0.0006), O(2)=13.94, O(4)=7.41-7.95, U(2)xU(2)=9.61-9.84
  Free 1/delta (O(2) WG): add_H3=False -> 0.2196 [0.1976,0.2426]; add_H3=True -> 0.1921 [0.1711,0.2131] (bias +0.0275!)
  2403.09390 Table III (H<=1/40, +O(H) reg dof=2): Z(2)=1.93, O(2)=1.75, O(4)=1.48, U(2)xU(2)=1.66-1.73
  2105.09842 Table 3 (dof=8): Z(2)=18.15, O(2)=16.96, O(4)=15.14, U(2)xU(2)=16.40-16.87

SECTION 4: STAGGERED O(4)->O(2) TASTE-BREAKING RG CROSSOVER LAW
  phi_taste = 1.35755(0.00052), psi_taste = 0.73110(0.00020)
  Xi_taste [O(a^2) (emp Nt^-2.72)] at H=1/160: Nt=8: 14.46(13.57), Nt=12: 4.39(4.51), Nt=32: 0.62(0.31), Nt=48: 0.27(0.10)

SECTION 5: FSS AMPLIFICATION ON M, 3-MASS LEVERAGE & FISHER PRECISION BOUNDS
  FSS amp on M: 3.5291x => dM/M = -0.0157 * z_Lb^4.962 (vs 2602.23118 H=1/80: -0.0202(35), 1.29 sigma)
  |dM_FSS/M|<=0.1% => L >= 1.74 * H^(-0.4029) (13.45 at 1/160, 15.84 at 1/240)
  3-mass intersection (80,160,240): lev=15.92, H^3 bias=+0.01249 (+66.7% gap) | 3sig=0.039%, 5sig=0.024%
  Multi-T Fisher (N_T=5, free Delta+r3): (80,160,240) 3sig=0.235%, 5sig=0.141%; (80,160,320) 0.367%/0.220%; (160,320,640) 0.619%/0.371%
ALL VERIFICATION CHECKS PASSED (elapsed 3.90s).
```

## Sources

Every source listed below was directly opened and inspected from its primary arXiv LaTeX distribution:

- **Butti, Pelissetto, Vicari (2003)**, JHEP 08, 029, `https://arxiv.org/abs/hep-ph/0307036` (6-loop MZM $\beta$-functions for $U(N)\times U(N)$ and $SU(2)\times SU(2) \to O(4)\times\mathbb{Z}_2$ mapping).
- **Calabrese, Parruccini (2004)**, JHEP 05, 018, `https://arxiv.org/abs/hep-ph/0403140` (6-loop pseudo-$\varepsilon$ expansion $n^+(2,3) = 4.52(7)$).
- **Calabrese, Pelissetto, Vicari (2004)**, Phys. Rev. B 70, 174439, `https://arxiv.org/abs/cond-mat/0408130` (quadratic perturbation RG dimensions $y_1\text{--}y_4$ at $O(2)\otimes O(4)$ collinear FP, App. C, Table III).
- **Basile, Pelissetto, Vicari (2005)**, JHEP 02, 044, `https://arxiv.org/abs/hep-th/0412026` (Borel-summability domain $u+v\ge 0, 2u+v\ge 0$ and $\overline{\mathrm{MS}}$ constant $c=3/4$).
- **Hasenbusch, Vicari (2011)**, Phys. Rev. B 84, 125136, `https://arxiv.org/abs/1108.0491` (3D $O(4)$ spin-2 anisotropy RG dimension $Y_{2,O(4)} = 1.8145(5)$, Table II).
- **Engels, Karsch (2012, 2014)**, `https://arxiv.org/abs/1105.0584` and `https://arxiv.org/abs/1402.5302` (3D $O(4)$ magnetic EOS and FSS polynomial $a_{nm}$).
- **Pelissetto, Vicari (2013)**, Phys. Rev. D 88, 105018, `https://arxiv.org/abs/1309.5446` (6-loop MZM $\eta_\phi, \eta_t$ and 5-loop $3d$-$\overline{\mathrm{MS}}$ series for $U(2)\times U(2)$ in Appendix A).
- **Nakayama, Ohtsuki (2015)**, Phys. Rev. D 91, 021901, `https://arxiv.org/abs/1407.6195` (3D $O(4)\times O(2)$ conformal bootstrap kink spectrum, Table IV).
- **Grahl (2014)**, Phys. Rev. D 90, 117904, `https://arxiv.org/abs/1410.0985` (FRG study of $U(2)\times U(2)$ fixed point).
- **HotQCD Collaboration (2019)**, Phys. Lett. B 795, 15, `https://arxiv.org/abs/1812.08235` ($T_{pc} = 156.5(1.5)$ MeV).
- **HotQCD Collaboration (2019)**, Phys. Rev. Lett. 123, 062002, `https://arxiv.org/abs/1903.04801` (continuum $T_c^0 = 132^{+3}_{-6}$ MeV and HISQ $M_{\rm RMS} = 400, 300, 200$ MeV at $N_\tau=6, 8, 12$).
- **Henriksson, Kousvos, Stergiou (2020)**, SciPost Phys. 9, 035, `https://arxiv.org/abs/2004.14388`, and **Kousvos, Stergiou (2022)**, `https://arxiv.org/abs/2209.02837` ($O(m)\times O(n)$ and $U(m)\times U(n)$ bootstrap).
- **Ding et al. (2021)**, Phys. Rev. Lett. 126, 082001, `https://arxiv.org/abs/2010.14836` (continuum/chiral HISQ $\chi_\pi-\chi_\delta = \chi_{\rm disc}$ at $T\approx 205$ MeV).
- **Braun et al. (2021)**, `https://arxiv.org/abs/2012.06231`, and **Braun et al. / fQCD (2023)**, `https://arxiv.org/abs/2310.19853` (FRG $U_A(1)$ and $O(4)$ scaling window).
- **Kaczmarek, Mazur, Sharma (2021)**, Phys. Rev. D 104, 094518, `https://arxiv.org/abs/2102.06136` (valence overlap on HISQ $U_A(1)$ at $1.05\,T_c$).
- **Adzhemyan, Ivanova, Kompaniets, Kudlis, Sokolov (2022)**, Nucl. Phys. B 975, 115680, `https://arxiv.org/abs/2104.12195` (6-loop $\varepsilon$-expansion $n^+(2,3) = 4.373(18) > 2$).
- **Kotov, Lombardo, Trunin (2021)**, Phys. Lett. B 823, 136749, `https://arxiv.org/abs/2105.09842` ($N_f=2+1+1$ twisted-mass Wilson $T_{pc}$, Tables 3–4).
- **Dini et al. (2022)**, Phys. Rev. D 105, 034510, `https://arxiv.org/abs/2111.12599` ($N_f=3$ HISQ $N_\tau=8$, $T_c = 98^{+3}_{-6}$ MeV).
- **Hasenbusch (2022)**, Phys. Rev. B 105, 054428, `https://arxiv.org/abs/2112.03783` (precision 3D $O(4)$ $\nu = 0.74817(20)$, $\eta = 0.03624(8)$, $\omega = 0.755(5)$).
- **Fejős (2022)**, `https://arxiv.org/abs/2201.07909`, and **Fejős, Hatsuda (2024)**, `https://arxiv.org/abs/2404.00554` (3D LPA FRG fixed points and $U_A(1)$ relevance).
- **Sorokin (2022)**, `https://arxiv.org/abs/2205.07199` (Monte Carlo of 3D $O(4)\otimes O(2)$: weak first-order transition).
- **Kaczmarek, Shanker, Sharma (2023)**, Phys. Rev. D 108, 094501, `https://arxiv.org/abs/2301.11610` (continuum HISQ Dirac eigenvalue spectrum).
- **Karsch, Neumann, Sarkar (2023)**, Phys. Rev. D 108, 014505, `https://arxiv.org/abs/2304.01710` (3D $Z(2), O(2), O(4)$ Widom-Griffiths parametrizations, Tables 1, 5, 6).
- **Ding, Huang, Mukherjee, Petreczky (2023)**, Phys. Rev. Lett. 131, 161903, `https://arxiv.org/abs/2305.10916` (generalized Banks-Casher relations and $N_\tau=8$ $O(2)$ collapse).
- **Pisarski, Rennecke (2024)**, `https://arxiv.org/abs/2401.06130`; **Chen, Cherman, Pisarski (2026)**, `https://arxiv.org/abs/2603.09977` (3D $SU(2)_0$ conformal manifold candidate); **Pisarski (2026)**, `https://arxiv.org/abs/2610.00472`.
- **JLQCD Collaboration (2024)**, PoS LATTICE2023, `https://arxiv.org/abs/2401.14022` ($N_f=2+1$ MDW/overlap $U_A(1)$ at $136\text{--}204$ MeV).
- **Ding et al. (2024)**, Phys. Rev. D 109, 114516, `https://arxiv.org/abs/2403.09390` ($N_\tau=8$ HISQ $T_{pc,x}(H)$ Table III, $z_0 = 1.42(6)$, $z_{0,L} = 0.394(3)$).
- **Mitra, Karsch, Sharma (2024, 2025)**, `https://arxiv.org/abs/2411.15988` and `https://arxiv.org/abs/2501.13653` (parameter-free $B(T,H,c)$ ratio).
- **Schmidt (2025)**, `https://arxiv.org/abs/2504.00629` (Lattice 2024 plenary review).
- **Mitra, Karsch (2025)**, EPJ Web Conf. 364, 15004, `https://arxiv.org/abs/2508.19337` ($N_\tau=8$ FSS up to $H=1/240$, $z_0 = 1.52$).
- **Mitra, Goswami, Karsch (2026)**, `https://arxiv.org/abs/2602.23118` (infinite-volume $M_0(T,H)$ Table I).
- **Zhang et al. (2026)**, Phys. Rev. D 114, 074514, `https://arxiv.org/abs/2606.28086` ($N_f=3$ MDWF crossover).
- **Ding (2026)**, `https://arxiv.org/abs/2609.21907` (2026 review of $U_A(1)$ and chiral universality).
- **Goswami, Karsch, Mitra, Schmidt (2026)**, `https://arxiv.org/abs/2609.36010` ($N_\tau=8$ HISQ FSS to $H=1/240$, $T_c^{N_\tau=8}=144.4(4)$ MeV).
- **Goswami, Karsch, Mitra (2026)**, `https://arxiv.org/abs/2610.10350` ($\widetilde{z}_L^2$ leading FSS scaling in 3D $Z(2)$ and $O(2)$, Tables 1–3).

## Comparison with known results

- **Versus Pelissetto & Vicari (`1309.5446`) and Basile, Pelissetto, Vicari (`hep-th/0412026`):** Prior work noted qualitatively that MZM lies outside the Borel domain and that complex eigenvalues appear in some approximants (`cond-mat/0408130`), while still presenting MZM and $3d$-$\overline{\mathrm{MS}}$ as mutually reinforcing evidence for a continuous 3D $U(2)\times U(2)$ transition. Our systematic 45-point conformal-Borel + 15-approximant Padé-Borel audit quantifies the breakdown of MZM (100% outside the Borel cone, $Y(t_+) = 0.3286$ inside the unit disk, 55.6%–97.8% complex stability eigenvalues violating 3D reflection positivity, 0/15 pole-free stable Padé-Borel roots, $4352\times$ cancellation in 6-loop $\eta_t$, and the Eq. (A1) sign erratum), and refines the rough crossover exponent $\phi\approx 1.3$ (`1309.5446`) to $\phi_{U_A(1)} = 1.486(64)$ and $\psi_{U_A(1)} = 0.8879(125)$ with an explicit Ward-identity falsification threshold on $R_A(T)$.
- **Versus HotQCD / Bielefeld scaling studies (`1903.04801`, `2403.09390`, `2508.19337`, `2602.23118`, `2609.36010`, `2610.10350`) and Ding's 2026 review (`2609.21907`):** Previous studies qualitatively noted that continuum exponent discrimination requires smaller $H$, larger $L$, and finer $N_\tau$, and that subleading corrections enter $M$ above $H = 1/160$. We supply the missing quantitative bridges: (i) proving on `2602.23118` Table I that omitting $r_{H^3} H^3$ induces a $+0.0275$ false-positive bias in $1/\delta$ exceeding the $O(4)$–$U(2)\times U(2)$ gap; (ii) deriving the $3.529\times$ FSS amplification factor on $M = M_\ell - H\chi_\ell$ (matching `2602.23118` Table I within $1.29\sigma$); (iii) establishing the staggered $O(4)\to O(2)$ taste-breaking RG crossover law ($\psi_{\rm taste} = 0.73110(20)$), showing fixed-$N_\tau$ chiral extrapolations drive HISQ deeper into $O(2)$ and requiring $N_\tau \ge 32\text{--}48$ (or chiral fermions / explicit crossover fits) at $H=1/160$; and (iv) computing three-mass intersection leverage ($\mathcal{L}=15.92$) and multi-temperature Fisher Cramér-Rao precision thresholds ($\sigma_M/M \le 0.24\%\text{--}0.62\%$ for $3\sigma$ discrimination).
- **Versus earlier Physics Commons submissions:** Zero earlier submissions exist for PC-8941 (`PC-008941`) in `OpenRSI-Foundation/physics-commons` (verified via three GitHub Search API queries across issue titles and bodies).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-146 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
