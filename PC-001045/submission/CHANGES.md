# Revision Summary for PC-001045 (Issue #11635)

This document summarizes how each of the three reviewer points on Physics Commons Issue #11635 has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Point 1: Correction of Theorem 1 Cramér–Rao Optimality Claim

**Reviewer request:** Correct the Cramér–Rao optimality claim in Theorem 1 because an isotropic background $B\delta_{ij}$ also enters $C_{nn}$ (and $C_{ht}, C_{th}$), and profiling $B$ over all nine components gives per-pair Fisher information proportional to $1 - \cos^2\Theta/3$ instead of $1/2$ for $\Delta_{\mathrm{hel}}$ ($\approx 1.77\times$ higher on average over $|\eta|<1$); either use that optimal estimator and redo all variances, pair counts, and Cramér–Rao bounds, or characterize $\Delta_{\mathrm{hel}}$ as non-optimal under $\mathcal{B}_{\mathrm{iso}}$ / state the wider background model under which it is optimal.

**Changes implemented (both done completely):**
1. **Exact 9-component Schur-complement proof and optimal estimator $\widehat{A}_{\mathrm{iso}}$ (Theorem 1a):**
   - Explicitly included all five nonzero components of $B\delta_{ij}$ in the helicity basis ($C_{hh}=C_{tt}=B\cos\Theta_{12}$, $C_{th}=-C_{ht}=B\sin\Theta_{12}$, $C_{nn}=B$, $\|R(\Theta_{12})\|_F^2 = 3$) and proved via the exact $2\times 2$ Schur complement that profiling $B(x)$ over all 9 components yields per-pair Fisher information $I_{\mathrm{iso}}(A\mid\Theta_{12}) = \frac{\alpha_A^2\alpha_B^2}{9}(1 - \frac{1}{3}\cos^2\Theta_{12})$.
   - Constructed the exact Cramér–Rao optimal score $\mathcal{Q}_{\mathrm{iso}}^{AB} = C_{hh,\mathrm{conn}}^{AB} - \cos\Theta_{12}\,P_{AB,\mathrm{conn}}$ and pointwise unbiased estimator $\widehat{A}_{\mathrm{iso}}^{AB} = \hat{\mathcal{Q}}_{\mathrm{iso}}^{AB}/(1 - \frac{1}{3}\cos^2\Theta_{12})$ (smooth even at collinear/back-to-back $\Theta_{12}=0,\pi$ with $\operatorname{Var}(\widehat{A}_{\mathrm{iso}}\mid\Theta_{12}) = 9/[\alpha_A^2\alpha_B^2(1 - \frac{1}{3}\cos^2\Theta_{12})]$), verified via $S^2\times S^2$ quadrature to $<10^{-14}$ and $4\times 10^5$-event weak-decay MC.
   - Confirmed the average gain over $|\eta|<1$: $\langle 1 - \frac{1}{3}\cos^2\Theta_{12}\rangle = 0.884383$ vs. $0.500000$ for $\Delta_{\mathrm{hel}}$ (**$1.7688\times \approx 1.77\times$**) and vs. $0.115617$ for scalar $P_{AB}$ (**$7.65\times$**).
