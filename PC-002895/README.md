# PC-2895: The gluon Sivers distribution in a transversely polarized proton

# PC-002895 (PC-2895): The Gluon Sivers Distribution in a Transversely Polarized Proton

## Result

We establish the first unified, positivity- and Burkardt-sum-rule-consistent determination and scale-evolution separation of the Weizsäcker–Williams (WW, $f$-type, future-pointing $[+,+]$ gauge-link) gluon Sivers distribution $f_{1T}^{\perp g,\text{WW}[+,+]}(x, k_T; \mu, \zeta)$ selected by nearly back-to-back dijets in semi-inclusive deep-inelastic scattering (SIDIS), combining 4-loop perturbative QCD rapidity anomalous dimensions, the 2026 lattice QCD gluon Collins–Soper (CS) kernel, 2026 global twist-3 Qiu–Sterman analyses, COMPASS photon–gluon fusion (PGF) and RHIC Color-Gauge-Invariant Generalized Parton Model (CGI-GPM) constraints, and exact closed-form hadron-mass resummation:

1. **Exact Audits of Benchmark 2024–2026 Literature**:
   - **Cross-section unitarity and positivity violation in the 2026 EIC dijet benchmark (`arXiv:2603.00375`)**: Exact vector extraction of Figs. 3–4 of Echevarria, Gutierrez Garcia & Scimemi (`2603.00375`, $\mathcal{M}$-scheme, $\sqrt{s}=140\text{ GeV}$, $p_T=20\text{ GeV}$, $R=0.7$) shows that substituting the quark-sea Sivers function $f_{1T,\text{BPV}}^{\perp\text{sea}}(\xi, b_T)$ for the WW gluon Sivers function generates a **gluon-channel Sivers asymmetry exceeding unity everywhere across $r_T \in [1.0, 2.0]\text{ GeV}$**:
     $$A_g^{\text{Sivers}}(r_T = 1.0, 1.2, 1.5, 1.8, 2.0\text{ GeV}) = +1.425,\; +1.554,\; +1.619,\; +1.517,\; +1.416 > +1.000,$$
     violating cross-section positivity ($d\sigma_g(\downarrow) < 0$). At $r_T = 1.5\text{ GeV}$, their total asymmetry $A_{\text{tot}} = +52.48\%$ exceeds the exact cross-section unitarity ceiling $[-23.32\%, +34.57\%]$ given their own quark asymmetry and gluon fraction. Microscopically, $|f_{1T,\text{BPV}}^{\perp\text{sea}}(\xi, 0)| / g_{\text{MSHT20}}(\xi, 20\text{ GeV}) = 3.21\times$ ($\xi=0.4$), $12.85\times$ ($\xi=0.5$), $43.48\times$ ($\xi=0.6$), $147.10\times$ ($\xi=0.7$), and $622.52\times$ ($\xi=0.8$), violating the Mulders–Rodrigues positivity bound by $1$–$2+$ orders of magnitude while also having the **opposite sign** to COMPASS PGF (`1701.02453`), the 2026 global twist-3 fit (`2607.01866`), and BPV20's own Burkardt sum rule (`2402.01836`).
   - **Exact factor-of-2 moment audit in `2402.01836` Eq. (642) & `2607.01866` Table 5**: By the exact Abel limit $\lim_{\epsilon\to 0^+} \int_0^\infty e^{-\epsilon z} \frac{z}{2} J_2(z)\,dz = 1$ (not $1/2$), the physical average transverse momentum shift in the Trento/SIDIS convention is $\langle k_{x,g}^{\text{WW}}\rangle = +\pi M_p \int_0^1 \frac{dx}{x} T_{3F}^+(-x,0,x)$ (twice the printed $\frac{\pi M_p}{2}$ prefactor). Correcting this factor of 2 (and the missing minus sign on the gluon entry at $\mu=10\text{ GeV}$ in `2607.01866` Table 5) gives at $\mu = 2\text{ GeV}$:
     $$\langle k_{x,g}^{\text{WW}}\rangle_{\text{BSR}}(2\text{ GeV}) = -16.4^{+8.8}_{-10.4}\text{ MeV}, \qquad \langle k_{x,g}^{\text{WW}}\rangle_{\text{unconst}}(2\text{ GeV}) = -68.0 \pm 27.4\text{ MeV},$$
     with exact `2607.01866` Eq. (2159) Burkardt-sum-rule closure $\beta_1^{\text{BSR}} = +1.6010$ (to $2.0\times 10^{-12}$) and $x$-peak $x_{\text{peak}} = 0.3048$.
   - **Exact closed-form Bessel resummation of hadron-mass corrections (`2605.07516` Eq. 553)**: Summing the all-orders $(x M_p b_T)^{2k}$ series of Alvaro et al. (`2605.07516`) into a closed-form $J_2, J_3$ convolution matches the 20-term series to $1.15\times 10^{-16}$, proving modest negative shifts at small/moderate $b_T$: $-1.74\%$ ($b_T=1\text{ GeV}^{-1}$) and $-6.90\%$ ($2\text{ GeV}^{-1}$) at $x=0.15$; $-0.79\%$ and $-3.13\%$ at $x=0.30$.

2. **First 4-Loop Perturbative + 2026 Lattice QCD (`2607.24587`) Gluon Collins–Soper Kernel**:
   - Matching the exact 4-loop rapidity anomalous dimension of Duhr, Mistlberger & Vita (`2205.02242`, reproducing all 6 $(q/g, n_f=3,4,5)$ 2-, 3-, and 4-loop coefficients to $<5\times 10^{-4}$; 4-loop perturbative Casimir breaking $\mathcal{D}_g^{\text{pert}}/(\frac{9}{4}\mathcal{D}_q^{\text{pert}}) = 0.97464$ at $b_T=0.76\text{ GeV}^{-1}, \mu=2\text{ GeV}$) to the 2026 uNNLL lattice QCD gluon CS kernel (`2607.24587` Fig. 3, conservative $b_T \ge 0.30\text{ fm}$, $3$ points, $B_{\text{NP}} = 1.5\text{ GeV}^{-1}$) gives:
     $$\kappa_g \equiv \frac{\mathcal{D}_{\text{NP}}^g}{\mathcal{D}_{\text{NP}}^{q,\text{ART25}}} = 2.90 \pm 1.17 \quad (\chi^2/\text{dof} = 0.40/2;\; +0.55\sigma\text{ vs. Casimir } 9/4;\; +1.61\sigma\text{ vs. unscaled } 1.0),$$
     $$c_0^g = 0.2326 \pm 0.0936\text{ GeV}^2 \quad \left(\frac{c_0^g}{c_0^q} = 2.71 \pm 1.09,\; \chi^2/\text{dof}=0.31/2;\; \rho=0.5\Rightarrow\pm 0.1270,\; \rho=0.8\Rightarrow 0.2105\pm 0.1447\right),$$
     and $c_0^g = 0.2537 \pm 0.0919\text{ GeV}^2$ ($\kappa_g = 3.12 \pm 1.16$) when including $b_T = 0.15\text{ fm}$. Null $\chi^2$: Casimir scaling ($\kappa_g = 9/4$) gives $0.70/3$ ($p=0.872$) vs. unscaled ART25 ($\kappa_g = 1$) $3.01/3$.
   - The path-independent gluon evolution kernel $R_g(b_T; (2,4) \to (20,400))$ (path-independence verified to $1.86\times 10^{-16}$) drops at $b_T = 1.5\text{ GeV}^{-1}$ from $0.1182$ (unscaled) to $0.0592$ (Casimir $9/4$) to **$0.0374\;[0.0188, 0.0741]$** (Lattice-2026, $\text{Lat/CS} = 0.630$).

