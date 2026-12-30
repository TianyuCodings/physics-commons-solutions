# PC-7873: Neutron–proton effective-mass splitting near and above nuclear saturation

## Result

For uniform cold neutron-rich nucleonic matter of baryon density $\rho$ and isospin asymmetry $\delta = (\rho_n - \rho_p)/\rho$, using the problem's Fermi-surface Landau effective-mass definition
$$m^*_\tau(\rho,\delta) \equiv \left.\frac{k}{\partial e_\tau(\rho,\delta,k)/\partial k}\right|_{k = k_F^\tau}, \qquad k_F^\tau = \hbar\left[3\pi^2\frac{\rho}{2}(1+\tau\delta)\right]^{1/3} \quad (\tau = +1\text{ for }n,\ -1\text{ for }p),$$
and $\Delta m^*_{np}(\rho,\delta) \equiv [m^*_n(\rho,\delta) - m^*_p(\rho,\delta)]/m_N$, our quantitative harmonization and systematic decomposition of intermediate-energy heavy-ion collision (HIC) analyses yields three concrete, script-verified bounds:

### 1. Full Systematic-Variation Range Across HIC Treatments of In-Medium Scattering and Light-Cluster Formation
When treatments of in-medium $NN$ scattering and light-cluster formation are varied unrestrictedly across published HIC analyses of neutron/proton spectra, collective flows, and stopping (FOPI dcQMD `arXiv:2407.16411`, SπRIT ImQMD-Sky `arXiv:2312.06678`, SπRIT dcQMD pions `arXiv:2103.06861`, NSCL ImQMD-Sky `arXiv:1904.12471` and `arXiv:2506.17973`), the inferred saturation-density splitting spans:
$$\Delta m^*_{np}(\rho_0)/\delta \in [-0.54,\; +0.47] \quad \text{(unrestricted systematic envelope, raw model conventions)}.$$
Thus **HIC data alone do not fix even the sign of $\Delta m^*_{np}$ if thermodynamically inconsistent scattering or late-time coalescence are permitted**. The dominant systematic shifts at $\rho_0$ are quantitatively ordered as:
1. **Elastic scattering threshold shifts ON vs. OFF** (`2407.16411` Table 3): **$-0.63$** ($+0.17 \to -0.46$, flipping the sign, pushing $L$ from $63$ to $118\text{ MeV}$, and driving the unlike-isospin momentum-dependent coupling to an unphysical repulsive $C_u = +7.88\text{ MeV}$ with $U_{\rm Lane}$ rising to $+108\text{ MeV}$ at $p = 0.75\text{ GeV}/c$).
2. **Inelastic $NN \to N\Delta$ effective-mass scaling ON vs. OFF** (`2407.16411` Fig. 7): **$-0.24$** ($+0.17 \to -0.07$, landing directly on SπRIT's raw $-0.07^{+0.07}_{-0.06}$).
3. **Late-time ($t = 150\text{ fm}/c$) vs. local freeze-out MST coalescence** (`2407.16411` Fig. 7): **$+0.22$** ($+0.17 \to +0.39$, while distorting light-cluster multiplicities and depressing $K_0 \to 175\text{ MeV}$); by contrast, varying MST cutoffs ($\delta r \in [2.5, 4.5]\text{ fm}$, $\delta p \in [0.15, 0.35]\text{ GeV}/c$) at local freeze-out shifts $\Delta m^*_{np}/\delta$ by $< \pm 0.05$ ($< 0.6\sigma$).
4. **In-medium elastic cross-section suppression ($\eta$) vs. $m^*_v$ degeneracy in ImQMD-Sky** (`2312.06678` Fig. 1): exact Jacobian $\partial(\Delta m^*_{np}/\delta)/\partial(m^*_v/m_N) = -1.822$ at $(m^*_s, m^*_v) = (0.84, 0.88)$, paired with the posterior correlation slope $\mathrm{d}(m^*_v/m_N)/\mathrm{d}\eta \approx -1.0$, gives $\mathrm{d}(\Delta m^*_{np}/\delta)/\mathrm{d}\eta \approx +1.8$.
5. **Quadratic Skyrme vs. finite-range momentum-averaging bias** (derived analytically here with no free parameters): at $E_{\rm lab} = 270A\text{ MeV}$, projecting a finite-range potential with $m^*_{s,\rm NR}(k_F)/m_N = 0.729$ and $\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0)/\delta = +0.190$ onto quadratic Skyrme shifts the apparent isoscalar mass upward to $m^*_{s,\rm eff} \in [0.809, 0.866]$ (matching SπRIT's $0.84 \pm 0.01$) and attenuates the apparent splitting downward by **$-0.070$ to $-0.097$** (to $+0.093\text{--}+0.120$).
6. **Effective-mass convention offset in dcQMD** (proved to 6–7 digits on `1706.01300` Table 1): converting Cozma's reported FOPI value ($+0.17^{+0.10}_{-0.09}$, which uses the relativistic velocity rest mass $m^*_{\rm rest}$ at common $p = p_{F0}$) to the PC-7873 Fermi-surface Landau definition shifts $\Delta m^*_{np}(\rho_0)/\delta$ upward by **$+0.022$** (non-relativistic Landau, via $T_{\rm FS}^{\rm NR} = +0.0430$) or **$+0.059$** (relativistic Landau, via $T_{\rm FS}^{\rm rel} = +0.0718$).

### 2. Harmonized Bounds on $\Delta m^{*\rm FS}_{np}(\rho,\delta)$ Near and Above Saturation
Enforcing thermodynamically consistent energy-conserving scattering (with elastic threshold shifts and $m^*$-scaled fluxes), local freeze-out or coalescence-invariant clustering, and saturating finite-range optical potentials removes the sign conflict and gives positive splitting ($m^*_n > m^*_p$) across $0.43\,\rho_0 \le \rho \le 2.5\,\rho_0$:

- **Thermodynamically consistent finite-range HIC posterior** (inverted from Cozma 2024 FOPI `2407.16411` Table 3 to the PC-7873 Fermi-surface Landau definition; mutually consistent at $1\sigma$ with SπRIT $\pi^-/\pi^+$ spectral ratios `2103.06861` and compatible with de-biased SπRIT flow+stopping once scattering/threshold shifts are accounted for):

| Density $\rho$ [$\text{fm}^{-3}$] ($\rho/\rho_0$) | NR Landau FS $\Delta m^{*\rm FS}_{np,\rm NR}/\delta$ (68% CL; 95% CL) | Rel. Landau FS $\Delta m^{*\rm FS}_{np,\rm rel}/\delta$ (68% CL; 95% CL) | EDF family spread (4 families) | *Ab initio* RBHF (`2304.13333`, Bonn A) |
| :--- | :--- | :--- | :--- | :--- |
| $0.0688$ ($0.43\rho_0$, NSCL $\rho_s$) | $+0.121$ ($[+0.067,+0.180]$; $[+0.017,+0.232]$) | $+0.147$ ($[+0.090,+0.207]$; $[+0.038,+0.262]$) | $\pm 0.006$ | — |
| $0.0800$ ($0.50\rho_0$) | $+0.134$ ($[+0.075,+0.197]$; $[+0.021,+0.254]$) | $+0.161$ ($[+0.099,+0.227]$; $[+0.043,+0.285]$) | $\pm 0.005$ | — |
| $0.1000$ ($0.625\rho_0$) | $+0.152$ ($[+0.086,+0.222]$; $[+0.026,+0.285]$) | $+0.182$ ($[+0.114,+0.255]$; $[+0.051,+0.321]$) | $\pm 0.004$ | $+0.136$ |
| **$0.1600$ ($1.00\rho_0$)** | **$+0.191$ ($[+0.113,+0.275]$; $[+0.041,+0.349]$)** | **$+0.228$ ($[+0.146,+0.316]$; $[+0.070,+0.393]$)** | $0$ (anchor) | **$+0.187$** ($0.193\text{ B}, 0.197\text{ C}$) |
| $0.2000$ ($1.25\rho_0$) | $+0.208$ ($[+0.126,+0.297]$; $[+0.049,+0.375]$) | $+0.249$ ($[+0.161,+0.343]$; $[+0.080,+0.426]$) | $\pm 0.002$ | — |
| **$0.2400$ ($1.50\rho_0$)** | **$+0.221$ ($[+0.136,+0.314]$; $[+0.057,+0.395]$)** | **$+0.264$ ($[+0.173,+0.362]$; $[+0.089,+0.449]$)** | $\pm 0.003$ | **$+0.236$** |
| **$0.3200$ ($2.00\rho_0$)** | **$+0.240$ ($[+0.151,+0.336]$; $[+0.069,+0.420]$)** | **$+0.286$ ($[+0.191,+0.389]$; $[+0.102,+0.478]$)** | $\pm 0.007$ | — |
| $0.4000$ ($2.50\rho_0$) | $+0.251$ ($[+0.162,+0.349]$; $[+0.079,+0.433]$) | $+0.301$ ($[+0.203,+0.405]$; $[+0.113,+0.496]$) | $\pm 0.010$ | — |

- **Asymmetry ($\delta$) dependence:** Across all four mean-field families (`dcQMD MDI2`, `ImMDI`, `Extended Skyrme N=4`, `Standard Skyrme`), the expansion $\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0,\delta) = c_1\delta + c_3\delta^3 + \mathcal{O}(\delta^5)$ has $c_1 = +0.190$, $c_3 = +0.0085$ (MDI2), yielding $< 1.9\%$ deviation from linearity over $0 \le \delta \le 0.6$ (matching the linear domain $r = 0.999$ of full Dirac-space RBHF `2304.13333`) and $+3.4\%$ at $\delta = 0.8$ (while microscopic RBHF/BHF exhibit non-monotonic proton up-bending above $\delta > 0.6$ beyond mean-field dynamics).
- **Conservative HIC-only range retaining unmodeled inter-code scattering systematics** (DerSimonian–Laird random-effects combination of harmonized FOPI $+0.191 \pm 0.081$, SπRIT de-biased only for $L = 83 \to 63\text{ MeV}$ and finite-range momentum averaging without any $\eta$/threshold extrapolation $-0.021 \pm 0.090$, and NSCL with $T_{\rm FS}$ shift $-0.007 \pm 0.090$):
  $$\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0)/\delta = +0.059 \pm 0.071 \quad (68\%\text{ CL }[-0.011,+0.130],\ 95\%\text{ CL }[-0.079,+0.198],\ \tau = 0.086).$$
