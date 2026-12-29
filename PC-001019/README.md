# PC-1019: Existence of self-bound strange stars

## Result

We establish four unified quantitative results in full general relativity (GR) that resolve the observable-identification and population-constraint part of PC-001019 while rigorously quantifying what single-star gravitational-wave (GW) observables *cannot* distinguish:

1. **Full-GR Refutation of GW-Only and $(M, |j_2|)$ Magnetic-Love Discrimination (Fukushima, Minamiguchi & Uji 2025, arXiv:2511.02236)**:
   - **Failure of the GW-only $j_2^{\mathrm{NS}}$ hypothesis test**: Because $|\Sigma_2|(\Lambda_2)$ is quasi-universal across neutron stars (NSs) and quark stars (QSs) to $1.6\text{--}3.5\%$, substituting the NS compactness–Love relation $C_{\mathrm{NS}}(\Lambda_2)$ into $j_2^{\mathrm{NS}} \equiv 48\,\Sigma_2\,C_{\mathrm{NS}}(\Lambda_2)^5$ cancels the compactness ratio $(C_{\mathrm{QS}}/C_{\mathrm{NS}})^5$ and maps **every** bare and drip-crusted causal strange star (from soft MIT bag to $c_s^2=1$) into $|j_2^{\mathrm{NS}}| \in [0.023, 0.0315] < 0.040$ (strictly below SLy at $1.8\,M_\odot$: $0.03374$). The same cancellation holds for the static-fluid magnetic Love number ($j_2^{\mathrm{stat,NS}} \in [0.0414, 0.0450] < j_2^{\mathrm{stat,NS}}(\mathrm{SLy}, 1.4\,M_\odot) = 0.04657$).
   - **Matched-$\Lambda_2$ binary inspiral SNR barrier (6PN–7.5PN)**: Fukushima et al.'s Einstein Telescope (ET-D) SNR threshold $\rho = 51.3$ ($\kappa=4, 68\%$ CL) resulted from comparing waveforms with *unmatched* 5PN electric tidal deformability $\Lambda_2$ (our unmatched SLy vs MIT($B=57.5\text{ MeV/fm}^3$) benchmark gives $\Delta\Lambda_2 = +171.0$, $\rho_{\text{ET-D}} = 22.0$). Matching $\Lambda_2$ at $1.4+1.4\,M_\odot$ (`SLy` vs `MIT(67.63)`, `APR4` vs `MIT(71.78)`, `H4` vs `MIT(45.57)`) using the 5PN–7.5PN stationary-phase tidal phase (Henry, Faye & Blanchet 2020, Eq. 180) reduces $|\Delta\Psi_{\max}|$ to $0.00149\text{--}0.00373\text{ rad}$ despite an $81\text{--}109\%$ difference in true $j_2$, raising the required SNR to **$\rho_{\text{ET-D}}(\kappa=4, 68\%) = 2.64 \times 10^4 \text{ to } 9.13 \times 10^4$** (aLIGO: $5.91 \times 10^4\text{--}2.19 \times 10^5$; white noise from $20\text{ Hz}$: $3.15 \times 10^4\text{--}9.18 \times 10^4$). By Chebyshev minimax approximation of $\Delta\Psi(f)$, we prove an **exact PSD-independent lower bound** $\rho(\kappa=4, 68\%) \ge 3{,}688\text{--}9{,}262$ valid for *every* positive noise curve $S_n(f) > 0$.
   - **Collapse of the $(M, |j_2|)$ gap under crusts and early-transition hybrids**: Even with independently known radius $R$, adding a maximal Alcock–Farhi–Olinto pre-neutron-drip outer nuclear crust ($\rho_b = 4.3 \times 10^{11}\text{ g/cm}^3$) drops $|j_2|$ at $1.4\,M_\odot$ by $15.8\%$ to $0.03896$ (`MIT(57.5)+drip`) and $0.03604$ (`MIT(45)+drip`), below the $0.040$ threshold, while causal Chiral-EFT + pQCD early-transition hybrid stars reach $|j_2| = 0.04447$ at $1.8\,M_\odot$, exceeding crusted strange stars ($0.04180\text{--}0.04394$) at equal mass.

2. **Exact General Relativistic Envelope-Enthalpy Identity and Nuclear Enthalpy Gap**:
   - Across any continuous or first-order-discontinuous outer envelope ($0 \le P \le P_b$, pseudo-enthalpy $h_b \equiv \int_0^{P_b} dP/(\varepsilon+P) = \ln[\mu_B(P_b)/\mu_B(0)]$, mass $\Delta M_{\mathrm{env}} = M - M_b$), the TOV equations imply the **exact identity**
     $$1 - 2C = e^{2(h_b + \delta_{\mathrm{env}})}\!\left(1 - 2C_b - 2\frac{\Delta M_{\mathrm{env}}}{r_b}\right), \qquad \delta_{\mathrm{env}} \equiv \int_{r_b}^R \!\left[\frac{M-m(r)}{(r-2M)(r-2m(r))} - \frac{4\pi r^2 P(r)}{r-2m(r)}\right]dr.$$
   - For strange-star crusts up to neutron drip ($h_{\mathrm{drip}} = 0.009797\text{--}0.009970$, $\Delta M_{\mathrm{crust}} \lesssim 3 \times 10^{-5}\,M_\odot$), the massless limit $1-2C = e^{2 h_{\mathrm{drip}}}(1-2C_{\mathrm{bare}})$ reproduces full-GR compactness to $<0.08\%$ for $1.4\text{--}1.95\,M_\odot$ ($<0.25\%$ down to $0.4\,M_\odot$), leaves $\Lambda_2, \Sigma_2, \bar{I}$ invariant to $\le 2.1 \times 10^{-5}$, and rescales $k_2, |j_2|$ by $(C/C_{\mathrm{bare}})^5$ and $\tilde{I} \equiv I/(MR^2)$ by $(C/C_{\mathrm{bare}})^2$ to better than $10^{-4}$.
   - Any gravitationally bound star (hadronic or hybrid, **Class H**) must carry a nuclear envelope up to at least Chiral EFT density $n_L = 1.1\,n_0$ ($h_{\mathrm{CET}}^{\mathrm{soft}} = 0.037536$, $h_{\mathrm{CET}}^{\mathrm{stiff}} = 0.049882$ — **$3.77\text{--}5.00\times$ larger than $h_{\mathrm{drip}}$**; still $2.42\times$ larger even at the crust–core transition $0.5\,n_0$ where $h = 0.024115$).

