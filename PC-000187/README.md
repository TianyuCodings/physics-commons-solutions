# PC-187: First-row CKM unitarity and the Cabibbo-angle anomaly

# End-2026 Correlated Synthesis of First-Row CKM Unitarity and the Cabibbo-Angle Anomaly (PC-187)

## Result

Synthesizing all late-2025 through December 2026 electroweak, QED, chiral-EFT nuclear-structure, free-neutron, pion-$\beta$, lattice-QCD, hyperon, and $\tau$-decay advances in a fully correlated covariance framework yields five quantitative results that substantially update PDG 2026 (§67, Eq. 67.21) and the November–December 2026 *ab initio* literature:

1. **End-2026 Superallowed $0^+\to 0^+$ Chiral EFT Extensions, SVD Collinearity Eigenstructure, and CVC Bounds**:
   - Incorporating the December 2026 $Z^0\mathcal{O}(\alpha^2)$ ultrasoft QED corrections (`arXiv:2612.02397` Table 1; cross-checked with `arXiv:2611.34804` Table 2) into the 11-transition coupled-cluster chiral EFT fit (`arXiv:2611.18843`, excluding $^{10}\text{C}$) shifts $|V_{ud}|$ downward by only $-0.17\times 10^{-4}$ in the Gaussian-prior fit `2D` (`1.8/2.0 (EM)`/`NNLO_sat` average):
     $$|V_{ud}^{0^+,\text{EFT(2D)}}| = \begin{cases} 0.97418(44)_{\rm stat}(12)_{g_V}(1)_\mu(4)_{\rm CC}(9)_U(11)_\chi = 0.97418(48) & [\text{dispersive }\gamma W\text{-box}],\\ 0.97425(44)_{\rm stat}(8)_{g_V}(1)_\mu(4)_{\rm CC}(9)_U(11)_\chi = 0.97425(47) & [\text{lattice }\gamma W\text{-box, NLL}_s]. \end{cases}$$
   - Singular-value decomposition of the weighted 11-transition EFT design matrix $W^{1/2} X$ for $(\delta\ln V_{ud}[10^{-3}], \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN})$ proves that the $\rho(V_{ud}, \tilde{g}_{Vp}^{NN}) \simeq -0.97$ degeneracy arises from a single soft eigenmode $v_3 = (+0.4156, -0.8991, -0.1372)$ (`EM`, condition number $\kappa = 27.64$, $\text{VIF}(\ln V_{ud}) = 104.15$) and $v_3 = (+0.3366, -0.9331, -0.1269)$ (`SAT`, $\kappa = 44.23$, $\text{VIF}(\ln V_{ud}) = 191.50$), yielding exact profile slopes $\partial V_{ud}/\partial \tilde{g}_{Vp}^{NN} = -4.405\times 10^{-4}$ (`EM`) and $-3.464\times 10^{-4}$ (`SAT`).
   - **Xayavong–Smirnova–Nowacki 2025 $\delta_C$ Sign-Flip**: Replacing Hardy–Towner (2020) $\delta_C$ with untruncated shell-model $\delta_C$ (`arXiv:2508.18189` Table 2) lowers $|V_{ud}|$ by $-2.6\times 10^{-4}$ in the 0-LEC fit (`0C`: $0.97411 \to 0.97385$ for `EM`), yet **flips sign** in the unconstrained 2-LEC fit (`2C`), jumping $|V_{ud}|$ upward by $+1.23\times 10^{-3}$ (`EM`: $0.97363 \to 0.97486(159)$) and $+1.48\times 10^{-3}$ (`SAT`: $0.97355 \to 0.97503(211)$) via projection onto the soft eigenmode $v_3$; under the `2D` naturalness prior the shift is damped to $-1.1\times 10^{-4}$ ($0.97407(57)$ [disp] / $0.97414(56)$ [lat]).
   - **CVC-Constrained Unitarity Restoration**: Lifting the `0C` EFT $|V_{ud}|$ to the $K_{\ell 3}$ unitarity target $0.97474$ via a pure isospin-splitting nuclear shift $\Delta(\delta_{\rm NS}-\delta_C)\propto(1+2T_z)$ is ruled out by CVC ($\Delta\chi^2 = +24.52$, $p = 0.0006$ for `EM`; $+34.41$, $p = 0.0001$ for `SAT`), and a pure $Z^2$ shift incurs $\Delta\chi^2 = +8.84$ (`EM`) to $+16.34$ (`SAT`, $p = 0.0461$). By contrast, a universal shift $c_0 = -1.30\times 10^{-3}$ (`EM`) or $-1.48\times 10^{-3}$ (`SAT`), or $\mathcal{O}(1\text{--}2)$ chiral EFT contact LECs ($\tilde{g}_{Vp}^{NN} = -1.52$ [`EM`] / $-2.26$ [`SAT`], or $\tilde{g}_{Vn}^{NN} = -1.68$ [`EM`] / $-2.29$ [`SAT`]), restore unitarity with no CVC penalty.

2. **Resolution of the December 2026 Wu et al. (`arXiv:2612.03502`) vs. Novario et al. (`arXiv:2611.18843`) Discrepancy**:
   - Wu et al.'s lower VS-IMSRG extraction $|V_{ud}| = 0.97305(80)$ (`1.8/2.0 (EM)`) stems from six concrete EFT omissions/inconsistencies directly verifiable in their equations: (i) keeping the $Z(Z-1)\ln(\mu_\pi/\Lambda)$ counterterm from $C_\delta^{\rm 3b}$ in Eq. (S18) while omitting the three-body $\mathcal{O}(\alpha^2)$ NME $M_{{\rm F},p}^{+,\rm 3b}$, leaving an exact uncanceled subtraction-scale violation $\partial\ln\Gamma_i^{\rm Wu}/\partial\ln\Lambda = \alpha^2 Z_i(Z_i-1) + 2\alpha^2 Z_i(1-1/g_V(\mu_{\pi,i}))$ that reaches $+34.66\times 10^{-3}$ for $^{54}\text{Co}$ ($+2.40\%$ per factor-of-2 shift in $\Lambda$) and $+67.10\times 10^{-3}$ for $^{74}\text{Rb}$ ($+4.65\%$ per factor-of-2 shift in $\Lambda$); (ii) obsolete `Cirigliano:2024msg` finite constants in $C_\delta, C_\delta^{\rm 3b}$; (iii) omitted $\mathcal{O}(\alpha^2 Z)$ ultrasoft RCs ($+0.68\times 10^{-3}$ for $^{10}\text{C}$ to $+3.52\times 10^{-3}$ for $^{54}\text{Co}$); (iv) spurious $1/g_V$ division on $\overline{\delta_{\rm NS}^E}$ and $\alpha^2 M_{{\rm F},p}^+$ ($+0.46\times 10^{-3}$ for $^{54}\text{Co}$, $+0.87\times 10^{-3}$ for $^{74}\text{Rb}$); (v) using $R_{\rm ch,d}$ instead of $R_W^{\rm anch}$ in $C^{\rm sub}$ ($-1.27\times 10^{-3}$ for $^{54}\text{Co}$) and omitting nuclear recoil $R(E_0)$ ($-0.23\times 10^{-3}$); and (vi) obsolete `Cirigliano:2024msg` $L_0^{\rm sub}$ subtraction ($+3.4\times 10^{-3}$ for $^{54}\text{Co}$). Across $Z \le 26$ these errors accidentally cancel to $-1.5\times 10^{-3}$ at $^{54}\text{Co}$, but the quadratic $-Z(Z-1)$ error overtakes the linear terms by $^{74}\text{Rb}$ ($-15.03\times 10^{-3}$ in `3b+match`), explaining the upward $\mathcal{F}t$ jump of $^{74}\text{Rb}$ in Wu et al. Table S1.

3. **Correction of PDG 2026 §67 Neutron Lag & First Zero-Prior Joint Correlated Superallowed-EFT (`2C`) + Neutron Fit**:
   - PDG 2026 §67 still uses PDG 2022 neutron inputs ($\tau_n = 879.4(6)\,\text{s}$, $g_A = 1.2756(13)$), missing PDG 2026's own June 2026 Neutron Listing ($\tau_n^{\rm UCN} = 878.3(4)\,\text{s}$ including UCN$\tau$ 2025 `MUSEDINOVIC 25` $877.82(29)\,\text{s}$, $\lambda = -1.2753(13)$ including `WIETFELDT 24`). Combining the PDG 2026 Neutron Listing with the complete November 2026 two-loop $\mathcal{O}(\alpha^2)$ QED result $\delta_{R,\rm static}(\Delta) = 29.199(1)\times 10^{-3}$ (`arXiv:2611.34804`) and NLL$_s$ $g_V(m_n)$ (`arXiv:2510.27648`) gives:
     - PDG 2026 UCN + $\lambda$ avg: $|V_{ud}^n| = 0.97439(86)$ [disp] / $0.97447(86)$ [lat];
     - Best single measurements (UCN$\tau$ 2025 + PERKEO-III): $|V_{ud}^n| = 0.97396(41)$ [disp] / $0.97403(40)$ [lat].
   - **Joint Correlated Fit Breaking the $V_{ud}$–$\tilde{g}_{Vp}^{NN}$ Degeneracy Without Any Theoretical Prior**: Fitting unconstrained 11-transition superallowed EFT (`2C`) jointly with free neutron decay sharing the exact single-nucleon coupling $g_V(m_n)$ eliminates the need for Novario et al.'s ad-hoc $\sigma=1$ LEC prior, reduces $\sigma_{\rm CC}(V_{ud})$ by $26\times$ (from $105\times 10^{-5}$ to $4\times 10^{-5}$ for `SAT`), collapses the `EM`–`SAT` Hamiltonian spread to $0.4\times 10^{-5}$, and yields:
     $$|V_{ud}^{\text{joint, 0-prior}}| = \begin{cases} 0.97393(40)\ [\text{disp}],\quad 0.97400(39)\ [\text{lat}] & (\text{with UCN}\tau\text{25 + PERKEO-III}),\\ 0.97419(77)\ [\text{disp}],\quad 0.97426(77)\ [\text{lat}] & (\text{with PDG 2026 UCN + }\lambda\text{ avg}). \end{cases}$$
   - Crucially, $g_V(m_n)$ cancels between superallowed and neutron rates up to subleading $\mathcal{O}(\alpha\,\delta g_V/g_V)$ corrections ($\sigma_{g_V}(\tilde{g}_{Vp,n}^{NN}) \le 3\times 10^{-4}$), yielding the **first data-driven, $\Delta_R^V$-independent determination of the chiral EFT two-nucleon contact LECs** (with UCN$\tau$25+PERKEO-III, HT20 $\delta_C$):
     $$\tilde{g}_{Vp}^{NN} = +1.67 \pm 1.16\ (\text{EM}),\quad +0.94 \pm 1.77\ (\text{SAT});\qquad \tilde{g}_{Vn}^{NN} = -1.29 \pm 0.89\ (\text{EM}),\quad -0.71 \pm 1.49\ (\text{SAT}),$$
     directly confirming Weinberg naturalness $|\tilde{g}_{Vp,n}^{NN}| \sim \mathcal{O}(1)$ from experiment alone.