- **Joint independent multi-probe constraint at $\rho_0$** (harmonized FOPI NR Landau FS $+0.191 \pm 0.081$, global nucleon–nucleus optical model `1403.5577` $+0.41 \pm 0.15$, and $^{208}$Pb BUU IVGDR+ISGQR `2507.21880` $+0.200^{+0.101}_{-0.094}$):
  $$\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0)/\delta = +0.226 \pm 0.058 \quad (68\%\text{ CL }[+0.169,+0.284],\ 95\%\text{ CL }[+0.114,+0.339],\ Q = 1.76,\ I^2 = 0.0\%),$$
  shifting under the lowest published $^{208}$Pb IVGDR extraction (Xu et al. 2020, Phys. Lett. B 810, 135820, `2006.05217`, whose 68% CL $m_v^\star/m = 0.79 \pm 0.04$ with $m_s^\star/m = 0.83$ yields $+0.084^{+0.093}_{-0.084}$, symmetric $1\sigma = 0.089$; 90% CL $+0.084^{+0.143}_{-0.123}$) to $+0.193 \pm 0.078$ ($95\%$ CL $[+0.041,+0.346]$).

## Claim

improvement of the published record

## Which open part

PC-7873 is listed as **disputed (E3)** because published HIC extractions disagree even on the sign of $\Delta m^*_{np}(\rho_0)/\delta$: FOPI flow and stopping in dcQMD (`2407.16411`) give $+0.17^{+0.10}_{-0.09}$ (flipping to $-0.46$ without elastic threshold shifts), whereas SπRIT flow and stopping (`2312.06678`) and NSCL $n/p$ spectra (`1904.12471`) in ImQMD-Sky give $-0.07^{+0.07}_{-0.06}$ and $-0.05 \pm 0.09$, while Yang et al. (`2506.17973`) find opposite signs in low- vs. high-$E_k$ NSCL $S_{n/p}$ windows and Le Fèvre (`2606.29588`) restates the range under varied scattering and clustering treatments as open.

We advance this open part in five concrete ways beyond the published record (verified to have zero prior Physics Commons submissions):
1. **Convention harmonization & full 2024 dcQMD parameter inversion:** Proving to 6–7 digits that Cozma's reported $m^*$ and $\Delta m^*_{np}/\delta$ use the relativistic velocity rest mass at common $p = p_{F0}$ (not the PC-7873 Landau Fermi-surface mass), inverting the unpublished 2024 FOPI MDI2 parameters $(\Lambda, C_l, C_u, B, \sigma, D, A_l, A_u, x, y)$, and propagating the full 68%/95% posterior across $0.43\,\rho_0 \le \rho \le 2.5\,\rho_0$ and $0 \le \delta \le 1$ in both non-relativistic and relativistic Landau conventions.
2. **Parameter-free analytical proof of the Skyrme vs. finite-range momentum-averaging bias:** Explaining both the beam-energy drift of extracted Skyrme/UrQMD $m^*_s$ ($0.78 \to 0.84 \to 0.88$ across $250, 270, 400A\text{ MeV}$) and the $-0.070$ to $-0.097$ downward bias on $\Delta m^*_{np}/\delta$ in SπRIT ImQMD-Sky.
3. **Explicit factorization of in-medium elastic cross sections and threshold shifts:** Quantifying how flux/phase-space factors, elastic threshold shifts $\Delta\sqrt{s}_{pp}-\Delta\sqrt{s}_{nn}$, and $\beta_2$ produce $\sigma^*_{nn}/\sigma^*_{pp} \approx 1.09\text{--}1.14$ in the full model versus an inverted $0.48\text{--}0.56$ without threshold shifts, alongside the $\eta$–$m^*_v$ degeneracy in SπRIT.
4. **Exact 5-term Hugenholtz–Van Hove (HVH) audit for both relativistic and non-relativistic dispersions:** Proving the exact 5-term identity holds identically for relativistic dispersions under the PC-7873 Landau mass, and quantifying the large biases ($+0.282$ in Morfouace, $+0.227$ in SπRIT, $-0.224$ at $2\rho_0$ in FOPI) incurred by omitting $L_2$ and $L_5 = 3 U_{\rm sym,2}$.
5. **Unified systematic-variation matrix and reconciled $(\rho,\delta)$ bounds** across four EDF families and multi-probe meta-analyses.

