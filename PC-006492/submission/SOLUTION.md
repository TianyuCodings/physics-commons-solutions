## Result

Within the $\xi$-index scaling interacting dark energy model ($\rho_X / \rho_m = \kappa a^\xi$), consistently modeled early- and late-Universe probes **do not** distinguish the interaction parameter $\xi + 3w_X$ from zero ($0.09\sigma$–$1.42\sigma$ across all datasets, with $0$ inside every $95\%$ credible interval) and do **not** support the negative dark-sector coupling ($\xi + 3w_X < 0$, dark energy $\to$ matter) reported in Kandel et al. (2026; `arXiv:2607.12283`, $-0.035 \pm 0.023$ for Union3). Specifically, we establish three quantitative conclusions:

1. **Reconciliation and controlled ablation of Kandel et al. (`2607.12283`) via the `SimpleMC` pipeline (early–late density mismatch):**
   - In the $\xi$-index model with $\xi > 0$, the coupled matter density at recombination ($z_* \approx 1090$) obeys $\rho_m(a) = \rho_m^{\mathrm{early}} a^{-3} [1 + \mathcal{O}(\kappa a^\xi)]$ with $\rho_m^{\mathrm{early}} = \rho_{m0}(1+\kappa)^{(\xi+3w_X)/\xi}$ (at $\xi = 3.9, \Omega_{m0} = 0.13$, $|a_*^3 \rho_m(a_*)/\rho_m^{\mathrm{early}} - 1| = 4.61\times 10^{-12}$). Consequently, pre-recombination observables — the early-Universe CMB densities $(\omega_b^{\mathrm{early}}, \omega_{bc}^{\mathrm{early}})$, angular acoustic scale $\theta_*$, and sound horizons $r_s(z_*), r_d$ — depend on $\omega_m^{\mathrm{early}}$, not on present-day $\omega_{m0}$.
   - Auditing the public `SimpleMC` codebase cited by `2607.12283` (`ja-vazquez/SimpleMC`) reconciles `2607.12283` Table 2 across both DESI DR1 and DESI DR2 (for both $\Lambda$CDM and $\xi$IDE) through four concrete default `SimpleMC` behaviors (Suite A0): (i) `SimpleMC`'s `PLK18` compressed CMB likelihood (`SimpleCMBLikelihood.py`, `LCDMCosmology.CMBSimpleVec()`) and `rd_Brieden_approx` (`cosmoApprox.py`) evaluate $\omega_{cb}$ and $r_d$ at present-day `Ocb*h^2` rather than $\omega_{cb}^{\mathrm{early}}$; (ii) `DESIBAOLikelihood.py` line 36 adds a constant variance `cov += 3**2` to the DESI BAO covariance matrix, broadening $\Lambda$CDM and $\xi$IDE error bars to match Table 2; (iii) omitting radiation from the $\xi$IDE Hubble function as written in Eq. (151) of `2607.12283` shifts $\xi + 3w_X$ upward by $+0.032$ relative to a radiation-included $\xi$IDE model; and (iv) `SimpleMC`'s `DriverMC.py` / `PostProcessing.py` report `maxlike = -\max\ln\mathcal{L} = \frac{1}{2}\chi^2_{\mathrm{MAP}}$. Suite A0 reproduces `2607.12283` Table 2 across all four DESI DR2 combinations:
     - No SNe: $\xi + 3w_X = -0.020 \pm 0.024$ (MAP $-0.023$, $\Delta(-\max\ln\mathcal{L}) = -2.81$) vs published $-0.022 \pm 0.024$ ($-2.83$);
     - Pantheon+: $-0.031 \pm 0.022$ (MAP $-0.030$, $-3.85$) vs $-0.029 \pm 0.022$ ($-3.77$);
     - DES-Dovekie: $-0.032 \pm 0.023$ (MAP $-0.031$, $-4.27$) vs $-0.031 \pm 0.023$ ($-4.14$);
     - Union3: $-0.033 \pm 0.023$ (MAP $-0.035$, $-4.25$, $\xi = 2.76 \pm 0.11$, $w_X = -0.931 \pm 0.033$) vs $-0.035 \pm 0.023$ ($-4.26$, $\xi = 2.76 \pm 0.11$, $w_X = -0.932 \pm 0.034$);
     as well as DESI DR1 No-SN ($-0.007 \pm 0.034$, $-1.20$ vs $-0.006 \pm 0.032$, $-1.21$) and DR1 Union3 ($-0.033 \pm 0.031$, $-2.19$ vs $-0.031 \pm 0.031$, $-2.19$).
   - **Controlled ablation (Suite A1):** Running this identical reproduced `SimpleMC` setup (`PLK18`, `DESIBAOLikelihood` `cov += 3**2`, `HD23`, no radiation in $\xi$IDE, and `2607.12283`'s Table 1 prior box) while changing **only** the $\omega_{cb}$ and $r_d$ inputs from present-day $\omega_{cb,0}$ to early-Universe $\omega_{cb}^{\mathrm{early}}$ immediately flips $\xi + 3w_X$ from negative to positive across all four DESI DR2 datasets and improves the fit in every case: $+1.03 \pm 0.54$ (MAP $+1.79$, $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}} = -0.58$, No SNe), $+1.04 \pm 0.56$ (MAP $+1.31$, $-0.77$, Pantheon+), $+1.07 \pm 0.49$ (MAP $+1.60$, $-2.04$, DES-Dovekie), and $+1.36 \pm 0.42$ (MAP $+1.95$, $-3.55$, Union3).
   - **Super-Hubble stability clarification:** Analyzing the $2\times 2$ super-Hubble linear perturbation system of Gavela et al. (`0901.1611`) in the $a \to 0$ limit shows that for geodesic CDM ($Q^\mu_c = Q_t u^\mu_c$, $\hat c_{sX}^2 = 1$, $w_X < -2/3$) linear growing modes begin only at doom factor $\mathbf{d}_0 > 2/3$ in radiation domination and $\mathbf{d}_0 > 1/2$ in matter domination (with Gavela et al.'s strong-coupling runaway at $\mathbf{d}_0 > 1$). Consequently, the published central fits of both `2607.12283` ($\mathbf{d}_0 = +0.172$) and Zhang, Xu & Chen (2026; `2512.07281`, $\mathbf{d}_0 = +0.394$) are **linearly stable** on super-Hubble scales (not unstable), and $81.7\%$–$88.4\%$ of `2607.12283`'s reproduced DR2 SN-combined posterior lies in the weakly positive linearly stable band $0 < \mathbf{d}_0 < 1/2$ (only $0.9\%$–$3.0\%$ exceeds $\mathbf{d}_0 > 1$).
   - **Scope regarding `2512.07281`:** Within our 4-number compressed early-Universe CMB $(\theta_*, \omega_b^{\mathrm{early}}, \omega_{bc}^{\mathrm{early}})$ + scalar ACT DR6 lensing amplitude $A_{\mathrm{lens}}$ likelihood, the 5-parameter $\xi$-index model exhibits a 1D background/amplitude degeneracy valley ($\chi^2 \le 0.13$ across $\xi + 3w_X \in [-1.0, +1.5]$). Because `2512.07281` uses the full Planck 2018 TT/TE/EE + Planck PR4/ACT DR6 lensing power spectra in `CAMB` (whose internal coupling implementation is not published and which include late-time ISW, scale-dependent $C_L^{\phi\phi}$ shape, and full perturbation dynamics beyond a 4-number compression), testing their CMB+lensing bound ($\xi + 3w_X = -0.004 \pm 0.014$) requires a coupled Boltzmann code and full Planck likelihood outside the scope of this work.

2. **Consistent early+late background probes alone flip the sign to strongly positive ($\xi + 3w_X > 0$, matter $\to$ dark energy, $2.59\sigma$–$3.58\sigma$):**
   - We prove algebraically that relative to the CMB-anchored early-Universe matter density $\rho_m^{\mathrm{early}} a^{-3}$, the effective uncoupled dark-energy equation of state $w_{\mathrm{eff}}(z)$ satisfies $\mathrm{sign}(dw_{\mathrm{eff}}/dz) = -\mathrm{sign}(\xi + 3w_X)$ for all $\xi > 0, w_X < 0, \kappa > 0$. Thus, mimicking the DESI DR2 + SN preference for $w_a^{\mathrm{eff}} < 0$ (phantom at high $z$, quintessence at low $z$) requires $\xi + 3w_X > 0$ ($Q_a < 0$, matter $\to$ dark energy), placing all consistent background-only fits in the *a priori* stable ($\mathbf{d}_0 < 0$), positive-density, Big-Rip-free quintessence quadrant ($w_X > -1, \xi + 3w_X > 0$).
   - Modeling `CamSpec` CMB $(\theta_*, \omega_b^{\mathrm{early}}, \omega_{bc}^{\mathrm{early}})$, standard DESI DR2 BAO covariance, CC, and $r_s(z_*), r_d$ consistently at $\omega_{bc}^{\mathrm{early}}$ with radiation included (Suite B) flips $\xi + 3w_X$ positive across all four DESI DR2 + CC combinations in both the baryon-conserving CDM-coupling formulation (Formulation II) and the total-matter coupling formulation (Formulation I):
     - No SNe: $+3.11 \pm 0.43$ (CDM, MAP $+3.29$, $2.59\sigma$ vs $w$CDM) / $+3.07 \pm 0.35$ (Total, $2.60\sigma$);
     - Pantheon+: $+1.52 \pm 0.53$ (CDM, MAP $+1.73$, $2.66\sigma$, $\Delta\chi^2_{\Lambda\mathrm{CDM}} = -7.89$) / $+1.55 \pm 0.46$ (Total, $2.63\sigma$);
     - DES-Dovekie: $+1.75 \pm 0.45$ (CDM, MAP $+1.93$, $3.01\sigma$, $\Delta\chi^2_{\Lambda\mathrm{CDM}} = -10.64$) / $+1.73 \pm 0.49$ (Total, $3.01\sigma$);
     - Union3: $+2.56 \pm 0.45$ (CDM, MAP $+2.80$, $3.58\sigma$, $\Delta\chi^2_{\Lambda\mathrm{CDM}} = -13.58$, $\ln\mathcal{B}_{\Lambda/\xi} = -0.92$) / $+2.67 \pm 0.35$ (Total, $3.58\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = -0.80$).
   - However, this background optimum depletes present-day matter to $\Omega_{m0} = 0.039$–$0.159$, predicting a $10\%$–$20\%$ suppression of CMB lensing ($A_{\mathrm{lens}} = 0.80$–$0.90$ overall; $0.83$–$0.90$ with SNe, vs ACT DR6 $1.013 \pm 0.023$) and an elevated cosmic baryon fraction ($h^{3/2}\Omega_b/\Omega_m = 0.18$–$0.35$ overall; $0.18$–$0.29$ with SNe, vs Mantz et al. 2022 $0.096 \pm 0.013$).

3. **Full consistently modeled early+late probes (adding CMB lensing, RSD $f\sigma_8$, and cluster baryon fraction $f_b$) do NOT distinguish $\xi + 3w_X$ from zero ($0.09\sigma$–$1.42\sigma$), with Bayesian evidence strongly favoring $\Lambda$CDM and uncoupled $w_0w_a$CDM:**
   - Combining consistent `CamSpec` CMB + DESI DR2 BAO + CC + SNe with ACT DR6 CMB lensing and 7-point SDSS/eBOSS+6dFGS RSD $f\sigma_8$ (with consistent coupled linear perturbation growth) collapses the interaction significance across every dataset and both coupling formulations (Suite C):
     - **Union3:** $\xi + 3w_X = +0.58 \pm 0.57$ (95% CI $[-0.72, +1.64]$, $1.23\sigma$ vs $w$CDM, $\ln\mathcal{B}_{\Lambda/\xi} = +4.18$) for CDM coupling; $+0.49 \pm 0.43$ ($[-0.33, +1.35]$, $1.09\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.32$) for total-matter coupling; and $+0.26 \pm 0.33$ ($[-0.41, +0.81]$, $1.10\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.84$) when Mantz et al. cluster $f_b$ is added to CDM coupling.
     - **DES-Dovekie:** $+0.63 \pm 0.47$ ($[-0.42, +1.47]$, $1.42\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.18$) CDM; $+0.58 \pm 0.47$ ($[-0.37, +1.46]$, $1.29\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.13$) Total; $+0.30 \pm 0.33$ ($[-0.46, +0.87]$, $1.25\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.72$) CDM+$f_b$.
     - **Pantheon+:** $+0.53 \pm 0.50$ ($[-0.43, +1.58]$, $1.19\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.46$) CDM; $+0.42 \pm 0.42$ ($[-0.35, +1.19]$, $1.06\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +4.44$) Total; $+0.28 \pm 0.29$ ($[-0.30, +0.81]$, $1.10\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +5.01$) CDM+$f_b$.
     - **No SNe:** $-0.10 \pm 0.55$ (MAP $+0.13$, $w_X = -1.072 \pm 0.131$, $P(>0) = 0.454$, $0.18\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +3.47$) CDM; $+0.15 \pm 0.59$ (MAP $+0.07$, $w_X = -1.029 \pm 0.132$, $P(>0) = 0.589$, $0.09\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +3.37$) Total; $+0.05 \pm 0.40$ (MAP $+0.15$, $w_X = -1.036 \pm 0.101$, $P(>0) = 0.564$, $0.38\sigma$, $\ln\mathcal{B}_{\Lambda/\xi} = +3.86$) CDM+$f_b$.
   - Crucially, while uncoupled $w_0w_a$CDM improves further upon adding lensing+RSD+$f_b$ ($\Delta\chi^2_{\Lambda\mathrm{CDM}} = -9.26$ Pantheon+, $-12.47$ DES-Dovekie, $-15.00$ Union3), the $\xi$-index model loses to $w_0w_a$CDM by $\Delta\chi^2 = +6.39$ to $+14.33$ ($\ln\mathcal{B}_{w_0w_a/\xi} = +3.39$ to $+7.12$) at the same 5-parameter dimensionality because matter depletion suppresses $A_{\mathrm{lens}}$ in the opposite direction to ACT DR6/Planck PR4 lensing.
   - **Sign and quadrant distinction between SN-combined and No-SN fits:** When SNe Ia are included (Pantheon+, DES-Dovekie, Union3), all nine Suite C posteriors (and all seven lensing-included Suite D variations, $\le 1.65\sigma$) have posterior means and MAPs in the quintessence positive-coupling quadrant ($w_X > -1$, $\xi + 3w_X > 0$, $\mathbf{d}_0 < 0$; $P(>0) = 0.779$–$0.912$, $P(\mathbf{d}_0 < 0) = 0.923$–$0.975$), and on the Union3 1D profile likelihood negative coupling ($\xi + 3w_X < 0$) increases $\chi^2$ relative to $\xi + 3w_X = 0$. In contrast, **without SNe**, all three Suite C fits sit on the phantom side ($w_X < -1$) near $\xi + 3w_X = 0$: the multi-probe 1D profile likelihood is flat across $[-0.3, +0.4]$ ($\Delta\chi^2 \le 0.26$), CDM `+L+RSD7` has a slightly negative posterior mean ($\xi + 3w_X = -0.095$, $P(>0) = 0.454$, phantom $\mathbf{d}_0 < 0$), Total `+L+RSD7` ($w_X = -1.029, \xi+3w_X = +0.147$, mean $\mathbf{d}_0 = +1.69$) and CDM `+L+R7+fb` ($w_X = -1.036, \xi+3w_X = +0.045$, mean $\mathbf{d}_0 = +0.41$) have posterior means in the $w_X < -1, \xi + 3w_X > 0$ ($\mathbf{d}_0 > 0$) quadrant, and negative values of $\xi + 3w_X$ are not disfavored without SNe.

## Claim

improvement of the published record

## Which open part

This addresses the core open question posed in PC-006492: *whether consistently modeled early- and late-Universe probes distinguish $\xi + 3w_X$ from zero within the $\xi$-index scaling interacting dark energy model, and if so, which sign is supported.*

Specifically, it reconciles and ablates Kandel et al. (`2607.12283`, EPJC 2026 — the paper restating PC-006492 as open) using the public `SimpleMC` pipeline, demonstrating via controlled ablation that changing only the $\omega_{cb}$ and $r_d$ inputs from present-day to early-Universe values flips their negative coupling to strongly positive across all four DESI DR2 combinations; proves algebraically the effective-EoS sign-flip theorem explaining why consistent early+late background geometry aligns with late-time-only analyses (`2601.03122`); derives the super-Hubble linear stability eigenvalue thresholds of Gavela et al. (`0901.1611`) for the $\xi$-index model; and provides a consistent joint early+late background, CMB lensing, linear growth ($f\sigma_8$), and cluster baryon-fraction Bayesian and profile-likelihood analysis across Pantheon+, DES-Dovekie, Union3, and No-SN for both total-matter and baryon-conserving CDM couplings.

What remains outside the scope of this semi-analytic likelihood calculation is a full multipole-by-multipole coupled Einstein–Boltzmann (`CAMB`/`CLASS`) CMB temperature, polarization, and lensing power-spectrum likelihood (such as the full Planck + ACT setup of `2512.07281`) incorporating large-angle ($\ell < 30$) late-time ISW, scale-dependent $C_L^{\phi\phi}$ shape, and coupled dark-energy perturbations across $w_X \approx -1$, as well as nonlinear galaxy weak-lensing ($3\times 2$pt) modeling.

## Derivation

### 1. Closed-Form Background Evolution and Early-Universe Renormalization (Theorem 1)

Consider a spatially flat FLRW universe with radiation plus neutrinos $\rho_{r+\nu}(a)$ and a coupled matter–dark-energy sector satisfying $\rho_X(a) / \rho_m(a) = \kappa a^\xi$ with constant $w_X < 0$, $\xi > 0$, and $\kappa = \Omega_{X0}/\Omega_{m0}$. Total coupled-sector energy conservation $\frac{d\rho_{\mathrm{mix}}}{da} + \frac{3}{a}(\rho_{\mathrm{mix}} + w_X \rho_X) = 0$ ($\rho_{\mathrm{mix}} = \rho_m + \rho_X$) splits into
$$\frac{d\rho_m}{da} + \frac{3}{a}\rho_m = Q_a, \qquad \frac{d\rho_X}{da} + \frac{3}{a}(1+w_X)\rho_X = -Q_a, \qquad Q_a = -\frac{(\xi + 3w_X)\rho_m \kappa a^{\xi - 1}}{1 + \kappa a^\xi},$$
or in cosmic time $Q_t = a H Q_a = -H(\xi + 3w_X)\frac{\rho_m \rho_X}{\rho_m + \rho_X}$. Note that $\xi + 3w_X < 0 \iff Q_a > 0$ (DE $\to$ DM), $\xi + 3w_X > 0 \iff Q_a < 0$ (DM $\to$ DE), and $\xi + 3w_X = 0 \iff Q_a = 0$ (uncoupled $w$CDM).

Integrating the continuity equations yields closed-form densities for all $a > 0$:
$$\rho_m(a) = \rho_{m0} a^{-3} \left(\frac{1 + \kappa}{1 + \kappa a^\xi}\right)^{1 + 3w_X/\xi}, \qquad \rho_X(a) = \kappa a^\xi \rho_m(a),$$
$$\rho_{\mathrm{mix}}(a) = \rho_{\mathrm{mix},0} a^{-3} \left(\frac{1 + \kappa}{1 + \kappa a^\xi}\right)^{3w_X/\xi} = \rho_m^{\mathrm{early}} a^{-3} (1 + \kappa a^\xi)^p,$$
where $p \equiv -3w_X / \xi = 1 - (\xi + 3w_X)/\xi$ and the early-Universe comoving matter density is
$$\rho_m^{\mathrm{early}} \equiv \lim_{a \to 0} \left[a^3 \rho_m(a)\right] = \rho_{m0} (1 + \kappa)^{\frac{\xi + 3w_X}{\xi}}.$$
We treat two physical formulations throughout:
- **Formulation I (Coupled Total Matter, matching the problem statement, `2512.07281`, and `2607.12283`):** All pressureless cold matter ($\rho_m = \rho_b + \rho_c$, excluding the $m_\nu = 0.06\,\mathrm{eV}$ massive neutrino) participates in the scaling relation, so $H^2(a) / 100^2 = \omega_{r+\nu}(a) + \omega_m^{\mathrm{early}} a^{-3} (1 + \kappa a^\xi)^p$ with $\omega_m^{\mathrm{early}} = \omega_{m0}(1+\kappa)^{(\xi+3w_X)/\xi}$. Note that coupling baryons identically to CDM violates baryon-number conservation between recombination and today whenever $\xi + 3w_X \neq 0$.
- **Formulation II (Baryon-Conserving CDM Coupling, matching `2509.04494` and `2601.03122`):** Baryons are strictly conserved ($\rho_b = \rho_{b0} a^{-3}$, preserving BBN and fifth-force constraints) while CDM couples to dark energy via $\rho_X/\rho_c = \kappa_c a^\xi$ ($\kappa_c = \Omega_{X0}/\Omega_{c0}$). Then $\omega_b^{\mathrm{early}} = \omega_{b0}$, $\omega_c^{\mathrm{early}} = \omega_{c0}(1+\kappa_c)^{(\xi+3w_X)/\xi}$, $\omega_{bc}^{\mathrm{early}} = \omega_{b0} + \omega_c^{\mathrm{early}}$, and
  $$\frac{H^2(a)}{(100\,\mathrm{km\,s^{-1}\,Mpc^{-1}})^2} = \omega_{r+\nu}(a) + \omega_{b0} a^{-3} + \omega_c^{\mathrm{early}} a^{-3}(1 + \kappa_c a^\xi)^p.$$

**Theorem 1 (Early-Universe Renormalization and Recombination Decoupling):** For any $\xi > 0$ and $a \ll \kappa^{-1/\xi}$,
$$\frac{a^3 \rho_m(a)}{\rho_m^{\mathrm{early}}} = (1 + \kappa a^\xi)^{-(\xi+3w_X)/\xi} = 1 - \frac{\xi+3w_X}{\xi}\kappa a^\xi + \mathcal{O}(\kappa^2 a^{2\xi}), \qquad \frac{\rho_X(a)}{\rho_m(a)} = \kappa a^\xi.$$
At recombination ($a_* = 1/1091$), for $\xi \approx 3$–$4.5$ and $\kappa \lesssim 20$, $\kappa a_*^\xi \sim 10^{-12}$–$10^{-9}$ (at $\Omega_{m0} = 0.13, \xi = 3.9, w_X = -0.67$, $\kappa a_*^\xi = 9.51\times 10^{-12}$ and $|a_*^3 \rho_m(a_*)/\rho_m^{\mathrm{early}} - 1| = 4.61\times 10^{-12}$). Hence all pre-recombination and recombination observables — $z_*$, $z_d$, $r_s(z_*)$, $r_d$, matter–radiation equality $z_{\mathrm{eq}}$, baryon loading $R_b(z_*)$, and the Lemos & Lewis (2023) `CamSpec` CMB compression $(\theta_*, \omega_b, \omega_{bc})$ — depend solely on $(\omega_b^{\mathrm{early}}, \omega_{bc}^{\mathrm{early}})$ and $D_M(z_*)$, never on present-day $\omega_{bc,0}$.

**Corollary 1 (Diagnosis and Reconciliation of `2607.12283` in `SimpleMC`):**
When a compressed CMB prior on $\omega_{cb}$ and the sound horizon $r_d$ are evaluated at present-day $\omega_{cb,0}$ while $D_M(z_*)$ integrates the $\xi$-index Hubble rate $H(a)$, the high-$z$ expansion rate inside $D_M(z_*)$ shifts at fixed $\omega_{cb,0}$ by $\Delta \ln H(z \gg 1) = \frac{\xi + 3w_X}{2\xi}\ln(1+\kappa) \approx 0.197(\xi + 3w_X)$ (at $\Omega_{m0} \approx 0.305, \xi \approx 3$). Because $\omega_{cb}$ is constrained to $\sim 0.9\%$ and $D_M(z_*)/r_d$ to $\sim 0.03\%$, this mismatch induces an artificial restoring wall of width $\sigma_{\mathrm{art}}(\xi + 3w_X) \approx 0.02$ and biases $\xi + 3w_X$ negative to enlarge $D_M(z_*)$ when BAO+SNe prefer $w_X > -1$.

Inspecting the public `SimpleMC` repository (`https://github.com/ja-vazquez/SimpleMC`) cited in `2607.12283` reveals four concrete default features that quantitatively reconcile `2607.12283` Table 2 across both DESI DR1 and DR2 (Suite A0; Check 4a):
1. **`PLK18` compressed CMB + `rd_Brieden_approx` at present-day `Ocb*h^2`:** Although `2607.12283` cites the DESI DR2 Appendix A `CamSpec` compression in its text, its Table 2 parameter values and error bars match `SimpleMC`'s built-in `PLK18` likelihood (`SimpleCMBLikelihood.py`, lines 85–92) on $(\omega_b, \omega_{cb}, D_M(z_* = 1090)/r_d)$ paired with `rd_Brieden_approx` (`cosmoApprox.py`, line 110). Unlike `DecayLCDMCosmology.py` (lines 64–65, 146), which explicitly overrides `setrd()` and `CMBSimpleVec()` with `self.Ocbh2_early`, a naive subclass of `LCDMCosmology` inherits present-day `self.Ocb * self.h**2`.
2. **`DESIBAOLikelihood.py` line 36 (`cov += 3**2`):** `SimpleMC`'s `DESIBAOLikelihood` adds $3^2 = 9$ to every element of the DESI BAO covariance matrix (copied from SN magnitude-marginalization code), marginalizing out an additive shift in $(D_V/r_d, D_M/r_d, D_H/r_d)$. Even in $\Lambda$CDM, where there is no model ambiguity, this shifts DR1 No-SN from $h = 0.680 \pm 0.004, \Omega_m = 0.305 \pm 0.006$ to $0.677 \pm 0.006, 0.310 \pm 0.008$ (matching `2607.12283` Table 2: $0.676 \pm 0.005, 0.310 \pm 0.007$) and broadens DR2 $\sigma(\xi + 3w_X)$ from $0.016$ to $0.022$–$0.024$ (matching Table 2's $0.022$–$0.024$).
3. **Omission of radiation in $\xi$IDE's $E(z)^2$ (`2607.12283` Eq. 151):** `LCDMCosmology.RHSquared_a(a)` includes `Omrad/a^4 + NuContrib`, whereas Eq. (151) of `2607.12283` writes $E(z)^2 = (1+z)^3[\Omega_{m0} + (1-\Omega_{m0})(1+z)^{-\xi}]^{-3w_X/\xi}$ without radiation. Omitting radiation in $D_M(1090)$ increases $D_M(1090)$ by $0.47\%$, shifting $\xi + 3w_X$ upward by $+0.032$ (from $-0.067$ to $-0.035$ on Union3 and from $-0.057$ to $-0.023$ on No-SN; Check 4c).
4. **`SimpleMC`'s `maxlike = -\max\ln\mathcal{L} = \frac{1}{2}\chi^2_{\mathrm{MAP}}$ (`DriverMC.py` line 395, `PostProcessing.py` line 104):** Taking the difference of `SimpleMC`'s reported `maxlike` values gives $\Delta(-\max\ln\mathcal{L}) = \frac{1}{2}\Delta\chi^2_{\mathrm{MAP}} = -2.81$ (DR2 No-SN vs $-2.83$), $-3.85$ (Pantheon+ vs $-3.77$), $-4.27$ (DES-Dovekie vs $-4.14$), $-4.25$ (Union3 vs $-4.26$), and DR1 $-1.20$ vs $-1.21$ (No-SN), $-2.19$ vs $-2.19$ (Union3). Because Kandel et al.'s private `xiIDE` class is not publicly archived, we note a residual $\ln\mathcal{B}_{\Lambda/\xi}$ offset of $\sim 0.3$–$1.9$ nats relative to Table 2 (consistent with `dynesty` nested-sampling variance at $50\times\mathrm{ndim}$ live points / `maxiter_init=10000` and minor SN implementation differences).

