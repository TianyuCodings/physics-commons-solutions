# PC-9597: A joint Hubble constant from strongly lensed supernova time delays

# A Joint Hubble Constant from Strongly Lensed Supernova Time Delays (PC-009597)

## Result

Combining all four strong-lensing deflectors hosting multiply imaged supernovae with published time-delay $H_0$ measurements through December 2026 — **MACS J1149.5+2223 / SN Refsdal**, **PLCK G165.7+67.0 / SN H0pe**, **MACS J0138.0$-$2155 / SN Encore + SN Requiem** (treated jointly within a single deflector likelihood without double-counting sibling SNe or alternative reductions), and **PS1J0716+3821 / SN 2025wny ("SN Winny")** — in a cosmology-harmonized, correlated-systematic hierarchical Bayesian inference yields the following joint Hubble constant in flat $\Lambda$CDM (medians and 16th–84th percentile credible intervals, in $\mathrm{km\,s^{-1}\,Mpc^{-1}}$):

| Flat $\Lambda$CDM $\Omega_{\rm m}$ Prior | Joint Lensed-SN $H_0$ | Relative Half-Width | Comparison vs Matched TDCOSMO-2026 | Precision Ratio $\sigma_{\rm SN}/\sigma_{\rm QSO}$ |
|---|---|---:|---|---:|
| **DES-Dovekie** ($\Omega_{\rm m}=0.335\pm 0.016$, fiducial) | **$69.15^{+4.39}_{-4.15}$** | **6.17%** | $\Delta H_0 = +1.86\pm 4.88$, **$0.39\sigma$**, $\ln B_{01} = +2.01$ ($B_{01}=7.48$; $B_{40}=2.99$) vs $\Lambda$CDM1a ($71.1^{+2.4}_{-2.3}$) | **$1.82\times$** ($1.99\times$ vs $\Lambda$CDM4a) |
| **DESI-DR2 BAO** ($\Omega_{\rm m}=0.298\pm 0.009$) | **$69.25^{+4.39}_{-4.16}$** | **6.17%** | $\Delta H_0 = +2.40\pm 4.91$, **$0.50\sigma$**, $\ln B_{01} = +1.96$ ($B_{01}=7.09$; $B_{40}=2.83$) vs $\Lambda$CDM1b ($71.7^{+2.5}_{-2.3}$) | **$1.78\times$** ($1.95\times$ vs $\Lambda$CDM4b) |
| **Uniform** $\Omega_{\rm m}\in[0.05,0.50]$ ($D_{\Delta t}$ rescaling) | **$69.03^{+4.39}_{-4.15}$** | **6.18%** | $\Delta H_0 = +1.83\pm 5.60$, **$0.31\sigma$**, $\ln B_{01} = +1.94$ ($B_{01}=6.96$; $B_{40}=2.78$) vs U$\Lambda$CDM1 ($70.6^{+3.9}_{-3.1}$) | **$1.18\times$** ($1.12\times$ vs U$\Lambda$CDM4) |
| **Uniform** $\Omega_{\rm m}\in[0.05,0.50]$ (+ cluster multi-$z$ $\Omega_{\rm m}$ coupling) | **$68.79^{+4.50}_{-4.27}$** | **6.38%** | $\Delta H_0 = +2.07\pm 5.68$, **$0.35\sigma$**, $\ln B_{01} = +1.91$ ($B_{01}=6.75$; $B_{40}=2.70$) vs U$\Lambda$CDM1 | **$1.22\times$** |

Key quantitative answers to both parts of PC-009597:

1. **Internal population consistency**: The four lensed-SN deflectors are mutually consistent ($\chi^2 = 1.535$ raw and $1.084$ with independent systematics for $3\text{ dof}$, $\mathrm{PTE}=0.674$ and $0.781$; global internal Bayes factor $\ln B_{\rm int} = +3.369$, $B_{\rm int}=29.0$; largest pairwise offset Refsdal vs H0pe is $1.41\sigma$ raw / $1.08\sigma$ with independent systematics). Hyperprior marginalization over the uncalibrated shared cluster systematic scale $\sigma_{\rm clu,sh}$ yields $69.15^{+4.44}_{-4.21}$ (6.26%, $\mathcal{U}[0,7\%]$), $69.16^{+4.34}_{-4.14}$ (6.13%, Half-Normal scale 4%), and $69.13^{+4.53}_{-4.32}$ (6.40%, Half-Normal scale 5%).
2. **Consistency with quasar time-delay cosmography (YES)**: Under matched flat-$\Lambda$CDM $\Omega_{\rm m}$ priors, the joint lensed-SN posterior is fully consistent with **TDCOSMO-2026** across all priors ($0.31\sigma\text{--}0.59\sigma$; Bayes factors $\ln B_{01}=+1.80$ to $+2.01$ on $H_0\in[20,120]$ and $B_{40}=2.43\text{--}2.99$ on $[50,90]$) and across all 19 discrete systematic and published-reduction branches ($0.26\sigma\text{--}1.01\sigma$), as well as with the power-law TDCOSMO-1 benchmark ($74.2\pm 1.6$: $1.09\sigma$). Combining the statistically independent TDCOSMO-2026 baseline (11 quasars) and our 4 lensed-SN deflectors yields a **Joint Time-Delay Cosmography** constraint of **$H_0 = 70.58^{+2.09}_{-2.01}\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$ (2.91%)** under DES-Dovekie ($1.57\sigma$ from Planck 2018; $1.28\sigma$ from H0DN 2026) and **$71.05^{+2.12}_{-1.99}$ (2.89%)** under DESI-DR2 BAO.
3. **Comparable precision (NO under external $\Omega_{\rm m}$ priors; approaching parity in lensing-only U$\Lambda$CDM)**: Once unmodeled line-of-sight convergence ($\kappa_{\rm ext}$), residual mass-sheet degeneracy (MSD), and shared cluster-modeling systematics are propagated, the 4-deflector lensed-SN constraint (6.17%) is **$1.82\times$ broader** than TDCOSMO-2026 baseline (3.31%) and **$1.99\times$ broader** than TDCOSMO-2026+SLACS+SL2S (3.02%). An apparent precision advantage (2.10%, $0.58\times$) arises only from a naive fixed-mass-parametrization combination adopting Schuldt et al. (2026) without halo-profile, $\kappa_{\rm ext}$, or MSD uncertainties, which artificially induces $1.86\sigma$ tension with TDCOSMO-2026 and $4.57\sigma$ tension with H0DN 2026. By contrast, in lensing-only U$\Lambda$CDM ($\Omega_{\rm m}\sim\mathcal{U}(0.05,0.50)$), where TDCOSMO-2026 widens to 4.96% while cluster-dominated lensed SNe remain weakly sensitive to $\Omega_{\rm m}$, the precision ratio narrows to **$1.18\text{--}1.22\times$**.
4. **Analytical irreducible systematic floor**: Although the pure supernova time-delay statistical floor across the 4 deflectors is already **$1.36\%$**, generalized least-squares (GLS) analysis proves an irreducible cluster precision floor $\sigma_{\rm clu} > \sigma_{\rm clu,sh}$: cluster-lensed SNe alone cannot match TDCOSMO-2026's 3.3% precision for *any* sample size $N_{\rm clu}$ unless the shared cluster systematic bias is calibrated strictly below $\sigma_{\rm clu,sh} < 3.3\%$ (e.g., $\sigma_{\rm clu,sh}=2.0\%$ requires $N_{\rm clu}\ge 6\text{--}10$ at 6–8% per-cluster errors, or $3.01\text{--}3.32\%$ is already reachable with the existing 4 deflectors once SN Requiem image 2d arrives and cluster LOS/kinematic calibrations achieve $\sigma_{\rm clu,sh}\le 2.0\%$).

## Claim

`partial result`