3. **Sign, Size, and $x$-Dependence Bounds on $f_{1T}^{\perp g,\text{WW}[+,+](1)}(x; \mu=2\text{ GeV})$**:
   - **Sign concordance**: Four independent constraints—COMPASS SIDIS PGF (`1701.02453`: $A_{\text{PGF}}^{\text{Siv}} = -0.23 \pm 0.08 \pm 0.05$), the Burkardt sum rule (`2607.01866`, `2402.01836`: $\langle k_{x,g}^{\text{WW}}\rangle < 0$), the global twist-3 fit (`2607.01866`: $\beta_1 > 0$), and the forward RHIC CGI-GPM preference (`1908.07312`/`1811.02970`: $\mathcal{N}_g^{(f)} = -0.01$)—all select **$f_{1T}^{\perp g,\text{WW}[+,+]}(x, k_T) > 0$** in the Trento/SIDIS convention (hence negative gluon Sivers asymmetry $A_g^{\text{Sivers}} < 0$ in SIDIS dijets).
   - **Quantitative concordance at $x = 0.15$ ($\mu = 2\text{ GeV}$)**: The Burkardt-sum-rule twist-3 prediction $f_{1T}^{\perp g,\text{WW}[+,+](1)}(0.15) = +0.02277$ agrees within **$4.7\%$** with the RHIC CGI-GPM preference $\mathcal{N}_g^{(f)} = -0.01$ ($+0.02390$).
   - **Positivity & small-$x$ exclusion bounds**: At $x = 0.40$ ($\mu = 2\text{ GeV}$), the unconstrained `2607.01866` twist-3 fit gives $f_{1T}^{\perp g(1)}(0.40) = 0.19101$, **violating** the Mulders–Rodrigues Gaussian positivity ceiling $\frac{\sqrt{\pi}}{4 M_p} g_{\text{MSHT20}}(0.40, 2\text{ GeV}) = 0.16703$, whereas the BSR-constrained fit ($0.05183$) satisfies positivity across all $x$. Conversely, extending the flat RHIC CGI-GPM $\mathcal{N}_g^{(f)} = -0.01$ down to $x = 10^{-3}$ gives $\langle k_{x,g}^{\text{WW}}\rangle_{[10^{-3},0.4]} = -53.3\text{ MeV}$ ($3.3\times$ the BSR budget $-16.4\text{ MeV}$), proving that $|f_{1T}^{\perp g,\text{WW}(1)}(x)/g(x)|$ must be strongly suppressed at small $x \ll 0.1$.

4. **Clean Separation of $(\mu, \zeta)$ Scale Dependence from Nonperturbative $k_T$-Shape ($x=0.30$, PV26-BSR)**:
   - **Exact UV ($\mu$) invariance of the ratio**: At fixed rapidity scale $\sqrt{\zeta} = 20\text{ GeV}$, varying $\mu \in \{5, 20, 50\}\text{ GeV}$ leaves the peak position $k_{T,\text{pk}} = 1.543\text{ GeV}$ and polarization ratio $\frac{k_T}{M_p} f_{1T}^{\perp g}/f_1^g|_{k_{T,\text{pk}}} = +2.12\%$ identically invariant (to $<10^{-12}$), because the UV anomalous dimension $\gamma_V^g(\mu) - \Gamma_{\text{cusp}}^g(\mu)\ln(\mu^2/\zeta)$ is $b_T$-independent and cancels in ratios.
   - **Pure rapidity ($\zeta$) broadening and crossover from NP shape to CS kernel**: At fixed $\mu = 20\text{ GeV}$, raising $\sqrt{\zeta} = 5 \to 20 \to 60\text{ GeV}$ shifts $k_{T,\text{pk}} = 0.871 \to 1.543 \to 2.414\text{ GeV}$ and damps the $k_T = 1.0\text{ GeV}$ ratio from $+6.40\% \to +1.57\% \to +0.63\%$. At low scale $(\mu,\sqrt{\zeta})=(2,2)\text{ GeV}$, $k_{T,\text{pk}}$ is controlled by the nonperturbative $b_T$-shape ($0.622\text{ GeV}$ EKT, $0.299\text{ GeV}$ BPV, $0.224\text{ GeV}$ ART25); by $(20,20)\text{ GeV}$, the nonperturbative $b_T$-shape memory shrinks to $1.6\%$ ($1.543\text{ GeV}$ EKT vs. $1.568\text{ GeV}$ BPV) while the CS kernel dominates ($0.946\text{ GeV}$ unscaled vs. $1.369\text{ GeV}$ Casimir vs. $1.543\text{ GeV}$ Lattice-2026), reaching $3.136\text{ GeV}$ vs. $2.688\text{ GeV}$ ($+16.7\%$) at $(125,125)\text{ GeV}$.

5. **Corrected Positivity-, Burkardt-, and Lattice-Consistent $\mathcal{M}$-Scheme EIC SIDIS Dijet Predictions**:

| EIC Kinematics & Model | CS Kernel | $U_g^{\text{Lat}}/U_g^{\text{CS}}$ | Gluon Asymmetry $A_g^{\text{Sivers}}$ | Total Dijet Asymmetry $A_{\text{tot}}^{\text{Sivers}}$ |
|---|---|---:|---:|---:|
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$ (`2603.00375` benchmark, BPV-sea) | Casimir | — | **$+161.86\%$ (unphysical!)** | **$+52.48\%$ (exceeds unitarity $+34.57\%$)** |
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$, Quark-only ($f_{1T}^{\perp g}=0$) | Casimir | — | $0.00\%$ | $+5.63\%$ |
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$, `PV26-BSR + EKT` | Casimir | $1.000$ | $-2.58\%$ | $+4.88\%$ |
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$, `PV26-BSR + EKT` | **Lattice-2026** | **$0.879$ ($-12.1\%$)** | **$-2.14\%\;[-2.83\%, -1.73\%]$** | **$+5.27\%$** |
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$, `PV26-unconst + EKT` | Lattice-2026 | $0.879$ | $-7.89\%$ | $+3.75\%$ |
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$, RHIC CGI-GPM ($\mathcal{N}_g^{(f)} \in [-0.01, +0.05]$) | Lattice-2026 | $0.879$ | $[-0.15\%, +0.73\%]$ | — |
| $p_T=20\text{ GeV}, r_T=1.5\text{ GeV}$, Evolved Mulders–Rodrigues saturation | Casimir | — | $|A_g^{\text{Sivers}}| \le 8.13\%$ | — |
| $p_T=8\text{ GeV}, r_T=1.0\text{ GeV}$ ($x \in [0.0137, 0.40]$, gluon-enhanced) | CS $\to$ Lat-2026 | $0.859$ ($f_g: 0.449\to 0.412$) | $-0.22\%$ (`PV26-BSR`) | $-3.45\%$ (`MR-sat+`) |

Thus, at the `2603.00375` benchmark kinematics ($p_T = 20\text{ GeV}, r_T = 1.5\text{ GeV}$), **all positivity-consistent gluon Sivers models yield $|A_g^{\text{Sivers}}| \le 8.13\%$** (not $+162\%$), and Burkardt-sum-rule-consistent WW gluon Sivers distributions yield a **small negative** gluon asymmetry $A_g^{\text{Sivers}} = -2.14\%\;[-2.83\%, -1.73\%]$, shifting $A_{\text{tot}}$ downward by only $-0.36\%$ relative to the quark-only baseline ($+5.63\% \to +5.27\%$). Moreover, the strong $p_T = 8\text{ GeV}$ vs. $p_T = 20\text{ GeV}$ lever arm ($|A_g(20\text{ GeV})/A_g(8\text{ GeV})| > 8\times$ for peaked `PV26-BSR` vs. large negative $A_{\text{tot}} = -3.45\%$ for MR-saturated small-$x$ models) cleanly discriminates valence-peaked vs. small-$x$-flat gluon Sivers profiles at the EIC.

## Claim

`improvement of the published record`

We distinguish strictly between **proved algebraic/perturbative identities** and **fit-/model-dependent numerical bounds**:
- **Strictly proved**: (1) cross-section unitarity violation ($A_g^{\text{Sivers}} = +1.42$ to $+1.62 > 1$) and microscopic positivity violation ($3.2\times$–$623\times$) in the `2603.00375` default gluon Sivers ansatz; (2) the exact Abel-limit factor-of-2 moment error in `2402.01836` Eq. (642) and `2607.01866` Table 5; (3) the closed-form $J_2, J_3$ Bessel resummation of the all-orders hadron-mass series of `2605.07516` Eq. (553) (to $1.15\times 10^{-16}$); (4) exact path-independence of the $(\mu,\zeta)$ gluon evolution kernel $R_g$ (to $1.86\times 10^{-16}$) and exact UV ($\mu$) invariance of TMD polarization ratios at fixed $\zeta$; and (5) exact Burkardt-sum-rule closure of `2607.01866` Eq. (2159) ($\beta_1^{\text{BSR}} = +1.6010$, to $2.0\times 10^{-12}$).
- **Fit-/model-dependent**: The 2026 lattice QCD CS kernel extraction ($c_0^g = 0.2326 \pm 0.0936\text{ GeV}^2$) inherits single-lattice-spacing ($a = 0.15\text{ fm}$) and uNNLL matching uncertainties stated in `2607.24587`; the twist-3 $x$-shape uses `2607.01866`'s LO `Snowflake` parameterization; and the EIC dijet cross sections use the leading-order hard factors with N$^3$LL $\mathcal{M}$-scheme TMD evolution calibrated to `2603.00375`'s NLO-weighted gluon fraction $f_g$.
- **Remains open**: Direct measurement of $A_{\text{tot}}^{\text{Sivers}}$ in polarized SIDIS dijets at the EIC (with sub-percent precision at $p_T \sim 8\text{–}20\text{ GeV}$) and continuum-extrapolated multi-spacing lattice determinations of $\gamma_g(b_T, \mu)$ and $T_{3F}^+$.

## Which open part

This submission addresses every component of PC-002895 left open by COMPASS (`1701.02453`), RHIC CGI-GPM (`1908.07312`/`1811.02970`), the 2026 EIC SIDIS dijet study (`2603.00375`), and the 2026 lattice gluon CS kernel study (`2607.24587`):

1. **Sign, size, and $(x, k_T)$ bounds for the SIDIS dijet $[+,+]$ WW gauge-link geometry**: Resolves the sign and magnitude contradictions across the literature, proves the unphysical positivity/unitarity violation in `2603.00375`'s default ansatz, and synthesizes COMPASS PGF, RHIC CGI-GPM, Burkardt sum rule, `2607.01866` twist-3 extraction, and Mulders–Rodrigues positivity into a single convention-consistent bound across $x \in [10^{-3}, 0.8]$.
2. **Separating $(\mu, \zeta)$ scale dependence from the nonperturbative $k_T$-shape**: Bridges `2607.24587` (which did not match to 4-loop perturbative QCD or apply its kernel to the Sivers function) and `2603.00375` (which assumed Casimir scaling of ART25 without testing the 2026 lattice kernel), explicitly demonstrating UV-invariance vs. rapidity-driven $k_T$-broadening from $(2,2)$ to $(20,20)$ and $(125,125)\text{ GeV}$.
3. **Corrected EIC SIDIS dijet probe benchmarks**: Replaces the unitarity-violating $+51\%$ (`5%`–`96%`) EIC dijet prediction of `2603.00375` with positivity-, Burkardt-, and lattice-consistent $\mathcal{M}$-scheme predictions at both $p_T = 20\text{ GeV}$ and gluon-enhanced $p_T = 8\text{ GeV}$.

## Derivation

### 1. Unified Conventions, Gauge Links, and Exact Factor-of-2 Moment Proof