Running a **controlled ablation** (Suite A1; Check 4b) inside this same reproduced `SimpleMC` pipeline — keeping `PLK18`, `cov += 3**2`, `HD23`, no-radiation in $\xi$IDE, `rd_Brieden_approx`, and `2607.12283`'s Table 1 prior box, and changing **only** $\omega_{cb}$ and $r_d$ from present-day $\omega_{cb,0}$ to $\omega_{cb}^{\mathrm{early}}$ — flips $\xi + 3w_X$ from negative to strongly positive across all four DESI DR2 datasets while improving $\chi^2_{\min}$ in every case (Table 1 below).

**Remark on Compressed CMB + Scalar Lensing Degeneracy (Theorem 1b):**
Within the 4-observable compressed `CamSpec` CMB $(\theta_*, \omega_b^{\mathrm{early}}, \omega_{bc}^{\mathrm{early}})$ + scalar ACT DR6 lensing amplitude $A_{\mathrm{lens}}$ likelihood, the 5-parameter $\xi$-index model $(\Omega_{m0}, \omega_b, h, \xi, w_X)$ admits a flat 1D background/amplitude degeneracy valley ($\chi^2 = 0.053, 0.013, 0.128, 0.000, 0.000, 0.000$ across $\xi + 3w_X = -1.0, -0.5, 0.0, +0.5, +1.0, +1.5$; Check 2). Unlike our 4-number compression, Zhang, Xu & Chen (`2512.07281`) analyze the full Planck 2018 TT/TE/EE (`Commander` + `SimAll` + `Plik`) plus Planck PR4 and ACT DR6 lensing power spectra in `CAMB`/`Cobaya`, reporting $\xi + 3w_X = -0.004 \pm 0.014$ (CMB+lensing alone) and $-0.013^{+0.012}_{-0.011}$ (CMB+lensing+DESI DR2+Pantheon+, with $\chi^2_{\min} = 4222.2 > 4221.7$ for $\Lambda$CDM and $\ln\mathcal{B}_{\Lambda/\xi} = +9.59$). Because full multipole spectra probe additional physics (low-$\ell$ late-time ISW, scale-dependent $C_L^{\phi\phi}$ shape, and coupled perturbation evolution) and `2512.07281` does not publish its modified `CAMB` code, our compressed-likelihood valley does not by itself test or rule out their `CAMB` CMB+lensing bound; doing so requires a coupled Boltzmann solver with the full Planck likelihood.