This work resolves the open multi-deflector hierarchical combination problem across the complete December 2026 sample of strongly lensed supernovae with published time-delay $H_0$ measurements, harmonizes cosmological priors to TDCOSMO-2026, separates per-deflector from shared systematics, and quantitatively establishes both statistical consistency and the precision-parity gap (plus its analytical calibration threshold). It is classified as a **partial result** rather than a full solution because: (i) it operates on reconstructed multi-model deflector likelihoods from published summary tables rather than re-running raw pixel-level imaging, spectroscopic, and light-curve forward models simultaneously across all four deflectors; (ii) the shared cluster-profile and cluster-LOS selection bias scale $\sigma_{\rm clu,sh}$ is uncalibrated by end-to-end hydrodynamic cluster strong-lensing simulations and is therefore parameterized and marginalized over explicit hyperpriors; and (iii) the current $N=4$ deflector sample does not yet reach TDCOSMO-2026's $3.0\text{--}3.3\%$ precision under external $\Omega_{\rm m}$ priors.

## Which open part

Both **TDCOSMO-2026** (`arXiv:2610.14781`, Sect. 8.2) and **Treu (2026)** (`arXiv:2610.19598`, Sect. 4.5, Fig. 20, and Sect. 6) identify that four strongly lensed supernova deflectors have published $H_0$ measurements through late 2026 (SN Refsdal, SN H0pe, SN Encore/Requiem, and SN Winny) and explicitly state that a hierarchical multi-deflector combination accounting for correlated uncertainties has **not yet been carried out** (`2610.14781`, Sect. 8.2: *"As the number of supernovae with measured time delays increases, it will be beneficial to carry out a hierarchical analysis of the results to infer a combined estimate accounting for correlated uncertainties"*).

Specifically, prior to this work, three gaps remained open in the published record:

1. **Cosmology harmonization**: Nearly all lensed-SN papers fix $\Omega_{\rm m}=0.30$ in flat $\Lambda$CDM, whereas TDCOSMO-2026 adopts DES-Dovekie ($\Omega_{\rm m}=0.335\pm 0.016$), DESI-DR2 BAO ($\Omega_{\rm m}=0.298\pm 0.009$), or uniform $\Omega_{\rm m}\in[0.05,0.50]$.
2. **Propagation of unmodeled and shared systematics across heterogeneous deflector scales**: Published lensed-SN error budgets omit (to varying degrees) line-of-sight convergence $\kappa_{\rm ext}$ (random scatter and cluster-lensing selection bias), residual internal mass-sheet transformation (MST) parameters ($\lambda_{\rm int}$ for galaxy-scale SN Winny, which fixes $\xi\equiv\lambda_{\rm int}(1-\kappa_{\rm ext})=1$ despite sitting in a $M_{500}\approx 1.45\times 10^{14}\,M_\odot$ cluster candidate; residual multi-plane MSD and profile-family bias across cluster-scale lenses), and intra-deflector correlation (two sibling SNe Ia, Requiem and Encore, behind the single cluster MACS J0138, plus multiple independent re-analyses of the same deflectors).
3. **Formal consistency and precision-parity test against TDCOSMO-2026**: No published study has computed matched-cosmology Bayesian consistency ($\Delta H_0$, tail tension $\sigma$, Bayes factor $\ln B_{01}$) and precision-parity diagnostics ($\sigma_{\rm SN}/\sigma_{\rm QSO}$ and irreducible systematic floor) between the multi-deflector lensed-SN population and TDCOSMO-2026 while keeping the lensed-SN calibration statistically independent of time-delay quasars.

This work addresses all three open components on the current $N=4$ deflector sample. Full pixel-level multi-cluster joint modeling, hydrodynamic simulation calibration of $\sigma_{\rm clu,sh}$ and cluster LOS selection bias $\langle\kappa_{\rm ext}\rangle$, and larger future samples (e.g., Rubin/LSST, Roman, and the upcoming SN Requiem 2d, SN Encore 1d, and SN Helios reappearances) remain open for future observational and simulation campaigns.

## Derivation

### 1. Complete Deflector Census and Verbatim Published Inputs

Cross-checking `2610.14781` (Sect. 8.2), `2610.19598` (Sect. 4.5, Fig. 20), and `2610.12595` (Sect. 1), and auditing all 2025–2026 lensed-SN discovery papers (excluding iPTF16geu and SN Zwicky with $>40\%$ $H_0$ uncertainties from $\sim 1\text{ d}$ delays, SN 2022riv [`2604.11882`] and SN 2025mkn [`2604.07983`] without time-delay $H_0$, and SN Helios [`2609.30440`] and SN Ares [`2610.33161`] whose long-delay counterimages have not yet arrived), there are **four independent deflectors** with published time-delay $H_0$ posteriors through December 2026. Alternative published reductions of the same deflector share the same lensing potential and/or light-curve data and are **never combined**; each is analyzed strictly as a discrete sensitivity branch around a fiducial baseline chosen to maximize multi-model systematic coverage without omitting mass-profile flexibility:

| $k$ | Deflector ($z_{\rm d}$, Scale) | Supernova(e) ($z_{\rm s}$, Type) | Fiducial Source & Multi-Model Mixture (Verbatim, $\Omega_{\rm m}=0.30$) | Published $H_0$ [$\mathrm{km\,s^{-1}\,Mpc^{-1}}$] | Key Time-Delay Input (days) | Discrete Alternative Branches (Never Double-Counted) |
|---|---|---|---|---|---|---|
| 1 | **MACS J1149.5+2223** ($0.541$, cluster) | **SN Refsdal** ($1.489$, Type II) | Liu & Oguri (2025b, `2509.09979`, Table 1): 4 Jackknife-validated JWST GLAFIC models, equal weight: `m1` $64.2^{+3.0}_{-3.2}$, `m2` $63.1\pm 3.2$, `m3` $68.3^{+3.2}_{-3.4}$, `m4` $69.3^{+3.0}_{-3.2}$ | $66.0 \pm 4.3$ | $\Delta t_{\rm SX,S1} = 376.0^{+5.6}_{-5.5}$ (1.48%, Kelly+23) | Kelly+23 (`2305.06367`) 8-mod $64.8^{+4.4}_{-4.3}$ & 2-mod $66.6^{+4.1}_{-3.3}$ ($p_{50}=66.9$); Grillo+24 (`2401.10980`) $66.2^{+3.5}_{-3.2}$; Liu+26 (`2609.39796`) $65.9^{+3.5}_{-3.4}$; Schuldt+26 (`2610.12595`) $66.0^{+1.6}_{-1.8}$ (fixed $\Omega_{\rm m}$) / $65.0^{+2.0}_{-1.8}$ (free $\Omega_{\rm m}$) |
| 2 | **PLCK G165.7+67.0** ($0.348$, cluster) | **SN H0pe** ($1.783$, Type Ia) | Pascale et al. (2025, ApJ 979, 13 / `2403.18902`v2, Table 2 `phot+spec`): M1 GLAFIC $76.05^{+6.41}_{-6.01}$ ($w=0.19$), M4 MARS $93.96^{+15.02}_{-14.31}$ ($0.15$), M5 Chen+20 $74.54^{+5.11}_{-4.70}$ ($0.65$) | $75.7^{+8.1}_{-5.5}$ | Phot: $\Delta t_{a,b}=-116.60^{+10.83}_{-9.29}$, $\Delta t_{c,b}=-48.30^{+3.58}_{-3.97}$; Spec: $-122^{+43.7}_{-43.8}$, $-49.3^{+12.2}_{-14.7}$ (comb. 5.60%) | Pascale+25 v1 ($75.4^{+8.1}_{-5.5}$); Pascale+25 `TD-only` 6-mod mixture ($71.8^{+9.2}_{-8.1}$, no SN Ia mag); Grayling+25 (`2510.11719`, BayeSN-TD) `phot+spec` $66.8^{+13.4}_{-5.4}$ & `phot-only` $69.3^{+12.6}_{-7.8}$ |
| 3 | **MACS J0138.0$-$2155** ($0.336$, cluster) | **SN Encore + SN Requiem** ($1.949$, 2 sibling Type Ia in MRG-M0138) | Bazzanini et al. (2026, A&A 715, A162 / `2606.25205`, Table 1): Gravity.jl joint Encore+Requiem 3-halo evidence BMA: SPEMD $70.2^{+9.5}_{-7.9}$ ($\log Z=-195.17, w=0.791$), NFW $65.4^{+8.8}_{-7.3}$ ($-196.54, 0.201$), NIE $66.9^{+9.3}_{-7.8}$ ($-199.75, 0.008$) | $69.2^{+9.6}_{-8.0}$ | Encore $\Delta t_{\rm 1b,1a}=-39.8^{+3.9}_{-3.3}$ (9.05%, Pierel+26) + Requiem $\Delta t_{\rm 2a,2b}, \Delta t_{\rm 2c,2b}$ | Suyu+26 & Pierel+26 (`2509.12319`, `2509.12301`) 7-model blind Encore-only $66.9^{+11.2}_{-8.1}$; Meena+26 (`2610.15999`) ShaDes floor $\simeq 7\text{ d}$ ($\simeq 17.5\%$) on $\Delta t_{\rm 1b,1a}$ |
| 4 | **PS1J0716+3821** ($0.376$, binary galaxy G1+G2 in cluster candidate) | **SN 2025wny / "SN Winny"** ($2.0151$, Type I SLSN) | Mörtsell et al. (2026, `2608.28430`, Table 5): 5-filter isothermal ($\eta=2$, $\xi\equiv 1$) equal-wt mixture: F475W $70.2^{+6.8}_{-5.8}$, F625W $70.3^{+7.4}_{-5.3}$, F814W $60.1^{+5.6}_{-4.4}$, F115W $63.6^{+3.8}_{-3.4}$, F150W $69.4^{+6.0}_{-4.8}$ | $66.7^{+7.6}_{-6.3}$ | $\Delta t_{AD}=-65.7\pm 3.5$ (5.33%, dominant), $\Delta t_{AB}=-10.4\pm 1.7$, $\Delta t_{AC}=0.8\pm 2.1$, $\Delta t_{AE}=3.7\pm 8.8$ | Free-slope $\eta_{1,2}\in[1.6,2.4]$ 2-JWST-filter mixture (`F115W` $71.6^{+10.2}_{-6.4}$, `F150W` $70.1^{+6.6}_{-5.9} \to 70.8^{+8.2}_{-6.1}$); cluster overdensity $\langle\kappa_{\rm ext}\rangle=+0.05$; 3-cluster-only exclusion |