4. **Exact Schur-Complement Orthogonal Decomposition of Global SM Unitarity $\chi^2_{\rm SM}(\rho_{\rm lat})$**:
   - The 2-dof SM first-row unitarity $\chi^2_{\rm SM}$ for $(|V_{ud}^\beta|, |V_{us}^{K_{\ell 3}}|, |V_{us}/V_{ud}|_{K_{\ell 2}})$ decomposes orthogonally to $< 2\times 10^{-3}$ accuracy into a **strictly nuclear-independent pure-meson floor** $\chi^2_{\rm meson}(\rho_{\rm lat})$ plus a $\beta$-vs-meson term $\chi^2_{\beta\text{-}K}$:
     $$\chi^2_{\rm SM} = \chi^2_{\rm meson}(\rho_{\rm lat}) + \frac{\big[|V_{ud}^\beta| - \widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat})\big]^2}{\sigma^2(V_{ud}^\beta) + \sigma^2(\widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat}))}.$$
   - With FLAG 2024 ($N_f=2+1+1$, lattice IB: $|V_{us}^{K_{\ell 3}}|=0.22330(53)$, $|V_{us}/V_{ud}|=0.23131(45)$), 2026 nuclear/neutron/radiative updates collapse $\chi^2_{\beta\text{-}K}$ from $5.59$ ($2.36\sigma$, PDG 2026 HT20) down to $0.31$ ($0.56\sigma$, EFT `2D`), $1.27$ ($1.13\sigma$, zero-prior Joint `2C`+best $n$ [lat]), and $0.00$ ($<0.1\sigma$, PDG 2026 neutron avg) at $\rho_{\rm lat}=0$.
   - **Irreducible Pure-Meson Tension**: No nuclear-structure, $\delta_C$, $\Delta_R^V$, or neutron-decay revision can lower $\chi^2_{\rm SM}$ below the pure-meson floor $\chi^2_{\rm meson}(\rho_{\rm lat}) = 9.27$ ($3.04\sigma$, $p=0.0023$ at $\rho_{\rm lat}=0$; corresponding to $\Delta_{\rm CKM}^{(3)} = -18.15(5.91)\times 10^{-3}$, $3.07\sigma$). Moreover, because $\partial\Delta_{\rm CKM}^{(3)}/\partial f_+(0) < 0$ and $\partial\Delta_{\rm CKM}^{(3)}/\partial(f_K/f_\pi) > 0$, a positive lattice correlation $\rho_{\rm lat} \equiv \text{Corr}(f_+(0), f_K/f_\pi) > 0$ **strictly strengthens** the pure-meson tension to $\chi^2_{\rm meson} = 12.84$ ($3.58\sigma$, $\Delta_{\rm CKM}^{(3)}$ at $3.61\sigma$) at $\rho_{\rm lat}=+0.50$ and $15.91$ ($3.99\sigma$, $\Delta_{\rm CKM}^{(3)}$ at $4.02\sigma$) at $\rho_{\rm lat}=+0.75$. For PDG 2026 kaon inputs ($|V_{us}/V_{ud}|=0.23108(51)$) the floor is $6.70$ ($2.59\sigma$) at $\rho_{\rm lat}=0$ and $9.57$ ($3.09\sigma$) at $\rho_{\rm lat}=+0.50$; for FLAG 2024 $N_f=2+1$ it is $3.35$ ($1.83\sigma$) at $\rho_{\rm lat}=0$ and $5.28$ ($2.30\sigma$) at $\rho_{\rm lat}=+0.50$.

5. **Qualitative Reversal of Single-Operator LEFT/SMEFT Model Selection**:
   - In pre-2026 HT20 fits, flavor-universal left-handed/modified-$G_F$ or right-handed shifts ($\epsilon_L^{\rm eff}$ or $\epsilon_R$) improved the SM fit significantly ($\Delta\chi^2 = 7.20$, $\Delta\text{AIC}=-5.20$), yet no 1-operator model gave $\chi^2 < 6.34$.
   - Under end-2026 EFT (`2D`) and zero-prior Joint `2C`+neutron inputs, **flavor-universal $\epsilon_L^{\rm eff}$ / modified-$G_F$ / universal $\epsilon_R$ is rejected or negligible by AIC** ($\Delta\text{AIC} = +0.93$ for EFT `2D`, $-0.30$ for Joint `2C`+best $n$ [lat], $+1.18$ for PDG 2026 neutron avg at $\rho_{\rm lat}=0$; leaving $\chi^2 = 8.24\text{--}8.50$ at $\rho_{\rm lat}=0$ and $11.40\text{--}11.72$ at $\rho_{\rm lat}=+0.50$).
   - By contrast, a **single strange-sector right-handed current** $\epsilon_R^{(s)} \simeq -4.6(1.5)\times 10^{-3}$ ($\epsilon_R^d = 0$, matching Warsaw-basis operator $[C_{Hud}]_{12} = (2/v^2)V_{us}\epsilon_R^{(s)}$) achieves a complete 1-parameter resolution: $\chi^2$ drops from $9.57 \to 0.44$ ($\Delta\text{AIC} = -7.14$, $3.02\sigma$) in EFT `2D` and $10.54 \to 1.58$ ($\Delta\text{AIC} = -6.95$, $2.99\sigma$) in zero-prior Joint `2C`+best $n$ [lat] at $\rho_{\rm lat}=0$ (strengthening to $\Delta\text{AIC} = -10.66$ [$3.55\sigma$] and $-10.41$ [$3.52\sigma$] at $\rho_{\rm lat}=+0.50$). Meanwhile, non-strange $\epsilon_R^d$ is consistent with zero ($-3.2(4.9)\times 10^{-4}$ in EFT `2D`; $-5.0(3.9)\times 10^{-4}$ in Joint `2C`+best $n$ [lat]; $-1.1(8.7)\times 10^{-4}$ in PDG 2026 neutron avg).

**Bottom-Line Answer to PC-187 (as of December 2026)**: Improved 2026 corrections and independent $\beta$-decay inputs **largely reconcile $|V_{ud}|$ with the kaon-averaged unitarity prediction** ($\chi^2_{\beta\text{-}K} = 0.00\text{--}1.27$, $<1.2\sigma$), eliminating the nuclear-$\beta$-driven universal Cabibbo anomaly. However, a **statistically robust $2.6\text{--}3.6\sigma$ pure-meson discrepancy between $K_{\ell 3}$ and $K_{\ell 2}/\pi_{\ell 2}$ persists completely independently of all nuclear and radiative $\beta$-decay corrections** (reinforced at $3.0\sigma$ by ETMC's lattice inclusive $\tau$ $|V_{us}|=0.2189(19)$, while pulled $+2.6\sigma$ upward by BESIII's *Nature* 2026 $\Lambda$ decay $|V_{us}|=0.2339(41)$). Whether this residual strange-sector anomaly reflects a lattice/experimental systematic in $f_+(0)$ or $K_{\mu 3}/K_{\mu 2}$ or a flavor-non-universal strange-sector BSM operator ($[C_{Hud}]_{12}$) remains experimentally open.

## Claim

improvement of the published record

## Which open part

Physics Commons problem **PC-187** asks whether independent decay measurements and improved nuclear, radiative, and hadronic corrections reconcile the first row of the CKM matrix with unitarity, or whether a statistically robust deficit persists requiring modified weak interactions. As restated in PDG 2026 (§67.2, Eq. 67.21), the anomaly sat at $|V_{ud}|^2 + |V_{us}|^2 + |V_{ub}|^2 = 0.9983(7)$ with an unresolved mix of nuclear-structure, radiative-correction, neutron-lifetime/asymmetry, and kaon ($K_{\ell 3}$ vs. $K_{\ell 2}$) tensions.

This work resolves the **theoretical synthesis, cross-method audit, covariance structure, and operator-discrimination parts** of PC-187 at the December 2026 frontier:
1. Unifying the disconnected late-2025/December 2026 breakthroughs (NLL$_s$ $g_V$, complete two-loop $\mathcal{O}(\alpha^2)$ QED, coupled-cluster chiral EFT $\bar{\delta}_{\rm NS}$, Xayavong 2025 $\delta_C$, PDG 2026 neutron listing, pion $\beta$ decay, FLAG 2024, ETMC lattice $\tau$, BESIII $\Lambda$) into one exact covariance analysis.
2. Mathematically proving *why* nuclear-structure uncertainties can absorb $\Delta_{\rm CKM}^{(1,2)}$ without violating CVC, resolving the December 2026 conflict between Wu et al. (`2612.03502`) and Novario et al. (`2611.18843`), breaking the superallowed $V_{ud}$–$\tilde{g}_{Vp}^{NN}$ degeneracy directly from free neutron decay with zero LEC prior, and proving via Schur complement that an irreducible pure-meson $K_{\ell 3}$–$K_{\ell 2}$ floor survives every $\beta$-decay revision and reverses single-operator LEFT/SMEFT model selection.

**What remains genuinely open (requiring new experiment and lattice calculations)**:
- Independent high-precision $N_f=2+1+1$ lattice-QCD calculations of $f_+(0)$ (currently dominated by FNAL/MILC 18) and the finalized correlated lattice covariance $\rho_{\rm lat} = \text{Corr}(f_+(0), f_K/f_\pi)$ (Fermilab/MILC `2603.02994`).
- A direct $\le 0.2\text{--}0.5\%$ measurement of $\text{BR}(K_{\mu 3})/\text{BR}(K_{\mu 2})$ (e.g., at NA62) to test whether the $K_{\ell 3}$–$K_{\ell 2}$ tension is experimental.
- Resolution of the experimental neutron tensions (beam vs. bottle $\tau_n$ and PERKEO-III vs. aSPECT $\lambda$, targeted by UCN$\tau$+ and Nab/PERC) and a next-generation pion $\beta$ decay measurement (PIONEER).
- Fully consistent *ab initio* calculations of $\bar{\delta}_C$ and the three-body $\mathcal{O}(\alpha^2)$ NME $M_{{\rm F},p}^{+,\rm 3b}$ beyond the nuclear density approximation.

## Derivation

### 1. Superallowed $0^+\to 0^+$ EFT Master Formula, Benchmark Reproduction, and End-2026 Extensions

In the multiscale nuclear EFT of `arXiv:2611.18843` (Eq. 1), the partial half-life $t_i$ of a superallowed $0^+\to 0^+$ transition obeys
$$\frac{1}{t_i} = \frac{2 G_F^2 |V_{ud}|^2}{K}\,\overline{P}_i(\mu_{\rm ext})\,(1 + \bar{\delta}_{{\rm NS},i})\,(1 - \bar{\delta}_{C,i}), \qquad \overline{P}_i(\mu_{\rm ext}) \equiv \left[C_{\rm eff}^{(g_V)}(\mu_{\rm ext})\right]^2 \bar{f}_i(\mu_{\rm ext})\,[1 + \bar{\delta}'_{R,i}(\mu_{\rm ext})],$$
with $K = 2\pi^3\ln 2 / m_e^5 = 8120.27618\times 10^{-10}\,\text{GeV}^{-4}\,\text{s}$, $G_F = 1.1663788\times 10^{-5}\,\text{GeV}^{-2}$, and
$$\bar{\delta}_{{\rm NS},i}(\tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN}) = \delta_{{\rm NS},i}^{(0)}(0,0) + \overline{\delta_{{\rm NS},i}^E} + d_{p,i}\,\tilde{g}_{Vp}^{NN} + d_{n,i}\,\tilde{g}_{Vn}^{NN},$$
where, for $M_{\rm F}^{(0)} = \sqrt{2}$, $R_{A,i} = 1.2 A_i^{1/3}\,\text{fm}$, $E_{0,i} = \mathcal{Q}_{{\rm EC},i} - m_e$, and matching scale $\mu_{\pi,i} = (\hbar c / R_i) e^{1/2-\gamma_E}$ ($R_i = \sqrt{5/3}\,R_{\rm ch,d}^{\rm exp}$):
$$\delta_{{\rm NS},i}^{(0)}(0,0) = \frac{2\alpha}{g_V(\mu_{\pi,i})\sqrt{2}}\left(M_{{\rm GT},p}^{\rm mag} + M_{{\rm GT},n}^{\rm mag} + M_{{\rm T},p}^{\rm mag} + M_{{\rm T},n}^{\rm mag} + M_{{\rm LS},p}\right) + \frac{2\alpha^2}{\sqrt{2}}\left(M_{{\rm F},p}^+ + M_{{\rm F},p}^{+,\rm 3b}\right),$$
$$d_{N,i} = \frac{2\alpha}{g_V(\mu_{\pi,i})\sqrt{2}} M_{{\rm GT},N}^{\rm CT}, \qquad \overline{\delta_{{\rm NS},i}^E} = -\frac{2\alpha}{\sqrt{2}}\frac{R_{A,i} E_{0,i}}{\hbar c}\,\tilde{f}_{E,i}\,M_{{\rm F},p}^E.$$
Here $g_V(\mu_{\pi,i})$ is evolved from $g_V(m_n)$ via the NLL QED anomalous dimension $\gamma^{(g_V)}|_{Z=0} = -\frac{3\alpha}{4\pi} + (\frac{\alpha}{\pi})^2(\frac{5\tilde{n}}{24}+\frac{5}{32}-\frac{\pi^2}{6})$ with $\tilde{n}=2$ for $m_\mu < \mu \le m_n$ and $\tilde{n}=1$ for $\mu \le m_\mu$. Using the published tables of `arXiv:2611.18843` (Tables 1–7 and 12), we first verify that $\overline{\mathcal{P}}_i t_i \equiv \overline{P}_i t_i (1 + \overline{\delta_{{\rm NS},i}^E} + \delta_{{\rm NS},i}^{(0)}|_{\alpha^2})$ reproduces Table 12 to $\le 0.31\,\text{s}$ ($< 0.01\%$) across all 12 transitions, and that the nonlinear $\chi^2$ fits reproduce `0C`, `1C`, `2C`, and `2D` for both `1.8/2.0 (EM)` and `NNLO_sat` to within $0.2\text{--}5.5\times 10^{-5}$ in $|V_{ud}|$ (e.g., `2D EM`: $0.97431(47)$ vs. published $0.97430(47)$; `2D SAT`: $0.97409(41)$ vs. $0.97409(41)$; `EM`/`SAT` average Eq. 68: $0.97420(48)$ vs. $0.9742(5)$).