### 2. Monotonicity and Sign-Flip Theorem for $w_{\mathrm{eff}}(z)$ (Theorem 2)

Relative to the CMB-fixed early-Universe matter density $\rho_m^{\mathrm{early}} a^{-3}$ (in both Formulation I and Formulation II, since the conserved baryon term $\rho_{b0} a^{-3}$ cancels identically), define the effective uncoupled dark energy density
$$\rho_{\mathrm{DE,eff}}(a) \equiv \rho_{\mathrm{tot}}(a) - \rho_{r+\nu}(a) - \rho_m^{\mathrm{early}} a^{-3} = \rho_{\mathrm{coup}}^{\mathrm{early}} a^{-3} \left[(1 + u)^p - 1\right],$$
where $u(a) \equiv \kappa a^\xi > 0$ (or $\kappa_c a^\xi$ in Formulation II) and $p = -3w_X/\xi = 1 - (\xi + 3w_X)/\xi > 0$. Its effective equation of state $1 + w_{\mathrm{eff}}(a) \equiv -\frac{1}{3}\frac{d\ln \rho_{\mathrm{DE,eff}}}{d\ln a}$ is
$$w_{\mathrm{eff}}(u) = -\frac{\xi}{3} g_p(u), \qquad g_p(u) \equiv \frac{p u (1 + u)^{p - 1}}{(1 + u)^p - 1},$$
with high-redshift asymptote $\lim_{z\to\infty} w_{\mathrm{eff}}(z) = -\xi/3$. Differentiating $\ln g_p(u)$ algebraically gives
$$\frac{d\ln g_p}{du} = \frac{1}{u} + \frac{p - 1}{1 + u} - \frac{p(1+u)^{p-1}}{(1+u)^p - 1} = \frac{(1+u)^p - 1 - p u}{u(1+u)\left[(1+u)^p - 1\right]}.$$
Since $du/dz = -\xi u / (1+z) < 0$ for $\xi > 0$, we obtain the algebraic identity
$$\frac{dw_{\mathrm{eff}}}{dz} = -\frac{\xi}{3} g_p'(u)\frac{du}{dz} = \frac{\xi^2}{3(1+z)}\,\frac{g_p(u)}{(1+u)\left[(1+u)^p - 1\right]}\Big[(1+u)^p - 1 - p u\Big].$$
Because $u > 0$, $p > 0$, $g_p(u) > 0$, and $(1+u)^p - 1 > 0$, strict convexity/concavity of $t \mapsto (1+t)^p$ (Bernoulli's inequality) implies $\mathrm{sign}[(1+u)^p - 1 - p u] = \mathrm{sign}(p - 1) = -\mathrm{sign}(\xi + 3w_X)$ for all $u > 0$. Therefore:
$$\mathrm{sign}\!\left(\frac{dw_{\mathrm{eff}}}{dz}\right) = -\,\mathrm{sign}(\xi + 3w_X) \qquad \forall\; \xi > 0,\; w_X < 0,\; \kappa > 0,\; z \ge 0.$$
Consequently:
- $\xi + 3w_X < 0$ (DE $\to$ DM) strictly produces $dw_{\mathrm{eff}}/dz > 0$ ($w_a^{\mathrm{eff}} > 0$), opposite to the DESI DR2 + SN preference for $w_a < 0$.
- $\xi + 3w_X > 0$ (DM $\to$ DE) strictly produces $dw_{\mathrm{eff}}/dz < 0$ ($w_a^{\mathrm{eff}} < 0$), and achieves a DESI-like phantom-to-quintessence crossing ($w_{\mathrm{eff}}(\infty) < -1 < w_{\mathrm{eff}}(0)$) if and only if $\xi > 3$ and $w_X \frac{\kappa(1+\kappa)^{p-1}}{(1+\kappa)^p - 1} > -1$ (which requires both $\xi + 3w_X > 0$ and $w_X > -1$).

### 3. Super-Hubble Perturbative Stability Eigenvalues and Doom-Factor Regimes (Theorem 3)

Following Väliviita, Majerotto & Maartens (2008, `0804.0232`), Gavela et al. (2009, `0901.1611`), Clemson et al. (2012, `1109.6234`), and van der Westhuizen et al. (`2509.04494`), the dark-energy doom factor for $Q_t = -H(\xi + 3w_X)\frac{\rho_m \rho_X}{\rho_m + \rho_X}$ is
$$\mathbf{d}(a) \equiv \frac{Q_t}{3 H \rho_X (1 + w_X)} = -\frac{\xi + 3w_X}{3(1 + w_X)(1 + \kappa a^\xi)} \xrightarrow{a \to 0} \mathbf{d}_0 \equiv -\frac{\xi + 3w_X}{3(1 + w_X)}.$$
At early times ($a \to 0$, $\kappa a^\xi \to 0$), $Q_t \to -H(\xi + 3w_X)\rho_X$ and $\delta[\mathbf{d}] = \mathcal{O}(\kappa a^\xi) \to 0$, so the $\xi$-index model asymptotically matches Gavela et al.'s $Q \propto H\rho_{de}$ class. Writing the homogeneous super-Hubble ($k \ll \mathcal{H}$) dark-energy perturbation equations of `0901.1611` Eqs. (333)–(341) in terms of $(\delta_X, \tilde\theta_X)$ with $\tilde\theta_X \equiv \mathcal{H}(1+w_X)\theta_X/k^2$ in a power-law background with $q \equiv -d\ln\mathcal{H}/d\ln a$ ($q = 1$ in radiation domination, $q = 1/2$ in matter domination) yields $\frac{d}{d\ln a}(\delta_X, \tilde\theta_X)^T = M (\delta_X, \tilde\theta_X)^T$.

For geodesic CDM momentum transfer ($Q^\mu_c = Q_t u^\mu_c$),
$$M_{\mathrm{geo}} = \begin{pmatrix} -3(\hat c_{sX}^2 - w_X) & -9(\hat c_{sX}^2 - w_X)(1 + \mathbf{d}_0) \\ \hat c_{sX}^2 & 3\hat c_{sX}^2 - 1 - q + 3\mathbf{d}_0(\hat c_{sX}^2 + 1) \end{pmatrix},$$
whose trace and determinant simplify algebraically to
$$\mathrm{Tr}(M_{\mathrm{geo}}) = 3\mathbf{d}_0(\hat c_{sX}^2 + 1) + 3w_X - 1 - q, \qquad \det(M_{\mathrm{geo}}) = 3(\hat c_{sX}^2 - w_X)\left(1 + q - 3\mathbf{d}_0\right),$$
where the sign of $\det(M_{\mathrm{geo}})$ is independent of the rest-frame sound speed $\hat c_{sX}^2 > 0$. For comoving-DE momentum transfer ($Q^\mu_c = Q_t u^\mu_X$, `1109.6234` Eq. 269), the lower-right entry becomes $3\hat c_{sX}^2 - 1 - q + 3\mathbf{d}_0\hat c_{sX}^2$, giving $\det(M_{\mathrm{comDE}}) = 3(\hat c_{sX}^2 - w_X)(1+q) > 0$ unconditionally and $\mathrm{Tr}(M_{\mathrm{comDE}}) = 3\mathbf{d}_0\hat c_{sX}^2 + 3w_X - 1 - q$.

Applying the Routh–Hurwitz criterion ($\mathrm{Tr}(M) < 0$ and $\det(M) > 0$, for $\hat c_{sX}^2 = 1$ and $w_X < -2/3$) establishes four distinct regimes:
1. ***A priori* negative-doom-factor branches ($\mathbf{d}_0 < 0 \iff (\xi + 3w_X)(1+w_X) > 0$):** Strictly linearly stable ($\mathrm{Tr} < 0, \det > 0$) everywhere, avoiding the $w_X = -1$ pole (`0901.1611`, `2509.04494`).
   - *Quintessence branch ($w_X > -1, \xi + 3w_X > 0$, DM $\to$ DE):* Positive densities $\rho_m, \rho_X > 0$ for all $a > 0$, no future Big Rip. All eight consistent background-only fits (Suite B; e.g., Union3 CDM MAP $\mathbf{d}_0 = -2.166$, $\max\mathrm{Re}\,\lambda = -2.898$ in RD) and all nine SN-combined multi-probe posterior means/MAPs (Suite C; $P(\mathbf{d}_0 < 0) = 0.923$–$0.975$) lie in this quadrant.
   - *Phantom branch ($w_X < -1, \xi + 3w_X < 0$, DE $\to$ DM):* Super-Hubble linearly stable ($\mathbf{d}_0 < 0$) but exhibits a future phantom singularity. The No-SN CDM `+L+RSD7` posterior mean ($w_X = -1.072, \xi + 3w_X = -0.095$, $\mathbf{d}_0 = -0.44$) lies here.
2. **Weakly positive, linearly stable band ($0 < \mathbf{d}_0 < \frac{1+q}{3}$ for geodesic CDM):** Because uncoupled Hubble friction outweighs weak antidamping, both eigenvalues still satisfy $\mathrm{Re}(\lambda_\pm) < 0$ up to $\mathbf{d}_{\mathrm{crit}} = 2/3$ in radiation domination ($q = 1$) and $\mathbf{d}_{\mathrm{crit}} = 1/2$ in matter domination ($q = 1/2$). Both published negative-coupling central fits fall strictly inside this linearly stable band:
   - `2607.12283` Union3 ($w_X = -0.932, \xi + 3w_X = -0.035$): $\mathbf{d}_0 = +0.172$, $\max\mathrm{Re}\,\lambda = -1.883$ (RD), $-1.633$ (MD) $\implies$ **linearly stable** ($81.7\%$–$88.4\%$ of the reproduced DR2 SN-combined posteriors lie in $0 < \mathbf{d}_0 < 1/2$).
   - `2512.07281` full dataset ($w_X = -0.989, \xi + 3w_X = -0.013$): $\mathbf{d}_0 = +0.394$, $\max\mathrm{Re}\,\lambda = -1.302$ (RD), $-1.052$ (MD) $\implies$ **linearly stable** at the central point (though its $1\sigma$ interval $w_X = -0.989 \pm 0.022$ crosses the $w_X = -1$ pole).
   - Our No-SN Suite C `CDM +L+R7+fb` posterior mean ($w_X = -1.036, \xi + 3w_X = +0.045$, $\mathbf{d}_0 = +0.41$) also falls in this band.
3. **Linear super-Hubble growing-mode regime ($\mathbf{d}_0 > 1/2$ in MD, $\mathbf{d}_0 > 2/3$ in RD for geodesic CDM; $\mathbf{d}_0 > (1+q-3w_X)/(3\hat c_{sX}^2)$ for comoving-DE):** One real eigenvalue turns positive ($\det(M_{\mathrm{geo}}) < 0$).
4. **Strong-coupling runaway regime ($\mathbf{d}_0 > 1$, Gavela et al. `0901.1611`):** Antidamping dominates over Hubble friction, yielding rapid power-law runaway growth ($\lambda_+ = +3.013$ in RD and $+3.855$ in MD already at $\mathbf{d}_0 = 1$, $w_X = -0.989$). Only $0.9\%$–$3.0\%$ of `2607.12283`'s reproduced DR2 SN-combined posteriors cross $\mathbf{d}_0 > 1$. Among our own Suite C fits, SN-combined posteriors have $P(\mathbf{d}_0 > 1) = 1.4\%$–$4.6\%$, while No-SN posteriors straddle $w_X = -1$ with $P(\mathbf{d}_0 > 1) = 7.7\%$–$10.2\%$ (and the No-SN Total `+L+RSD7` mean $w_X = -1.029, \xi + 3w_X = +0.147$ has $\mathbf{d}_0 = +1.69 > 1$).

Within our baseline flat prior box $(\xi, w_X) \in [0.5, 6.5] \times [-2.0, -0.2]$ (area $10.80$), the geometric area of the *a priori* negative-doom-factor domain $\mathbf{d}_0 < 0$ is $\int_{-1}^{-0.2}(6.5 + 3w_X)\,dw_X + \int_{-2}^{-1}(-3w_X - 0.5)\,dw_X = 3.76 + 4.00 = 7.76$ (used in Suite D's `Stable_L_R7_fb` robustness check).

### 4. Consistent Linear Matter Perturbations, RSD Growth, CMB Lensing, and Cluster Baryon Fraction

Define $N \equiv \ln a$, dimensionless peculiar-velocity divergence $V_i \equiv -\theta_i / \mathcal{H}$, $f_X(a) \equiv \kappa_c a^\xi / (1 + \kappa_c a^\xi)$, $f_c(a) \equiv 1 - f_X(a)$, and dimensionless coupling rate $\Gamma_c(a) \equiv \bar{Q}_t / (H\bar{\rho}_c) = -(\xi + 3w_X) f_X(a)$. Differentiating $Q_t = -H(\xi + 3w_X)\frac{\rho_c \rho_X}{\rho_c + \rho_X}$ on sub-Hubble scales ($k \gg \mathcal{H}$, where $\hat c_{sX}^2 = 1$ keeps dark-energy perturbations negligible in the linearly stable regime) gives $\delta Q_t / \bar{Q}_t = f_X(a)\delta_c$ (for background $H$) or $f_X(a)\delta_c - \frac{1}{3}V_c$ (for local expansion rate $H_{\mathrm{loc}} = H + \theta_c/(3a)$).

In conformal Newtonian gauge with conserved baryons (Formulation II) and Poisson source $k^2 \Phi = -\frac{3}{2}\mathcal{H}^2(\Omega_b \delta_b + \Omega_c \delta_c)$ (Clemson et al. 2012, `1109.6234`), the coupled sub-Hubble linear system is
$$\frac{d\delta_b}{dN} = V_b, \qquad \frac{dV_b}{dN} + \left(2 + \frac{d\ln H}{dN}\right) V_b = \frac{3}{2}\left[\Omega_b(a)\delta_b + \Omega_c(a)\delta_c\right],$$
$$\frac{d\delta_c}{dN} = \left(1 - \frac{\alpha_H}{3}\Gamma_c\right)V_c - \Gamma_c f_c \delta_c, \qquad \frac{dV_c}{dN} + \left(2 + \frac{d\ln H}{dN} + \alpha_v \Gamma_c\right) V_c = \frac{3}{2}\left[\Omega_b(a)\delta_b + \Omega_c(a)\delta_c\right],$$
where $(\alpha_H, \alpha_v) = (0, 0)$ for geodesic CDM ($Q^\mu_c = Q_t u^\mu_c$, zero DM–baryon velocity bias $V_c \equiv V_b$), $(1, 0)$ for geodesic CDM with local $H_{\mathrm{loc}}$, and $(0, 1)$ for comoving-DE momentum transfer ($Q^\mu_c = Q_t u^\mu_X$). Formulation I sets $\Omega_b = 0$ and couples total matter $\Omega_m(a)$.

We integrate this system by 4th-order Runge–Kutta from $z_{\mathrm{init}} = 100$ (where $\kappa a^\xi \lesssim 10^{-6}$ and standard radiation-corrected matter-dominated initial conditions $V_{\mathrm{init}} = [1 + \frac{2}{3}(a_{\mathrm{eq}}/a_{\mathrm{init}})]^{-1} \delta_{\mathrm{init}}$ hold) to $z = 0$, anchoring the early-Universe perturbation amplitude at $z_{\mathrm{init}}$ via the Eisenstein & Hu (1998) transfer function $T(k; \omega_b^{\mathrm{early}}, \omega_{bc}^{\mathrm{early}})$ and Planck primordial spectrum $\ln(10^{10}A_s) = 3.044 \pm 0.014$, $n_s = 0.9649$ (matching Planck 2018 `CAMB` $\sigma_8 = 0.8111$ to $0.20\%$ before calibration: raw $\sigma_8 = 0.8095$). From $(\delta_m, V_m)$ where $\delta_m = (\Omega_b\delta_b + \Omega_c\delta_c)/\Omega_m$ and $V_m = (\Omega_b V_b + \Omega_c V_c)/\Omega_m$:
- **RSD observable:** $f\sigma_8(z) = \sigma_8(z_{\mathrm{init}}) V_m(z) / \delta_m(z_{\mathrm{init}})$, evaluated against the 6 SDSS/eBOSS DR16 BAO/AP-marginalized measurements of Alam et al. (2021) plus 6dFGS at $z = 0.067$, and cross-checked with Alcock–Paczynski rescaling against the 22-point Sagredo et al. (2018) compilation.
- **CMB lensing amplitude:** Limber-approximation convergence power spectrum $C_L^{\kappa\kappa}$ at $L \in \{60, 100, 150, 200, 300\}$ from the Weyl lensing kernel $W_L(\chi) = \frac{3}{2}(H/c)^2 a^2 \Omega_m(a) \chi (\chi_* - \chi)/\chi_*$, normalized to the Planck 2018 best-fit $\Lambda$CDM reference $C_L^{\kappa\kappa,\mathrm{ref}}$ computed with the same code, compared against ACT DR6 $A_{\mathrm{lens}} = 1.013 \pm 0.023$ (`2304.05202`) and Planck PR4 NPIPE $1.004 \pm 0.024$ (`2206.07773`), with $\delta\ln(10^{10}A_s)$ profiled out via Newton iteration under its Planck prior $\mathcal{N}(0, 0.014^2)$.
- **Cluster baryon fraction (Formulation II):** $h^{3/2} \Omega_b(z_{\mathrm{cl}})/\Omega_m(z_{\mathrm{cl}})$ at $z_{\mathrm{cl}} = 0.08$ compared to Mantz et al. (2022, `2111.09343`, Table 2) $0.096 \pm 0.013$.

### 5. Statistical Inference, Likelihood Compression, and Bayesian Evidence

Background evolution in Suites B, C, and D includes photons plus 2 massless and 1 massive ($m_\nu = 0.06\,\mathrm{eV}$, $N_{\mathrm{eff}} = 3.044$) neutrino species; calibrated $z_*$ and $z_d$ reproduce Planck 2018 `CAMB` $r_* = 144.442$ vs $144.43\,\mathrm{Mpc}$, $r_d = 147.084$ vs $147.09\,\mathrm{Mpc}$, $100\theta_* = 1.04119$ vs $1.04110$, and DESI DR2 + `CamSpec` $\Lambda$CDM ($\Omega_{m0} = 0.3004, H_0 = 68.36$ vs $0.3027 \pm 0.0036, 68.17 \pm 0.28$). For Pantheon+ ($N = 1590, z_{\mathrm{HD}} > 0.01$) and DES-Dovekie ($N = 1820$), projecting the analytically $M_B$-marginalized inverse covariance onto a 26-knot cubic-spline basis in $\ln(1+z_{\mathrm{HD}})$ yields a sufficient-statistic reduction accurate to $|\Delta\chi^2| \le 6.3\times 10^{-5}$ (Pantheon+) and $\le 3.0\times 10^{-5}$ (DES-Dovekie) across $\Lambda$CDM, $w_0w_a$CDM, and $\xi$-index cosmologies.

Posteriors are sampled via Goodman–Weare affine-invariant ensemble MCMC (split-chain Gelman–Rubin $\hat{R} \le 1.030$ across all chains). Marginal likelihoods $\ln\mathcal{Z}$ are computed without Gaussian/Laplace assumptions via heavy-tailed multivariate Student-$t_5$ importance sampling fitted to the converged MCMC chains over standardized uniform priors $\Omega_{m0} \in [0.02, 0.70]$, $\omega_b \in [0.018, 0.026]$, $h \in [0.40, 0.90]$, $w_X \in [-2.0, -0.2]$, $\xi \in [0.5, 6.5]$ ($V_{\mathrm{DE}} = 10.8$, matching $w_0w_a$CDM's $w_0 \in [-2, 0], w_a \in [-3, 2]$, $V_{\mathrm{DE}} = 10.0$; Suite A0/A1 uses `2607.12283` Table 1's prior box $\Omega_{m0} \in [0.1, 0.5], \omega_b \in [0.02, 0.025], h \in [0.4, 0.9], \xi \in [0, 4], w_X \in [-2, 2]$, $V_{\mathrm{DE}} = 16.0$). Positive $\ln\mathcal{B}_{M_1/M_2} \equiv \ln\mathcal{Z}_{M_1} - \ln\mathcal{Z}_{M_2}$ favors $M_1$.

### 6. Summary of Quantitative Findings

#### Table 1 — `SimpleMC` Reproduction of `2607.12283` Table 2 (Suite A0) and Controlled Ablation (Suite A1: ONLY $\omega_{cb}, r_d \to \omega_{cb}^{\mathrm{early}}$)
| Dataset | `2607.12283` Table 2 ($\xi+3w_X$, $\Delta\chi^2_{\mathrm{MAP}}$) | Suite A0 Repro ($\xi+3w_X$, MAP, $\Delta(-\max\ln\mathcal{L})$) | Suite A0 $P(0<\mathbf{d}_0<1/2)$ / $P(\mathbf{d}_0>1)$ | Suite A1 Ablation ($\xi+3w_X$, MAP, $P(>0)$) | $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}}$ |
|---|---|---|---|---|---:|
| **DR1 No-SN** | $-0.006\pm0.032$ ($-1.21$) | $-0.007\pm0.034$ ($-0.009$, $-1.20$) | $0.617$ / $0.036$ | — | — |
| **DR1 Union3** | $-0.031\pm0.031$ ($-2.19$) | $-0.033\pm0.031$ ($-0.034$, $-2.19$) | $0.828$ / $0.017$ | — | — |
| **DR2 No-SN** | $-0.022\pm0.024$ ($-2.83$) | $-0.020\pm0.024$ ($-0.023$, $-2.81$) | $0.630$ / $0.046$ | $+1.03\pm0.54$ ($+1.79$, $0.970$) | $-0.58$ |
| **DR2 Pantheon+** | $-0.029\pm0.022$ ($-3.77$) | $-0.031\pm0.022$ ($-0.030$, $-3.85$) | $0.817$ / $0.030$ | $+1.04\pm0.56$ ($+1.31$, $0.963$) | $-0.77$ |
| **DR2 DES-Dovekie** | $-0.031\pm0.023$ ($-4.14$) | $-0.032\pm0.023$ ($-0.031$, $-4.27$) | $0.860$ / $0.014$ | $+1.07\pm0.49$ ($+1.60$, $0.975$) | $-2.04$ |
| **DR2 Union3** | $-0.035\pm0.023$ ($-4.26$) | $-0.033\pm0.023$ ($-0.035$, $-4.25$) | $0.884$ / $0.009$ | $+1.36\pm0.42$ ($+1.95$, $0.999$) | $-3.55$ |