We independently verified that Mörtsell et al. (2026) adopted reference cosmology $\Omega_{\rm m}=0.30$ (flat $\Lambda$CDM) by computing the projected Einstein mass of G1 at $\theta_{\rm E,1}=1.59''$, $H_0=70$, $\Omega_{\rm m}=0.30$:
$$
M(<\theta_{\rm E,1}) = \frac{c^2}{4G}\frac{D_{\rm d}D_{\rm s}}{D_{\rm ds}}\theta_{\rm E,1}^2 = 4.613\times 10^{11}\,M_\odot,
$$
matching their published value $4.62^{+0.08}_{-0.07}\times 10^{11}\,M_\odot$ (`2608.28430`, Sect. 3.1). We also confirmed via Crossref (`doi:10.3847/1538-4357/ad9928`) and `2403.18902`v2 that the final ApJ 979, 13 SN H0pe `phot+spec` value is $75.7^{+8.1}_{-5.5}$ (and treat the v1 value $75.4^{+8.1}_{-5.5}$ as an explicit branch).

### 2. Physical Scaling Law, Cosmology Harmonization, and Likelihood Structure

For deflector $k$ at lens redshift $z_{{\rm d},k}$ and supernova redshift $z_{{\rm s},k}$, the observable arrival-time delay between images $i,j$ is
$$
\Delta t_{ij,k} = \frac{D_{\Delta t,k}(H_0,\Omega_{\rm m})}{c}\,\Delta\tau_{ij,k}^{\rm true} = \frac{d_{\Delta t}(z_{{\rm d},k}, z_{{\rm s},k}; \Omega_{\rm m})}{H_0}\,\xi_k\,\Delta\tau_{ij,k}^{\rm mod},
$$
where the dimensionless flat-$\Lambda$CDM time-delay distance is
$$
d_{\Delta t}(z_{\rm d},z_{\rm s};\Omega_{\rm m}) = (1+z_{\rm d})\frac{\tilde D_A(0,z_{\rm d};\Omega_{\rm m})\,\tilde D_A(0,z_{\rm s};\Omega_{\rm m})}{\tilde D_A(z_{\rm d},z_{\rm s};\Omega_{\rm m})}, \qquad \tilde D_A(z_1,z_2;\Omega_{\rm m}) = \frac{1}{1+z_2}\int_{z_1}^{z_2}\frac{dz}{\sqrt{\Omega_{\rm m}(1+z)^3 + 1 - \Omega_{\rm m}}},
$$
and $\xi_k = \lambda_{{\rm int},k}(1-\kappa_{{\rm ext},k})$ is the total multiplicative unmodeled mass-sheet transformation (combining external line-of-sight convergence $\kappa_{{\rm ext},k}$ and any residual internal profile transformation $\lambda_{{\rm int},k}$ not already marginalized inside the published model ensemble). Under a fixed reference cosmology $\Omega_{\rm m,ref}=0.30$ and implicit assumption $\xi_k = 1$, the published study infers $H_{0,k}^{\rm pub}$ from the ratio $\Delta\tau^{\rm mod}/\Delta t^{\rm obs}$; therefore, for true cosmological parameters $(H_0,\Omega_{\rm m})$ and physical mass-sheet factor $\xi_k$, the data $D_k$ depend on $(H_0,\Omega_{\rm m},\xi_k)$ solely through the effective published-scale parameter
$$
H_{{\rm eff},k}(H_0,\Omega_{\rm m},\xi_k) = \frac{H_0}{\xi_k}\,\mathcal{R}_k(\Omega_{\rm m}), \qquad \mathcal{R}_k(\Omega_{\rm m}) \equiv \frac{d_{\Delta t}(z_{{\rm d},k}, z_{{\rm s},k}; 0.30)}{d_{\Delta t}(z_{{\rm d},k}, z_{{\rm s},k}; \Omega_{\rm m})}.
$$

Because each original paper evaluated its likelihood under a flat prior on $H_0$ (e.g., $H_0\sim\mathcal{U}(20,120)$ in `2606.25205`, uniform priors across all four studies), the published normalized posterior $p_k^{\rm pub}(H)$ is directly proportional to the marginalized data likelihood $p(D_k \mid H_{{\rm eff},k}=H)$:
$$
p(D_k \mid H_0, \Omega_{\rm m}, \xi_k) \propto p_k^{\rm pub}\!\left(\frac{H_0\,\mathcal{R}_k(\Omega_{\rm m})}{\xi_k}\right).
$$
*Crucial algebraic check (absence of a spurious Jacobian)*: Because $D_k$ is fixed and the likelihood is a density in the *data* $D_k$ evaluated as a function of the parameters $(H_0,\Omega_{\rm m},\xi_k)$, changing parameters via $H_{\rm eff} = H_0 \mathcal{R}_k(\Omega_{\rm m})/\xi_k$ does **not** multiply the likelihood by a $|\partial H_{\rm eff}/\partial H_0| = \mathcal{R}_k/\xi_k$ Jacobian. (By contrast, transforming a probability density in $H_0$ at fixed $\xi_k$ would include that Jacobian, which would artificially bias $p(\xi_k \mid D_k)$ toward smaller $\xi_k$.) In Section `Verification`, we confirm this likelihood expression against an independent 6D forward Monte Carlo importance sampler to $\Delta\ln Z = 0.008$.

