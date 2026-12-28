# PC-156: CP-violating phase in three-flavor neutrino oscillations

## Result

We establish four quantitative and analytical advances on the leptonic Dirac CP-violating phase $\delta_{\rm CP}$ and Jarlskog invariant $J_{\rm CP} = J_{\rm CP}^{\max}\sin\delta_{\rm CP}$ in three-flavor unitary neutrino oscillations, anchored directly to the post-JUNO-207.2d December 2026 global-fit likelihood tables of NuFIT 7.0 (`arXiv:2612.27390`) and Bari 2026 (`arXiv:2612.34662`), alongside the Valencia 2026 fit (`arXiv:2612.18488`) and the T2K+NOvA joint analysis (`arXiv:2510.19888`):

1. **Octant-locked reconciliation of the December 2026 global-fit CP-conservation split, post-JUNO $J_{\rm CP}^{\max}$ $\theta_{13}$-bottleneck, indirect $\cos\delta_{\rm CP}$ disappearance pull, and Bayesian prior sensitivity:**
   - The apparent $4.5\times$ disagreement in normal-ordering (NO) CP-conservation significance between NuFIT 7.0 `TByes` ($\Delta\chi^2_{\rm NO}(\pi) = 0.416$, $0.64\sigma$; `TBoff`: $0.342$, $0.58\sigma$), Valencia 2026 ($\sim 0.5$, $\delta_{\rm bf}=194^\circ$ in the upper octant $\sin^2\theta_{23}=0.546$), and Bari 2026 `ALL` ($\Delta\chi^2_{\rm NO}(\pi) = 1.890$, $1.37\sigma$) is an **octant-switching artifact**. In both NuFIT 7.0 and Bari 2026, the minimum along $\delta_{\rm CP}=\pi$ sits in the upper octant ($\sin^2\theta_{23}=0.545$ and $0.526$, respectively), whereas the global best fit lies in the lower octant ($\sin^2\theta_{23} < 0.5$). Conditioned on the lower octant, NuFIT 7.0 `TByes` and Bari 2026 `ALL` agree to $0.02$ units of $\chi^2$: $\Delta\chi^2_{\rm LO,NO}(\pi) = 2.343$ ($1.53\sigma$, $\delta_{\rm bf} = 211.5^\circ$) vs $2.363$ ($1.54\sigma$, $\delta_{\rm bf} = 213.0^\circ$), and Bayesian $P(\sin\delta_{\rm CP}<0\mid\text{LO,NO}) = 96.50\%$ vs $96.91\%$. The underlying three-flavor mechanism is an almost degenerate neutrino-mode appearance ridge of slope $-325^\circ/\sin^2\theta_{23}$ at T2K and $-433^\circ/\sin^2\theta_{23}$ at NOvA along which $P(\nu_\mu\to\nu_e)$ changes by $\le 1.3\%$ between $(\sin^2\theta_{23}=0.480, 211^\circ)$ and $(0.545, 180^\circ)$, while $\bar P(\bar\nu_\mu\to\bar\nu_e)$ changes by $+33\%$–$+34\%$.
   - Continuous-spline profiling of the published Bari 2026 `ALL-JUNO` and `ALL` likelihood tables shows that JUNO 207.2d shifts $J_{\rm CP}^{\max}$ downward and shrinks its $1\sigma$ ($3\sigma$) width by $12.7\%$ ($14.9\%$) in NO ($0.03373 \to 0.03348$; $1\sigma$ $[0.03322, 0.03422] \to [0.03307, 0.03394]$; $3\sigma$ $[0.03213, 0.03523] \to [0.03216, 0.03480]$) and by $15.1\%$ ($15.8\%$) in IO ($0.03376 \to 0.03341$; $1\sigma$ $[0.03329, 0.03433] \to [0.03298, 0.03386]$). Analytic variance decomposition proves why halving $\sigma(\sin^2\theta_{12})$ cuts $\sigma(J_{\rm CP}^{\max})$ by only $\sim 13\%$–$15\%$: post-JUNO, Daya Bay's $\theta_{13}$ uncertainty contributes **$84.4\%$** of the $J_{\rm CP}^{\max}$ variance (up from $60.4\%$ pre-JUNO), establishing $\sigma(\sin^2\theta_{13})$ as the irreducible bottleneck.
   - Via $|\Delta m^2_{ee}| - |\Delta m^2_{\mu\mu}|$, JUNO induces a measurable disappearance-only $\cos\delta_{\rm CP}$ pull: Bari `SolRea+JUNO+ACdis` gives $\Delta\chi^2(0) - \Delta\chi^2(\pi) = +0.397$ (NO) and $-2.045$ (IO), shifting full-fit `ALL` minus `ALL-JUNO` by $+0.341$ (NO) and $-2.898$ (IO) and lifting IO CP-conservation rejection from $17.99$ ($4.24\sigma$) to $18.96$ ($4.35\sigma$). Simultaneously, JUNO boosts the NO/IO Bayes factor by $57.8\times$ ($52.07 \to 3008.34$, flat-$\delta_{\rm CP}$), suppressing the CP-violating IO branch from $1.88\%$ to $0.033\%$ posterior weight and **reducing** unconditional (ordering-marginalized) evidence for $\sin\delta_{\rm CP}\neq 0$. Switching from flat-$\delta_{\rm CP}$ to flat-$\sin\delta_{\rm CP}$ multiplies $\text{BF}(\text{NO/IO})$ by $2.41\times$–$2.69\times$ across all four datasets via the $|\cos\delta_{\rm CP}|$ Jacobian, while the $U(3)$ Haar measure agrees with flat-$(\sin^2\theta_{ij}, \delta_{\rm CP})$ to $0.01\%$–$0.02\%$.

2. **Closed-form non-Wilks distribution and $\mathcal{O}(\kappa^{-2})$ super-Wilks theorem for the disconnected circular composite null $H_0:\delta_{\rm CP}\in\{0,\pi\}$:**
   - For the circular-harmonic likelihood-ratio test $T_{\rm CPV}(\kappa) = 2\kappa(\sqrt{X^2+Y^2}-|X|)$ testing $H_0:\delta_{\rm CP}\in\{0,\pi\}$ on $S^1$, we derive the closed-form tail probability
     $$P_{H_0}(T_{\rm CPV} \ge t) = \int_{-\infty}^{+\infty} 2\,\Phi\!\left(-\sqrt{\frac{t^2}{4\kappa^2} + \frac{t}{\kappa}|x|}\right)\phi(x+\kappa)\,dx$$
     and prove its large-$\kappa$ asymptotic expansion
     $$P_{H_0}(T_{\rm CPV} \ge t) = \operatorname{erfc}\!\left(\sqrt{t/2}\right) + \frac{\sqrt{t}\,e^{-t/2}}{4\sqrt{2\pi}\,\kappa^2} + \mathcal{O}(\kappa^{-4}), \qquad \Delta\chi^2_{\rm crit}(t) = t + \frac{t}{2\kappa^2} + \mathcal{O}(\kappa^{-4}),$$
     revealing a non-monotonic crossover from severe sub-$\chi^2_1$ compression at low sensitivity ($3\sigma$ threshold $4.849$ at $\kappa=1.0$, $6.784$ at $\kappa=1.5$) to slight super-$\chi^2_1$ inflation at moderate sensitivity ($9.188$ at $\kappa=3.0$, $9.100$ at $\kappa=5.0$).
   - Incorporating realistic December 2026 $(\cos\delta, \sin\delta)$ anisotropy ($\kappa_c=1.4, \kappa_s=2.6$) and octant-switching ($\Delta s=1.0, \Delta\chi^2_{\rm oct}=0.2$) in Feldman–Cousins Monte Carlo lowers critical thresholds to $[0.585, 1.930, 3.056, 7.550]$ at $(1\sigma, 90\%, 2\sigma, 3\sigma)$, recalibrating NO CP-conservation tests to $0.80\sigma$ (NuFIT 7.0 `TByes`, $T=0.416$) and $1.63\sigma$ (Bari 2026 `ALL`, $T=1.902$) — confirming that CP conservation remains experimentally allowed in NO.