#### Table 2 — 1D Profile Likelihood $\chi^2_{\min}(\xi + 3w_X)$ on Union3 (Formulation II, Geodesic CDM)
| $\xi + 3w_X$ | BG only | +ACT Lensing | +RSD (7-pt) | +RSD (Sag22) | +Lens+RSD7 | +Lens+RSD7+$f_b$ |
|---:|---:|---:|---:|---:|---:|---:|
| $-0.600$ | $53.39$ | $54.74$ | $60.21$ | $68.44$ | $61.35$ | $63.71$ |
| $-0.300$ | $51.34$ | $53.35$ | $58.19$ | $65.52$ | $59.89$ | $61.03$ |
| $-0.035$ | $49.46$ | $52.26$ | $56.38$ | $62.90$ | $58.75$ | $59.06$ |
| $0.000$ | $49.20$ | $52.13$ | $56.15$ | $62.56$ | $58.61$ | $58.85$ |
| $+0.200$ | $47.76$ | $51.47$ | $54.80$ | $60.61$ | $57.93$ | $57.93$ |
| $+0.400$ | $46.31$ | $50.98$ | $53.50$ | $58.74$ | $57.42$ | $57.66$ |
| $+0.700$ | $44.18$ | $50.65$ | $51.71$ | $56.21$ | $57.11$ | $59.07$ |
| $+1.000$ | $42.19$ | $50.91$ | $50.20$ | $54.18$ | $57.44$ | $63.73$ |
| $+1.500$ | $39.40$ | $52.85$ | $48.63$ | $52.43$ | $59.66$ | $82.62$ |
| $+2.000$ | $37.49$ | $56.66$ | $48.48$ | $53.08$ | $63.96$ | $121.31$ |
| $+2.800$ | $36.42$ | $65.61$ | $51.07$ | $58.66$ | $74.12$ | $234.39$ |