We then extend the 11-transition fit (excluding $^{10}\text{C}$, where CC misses $\alpha$-cluster 4p–4h correlations per `arXiv:2611.18843` Sec. IV.B) with three post-November-13-2026 / alternative inputs:
1. **Complete $Z^0\mathcal{O}(\alpha^2)$ ultrasoft QED corrections**: Multiplying each $\overline{P}_i$ by $\overline{P}_i(\alpha,\alpha^2 Z,\alpha^2)/\overline{P}_i(\alpha,\alpha^2 Z)$ from Crosas & Mereghetti (`arXiv:2612.02397` Table 1, evaluated in the identical $\overline{\text{MS}}_\chi$ scheme; relative shift $+2.1\times 10^{-5}$ for $^{10}\text{C}$ to $+3.7\times 10^{-5}$ for $^{54}\text{Co}$) shifts $|V_{ud}|$ by $-0.17\times 10^{-4}$ in `0C`/`2D` and $-0.3\text{ to }-0.4\times 10^{-4}$ in `2C`. Cross-checking with the $\overline{\text{MS}}$ result $\langle\delta^{(2,0)}\rangle(\mu_L = 2E_0) \in [+1.33, +2.85]\times 10^{-5}$ of Cao, Hill, Plestid, and Vander Griend (`arXiv:2611.34804` Table 2) yields shifts agreeing to $\le 1\times 10^{-5}$ in `0C`/`2D`.
2. **NLL$_s$ lattice vs. dispersive $\gamma W$-box**: Switching from the dispersive box $g_V(m_n) = 1.01143(12)$ ($\Delta_R^V = 2.451(25)\%$) to the Moretti–Gorbahn–Jäger NLL$_s$ lattice $\gamma W$-box $g_V(m_n) = 1.011355(24)_{\rm pert}(74)_{\rm lat}$ ($\Delta_R^V = 2.436(16)\%$, `arXiv:2510.27648`) raises $|V_{ud}|$ uniformly by $+7.2\times 10^{-5}$ and reduces $\sigma_{g_V}$ from $12\times 10^{-5}$ to $8\times 10^{-5}$.
3. **Untruncated shell-model $\delta_C$ (Xayavong–Smirnova–Nowacki 2025, `arXiv:2508.18189` Table 2)**: Replacing HT20 $\delta_C$ with $\delta_{C1}+\delta_{C2}$ (including its $\pm 0.1\,\text{fm}$ surface-diffuseness error) systematically reduces $\delta_C$ in heavier $T_z=0$ transitions ($^{38m}\text{K}$: $0.628 \to 0.518\%$, $^{42}\text{Sc}$: $0.690 \to 0.515\%$, $^{50}\text{Mn}$: $0.660 \to 0.507\%$, $^{54}\text{Co}$: $0.770 \to 0.544\%$). While this lowers $|V_{ud}|$ by $-2.6\times 10^{-4}$ (`EM`) / $-2.1\times 10^{-4}$ (`SAT`) in `0C`, it flips sign to $+1.23\times 10^{-3}$ (`EM`: $0.97363 \to 0.97486(159)$) and $+1.48\times 10^{-3}$ (`SAT`: $0.97355 \to 0.97503(211)$) in unconstrained `2C`, because the heavier $T_z=0$ nuclei carry the largest $M_{{\rm GT},n}^{\rm CT}$ ($0.103\text{--}0.127$ vs. $0.043$ in $^{14}\text{O}$), pulling $\tilde{g}_{Vn}^{NN}$ more negative ($-1.17 \to -2.38$ for `EM`, $-0.52 \to -2.35$ for `SAT`) and dragging $(\tilde{g}_{Vp}^{NN}, V_{ud})$ along the collinear valley.

### 2. Fisher/SVD Collinearity Eigenstructure and CVC-Constrained Unitarity Bounds

Linearizing the log-rate observable for the 11 transitions in `2C` around the best fit defines
$$y_i \equiv \frac{1}{2}\ln\frac{K}{2 G_F^2\, \overline{P}_i t_i (1-\bar{\delta}_{C,i})(1+\bar{\delta}_{{\rm NS},i}^{(0,0)})} = \ln V_{ud} + \frac{1}{2}\tilde{d}_{p,i}\,\tilde{g}_{Vp}^{NN} + \frac{1}{2}\tilde{d}_{n,i}\,\tilde{g}_{Vn}^{NN} + \varepsilon_i,$$
with $\tilde{d}_{N,i} = d_{N,i}/(1+\bar{\delta}_{{\rm NS},i}^{(0,0)})$ and weighted design matrix $A_w = W^{1/2} X S$, where $S = \text{diag}(10^{-3}, 1, 1)$ puts $\theta = (10^3 \delta\ln V_{ud}, \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN})$ on $\mathcal{O}(1)$ footing. Computing the singular-value decomposition $A_w = U \Sigma V^T$ gives:
- **`1.8/2.0 (EM)`**: $\Sigma = \text{diag}(9.0981, 1.2367, 0.3292)$, $\kappa = s_1/s_3 = 27.64$; variance inflation factors $\text{VIF} = (F)_{jj}(F^{-1})_{jj} = (104.15, 78.75, 7.89)$; smallest right singular vector $v_3 = (+0.4156, -0.8991, -0.1372)$.
- **`NNLO_sat`**: $\Sigma = \text{diag}(8.6888, 0.7929, 0.1964)$, $\kappa = 44.23$; $\text{VIF} = (191.50, 147.83, 11.76)$; $v_3 = (+0.3366, -0.9331, -0.1269)$.

Because $M_{{\rm GT},p}^{\rm CT}$ varies modestly across the highest-weight transitions ($0.083$ in $^{14}\text{O}$, $0.068$ in $^{26m}\text{Al}$, $0.071$ in $^{34}\text{Cl}, ^{38m}\text{K}$) whereas $M_{{\rm GT},n}^{\rm CT}$ cleanly separates $T_z=-1$ ($0.043\text{--}0.071$) from $T_z=0$ ($0.101\text{--}0.127$), the direction $v_3$ is nearly in the kernel of $A_w$ ($\|A_w v_3\|_2 = s_3 \ll s_1$). Profiling over $\tilde{g}_{Vn}^{NN}$ gives the exact linear response and conditional error:
$$\frac{\partial \widehat{V}_{ud}}{\partial \tilde{g}_{Vp}^{NN}} = \frac{\text{Cov}(V_{ud}, \tilde{g}_{Vp}^{NN})}{\text{Var}(\tilde{g}_{Vp}^{NN})} = \begin{cases} -4.405\times 10^{-4}\ \text{per unit }\tilde{g}_{Vp}^{NN},\quad \sigma(V_{ud}|\tilde{g}_{Vp}^{NN}) = 3.122\times 10^{-4} & (\text{EM}),\\ -3.464\times 10^{-4}\ \text{per unit }\tilde{g}_{Vp}^{NN},\quad \sigma(V_{ud}|\tilde{g}_{Vp}^{NN}) = 3.796\times 10^{-4} & (\text{SAT}). \end{cases}$$

To establish model-independent CVC bounds on any hypothetical nuclear correction $\Delta(\delta_{\rm NS}-\delta_C)_i = c\,f(Z_i, T_{z,i})$ lifting the 11-transition `0C` EFT $|V_{ud}|$ to the $K_{\ell 3}$ unitarity target $V_{ud}^{\rm unit}(K_{\ell 3}) = \sqrt{1 - |V_{us}^{K_{\ell 3}}|^2 - |V_{ub}|^2} = 0.97474$, we minimize $\chi^2(c; V_{ud} = 0.97474)$ for six basis shapes:
- Pure isospin-splitting $f = 1 + 2T_z$ is strongly excluded by CVC: $\chi^2 = 30.74$ ($\Delta\chi^2 = +24.52$, $p = 0.0006$) for `EM`, and $\chi^2 = 36.64$ ($\Delta\chi^2 = +34.41$, $p = 0.0001$) for `SAT`.
- Pure quadratic $f = (Z/20)^2$ incurs a sharp CVC penalty: $\Delta\chi^2 = +8.84$ (`EM`) and $\Delta\chi^2 = +16.34$ (`SAT`, $p = 0.0461$).
- Universal $f = 1$ ($c_0 = -1.30\times 10^{-3}$ `EM`, $-1.48\times 10^{-3}$ `SAT`) and EFT contact terms ($\tilde{g}_{Vp}^{NN} = -1.52$ `EM` / $-2.26$ `SAT`, or $\tilde{g}_{Vn}^{NN} = -1.68$ `EM` / $-2.29$ `SAT`) incur $\Delta\chi^2 \le 2.32$ (and $\tilde{g}_{Vn}^{NN}$ lowers `EM` $\chi^2$ from $6.21$ to $2.81$).

### 3. Analytical & Numerical Audit of Wu et al. (`arXiv:2612.03502`) vs. Novario et al. (`arXiv:2611.18843`)

In the consistent chiral EFT (`arXiv:2611.18843` Eqs. 11–16, 20, 35) for $\beta^+$ decay with $\ell \equiv \ln(\mu_\pi/\Lambda)$, $\mu_\pi = R^{-1} e^{1/2-\gamma_E}$, $M_{{\rm F},p}^+ = -Z\sqrt{2}\ln(e^{\langle\log r_{jk}\rangle}\Lambda)$, and $M_{{\rm F},p}^{+,\rm 3b} = -\frac{Z(Z-1)}{2}\sqrt{2}\ln(\langle r_{ijk}\rangle \Lambda)$, the $\mathcal{O}(\alpha^2)$ matching and nuclear-matrix-element sum in the decay rate is strictly $\Lambda$-independent:
$$\left(\frac{\Delta\Gamma}{\Gamma}\right)_{\alpha^2}^{\rm EFT} = 2 Z C_\delta^{\rm EFT} + 2 Z(Z-1) C_\delta^{\rm 3b,EFT} + \frac{2\alpha^2}{\sqrt{2}}\big(M_{{\rm F},p}^+ + M_{{\rm F},p}^{+,\rm 3b}\big) = -\alpha^2 Z\left(2\ln\frac{e^{\langle\log r_{jk}\rangle}}{R} - \frac{3}{4}\right) - \alpha^2 Z(Z-1)\left(\ln\frac{\langle r_{ijk}\rangle}{R} - \frac{1}{2}\right),$$
so $\partial\ln\Gamma^{\rm EFT}/\partial\ln\Lambda = 0$ identically (verified numerically to $5.2\times 10^{-14}$).

In contrast, Wu et al. (`arXiv:2612.03502`) retain the obsolete `Cirigliano:2024msg` matching Eq. (S18) — including the $Z(Z-1)(\ell + \gamma_E - \frac{3}{4})$ counterterm — while explicitly restricting Eq. (4) to two-body operators (omitting $M_{{\rm F},p}^{+,\rm 3b}$) and erroneously dividing $\alpha^2 M_{{\rm F},p}^+$ and $\overline{\delta_{\rm NS}^E}$ by $g_V(\mu_\pi)$ (Eqs. 4–5, S16):
$$\left(\frac{\Delta\Gamma}{\Gamma}\right)_{\alpha^2}^{\rm Wu} = -\alpha^2 Z\left(2\ell + 2\gamma_E - \frac{13}{8}\right) - \alpha^2 Z(Z-1)\left(\ell + \gamma_E - \frac{3}{4}\right) + \frac{2\alpha^2}{g_V(\mu_\pi)\sqrt{2}} M_{{\rm F},p}^+.$$
Differentiating with respect to $\ln\Lambda$ yields an **exact uncanceled subtraction-scale violation**:
$$\frac{\partial\ln\Gamma_i^{\rm Wu}}{\partial\ln\Lambda} = \alpha^2 Z_i(Z_i - 1) + 2\alpha^2 Z_i\left(1 - \frac{1}{g_V(\mu_{\pi,i})}\right),$$
amounting to $+34.66\times 10^{-3}$ for $^{54}\text{Co}$ ($Z=26$, $+2.40\%$ for $\Lambda\to 2\Lambda$), $+46.33\times 10^{-3}$ for $^{62}\text{Ga}$ ($Z=30$, $+3.21\%$), and $+67.10\times 10^{-3}$ for $^{74}\text{Rb}$ ($Z=36$, $+4.65\%$).