3. **Three-flavor $(u,\lambda)$ parity theorem, three-baseline odd-cubic matter eliminator, PREM vs CRUST1.0 systematic bias, affine-ellipse clone bounds, and matter-density ceilings:**
   - Using the unapproximated three-flavor symmetric-profile reduction $P_{\mu e} = A_0 + A_c\cos\delta_{\rm CP} + A_s\sin\delta_{\rm CP}$ as a function solely of $(u = L/E,\; \lambda = \bar\rho L)$, we prove that the extrinsic matter asymmetry $\Delta P_{\rm ext}$ is strictly odd in $\lambda$ ($c_1\lambda + c_3\lambda^3 + \cdots$) while the intrinsic CP-odd amplitude $\mathcal{C}_+$ is strictly even ($d_0 + d_2\lambda^2 + \cdots$).
   - Auditing the October 2026 two-baseline linear estimator of Cheng–Kelly–Knobbe–Machado (`arXiv:2610.37744`) for `(HK, DUNE)` ($w = [1.26106, -0.26106]$, $\|w\|_2 = 1.2878$), we quantify its irreducible $\mathcal{O}(\lambda^3)$ false-CPV residual at $\sin\delta_{\rm CP}=0$ ($+1.162\times 10^{-4}$ at $u=500\text{ km/GeV}$, $-3.155\times 10^{-4}$ at $u=1000\text{ km/GeV}$, $+1.509\times 10^{-4}$ at $u=1500\text{ km/GeV}$) and its $\mathcal{O}(\lambda^2)$ amplitude distortion (up to $-15.50\%$ near $u=1000\text{ km/GeV}$). We derive the closed-form three-baseline odd-cubic Vandermonde weights
     $$w_k = \frac{\prod_{j\neq k}\lambda_j\sum_{j\neq k}\lambda_j}{(\lambda_1+\lambda_2+\lambda_3)\prod_{j\neq k}(\lambda_j-\lambda_k)},$$
     giving $w = [+1.67758, -0.87123, +0.19365]$ ($\|w\|_2 = 1.9002$) for `(HK, NOvA, DUNE)`, which suppresses false CPV at $\sin\delta_{\rm CP}=0$ by **$67.7\times$–$282.8\times$** across $u \in [300, 1500]\text{ km/GeV}$ ($197.5\times$ at $u=500$, $130.1\times$ at $u=1000$).
   - Piecewise matrix-exponential propagation along the $1300\text{ km}$ DUNE chord ($z_{\max} = 33.24\text{ km}$) demonstrates that substituting global PREM ($\bar\rho = 3.0678\text{ g/cm}^3$) for continental CRUST1.0 ($\bar\rho = 2.8700\text{ g/cm}^3$) induces a **$+9.60^\circ$ equivalent $\delta_{\rm CP}$ bias** at the first oscillation maximum ($2.60\text{ GeV}$) versus $-1.65^\circ$ at the second maximum ($0.85\text{ GeV}$, $5.8\times$ smaller); a $\pm 5\%$ zero-mean linear crust tilt shifts $\Delta P_{\rm CP}$ exclusively via the $\cos\delta_{\rm CP}$ channel ($\mp 1.5\times 10^{-5}$ at $2.60\text{ GeV}$, $\pm 1.8\times 10^{-4}$ at $0.85\text{ GeV}$).
   - We establish the fractional matter-density ceilings $(\Delta\rho/\rho)_{\rm crit}$ at which matter-density uncertainty mimics the intrinsic CP asymmetry at the December 2026 NO best fit ($211^\circ$): $37.1\%$ at DUNE 1st max ($72.1\%$ at $|\sin\delta|=1$), $63.7\%$ at NOvA, $174.2\%$ at T2K/HK, $264.5\%$ at DUNE 2nd max ($7.1\times$ more immune than 1st max), and $766.8\%$ / $1125.8\%$ at ESS$\nu$SB-540 / 360. We further confirm that NO–IO bi-probability ellipses intersect ($\min\text{dist} = 0.0000$) at both T2K and NOvA (including the near-complete matter–CP cancellation at NOvA between $(\text{NO}, 0.545, 90^\circ)$ and $(\text{IO}, 0.548, 270^\circ)$ to $\Delta P \le 8\times 10^{-4}$), whereas DUNE 1st max has **zero NO–IO clone intersections** across the full $3\sigma$ range $\sin^2\theta_{23,\rm IO} \in [0.43, 0.59]$ ($\min\text{dist} = 0.0144$).

4. **Post-JUNO-207.2d multi-baseline unconditional CP-violation discovery map across the December 2026 NO best-fit window $\delta_{\rm CP}\in[194^\circ, 213.5^\circ]$:**
   - Using an unapproximated three-flavor binned Poisson likelihood with Gaussian energy smearing, wrong-sign antineutrino contamination, post-JUNO nuisance priors, unknown mass ordering, unknown octant, and $3\%$ crust-density uncertainty, we compute unconditional $3\sigma$ and $5\sigma$ CP-violation coverage $(f_{3\sigma}, f_{5\sigma})$: T2K+NOvA $(0.0\%, 0.0\%)$; HK alone $(56.2\%, 34.9\%)$ jumping by $+24.8\%$ at $5\sigma$ to $(76.7\%, 59.7\%)$ once JUNO resolves the mass ordering; DUNE alone $(80.1\%, 66.2\%)$ (degrading from $67.1\%$ at $\sigma_\rho=0\%$ to $61.8\%$ at $\sigma_\rho=10\%$); ESS$\nu$SB-360 $(82.8\%, 70.7\%)$; HK+DUNE $(85.3\%, 74.7\%)$; and HK+DUNE+ESS$\nu$SB $(88.9\%, 81.4\%)$.
   - Crucially, inside the December 2026 NO best-fit window: at NuFIT 7.0 `TByes` ($211^\circ$), **neither** HK alone ($4.16\sigma$) **nor** DUNE alone ($4.70\sigma$) achieves $5\sigma$ discovery at nominal 10-year exposure, whereas **HK+DUNE jointly reach $6.27\sigma$** (and $5.56\sigma$ at NuFIT `TBoff` $207^\circ$, $6.70\sigma$ at Bari $213.5^\circ$). At Valencia 2026 ($194^\circ$), **neither** HK ($1.96\sigma$) **nor** DUNE ($2.30\sigma$) alone reaches $3\sigma$; only **HK+DUNE jointly cross $3\sigma$ ($3.02\sigma$)**.

## Claim

partial result

## Which open part

PC-000156 asks to determine the leptonic Dirac phase $\delta_{\rm CP} \bmod 2\pi$, establish whether $\sin\delta_{\rm CP} \neq 0$, and disentangle intrinsic CP violation from both matter-induced propagation asymmetry and the neutrino mass ordering. Because the December 2026 global dataset favors Normal Ordering ($\Delta\chi^2_{\rm IO-NO} \approx 5.0\text{--}15.3$) with $\delta_{\rm CP} \in [194^\circ, 213.5^\circ]$ — where $\delta_{\rm CP} = \pi$ remains experimentally allowed within $0.6\sigma\text{--}1.6\sigma$ — establishing $\sin\delta_{\rm CP} \neq 0$ unconditionally requires future long-baseline data (Hyper-K, DUNE, ESS$\nu$SB) and cannot be resolved purely theoretically from existing 2026 data.

This partial result resolves four concrete open theoretical, statistical, and phenomenological subproblems directly required by PC-000156:
1. Reconciling the unexplained $4.5\times$ split in NO CP-conservation significance across the December 2026 post-JUNO global fits, establishing the post-JUNO-207.2d $J_{\rm CP}^{\max}$ / $J_{\rm CP}$ bounds, $\theta_{13}$ variance bottleneck, indirect disappearance $\cos\delta_{\rm CP}$ pull, and Bayesian prior/ordering-marginalization behavior.
2. Establishing the closed-form and $\mathcal{O}(\kappa^{-2})$ asymptotic non-Wilks null distribution for testing the disconnected composite null $\delta_{\rm CP} \in \{0,\pi\}$ on $S^1$, together with octant-switching Feldman–Cousins calibration of the December 2026 NO tests.
3. Constructing a higher-order three-baseline cubic matter-asymmetry eliminator extending `arXiv:2610.37744`, quantifying PREM vs CRUST1.0 and asymmetric-profile biases at DUNE, mapping affine-ellipse NO–IO clone immunity, and deriving fractional density ceilings $(\Delta\rho/\rho)_{\rm crit}$.
4. Quantifying the post-JUNO-207.2d unconditional multi-baseline CP-violation discovery map specifically across the newly favored near-$\pi$ December 2026 NO best-fit window $\delta_{\rm CP} \in [194^\circ, 213.5^\circ]$.

## Derivation

### 1. Three-Flavor Framework and December 2026 Global-Fit Reconciliation

In the standard PDG three-flavor unitary parameterization $U = R_{23}(\theta_{23})\Gamma_\delta R_{13}(\theta_{13})\Gamma_\delta^\dagger R_{12}(\theta_{12})$ with $\Gamma_\delta = \operatorname{diag}(1,1,e^{i\delta_{\rm CP}})$, the rephasing-invariant Jarlskog invariant is
$$J_{\rm CP} = \operatorname{Im}\!\left(U_{e1}U_{\mu 2}U_{e2}^* U_{\mu 1}^*\right) = J_{\rm CP}^{\max}\sin\delta_{\rm CP}, \qquad J_{\rm CP}^{\max} = \sqrt{s_{12}^2(1-s_{12}^2)\,s_{23}^2(1-s_{23}^2)\,s_{13}^2}\,(1-s_{13}^2),$$
where $s_{ij}^2 \equiv \sin^2\theta_{ij}$. Three-flavor flavor evolution along baseline $L$ at energy $E$ in matter of electron density $n_e(x) = N_A Y_e \rho(x)$ is governed by
$$i\frac{d}{dx}\psi(x) = H(x)\psi(x), \qquad H(x) = \frac{1}{2E}U\operatorname{diag}(0, \Delta m^2_{21}, \Delta m^2_{31})U^\dagger + \operatorname{diag}\!\left(\pm\sqrt{2}G_F n_e(x), 0, 0\right),$$
with $+(-)$ for neutrinos (antineutrinos), oscillation constant $K_{\rm osc} = 10^{-6}/(2\hbar c) = 2.533865\text{ rad}/(\text{eV}^2\cdot\text{km/GeV})$, and matter constant $K_{\rm mat} = \sqrt{2}G_F N_A (\hbar c)^2\times 10^9 = 3.86694\times 10^{-4}\text{ rad}/(Y_e\,\text{g cm}^{-3}\cdot\text{km})$ for $Y_e = 0.5$.

#### 1.1 Octant-Locked Reconciliation of NuFIT 7.0, Bari 2026, and Valencia 2026

From the official published 2D $(\sin^2\theta_{23}, \delta_{\rm CP})$ likelihood grids of NuFIT 7.0 (`v70.release-{TBoff,TByes}-{NO,IO}`) and Bari 2026 (`bari2026_2D_ALL` and the 2D projection of `bari2026_6D_ALLnoJUNO_Dm2`), we profile $\Delta\chi^2(\delta_{\rm CP})$ both unconditionally and separately within the lower octant ($\text{LO}: \sin^2\theta_{23} < 0.5$) and upper octant ($\text{UO}: \sin^2\theta_{23} > 0.5$):