ACT DR6 CMB lensing alone penalizes the $\xi + 3w_X = +2.80$ background optimum by $\Delta\chi^2 = +14.96$ ($3.87\sigma$) relative to $+0.70$, reducing the interaction preference from $3.58\sigma$ to $1.22\sigma$. On Union3, negative coupling ($\xi + 3w_X = -0.035$) is worse than $\xi + 3w_X = 0$ in every column; by contrast, on the **No-SN** multi-probe profile (Check 3b), $\chi^2_{\min}$ is flat across $[-0.3, +0.4]$ ($\Delta\chi^2 \le 0.26$ around $0$ for `CDM+L+R7` and `Tot+L+R7`, with $w_X = -1.044 < -1$ at $\xi + 3w_X = 0$).

#### Table 3 — Full Consistent Early+Late Constraints (Suite C: CamSpec CMB + DESI DR2 + CC + SNe + ACT DR6 Lensing + 7-pt RSD [+ Cluster $f_b$])
| SN Dataset | Model & Probes | $\Omega_{m0}$ | $w_X$ | $\xi + 3w_X$ (68% / 95% CI) | MAP | $P(>0)$ | $N_\sigma$ vs $w$CDM | $\Delta\chi^2_{\xi - w_0w_a}$ | $\ln\mathcal{B}_{\Lambda/\xi}$ | $\ln\mathcal{B}_{w_0w_a/\xi}$ | $P(\mathbf{d}_0<0)$ / $P(>1)$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **No-SN** | CDM +L+R7 | $0.304\pm0.055$ | $-1.072\pm0.131$ | $-0.10\pm0.55$ ($[-1.08,+0.92]$) | $+0.13$ | $0.454$ | $0.18\sigma$ | $+7.45$ | $+3.47$ | $+3.83$ | $0.868$ / $0.077$ |
| **No-SN** | Tot +L+R7 | $0.277\pm0.063$ | $-1.029\pm0.132$ | $+0.15\pm0.59$ ($[-1.11,+1.49]$) | $+0.07$ | $0.589$ | $0.09\sigma$ | $+7.47$ | $+3.37$ | $+3.74$ | $0.824$ / $0.102$ |
| **No-SN** | CDM +L+R7+$f_b$ | $0.290\pm0.038$ | $-1.036\pm0.101$ | $+0.05\pm0.40$ ($[-0.73,+0.79]$) | $+0.15$ | $0.564$ | $0.38\sigma$ | $+6.39$ | $+3.86$ | $+3.75$ | $0.820$ / $0.090$ |
| **Pantheon+** | CDM +L+R7 | $0.250\pm0.051$ | $-0.900\pm0.089$ | $+0.53\pm0.50$ ($[-0.43,+1.58]$) | $+0.65$ | $0.858$ | $1.19\sigma$ | $+7.95$ | $+4.46$ | $+3.40$ | $0.964$ / $0.019$ |
| **Pantheon+** | Tot +L+R7 | $0.255\pm0.050$ | $-0.909\pm0.084$ | $+0.42\pm0.42$ ($[-0.35,+1.19]$) | $+0.60$ | $0.813$ | $1.06\sigma$ | $+8.23$ | $+4.44$ | $+3.39$ | $0.940$ / $0.038$ |
| **Pantheon+** | CDM +L+R7+$f_b$ | $0.275\pm0.031$ | $-0.940\pm0.060$ | $+0.28\pm0.29$ ($[-0.30,+0.81]$) | $+0.36$ | $0.823$ | $1.10\sigma$ | $+7.99$ | $+5.01$ | $+3.87$ | $0.945$ / $0.027$ |
| **DES-Dovekie** | CDM +L+R7 | $0.240\pm0.048$ | $-0.876\pm0.083$ | $+0.63\pm0.47$ ($[-0.42,+1.47]$) | $+0.76$ | $0.912$ | $1.42\sigma$ | $+10.29$ | $+4.18$ | $+4.78$ | $0.975$ / $0.014$ |
| **DES-Dovekie** | Tot +L+R7 | $0.238\pm0.054$ | $-0.876\pm0.086$ | $+0.58\pm0.47$ ($[-0.37,+1.46]$) | $+0.71$ | $0.896$ | $1.29\sigma$ | $+10.64$ | $+4.13$ | $+4.74$ | $0.971$ / $0.018$ |
| **DES-Dovekie** | CDM +L+R7+$f_b$ | $0.274\pm0.036$ | $-0.927\pm0.068$ | $+0.30\pm0.33$ ($[-0.46,+0.87]$) | $+0.40$ | $0.829$ | $1.25\sigma$ | $+10.54$ | $+4.72$ | $+5.20$ | $0.948$ / $0.031$ |
| **Union3** | CDM +L+R7 | $0.246\pm0.058$ | $-0.888\pm0.104$ | $+0.58\pm0.57$ ($[-0.72,+1.64]$) | $+0.71$ | $0.857$ | $1.23\sigma$ | $+14.01$ | $+4.18$ | $+6.74$ | $0.955$ / $0.022$ |
| **Union3** | Tot +L+R7 | $0.247\pm0.050$ | $-0.894\pm0.086$ | $+0.49\pm0.43$ ($[-0.33,+1.35]$) | $+0.64$ | $0.862$ | $1.09\sigma$ | $+14.33$ | $+4.32$ | $+6.88$ | $0.961$ / $0.020$ |
| **Union3** | CDM +L+R7+$f_b$ | $0.278\pm0.034$ | $-0.940\pm0.075$ | $+0.26\pm0.33$ ($[-0.41,+0.81]$) | $+0.37$ | $0.779$ | $1.10\sigma$ | $+13.77$ | $+4.84$ | $+7.12$ | $0.923$ / $0.046$ |

All seven lensing-included Union3 robustness checks in Suite D — substituting Planck PR4 lensing, combined ACT+PR4 lensing, Sagredo 22-pt RSD, comoving-DE momentum transfer $Q^\mu_c = Q_t u^\mu_X$, local-$H$ perturbations, the *a priori* negative-doom-factor prior $\mathbf{d}_0 < 0$ (`Stable_L_R7_fb`), and ACT lensing alone — confirm $0 \in \text{95\% CI}$, $N_\sigma \in [1.02\sigma, 1.65\sigma]$, $\ln\mathcal{B}_{\Lambda/\xi} \in [+4.10, +4.87]$, and positive posterior mean $\xi + 3w_X \in [+0.20, +0.46]$. Prior-volume sensitivity: replacing $V_{\mathrm{DE}} = 10.8$ with `2607.12283`'s $V_{\mathrm{DE}} = 16.0$ adds $+0.39$ to $\ln\mathcal{B}_{\Lambda/\xi}$; even shrinking to an aggressive narrow box $\xi \in [2.0, 4.5], w_X \in [-1.3, -0.6]$ ($V_{\mathrm{DE}} = 1.75$) subtracts $1.82$ and still leaves $\ln\mathcal{B}_{\Lambda/\xi} \in [+1.55, +3.19]$ favoring $\Lambda$CDM across every dataset.

## Verification