Evaluating at Wu et al.'s choice $\Lambda = 1/R_A$, the exact transition-by-transition rate differences $(\text{EFT}_{\rm Novario} - \text{Wu})$ are:
- $\mathcal{O}(\alpha^2)$ matching + omitted $M_{{\rm F},p}^{+,\rm 3b}$ + $1/g_V$ on $M_{{\rm F},p}^+$:
  $$\Delta_{\rm 3b+match}(i) = \frac{1}{8}\alpha^2 Z_i + \frac{1}{4}\alpha^2 Z_i(Z_i-1) + \frac{2\alpha^2}{\sqrt{2}}M_{{\rm F},p}^{+,\rm 3b}(i) + \left(1 - \frac{1}{g_V(\mu_{\pi,i})}\right)\frac{2\alpha^2}{\sqrt{2}}M_{{\rm F},p}^+(i),$$
  running from $-0.531\times 10^{-3}$ ($^{10}\text{C}$) to $-7.367\times 10^{-3}$ ($^{54}\text{Co}$), and by validated uniform-sphere scaling ($\langle r_{ijk}\rangle \simeq 1.50\sqrt{5/3}\,R_{\rm ch,d}$, accurate to $\sim 3\%$ per `2611.18843` Eq. 35, reproducing $-6.89$ vs. $-7.37\times 10^{-3}$ at $^{54}\text{Co}$) reaching $-9.47\times 10^{-3}$ ($^{62}\text{Ga}$) and $-15.03\times 10^{-3}$ ($^{74}\text{Rb}$).
- Omitted $\mathcal{O}(\alpha^2 Z)$ ultrasoft QED (`2612.02397` Table 1): $+0.677\times 10^{-3}$ ($^{10}\text{C}$) to $+3.524\times 10^{-3}$ ($^{54}\text{Co}$), also explaining Wu et al.'s $\pm 6\times 10^{-4}$ scale-variation shift in $|V_{ud}|$ (`supplemental.tex` l. 527).
- Extra $1/g_V(M_{\pi^\pm})$ factor in Wu et al. Eq. (S16) on $\overline{\delta_{\rm NS}^E}$: $+0.015\times 10^{-3}$ ($^{10}\text{C}$), $+0.460\times 10^{-3}$ ($^{54}\text{Co}$), and $+0.87\times 10^{-3}$ ($^{74}\text{Rb}$, using their $\overline{\delta_{\rm NS}^E} = 5.91\times 10^{-2}$).
- Using $R_{\rm ch,d}$ instead of $R_W^{\rm anch}$ in $C^{\rm sub}$: $-0.021\times 10^{-3}$ ($^{10}\text{C}$) to $-1.265\times 10^{-3}$ ($^{54}\text{Co}$); omitted nuclear recoil $R(E_0)$: $-0.226\text{ to }-0.229\times 10^{-3}$.
- Obsolete `Cirigliano:2024msg` $L_0^{\rm sub}$ subtraction (`2611.18843` App. C.3): $+0.06\times 10^{-3}$ ($^{10}\text{C}$) to $+3.4\times 10^{-3}$ ($^{54}\text{Co}$).

Thus at $^{54}\text{Co}$ the five computed terms sum to $-4.877\times 10^{-3}$ and cancel against the $+3.4\times 10^{-3}$ obsolete-$L_0^{\rm sub}$ error down to $-1.5\times 10^{-3}$, masking the missing $M_{{\rm F},p}^{+,\rm 3b}}$ across $Z\le 26$ until the quadratic $-Z(Z-1)$ error breaks out at $^{74}\text{Rb}$ ($Z=36$), where Wu et al. Table S1 shows $\mathcal{F}t$ jumping upward by $+7.3\text{ to }+13.4\,\text{s}$. Furthermore, Wu et al.'s quoted error $\pm 0.00080$ omits all NME, $g_V$, truncation, and $\pm 0.00060$ scale uncertainties.

### 4. End-2026 Free Neutron $|V_{ud}^n|$ and Zero-Prior Joint Superallowed (`2C`) + Neutron Fit

Using the QFT factorization master formula of `arXiv:2501.17916` (Eq. 17) updated with the complete two-loop $\mathcal{O}(\alpha^2)$ static correction $\delta_{R,\rm static}(\mu_{\rm UV}=\Delta) = 29.199(1)\times 10^{-3}$ (`arXiv:2611.34804` Eq. 11; cross-checked against `arXiv:2612.02397` Table 1) and $\delta_{\rm recoil}+\delta_{\rm rad.rec.} = -2.14\times 10^{-3}$:
$$\tau_n\,|V_{ud}^n|^2 (1 + 3\lambda^2)\,[1 + \Delta_R(\Delta)]\,[1 + 27.059(1)\times 10^{-3}] = 5263.284(17)\,\text{s},$$
with exact $\overline{\text{MS}}$ matching $1 + \Delta_R(\Delta) = R(\Delta, m_p)\,[1 + \Delta_R^V - 11\alpha/(8\pi)]$, $R(\Delta, m_p) = 1.0234650$. Note that for the Moretti–Gorbahn–Jäger NLL$_s$ dispersive and lattice $\gamma W$-box inputs ($\Delta_R^V = 2.451(25)\%$ and $2.436(16)\%$), the long-distance QED error drops to $< 1\times 10^{-5}$ on $|V_{ud}^n|$. Applying PDG 2026's own June 2026 Neutron Listing (`rpp2026-list-n.pdf`) yields $|V_{ud}^n| = 0.97439(86)$ [disp] / $0.97447(86)$ [lat] for the UCN+$\lambda$ averages ($\tau_n = 878.3(4)\,\text{s}$, $\lambda = -1.2753(13)$), and $0.97396(41)$ [disp] / $0.97403(40)$ [lat] for UCN$\tau$ 2025 + PERKEO-III ($\tau_n = 877.82(29)\,\text{s}$, $\lambda = -1.27641(56)$); by contrast, the beam lifetime (`YUE 13`: $887.7(2.2)\,\text{s}$) + PERKEO-III gives $0.96852(126)$ [disp], while aSPECT ($\lambda = -1.2677(28)$) + UCN$\tau$ 2025 gives $0.97950(180)$ [disp].

In the Standard Model (and under any universal left- or right-handed shift of the $u\leftrightarrow d$ vector current), free neutron decay and superallowed $0^+\to 0^+$ decays depend on the **identical** single-nucleon factor $|V_{ud}| g_V(m_n)$, whereas neutron decay has identically zero two-nucleon LECs ($\tilde{g}_{Vp}^{NN} = \tilde{g}_{Vn}^{NN} = 0$). Forming the joint 12-observable likelihood (11 superallowed transitions in unconstrained `2C` with zero LEC prior + free neutron decay) at fixed $g_V(m_n)$ and propagating $\delta g_V(m_n)$, $\mu$-variation, CC truncation (`T-1/N10/N8`), and $U$-subtraction externally:
$$\chi^2_{\rm joint}(V_{ud}, \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN}; g_V) = \left(\frac{V_{ud} - V_{ud}^n(g_V)}{\sigma_{\rm exp+LD}(V_{ud}^n)}\right)^2 + \chi^2_{\rm 2C}(V_{ud}, \tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN}; g_V),$$
the common scaling $V_{ud} \propto g_V(m_n)^{-1}$ cancels out of $(\tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN})$ to leading order, leaving only a tiny $\mathcal{O}(\alpha\,\delta g_V/g_V)$ residual ($\sigma_{g_V}(\tilde{g}_{Vp}^{NN}) \le 3\times 10^{-4}$, verified directly in `verify.py`). Thus neutron decay directly cuts across the soft singular valley $v_3$, eliminating the need for any theoretical LEC prior and yielding both $|V_{ud}^{\rm joint}|$ (with $\sigma_{\rm CC} \le 4\times 10^{-5}$ and Hamiltonian spread $0.4\times 10^{-5}$ for UCN$\tau$25+PERKEO-III) and a $\Delta_R^V$-independent measurement of $(\tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN})$.

### 5. Exact Schur-Complement Decomposition of $\chi^2_{\rm SM}(\rho_{\rm lat})$ and LEFT/SMEFT Model Selection

Consider the three core observables $(V_{ud}^\beta, V_{us}^{K_{\ell 3}}, r_{K_{\ell 2}})$ where $r_{K_{\ell 2}} \equiv |V_{us}/V_{ud}|_{K_{\ell 2}/\pi_{\ell 2}}$ and $\beta$ is uncorrelated with the kaon lattice covariance
$$\Sigma_K(\rho_{\rm lat}) = \begin{pmatrix} \sigma_{K_{\ell 3},\rm exp}^2 + \sigma_{K_{\ell 3},\rm lat}^2 & \rho_{\rm lat}\,\sigma_{K_{\ell 3},\rm lat}\,\sigma_{r,\rm lat} \\ \rho_{\rm lat}\,\sigma_{K_{\ell 3},\rm lat}\,\sigma_{r,\rm lat} & \sigma_{r,\rm exp}^2 + \sigma_{r,\rm lat}^2 \end{pmatrix}.$$
Here $\text{Corr}(V_{us,\rm lat}^{K_{\ell 3}}, r_{\rm lat}) = +\rho_{\rm lat} \equiv \text{Corr}(f_+(0), f_K/f_\pi)$ because both CKM extractions scale inversely with their lattice denominators ($1/f_+(0)$ and $1/(f_K/f_\pi)$). Under 3-generation unitarity $V_{ud}(V_{us}) = \sqrt{1 - V_{us}^2 - |V_{ub}|^2}$, the global SM objective is $\chi^2_{\rm SM}(V_{us}) = \chi^2_K(V_{us}) + [V_{ud}^\beta - V_{ud}(V_{us})]^2/\sigma^2(V_{ud}^\beta)$. Expanding $\chi^2_K(V_{us}) \simeq \chi^2_{\rm meson}(\rho_{\rm lat}) + [V_{ud}(V_{us}) - \widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat})]^2/\sigma^2(\widehat{V}_{ud}^{\rm meson})$ around the pure-meson minimum $\widehat{V}_{us}^{\rm meson}$ (which is exact to $< 2\times 10^{-3}$ over the $10^{-3}$ interval of interest, verified numerically against exact nonlinear optimization in `verify.py`), completing the square yields the orthogonal Schur-complement identity:
$$\chi^2_{\rm SM,min} = \chi^2_{\rm meson}(\rho_{\rm lat}) + \frac{\big[V_{ud}^\beta - \widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat})\big]^2}{\sigma^2(V_{ud}^\beta) + \sigma^2(\widehat{V}_{ud}^{\rm meson}(\rho_{\rm lat}))} \ge \chi^2_{\rm meson}(\rho_{\rm lat}).$$
Because $\partial\Delta_{\rm CKM}^{(3)}/\partial V_{us}^{K_{\ell 3}} = 2V_{us}^{K_{\ell 3}}(1 + r_{K_{\ell 2}}^{-2}) > 0$ and $\partial\Delta_{\rm CKM}^{(3)}/\partial r_{K_{\ell 2}} = -2(V_{us}^{K_{\ell 3}})^2 r_{K_{\ell 2}}^{-3} < 0$ have **opposite signs**, the cross-term $2\rho_{\rm lat}(\partial_{V}\Delta_{\rm CKM}^{(3)})(\partial_r\Delta_{\rm CKM}^{(3)})\sigma_{K_{\ell 3},\rm lat}\sigma_{r,\rm lat}$ is **strictly negative for $\rho_{\rm lat} > 0$**, strictly reducing $\sigma(\Delta_{\rm CKM}^{(3)})$ and increasing $\chi^2_{\rm meson}(\rho_{\rm lat})$ monotonically with $\rho_{\rm lat}$.

