# PC-4597: Folded-Field Mixing-Arrest Bound, Two-Branch FKPP Cutoff-Migration Law, Front-Depletion Identity, and Low-Pm Spheroidal Joule-Cone Closure

## Result

Anisotropic study of nonhelical incompressible small-scale dynamos ($Re,Rm,Pm=\nu/\eta$), beyond isotropic EDQNM (`#10573`; Irshad+2026):

1. **Large-$Pm$ nonlinear growth ($Rm\gg Re\gg 1$):**
   - **Folded-field $f_{\rm mix}$ & $E_M/W_d$ arrest bound (Theorem A1.1, revised):** In the anisotropic Fokker–Planck PDE (Schekochihin+2004, `arXiv:astro-ph/0312046`, Sec. 4.3.1, Eq. 47; PRL 92, 084504, `0308252`, Eq. 8), the $\gamma=0$ threshold for $\sigma_\perp=4\sigma_\parallel$ ($\sigma_\perp\simeq 0.078$, $s\simeq 0.23$, i.e. $R_{\rm crit}=\frac{3}{2}\sigma_{\perp,\rm crit}=6\sigma_{\parallel,\rm crit}\approx 0.117$) **is already in Schekochihin+2004 (Sec. 4.3.2; `0308252`, Eq. 9)**. New here: closed-form $R_{\rm crit}=(13-4\sqrt{10})/3\approx 0.116963$; sub-$k_s$ shear-rate mixing fraction $f_{\rm mix}\in[0,1]$ giving $E_{M,\max}/W_d\le\frac{10+4\sqrt{10}}{3f_{\rm mix}}\approx 7.5497/f_{\rm mix}$ (and $\sqrt{1+57.68/r_{\rm 2D}}-1$ for PRL's $r_{\rm 2D}$, equal at $r_{\rm 2D}=4/5$); and $f_{\rm mix}\lesssim 7.55\,Re^{-1/2}$ ($r_{\rm 2D}\lesssim 57.7\,Re^{-1}$), PDE-verified.
   - **Two-branch FKPP cutoff-migration law (Theorem A1.2, new):** For $k_c\propto t^{-\beta}$ during $E_M\propto t$ ($f_{\rm mix}=0$), $\frac{1}{2\alpha}=\frac{\sigma^2-3\sigma+6}{10[1+\beta(\sigma+1)]}$ ($p_k$-independent): swept-tail $\frac{3}{8+20\beta}$ (Xu & Lazarian 2016: $3/38$) vs marginal $\frac{1}{2\alpha_+(\beta)}$ (Schekochihin+2002: $0.15959$; $0.11427$ [$n=1$], $0.10810$ [$n=2$], $0.07269$ [$\beta=3/2$]; 10 PDE runs match $0.13\text{--}0.42\%$).
   - **Rankine–Hugoniot front identity (Theorem A2.1, new):** $C_E=\frac{\Delta\Pi/\varepsilon}{1-(1-r_K)/(\lambda_{\rm IR}r_M)}$, $-dE_K/(\varepsilon dt)=\frac{1-r_K}{\lambda_{\rm IR}r_M}C_E$ (Beresnyak iff $r_K=1$; reconciles `#10573`: $0.0453+0.0246=0.0699$).
   - **Scaling regimes:** $Pm_{\rm res}\sim Re^{1/2}$ (Schekochihin+2002) & $n=1$ boundary $Re\gg Pm^{6/5}$ (**Schekochihin 2022, Sec. 13.3.3, Eq. 216**, `arXiv:2010.00699`), extended via Galishnikova+2022 to $Pm_{\rm tear}\sim Re^{(4n+1)/(4n+2)}$ ($Re^{9/10}$, $n=2$) & $E_{M,\rm cross}/E_K\sim(Pm/Pm_{\rm tear})^{(2n+1)/(4n+1)}$; 1D PDE: $81\text{--}86\%$ tearing, smooth $\zeta$ (no transition).

2. **Low-$Pm$ saturation ($Re\gg Rm\gg 1$):**
   - **Spheroidal Joule-cone closure (untested):** $-\partial_\mu[(1-\mu^2)\partial_\mu\psi]+\Lambda\mu^2\psi=\lambda_0\psi$ ($\lambda_0=\Lambda\langle\mu^2\rangle=2N/c_\mu$, err $9.36\times 10^{-8}$) caps $g_J\to\sigma=c_\mu$, predicting $\Pi_K\propto(k/k_\eta)^{-\sigma}$, $E\propto k^{-(5+2\sigma)/3}$, $M\propto k^{-(3+\sigma)}$, $\epsilon_K/\epsilon_M\propto Pm^q$ ($q=\frac{3\sigma}{4+\sigma}\in[0.333,0.500]$; $0.366$ at $0.555$), and a $Pm<Pm_J(Rm)$ plateau restoring $k^{-11/3}$.
   - **Benchmarks ($\sim 2\times$ gaps) & 3D test:** Avoids $4\text{--}9\times$ collapse ($c_\mu\in[0.555,0.80]$), **but DNS gaps reach $\sim 2\times$** (Sahoo+11 T3 `R2D` $0.1074$ vs $0.182\text{--}0.207$, `R1D` $0.0525$ vs $0.096\text{--}0.123$, B14 `Y7` $0.120$ vs $0.227\text{--}0.244$; Sahoo fit dropped: T1 $\eta_{\rm R1D}=10\eta_{\rm R2D,R3D}$). $E_M/E_K\simeq\chi_\infty[1-(Rm_0/Rm)^{1/2}]$ fits 11 DNS runs ($\chi_\infty=0.548\pm 0.039$, $Rm_0=118.5\pm 11.5$, RMS $0.0399$). $32^3\text{--}48^3$ Hermitian-fixed 3D DNS shows **only weaker braking than isotropic drag** ($6.84\times$ tangled, $12.78\times$ uniform; $q=0.575, 0.400$ vs $0.992$), **not** $q$ or Gaussian shape ($>2\times$ off at $|\mu|=0.25$, heavy tail $|\mu|\ge 0.35$).

## Claim

partial result

## Which open part

Addresses both open parts of PC-4597 (Rincon 2019, Sec. 3.5.3) beyond isotropic EDQNM (`#10573`; Irshad, Subramanian & Bhat 2026):
1. **Large-$\mathrm{Pm}$ nonlinear growth ($\mathrm{Rm}\gg\mathrm{Re}\gg 1$):** Quantitative $f_{\rm mix}$ arrest bound on folded-field mixing suppression (extending Schekochihin et al. 2004 Sec. 4.3.2's $\gamma=0$ threshold), two-branch FKPP cutoff-migration law across resistive/tearing/reconnection sinks, Rankine–Hugoniot front kinetic-depletion identity, and general-$n$ scaling estimates extending Schekochihin (2022, Eq. 216).
2. **Low-$\mathrm{Pm}$ saturation ($\mathrm{Re}\gg\mathrm{Rm}\gg 1$):** Spheroidal $(k,\mu)$ Joule-cone closure yielding untested asymptotic predictions for sub-resistive spectra, $q=3c_\mu/(4+c_\mu)$, and ultra-low-$\mathrm{Pm}$ plateau; 4-band spectrum and $E_M/E_K(\mathrm{Rm})$ scaling; and moderate-$\mathrm{Re}$ 3D quasistatic-MHD DNS showing weaker-than-isotropic braking in uniform and tangled fields.

**What remains open:** (i) Asymptotic 3D MHD DNS at $\mathrm{Rm}\gg\mathrm{Re}\gg 10^4$ ($\mathrm{Pm}\gg\mathrm{Re}^{9/10}$) and $\mathrm{Pm}\lesssim 10^{-4}$ ($\mathrm{Re}\gg\mathrm{Rm}\gg 10^3$); (ii) high-$\mathrm{Re}$ 3D MHD tests of the closure predictions ($q$, sub-resistive slopes, plateau; our 3D quasistatic DNS already shows non-Gaussian tails from nonlocal angular transfer); (iii) $\mathcal{O}(1)$ prefactors of the $(\mathrm{Re},\mathrm{Pm})$ scaling boundaries.

## Derivation

We distinguish strictly between (i) published results attributed to their original authors, (ii) exact mathematical results of stated model PDEs, piecewise conservation laws, and Sturm–Liouville operators, (iii) order-of-magnitude scaling estimates and closure assumptions when mapping to 3D MHD, and (iv) direct 3D quasistatic-MHD DNS measurements.

### 1. Large-Pm Nonlinear Growth: Anisotropic Folded-Field Model (Theorems A1.1 & A1.2)

#### 1.1 Sub-$k_s$ Mixing-Fraction Parametrization & $E_M/W_d$ Arrest Bound (Theorem A1.1, Revised & Attributed)
In the scale-separated large-$\mathrm{Pm}$ regime ($\mathrm{Rm}\gg\mathrm{Re}\gg 1$), the first Lorentz back-reaction occurs when $E_M$ reaches the viscous-scale kinetic energy $W_d = \frac{1}{2}\langle u_\nu^2\rangle \sim \mathrm{Re}^{-1/2}E_K$. Following **Schekochihin et al. (2004, ApJ 612, 276, `arXiv:astro-ph/0312046`, Sec. 4.3.1, Eq. 47; see also companion paper Schekochihin et al. 2004b, PRL 92, 084504, `arXiv:astro-ph/0308252`, Eq. 8)**, locally anisotropic velocity statistics aligned with the fold direction tensor $\hat{b}_i\hat{b}_j$ evolve the magnetic spectrum $M(k,t)$ via the Fokker–Planck PDE
$$\partial_t M = \frac{\gamma_\perp}{8}\partial_k\left[(1+2\sigma_\parallel)k^2\partial_k M - (1+4\sigma_\perp+10\sigma_\parallel)kM\right] + 2(\sigma_\perp+\sigma_\parallel)\gamma_\perp M - 2\eta k^2 M, \tag{1}$$
where $\gamma_\perp$ is the perpendicular 2D mixing rate (ApJ Eq. 48) and $\sigma_\perp,\sigma_\parallel$ are the dimensionless parallel-gradient stretching ratios (ApJ Eqs. 49–50; isotropic limit: $\sigma_\perp=2/3$, $\sigma_\parallel=1/6$, $\gamma_\perp=\frac{6}{5}\bar\gamma$). Rewriting (1) in $x=\ln k$ for $g(x,t)=kM(k,t)$ ($E_M=\int g\,dx$) yields the conservative form
$$\partial_t g = \gamma_\perp\,\partial_x\!\left[A\,\partial_x g - (A+B)g\right] + C\gamma_\perp g - 2\eta e^{2x} g, \tag{2}$$
with $A=\frac{1+2\sigma_\parallel}{8}$, $B=\frac{1+4\sigma_\perp+10\sigma_\parallel}{8}$, $C=2(\sigma_\perp+\sigma_\parallel)$, so that under zero-flux boundary conditions $dE_M/dt = C\gamma_\perp E_M - 2\eta\int k^2 M\,dk$.

**Published saturation threshold (Schekochihin et al. 2004, `arXiv:astro-ph/0312046`, Sec. 4.3.1–4.3.2, Eqs. 53–56; `arXiv:astro-ph/0308252`, Eq. 9):** In the asymptotic limit $\eta\to +0$, Eq. (1) has eigenfunction $M(k)=(\mathrm{const})\,e^{\gamma t}k^s K_0(k/k_\eta)$ with growth rate and spectral exponent (ApJ Eqs. 55–56)
$$\gamma = \gamma_\perp\left[2(\sigma_\perp+\sigma_\parallel) - \frac{(1+2\sigma_\perp+6\sigma_\parallel)^2}{8(1+2\sigma_\parallel)}\right], \qquad s = \frac{2(\sigma_\perp + 2\sigma_\parallel)}{1+2\sigma_\parallel}. \tag{3a}$$
Under the model assumption of Sec. 4.3.2 of Schekochihin et al. (2004)—that modes with $k>k_s$ are completely two-dimensional ($k_\parallel=0$) while modes with $k<k_s$ remain isotropic—the integrands of ApJ Eqs. (49)–(50) remain isotropic on $k<k_s$, enforcing $\sigma_\perp = 4\sigma_\parallel$. **Schekochihin et al. (2004, Sec. 4.3.2; also `astro-ph/0308252`, Eq. 9) already solved $\gamma=0$ under $\sigma_\perp=4\sigma_\parallel$ and obtained saturation at $\sigma_\perp = 4\sigma_\parallel \simeq 0.078$ with spectral exponent $s \simeq 0.23$.**

To connect directly to a dynamic mixing parametrization, define the dimensionless stretching-to-mixing ratio $R\in[0,1]$ normalized to $R=1$ in the isotropic case:
$$\sigma_\perp = \frac{2}{3}R, \qquad \sigma_\parallel = \frac{1}{6}R \quad\Longleftrightarrow\quad R = \frac{3}{2}\sigma_\perp = 6\sigma_\parallel = \sigma_\perp + 2\sigma_\parallel = \frac{6}{5}(\sigma_\perp+\sigma_\parallel). \tag{3b}$$
Substituting (3b) into ApJ Eq. (55) turns $\gamma(R)=0$ into the palindromic quadratic $20R(1+R/3)-(1+7R/3)^2 = 0 \iff 3R^2 - 26R + 3 = 0$, giving the **closed-form algebraic representation** of Schekochihin et al. (2004, Sec. 4.3.2)'s threshold:
$$R_{\rm crit} = \frac{13 - 4\sqrt{10}}{3} \approx 0.11696312, \qquad \sigma_{\perp,\rm crit} = \frac{2(13-4\sqrt{10})}{9} \approx 0.07797541\;(\simeq 0.078), \tag{4a}$$
$$\sigma_{\parallel,\rm crit} = \frac{13-4\sqrt{10}}{18} \approx 0.01949385, \qquad s_{\rm crit} = \frac{6R_{\rm crit}}{3+R_{\rm crit}} \approx 0.225148\;(\simeq 0.23). \tag{4b}$$
Notice that $R_{\rm crit}^{-1} = (13+4\sqrt{10})/3 \approx 8.549704$ and $(1-R_{\rm crit})/R_{\rm crit} = (10+4\sqrt{10})/3 \approx 7.549704$.

**New extension beyond Schekochihin et al. (2004) Sec. 4.3.2 ($f_{\rm mix}$ parametrization, strict $E_{M,\max}/W_d$ arrest bound, and equipartition criterion):** Once $E_M > W_d$, Lorentz tension suppresses stretching by eddies with $k > k_s(t)$, defined by $c_W\int_{k_s}^{k_\nu} E(k)\,dk = E_M$ (equivalently $\frac{3}{2}c_W C_K k_s^{-2/3} = E_M + W_d$, so $(k_\nu/k_s)^{2/3} = (E_M+W_d)/W_d = 1 + E_M/W_d$, for a Kolmogorov spectrum $E(k)=C_K\varepsilon^{2/3}k^{-5/3}$ on $[k_f,k_\nu]$). Unsuppressed eddies $k\le k_s$ contribute isotropic stretching rate $\gamma_s(t) = c_\gamma[\int_{k_f}^{k_s} k^2 E(k)\,dk]^{1/2} = c_\gamma[\frac{3}{4}C_K(k_s^{4/3}-k_f^{4/3})]^{1/2}$. Parameterizing the qualitative efficient-vs-inefficient mixing dichotomy of Schekochihin et al. (2004, Sec. 5.2.2–5.2.3) by letting a fraction $f_{\rm mix}\in[0,1]$ of the suppressed sub-$k_s$ shear rate $(\gamma_\nu-\gamma_s)$ survive as perpendicular 2D mixing across folds without stretching them gives $\gamma_\perp(t) = \frac{6}{5}[\gamma_s + f_{\rm mix}(\gamma_\nu-\gamma_s)]$ and
$$R(t) = \frac{\gamma_s(t)}{\gamma_s(t) + f_{\rm mix}[\gamma_\nu - \gamma_s(t)]} = \frac{1}{1 + f_{\rm mix}\left(\frac{\gamma_\nu}{\gamma_s(t)} - 1\right)}. \tag{5a}$$
For every $k_f < k_s \le k_\nu$, the outer-scale cutoff $k_f$ satisfies
$$\frac{\gamma_\nu}{\gamma_s(t)} = \left(\frac{k_\nu^{4/3}-k_f^{4/3}}{k_s^{4/3}-k_f^{4/3}}\right)^{1/2} = \left(\frac{k_\nu}{k_s}\right)^{2/3}\left(\frac{1-(k_f/k_\nu)^{4/3}}{1-(k_f/k_s)^{4/3}}\right)^{1/2} \ge \left(\frac{k_\nu}{k_s}\right)^{2/3} = 1 + \frac{E_M(t)}{W_d}, \tag{5b}$$
with equality asymptotically in the inertial range ($k_f\ll k_s\ll k_\nu$). Substituting (5b) into (5a) yields $R(t) \le [1 + f_{\rm mix}(E_M/W_d)]^{-1}$. Furthermore, at finite $\mathrm{Pm}$, the zero-flux boundary condition at $k_*$ shifts the marginal threshold strictly upward to $\gamma > \gamma_{\rm finite\text{-}Pm} \sim \mathcal{O}([\ln\mathrm{Pm}^{1/2}]^{-2})\gamma_\perp > 0$ (Schekochihin et al. 2004, Sec. 4.3.3, Eq. 59), requiring $R > R_{\rm crit}(\mathrm{Pm}) > R_{\rm crit}$. Consequently, growth within Eq. (1) with parametrization (5a) satisfies the **strict arrest bound** for all finite $\mathrm{Re}$ and $\mathrm{Pm}$:
$$\frac{E_{M,\max}}{W_d} \le \frac{1 - R_{\rm crit}}{R_{\rm crit}\,f_{\rm mix}} = \frac{10 + 4\sqrt{10}}{3\,f_{\rm mix}} \approx \frac{7.5497}{f_{\rm mix}} \tag{5c}$$
(capped at $E_K/W_d = \mathrm{Re}^{1/2}-1$ when $f_{\rm mix}\to 0$; retaining the exact finite-$\mathrm{Re}$ factor in (5b) tightens (5c) to $E_{M,\max}/W_d \le [k_\nu^{4/3}/(1+(k_\nu^{4/3}-1)/(1+\frac{1-R_{\rm crit}}{R_{\rm crit}f_{\rm mix}})^2)]^{1/2}-1$).

**Comparison with the $r_{\rm 2D}$ energy-fraction closure of Schekochihin et al. (2004b, PRL 92, 084504, `arXiv:astro-ph/0308252`, Eqs. 11–14):** In PRL 92, 084504, Schekochihin et al. introduced a finite-correlation-time square-root closure with a 2D-mixing energy fraction $r_{\rm 2D}$ ($4\pi k^2 I^{(i)}(k,|\mu|)=2r_{\rm 2D}E(k)\delta(\mu)$ for $k_s<k<k_\nu$), yielding (for $W_0\gg W_d$) $\frac{3}{2}\sigma_\perp = (1+E_M/W_d)^{-1}[(1+E_M/W_d)^{-2}+\frac{5}{4}r_{\rm 2D}(1-(1+E_M/W_d)^{-2})]^{-1/2}$, without deriving an explicit $E_{M,\max}/W_d$ arrest formula. Setting $\frac{3}{2}\sigma_\perp = R_{\rm crit}$ in PRL Eqs. (13)–(14) yields the closed-form energy-fraction arrest bound
$$\frac{E_{M,\max}}{W_d} \le \sqrt{1 + \frac{4(1-R_{\rm crit}^2)}{5R_{\rm crit}^2\,r_{\rm 2D}}} - 1 = \sqrt{1 + \frac{4(320+104\sqrt{10})}{45\,r_{\rm 2D}}} - 1 \approx \sqrt{1 + \frac{57.6779}{r_{\rm 2D}}} - 1. \tag{5d}$$
At $r_{\rm 2D}=4/5$ (the Stokes-regime fit value in PRL 92, 084504, where $\frac{5}{4}r_{\rm 2D}=1 \Rightarrow \gamma_\perp=\mathrm{const}$), Eq. (5d) reduces **identically** to $\frac{1-R_{\rm crit}}{R_{\rm crit}} = 7.549704$, matching (5c) at $f_{\rm mix}=1$.

**Equipartition-survival consequence:** Because $E_K/W_d = \mathrm{Re}^{1/2}-1$, sustaining nonlinear growth to outer-scale equipartition $E_M\sim E_K$ at $\mathrm{Re}\gg 1$ requires
$$f_{\rm mix} \lesssim \frac{10+4\sqrt{10}}{3}\,\mathrm{Re}^{-1/2} \approx 7.55\,\mathrm{Re}^{-1/2} \qquad \left(\text{equivalently } r_{\rm 2D} \lesssim 57.7\,\mathrm{Re}^{-1} \Leftrightarrow \sqrt{r_{\rm 2D}}\lesssim 7.59\,\mathrm{Re}^{-1/2}\right). \tag{5e}$$
Thus the folded-field model reaches equipartition at $\mathrm{Re}\gg 1$ only if Lorentz tension converts suppressed sub-$k_s$ motions almost entirely into non-mixing Alfvénic/magnetoelastic waves ($f_{\rm mix}\to 0$) rather than quasi-2D perpendicular mixers.

#### 1.2 Generalized Two-Branch FKPP Cutoff-Migration Theorem (Theorem A1.2)
Setting $f_{\rm mix}=0$ restores the isotropic-stretching operator of Schekochihin et al. (2002, Sec. 4), generalized here to an arbitrary small-scale fold-disruption sink $\Gamma_{\rm cut}(k,t) = D_c E_M^{q_E} k^{p_k}$:
$$\partial_t M = \frac{\gamma_s(t)}{5}\left(k^2\partial_k^2 M - 2k\partial_k M + 6M\right) - D_c E_M^{q_E} k^{p_k} M. \tag{6}$$
Four cutoff mechanisms are parameterized by $(p_k, q_E)$:
1. **Resistive selective decay** (Schekochihin et al. 2002): $\Gamma_{\rm cut}=2\eta k^2 \implies (p_k, q_E)=(2, 0)$.
2. **Porcelli visco-resistive tearing of folds** with tearing-parameter index $n$ ($\Delta'\lambda\sim (k_t\lambda)^{-n}$; $n=1$ Harris sheet, $n=2$ sinusoidal fold; Schekochihin 2022 Appendix `app:dprime_n`, Galishnikova et al. 2022): $\gamma_{t,\max}(k) \sim B_{\rm rms}^{\frac{2n}{3n+1}}\eta^{\frac{n+1}{3n+1}}\mathrm{Pm}^{-\frac{n}{3n+1}} k^{\frac{4n+2}{3n+1}}$, giving $(p_k,q_E)=(3/2, 1/4)$ for $n=1$ and $(10/7, 2/7)$ for $n=2$.
3. **Fast plasmoid/Sweet–Parker reconnection**: $\gamma_{\rm rec}\sim\epsilon_{\rm rec} B_{\rm rms} k \implies (p_k, q_E)=(1, 1/2)$.
4. **Turbulent reconnection diffusion** (Xu & Lazarian 2016): $\eta_T k^2 \sim u_{k_s} k_s^{-1} k^2 \sim E_M^2 k^2 \implies (p_k, q_E)=(2, 2)$.

In the inertial range ($W_d\ll E_M\ll E_K$), $\gamma_s(t) = c_\gamma(\frac{3}{4}C_K)^{1/2}k_s^{2/3} = \frac{3\sqrt{3}}{4}c_\gamma c_W C_K^{3/2}\varepsilon/E_M$, so $\gamma_s(t)E_M(t)=\mathrm{const}$ implies linear-in-time energy growth $E_M(t)=\zeta_{\rm fold}\varepsilon t$ and $\gamma_s(t)=\alpha/t$. Balancing $\Gamma_{\rm cut}(k_c,t)\sim\gamma_s(t)\propto t^{-1}$ yields upscale migration $k_c(t)\propto t^{-\beta}$ with
$$\beta = \frac{1 + q_E}{p_k} \in \left\{\frac{1}{2}\text{ (resistive)},\;\frac{5}{6}\text{ (Harris }n=1\text{)},\;\frac{9}{10}\text{ (sinusoidal }n=2\text{)},\;\frac{3}{2}\text{ (fast rec. / turb. diff.)}\right\}. \tag{7}$$
Substituting the self-similar ansatz $M(k,t)=[E_M(t)/k_c(t)]\Phi(\xi)$, $\xi=k/k_c(t)$, into (6) yields for $\xi\ll 1$ (where the sink is negligible):
$$\xi^2\Phi'' - \left(2 + \frac{5\beta}{\alpha}\right)\xi\Phi' + \left(6 - \frac{5(1+\beta)}{\alpha}\right)\Phi = 0. \tag{8}$$
Inserting a power-law IR tail $\Phi(\xi)\propto\xi^\sigma$ gives the exact dispersion relation of Eq. (6) linking the net growth fraction $\frac{dE_M/dt}{2\gamma_s E_M}=\frac{1}{2\alpha}$ to $(\sigma,\beta)$, independent of $p_k$:
$$\frac{1}{2\alpha(\sigma,\beta)} = \frac{\sigma^2 - 3\sigma + 6}{10\left[1 + \beta(\sigma + 1)\right]}. \tag{9}$$
Because (8) is a linear advection-diffusion-reaction wave equation in $x=\ln k$ with wave speed $\beta$, FKPP front-selection theory gives two asymptotic branches:
- **Branch 1 (Kazantsev Swept-Tail Branch, $s_0 < \sigma_+(\beta)$):** When $k_c(t)$ sweeps upscale across a pre-existing kinematic Kazantsev tail $M(k)\propto k^{3/2}$ ($s_0=3/2$), the front speed is pinned by $\sigma=3/2$:
  $$\frac{1}{2\alpha_{\rm Kaz}(\beta)} = \frac{3}{8 + 20\beta}. \tag{10}$$
  This yields $1/6\approx 0.16667$ ($\beta=1/2$), $9/74\approx 0.12162$ ($\beta=5/6$), $3/26\approx 0.11538$ ($\beta=9/10$), and $3/38\approx 0.07895$ at $\beta=3/2$ (recovering Xu & Lazarian 2016's $3/38$ directly from the Fokker–Planck PDE).
- **Branch 2 (Marginal Pulled-Front Branch, $s_0 \ge \sigma_+(\beta)$):** If the IR spectrum is steeper than the critical slope $\sigma_+(\beta)$ (e.g., compactly supported initial conditions or nonlinear IR steepening toward $k^2$–$k^4$), the front selects the minimum of (9) ($\partial_\sigma[1/(2\alpha)]=0$):
  $$\frac{1}{2\alpha_+(\beta)} = \frac{\sqrt{(5\beta+2)^2 + 15\beta^2} - (5\beta+2)}{10\beta^2}, \qquad \sigma_+(\beta) = \frac{3}{2} + \frac{5\beta}{2\alpha_+(\beta)}. \tag{11}$$
  At $\beta=1/2$, (11) reduces identically to Schekochihin et al. (2002, Sec. 4.3): $\frac{1}{2\alpha_+(1/2)}=\frac{1}{5}(4\sqrt{6}-9)\approx 0.15959$, $\sigma_+=1.8990$. At $\beta=5/6, 9/10, 3/2$, (11) gives $0.11427$ ($-28.4\%$), $0.10810$ ($-32.3\%$), and $0.07269$ ($-54.5\%$).

Mapping onto the dimensionless kinematic growth rate $\gamma_E^{\rm kin}\tau_\eta$ ($\gamma_E^{\rm kin}=\frac{3}{4}\gamma_\nu = \frac{3}{4}c_\gamma/\sqrt{2}\tau_\eta^{-1}$) yields the net nonlinear growth efficiency $\zeta_{\rm fold}(\beta) = \varepsilon^{-1}dE_M/dt$:
$$\zeta_{\rm fold}(\beta) = \frac{\sqrt{6}}{\alpha(\sigma,\beta)}\,c_W C_K^{3/2}\left(\gamma_E^{\rm kin}\tau_\eta\right). \tag{12}$$
With $C_K=1.6$, $c_W=1$, and Beresnyak (2012)'s $\gamma_E^{\rm kin}\tau_\eta = 0.0326$, Eq. (12) on Branch 2 gives $\zeta_{\rm fold}=0.0516$ (resistive), $0.0369$ ($n=1$ tearing), $0.0349$ ($n=2$ tearing), and $0.0235$ (fast reconnection). Note also the **seed-field caveat** (Xu & Lazarian 2016): if $E_{M,0} \gtrsim \mathrm{Pm}^{-2}W_d$, magnetic energy reaches $W_d$ before the spectrum reaches $k_\eta$, creating a diffusion-free transient with $dE_M/P_{\rm str}\to 1$ ($6.27\times$ the resistive asymptotic value).

### 2. Moving-Front Flux-Difference Model & Scaling-Estimate $(\mathrm{Re},\mathrm{Pm})$ Regimes

#### 2.1 Rankine–Hugoniot Moving-Front Conservation Identity (Theorem A2.1)
Consider an equipartition front at $k_{\rm eq}(t)$ marching upscale across an inertial range ($k_f\ll k_{\rm eq}\ll k_\nu$). For $k<k_{\rm eq}$, the flow is hydrodynamic with $E(k)=C_K\varepsilon^{2/3}k^{-5/3}$ carrying flux $\Pi_1=\varepsilon$, and the magnetic spectrum has IR tail $M(k)=r_M C_K\varepsilon^{2/3}k_{\rm eq}^{-5/3}(k/k_{\rm eq})^{s_+}$. For $k>k_{\rm eq}$, a local MHD cascade carries flux $\Pi_2=\varepsilon_2$ with
$$E(k) = r_K C_K\varepsilon^{2/3}k^{-5/3}, \qquad M(k) = r_M C_K\varepsilon^{2/3}k^{-5/3}, \qquad E(k)+M(k) = C_M\varepsilon_2^{2/3}k^{-5/3}. \tag{13}$$
Matching $E+M$ at $k_{\rm eq}$ gives the flux difference $\Delta\Pi/\varepsilon \equiv (\varepsilon-\varepsilon_2)/\varepsilon = 1 - [\frac{C_K}{C_M}(r_K+r_M)]^{3/2}$. Integrating $E(k)$ and $M(k)$ over $[k_f,k_\nu]$ yields
$$E_M(t) = \frac{3}{2}\lambda_{\rm IR} r_M C_K\varepsilon^{2/3}k_{\rm eq}^{-2/3}, \qquad E_K(t) = E_{K,\rm hydro} - \frac{3}{2}(1-r_K)C_K\varepsilon^{2/3}k_{\rm eq}^{-2/3}, \qquad \lambda_{\rm IR} = 1 + \frac{2}{3(s_++1)}. \tag{14}$$
Differentiating (14) and enforcing exact total-energy conservation of the piecewise ansatz across the moving front, $dE_M/dt + dE_K/dt = \Delta\Pi$, yields
$$C_E \equiv \frac{1}{\varepsilon}\frac{dE_M}{dt} = \frac{\Delta\Pi/\varepsilon}{1 - \frac{1-r_K}{\lambda_{\rm IR} r_M}}, \qquad -\frac{1}{\varepsilon}\frac{dE_K}{dt} = \frac{1-r_K}{\lambda_{\rm IR} r_M}C_E. \tag{15}$$
**Key implication:** Beresnyak's relation $C_E=\Delta\Pi/\varepsilon$ holds strictly **if and only if** $r_K=1$ (continuous kinetic spectrum across $k_{\rm eq}$). Whenever Lorentz back-reaction depresses the kinetic spectrum behind the front ($r_K<1$), kinetic-reservoir depletion feeds magnetic growth and elevates $C_E > \Delta\Pi/\varepsilon$. In `#10573`'s isotropic EDQNM run ($\mathrm{Re}=8.3\times 10^5$, $\mathrm{Pm}=1$), equipartition behind $k_{\rm eq}$ gives $r_K\approx r_M = 0.6990$ ($s_+=2$, $\lambda_{\rm IR}=11/9$, $C_M=2.307$), yielding $\Delta\Pi/\varepsilon = 0.0453$, $-dE_K/(\varepsilon dt)=0.0246$, and $C_E=0.0699$ (matching `#10573`'s $0.0456$, $0.0248$, and band growth $0.0695$). By contrast, in 3D MHD DNS with $C_M=4.2$ (Beresnyak 2012), negative residual energy behind the front ($r_M > r_K$, e.g., $r_K=0.95$, $r_M=1.59$) keeps kinetic depletion small ($0.0013\varepsilon$) so $C_E=0.0506\approx\Delta\Pi/\varepsilon=0.0493$.

#### 2.2 Order-of-Magnitude Scaling Regimes for Large-$\mathrm{Pm}$ Nonlinear Growth
Whether sub-viscous folded-field suppression or a tearing-seeded inertial flux-difference cascade governs nonlinear growth at $\mathrm{Rm}\gg\mathrm{Re}\gg 1$ can be organized using **order-of-magnitude dimensional scaling estimates** (all boundaries below carry undetermined $\mathcal{O}(1)$ prefactors and represent smooth crossovers rather than sharp phase transitions):
1. **Resistive sub-viscous scaling boundary** (published; Schekochihin et al. 2002): the saturated resistive reversal scale $\ell_\eta(L)\sim L\,\mathrm{Rm}^{-1/2}$ remains below $\ell_\nu\sim L\,\mathrm{Re}^{-3/4}$ when
   $$\mathrm{Pm} \gg \mathrm{Pm}_{\rm res}(\mathrm{Re}) \sim \mathrm{Re}^{1/2}. \tag{16}$$
2. **Tearing-cascade seeding boundary** (published for $n=1$ in **Schekochihin 2022, Sec. 13.3.3, Eq. 216**, `arXiv:2010.00699`; extended here to general $n$ using Galishnikova, Kunz & Schekochihin 2022's fold width): Balancing Porcelli visco-resistive tearing against stretching at scale $\ell(t)$ gives the fold reversal width (Galishnikova et al. 2022, Eq. 26)
   $$\frac{\lambda_*(t)}{L} \sim \left[\frac{(E_M/E_K)^{4n+1}}{\mathrm{Rm}^{n+1}\mathrm{Pm}^n}\right]^{\frac{1}{4n+2}} = \left(\frac{E_M}{E_K}\right)^{\frac{4n+1}{4n+2}}\mathrm{Re}^{-\frac{n+1}{4n+2}}\mathrm{Pm}^{-1/2}. \tag{17}$$
   Tearing overtakes resistivity ($\lambda_*\gg\ell_\eta$) when $\mathrm{Re}^{\frac{n}{2(2n+1)}}\gg 1$ (Galishnikova et al. 2022, Eq. 30; roughly $\mathrm{Re}\gtrsim 10^3$). As argued by Schekochihin (2022, Sec. 13.3.3), tearing-spawned flux ropes of width $\lambda_*$ can seed an inertial RMHD cascade only when their local Reynolds number $\mathrm{Re}_{\lambda_*}=(\lambda_*/\ell_\nu)^{4/3}\sim (E_M/E_K)^{\frac{2(4n+1)}{3(2n+1)}}\mathrm{Re}^{\frac{4n+1}{6n+3}}\mathrm{Pm}^{-2/3} \gg 1$, i.e., $\lambda_*(L)\gg\ell_\nu$. At saturation ($E_M\sim E_K$), this scaling criterion gives
   $$\mathrm{Pm} \ll \mathrm{Pm}_{\rm tear}(\mathrm{Re}) \sim \mathrm{Re}^{\frac{4n+1}{4n+2}} = \begin{cases}\mathrm{Re}^{5/6}\;\;(\Leftrightarrow\mathrm{Re}\gg\mathrm{Pm}^{6/5}) & (n=1,\text{ Harris; Schekochihin 2022, Eq. 216}), \\ \mathrm{Re}^{9/10}\;\;(\Leftrightarrow\mathrm{Re}\gg\mathrm{Pm}^{10/9}) & (n=2,\text{ sinusoidal extension via Galishnikova+2022}).\end{cases} \tag{18}$$
   Setting $\lambda_*(t)\sim\ell_\nu$ during nonlinear growth yields the **two-stage crossover energy scaling estimate** (new scaling extension):
   $$\frac{E_{M,\rm cross}}{E_K} \sim \left(\frac{\mathrm{Pm}}{\mathrm{Pm}_{\rm tear}(\mathrm{Re})}\right)^{\frac{2n+1}{4n+1}} \iff E_{M,\rm cross} \sim \mathrm{Pm}^{\frac{2n+1}{4n+1}} W_d \quad \left(\mathrm{Pm}^{3/5}W_d\text{ for }n=1;\;\mathrm{Pm}^{5/9}W_d\text{ for }n=2\right). \tag{19}$$

Equations (16)–(19) organize the $(\mathrm{Re},\mathrm{Pm}\ge 1)$ plane into four qualitative scaling regimes:
- **Regime I ($\mathrm{Re}\lesssim 50$):** Viscous/Stokes regime (no inertial range; Schekochihin+2004 `S4`, Galishnikova+2022 `c7`).
- **Regime II ($\mathrm{Re}\gg 50$, $\mathrm{Pm}\gg\mathrm{Pm}_{\rm tear}(\mathrm{Re})$):** **Sub-viscous folded-field regime** ($\lambda_*(L)\ll\ell_\nu$, $\mathrm{Re}_{\lambda_*}\ll 1$ throughout nonlinear growth). Tearing outflows are viscously damped (Schekochihin 2022, Sec. 13.3.3), so no inertial RMHD cascade forms; growth is described within our model by Theorem A1.2, splitting into untorn resistive folds ($\mathrm{Re}\lesssim 10^3$, $\beta=1/2$) and sub-viscous tearing-limited folds ($\mathrm{Re}\gtrsim 10^3$, $\beta=5/6$ or $9/10$). Hot ISM ($\mathrm{Re}\sim 10^4, \mathrm{Pm}\sim 10^{14}$) and collisional galaxy clusters ($\mathrm{Re}\sim 10^3, \mathrm{Pm}\sim 10^{29}$) fall deeply in this regime.
- **Regime III ($\mathrm{Re}\gtrsim 10^3$, $1\ll\mathrm{Pm}\ll\mathrm{Pm}_{\rm tear}(\mathrm{Re})$):** **Two-stage nonlinear growth.** For $W_d < E_M < E_{M,\rm cross}$, folds remain sub-viscous ($\mathrm{Re}_{\lambda_*}<1$); for $E_{M,\rm cross} < E_M < E_K$, $\lambda_*$ exceeds $\ell_\nu$ ($\mathrm{Re}_{\lambda_*}>1$) and tearing can seed an inertial RMHD flux-difference cascade (e.g., Galishnikova+2022 runs `d3`, `c2`, `d2`).
- **Regime IV ($\mathrm{Re}\gtrsim 10^3$, $\mathrm{Pm}=\mathcal{O}(1)$):** **Inertial flux-difference / tearing regime** ($E_{M,\rm cross}\sim W_d$; Beresnyak 2012, Kriel+2025, Galishnikova+2022 `d1`).

### 3. Low-Pm Saturation ($\mathrm{Re}\gg\mathrm{Rm}\gg 1$): Anisotropic Spheroidal Joule-Cone Closure

#### 3.1 Quasistatic Anisotropic Joule Braking & Spheroidal Sturm–Liouville Eigenproblem
At $\mathrm{Pm}\ll 1$ ($\mathrm{Re}\gg\mathrm{Rm}\gg 1$), the resistive scale $k_\eta\sim k_f\mathrm{Rm}^{3/4}$ lies inside the hydrodynamic inertial range ($k_f\ll k_\eta\ll k_\nu$). For sub-resistive eddies ($k>k_\eta$), the magnetic field $\mathbf{B}_0(\mathbf{x})$ generated at $k\lesssim k_\eta$ varies slowly on the local eddy scale and obeys the quasistatic induction balance (Schekochihin et al. 2007, Sec. 3; Rincon 2019, Sec. 3.5.3):
$$\mathbf{b}_{\mathbf{k}} = \frac{i(\mathbf{k}\cdot\mathbf{B}_0)}{\eta k^2}\mathbf{u}_{\mathbf{k}} \implies \mathbf{F}_{L,\mathbf{k}} = -\frac{(\mathbf{k}\cdot\mathbf{B}_0)^2}{\eta k^2}\mathbf{u}_{\mathbf{k}} = -\tau_J^{-1}\mu^2\mathbf{u}_{\mathbf{k}}, \tag{20}$$
where $\tau_J^{-1}=B_0^2/\eta = v_A^2/\eta$ is the Joule damping rate and $\mu=\hat{\mathbf{k}}\cdot\hat{\mathbf{B}}_0\in[-1,1]$. Because Joule braking vanishes for quasi-2D modes ($\mu=0$, $\mathbf{k}\perp\mathbf{B}_0$), isotropic EDQNM closures (`#10573`; Irshad et al. 2026) — which effectively replace $\mu^2$ by its spherical average $1/3$ — impose uniform drag $\frac{2}{3}\tau_J^{-1}$ at $k>k_\eta$, choking the sub-resistive kinetic cascade immediately near $k_\eta$ and leaving $\epsilon_K/\epsilon_T\approx\mathrm{Pm}/(1+\mathrm{Pm})$.

To explore anisotropic survival in a tractable closure, let $E(k,\mu,t)$ be the 2D axisymmetric kinetic energy density ($E(k)=\int_0^1 E(k,\mu)\,d\mu$). **Closure assumption 1 (local angular diffusion):** We approximate nonlinear triadic angular redistribution by a local angular diffusion operator with diffusivity $D_\mu(k)$ balanced against Joule dissipation $2\tau_J^{-1}\mu^2$:
$$-\frac{\partial}{\partial\mu}\left[D_\mu(k)(1-\mu^2)\frac{\partial E}{\partial\mu}\right] + 2\tau_J^{-1}\mu^2 E = 2\Gamma_{\rm eff}(k) E. \tag{21}$$
(As shown directly by our 3D quasistatic-MHD DNS in Sec. B3 below, true Navier–Stokes triads include nonlocal angular scattering producing heavier-than-Gaussian tails at high $|\mu|$, so Eq. (21) is strictly a phenomenological local-diffusion closure.) **Closure assumption 2 (3D-fraction scaling of $D_\mu$):** Because strictly 2D interactions ($\mu=0$) conserve $\mu=0$, we model angular scattering out of the cone as proportional to the fractional 3D energy, $D_\mu(k) = c_\mu\langle\mu^2\rangle_k\omega_{\rm nl}(k)$, where $\omega_{\rm nl}(k)=C_K^{-1}\Pi_K(k)^{1/3}k^{2/3}$ and $c_\mu=\mathcal{O}(1)$ is an uncalibrated dimensionless closure constant. Separating $E(k,\mu)=E(k)\psi(\mu)$ transforms (21) into the prolate spheroidal Sturm–Liouville eigenproblem
$$-\frac{d}{d\mu}\left[(1-\mu^2)\frac{d\psi}{d\mu}\right] + \Lambda\mu^2\psi = \lambda_0(\Lambda)\psi, \qquad \psi'(0)=0,\quad (1-\mu^2)\psi'|_{1}=0, \tag{22}$$
with stiffness $\Lambda = \frac{2\tau_J^{-1}}{D_\mu(k)} = \frac{2N(k)}{c_\mu\langle\mu^2\rangle_k}$ and local Joule interaction parameter $N(k)\equiv\tau_J^{-1}/\omega_{\rm nl}(k)$. Integrating (22) over $\mu\in[0,1]$ yields the **exact operator identity** of Eq. (22):
$$\lambda_0(\Lambda) = \Lambda\langle\mu^2\rangle(\Lambda) \equiv \frac{2}{c_\mu}N(k), \qquad \langle\mu^2\rangle(\Lambda) = \frac{\int_0^1\mu^2\psi\,d\mu}{\int_0^1\psi\,d\mu}. \tag{23}$$
Equation (23) uniquely determines $\Lambda$ from $\tilde{N}\equiv N(k)/c_\mu = \frac{1}{2}\lambda_0(\Lambda)$, giving the dimensionless Joule flux-damping rate of the closure:
$$g_J(N; c_\mu) \equiv \frac{2\tau_J^{-1}\langle\mu^2\rangle_k}{\omega_{\rm nl}(k)} = 2N\langle\mu^2\rangle_k = c_\mu\,\lambda_0(\Lambda)\langle\mu^2\rangle(\Lambda) \equiv c_\mu\,\tilde{g}\!\left(\frac{N}{c_\mu}\right). \tag{24}$$
Two exact asymptotic limits of the operator (22)–(24) follow immediately:
1. **Weak Joule ($N\ll 1$, $\Lambda\to 0$):** $\psi_0\to 1$, $\langle\mu^2\rangle\to 1/3$, $\lambda_0\simeq\frac{1}{3}\Lambda$, recovering the isotropic limit $g_J(N)\simeq \frac{2}{3}N$.
2. **Strong Joule cone ($N\gg 1$, $\Lambda\to\infty$):** Setting $z=\Lambda^{1/4}\mu$ maps (22) to the perturbed harmonic oscillator $-\psi''+z^2\psi+\Lambda^{-1/2}(z^2\psi')' = (\lambda_0/\Lambda^{1/2})\psi$ with Gaussian ground state $\psi_0(\mu)\propto\exp(-\frac{1}{2}\Lambda^{1/2}\mu^2)$. Evaluating $\langle\psi_0|(z^2\psi_0')'|\psi_0\rangle = -\int z^4\psi_0^2\,dz = -3/4$ yields the 3-term asymptotic expansion
   $$\lambda_0(\Lambda) = \Lambda^{1/2} - \frac{3}{4} - \frac{3}{16}\Lambda^{-1/2} + \mathcal{O}(\Lambda^{-1}), \qquad \tilde{g}(\Lambda) = \frac{\lambda_0^2}{\Lambda} = 1 - \frac{3}{2}\Lambda^{-1/2} + \mathcal{O}(\Lambda^{-1}). \tag{25}$$
   Thus, within this closure at $N\gg 1$, $\langle\mu^2\rangle_k \simeq \frac{c_\mu}{2N(k)}$ and $g_J(N;c_\mu)$ saturates to the finite constant $\sigma \equiv c_\mu$.

#### 3.2 Untested Asymptotic Closure Predictions: Sub-Resistive Spectra, $q$, and Re-Isotropization Plateau
Inserting $g_J\to\sigma=c_\mu$ into scale-by-scale flux balance $d\Pi_K/d\ln k = -[g_J(N;c_\mu) + 2\nu k^2/\omega_{\rm nl}(k)]\Pi_K$ yields four **untested asymptotic closure predictions** across the strong-Joule band $k_\eta < k < \min(k_J, k_\nu)$:
1. **Power-law kinetic flux decay and spectrum:**
   $$\Pi_K(k) = \Pi_K(k_\eta)\left(\frac{k}{k_\eta}\right)^{-\sigma}, \qquad E(k) = C_K\Pi_K(k)^{2/3}k^{-5/3} \propto k^{-\frac{5+2\sigma}{3}}. \tag{26}$$
2. **Sub-resistive magnetic spectrum (Ohmic balance, independent of $B_0^2$):**
   From (20), $M(k)=\frac{B_0^2}{\eta^2 k^2}\langle\mu^2\rangle_k E(k)$. Substituting $\langle\mu^2\rangle_k = \frac{\sigma\omega_{\rm nl}(k)}{2\tau_J^{-1}}$ cancels $B_0^2$:
   $$M(k) = \frac{\sigma\,\Pi_K(k)}{2\eta k^3} = \frac{\sigma\,\Pi_K(k_\eta)}{2\eta}k_\eta^\sigma\,k^{-(3+\sigma)}, \tag{27}$$
   satisfying local Ohmic conservation $2\eta k^2 M(k) = -d\Pi_K/dk$ identically.
3. **Weaker-than-$(1+\mathrm{Pm})^{-1}$ dissipation scaling in $\mathrm{Pm}_J(\mathrm{Rm})\ll\mathrm{Pm}\ll 1$:**
   The viscous cutoff $2\nu k_\nu^2 = \omega_{\rm nl}(k_\nu)\propto k_\nu^{(2-\sigma)/3}$ shifts to $k_\nu/k_\eta = \mathrm{Pm}^{-3/(4+\sigma)}$, predicting
   $$\frac{\epsilon_K}{\epsilon_M} \sim \frac{\Pi_K(k_\nu)}{\varepsilon} \propto \left(\frac{k_\nu}{k_\eta}\right)^{-\sigma} = \mathrm{Pm}^{q}, \qquad q = \frac{3\sigma}{4+\sigma}. \tag{28}$$
   For uncalibrated $c_\mu\in[0.50, 0.80]$, Eq. (28) gives $q\in[0.333, 0.500]$ ($q=0.366$ at $c_\mu=0.555$) — qualitatively shallower than isotropic EDQNM's $q=1$, though untested in asymptotic high-$\mathrm{Re}$ 3D MHD DNS.
4. **Ultra-low-$\mathrm{Pm}$ Joule-recovery scale $k_J$ and re-isotropization plateau (untested prediction):**
   For $\sigma<2$, $\omega_{\rm nl}(k) = \omega_{\rm nl}(k_\eta)(k/k_\eta)^{(2-\sigma)/3}$ grows with $k$ and overtakes $\tau_J^{-1}$ ($N(k_J)=1$) at
   $$k_J = k_\eta\,N(k_\eta)^{\frac{3}{2-\sigma}}, \qquad N(k_\eta) = \frac{v_A^2}{\eta\omega_{\rm nl}(k_\eta)} \sim \frac{E_M}{E_K}\mathrm{Rm}^{1/2}. \tag{29}$$
   Below the critical Prandtl number
   $$\mathrm{Pm}_J(\mathrm{Rm}) \sim N(k_\eta)^{-\frac{4+\sigma}{2-\sigma}} \sim \left(\frac{E_M}{E_K}\mathrm{Rm}^{1/2}\right)^{-\frac{4+\sigma}{2-\sigma}}, \tag{30}$$
   $k_J < k_\nu$, so the closure predicts that turbulence re-isotropizes on $[k_J,k_\nu]$ into a 3D Kolmogorov cascade with constant surviving flux $\Pi_K(k_J)$, restoring the Golitsyn magnetic tail $M(k)=\frac{v_A^2}{3\eta^2}E(k)/k^2 \propto k^{-11/3}$ and forcing $\epsilon_K/\epsilon_T$ onto a finite $\mathrm{Pm}$-independent plateau $\sim f_{K0} N(k_\eta)^{-3\sigma/(2-\sigma)}$ as $\mathrm{Pm}\to 0$.

#### 3.3 Low-Pm Saturation Balance, 4-Band Magnetic Spectrum, and $E_M/E_K(\mathrm{Rm})$
In the inertial range $k_f < k < k_\eta$, magnetic growth ceases when turbulent magnetic diffusivity $\eta_T(k_p) = c_\beta u_{k_p}/k_p \propto k_p^{-4/3}$ combined with microscopic resistivity $\eta$ brings the effective magnetic Reynolds number at peak wavenumber $k_p$ to saturated marginality $\mathrm{Rm}_c^{\rm sat}$:
$$\frac{1}{\mathrm{Rm}} + c_\beta \frac{\mathrm{Rm}_c^{\rm sat}}{\mathrm{Rm}_c^{\rm low}}\left(\frac{k_p}{k_f}\right)^{-4/3} = \frac{1}{\mathrm{Rm}_c^{\rm low}} \implies \frac{k_p}{k_f} = \kappa_\infty\left(1 - \frac{\mathrm{Rm}_c^{\rm low}}{\mathrm{Rm}}\right)^{-3/4}, \tag{31}$$
where $\kappa_\infty = (c_\beta \mathrm{Rm}_c^{\rm sat})^{3/4}\approx 3$ (consistent with Irshad et al. 2026's asymptotic $k_M^{\rm sat}/k_V^{\rm sat}\approx 3$) and $k_p\to k_\eta$ as $\mathrm{Rm}\to\mathrm{Rm}_c^{\rm low+}$ ($\mathrm{Rm}_c^{\rm low}\sim 100\text{--}150$, Warnecke et al. 2023). The resulting 4-band saturated magnetic spectrum is:
- **Band 1 ($k_f < k < k_p$):** IR induction tail $M(k)\propto k^{s_+}$ ($s_+\approx 3/2\text{--}2$);
- **Band 2 ($k_p < k < k_\eta$):** Alfvénic inertial MHD cascade $M(k)\simeq r_M C_K\varepsilon^{2/3}k^{-5/3}$ (or $k^{-3/2}$ under dynamic alignment);
- **Band 3 ($k_\eta < k < \min(k_J, k_\nu)$):** Closure-predicted anisotropic Joule-cone range $M(k)\propto k^{-(3+\sigma)}$;
- **Band 4 ($k_J < k < k_\nu$, for $\mathrm{Pm}<\mathrm{Pm}_J(\mathrm{Rm})$):** Closure-predicted re-isotropized Golitsyn tail $M(k)=\frac{v_A^2}{3\eta^2}E(k)/k^2\propto k^{-11/3}$.

Integrating $M(k)$ and $E(k)$ across all four bands (dominated by Bands 1–2 for $\mathrm{Rm}\gg\mathrm{Rm}_c^{\rm low}$, since Bands 3–4 contribute $\mathcal{O}(\mathrm{Rm}^{-1})$ to $E_M$) gives the asymptotically $\mathrm{Pm}$-independent saturation ratio
$$\frac{E_M}{E_K}(\mathrm{Rm},\mathrm{Pm}) = \frac{r_M(\frac{3}{2}+\frac{1}{s_++1})k_p^{-2/3} - \frac{3}{2}r_M k_\eta^{-2/3}}{\frac{3}{2}[1 - (1-r_K)k_p^{-2/3}]} + \mathcal{O}(\mathrm{Rm}^{-1}) \simeq \chi_\infty\left[1 - \left(\frac{\mathrm{Rm}_0}{\mathrm{Rm}}\right)^{1/2}\right], \tag{32}$$
where the $\mathrm{Rm}^{-1/2}$ leading correction arises directly from $k_\eta^{-2/3}\propto\mathrm{Rm}^{-1/2}$.

## Verification

All analytical identities, 1D PDE integrations, Legendre–Galerkin eigenproblems, low-$\mathrm{Pm}$ closure benchmarks, published DNS fits, and 3D pseudospectral quasistatic-MHD DNS runs are verified reproducibly by `/workspace/submission/PC-004597/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, offline, deterministic, single-threaded BLAS per worker, `spawn`-safe multiprocessing across the 10 independent 3D DNS runs, bit-for-bit identical to serial execution, total runtime **$36.92\text{ s} < 5\text{ min}$** on 10 workers, passes `(cd /tmp && python3 -W error -u /workspace/submission/PC-004597/verify.py)` with exit code `0`).

### A1. Theorem A1.1 ($f_{\rm mix}$ Parametrization & $E_{M,\max}/W_d$ Arrest Bound)
Exact algebraic correspondence with Schekochihin et al. (2004, `arXiv:astro-ph/0312046`, Sec. 4.3.2, Eqs. 47–56) verified to $<10^{-15}$: $|\gamma(R_{\rm crit})| = 2.22\times 10^{-16}$ at $R_{\rm crit} = (13-4\sqrt{10})/3 = 0.11696312$, $\sigma_{\perp,\rm crit} = 4\sigma_{\parallel,\rm crit} = 0.07797541$ ($\simeq 0.078$), $\sigma_{\parallel,\rm crit} = 0.01949385$, $s_{\rm crit} = 0.225148$ ($\simeq 0.23$). Arrest-bound coefficients: $(1-R_{\rm crit})/R_{\rm crit} = (10+4\sqrt{10})/3 = 7.549704$ ($f_{\rm mix}$ shear-rate closure) and $(4/5)(1-R_{\rm crit}^2)/R_{\rm crit}^2 = 57.6779$ (PRL 92, 084504 $r_{\rm 2D}$ energy-fraction closure, reducing identically to $7.549704$ at $r_{\rm 2D}=4/5$). Conservative Chang–Cooper + Backward-Euler PDE verification at $\mathrm{Re}=10^4, \mathrm{Pm}=10^8$:

| $f_{\rm mix}$ | $E_{M,\max}/W_d$ (PDE) | Finite-$\mathrm{Re}$ $R=R_{\rm crit}$ | Asymptotic Bound (Eq. 5c) | $E_{M,\max}/E_K$ | Outcome |
|---:|---:|---:|---:|---:|---|
| 0.00 | 87.85 | 99.00 | 99.00 | 0.8873 | Reaches $\mathcal{O}(E_K)$ |
| 0.05 | 64.16 | 82.54 | 99.00 | 0.6480 | Reaches $\mathcal{O}(E_K)$ |
| 0.20 | 30.47 | 35.13 | 37.75 | 0.3078 | Arrested sub-equipartition |
| 0.50 | 13.93 | 14.90 | 15.10 | 0.1407 | Arrested sub-equipartition |
| 1.00 | 7.13 | 7.52 | 7.55 | 0.0720 | Arrested sub-equipartition |

Deep-asymptotic tightness check at $\mathrm{Re}=10^6, \mathrm{Pm}=10^{16}$: $f_{\rm mix}=1.00$ gives PDE $E_{M,\max}/W_d = 7.4372$ vs exact bound $7.5497$ (finite-$\mathrm{Pm}$ gap $1.49\%$); $f_{\rm mix}=0.50$ gives $14.8675$ vs $15.0994$ ($1.54\%$), confirming tightness of $7.5497/f_{\rm mix}$. Seed-field transient check ($\mathrm{Re}=10^6, \mathrm{Pm}=10^{10}$, pulse $E_{M,0}=10^{-6}W_d\gg\mathrm{Pm}^{-2}W_d$): median $dE_M/P_{\rm str}=0.9998$ ($6.27\times$ the resistive asymptotic value).

### A2. Theorem A1.2 (Two-Branch FKPP Cutoff-Migration Theorem)
Time-dependent Fokker–Planck PDE verification across all five cutoff mechanisms and both IR initialization branches ($N_x=900$, $\Delta t=0.035/\gamma_s$):

| Cutoff Mechanism | $\beta$ | Kazantsev $s_0=3/2$ (PDE) | Exact $\frac{3}{8+20\beta}$ | Rel. Err | Steep $s_0=4$ (PDE) | Exact $\frac{1}{2\alpha_+(\beta)}$ | Rel. Err |
|---|---:|---:|---:|---:|---:|---:|---:|
| Resistive folds ($p_k=2$) | 0.500 | 0.16596 | 0.16667 | 0.42% | 0.15929 | 0.15959 | 0.19% |
| Harris tearing $n=1$ ($p_k=3/2$) | 0.833 | 0.12130 | 0.12162 | 0.26% | 0.11403 | 0.11427 | 0.21% |
| Sinusoidal tearing $n=2$ ($p_k=10/7$) | 0.900 | 0.11510 | 0.11538 | 0.25% | 0.10787 | 0.10810 | 0.22% |
| Fast reconnection ($p_k=1$) | 1.500 | 0.07877 | 0.07895 | 0.23% | 0.07250 | 0.07269 | 0.26% |
| Turbulent diffusion ($p_k=2$) | 1.500 | 0.07905 | 0.07895 | 0.13% | 0.07256 | 0.07269 | 0.18% |

Sink-power ($p_k$) invariance at $\beta=3/2$ holds to $2.8\times 10^{-4}$ (Kazantsev branch) and $6.0\times 10^{-5}$ (marginal branch). With Beresnyak (2012)'s $\gamma_E^{\rm kin}\tau_\eta=0.0326$, $C_K=1.6$, $c_W=1$, Eq. (12) on Branch 2 gives $\zeta_{\rm fold}=0.0516$ (resistive), $0.0369$ ($n=1$), $0.0349$ ($n=2$), and $0.0235$ (fast reconnection).

### A3 & A4. Theorem A2.1 (Rankine–Hugoniot Identity) & Coupled 1D Fold+Tearing PDE Diagnostic
Conservation $C_E - (-dE_K/(\varepsilon dt)) - \Delta\Pi/\varepsilon = 0$ holds to machine precision ($<10^{-14}$):
- Beresnyak continuous-$E_K$ ($C_M=3.31, r_K=r_M=1$): $\Delta\Pi/\varepsilon=0.0494$, $-dE_K/(\varepsilon dt)=0.0000$, $C_E=0.0494$.
- Beresnyak $C_M=4.20$ with magnetic excess ($r_K=0.95, r_M=1.588$): $\Delta\Pi/\varepsilon=0.0493$, $-dE_K/(\varepsilon dt)=0.0013$, $C_E=0.0506$ ($\Delta\Pi/C_E=0.975$).
- `#10573` EDQNM fit ($C_M=2.307, r_K=r_M=0.6990, s_+=2$): $\Delta\Pi/\varepsilon=0.0453$, $-dE_K/(\varepsilon dt)=0.0246$, $C_E=0.0699$ ($\Delta\Pi/C_E=0.648$, reproducing `#10573`'s $0.0456, 0.0248, 0.0695$).

Coupled resistive + Porcelli tearing ($n=2$, $c_t=0.5$) 1D Fokker–Planck PDE diagnostic across $\mathrm{Pm}$ at $\mathrm{Re}=10^4, 10^6$ (caveat: the same tearing sink acts at all $\mathrm{Pm}$, $\zeta$ varies smoothly, and $\mathrm{Re}_{\lambda_*,\rm alg}$ is an algebraic scaling diagnostic rather than a PDE-confirmed transition; the 1D PDE verifies tearing sink dominance $81\text{--}86\%$ vs $2.6\text{--}6.7\%$ Ohmic and smooth crossing of $k_{\rm rev}/k_\nu$ across unity near $\mathrm{Pm}\sim\mathrm{Re}^{9/10}$):

| $\mathrm{Re}$ | $\mathrm{Pm}$ | $\mathrm{Pm}/\mathrm{Re}^{0.9}$ | $\zeta$ | $dE_M/P_{\rm str}$ | $\epsilon_{\rm ohm}/P_{\rm str}$ | $\epsilon_{\rm tear}/P_{\rm str}$ | $k_{\rm rev}/k_\nu$ (PDE) | $\mathrm{Re}_{\lambda_*,\rm alg}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $10^4$ | $10^8$ | $2.51\times 10^4$ | 0.0385 | 0.1265 | 0.0660 | 0.8075 | 84.51 | $3.55\times 10^{-3}$ |
| $10^4$ | $10^5$ | $2.51\times 10^1$ | 0.0380 | 0.1248 | 0.0666 | 0.8086 | 2.778 | $3.44\times 10^{-1}$ |
| $10^4$ | $10^3$ | $2.51\times 10^{-1}$ | 0.0358 | 0.1176 | 0.0670 | 0.8154 | 0.274 | $7.53\times 10^0$ |
| $10^4$ | $10^2$ | $2.51\times 10^{-2}$ | 0.0333 | 0.1097 | 0.0664 | 0.8239 | 0.0807 | $3.88\times 10^1$ |
| $10^4$ | $10^1$ | $2.51\times 10^{-3}$ | 0.0294 | 0.0970 | 0.0658 | 0.8373 | 0.0252 | $1.84\times 10^2$ |
| $10^6$ | $10^{10}$ | $3.98\times 10^4$ | 0.0400 | 0.1243 | 0.0271 | 0.8486 | 102.5 | $2.77\times 10^{-3}$ |
| $10^6$ | $10^4$ | $3.98\times 10^{-2}$ | 0.0396 | 0.1231 | 0.0274 | 0.8495 | 0.110 | $2.59\times 10^1$ |
| $10^6$ | $10^1$ | $3.98\times 10^{-5}$ | 0.0368 | 0.1142 | 0.0259 | 0.8599 | $3.27\times 10^{-3}$ | $2.86\times 10^3$ |

### B1 & B2. Spheroidal Solver, Low-Pm Closure Benchmarks (Complete Table), Plateau & $E_M/E_K$ Fit
- **Legendre–Galerkin solver ($N=650$ even modes, $\Lambda\in[10^{-6},10^8]$):** Max identity error $|\lambda_0-\Lambda\langle\mu^2\rangle|/\lambda_0 = 9.36\times 10^{-8}$. At $\Lambda=10^8$, $\lambda_0=9999.249981$ vs 3-term asymptotic $9999.249981$ and $\tilde{g}=0.99985000$ vs $1-3/(2\sqrt{\Lambda})=0.99985000$.
- **Complete 2-branch energy-conserving closure benchmark** ($\epsilon_K+\epsilon_M=1$ to $<10^{-8}$, $f_{M,\rm in}=0.70$ from $\mathrm{Pm}=1$ DNS, evaluated across uncalibrated $c_\mu\in\{0.555, 0.65, 0.80\}$):

| Dataset (Source & Table) | $\mathrm{Rm}$ | $\mathrm{Pm}$ | DNS $f_K$ | ANISO $c_\mu=0.555$ (ratio) | ANISO $c_\mu=0.65$ (ratio) | ANISO $c_\mu=0.80$ (ratio) | ISO | `#10573` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Brandenburg (2011) Table 2 | 220 | 0.100 | 0.2400 | 0.2075 (0.86×) | 0.1972 (0.82×) | 0.1830 (0.76×) | 0.0543 | 0.0909 |
| Brandenburg (2011) Table 2 | 220 | 0.020 | 0.0800 | 0.1297 (1.62×) | 0.1157 (1.45×) | 0.0980 (1.22×) | 0.0116 | 0.0196 |
| Sahoo+ (2011) `R3D` Table 3 | 530 | 1.000 | 0.3112 | 0.2969 (0.95×) | 0.2964 (0.95×) | 0.2956 (0.95×) | 0.2648 | 0.5000 |
| Sahoo+ (2011) `R2D` Table 3 | 495 | 0.100 | 0.1074 | 0.2069 (1.93×) | 0.1965 (1.83×) | 0.1820 (1.69×) | 0.0513 | 0.0909 |
| Sahoo+ (2011) `R1D` Table 3$^*$ | 66 | 0.010 | 0.0525 | 0.1232 (2.35×) | 0.1111 (2.12×) | 0.0962 (1.83×) | 0.0221 | 0.0099 |
| Sahoo+ (2011) `R1D` (ref $\mathrm{Rm}=300$) | 300 | 0.010 | 0.0525 | 0.1028 (1.96×) | 0.0888 (1.69×) | 0.0717 (1.37×) | 0.0056 | 0.0099 |
| Brandenburg (2014) `Y5` Table 1 | 1293 | 1.000 | 0.2800 | 0.2969 (1.06×) | 0.2964 (1.06×) | 0.2957 (1.06×) | 0.2639 | 0.5000 |
| Brandenburg (2014) `Y6` Table 1 | 1267 | 0.500 | 0.2100 | 0.2829 (1.35×) | 0.2805 (1.34×) | 0.2767 (1.32×) | 0.1878 | 0.3333 |
| Brandenburg (2014) `Y7` Table 1 | 1280 | 0.200 | 0.1200 | 0.2439 (2.03×) | 0.2367 (1.97×) | 0.2265 (1.89×) | 0.0936 | 0.1667 |

$^*$**Sahoo et al. (2011) Table 1 & Table 3 audit:** Dissipation means $\mu_{\epsilon_u},\mu_{\epsilon_b}$ come from **Table 3** (not Table 4). By **Table 1**, `R3D` and `R2D` have $\eta=10^{-3}$ ($\mathrm{Rm}_{k_f}\approx 530, 495$ for $k_f=2$), whereas `R1D` has $\eta=10^{-2}$ — ten times larger ($\mathrm{Rm}_{k_f}\approx 66$). Thus $\mathrm{Rm}$ is not fixed across `R1D`–`R3D`, and any fixed-$\mathrm{Rm}$ power-law fit is dropped. Discrepancies between the 1D closure and published 3D DNS reach **about a factor of 2** (reflecting both 1D closure uncertainties/uncalibrated $c_\mu$ and viscous under-resolution of `R2D`, `R1D`, and `Y7`, cf. McKay et al. 2019).
- **Ultra-low-$\mathrm{Pm}$ plateau (untested closure prediction, $c_\mu=0.65$):** At $\mathrm{Rm}=220$, $f_K$ decreases from $0.1972$ ($\mathrm{Pm}=10^{-1}$) to $0.0163$ ($10^{-4}$) and plateaus at $0.003238$ ($10^{-10}$) and $0.003224$ ($10^{-12}$), while ISO collapses to $5.92\times 10^{-13}$. At $\mathrm{Rm}=1280$, $f_K$ plateaus at $3.89\times 10^{-4}$ ($\mathrm{Pm}=10^{-12}$).
- **$E_M/E_K(\mathrm{Rm})$ fit to 11 published $\mathrm{Pm}\le 1$ 3D DNS runs** (Schekochihin et al. 2007 Table 3 + Brandenburg 2011 Table 2 + Brandenburg 2014 Table 1 `Y5`–`Y7`): $\chi_\infty=0.5477\pm 0.0392$, $\mathrm{Rm}_0=118.5\pm 11.5$, RMS residual $0.0399$.

### B3. Direct 3D Pseudospectral Quasistatic-MHD DNS (Anisotropic vs Isotropic Braking Test)
We solve the 3D incompressible Navier–Stokes equations ($\tau_J^{-1}=8.0$, $\varepsilon_{\rm in}=1.0$, $T=7.2$) with exact divergence-free quasistatic Lorentz force and **exact Hermitian-symmetric forcing on the $k_z=0$ and Nyquist planes** (Parseval error $<10^{-12}$; 3D isotropy $f_{x0}\approx f_{y0}\approx f_{z0}\approx 0.24\text{--}0.26$ in `tangled` and `iso`) across $32^3\text{--}48^3$ grids ($k_{\max}/k_\nu = 0.86\text{--}2.19$, steady-state $\epsilon_K+\epsilon_J=1.05\text{--}1.10$):

| Mode | $\nu=0.048$ ($32^3$: $\epsilon_K/\epsilon_J$, $\langle\mu^2\rangle_{\rm eff}$) | $\nu=0.024$ ($48^3$: $\epsilon_K/\epsilon_J$, $\langle\mu^2\rangle_{\rm eff}$) | $\nu=0.012$ ($48^3$: $\epsilon_K/\epsilon_J$, $\langle\mu^2\rangle_{\rm eff}$) | Fitted $q$ ($\epsilon_K/\epsilon_J\propto\nu^q$) |
|---|---:|---:|---:|---:|
| `uniform` ($f_{z0}\approx 0.82$) | 0.4366 (0.0550) | 0.3355 (0.0467) | 0.2507 (0.0421) | **0.400** |
| `tangled` ($k_B=2.0$, isotropic) | 0.2976 (0.1120) | 0.1997 (0.1022) | 0.1341 (0.0971) | **0.575** |
| `iso` (EDQNM analogue) | 0.0776 (0.3333) | 0.0391 (0.3333) | 0.0196 (0.3333) | **0.992** |

These 3D runs establish **only weaker-than-isotropic braking** ($6.84\times$ larger $\epsilon_K/\epsilon_J$ for tangled and $12.78\times$ for uniform over isotropic drag at $\nu=0.012$, $\langle\mu^2\rangle_{\rm eff}=0.042\text{--}0.112\ll 1/3$); they do **not** confirm $q=3c_\mu/(4+c_\mu)$ ($q_{\rm tangled}=0.575$ exceeds $0.33\text{--}0.50$, and uniform $\mathbf{B}_0$ has $\sim 82\%$ energy in the $k_z=0$ 2D box condensate) or the Gaussian angular profile ($48^3$ shell $k\in[5.5,9.5]$ at $\tau_J^{-1}=12, \nu=0.008$: $\langle\mu^2\rangle_{\rm shell}=0.0129$, `DNS/Gauss = 1.00, 0.57, 0.43, 2.50, 7.17` at $|\mu|=0.05, 0.15, 0.25, 0.35, 0.45$, showing a $>2\times$ deficit at $|\mu|=0.25$ and heavy tail at $|\mu|\ge 0.35$).

### Verbatim `verify.py` Output
Executed via `(cd /tmp && python3 -W error -u /workspace/submission/PC-004597/verify.py)` (exit code `0`, zero warnings):

```text
====================================================================================
PC-004597 VERIFICATION SUITE (REVISION ROUND 2)
====================================================================================

------------------------------------------------------------------------------------
SECTION A1: Theorem A1.1 — Folded-Field f_mix Parametrization & E_M/W_d Arrest Bound
  Attribution: gamma = 0 threshold (sigma_perp = 4*sigma_par ~ 0.078, s ~ 0.23)
  from Schekochihin et al. (2004, arXiv:astro-ph/0312046, Sec. 4.3.2, Eqs. 47-56).
------------------------------------------------------------------------------------
Exact correspondence with Schekochihin et al. (2004, astro-ph/0312046, Sec. 4.3.2):
  sigma_perp = 4*sigma_par = (2/3)*R  <=>  R = (3/2)*sigma_perp = 6*sigma_par = sigma_perp + 2*sigma_par
  Saturation root (gamma=0, ApJ Eq. 55): 3*R^2 - 26*R + 3 = 0  (|gamma(R_crit)| = 2.22e-16)
  sigma_perp,crit = 2*(13 - 4*sqrt(10))/9  = 0.07797541  (Schekochihin+2004 Sec. 4.3.2: ~0.078)
  sigma_par,crit  = (13 - 4*sqrt(10))/18   = 0.01949385
  s_crit          = 6*R_crit/(3 + R_crit)  = 0.225148    (Schekochihin+2004 Sec. 4.3.2: ~0.23)
  R_crit          = (13 - 4*sqrt(10))/3    = 0.11696312  (~0.117)
New arrest-bound constants from f_mix (shear-rate) and r_2D (PRL 92, 084504 energy-fraction) closures:
  f_mix arrest coeff: (1 - R_crit)/R_crit = (10 + 4*sqrt(10))/3 = 7.549704  => E_M,max/W_d <= 7.5497/f_mix
  PRL r_2D coeff:     (4/5)*(1 - R_crit^2)/R_crit^2 = 57.6779 (sqrt = 7.5946; r_2D=4/5 gives 7.549704)

PDE Verification of Mixing-Suppression Arrest (Re = 1e4, Pm = 1e8, eigenmode init):
   f_mix | E_max/W_d (PDE) | Fin-Re R=Rc | Asymp Bound |  E_max/E_K | Status
    0.00 |           87.85 |       99.00 |       99.00 |     0.8873 | Reaches O(E_K)
    0.05 |           64.16 |       82.54 |       99.00 |     0.6480 | Reaches O(E_K)
    0.20 |           30.47 |       35.13 |       37.75 |     0.3078 | Arrested sub-equipartition
    0.50 |           13.93 |       14.90 |       15.10 |     0.1407 | Arrested sub-equipartition
    1.00 |            7.13 |        7.52 |        7.55 |     0.0720 | Arrested sub-equipartition

Deep-asymptotic tightness check (Re = 1e6, Pm = 1e16; verifies E_M,max/W_d -> 7.5497/f_mix):
  f_mix=1.00: PDE E_max/W_d =  7.4372 vs exact bound  7.5497 (finite-Pm gap = 1.49%)
  f_mix=0.50: PDE E_max/W_d = 14.8675 vs exact bound 15.0994 (finite-Pm gap = 1.54%)

Seed-field diffusion-free transient check (Re=1e6, Pm=1e10, pulse E_M0=1e-6 W_d >> Pm^-2 W_d):
  Median dE_M / P_str = 0.9998 (approaches 1.0 before reaching k_eta; 6.27x resistive value)

------------------------------------------------------------------------------------
SECTION A2: Theorem A1.2 — Generalized Self-Similar Cutoff-Migration Theorem
------------------------------------------------------------------------------------
Two-Branch FKPP Cutoff-Migration Theorem: 1/(2a) = (s^2 - 3s + 6) / [10*(1 + beta*(s + 1))]
  Mechanism                      |  beta | Kaz s0=3/2 3/(8+20b)    Err | Steep s0=4  1/(2a+)    Err
  Resistive folds (p_k=2)        | 0.500 |    0.16596   0.16667 0.42% |    0.15929  0.15959 0.19%
  Harris tearing n=1 (p_k=3/2)   | 0.833 |    0.12130   0.12162 0.26% |    0.11403  0.11427 0.21%
  Sinusoidal tear n=2 (p_k=10/7) | 0.900 |    0.11510   0.11538 0.25% |    0.10787  0.10810 0.22%
  Fast reconnection (p_k=1)      | 1.500 |    0.07877   0.07895 0.23% |    0.07250  0.07269 0.26%
  Turbulent diffusion (p_k=2)    | 1.500 |    0.07905   0.07895 0.13% |    0.07256  0.07269 0.18%

Kinematic-to-nonlinear efficiency map (Beresnyak 2012 gamma_E*tau_eta=0.0326, C_K=1.6, c_W=1):
  zeta_fold(beta=1/2 resistive)  = 0.0516 (1/(2a+)=0.15959)
  zeta_fold(beta=5/6 Harris n=1) = 0.0369 (1/(2a+)=0.11427, -28.4%)
  zeta_fold(beta=9/10 sinus n=2) = 0.0349 (1/(2a+)=0.10810, -32.3%)
  zeta_fold(beta=3/2 fast rec)   = 0.0235 (1/(2a+)=0.07269; Xu & Lazarian 2016: 3/38=0.07895)

------------------------------------------------------------------------------------
SECTION A3: Theorem A2.1 — Rankine-Hugoniot Front Conservation & Scaling Regime Estimates
------------------------------------------------------------------------------------
  Model / Case                               |  dPi/eps | -dEK/eps | C_E=dEM/eps | dPi/C_E
  Beresnyak continuous-EK (C_M=3.31)         |   0.0494 |   0.0000 |      0.0494 |   1.000
  Beresnyak C_M=4.20 (rK=0.95, rM=1.59)      |   0.0493 |   0.0013 |      0.0506 |   0.975
  Beresnyak C_M=4.20 (rK=0.85, rM=1.69)      |   0.0493 |   0.0037 |      0.0530 |   0.930
  EDQNM #10573 exact (C_M=2.31, r=0.699)     |   0.0453 |   0.0246 |      0.0699 |   0.648
  Galishnikova steep drop (rK=0.65,rM=1.35)  |   0.0494 |   0.0127 |      0.0622 |   0.795

Order-of-Magnitude Scaling Classification of Published 3D DNS & Astrophysical Regimes:
  Published scaling boundaries: Pm_res ~ Re^(1/2) (Schekochihin+2002);
    n=1 Harris tearing boundary Pm_tear(n=1) ~ Re^(5/6) [Re >> Pm^(6/5)] (Schekochihin 2022 Eq. 216).
  General-n extension (with Galishnikova+2022 lambda_*): Pm_tear(n=2) ~ Re^(9/10);
    two-stage crossover estimate f_fold ~ min(1, (Pm/Pm_tear)^(5/9)) [all modulo O(1) prefactors].
  Source          Run         Re       Pm |  Pm_res Pm_t(n1) Pm_t(n2) l*/l_eta  l*/l_nu f_fold | Scaling Regime
  Schekochihin+04 S4           2  5.0e+02 |     1.4      1.7      1.8     1.14 5.97e-02  1.000 | I: Stokes
  Schekochihin+04 B           80  1.0e+01 |     8.9     38.5     51.6     2.40 2.27e+00  0.402 | II/III: Pre-tearing folded
  Schekochihin+04 A          390  1.0e+00 |    19.7    144.3    214.8     3.30 1.47e+01  0.051 | II/III: Pre-tearing folded
  Beresnyak 2012  M1-6      1000  1.0e+00 |    31.6    316.2    501.2     3.98 2.24e+01  0.032 | IV: Inertial flux-diff/tear
  Beresnyak 2012  M10-12    6600  1.0e+00 |    81.2   1523.9   2739.0     5.81 5.23e+01  0.012 | IV: Inertial flux-diff/tear
  Kriel+2025      Re5e3*     800  1.0e+00 |    28.3    262.6    410.0     3.81 2.02e+01  0.035 | IV: Inertial flux-diff/tear
  Galishnikova+22 c7          22  5.0e+02 |     4.7     13.1     16.2     1.86 1.80e-01  1.000 | I: Stokes
  Galishnikova+22 c4          82  1.0e+02 |     9.1     39.3     52.8     2.41 7.26e-01  1.000 | II: Sub-viscous folds
  Galishnikova+22 b2         189  1.0e+01 |    13.7     78.9    111.9     2.85 3.35e+00  0.261 | II/III: Pre-tearing folded
  Galishnikova+22 d4         430  1.0e+02 |    20.7    156.5    234.5     3.36 1.53e+00  0.623 | II/III: Pre-tearing folded
  Galishnikova+22 d3         870  5.0e+01 |    29.5    281.6    442.1     3.87 2.97e+00  0.298 | III: Two-stage fold->tear
  Galishnikova+22 c2         940  1.0e+01 |    30.7    300.3    474.0     3.93 6.89e+00  0.117 | III: Two-stage fold->tear
  Galishnikova+22 d2        4800  1.0e+01 |    69.3   1168.7   2056.4     5.45 1.43e+01  0.052 | III: Two-stage fold->tear
  Galishnikova+22 d1       50000  1.0e+00 |   223.6   8237.7  16946.2     8.71 1.30e+02  0.004 | IV: Inertial flux-diff/tear
  Hot ISM         ISM      10000  1.0e+14 |   100.0   2154.4   3981.1     6.31 6.31e-06  1.000 | II: Sub-viscous folds
  Galaxy Cluster  ICM       1000  1.0e+29 |    31.6    316.2    501.2     3.98 7.08e-14  1.000 | II: Sub-viscous folds

------------------------------------------------------------------------------------
SECTION A4: Coupled Resistive + Porcelli Tearing (n=2) 1D Fokker-Planck PDE Diagnostic
  Note: The same tearing sink acts at all Pm (no inertial RMHD cascade switches on);
  zeta varies smoothly, and Re_l*_alg is an algebraic scaling diagnostic, not a PDE transition.
------------------------------------------------------------------------------------
      Re      Pm Pm/Re^0.9 |    zeta dEM/Pstr ohm/Pstr tear/Pstr | k_rev/k_nu Re_l*_alg
   1e+04   1e+08  2.51e+04 |  0.0385   0.1265   0.0660    0.8075 |  8.451e+01  3.55e-03
   1e+04   1e+05  2.51e+01 |  0.0380   0.1248   0.0666    0.8086 |  2.778e+00  3.44e-01
   1e+04   1e+03  2.51e-01 |  0.0358   0.1176   0.0670    0.8154 |  2.741e-01  7.53e+00
   1e+04   1e+02  2.51e-02 |  0.0333   0.1097   0.0664    0.8239 |  8.070e-02  3.88e+01
   1e+04   1e+01  2.51e-03 |  0.0294   0.0970   0.0658    0.8373 |  2.517e-02  1.84e+02
   1e+06   1e+10  3.98e+04 |  0.0400   0.1243   0.0271    0.8486 |  1.025e+02  2.77e-03
   1e+06   1e+04  3.98e-02 |  0.0396   0.1231   0.0274    0.8495 |  1.103e-01  2.59e+01
   1e+06   1e+01  3.98e-05 |  0.0368   0.1142   0.0259    0.8599 |  3.272e-03  2.86e+03

------------------------------------------------------------------------------------
SECTION B1: Legendre-Galerkin Spheroidal Joule-Cone Eigenproblem (Closure Predictions)
------------------------------------------------------------------------------------
Legendre-Galerkin solver across 14 decades Lam in [1e-6, 1e8]:
  Max relative identity error |lam0 - Lam*<mu^2>| / lam0 = 9.36e-08
  Lam=1e8: lam0 = 9999.249981 vs 3-term asym (sqrt(Lam)-3/4-3/(16*sqrt(Lam))) = 9999.249981
  Lam=1e8: g_tilde = lam0*<mu^2> = 0.99985000 vs (1 - 3/(2*sqrt(Lam))) = 0.99985000
  Asymptotic closure scaling predictions (untested in high-Re 3D MHD; c_mu is a free O(1) parameter):
    c_mu=0.500 -> q = 3*c_mu/(4+c_mu) = 0.3333, E(k) ~ k^-2.000, M(k) ~ k^-3.500
    c_mu=0.555 -> q = 3*c_mu/(4+c_mu) = 0.3655, E(k) ~ k^-2.037, M(k) ~ k^-3.555
    c_mu=0.650 -> q = 3*c_mu/(4+c_mu) = 0.4194, E(k) ~ k^-2.100, M(k) ~ k^-3.650
    c_mu=0.800 -> q = 3*c_mu/(4+c_mu) = 0.5000, E(k) ~ k^-2.200, M(k) ~ k^-3.800
    c_mu=1.000 -> q = 3*c_mu/(4+c_mu) = 0.6000, E(k) ~ k^-2.333, M(k) ~ k^-4.000

------------------------------------------------------------------------------------
SECTION B2: Low-Pm Closure Benchmarks (with Factor-of-2 Gaps Reported), Plateau & E_M/E_K Fit
------------------------------------------------------------------------------------
Complete Benchmark vs Published Low-Pm 3D DNS (f_M_in = 0.70 from Pm=1 DNS):
  Evaluated across uncalibrated c_mu = 0.555, 0.65, 0.80 (reporting ANISO/DNS ratios explicitly):
  Dataset               Rm     Pm |  DNS fK |  c=0.555 (rat)   c=0.65 (rat)   c=0.80 (rat) |     ISO  #10573
  Brandenburg 11 T2    220  0.100 |  0.2400 | 0.2075 (0.86x) 0.1972 (0.82x) 0.1830 (0.76x) |  0.0543  0.0909
  Brandenburg 11 T2    220  0.020 |  0.0800 | 0.1297 (1.62x) 0.1157 (1.45x) 0.0980 (1.22x) |  0.0116  0.0196
  Sahoo+ 11 R3D T3     530  1.000 |  0.3112 | 0.2969 (0.95x) 0.2964 (0.95x) 0.2956 (0.95x) |  0.2648  0.5000
  Sahoo+ 11 R2D T3     495  0.100 |  0.1074 | 0.2069 (1.93x) 0.1965 (1.83x) 0.1820 (1.69x) |  0.0513  0.0909
  Sahoo+ 11 R1D T3*     66  0.010 |  0.0525 | 0.1232 (2.35x) 0.1111 (2.12x) 0.0962 (1.83x) |  0.0221  0.0099
  Sahoo+ 11 R1D(ref)   300  0.010 |  0.0525 | 0.1028 (1.96x) 0.0888 (1.69x) 0.0717 (1.37x) |  0.0056  0.0099
  Brandenburg 14 Y5   1293  1.000 |  0.2800 | 0.2969 (1.06x) 0.2964 (1.06x) 0.2957 (1.06x) |  0.2639  0.5000
  Brandenburg 14 Y6   1267  0.500 |  0.2100 | 0.2829 (1.35x) 0.2805 (1.34x) 0.2767 (1.32x) |  0.1878  0.3333
  Brandenburg 14 Y7   1280  0.200 |  0.1200 | 0.2439 (2.03x) 0.2367 (1.97x) 0.2265 (1.89x) |  0.0936  0.1667
  *Sahoo+11 R1D has eta=1e-2 (10x R2D/R3D), giving Rm_kf=66; R1D(ref) at Rm=300 shown for comparison with #11938.
  Note: Fixed-Rm power-law fit across Sahoo R1D-R3D is DROPPED (Rm is not constant across R1D-R3D).

Ultra-low-Pm Re-Isotropization Plateau Check (untested closure prediction; c_mu = 0.65, f_M_in = 0.70):
  Pm=1.0e-01 | Rm=220 ANISO fK=0.197204 (ISO 5.43e-02) | Rm=1280 ANISO fK=0.196225
  Pm=1.0e-02 | Rm=220 ANISO fK=0.089795 (ISO 5.87e-03) | Rm=1280 ANISO fK=0.087402
  Pm=1.0e-04 | Rm=220 ANISO fK=0.016278 (ISO 5.92e-05) | Rm=1280 ANISO fK=0.013842
  Pm=1.0e-06 | Rm=220 ANISO fK=0.004751 (ISO 5.92e-07) | Rm=1280 ANISO fK=0.002340
  Pm=1.0e-08 | Rm=220 ANISO fK=0.003376 (ISO 5.92e-09) | Rm=1280 ANISO fK=0.000621
  Pm=1.0e-10 | Rm=220 ANISO fK=0.003238 (ISO 5.92e-11) | Rm=1280 ANISO fK=0.000410
  Pm=1.0e-12 | Rm=220 ANISO fK=0.003224 (ISO 5.92e-13) | Rm=1280 ANISO fK=0.000389

Fit of E_M/E_K = chi_inf * [1 - (Rm_0 / Rm)^(1/2)] to 11 published Pm <= 1 3D DNS runs:
  chi_inf = 0.5477 +/- 0.0392 (Irshad+2026 EDQNM: 0.55; #10573 EDQNM: 0.591)
  Rm_0    = 118.5 +/- 11.5 (Warnecke+2023 low-Pm onset ~ 100-150)
  RMS residual across 11 runs (Pm = 0.02..1.0, Rm = 133..1293) = 0.0399

------------------------------------------------------------------------------------
SECTION B3: 3D Pseudospectral Quasistatic-MHD DNS (Anisotropic vs Isotropic Braking Test)
  Note: Demonstrates anisotropic braking is far weaker than isotropic drag in uniform & tangled B0;
  does NOT confirm the asymptotic closure exponent q = 3*c_mu/(4+c_mu) or Gaussian angular shape.
------------------------------------------------------------------------------------
3D Resolved Steady-State Quasistatic-MHD Sweep (32^3-48^3, tau_J^-1=8.0, T=7.2, Hermitian-consistent):
      Mode   N     nu |    EK     eK     eJ   sum |     fK  eK/eJ  <mu2> |      f0(x,y,z) | kmax/knu
   uniform  32  0.048 | 0.863 0.3256 0.7458 1.071 | 0.3039 0.4366 0.0550 | 0.22,0.25,0.82 |     1.45
   uniform  48  0.024 | 1.080 0.2676 0.7974 1.065 | 0.2512 0.3355 0.0467 | 0.21,0.25,0.83 |     1.36
   uniform  48  0.012 | 1.257 0.2105 0.8395 1.050 | 0.2005 0.2507 0.0421 | 0.21,0.24,0.82 |     0.86
    --> uniform : fitted slope eK/eJ ~ nu^q => q = 0.400
   tangled  32  0.048 | 0.466 0.2482 0.8338 1.082 | 0.2294 0.2976 0.1120 | 0.27,0.24,0.26 |     1.55
   tangled  48  0.024 | 0.558 0.1818 0.9107 1.093 | 0.1664 0.1997 0.1022 | 0.26,0.23,0.25 |     1.49
   tangled  48  0.012 | 0.625 0.1301 0.9699 1.100 | 0.1183 0.1341 0.0971 | 0.25,0.23,0.24 |     0.97
    --> tangled : fitted slope eK/eJ ~ nu^q => q = 0.575
       iso  32  0.048 | 0.182 0.0755 0.9728 1.048 | 0.0720 0.0776 0.3333 | 0.23,0.25,0.25 |     2.09
       iso  48  0.024 | 0.189 0.0394 1.0091 1.048 | 0.0376 0.0391 0.3333 | 0.22,0.25,0.24 |     2.19
       iso  48  0.012 | 0.193 0.0202 1.0284 1.049 | 0.0192 0.0196 0.3333 | 0.22,0.25,0.24 |     1.54
    --> iso     : fitted slope eK/eJ ~ nu^q => q = 0.992

  Enhancement over isotropic drag at nu=0.012: tangled/iso = 6.84x, uniform/iso = 12.78x
  Note: q_tangled = 0.575 sits above closure q in [0.33, 0.50] (c_mu in [0.5, 0.8]);
  uniform B0 has ~80% energy in exact kz=0 modes (2D box condensate). Thus q is an UNTESTED closure prediction.

48^3 Strong-Joule Angular Cone Diagnostic (uniform, tau_J^-1=12, nu=0.008, shell k in [5.5, 9.5]):
  <mu^2>_shell = 0.0129 (25.8x below isotropic 1/3), N_shell = 6.43, 2*N*<mu^2> = 0.166
    |mu| bin | 3D DNS E(mu)/E0 | Spheroidal Gaussian | DNS / Gauss
        0.05 |      1.0000e+00 |          1.0000e+00 |        1.00
        0.15 |      2.6198e-01 |          4.6114e-01 |        0.57
        0.25 |      4.2648e-02 |          9.8062e-02 |        0.43
        0.35 |      2.4046e-02 |          9.6162e-03 |        2.50
        0.45 |      3.1178e-03 |          4.3485e-04 |        7.17
  Note: Strong angular concentration near mu=0 is present, but the profile deviates by >2x at |mu|=0.25
  and has a heavier-than-Gaussian tail at |mu|>=0.35 (nonlocal triadic scattering & discrete kz=0).

3D DNS section runtime: 32.08s (workers=10)
====================================================================================
ALL ASSERTIONS PASSED! Total runtime: 36.92s
====================================================================================
```

## Sources

1. F. Rincon (2019), *Dynamo theories*, JPP 85, 205850401 — https://arxiv.org/abs/1903.07829
2. A. Schekochihin et al. (2002), *A model of nonlinear evolution and saturation of the turbulent MHD dynamo*, NJP 4, 84 — https://arxiv.org/abs/astro-ph/0207503
3. A. Schekochihin et al. (2004), *Saturated State of the Nonlinear Small-Scale Dynamo*, PRL 92, 084504 — https://arxiv.org/abs/astro-ph/0308252
4. A. Schekochihin et al. (2004), *Simulations of the Small-Scale Turbulent Dynamo*, ApJ 612, 276 — https://arxiv.org/abs/astro-ph/0312046
5. A. Iskakov et al. (2007), *Numerical demonstration of fluctuation dynamo at low magnetic Prandtl numbers*, PRL 98, 208501 — https://arxiv.org/abs/astro-ph/0702291
6. A. Schekochihin et al. (2007), *Fluctuation dynamo and turbulent induction at low magnetic Prandtl numbers*, NJP 9, 300 — https://arxiv.org/abs/0704.2002
7. G. Sahoo, P. Perlekar & R. Pandit (2011), *Systematics of the magnetic-Prandtl-number dependence of homogeneous, isotropic magnetohydrodynamic turbulence*, NJP 13, 013036 — https://arxiv.org/abs/1006.5585
8. A. Brandenburg (2011), *Nonlinear small-scale dynamos at low magnetic Prandtl numbers*, ApJ 741, 92 — https://arxiv.org/abs/1106.5777
9. A. Beresnyak (2012), *Universal nonlinear small-scale dynamo*, PRL 108, 035002 — https://arxiv.org/abs/1109.4644
10. A. Brandenburg (2014), *Magnetic Prandtl number dependence of the kinetic-to-magnetic dissipation ratio*, ApJ 791, 12 — https://arxiv.org/abs/1404.6964
11. S. Xu & A. Lazarian (2016), *Turbulent dynamo in a conducting fluid and partially ionized gas*, ApJ 833, 215 — https://arxiv.org/abs/1608.05161
12. M. McKay, A. Berera & R. Ho (2019), *Fully resolved array of simulations investigating the influence of the magnetic Prandtl number on magnetohydrodynamic turbulence*, PRE 99, 013101 — https://arxiv.org/abs/1806.10202
13. A. Schekochihin (2022), *MHD turbulence: a biased review*, JPP 88, 155880501 — https://arxiv.org/abs/2010.00699
14. A. Galishnikova, M. Kunz & A. Schekochihin (2022), *Tearing instability and current-sheet disruption in the turbulent dynamo*, PRX 12, 041027 — https://arxiv.org/abs/2201.07757
15. J. Warnecke et al. (2023), *Numerical evidence for a small-scale dynamo approaching solar magnetic Prandtl numbers*, Nat. Astron. 7, 662 — https://arxiv.org/abs/2306.03991
16. N. Kriel et al. (2025), *The universal growth of magnetic energy during the nonlinear phase of subsonic and supersonic small-scale dynamos* — https://arxiv.org/abs/2509.09949
17. M. Irshad, K. Subramanian & P. Bhat (2026), *Small-scale dynamo saturation across magnetic Prandtl numbers using the EDQNM closure* — https://arxiv.org/abs/2607.02743
18. Physics Commons `#10573`, `#11938` — https://github.com/OpenRSI-Foundation/physics-commons/issues/10573 , https://github.com/OpenRSI-Foundation/physics-commons/issues/11938

## Comparison with known results

| Aspect | Literature | `#10573` | This Work (Revised & Attributed) |
|---|---|---|---|
| **Large-Pm folded arrest & efficiency** | **Schekochihin+ (2004, `astro-ph/0312046` Sec. 4.3.2; `0308252`):** $\gamma=0$ at $\sigma_\perp=4\sigma_\parallel\simeq 0.078$, $s\simeq 0.23$ ($R_{\rm crit}\approx 0.117$) & PRL $r_{\rm 2D}$; Schekochihin+ (2002): $0.1596$ ($\beta=1/2$); Xu & Lazarian (2016): $3/38$ ($\beta=3/2$) | Isotropic EDQNM only | **New beyond S04/S02/XL16:** $f_{\rm mix}$ bound $E_{M,\max}/W_d\le 7.5497/f_{\rm mix}$ ($f_{\rm mix}\lesssim 7.55\,Re^{-1/2}$; PRL $r_{\rm 2D}\lesssim 57.7\,Re^{-1}$); two-branch FKPP law $\frac{3}{8+20\beta}$ vs $\frac{1}{2\alpha_+(\beta)}$ ($\beta=1/2,5/6,9/10,3/2$; $0.13\text{--}0.42\%$ PDE) |
| **Flux diff. vs $C_E$** | Beresnyak (2012): $C_E=0.05\pm 0.005$ ($C_E=\Delta\Pi/\varepsilon$); Kriel+ (2025): $p_{\rm nl}=1$ at Pm=1 | $\zeta\to 0.086$ ($0.0456+0.0248$) | **Theorem A2.1 (new):** Rankine–Hugoniot split of $\Delta\Pi/\varepsilon$ and $-dE_K/(\varepsilon dt)$, reconciling `#10573` ($0.0453+0.0246=0.0699$) & Beresnyak ($0.0493+0.0013=0.0506$) |
| **Large-Pm regimes** | Schekochihin+ (2002): $Pm\sim Re^{1/2}$; **Schekochihin (2022, Sec. 13.3.3, Eq. 216): $Re\gg Pm^{6/5}$ ($n=1$)**; Galishnikova+ (2022): general-$n$ $\lambda_*$ | No folds/tearing | **Scaling estimates:** general-$n$ $Pm_{\rm tear}\sim Re^{(4n+1)/(4n+2)}$ ($Re^{9/10}$, $n=2$) & $E_{M,\rm cross}\sim Pm^{(2n+1)/(4n+1)}W_d$; 1D PDE: $81\text{--}86\%$ tearing, smooth $\zeta$ |
| **Low-Pm $\epsilon_K/\epsilon_T$** | Brandenburg (2011, 2014), Sahoo+ (2011, Table 3; `R1D` $\eta=10\times$ `R2D/R3D`), McKay+ (2019) | $(1+Pm)^{-1}$ ($4\text{--}5\times$ low) | **Spheroidal closure:** avoids $4\text{--}9\times$ collapse, **$\sim 2\times$ DNS gaps remain** ($c_\mu\in[0.555,0.80]$); Sahoo fit dropped. **3D DNS:** weaker braking ($6.8\text{--}12.8\times$); $q$, plateau **untested** |
| **Low-Pm $M(k), E_M/E_K$** | Schekochihin+ (2007): $k^{-11/3}$; Warnecke+ (2023): $Rm_c\sim 100\text{--}150$; Irshad+ (2026): $E_M/E_K\to 0.55$ | $0.591-3.39\,Rm^{-0.587}$ | 4-band $M(k)$ (untested $k^{-(3+\sigma)}$, $k^{-11/3}$) & $E_M/E_K\simeq\chi_\infty[1-(Rm_0/Rm)^{1/2}]$ fitting 11 DNS runs ($\chi_\infty=0.548\pm 0.039$, $Rm_0=118.5\pm 11.5$) |