Evaluating $\mathcal{R}_k(\Omega_{\rm m})$ numerically in flat $\Lambda$CDM shows that shifting $\Omega_{\rm m}$ from $0.30$ to the DES-Dovekie mean $0.335$ changes $d_{\Delta t}$ by only **$-0.165\%$** (MACS J1149), **$-0.113\%$** (PLCK G165), **$-0.120\%$** (MACS J0138), and **$-0.144\%$** (PS1J0716), with logarithmic slopes $d\ln d_{\Delta t}/d\Omega_{\rm m} \in [-0.0408, -0.0273]$ (mean $-0.0334$). Across the entire range $\Omega_{\rm m}\in[0.20,0.40]$, $d_{\Delta t}(\Omega_{\rm m})/d_{\Delta t}(0.30)$ varies by less than $0.7\%$. For multi-source-plane clusters, changing $\Omega_{\rm m}$ also mildly shifts the cosmological family ratio $\Xi(z_{\rm d},z_1,z_2;\Omega_{\rm m}) = [D_{ds}(z_1)/D_s(z_1)]/[D_{ds}(z_2)/D_s(z_2)]$ with $d\ln\Xi/d\Omega_{\rm m} = -0.0675$ (MACS J1149, $z_1=1.24, z_2=3.70$) and $-0.0506$ (MACS J0138, $z_1=0.767, z_2=3.42$). Guided by Schuldt et al. (2026, `2610.12595` Table 1), where freeing $\Omega_{\rm m}$ shifts SN Refsdal by $-1.0\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$ ($\sim 1.5\%$) and adds $\sim 0.3\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$ in quadrature, we include an empirical cluster $\Omega_{\rm m}$-coupling test $\Delta\ln\mathcal{R}_k = c_{\rm clu}(\Omega_{\rm m}-0.30)$ with $c_{\rm clu}=-0.15$ under uniform $\Omega_{\rm m}\in[0.05,0.50]$.

### 3. Hierarchical Error Decomposition and Correlation Structure

To separate independent per-deflector uncertainties from shared/correlated systematics without contaminating the lensed-SN inference with quasar time-delay data, we decompose $\ln\xi_k$ into three physically motivated layers:
$$
\ln\xi_k = \epsilon_{{\rm ind},k} + \mathbf{1}_{k\in\mathcal{C}}\,s_{\rm clu} + s_{\rm all},
$$
where $\mathcal{C} = \{1,2,3\}$ indexes the three cluster-scale deflectors and $k=4$ is the galaxy-scale binary deflector PS1J0716 (SN Winny):

1. **Per-deflector published multi-model likelihood $p_k^{\rm pub}(H)$**: Reconstructed as the explicit published weighted mixture of component posteriors (4 models for Liu+25 Refsdal; 3 models for Pascale+25 H0pe `phot+spec`; 3 Bayesian-evidence-weighted halos for Bazzanini+26 MACS J0138; 5 filters for Mörtsell+26 SN Winny). Each component is parameterized by a smooth shifted log-normal matching its verbatim $(p_{16}, p_{50}, p_{84})$; we explicitly verify invariance against continuous two-piece normal and Azzalini skew-normal kernels.
2. **Independent unmodeled per-deflector systematics $\epsilon_{{\rm ind},k} \sim \mathcal{N}(\mu_{{\rm ind},k}, \sigma_{{\rm ind},k}^2)$**:
   - *Clusters ($k=1,2,3$)*: Each published cluster analysis omits random line-of-sight convergence scatter, which Treu (2026, `2610.19598`, Table 1) quotes at $\sigma_{\kappa,\rm clu} \approx 5\%$ per cluster. In addition, each cluster carries residual unmodeled profile/MSD or calibration uncertainty beyond its published multi-model ensemble: $\sigma_{\rm res} = 3\%$ for MACS J1149 (Liu+25 already spans NFW/PJE halos with a $5.1\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$ shift; Grillo+24 shows $\Delta H_0\le 1.4$ across $\{r,\kappa,\gamma\}$), $\sigma_{\rm res} = 3\%$ for PLCK G165 (Pascale+25 quotes $\sim 3\%$ field-SN Ia $m(z)$ interpolation systematic while magnifications bound $|\kappa_\lambda|\lesssim 0.05$), and $\sigma_{\rm res} = 5\%$ for MACS J0138 (Bazzanini+26 Gravity.jl omits an explicit $\kappa_0$ mass sheet whereas Ertl+25 `2503.09718` measured $\kappa_0 = 0.09^{+0.07}_{-0.12}$). Combining in quadrature gives fiducial $\sigma_{{\rm ind},k} = (5.83\%, 5.83\%, 7.07\%)$.
   - *Galaxy-scale SN Winny ($k=4$)*: Mörtsell et al. (2026) fixes $\xi_4\equiv 1$. To keep our lensed-SN posterior **100% statistically independent of TDCOSMO time-delay quasars**, we calibrate Winny's unmodeled galaxy-scale MST scatter using **SLACS-only** non-time-delay galaxy lenses from Knabel et al. (2026, cited verbatim in Treu 2026 `2610.19598`, Sect. 4.4: $\langle\lambda_{\rm int}\rangle = 1.01\pm 0.03$, intrinsic scatter $0.11\pm 0.03 \Rightarrow \sigma_{\rm MST,Winny} = \sqrt{0.03^2 + 0.11^2} = 11.4\%$), combined in quadrature with $\sigma_{\kappa,\rm env} = 5\%$ for its Wen & Han (2024) cluster-candidate environment ($M_{500}\approx 1.45\times 10^{14}\,M_\odot$, $\gamma_{\rm ext}\approx 0.10\text{--}0.15$), giving $\sigma_{{\rm ind},4} = \sqrt{0.114^2 + 0.05^2} = 12.45\%$. (Because TDCOSMO-2026+SLACS+SL2S shares SLACS kinematics weakly with Winny's 3% mean-$\lambda_{\rm int}$ error, we also verify strictly SLACS-free comparisons using the 3-cluster subset.)
3. **Shared/correlated cluster systematic $s_{\rm clu} \sim \mathcal{N}(\mu_{\rm clu,sh}, \sigma_{\rm clu,sh}^2)$**: Captures systematics common across all three cluster-scale lenses — shared parametric cluster-modeling conventions (dPIE/PIEMD scaling relations, BCG/member priors, thin-lens multi-plane approximations; Teodori 2026 `2602.02802`; Meena+26 `2610.15999`) and cluster lensing selection bias favoring LOS-aligned triaxial halos/filaments (`2610.19598` Table 1; Roche+26 `2608.30079`). Our fiducial adopts $\mu_{\rm clu,sh}=0$, $\sigma_{\rm clu,sh}=3.5\%$ (inducing pairwise cluster systematic correlation $\rho_{\rm sys} = \sigma_{\rm clu,sh}^2/(\sigma_{\rm clu,sh}^2+\sigma_{\rm ind,clu}^2) = 0.27$), and we systematically test $\sigma_{\rm clu,sh}\in[0\%, 7\%]$, non-zero selection bias $\langle\kappa_{\rm clu}\rangle=+0.03$ ($\mu_{\rm clu,sh}=\ln 0.97$), shared all-deflector systematics $\sigma_{\rm all}=1.0\%$, a full 2D $(\sigma_{\rm ind,clu},\sigma_{\rm clu,sh})$ grid, and hierarchical hyperprior marginalization over $\sigma_{\rm clu,sh}$.

### 4. Hierarchical Factorization and Deterministic Quadrature

Conditionally on $(H_0, \Omega_{\rm m}, s_{\rm clu}, s_{\rm all})$, the four deflectors are independent, so the 4-dimensional integral over $(\epsilon_{{\rm ind},1},\ldots,\epsilon_{{\rm ind},4})$ factorizes analytically into four 1D convolutions:
$$
p(D_{1:4} \mid H_0) = \iiint d\Omega_{\rm m}\,ds_{\rm clu}\,ds_{\rm all}\,p(\Omega_{\rm m})\,p(s_{\rm clu})\,p(s_{\rm all}) \prod_{k=1}^{4} \tilde L_k\!\left(\ln H_0 + \ln\mathcal{R}_k(\Omega_{\rm m}) - \mathbf{1}_{k\in\mathcal{C}} s_{\rm clu} - s_{\rm all}\right),
$$
where each 1D convolved likelihood is
$$
\tilde L_k(u) = \int_{-\infty}^{\infty} p_k^{\rm pub}\!\left(e^{u - \epsilon}\right)\mathcal{N}\!\left(\epsilon \mid \mu_{{\rm ind},k}, \sigma_{{\rm ind},k}^2\right) d\epsilon.
$$
We evaluate $\tilde L_k(u)$ via 61-point Gauss-Hermite quadrature on a 3000-point $\ln H$ grid over $[8, 300]\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$, and integrate over $(\Omega_{\rm m}, s_{\rm clu}, s_{\rm all})$ via 15–21-point Gauss-Hermite/Gauss-Legendre quadrature (31-point over $s_{\rm clu}$, 21-point over $s_{\rm all}$) on a 2001-point $H_0\in[20,120]$ grid under the uniform prior $\pi(H_0)=1/100$. Marginal posterior and Bayesian evidence $Z = \int p(D_{1:4}\mid H_0)\pi(H_0)\,dH_0$ follow deterministically without Monte Carlo noise.