| Dataset (Dec 2026) | $\Delta\chi^2_{\rm IO-NO}$ | $\delta_{\rm bf}^{\rm NO}$ | $\Delta\chi^2_{\rm NO}(\pi)$ (global) | $s_{23}^2$ at $\pi$ | $\Delta\chi^2_{\rm LO,NO}(\pi)$ | $\Delta\chi^2_{\rm UO,NO}(\pi)$ | NO ridge slope ($^\circ/s_{23}^2$) | $\Delta\chi^2_{\rm IO}(\pi)$ (local) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NuFIT 7.0 `TBoff` | $4.996$ | $206.5^\circ$ | $0.342$ ($0.58\sigma$) | $0.545$ | $1.774$ ($1.33\sigma$) | $0.342$ ($0.58\sigma$) | $-340.3$ | $18.540$ ($4.31\sigma$) |
| NuFIT 7.0 `TByes` | $14.229$ | $211.5^\circ$ | $0.416$ ($0.64\sigma$) | $0.545$ | **$2.343$ ($1.53\sigma$)** | $0.416$ ($0.64\sigma$) | $-344.8$ | $18.876$ ($4.34\sigma$) |
| Bari 2026 `ALL` | $15.339$ | $213.0^\circ$ | $1.890$ ($1.37\sigma$) | $0.526$ | **$2.363$ ($1.54\sigma$)** | $1.890$ ($1.37\sigma$) | $-262.9$ | $18.957$ ($4.35\sigma$) |
| Bari 2026 `ALL-JUNO` | $7.375$ | $213.5^\circ$ | $1.927$ ($1.39\sigma$) | $0.528$ | $2.520$ ($1.59\sigma$) | $1.927$ ($1.39\sigma$) | $-257.3$ | $17.987$ ($4.24\sigma$) |

The reconciliation is immediate:
- In NO, NuFIT 7.0 `TByes` has a deep LO global minimum at $(\sin^2\theta_{23} \approx 0.480, \delta_{\rm CP} = 211.5^\circ)$ and a nearly degenerate UO secondary valley at $(\sin^2\theta_{23} = 0.545, \delta_{\rm CP} = 189.0^\circ)$ — matching the Valencia 2026 global minimum $(\sin^2\theta_{23} = 0.546, \delta_{\rm CP} = 194^\circ)$. Profiling $\delta_{\rm CP}=\pi$ globally allows NuFIT 7.0 to jump across $\theta_{23} = 45^\circ$ from LO to UO, dropping $\Delta\chi^2(\pi)$ by $5.6\times$ ($2.343 \to 0.416$). In Bari 2026 `ALL`, the UO valley is slightly disfavored relative to LO, preventing as deep a drop ($2.363 \to 1.890$).
- Conditioned on LO, NuFIT 7.0 `TByes` and Bari 2026 `ALL` are virtually identical: $\Delta\chi^2_{\rm LO,NO}(\pi) = 2.343$ vs $2.363$ (difference $0.020$), $\delta_{\rm bf} = 211.5^\circ$ vs $213.0^\circ$, and Bayesian $P(\sin\delta_{\rm CP} < 0\mid \text{LO, NO}) = 96.50\%$ vs $96.91\%$.
- Evaluating the three-flavor appearance probabilities numerically at Dec 2026 NO parameters explains both the ridge slope and why the two points are nearly degenerate: weighting neutrino and antineutrino appearance channels by the empirical $\sim 4:1$ statistical leverage yields ridge slopes $-(4\partial_{s_{23}^2}P\,\partial_\delta P + \partial_{s_{23}^2}\bar P\,\partial_\delta\bar P)/(4(\partial_\delta P)^2 + (\partial_\delta\bar P)^2) = -325.4^\circ/s_{23}^2$ at T2K ($295\text{ km}, 0.60\text{ GeV}$) and $-433.0^\circ/s_{23}^2$ at NOvA ($810\text{ km}, 1.90\text{ GeV}$). Moving from $(\text{LO } 0.480, 211^\circ)$ to $(\text{UO } 0.545, 180^\circ)$ leaves the high-statistics FHC probability $P(\nu_\mu\to\nu_e)$ invariant to $\sim 1\%$ at **both** experiments ($0.0528 \to 0.0521$ [$-1.3\%$] at T2K; $0.0524 \to 0.0527$ [$+0.6\%$] at NOvA), whereas the low-statistics RHC probability $\bar P(\bar\nu_\mu\to\bar\nu_e)$ jumps by $+34.1\%$ ($0.0326 \to 0.0437$) at T2K and $+33.4\%$ ($0.0253 \to 0.0338$) at NOvA. In IO, $\delta_{\rm CP} \approx 275^\circ$ sits near the stationary point $\cos\delta_{\rm CP} \approx 0$ where $\partial_\delta P \approx 0$, decoupling $\delta_{\rm CP}$ from $\theta_{23}$ and yielding agreement across all groups ($\Delta\chi^2_{\rm IO}(\pi) = 18.88$ in NuFIT `TByes` vs $18.96$ in Bari `ALL`).

#### 1.2 Post-JUNO-207.2d $J_{\rm CP}^{\max}$, $J_{\rm CP}$, $\theta_{13}$ Variance Bottleneck, and Indirect $\cos\delta_{\rm CP}$ Pull

In Bari's full 6D likelihood tables (`bari2026_6D_ALL_Dm2` and `bari2026_6D_ALLnoJUNO_Dm2`), the three mixing angles $(s_{12}^2, s_{13}^2, s_{23}^2)$ are nearly uncorrelated (median $|\Delta\chi^2_{\rm 3D} - \sum\Delta\chi^2_{\rm 1D}| = 0.00$), whereas the raw 19-node `s12`/20-node `s13` 6D grid undersamples the $1\sigma$ ellipsoid boundary. Profiling continuous cubic splines of the 1D $(s_{12}^2, s_{13}^2)$ and 2D $(s_{23}^2, \delta_{\rm CP})$ likelihoods reproduces NuFIT 7.0 Eq. (2.6) ($0.0336^{+0.0004}_{-0.0005}$, $3\sigma$ $^{+0.0013}_{-0.0015}$) to four decimal places and yields the first uniform pre- vs post-JUNO Jarlskog audit across both NuFIT 7.0 and Bari 2026:

| Dataset | Ordering | $J_{\rm CP}^{\max}$ (bf) | $J_{\rm CP}^{\max}$ $1\sigma$ (width) | $J_{\rm CP}^{\max}$ $3\sigma$ (width) | $J_{\rm CP}$ (bf) | $J_{\rm CP}$ $1\sigma$ | $J_{\rm CP}$ $3\sigma$ |
|---|---|---:|---:|---:|---:|---:|---:|
| NuFIT 7.0 `TBoff` | NO | $0.03362$ | $[0.03314, 0.03403]$ ($0.00089$) | $[0.03216, 0.03487]$ ($0.00271$) | $-0.01580$ | $[-0.02580, +0.00640]$ | $[-0.03460, +0.02980]$ |
| NuFIT 7.0 `TByes` | NO | $0.03359$ | $[0.03308, 0.03400]$ ($0.00093$) | $[0.03212, 0.03485]$ ($0.00273$) | $-0.01840$ | $[-0.02860, +0.00440]$ | $[-0.03460, +0.02640]$ |
| Bari 2026 `ALL-JUNO` | NO | $0.03373$ | $[0.03322, 0.03422]$ ($0.00100$) | $[0.03213, 0.03523]$ ($0.00310$) | $-0.01880$ | $[-0.02940, -0.00560]$ | $[-0.03500, +0.02040]$ |
| Bari 2026 `ALL` | NO | $0.03348$ | $[0.03307, 0.03394]$ ($0.00087$) | $[0.03216, 0.03480]$ ($0.00264$) | $-0.01900$ | $[-0.02940, -0.00560]$ | $[-0.03460, +0.02040]$ |
| NuFIT 7.0 `TByes` | IO | $0.03348$ | $[0.03308, 0.03394]$ ($0.00086$) | $[0.03222, 0.03478]$ ($0.00256$) | $-0.03340$ | $[-0.03400, -0.02960]$ | $[-0.03480, -0.01420]$ |
| Bari 2026 `ALL-JUNO` | IO | $0.03376$ | $[0.03329, 0.03433]$ ($0.00104$) | $[0.03221, 0.03538]$ ($0.00316$) | $-0.03380$ | $[-0.03440, -0.03120]$ | $[-0.03540, -0.01420]$ |
| Bari 2026 `ALL` | IO | $0.03341$ | $[0.03298, 0.03386]$ ($0.00088$) | $[0.03208, 0.03474]$ ($0.00266$) | $-0.03340$ | $[-0.03380, -0.03060]$ | $[-0.03480, -0.01580]$ |

Adding JUNO 207.2d shrinks the $J_{\rm CP}^{\max}$ $1\sigma$ ($3\sigma$) interval width by **$12.7\%$ ($14.9\%$)** in NO and **$15.1\%$ ($15.8\%$)** in IO. Differentiating $\ln J_{\rm CP}^{\max}$ yields the Gaussian fractional error budget near maximal $\theta_{23}$:
$$\frac{\sigma(J_{\rm CP}^{\max})}{J_{\rm CP}^{\max}} \simeq \sqrt{e_{12}^2 + e_{13}^2}, \qquad e_{12} = \frac{|1-2s_{12}^2|}{2s_{12}^2(1-s_{12}^2)}\,\sigma_{s_{12}^2}, \qquad e_{13} = \frac{|1-3s_{13}^2|}{2s_{13}^2(1-s_{13}^2)}\,\sigma_{s_{13}^2}.$$
Pre-JUNO (`ALL-JUNO` NO: $s_{12}^2 = 0.3119 \pm 0.01064$, $s_{13}^2 = 0.02217 \pm 0.000535$) gave $e_{12} = 0.93\%$, $e_{13} = 1.15\%$, total $1.48\%$ ($\theta_{13}$ variance share $60.4\%$). Post-JUNO (`ALL` NO: $s_{12}^2 = 0.3044 \pm 0.00554$, $s_{13}^2 = 0.02220 \pm 0.000554$) halves $e_{12}$ to $0.51\%$ while $e_{13} = 1.19\%$ remains unchanged, leaving total $1.30\%$ with **$\theta_{13}$ accounting for $84.4\%$ of the variance**. Even a zero-error $\sin^2\theta_{12}$ measurement could now reduce $\sigma(J_{\rm CP}^{\max})$ by at most another $8\%$ without improved reactor $\theta_{13}$ precision.