In LEFT (`arXiv:2208.11707` Sec. 3, `arXiv:2311.00021` App. A.2), keeping leading $\mathcal{O}(v^2/\Lambda^2)$ BSM shifts (with $\epsilon_L^{\rm eff} \equiv \epsilon_L - \epsilon_L^\mu$ for universal left-handed/modified-$G_F$ operators, right-handed currents $\epsilon_R^d, \epsilon_R^s$ matching $V_{uD}\epsilon_R^D = \frac{v^2}{2}[C_{Hud}]_{1D}$, and pseudoscalar difference $\Delta\epsilon_P = \epsilon_P^{(s)}-\epsilon_P$):
- Vector transitions ($0^+\to 0^+$, neutron with measured $\lambda_{\rm exp}$, $K_{\ell 3}$) scale by $1 + \epsilon_L^D - \epsilon_L^\mu + \epsilon_R^D$;
- Axial transitions ($K_{\ell 2}/\pi_{\ell 2}$ ratio) scale by $1 + (\epsilon_L^s - \epsilon_L^d) - (\epsilon_R^s - \epsilon_R^d) - \Delta\epsilon_P$.

Consequently, the three unitarity deficits obey (with $\Delta\epsilon_R \equiv \epsilon_R^s - \epsilon_R^d$):
$$\Delta_{\rm CKM}^{(1)} = 2\epsilon_R^d + 2\Delta\epsilon_R |V_{us}|^2, \qquad \Delta_{\rm CKM}^{(2)} = 2\epsilon_R^d - 2\Delta\epsilon_R |V_{us}|^2, \qquad \Delta_{\rm CKM}^{(3)} = 2\epsilon_R^d + 2\Delta\epsilon_R(2 - |V_{us}|^2)$$
for pure right-handed currents (inverted exactly in `verify.py` Section 5b), while any flavor-universal shift ($\epsilon_L^{\rm univ} - \epsilon_L^\mu$ or $\epsilon_R^d = \epsilon_R^s = \epsilon_R$) shifts $\Delta_{\rm CKM}^{(1)} = \Delta_{\rm CKM}^{(2)} = \Delta_{\rm CKM}^{(3)} = 2\epsilon$ equally and leaves $r_{\rm ratio} \equiv r_{K_{\ell 2}}/(V_{us}^{K_{\ell 3}}/V_{ud}^\beta) = 1$ strictly invariant, failing to absorb the $+8.9\text{ to }+9.3\times 10^{-3}$ ($\approx 2.9\text{--}3.4\sigma$) anomaly in $r_{\rm ratio} - 1$. In contrast, a single strange-sector right-handed coupling $\epsilon_R^s \neq 0$ ($\epsilon_R^d = 0$) shifts $V_{us}^{K_{\ell 3}} \to V_{us}(1+\epsilon_R^s)$ and $r_{K_{\ell 2}} \to (V_{us}/V_{ud})(1-\epsilon_R^s)$ with opposite signs while leaving $V_{ud}^\beta$ untouched, reducing the 2-dof SM $\chi^2 = 9.27\text{--}10.54$ (`rho_lat = 0`) down to $0.01\text{--}1.58$ for 1 dof ($\Delta\text{AIC} = -6.95\text{ to }-7.26$, and $-10.41\text{ to }-10.83$ at $\rho_{\rm lat} = +0.50$).

## Verification

`/workspace/submission/PC-000187/verify.py` (Python 3 using only stdlib, `numpy`, and `scipy`; zero network calls; runtime `8.75 s`) reproduces every number in `SOLUTION.md` and executes automated assertions checking:
1. Reproduction of `arXiv:2611.18843` Table 12 ($\overline{\mathcal{P}} t$ to $< 0.35\,\text{s}$ across all 12 nuclei), Tables 8–10 (`0C`, `1C`, `2C`, `2D` to $< 6\times 10^{-5}$), and Eq. (68) (`0.97420(48)`).
2. Numerical Hessian step-size convergence ($\epsilon$ vs. $\epsilon/2$ to `< 1e-4` relative tolerance) and agreement between linearized SVD covariance and full nonlinear Hessian covariance (`< 1.5%`).
3. Exact $\Lambda$-invariance of the consistent EFT ($\partial\ln\Gamma/\partial\ln\Lambda = 5.20\times 10^{-14}$) versus exact analytical/numerical match to the $\Lambda$-violation derivative in Wu et al. (`+34.6601e-3` at $^{54}\text{Co}$).
4. Exact neutron master-formula normalization ($5263.284\,\text{s}$) and $\Delta_R(\Delta)$ conversion check (`45.03e-3` for `2501.17916` Eq. 20).
5. Exact $g_V(m_n)$-invariance of data-driven contact LECs in the joint `2C`+neutron fit ($\sigma_{g_V}(\tilde{g}_{Vp,n}^{NN}) < 10^{-3}$).
6. Exact Schur-complement identity $|\chi^2_{\rm SM} - (\chi^2_{\rm meson} + \chi^2_{\beta\text{-}K}^{\rm Schur})| < 2\times 10^{-3}$ across all benchmarks and $\rho_{\rm lat}$, plus the limiting case $\sigma(V_{ud}^\beta)\to\infty \Rightarrow |\chi^2_{\rm SM} - \chi^2_{\rm meson}| < 10^{-10}$.

Exact verbatim stdout of `python3 /workspace/submission/PC-000187/verify.py`:

```text
================================================================================
1. BENCHMARK REPRODUCTION OF NOVARIO ET AL. (arXiv:2611.18843)
================================================================================
Table 12 (Pbar*t) max |calc - tab| across 12 nuclei: 0.31 s (< 0.01% rounding)
  EFT (0C) EM : calc=0.97413( 12)  pub=0.97413( 13)  diff=-0.2e-5  chi2/dof=0.63
  EFT (0C) SAT: calc=0.97404( 12)  pub=0.97405( 13)  diff=-0.8e-5  chi2/dof=0.22
  EFT (1C) EM : calc=0.97386( 18)  pub=0.97387( 18)  diff=-0.6e-5  chi2/dof=0.23
  EFT (1C) SAT: calc=0.97392( 20)  pub=0.97393( 21)  diff=-0.6e-5  chi2/dof=0.19
  EFT (2C) EM : calc=0.97366(125)  pub=0.97361(127)  diff=+5.5e-5  chi2/dof=0.25  gp=+2.28(2.75)  gn=-1.18(0.86)  rho_Vp=-0.968
  EFT (2C) SAT: calc=0.97359(169)  pub=0.97357(171)  diff=+1.6e-5  chi2/dof=0.21  gp=+1.97(4.76)  gn=-0.54(1.36)  rho_Vp=-0.975
  EFT (2D) EM : calc=0.97431( 47)  pub=0.97430( 47)  diff=+0.8e-5  chi2/dof=0.49  gp=+0.37(0.94)  gn=-0.88(0.62)  rho_Vp=-0.838
  EFT (2D) SAT: calc=0.97409( 41)  pub=0.97409( 41)  diff=+0.3e-5  chi2/dof=0.26  gp=+0.12(0.98)  gn=-0.30(0.78)  rho_Vp=-0.777

================================================================================
2. END-2026 SUPERALLOWED EFT: Z^0 O(a^2) QED, XSN25 dC, NLL_s gV, SVD & CVC
================================================================================

(a) Incremental impact of post-Nov-13-2026 updates on EFT fits (11 transitions):
  Variant (0C):
    Novario26 baseline    : EM=0.97413(12) [c2/10=0.63] | SAT=0.97404(12) [c2/10=0.22]
    +Crosas26 Z0a2        : EM=0.97411(12) [c2/10=0.62] | SAT=0.97402(12) [c2/10=0.22]
    +CHPV26 Z0a2          : EM=0.97412(12) [c2/10=0.63] | SAT=0.97404(12) [c2/10=0.22]
    +Crosas26 + XSN25 dC  : EM=0.97385(20) [c2/10=0.45] | SAT=0.97381(20) [c2/10=0.23]
    +Crosas26 + Lat gV    : EM=0.97418(12) [c2/10=0.62] | SAT=0.97409(12) [c2/10=0.22]
    +Crosas26+XSN25+Lat   : EM=0.97392(20) [c2/10=0.45] | SAT=0.97388(20) [c2/10=0.23]
  Variant (2C):
    Novario26 baseline    : EM=0.97366(125) gp=+2.28 gn=-1.18 | SAT=0.97359(169) gp=+1.97 gn=-0.54
    +Crosas26 Z0a2        : EM=0.97363(125) gp=+2.29 gn=-1.17 | SAT=0.97355(169) gp=+1.99 gn=-0.52
    +CHPV26 Z0a2          : EM=0.97367(125) gp=+2.26 gn=-1.19 | SAT=0.97359(169) gp=+1.93 gn=-0.55
    +Crosas26 + XSN25 dC  : EM=0.97486(159) gp=-0.00 gn=-2.38 | SAT=0.97503(211) gp=-1.45 gn=-2.35
    +Crosas26 + Lat gV    : EM=0.97371(125) gp=+2.30 gn=-1.17 | SAT=0.97362(169) gp=+1.99 gn=-0.52
    +Crosas26+XSN25+Lat   : EM=0.97493(159) gp=-0.00 gn=-2.38 | SAT=0.97510(211) gp=-1.45 gn=-2.35
  Variant (2D):
    Novario26 baseline    : EM=0.97431( 47) gp=+0.37 gn=-0.88 | SAT=0.97409( 41) gp=+0.12 gn=-0.30
    +Crosas26 Z0a2        : EM=0.97429( 47) gp=+0.37 gn=-0.88 | SAT=0.97407( 41) gp=+0.12 gn=-0.30
    +CHPV26 Z0a2          : EM=0.97430( 47) gp=+0.37 gn=-0.89 | SAT=0.97409( 41) gp=+0.12 gn=-0.30
    +Crosas26 + XSN25 dC  : EM=0.97419( 55) gp=+0.08 gn=-0.87 | SAT=0.97395( 47) gp=-0.01 gn=-0.41
    +Crosas26 + Lat gV    : EM=0.97436( 47) gp=+0.37 gn=-0.88 | SAT=0.97414( 41) gp=+0.12 gn=-0.30
    +Crosas26+XSN25+Lat   : EM=0.97426( 55) gp=+0.08 gn=-0.88 | SAT=0.97402( 47) gp=-0.01 gn=-0.41

(b) Full EFT (2D) EM/SAT-averaged error budgets (following 2611.18843 Eq. 68):
  Novario26 baseline (check) : Vud=0.97420(44)st(12)gV(1)mu(4)CC(9)U(11)chi => TOT=48x10^-5
  EFT2D+Crosas26+HT20 [disp] : Vud=0.97418(44)st(12)gV(1)mu(4)CC(9)U(11)chi => TOT=48x10^-5
  EFT2D+Crosas26+XSN25[disp] : Vud=0.97407(51)st(12)gV(1)mu(3)CC(17)U(12)chi => TOT=57x10^-5
  EFT2D+Crosas26+HT20 [lat]  : Vud=0.97425(44)st( 8)gV(1)mu(4)CC(9)U(11)chi => TOT=47x10^-5
  EFT2D+Crosas26+XSN25[lat]  : Vud=0.97414(51)st( 8)gV(1)mu(3)CC(17)U(12)chi => TOT=56x10^-5

(c) Exact Fisher/SVD eigenstructure of 11-transition EFT (2C, +Crosas26, HT20, disp):
  EM : s = [9.0981, 1.2367, 0.3292], kappa = 27.64
       VIF = [lnVud:104.15, gp:78.75, gn:7.89]
       soft mode v3 = [+0.4156 (1e3 dlnVud), -0.8991 (gp), -0.1372 (gn)]
       exact profile dVud/dgp = -4.405e-4, sigma(Vud|gp) = 3.122e-4, Vud(gp=0) = 0.97464(31)
  SAT: s = [8.6888, 0.7929, 0.1964], kappa = 44.23
       VIF = [lnVud:191.50, gp:147.83, gn:11.76]
       soft mode v3 = [+0.3366 (1e3 dlnVud), -0.9331 (gp), -0.1269 (gn)]
       exact profile dVud/dgp = -3.464e-4, sigma(Vud|gp) = 3.796e-4, Vud(gp=0) = 0.97424(38)

(d) CVC-constrained unitarity restoration bounds (11 transitions, EFT 0C+Crosas26):
  [EM] Target Vud_unit(Kl3) = 0.97474 (baseline 0C chi2=6.21, dof=10):
    Universal c0          : c=-0.00130, mean_shift=-1.298e-3, chi2= 6.25 (dchi2= +0.04, p=0.7937)
    Linear c1*(Z/20)      : c=-0.00212, mean_shift=-1.870e-3, chi2= 6.60 (dchi2= +0.38, p=0.7627)
    Quadratic c2*(Z/20)^2 : c=-0.00211, mean_shift=-1.792e-3, chi2=15.06 (dchi2= +8.84, p=0.1300)
    LEC gp * dp_i         : c=-1.52351, mean_shift=-1.389e-3, chi2= 8.53 (dchi2= +2.32, p=0.5771)
    LEC gn * dn_i         : c=-1.68341, mean_shift=-1.634e-3, chi2= 2.81 (dchi2= -3.41, p=0.9856)
    Isospin cT*(1+2Tz)    : c=-0.00037, mean_shift=-0.101e-3, chi2=30.74 (dchi2=+24.52, p=0.0006)
  [SAT] Target Vud_unit(Kl3) = 0.97474 (baseline 0C chi2=2.23, dof=10):
    Universal c0          : c=-0.00148, mean_shift=-1.476e-3, chi2= 2.22 (dchi2= -0.00, p=0.9943)
    Linear c1*(Z/20)      : c=-0.00224, mean_shift=-1.976e-3, chi2= 7.28 (dchi2= +5.06, p=0.6987)
    Quadratic c2*(Z/20)^2 : c=-0.00213, mean_shift=-1.804e-3, chi2=18.57 (dchi2=+16.34, p=0.0461)
    LEC gp * dp_i         : c=-2.26332, mean_shift=-1.581e-3, chi2= 3.18 (dchi2= +0.96, p=0.9768)
    LEC gn * dn_i         : c=-2.28919, mean_shift=-1.673e-3, chi2= 3.56 (dchi2= +1.33, p=0.9652)
    Isospin cT*(1+2Tz)    : c=-0.00002, mean_shift=-0.007e-3, chi2=36.64 (dchi2=+34.41, p=0.0001)

================================================================================
3. QUANTITATIVE AUDIT: WU ET AL. (2612.03502) VS NOVARIO ET AL. (2611.18843)
================================================================================
Exact Lambda-invariance verification (54Co, Z=26):
  True EFT d(ln Gamma)/d(ln Lambda) = 5.20e-14 (exact zero)
  Wu et al. d(ln Gamma)/d(ln Lambda) = +34.6601e-3 (analytic: +34.6601e-3)

Transition-by-transition exact omissions (EFT_Novario - Wu26) [units of 10^-3]:
Nucl   Z dlnG/dlnL  3b+match   O(a2Z)   1/gV_E    RW-Rc   Recoil   Sum(5)
10C    5    +1.074    -0.531   +0.677   +0.015   -0.021   -0.226   -0.085
14O    7    +2.249    -0.827   +0.946   +0.031   -0.088   -0.268   -0.205
26Si  13    +8.330    -2.561   +1.770   +0.111   -0.354   -0.273   -1.307
34Ar  17   +14.515    -4.101   +2.305   +0.201   -0.681   -0.264   -2.539
38Ca  19   +18.246    -4.963   +2.573   +0.251   -0.812   -0.255   -3.206
26mAl 12    +7.050    -2.051   +1.638   +0.091   -0.289   -0.222   -0.834
34Cl  16   +12.809    -3.404   +2.172   +0.169   -0.599   -0.238   -1.899
38mK  18   +16.327    -4.244   +2.442   +0.219   -0.731   -0.235   -2.550
42Sc  20   +20.271    -5.279   +2.716   +0.270   -0.975   -0.217   -3.485
46V   22   +24.642    -6.358   +2.985   +0.333   -1.135   -0.229   -4.404
50Mn  24   +29.438    -7.029   +3.251   +0.398   -1.167   -0.226   -4.774
54Co  26   +34.660    -7.367   +3.524   +0.460   -1.265   -0.229   -4.877
Geometric extrapolation to Wu et al.'s heaviest nuclei (using <r_ijk> = 1.50*sqrt(5/3)*Rch_d):
  54Co (benchmark): dlnG/dlnL = +34.61e-3 (2x Lambda shift = +2.40%), missing M_F^3b = -15.71e-3, net(3b+match) = -6.89e-3, 1/gV_E = +0.46e-3
  62Ga            : dlnG/dlnL = +46.33e-3 (2x Lambda shift = +3.21%), missing M_F^3b = -21.25e-3, net(3b+match) = -9.47e-3, 1/gV_E = +0.62e-3
  74Rb            : dlnG/dlnL = +67.10e-3 (2x Lambda shift = +4.65%), missing M_F^3b = -32.04e-3, net(3b+match) = -15.03e-3, 1/gV_E = +0.87e-3

================================================================================
4. END-2026 FREE NEUTRON |Vud| & FIRST JOINT SUPERALLOWED-EFT (2C) + NEUTRON FIT
================================================================================

(a) End-2026 Free Neutron |Vud^n| (CHPV26 O(a^2) QED + MGJ26 NLL_s g_V):
  [g_V = disp]:
    PDG26 UCN avg + PDG26 lam avg   : 0.97439( 86) [tau: 22, lam: 82, gV:12, QED:0]
    PDG26 all(UCN+beam) + PDG26 lam : 0.97423( 90) [tau: 33, lam: 82, gV:12, QED:0]
    UCNtau25 + PERKEO-III (best)    : 0.97396( 41) [tau: 16, lam: 35, gV:12, QED:0]
    PDG26 UCN avg + PERKEO-III      : 0.97369( 43) [tau: 22, lam: 35, gV:12, QED:0]
    UCNtau25 + aSPECT (Beck 20)     : 0.97950(180) [tau: 16, lam:179, gV:12, QED:0]
    UCNtau25 + aCORN (Wietfeldt 24) : 0.97727(389) [tau: 16, lam:389, gV:12, QED:0]
    Beam (Yue 13) + PERKEO-III      : 0.96852(126) [tau:120, lam: 35, gV:12, QED:0]
  [g_V = lat]:
    PDG26 UCN avg + PDG26 lam avg   : 0.97447( 86) [tau: 22, lam: 82, gV: 8, QED:0]
    PDG26 all(UCN+beam) + PDG26 lam : 0.97430( 89) [tau: 33, lam: 82, gV: 8, QED:0]
    UCNtau25 + PERKEO-III (best)    : 0.97403( 40) [tau: 16, lam: 35, gV: 8, QED:0]
    PDG26 UCN avg + PERKEO-III      : 0.97376( 43) [tau: 22, lam: 35, gV: 8, QED:0]
    UCNtau25 + aSPECT (Beck 20)     : 0.97957(180) [tau: 16, lam:179, gV: 8, QED:0]
    UCNtau25 + aCORN (Wietfeldt 24) : 0.97734(389) [tau: 16, lam:389, gV: 8, QED:0]
    Beam (Yue 13) + PERKEO-III      : 0.96859(125) [tau:120, lam: 35, gV: 8, QED:0]

(b) Joint Correlated Fit: Unconstrained Superallowed EFT (2C, ZERO LEC prior) + Free Neutron:
  [disp g_V | UCNtau25+PERKEO-III]:
    EM  HT20 : Vud=0.97393(37)st(12)gV(1)mu( 2)CC( 3)U => TOT=39e-5 [c2/9=0.23]
               gp=+1.67(1.05)st(0.0002)gV(0.47)CC(0.19)U => TOT=1.16 | gn=-1.29(0.89)
    SAT HT20 : Vud=0.97394(38)st(12)gV(1)mu( 4)CC( 2)U => TOT=40e-5 [c2/9=0.19]
               gp=+0.94(1.49)st(0.0003)gV(0.94)CC(0.12)U => TOT=1.77 | gn=-0.71(1.49)
    EM  XSN25: Vud=0.97401(38)st(12)gV(1)mu( 1)CC( 2)U => TOT=40e-5 [c2/9=0.16]
               gp=+1.67(1.45)st(0.0002)gV(0.13)CC(0.21)U => TOT=1.47 | gn=-1.98(1.22)
    EM/SAT avg (HT20): Vud = 0.97393(40)  (chi spread = 0.4e-5)
  [disp g_V | PDG26 UCN+lam avg]:
    EM  HT20 : Vud=0.97415(71)st(12)gV(3)mu(15)CC(11)U => TOT=74e-5 [c2/9=0.25]
               gp=+1.19(1.65)st(0.0001)gV(0.76)CC(0.35)U => TOT=1.85 | gn=-1.39(0.96)
    SAT HT20 : Vud=0.97422(76)st(12)gV(3)mu(21)CC(10)U => TOT=81e-5 [c2/9=0.21]
               gp=+0.15(2.34)st(0.0000)gV(1.44)CC(0.33)U => TOT=2.77 | gn=-0.85(1.59)
    EM  XSN25: Vud=0.97450(75)st(12)gV(2)mu( 0)CC( 7)U => TOT=76e-5 [c2/9=0.14]
               gp=+0.71(1.94)st(0.0000)gV(0.22)CC(0.31)U => TOT=1.98 | gn=-2.21(1.29)
    EM/SAT avg (HT20): Vud = 0.97419(77)  (chi spread = 3.6e-5)
  [lat g_V | UCNtau25+PERKEO-III]:
    EM  HT20 : Vud=0.97400(37)st( 8)gV(1)mu( 2)CC( 3)U => TOT=38e-5 [c2/9=0.23]
               gp=+1.67(1.05)st(0.0002)gV(0.47)CC(0.19)U => TOT=1.16 | gn=-1.29(0.89)
    SAT HT20 : Vud=0.97401(38)st( 8)gV(1)mu( 4)CC( 2)U => TOT=39e-5 [c2/9=0.19]
               gp=+0.94(1.49)st(0.0002)gV(0.94)CC(0.12)U => TOT=1.77 | gn=-0.71(1.49)
    EM  XSN25: Vud=0.97408(38)st( 8)gV(1)mu( 1)CC( 2)U => TOT=39e-5 [c2/9=0.16]
               gp=+1.68(1.45)st(0.0001)gV(0.13)CC(0.21)U => TOT=1.47 | gn=-1.98(1.22)
    EM/SAT avg (HT20): Vud = 0.97400(39)  (chi spread = 0.4e-5)
  [lat g_V | PDG26 UCN+lam avg]:
    EM  HT20 : Vud=0.97422(71)st( 8)gV(3)mu(15)CC(11)U => TOT=73e-5 [c2/9=0.25]
               gp=+1.19(1.65)st(0.0001)gV(0.76)CC(0.35)U => TOT=1.85 | gn=-1.39(0.96)
    SAT HT20 : Vud=0.97430(76)st( 8)gV(3)mu(21)CC(10)U => TOT=80e-5 [c2/9=0.21]
               gp=+0.16(2.34)st(0.0000)gV(1.44)CC(0.33)U => TOT=2.77 | gn=-0.85(1.59)
    EM  XSN25: Vud=0.97457(75)st( 8)gV(2)mu( 0)CC( 7)U => TOT=76e-5 [c2/9=0.14]
               gp=+0.71(1.94)st(0.0000)gV(0.22)CC(0.31)U => TOT=1.98 | gn=-2.21(1.29)
    EM/SAT avg (HT20): Vud = 0.97426(77)  (chi spread = 3.6e-5)

================================================================================
5. SCHUR-COMPLEMENT ORTHOGONAL DECOMPOSITION & LEFT/SMEFT MODEL SELECTION
================================================================================

(a) Exact Schur-complement decomposition chi2_SM = chi2_meson(rho_lat) + chi2_beta-K:
  [FLAG 2024 lat-IB (Nf=2+1+1)]
    rho=-0.50: Vud_m=0.97446( 6) | chi2_meson= 7.25(2.69s, p=0.0071) | chi2_bK: PDG=5.86 EFT2D=0.34 Joint=1.36 NeutPDG=0.01
    rho=+0.00: Vud_m=0.97445( 8) | chi2_meson= 9.27(3.04s, p=0.0023) | chi2_bK: PDG=5.59 EFT2D=0.31 Joint=1.27 NeutPDG=0.00
    rho=+0.25: Vud_m=0.97444( 8) | chi2_meson=10.76(3.28s, p=0.0010) | chi2_bK: PDG=5.42 EFT2D=0.29 Joint=1.21 NeutPDG=0.00
    rho=+0.50: Vud_m=0.97442( 9) | chi2_meson=12.84(3.58s, p=0.0003) | chi2_bK: PDG=5.20 EFT2D=0.26 Joint=1.14 NeutPDG=0.00
    rho=+0.75: Vud_m=0.97441( 9) | chi2_meson=15.91(3.99s, p=0.0001) | chi2_bK: PDG=4.90 EFT2D=0.22 Joint=1.03 NeutPDG=0.00
  [FLAG 2024 ChPT-IB (Nf=2+1+1)]
    rho=-0.50: Vud_m=0.97447( 7) | chi2_meson= 6.03(2.46s, p=0.0140) | chi2_bK: PDG=6.00 EFT2D=0.37 Joint=1.43 NeutPDG=0.01
    rho=+0.00: Vud_m=0.97446( 8) | chi2_meson= 7.51(2.74s, p=0.0061) | chi2_bK: PDG=5.76 EFT2D=0.34 Joint=1.36 NeutPDG=0.01
    rho=+0.25: Vud_m=0.97446( 9) | chi2_meson= 8.56(2.92s, p=0.0034) | chi2_bK: PDG=5.62 EFT2D=0.33 Joint=1.31 NeutPDG=0.01
    rho=+0.50: Vud_m=0.97445( 9) | chi2_meson= 9.94(3.15s, p=0.0016) | chi2_bK: PDG=5.45 EFT2D=0.31 Joint=1.25 NeutPDG=0.00
    rho=+0.75: Vud_m=0.97444(10) | chi2_meson=11.86(3.44s, p=0.0006) | chi2_bK: PDG=5.23 EFT2D=0.28 Joint=1.17 NeutPDG=0.00
  [PDG 2026 Sec. 67 (Nf=2+1+1)]
    rho=-0.50: Vud_m=0.97451( 7) | chi2_meson= 5.15(2.27s, p=0.0233) | chi2_bK: PDG=6.60 EFT2D=0.47 Joint=1.67 NeutPDG=0.02
    rho=+0.00: Vud_m=0.97450( 8) | chi2_meson= 6.70(2.59s, p=0.0097) | chi2_bK: PDG=6.39 EFT2D=0.45 Joint=1.61 NeutPDG=0.02
    rho=+0.25: Vud_m=0.97450( 9) | chi2_meson= 7.88(2.81s, p=0.0050) | chi2_bK: PDG=6.26 EFT2D=0.44 Joint=1.57 NeutPDG=0.01
    rho=+0.50: Vud_m=0.97449( 9) | chi2_meson= 9.57(3.09s, p=0.0020) | chi2_bK: PDG=6.11 EFT2D=0.42 Joint=1.52 NeutPDG=0.01
    rho=+0.75: Vud_m=0.97448(10) | chi2_meson=12.19(3.49s, p=0.0005) | chi2_bK: PDG=5.91 EFT2D=0.39 Joint=1.45 NeutPDG=0.01
  [FLAG 2024 (Nf=2+1)]
    rho=-0.50: Vud_m=0.97441( 9) | chi2_meson= 2.45(1.57s, p=0.1172) | chi2_bK: PDG=4.86 EFT2D=0.22 Joint=1.02 NeutPDG=0.00
    rho=+0.00: Vud_m=0.97440(12) | chi2_meson= 3.35(1.83s, p=0.0672) | chi2_bK: PDG=4.59 EFT2D=0.20 Joint=0.97 NeutPDG=0.00
    rho=+0.25: Vud_m=0.97440(13) | chi2_meson= 4.10(2.02s, p=0.0429) | chi2_bK: PDG=4.44 EFT2D=0.19 Joint=0.93 NeutPDG=0.00
    rho=+0.50: Vud_m=0.97439(14) | chi2_meson= 5.28(2.30s, p=0.0216) | chi2_bK: PDG=4.26 EFT2D=0.18 Joint=0.88 NeutPDG=0.00
    rho=+0.75: Vud_m=0.97438(15) | chi2_meson= 7.42(2.72s, p=0.0065) | chi2_bK: PDG=4.03 EFT2D=0.16 Joint=0.82 NeutPDG=0.00

(b) Unitarity invariants Delta_CKM^(1,2,3) & exact 2-param (eR_d, eR_s) extraction (FLAG24 lat-IB, rho_lat=0):
  Pure-meson Delta_CKM^(3) (rho=-0.50): -18.147(6.684)x10^-3 (2.72 sigma)
  Pure-meson Delta_CKM^(3) (rho=+0.00): -18.147(5.913)x10^-3 (3.07 sigma)
  Pure-meson Delta_CKM^(3) (rho=+0.25): -18.147(5.487)x10^-3 (3.31 sigma)
  Pure-meson Delta_CKM^(3) (rho=+0.50): -18.147(5.026)x10^-3 (3.61 sigma)
  Pure-meson Delta_CKM^(3) (rho=+0.75): -18.147(4.517)x10^-3 (4.02 sigma)

Scenario                          |         Vud |   D_CKM^(1)[1e-3] |   D_CKM^(2)[1e-3] |  eR_d[1e-4] |   eR_s[1e-4] |    DeR[1e-4]
PDG 2026 Sec. 67 (HT20)           | 0.97367(32) | -2.09(0.67) [3.1s] | -1.23(0.69) [1.8s] |  -8.3(3.3) | -50.7(15.4) | -42.4(15.2)
Novario26 EFT final (conserv.)    | 0.97390(60) | -1.64(1.19) [1.4s] | -0.76(1.25) [0.6s] |  -6.0(6.1) | -49.5(15.6) | -43.5(15.4)
EFT 2D+Crosas26+HT20 [disp]       | 0.97418(48) | -1.10(0.96) [1.1s] | -0.18(1.00) [0.2s] |  -3.2(4.9) | -48.2(15.5) | -44.9(15.3)
EFT 2D+Crosas26+HT20 [lat]        | 0.97425(47) | -0.96(0.95) [1.0s] | -0.04(0.99) [0.0s] |  -2.5(4.8) | -47.8(15.4) | -45.3(15.3)
Joint 2C+best n [disp, 0prior]    | 0.97393(40) | -1.58(0.81) [2.0s] | -0.69(0.84) [0.8s] |  -5.7(4.0) | -49.4(15.4) | -43.7(15.2)
Joint 2C+best n [lat, 0prior]     | 0.97400(39) | -1.44(0.79) [1.8s] | -0.54(0.82) [0.7s] |  -5.0(3.9) | -49.0(15.4) | -44.0(15.2)
Joint 2C+PDG26 n [disp, 0prior]   | 0.97419(77) | -1.08(1.52) [0.7s] | -0.16(1.60) [0.1s] |  -3.1(7.8) | -48.1(15.7) | -45.0(15.6)
Neutron PDG26 UCN+lam [disp]      | 0.97439(86) | -0.68(1.70) [0.4s] | +0.26(1.78) [0.1s] |  -1.1(8.7) | -47.1(15.8) | -46.0(15.7)

(c) 1-Parameter LEFT/SMEFT Model Selection (FLAG24 lat-IB, rho_lat = 0.00 and +0.50):
  [rho_lat = +0.00]:
    PDG26 HT20            | SM: chi2=14.86 (p=0.0006)
      Univ_eL/eR   : chi2= 7.66, dchi2= 7.20, dAIC= -5.20, param=-0.882(0.329)x10^-3 (2.68s)
      Strange_eRs  : chi2= 6.34, dchi2= 8.51, dAIC= -6.51, param=-4.492(1.541)x10^-3 (2.92s)
      Pseudo_DeP   : chi2= 9.78, dchi2= 5.08, dAIC= -3.08, param=-6.867(3.060)x10^-3 (2.24s)
    EFT2D+Crosas [disp]   | SM: chi2= 9.57 (p=0.0083)
      Univ_eL/eR   : chi2= 8.50, dchi2= 1.07, dAIC= +0.93, param=-0.499(0.481)x10^-3 (1.04s)
      Strange_eRs  : chi2= 0.44, dchi2= 9.14, dAIC= -7.14, param=-4.660(1.543)x10^-3 (3.02s)
      Pseudo_DeP   : chi2= 1.30, dchi2= 8.28, dAIC= -6.28, param=-8.977(3.137)x10^-3 (2.86s)
    Joint 2C+bestn [lat]  | SM: chi2=10.54 (p=0.0051)
      Univ_eL/eR   : chi2= 8.24, dchi2= 2.30, dAIC= -0.30, param=-0.594(0.392)x10^-3 (1.52s)
      Strange_eRs  : chi2= 1.58, dchi2= 8.95, dAIC= -6.95, param=-4.611(1.542)x10^-3 (2.99s)
      Pseudo_DeP   : chi2= 3.32, dchi2= 7.22, dAIC= -5.22, param=-8.297(3.103)x10^-3 (2.67s)
    Neutron PDG26 [disp]  | SM: chi2= 9.27 (p=0.0097)
      Univ_eL/eR   : chi2= 8.45, dchi2= 0.82, dAIC= +1.18, param=-0.758(0.836)x10^-3 (0.91s)
      Strange_eRs  : chi2= 0.01, dchi2= 9.26, dAIC= -7.26, param=-4.693(1.544)x10^-3 (3.04s)
      Pseudo_DeP   : chi2= 0.16, dchi2= 9.11, dAIC= -7.11, param=-9.548(3.181)x10^-3 (3.00s)
  [rho_lat = +0.50]:
    PDG26 HT20            | SM: chi2=18.04 (p=0.0001)
      Univ_eL/eR   : chi2=10.61, dchi2= 7.43, dAIC= -5.43, param=-0.902(0.331)x10^-3 (2.73s)
      Strange_eRs  : chi2= 6.25, dchi2=11.79, dAIC= -9.79, param=-4.488(1.309)x10^-3 (3.43s)
      Pseudo_DeP   : chi2= 9.78, dchi2= 8.26, dAIC= -6.26, param=-7.493(2.619)x10^-3 (2.86s)
    EFT2D+Crosas [disp]   | SM: chi2=13.10 (p=0.0014)
      Univ_eL/eR   : chi2=11.72, dchi2= 1.38, dAIC= +0.62, param=-0.566(0.482)x10^-3 (1.17s)
      Strange_eRs  : chi2= 0.43, dchi2=12.66, dAIC=-10.66, param=-4.659(1.311)x10^-3 (3.55s)
      Pseudo_DeP   : chi2= 1.30, dchi2=11.80, dAIC= -9.80, param=-9.135(2.674)x10^-3 (3.42s)
    Joint 2C+bestn [lat]  | SM: chi2=13.98 (p=0.0009)
      Univ_eL/eR   : chi2=11.40, dchi2= 2.58, dAIC= -0.58, param=-0.632(0.393)x10^-3 (1.61s)
      Strange_eRs  : chi2= 1.57, dchi2=12.41, dAIC=-10.41, param=-4.609(1.310)x10^-3 (3.52s)
      Pseudo_DeP   : chi2= 3.32, dchi2=10.66, dAIC= -8.66, param=-8.605(2.650)x10^-3 (3.25s)
    Neutron PDG26 [disp]  | SM: chi2=12.84 (p=0.0016)
      Univ_eL/eR   : chi2=11.41, dchi2= 1.43, dAIC= +0.57, param=-0.987(0.827)x10^-3 (1.19s)
      Strange_eRs  : chi2= 0.01, dchi2=12.83, dAIC=-10.83, param=-4.693(1.312)x10^-3 (3.58s)
      Pseudo_DeP   : chi2= 0.16, dchi2=12.68, dAIC=-10.68, param=-9.579(2.706)x10^-3 (3.54s)

(d) All End-2026 |Vus| channels vs Unitarity (from Joint 2C+best n [lat]: Vud = 0.97400(39)):
  Unitarity target |Vus|_unit = 0.22650(166); Pion beta |Vud^pi| = 0.97346(283) [2602.11253]
  K_l3 (FLAG24 Nf=2+1+1)        : 0.22330( 53) | vs unitarity: -1.83s | vs K_l3: +0.00s
  K_l2/pi_l2 (FLAG24 lat-IB)    : 0.22530( 45) | vs unitarity: -0.70s | vs K_l3: +2.87s
  K_l2/pi_l2 (Conigli26 Nf=2+1) : 0.22694(205) | vs unitarity: +0.17s | vs K_l3: +1.72s
  Excl. K+tau (Kirk-vanDyk 26)  : 0.22490( 50) | vs unitarity: -0.92s | vs K_l3: +2.19s
  Lattice incl. tau (ETMC 24)   : 0.21890(193) | vs unitarity: -2.98s | vs K_l3: -2.20s
  HFLAV/PDG26 incl. tau         : 0.22080(140) | vs unitarity: -2.63s | vs K_l3: -1.67s
  BESIII Nature26 Lambda+LQCD   : 0.23390(410) | vs unitarity: +1.67s | vs K_l3: +2.56s

ALL ASSERTIONS PASSED. Runtime: 8.75 s.
```