### 5. Analytical GLS Structure, Irreducible Precision Floor, and Non-Gaussian Mixture Gain

In the Gaussian-in-$\ln H_0$ approximation with total per-deflector log-variances $v_k = \mathrm{Var}(\ln H_{0,k}^{\rm pub}) + \sigma_{{\rm ind},k}^2$ and shared cluster variance $\sigma_{\rm clu,sh}^2$, the $4\times 4$ covariance matrix is the rank-1 update $C = \mathrm{diag}(v_1,v_2,v_3,v_4) + \sigma_{\rm clu,sh}^2 \mathbf{e}_{\mathcal{C}}\mathbf{e}_{\mathcal{C}}^T$ ($\mathbf{e}_{\mathcal{C}}=(1,1,1,0)^T$). Applying the Sherman–Morrison formula yields the closed-form GLS variance and optimal weights:
$$
\sigma_{\ln H_0,\mathrm{GLS}}^2 = \left[\left(\sigma_{\rm clu,sh}^2 + P_{\mathcal{C},\mathrm{ind}}^{-1}\right)^{-1} + P_4\right]^{-1}, \qquad P_{\mathcal{C},\mathrm{ind}} \equiv \sum_{k=1}^{3} v_k^{-1}, \qquad P_4 \equiv v_4^{-1},
$$
with total cluster block precision $P_{\mathcal{C},\mathrm{eff}} = (\sigma_{\rm clu,sh}^2 + P_{\mathcal{C},\mathrm{ind}}^{-1})^{-1}$ and optimal galaxy-scale deflector weight
$$
w_4 = \frac{P_4}{P_{\mathcal{C},\mathrm{eff}} + P_4}, \qquad w_{k\in\mathcal{C}} = (1 - w_4)\frac{v_k^{-1}}{P_{\mathcal{C},\mathrm{ind}}}.
$$
Two structural consequences follow directly from these identities:

1. **Irreducible cluster floor theorem**: For any sample of $N_{\rm clu}$ clusters each with per-cluster fractional error $\sigma_{\rm per}$, $P_{\mathcal{C},\mathrm{eff}}^{-1} = \sigma_{\rm clu,sh}^2 + \sigma_{\rm per}^2/N_{\rm clu} > \sigma_{\rm clu,sh}^2$. Reaching target precision $\sigma_{\rm target} = 3.3\%$ (TDCOSMO-2026) from cluster-lensed SNe alone is mathematically impossible whenever $\sigma_{\rm clu,sh}\ge 3.3\%$, and for $\sigma_{\rm clu,sh} < 3.3\%$ requires at least
$$
N_{\rm clu} \ge \left\lceil \frac{\sigma_{\rm per}^2}{\sigma_{\rm target}^2 - \sigma_{\rm clu,sh}^2} \right\rceil.
$$
2. **Automatic weight reallocation to galaxy-scale lenses & non-Gaussian mixture gain**: As $\sigma_{\rm clu,sh}$ increases from $0\%$ to $7\%$, the optimal GLS weight of galaxy-scale SN Winny nearly doubles from $13.3\%$ to $25.5\%$ (`verify.py` Check 7) because Winny does not share the cluster-scale systematic. Furthermore, at $\sigma_{\rm clu,sh}=3.5\%$, the full non-Gaussian multi-model posterior achieves $69.15^{+4.39}_{-4.15}$ (**6.17%**) versus the Gaussian-in-$\ln H_0$ GLS approximation $69.28^{+4.72}_{-4.42}$ (**6.60%**): the multi-model likelihood retains Pascale+25's bimodal structure (sharp M5+M1 core around $\sim 75$ plus 15% M4 MARS tail at $94.0^{+15.0}_{-14.3}$), so overlapping with Refsdal, Encore+Requiem, and Winny suppresses the high-$H_0$ M4 tail rather than letting it inflate a single-Gaussian variance.

### 6. Consistency Metrics and Independence Check

For comparing our joint lensed-SN posterior $p_{\rm SN}(H_0)$ against an independent external probe $p_{\rm ext}(H_0)$ under a matched $\Omega_{\rm m}$ prior (uniform $H_0$ prior width $W = 100$ on $[20,120]$ and narrower sensitivity window $W_{40}=40$ on $[50,90]$), we compute:
- Posterior difference $\Delta H_0 = \mathbb{E}[H_{0,\rm ext}] - \mathbb{E}[H_{0,\rm SN}]$ with uncertainty $\sqrt{\mathrm{Var}(H_{0,\rm ext}) + \mathrm{Var}(H_{0,\rm SN})}$;
- Tail probability $P(H_{0,\rm ext} > H_{0,\rm SN}) = \int p_{\rm SN}(H)[1 - F_{\rm ext}(H)]\,dH$ and two-sided Gaussian-equivalent tension $N_\sigma = \Phi^{-1}\!\big(1 - \min\{P, 1-P\}\big)$ (so $P=0.8413 \leftrightarrow 1.00\sigma$);
- Bayesian consistency ratio (Bayes factor favoring a single shared $H_0$ over two distinct $H_0$ values under uniform prior width $W$),
$$
B_{01}(W) = W \int p_{\rm SN}(H)\,p_{\rm ext}(H)\,dH;
$$
- Precision ratio $\sigma_{\rm SN}/\sigma_{\rm ext}$ (ratio of posterior standard deviations).

Because both $p_{\rm SN}$ and $p_{\rm TDC}$ share the external DES-Dovekie $\Omega_{\rm m}=0.335\pm 0.016$ prior, we explicitly bound the induced shared-$\Omega_{\rm m}$ covariance: with mean $d\ln d_{\Delta t}/d\Omega_{\rm m} = -0.0334$, the $\Omega_{\rm m}$-induced standard deviation of $H_{0,\rm SN}$ is only $0.037\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$ (**0.0075%** of the SN variance), making the shared-$\Omega_{\rm m}$ coupling completely negligible under DES-Dovekie and DESI-DR2 BAO.

## Verification