In addition, pairing JUNO's $\Delta m^2_{ee}$ with accelerator $\nu_\mu$ disappearance $\Delta m^2_{\mu\mu}$ probes $\cos\delta_{\rm CP}$ without appearance data through the Nunokawa–Parke–Zukanovich Funchal relation
$$|\Delta m^2_{ee}| - |\Delta m^2_{\mu\mu}| = \pm\,\Delta m^2_{21}\!\left(\cos 2\theta_{12} - \sin\theta_{13}\sin 2\theta_{12}\tan\theta_{23}\cos\delta_{\rm CP}\right) \qquad (+:\text{NO},\; -:\text{IO}).$$
Evaluating Bari's disappearance-only dataset `SolRea+JUNO+ACdis` gives $\Delta\chi^2(0) - \Delta\chi^2(\pi) = +0.397$ (NO) and $-2.045$ (IO). Comparing Bari `ALL` minus `ALL-JUNO` isolates the net JUNO shift in $[\Delta\chi^2(0)-\Delta\chi^2(\pi)]$: $+0.341$ in NO ($8.246 \to 8.587$) and $-2.898$ in IO ($+5.424 \to +2.526$), raising the IO CP-conservation rejection $\min(\Delta\chi^2(0),\Delta\chi^2(\pi))$ from $17.99$ ($4.24\sigma$) to $18.96$ ($4.35\sigma$).

#### 1.3 Bayesian Prior-Sensitivity and Mass-Ordering Marginalization Audit

Integrating $\mathcal{L}(s_{12}^2, s_{13}^2, s_{23}^2, \delta_{\rm CP}) = \exp(-\tfrac{1}{2}\Delta\chi^2)$ over three physically motivated priors — (i) uniform in $(s_{12}^2, s_{13}^2, s_{23}^2, \delta_{\rm CP})$, (ii) uniform in $\sin\delta_{\rm CP}$ with Jacobian $\pi(d\delta) \propto \frac{\pi}{2}|\cos\delta_{\rm CP}|\,d\delta_{\rm CP}$, and (iii) the invariant $U(3)$ Haar measure $\propto (1 - s_{13}^2)\,ds_{12}^2\,ds_{13}^2\,ds_{23}^2\,d\delta_{\rm CP}$ — reveals three robust effects:
1. **Prior amplification of $\text{BF}(\text{NO/IO})$:** Because IO concentrates tightly around $\delta_{\rm CP} \approx 275^\circ$ ($|\cos\delta_{\rm CP}| \approx 0.09$) whereas NO sits near $\delta_{\rm CP} \approx 211^\circ$ ($|\cos\delta_{\rm CP}| \approx 0.86$), switching from flat-$\delta_{\rm CP}$ to flat-$\sin\delta_{\rm CP}$ multiplies $\text{BF}(\text{NO/IO})$ by **$2.41\times$–$2.69\times$** uniformly across every dataset: NuFIT `TBoff` ($23.53 \to 56.74$, $2.41\times$), NuFIT `TByes` ($2501.39 \to 6735.02$, $2.69\times$), Bari `ALL` ($3008.34 \to 7938.36$, $2.64\times$), and Bari `ALL-JUNO` ($52.07 \to 135.80$, $2.61\times$).
2. **$U(3)$ Haar invariance:** Because $\sigma(s_{13}^2) = 5.5\times 10^{-4} \ll 1 - s_{13}^2$, the $(1-s_{13}^2)$ Haar Jacobian alters $\text{BF}(\text{NO/IO})$ by only $+0.010\%$ to $+0.023\%$ across all four fits.
3. **Ordering-marginalization paradox:** Adding JUNO 207.2d raises Bari's flat-$\delta_{\rm CP}$ Bayes factor $57.8\times$ ($52.07 \to 3008.34$), suppressing $P(\text{IO}\mid\text{data})$ from $1.88\%$ to $0.033\%$. Because IO rejects CP conservation at $>4.3\sigma$ ($P(\sin\delta<0\mid\text{IO}) = 1.0000$) whereas NO leaves $\delta_{\rm CP}=\pi$ allowed, strengthening the NO preference paradoxically lowers unconditional CP-violation support relative to the T2K+NOvA standalone joint analysis (`2510.19888`), where $\text{BF}_{\rm IO/NO} = 1.3$ gave IO $>56\%$ posterior weight.

---

### 2. Non-Wilks Cyclic-$S^1$ / Composite-Null Theorem and Feldman–Cousins Calibration

Testing leptonic CP conservation $H_0:\delta_{\rm CP}\in\{0,\pi\}$ violates two regularity hypotheses of Wilks' theorem simultaneously: (a) $\delta_{\rm CP}$ lives on the compact circle $S^1$ rather than $\mathbb{R}$, bounding the maximum attainable log-likelihood ratio at finite sensitivity, and (b) $H_0$ is a disconnected two-point composite null $\{0,\pi\}$ with discrete nuisance minima (octant and mass ordering).

#### 2.1 Closed-Form Survival Integral and $\mathcal{O}(\kappa^{-2})$ Super-Wilks Theorem

Consider the canonical circular-harmonic log-likelihood for $(\cos\delta, \sin\delta)$ with radial sensitivity $\kappa > 0$:
$$\chi^2(\delta) = (X - \kappa\cos\delta)^2 + (Y - \kappa\sin\delta)^2, \qquad (X,Y) \sim \mathcal{N}\!\left((-\kappa, 0),\, I_2\right)\;\text{under } \delta_{\rm true} = \pi.$$
Minimizing over $\delta \in S^1$ yields $\min_{\delta\in S^1}\chi^2(\delta) = (\sqrt{X^2+Y^2} - \kappa)^2$, while minimizing over the disconnected null $\delta \in \{0,\pi\}$ yields $\min(\chi^2(0),\chi^2(\pi)) = (|X|-\kappa)^2 + Y^2$. Their difference simplifies algebraically to the closed-form likelihood-ratio statistic
$$T_{\rm CPV}(\kappa) = \min\!\left(\chi^2(0),\chi^2(\pi)\right) - \min_{\delta\in S^1}\chi^2(\delta) = 2\kappa\!\left(\sqrt{X^2+Y^2} - |X|\right).$$
For any $t > 0$, the event $\{T_{\rm CPV} \ge t\}$ is algebraically equivalent to
$$|Y| \ge y_{\rm th}(x; t, \kappa) \equiv \sqrt{\frac{t^2}{4\kappa^2} + \frac{t}{\kappa}|x|}.$$
Integrating over $Y \sim \mathcal{N}(0,1)$ conditioned on $X = x \sim \mathcal{N}(-\kappa, 1)$ proves the closed-form tail probability
$$P_{H_0}\!\left(T_{\rm CPV}(\kappa) \ge t\right) = \int_{-\infty}^{+\infty} 2\,\Phi\!\left(-\sqrt{\frac{t^2}{4\kappa^2} + \frac{t}{\kappa}|x|}\right)\phi(x + \kappa)\,dx,$$
where $\phi$ and $\Phi$ are the standard normal PDF and CDF.

**Theorem (Large-$\kappa$ Super-Wilks Asymptotics).** *For fixed $t > 0$ as $\kappa \to \infty$,*
$$P_{H_0}\!\left(T_{\rm CPV}(\kappa) \ge t\right) = \operatorname{erfc}\!\left(\sqrt{\frac{t}{2}}\right) + \frac{\sqrt{t}\,e^{-t/2}}{4\sqrt{2\pi}\,\kappa^2} + \mathcal{O}(\kappa^{-4}),$$
*and the level-$\alpha$ critical threshold for $t_0 = F^{-1}_{\chi^2_1}(1-\alpha)$ satisfies*
$$\Delta\chi^2_{\rm crit}(\alpha; \kappa) = t_0 + \frac{t_0}{2\kappa^2} + \mathcal{O}(\kappa^{-4}).$$

*Proof.* Substitute $x = -\kappa + u$ with $u \sim \mathcal{N}(0,1)$. The region $u > \kappa$ contributes $\mathcal{O}(e^{-\kappa^2/2})$, exponentially subdominant to every power of $\kappa^{-1}$. For $u < \kappa$, $|x| = \kappa - u$, so
$$y_{\rm th}(u) = \sqrt{t}\left(1 - \frac{u}{\kappa} + \frac{t}{4\kappa^2}\right)^{1/2} = \sqrt{t}\left[1 - \frac{u}{2\kappa} + \frac{t - u^2}{8\kappa^2} + \mathcal{O}(\kappa^{-3})\right].$$
Taylor-expanding $g(y) = 2\Phi(-y)$ around $y_0 = \sqrt{t}$ using $g'(y_0) = -2\phi(y_0)$ and $g''(y_0) = 2y_0\phi(y_0)$:
$$g(y_{\rm th}(u)) = \operatorname{erfc}\!\left(\sqrt{\frac{t}{2}}\right) - 2\phi(\sqrt{t})\left[-\frac{\sqrt{t}\,u}{2\kappa} + \frac{\sqrt{t}(t-u^2)}{8\kappa^2}\right] + \sqrt{t}\,\phi(\sqrt{t})\left[\frac{t u^2}{4\kappa^2}\right] + \mathcal{O}(\kappa^{-3}).$$
Taking the expectation over $u \sim \mathcal{N}(0,1)$ ($\mathbb{E}[u] = 0$, $\mathbb{E}[u^2] = 1$), the two $\mathcal{O}(t^{3/2}\kappa^{-2})$ terms — radial curvature $-\frac{\sqrt{t}\,t}{4\kappa^2}\phi(\sqrt{t})$ from $t/(4\kappa^2)$ and Gaussian curvature $+\frac{\sqrt{t}\,t}{4\kappa^2}\phi(\sqrt{t})$ from $\frac{1}{2}g''(y_0)(y_1)^2$ — **cancel identically**, leaving purely the $+u^2$ variance term:
$$\mathbb{E}[g(y_{\rm th})] = \operatorname{erfc}\!\left(\sqrt{\frac{t}{2}}\right) + \frac{\sqrt{t}\,\phi(\sqrt{t})}{4\kappa^2} + \mathcal{O}(\kappa^{-4}) = \operatorname{erfc}\!\left(\sqrt{\frac{t}{2}}\right) + \frac{\sqrt{t}\,e^{-t/2}}{4\sqrt{2\pi}\,\kappa^2} + \mathcal{O}(\kappa^{-4}).$$
Inverting $P(\Delta\chi^2_{\rm crit}) = \operatorname{erfc}(\sqrt{t_0/2})$ via $\frac{d}{dt}\operatorname{erfc}(\sqrt{t/2}) = -\frac{e^{-t/2}}{\sqrt{2\pi t}}$ yields $\Delta\chi^2_{\rm crit} - t_0 = \frac{t_0}{2\kappa^2} + \mathcal{O}(\kappa^{-4})$. $\square$