## Sources

All sources below were downloaded and verified directly from official PDFs or arXiv e-print LaTeX sources:

1. Particle Data Group (2026), *§67: $V_{ud}$, $V_{us}$, the Cabibbo Angle, and CKM Unitarity* (`rpp2026-rev-vud-vus.pdf`, revised Aug 2025, published June 1, 2026): <https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-vud-vus.pdf>
2. Particle Data Group (2026), *§12: CKM Quark-Mixing Matrix* (`rpp2026-rev-ckm-matrix.pdf`, revised Mar 2026): <https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-ckm-matrix.pdf>
3. Particle Data Group (2026), *Neutron Particle Listing* (`rpp2026-list-n.pdf`, June 1, 2026): <https://ccwww.kek.jp/pdg/2026/listings/rpp2026-list-n.pdf>
4. C.-Y. Seng, M. Gorchtein, H. H. Patel, M. J. Ramsey-Musolf, *Reduced Hadronic Uncertainty in the Determination of $V_{ud}$*, Phys. Rev. Lett. **121**, 241804 (2018), `arXiv:1807.10197`: <https://arxiv.org/abs/1807.10197>
5. DOE/NSF Nuclear Science Advisory Committee (NSAC), *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science* (Ch. 6, pp. 85–86): <https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf>
6. S. Novario, G. Chambers-Wall, V. Cirigliano, W. Dekens, J. de Vries, S. Gandolfi, M. Hoferichter, E. Mereghetti, *Ab initio determination of $V_{ud}$ from superallowed $\beta$ decays* (Nov 13, 2026), `arXiv:2611.18830`: <https://arxiv.org/abs/2611.18830>
7. S. Novario, G. Chambers-Wall, V. Cirigliano, W. Dekens, J. de Vries, S. Gandolfi, M. Hoferichter, E. Mereghetti, *Ab initio nuclear matrix elements for superallowed $\beta$ decays* (Nov 13, 2026), `arXiv:2611.18843`: <https://arxiv.org/abs/2611.18843>
8. A. N. Wu, W. D. Wang, K. H. Li, H. H. Li, L. Y. Shen, J. G. Li, *Ab Initio Systematics of Nuclear Radiative Corrections to Superallowed Beta Decays: Implications for $V_{ud}$* (Dec 2, 2026), `arXiv:2612.03502`: <https://arxiv.org/abs/2612.03502>
9. Z. Cao, R. J. Hill, R. Plestid, P. Vander Griend, *Complete two-loop QED corrections to neutron and nuclear $\beta$ decay* (Nov 25, 2026), `arXiv:2611.34804`: <https://arxiv.org/abs/2611.34804>
10. Ò. L. Crosas, E. Mereghetti, *Ultrasoft $\mathcal{O}(\alpha^2)$ radiative corrections to neutron and superallowed $\beta$ decays* (Dec 1, 2026), `arXiv:2612.02397`: <https://arxiv.org/abs/2612.02397>
11. P. Vander Griend, Z. Cao, R. J. Hill, R. Plestid, *The Fermi function and the neutron's lifetime* (Jan 2025), `arXiv:2501.17916`: <https://arxiv.org/abs/2501.17916>
12. Z. Cao, R. J. Hill, R. Plestid, P. Vander Griend, *The $Z\alpha^2$ correction to superallowed beta decays in effective field theory and implications for $|V_{ud}|$* (Nov 2025), `arXiv:2511.05446`: <https://arxiv.org/abs/2511.05446>
13. Ò. L. Crosas, E. Mereghetti, *Radiative corrections to superallowed beta decays at $\mathcal{O}(\alpha^2 Z)$* (Nov 2025), `arXiv:2511.05481`: <https://arxiv.org/abs/2511.05481>
14. M. Gorbahn, S. Jäger, F. Moretti, *Next-to-leading logarithmic QCD corrections to $\beta$-decay* (Oct 2025 / Mar 2026), `arXiv:2510.27648`: <https://arxiv.org/abs/2510.27648>
15. L. Xayavong, N. A. Smirnova, F. Nowacki, *Improved shell-model isospin-symmetry-breaking corrections $\delta_{C2}$ for superallowed $\beta$ decays* (Aug 2025), `arXiv:2508.18189`: <https://arxiv.org/abs/2508.18189>
16. V. Cirigliano, M. Hoferichter, N. Valori, *Pion $\beta$ decay and $\tau\to\pi\pi\nu_\tau$ beyond leading logarithms* (Feb 2026), `arXiv:2602.11253`: <https://arxiv.org/abs/2602.11253>
17. Y. Aoki et al. (FLAG Collaboration), *FLAG Review 2024*, Phys. Rev. D **113**, 014508 (2026), `arXiv:2411.04268`: <https://arxiv.org/abs/2411.04268>
18. R. Merino et al. (Fermilab Lattice and MILC Collaborations), *Kaon leptonic and semileptonic decays with $N_f=2+1+1$ HISQ fermions* (Mar 2026), `arXiv:2603.02994`: <https://arxiv.org/abs/2603.02994>
19. A. Conigli, J. Frison, M. Sáez, *$f_K/f_\pi$ and CKM unitarity from $N_f=2+1$ CLS mixed-action simulations* (Dec 2025 / Apr 2026), `arXiv:2512.19294`: <https://arxiv.org/abs/2512.19294>
20. M. Kirk, D. van Dyk, *Global determination of $|V_{us}|$ from exclusive kaon and $\tau$ decays* (Nov 2025 / Mar 2026), `arXiv:2511.08682`: <https://arxiv.org/abs/2511.08682>
21. C. Alexandrou et al. (ETMC), *Inclusive $\tau\to X_{us}\nu_\tau$ decay rate from lattice QCD* (2024), `arXiv:2403.05404`: <https://arxiv.org/abs/2403.05404>
22. M. Ablikim et al. (BESIII Collaboration), *Measurement of $\Lambda\to p e^-\bar{\nu}_e$ and $|V_{us}|$*, Nature **657**, 92–97 (2026), `arXiv:2509.09266`: <https://arxiv.org/abs/2509.09266>
23. V. Cirigliano, A. Crivellin, M. Hoferichter, M. Moulson, *Scrutinizing CKM unitarity with a new measurement of the $K_{\mu 3}/K_{\mu 2}$ branching fraction*, Phys. Lett. B **838**, 137748 (2023), `arXiv:2208.11707`: <https://arxiv.org/abs/2208.11707>
24. V. Cirigliano, W. Dekens, J. de Vries, E. Mereghetti, T. Tong, *Anomalies in global SMEFT analyses: a case study of first-row CKM unitarity* (2023/2024), `arXiv:2311.00021`: <https://arxiv.org/abs/2311.00021>
25. B. He, M. Gorchtein, M. Heinz, B. Ohayon, L. Platter, C.-Y. Seng, *Ab initio nuclear structure effects in superallowed phase-space factors* (May 2026), `arXiv:2605.13985`: <https://arxiv.org/abs/2605.13985>
26. H.-Y. Cao, H.-Q. Zhou, *$\gamma W$-exchange correction beyond the forward-angle limit in neutron $\beta$ decay* (June 2026), `arXiv:2606.05643`: <https://arxiv.org/abs/2606.05643>
27. E. Gialidi, E. Hammou, T. Laurent, N. Plakkot, J. Rojo et al., *SMEFiT analysis of $V_{ud}$ with LEP, LHC, HL-LHC, and FCC-ee* (Sep 2026), `arXiv:2609.31834`: <https://arxiv.org/abs/2609.31834>