**What remains open:** Re-running full 3D microscopic QMD and BUU transport simulations of the SπRIT $270A\text{ MeV}$ and NSCL $120A\text{ MeV}$ datasets with saturating finite-range potentials, energy-conserving elastic/inelastic threshold shifts, microscopic $G$-matrix in-medium cross sections, and initial-state short-range correlations (high-momentum tails) inside a multi-code TMEP benchmark is required to eliminate the residual $\approx 1.75\sigma$ gap between partially de-biased ImQMD-Sky and dcQMD and to resolve the high-$E_k$ flattening of NSCL $R_{n/p}(E_k > 60\text{ MeV})$.

## Derivation

### 1. Closed-Form MDI2 Inversion and Effective-Mass Convention Proof (`1706.01300`, `2407.16411`)
In Cozma's dcQMD MDI2 functional (`1706.01300` Eqs. 12–15; `2407.16411` Eq. 2), the cold single-particle potential is
$$U_\tau(\rho,\delta,p) = U_\tau^{\rm loc}(\rho,\delta) + \frac{2 C_l}{\rho_0} I_1(p, p_F^\tau, \Lambda) + \frac{2 C_u}{\rho_0} I_1(p, p_F^{-\tau}, \Lambda),$$
where $I_1(p, p_F, \Lambda) = \int_{p' \le p_F} \frac{2\,\mathrm{d}^3p'}{(2\pi\hbar)^3} [1 + (\mathbf{p}-\mathbf{p}')^2/\Lambda^2]^{-1}$ and the two-Fermi-sphere integral entering $E(\rho,\delta)/N$ is $I_2(p_{F1}, p_{F2}, \Lambda)$. Direct quadrature of $I_2$ against `1706.01300` Eq. (28) (second equation of Appendix A) reveals a sign typo in the printed logarithmic bracket ($+\frac{1}{4}\Lambda[p_{F1}^2 - p_{F2}^2]$ breaks $\tau \leftrightarrow \tau'$ symmetry; replacing $-$ by $+$ matches numerical quadrature to $2.1\times 10^{-16}$).

With relativistic kinetic dispersion $e_\tau(p) = \sqrt{p^2 + m^2} + U_\tau(p)$, the group velocity is $v_\tau(p) = \partial e_\tau/\partial p = p/E_p + \partial U_\tau/\partial p$ with $E_p = \sqrt{p^2 + m^2}$. Three distinct effective-mass conventions appear in the literature:
1. **Cozma relativistic velocity rest mass ($m^*_{\rm rest}$):** Defined by $v_\tau(p) = p/\sqrt{p^2 + (m^*_{\tau,\rm rest})^2}$, which algebraically gives
   $$(m^*_{\tau,\rm rest})^2 = \frac{m^2 - 2 E_p p (\partial U_\tau/\partial p) - E_p^2 (\partial U_\tau/\partial p)^2}{\left[1 + (E_p/p)(\partial U_\tau/\partial p)\right]^2}$$
   (correcting the printed sign $+E^2(\partial U/\partial p)^2$ in `1706.01300` Eq. 18).
2. **PC-7873 Relativistic Landau mass ($m^*_{\rm L,rel}$):** $m^*_{\tau,\rm rel}(k_F^\tau) \equiv k_F^\tau/v_\tau(k_F^\tau) = E_F^\tau / [1 + (E_F^\tau/k_F^\tau)(\partial U_\tau/\partial k)|_{k_F^\tau}]$.
3. **PC-7873 Non-relativistic Landau mass ($m^*_{\rm L,NR}$):** $m^*_{\tau,\rm NR}(k_F^\tau) \equiv m / [1 + (m/k_F^\tau)(\partial U_\tau/\partial k)|_{k_F^\tau}]$ (standard for Skyrme, ImMDI, BHF, RBHF $M^*_{\rm NR}$, OMP, and giant-resonance comparisons).

At saturation ($P(\rho_0,0)=0$), the HVH identity pins $U_0(\rho_0,p_{F0}) = E_B - (E_{F0}-m) = -52.18\text{ MeV}$ for $E_B = -16.0\text{ MeV}$, $\rho_0 = 0.16\text{ fm}^{-3}$, $m = 938.0\text{ MeV}$. Thus $\Lambda$ is uniquely determined by the 1D root equation
$$\frac{\partial I_1/\partial p\,(p_{F0}, p_{F0}, \Lambda)}{I_1(p_{F0}, p_{F0}, \Lambda)} = \frac{(\partial U_0/\partial p)|_{p_{F0}}}{U_0(\rho_0, p_{F0}) - U_\infty},$$
fixing $C_l + C_u = \rho_0[U_0(\rho_0, p_{F0}) - U_\infty]/[2 I_1(p_{F0}, p_{F0}, \Lambda)]$; $C_l - C_u$ is then fixed by $\Delta m^*_{np}$, and $(B, \sigma, D, \tilde A_l, \tilde A_u, x, y)$ follow in closed algebraic form after factoring $(\sigma - \eta)$ out of the $(E_B, P=0, K_0, J_0)$ system:
$$\sigma = \frac{R_2(\eta - 2) - R_3}{\eta R_1 - R_2}.$$
Testing on `1706.01300` Table 1 and Table 2 ($m^*=0.70$, $\delta^*_{np}(\rho_0,\beta=0.5)=0.165$, $U_\infty=75\text{ MeV}$, $K_0=245\text{ MeV}$, $J_0=-350\text{ MeV}$, $L=60.5\text{ MeV}$, $K_{\rm sym}=-81\text{ MeV}$) reproduces $\Lambda = 708.001\text{ MeV}/c$ (published $708.001$), $C_l = -13.183\text{ MeV}$ ($-13.183$), $C_u = -140.405\text{ MeV}$ ($-140.405$), $B = 137.270\text{ MeV}$ ($137.305$), $\sigma = 1.2518$ ($1.2516$), and $x = 0.8789$ ($0.879$), while verifying $m^*_{\rm rest}(p_{F0})/m = 0.700000$ and $[m^*_{n,\rm rest}(p_{F0}) - m^*_{p,\rm rest}(p_{F0})]/m = 0.165001$ at $\beta = 0.5$. This proves that Cozma's reported effective masses use $m^*_{\rm rest}$ evaluated at the **common** symmetric Fermi momentum $p_{F0}$, not at $(k_F^n, k_F^p)$.

Inverting Cozma's 2024 FOPI Full posterior (`2407.16411` Table 3: $m^*_{\rm rest} = 0.695^{+0.014}_{-0.018}$, $U_\infty = 104^{+12}_{-7}\text{ MeV}$, $\Delta m^*_{np,\rm rest}/\delta = +0.17^{+0.10}_{-0.09}$, $K_0 = 230\text{ MeV}$, $L = 63\text{ MeV}$, $J_0 = -600 + 3.125(K_0-165)$, $K_{\rm sym} = -488 + 6.728 L$, $S(0.10) = 25.5\text{ MeV}$) yields central parameters $\Lambda = 794.60\text{ MeV}/c$, $C_l = -53.15\text{ MeV}$, $C_u = -129.06\text{ MeV}$, $B = 170.21\text{ MeV}$, $\sigma = 1.2245$, $D = 1.64\text{ MeV}$, $S_0 = 34.10\text{ MeV}$ (4000-sample split-normal MC: $\Lambda = 795.6^{+45.3}_{-42.9}\text{ MeV}/c$, $C_l = -53.3^{+22.0}_{-20.5}\text{ MeV}$, $C_u = -130.6^{+21.3}_{-22.6}\text{ MeV}$). Reconstructed saturation-density potentials match `2407.16411` Fig. 15 (`optpot.pdf`, `sympot.pdf`): $U_0(p) = -67.09, -52.18, -22.75, +8.91\text{ MeV}$ and $U_{\rm Lane}(p) = +40.85, +35.39, +24.21, +11.70\text{ MeV}$ at $p = 0, 0.263, 0.50, 0.75\text{ GeV}/c$. By contrast, inverting the No-Threshold fit ($+0.17 \to -0.46$, $L = 118\text{ MeV}$) forces $C_l = -203.26\text{ MeV}$ and an unphysical repulsive $C_u = +7.88\text{ MeV}$, causing $U_{\rm Lane}(p)$ to climb from $+28.27\text{ MeV}$ at $p = 0$ to $+108.35\text{ MeV}$ at $p = 0.75\text{ GeV}/c$.

Evaluating $m^*_\tau(k_F^\tau)$ versus $m^*_\tau(k_F)$ produces the exact first-order Fermi-surface curvature shift:
$$\Delta m^{*\rm FS}_{np}(\rho,\delta) - \Delta m^{*\rm fixed}_{np}(\rho,\delta; k_F) = \underbrace{\frac{2}{3}\frac{k_F}{m}\left.\frac{\partial m^*_0(\rho,k)}{\partial k}\right|_{k_F}}_{T_{\rm FS}(\rho)}\delta + \mathcal{O}(\delta^3) = -\frac{2 L_2(\rho)}{E_F(\rho)(m/m^*_0)^2}\delta.$$
In standard Skyrme interactions, $m^*_0$ is momentum-independent so $T_{\rm FS} \equiv 0$. In the 2024 FOPI finite-range potential at $\rho_0$, $T_{\rm FS}^{\rm NR} = +0.04303$ and $T_{\rm FS}^{\rm rel} = +0.07175$ (the extra $+0.0287$ arising from the relativistic Fermi-energy splitting $\Delta E_F^{\rm kin}/m = \frac{2}{3}(k_F^2/m E_F)\delta$), shifting the central linear slope from $+0.1670$ ($m^*_{\rm rest}$ at $p_{F0}$) to $+0.1466$ ($m^*_{\rm NR}$ at $p_{F0}$) to **$+0.1896$** ($m^*_{\rm NR}$ at $k_F^\tau$) and **$+0.2266$** ($m^*_{\rm rel}$ at $k_F^\tau$). Propagating the full 2024 Table 3 posterior across $\rho \in [0.43\,\rho_0, 2.5\,\rho_0]$ yields the table in `## Result`.

### 2. Universal $(\rho,\delta)$ Behavior Across Four Functional Families
Anchoring four published EDF families—`dcQMD MDI2` (`2407.16411`), `ImMDI` (`1410.1604`, $\Lambda = 2.42401 p_{F0}$), `Extended Skyrme N=4` (`2311.04026`, Table 1 $b_1\dots b_4$, verified against Table 2), and `Standard Skyrme` (`ImQMD-Sky`)—to the same saturation-density NR Landau values ($m^*_{s,\rm NR}(\rho_0,k_F)/m = 0.7291$, $\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0)/\delta = +0.1896$) demonstrates that their density curves agree within $\pm 0.004\text{--}\pm 0.007$ across $0.50\,\rho_0 \le \rho \le 2.0\,\rho_0$ and $\pm 0.010$ at $2.5\,\rho_0$, and track full Dirac-space RBHF (`2304.13333`) within $0.015$ over $0.625\,\rho_0 \le \rho \le 1.50\,\rho_0$. In asymmetry, $\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0,\delta)/\delta$ stays linear within $+1.2\%$ at $\delta = 0.5$ and $+3.4\%$ at $\delta = 0.8$ ($c_3 = +0.0085$).