Because the leading asymptotic correction is **strictly positive** ($+\frac{t_0}{2\kappa^2}$), while the compact $S^1$ boundary forces sub-$\chi^2_1$ compression at small $\kappa$, the critical threshold exhibits a non-monotonic crossover verified numerically against $2.5\times 10^5$ Monte Carlo draws per $\kappa$ (and at $t=9, \kappa=20$: integral excess $8.3648\times 10^{-6}$ vs formula $8.3097\times 10^{-6}$, $0.66\%$ discrepancy):

| $\kappa$ | $1\sigma$ crit | $2\sigma$ crit | $3\sigma$ crit | $P(T_{\rm CPV} \ge 9)$ | True $Z$ at $T=9$ |
|---:|---:|---:|---:|---:|---:|
| $1.0$ | $0.873$ | $2.744$ | $4.849$ | $6.9918\times 10^{-7}$ | $4.962\sigma$ |
| $1.5$ | $1.026$ | $3.608$ | $6.784$ | $2.3372\times 10^{-4}$ | $3.679\sigma$ |
| $2.0$ | $1.055$ | $4.029$ | $8.165$ | $1.4253\times 10^{-3}$ | $3.189\sigma$ |
| $3.0$ | $1.032$ | $4.126$ | **$9.188$** | $2.9957\times 10^{-3}$ | $2.968\sigma$ |
| $5.0$ | $1.011$ | $4.043$ | **$9.100$** | $2.8496\times 10^{-3}$ | $2.984\sigma$ |
| $10.0$ | $1.003$ | $4.010$ | $9.023$ | $2.7339\times 10^{-3}$ | $2.996\sigma$ |
| Wilks ($\infty$) | $1.000$ | $4.000$ | $9.000$ | $2.6998\times 10^{-3}$ | $3.000\sigma$ |

#### 2.2 Anisotropic and Octant-Switching Feldman–Cousins Calibration for Dec 2026

Real long-baseline experiments measure $\sin\delta_{\rm CP}$ more sharply than $\cos\delta_{\rm CP}$ ($\kappa_s > \kappa_c$) and can switch $\theta_{23}$ octant between the free fit and $\delta \in \{0,\pi\}$. Matching the Dec 2026 global-fit curvatures in NO ($\kappa_c = 1.4, \kappa_s = 2.6$) and IO ($\kappa_c = 1.4, \kappa_s = 3.3$), plus an octant-switching UO branch shifted by $(\Delta c = 0.2, \Delta s = 1.0)$ with baseline penalty $\Delta\chi^2_{\rm oct} = 0.2$ (modeling the NuFIT 7.0 `TByes` NO secondary valley), $1.5\times 10^5$ Feldman–Cousins pseudo-experiments yield:

| Model Configuration | $1\sigma$ crit | $90\%$ crit | $2\sigma$ crit | $3\sigma$ crit | Recalibrated $Z(T=0.416)$ | Recalibrated $Z(T=1.902)$ |
|---|---:|---:|---:|---:|---:|---:|
| Wilks $\chi^2_1$ | $1.000$ | $2.706$ | $4.000$ | $9.000$ | $0.64\sigma$ | $1.38\sigma$ |
| Fixed-octant NO ($\kappa_c=1.4, \kappa_s=2.6$) | $0.988$ | $2.669$ | $3.955$ | $8.592$ | $0.65\sigma$ | $1.39\sigma$ |
| Fixed-octant IO ($\kappa_c=1.4, \kappa_s=3.3$) | $0.987$ | $2.689$ | $3.981$ | $8.952$ | $0.65\sigma$ | $1.39\sigma$ |
| **Octant-switching NO ($\Delta s=1.0, \Delta\chi^2_{\rm oct}=0.2$)** | **$0.585$** | **$1.930$** | **$3.056$** | **$7.550$** | **$0.80\sigma$** | **$1.63\sigma$** |
| Future HK+DUNE ($\kappa_c=4.0, \kappa_s=12.0$) | $0.995$ | $2.715$ | $4.021$ | $8.982$ | $0.65\sigma$ | $1.38\sigma$ |

Octant-switching substantially lowers the critical thresholds (e.g., $3\sigma$ drops from $9.000$ to $7.550$) because the alternative hypothesis gains no extra freedom when the octant already shifts under the null; nevertheless, even after Feldman–Cousins recalibration, NO remains fully consistent with CP conservation ($0.80\sigma$ for NuFIT 7.0 `TByes`, $1.63\sigma$ for Bari 2026 `ALL`).

---

### 3. $(u,\lambda)$ Parity Theorem, Three-Baseline Odd-Cubic Eliminator, PREM/CRUST1.0 Biases, Clones, and Density Ceilings

#### 3.1 $(u,\lambda)$ Parity and First-Harmonic Theorem

Factoring the PMNS matrix as $U = R_{23}(\theta_{23})\Gamma_\delta \widetilde{U}\Gamma_\delta^\dagger$ with real $\widetilde{U} = R_{13}(\theta_{13})R_{12}(\theta_{12})$ and noting that $\operatorname{diag}(V(x),0,0)$ commutes with $R_{23}\Gamma_\delta$, the full three-flavor evolution operator satisfies $S_{\rm flav} = R_{23}\Gamma_\delta \widetilde{S}\Gamma_\delta^\dagger R_{23}^T$, where $\widetilde{S}$ evolves under the real symmetric reduced Hamiltonian $\widetilde{H}(x) = \frac{1}{2E}\widetilde{U}\operatorname{diag}(0,\Delta m^2_{21},\Delta m^2_{31})\widetilde{U}^T + \operatorname{diag}(\pm V(x),0,0)$ independent of $(\theta_{23}, \delta_{\rm CP})$. Consequently, for **any** matter profile $\rho(x)$ (symmetric or asymmetric), the appearance probability is a pure first harmonic in $\delta_{\rm CP}$:
$$P_{\mu e} = \left|c_{23}\widetilde{S}_{e2} + s_{23}e^{-i\delta_{\rm CP}}\widetilde{S}_{e3}\right|^2 = A_0 + A_c\cos\delta_{\rm CP} + A_s\sin\delta_{\rm CP},$$
verified numerically against full $3\times 3$ matrix exponentials `expm(-iHL)` to $< 10^{-14}$.

For any **symmetric** density profile $\rho(x) = \bar\rho\, f(x/L)$ with $f(1-\xi) = f(\xi)$, changing integration variable to $\xi = x/L \in [0,1]$ gives $\widetilde{H}(\xi)\,L = K_{\rm osc} u\,\widetilde{M} + \operatorname{diag}(\pm K_{\rm mat} Y_e \lambda f(\xi), 0, 0)$, so $\widetilde{S}$ depends on $(L,E,\bar\rho)$ **solely through $(u = L/E,\; \lambda = \bar\rho L)$**. Moreover, time-reversal symmetry of symmetric profiles implies $\widetilde{S}^T = \widetilde{S}$, while reversing the matter sign $\lambda \mapsto -\lambda$ exchanges $\nu \leftrightarrow \bar\nu$ in $\widetilde{S}$ ($\widetilde{S}^{\bar\nu}(u,\lambda) = \widetilde{S}^\nu(u,-\lambda)$). Defining $\Delta P_{\rm CP}(u,\lambda;\delta_{\rm CP}) = \frac{1}{2}(P_{\mu e} - \bar P_{\mu e}) = \Delta P_{\rm ext}(u,\lambda;\cos\delta_{\rm CP}) + \mathcal{C}_+(u,\lambda)\sin\delta_{\rm CP}$, where $\Delta P_{\rm ext} = \frac{1}{2}(A_0 - \bar A_0) + \frac{1}{2}(A_c - \bar A_c)\cos\delta_{\rm CP}$ and $\mathcal{C}_+ = \frac{1}{2}(A_s - \bar A_s)$, the map $\lambda \mapsto -\lambda$ sends $(A_0, A_c, A_s) \mapsto (\bar A_0, \bar A_c, -\bar A_s)$. Therefore, for every symmetric profile:
$$\Delta P_{\rm ext}(u,-\lambda) = -\Delta P_{\rm ext}(u,\lambda) = c_1(u)\lambda + c_3(u)\lambda^3 + c_5(u)\lambda^5 + \cdots \quad (\text{strictly odd in }\lambda),$$
$$\mathcal{C}_+(u,-\lambda) = +\mathcal{C}_+(u,\lambda) = d_0(u) + d_2(u)\lambda^2 + d_4(u)\lambda^4 + \cdots \quad (\text{strictly even in }\lambda).$$

#### 3.2 Audit of the Two-Baseline Linear Estimator (`2610.37744`) and Three-Baseline Odd-Cubic Generalization

Because $\Delta P_{\rm ext}$ has no $\lambda^2$ term, the two-baseline linear combination proposed in `arXiv:2610.37744`,
$$\widehat{\mathcal{P}}^{(2)}(u) = \frac{\lambda_2 \Delta P_{\rm CP}(u,\lambda_1) - \lambda_1 \Delta P_{\rm CP}(u,\lambda_2)}{\lambda_2 - \lambda_1} = \mathcal{C}_+(u,0)\sin\delta_{\rm CP} - \lambda_1\lambda_2 d_2(u)\sin\delta_{\rm CP} - \lambda_1\lambda_2(\lambda_1+\lambda_2) c_3(u) + \mathcal{O}(\lambda^4),$$
cancels $c_1\lambda$ automatically up to $\mathcal{O}(\lambda^2)$, leaving an irreducible $\mathcal{O}(\lambda^3)$ false-CPV bias at $\sin\delta_{\rm CP}=0$ and an $\mathcal{O}(\lambda^2)$ distortion of the intrinsic $\sin\delta_{\rm CP}$ amplitude.