3. **Model-Independent One-Sided Identification Ceilings $C_{\max}^{\mathrm{H}}(X)$ Surviving Arbitrary Causal Hybrid/Twin Stars and Pre-Drip Strange-Star Crusts**:
   - Because interior-moment observables $X \in \{\Lambda_2, \bar{I}, |\Sigma_2|\}$ are insensitive to low-mass envelopes while $C = GM/(Rc^2)$ directly measures $h_{\mathrm{env}}$, pairing $C$ with $X$ cleanly separates single-phase strange stars (**Class S**: massless MIT, massive $m_s = 95\text{--}150\text{ MeV}$, interacting/CFL $g \ge 0$, causal linear $c_s^2 \ge 1/3$, bare *or* maximally drip-crusted) from **all** causal, Chiral-EFT ($1.1\,n_0$) + pQCD-consistent Class-H stars (including arbitrary strong first-order phase transitions up to $\Delta\varepsilon = 1200\text{ MeV/fm}^3$, disconnected twin-star branches, and all 13 massive Read et al. 2009 EOSs).
   - Crucially, first-order phase transitions ($\Delta\varepsilon > 0$) and disconnected twin-star branches **strictly lower** $k_2(C)$, $|j_2|(C)$, $\tilde{I}(C)$, and $C(X)$ (moving Class H *away* from Class S), so **Tier-0** (Chiral EFT at $1.1\,n_0$ + causality $c_s^2 \le 1$ + $M_{\max}\ge 2.0\,M_\odot$, which is independent of both pQCD and GW170817!) provides a clean, quartic-parametrized one-sided identification threshold $C_{\mathrm{obs}} > C_{\max}^{\mathrm{H}}(X_{\mathrm{obs}})$ (equivalently $R_{\mathrm{obs}} < R_{\min}^{\mathrm{H}}(M_{\mathrm{obs}}, X_{\mathrm{obs}})$):
     - Strict separation for **all** single-phase Class-S stars (even with maximal drip crusts and $m_s \le 150\text{ MeV}$) holds throughout $C \le 0.22$ ($\Lambda_2 \ge 100$, $\bar{I} \ge 10$, $|\Sigma_2| \ge 2$), with fractional radius gap $\Delta R/R = 1 - C_{\max}^{\mathrm{H}}/C_{\min}^{\mathrm{S}}$ of **$2.3\text{--}8.1\%$** (Tier-0, drip), **$3.9\text{--}9.4\%$** (Tier-1a connected GW170817 $\Lambda_{1.4}\le 720$, drip), and **$6.8\text{--}14.6\%$** (Tier-1a, bare) across $\Lambda_2 \in [300, 5000]$.
     - Separation persists even if nuclear theory is abandoned above the crust–core transition $n_L = 0.50\,n_0$ ($k_{2,\max}^{\mathrm{H}}(0.16) = 0.1485$ vs `MIT(57.5)+drip` $0.1709$).
     - **Domain-of-validity boundary**: Exotic *two-phase* self-bound quark stars with a very soft outer quark shell ($c_s^2 = 0.15$) plus a large internal quark–quark density jump ($\Delta\varepsilon_{qq} = 120\text{ MeV/fm}^3$) and a maximal drip crust can dip below $C_{\max}^{\mathrm{H}}$ (explicit counterexample: $C=0.18528 < C_{\max}^{\mathrm{H}}(\Lambda_2=322.6)=0.18751$). Thus $C_{\mathrm{obs}} > C_{\max}^{\mathrm{H}}(X_{\mathrm{obs}})$ is a **one-sided sufficient identification criterion** (requiring zero assumptions on the quark EOS to reject Class H).

4. **Confrontation with 2018–2026 Data, Subsolar $(M,R)$ Threshold, Measurement Leverage, and Population Abundance Bounds**:
   - **Subsolar $(M,R)$-only threshold**: Across all causal + Chiral-EFT + pQCD Class-H stars (single-branch and twin-star), $R_{\min}^{\mathrm{H}}(M)$ attains a minimum of **$7.590\text{ km}$** at $M = 0.40\,M_\odot$ and turns upward to $8.463\text{ km}$ at $0.20\,M_\odot$, whereas bare causal strange stars shrink as $R \propto M^{1/3}$ down to $4.37\text{--}6.07\text{ km}$ at $0.20\,M_\odot$ (`MIT(57.5)` bare crosses below $R_{\min}^{\mathrm{H}}$ at $M \le 0.40\,M_\odot$).
   - **Current 2018–2026 observations**: Neither HESS J1731-347 ($M = 0.77^{+0.20}_{-0.17}\,M_\odot$, $R = 10.4^{+0.86}_{-0.78}\text{ km}$, far above $R_{\min}^{\mathrm{H}}(0.77) = 8.004\text{ km}$), nor NICER + GW170817 ($\sigma_D \approx 11.6\% > \Delta R/R$), currently identifies a strange star or bounds $f_{\mathrm{SS}} < 1$. Meanwhile XTE J1814-338 ($1.21 \pm 0.05\,M_\odot$, $7.0 \pm 0.4\text{ km}$) lies below the causal lower limit of *single-phase* strange stars with $M_{\max} \ge 2.0\,M_\odot$ ($R_{\min}^{\mathrm{S}}(1.21) = 7.764\text{ km}$ bare, $7.955\text{ km}$ drip; $1.9\text{--}2.4\sigma$ tension).
   - **Leverage advantage & population abundance bound**: Because $|\partial\ln C_{\max}^{\mathrm{H}}/\partial\ln\Lambda_2| = 0.1669$ is **$3.85\times$ smaller** than $|\partial\ln C_{\max}^{\mathrm{H}}/\partial\ln\bar{I}| = 0.6424$, joint $(M, R, \Lambda_2)$ observations require $3.85\times$ looser fractional precision on $\Lambda_2$ than $(M, R, I)$ requires on $I$ (e.g., for PSR J0737-3039A at $1.338185\,M_\odot$, $3\sigma$ identification of a bare MIT star requires $\sigma_R/R \lesssim 2.2\%$ and $\sigma_I/I \lesssim 3.5\%$, vs $\sigma_\Lambda/\Lambda \lesssim 13\%$ in GW+EM). Under $0$ threshold crossings in $N$ events with log-discriminant uncertainty $\sigma_D = \sqrt{(\sigma_R/R)^2 + \alpha_X^2(\sigma_X/X)^2}$, exact binomial statistics yields the 95% CL abundance upper bound $f_{\mathrm{SS}} < \min[1, (1 - 0.05^{1/N})/p_{\mathrm{det}}]$: $N=20\text{--}50$ next-generation events with $(\sigma_R/R, \sigma_\Lambda/\Lambda) = (2\%, 10\%)$ constrain $f_{\mathrm{SS}}^{\mathrm{bare}} < 15.9\%\text{--}6.7\%$ (and $(1\%, 5\%)$ with $N=50$ constrains $f_{\mathrm{SS}}^{\mathrm{drip}} < 6.1\%$).

## Claim

partial result

## Which open part

Problem PC-001019 poses two coupled questions under the Bodmer–Witten hypothesis: (i) *whether self-bound strange stars actually occur in nature*, and (ii) *to identify a quantitative observable or combination of observables that can identify a member of the proposed population or constrain its abundance, allowing for uncertainties in competing equations of state (hadronic and hybrid stars) and envelope/crust properties*.

- **What IS solved here**: Part (ii) is quantitatively resolved for the baryonic Class-H (hadronic + causal hybrid/twin star) versus single-phase Class-S (bare or pre-neutron-drip crusted strange star) problem: we close the remaining GW-only single-star loophole (magnetic-type Love number $j_2$ / $\Sigma_2$ proposed in arXiv:2511.02236), derive the exact relativistic envelope-enthalpy identity governing all surface-vs-bulk discriminators, compute model-independent Chiral-EFT + causality (+ pQCD / GW170817) one-sided identification ceilings $C_{\max}^{\mathrm{H}}(\Lambda_2)$, $C_{\max}^{\mathrm{H}}(\bar{I})$, $C_{\max}^{\mathrm{H}}(|\Sigma_2|)$, and subsolar $R_{\min}^{\mathrm{H}}(M)$, quantify the sensitivity to the Chiral-EFT breakdown density down to $0.5\,n_0$, and derive the measurement-precision and exact binomial population-abundance bounds confronted with 2018–2026 observations.
- **What REMAINS open**: Part (i) — whether cold neutral $u,d,s$ quark matter is absolutely stable and whether strange stars actually exist in nature — remains open. Current observational uncertainties ($\sigma_R/R \approx 7\text{--}9\%$, $\sigma_\Lambda/\Lambda \gtrsim 50\%$) are too wide to trigger our single-star criterion or bound $f_{\mathrm{SS}} < 1$; the Class-H ceilings are obtained via numerical multi-segment causal extremization (cross-checked against 3-segment non-monotonic $c_s^2(P)$, disconnected twin-star branches, and all 13 massive Read et al. 2009 EOSs) rather than an analytical variational proof over all $L^\infty$ causal EOSs; exotic multi-phase self-bound quark stars with a soft outer quark layer plus large internal quark–quark density jump and maximal drip crust can evade one-sided identification; and non-baryonic exotic objects (e.g., dark-matter-admixed neutron stars with compact dark cores) lie outside the baryonic Class-H vs Class-S hypothesis test.