2. **Exact status of $\Delta_{\mathrm{hel}}$ and wider background model $\mathcal{B}_{\mathrm{SO(2)}}$ (Theorem 1b):**
   - Explicitly stated that under the strictly isotropic model $\mathcal{B}_{\mathrm{iso}}$, $\Delta_{\mathrm{hel}} = C_{hh} - C_{tt}$ is a simple, **non-optimal** background-free estimator achieving $56.5\%$ of the Cramér–Rao bound ($4.32\times$ above scalar $P_{AB}$).
   - Identified the exact wider 3-parameter background class $\mathcal{B}_{\mathrm{SO(2)}} = \{B_1(e_{hh}+e_{tt}) + B_2 e_{nn} + B_3(e_{th}-e_{ht})\}$ under which $\Delta_{\mathrm{hel}}$ **is** Cramér–Rao optimal ($I_{\mathrm{SO(2)}} = \alpha_A^2\alpha_B^2/18$, verified via $4\times 4$ Schur complement to $0.00\times 10^0$).
   - Demonstrated the physical necessity of keeping both estimators: in $\Lambda\bar{\Lambda}$, relativistic Wigner-rotated $0^-$ ($^1S_0$) $s\bar{s}$ pairs lie in $\mathcal{B}_{\mathrm{SO(2)}}$ but outside $\mathcal{B}_{\mathrm{iso}}$, causing large positive leakage into $\widehat{A}_{\mathrm{iso}}^{\Lambda\bar{\Lambda}}$ ($+1.0938$ at $m_s=0.095\,\mathrm{GeV}$, $+0.6719$ at $m_s=0.30\,\mathrm{GeV}$) while vanishing identically in $\Delta_{\mathrm{hel}}^{\Lambda\bar{\Lambda}}$. Conversely, in same-sign pairs ($\Lambda\Lambda, \bar{\Lambda}\bar{\Lambda}$) where single-$s\bar{s}$ $0^\pm$ pairs are absent, $\widehat{A}_{\mathrm{iso}}^{\mathrm{SS}}$ is strictly optimal and safe.
3. **All variances, pair counts, detection thresholds, hypothesis tests, and $2\times 2$/$3\times 3$ Cramér–Rao bounds recomputed for BOTH $\widehat{A}_{\mathrm{iso}}$ (with exact $g(\Theta)=1-\frac{1}{3}\cos^2\Theta$ weighting) and $\Delta_{\mathrm{hel}}$:**

| Quantity | Old ($\Delta_{\mathrm{hel}}$ only, misclaimed optimal under $\mathcal{B}_{\mathrm{iso}}$) | New ($\widehat{A}_{\mathrm{iso}}$, true $\mathcal{B}_{\mathrm{iso}}$-optimal) | New ($\Delta_{\mathrm{hel}}$, $\mathcal{B}_{\mathrm{SO(2)}}$-optimal) |
|---|---:|---:|---:|
| Per-pair Fisher info ($\bar{\alpha}^4/9$ units, $|\eta|<1$) | $0.5000$ ($4.32\times$ vs. scalar) | **$0.8844$ ($1.77\times$ vs. $\Delta_{\mathrm{hel}}$, $7.65\times$ vs. scalar)** | $0.5000$ ($4.32\times$ vs. scalar) |
| Per-pair variance $\bar{\alpha}^4\operatorname{Var}$ at $\Theta=0.8\,\mathrm{rad}$ | $18.000$ | **$10.737$** (range $9.0\text{--}13.5$) | $18.000$ |
| STAR ($\epsilon=0.05\text{--}0.10$) $(+)$ $C_{5\sigma}$ ($\sigma_5$) | $(6.29\text{--}12.6)\times 10^{-4}$ ($0.0251\text{--}0.0355$) | **$(4.73\text{--}9.46)\times 10^{-4}$ ($0.0217\text{--}0.0308$)** | $(6.29\text{--}12.6)\times 10^{-4}$ ($0.0251\text{--}0.0355$) |
| STAR ($\epsilon=0.05\text{--}0.10$) $\mathrm{SS}$ $C_{5\sigma}$ ($\sigma_5$) | $(8.70\text{--}17.4)\times 10^{-4}$ ($0.0295\text{--}0.0417$) | **$(6.54\text{--}13.1)\times 10^{-4}$ ($0.0256\text{--}0.0362$)** | $(8.70\text{--}17.4)\times 10^{-4}$ ($0.0295\text{--}0.0417$) |
| ALICE Run 3 $(+)$ $C_{5\sigma}$ ($\sigma_5$) | $3.80\times 10^{-4}$ ($0.0195$) | **$2.86\times 10^{-4}$ ($0.0169$)** | $3.80\times 10^{-4}$ ($0.0195$) |
| $N_{3\sigma}$ Uniform vs. 3D ($1\,\mathrm{fm}$, Coal., $C_{\mathrm{rms}}=10^{-3}$) | $2.58\times 10^9$ ($4.1\times$ vs. 1D) | **$1.54\times 10^9$ ($6.9\times$ vs. 1D)** | $2.58\times 10^9$ ($4.1\times$ vs. 1D) |
| $N_{3\sigma}$ Glasma ($1\,\mathrm{fm}$) vs. 3D ($1\,\mathrm{fm}$, Coal.) | $5.04\times 10^9$ ($20.4\times$ vs. 1D) | **$2.72\times 10^9$ ($37.8\times$ vs. 1D)** | $5.04\times 10^9$ ($20.4\times$ vs. 1D) |
| 2-param CRB $\delta\xi/\xi$ at $\xi=4\,\mathrm{fm}$ (Coal. / Had.) | $13.8\%$ / $6.0\%$ | **$10.8\%$ / $4.6\%$** | $13.8\%$ / $6.0\%$ |
| 2-param CRB $\delta\xi/\xi$ at $\xi=1\,\mathrm{fm}$ (Coal. / Had.) | $25.55$ / $7.78$ | **$19.79$ / $6.09$** | $25.55$ / $7.78$ |