To cancel **both** $c_1\lambda$ and $c_3\lambda^3$ simultaneously while normalizing $\sum_{k=1}^3 w_k = 1$, solve the $3\times 3$ odd-cubic Vandermonde system $\sum w_k = 1,\; \sum w_k \lambda_k = 0,\; \sum w_k \lambda_k^3 = 0$. Factoring the determinant $\det(1, \lambda, \lambda^3) = (\lambda_1+\lambda_2+\lambda_3)\prod_{i<j}(\lambda_j-\lambda_i)$ yields the closed-form solution:
$$w_k^{(3,\rm odd)} = \frac{\left(\prod_{j\neq k}\lambda_j\right)\left(\sum_{j\neq k}\lambda_j\right)}{(\lambda_1+\lambda_2+\lambda_3)\prod_{j\neq k}(\lambda_j-\lambda_k)}.$$
A companion quadratic Lagrange estimator $w_k^{(3,\rm quad)} = \prod_{j\neq k}\frac{\lambda_j}{\lambda_j-\lambda_k}$ instead cancels $c_1\lambda$ and $d_2\lambda^2$ simultaneously (removing the $\mathcal{O}(\lambda^2)$ amplitude distortion). For the three real long-baseline chords `(HK, NOvA, DUNE)` with $\lambda_H = 2.60\times 295 = 767$, $\lambda_N = 2.84\times 810 = 2300.4$, $\lambda_D = 2.85\times 1300 = 3705\text{ g cm}^{-3}\text{km}$:
- Two-baseline `(HK, DUNE)`: $w^{(2)} = [1.26106, -0.26106]$, noise factor $\|w^{(2)}\|_2 = 1.2878$.
- Three-baseline odd-cubic `(HK, NOvA, DUNE)`: $w^{(3,\rm odd)} = [+1.67758, -0.87123, +0.19365]$, noise factor $\|w^{(3,\rm odd)}\|_2 = 1.9002$ ($1.48\times$ noise cost).
- Three-baseline quadratic `(HK, NOvA, DUNE)`: $w^{(3,\rm quad)} = [+1.89184, -1.31940, +0.42756]$, noise factor $2.3458$.

Across $u \in [300, 1500]\text{ km/GeV}$ (NO benchmark parameters), the odd-cubic estimator suppresses false CPV at $\sin\delta_{\rm CP} = 0$ by **$67.7\times$–$282.8\times$**, while the quadratic estimator cuts intrinsic amplitude distortion by $40\times$–$80\times$:

| $u$ (km/GeV) | 2-base err ($\delta=0$) | 3-base cubic ($\delta=0$) | Suppression | 2-base err ($\delta=\pi$) | 3-base cubic ($\delta=\pi$) | Amp err (2-base) | Amp err (3-base quad) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| $300$ | $+5.261\times 10^{-5}$ | $+3.152\times 10^{-7}$ | **$166.9\times$** | $+4.582\times 10^{-5}$ | $+2.725\times 10^{-7}$ | $+0.82\%$ | $+0.015\%$ |
| $500$ | $+1.162\times 10^{-4}$ | $+5.886\times 10^{-7}$ | **$197.5\times$** | $+1.158\times 10^{-4}$ | $+5.832\times 10^{-7}$ | $+0.72\%$ | $+0.012\%$ |
| $600$ | $+9.961\times 10^{-5}$ | $+3.523\times 10^{-7}$ | **$282.8\times$** | $+1.197\times 10^{-4}$ | $+4.707\times 10^{-7}$ | $+0.63\%$ | $+0.008\%$ |
| $1000$ | $-3.155\times 10^{-4}$ | $-2.425\times 10^{-6}$ | **$130.1\times$** | $-1.867\times 10^{-4}$ | $-1.714\times 10^{-6}$ | $-15.50\%$ | $+0.195\%$ |
| $1200$ | $-2.960\times 10^{-4}$ | $-1.546\times 10^{-6}$ | **$191.5\times$** | $-2.230\times 10^{-4}$ | $-1.228\times 10^{-6}$ | $+2.35\%$ | $+0.062\%$ |
| $1500$ | $+1.509\times 10^{-4}$ | $+2.230\times 10^{-6}$ | **$67.7\times$** | $+1.547\times 10^{-4}$ | $+2.237\times 10^{-6}$ | $+1.49\%$ | $+0.036\%$ |

#### 3.3 Piecewise PREM vs CRUST1.0 and Asymmetric Crust Perturbations at DUNE

Along the $L = 1300\text{ km}$ DUNE chord ($z_{\max} = R_\oplus - \sqrt{R_\oplus^2 - L^2/4} = 33.24\text{ km}$), global PREM places the Moho at $24.4\text{ km}$ so the chord enters the $3.38\text{ g/cm}^3$ mantle LID ($\bar\rho_{\rm PREM} = 3.0678\text{ g/cm}^3$), whereas North American continental crust (CRUST1.0, Moho $\sim 40\text{ km}$) remains inside the crust ($\rho = 2.70 / 2.84 / 2.95\text{ g/cm}^3$, $\bar\rho_{\rm CRUST1.0} = 2.8700\text{ g/cm}^3$). Integrating 128-slice matrix exponentials at the Dec 2026 NO best fit ($\delta_{\rm CP} = 211^\circ$) gives:
- **DUNE 1st maximum ($2.60\text{ GeV}$):** CRUST1.0 minus constant-$\bar\rho$: $+1.41^\circ$; PREM minus constant-$\bar\rho$: $+4.79^\circ$; **PREM minus CRUST1.0: $+9.60^\circ$ equivalent $\delta_{\rm CP}$ bias**. A zero-mean $\pm 5\%$ linear asymmetric tilt $\rho_{\rm asym}(x) = \rho_{\rm CRUST}(x)[1 + 0.05(2x/L - 1)]$ breaks $\widetilde{S}^T = \widetilde{S}$ and shifts $\Delta P_{\rm CP}$ by $-1.53\times 10^{-5}$ at $\delta=0$ and $+1.50\times 10^{-5}$ at $\delta=\pi$ (purely odd in $\cos\delta_{\rm CP}$).
- **DUNE 2nd maximum ($0.85\text{ GeV}$):** CRUST1.0 minus constant-$\bar\rho$: $-0.64^\circ$; PREM minus constant-$\bar\rho$: $-2.80^\circ$; **PREM minus CRUST1.0: $-1.65^\circ$** ($5.8\times$ smaller than at the 1st maximum); $\pm 5\%$ asymmetric tilt shifts $\Delta P_{\rm CP}$ by $+1.79\times 10^{-4}$ ($\delta=0$) and $-1.78\times 10^{-4}$ ($\delta=\pi$).

#### 3.4 Matter-Density Ceilings $(\Delta\rho/\rho)_{\rm crit}$ and Affine-Ellipse NO–IO Clones

At fixed $(u, \lambda)$, the fractional density shift that would reproduce the full intrinsic CP-odd signal $|\mathcal{C}_+\sin\delta_{\rm CP}|$ is $(\Delta\rho/\rho)_{\rm crit} = |\mathcal{C}_+\sin\delta_{\rm CP}| / |\lambda\,\partial_\lambda\Delta P_{\rm ext}|$. Simultaneously, the bi-probability locus $(P_{\mu e}(\delta), \bar P_{\mu e}(\delta))$ is an affine ellipse of area $\mathcal{A} = \pi|A_c \bar A_s - A_s \bar A_c|$:

| Experiment (Oscillation Max) | $u$ (km/GeV) | $(\Delta\rho/\rho)_{\rm crit}$ ($|\sin\delta|=1$) | $(\Delta\rho/\rho)_{\rm crit}$ ($211^\circ$) | Bi-prob Area $\mathcal{A}_{\rm NO}$ | Min NO–IO ellipse dist (fixed $s_{23}^2$ / free $s_{23,\rm IO}^2\in[0.43,0.59]$) |
|---|---:|---:|---:|---:|---:|
| T2K / HK (1st, $295\text{ km}, 0.60\text{ GeV}$) | $491.7$ | $338.1\%$ | $174.2\%$ | $4.079\times 10^{-5}$ | $0.0000$ / $0.0000$ (clone: $\delta_{\rm NO}=204^\circ \leftrightarrow \delta_{\rm IO}=274^\circ$) |
| ESS$\nu$SB-360 (2nd, $360\text{ km}, 0.24\text{ GeV}$) | $1500.0$ | $2185.9\%$ | $1125.8\%$ | $4.300\times 10^{-4}$ | — |
| ESS$\nu$SB-540 (2nd, $540\text{ km}, 0.36\text{ GeV}$) | $1500.0$ | $1488.7\%$ | $766.8\%$ | $4.235\times 10^{-4}$ | — |
| NOvA (1st, $810\text{ km}, 1.90\text{ GeV}$) | $426.3$ | $123.7\%$ | $63.7\%$ | $1.573\times 10^{-4}$ | $0.0000$ / $0.0000$ (clone: $\delta_{\rm NO}=140^\circ \leftrightarrow \delta_{\rm IO}=274^\circ$) |
| DUNE (1st max, $1300\text{ km}, 2.60\text{ GeV}$) | $500.0$ | **$72.1\%$** | **$37.1\%$** | $1.418\times 10^{-5}$ | **$0.0155$ / $0.0144$ (zero intersections)** |
| DUNE (2nd max, $1300\text{ km}, 0.85\text{ GeV}$) | $1529.4$ | $513.5\%$ | $264.5\%$ | $3.437\times 10^{-4}$ | — |