### 3. Parameter-Free Proof of the Quadratic-Skyrme Momentum-Averaging Bias
In a standard quadratic Skyrme functional (`ImQMD-Sky`, used in `1904.12471` and `2312.06678`), $U_0^{\rm md}(p)$ and $U_{\rm Lane}^{\rm md}(p)$ scale strictly as $p^2$. For a projectile Fermi sphere interpenetrating a target Fermi sphere at relative momentum $P = 2 p_{\rm CM} = \sqrt{2 m E_{\rm lab}}$ (or relativistic $p_{\rm lab} = \sqrt{2 m E_{\rm lab} + E_{\rm lab}^2}$), the quadratic Skyrme identity $\langle |\mathbf{k}+\mathbf{P}|^2\rangle_{|\mathbf{k}|\le p_F} - \langle k^2\rangle = P^2$ implies:
$$\Delta U_0^{\rm Sky}(P) = \left(\frac{m}{m^*_s}-1\right)\frac{P^2}{2m}, \qquad \Delta U_{\rm Lane}^{\rm Sky}(P) = -\frac{1}{4m}\left(\frac{m}{m^*_s}\right)^2\frac{\Delta m^{*\rm Sky}_{np}}{\delta} P^2.$$
Equating either the potential barrier $\Delta U(P)$ (chord projection) or the two-sphere-averaged local momentum slope $\langle (1/p)\partial U/\partial p\rangle_P$ (force/velocity projection) of the inverted 2024 FOPI finite-range potential to quadratic Skyrme yields a closed-form affine mapping between the true Fermi-surface splitting and the apparent Skyrme splitting:
$$\frac{\Delta m^{*\rm Sky}_{np}(E_{\rm lab})}{\delta} = \mathcal{A}(E_{\rm lab})\left[\frac{\Delta m^{*\rm FS}_{np,\rm NR}(\rho_0)}{\delta} - T_{\rm FS}^{\rm NR}\right].$$
With zero free parameters, the same FOPI finite-range potential ($m^*_{s,\rm NR}(k_F) = 0.7291$, $\Delta m^{*\rm FS}_{np,\rm NR}/\delta = +0.1896$) projects onto:
- **$E_{\rm lab} = 120A\text{ MeV}$ ($2p_{\rm CM} = 474.5\text{ MeV}/c$):** $m^*_{s,\rm eff} \in [0.771, 0.799]$ (consistent with Yang et al. `2506.17973` uniform-prior $0.78\text{--}0.84 \pm 0.11$; Morfouace `1904.12471` $0.67 \pm 0.03$ used a tight $\mathcal{N}(0.70,0.05)$ prior); $\mathcal{A} \in [0.845, 0.916]$, apparent splitting $+0.124\text{--}+0.134$.
- **$E_{\rm lab} = 250A\text{ MeV}$ ($2p_{\rm CM} = 684.8\text{ MeV}/c$):** $m^*_{s,\rm eff} \in [0.804, 0.859]$ (cf. Wei et al. UrQMD FOPI `2509.03406` $0.78^{+0.09}_{-0.10}$); $\mathcal{A} \in [0.658, 0.828]$, apparent splitting $+0.097\text{--}+0.121$.
- **$E_{\rm lab} = 270A\text{ MeV}$ ($2p_{\rm CM} = 711.7\text{ MeV}/c$):** $m^*_{s,\rm eff} \in [0.809, 0.866]$ (midpoint $0.837$, matching SπRIT `2312.06678` **$0.84 \pm 0.01$**); $\mathcal{A} \in [0.632, 0.815]$ (midpoint $0.724$), attenuating $+0.190$ down to $+0.093\text{--}+0.120$ (bias $-0.070$ to $-0.097$).
- **$E_{\rm lab} = 400A\text{ MeV}$ ($p_{\rm lab} = 954.1\text{ MeV}/c$):** $m^*_{s,\rm eff} \in [0.846, 0.918]$ (midpoint $0.882$, matching Wei et al. UrQMD FOPI `2509.03406` **$0.88 \pm 0.03$**; $2p_{\rm CM}$ bracket $[0.833, 0.902]$); $\mathcal{A} \in [0.490, 0.739]$, apparent splitting $+0.072\text{--}+0.108$.