---

## Point 2: Withdrawal of Quantitative Reproduction Claim for arXiv:2611.04970 Fig. 4b and Discrete $l_{\mathrm{cell}}$ vs. Gaussian $\xi$ Audit

**Reviewer request:** Withdraw or repair the statement that the coalescence model quantitatively reproduces Fig. 4b of arXiv:2611.04970, correct the misquoted range (the paper reports $\mathcal{R}_{SL}\approx 3.5\text{--}3.6$ at $0.5\,\mathrm{fm}$ and $2.8$ at $2.0\,\mathrm{fm}$, not $2.8\text{--}4.4$), and distinguish the paper's discrete cell size $l_{\mathrm{cell}}$ from the Gaussian correlation length $\xi$.

**Changes implemented:**
1. **Withdrawn false claim & corrected published values:** Removed all claims that the instantaneous coalescence blast-wave model "quantitatively reproduces Fig. 4b of arXiv:2611.04970" and removed the misquoted "$2.8\text{--}4.4$" range. Extracted the published values directly from `main.tex` and the ROOT vector coordinates of `fig4.pdf` of arXiv:2611.04970 across $\mu_{5,0} = 0.55\text{--}0.80\,\mathrm{GeV}$:
   - $l_{\mathrm{cell}} = 0.5\,\mathrm{fm}$: $\mathcal{R}_{SL} = 3.52\text{--}3.62$ ($\approx 3.5\text{--}3.6$),
   - $l_{\mathrm{cell}} = 1.0\,\mathrm{fm}$: $\mathcal{R}_{SL} = 3.11\text{--}3.17$ ($\approx 3.1\text{--}3.2$),
   - $l_{\mathrm{cell}} = 2.0\,\mathrm{fm}$: $\mathcal{R}_{SL} = 2.74\text{--}2.85$ ($\approx 2.8$),
   - Uniform ($\infty$): $\mathcal{R}_{SL} = 1.20\text{--}1.22$ ($\approx 1.2$).
2. **Explicit $l_{\mathrm{cell}}$ vs. $\xi$ mapping and direct discrete-cell evaluation in `verify.py`:**
   - Derived the exact covariance of independent signs in discrete cubic cells of side $l_{\mathrm{cell}}$ (factorized tent kernel $\prod_{k=1}^3\max(0, 1 - |\Delta x_k|/l_{\mathrm{cell}})$) and proved that it maps to a smaller Gaussian length $\xi_{\mathrm{vol}} = l_{\mathrm{cell}}/\sqrt{2\pi} \approx 0.3989\,l_{\mathrm{cell}}$ (volume-matched) and $\xi_{\mathrm{rms}} = l_{\mathrm{cell}}/\sqrt{6} \approx 0.4082\,l_{\mathrm{cell}}$ (variance-matched), not $\xi = l_{\mathrm{cell}}$.
   - Implemented deterministic separable quadrature of the discrete 3D cubic cell model (both translation-averaged tent kernel and fixed grid) alongside the exact-$\cosh$ and Gaussian-$K_\parallel$ Fourier–Bessel kernels on the coalescence hypersurface:

| Scale | arXiv:2611.04970 Fig. 4b | Old statement | New 3D discrete cell (tent / fixed) | New 3D Gauss ($\xi_{\mathrm{vol}}$) | New 3D Gauss ($\xi=l$, $\cosh$ / G-$K_\parallel$) | New 2D cell / tube |
|---:|---:|---|---:|---:|---:|---:|
| $0.5\,\mathrm{fm}$ | $3.52\text{--}3.62$ | "reproduces $2.8\text{--}4.4$" (gave $4.45$) | **$4.47$ / $4.46$ ($+24.5\%$)** | $4.44$ | $4.30$ / $4.45$ | $3.08$ / $3.00$ |
| $1.0\,\mathrm{fm}$ | $3.11\text{--}3.17$ | gave $4.17$ | **$4.34$ / $4.35$ ($+37.9\%$)** | $4.35$ | $4.04$ / $4.17$ | $3.02$ / $2.84$ |
| $2.0\,\mathrm{fm}$ | $2.74\text{--}2.85$ | gave $3.55$ | **$4.13$ / $4.18$ ($+47.7\%$)** | $4.15$ | $3.45$ / $3.55$ | $2.90$ / $2.51$ |
| $\infty$ | $1.20\text{--}1.22$ | $1.170$ | **$1.168$** | $1.168$ | $1.168$ / $1.17$ | $1.17$ / $1.17$ |

3. **Accurate physical conclusion:** Explicitly explained the $+24.5\%$ to $+47.7\%$ overprediction as the expected difference between an instantaneous single-$p_T$ Cooper–Frye hypersurface and full non-equilibrium AMPT+CAT transport (parton rescattering, broad $0.5<p_T<6\,\mathrm{GeV}/c$ spectrum, coalescence smearing, and hadronic rescattering), while retaining the verified two-order-of-magnitude **imprinting-epoch chronometer** separating partonic/pre-coalescence ($\mathcal{R}_{SL}\sim 2\text{--}5$) from late hadronic freeze-out ($\mathcal{R}_{SL}\sim 300\text{--}1029$).

---

## Point 3: Event-by-Event Two-Point Vorticity Correlations (arXiv:1605.04024) and Narrowed Attribution Claim

**Reviewer request:** Either include event-by-event two-point vorticity correlations (such as the longitudinal vortex pairing of arXiv:1605.04024) in the background budget and show that the criteria reject them, or narrow the claim that the criteria rule out all competing mechanisms, because odd-rapidity cancellation need not hold for a $\Delta\phi$-dependent two-point correlation.

**Changes implemented (both included quantitatively AND attribution claim narrowed honestly):**
1. **Proof of odd-rapidity cancellation breakdown for odd $\Delta\phi$-harmonics:**
   - Proved that under $\mathcal{S}: (\eta_1, \eta_2, \Delta\phi)\mapsto(-\eta_1, \eta_2, \pi-\Delta\phi)$, even $\Delta\phi$-harmonics ($m=0,2,4$: mean global $P_y^2$, mean quadrupole $P_z$, SFF) cancel identically in both $\Delta_{\mathrm{hel}}$ and $\widehat{A}_{\mathrm{iso}}$, whereas **odd $\Delta\phi$-harmonics** ($m=1,3,5,\dots$ generated by event-by-event hot-spot vortex pairing) flip sign under $\Delta\phi\to\pi-\Delta\phi$ and **survive acceptance integration**.
   - Proved the closed-form Gudermannian identity Eq. (5) for $\mathcal{Q}_{\mathrm{iso}}$ ($\langle Q_z\cos\Delta\phi\rangle/\langle g\rangle = -0.14126$ at $m=1$, exact $0$ for $m=0$ and all $m\ge 2$) alongside the $\Delta_{\mathrm{hel}}$ odd-harmonic leakages ($\langle A_z\cos\Delta\phi\rangle = -0.22738$, $\langle A_z\cos 3\Delta\phi\rangle = -0.06128$, $\langle A_z\cos 5\Delta\phi\rangle = -0.02572$).