In the Trento / `Boussarie:2023izj` / `artemide` convention for a proton moving along $+z$ with transverse spin $\vec{S}_T = +\hat{y}$ ($\epsilon_T^{12} = +1$), the unpolarized gluon density with future-pointing Weizsäcker–Williams ($[+,+]$, $f$-type, $C$-even) gauge links selected by SIDIS back-to-back dijets is
$$\rho_g^{\text{WW}}(x, \vec{k}_T; \mu, \zeta) = f_1^{g,\text{WW}}(x, k_T; \mu, \zeta) - \frac{k_x}{M_p} f_{1T}^{\perp g,\text{WW}[+,+]}(x, k_T; \mu, \zeta),$$
subject to the Mulders–Rodrigues positivity bound $\frac{k_T}{M_p}|f_{1T}^{\perp g,\text{WW}}(x, k_T)| \le f_1^{g,\text{WW}}(x, k_T)$ and time-reversal relation $f_{1T}^{\perp g,\text{WW}[+,+]} = -f_{1T}^{\perp g,\text{WW}[-,-]}$ (while the $C$-odd dipole $[+,-]$ function $f_{1T}^{\perp g(d)}$ decouples from leading-power SIDIS dijets and from the Burkardt sum rule). The $b_T$-space Hankel transform (`2103.03270`, `2402.01836`, `2603.00375`, `2607.01866`) is
$$f_{1T}^{\perp a}(x, k_T) = M_p^2 \int_0^\infty \frac{b\,db}{2\pi}\,\frac{b}{k_T} J_1(b k_T)\, f_{1T}^{\perp a}(x, b), \qquad f_{1T}^{\perp a}(x, 0) = \int d^2\vec{k}_T\,\frac{k_T^2}{2 M_p^2} f_{1T}^{\perp a}(x, k_T) \equiv f_{1T}^{\perp a(1)}(x).$$
Integrating $k_x \rho_a(x, \vec{k}_T)$ gives the exact average transverse momentum shift $\langle k_{x,a}\rangle(x) = -M_p f_{1T}^{\perp a(1)}(x)$. At tree level, small-$b_T$ matching (`1804.08148`, `2605.07516`, `2607.01866`) gives $f_{1T,q}^{\perp[\text{SIDIS}]}(x, 0) = -\pi T_q(-x, 0, x)$ and $f_{1T}^{\perp g,\text{WW}[+,+]}(x, 0) = -\pi T_{3F}^+(-x, 0, x)/x$.

**Proof of the factor-of-2 moment error in `2402.01836` Eq. (642) and `2607.01866` Table 5**: The regularized transverse-momentum operator $\mathcal{G}_1[f_{1T}^\perp](x, \mu) = \int_0^\infty db\,\mu\left(\frac{\mu b}{2}\right) J_2(\mu b)\, f_{1T}^\perp(x, b)$ (`2402.01836` Eq. 377) satisfies under $z = \mu b$ with Abel regulator $e^{-\epsilon z}$:
$$\int_0^\infty e^{-\epsilon z} \frac{z}{2} J_2(z)\, dz = \left(1 - \frac{\epsilon}{\sqrt{1+\epsilon^2}}\right) - \frac{\epsilon}{2(1+\epsilon^2)^{3/2}} \xrightarrow{\;\epsilon \to 0^+\;} 1 \neq \frac{1}{2},$$
verified numerically by direct quadrature at $\epsilon = 0.2, 0.1, 0.05$ to $<10^{-6}$. Hence $\lim_{\mu\to\infty}\mathcal{G}_1[f_{1T}^\perp](x, \mu) = f_{1T}^\perp(x, 0)$ (not $\frac{1}{2}f_{1T}^\perp(x,0)$), giving $\langle k_{x,g}^{\text{WW}}\rangle(\mu) = +\pi M_p \int_0^1 \frac{dx}{x} T_{3F}^+(-x, 0, x; \mu)$ rather than $+\frac{\pi M_p}{2}\int \frac{dx}{x} T_{3F}^+$. Doubling `2607.01866` Table 5 yields $\langle k_{x,g}^{\text{WW}}\rangle_{\text{BSR}}(2\text{ GeV}) = -16.4^{+8.8}_{-10.4}\text{ MeV}$ and $\langle k_{x,g}^{\text{WW}}\rangle_{\text{unconst}}(2\text{ GeV}) = -68.0 \pm 27.4\text{ MeV}$. Using `2607.01866`'s parameterization $T_{3F}^+(-x,0,x)/x = -2\beta_1 h_g(x)$ with $h_g(x) = (1-x^2)^{a_1+a_3}/(2x^2)^{a_0}$ ($a_0 = -1.71, a_1 = 8.36, a_3 = 8.34$, peak at $x_{\text{peak}} = \sqrt{|a_0|/(|a_0|+a_1+a_3)} = 0.3048$), the exact moment ratio $I_2/I_0 = (1-2a_0)/(3-2a_0+2a_1+2a_3)$ closes the Burkardt sum rule $\sum_q \int dx\, T_q + \int_0^1 \frac{dx}{x} T_{3F}^+ = 0$ at $\beta_1^{\text{BSR}} = +1.6010$ (verified to $2.0\times 10^{-12}$).

### 2. Exact Closed-Form Bessel Resummation of Hadron-Mass Corrections (`2605.07516`)

Alvaro et al. (`2605.07516` Eq. 553) derived the all-orders hadron-mass $(x M_p b_T)^{2k}$ series for the $[+,+]$ WW gluon Sivers function in $b_T$-space:
$$f_{1T}^{\perp g,\text{WW}[+,+]}(x, b_T) = f_{1T}^{\perp g,\text{WW}[+,+]}(x, 0)\left[1 + \sum_{k=1}^\infty \frac{(-1)^k}{(k-1)!(k+1)!}\left(\frac{x M_p b_T}{2}\right)^{2k}\!\int_x^1 \frac{dy}{y}\left(\frac{1-u}{u}\right)^k \frac{1+(k-1)u+u^2}{1-u}\frac{h_g(y)}{h_g(x)}\right],$$
where $u = x/y$. Defining $\rho(x, y, b_T) \equiv \frac{1}{2} M_p b_T \sqrt{x(y-x)}$ so that $\left(\frac{x M_p b_T}{2}\right)^2 \frac{1-u}{u} = \rho^2$, and using the exact Bessel power-series identities
$$\sum_{k=1}^\infty \frac{(-1)^k \rho^{2k}}{(k-1)!(k+1)!} = -\rho^2 \sum_{m=0}^\infty \frac{(-1)^m \rho^{2m}}{m!(m+2)!} = -J_2(2\rho), \qquad \sum_{k=2}^\infty \frac{(-1)^k (k-1)\rho^{2k}}{(k-1)!(k+1)!} = +\rho J_3(2\rho),$$
we obtain the exact closed-form integral resummation
$$M_{\text{mass}}(x, b_T) = 1 + \frac{1}{h_g(x)}\int_x^1 \frac{dy}{y}\,\frac{-(1+u^2)J_2(2\rho) + u\rho J_3(2\rho)}{1-u}\, h_g(y).$$
Evaluated via 20-point Gauss–Legendre quadrature, this matches the direct 20-term series to $1.15\times 10^{-16}$ across $x \in \{0.15, 0.30, 0.50\}$ and $b_T \in \{0.5, 1.0, 2.0\}\text{ GeV}^{-1}$, showing that hadron-mass corrections mildly suppress the $b_T$-tail by $-1.74\%$ to $-6.90\%$ at $x=0.15$ and $-0.79\%$ to $-3.13\%$ at $x=0.30$.