Two quantitative conclusions follow immediately:
1. At **DUNE 1st max**, the density ceiling at the December 2026 NO best fit ($211^\circ$) is $37.1\%$ ($7.1\times$ tighter than at DUNE 2nd max, $264.5\%$); hence keeping systematic fake CPV below $1\sigma$ of a $5\sigma$ discovery ($1/5$ of the signal) at $211^\circ$ requires $\Delta\rho/\rho \lesssim 7.4\%$ (and $\lesssim 3.5\%$ at Valencia's $194^\circ$), directly explaining why $10\%$ density uncertainty pushes DUNE alone below $5\sigma$ in Section 4.
2. At **NOvA**, $(\text{NO}, s_{23}^2=0.545, \delta=90^\circ)$ produces $(P=0.0444, \bar P=0.0450, \mathcal{A}_{\rm CP}=-0.0069)$, nearly identical to $(\text{IO}, s_{23}^2=0.548, \delta=270^\circ)$ giving $(P=0.0452, \bar P=0.0443, \mathcal{A}_{\rm CP}=+0.0099)$ (difference $\le 0.0008$). At **T2K**, the bi-probability clone intersection $(\text{NO}, 0.480, 204^\circ) \leftrightarrow (\text{IO}, 0.482, 274^\circ)$ sits directly on the December 2026 NO/IO best-fit pair. By contrast, at **DUNE 1st max**, the NO and IO ellipses never intersect even when $\sin^2\theta_{23,\rm IO}$ floats freely across $[0.43, 0.59]$ ($\min\text{dist} = 0.0144$).

---

### 4. Post-JUNO-207.2d Multi-Baseline Unconditional CP-Violation Discovery Map

To translate these degeneracies and systematic ceilings into experimental discovery reach for the December 2026 NO best-fit window $\delta_{\rm CP} \in [194^\circ, 213.5^\circ]$, we construct a multi-baseline binned Poisson likelihood using vectorized three-flavor eigendecomposition, Gaussian reconstructed-energy migration ($\sigma_E/E = 12\%$–$15\%$), wrong-sign RHC contamination ($12\%$–$22\%$), experiment-specific overall and $\nu/\bar\nu$-ratio normalization pulls profiled via a $2\times 2$ Newton solver, post-JUNO-207.2d Gaussian priors ($\sigma_{s_{12}^2} = 0.0055$, $\sigma_{s_{13}^2} = 0.00056$, $\sigma_{\Delta m^2_{31}} = 1.4\times 10^{-5}\text{ eV}^2$), free $\sin^2\theta_{23}$ initialized in both octants with disappearance $\sin^2 2\theta_{23}$ constraint, independent per-baseline crust-density pulls $\sigma_\rho/\rho$, and minimization over both $\delta_{\rm test} \in \{0,\pi\}$ and (for unknown-MO runs) both orderings $\{\text{NO},\text{IO}\}$. Nominal 10-year appearance exposures and systematics are calibrated to the published benchmarks in Dolan (`arXiv:2612.18576`), Snowmass (`arXiv:2211.08641`), and `arXiv:2608.04059`.

| Facility / Combination (10-yr nominal, true NO) | $f_{3\sigma}$ | $f_{5\sigma}$ | $Z(90^\circ)$ | $Z(194^\circ)$ Val26 | $Z(207^\circ)$ NF-TBoff | $Z(211^\circ)$ NF-TByes | $Z(213.5^\circ)$ Bari26 | $Z(270^\circ)$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| T2K+NOvA (unk MO, $3\%$) | $0.0\%$ | $0.0\%$ | $1.89\sigma$ | $0.52\sigma$ | $0.91\sigma$ | $1.02\sigma$ | $1.09\sigma$ | $2.12\sigma$ |
| HK alone (unk MO, $3\%$) | $56.2\%$ | $34.9\%$ | $5.21\sigma$ | $1.96\sigma$ | $3.67\sigma$ | $4.16\sigma$ | $4.46\sigma$ | $8.78\sigma$ |
| **HK+JUNO (known MO, $3\%$)** | **$76.7\%$** | **$59.7\%$** | **$9.42\sigma$** | $1.96\sigma$ | $3.67\sigma$ | $4.16\sigma$ | $4.46\sigma$ | $8.78\sigma$ |
| DUNE alone (unk MO, $3\%$) | $80.1\%$ | $66.2\%$ | $10.15\sigma$ | $2.30\sigma$ | $4.18\sigma$ | $4.70\sigma$ | $5.02\sigma$ | $9.09\sigma$ |
| DUNE alone (unk MO, $0\%$) | $80.8\%$ | $67.1\%$ | $10.19\sigma$ | $2.37\sigma$ | $4.30\sigma$ | $4.84\sigma$ | $5.16\sigma$ | $9.21\sigma$ |
| DUNE alone (unk MO, $10\%$) | $78.1\%$ | $61.8\%$ | $10.00\sigma$ | $2.02\sigma$ | $3.70\sigma$ | $4.18\sigma$ | $4.46\sigma$ | $8.66\sigma$ |
| ESS$\nu$SB-360 (known MO, $3\%$) | $82.8\%$ | $70.7\%$ | $11.53\sigma$ | $2.86\sigma$ | $5.32\sigma$ | $6.02\sigma$ | $6.45\sigma$ | $11.80\sigma$ |
| **HK+DUNE (unk MO, $3\%$)** | **$85.3\%$** | **$74.7\%$** | **$13.67\sigma$** | **$3.02\sigma$** | **$5.56\sigma$** | **$6.27\sigma$** | **$6.70\sigma$** | **$12.45\sigma$** |
| HK+DUNE+ESS$\nu$SB (known MO, $3\%$) | $88.9\%$ | $81.4\%$ | $17.61\sigma$ | $4.19\sigma$ | $7.74\sigma$ | $8.75\sigma$ | $9.35\sigma$ | $16.93\sigma$ |

Three operational consequences stand out directly from the table:
1. **JUNO–HK mass-ordering synergy:** Eliminating the IO clone raises HK's $5\sigma$ CP-violation coverage by **$+24.8$ percentage points** ($34.9\% \to 59.7\%$) and $3\sigma$ coverage by $+20.5\%$ ($56.2\% \to 76.7\%$), restoring $Z(90^\circ)$ from $5.21\sigma$ to $9.42\sigma$.
2. **DUNE crust-density sensitivity at the Dec 2026 NO best fit:** At Bari's NO best fit ($213.5^\circ$), DUNE alone clears $5\sigma$ at $\sigma_\rho/\rho = 0\%$ ($5.16\sigma$) and $3\%$ ($5.02\sigma$) but **falls to $4.46\sigma$** if crust-density uncertainty is $10\%$.
3. **Mandatory HK+DUNE synergy in the Dec 2026 NO window:** At NuFIT 7.0 `TByes` ($211^\circ$) and `TBoff` ($207^\circ$), neither HK alone ($4.16\sigma / 3.67\sigma$) nor DUNE alone ($4.70\sigma / 4.18\sigma$) reaches $5\sigma$ at 10-year nominal exposure, whereas **HK+DUNE jointly achieve $6.27\sigma$ and $5.56\sigma$** unconditionally (unknown MO, $3\%$ density uncertainty). If nature sits at Valencia 2026's upper-octant NO best fit ($194^\circ$), neither HK ($1.96\sigma$) nor DUNE ($2.30\sigma$) reaches $3\sigma$ individually; HK+DUNE crosses $3\sigma$ ($3.02\sigma$), and even HK+DUNE+ESS$\nu$SB reaches $4.19\sigma$, requiring either extended exposures or a dedicated second-maximum facility for $5\sigma$ discovery.

## Verification

All numerical results, identities, integrals, Monte Carlo calibrations, and discovery curves above are reproduced end-to-end by the self-contained script `verify.py` (Python 3 standard library + `numpy` + `scipy` only, zero network calls, zero external files). Losslessly quantized ($0.001\,\Delta\chi^2$ step) official NuFIT 7.0 (`v70.release-{TBoff,TByes}-{NO,IO}`) and Bari 2026 (`1D_ALL`, `2D_ALL`, `1D_SolRea_JUNO_ACdis`, and `6D_ALLnoJUNO` 1D/2D projections) tables are embedded directly inside `verify.py`.

Running `python3 verify.py` from any working directory exits with code `0` in **35.2 s** and verifies every quantitative assertion:
- **Pillar 1:** Reproduces NuFIT 7.0 `TBoff`/`TByes` and Bari 2026 `ALL`/`ALL-JUNO` $\Delta\chi^2$ profiles, verifies lower-octant reconciliation to $|\Delta\chi^2_{\rm LO,NO}^{\rm NuFIT} - \Delta\chi^2_{\rm LO,NO}^{\rm Bari}| = 0.020 < 0.05$, reproduces NuFIT 7.0 Eq. (2.6) $J_{\rm CP}^{\max} = 0.03359$ ($1\sigma$ $[0.03308, 0.03400]$, $3\sigma$ $[0.03212, 0.03485]$), verifies Bari post-JUNO $J_{\rm CP}^{\max}$ width shrinkage ($-12.7\%$ / $-14.9\%$ NO, $-15.1\%$ / $-15.8\%$ IO) and the $84.4\%$ $\theta_{13}$ variance share, verifies JUNO's disappearance $\cos\delta_{\rm CP}$ pulls, verifies the $2.41\times$–$2.69\times$ flat-$\sin\delta_{\rm CP}$ Bayes-factor amplification and $0.01\%$–$0.02\%$ Haar invariance, and verifies the T2K/NOvA ridge slopes and FHC degeneracy to $<2\%$ (vs $>33\%$ RHC separation).
- **Pillar 2:** Validates the closed-form cyclic-$S^1$ integral against $2.5\times 10^5$ MC draws at $\kappa \in \{1.0, 1.5, 2.0, 3.0, 5.0, 10.0\}$ within $4.5$ standard errors, confirms the $\mathcal{O}(\kappa^{-2})$ super-Wilks asymptotic formula at $(t=9, \kappa=20)$ to $0.66\%$ relative accuracy, and runs $1.5\times 10^5$-draw anisotropic and octant-switching Feldman–Cousins calibrations.
- **Pillar 3:** Verifies the three-flavor first-harmonic identity against full $3\times 3$ `expm(-iHL)` to $< 10^{-14}$, verifies the closed-form three-baseline odd-cubic Vandermonde weights against direct linear-system inversion to $< 10^{-14}$, verifies $67.7\times$–$282.8\times$ false-CPV suppression over $u \in [300,1500]\text{ km/GeV}$, computes 128-slice PREM vs CRUST1.0 and $\pm 5\%$ asymmetric-crust shifts at DUNE, verifies $(\Delta\rho/\rho)_{\rm crit}$ ceilings across six experiment configurations, and confirms NO–IO bi-probability clone intersections at T2K/NOvA vs complete separation at DUNE 1st max.
- **Pillar 4:** Computes all nine multi-baseline Asimov CPV discovery curves (unknown/known MO, $\sigma_\rho/\rho \in \{0\%, 3\%, 10\%\}$) across the full circle $\delta_{\rm CP} \in [0, 360^\circ)$ and the six benchmark angles $\{90^\circ, 194^\circ, 207^\circ, 211^\circ, 213.5^\circ, 270^\circ\}$, confirming every synergy threshold assertion.

## Sources

All sources listed below were directly downloaded and read:
1. P. Huber et al., *Snowmass Neutrino Frontier Report*, [arXiv:2211.08641](https://arxiv.org/abs/2211.08641) (2022), Sec. I.2 and Sec. II.2.
2. H. Minakata and H. Nunokawa, *Measuring Leptonic CP Violation by Low Energy Neutrino Oscillation Experiments*, Phys. Lett. B **495**, 369–377 (2000), [arXiv:hep-ph/0004114](https://arxiv.org/abs/hep-ph/0004114) (note: the PC-156 problem statement lists this URL as "Cervera et al., Phys. Lett. B, 2000"; the companion perturbative three-flavor paper by A. Cervera et al., *Golden measurements at a neutrino factory*, Nucl. Phys. B **579**, 17 (2000), [arXiv:hep-ph/0002108](https://arxiv.org/abs/hep-ph/0002108), was also opened and verified).
3. NOvA and T2K Collaborations, *Joint neutrino oscillation analysis from the T2K and NOvA experiments*, Nature **646**, 818–824 (2025), [arXiv:2510.19888](https://arxiv.org/abs/2510.19888).
4. JUNO Collaboration (T. Adam et al.), *Measurement of Neutrino Oscillation Parameters at JUNO and Indication of the Neutrino Mass Ordering*, [arXiv:2609.37895](https://arxiv.org/abs/2609.37895) (2026).
5. T2K Collaboration (K. Abe et al.), *Updated T2K measurement of neutrino oscillation parameters with the first data from the Gadolinium-loaded far detector*, [arXiv:2611.32106](https://arxiv.org/abs/2611.32106) (2026).
6. I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro, and T. Schwetz, *NuFit 7.0: global analysis of three-flavor neutrino oscillations: robustness or fragility of the mass ordering determination*, [arXiv:2612.27390](https://arxiv.org/abs/2612.27390) (2026), and official public $\Delta\chi^2$ release `v70.release-{TBoff,TByes}-{NO,IO}` at <https://www.nu-fit.org/?q=node/311>.
7. F. Capozzi, E. Lisi, F. Marcone, and A. Marrone, *Global analysis of neutrino oscillations and mass ordering in the light of JUNO*, [arXiv:2612.34662](https://arxiv.org/abs/2612.34662) (2026), and official public $\Delta\chi^2$ grids (`1D_ALL`, `2D_ALL`, `1D_SolRea_JUNO_ACdis`, `6D_ALL_Dm2`, `6D_ALLnoJUNO_Dm2`) at <https://global-nu.org/results.html>.
8. M. Beccaria, D. V. Forero, P. Martínez-Miravé, C. A. Ternes, M. Tórtola, and J. W. F. Valle, *Global fit analysis of neutrino oscillations in the JUNO era*, [arXiv:2612.18488](https://arxiv.org/abs/2612.18488) (2026).
9. T. Cheng, K. J. Kelly, M. Knobbe, and P. A. N. Machado, *Model-Independent Determination of Intrinsic Leptonic CP Violation*, [arXiv:2610.37744](https://arxiv.org/abs/2610.37744) (2026).
10. S. S. Chatterjee, S. Patra, T. Schwetz, and S. Sharma, *Probing T and CP Violation at DUNE and T2HK*, [arXiv:2608.15960](https://arxiv.org/abs/2608.15960) (2026).
11. G. Barenboim, S. J. Parke, and J. C. Sánchez Vargas, *Is Neutrino Disappearance Sensitive to T-Violation for Asymmetric Matter Profiles?*, [arXiv:2611.27985](https://arxiv.org/abs/2611.27985) (2026).
12. J. C. D'Olivo, J. A. Herrera Lara, and O. A. Sampayo, *Exact and hybrid neutrino oscillation probabilities via the evolution operator*, [arXiv:2611.08690](https://arxiv.org/abs/2611.08690) (2026).
13. P. A. N. Machado and J. P. Pinheiro, *Where does the neutrino Mass Ordering preference come from?*, [arXiv:2611.13629](https://arxiv.org/abs/2611.13629) (2026).
14. H. Minakata, *On the effective atmospheric-scale $\Delta m^2$ in neutrino oscillation*, [arXiv:2611.32481](https://arxiv.org/abs/2611.32481) (2026).
15. S. Dolan, *To Precision PMNS Measurements and Beyond: the status and prospects of long-baseline neutrino oscillation experiments* (ICHEP 2026), [arXiv:2612.18576](https://arxiv.org/abs/2612.18576) (2026).
16. T2K Collaboration, *Testing T2K's Bayesian constraints with priors in alternate parameterisations*, [arXiv:2507.02101](https://arxiv.org/abs/2507.02101) (2025).
17. DUNE Collaboration, *A Bayesian approach to the long-baseline neutrino oscillation sensitivity of DUNE*, [arXiv:2608.04059](https://arxiv.org/abs/2608.04059) (2026).

## Comparison with known results

- **Prior Physics Commons submissions:** A direct audit of `OpenRSI-Foundation/physics-commons` via the GitHub API (`"PC-156"`, `"[PC-156]"`, `"PC-000156"`, `"neutrino CP"`, `"delta_CP"`, `"Jarlskog"`) confirmed **0 prior submissions** for PC-000156 / PC-156 (the single search match on `"PC-156"` is unrelated closed issue `#7397` for `[PC-2639]`).
- **Versus T2K+NOvA joint analysis (`arXiv:2510.19888`, Nature 2025):** That analysis rested on pre-JUNO PDG 2020 priors, found essentially neutral mass ordering ($\text{BF}_{\rm IO/NO} = 1.3$), and reported $\delta_{\rm CP} = 203^\circ$ (NO, CP conservation within $3\sigma$) vs $275^\circ$ (IO, $>3\sigma$ CPV). Our analysis advances beyond `2510.19888` by integrating the December 2026 post-JUNO-207.2d global fits, showing that JUNO's $57.8\times$ Bayes-factor boost toward NO paradoxically lowers unconditional (ordering-marginalized) evidence for CPV, quantifying the $2.4\times$–$2.7\times$ flat-$\sin\delta_{\rm CP}$ prior amplification of $\text{BF}(\text{NO/IO})$, and proving that current T2K+NOvA reach has $0.0\%$ unconditional $3\sigma$ CPV coverage.
- **Versus NuFIT 7.0 (`2612.27390`), Bari 2026 (`2612.34662`), and Valencia 2026 (`2612.18488`):** None of the three December 2026 global-fit papers diagnoses why their NO CP-conservation significances differ by $>4.5\times$ in $\Delta\chi^2$ ($0.34/0.42$ vs $1.89$ vs $\sim 0.5$); we prove this split reduces to $0.02$ units of $\chi^2$ once conditioned on the lower octant and trace it to the FHC appearance ridge. Neither Bari 2026 nor Valencia 2026 reports $J_{\rm CP}^{\max}$ or $J_{\rm CP}$; we deliver the first continuous-spline pre- vs post-JUNO $J_{\rm CP}^{\max}$ and $J_{\rm CP}$ tables for Bari 2026 (cross-checked against NuFIT 7.0 Eq. (2.6) to four decimal places), establish the post-JUNO $84.4\%$ $\theta_{13}$ variance bottleneck, quantify JUNO's indirect disappearance $\cos\delta_{\rm CP}$ pull, and provide non-Wilks / octant-switching Feldman–Cousins recalibration where all three papers quote naive $\sqrt{\Delta\chi^2}$ significances.
- **Versus Cheng–Kelly–Knobbe–Machado (`arXiv:2610.37744`):** Their two-baseline linear matter-cancellation estimator for `(HK, DUNE)` assumes matter asymmetry is strictly linear in $\rho L$. We prove the strict odd/even $\lambda$-parity structure for symmetric profiles, quantify their $\mathcal{O}(\lambda^3)$ false-CPV residual (up to $3.15\times 10^{-4}$) and $\mathcal{O}(\lambda^2)$ amplitude distortion (up to $-15.5\%$), and construct the closed-form three-baseline odd-cubic Vandermonde eliminator for `(HK, NOvA, DUNE)`, reducing false CPV by $67.7\times$–$282.8\times$ at a modest $1.48\times$ noise-norm factor.
- **Versus `arXiv:2611.27985`, `arXiv:2608.15960`, `arXiv:2507.02101`, and `arXiv:2612.18576`:** We extend the asymmetric-profile discussion of `2611.27985` with concrete 128-slice PREM vs CRUST1.0 and $\pm 5\%$ asymmetric-crust biases ($+9.60^\circ$ at DUNE 1st max vs $-1.65^\circ$ at 2nd max), extend T2K's single-experiment Haar-prior check (`2507.02101`) to all four Dec 2026 global-fit datasets (showing $0.01\%$–$0.02\%$ Haar invariance alongside $2.4\times$–$2.7\times$ $\sin\delta_{\rm CP}$ amplification), and evaluate post-JUNO-207.2d multi-baseline discovery reach specifically across the Dec 2026 NO best-fit window $[194^\circ, 213.5^\circ]$, demonstrating that joint HK+DUNE operation is required for $5\sigma$ discovery at $207^\circ$–$211^\circ$ and for $3\sigma$ evidence at $194^\circ$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-029 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