2. **Direct projection of all three cylindrical event-by-event vorticity components into Table 4.2 (using vector-extracted curves of arXiv:1605.04024 Fig. 3b & 2a/3a):**
   - **Mechanism 3b — Event-by-event longitudinal vortex pairing $C_{zz}^{\mathrm{ebe}}(\Delta\phi)$ (arXiv:1605.04024 Fig. 3b, Au+Au 200 GeV 20–30%, plus $2.24\times$ shear-enhanced benchmark matching STAR $f_z^2/2 = 9.23\times 10^{-6}$, 0–5% central hot spots, and Pb+Pb 2.76 TeV):** Odd harmonics ($a_1=+0.898\times 10^{-6}$, $a_3=+2.119\times 10^{-6}$) break acceptance cancellation, **but yield strictly NEGATIVE biases** in both observables ($\Delta_{\mathrm{hel}}(\Delta R<1) = -1.70\text{ to }-3.80\times 10^{-6}$, acc.-int. $-3.35\text{ to }-7.49\times 10^{-7}$; $\widehat{A}_{\mathrm{iso}}(\Delta R<1) = -9.41\times 10^{-7}\text{ to }-2.11\times 10^{-6}$, opt.-acc. $-1.27\text{ to }-2.84\times 10^{-7}$; negative in both $\eta_1\eta_2\gtrless 0$ hemispheres) with dominant positive companion $C_{tt}$ ($5.6\times C_{hh}$) and $C_{nn}$ ($2.3\times C_{hh}$). Thus longitudinal vortex pairing is **rejected by our positivity Criteria (i)–(ii) and tensor Criterion (iii)**, and is $\gtrsim 100\times$ below $C_{5\sigma}$.
   - **Mechanism 3c — Event-by-event transverse circular vortex rings $C_{\phi\phi}^{\mathrm{ebe}}$ (arXiv:1605.04024 Fig. 2a/3a):** Satisfies $C_{hh}^{\phi\phi} \equiv 0$ identically and $C_{tt}^{\phi\phi} > 0$, producing strictly **NEGATIVE** biases ($\Delta_{\mathrm{hel}} = -5.41\times 10^{-7}$ short, $-5.68\times 10^{-7}$ acc.-int.; $\widehat{A}_{\mathrm{iso}} = -3.18\times 10^{-7}$ short, $-1.41\times 10^{-7}$ opt.-acc. at $\langle P_\phi^2\rangle \sim 10^{-6}$)—**rejected by positivity and Criterion (iii)**.
   - **Mechanism 3d — Event-by-event radial vorticity / fluid kinetic-helicity fluctuations $C_{rr}^{\mathrm{ebe}}$ (symmetrically degenerate background; claim narrowed!):** Explicitly showed that localized positive $\langle P_r(\mathbf{p}_1) P_r(\mathbf{p}_2)\rangle$ generates **positive**, C-even $C_{hh}$, $\Delta_{\mathrm{hel}}$, and $\widehat{A}_{\mathrm{iso}}$ with small $C_{tt}, C_{nn}$, and **cannot be ruled out by symmetry or tensor criteria alone**. Narrowed the attribution claim accordingly: mechanisms 2, 3a, 3b, 3c, 4, 5, 6a, 6b, and 7 are algebraically or sign/tensor-eliminated, whereas mechanism 3d is excluded **quantitatively** at the $5\sigma$ reach by viscous-hydrodynamic bounds ($\Delta_{\mathrm{hel}} \lesssim 1.11\times 10^{-6}$ vorticity-only from arXiv:1605.04024 to $1.11\times 10^{-5}$ with conservative shear upper bound from arXiv:2508.03496; acceptance-integrated $\le 3.80\times 10^{-6}$, $\ge 25\times$ below $C_{5\sigma}$) and must be cross-checked experimentally via companion $C_{nn}(\Delta\phi)/C_{tt}(\Delta\phi)$ vortex-pairing measurements, centrality/energy scans, longitudinal reach, and $p_T$ scaling.