All calculations, reconstructions, cross-checks, tables, and assertions are reproduced by the standalone zero-network script [`verify.py`](file:///workspace/submission/PC-009597/verify.py) (Python 3 using only standard library, `numpy`, and `scipy`), which passes all assertions with **exit code 0 in 12.59 s**.

### 1. Input Reconstruction and Numerical Validation
- **Published mixture reproduction** (`verify.py` Check 2): Reconstructed multi-model mixtures match all six published summaries within $\le 0.17\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$: Liu+25 Refsdal $66.17\pm 4.27$ (pub $66.0\pm 4.3$); Pascale+25 H0pe `phot+spec` $75.76^{+8.27}_{-5.51}$ (pub $75.7^{+8.1}_{-5.5}$) and `TD-only` $71.86^{+9.23}_{-8.12}$ (pub $71.8^{+9.2}_{-8.1}$); Bazzanini+26 MACS J0138 BMA $69.21^{+9.57}_{-8.01}$ (pub $69.2^{+9.6}_{-8.0}$); Mörtsell+26 Winny $\eta=2$ $66.67^{+7.46}_{-6.13}$ (pub $66.7^{+7.6}_{-6.3}$) and free $\eta$ $70.76^{+8.16}_{-6.06}$ (pub $70.8^{+8.2}_{-6.1}$). Kelly+23 5-quantile checks (`2.3, 16, 50, 84, 97.7%`) agree to $\le 0.2\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$.
- **Asymmetric likelihood-kernel invariance** (`verify.py` Check 6): Every component of the 4 fiducial mixtures has skewness ratio $\sigma_+/\sigma_- \le 1.396$ (below the half-normal ceiling $\approx 1.549$ of two-piece normal and skew-normal families). Replacing shifted log-normal (`69.152 +4.385 -4.150`, 6.17%) with continuous two-piece normal (`69.161 +4.401 -4.168`, 6.20%) or Azzalini skew-normal (`69.160 +4.390 -4.158`, 6.18%) shifts $H_0$ by $\le 0.009\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$.
- **Independent 6D forward Monte Carlo cross-check** (`verify.py` Check 6): Drawing $5\times 10^5$ independent samples directly from the 6D joint prior $(H_0,\Omega_{\rm m}, s_{\rm clu}, \epsilon_1,\epsilon_2,\epsilon_3,\epsilon_4)$ yields $H_0 = 69.164^{+4.338}_{-4.135}$ and $\ln Z = -15.0611$, agreeing with deterministic quadrature ($69.152^{+4.385}_{-4.150}$, $\ln Z = -15.0535$) to $0.012\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$ and $\Delta\ln Z = 0.0076$.
- **Sherman–Morrison algebraic identity** (`verify.py` Check 7): Closed-form GLS variance and weights match numerical $4\times 4$ matrix inversion to $<10^{-14}$ across all $\sigma_{\rm clu,sh}$.

### 2. Sequential Variance Decomposition & Leave-One-Out Robustness

| Sequential Step (DES-Dovekie, Fiducial Deflectors) | $H_0$ [$\mathrm{km\,s^{-1}\,Mpc^{-1}}$] | Posterior SD | Rel. Half-Width | $\Delta\mathrm{Var}$ [$(\mathrm{km\,s^{-1}\,Mpc^{-1}})^2$] |
|---|---:|---:|---:|---:|
| Step 0: Published posteriors only ($\Omega_{\rm m}=0.30$ fixed) | $69.06^{+2.63}_{-2.76}$ | 2.67 | 3.90% | $+7.12$ |
| Step 1: + Cosmology harmonization (DES-Dovekie) | $68.96^{+2.63}_{-2.76}$ | 2.66 | 3.90% | $-0.03$ |
| Step 2: + Galaxy-scale MST & env sys on Winny (12.45%) | $69.33^{+2.66}_{-2.85}$ | 2.74 | 3.97% | $+0.40$ |
| Step 3: + Indep cluster LOS & residual MST (5.83, 5.83, 7.07%) | $69.23^{+3.79}_{-3.64}$ | 3.72 | 5.36% | $+6.31$ |
| **Step 4: + Shared cluster bias (3.5%, FIDUCIAL)** | **$69.15^{+4.39}_{-4.15}$** | **4.28** | **6.17%** | **$+4.47$** |
| Step 5: + Shared all-deflector sys (1.0%) | $69.16^{+4.45}_{-4.20}$ | 4.33 | 6.25% | $+0.49$ |

Leave-one-out jackknife (`verify.py` Check 7) confirms no single deflector drives the consistency result: dropping Refsdal gives $71.45^{+5.66}_{-5.18}$ ($+2.30$); dropping H0pe gives $66.57^{+5.01}_{-4.69}$ ($-2.58$); dropping MACS J0138 gives $69.37^{+4.63}_{-4.39}$ ($+0.21$); dropping SN Winny gives $69.73^{+4.78}_{-4.52}$ ($+0.57$).

### 3. Sensitivity Across 19 Discrete Branches and 2D Correlation Grid

All 19 discrete modeling and systematic branches under DES-Dovekie (`verify.py` Check 9) remain within $0.26\sigma\text{--}1.01\sigma$ of TDCOSMO-2026 baseline ($71.1^{+2.4}_{-2.3}$):

| Discrete Branch (DES-Dovekie, $\Omega_{\rm m}=0.335\pm 0.016$) | Joint $H_0$ | Rel. % | vs TDCOSMO-2026 ($\sigma$, $\ln B_{01}$, $\sigma_{\rm SN}/\sigma_{\rm Q}$) |
|---|---:|---:|---|
| **Fiducial** (Liu+25, Pascale+25, Bazz+26, Winny iso; $\sigma_{\rm sh}=3.5\%$) | **$69.15^{+4.39}_{-4.15}$** | **6.17%** | **$0.39\sigma$, $+2.01$, $1.82\times$** |
| Shared cluster sys $\sigma_{\rm sh} = 0.0\%$ / $2.0\%$ / $5.0\%$ / $7.0\%$ | $69.23^{+3.79}_{-3.64}$ / $69.20^{+4.00}_{-3.82}$ / $69.09^{+4.89}_{-4.58}$ / $68.98^{+5.65}_{-5.22}$ | 5.36–7.88% | $0.42\sigma\text{--}0.35\sigma$, $+2.11\text{ to }+1.83$, $1.58\text{--}2.32\times$ |
| Alt Refsdal: Kelly+23 8-mod / Kelly+23 2-mod | $68.68^{+4.41}_{-4.15}$ / $69.30^{+4.35}_{-4.09}$ | 6.24% / 6.09% | $0.48\sigma$ ($+1.96$) / $0.36\sigma$ ($+2.03$) |
| Alt Refsdal: Grillo+24 ($\kappa_0,\gamma$) / Schuldt+26 (+5% halo +5% LOS) | $68.83^{+4.24}_{-3.98}$ / $68.76^{+4.22}_{-3.98}$ | 5.97% / 5.96% | $0.47\sigma$ ($+2.00$) / $0.48\sigma$ ($+2.00$) |
| Alt H0pe: Pascale+25 v1 (75.4) / Pascale+25 `TD-only` | $69.08^{+4.34}_{-4.05}$ / $67.52^{+4.58}_{-4.37}$ | 6.07% / 6.63% | $0.41\sigma$ ($+2.01$) / $0.70\sigma$ ($+1.80$) |
| Alt H0pe: Grayling+25 BayeSN-TD `phot+spec` / `phot-only` | $65.96^{+4.47}_{-4.05}$ / $66.54^{+4.63}_{-4.29}$ | 6.46% / 6.70% | $1.01\sigma$ ($+1.52$) / $0.88\sigma$ ($+1.64$) |
| Alt M0138: Suyu+26 7-mod Encore-only / Bazz+26 + Meena+26 ShaDes (17.5%) | $68.75^{+4.41}_{-4.16}$ / $69.29^{+4.52}_{-4.28}$ | 6.24% / 6.36% | $0.47\sigma$ ($+1.97$) / $0.35\sigma$ ($+2.00$) |
| Alt Winny: Mörtsell+26 free $\eta$ (70.8) / overdense $\langle\kappa_{\rm ext}\rangle=+0.05$ | $69.76^{+4.40}_{-4.16}$ / $68.64^{+4.36}_{-4.13}$ | 6.13% / 6.19% | $0.27\sigma$ ($+2.06$) / $0.50\sigma$ ($+1.97$) |
| Cluster-only 3 deflectors (strictly SLACS-free) | $69.73^{+4.78}_{-4.52}$ | 6.67% | $0.26\sigma$, $+1.99$, $1.98\times$ |
| Shared cluster LOS selection bias $\langle\kappa_{\rm clu}\rangle=+0.03$ | $67.38^{+4.27}_{-4.04}$ | 6.16% | $0.76\sigma$, $+1.80$, $1.77\times$ |

Across the entire 2D sensitivity grid $\sigma_{\rm clu,ind}\in\{0\%,3\%,5.8\%,8\%\} \times \sigma_{\rm clu,sh}\in\{0\%,2\%,3.5\%,5\%,7\%\}$ (`verify.py` Check 12), the joint median stays within $68.93\text{--}69.28\ \mathrm{km\,s^{-1}\,Mpc^{-1}}$, tension vs TDCOSMO-2026 stays within $0.34\sigma\text{--}0.61\sigma$, and the precision ratio $\sigma_{\rm SN}/\sigma_{\rm QSO}$ spans $1.13\times$ (zero unmodeled systematics) to $2.43\times$ ($\sigma_{\rm ind}=8\%,\sigma_{\rm sh}=7\%$).

### 4. Precision-Parity Milestone Forecast

Using the verbatim published delay errors ($1.48\%$ Refsdal, $5.60\%$ H0pe, $9.05\%$ Encore, $5.33\%$ Winny), the pure SN time-delay floor is **$1.36\%$** ($3.55\%$ excluding Refsdal). Even after SN Requiem image 2d (expected 2027) and JWST Cycle 3 H0pe monitoring reduce per-cluster published errors to $(3.0\%, 7.5\%, 3.0\%)$, uncalibrated LOS/MSD systematics ($\sigma_{\rm sh}=3.5\%$) still limit the 4-deflector precision to **$5.18\%$** ($5.46\%$ cluster-only). Reaching TDCOSMO-2026's 3.3% precision requires $\sigma_{\rm clu,sh}<3.3\%$: e.g., calibrated cluster LOS + Winny IFS kinematics with $\sigma_{\rm clu,sh}=2.0\%$ ($1.0\%$) reaches **$3.32\%$** (**$3.01\%$**) using the existing 4 deflectors, whereas cluster-only samples at 6% (8%) per-cluster error require $N_{\rm clu}\ge 6$ ($10$) at $\sigma_{\rm clu,sh}=2.0\%$, $N_{\rm clu}\ge 20$ ($34$) at $\sigma_{\rm clu,sh}=3.0\%$, and $N_{\rm clu}=\infty$ for $\sigma_{\rm clu,sh}\ge 3.3\%$ (`verify.py` Check 11).

## Sources

Only primary sources opened and directly inspected in this study are listed below:

1. **TDCOSMO Collaboration (2026a)**, *TDCOSMO 2026: A 3% measurement of the Hubble constant from strong lensing and JWST kinematics*, [arXiv:2610.14781](https://arxiv.org/abs/2610.14781) (Table 1, Sect. 5, Sect. 8.1–8.2; also source for verbatim Planck 2018 $67.4\pm 0.5$, H0DN 2026 $73.50\pm 0.81$, and TDCOSMO-1 $74.2\pm 1.6$).
2. **TDCOSMO Collaboration (2026b)**, *TDCOSMO 2026: new insights on the Hubble tension from strong lensing time delays*, [arXiv:2610.14881](https://arxiv.org/abs/2610.14881).
3. **TDCOSMO Collaboration (2025)**, *TDCOSMO 2025: Cosmological constraints from strong lensing time delays*, A&A 704, A63, [arXiv:2506.03023](https://arxiv.org/abs/2506.03023), `doi:10.1051/0004-6361/202555801` (TDCOSMO-1 uniform $\Omega_{\rm m}\in[0.05,0.5]$ cosmology confirmation).
4. **Treu, T. (2026)**, *Cosmology with strong gravitational lenses*, [arXiv:2610.19598](https://arxiv.org/abs/2610.19598) (Table 1 cluster LOS systematics, Sect. 4.4 Knabel et al. 2026 SLACS $\lambda_{\rm int}=1.01\pm 0.03$ & scatter $0.11\pm 0.03$, Sect. 4.5 Fig. 20, Sect. 6).
5. **Kelly, P. L. et al. (2023)**, *Constraints on the Hubble constant from Supernova Refsdal's reappearance*, Science 380, abh1322, [arXiv:2305.06367](https://arxiv.org/abs/2305.06367), `doi:10.1126/science.abh1322` (SN Refsdal time delays, 8-model & 2-model quantiles, SH0ES $73.04\pm 1.04$ benchmark).
6. **Grillo, C. et al. (2024)**, *Cosmography with Supernova Refsdal through time-delay cluster lensing: independent measurements of the Hubble constant and the cosmological matter density*, A&A 684, L23, [arXiv:2401.10980](https://arxiv.org/abs/2401.10980), `doi:10.1051/0004-6361/202449278`.
7. **Liu, Y. & Oguri, M. (2025a)**, *Assessing the effect of mass-model assumptions on measuring the Hubble constant from the cluster-lensed supernova Refsdal*, [arXiv:2402.13476](https://arxiv.org/abs/2402.13476).
8. **Liu, Y. & Oguri, M. (2025b)**, *The Hubble constant from the improved lens modeling of cluster-lensed supernova Refsdal*, [arXiv:2509.09979](https://arxiv.org/abs/2509.09979) (Table 1, 4 Jackknife-validated JWST GLAFIC models).
9. **Liu, Y. & Oguri, M. (2026)**, *Effects of a central dark matter core on time-delay cosmography with galaxy clusters*, [arXiv:2609.39796](https://arxiv.org/abs/2609.39796).
10. **Schuldt, S. et al. (2026)**, *Narrowing down the Hubble constant value by exploiting the extended surface brightness of the SN Refsdal host galaxy*, [arXiv:2610.12595](https://arxiv.org/abs/2610.12595) (Table 1, fixed vs free $\Omega_{\rm m}$).
11. **Pascale, M. et al. (2025)**, *SN H0pe: The First Measurement of $H_0$ from a Multiply-Imaged Type Ia Supernova, Discovered by JWST*, ApJ 979, 13, [arXiv:2403.18902](https://arxiv.org/abs/2403.18902)v2, `doi:10.3847/1538-4357/ad9928` (Tables 1–2).
12. **Agrawal, A. et al. (2026)**, *Testing Lens Models of PLCK G165.7+67.0 Using Lensed SN H0pe*, ApJ 1002, 187, [arXiv:2510.07637](https://arxiv.org/abs/2510.07637), `doi:10.3847/1538-4357/ae5f65`.
13. **Grayling, M. et al. (2025)**, *BayeSN-TD: Time Delay and $H_0$ Estimation for Lensed SN H0pe*, [arXiv:2510.11719](https://arxiv.org/abs/2510.11719).
14. **Ertl, S. et al. (2025)**, *Cosmology with supernova Encore in the strong lensing cluster MACS J0138$-$2155*, [arXiv:2503.09718](https://arxiv.org/abs/2503.09718) (MACS J0138 explicit mass-sheet constraint $\kappa_0 = 0.09^{+0.07}_{-0.12}$).
15. **Pierel, J. D. R. et al. (2026)**, *Cosmology with supernova Encore in the strong lensing cluster MACS J0138$-$2155: Time delays & Hubble constant measurement*, [arXiv:2509.12301](https://arxiv.org/abs/2509.12301).
16. **Suyu, S. H. et al. (2026)**, *Cosmology with supernova Encore in the strong lensing cluster MACS J0138$-$2155: Lens model comparison and $H_0$ measurement*, A&A 708, A291, [arXiv:2509.12319](https://arxiv.org/abs/2509.12319), `doi:10.1051/0004-6361/202557235`.
17. **Bazzanini, L. et al. (2026)**, *A new $H_0$ measurement with SNe Requiem and Encore using `Gravity.jl`*, A&A 715, A162, [arXiv:2606.25205](https://arxiv.org/abs/2606.25205), `doi:10.1051/0004-6361/202661611` (Table 1, 3-halo Bayesian evidence BMA).
18. **Mörtsell, E. et al. (2026)**, *Follow-up of SN 2025wny V: Lens Modelling and Cosmography of a Strongly Lensed Superluminous Supernova*, [arXiv:2608.28430](https://arxiv.org/abs/2608.28430) (Tables 3 & 5, Sect. 3.1).
19. **Meena, A. K. et al. (2026)**, *How much can shape degeneracies affect the Hubble constant measurement?*, [arXiv:2610.15999](https://arxiv.org/abs/2610.15999) (ShaDes $\simeq 7\text{ d}$ floor on SN Encore).
20. **Xie, Y.-S. et al. (2025)**, *CURLING - II. Improvement on the $H_0$ Inference from Pixelized Cluster Strong Lens Modeling*, [arXiv:2510.07131](https://arxiv.org/abs/2510.07131).
21. **Teodori, L. (2026)**, *The approximate gravitational lensing multiple plane mass sheet degeneracy*, [arXiv:2602.02802](https://arxiv.org/abs/2602.02802); **Roche, C. et al. (2026)**, *Host Dependence and Line-of-Sight Effects on Galaxy-Galaxy Strong Lensing in Clusters*, [arXiv:2608.30079](https://arxiv.org/abs/2608.30079).
22. **2026 non-$H_0$ lensed-SN census checks**: Dhanasingham et al. (2026, SN 2022riv, [arXiv:2604.11882](https://arxiv.org/abs/2604.11882)), Lemon et al. (2026, SN 2025mkn, [arXiv:2604.07983](https://arxiv.org/abs/2604.07983)), Fujimoto et al. (2026, SN Helios, [arXiv:2609.30440](https://arxiv.org/abs/2609.30440)), Larison et al. (2026, SN Ares, [arXiv:2610.33161](https://arxiv.org/abs/2610.33161)).

## Comparison with known results

Every external comparison below is reproduced directly by [`verify.py`](file:///workspace/submission/PC-009597/verify.py) (Check 10) under identical cosmological priors:

| External Probe (Matched Flat-$\Lambda$CDM $\Omega_{\rm m}$ Prior) | External $H_0$ | $\Delta H_0 = H_{0,\rm ext}-H_{0,\rm SN}$ | Tension ($N_\sigma$) | $\ln B_{01}$ ($B_{100}$, $B_{40}$) | $\sigma_{\rm SN}/\sigma_{\rm ext}$ | Joint $H_0$ (Rel. %) |
|---|---:|---:|---:|---:|---:|---:|
| **TDCOSMO-2026 baseline** ($\Lambda$CDM1a, DES-Dovekie) | $71.1^{+2.4}_{-2.3}$ | $+1.86\pm 4.88$ | **$0.39\sigma$** | $+2.01$ ($7.48, 2.99$) | **$1.82\times$** | **$70.58^{+2.09}_{-2.01}$ (2.91%)** |
| **TDCOSMO-2026+SLACS+SL2S** ($\Lambda$CDM4a, DES-Dovekie) | $71.3^{+2.2}_{-2.1}$ | $+2.06\pm 4.79$ | **$0.44\sigma$** | $+2.01$ ($7.45, 2.98$) | **$1.99\times$** | **$70.81^{+1.95}_{-1.87}$ (2.70%)** |
| **TDCOSMO-2026** ($\Lambda$CDM1b, DESI-DR2 BAO) | $71.7^{+2.5}_{-2.3}$ | $+2.40\pm 4.91$ | **$0.50\sigma$** | $+1.96$ ($7.09, 2.83$) | **$1.78\times$** | **$71.05^{+2.12}_{-1.99}$ (2.89%)** |
| **TDCOSMO-2026+SLACS+SL2S** ($\Lambda$CDM4b, DESI-DR2 BAO) | $72.2^{+2.2}_{-2.2}$ | $+2.80\pm 4.81$ | **$0.59\sigma$** | $+1.92$ ($6.79, 2.72$) | **$1.95\times$** | **$71.54^{+1.98}_{-1.97}$ (2.76%)** |
| **TDCOSMO-2026 U$\Lambda$CDM1** ($\Omega_{\rm m}\sim\mathcal{U}[0.05,0.50]$) | $70.6^{+3.9}_{-3.1}$ | $+1.83\pm 5.60$ | **$0.31\sigma$** | $+1.94$ ($6.96, 2.78$) | **$1.18\times$** | **$69.76^{+2.74}_{-2.41}$ (3.69%)** |
| **TDCOSMO-2026+SLACS+SL2S U$\Lambda$CDM4** ($\mathcal{U}[0.05,0.50]$) | $72.1^{+4.1}_{-3.4}$ | $+3.28\pm 5.74$ | **$0.56\sigma$** | $+1.80$ ($6.07, 2.43$) | **$1.12\times$** | **$70.65^{+2.80}_{-2.53}$ (3.77%)** |
| **TDCOSMO-1 Power-Law** ($\lambda_{\rm int}\equiv 1$, $\mathcal{U}[0.05,0.50]$) | $74.2\pm 1.6$ | $+5.03\pm 4.57$ | **$1.09\sigma$** | $+1.52$ ($4.55, 1.82$) | $2.67\times$ | $73.56^{+1.51}_{-1.51}$ (2.06%) |
| **Planck 2018 CMB** (flat $\Lambda$CDM) | $67.4\pm 0.5$ | $-1.89\pm 4.30$ | **$0.42\sigma$** | $+2.16$ ($8.70, 3.48$) | $8.55\times$ | $67.40^{+0.50}_{-0.50}$ (0.74%) |
| **SH0ES** (Riess et al. 2022) | $73.04\pm 1.04$ | $+3.75\pm 4.40$ | **$0.85\sigma$** | $+1.79$ ($6.01, 2.41$) | $4.11\times$ | $72.80^{+1.01}_{-1.01}$ (1.39%) |
| **H0DN 2026** (Hubble Constant Distance Network) | $73.50\pm 0.81$ | $+4.21\pm 4.35$ | **$0.96\sigma$** | $+1.70$ ($5.46, 2.18$) | $5.28\times$ | $73.33^{+0.80}_{-0.80}$ (1.09%) |

Additional key comparisons with the published record:
- **Strictly SLACS-free cross-check**: Excluding SN Winny (whose MST scatter uses SLACS-only kinematics) yields a strictly SLACS-free 3-cluster SN posterior of $69.73^{+4.78}_{-4.52}$, consistent with TDCOSMO-2026+SLACS+SL2S at **$0.30\sigma$** ($\ln B_{01}=+1.99$, joint $70.96^{+1.98}_{-1.90}$) under DES-Dovekie and **$0.44\sigma$** ($\ln B_{01}=+1.93$, joint $71.72^{+2.01}_{-2.00}$) under DESI-DR2 BAO.
- **Comparison with naive uncorrected combinations**: Ignoring unmodeled cluster LOS, residual MSD, and galaxy MST systematics gives $69.06^{+2.63}_{-2.76}$ (3.90%, $1.11\times$ TDCOSMO-2026) using Liu+25 Refsdal, $68.45^{+2.83}_{-2.73}$ (4.06%) using Kelly+23 8-model Refsdal, and a misleadingly narrow **$66.85^{+1.35}_{-1.46}$ (2.10%, $0.58\times$ TDCOSMO-2026)** if Schuldt+26's fixed-mass-parametrization Refsdal posterior ($66.0^{+1.6}_{-1.8}$) is combined naively — artificially creating $1.86\sigma$ tension with TDCOSMO-2026 and $4.57\sigma$ tension with H0DN 2026. Once the omitted halo-profile and LOS uncertainties are restored to Schuldt+26, the joint result shifts back to $68.76^{+4.22}_{-3.98}$ (5.96%, $0.48\sigma$ vs TDCOSMO-2026), confirming Treu's (2026) warning that single-parametrization cluster posteriors understate true systematic uncertainty.
- **Comparison with individual published lensed-SN studies**: Our joint $H_0 = 69.15^{+4.39}_{-4.15}$ (6.17%) improves upon every individual published multi-model deflector posterior (Refsdal 6.5–6.7%, H0pe 9.0–14.4%, MACS J0138 12.7–14.4%, Winny 10.4%) while sitting squarely at the midpoint between early-universe CMB ($67.4\pm 0.5$, $0.42\sigma$) and local distance-ladder H0DN ($73.50\pm 0.81$, $0.96\sigma$). Combining all 15 independent time-delay deflectors (11 TDCOSMO-2026 quasars + 4 lensed-SN deflectors, DES-Dovekie) sharpens time-delay cosmography from 3.31% to **2.91%** ($70.58^{+2.09}_{-2.01}$, $1.57\sigma$ from Planck 2018 and $1.28\sigma$ from H0DN 2026).
- **Earlier Physics Commons submissions**: Searching `OpenRSI-Foundation/physics-commons` issues for `PC-9597` and `PC-009597` returned zero prior submissions. Relative to the published record (individual single-deflector measurements by Kelly+23, Grillo+24, Liu+25, Schuldt+26, Pascale+25, Grayling+25, Suyu+26, Bazzanini+26, and Mörtsell+26, and the reviews in TDCOSMO-2026 `arXiv:2610.14781` and Treu 2026 `arXiv:2610.19598`), what is new here is: (1) the first cosmology-harmonized, correlated-systematic hierarchical multi-deflector inference combining all four observed deflectors without double-counting; (2) the matched-$\Omega_{\rm m}$ Bayesian consistency and precision-parity quantification against TDCOSMO-2026 (including a strictly SLACS-free 3-cluster cross-check and the 15-deflector joint TDC value); and (3) the analytical Sherman–Morrison derivation of the irreducible cluster systematic floor $\sigma_{\rm clu} > \sigma_{\rm clu,sh}$ and required sample-size/calibration threshold for precision parity.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-139 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