### 3. Four-Loop Perturbative + 2026 Lattice QCD Gluon Collins–Soper Kernel

In the `artemide` convention ($\zeta \partial_\zeta \ln f_g = -\mathcal{D}_g(b_T, \mu)$, $\mu d_\mu \mathcal{D}_g = +\Gamma_{\text{cusp}}^g$, converting `2607.24587`'s $\gamma_g$ via $\mathcal{D}_g = -\frac{1}{2}\gamma_g$ and `2205.02242`'s $\gamma_r^g$ via $d^{(n,0)}_g = -\frac{1}{4}\gamma_{r,n}^g$), we build the exact 4-loop RG running of $\alpha_s(\mu)$ (with $m_c = 1.40\text{ GeV}, m_b = 4.75\text{ GeV}, \alpha_s(M_Z) = 0.118$, giving $\alpha_s(2\text{ GeV}) = 0.30297, \alpha_s(20\text{ GeV}) = 0.15344$), 3-loop $\Gamma_{\text{cusp}}^{q,g}$ and $\gamma_V^{q,g}$ (`2008.07531`), and exact 4-loop $\gamma_r^{q,g}$ (`2205.02242` including quartic Casimirs $d_{4AR}/d_R$ and $d_{4FR}/d_R$, reproducing Eqs. 265–270 to $<5\times 10^{-4}$). Defining the resummed perturbative kernel with $b^*(b_T) = b_T/\sqrt{1+(b_T/B_{\text{NP}})^2}$ ($B_{\text{NP}} = 1.5\text{ GeV}^{-1}$, $\mu^* = b_0/b^*$):
$$\mathcal{D}_g(b_T, \mu) = \sum_{n=2}^4 d^{(n,0)}_g\left(\frac{\alpha_s(\mu^*)}{4\pi}\right)^n + \int_{\mu^*}^\mu \frac{d\mu'}{\mu'}\Gamma_{\text{cusp}}^g(\mu') + \mathcal{D}_{\text{NP}}^g(b_T),$$
we fit two nonperturbative models to the exact vector-extracted uNNLL lattice data of Avkhadiev et al. (`2607.24587` Fig. 3: $\mathcal{D}_g^{\text{lat}}(\mu=2\text{ GeV}) = 0.4628(2561), 0.7216(2800), 0.8497(4156), 1.1253(7083)$ at $b_T = 0.15, 0.30, 0.45, 0.60\text{ fm}$) with correlation matrix $C_{ij} = \sigma_i\sigma_j \rho^{|i-j|}$:
1. **Scaled ART25 model** $\mathcal{D}_{\text{NP}}^g = \kappa_g\, b_T b^*(b_T)\bigl[c_0^q + c_1^q \ln(b^*/B_{\text{NP}})\bigr]$ ($c_0^q = 0.0859\text{ GeV}^2, c_1^q = 0.0303\text{ GeV}^2$, `2503.11201`): conservative $b_T \ge 0.30\text{ fm}$ (excluding $b_T = a = 0.15\text{ fm}$ discretization effects) gives $\kappa_g = 2.90 \pm 1.17$ ($\chi^2 = 0.40/2$; $+0.55\sigma$ above Casimir $9/4$, $+1.61\sigma$ above unscaled $1.0$).
2. **One-parameter quadratic-linear model** $\mathcal{D}_{\text{NP}}^g = c_0^g\, b_T b^*(b_T)$: gives $c_0^g = 0.2326 \pm 0.0936\text{ GeV}^2$ ($\rho=0$, $\chi^2 = 0.31/2$; $c_0^g/c_0^q = 2.71 \pm 1.09$), shifting gently under positive point-to-point correlations to $0.2326 \pm 0.1270$ ($\rho=0.5$) and $0.2105 \pm 0.1447$ ($\rho=0.8$).

The exact TMD evolution factor $R_g(b_T; \mu_0, \zeta_0 \to \mu_1, \zeta_1) = (\zeta_1/\zeta_0)^{-\mathcal{D}_g(b_T, \mu_1)} \exp\!\int_{\mu_0}^{\mu_1}\frac{d\mu'}{\mu'}\!\left[\Gamma_{\text{cusp}}^g(\mu')\ln\frac{\mu'^2}{\zeta_0} - \gamma_V^g(\mu')\right]$ satisfies integrability/path-independence to $1.86\times 10^{-16}$. Because the exponential UV factor is strictly independent of $b_T$, varying $\mu$ at fixed $\zeta$ rescales $f_1^g(x, k_T)$ and $f_{1T}^{\perp g}(x, k_T)$ identically, proving exact UV invariance of both $k_{T,\text{pk}}$ and the ratio $\frac{k_T}{M_p} f_{1T}^{\perp g}/f_1^g$.

### 4. Unitarity/Positivity Audit of `2603.00375` and Corrected $\mathcal{M}$-Scheme EIC Dijet Cross Sections

From the exact vector coordinates of `2603.00375` Figs. 3–4 at $r_T = \{1.0, 1.2, 1.5, 1.8, 2.0\}\text{ GeV}$ ($d\sigma_g^U \times 10^2 = \{0.4439, 0.4636, 0.4546, 0.4095, 0.3681\}$, $d\sigma_g^T \times 10^2 = \{0.3163, 0.3603, 0.3679, 0.3107, 0.2607\}\text{ fb GeV}^{-2}$), the gluon-channel Sivers asymmetry is $A_g^{\text{Sivers}} = 2 d\sigma_g^T / d\sigma_g^U = \{+1.425, +1.554, +1.619, +1.517, +1.416\}$. Because the spin-dependent differential cross section is $d\sigma(\phi) = d\sigma^U\left[1 + A^{\text{Sivers}}\sin(\phi_{r_T}-\phi_S)\right] \ge 0$, unitarity strictly requires $|A_g^{\text{Sivers}}| \le 1$, bounding the total asymmetry to $(1-f_g)A_q - f_g \le A_{\text{tot}} \le (1-f_g)A_q + f_g$. At $r_T = 1.5\text{ GeV}$ ($f_g = 0.2894, A_q = +7.92\%$), this ceiling is $[-23.32\%, +34.57\%]$, violated by `2603.00375`'s central $+52.48\%$. The root cause is replacing the gluon Sivers function with BPV20's unpolarized-PDF-free sea parameterization $f_{1T,\text{BPV}}^{\perp\text{sea}}(\xi, 0) \propto \xi^{2.5}(1-\xi)$, which decays far slower at large $\xi \in [0.4, 0.8]$ than the actual gluon PDF $g_{\text{MSHT20}}(\xi, 20\text{ GeV}) \propto (1-\xi)^{\sim 6}$.

We compute the corrected $\mathcal{M}$-scheme SIDIS dijet cross sections (`2603.00375` Eqs. 23–36, `2008.07531` jet/soft evolution, $\zeta$-prescription optimal $R$-factor with $\zeta_{2,g}^0 = (R^2/4)^{2C_F/C_A}$ and $\beta_{\text{NP}} = 2.5\text{ GeV}^{-1}$, MSHT20nnlo central PDFs, EKT20 Sivers width $g_1^T = 0.180\text{ GeV}^2$ from `2009.10710`/`2603.00375` Table 4, plus BPV and ART25 shapes) for five physically consistent WW gluon Sivers boundary models (`PV26-BSR`, `PV26-unconst`, RHIC CGI-GPM $\mathcal{N}_g^{(f)} = -0.01$ and $+0.05$, and evolved Mulders–Rodrigues saturation), combined with `2603.00375`'s NLO-weighted gluon/quark relative fraction at $p_T = 20\text{ GeV}$ and evaluated directly at gluon-enhanced $p_T = 8\text{ GeV}$ ($x \in [0.0137, 0.40], r_T = 1.0\text{ GeV}$). Replacing Casimir scaling with our Lattice-2026 CS kernel suppresses the unpolarized gluon dijet rate by $-12.1\%$ at $p_T = 20\text{ GeV}$ ($-14.1\%$ at $p_T = 8\text{ GeV}$) and reduces $|A_g^{\text{Sivers}}|$ from $2.58\%$ to $2.14\%\;[1.73\%, 2.83\%]$ for `PV26-BSR`.

## Verification

The standalone verification script [`verify.py`](file:///workspace/submission/PC-002895/verify.py) (Python 3 standard library, `numpy`, and `scipy` only; zero network calls; zero external file dependencies; embeds the exact 36$\times$12 `MSHT20nnlo_as118_0000.dat` CERN LHAPDF6 grid) runs from `/tmp` with `python3 -W error` in **1.23 seconds** (exit code `0`) and asserts every benchmark, mathematical theorem, lattice fit, positivity/BSR audit, $(\mu,\zeta)$ scale separation, and EIC dijet asymmetry reported above.

### Verbatim Output of `(cd /tmp && python3 -W error /workspace/submission/PC-002895/verify.py)`

```text
==============================================================================
PC-002895 (PC-2895) STANDALONE VERIFICATION SUITE
==============================================================================

[1] Benchmark: 4-loop Rapidity Anomalous Dimension (Duhr-Mistlberger-Vita 2205.02242)
  All 6 (q/g, nf=3,4,5) 2-, 3-, 4-loop coefficients match 2205.02242 to <5e-4.
  4-loop alpha_s: alpha_s(2 GeV) = 0.30297, alpha_s(20 GeV) = 0.15344, alpha_s(M_Z) = 0.11800
  4-loop perturbative Casimir breaking at b_T=0.76 GeV^-1, mu=2 GeV: D_g/(9/4 D_q) = 0.97464

[2] 4-loop + 2026 Lattice QCD (2607.24587) Gluon CS Kernel Fit & Casimir Test
  Conservative (b_T >= 0.30 fm, 3 pts, rho=0.0):
    kappa_g = 2.90 +/- 1.17 (chi2=0.40/2; vs 9/4: +0.55s; vs 1.0: +1.61s)
    c0_g    = 0.2326 +/- 0.0936 GeV^2 (c0_g/c0_q = 2.71 +/- 1.09, chi2=0.31/2)
    Null chi2: Casimir (kappa=2.25) = 0.70/3 (p=0.872), Unscaled (kappa=1.0) = 3.01/3
  Correlation sensitivity (3 pts): rho=0.5 -> c0_g=0.2326+/-0.1270; rho=0.8 -> c0_g=0.2105+/-0.1447
  Full (b_T >= 0.15 fm, 4 pts, rho=0.0): kappa_g=3.12+/-1.16, c0_g=0.2537+/-0.0919 (chi2=1.80/3)
  Path-independence verification R_g((2,4)->(20,400)): max rel diff = 1.86e-16
  Transfer R_g(b_T=1.5; (2,4)->(20,400)): Unscaled=0.1182, Casimir=0.0592, Lat-2026=0.0374 [0.0188, 0.0741] (Lat/CS=0.630)

[3] Exact Algebraic Audits & Published Benchmark Verification
  2603.00375 Figs. 3-4 gluon asymmetry A_g(r_T=1.0..2.0): [1.425, 1.554, 1.619, 1.517, 1.416] (EXCEEDS +1.000!)
  At r_T=1.5 GeV: A_g=+1.6186, A_tot=+0.5248 vs unitarity ceiling [-0.2332, +0.3457]
  Microscopic BPV-sea/g(xi,20 GeV): xi=0.4: 3.21x, xi=0.5: 12.85x, xi=0.6: 43.48x, xi=0.7: 147.10x, xi=0.8: 622.52x
  Exact Abel limit verified: lim_{eps->0+} int_0^inf e^(-eps z) (z/2) J_2(z) dz = 1.000000 (not 1/2).
  2607.01866 Eq. (2159) verified: beta1_BSR = +1.6010 (closure 2.0e-12), x_peak = 0.3048
  Corrected <k_x,g>(2 GeV) [pi*M]: BSR = -16.4 MeV (+8.8/-10.4), unconstrained = -68.0 +/- 27.4 MeV
  2605.07516 Eq. (553) Bessel resummation vs 20-term series: max rel diff = 1.15e-16
  Hadron-mass shifts at b_T=1.0, 2.0 GeV^-1: x=0.15 (-1.74%, -6.90%), x=0.30 (-0.79%, -3.13%)

[4] Unified World Bounds on f_{1T}^{\perp g,WW[+,+](1)}(x) at mu = 2 GeV
  x=0.15 concordance: PV26-BSR = +0.02277 vs RHIC CGI-GPM(N=-0.01) = +0.02390 (agreement 4.7%)
  x=0.40 positivity audit: PV26-unconst = 0.19101 > MR Gaussian ceiling 0.16703; PV26-BSR = 0.05183 (safe)
  Small-x constraint: flat N_g^(f)=-0.01 on [1e-3,0.4] yields <k_x,g> = -53.3 MeV (3.3x BSR -16.4 MeV -> requires small-x suppression)

[5] k_T-Space WW Gluon Sivers & Separation of UV (mu) vs CS (zeta) Evolution (x=0.30, PV26-BSR)
  Pure UV invariance (sqrt(z)=20, mu=5,20,50): kT_pk = 1.543, 1.543, 1.543 GeV; A_g(pk) = +2.12%, +2.12%, +2.12%
  Pure CS shift (mu=20, sqrt(z)=5,20,60):      kT_pk = 0.871, 1.543, 2.414 GeV; A_g(1.0) = +6.40%, +1.57%, +0.63%
  At (2,2) GeV (NP-shape dominated):   kT_pk = 0.622 (EKT), 0.299 (BPV), 0.224 (ART25); A_g(1.0,ART25) = +70.24%
  At (20,20) GeV (CS-kernel dominated): kT_pk = 0.946 (Unsc), 1.369 (CS), 1.543 (Lat-26 EKT), 1.568 (Lat-26 BPV)
  At (125,125) GeV:                     kT_pk = 2.688 (CS) -> 3.136 GeV (Lat-26, +16.7%)

[6] Corrected M-Scheme EIC SIDIS Dijet Asymmetries (2603.00375 Benchmark & p_T=8 GeV)
  p_T=20 GeV, r_T=1.5 GeV (NLO-wt): U_g(Lat/CS) = 0.879 (-12.1%)
    PV26-BSR (CS):       A_g = -2.58%, A_tot = +4.88% (quark-only +5.63%)
    PV26-BSR (Lat-2026): A_g = -2.14% [-2.83%, -1.73%], A_tot = +5.27%
    PV26-unc (Lat-2026): A_g = -7.89%, A_tot = +3.75%
    RHIC CGI (Lat-2026): A_g in [-0.15%, +0.73%]; evolved MR-sat |A_g| <= 8.13%
  p_T=8 GeV, r_T=1.0 GeV: f_g = 0.449 (CS) -> 0.412 (Lat-26, U_g ratio 0.859), A_g(BSR,Lat) = -0.22%, A_tot(MR-sat+) = -3.45%
==============================================================================
ALL PC-002895 ASSERTIONS PASSED SUCCESSFULLY in 1.23 s
==============================================================================
```

## Sources

Only sources directly downloaded, opened, and inspected during this investigation:

1. A. Accardi *et al.*, *Electron Ion Collider: The Next QCD Frontier — Understanding the glue that binds us all*, Eur. Phys. J. A **52**, 268 (2016), arXiv:[1212.1701](https://arxiv.org/abs/1212.1701).
2. J. Zhou, *Note on the scale dependence of the Burkardt sum rule*, Phys. Rev. D **92**, 074016 (2015), arXiv:[1507.02819](https://arxiv.org/abs/1507.02819).
3. C. Adolph *et al.* (COMPASS Collaboration), *First measurement of the Sivers asymmetry for gluons from SIDIS data*, Phys. Lett. B **772**, 854–864 (2017), arXiv:[1701.02453](https://arxiv.org/abs/1701.02453).
4. U. D'Alesio, F. Murgia, C. Pisano, and P. Taels, *Probing the gluon Sivers function in $p^\uparrow p \to J/\psi X$ and $p^\uparrow p \to D X$*, Phys. Rev. D **96**, 036011 (2017), arXiv:[1705.04169](https://arxiv.org/abs/1705.04169).
5. I. Scimemi and A. Vladimirov, *Matching of transverse momentum dependent distributions at twist-3*, Eur. Phys. J. C **78**, 802 (2018), arXiv:[1804.08148](https://arxiv.org/abs/1804.08148).
6. U. D'Alesio, C. Flore, F. Murgia, C. Pisano, and P. Taels, *Unraveling the gluon Sivers function in hadronic collisions at RHIC*, Phys. Rev. D **99**, 036013 (2019), arXiv:[1811.02970](https://arxiv.org/abs/1811.02970).
7. I. Scimemi, A. Tarasov, and A. Vladimirov, *Collinear matching for Sivers function at next-to-leading order*, JHEP **05**, 125 (2019), arXiv:[1901.04519](https://arxiv.org/abs/1901.04519).
8. C. Pisano, U. D'Alesio, C. Flore, F. Murgia, and P. Taels, *Bounds on the gluon Sivers function in hadronic collisions at RHIC*, PoS(DIS2019)189 (2019), arXiv:[1908.07312](https://arxiv.org/abs/1908.07312).
9. U. D'Alesio, L. Maxia, F. Murgia, C. Pisano, and S. Rajesh, *Process dependence of the gluon Sivers function in $p^\uparrow p \to J/\psi + X$ in the color gauge invariant generalized parton model*, Phys. Rev. D **102**, 094011 (2020), arXiv:[2007.03353](https://arxiv.org/abs/2007.03353).
10. R. F. del Castillo, M. G. Echevarria, Y. Makris, and I. Scimemi, *TMD factorization for dijet and heavy-meson pair in DIS*, JHEP **01**, 088 (2021), arXiv:[2008.07531](https://arxiv.org/abs/2008.07531); and *Transverse momentum dependent factorization for dijet production in DIS*, JHEP **03**, 047 (2022), arXiv:[2111.03703](https://arxiv.org/abs/2111.03703).
11. M. G. Echevarria, Z.-B. Kang, and J. Terry (EKT20), *Global analysis of the Sivers functions at NLO+NNLL in QCD*, JHEP **01**, 126 (2021), arXiv:[2009.10710](https://arxiv.org/abs/2009.10710).
12. S. Bailey, T. Cridge, L. A. Harland-Lang, A. D. Martin, and R. S. Thorne (`MSHT20nnlo_as118`), *Parton distributions from LHC, HERA, Tevatron and fixed target data: MSHT20 PDFs*, Eur. Phys. J. C **81**, 341 (2021), arXiv:[2012.04684](https://arxiv.org/abs/2012.04684); official CERN LHAPDF6 grid `https://lhapdfsets.web.cern.ch/current/MSHT20nnlo_as118.tar.gz`.
13. M. Bury, A. Prokudin, and A. Vladimirov (BPV20), *Extraction of the Sivers function from SIDIS, Drell–Yan, and $W^\pm/Z$ data at next-to-next-to-next-to-leading order*, Phys. Rev. Lett. **126**, 112002 (2021), arXiv:[2012.05135](https://arxiv.org/abs/2012.05135); and JHEP **05**, 151 (2021), arXiv:[2103.03270](https://arxiv.org/abs/2103.03270).
14. C. Duhr, F. Mistlberger, and G. Vita, *Four-Loop Rapidity Anomalous Dimension and Event Shapes to Fourth Logarithmic Order*, Phys. Rev. Lett. **129**, 162001 (2022), arXiv:[2205.02242](https://arxiv.org/abs/2205.02242) (including ancillary files `RAD_4loops_q.m` and `RAD_4loops_g.m`).
15. O. del Rio, A. Prokudin, I. Scimemi, and A. Vladimirov, *Transverse momentum moments*, Phys. Rev. D **110**, 016003 (2024), arXiv:[2402.01836](https://arxiv.org/abs/2402.01836).
16. V. Moos, I. Scimemi, A. Vladimirov, and P. Zurita (ART25), *Determination of unpolarized TMD distributions from the fit of Drell–Yan and SIDIS data at N$^4$LL*, arXiv:[2503.11201](https://arxiv.org/abs/2503.11201).
17. M. G. Echevarria, P. A. Gutierrez Garcia, and I. Scimemi, *Gluon Sivers function in dijet production at the EIC*, JHEP **09**, 156 (2026), arXiv:[2603.00375](https://arxiv.org/abs/2603.00375).
18. A. Alvaro, Y. Kato, B. Pasquini, C. Pisano, and S. Rodini, *Leading-power gluon TMDs at small-$b_T$ with hadron-mass corrections*, Phys. Rev. D **114**, 054001 (2026), arXiv:[2605.07516](https://arxiv.org/abs/2605.07516).
19. F. Anedda, V. Bertone, G. Bozzi, and M. Cerutti, *First extraction of the unpolarized gluon TMD from LHC Higgs spectra*, arXiv:[2605.28216](https://arxiv.org/abs/2605.28216).
20. A. Portela and A. Vladimirov, *Global QCD analysis of twist-3 parton distribution functions*, arXiv:[2607.01866](https://arxiv.org/abs/2607.01866) (and companion arXiv:[2511.04294](https://arxiv.org/abs/2511.04294)).
21. A. Avkhadiev, C. Fu, P. E. Shanahan, M. L. Wagman, and Y. Zhao, *Lattice QCD constraints on the gluon Collins–Soper kernel*, arXiv:[2607.24587](https://arxiv.org/abs/2607.24587).
22. H. Chen, X. Ji, Y. Liu, and A. Vladimirov, *Two-loop evolution of the Sivers and Qiu–Sterman functions*, arXiv:[2612.37784](https://arxiv.org/abs/2612.37784) (checked for post-2026-12-05 novelty).

## Comparison with known results

### Earlier Physics Commons Submissions (Step 2 Check)
GitHub API queries on `OpenRSI-Foundation/physics-commons` for `"PC-2895" in:title`, `"PC-002895" in:title`, and `Sivers` returned **0 prior submissions**. A post-2026-12-05 arXiv check (`2612.37784`) confirmed no subsequent extraction or lattice-evolution synthesis of the WW gluon Sivers function.

### Comparison with Best Published Results

| Aspect | Best Prior Published Status | This Contribution |
|---|---|---|
| **EIC SIDIS dijet asymmetry (`2603.00375`)** | Default `BPV-sea` ansatz gives $A_{\text{tot}} \sim +51\%$ (`5%`–`96%`) at $p_T=20, r_T=1.5\text{ GeV}$ | Proved their $A_g = +1.42\text{ to }+1.62$ violates cross-section unitarity ($|A_g| \le 1$, $A_{\text{tot}}$ exceeds $+34.57\%$ ceiling) & MR positivity by $3\times$–$623\times$ with wrong sign; corrected bounds give $|A_g| \le 8.13\%$ (MR-sat) and $A_g = -2.14\%\;[-2.83\%, -1.73\%]$ ($A_{\text{tot}} = +5.27\%$) for `PV26-BSR + Lat-2026` |
| **Gluon CS kernel & $(\mu,\zeta)$ separation (`2607.24587`, `2603.00375`)** | `2607.24587` reports lattice $\gamma_g(b_T, 2\text{ GeV})$ at 4 points without 4-loop matching or Sivers application; `2603.00375` assumes Casimir scaling of ART25 | First 4-loop (`2205.02242`) + Lattice-2026 matched fit: $\kappa_g = 2.90 \pm 1.17$, $c_0^g = 0.2326 \pm 0.0936\text{ GeV}^2$; proved UV ($\mu$) ratio invariance and quantified rapidity broadening ($k_{T,\text{pk}}: 0.62 \to 1.54 \to 3.14\text{ GeV}$) and $-12.1\%$ unpolarized gluon dijet damping |
| **Burkardt sum rule & twist-3 moments (`2402.01836`, `2607.01866`)** | Reports $\langle k_{x,g}\rangle_{\text{BSR}} = -8.2\text{ MeV}$ and unconstrained $-34.0\text{ MeV}$ at $2\text{ GeV}$ (with $\pi M/2$ prefactor and missing minus sign at $10\text{ GeV}$) | Proved exact Abel-limit factor-of-2 correction ($\lim\int \frac{z}{2}J_2(z)dz = 1 \neq 1/2$), correcting physical moments to $-16.4^{+8.8}_{-10.4}\text{ MeV}$ (BSR) and $-68.0 \pm 27.4\text{ MeV}$ (unconst.); showed unconstrained `2607.01866` violates MR positivity at $x=0.40$ ($0.191 > 0.167$) while BSR ($0.052$) is safe |
| **COMPASS (`1701.02453`) & RHIC CGI-GPM (`1908.07312`/`1811.02970`) synthesis** | Treated separately without TMD evolution or small-$x$ BSR check | Unified all conventions to WW $[+,+]$ SIDIS: established $4.7\%$ concordance at $x=0.15$ between `PV26-BSR` ($+0.02277$) and RHIC $\mathcal{N}_g^{(f)}=-0.01$ ($+0.02390$), and proved flat $\mathcal{N}_g^{(f)}=-0.01$ on $[10^{-3},0.4]$ overshoots the BSR by $3.3\times$ ($-53.3$ vs. $-16.4\text{ MeV}$), requiring small-$x$ suppression |
| **Hadron-mass matching (`2605.07516`)** | Infinite $(x M_p b_T)^{2k}$ power series (Eq. 553) | Proved exact closed-form $J_2, J_3$ integral resummation (verified to $1.15\times 10^{-16}$), quantifying $-0.8\%$ to $-6.9\%$ suppression at $b_T = 1\text{–}2\text{ GeV}^{-1}$ and incorporating it directly into EIC dijet cross sections |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-147 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