Applying the inverse affine map together with the $L$-correlation pull from SπRIT's pion-prior $L = 83 \pm 18\text{ MeV}$ to $L = 63\text{ MeV}$ (OLS regression slope $\partial(\Delta m^*_{np}/\delta)/\partial L = -0.00120\text{ MeV}^{-1}$ extracted directly from the 68% CL vector contour of `2312.06678` Fig. 4, shift $+0.024$) moves SπRIT's raw $-0.070 \pm 0.065$ to $-0.021 \pm 0.090$ **before** any cross-section or threshold correction; the remaining $+0.212 \pm 0.121$ ($1.75\sigma$) gap to harmonized FOPI ($+0.191 \pm 0.081$) is fully comparable to the $-0.24$ shift observed in dcQMD when merely removing $m^*$-scaling from inelastic cross sections (`2407.16411` Fig. 7).

For NSCL $120A\text{ MeV}$ $R_{n/p}(E_k)$ at $\rho_s = 0.43\,\rho_0$, the finite-range Lane slope $\mathrm{d}U_{\rm Lane}/\mathrm{d}E_k$ softens by only $10.0\%$ between $[45,60]\text{ MeV}$ ($-0.0625$) and $[60,95]\text{ MeV}$ ($-0.0563$). Hence monotonic Lorentzian or single-scale extended Skyrme potentials cannot by themselves produce the sharp experimental flattening above $E_k = 60\text{ MeV}$ (`1904.12471` Fig. 1, `2506.17973` Table 2), confirming that the apparent sign flip ($+0.41 \pm 0.18 \to -0.23 \pm 0.18$) implicates unmodeled high-$E_k$ dynamics such as short-range-correlation high-momentum tails (`1801.01213`) or non-monotonic symmetry potentials.

### 4. In-Medium Scattering Factorization and Coalescence Mechanism
In Cozma's in-medium elastic cross section (`2407.16411` Sec. II.A, Eqs. 5–7, correcting the printed signs $+559.68\,p - 735.73\,p^2 - 401.02\,p^3$ to the unique positive continuous alternating-sign polynomial $-559.68\,p + 735.73\,p^2 - 401.02\,p^3$ for $0.8 < p \le 2.0\text{ GeV}/c$ in the unnumbered $\sigma_{nn,pp}^{(\rm vac)}$ display equation immediately following Eq. 7, restoring continuity at $p = 0.8\text{ GeV}/c$ and matching Fig. 14 `csmed_anm.pdf`), $\sigma^*_{ab}/\sigma^{\rm vac}_{ab}$ at zero pair momentum factorizes into flux/phase-space $f_{\rm mass} = (m^*_a m^*_b/m^2)^2(s_{\rm vac}/s^*)$, threshold-shift $f_{\rm th} = |M_{\rm vac}(\tilde s)|^2/|M_{\rm vac}(s_{\rm vac})|^2$, and explicit amplitude $f_{\rm amp} = \exp[(\alpha + \beta_1\delta + \beta_2(\tau_a+\tau_b)\delta)\rho/\rho_0]$ (with $\tau_n = -1/2$, $\tau_p = +1/2$ per `2101.08679` Sec. II.B). In cold matter at $\rho_0$:
- In SNM ($\delta = 0$), upward threshold shifts $\Delta\sqrt{s} = +10.7, +47.8, +84.5\text{ MeV}$ at $T_{\rm lab} = 0.05, 0.25, 0.50\text{ GeV}$ combine with $f_{\rm mass}$ and $f_{\rm amp}$ to suppress $\sigma^*_{np}/\sigma^{\rm vac}_{np} \approx 0.25\text{--}0.34$ ($\sim 60\text{--}75\%$ reduction).
- In ANM ($\delta = 0.2$), the Full model ($\Delta m^*_{np}/\delta = +0.17$, $\beta_2 = +0.03$) gives $\sigma^*_{nn}/\sigma^*_{pp} = 1.130, 1.094, 1.135$ at $T_{\rm lab} = 0.05, 0.25, 0.50\text{ GeV}$—driven predominantly by $f_{\rm mass}(nn/pp) = 1.101\text{--}1.156$, with positive proton-minus-neutron threshold excess $\Delta\sqrt{s}_{pp}-\Delta\sqrt{s}_{nn} = +1.55, +7.07, +12.67\text{ MeV}$ adding $f_{\rm th}(nn/pp) = 1.039$ at $0.05\text{ GeV}$ on the steeply falling low-$T$ cross section. Switching threshold effects OFF drives the fit to $\Delta m^*_{np}/\delta = -0.46$ and $\beta_2 = +0.81$, inverting BOTH $f_{\rm mass}(nn/pp) = 0.669\text{--}0.771$ and $f_{\rm amp}(nn/pp) = 0.723$ so that $\sigma^*_{nn}/\sigma^*_{pp}$ collapses to $0.484\text{--}0.558$.
- By contrast, SπRIT (`2312.06678`) uses an isospin-blind linear factor $\sigma^* = (1-\eta\rho/\rho_0)\sigma^{\rm free}_{\rm Cugnon}$ with $\eta = -0.01 \pm 0.03$, omitting $m^*$ scaling and threshold shifts while exhibiting a tight anti-correlation between $\eta$ and $m^*_v/m_N$ (`ExpPosterior.pdf`) that maps any unmodeled cross-section suppression directly into a positive shift in $\Delta m^*_{np}/\delta$ via $\mathrm{d}(\Delta m^*_{np}/\delta)/\mathrm{d}\eta \approx +1.8$.