The self-contained script `verify.py` (Python 3 standard library, `numpy`, `scipy` only; no network access or external file reads) embeds all observational datasets and covariances (including `SimpleMC`'s `PLK18` CMB compression and DESI DR1 BAO for Suite A) and runs seven asserted verification checks:
1. **Check 1:** Planck 2018 `CAMB` calibration ($z_*, z_d, r_*, r_d, 100\theta_*, \sigma_8$) and DESI DR2 + `CamSpec` $\Lambda$CDM benchmark.
2. **Check 2:** Theorems 1–3 (recombination asymptotics to $4.61\times 10^{-12}$; 4-observable compressed `CamSpec` CMB + scalar ACT DR6 lensing 1D valley; 500-point verification of the $dw_{\mathrm{eff}}/dz$ identity to $1.26\times 10^{-6}$; 200-point verification of the Routh–Hurwitz super-Hubble stability determinant to $3.6\times 10^{-14}$, linear stability of `2607.12283` and `2512.07281` central fits, and Monte Carlo verification of the $\mathbf{d}_0 < 0$ prior area $7.760$).
3. **Check 3a & 3b:** 1D profile likelihoods $\chi^2_{\min}(\xi + 3w_X)$ on Union3 (six probe combinations) and No-SN (four probe combinations, demonstrating flatness around $0$ with $w_X < -1$).
4. **Check 4a, 4b, 4c (Suites A0, A1, A2):** MCMC + Student-$t_5$ reproduction of `2607.12283` Table 2 across DESI DR1 and DR2 using the audited `SimpleMC` pipeline (Suite A0), controlled ablation changing only $\omega_{cb}$ and $r_d$ to $\omega_{cb}^{\mathrm{early}}$ across all four DR2 combinations (Suite A1), and step-by-step MAP decomposition connecting Suite A0 to Suite B (Suite A2).
5. **Check 5 (Suite B):** Consistent early+late background-only MCMC + evidence across all four SN datasets for Formulations I and II, plus MAP $A_{\mathrm{lens}}, f_b, \mathbf{d}_0$ diagnostics.
6. **Check 6 (Suite C):** Full consistent early+late multi-probe MCMC + evidence (`+ACT Lensing + RSD7` and `+Cluster f_b`) across all four SN datasets for $\Lambda$CDM, $w$CDM, $w_0w_a$CDM, and $\xi$-index (Formulations I & II), with explicit quadrant and doom-factor posterior fractions.
7. **Check 7 (Suite D):** Eight-case Union3 modeling and dataset robustness matrix.

Running `cd /tmp && python3 -u /workspace/submission/PC-006492/verify.py` exited with code `0` in `220.0s`, producing the following verbatim output:

```text
==============================================================================
PC-006492 VERIFICATION: xi-INDEX INTERACTING DARK ENERGY MODEL
==============================================================================

[CHECK 1] Planck 2018 CAMB & DESI DR2 Likelihood Benchmarks
  Planck 2018 fiducial: z*=1089.92 (1089.92), zd=1060.14 (1059.94), r*=144.442 (144.43 Mpc), rd=147.084 (147.09 Mpc), 100*theta*=1.04119 (1.04110), raw_s8=0.8095 (0.8111)
  DESI DR2 + CamSpec LCDM: Om0=0.3004 (2503.14738: 0.3027+-0.0036), H0=68.36 (68.17+-0.28)

[CHECK 2] Analytic Theorems 1-3
  Theorem 1a (z*=1090): kappa*a_*^xi = 9.51e-12, |a^3 rho_m(a_*)/rho_m^early - 1| = 4.61e-12
  Theorem 1b (Compressed CamSpec CMB + scalar ACT Lensing 1D valley): d=-1.0: chi2=0.053, d=-0.5: chi2=0.013, d=+0.0: chi2=0.128, d=+0.5: chi2=0.000, d=+1.0: chi2=0.000, d=+1.5: chi2=0.000
  Theorem 2 (w_eff monotonicity & sign flip): 500 random points, max rel err = 1.26e-06, 100% sign match
  Theorem 3 (Super-Hubble stability, max det err=3.6e-14): geodesic thresholds d_crit=2/3 (RD), 1/2 (MD); Gavela d=1 -> lam=+3.013(RD)/+3.855(MD)
    Central fits: 2607.12283 d0=+0.172 (maxRe lam=-1.883 RD, -1.633 MD -> linearly stable); 2512.07281 d0=+0.394 (-1.302 RD, -1.052 MD -> linearly stable); Union3 BG MAP d0=-2.166 (-2.898 RD -> a priori stable)
    A priori d0<0 prior area = 7.761 (analytic 7.760 / 10.80)

[CHECK 3a] 1D Profile Likelihood chi2(xi + 3w_X) on Union3 (CDM, geodesic)
   xi+3wX | BG_only |   +Lens |   +RSD7 |  +Sag22 | +L+RSD7 | +L+R7+fb
   -0.600 |   53.39 |   54.74 |   60.21 |   68.44 |   61.35 |    63.71
   -0.300 |   51.34 |   53.35 |   58.19 |   65.52 |   59.89 |    61.03
   -0.035 |   49.46 |   52.26 |   56.38 |   62.90 |   58.75 |    59.06
   +0.000 |   49.20 |   52.13 |   56.15 |   62.56 |   58.61 |    58.85
   +0.200 |   47.76 |   51.47 |   54.80 |   60.61 |   57.93 |    57.93
   +0.400 |   46.31 |   50.98 |   53.50 |   58.74 |   57.42 |    57.66
   +0.700 |   44.18 |   50.65 |   51.71 |   56.21 |   57.11 |    59.07
   +1.000 |   42.19 |   50.91 |   50.20 |   54.18 |   57.44 |    63.73
   +1.500 |   39.40 |   52.85 |   48.63 |   52.43 |   59.66 |    82.62
   +2.000 |   37.49 |   56.66 |   48.48 |   53.08 |   63.96 |   121.31
   +2.800 |   36.42 |   65.61 |   51.07 |   58.66 |   74.12 |   234.39

[CHECK 3b] 1D Profile Likelihood chi2(xi + 3w_X) on No-SN (flat around 0 with w_X < -1)
   xi+3wX |  CDM_BG | CDM+L+R7 | Tot+L+R7 | CDM+L+R7+fb | wX(CDM+L+R7)
   -0.600 |   22.59 |    29.41 |    29.27 |       31.26 |       -1.191
   -0.300 |   21.87 |    28.97 |    28.90 |       29.77 |       -1.116
   -0.100 |   21.35 |    28.77 |    28.75 |       29.06 |       -1.067
   -0.035 |   21.18 |    28.73 |    28.72 |       28.89 |       -1.052
   +0.000 |   21.09 |    28.71 |    28.71 |       28.82 |       -1.044
   +0.150 |   20.68 |    28.68 |    28.71 |       28.68 |       -1.010
   +0.400 |   19.97 |    28.82 |    28.91 |       29.20 |       -0.957
   +0.700 |   19.10 |    29.39 |    29.56 |       31.66 |       -0.899

[SUITES A0,A1,B,C,D] Running 90 MCMC + Student-t Bayesian evidence jobs across 48 workers...

[CHECK 4a — SUITE A0] SimpleMC Pipeline Reproduction of arXiv:2607.12283 Table 2
  (PLK18 + Brieden rd at present-day omega_cb,0; DESIBAOLikelihood cov+=3^2; Eq.(151) no-rad xiIDE; 2607.12283 Table 1 priors)
  DR1_NoSN        | LCDM: h=0.677+-0.006 Om=0.310+-0.008 (pub 0.676, 0.310)
                  | xi  : h=0.696+-0.020 Om=0.297+-0.017 xi=3.07+-0.30 wX=-1.024+-0.092 xi+3wX=-0.007+-0.034 (MAP=-0.009; pub -0.006+-0.032)
                  | fit : dchi2=-2.40, d(-maxlnL)=-1.20 (pub -1.21), lnB=+5.78 | doom: P(<0)=0.310, P(0..0.5)=0.617, P(>0.5)=0.073, P(>1)=0.036 [R=1.009]
  DR1_Union3      | LCDM: h=0.673+-0.006 Om=0.315+-0.007 (pub 0.673, 0.314)
                  | xi  : h=0.674+-0.011 Om=0.316+-0.010 xi=2.71+-0.16 wX=-0.915+-0.047 xi+3wX=-0.033+-0.031 (MAP=-0.034; pub -0.031+-0.031)
                  | fit : dchi2=-4.38, d(-maxlnL)=-2.19 (pub -2.19), lnB=+5.58 | doom: P(<0)=0.134, P(0..0.5)=0.828, P(>0.5)=0.038, P(>1)=0.017 [R=1.004]
  DR2_NoSN        | LCDM: h=0.683+-0.005 Om=0.302+-0.006 (pub 0.681, 0.303)
                  | xi  : h=0.689+-0.010 Om=0.301+-0.009 xi=2.92+-0.17 wX=-0.979+-0.050 xi+3wX=-0.020+-0.024 (MAP=-0.023; pub -0.022+-0.024)
                  | fit : dchi2=-5.63, d(-maxlnL)=-2.81 (pub -2.83), lnB=+5.08 | doom: P(<0)=0.254, P(0..0.5)=0.630, P(>0.5)=0.117, P(>1)=0.046 [R=1.012]
  DR2_Pantheon+   | LCDM: h=0.680+-0.004 Om=0.306+-0.005 (pub 0.679, 0.306)
                  | xi  : h=0.684+-0.007 Om=0.306+-0.006 xi=2.81+-0.09 wX=-0.948+-0.028 xi+3wX=-0.031+-0.022 (MAP=-0.030; pub -0.029+-0.022)
                  | fit : dchi2=-7.70, d(-maxlnL)=-3.85 (pub -3.77), lnB=+4.59 | doom: P(<0)=0.102, P(0..0.5)=0.817, P(>0.5)=0.081, P(>1)=0.030 [R=1.001]
  DR2_DES-Dovekie | LCDM: h=0.679+-0.005 Om=0.307+-0.006 (pub 0.679, 0.307)
                  | xi  : h=0.683+-0.007 Om=0.307+-0.006 xi=2.79+-0.09 wX=-0.941+-0.027 xi+3wX=-0.032+-0.023 (MAP=-0.031; pub -0.031+-0.023)
                  | fit : dchi2=-8.53, d(-maxlnL)=-4.27 (pub -4.14), lnB=+4.25 | doom: P(<0)=0.087, P(0..0.5)=0.860, P(>0.5)=0.053, P(>1)=0.014 [R=1.005]
  DR2_Union3      | LCDM: h=0.680+-0.004 Om=0.306+-0.005 (pub 0.679, 0.306)
                  | xi  : h=0.680+-0.008 Om=0.309+-0.007 xi=2.76+-0.11 wX=-0.931+-0.033 xi+3wX=-0.033+-0.023 (MAP=-0.035; pub -0.035+-0.023)
                  | fit : dchi2=-8.49, d(-maxlnL)=-4.25 (pub -4.26), lnB=+3.98 | doom: P(<0)=0.085, P(0..0.5)=0.884, P(>0.5)=0.031, P(>1)=0.009 [R=1.002]

[CHECK 4b — SUITE A1] Controlled Ablation Inside Reproduced SimpleMC Setup (ONLY omega_cb & rd -> early)
  DR2_NoSN       : Om0=0.187+-0.057, h=0.679+-0.011, xi=3.38+-0.27, wX=-0.781+-0.103, xi+3wX=+1.03+-0.54 (MAP=+1.79, P>0=0.9696) | dchi2_L=-6.20, dchi2(A1-A0)=-0.58, lnB=+1.85 [R=1.007]
  DR2_Pantheon+  : Om0=0.188+-0.060, h=0.678+-0.006, xi=3.36+-0.30, wX=-0.776+-0.095, xi+3wX=+1.04+-0.56 (MAP=+1.31, P>0=0.9627) | dchi2_L=-8.47, dchi2(A1-A0)=-0.77, lnB=+1.14 [R=1.016]
  DR2_DES-Dovekie: Om0=0.183+-0.053, h=0.678+-0.006, xi=3.37+-0.26, wX=-0.767+-0.082, xi+3wX=+1.07+-0.49 (MAP=+1.60, P>0=0.9754) | dchi2_L=-10.57, dchi2(A1-A0)=-2.04, lnB=+0.12 [R=1.020]
  DR2_Union3     : Om0=0.153+-0.041, h=0.673+-0.009, xi=3.49+-0.24, wX=-0.708+-0.073, xi+3wX=+1.36+-0.42 (MAP=+1.95, P>0=0.9986) | dchi2_L=-12.04, dchi2(A1-A0)=-3.55, lnB=-0.06 [R=1.030]

[CHECK 4c — SUITE A2] Step-by-Step MAP Decomposition (Union3 & NoSN: A0 -> A0+rad -> A1 -> A1+rad -> Suite B)
  NoSN  : A0(repro)=-0.023 -> A0+rad=-0.057 -> A1(early ocb,rd)=+1.792 -> A1+rad=+1.938 -> A1+rad+wide=+3.806 -> SuiteB(Tot)=+3.339
  Union3: A0(repro)=-0.035 -> A0+rad=-0.067 -> A1(early ocb,rd)=+1.945 -> A1+rad=+1.940 -> A1+rad+wide=+2.999 -> SuiteB(Tot)=+2.803

[CHECK 5 — SUITE B] Consistent Early+Late Background-Only (Sign Flip to DM -> DE)
  NoSN         (CDM): Om0=0.081+-0.011, xi=4.75+-0.36, wX=-0.547+-0.044, xi+3wX=+3.11+-0.43 (MAP=+3.29, 95%:[+2.33,+3.89], P>0=1.0000, d0_MAP=-2.32, P_Q1=1.0000) | dchi2_L=-7.19, dchi2_w=-6.72 (2.59s), lnB(L/xi)=+1.71 | Alens=0.810, fb=0.346 [R=1.007]
  NoSN         (Tot): Om0=0.039+-0.012, xi=4.62+-0.30, wX=-0.515+-0.037, xi+3wX=+3.07+-0.35 (MAP=+3.34, 95%:[+2.44,+3.71], P>0=1.0000, d0_MAP=-2.19, P_Q1=1.0000) | dchi2_L=-7.24, dchi2_w=-6.76 (2.60s), lnB(L/xi)=+2.00 | Alens=0.796 [R=1.005]
  Pantheon+    (CDM): Om0=0.159+-0.040, xi=3.70+-0.34, wX=-0.727+-0.073, xi+3wX=+1.52+-0.53 (MAP=+1.73, 95%:[+0.51,+2.66], P>0=0.9958, d0_MAP=-1.89, P_Q1=0.9958) | dchi2_L=-7.89, dchi2_w=-7.05 (2.66s), lnB(L/xi)=+1.31 | Alens=0.903, fb=0.182 [R=1.019]
  Pantheon+    (Tot): Om0=0.135+-0.042, xi=3.67+-0.29, wX=-0.707+-0.067, xi+3wX=+1.55+-0.46 (MAP=+1.75, 95%:[+0.65,+2.41], P>0=0.9992, d0_MAP=-1.78, P_Q1=0.9992) | dchi2_L=-7.76, dchi2_w=-6.92 (2.63s), lnB(L/xi)=+1.32 | Alens=0.899 [R=1.002]
  DES-Dovekie  (CDM): Om0=0.142+-0.032, xi=3.84+-0.30, wX=-0.696+-0.060, xi+3wX=+1.75+-0.45 (MAP=+1.93, 95%:[+0.80,+2.54], P>0=1.0000, d0_MAP=-1.96, P_Q1=1.0000) | dchi2_L=-10.64, dchi2_w=-9.08 (3.01s), lnB(L/xi)=+0.34 | Alens=0.894, fb=0.199 [R=1.010]
  DES-Dovekie  (Tot): Om0=0.120+-0.045, xi=3.77+-0.28, wX=-0.681+-0.077, xi+3wX=+1.73+-0.49 (MAP=+1.95, 95%:[+0.54,+2.40], P>0=0.9852, d0_MAP=-1.84, P_Q1=0.9844) | dchi2_L=-10.59, dchi2_w=-9.03 (3.01s), lnB(L/xi)=-0.01 | Alens=0.889 [R=1.004]
  Union3       (CDM): Om0=0.099+-0.017, xi=4.34+-0.36, wX=-0.593+-0.041, xi+3wX=+2.56+-0.45 (MAP=+2.80, 95%:[+1.80,+3.41], P>0=1.0000, d0_MAP=-2.16, P_Q1=1.0000) | dchi2_L=-13.58, dchi2_w=-12.78 (3.58s), lnB(L/xi)=-0.92 | Alens=0.839, fb=0.291 [R=1.020]
  Union3       (Tot): Om0=0.056+-0.016, xi=4.33+-0.29, wX=-0.556+-0.037, xi+3wX=+2.67+-0.35 (MAP=+2.80, 95%:[+2.08,+3.37], P>0=1.0000, d0_MAP=-2.03, P_Q1=1.0000) | dchi2_L=-13.58, dchi2_w=-12.78 (3.58s), lnB(L/xi)=-0.80 | Alens=0.831 [R=1.002]

[CHECK 6 — SUITE C] Full Consistent Early+Late (+ACT Lensing + RSD7 [+Cluster fb])
  --- NoSN (w0waCDM +L+R7+fb: Om0=0.335, w0=-0.596, wa=-1.264, dchi2_L=-8.42, lnB(L/w0wa)=+0.11) ---
    CDM +L+RSD7  : Om0=0.304+-0.055, h=0.693+-0.009, xi=3.12+-0.20, wX=-1.072+-0.131 (MAP=-1.014), xi+3wX=-0.095+-0.554 (MAP=+0.134, 95%:[-1.08,+0.92], P>0=0.454) | dchi2_L=-1.82, dchi2_w=-0.03 (0.18s), dchi2_w0wa=+7.45, lnB(L/xi)=+3.47, lnB(w0wa/xi)=+3.83 | d0_mean=-0.44, P(d0<0)=0.868, P(>0.5)=0.098, P(>1)=0.077 [R=1.020]
    Tot +L+RSD7  : Om0=0.277+-0.063, h=0.694+-0.009, xi=3.23+-0.24, wX=-1.029+-0.132 (MAP=-1.028), xi+3wX=+0.147+-0.593 (MAP=+0.068, 95%:[-1.11,+1.49], P>0=0.589) | dchi2_L=-1.80, dchi2_w=-0.01 (0.09s), dchi2_w0wa=+7.47, lnB(L/xi)=+3.37, lnB(w0wa/xi)=+3.74 | d0_mean=+1.69, P(d0<0)=0.824, P(>0.5)=0.132, P(>1)=0.102 [R=1.019]
    CDM +L+R7+fb : Om0=0.290+-0.038, h=0.692+-0.009, xi=3.15+-0.14, wX=-1.036+-0.101 (MAP=-1.011), xi+3wX=+0.045+-0.395 (MAP=+0.149, 95%:[-0.73,+0.79], P>0=0.564) | dchi2_L=-2.03, dchi2_w=-0.14 (0.38s), dchi2_w0wa=+6.39, lnB(L/xi)=+3.86, lnB(w0wa/xi)=+3.75 | d0_mean=+0.41, P(d0<0)=0.820, P(>0.5)=0.127, P(>1)=0.090 [R=1.015]
  --- Pantheon+ (w0waCDM +L+R7+fb: Om0=0.310, w0=-0.856, wa=-0.554, dchi2_L=-9.26, lnB(L/w0wa)=+1.14) ---
    CDM +L+RSD7  : Om0=0.250+-0.051, h=0.680+-0.006, xi=3.23+-0.25, wX=-0.900+-0.089 (MAP=-0.870), xi+3wX=+0.528+-0.500 (MAP=+0.651, 95%:[-0.43,+1.58], P>0=0.858) | dchi2_L=-1.50, dchi2_w=-1.41 (1.19s), dchi2_w0wa=+7.95, lnB(L/xi)=+4.46, lnB(w0wa/xi)=+3.40 | d0_mean=-1.76, P(d0<0)=0.964, P(>0.5)=0.025, P(>1)=0.019 [R=1.011]
    Tot +L+RSD7  : Om0=0.255+-0.050, h=0.679+-0.006, xi=3.15+-0.19, wX=-0.909+-0.084 (MAP=-0.872), xi+3wX=+0.424+-0.421 (MAP=+0.598, 95%:[-0.35,+1.19], P>0=0.813) | dchi2_L=-1.22, dchi2_w=-1.13 (1.06s), dchi2_w0wa=+8.23, lnB(L/xi)=+4.44, lnB(w0wa/xi)=+3.39 | d0_mean=-1.56, P(d0<0)=0.940, P(>0.5)=0.044, P(>1)=0.038 [R=1.009]
    CDM +L+R7+fb : Om0=0.275+-0.031, h=0.680+-0.005, xi=3.10+-0.14, wX=-0.940+-0.060 (MAP=-0.921), xi+3wX=+0.275+-0.290 (MAP=+0.359, 95%:[-0.30,+0.81], P>0=0.823) | dchi2_L=-1.28, dchi2_w=-1.20 (1.10s), dchi2_w0wa=+7.99, lnB(L/xi)=+5.01, lnB(w0wa/xi)=+3.87 | d0_mean=-1.54, P(d0<0)=0.945, P(>0.5)=0.038, P(>1)=0.027 [R=1.005]
  --- DES-Dovekie (w0waCDM +L+R7+fb: Om0=0.314, w0=-0.807, wa=-0.720, dchi2_L=-12.47, lnB(L/w0wa)=-0.47) ---
    CDM +L+RSD7  : Om0=0.240+-0.048, h=0.679+-0.005, xi=3.26+-0.24, wX=-0.876+-0.083 (MAP=-0.845), xi+3wX=+0.630+-0.465 (MAP=+0.761, 95%:[-0.42,+1.47], P>0=0.912) | dchi2_L=-2.40, dchi2_w=-2.00 (1.42s), dchi2_w0wa=+10.29, lnB(L/xi)=+4.18, lnB(w0wa/xi)=+4.78 | d0_mean=-1.69, P(d0<0)=0.975, P(>0.5)=0.019, P(>1)=0.014 [R=1.010]
    Tot +L+RSD7  : Om0=0.238+-0.054, h=0.678+-0.005, xi=3.21+-0.23, wX=-0.876+-0.086 (MAP=-0.846), xi+3wX=+0.579+-0.467 (MAP=+0.708, 95%:[-0.37,+1.46], P>0=0.896) | dchi2_L=-2.05, dchi2_w=-1.65 (1.29s), dchi2_w0wa=+10.64, lnB(L/xi)=+4.13, lnB(w0wa/xi)=+4.74 | d0_mean=-1.55, P(d0<0)=0.971, P(>0.5)=0.021, P(>1)=0.018 [R=1.028]
    CDM +L+R7+fb : Om0=0.274+-0.036, h=0.677+-0.005, xi=3.08+-0.15, wX=-0.927+-0.068 (MAP=-0.907), xi+3wX=+0.304+-0.331 (MAP=+0.400, 95%:[-0.46,+0.87], P>0=0.829) | dchi2_L=-1.92, dchi2_w=-1.55 (1.25s), dchi2_w0wa=+10.54, lnB(L/xi)=+4.72, lnB(w0wa/xi)=+5.20 | d0_mean=-1.39, P(d0<0)=0.948, P(>0.5)=0.040, P(>1)=0.031 [R=1.001]
  --- Union3 (w0waCDM +L+R7+fb: Om0=0.326, w0=-0.683, wa=-1.039, dchi2_L=-15.00, lnB(L/w0wa)=-2.29) ---
    CDM +L+RSD7  : Om0=0.246+-0.058, h=0.679+-0.007, xi=3.24+-0.29, wX=-0.888+-0.104 (MAP=-0.856), xi+3wX=+0.576+-0.568 (MAP=+0.706, 95%:[-0.72,+1.64], P>0=0.857) | dchi2_L=-1.54, dchi2_w=-1.50 (1.23s), dchi2_w0wa=+14.01, lnB(L/xi)=+4.18, lnB(w0wa/xi)=+6.74 | d0_mean=-1.71, P(d0<0)=0.955, P(>0.5)=0.028, P(>1)=0.022 [R=1.003]
    Tot +L+RSD7  : Om0=0.247+-0.050, h=0.679+-0.007, xi=3.17+-0.20, wX=-0.894+-0.086 (MAP=-0.861), xi+3wX=+0.494+-0.430 (MAP=+0.642, 95%:[-0.33,+1.35], P>0=0.862) | dchi2_L=-1.22, dchi2_w=-1.19 (1.09s), dchi2_w0wa=+14.33, lnB(L/xi)=+4.32, lnB(w0wa/xi)=+6.88 | d0_mean=-1.55, P(d0<0)=0.961, P(>0.5)=0.027, P(>1)=0.020 [R=1.005]
    CDM +L+R7+fb : Om0=0.278+-0.034, h=0.678+-0.007, xi=3.08+-0.14, wX=-0.940+-0.075 (MAP=-0.918), xi+3wX=+0.260+-0.327 (MAP=+0.369, 95%:[-0.41,+0.81], P>0=0.779) | dchi2_L=-1.23, dchi2_w=-1.21 (1.10s), dchi2_w0wa=+13.77, lnB(L/xi)=+4.84, lnB(w0wa/xi)=+7.12 | d0_mean=-1.44, P(d0<0)=0.923, P(>0.5)=0.057, P(>1)=0.046 [R=1.007]

[CHECK 7 — SUITE D] Union3 Modeling & Dataset Robustness Matrix
  PR4_L_R7_fb     : Om0=0.270+-0.025, xi+3wX=+0.321+-0.230 (95%:[-0.16,+0.80], P>0=0.922) | dchi2_L=-1.57, dchi2_w=-1.50 (1.22s), lnB(L/xi)=+4.65
  ACTPR4_L_R7_fb  : Om0=0.283+-0.044, xi+3wX=+0.195+-0.422 (95%:[-0.91,+0.80], P>0=0.762) | dchi2_L=-1.04, dchi2_w=-1.03 (1.02s), lnB(L/xi)=+4.87
  ACT_L_Sag22_fb  : Om0=0.270+-0.037, xi+3wX=+0.332+-0.334 (95%:[-0.51,+0.90], P>0=0.851) | dchi2_L=-2.81, dchi2_w=-2.29 (1.51s), lnB(L/xi)=+4.17
  ComDE_L_R7      : Om0=0.271+-0.027, xi+3wX=+0.307+-0.243 (95%:[-0.21,+0.73], P>0=0.906) | dchi2_L=-1.47, dchi2_w=-1.44 (1.20s), lnB(L/xi)=+4.69
  LocH_L_R7_fb    : Om0=0.256+-0.028, xi+3wX=+0.459+-0.264 (95%:[-0.11,+0.93], P>0=0.958) | dchi2_L=-2.76, dchi2_w=-2.74 (1.65s), lnB(L/xi)=+4.10
  Stable_L_R7_fb  : Om0=0.270+-0.031, xi+3wX=+0.327+-0.287 (95%:[-0.35,+0.82], P>0=0.895) | dchi2_L=-1.23, dchi2_w=-1.21 (1.10s), lnB(L/xi)=+4.56
  ACT_L_only      : Om0=0.258+-0.045, xi+3wX=+0.444+-0.429 (95%:[-0.43,+1.18], P>0=0.828) | dchi2_L=-1.59, dchi2_w=-1.48 (1.22s), lnB(L/xi)=+4.27
  RSD7_only       : Om0=0.127+-0.019, xi+3wX=+1.967+-0.322 (95%:[+1.38,+2.56], P>0=1.000) | dchi2_L=-8.21, dchi2_w=-7.79 (2.79s), lnB(L/xi)=+1.26

==============================================================================
ALL 7 VERIFICATION CHECKS PASSED SUCCESSFULLY in 220.0s!
==============================================================================
```

## Sources

All sources listed below were opened and verified directly:

1. Z. Zhang, T. Xu, and Y. Chen, *Dynamical Dark Energy and the Unresolved Hubble Tension: Multi-model Constraints from DESI 2025 and Other Probes*, ApJ 999, 248 (2026), <https://arxiv.org/abs/2512.07281>.
2. A. Kandel, P. Channuie, E. Güdekli, and F. Atamurotov, *Testing the Direction of Dark Sector Interaction Using Late-Time Datasets*, Eur. Phys. J. C (2026), <https://arxiv.org/abs/2607.12283>.
3. M. B. Gavela, D. Hernández, L. López Honorez, O. Mena, and S. Rigolin, *Dark coupling*, JCAP 07, 034 (2009), <https://arxiv.org/abs/0901.1611>.
4. J. Väliviita, E. Majerotto, and R. Maartens, *Large-scale instability in interacting dark energy and dark matter fluids*, JCAP 07, 020 (2008), <https://arxiv.org/abs/0804.0232>.
5. T. Clemson, K. Koyama, G.-B. Zhao, R. Maartens, and J. Väliviita, *Interacting Dark Energy — constraints and degeneracies*, Phys. Rev. D 85, 043007 (2012), <https://arxiv.org/abs/1109.6234>.
6. M. van der Westhuizen, A. Abebe, and E. Di Valentino, *II. Non-Linear Interacting Dark Energy: Analytical Solutions and Theoretical Pathologies*, Phys. Dark Univ. 50, 102120 (2025), <https://arxiv.org/abs/2509.04494>.
7. D. Figueruelo, M. van der Westhuizen, A. Abebe, and E. Di Valentino, *Late-time Background Constraints on Linear and Non-linear Interacting Dark Energy after DESI DR2* (2026), <https://arxiv.org/abs/2601.03122>.
8. P. Lemos and A. Lewis, *CMB constraints on the early universe independent of late time cosmology*, Phys. Rev. D 107, 103505 (2023), <https://arxiv.org/abs/2302.12911>.
9. DESI Collaboration (M. Abdul Karim et al.), *DESI DR2 Results II: Measurements of Baryon Acoustic Oscillations and Cosmological Constraints*, Phys. Rev. D 112, 083515 (2025), <https://arxiv.org/abs/2503.14738>.
10. `SimpleMC` cosmological inference codebase (`ja-vazquez/SimpleMC`, master branch), <https://github.com/ja-vazquez/SimpleMC>; specifically `LCDMCosmology.py`, `BaseCosmology.py`, `DecayLCDMCosmology.py`, `SimpleCMBLikelihood.py`, `DESIBAOLikelihood.py`, `CompressedHDLikelihood.py`, `UNION3Likelihood.py`, `PantheonPlusSNLikelihood.py`, `cosmoApprox.py`, `DriverMC.py`, and `PostProcessing.py`.
11. N. Dalal, K. Abazajian, E. Jenkins, and A. V. Manohar, *Testing the Cosmic Coincidence Problem and the Nature of Dark Energy*, Phys. Rev. Lett. 87, 141302 (2001), <https://arxiv.org/abs/astro-ph/0105317>; Z.-K. Guo, N. Ohta, and S. Tsujikawa, Phys. Rev. D 76, 023508 (2007), <https://arxiv.org/abs/astro-ph/0702015>; Y. Chen et al., ApJ 711, 439 (2010), <https://arxiv.org/abs/1001.1489>.
12. S. Brieden, H. Gil-Marín, and L. Verde, *A tale of two (or more) $h$'s*, JCAP 04, 023 (2023), <https://arxiv.org/abs/2212.04522>; M. Moresco et al., ApJ 898, 82 (2020), <https://arxiv.org/abs/2003.07362>.
13. D. Brout et al., ApJ 938, 110 (2022), <https://arxiv.org/abs/2202.04077>; D. Rubin et al., *Union Through UNITY* (2023), <https://arxiv.org/abs/2311.12098>; B. Popovic et al. (DES-Dovekie, 2025), <https://arxiv.org/abs/2511.07517>.
14. F. J. Qu et al. (ACT Collaboration), ApJ 962, 112 (2024), <https://arxiv.org/abs/2304.05202>; M. S. Madhavacheril et al., ApJ 962, 113 (2024), <https://arxiv.org/abs/2304.05203>; J. Carron, M. Mirmelstein, and A. Lewis, JCAP 09, 039 (2022), <https://arxiv.org/abs/2206.07773>.
15. S. Alam et al. (eBOSS Collaboration), Phys. Rev. D 103, 083533 (2021), <https://arxiv.org/abs/2007.08991>; F. Beutler et al., MNRAS 423, 3430 (2012), <https://arxiv.org/abs/1204.4725>; B. Sagredo, S. Nesseris, and D. Sapone, Phys. Rev. D 98, 083543 (2018), <https://arxiv.org/abs/1806.10822>; A. B. Mantz et al., MNRAS 510, 131 (2022), <https://arxiv.org/abs/2111.09343>.
16. W. Hu and N. Sugiyama, ApJ 471, 542 (1996), <https://arxiv.org/abs/astro-ph/9510117>; D. J. Eisenstein and W. Hu, ApJ 496, 605 (1998), <https://arxiv.org/abs/astro-ph/9709112>.

## Comparison with known results

This submission is a revision of Physics Commons issue `#15004` (`https://github.com/OpenRSI-Foundation/physics-commons/issues/15004`), the only prior submission for PC-6492, incorporating all three reviewer requests (detailed in `CHANGES.md`).

| Study | Early+Late Treatment & Probes | Reported $\xi + 3w_X$ | Direction & Super-Hubble Stability | Model Preference |
|---|---|---|---|---|
| **Zhang, Xu & Chen (2026)** (`2512.07281`, Table 1 & Fig. 4) | `CAMB` + full Planck 2018 + Planck/ACT lensing + DESI DR2 + Pantheon+ | $-0.013^{+0.012}_{-0.011}$ (full); $-0.004 \pm 0.014$ (CMB+lens) | Negative (DE $\to$ DM); central $\mathbf{d}_0 = +0.394 < 1/2$ linearly stable (1$\sigma$ crosses $w_X = -1$) | $\Delta\chi^2_{\Lambda} = +0.5$, $\ln\mathcal{B}_{\Lambda/\xi} = +9.59$ |
| **Kandel et al. (2026)** (`2607.12283`, Table 2) | `SimpleMC` (`PLK18` + `rd_Brieden` at $\omega_{cb,0}$, BAO `cov+=9`, Eq. 151 no-rad) + DESI DR2 + CC + SNe | $-0.035 \pm 0.023$ (Union3); $-0.031 \pm 0.023$ (DES-Dovekie); $-0.029 \pm 0.022$ (Pantheon+); $-0.022 \pm 0.024$ (No-SN) | Negative (DE $\to$ DM); central $\mathbf{d}_0 = +0.172 < 1/2$ linearly stable ($82\%$–$88\%$ in $0 < \mathbf{d}_0 < 1/2$) | $\Delta(-\max\ln\mathcal{L}) = -4.26$, $\ln\mathcal{B}_{\Lambda/\xi} = +2.60$ (Union3) |
| **Figueruelo et al. (2026)** (`2601.03122`, Table 5, Non-linear IDE model 1) | Late-time background ONLY (SH0ES+Pantheon+ + DESI DR2 + CC + BBN; **no CMB**, **no growth/lensing**) | $+2.34 \pm 0.99$ ($\delta = -0.78 \pm 0.33$, $\Omega_{\mathrm{dm},0} = 0.083^{+0.044}_{-0.061}$) | Positive (DM $\to$ DE); *a priori* stable ($\mathbf{d}_0 < 0$) | Better $\Delta\chi^2$/AIC than $\Lambda$CDM (late-time only) |
| **This work (Suite A1 Controlled Ablation)** | Identical reproduced `SimpleMC` setup (`2607.12283`), changing **only** $\omega_{cb}, r_d \to \omega_{cb}^{\mathrm{early}}$ | $+1.36 \pm 0.42$ (Union3, MAP $+1.95$); $+1.07 \pm 0.49$ (DES-Dovekie); $+1.04 \pm 0.56$ (Pantheon+); $+1.03 \pm 0.54$ (No-SN) | **Flips to positive** (DM $\to$ DE, $P(>0) = 96.3\%$–$99.9\%$); *a priori* stable ($\mathbf{d}_0 < 0$) | $\Delta\chi^2_{\mathrm{A1}-\mathrm{A0}} = -0.58$ to $-3.55$ |
| **This work (Consistent BG only, Suite B)** | Consistent `CamSpec` $\omega_{bc}^{\mathrm{early}}$ + $r_s, r_d$ + standard DESI DR2 + CC + SNe (with radiation) | $+2.56 \pm 0.45$ ($3.58\sigma$, Union3 CDM); $+1.75 \pm 0.45$ ($3.01\sigma$, DES-Dovekie); $+1.52 \pm 0.53$ ($2.66\sigma$, Pantheon+) | Positive (DM $\to$ DE); *a priori* stable ($\mathbf{d}_0 = -2.16$); depletes $\Omega_{m0} \to 0.04$–$0.16$ | $\Delta\chi^2_{\Lambda} = -13.58$, $\ln\mathcal{B}_{\Lambda/\xi} = -0.92$ (Union3) |
| **This work (Full Consistent Early+Late, Suite C)** | Same + consistent linear perturbations, ACT DR6 CMB lensing, 7-pt RSD $f\sigma_8$ [+ Mantz cluster $f_b$] | **Union3:** $+0.58 \pm 0.57$ ($1.23\sigma$, CDM+L+R7); $+0.49 \pm 0.43$ ($1.09\sigma$, Tot+L+R7); $+0.26 \pm 0.33$ ($1.10\sigma$, CDM+L+R7+$f_b$). **No-SN:** $-0.10 \pm 0.55$ to $+0.15 \pm 0.59$ ($0.09\sigma$–$0.38\sigma$) | **Not distinguished from zero** ($0.09\sigma$–$1.42\sigma$); SN-combined hints positive ($w_X > -1, \mathbf{d}_0 < 0$); No-SN sits at $w_X < -1$ with no sign preference | $\ln\mathcal{B}_{\Lambda/\xi} = +3.37$ to $+5.01$ ($\Lambda$CDM strongly favored); $\ln\mathcal{B}_{w_0w_a/\xi} = +3.39$ to $+7.12$ |

**What is genuinely new:**
1. **Complete `SimpleMC` reconciliation and controlled ablation of `2607.12283`:** Identifying the four specific `SimpleMC` code behaviors that reproduce `2607.12283` Table 2 across DESI DR1 and DR2, and demonstrating via controlled ablation (changing only $\omega_{cb}$ and $r_d$ from $\omega_{cb,0}$ to $\omega_{cb}^{\mathrm{early}}$ inside that setup) that the negative sign is an artifact of evaluating early-Universe inputs at present-day $\omega_{cb,0}$.
2. **Algebraic proof of the Effective-EoS Sign-Flip Theorem (Theorem 2) and Routh–Hurwitz Super-Hubble Stability Thresholds (Theorem 3):** Proving $\mathrm{sign}(dw_{\mathrm{eff}}/dz) = -\mathrm{sign}(\xi + 3w_X)$ for all $\xi > 0, w_X < 0, \kappa > 0$, and deriving the super-Hubble linear stability determinant $\det(M_{\mathrm{geo}}) = 3(\hat c_{sX}^2 - w_X)(1 + q - 3\mathbf{d}_0)$ (thresholds $\mathbf{d}_0 > 2/3$ RD, $> 1/2$ MD vs Gavela et al.'s $\mathbf{d}_0 > 1$ strong-coupling runaway).
3. **Consistent joint early+late multi-probe analysis (background + CMB lensing + linear RSD $f\sigma_8$ + cluster $f_b$):** Showing across all four DESI DR2 + SN combinations and both coupling formulations that matter-depletion suppression of CMB lensing (and cluster $f_b$) collapses the $2.59\sigma$–$3.58\sigma$ background preference to $0.09\sigma$–$1.42\sigma$ (indistinguishable from zero, $\ln\mathcal{B}_{\Lambda/\xi} = +3.37$ to $+5.01$) while revealing a $\Delta\chi^2 = +6.39$ to $+14.33$ ($\ln\mathcal{B}_{w_0w_a/\xi} = +3.39$ to $+7.12$) penalty relative to uncoupled $w_0w_a$CDM.