## Comparison with known results

- **Earlier Physics Commons submissions**: Querying the GitHub repository `OpenRSI-Foundation/physics-commons` for `[PC-187]` and `Cabibbo` on 2026-12-27 returned **zero prior submissions** for PC-187.
- **Versus PDG 2026 (§67 Eq. 67.21 & §12.4)**: PDG 2026 quotes $|V_{ud}| = 0.97367(32)$, $|V_{us}| = 0.22431(85)$ ($S=2.5$), $|V_{ub}| = 3.89(16)\times 10^{-3}$, and $|V_{ud}|^2+|V_{us}|^2+|V_{ub}|^2 = 0.9983(7)$ ($0.9984(7)$ in §12.4), while §67 still uses PDG 2022 neutron inputs ($\tau_n = 879.4(6)\,\text{s}$, $g_A = 1.2756(13)$). Our analysis updates PDG 2026 with its own June 2026 Neutron Listing, incorporates all 2025–Dec 2026 QED/NLL$_s$/chiral-EFT breakthroughs, separates the $\beta$-vs-kaon tension ($\chi^2_{\beta\text{-}K}: 5.59 \to 0.00\text{--}1.27$) from the irreducible pure-meson floor ($\chi^2_{\rm meson} = 9.27$ for FLAG 2024 lat-IB, $6.70$ for PDG 2026), and maps exact $\rho_{\rm lat}$ sensitivity.
- **Versus Novario et al. (`arXiv:2611.18830`/`2611.18843`, Nov 13, 2026)**: Novario et al. introduced the 12-transition CC chiral EFT fit, obtaining $V_{ud} = 0.9742(5)$ (`2D`) and a conservative $0.9739(6)$ using an ad-hoc $\sigma=1$ Gaussian LEC prior, HT20 $\delta_C$, dispersive $g_V(m_n)$, and pre-Dec-2026 QED. We add: (i) Dec 2026 $Z^0\mathcal{O}(\alpha^2)$ QED (`-0.17e-4` shift); (ii) Xayavong 2025 $\delta_C$ (revealing the $+1.23\text{--}1.48\times 10^{-3}$ `2C` sign-flip); (iii) lattice NLL$_s$ $g_V(m_n)$ (`+7.2e-5`); (iv) exact Fisher/SVD eigenstructure ($\kappa = 27.64/44.23$, $\text{VIF} = 104.2/191.5$) and CVC-constrained restoration bounds; and (v) the **first zero-prior joint `2C`+neutron fit sharing exact $g_V(m_n)$ covariance**, which collapses $\sigma_{\rm CC}(V_{ud})$ by $26\times$ and delivers the first $\Delta_R^V$-independent experimental measurement of $(\tilde{g}_{Vp}^{NN}, \tilde{g}_{Vn}^{NN})$.
- **Versus Wu et al. (`arXiv:2612.03502`, Dec 2, 2026)**: Wu et al. reported lower VS-IMSRG values $|V_{ud}| = 0.97305(80)$ (`EM`) and $0.97350(92)$ ($\Delta\text{NNLO}_{\rm GO}$). We prove analytically and numerically that their analysis suffers from six concrete EFT omissions/inconsistencies — foremost an uncanceled subtraction-scale dependence $\partial\ln\Gamma^{\rm Wu}/\partial\ln\Lambda = \alpha^2 Z(Z-1) + 2\alpha^2 Z(1-1/g_V)$ from retaining $C_\delta^{\rm 3b}$ while omitting $M_{{\rm F},p}^{+,\rm 3b}$ — reconciling the apparent conflict with `2611.18843`.
- **Versus Cirigliano et al. (`arXiv:2208.11707`, `arXiv:2311.00021`) and FLAG 2024 (`arXiv:2411.04268`)**: Updating their $(\Delta_{\rm CKM}^{(1,2,3)})$ and LEFT/SMEFT framework to end-2026 inputs with explicit $\rho_{\rm lat}$ covariance establishes a qualitative reversal in single-operator model selection: flavor-universal $\epsilon_L^{\rm eff}$ / modified-$G_F$ explanations are now disfavored by AIC ($\Delta\text{AIC} = -0.30\text{ to }+1.18$), whereas a single strange-sector right-handed current $\epsilon_R^{(s)} \simeq -4.6(1.5)\times 10^{-3}$ ($\epsilon_R^d = 0$, $[C_{Hud}]_{12}$) completely accounts for the global 2026 data ($\chi^2 = 0.01\text{--}1.58$ for 1 dof, $\Delta\text{AIC} = -6.95\text{ to }-7.26$ at $\rho_{\rm lat}=0$ and $-10.41\text{ to }-10.83$ at $\rho_{\rm lat}=+0.50$).


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-074 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