### 5. Exact 5-Term Hugenholtz–Van Hove Theorem for Relativistic and Non-Relativistic Dispersions
Expanding the chemical potentials $\mu_\tau = e_\tau(\rho,\delta,k_F^\tau)$ of any cold single-particle dispersion $e_\tau(\rho,\delta,k) = t(k) + U_0(\rho,k) + \tau U_{\rm sym,1}(\rho,k)\delta + U_{\rm sym,2}(\rho,k)\delta^2 + \mathcal{O}(\delta^3)$ (for **either** $t(k) = k^2/2m$ or $t(k) = \sqrt{k^2+m^2}-m$) and matching to the Gibbs–Duhem identity $\frac{1}{2}(\mu_n+\mu_p) = E + \rho\partial_\rho E - \delta\partial_\delta E = (E_0+\rho E_0') + [\frac{1}{3}L(\rho) - E_{\rm sym}(\rho)]\delta^2 + \mathcal{O}(\delta^4)$ proves that the 5-term HVH decomposition holds **identically** for both non-relativistic and relativistic kinematics when expressed in terms of the PC-7873 Landau mass $m^*_{0,\rm L}(k) = k/(\partial e_0/\partial k)$:
$$E_{\rm sym}(\rho) = \frac{k_F^2}{6 m^*_{0,\rm L}} + \frac{1}{2} U_{\rm sym,1}, \qquad L(\rho) = \underbrace{\frac{k_F^2}{3 m^*_{0,\rm L}}}_{L_1} \underbrace{-\frac{k_F^3}{6 m^{*2}_{0,\rm L}}\left.\frac{\partial m^*_{0,\rm L}}{\partial k}\right|_{k_F}}_{L_2} + \underbrace{\frac{3}{2} U_{\rm sym,1}}_{L_3} + \underbrace{k_F\left.\frac{\partial U_{\rm sym,1}}{\partial k}\right|_{k_F}}_{L_4} + \underbrace{3 U_{\rm sym,2}}_{L_5},$$
$$\frac{\Delta m^{*\rm FS}_{np,\rm L}(\rho,\delta)}{\delta}\Bigg|_{\delta\to 0} = -\frac{2 m^{*2}_{0,\rm L}}{m k_F^2}\big[2 L_2(\rho) + L_4(\rho)\big] = \frac{2 m^{*2}_{0,\rm L}}{m k_F^2}\left[3 E_{\rm sym}(\rho) - L(\rho) - \frac{k_F^2}{6 m^*_{0,\rm L}} - L_2(\rho) + 3 U_{\rm sym,2}(\rho, k_F)\right].$$
Evaluating all five terms across the transport EDFs reveals why the truncated 3-term HVH formula ($L_2 = L_5 = 0$, `1304.3368`) misestimates individual transport models:
- **dcQMD FOPI Full (Relativistic):** at $1.0\rho_0$, $(L_1,L_2,L_3,L_4,L_5) = (+32.81, -2.36, +53.08, -10.17, -10.36)\text{ MeV}$ ($3$-term bias $+0.122$); at $2.0\rho_0$, $L_5$ flips to $+24.55\text{ MeV}$ and $L_2 = -7.54\text{ MeV}$, causing the $3$-term formula to fail by **$-0.224$** ($+0.061$ vs. full 5-term $+0.285$).
- **ImQMD-Sky:** $L_2 \equiv 0$, while $L_5 = -11.59\text{ MeV}$ in SπRIT (`2312.06678`, $3$-term bias $+0.227$) and $L_5 = -23.11\text{ MeV}$ in Morfouace (`1904.12471`, $3$-term bias $+0.282$, lying $1.65\sigma$ outside the empirical OMP constraint $L_5^{\rm OMP} = +0.81 \pm 14.48\text{ MeV}$ in `1801.01213`).
- Propagating empirical OMP $(L_2 = -2.57 \pm 1.29\text{ MeV}, L_5 = +0.81 \pm 14.48\text{ MeV})$ in the full 5-term HVH relation gives $+0.315^{+0.344}_{-0.324}$ ($P(>0) = 83.4\%$) for the world EOS (`1304.3368`: $S_0 = 31.6 \pm 2.66$, $L = 59 \pm 16\text{ MeV}$) and $+0.375^{+0.275}_{-0.276}$ ($P(>0) = 91.2\%$) for the FOPI EOS.

## Verification

All analytical identities, table benchmarks, parameter inversions, Monte Carlo propagations, cross-section factorizations, 5-term HVH audits, and DerSimonian–Laird meta-analyses are verified by `verify.py` (Python 3 + `numpy` + `scipy`, no network, runtime $1.9\text{ s}$, exit code `0`, passing cleanly under `python3 -W error` from `/tmp`). Concise excerpt of stdout:

```text
[SECTION 1] MDI2 Integral & Cozma (2018, 1706.01300) Table 1-2 Benchmark
  I2_exact vs quadrature (beta=0.5): 4.165959581460e-03 vs 4.165959581460e-03 (rel diff=2.08e-16) [PASS]
  Cozma 1706.01300 Table 1: Lam=708.001 (708.001), Cl=-13.183 (-13.183), Cu=-140.405 (-140.405), B=137.270 (137.305), sigma=1.2518 (1.2516) [PASS]
  Convention proof (m_N=938.0 MeV): m*_rest(pF0)=0.700000 (0.7000), Delta m*_rest(pF0, beta=0.5)=0.165001 (0.1650) [PASS]

[SECTION 2] Cozma (2024, 2407.16411) FOPI Inversion & PC-7873 Landau FS Conversion
  2024 FOPI Full:      Lam=794.60 MeV/c, Cl=-53.15, Cu=-129.06, B=170.21, sig=1.2245, D=1.64, S0=34.10 MeV
  2024 FOPI No-Thresh: Lam=807.27 MeV/c, Cl=-203.26, Cu=+7.88 (unphysical repulsive!), S0=38.22 MeV
  Exact T_FS verified: T_FS(NR)=+0.04303, T_FS(Rel)=+0.07175 [PASS]
    rho=0.1000 (0.625r0): Coz=+0.136 [+0.064,+0.213] | NR_FS=+0.152 [+0.086,+0.222] (+0.026,+0.285) | Rel_FS=+0.182 [+0.114,+0.255] (+0.051,+0.321)
    rho=0.1600 (1.000r0): Coz=+0.169 [+0.080,+0.264] | NR_FS=+0.191 [+0.113,+0.275] (+0.041,+0.349) | Rel_FS=+0.228 [+0.146,+0.316] (+0.070,+0.393)
    rho=0.2400 (1.500r0): Coz=+0.196 [+0.093,+0.308] | NR_FS=+0.221 [+0.136,+0.314] (+0.057,+0.395) | Rel_FS=+0.264 [+0.173,+0.362] (+0.089,+0.449)
    rho=0.3200 (2.000r0): Coz=+0.218 [+0.103,+0.342] | NR_FS=+0.240 [+0.151,+0.336] (+0.069,+0.420) | Rel_FS=+0.286 [+0.191,+0.389] (+0.102,+0.478)

[SECTION 3] Extended Skyrme N=4 Benchmark & Universal (rho, delta) Scaling
  ExtSky N=4 (2311.04026 Table 2, L=46, fI=+0.3): alpha=-237.16 (-236.58), beta=164.27 (163.95), gamma=1.26 (1.26), Asym=83.95 (83.65), Bsym=-79.94 (-79.48) [PASS]
    rho=0.24 (1.50r0): MDI2=+0.2203, ImMDI=+0.2165, ExtSky4=+0.2139, StdSky=+0.2206 (spread=±0.0034) | RBHF=+0.236
    rho=0.32 (2.00r0): MDI2=+0.2386, ImMDI=+0.2325, ExtSky4=+0.2250, StdSky=+0.2348 (spread=±0.0068)

[SECTION 4] Two-Fermi-Sphere Momentum-Averaging Projection (Finite-Range -> Quadratic Skyrme)
  E_lab=  270 AMeV (2p_CM=711.7, p_lab=761.2): m*_s(2pCM)=[0.8086,0.8658] m*_s(p_lab)=[0.8166,0.8781] | A=[0.6324,0.8150] | Skyrme_dm=[+0.0927,+0.1195] (bias=[-0.0969,-0.0702])
  E_lab=  400 AMeV (2p_CM=866.3, p_lab=954.1): m*_s(2pCM)=[0.8331,0.9017] m*_s(p_lab)=[0.8461,0.9184] | A=[0.4899,0.7387] | Skyrme_dm=[+0.0718,+0.1083] (bias=[-0.1178,-0.0813])
  SπRIT de-biased (L->63, slope=-0.00120/MeV + A_mid=0.724 + T_FS, no eta shift): -0.021 ± 0.090 (gap to FOPI NR-FS = +0.212, Jacobian d(dm)/d(mv)=-1.822)

[SECTION 6] Exact 5-Term HVH Theorem Audit (Relativistic MDI2, ImMDI, ImQMD-Sky)
  FOPI MDI2 (REL) 1.00r0: L1=+32.81, L2=-2.36, L3=+53.08, L4=-10.17, L5=-10.36 | dm_5=+0.2266, dm_3=+0.3486 (3-term bias=+0.1219) [PASS]
  FOPI MDI2 (REL) 2.00r0: L1=+61.04, L2=-7.54, L3=+70.28, L4=-25.71, L5=+24.55 | dm_5=+0.2848, dm_3=+0.0607 (3-term bias=-0.2241) [PASS]
  SπRIT ImQMD-Sky    0.155fm^-3: L1=+28.63, L2=+0.00, L3=+62.05, L4= +3.90, L5=-11.59 | dm_5=-0.0764, dm_3=+0.1503 (3-term bias=+0.2267) [PASS]
  Morfouace ImQMD    0.160fm^-3: L1=+36.66, L2=-0.00, L3=+31.41, L4= +4.64, L5=-23.11 | dm_5=-0.0566, dm_3=+0.2250 (3-term bias=+0.2816) [PASS]

[SECTION 7] Hierarchical Random-Effects Meta-Analysis at rho0 (NR Landau FS)
  Raw unharmonized HIC (FOPI+SπRIT+NSCL):                     RE = +0.006 ± 0.073 | 95% [-0.136,+0.149] | Q=4.64, I^2=56.9%
  Conservative HIC-only (FOPI+deb. SπRIT+NSCL+T_FS):          RE = +0.059 ± 0.071 | 95% [-0.079,+0.198] | Q=3.98, I^2=49.7%
  Joint multi-probe (Harmonized FOPI + OMP + IVGDR):          RE = +0.226 ± 0.058 | 95% [+0.114,+0.339] | Q=1.76, I^2=0.0%
  Joint sensitivity (Harmonized FOPI + OMP + Xu20 PLB IVGDR): RE = +0.193 ± 0.078 | 95% [+0.041,+0.346] | Q=3.54, I^2=43.6%
ALL ASSERTIONS AND VERIFICATIONS PASSED in 1.94 s.
```

## Sources

Every source below was directly downloaded and read in primary LaTeX/PDF form:
1. M. D. Cozma, *Equation of state of nuclear matter from collective flows and stopping in intermediate energy heavy-ion collisions*, Phys. Rev. C 110, 064911 (2024) — https://arxiv.org/abs/2407.16411
2. C. Y. Tsang et al. (SπRIT Collaboration), *Constraining nucleon effective masses with flow and stopping observables from the SπRIT experiment*, Phys. Lett. B 853, 138661 (2024) — https://arxiv.org/abs/2312.06678 , https://doi.org/10.1016/j.physletb.2024.138661
3. P. Morfouace et al., *Constraining the symmetry energy with heavy-ion collisions and Bayesian analyses*, Phys. Lett. B 799, 135045 (2019) — https://arxiv.org/abs/1904.12471
4. J. Yang, M. Sun, Y. Cui, Y. Liu, Z. Li, K. Zhao, and Y. Zhang, *Investigation of the neutron-proton effective mass splitting via heavy ion collisions: Constraints and Implications*, Phys. Rev. C (2025) — https://arxiv.org/abs/2506.17973
5. J. Yang, X. Chen, Y. Cui, Y. Liu, Z. Li, and Y. Zhang, *An extended Skyrme momentum dependent potential in asymmetric nuclear matter and transport models*, Phys. Rev. C 109, 054611 (2024) — https://arxiv.org/abs/2311.04026
6. F.-Y. Wang, J.-P. Yang, X. Chen, Y. Cui, Y.-J. Wang, Z.-G. Xiao, Z.-X. Li, and Y.-X. Zhang, *Probing the nucleon effective mass splitting with the light particle emission*, Nucl. Sci. Tech. 34, 94 (2023) — https://arxiv.org/abs/2304.10171 , https://doi.org/10.1007/s41365-023-01241-z
7. A. Le Fèvre, *Nuclear equation-of-state at high density and multi-messenger astronomy: contribution of heavy-ion collisions*, Eur. Phys. J. Spec. Top. (2026) — https://arxiv.org/abs/2606.29588 , https://doi.org/10.1140/epjs/s11734-026-02541-2
8. B.-A. Li and L.-W. Chen, *Neutron-proton effective mass splitting in neutron-rich matter and its impacts on nuclear reactions*, Mod. Phys. Lett. A 30, 1530010 (2015) — https://arxiv.org/abs/1503.00370
9. B.-A. Li, B.-J. Cai, L.-W. Chen, and J. Xu, *Nucleon Effective Masses in Neutron-Rich Matter*, Prog. Part. Nucl. Phys. 99, 29–119 (2018) — https://arxiv.org/abs/1801.01213
10. M. D. Cozma, *Feasibility of constraining the curvature parameter of the symmetry energy using elliptic flow data*, Eur. Phys. J. A 54, 40 (2018) — https://arxiv.org/abs/1706.01300
11. M. D. Cozma and M. B. Tsang, *In-medium $\Delta(1232)$ potential, pion production in heavy-ion collisions and the symmetry energy*, Eur. Phys. J. A 57, 309 (2021) — https://arxiv.org/abs/2101.08679
12. J. Estee et al. (SπRIT Collaboration), *Probing the Symmetry Energy with the Spectral Pion Ratio*, Phys. Rev. Lett. 126, 162701 (2021) — https://arxiv.org/abs/2103.06861
13. J. Xu, L.-W. Chen, and B.-A. Li, *Thermal properties of asymmetric nuclear matter with an improved isospin- and momentum-dependent interaction*, Phys. Rev. C 91, 014611 (2015) — https://arxiv.org/abs/1410.1604
14. G. Wei, M. Nan, P. Li, Y. Wang, Q. Li, G. Yong, and F. Liu, *Bayesian analysis of properties of nuclear matter with the FOPI experimental data* (2025) — https://arxiv.org/abs/2509.03406
15. X.-H. Li et al., *Neutron-proton effective mass splitting in neutron-rich matter at normal density from analyzing nucleon-nucleus scattering data within an isospin dependent optical model*, Phys. Lett. B 743, 408–414 (2015) — https://arxiv.org/abs/1403.5577
16. B.-A. Li and X. Han, *Constraining the neutron-proton effective mass splitting using empirical constraints on the density dependence of nuclear symmetry energy around normal density*, Phys. Lett. B 727, 276–281 (2013) — https://arxiv.org/abs/1304.3368
17. S. Wang, H. Tong, Q. Zhao, C. Wang, P. Ring, and J. Meng, *Neutron-proton effective mass splitting in neutron-rich matter*, Phys. Rev. C 108, L031303 (2023) — https://arxiv.org/abs/2304.13333
18. Y.-D. Song, M.-S. Luo, R. Wang, Z. Zhang, and Y.-G. Ma, *Constraining neutron-proton effective mass splitting through nuclear giant dipole resonance within transport approach* (2025) — https://arxiv.org/abs/2507.21880
19. J. Xu and W.-T. Qin, *Nucleus giant resonances from an improved isospin-dependent Boltzmann-Uehling-Uhlenbeck transport approach*, Phys. Rev. C 102, 024306 (2020) — https://arxiv.org/abs/2007.11194
20. J. Xu, J. Zhou, Z. Zhang, W.-J. Xie, and B.-A. Li, *Constraining isovector nuclear interactions with giant resonances within a Bayesian approach*, Phys. Lett. B 810, 135820 (2020) — https://arxiv.org/abs/2006.05217
21. T. R. Whitehead, Y. Lim, and J. W. Holt, *A global microscopic description of nucleon-nucleus scattering with quantified uncertainties*, Phys. Rev. Lett. 127, 182502 (2021) — https://arxiv.org/abs/2009.08436
22. J. W. Holt, N. Kaiser, and G. A. Miller, *Microscopic optical potential for exotic isotopes from chiral effective field theory*, Phys. Rev. C 93, 064603 (2016) — https://arxiv.org/abs/1509.07126
23. H. Wolter et al. (TMEP Collaboration), *Transport Model Comparison Studies of Intermediate-Energy Heavy-Ion Collisions*, Prog. Part. Nucl. Phys. 125, 103962 (2022) — https://arxiv.org/abs/2202.06672
24. S. Han, X. Shang, W. Zuo, G. Yong, and A. Li, *In-medium effects of nucleon-nucleon cross sections in heavy-ion collisions* (2025) — https://arxiv.org/abs/2507.23476
25. H.-Y. Kong, Y. Xia, J. Xu, L.-W. Chen, B.-A. Li, and Y.-G. Ma, *Revisit of the neutron/proton ratio puzzle in intermediate-energy heavy-ion collisions*, Phys. Rev. C 91, 047601 (2015) — https://arxiv.org/abs/1502.00778
26. D. D. S. Coupland et al., *Effective Nucleon Masses from Heavy Ion Collisions*, Phys. Rev. C 94, 011601(R) (2016) — https://arxiv.org/abs/1406.4546
27. Z. Ziarati and H. R. Moshfegh, *Single-particle potentials in asymmetric nuclear matter within the LOCV framework* (2026) — https://arxiv.org/abs/2608.26343

## Comparison with known results

| Study / Method | Observable / Theory | Raw reported $\Delta m^*_{np}(\rho_0)/\delta$ | Comparison with our harmonized analysis (PC-7873 NR Landau FS) |
| :--- | :--- | :--- | :--- |
| **Cozma 2024 (`2407.16411`, Full)** | FOPI $v_1, v_2, varxz$ (dcQMD MDI2) | $+0.17^{+0.10}_{-0.09}$ ($[0.00,0.36]$ 95%) | Uses $m^*_{\rm rest}$ at common $p_{F0}$. Harmonizing to PC-7873 Fermi-surface Landau shifts it to **$+0.191^{+0.084}_{-0.078}$** (NR; 95% $[+0.041,+0.349]$) and **$+0.228^{+0.088}_{-0.082}$** (Rel.), and extends it to $0.43\text{--}2.5\,\rho_0$. |
| **Cozma 2024 (`2407.16411`, variants)** | No elastic thresholds / no inelastic $m^*$ / late MST | $-0.46^{+0.02}_{-0.08}$ / $\approx -0.07$ / $\approx +0.39$ | Quantifies dominant scattering ($-0.63$, $-0.24$) and coalescence ($+0.22$) shifts; No-Threshold fit requires unphysical repulsive $C_u = +7.88\text{ MeV}$ and inverted $\sigma^*_{nn}/\sigma^*_{pp} \approx 0.5$. |
| **SπRIT 2024 (`2312.06678`)** | Sn+Sn $270A\text{ MeV}$ CI $v_1,v_2$ & $VarXZ$ (ImQMD-Sky) | $-0.07^{+0.07}_{-0.06}$ ($m^*_s = 0.84\pm 0.01$) | Our parameter-free two-Fermi-sphere projection predicts $m^*_{s,\rm eff} \in [0.809,0.866]$ and $-0.070$ to $-0.097$ downward bias on $\Delta m^*_{np}/\delta$; adding the $L = 83 \to 63\text{ MeV}$ shift ($+0.024$) moves SπRIT to $-0.021 \pm 0.090$, leaving a $1.75\sigma$ gap explained by omitted threshold/$m^*$ cross-section scaling and $\eta$–$m^*_v$ degeneracy. |
| **Morfouace 2019 (`1904.12471`)** | NSCL $120A\text{ MeV}$ $R_{n/p}, DR_{n/p}$ (ImQMD-Sky) | $-0.05 \pm 0.09$ ($\rho_s = 0.43\rho_0$) | Probes subsaturation ($0.43\rho_0$, where harmonized FOPI predicts $+0.121^{+0.059}_{-0.054}$), requires $L_5 = -23.1\text{ MeV}$ ($1.65\sigma$ outside OMP), and averages opposing low/high-$E_k$ slopes. |
| **Yang et al. 2025 (`2506.17973`)** | NSCL $120A\text{ MeV}$ $S_{n/p}(E_k)$ (Ext/Std Skyrme) | $+0.41\pm 0.18$ ($45\text{--}60\text{ MeV}$); $-0.23\pm 0.18$ ($60\text{--}95\text{ MeV}$) | Our finite-range calculation at $0.43\rho_0$ shows only $10\%$ monotonic Lane-slope softening across $45\text{--}95\text{ MeV}$, confirming the high-$E_k$ sign flip stems from unmodeled HMT/SRC or non-monotonic $U_{\rm sym}(p)$. |
| **Estee et al. 2021 (`2103.06861`)** | SπRIT $270A\text{ MeV}$ $\pi^-/\pi^+$ (dcQMD) | Correlated $(L,\Delta m^*_{np}/\delta)$ band | $1\sigma$ band at $L = 63\text{ MeV}$ encloses harmonized FOPI ($+0.17\text{--}+0.19$). |
| **X.-H. Li 2015 (`1403.5577`)** | Global $n/p$-nucleus optical model | $+0.41 \pm 0.15$ | Consistent at $1.3\sigma$ with harmonized FOPI NR-FS ($+0.191 \pm 0.081$); yields $I^2 = 0\%$ joint multi-probe consistency. |
| **Li & Han 2013 (`1304.3368`)** | 3-term HVH inversion ($L_2=L_5=0$) | $+0.27 \pm 0.25$ | Generalized here to exact 5-term relativistic/NR HVH; incorporating OMP $(L_2, L_5)$ shifts central value to $+0.315^{+0.344}_{-0.324}$ ($P(>0) = 83.4\%$) and prevents $-0.224$ failure at $2\rho_0$. |
| **$^{208}$Pb Giant Resonances** | Song 2025 (`2507.21880`); Xu & Qin 2020 (`2007.11194`); Xu et al. 2020 (`2006.05217`) | $+0.200^{+0.101}_{-0.094}$; $+0.25\pm 0.17$; $+0.084^{+0.093}_{-0.084}$ (68%; 90% $+0.084^{+0.143}_{-0.123}$) | Directly overlaps harmonized FOPI NR-FS ($+0.191^{+0.084}_{-0.078}$); joint multi-probe meta-analysis gives $+0.226 \pm 0.058$ ($+0.193 \pm 0.078$ with `2006.05217`, noting `2304.13333` misattributed its 68% rescaling $+0.083^{+0.081}_{-0.080}$ to PRC 102, 024306 = `2007.11194`). |
| ***Ab initio* Many-Body** | Full-Dirac RBHF (`2304.13333`); BHF; SCGF; $\chi$EFT (`2009.08436`) | $+0.187\text{--}0.197$; $+0.16$; $+0.28$; $+0.28\text{--}0.47$ | Full-Dirac RBHF ($+0.136, +0.187, +0.236$ at $0.10, 0.16, 0.24\text{ fm}^{-3}$) agrees with our harmonized FOPI NR-FS curve ($+0.152, +0.191, +0.221$) to within $0.015$ across the entire density range. |

- **Earlier Physics Commons submissions:** Zero (0) earlier GitHub submissions exist for `PC-7873` / `PC-007873` in `OpenRSI-Foundation/physics-commons` (verified via GitHub issue and repository search).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-146 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