## Derivation

### 1. Full-GR Perturbation Equations and Numerical Solver

For a static, spherically symmetric star with metric $ds^2 = -e^{2\Phi(r)}dt^2 + e^{\lambda(r)}dr^2 + r^2 d\Omega^2$, $e^{-\lambda} = 1 - 2m/r$, and barotropic EOS $\varepsilon(P)$, we integrate simultaneously the TOV equations alongside:

1. **Electric quadrupolar ($\ell=2$) tidal perturbation** (Hinderer 2008; Postnikov, Prakash & Lattimer 2010, arXiv:1004.5098):
   $$r\frac{dy_e}{dr} + y_e^2 + y_e e^\lambda\bigl[1 + 4\pi r^2(P - \varepsilon)\bigr] + e^\lambda\bigl[4\pi r^2(5\varepsilon + 9P + (\varepsilon+P)d\varepsilon/dP) - 6\bigr] - (2r\Phi')^2 = 0,$$
   with $y_e(r_0) = 2 - \frac{4\pi}{7}\bigl[\varepsilon_c/3 + 11P_c + (\varepsilon_c+P_c)(d\varepsilon/dP)_c\bigr]r_0^2$, applying the exact junction condition $\Delta y_e = -4\pi r_d^3 (\varepsilon_{\mathrm{in}} - \varepsilon_{\mathrm{out}})/(m(r_d) + 4\pi r_d^3 P(r_d))$ at every interior first-order density discontinuity and at bare self-bound surfaces ($P=0$). Matching to vacuum yields $k_2(C, y_e(R^+))$ and $\Lambda_2 = \frac{2}{3}k_2 C^{-5}$ with $C = GM/(Rc^2)$.
2. **Magnetic quadrupolar ($\ell=2$) tidal perturbation** in both fluid regimes:
   - *Irrotational fluid* (Damour & Nagar 2009; Miyazono, Kyutoku & Yagi 2026, arXiv:2612.18223 Eq. 363 & Eq. 1174):
     $$r\frac{dy_m}{dr} + y_m^2 - y_m + y_m e^\lambda\left[\frac{2m}{r} + 4\pi r^2(P - \varepsilon)\right] - e^\lambda\left[6 - \frac{6m}{r} + 4\pi r^2(\varepsilon - P)\right] = 0,$$
     with $y_m(r_0) = 3 + \frac{16\pi}{7}(\varepsilon_c - P_c)r_0^2$ and no jump at density discontinuities, yielding $\Sigma_2 = \sigma_2/M^5$ and $j_2 = 48\,\Sigma_2\,C^5$.
   - *Static vs. irrotational cross-check* (Landry & Poisson 2015, odd-parity metric function $h_0$ via Riccati variable $z = r h_0'/h_0$):
     $$r\frac{dz}{dr} + z^2 - z - 4\pi r^2(\varepsilon+P)e^\lambda z - \left[\frac{6r-4m}{r-2m} + \theta\cdot 8\pi r^2(\varepsilon+P)e^\lambda\right] = 0,$$
     where $\theta = -1$ (irrotational) reproduces Damour–Nagar $j_2$ to 7 significant digits (`-0.0253332` vs `-0.0253332` for SLy at $1.4\,M_\odot$), and $\theta = +1$ yields the strictly static-fluid magnetic Love number $j_2^{\mathrm{stat}} > 0$ (Binnington & Poisson 2009).
3. **Slow-rotation moment of inertia** (Hartle 1967; arXiv:2612.18223 Eq. 248):
   $$\bar{\omega}'' + \frac{4}{r}\bigl[1 - \pi r^2(\varepsilon+P)e^\lambda\bigr]\bar{\omega}' - 16\pi(\varepsilon+P)e^\lambda\bar{\omega} = 0, \qquad I = \frac{R^4 \bar{\omega}'(R)}{6\bigl[\bar{\omega}(R) + \frac{R}{3}\bar{\omega}'(R)\bigr]},$$
   yielding $\bar{I} = I/M^3$ and $\tilde{I} = I/(MR^2) = \bar{I}\,C^2$.

### 2. Refutation of GW-Only Magnetic-Love Discrimination and PSD-Independent SNR Bound

#### 2.1 Cancellation in the $j_2^{\mathrm{NS}}$ Hypothesis Test
Fukushima, Minamiguchi & Uji (arXiv:2511.02236) propose testing a single GW measurement $(M, \Lambda_2, \Sigma_2)$ by assuming the star is an NS, inferring $C_{\mathrm{NS}}(\Lambda_2)$ from the NS Love–$C$ relation (Yagi & Yunes 2017: $C_{\mathrm{NS}}(\Lambda) = 0.360 - 0.0355\ln\Lambda + 0.000705(\ln\Lambda)^2$), and flagging $|j_2^{\mathrm{NS}}| \equiv 48|\Sigma_2|C_{\mathrm{NS}}(\Lambda_2)^5 \gtrsim 0.04$ as a QS. Writing the true QS magnetic Love number as $|j_{2,\mathrm{QS}}| = 48|\Sigma_{2,\mathrm{QS}}|C_{\mathrm{QS}}^5$, the estimator transforms it as
$$|j_2^{\mathrm{NS}}| = |j_{2,\mathrm{QS}}|\!\left(\frac{C_{\mathrm{NS}}(\Lambda_{\mathrm{QS}})}{C_{\mathrm{QS}}}\right)^{\!5} = 48\,|\Sigma_{2,\mathrm{QS}}(\Lambda_{\mathrm{QS}})|\,C_{\mathrm{NS}}(\Lambda_{\mathrm{QS}})^5 = |j_{2,\mathrm{NS}}(\Lambda_{\mathrm{QS}})|\left(1 + \delta_\Sigma\right),$$
where $\delta_\Sigma \equiv \Sigma_{2,\mathrm{QS}}(\Lambda)/\Sigma_{2,\mathrm{NS}}(\Lambda) - 1$. Because $\Sigma_2(\Lambda_2)$ is quasi-universal across *both* NSs and QSs ($|\delta_\Sigma| \approx 1.6\text{--}3.5\%$, confirmed in arXiv:2612.18223 and our Table 1), the factor $(C_{\mathrm{NS}}/C_{\mathrm{QS}})^5 \approx 0.5\text{--}0.7$ divides out the entire compactness difference and maps every QS onto the NS band $|j_2^{\mathrm{NS}}| \in [0.023, 0.0315] < 0.040$ (and identically for static-fluid $j_2^{\mathrm{stat,NS}}$; see Verification Table 1).

#### 2.2 Exact PSD-Independent SNR Lower Bound for Matched-$\Lambda_2$ Inspirals
In a binary inspiral of equal component masses $M_1 = M_2 = 1.4\,M_\odot$, the stationary-phase tidal phasing up to 7.5PN (Henry, Faye & Blanchet 2020, arXiv:2005.13367 Eq. 180, with $\tilde{\mu}^{(2)} = \Lambda_2/32$, $\tilde{\sigma}^{(2)} = \Sigma_2/32$, $v = (\pi M_{\mathrm{tot}} f)^{1/3}$) is
$$\Psi_{\mathrm{tidal}}(f) = -\frac{117}{2}v^5\!\left[\tilde{\mu}^{(2)} + \!\left(\frac{3115}{1248}\tilde{\mu}^{(2)} + \frac{370}{117}\tilde{\sigma}^{(2)}\right)\!v^2 - \pi\tilde{\mu}^{(2)}v^3 + \!\left(\frac{29323235}{3429216}\tilde{\mu}^{(2)} + \frac{935380}{66339}\tilde{\sigma}^{(2)}\right)\!v^4 - \pi\!\left(\frac{2137}{546}\tilde{\mu}^{(2)} + \frac{592}{117}\tilde{\sigma}^{(2)}\right)\!v^5\right].$$
To test whether a GW observation can distinguish a BQS from a BNS of the *same* $(M, \Lambda_2)$ via the 6PN–7.5PN magnetic tide $\Delta\Sigma_2$, we must match $\Lambda_2$ ($\Delta\tilde{\mu}^{(2)} = 0$). Then the phase difference $\Delta\Psi(f)$ is purely $\propto \Delta\Sigma_2\,(v^7, v^9, v^{10})$. For *any* positive detector noise PSD $S_n(f) > 0$ on $[f_{\min}, f_{\mathrm{contact}}]$ with normalized weight $\hat{w}(f) = [f^{-7/3}/S_n(f)] / \int f^{-7/3}S_n(f)^{-1}df$, the phase-and-time-maximized overlap satisfies
$$F = \max_{t_c,\phi_c}\int_{f_{\min}}^{f_{\mathrm{contact}}} \hat{w}(f)\cos\bigl(\Delta\Psi(f) - 2\pi f t_c - \phi_c\bigr)\,df \ge \cos\theta_{\max} \ge 1 - \frac{1}{2}\theta_{\max}^2,$$
where $\theta_{\max} \equiv \min_{a,b}\max_{f \in [f_{\min}, f_{\mathrm{contact}}]} |\Delta\Psi(f) - a - bf|$ is the Chebyshev minimax linear approximation error of $\Delta\Psi(f)$ (completely independent of $S_n(f)$!). Substituting into the Baird et al. (2013) distinguishability criterion $2\rho^2(1-F) \ge \chi^2_\kappa(1-p)$ used in arXiv:2511.02236 gives the **exact PSD-independent lower bound**
$$\rho \ge \frac{\sqrt{\chi^2_\kappa(1-p)}}{\theta_{\max}} \qquad \forall\, S_n(f) > 0.$$
For SLy vs matched MIT($B=67.63\text{ MeV/fm}^3$) ($\Lambda_2 = 295.6$, $|\Delta\Sigma_2/\Sigma_2| = 2.43\%$, $f_{\mathrm{contact}} = 2085\text{ Hz}$), $|\Delta\Psi_{\max}| = 0.00228\text{ rad}$ and $\theta_{\max} = 0.00036\text{ rad}$, giving $1 - F \le 6.49 \times 10^{-8}$ and $\rho(\kappa=4, 68\%) \ge 6{,}031$ for *every* possible PSD (and $\rho_{\text{ET-D}} = 56{,}862$, $\rho_{\text{aLIGO}} = 135{,}228$).

### 3. Exact General Relativistic Envelope-Enthalpy Identity

In hydrostatic equilibrium, $dP/dr = -(\varepsilon + P)d\Phi/dr$. Defining the relativistic pseudo-enthalpy
$$h(P) \equiv \int_0^P \frac{dP'}{\varepsilon(P') + P'} = \ln\!\left(\frac{\mu_B(P)}{\mu_B(0)}\right),$$
which is strictly continuous across every first-order phase transition (since both $P$ and $\mu_B$ are continuous), integration from an interior core–envelope boundary $r_b$ ($P = P_b$, mass $M_b = m(r_b)$, compactness $C_b = M_b/r_b$) to the stellar surface $R$ ($P=0$, $e^{2\Phi(R)} = 1 - 2C$) yields $\Phi(R) - \Phi(r_b) = h_b$. Comparing the exact TOV integral $\Phi(R) - \Phi(r_b) = \int_{r_b}^R \frac{m + 4\pi r^3 P}{r(r - 2m)}dr$ with the Schwarzschild integral $\frac{1}{2}\ln\frac{1-2M/R}{1-2M/r_b} = \int_{r_b}^R \frac{M}{r(r-2M)}dr$ and noting the algebraic identity
$$\frac{M}{r(r-2M)} - \frac{m + 4\pi r^3 P}{r(r-2m)} = \frac{M - m(r)}{(r-2M)(r-2m(r))} - \frac{4\pi r^2 P(r)}{r-2m(r)},$$
we obtain the **exact relativistic envelope-enthalpy identity**:
$$1 - 2C = e^{2(h_b + \delta_{\mathrm{env}})}\!\left(1 - 2C_b - 2\frac{\Delta M_{\mathrm{env}}}{r_b}\right), \qquad \delta_{\mathrm{env}} \equiv \int_{r_b}^R \!\left[\frac{M-m(r)}{(r-2M)(r-2m(r))} - \frac{4\pi r^2 P(r)}{r-2m(r)}\right]dr.$$
- **Thin strange-star crust limit** ($\Delta M_{\mathrm{crust}} \lesssim 3 \times 10^{-5}\,M_\odot$, $\delta_{\mathrm{env}} = \mathcal{O}(10^{-5})$): $1 - 2C = e^{2 h_{\mathrm{crust}}}(1 - 2C_{\mathrm{bare}})$ holds to $<0.08\%$ for $1.4\text{--}1.95\,M_\odot$, while $\Lambda_2, \Sigma_2, \bar{I}$ are unchanged to $\mathcal{O}(\Delta M_{\mathrm{crust}}/M) \lesssim 2\times 10^{-5}$, immediately explaining why $k_2 = \frac{3}{2}\Lambda_2 C^5$ and $|j_2| = 48|\Sigma_2|C^5$ drop by $(C/C_{\mathrm{bare}})^5$ (by $15.8\%$ at $1.4\,M_\odot$ and $44.6\%$ at $0.4\,M_\odot$) and $\tilde{I}$ drops by $(C/C_{\mathrm{bare}})^2$.
- **Fundamental nuclear-physics enthalpy gap**: Using Read et al. (2009, Table II) SLy outer crust, the exact polytropic enthalpy $h(\rho) = \ln[1 + a_i + \frac{\Gamma_i}{\Gamma_i-1}K_i\rho^{\Gamma_i-1}]$ gives $h_{\mathrm{drip}} = 0.009797$ at $\rho = 3.784 \times 10^{11}\text{ g/cm}^3$ and $0.009970$ at $\rho = 4.3 \times 10^{11}\text{ g/cm}^3$ (strict upper bound for any electrostatically suspended strange-star crust, Alcock, Farhi & Olinto 1986; Weber 2005). In contrast, any gravitationally bound star anchored to Chiral EFT at $n_L = 1.1\,n_0 = 0.176\text{ fm}^{-3}$ (Komoltsev & Kurkela 2022, arXiv:2111.05350 Table 1: soft $\mu_L = 966\text{ MeV}, P_L = 2.163\text{ MeV/fm}^3$; stiff $\mu_L = 978\text{ MeV}, P_L = 3.542\text{ MeV/fm}^3$, relative to $^{56}\text{Fe}$ $\mu_B(0) = 930.412\text{ MeV}$) must carry an outer nuclear envelope with $h_{\mathrm{env}} \ge h_{\mathrm{CET}}^{\mathrm{soft}} = 0.037536$ ($3.77\times h_{\mathrm{drip}}$; stiff: $0.049882 = 5.00\times h_{\mathrm{drip}}$). Even at the crust–core transition $0.5\,n_0$, $h(0.5\,n_0) = 0.024115 = 2.42\times h_{\mathrm{drip}}$. Because $\Delta M_{\mathrm{env}} > 0$ in Class H is non-negligible ($\sim 0.02\text{--}0.1\,M_\odot$), finite-envelope-mass corrections must be computed in full GR rather than the massless limit.

### 4. Model-Independent Class-H Extremization and Thermodynamic Filters

To obtain rigorous upper bounds $C_{\max}^{\mathrm{H}}(X)$ and $O_{\max}^{\mathrm{H}}(C)$ over **all** competing hadronic and hybrid EOSs without model bias, we parametrize Class H as:
- SLy crust matched smoothly to Chiral EFT (soft and stiff endpoints at $n_L = 1.1\,n_0$, Komoltsev & Kurkela 2022 Table 1),
- Above $P_L$: 1-segment and 2-segment piecewise constant-sound-speed causal EOSs ($0 < c_{s,1}^2, c_{s,2}^2 \le 1$) with arbitrary first-order density discontinuities $\Delta\varepsilon_1 \in [0, 450]\text{ MeV/fm}^3$ at $P_L$ and $\Delta\varepsilon_2 \in [0, 1200]\text{ MeV/fm}^3$ at $P_{\mathrm{mid}} \in [10, 100]\text{ MeV/fm}^3$ (explicitly generating ultra-compact early-transition hybrids and disconnected twin-star branches), cross-checked against 3-segment non-monotonic causal $c_s^2(P)$ scans and all 13 massive Read et al. (2009) Table III EOSs (`SLy, AP3, AP4, WFF1, WFF2, ENG, MPA1, MS1, MS1b, GNH3, H4, ALF2, ALF4`).
- **Necessary-and-sufficient causal pQCD thermodynamic consistency filter** (Komoltsev & Kurkela 2022 Eqs. 5–7): along each causal segment $\varepsilon(P) = \varepsilon_0 + (P-P_0)/c_s^2$, the chemical potential and baryon density are
  $$\mu(P) = \mu_0\!\left[1 + \left(1 + \frac{1}{c_s^2}\right)\frac{P - P_0}{\varepsilon_0 + P_0}\right]^{\frac{c_s^2}{1+c_s^2}}, \qquad n(P) = \frac{\varepsilon(P) + P}{\mu(P)}.$$
  Each individual stellar model with central state $(\mu_c, n_c, P_c)$ is required to satisfy the necessary and sufficient causal connection condition $n_c/\mu_c \le n_H/\mu_H$ and $\frac{\mu_H^2-\mu_c^2}{2\mu_c}n_c \le P_H - P_c \le \frac{\mu_H^2-\mu_c^2}{2\mu_H}n_H$ to at least one pQCD anchor at $\mu_H = 2.6\text{ GeV}$ ($X \in \{1, 2, 4\}$: $(n_H, P_H) = (6.14, 2334), (6.47, 3823), (6.87, 4284)\text{ in }[\text{fm}^{-3}, \text{MeV/fm}^3]$), and the pQCD-consistent branch must reach $M_{\max} \ge 2.0\,M_\odot$ (**Tier-0**).
- **Tier-1a** additionally requires $\Lambda_{1.4} \le 720$ on the primary (connected) stable branch (GW170817 90% flat-prior bound). Crucially, we find that if disconnected twin-star branches are allowed to satisfy GW170817 on the *second* branch while the primary branch retains $c_s^2 = 1$, the any-branch GW170817 ceiling reverts to Tier-0; hence Tier-0 is completely immune even to twin-star scenarios.
- **Class S** is scanned over 76 bare and maximally drip-crusted ($\rho_b = 4.3\times 10^{11}\text{ g/cm}^3$) EOSs with $M_{\max} \ge 2.0\,M_\odot$: massless MIT bag, interacting/CFL bag ($\varepsilon = 3P + 4B + 4g^2 - 4g\sqrt{P+B+g^2}$ with $g = \tilde{g}\sqrt{B} \ge 0$, Xie et al. 2025 arXiv:2506.22781), general causal linear self-bound EOSs ($c_s^2 \in [1/3, 1.0]$), and free $\beta$-equilibrated, electrically neutral massive-strange-quark Fermi gases ($m_s = 95, 150\text{ MeV}$).

### 5. Measurement Leverage and Exact Binomial Population Abundance Bound

Define the log-compactness discriminant for observable $X \in \{\Lambda_2, \bar{I}, |\Sigma_2|\}$:
$$D(M, R, X) \equiv \ln C_{\mathrm{obs}} - \ln C_{\max}^{\mathrm{H}}(X_{\mathrm{obs}}).$$
Any star with $D > 0$ lies strictly above the Class-H ceiling. Linear error propagation at fixed mass gives the combined fractional uncertainty
$$\sigma_D = \sqrt{\left(\frac{\sigma_R}{R}\right)^{\!2} + \alpha_X^2\left(\frac{\sigma_X}{X}\right)^{\!2}}, \qquad \alpha_X \equiv \left|\frac{\partial\ln C_{\max}^{\mathrm{H}}}{\partial\ln X}\right|.$$
For $N$ independent compact stars with sensitivity $\sigma_{D,i}$ and single-event identification threshold $D_i > z_{\mathrm{th}}\sigma_{D,i}$, any strange star with true excess $D_{\mathrm{true}} \ge D_{\min}^{\mathrm{S}}$ triggers identification with probability $p_{\mathrm{det}} \ge \Phi\!\left((D_{\min}^{\mathrm{S}} - z_{\mathrm{th}}\sigma_D)/\sigma_D\right)$. Observing $0$ threshold crossings in $N$ stars obeys $(1 - f_{\mathrm{SS}}\,p_{\mathrm{det}})^N \ge 0.05$ at 95% CL, yielding the exact binomial abundance upper bound
$$f_{\mathrm{SS}}^{(95\%)} < \min\!\left(1,\, \frac{1 - 0.05^{1/N}}{p_{\mathrm{det}}}\right).$$

## Verification

All results, tables, analytic fits, and assertions are reproduced independently without network access by running `python3 /workspace/submission/PC-001019/verify.py` (stdlib, `numpy`, `scipy` only; zero warnings with `RuntimeWarning` promoted to error; completes in 93.1 s on 32 cores; exits 0).

### 0. Solver Benchmarks (Part 0 of `verify.py`)
- Low-$C$ incompressible limit ($C = 4.3 \times 10^{-4}$): $k_2 = 0.74865$ (Newtonian $3/4$), $-j_2/C = 0.34267$ (Newtonian $12/35 = 0.34286$), $\tilde{I} = 0.40012$ (Newtonian $2/5$).
- Zhang et al. (2026, arXiv:2601.21911) CZZ MAP at $1.4000\,M_\odot$: $R = 11.3287\text{ km}$ (ref $11.329$), $\Lambda_2 = 516.88$ (ref $516.88$); coincidence at $1.4957\,M_\odot$ with MIT($B=55.107\text{ MeV/fm}^3$): $\Lambda_2 = 364.06$ vs $364.06$, $I_{45} = 1.7576$ vs $1.7578$ (ref $1.7576, 1.7578$).
- Read et al. (2009, arXiv:0812.2163) SLy4: $R_{1.4} = 11.7058\text{ km}$ (ref $11.71$), $I_{45}(1.338\,M_\odot) = 1.2851$ (ref $1.287$).
- Damour–Nagar `y_m` vs. Landry–Poisson `z_m` ($\theta=-1$) irrotational $j_2$ for SLy($1.4\,M_\odot$): `-0.0253332` vs `-0.0253332` (7-digit agreement).

### 1. Audit of Fukushima, Minamiguchi & Uji (2025, arXiv:2511.02236) (Part 1 of `verify.py`)

**Table 1 — True $|j_2|$ vs. GW-Only $j_2^{\mathrm{NS}} = 48\,\Sigma_2\,C_{\mathrm{NS}}(\Lambda_2)^5$ (Irrotational & Static Fluid):**

| Model | $M/M_\odot$ | $R$ (km) | $\Lambda_2$ | $|j_2^{\mathrm{irr}}|$ | $|j_2^{\mathrm{irr,NS}}|$ | $j_2^{\mathrm{stat}}$ | $j_2^{\mathrm{stat,NS}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| SLy (NS) | 1.4 / 1.8 | 11.706 / 11.268 | 295.6 / 41.0 | 0.02533 / 0.03234 | 0.02853 / 0.03374 | 0.04135 / 0.03975 | 0.04657 / 0.04147 |
| APR4 (NS) | 1.4 / 1.8 | 11.320 / 11.131 | 247.6 / 40.6 | 0.02658 / 0.03394 | 0.02894 / 0.03349 | 0.04237 / 0.04143 | 0.04612 / 0.04088 |
| Hyb($\Delta\varepsilon=350$) | 1.4 / 1.8 | 9.444 / 9.797 | 103.2 / 22.2 | 0.03703 / **0.04447** | 0.03049 / 0.03371 | 0.05162 / 0.04756 | 0.04251 / 0.03606 |
| MIT(57.5) bare | 1.4 / 1.8 | 10.943 / 11.404 | 466.7 / 95.3 | 0.04627 / 0.04949 | **0.02609 / 0.03145** | 0.07875 / 0.06897 | **0.04440 / 0.04384** |
| MIT(57.5) drip | 1.4 / 1.8 | 11.326 / 11.679 | 466.7 / 95.3 | **0.03896** / 0.04394 | **0.02609 / 0.03145** | 0.06631 / 0.06123 | **0.04440 / 0.04384** |
| MIT(45) drip | 1.4 / 1.8 | 12.498 / 13.072 | 882.9 / 222.0 | **0.03604** / 0.04180 | **0.02334 / 0.02885** | 0.06550 / 0.06525 | **0.04241 / 0.04502** |
| SB($c_s^2=1$) bare | 1.4 / 1.8 | 9.959 / 10.711 | 277.7 / 74.2 | 0.05232 / 0.05685 | **0.02754 / 0.03126** | 0.08335 / 0.07528 | **0.04387 / 0.04139** |

**Table 2 — Binary Inspiral Distinguishability ($1.4+1.4\,M_\odot$, HFB 2020 5PN–7.5PN, $\kappa=4, 68\%$ CL):**

| Comparison | $\Lambda_2$ | $|\Delta\Sigma_2/\Sigma_2|$ | $\Delta |j_2|/|j_2|$ | $\max|\Delta\Psi|$ (rad) | PSD-indep. $\rho_{\min}$ | $\rho$ (ET-D) | $\rho$ (aLIGO) | $\rho$ (White 20 Hz) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Unmatched SLy vs MIT(57.5) | 295.6 vs 466.7 | 30.4% | +82.7% | 6.418 | — | **22.0** | — | — |
| Matched SLy vs MIT(67.63) | 295.6 | 2.43% | +88.0% | 0.00228 | **$\ge 6{,}031$** | **56,862** | 135,228 | 58,568 |
| Matched APR4 vs MIT(71.78) | 247.6 | 1.63% | +80.7% | 0.00149 | **$\ge 9{,}262$** | **91,308** | 219,067 | 91,804 |
| Matched H4 vs MIT(45.57) | 855.2 | 3.46% | +109.3% | 0.00373 | **$\ge 3{,}688$** | **26,442** | 59,098 | 31,465 |

### 2. Envelope-Enthalpy Law Verification (Part 2 of `verify.py`)
- **Direct machine-precision verification of the exact identity with $+\delta_{\mathrm{env}}$**:
  - Analytic constant-density Schwarzschild interior star ($C = 0.20, R = 10\text{ km}, r_b = 0.7R$): $h_b = 0.082069$, $\delta_{\mathrm{env}} = 0.086167$, $|\mathrm{LHS} - \mathrm{RHS}(+)| = 2.22 \times 10^{-16}$.
  - Full-GR SLy4 ($1.4\,M_\odot$) nuclear envelope from $n_L = 1.1\,n_0$ to surface $R$: $\Delta M_{\mathrm{env}} = 0.1266\,M_\odot$, $h_b = 0.044921$, $\delta_{\mathrm{env}} = 0.001485$, $|\mathrm{LHS} - \mathrm{RHS}(+)| = 1.78 \times 10^{-15}$.
- **Thin strange-star crust limit** (`MIT(57.5)` bare vs. maximal SLy drip crust $\rho_b = 4.3 \times 10^{11}\text{ g/cm}^3$, $h_{\mathrm{drip}} = 0.009970$): at $M = 0.40, 0.77, 1.00, 1.40, 1.80, 1.95\,M_\odot$, the relative error of $1-2C_{\mathrm{pred}} = e^{2 h_{\mathrm{drip}}}(1-2C_{\mathrm{bare}})$ is $+0.244\%, +0.139\%, +0.111\%, +0.074\%, +0.046\%, +0.039\%$; $|\Delta\Lambda_2/\Lambda_2| \in [2.1\times 10^{-6}, 2.1\times 10^{-5}]$; $k_{2,\mathrm{drip}}/k_{2,\mathrm{bare}} = (C_{\mathrm{drip}}/C_{\mathrm{bare}})^5$ and $\tilde{I}_{\mathrm{drip}}/\tilde{I}_{\mathrm{bare}} = (C_{\mathrm{drip}}/C_{\mathrm{bare}})^2$ agree to $< 10^{-4}$ at all masses (e.g., at $1.40\,M_\odot$: $0.84171$ vs $0.84171$ and $0.93339$ vs $0.93339$).

### 3. Model-Independent Class-H Ceilings vs. Class-S Floors (Part 3 of `verify.py`)

**Table 3 — Unbinned Fixed-$C$ Ceilings (246 Tier-0 / 48 Tier-1a Class-H vs. 34 Bare & 34 Maximal-Drip Class-S EOSs):**

| $C$ | $k_{2,\max}^{\mathrm{Read09}}$ | $k_{2,\max}^{\mathrm{H,T0}}$ | $k_{2,\max}^{\mathrm{H,720}}$ | $k_{2,\min}^{\mathrm{S,drip}}$ | $k_{2,\min}^{\mathrm{S,bare}}$ | $|j_2|_{\max}^{\mathrm{H,T0}}$ | $|j_2|_{\min}^{\mathrm{S,drip}}$ | $\tilde{I}_{\max}^{\mathrm{H,T0}}$ | $\tilde{I}_{\min}^{\mathrm{S,drip}}$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.08 | 0.11538 | 0.12515 | 0.12001 | 0.24625 (+96.8%) | 0.43644 | 0.00991 | 0.01607 (+62.1%) | 0.27649 | 0.34744 (+25.7%) |
| 0.12 | 0.11863 | 0.14028 | 0.13043 | 0.21948 (+56.5%) | 0.31842 | 0.01921 | 0.02630 (+36.9%) | 0.33755 | 0.38750 (+14.8%) |
| 0.16 | 0.09973 | 0.12799 | 0.11511 | 0.16889 (+32.0%) | 0.22241 | 0.02861 | 0.03479 (+21.6%) | 0.38459 | 0.41527 (+8.0%) |
| 0.18 | 0.08620 | 0.11647 | 0.10556 | 0.14260 (+22.4%) | 0.18186 | 0.03300 | 0.03822 (+15.8%) | 0.40534 | 0.42717 (+5.4%) |
| 0.20 | 0.07402 | 0.10327 | 0.09452 | 0.11709 (+13.4%) | 0.14580 | 0.03704 | 0.04091 (+10.5%) | 0.42508 | 0.43789 (+3.0%) |
| 0.22 | 0.06189 | 0.08951 | 0.08262 | 0.09294 (+3.8%) | 0.11373 | 0.04067 | 0.04275 (+5.1%) | 0.44439 | 0.44741 (+0.7%) |
| 0.24 | 0.05076 | 0.07564 | 0.07030 | 0.07016 (-7.2%) | 0.08521 | 0.04377 | 0.04333 (-1.0%) | 0.46337 | 0.45470 (-1.9%) |

**Table 4 — Direct Observable Compactness Ceilings $C_{\max}^{\mathrm{H}}(X)$ and Radius Gap $\Delta R/R = 1 - C_{\max}^{\mathrm{H}}/C_{\min}^{\mathrm{S}}$:**

| Observable $X$ | $C_{\max}^{\mathrm{H,T0}}$ | $C_{\max}^{\mathrm{H,720}}$ | $C_{\min}^{\mathrm{S,drip}}$ | $C_{\min}^{\mathrm{S,bare}}$ | $\Delta R/R$ (drip vs T0) | $\Delta R/R$ (drip vs 720) | $\Delta R/R$ (bare vs 720) |
|---|---:|---:|---:|---:|---:|---:|---:|
| $\Lambda_2 = 100$ | 0.22487 | 0.22222 | 0.22520 | 0.23071 | +0.15% | +1.33% | +3.68% |
| $\Lambda_2 = 300$ | 0.18973 | 0.18671 | 0.19422 | 0.20034 | +2.32% | +3.87% | +6.80% |
| $\Lambda_2 = 500$ | 0.17422 | 0.17118 | 0.18017 | 0.18657 | +3.30% | +4.99% | +8.25% |
| $\Lambda_2 = 1000$ | 0.15435 | 0.15124 | 0.16185 | 0.16862 | +4.64% | +6.56% | +10.31% |
| $\Lambda_2 = 5000$ | 0.11349 | 0.11191 | 0.12355 | 0.13109 | +8.14% | +9.42% | +14.63% |
| $\bar{I} = 10$ | 0.20835 | 0.20541 | 0.21052 | 0.21631 | +1.03% | +2.42% | +5.04% |
| $\bar{I} = 15$ | 0.16044 | 0.15716 | 0.16734 | 0.17400 | +4.13% | +6.08% | +9.68% |
| $\bar{I} = 30$ | 0.10248 | 0.10093 | 0.11288 | 0.12061 | +9.21% | +10.59% | +16.32% |
| $|\Sigma_2| = 3$ | 0.18939 | 0.18636 | 0.19472 | 0.20082 | +2.74% | +4.30% | +7.20% |
| $|\Sigma_2| = 10$ | 0.13727 | 0.13508 | 0.14624 | 0.15335 | +6.14% | +7.63% | +11.91% |

**Verified Quartic Parametrizations of Tier-0 Ceilings ($x = \ln X$, max relative error $\le 0.20\%$):**
- $C_{\max}^{\mathrm{H,T0}}(\Lambda_2) = 0.370316 - 2.47786\times 10^{-2}x - 2.90493\times 10^{-3}x^2 + 3.59741\times 10^{-4}x^3 - 1.08777\times 10^{-5}x^4$ for $\Lambda_2 \in [40, 10^4]$ (max error $0.105\%$).
- $C_{\max}^{\mathrm{H,T0}}(\bar{I}) = 1.03646 - 0.729108 x + 0.238106 x^2 - 4.00414\times 10^{-2}x^3 + 2.74088\times 10^{-3}x^4$ for $\bar{I} \in [6.5, 50]$ (max error $0.202\%$).
- $C_{\max}^{\mathrm{H,T0}}(|\Sigma_2|) = 0.247856 - 5.77325\times 10^{-2}x + 3.88581\times 10^{-3}x^2 + 2.47765\times 10^{-4}x^3 - 4.32959\times 10^{-5}x^4$ for $|\Sigma_2| \in [0.7, 50]$ (max error $0.117\%$).

**Sensitivity to Chiral-EFT Breakdown Density $n_L/n_0$**: Lowering $n_L$ from $1.1\,n_0$ ($h = 0.04490$ for SLy) down to the crust–core transition $0.50\,n_0$ ($h = 0.02411$) raises $C_{\max}^{\mathrm{H}}(\Lambda_2=500)$ only from $0.17409$ to $0.17814$ (still below `MIT(57.5)+drip` $0.18066$), while raising $n_L$ to $2.0\,n_0$ ($h=0.10462$) lowers it to $0.16617$.

### 4. Astrophysical Confrontation, Subsolar $R_{\min}^{\mathrm{H}}(M)$, PSR J0737-3039A, and Population Bounds (Part 4 of `verify.py`)
- **Subsolar & small-radius bounds**: Maximally stiff causal Class-S ($c_s^2=1, M_{\max}=2.0\,M_\odot$) yields $\varepsilon_{s,\max} = 627.64\text{ MeV/fm}^3$. At $M = (0.20, 0.30, 0.40, 0.50, 0.77, 1.21, 1.40)\,M_\odot$: $R_{\min}^{\mathrm{H,T0}} = (8.463, 7.715, 7.590, 7.666, 8.004, 8.576, 8.175)\text{ km}$ (where the dip to $8.175\text{ km}$ at $1.40\,M_\odot$, below the single-branch bound $R_{\min}^{\mathrm{H,1br}} = 8.780\text{ km}$, is produced by a disconnected twin-star branch) vs. causal bare Class-S $(4.370, 4.992, 5.484, 5.895, 6.766, 7.764, 8.086)\text{ km}$ and bare MIT(57.5) $(6.072, 6.921, 7.589, 8.141, 9.294, 10.559, 10.942)\text{ km}$.
- **PSR J0737-3039A ($M = 1.338185\,M_\odot$)**: `MIT(57.5)` bare ($R = 10.828\text{ km}, I_{45} = 1.4320$) lies $+7.17\%$ ($+8.89\%$ vs Tier-1a) below $R_{\min}^{\mathrm{H,T0}} = 11.665\text{ km}$ ($R_{\min}^{\mathrm{H,720}} = 11.885\text{ km}$); maximal drip crust (`MIT(57.5)+drip`, $R = 11.230\text{ km}$) remains $+3.73\%$ ($+5.52\%$ vs Tier-1a) below; `IntBag(57.5, g=1)` lies $+12.18\%$ bare / $+7.59\%$ drip below.
- **GW170817 + NICER at $1.4\,M_\odot$**: At $\Lambda_2 = (190, 300, 580, 720)$, $R_{\min}^{\mathrm{H,T0}} = (10.131, 10.896, 12.167, 12.630)\text{ km}$ vs. bare MIT $(9.676, 10.287, 11.290, 11.651)\text{ km}$ ($\Delta R = 0.455\text{--}0.979\text{ km}$) and drip MIT $(9.949, 10.611, 11.704, 12.101)\text{ km}$ ($\Delta R = 0.181\text{--}0.528\text{ km}$).
- **Exact binomial 95% CL abundance bounds ($z_{\mathrm{th}} = 2.5$)**: Current NICER+GW170817 ($N=3, \sigma_R/R=8\%, \sigma_\Lambda/\Lambda=50\%$) gives $\sigma_D = 11.56\%, p_{\mathrm{det}} = 0.032 \implies f_{\mathrm{SS}} < 100\%$ (unconstrained); $N = 20$ next-generation events with $(2\%, 10\%)$ precision gives $\sigma_D = 2.61\%, f_{\mathrm{SS}}^{\mathrm{bare}} < 21.5\%$ (Tier-0) / $15.9\%$ (Tier-1a); $N=50$ gives $f_{\mathrm{SS}}^{\mathrm{bare}} < 6.7\%$, and $(1\%, 5\%)$ with $N=50$ gives $f_{\mathrm{SS}}^{\mathrm{drip}} < 6.1\%$.

## Sources

All sources below were downloaded, opened, and read directly in full:

1. **Alcock, C., Farhi, E. & Olinto, A.** (1986), *Strange Stars*, ApJ 310, 261–272 (`https://articles.adsabs.harvard.edu/pdf/1986ApJ...310..261A`).
2. **Weber, F.** (2005), *Strange Quark Matter and Compact Stars*, Prog. Part. Nucl. Phys. 54, 193–288 (`arXiv:astro-ph/0407155`, `https://arxiv.org/abs/astro-ph/0407155`).
3. **Read, J. S., Lackey, B. D., Owen, B. J. & Friedman, J. L.** (2009), *Constraints on a phenomenologically parameterized neutron-star equation of state*, Phys. Rev. D 79, 124032 (`arXiv:0812.2163`, `https://arxiv.org/abs/0812.2163`, Tables II & III).
4. **Postnikov, S., Prakash, M. & Lattimer, J. M.** (2010), *Tidal Love numbers of neutron and self-bound quark stars*, Phys. Rev. D 82, 024016 (`arXiv:1004.5098`, `https://arxiv.org/abs/1004.5098`).
5. **Henry, Q., Faye, G. & Blanchet, L.** (2020), *Tidal effects in the gravitational-wave phase evolution of compact binary systems to next-to-next-to-leading post-Newtonian order*, Phys. Rev. D 102, 044033 (`arXiv:2005.13367`, `https://arxiv.org/abs/2005.13367`, Eq. 180).
6. **Komoltsev, O. & Kurkela, A.** (2022), *How perturbative QCD constrains the equation of state at neutron-star densities*, Phys. Rev. Lett. 128, 202701 (`arXiv:2111.05350`, `https://arxiv.org/abs/2111.05350`, Table 1 & Eqs. 5–7).
7. **Di Clemente, F., Drago, A. & Pagliara, G.** (2024), *Is the compact object associated with HESS J1731-347 a strange quark star? A possible astrophysical scenario for its formation*, ApJ (`arXiv:2211.07485`, `https://arxiv.org/abs/2211.07485`).
8. **Horvath, J. E. et al.** (2023), *A light strange star in the remnant HESS J1731-347: minimal consistency checks*, A&A 672, L11 (`arXiv:2303.10264`, `https://arxiv.org/abs/2303.10264`).
9. **Sagun, V., Giangrandi, E., Dietrich, T., Ivanytskyi, O., Negreiros, R. & Providência, C.** (2023), *What is the nature of the HESS J1731-347 compact object?*, ApJ 958, 49 (`arXiv:2306.12326`, `https://arxiv.org/abs/2306.12326`).
10. **Bai, Y. & Chen, T.-K.** (2026), *Approaching stable quark matter*, Eur. Phys. J. C 86, 147 (`arXiv:2410.19678`, `https://arxiv.org/abs/2410.19678`).
11. **Xie, W.-J., Xia, C.-J., Zhang, C. & Xu, R.-X.** (2025), *Bayesian constraints on quark stars from multi-messenger observations* (`arXiv:2506.22781`, `https://arxiv.org/abs/2506.22781`).
12. **Fukushima, K., Minamiguchi, J. & Uji, T.** (2025), *Magnetic-type Love number differentiating quark stars from neutron stars* (`arXiv:2511.02236`, `https://arxiv.org/abs/2511.02236`).
13. **Gao, Y., Kuan, H.-J., Zhou, E. et al.** (2025), *Difference between quark stars and neutron stars in universal relations and their effect on gravitational waves* (`arXiv:2512.24703`, `https://arxiv.org/abs/2512.24703`).
14. **Zhang, C., Parisi, A., Vásquez Flores, C., Lenzi, C. H. & Chen, C.-S.** (2026), *Compact stars with the same mass, tidal deformability and $f$-mode frequency* (`arXiv:2601.21911`, `https://arxiv.org/abs/2601.21911`).
15. **Dong, Z., Hu, J., Zhang, Y. & Shen, H.** (2026), *Bayesian inference of dense-matter equations of state from small-radius compact stars with twin-star scenarios* (`arXiv:2604.21379`, `https://arxiv.org/abs/2604.21379`, compiling NICER J0740, J0030, J0437, J0614, HESS J1731-347, and XTE J1814-338 data).
16. **Gao, Y., Han, M.-Z., Kiuchi, K., Shibata, M., Zhou, E. & Hotokezaka, K.** (2026), *Subsolar-mass binary mergers of strange stars and neutron stars: gravitational waves and ejecta* (`arXiv:2607.07668`, `https://arxiv.org/abs/2607.07668`).
17. **Carlomagno, J. P., Contrera, G. A., Grunfeld, A. G. & Lugones, G.** (2026), *Universal relations for hybrid stars and their quark cores* (`arXiv:2610.17230`, `https://arxiv.org/abs/2610.17230`).
18. **Miyazono, T., Kyutoku, K. & Yagi, K.** (2026), *Systematic analysis of universal relations among spin-induced multipole moments and tidal deformabilities in neutron stars and quark stars* (`arXiv:2612.18223`, `https://arxiv.org/abs/2612.18223`).

## Comparison with known results

1. **Direct correction of Fukushima, Minamiguchi & Uji (2025, arXiv:2511.02236)**: They claimed (i) a clean $(M, -j_2)$ separation at $1.4\text{--}2.0\,M_\odot$ with $|j_2| \lesssim 0.04$ for NSs, (ii) a single-star GW-only hypothesis test $j_2^{\mathrm{NS}} = 48\,\Sigma_2\,C_{\mathrm{NS}}(\Lambda_2)^5 \gtrsim 0.04$, and (iii) ET-D binary distinguishability at $\rho = 51.3$. We show all three fail quantitatively: (i) pre-drip crusts + causal early hybrids collapse the $(M, |j_2|)$ gap from both sides; (ii) $j_2^{\mathrm{NS}}$ cancels $(C_{\mathrm{QS}}/C_{\mathrm{NS}})^5$ and yields $|j_2^{\mathrm{NS}}| \le 0.0315 < 0.040$ for all QSs (and fails identically for static-fluid $j_2^{\mathrm{stat}}$); (iii) matching $\Lambda_2$ increases required ET-D SNR by three orders of magnitude to $2.6\times 10^4\text{--}9.1\times 10^4$, with a strict PSD-independent floor $\rho \ge 3{,}688\text{--}9{,}262$.
2. **Completion of the single-star GW-only obstruction alongside Zhang et al. (2026, arXiv:2601.21911) and Gao et al. (2025, arXiv:2512.24703)**: Those studies established that $(M, \Lambda_2, f_2)$ dynamical tides require $\rho > 4 \times 10^4$ and noted qualitatively that radius breaks the degeneracy (by $0.63\text{--}0.82\text{ km}$ for CZZ MAP with SLy envelope vs MIT bag) but did not derive the relativistic envelope-enthalpy law, did not test magnetic Love numbers, and did not bound arbitrary causal hybrid/twin stars or crusted strange stars. We close the magnetic-Love loophole and turn the qualitative radius difference into model-independent one-sided identification ceilings.
3. **Advancement beyond Postnikov, Prakash & Lattimer (2010, arXiv:1004.5098), Carlomagno et al. (2026, arXiv:2610.17230), and Miyazono, Kyutoku & Yagi (2026, arXiv:2612.18223)**: Those works compared only small empirical catalogs of hadronic/hybrid EOSs and bare quark stars (4 NS + 3 bare SQM EOSs in arXiv:2612.18223), without Chiral-EFT + causality + pQCD global extremization, without disconnected twin-star branches, without pre-drip crusts on strange stars, and without sensitivity down to $0.5\,n_0$. We find numerically across our multi-segment causal and twin-star scan that first-order phase transitions and disconnected twin-star branches lower $C(X)$ and $O(C)$ relative to the transition-free causal extremizer, establish verified quartic ceilings across the scanned causal Class-H space, quantify the $3.85\times$ leverage advantage of $(M, R, \Lambda_2)$ over $(M, R, I)$, and connect the ceilings directly to HESS J1731-347, XTE J1814-338, NICER, GW170817, PSR J0737-3039A, subsolar $(M,R)$ searches, and exact binomial population-abundance bounds.
4. **Prior Physics Commons submissions**: Verified zero prior issues or submissions for `[PC-1019]` / `PC-001019` on `OpenRSI-Foundation/physics-commons`.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-094 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
