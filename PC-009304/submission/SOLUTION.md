# Escaping Ionizing Efficiency of UV-Faint Galaxies During Reionization (PC-009304)

## Result

Combining the JWST/NIRSpec bright-galaxy ($M_{\rm UV} < -18$) escaping ionizing efficiency anchor and error budget from Giovinazzo et al. (2026b, arXiv:2607.22834), deep GLIMPSE UV luminosity functions measured without turnover to $M_{\rm UV} = -12$ (Atek et al. 2026, arXiv:2604.23823; Chemerynska et al. 2026, arXiv:2509.24881), clumping-independent $z = 5.0\text{--}6.0$ Ly$\alpha$-forest ionizing emissivities (Gaikwad et al. 2023, arXiv:2304.02038; Becker et al. 2021, arXiv:2103.16610), and $z = 5.3\text{--}15$ reionization histories ($x_{\rm HI}(z)$ and $\tau_{\rm CMB}$) swept across the full 2024--2026 intergalactic medium (IGM) clumping bracket $C_{\rm eff} \in [1, 12]$ — with **full joint propagation of bright-sample anchor, UVLF, and observational emissivity/reionization uncertainties** — we establish honest two-sided numerical bounds on the faint-end ($-18 < M_{\rm UV} \le -12$) arithmetic population mean $\langle \xi_{\rm ion} f_{\rm esc}\rangle$ and its magnitude slope $\gamma \equiv d\log_{10}\langle\xi_{\rm ion} f_{\rm esc}\rangle / dM_{\rm UV}$, together with a statistical, selection-bias, and dust-attenuation audit of all seven primary sources:

1. **Inversion and error-band replication of the JWST bright-sample anchor:** Dividing Table 2 $\dot{n}_{\rm ion}(z)$ by the Table 1 double-power-law $\rho_{\rm UV}(z; M_{\rm UV} < -13)$ in Giovinazzo et al. (2026b) recovers an arithmetic population mean $\log_{10}(\langle\xi_{\rm ion} f_{\rm esc}\rangle_{\rm G26}/\mathrm{Hz\,erg^{-1}}) = 24.630 \pm 0.013$ across $z = 5\text{--}13$. This lies $+0.180\,\mathrm{dex}$ ($1.52\times$) above their factorized product $\log_{10}(0.10 \times 10^{25.45}) = 24.450$ due to positive correlation and Jensen skewness in their bimodal picket-fence posteriors, and $+0.98\,\mathrm{dex}$ above the sample median ($\approx 23.65$). Propagating their Table 2 $\pm 1\sigma$ combined bright-anchor + UVLF uncertainty ($\pm 0.09\,\mathrm{dex}$ at $z = 5\text{--}8$, rising to $\pm 0.17\text{--}0.35\,\mathrm{dex}$ at $z = 10\text{--}15$) through the $C = 3$, $M_{\rm lim} = -13$ reionization ODE reproduces both their central neutral fractions and their published $1\sigma$ bands ($x_{\rm HI}(6) = 0.00^{+0.12}_{-0.00}$ in Planck 2018 cosmology and $0.00^{+0.11}_{-0.00}$ in their cosmology, matching their published $0.00^{+0.14}_{-0.00}$ — already above $x_{\rm HI}(6) = 0.05$ within $1\sigma$).
2. **Clumping-independent $z = 5.0\text{--}6.0$ bounds on faint-galaxy efficiency (with full error propagation):** In the observed GLIMPSE UVLF to $M_{\rm lim} = -12$, faint galaxies ($-18 < M_{\rm UV} \le -12$) supply $65.5\%$ of $\rho_{\rm UV}$ at $z=6$ and $72.2\%$ at $z=7$ ($66.8\%$ in Atek et al. 2026 Schechter). Anchored to $\log_{10}\Xi_{\rm bright} = 24.63$ (dust-uncorrected convention) and propagating both Gaikwad et al. (2023) emissivity errors and Giovinazzo et al. (2026b) Table 2's $0.09\,\mathrm{dex}$ combined anchor+UVLF uncertainty via $200{,}000$-draw Monte Carlo (and analytic log-space quadrature), the $z = 6.0$ faint-to-bright efficiency ratio $\mathcal{R}_{\rm fb} \equiv \langle\Xi\rangle_{\rm faint}/\langle\Xi\rangle_{\rm bright}$ is bounded independently of IGM clumping to $\mathcal{R}_{\rm fb} \le 0.82$ ($84\%$, $+1\sigma$), $\le 1.20$ ($95\%$), and $\le 1.44$ ($97.7\%$, $+2\sigma$; expanding to $\le 1.51\text{--}1.70$ at $+2\sigma$ when adding $0.05\text{--}0.10\,\mathrm{dex}$ bright-sample systematic uncertainty, or $\le 1.52$ under explicit decomposed $\sigma_\alpha = 0.08$, $\sigma_{\rm br} = 0.04$, $\sigma_{\rm anc} = 0.03\,\mathrm{dex}$). **Flat persistence ($\mathcal{R}_{\rm fb} = 1$) is NOT rejected at $z = 6.0$**: it sits at only $1.31\sigma$ ($P(\mathcal{R}_{\rm fb} \ge 1) = 9.5\%$ with $0.09\,\mathrm{dex}$ error; $1.15\text{--}1.27\sigma$ with $0.05\text{--}0.10\,\mathrm{dex}$ anchor systematics; analytic log-space $Z = 1.26\sigma$ at $M_{\rm lim} = -12$ and $1.02\sigma$ at $M_{\rm lim} = -13$). Across $z = 5.5\text{--}5.8$, flat persistence sits at $1.42\text{--}1.56\sigma$ ($97.7\%$ UL $\mathcal{R}_{\rm fb} \le 1.33\text{--}1.42$), and Becker et al. (2021) gives $0.82\sigma$ at $z = 5.1$ ($97.7\%$ UL $\le 2.20$) and is unconstraining at $z = 6.0$ ($\le 31.1$). Only post-reionization $z = 5.0$ Gaikwad et al. (2023) with zero redshift evolution approaches $2.0\sigma$ ($2.02\sigma$, dropping to $1.94\sigma$ with the $0.05\,\mathrm{dex}$ H$\alpha$/SED offset and $1.07\sigma$ with Giovinazzo et al.'s $+0.09(z-7)$ redshift slope). Conversely, **strong faint-end brightening ($\mathcal{R}_{\rm fb} \gtrsim 1.5\text{--}1.8$ at $z = 6.0$) is ruled out at $> 2\sigma$ independently of clumping** under Gaikwad et al. (2023). Restoring dust attenuation to the bright-end UVLF integral monotonically tightens the $z = 6.0$ $84\%$ ($97.7\%$) propagated bound: `none` $0.81$ ($1.52$) $>$ `Meurer99` $0.64$ ($1.29$, $1.60\sigma$ against flat) $>$ `SMC` $0.35$ ($0.84$, $2.27\sigma$) $>$ `Calzetti18` $-0.07$ ($0.22$, $3.62\sigma$).
3. **Withdrawal of flat-persistence rejection and error-propagated two-sided slope bounds ($\gamma$):** While holding the central anchor ($\log_{10}\Xi_{\rm bright} = 24.63$) and central UVLF fixed ($u = 0$) yields negative conditional upper limits $\gamma_{\max}(x_6 \ge 0.05) = -0.074\text{ to }-0.055$ (`G26` DPL) and $-0.115\text{ to }-0.092\,\mathrm{dex\,mag}^{-1}$ (`B21+A26+C26`) under the four radiation-hydrodynamics (RHD) clumping models (`LUMINA`, `Madau24`, `C3`, `THESAN1`), **propagating the published bright-anchor and UVLF uncertainties withdraws any statistically significant rejection of flat persistence ($\gamma = 0$)**:
   - At Giovinazzo et al. (2026b)'s fiducial depth $M_{\rm lim} = -13$ (`G26` DPL, Table 2 $\sigma(z)$), all four RHD clumping models allow flat persistence within $1.22\text{--}1.55\sigma$ ($\Delta\chi^2_{\rm prof}(\gamma = 0) = 1.49\text{--}2.39$, $95\%$ profile CIs $[-0.46, +0.02]$ to $[-0.35, +0.03]$, $P(x_{\rm HI}(6) \ge 0.05) = 20.1\text{--}30.0\%$).
   - Even at the deeper GLIMPSE limit $M_{\rm lim} = -12$ (`G26` DPL, `dust = none`), the anchor shift required for flat persistence to satisfy $x_{\rm HI}(6) = 0.05$ ($0.10\text{--}0.13\,\mathrm{dex}$) is only $1.14\text{--}1.48\sigma$ of Giovinazzo et al. Table 2's $0.09\,\mathrm{dex}$ error. Propagating Table 2 $\sigma(z)$ relaxes $\gamma_{\max}(x_6 \ge 0.05)$ to **$+0.024\text{ to }+0.036\,\mathrm{dex\,mag}^{-1}$** at $-2\sigma$ (allowing $\gamma = 0$, with $P(x_{\rm HI}(6) \ge 0.05) = 7.9\text{--}13.6\%$ and $95\text{th}$ percentile $x_{\rm HI}(6) = 0.097\text{--}0.152$), reduces joint 11-observable profile tension against $\gamma = 0$ from $\Delta\chi^2 = 13.5\text{--}14.6$ ($u=0$) to **$3.15\text{--}4.40$** ($1.77\text{--}2.10\sigma$; $95\%$ profile CIs reaching $+0.00$ for `Madau24`, `C3`, `THESAN1`), and drops every RHD model to **$1.48\text{--}1.79\sigma$** ($\Delta\chi^2_{\rm prof} = 2.20\text{--}3.21$, $95\%$ CIs reaching $+0.00\text{ to }+0.02$) once Giovinazzo et al.'s documented $0.05\,\mathrm{dex}$ H$\alpha$-vs-SED systematic is included (or $1.00\text{--}1.26\sigma$ with a $0.10\,\mathrm{dex}$ anchor systematic). Under elevated clumping (`C6.2`, `C12`), flat persistence is fully consistent ($\Delta\chi^2_{\rm prof} = 0.10$, $0.32\sigma$ at `C6.2`, $P(x_6 \ge 0.05) = 56.9\%$).
   - **What remains robustly ruled out after full error propagation is steep faint-end brightening ($\gamma > 0$):** even at $-2\sigma$ in anchor+UVLF normalization, $x_{\rm HI}(6) \ge 0.05$ bounds $\gamma \le +0.024\text{ to }+0.036\,\mathrm{dex\,mag}^{-1}$ ($\mathcal{R}_{\rm fb}(z=7) \le 1.19\text{--}1.30$) under RHD clumping (`G26` DPL; $\le -0.004\text{ to }+0.010$ for `B21+A26+C26`), $\gamma \le +0.081$ at `C6.2`, and $\gamma \le +0.133$ even at $C = 12$ (`G26`; $\le +0.124$ `B21+A26+C26`); $x_{\rm HI}(7) \ge 0.25$ forces $\gamma \le +0.196$ at $C=12, -2\sigma$, and Planck $+2\sigma$ $\tau_{\rm CMB} \le 0.0690$ forces $\gamma \le +0.205\text{ to }+0.220$ under RHD clumping and $\le +0.288$ at $C = 12, -2\sigma$. Conversely, $z = 5.3$ completion ($x_{\rm HI}(5.3) \le 0.05$) bounds $\gamma \ge -0.507\text{ to }-0.389$ ($u=0$) under RHD clumping, tightening at $C = 12$ to $\gamma \ge -0.024$ ($u=0$) and $\gamma \ge -0.196$ ($u = +2\sigma$), leaving steep declining models (`THESAN-ZOOM` $\gamma_{\rm obs} = -0.270$, `JWST-RF` $\gamma_{\rm obs} = -0.220$) strongly disfavored at $C = 12$ even after profiling UVLF errors ($\chi^2_{\rm prof} = 53.1\text{--}60.6$).
4. **Withdrawal of quantile-based covariance bound, catalog audits, and intrinsic-vs-observed dust-slope reconciliation:** We **withdraw** the variance-identity covariance bound previously derived from Summerfield et al. (2026, arXiv:2606.14671, Fig. 1) and all conclusions relying on it (including the $-0.337\,\mathrm{dex}$ covariance-shifted model in Pillar 3). Summerfield et al.'s quoted `0.829 dex` ($f_{\rm esc}$) and `0.628 dex` ($\dot{N}_{\rm ion,esc}$) are **bin-averaged 16th--84th percentile half-widths** across heteroscedastic $M_{\rm UV}$ bins, not standard deviations, and we prove by explicit discrete and smooth continuous counterexamples (including strictly positive covariance $\mathrm{Cov}(X,Y) > 0$) that $h_{68}(X+Y) < h_{68}(Y)$ implies no distribution-free bound on $\mathrm{Cov}(X, Y)$. Instead, our valid Pillar 2 results establish: (a) transforming Summerfield et al. (2026) from observed $M_{\rm UV,obs}$ to intrinsic $L_{1500,{\rm int}}$ via the GLIMPSE $\beta(M_{\rm UV})$ relation (Jecmen et al. 2026, arXiv:2601.19995) flattens the bright-end ($-21 \le M_{\rm UV} \le -18$) slope of `JWST-RF` from $-0.220$ to $-0.090$ (`Calzetti18`, i.e., Reddy et al. 2018 Table 3 Calzetti+00), $-0.132$ (`Meurer99`), or $-0.155\,\mathrm{dex\,mag}^{-1}$ (`SMC`), largely bridging the discrepancy with Giovinazzo et al. (2026b)'s flat bright sample while leaving the faint-end ($-18 < M_{\rm UV} \le -12$) decline genuinely intrinsic at $\gamma_{\rm int} = -0.220\text{ to }-0.226$ (`JWST-RF`) and $-0.270\text{ to }-0.276\,\mathrm{dex\,mag}^{-1}$ (`THESAN-ZOOM`); and (b) direct catalog audits isolate the $+0.781\,\mathrm{dex}$ arithmetic-vs-median gap and $74.2\%$ single-outlier dominance (ID 13607) in Saxena et al. (2024, Tables 2 & 4), the $1.22\text{--}1.80\times$ mean/median skewness in Jecmen et al. (2026, Table 4), the $+0.134\,\mathrm{dex\,mag}^{-1}$ H$\beta$ flux-limit selection bias in Korber et al. (2026, Table D.1), and the running-median vs arithmetic-mean distinction in `MEGATRON` (Choustikov et al. 2026, Fig. 5).

## Claim

partial result

## Which open part

Direct observations of escaping Lyman-continuum photons at $z > 6$ are blocked by neutral IGM opacity, so no model-independent direct measurement of $\langle\xi_{\rm ion} f_{\rm esc}\rangle(M_{\rm UV} > -18)$ is currently possible. We establish error-propagated two-sided numerical bounds on $\langle\xi_{\rm ion} f_{\rm esc}\rangle$ and its faint-end slope $\gamma$ across the 2024--2026 UVLF, bright-sample anchor, Ly$\alpha$-forest, CMB, dust, and clumping parameter space, show honestly that current anchor+UVLF+emissivity uncertainties allow flat persistence ($\gamma = 0$) within $1\text{--}2\sigma$ while firmly ruling out steep faint-end brightening ($\gamma \gtrsim +0.04$ under RHD clumping, $\gamma \gtrsim +0.13$ even at $C = 12$), and reconcile the methodological offsets (dust denominator, skewness, selection bias, and invalid quantile-variance inference) across the seven primary papers.

This work directly addresses the remaining open question of PC-009304: *"How does the population mean of $\xi_{\rm ion} f_{\rm esc}$ depend on rest-frame absolute UV magnitude $M_{\rm UV}$ in galaxies fainter than about $-18$? In particular, does the lack of a clear trend in the brighter JWST spectroscopic sample persist at these faint magnitudes?"*

The seven listed primary sources settled (i) simulation-dependent zoom-in predictions of median $\dot{N}_{\rm esc}(M_{\rm UV})$ across feedback suites (Choustikov et al. 2026, arXiv:2611.15931), (ii) a simulation-trained Random Forest predictor evaluated against observed $M_{\rm UV,obs}$ in JADES photometry (Summerfield et al. 2026, arXiv:2606.14671), (iii) sensitivity tests of three discrete $f_{\rm esc}$ models inside the GRUMPY semi-analytic framework (Wu et al. 2025/2026, arXiv:2511.07543), (iv) bright-sample ($M_{\rm UV} < -18$) NIRSpec picket-fence estimates with an unverified flat extrapolation below $-18$ (Giovinazzo et al. 2026b, arXiv:2607.22834), (v) faint-end metallicity decline with assumed constant $f_{\rm esc} = 14\%$ (Korber et al. 2026, arXiv:2601.19989), (vi) photometric $\beta(M_{\rm UV})$ flattening mapped through a low-$z$ $f_{\rm esc}(\beta)$ calibration (Jecmen et al. 2026, arXiv:2601.19995), and (vii) a bright-dominated sample of 17 JADES Ly$\alpha$ emitters (Saxena et al. 2024, arXiv:2306.04536). None of these studies placed error-propagated continuous two-sided bounds on the faint-end arithmetic population mean $\langle\xi_{\rm ion} f_{\rm esc}\rangle(M_{\rm UV} > -18)$ or slope $\gamma$ anchored to the JWST bright spectroscopic sample and turnover-free GLIMPSE UVLF to $M_{\rm UV} = -12$, nor systematically audited the skewness, selection-bias, and intrinsic-vs-observed luminosity transformations separating these seven analyses.

## Derivation

### 1. Definitions, Inversion, and Error-Band Replication of the Bright-Sample Anchor

For galaxies at redshift $z$, let $\dot{N}_{\rm esc}$ be the rate of escaping stellar ionizing photons ($E > 13.6\,\mathrm{eV}$) before IGM absorption, $L_{1500,{\rm int}}$ the intrinsic (dust-corrected) monochromatic luminosity at rest-frame $1500\,\text{\AA}$, and $L_{1500,{\rm obs}} = 10^{-0.4 A_{\rm UV}} L_{1500,{\rm int}}$ the observed (dust-attenuated) luminosity corresponding to AB magnitude $M_{\rm UV}$ via $L_{1500}(M_{\rm UV}) = 4\pi (10\,\mathrm{pc})^2 \cdot 10^{-0.4(M_{\rm UV} + 48.60)}$. The intrinsic escaping ionizing efficiency is
$$\Xi_{\rm int} \equiv \xi_{\rm ion} f_{\rm esc} = \frac{\dot{N}_{\rm esc}}{L_{1500,{\rm int}}} \quad [\mathrm{Hz\,erg^{-1}}].$$
Given an observed (dust-uncorrected) UV luminosity function $\Phi_{\rm obs}(M_{\rm UV}, z)$, the comoving cosmic ionizing photon emissivity is
$$\dot{n}_{\rm ion}(z) = \int_{-\infty}^{M_{\rm lim}} \Phi_{\rm obs}(M, z)\, L_{1500,{\rm obs}}(M)\, \left\langle \frac{\dot{N}_{\rm esc}}{L_{1500,{\rm obs}}} \middle| M, z \right\rangle dM = \int_{-\infty}^{M_{\rm lim}} \Phi_{\rm obs}(M, z)\, L_{1500,{\rm obs}}(M)\, \left\langle 10^{+0.4 A_{\rm UV}}\,\Xi_{\rm int} \middle| M, z \right\rangle dM.$$
Two structural properties follow directly: (a) the cosmic ionizing budget strictly weighs the **arithmetic (linear-space) population mean** $\langle \Xi \mid M, z\rangle$ rather than medians or geometric means, and (b) convolving an observed UVLF $\Phi_{\rm obs}$ directly with intrinsic $\Xi_{\rm int}$ omits the bright-end dust factor $10^{+0.4 A_{\rm UV}(M)} \ge 1$ whenever bright galaxies suffer nonzero attenuation.

To establish the bright-sample ($M_{\rm UV} < -18$) anchor and its uncertainty from Giovinazzo et al. (2026b, arXiv:2607.22834), we integrate their Table 1 double-power-law (DPL) UVLF,
$$\Phi_{\rm DPL}(M) = \frac{10^{\log_{10}\phi^*}}{10^{0.4(M - M^*)(\alpha + 1)} + 10^{0.4(M - M^*)(\beta + 1)}},$$
down to their adopted integration limit $M_{\rm lim} = -13$ and compare $\rho_{\rm UV}(z; M < -13) = \int_{-24}^{-13} \Phi_{\rm DPL}(M,z)\, L_{1500}(M)\, dM$ against their Table 2 published $\log_{10}\dot{n}_{\rm ion}(z)$ and $1\sigma$ uncertainties:

| $z$ | $\log_{10}\rho_{\rm UV}(<-13)$ | $\log_{10}\dot{n}_{\rm ion}$ (Table 2) | $\log_{10}(\dot{n}_{\rm ion}/\rho_{\rm UV})$ | $f_{\rm faint}(-18\text{ to }-13)$ | $f_{\rm faint}(-18\text{ to }-12)$ |
|---:|---:|---:|---:|---:|---:|
| 5 | 26.498 | $51.12^{+0.09}_{-0.09}$ | 24.622 | 0.490 | 0.525 |
| 6 | 26.419 | $51.05^{+0.09}_{-0.09}$ | 24.631 | 0.614 | 0.655 |
| 7 | 26.197 | $50.83^{+0.09}_{-0.09}$ | 24.633 | 0.683 | 0.722 |
| 8 | 26.006 | $50.64^{+0.09}_{-0.09}$ | 24.634 | 0.689 | 0.728 |
| 9 | 25.820 | $50.47^{+0.09}_{-0.10}$ | 24.650 | 0.702 | 0.742 |
| 10 | 25.650 | $50.27^{+0.17}_{-0.17}$ | 24.620 | 0.714 | 0.755 |
| 11 | 25.450 | $50.10^{+0.20}_{-0.18}$ | 24.650 | 0.719 | 0.761 |
| 12 | 25.267 | $49.88^{+0.32}_{-0.27}$ | 24.613 | 0.731 | 0.774 |
| 13 | 25.078 | $49.70^{+0.33}_{-0.27}$ | 24.622 | 0.737 | 0.779 |
| 14 | 24.897 | $49.41^{+0.34}_{-0.28}$ | 24.513 | 0.749 | 0.792 |
| 15 | 24.722 | $49.30^{+0.35}_{-0.29}$ | 24.578 | 0.760 | 0.804 |

Across $z = 5\text{--}13$, the implied constant arithmetic population mean is $\log_{10}\langle\xi_{\rm ion} f_{\rm esc}\rangle_{\rm G26} = 24.630 \pm 0.013$ (noting Table 2 prints $49.41$ at $z=14$ while their Fig. 7 plots $\approx 49.52$). Critically, the recovered joint mean $24.630$ exceeds the factorized product of their quoted sample averages ($\langle f_{\rm esc}\rangle = 0.10$, $\log_{10}\xi_{\rm ion} = 25.45 \implies 24.450$) by $+0.180\,\mathrm{dex}$ ($1.52\times$). Moreover, their statement that $\sim 20\%$ of galaxies produce $\sim 87\%$ of $\dot{n}_{\rm ion}$ fixes the two-cloud arithmetic means via $0.20\langle\Xi\rangle_{\rm strong} = 0.87\langle\Xi\rangle_{\rm tot}$ and $0.80\langle\Xi\rangle_{\rm weak} = 0.13\langle\Xi\rangle_{\rm tot}$, yielding $\log_{10}\langle\Xi\rangle_{\rm strong} = 25.27$ and $\log_{10}\langle\Xi\rangle_{\rm weak} = 23.84$.

**Uncertainty budget and Table 2 error-band replication:** Giovinazzo et al. (2026b, Sec. 4–5 & Fig. 8) propagate correlated UVLF parameter chains ($10^3$ draws) jointly with the individual 1,428-galaxy $\xi_{\rm ion} f_{\rm esc}$ posteriors, obtaining a combined $1\sigma$ uncertainty on $\log_{10}\dot{n}_{\rm ion}(z)$ of $\pm 0.09\,\mathrm{dex}$ across $z = 5\text{--}8$ (rising to $+0.09/-0.10$ at $z=9$, $\pm 0.17$ at $z=10$, $+0.20/-0.18$ at $z=11$, and $\sim 0.27\text{--}0.35\,\mathrm{dex}$ at $z=12\text{--}15$). Independently, Atek et al. (2026, arXiv:2604.23823, Table 2) report $\log_{10}\rho_{\rm UV}(z\sim 7; M < -12) = 26.34 \pm 0.09$ (our integral: $26.338$; faint fraction $0.668$ to $-12$ and $0.628$ to $-13$), Giovinazzo et al. (2026a, arXiv:2507.01096, Table 3) report binned bright-sample $\langle f_{\rm esc}\rangle = 0.12 \pm 0.01$ ($\sim 0.03\,\mathrm{dex}$ statistical error across the full sample, consistent with the narrow fixed-UVLF band in Giovinazzo et al. 2026b Fig. 8), and Giovinazzo et al. (2026b, Sec. 2.5 & Sec. 6) document an additional $0.05\,\mathrm{dex}$ H$\alpha$-vs-SED systematic offset plus potential spectroscopic line-emitter selection bias toward higher $\xi_{\rm ion}$ (cf. Simmonds et al. 2024b's $\sim 0.1\text{--}0.2\,\mathrm{dex}$ spectroscopic vs mass-complete offset). Integrating the standard volume-averaged ionization ODE with Giovinazzo et al. Table 2's $\dot{n}_{\rm ion}(z) \pm 1\sigma$ ($M_{\rm lim} = -13$, $C = 3$) reproduces both their central values and their published $1\sigma$ neutral-fraction bands to $\le 0.02$:

| $z$ | Our ODE (Planck18, $C=3$) | Our ODE (G26 cosmo, $C=3$) | Giovinazzo+26b Table 2 (GLIMPSE) |
|---:|:---|:---|:---|
| 6 | $0.00^{+0.12}_{-0.00}$ | $0.00^{+0.11}_{-0.00}$ | $0.00^{+0.14}_{-0.00}$ |
| 7 | $0.50^{+0.10}_{-0.13}$ | $0.50^{+0.10}_{-0.13}$ | $0.51^{+0.10}_{-0.12}$ |
| 8 | $0.75^{+0.06}_{-0.07}$ | $0.75^{+0.06}_{-0.07}$ | $0.76^{+0.06}_{-0.08}$ |
| 9 | $0.88^{+0.04}_{-0.05}$ | $0.88^{+0.04}_{-0.05}$ | $0.88^{+0.04}_{-0.06}$ |
| 10 | $0.94^{+0.02}_{-0.04}$ | $0.94^{+0.02}_{-0.04}$ | $0.94^{+0.03}_{-0.04}$ |

with $\tau_{\rm CMB} = 0.0528\,[0.0495, 0.0569]$ ($z_{99} = 6.11\,[5.85, 6.38]$) in Planck 2018 cosmology and $0.0512\,[0.0480, 0.0553]$ ($z_{99} = 6.13\,[5.86, 6.40]$) in G26 cosmology. Crucially, at $z = 6$, Giovinazzo et al.'s own flat model already reaches $x_{\rm HI}(6) = 0.11\text{--}0.14$ at $-1\sigma$ in $\dot{n}_{\rm ion}$ — well above the $0.05$ late-reionization floor.

---

### 2. Pillar 1A: Clumping-Independent $z = 5.0\text{--}6.0$ Ly$\alpha$-Forest Bounds (Full Error Propagation)

Splitting the ionizing emissivity integral at $M_{\rm UV} = -18$ yields the exact identity
$$\dot{n}_{\rm ion}(z) = \rho_{\rm UV,bright}(z)\,\langle\Xi\rangle_{\rm bright}(z) + \rho_{\rm UV,faint}(z)\,\langle\Xi\rangle_{\rm faint}(z), \qquad \mathcal{R}_{\rm fb}(z) \equiv \frac{\langle\Xi\rangle_{\rm faint}(z)}{\langle\Xi\rangle_{\rm bright}(z)} = \frac{\dot{n}_{\rm ion}^{\rm obs}(z) - \rho_{\rm UV,bright}(z)\,\langle\Xi\rangle_{\rm bright}(z)}{\rho_{\rm UV,faint}(z)\,\langle\Xi\rangle_{\rm bright}(z)}.$$
Because $\dot{n}_{\rm ion}^{\rm obs}(z)$ is inferred directly from the $z = 5\text{--}6$ quasar Ly$\alpha$ forest via $\dot{n}_{\rm ion} \propto \Gamma_{\rm HI}/\lambda_{\rm mfp}$ without invoking a global recombination clumping factor, this relation is completely independent of $C_{\rm eff}(z)$.

We confront this identity at $M_{\rm lim} = -12$ with both primary Ly$\alpha$-forest emissivity datasets:
- **Gaikwad et al. (2023, arXiv:2304.02038, Table 3):** fluctuating-UVB `EX-CITE` inference giving $\dot{n}_{\rm ion}/10^{51} = 0.563^{+0.352}_{-0.207}$ ($z=5.0$), $0.587^{+0.417}_{-0.149}$ ($z=5.5$), $0.609^{+0.420}_{-0.141}$ ($z=5.8$), and $0.701^{+0.357}_{-0.191}\,\mathrm{s^{-1}\,cMpc^{-3}}$ ($z=6.0$).
- **Becker et al. (2021, arXiv:2103.16610, Sec. 4.2):** local-source approximation giving $\log_{10}(\dot{n}_{\rm ion}/10^{51}) = 0.00^{+0.16}_{-0.17}$ ($68\%$, $+0.32/-0.33$ $95\%$) at $z = 5.1$ and $+0.54^{+0.43}_{-0.31}$ ($68\%$, $+1.08/-0.62$ $95\%$) at $z = 6.0$ (see also D'Aloisio et al. 2026, arXiv:2611.38158, on fluctuating-UVB vs local-source systematics).

Unlike the previous submission, which held $\rho_{\rm UV}$ and $\Xi_{\rm bright}$ fixed, we propagate **all three uncertainty sources simultaneously** via deterministic $N = 200{,}000$-draw Monte Carlo (with two-piece normals matching published asymmetric observational $1\sigma$ intervals) across four progressive error tiers, cross-checked against analytic log-space quadrature:
1. `Fixed anchor+UVLF (0.00 dex)`: observational emissivity error only (baseline reference).
2. `G26 Tab2 total (0.09 dex)`: published combined UVLF + bright-sample anchor uncertainty from Giovinazzo et al. (2026b) Table 2.
3. `G26 T2 + Ha/SED (0.103 dex)`: adding Giovinazzo et al. Sec. 2.5's $0.05\,\mathrm{dex}$ H$\alpha$-vs-SED offset in quadrature ($\sqrt{0.09^2 + 0.05^2}$).
4. `G26 T2 + broad sys (0.135 dex)`: adding a $0.10\,\mathrm{dex}$ bright-sample systematic (covering DJA selection / SFH-prior sensitivity, $\sqrt{0.09^2 + 0.10^2}$).

**Table 1A-1: Full error-propagated clumping-independent bounds on $\mathcal{R}_{\rm fb}$ (`G26` DPL, $M_{\rm lim} = -12$, `dust = none`)**

| Error budget ($\sigma_{\rm mod}$) | Probe & $z$ | $\mathcal{R}_{\rm fb}$ (med) | $84\%$ ($+1\sigma$) | $95\%$ UL | $97.7\%$ ($+2\sigma$) | $P(\mathcal{R}_{\rm fb} \ge 1)$ | $Z_{\rm flat}$ |
|:---|:---|---:|---:|---:|---:|---:|---:|
| Fixed anchor+UVLF ($0.00$) | G23 $z=5.0$ | $-0.16$ | $+0.30$ | $+0.60$ | $+0.77$ | $0.0062$ | $+2.50\sigma$ |
| Fixed anchor+UVLF ($0.00$) | G23 $z=5.5$ | $+0.06$ | $+0.59$ | $+0.93$ | $+1.11$ | $0.0374$ | $+1.78\sigma$ |
| Fixed anchor+UVLF ($0.00$) | G23 $z=5.8$ | $+0.17$ | $+0.69$ | $+1.02$ | $+1.21$ | $0.0548$ | $+1.60\sigma$ |
| Fixed anchor+UVLF ($0.00$) | G23 $z=6.0$ | $+0.33$ | $+0.76$ | $+1.04$ | $+1.20$ | $0.0614$ | $+1.54\sigma$ |
| Fixed anchor+UVLF ($0.00$) | B21 $z=5.1$ | $+0.45$ | $+1.04$ | $+1.54$ | $+1.87$ | $0.1719$ | $+0.95\sigma$ |
| Fixed anchor+UVLF ($0.00$) | B21 $z=6.0$ | $+3.70$ | $+10.87$ | $+21.02$ | $+30.31$ | $0.9239$ | $-1.43\sigma$ |
| G26 Tab2 total ($0.09$) | G23 $z=5.0$ | $-0.15$ | $+0.35$ | $+0.74$ | $+0.99$ | $0.0218$ | $+2.02\sigma$ |
| G26 Tab2 total ($0.09$) | G23 $z=5.5$ | $+0.10$ | $+0.62$ | $+1.06$ | $+1.33$ | $0.0595$ | $+1.56\sigma$ |
| G26 Tab2 total ($0.09$) | G23 $z=5.8$ | $+0.22$ | $+0.73$ | $+1.16$ | $+1.42$ | $0.0774$ | $+1.42\sigma$ |
| G26 Tab2 total ($0.09$) | G23 $z=6.0$ | $+0.35$ | $+0.82$ | $+1.20$ | $+1.44$ | $0.0945$ | $+1.31\sigma$ |
| G26 Tab2 total ($0.09$) | B21 $z=5.1$ | $+0.45$ | $+1.14$ | $+1.77$ | $+2.20$ | $0.2049$ | $+0.82\sigma$ |
| G26 Tab2 total ($0.09$) | B21 $z=6.0$ | $+3.79$ | $+11.04$ | $+21.65$ | $+31.08$ | $0.9139$ | $-1.37\sigma$ |
| G26 T2 + H$\alpha$/SED ($0.103$) | G23 $z=5.0$ | $-0.14$ | $+0.36$ | $+0.78$ | $+1.04$ | $0.0260$ | $+1.94\sigma$ |
| G26 T2 + H$\alpha$/SED ($0.103$) | G23 $z=5.5$ | $+0.10$ | $+0.64$ | $+1.10$ | $+1.39$ | $0.0654$ | $+1.51\sigma$ |
| G26 T2 + H$\alpha$/SED ($0.103$) | G23 $z=5.8$ | $+0.22$ | $+0.75$ | $+1.20$ | $+1.49$ | $0.0848$ | $+1.37\sigma$ |
| G26 T2 + H$\alpha$/SED ($0.103$) | G23 $z=6.0$ | $+0.35$ | $+0.84$ | $+1.25$ | $+1.51$ | $0.1029$ | $+1.27\sigma$ |
| G26 T2 + broad sys ($0.135$) | G23 $z=6.0$ | $+0.35$ | $+0.90$ | $+1.38$ | $+1.70$ | $0.1249$ | $+1.15\sigma$ |
| G26 T2 + broad sys ($0.135$) | B21 $z=5.1$ | $+0.44$ | $+1.26$ | $+2.03$ | $+2.56$ | $0.2331$ | $+0.73\sigma$ |

Analytic log-space quadrature at $z = 6.0$ confirms this directly: Gaikwad et al. (2023) gives $\log_{10}\dot{n}_{\rm ion} = 50.846^{+0.179}_{-0.138}$, versus flat persistence $\log_{10}\dot{n}_{\rm ion}^{\rm flat} = 51.050 \pm 0.09$ at $M_{\rm lim} = -13$ ($Z = 1.02\sigma$, matching Giovinazzo et al. 2026b Sec. 5's quoted $\sim 1\sigma$ slight tension) and $51.098 \pm 0.09$ at $M_{\rm lim} = -12$ ($Z = 1.26\sigma$).

Because varying the UVLF faint-end slope $\alpha$ also alters the faint-to-bright UV luminosity ratio $\rho_{\rm UV,faint}/\rho_{\rm UV,bright}$, we also perform an **explicit decomposed Monte Carlo** perturbing (i) G26 Table 1's faint-end slope $\sigma_\alpha = 0.08$ at fixed bright pivot $\Phi(-19.5)$ (preserving the observed bright-end $\phi^*\text{--}\alpha$ degeneracy), (ii) bright-end UVLF normalization $\sigma_{\rm br} = 0.04\,\mathrm{dex}$, (iii) bright-sample anchor statistical uncertainty $\sigma_{\rm anc} = 0.03\,\mathrm{dex}$ (yielding total $\sigma(\log_{10}\dot{n}_{\rm ion}) = 0.107\,\mathrm{dex}$ at $z=6$), and (iv) Gaikwad et al. (2023) emissivity errors, across all four dust-attenuation conventions using the Jecmen et al. (2026, Sec. 4.2) smooth double power-law $\beta(M_{\rm UV})$: `none`, `Meurer99` ($A_{1600} = \max[0, 1.99\beta + 4.43]$, Meurer et al. 1999 Eq. 11), `SMC` ($A_{1600} = \max[0, 1.07\beta + 2.79]$, Reddy et al. 2018 Table 3, BPASS $0.14\,Z_\odot$), and `Calzetti18` ($A_{1600} = \max[0, 2.13\beta + 5.57]$, Reddy et al. 2018 Table 3, Calzetti+00 with BPASS $0.14\,Z_\odot$).

**Table 1A-2: Decomposed UVLF ($\sigma_\alpha = 0.08$, $\sigma_{\rm br} = 0.04$) + anchor ($\sigma_{\rm anc} = 0.03$) propagation across dust laws and anchors (`G26` DPL, $M_{\rm lim} = -12$)**

| Dust law | Probe & $z$ | Bright anchor | $\sigma_{\rm tot}$ [dex] | $\mathcal{R}_{\rm fb}$ (med) | $84\%$ ($+1\sigma$) | $95\%$ UL | $97.7\%$ ($+2\sigma$) | $P(\mathcal{R}_{\rm fb} \ge 1)$ | $Z_{\rm flat}$ |
|:---|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| none | G23 $z=6.0$ | G26 24.63 | 0.107 | $+0.34$ | $+0.81$ | $+1.24$ | $+1.52$ | 0.0953 | $+1.31\sigma$ |
| none | G23 $z=6.0$ | G26-zevol | 0.107 | $+0.53$ | $+1.13$ | $+1.68$ | $+2.04$ | 0.2068 | $+0.82\sigma$ |
| none | G23 $z=6.0$ | Fact 24.45 | 0.106 | $+0.78$ | $+1.53$ | $+2.24$ | $+2.70$ | 0.3647 | $+0.35\sigma$ |
| none | G23 $z=5.0$ | G26 24.63 | 0.083 | $-0.14$ | $+0.30$ | $+0.66$ | $+0.89$ | 0.0155 | $+2.16\sigma$ |
| none | G23 $z=5.0$ | G26-zevol | 0.083 | $+0.22$ | $+0.94$ | $+1.55$ | $+1.95$ | 0.1433 | $+1.07\sigma$ |
| Meurer99 | G23 $z=6.0$ | G26 24.63 | 0.097 | $+0.19$ | $+0.64$ | $+1.03$ | $+1.29$ | 0.0550 | $+1.60\sigma$ |
| Meurer99 | G23 $z=5.0$ | G26 24.63 | 0.070 | $-0.48$ | $-0.06$ | $+0.25$ | $+0.44$ | 0.0021 | $+2.87\sigma$ |
| SMC | G23 $z=6.0$ | G26 24.63 | 0.099 | $+0.01$ | $+0.35$ | $+0.64$ | $+0.84$ | 0.0117 | $+2.27\sigma$ |
| SMC | G23 $z=5.0$ | G26 24.63 | 0.073 | $-0.58$ | $-0.22$ | $+0.00$ | $+0.14$ | 0.0002 | $+3.60\sigma$ |
| Calzetti18 | G23 $z=6.0$ | G26 24.63 | 0.090 | $-0.31$ | $-0.07$ | $+0.11$ | $+0.22$ | 0.0001 | $+3.62\sigma$ |

Three firm conclusions follow: (1) under the dust-uncorrected baseline (`none`) and even under `Meurer99` at $z = 6.0$ ($1.60\sigma$), **flat persistence ($\mathcal{R}_{\rm fb} = 1$) is NOT rejected** once uncertainties are propagated; (2) **strong faint-end brightening ($\mathcal{R}_{\rm fb} \gtrsim 1.5\text{--}1.8$ at $z = 6.0$) IS ruled out at $> 2\sigma$** independently of IGM clumping under Gaikwad et al. (2023); and (3) restoring bright-end dust attenuation strictly tightens the upper limit across every attenuation law (`none` $>$ `Meurer99` $>$ `SMC` $>$ `Calzetti18`), reaching $> 2\sigma$ tension against flat persistence at $z = 6.0$ only under the bluer low-metallicity BPASS zero-point laws (`SMC` $2.27\sigma$, `Calzetti18` $3.62\sigma$). Cross-checking with the independent `B21_A26_C26` hybrid UVLF at $z = 6.0$ (`none`, fixed anchor, G23 $+1\sigma$) gives $\mathcal{R}_{\rm fb} \le 0.774$, agreeing with `G26` ($0.763$) to $1.4\%$.

---

### 3. Pillar 1B: Full $z = 5.3\text{--}15$ Reionization-History Bounds with Joint Error Propagation

To extend bounds into the $z > 6$ epoch of reionization, we parameterize the population mean as a continuous piecewise extension of the bright spectroscopic sample ($M_{\rm UV} \le -18$):
$$\log_{10}\langle\xi_{\rm ion} f_{\rm esc}\rangle(M_{\rm UV}, z) = \log_{10}\Xi_{\rm bright} + \eta_z (z - z_{\rm piv}) + \gamma\,\max(0, M_{\rm UV} + 18),$$
with $z_{\rm piv} = 7.0$, baseline $\log_{10}\Xi_{\rm bright} = 24.63$, $\eta_z = 0$, $M_{\rm lim} = -12$. We integrate the volume-averaged ionized hydrogen fraction $Q_{\rm HII}(z) = 1 - x_{\rm HI}(z)$ from $z_{\rm init} = 15$ to $z_{\rm end} = 4.9$ in Planck 2018 flat $\Lambda$CDM ($H_0 = 67.66\,\mathrm{km\,s^{-1}\,Mpc^{-1}}$, $\Omega_m = 0.3111$, $\Omega_b = 0.04897$, $Y_p = 0.2454$, $\chi = Y_p/[4(1-Y_p)]$, $\alpha_B(10^4\,\mathrm{K}) = 2.577\times 10^{-13}\,\mathrm{cm^3\,s^{-1}}$) and compute $\tau_{\rm CMB}$ (He\,\textsc{ii} reionization at $z_{\rm HeII} = 3.5$).

We sweep across **seven published clumping prescriptions** spanning $C_{\rm eff} \in [1, 12]$: `C1` ($C=1$), `LUMINA` (Sadain et al. 2026, arXiv:2606.18382, Table 2: $C_{\rm eff}(Q) = 2.811\,Q^{1-0.863}$), `Madau24` ($\max[1, 9.25 - 7.21\log_{10}(1+z)]$; Wu et al. 2025/2026, Summerfield et al. 2026), `C3` ($C = 3$; Giovinazzo et al. 2026b, Muñoz et al. 2024), `THESAN1` (Sadain et al. 2026, Table 2: $C_{\rm eff}(Q) = 3.568\,Q^{1-0.830}$), `C6.2` ($C = 6.2^{+4.1}_{-2.1}$, Austin et al. 2025, arXiv:2512.10839; within Cain et al. 2026 SAGUARO $C \sim 3\text{--}8$), and `C12` ($C = 12$, Davies et al. 2024b, arXiv:2406.18186). We evaluate both `G26` DPL and the independent hybrid `B21_A26_C26` UVLF (Bouwens et al. 2021 Table 5 at $z = 4.9, 5.9, 7.9$; Atek et al. 2026 Table 2 at $z = 7.0$; Chemerynska et al. 2026 Table 2 at $z = 9, 10, 11, 13$).

#### 3A. Joint Profile-Likelihood and Marginalized-Posterior Propagation

To propagate bright-sample anchor and UVLF uncertainties rigorously into the full 11-observable likelihood (Planck 2018 $\tau_{\rm CMB} = 0.0544 \pm 0.0073$, Kageura et al. 2025 Table 4 $x_{\rm HI}$ at $z = 5.90, 6.96, 8.41, 11.00$, Gaikwad et al. 2023 Table 3 $x_{\rm HI}$ at $z = 5.5, 5.8, 6.0$ and $\dot{n}_{\rm ion}$ at $z = 5.0, 5.5, 6.0$), we introduce the standardized nuisance parameter $u \sim \mathcal{N}(0, 1)$ scaling the published redshift-dependent Giovinazzo et al. Table 2 uncertainty $\sigma_{\rm G26}(z)$ ($0.09\,\mathrm{dex}$ at $z=5\text{--}8$, $0.095$ at $z=9$, $0.17\text{--}0.32$ at $z=10\text{--}15$), optionally augmented in quadrature by additional bright-sample systematic error $\sigma_{\rm anc,sys} \in \{0.00, 0.05, 0.10\}\,\mathrm{dex}$:
$$\chi^2_{\rm tot}(\gamma, u) = \chi^2_{\rm obs}(\gamma, u) + u^2, \qquad \chi^2_{\rm prof}(\gamma) = \min_{u} \chi^2_{\rm tot}(\gamma, u), \qquad p(\gamma \mid \mathrm{data}) \propto \int e^{-\frac{1}{2}\chi^2_{\rm tot}(\gamma, u)}\,du.$$
We evaluate the profile test statistic $\Delta\chi^2_{\rm prof}(\gamma = 0) = \chi^2_{\rm prof}(0) - \min_\gamma \chi^2_{\rm prof}(\gamma)$ (one-parameter significance $Z(\gamma=0) = \sqrt{\Delta\chi^2_{\rm prof}(0)}$), the $95\%$ profile confidence interval ($\Delta\chi^2_{\rm prof} \le 3.841$), and the Bayesian marginalized $95\%$ upper limit and posterior probability $P(\gamma \ge 0)$ over $\gamma \in [-0.55, +0.35]$:

**Table 1B-1: Joint profile-likelihood & marginalized bounds on $\gamma$ (`G26` DPL, `dust = none`)**

| Depth & $\sigma_{\rm anc,sys}$ | Clumping | $\gamma_{\rm best}(u=0)$ | $\Delta\chi^2(0\mid u=0)$ | $\gamma_{\rm best}$ (prof) | $\Delta\chi^2_{\rm prof}(0)$ | $Z(\gamma=0)$ | $95\%$ CI (prof) | $95\%$ UL (marg) | $P(\gamma \ge 0)$ |
|:---|:---|---:|---:|---:|---:|---:|:---|---:|---:|
| $M_{\rm lim}=-13$, $+0.00$ | `C1` | $-0.230$ | 12.43 | $-0.200$ | 5.90 | $2.43\sigma$ | $[-0.550, -0.030]$ | $-0.071$ | 0.0086 |
| $M_{\rm lim}=-13$, $+0.00$ | `LUMINA` | $-0.130$ | 10.86 | $-0.110$ | 2.39 | $1.55\sigma$ | $[-0.460, +0.020]$ | $-0.015$ | 0.0423 |
| $M_{\rm lim}=-13$, $+0.00$ | `Madau24` | $-0.120$ | 10.67 | $-0.090$ | 1.92 | $1.39\sigma$ | $[-0.400, +0.030]$ | $-0.006$ | 0.0567 |
| $M_{\rm lim}=-13$, $+0.00$ | `C3` | $-0.110$ | 10.07 | $-0.090$ | 1.61 | $1.27\sigma$ | $[-0.350, +0.030]$ | $+0.003$ | 0.0755 |
| $M_{\rm lim}=-13$, $+0.00$ | `THESAN1` | $-0.100$ | 10.25 | $-0.080$ | 1.49 | $1.22\sigma$ | $[-0.350, +0.030]$ | $+0.004$ | 0.0765 |
| $M_{\rm lim}=-13$, $+0.00$ | `C6.2` | $-0.020$ | 1.16 | $+0.010$ | 0.02 | $0.15\sigma$ | $[-0.140, +0.100]$ | $+0.074$ | 0.5067 |
| $M_{\rm lim}=-13$, $+0.00$ | `C12` | $+0.050$ | 52.74 | $+0.100$ | 3.55 | $1.88\sigma$ | $[+0.000, +0.150]$ | $+0.143$ | 0.9710 |
| $M_{\rm lim}=-12$, $+0.00$ | `C1` | $-0.240$ | 16.79 | $-0.210$ | 8.97 | $2.99\sigma$ | $[-0.550, -0.060]$ | $-0.092$ | 0.0027 |
| $M_{\rm lim}=-12$, $+0.00$ | `LUMINA` | $-0.150$ | 14.55 | $-0.120$ | 4.40 | $2.10\sigma$ | $[-0.450, -0.010]$ | $-0.042$ | 0.0136 |
| $M_{\rm lim}=-12$, $+0.00$ | `Madau24` | $-0.130$ | 14.45 | $-0.110$ | 3.78 | $1.94\sigma$ | $[-0.400, +0.000]$ | $-0.033$ | 0.0189 |
| $M_{\rm lim}=-12$, $+0.00$ | `C3` | $-0.120$ | 13.51 | $-0.100$ | 3.30 | $1.82\sigma$ | $[-0.350, +0.000]$ | $-0.025$ | 0.0266 |
| $M_{\rm lim}=-12$, $+0.00$ | `THESAN1` | $-0.120$ | 13.84 | $-0.100$ | 3.15 | $1.77\sigma$ | $[-0.350, +0.000]$ | $-0.024$ | 0.0270 |
| $M_{\rm lim}=-12$, $+0.00$ | `C6.2` | $-0.040$ | 7.40 | $-0.010$ | 0.10 | $0.32\sigma$ | $[-0.130, +0.060]$ | $+0.039$ | 0.3125 |
| $M_{\rm lim}=-12$, $+0.00$ | `C12` | $+0.010$ | 8.93 | $+0.050$ | 2.72 | $1.65\sigma$ | $[-0.010, +0.110]$ | $+0.099$ | 0.9138 |
| $M_{\rm lim}=-12$, $+0.05$ | `LUMINA` | $-0.150$ | 14.55 | $-0.110$ | 3.21 | $1.79\sigma$ | $[-0.500, +0.000]$ | $-0.030$ | 0.0244 |
| $M_{\rm lim}=-12$, $+0.05$ | `Madau24` | $-0.130$ | 14.45 | $-0.100$ | 2.68 | $1.64\sigma$ | $[-0.430, +0.010]$ | $-0.021$ | 0.0327 |
| $M_{\rm lim}=-12$, $+0.05$ | `C3` | $-0.120$ | 13.51 | $-0.090$ | 2.34 | $1.53\sigma$ | $[-0.370, +0.020]$ | $-0.013$ | 0.0442 |
| $M_{\rm lim}=-12$, $+0.05$ | `THESAN1` | $-0.120$ | 13.84 | $-0.090$ | 2.20 | $1.48\sigma$ | $[-0.370, +0.020]$ | $-0.013$ | 0.0448 |
| $M_{\rm lim}=-12$, $+0.05$ | `C6.2` | $-0.040$ | 7.40 | $+0.000$ | 0.00 | $0.00\sigma$ | $[-0.140, +0.070]$ | $+0.050$ | 0.3670 |
| $M_{\rm lim}=-12$, $+0.10$ | `LUMINA` | $-0.150$ | 14.55 | $-0.100$ | 1.58 | $1.26\sigma$ | $[-0.550, +0.040]$ | $-0.001$ | 0.0653 |
| $M_{\rm lim}=-12$, $+0.10$ | `C3` | $-0.120$ | 13.51 | $-0.070$ | 1.00 | $1.00\sigma$ | $[-0.420, +0.050]$ | $+0.015$ | 0.1026 |
| $M_{\rm lim}=-12$, $+0.10$ | `C12` | $+0.010$ | 8.93 | $+0.080$ | 3.62 | $1.90\sigma$ | $[-0.010, +0.150]$ | $+0.137$ | 0.9488 |

Table 1B-1 demonstrates starkly why fixing $u = 0$ overstated the case against flat persistence: ignoring bright-anchor and UVLF errors inflates $\Delta\chi^2(\gamma = 0)$ from $1.5\text{--}2.4$ to $10.1\text{--}10.9$ at $M_{\rm lim} = -13$ and from $3.2\text{--}4.4$ (or $2.2\text{--}3.2$ with the $0.05\,\mathrm{dex}$ H$\alpha$-vs-SED offset) to $13.5\text{--}14.6$ at $M_{\rm lim} = -12$. An independent 2D nuisance cross-check varying G26 Table 1's faint-end slope $\alpha(z)$ ($\sigma_\alpha = 0.08$ at $z=5\text{--}8$, fixed bright pivot $\Phi(-19.5)$) independently of a $0.05\,\mathrm{dex}$ bright-norm+anchor uncertainty reproduces the same result at $M_{\rm lim} = -12$: $\Delta\chi^2_{\rm prof}(\gamma = 0) = 4.51$ ($2.12\sigma$, `LUMINA`), $3.54$ ($1.88\sigma$, `C3`), $3.51$ ($1.87\sigma$, `THESAN1`), and $0.40$ ($0.63\sigma$, `C6.2`). For `B21_A26_C26` at $M_{\rm lim} = -12$ (whose unbroken Atek et al. 2026 Schechter UVLF at $z=7$ sits $+0.09\,\mathrm{dex}$ above `G26` DPL), applying `G26`'s $0.09\,\mathrm{dex}$ prior gives $Z(\gamma=0) = 2.32\text{--}2.67\sigma$ under RHD clumping and $1.35\sigma$ at `C6.2`, whereas replacing the unbroken Schechter fit by Atek et al. (2026)'s own modified-Schechter rollover ($-0.13\,\mathrm{dex}$) restores flat persistence even at $u = 0$ (Sec. 3C).

#### 3B. Direct Monte Carlo for Flat Persistence ($\gamma = 0$) and Propagated Observational Boundaries

Drawing $N = 5{,}000$ realizations of $u \sim \mathcal{N}(0, 1)$ under Giovinazzo et al. Table 2's $\sigma_{\rm G26}(z)$ for flat persistence ($\gamma = 0$) yields exact neutral-fraction and optical-depth distributions:

**Table 1B-2: Propagated $x_{\rm HI}(6.0)$ and $\tau_{\rm CMB}$ for flat persistence ($\gamma = 0$, G26 Table 2 $\sigma(z)$)**

| UVLF & $M_{\rm lim}$ | Clumping | $x_{\rm HI}(6)$ med | $84\%$ | $95\%$ | $97.7\%$ | $P(x_{\rm HI}(6) \ge 0.05)$ | $\tau_{\rm CMB}$ med | $\tau_{\rm CMB}$ $97.7\%$ |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| G26, $-13$ | `LUMINA` | 0.000 | 0.082 | 0.200 | 0.263 | 0.2008 | 0.0540 | 0.0641 |
| G26, $-13$ | `Madau24` | 0.000 | 0.107 | 0.226 | 0.289 | 0.2364 | 0.0542 | 0.0657 |
| G26, $-13$ | `C3` | 0.000 | 0.129 | 0.244 | 0.305 | 0.2746 | 0.0527 | 0.0621 |
| G26, $-13$ | `THESAN1` | 0.000 | 0.139 | 0.247 | 0.305 | 0.2996 | 0.0533 | 0.0628 |
| G26, $-13$ | `C6.2` | 0.192 | 0.346 | 0.431 | 0.476 | 0.7816 | 0.0487 | 0.0560 |
| G26, $-12$ | `LUMINA` | 0.000 | 0.000 | 0.097 | 0.168 | 0.0794 | 0.0560 | 0.0670 |
| G26, $-12$ | `Madau24` | 0.000 | 0.000 | 0.122 | 0.194 | 0.0972 | 0.0563 | 0.0689 |
| G26, $-12$ | `C3` | 0.000 | 0.012 | 0.142 | 0.212 | 0.1176 | 0.0546 | 0.0648 |
| G26, $-12$ | `THESAN1` | 0.000 | 0.030 | 0.152 | 0.217 | 0.1358 | 0.0552 | 0.0655 |
| G26, $-12$ | `C6.2` | 0.086 | 0.260 | 0.356 | 0.408 | 0.5686 | 0.0504 | 0.0583 |
| B21+A26+C26, $-12$ | `LUMINA` | 0.000 | 0.000 | 0.000 | 0.047 | 0.0220 | 0.0577 | 0.0687 |
| B21+A26+C26, $-12$ | `C3` | 0.000 | 0.000 | 0.012 | 0.092 | 0.0358 | 0.0564 | 0.0664 |
| B21+A26+C26, $-12$ | `C6.2` | 0.000 | 0.162 | 0.271 | 0.329 | 0.3454 | 0.0524 | 0.0605 |

We next evaluate the four individual observational boundaries — late reionization $x_{\rm HI}(6.0) \ge 0.05$ (conservative floor below Gaikwad et al. 2023 $0.174^{+0.093}_{-0.109}$, Qin et al. 2025 arXiv:2412.00799 MAP $0.11$ [$16\text{th}\text{--}84\text{th}: 0.12\text{--}0.14$] at $z=6.05$, and Kageura et al. 2025 arXiv:2501.05834 Table 4 $0.17^{+0.23}_{-0.16}$ at $z=5.90$), mid-reionization $x_{\rm HI}(7.0) \ge 0.25$ (below Qin et al. 2025 MAP $0.33$ [$16\text{th}\text{--}84\text{th}: 0.34\text{--}0.36$] at $z=6.94$ and Kageura et al. 2025 $0.63^{+0.18}_{-0.28}$ at $z=6.96$), Planck 2018 $+2\sigma$ $\tau_{\rm CMB} \le 0.0690$ ($\tau = 0.0544 \pm 0.0073$, Aghanim et al. 2020; corroborated by Kageura et al. 2026, arXiv:2601.09644, $\tau = 0.0552^{+0.0019}_{-0.0026}(\mathrm{stat})^{+0.0075}_{-0.0049}(\mathrm{sys})$), and completion $x_{\rm HI}(5.3) \le 0.05$ (Qin et al. 2025 $x_{\rm HI}(5.51)$ MAP $0.01$ [$16\text{th}\text{--}84\text{th}: 0.01\text{--}0.02$]) — both at fixed central anchor+UVLF ($u = 0$) and propagated to $-1\sigma, -2\sigma$ (upper bounds) and $+2\sigma$ (lower bounds):

**Table 1B-3: Conditional ($u=0$) vs error-propagated ($u = -1, -2, +2\sigma$) boundary bounds on $\gamma$ ($M_{\rm lim} = -12$, `dust = none`)**

| UVLF | Clumping | $\gamma_{\max}(x_6, u=0)$ | $x_6\,(u=-1)$ | $x_6\,(u=-2)$ | $\gamma_{\max}(x_7, u=0)$ | $x_7\,(u=-2)$ | $\gamma_{\max}(\tau, u=0)$ | $\tau\,(u=-2)$ | $\gamma_{\min}(x_{5.3}, u=0)$ | $x_{5.3}\,(u=+2)$ |
|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| G26 DPL | `C1` | $-0.140$ | $-0.067$ | $-0.014$ | $+0.002$ | $+0.080$ | $+0.104$ | $+0.194$ | $<-1.5$ | $<-1.5$ |
| G26 DPL | `LUMINA` | $-0.074$ | $-0.020$ | $+0.024$ | $+0.039$ | $+0.106$ | $+0.129$ | $+0.211$ | $-0.507$ | $<-1.5$ |
| G26 DPL | `Madau24` | $-0.067$ | $-0.014$ | $+0.029$ | $+0.037$ | $+0.105$ | $+0.119$ | $+0.205$ | $-0.399$ | $<-1.5$ |
| G26 DPL | `C3` | $-0.060$ | $-0.009$ | $+0.033$ | $+0.050$ | $+0.114$ | $+0.141$ | $+0.220$ | $-0.411$ | $<-1.5$ |
| G26 DPL | `THESAN1` | $-0.055$ | $-0.005$ | $+0.036$ | $+0.051$ | $+0.115$ | $+0.137$ | $+0.217$ | $-0.389$ | $<-1.5$ |
| G26 DPL | `C6.2` | $+0.008$ | $+0.047$ | $+0.081$ | $+0.097$ | $+0.152$ | $+0.181$ | $+0.251$ | $-0.161$ | $-0.969$ |
| G26 DPL | `C12` | $+0.074$ | $+0.105$ | $+0.133$ | $+0.149$ | $+0.196$ | $+0.226$ | $+0.288$ | $-0.024$ | $-0.196$ |
| B21+A26+C26 | `C1` | $-0.190$ | $-0.105$ | $-0.046$ | $-0.039$ | $+0.038$ | $+0.100$ | $+0.197$ | $<-1.5$ | $<-1.5$ |
| B21+A26+C26 | `LUMINA` | $-0.115$ | $-0.052$ | $-0.004$ | $-0.007$ | $+0.060$ | $+0.124$ | $+0.214$ | $-0.617$ | $<-1.5$ |
| B21+A26+C26 | `Madau24` | $-0.106$ | $-0.046$ | $+0.001$ | $-0.008$ | $+0.060$ | $+0.113$ | $+0.207$ | $-0.473$ | $<-1.5$ |
| B21+A26+C26 | `C3` | $-0.098$ | $-0.040$ | $+0.006$ | $+0.003$ | $+0.068$ | $+0.139$ | $+0.225$ | $-0.492$ | $<-1.5$ |
| B21+A26+C26 | `THESAN1` | $-0.092$ | $-0.035$ | $+0.010$ | $+0.004$ | $+0.068$ | $+0.132$ | $+0.220$ | $-0.458$ | $<-1.5$ |
| B21+A26+C26 | `C6.2` | $-0.018$ | $+0.025$ | $+0.061$ | $+0.047$ | $+0.103$ | $+0.179$ | $+0.257$ | $-0.179$ | $-1.237$ |
| B21+A26+C26 | `C12` | $+0.061$ | $+0.094$ | $+0.124$ | $+0.100$ | $+0.150$ | $+0.224$ | $+0.295$ | $-0.021$ | $-0.203$ |

Converting the propagated $u = -2\sigma$ upper bounds (`G26` DPL, $M_{\rm lim} = -12$) into $z = 7$ luminosity-weighted efficiency ratios gives $\mathcal{R}_{\rm fb}(z=7) \le 1.19\text{--}1.30$ under RHD clumping (`LUMINA` $\gamma \le +0.024 \to 1.19$, `C3` $\gamma \le +0.033 \to 1.27$, `THESAN1` $\gamma \le +0.036 \to 1.30$), $\le 1.85$ at `C6.2` ($\gamma \le +0.081$), and $\le 2.90$ even at $C = 12$ ($\gamma \le +0.133$). Thus **flat persistence ($\gamma = 0$) is allowed within $2\sigma$ across every physical clumping model** (`G26` DPL; and across `Madau24`, `C3`, `THESAN1`, `C6.2`, and `C12` in `B21+A26+C26`, where `LUMINA` sits at $\gamma \le -0.004$), while **steep faint-end brightening ($\gamma \gtrsim +0.04$ under RHD clumping, $\gamma \gtrsim +0.13$ even at $C = 12$) remains firmly ruled out**.

#### 3C. Comprehensive Sensitivity Sweeps (`G26` DPL unless noted)

- **(a) Faint-end cutoff $M_{\rm lim}$ ($u = 0$ reference):** For $M_{\rm lim} = (-15, -13, -12, -10)$, $\gamma_{\max}(x_6 \ge 0.05)$ tightens monotonically: `LUMINA` $(+0.064, -0.052, -0.074, -0.097)$, `C3` $(+0.087, -0.036, -0.060, -0.084)$, `C6.2` $(+0.196, +0.040, +0.008, -0.026)$, `C12` $(+0.308, +0.115, +0.074, +0.028)$; $\gamma_{\max}(\tau \le 0.0690)$: `LUMINA` $(+0.425, +0.183, +0.129, +0.067)$, `C3` $(+0.447, +0.197, +0.141, +0.076)$, `C6.2` $(+0.519, +0.243, +0.181, +0.108)$, `C12` $(+0.603, +0.296, +0.226, +0.143)$.
- **(b) Dust consistency in the ODE ($M_{\rm lim} = -12$, $u = 0$ vs $u = -2\sigma$):**
  - `none`: `LUMINA` $-0.074 / +0.024$, `C3` $-0.060 / +0.033$, `C6.2` $+0.008 / +0.081$;
  - `Meurer99`: `LUMINA` $-0.108 / +0.010$, `C3` $-0.089 / +0.021$, `C6.2` $-0.008 / +0.072$ (flat still allowed within $2\sigma$!);
  - `SMC`: `LUMINA` $-0.234 / -0.048$, `C3` $-0.199 / -0.035$, `C6.2` $-0.074 / +0.029$ (flat excluded at $>2\sigma$ under RHD clumping if SMC dust is restored, allowed at `C6.2`);
  - `Calzetti18`: `LUMINA` bright-only $<0.05$ at $u=0$ ($-0.227$ at $u=-2\sigma$), `C3` bright-only $<0.05$ ($-0.190$ at $u=-2\sigma$), `C6.2` $-0.347 / -0.061$.
- **(c) Critical bright-sample anchor $\log_{10}\Xi_{\rm bright}^{\rm crit}$ for flat persistence ($\gamma = 0$, $x_{\rm HI}(6) = 0.05$, $M_{\rm lim} = -12$, `none`) expressed in units of Giovinazzo et al. Table 2's $0.09\,\mathrm{dex}$ $1\sigma$ error:**
  - `G26`: `LUMINA` $24.497$ ($+1.48\sigma$), `Madau24` $24.508$ ($+1.36\sigma$), `C3` $24.520$ ($+1.22\sigma$), `THESAN1` $24.528$ ($+1.14\sigma$), `C6.2` $24.647$ ($-0.19\sigma$), `C12` $24.807$ ($-1.97\sigma$).
  - `B21_A26_C26`: `LUMINA` $24.437$ ($+2.14\sigma$), `Madau24` $24.448$ ($+2.02\sigma$), `C3` $24.459$ ($+1.90\sigma$), `THESAN1` $24.469$ ($+1.79\sigma$), `C6.2` $24.593$ ($+0.41\sigma$), `C12` $24.768$ ($-1.53\sigma$).
  This directly confirms that the $0.10\text{--}0.13\,\mathrm{dex}$ (`G26`) or $0.16\text{--}0.19\,\mathrm{dex}$ (`B21_A26_C26`) shift restoring flat persistence lies within $1.1\text{--}2.1\sigma$ of the published $0.09\,\mathrm{dex}$ $1\sigma$ uncertainty alone.
- **(d) Redshift evolution $\eta_z = d\log_{10}\Xi/dz$ ($z_{\rm piv} = 7.0$, `G26`, $M_{\rm lim} = -12$, $u = 0$):** Increasing $\eta_z$ from $0.00$ through $+0.05$, $+0.09$, to $+0.15$ leaves $\gamma_{\max}(x_6)$ nearly unchanged (`LUMINA`: $-0.074, -0.073, -0.076, -0.085$; `C3`: $-0.060, -0.058, -0.058, -0.065$; `C6.2`: $+0.008, +0.015, +0.020, +0.025$) while sharply tightening $\gamma_{\max}(\tau \le 0.0690)$ (`LUMINA`: $+0.129 \to +0.083 \to +0.041 \to -0.038$; `C3`: $+0.141 \to +0.098 \to +0.058 \to -0.014$; `C6.2`: $+0.181 \to +0.144 \to +0.113 \to +0.060$).
- **(e) UVLF normalization ($\Delta\log_{10}\rho_{\rm UV}$) and Heinrich & Hu (2021) $\tau$:** Applying Atek et al. (2026)'s $-0.13\,\mathrm{dex}$ modified-Schechter rollover shift ($\log_{10}\rho_{\rm UV}(z=7; <-12)$ from $26.34$ to $26.21$) and $\pm 0.09\,\mathrm{dex}$ uncertainty shifts $\gamma_{\max}(x_6)$ at $u=0$ to: $\Delta = -0.13$: `LUMINA` $-0.001$, `C3` $+0.009$, `C3` $\gamma_{\max}(\tau_{\rm HH21} \le 0.0748) = +0.213$; $\Delta = -0.09$: $-0.021$, $-0.010$, $+0.203$; $\Delta = 0.00$: $-0.074$, $-0.060$, $+0.181$; $\Delta = +0.09$: $-0.147$, $-0.126$, $+0.158$ (using Heinrich & Hu 2021, arXiv:2104.13998, $\tau_{\rm PC} = 0.0626^{+0.0061}_{-0.0072}$ at $68\%$ C.L., $+2\sigma = 0.0748$).

---

### 4. Pillar 2: Withdrawal of Quantile Covariance Bound, Catalog Audits, and Dust-Slope Transformation

#### 4A. Withdrawal of the Quantile-Based Covariance Bound (Exact Counterexamples)

In the previous version of this analysis, we applied the variance-addition identity $\mathrm{Cov}(X, Y) = \frac{1}{2}(\mathrm{Var}(X+Y) - \mathrm{Var}(X) - \mathrm{Var}(Y))$ to the conditional scatters reported in Summerfield et al. (2026, arXiv:2606.14671, Fig. 1 & Sec. 3.1) for `THESAN-ZOOM`, $\sigma(\log_{10}\dot{N}_{\rm ion,esc} \mid M_{\rm UV}) = 0.628\,\mathrm{dex} < \sigma(\log_{10} f_{\rm esc} \mid M_{\rm UV}) = 0.829\,\mathrm{dex}$, to claim a distribution-free bound $\mathrm{Cov}(\log_{10}\xi_{\rm ion}^{\rm obs}, \log_{10} f_{\rm esc} \mid M_{\rm UV}) \le -0.1464\,\mathrm{dex}^2$ and a bivariate-lognormal suppression factor $\le 0.460\times$ ($-0.337\,\mathrm{dex}$).

**We explicitly withdraw that bound and every conclusion relying on it.** Inspection of Summerfield et al. (2026, Fig. 1 caption and Sec. 3.1) confirms that `0.829 dex` and `0.628 dex` are **bin-averaged half-widths of the 16th--84th percentile intervals**,
$$h_{68}(W) \equiv \frac{q_{84}(W) - q_{16}(W)}{2},$$
not standard deviations $\sqrt{\mathrm{Var}(W)}$, and furthermore that the conditional scatter of $f_{\rm esc}$ varies strongly with $M_{\rm UV}$ (heteroscedastic). Two mathematical obstructions invalidate any distribution-free covariance bound from these numbers:

1. **Failure of the variance identity for 16th--84th percentile half-widths (exact counterexamples):**
   - *Discrete zero-covariance counterexample:* Let $X \in \{-0.5, +0.5\}$ with probabilities $(0.5, 0.5)$ and $Y \in \{-1, 0, +1\}$ with probabilities $(0.2, 0.6, 0.2)$ be **independent** ($\mathrm{Cov}(X, Y) = 0$). Then $\mathrm{Var}(X) = 0.25$, $\mathrm{Var}(Y) = 0.40$, and $\mathrm{Var}(X+Y) = 0.65 > \mathrm{Var}(Y)$. Yet $F_Y(-1) = 0.20 \ge 0.16$ and $F_Y(0) = 0.80 < 0.84 \implies q_{16}(Y) = -1, q_{84}(Y) = +1$, so $h_{68}(Y) = 1.000$. Meanwhile $X+Y \in \{-1.5, -0.5, +0.5, +1.5\}$ with probabilities $(0.10, 0.40, 0.40, 0.10)$ has $F_{X+Y}(-1.5) = 0.10 < 0.16$, $F_{X+Y}(-0.5) = 0.50 \ge 0.16$, and $F_{X+Y}(+0.5) = 0.90 \ge 0.84$, giving $q_{16}(X+Y) = -0.5, q_{84}(X+Y) = +0.5$, and thus
     $$h_{68}(X+Y) = 0.500 < h_{68}(Y) = 1.000 \qquad \text{at } \mathrm{Cov}(X, Y) = 0.$$
   - *Smooth continuous zero-covariance counterexample:* Convolving each discrete atom with a Gaussian $\mathcal{N}(0, \varepsilon^2)$ ($\varepsilon = 0.02$) produces strictly continuous, smooth densities whose quantiles are unique under every quantile convention, maintaining $\mathrm{Cov}(X, Y) = 0$ identically while yielding $h_{68}(Y) = 0.9832$ and $h_{68}(X+Y) = 0.5293 < h_{68}(Y)$.
   - *Smooth continuous strictly positive-covariance counterexample:* Rescaling by $a = 0.829/h_{68}(Y_c)$ and adding a common Gaussian component $Z \sim \mathcal{N}(0, 0.10^2)$ to both rescaled variables $a X_c$ and $a Y_c$ gives **strictly positive covariance** $\mathrm{Cov}(X, Y) = +0.0100 > 0$, yet still satisfies $h_{68}(X+Y) = 0.6302 < h_{68}(Y) = 0.7578$.
2. **Heteroscedastic bin-averaging obstruction:** Even if standard deviations $\sigma_k$ were reported per $M_{\rm UV}$ bin, averaging half-widths across bins does not commute with squaring ($(\frac{1}{K}\sum_k \sigma_k)^2 \le \frac{1}{K}\sum_k \sigma_k^2$), and Summerfield et al. (Sec. 3.1) explicitly note that the faint-end increase in scatter is much stronger for $f_{\rm esc}$ than for $\dot{N}_{\rm ion,esc}$.

Only under the strong, untested **parametric assumption** that $(\log_{10}\xi_{\rm ion}^{\rm obs}, \log_{10} f_{\rm esc})$ is conditionally homoscedastic bivariate Gaussian with $\sigma = h_{68}$ would $0.628 < 0.829$ imply negative covariance ($\mathrm{Cov} \le -0.146\,\mathrm{dex}^2$). Because simulated $f_{\rm esc}$ distributions are strongly non-Gaussian/bimodal and heteroscedastic across $M_{\rm UV}$, we claim **no covariance bound** and apply **no covariance shift** to any model in Pillar 3. What Summerfield et al. (2026, Sec. 3.4.1–3.4.2 & Fig. A1) *do* establish directly in `THESAN-ZOOM` is a qualitative physical starburst-to-leakage delay: $f_{\rm esc}$ correlates strictly negatively with $\mathrm{SFR}_{10}/\mathrm{SFR}_{100}$ and $\Delta\mathrm{MS}_{10}$ (peaking in post-burst remnant-leaker phases at $\mathrm{SFR}_{10}/\mathrm{SFR}_{100} \lesssim 0.1$ and dropping by $\sim 1\,\mathrm{dex}$ toward $\Delta\mathrm{MS}_{10} \sim 0$), while $\mathrm{SFR}_{100}$ outperforms $\mathrm{SFR}_{10}$ for predicting $\dot{N}_{\rm ion,esc}$ — qualitatively paralleling the burst-delay physics in `MEGATRON` (Choustikov et al. 2026) and the high-$\mathrm{EW}(\mathrm{H}\alpha)$/red-$\beta$ vs blue-$\beta$/moderate-$\mathrm{EW}(\mathrm{H}\alpha)$ separation in GLIMPSE (Jecmen et al. 2026, Sec. 5.3, Fig. 8: galaxies with $\log_{10}\mathrm{EW}(\mathrm{H}\alpha) \sim 3.5\,\text{\AA}$ show $\beta \sim -2.0$ while no galaxy with $\beta \le -2.5$ has $\mathrm{EW}(\mathrm{H}\alpha) > 1075\,\text{\AA}$).

#### 4B. Direct Catalog Audits of Saxena et al. (2024), Jecmen et al. (2026), Korber et al. (2026), and MEGATRON

- **Saxena et al. (2024, arXiv:2306.04536, Tables 2 & 4, $N = 17$ JADES LAEs):** Only 2 of 17 galaxies are fainter than $M_{\rm UV} = -18$. Direct audit shows raw $\log_{10}\xi_{\rm ion,0}$ and $\log_{10} f_{\rm esc}$ anti-correlate ($r = -0.582$; $r = -0.700$ excluding ID 13607). Applying the Balmer-escape correction $\xi_{\rm ion}^{\rm corr} = \xi_{\rm ion,0}/(1 - f_{\rm esc})$ turns the single extreme source ID 13607 ($f_{\rm esc} = 0.80$, $M_{\rm UV} = -18.77$) into $\xi_{\rm ion}^{\rm corr} f_{\rm esc} = 4\,\xi_{\rm ion,0} = 10^{26.11}$, which alone supplies $74.2\%$ of the sample arithmetic mean ($\log_{10}\langle\xi_{\rm ion}^{\rm corr} f_{\rm esc}\rangle = 25.011$ overall vs $24.448$ excluding ID 13607; factorized $\log_{10}(\langle\xi_{\rm ion}^{\rm corr}\rangle\langle f_{\rm esc}\rangle) = 24.763$; geometric mean $24.415$; median $24.230$, a $+0.781\,\mathrm{dex}$ arithmetic-vs-median gap; OLS slope $+0.0058\,\mathrm{dex\,mag}^{-1}$).
- **Jecmen et al. (2026, arXiv:2601.19995, Table 4):** Mean-to-median $f_{\rm esc}$ skewness ratios remain $1.22\text{--}1.80\times$ across bins: $[-21,-19)$ ($0.08/0.05 = 1.60\times$), $[-19,-17)$ ($0.14/0.09 = 1.56\times$), $[-17,-15)$ ($0.18/0.10 = 1.80\times$), and $[-15,-13)$ ($0.11/0.09 = 1.22\times$).
- **Korber et al. (2026, arXiv:2601.19989, Table D.1, $N = 51$ with finite $M_{\rm UV}$):** Computing Case B $\xi_{\rm ion,0} = (2.86 / 1.37\times 10^{-12}\,\mathrm{erg})\, L_{\rm H\beta}/L_{1500}$ directly from their demagnified H$\beta$ fluxes (Appendix C convention) yields an apparent rising OLS slope $d\log_{10}\xi_{\rm ion,0}/dM_{\rm UV} = +0.134\,\mathrm{dex\,mag}^{-1}$ ($+0.100\,\mathrm{dex\,mag}^{-1}$ excluding high-magnification outlier ID 54637 with $\mu = 16.12 \pm 8.09$), with bright ($M_{\rm UV} \le -18$, $N = 20$) median $25.51$ vs faint ($M_{\rm UV} > -18$, $N = 31$) median $25.78$. This reflects H$\beta$ flux-limit selection bias at faint $M_{\rm UV}$ (cautioned in their Appendix A.2), opposite to mass-complete surveys (Simmonds et al. 2024b, arXiv:2409.01286 Table 4: $-0.03\pm 0.02$ at $z=6\text{--}7$, $-0.05\pm 0.02$ at $z=7\text{--}8$, $-0.12\pm 0.05$ at $z=8\text{--}9$; Austin et al. 2025, arXiv:2512.10839: $-0.006^{+0.019}_{-0.017}$ at $z\simeq 6$).
- **MEGATRON (Choustikov et al. 2026, arXiv:2611.15931 Fig. 5):** Fig. 5 plots running *medians* of $\log_{10}\dot{N}_{\rm ion,esc}(M_{\rm UV})$ across feedback suites; because low-mass galaxies exhibit heavily right-skewed escape-fraction distributions with a large zero/near-zero tail, running median slopes cannot be directly equated with the arithmetic population mean $\langle\xi_{\rm ion} f_{\rm esc}\rangle$ entering the cosmic budget.

#### 4C. Dust-Attenuation Slope Transformation on Summerfield et al. (2026)

Summerfield et al. (2026) fit $\log_{10}\dot{N}_{\rm ion,esc} = b(M_{\rm UV,obs} + 20) + c\log_{10}[(1+z)/7] + 52.84$ with lognormal mean boost $+\frac{1}{2}\ln(10)(0.725)^2 = +0.6051\,\mathrm{dex}$ ($4.03\times$), where $(b, c) = (-0.670, 0.28)$ for `THESAN-ZOOM` (Eq. 7) and $(-0.6197, 0.30)$ for `JWST-RF` (Eq. 6). Dividing by $L_{1500,{\rm obs}}$ gives constant observed-luminosity slopes $\gamma_{\rm obs} = b + 0.400 = -0.270$ and $-0.220\,\mathrm{dex\,mag}^{-1}$. Converting to the intrinsic denominator $L_{1500,{\rm int}} = 10^{+0.4 A_{1600}} L_{1500,{\rm obs}}$ subtracts $0.4\,A_{1600}(\beta(M_{\rm UV}))$, yielding:

| Model | Dust law | Bright slope $[-21, -18]$ | Faint slope $[-18, -12]$ | $\log_{10}\Xi_{\rm int}(-20)$ | $\log_{10}\Xi_{\rm int}(-18)$ | $\log_{10}\Xi_{\rm int}(-12)$ |
|:---|:---|---:|---:|---:|---:|---:|
| THESAN-ZOOM | none | $-0.270$ | $-0.270$ | 24.82 | 24.28 | 22.66 |
| THESAN-ZOOM | SMC | $-0.205$ | $-0.273$ | 24.60 | 24.17 | 22.54 |
| THESAN-ZOOM | Meurer99 | $-0.182$ | $-0.270$ | 24.71 | 24.28 | 22.66 |
| THESAN-ZOOM | Calzetti18 | $-0.141$ | $-0.276$ | 24.37 | 24.06 | 22.40 |
| JWST-RF | none | $-0.220$ | $-0.220$ | 24.82 | 24.39 | 23.07 |
| JWST-RF | SMC | $-0.155$ | $-0.223$ | 24.60 | 24.28 | 22.94 |
| JWST-RF | Meurer99 | $-0.132$ | $-0.220$ | 24.71 | 24.39 | 23.07 |
| JWST-RF | Calzetti18 | $-0.090$ | $-0.226$ | 24.37 | 24.16 | 22.81 |

Because Jecmen et al. (2026) observe $\beta(M_{\rm UV})$ reddening steeply brightward of $-18$ ($\alpha_1 = 0.11$) and flattening faintward of $-18$ ($\alpha_2 = -0.01$), dust correction flattens the bright-end slope by $+0.065$ to $+0.130\,\mathrm{dex\,mag}^{-1}$ (flattening `JWST-RF` to $-0.090\,\mathrm{dex\,mag}^{-1}$ under `Calzetti18`, nearly reconciling it with Giovinazzo et al. 2026b's flat bright sample, consistent with the bright-end dust shift in Bian et al. 2026, arXiv:2612.27541), whereas the faint-end decline ($-0.220\text{ to }-0.276\,\mathrm{dex\,mag}^{-1}$) is unaffected by dust and genuinely intrinsic.

---

### 5. Pillar 3: Unified Confrontation of Published Faint-End Models (Fixed and Profiled UVLF+Anchor Errors)

Evaluating all nine genuinely published faint-end prescriptions uniformly on the same `G26` DPL UVLF ($M_{\rm lim} = -12$, Planck 2018 cosmology) across `LUMINA`, `C3`, `C6.2`, and `C12` — **with the previously included `-0.337 dex` covariance-shifted variant removed**, and reporting both fixed central-UVLF $\chi^2_0$ ($u=0$) and nuisance-profiled $\chi^2_{\rm prof} = \min_{u \in [-6,6]}[\chi^2_{\rm obs}(u) + u^2]$ using Giovinazzo et al. Table 2's $\sigma(z)$ — cleanly separates viable models from excluded extremes:

**Table 3-1: Effective $z = 7$ bright ($M \le -18$) vs faint ($-18 < M \le -12$) efficiency diagnostics**

| Model | $\log_{10}\langle\Xi\rangle_{\rm bright}$ | $\log_{10}\langle\Xi\rangle_{\rm faint}$ | $\mathcal{R}_{\rm fb}(z=7)$ | $f_{\rm faint}(\dot{n}_{\rm ion})$ |
|:---|---:|---:|---:|---:|
| G26 flat (24.63) | 24.63 | 24.63 | 1.00 | 0.722 |
| G26 flat + zevol (+0.09) | 24.63 | 24.63 | 1.00 | 0.722 |
| Jecmen+26 SDPL $\times$ S24b | 24.42 | 24.47 | 1.15 | 0.749 |
| Jecmen+26 const 14% $\times$ S24b | 24.61 | 24.48 | 0.74 | 0.658 |
| Chisholm+22 (J26 $\beta$) | 24.24 | 24.43 | 1.58 | 0.804 |
| THESAN-ZOOM (Eq. 7+8) | 24.76 | 23.69 | 0.09 | 0.183 |
| JWST-RF (Eq. 6+8) | 24.76 | 23.88 | 0.13 | 0.256 |
| Wu+25 Model 1 (24.39) | 24.39 | 24.39 | 1.00 | 0.722 |
| Wu+25 Model 2 (powerlaw) | 22.96 | 25.18 | 167.60 | 0.998 |

**Table 3-2: Reionization observables ($u=0$) and fixed vs profiled $\chi^2$ across clumping regimes (`G26` DPL, $M_{\rm lim} = -12$)**

| Model | `LUMINA` ($\tau_0/x_{6,0}/\chi^2_0 \to \chi^2_{\rm prof}\,[u_{\rm best}]$) | `C3` ($\tau_0/x_{6,0}/\chi^2_0 \to \chi^2_{\rm prof}\,[u_{\rm best}]$) | `C6.2` ($\tau_0/x_{6,0}/\chi^2_0 \to \chi^2_{\rm prof}\,[u_{\rm best}]$) | `C12` ($\tau_0/x_{5.3,0}/\chi^2_0 \to \chi^2_{\rm prof}\,[u_{\rm best}]$) |
|:---|:---|:---|:---|:---|
| G26 flat (24.63) | $0.0560/0.00/23.23 \to 13.00\,[-2.2]$ | $0.0546/0.00/23.02 \to 12.67\,[-2.0]$ | $0.0504/0.09/21.22 \to 13.61\,[-0.8]$ | $0.0456/0.00/34.77 \to 24.62\,[+0.3]$ |
| G26 flat + zevol (+0.09) | $0.0640/0.00/17.35 \to 8.88\,[-2.5]$ | $0.0617/0.00/15.81 \to 8.61\,[-1.8]$ | $0.0544/0.14/8.77 \to 4.86\,[-0.7]$ | $0.0466/0.18/115.40 \to 14.19\,[+1.3]$ |
| Jecmen+26 SDPL $\times$ S24b | $0.0506/0.13/9.70 \to 7.10\,[-0.4]$ | $0.0493/0.18/8.11 \to 7.55\,[-0.2]$ | $0.0454/0.39/37.59 \to 12.19\,[+0.5]$ | $0.0406/0.31/276.06 \to 27.68\,[+2.3]$ |
| Jecmen+26 const 14% | $0.0524/0.00/16.66 \to 9.51\,[-1.1]$ | $0.0511/0.04/15.80 \to 9.78\,[-0.9]$ | $0.0472/0.28/14.80 \to 14.10\,[+0.2]$ | $0.0427/0.15/139.81 \to 28.66\,[+1.4]$ |
| Chisholm+22 (J26 $\beta$) | $0.0485/0.27/8.12 \to 6.24\,[+0.4]$ | $0.0472/0.31/8.25 \to 6.97\,[+0.6]$ | $0.0431/0.49/139.10 \to 10.87\,[+1.5]$ | $0.0387/0.44/434.67 \to 29.67\,[+3.3]$ |
| THESAN-ZOOM (Eq. 7+8) | $0.0463/0.35/19.54 \to 15.23\,[+0.6]$ | $0.0452/0.39/21.55 \to 17.55\,[+0.8]$ | $0.0422/0.53/123.87 \to 31.75\,[+1.2]$ | $0.0388/0.32/370.06 \to 60.59\,[+2.8]$ |
| JWST-RF (Eq. 6+8) | $0.0473/0.30/14.28 \to 12.81\,[+0.3]$ | $0.0461/0.34/18.78 \to 14.72\,[+0.5]$ | $0.0429/0.50/95.28 \to 26.92\,[+1.0]$ | $0.0393/0.30/337.31 \to 53.05\,[+2.6]$ |
| Wu+25 Model 1 (24.39) | $0.0487/0.25/7.67 \to 6.91\,[+0.2]$ | $0.0474/0.30/10.89 \to 7.75\,[+0.5]$ | $0.0435/0.47/108.81 \to 13.53\,[+1.2]$ | $0.0391/0.40/387.80 \to 32.12\,[+3.0]$ |
| Wu+25 Model 2 (powerlaw) | $0.0714/0.00/113.78 \to 34.12\,[-3.8]$ | $0.0698/0.00/111.92 \to 33.83\,[-3.7]$ | $0.0643/0.00/107.22 \to 32.67\,[-4.7]$ | $0.0581/0.00/101.62 \to 26.30\,[-3.5]$ |

Three clear diagnostics emerge once UVLF+anchor errors are propagated:
1. Under RHD clumping (`LUMINA`, `C3`), flat models near $\log_{10}\Xi = 24.39\text{--}24.47$ (`Wu+25 Model 1`, `Jecmen+26 SDPL * S24b`, `Chisholm+22(J26 beta)`) achieve $\chi^2_{\rm prof} = 6.2\text{--}7.8$, while `G26 flat (24.63)` improves from $\chi^2_0 = 23.0\text{--}23.2$ to $\chi^2_{\rm prof} = 12.7\text{--}13.0$ ($u \approx -2.0\text{ to }-2.2$, $x_{\rm HI}(6) = 0.19\text{--}0.20$) — showing mild preference for a lower faint-end mean without ruling out flat persistence.
2. **Steep faint-end brightening (`Wu+25 Model 2`) fails across every clumping model even after profiling UVLF+anchor uncertainty**: it requires a $-3.5\sigma$ to $-4.7\sigma$ downward normalization shift and still retains $\chi^2_{\rm prof} = 26.3\text{--}34.1$ ($\chi^2_0 = 101.6\text{--}113.8$, completing by $z_{99} = 6.58\text{--}7.68$ and violating Planck $+2\sigma$ $\tau_{\rm CMB}$ at $u = 0$ under `LUMINA`/`C3`).
3. Under elevated clumping (`C6.2`, `C12`), `G26 flat + zevol (+0.09)` becomes the best fit ($\chi^2_{\rm prof} = 4.86$ at `C6.2`, $14.19$ at `C12`), whereas bright-dominated steep-decline models (`THESAN-ZOOM`, `JWST-RF`) incur moderate-to-strong tension at `C6.2` ($\chi^2_{\rm prof} = 26.9\text{--}31.8$) and fail sharply at `C12` ($\chi^2_{\rm prof} = 53.1\text{--}60.6$ even at $+2.6\text{ to }+2.8\sigma$ UVLF shift).

## Verification

All numerical integrations, vectorized RK4 ODE solves (validated against `scipy.integrate.solve_ivp` to $< 6 \times 10^{-4}$ across all 7 clumping models), deterministic Monte Carlo propagations ($N = 200{,}000$ in Pillar 1A; $N = 5{,}000$ in Pillar 1B), profile-likelihood sweeps, exact discrete and smooth continuous quantile counterexamples, catalog audits, dust transformations, and unified model comparisons are reproduced by `verify.py` using Python 3 standard library, `numpy`, and `scipy` only, with single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`) and zero network calls.

Executed command:
```bash
python3 -W error verify.py
```
Result: exit code `0`, zero warnings, total runtime `14.35 s` (`< 60 s`), with all internal assertions passing:
- Inversion of Giovinazzo et al. (2026b) Tables 1--2 ($\log_{10}\langle\Xi\rangle = 24.630 \pm 0.013$, $+0.180\,\mathrm{dex}$ offset above $24.450$, Table 2 central $x_{\rm HI}(7,8,9)$ within $< 0.02$ and $-1\sigma$ $x_{\rm HI}(6) > 0.10$ matching published $+0.14$).
- Atek et al. (2026) $z \sim 7$ Schechter integral ($\log_{10}\rho_{\rm UV}(<-12) = 26.338$ vs published $26.34 \pm 0.09$).
- Pillar 1A error-propagated $z = 6.0$ bounds confirming flat persistence is allowed ($Z = 1.31\sigma < 1.5\sigma$, $95\%$ UL $1.20$, $+2\sigma$ UL $1.44$), strong brightening ($\mathcal{R}_{\rm fb} \ge 2.0$) is ruled out ($+2\sigma$ UL $< 1.60$), analytic log-space agreement ($Z = 1.02\sigma$ at $M_{\rm lim}=-13$, $1.26\sigma$ at $-12$), and propagated dust-tightening monotonicity (`none` $>$ `Meurer99` $>$ `SMC` $>$ `Calzetti18`).
- Pillar 1B error-propagated profile-likelihood and Monte Carlo assertions confirming flat persistence is allowed within $< 1.6\sigma$ at $M_{\rm lim} = -13$ and $< 1.85\sigma$ at $M_{\rm lim} = -12$ with $+0.05\,\mathrm{dex}$ anchor systematic ($P(x_6 \ge 0.05) > 5\%$ across all RHD clumping models), while steep brightening ($\gamma > +0.16$ even at $C = 12$ with $+0.10\,\mathrm{dex}$ extra systematic) is ruled out; plus 2D independent $(\alpha, \text{norm})$ cross-check.
- Pillar 2 exact discrete ($\mathrm{Cov}=0$, $h_{68}(X+Y)=0.50 < h_{68}(Y)=1.00$), smooth continuous zero-covariance ($0.5293 < 0.9832$), and smooth continuous strictly positive-covariance ($\mathrm{Cov}=+0.0100$, $0.6302 < 0.7578$) counterexamples disproving any distribution-free quantile-variance covariance bound; Saxena et al. (2024) Tables 2 & 4 audit ($r = -0.582$, ID 13607 share $74.2\%$); Korber et al. (2026) Table D.1 $N = 51$ selection-bias slope ($+0.134\,\mathrm{dex\,mag}^{-1}$); and `JWST-RF` `Calzetti18` bright-vs-faint slope split ($-0.090$ vs $-0.226\,\mathrm{dex\,mag}^{-1}$).
- Pillar 3 profiled exclusions (`Wu+25 Model 2` $\chi^2_{\rm prof} > 30$ under `LUMINA`/`C3`; `G26 flat` viable at $\chi^2_{\rm prof} < 14$ under `LUMINA`/`C3`; `THESAN-ZOOM` $\chi^2_{\rm prof} > 55$ under `C12`).

## Sources

Primary problem sources (all opened and verified from arXiv LaTeX/source files):
1. Giovinazzo, E., et al. (2026b), *Reionization driven by the few: the ionizing budget of galaxies at $z = 5\text{--}10$ from JWST/NIRSpec*, arXiv:2607.22834, https://arxiv.org/abs/2607.22834
2. Wu, Z., Kravtsov, A., & Katz, H. (2025/rev. Nov 2026), *Effect of ionizing photon escape fraction in faint galaxies on modeling reionization history of the universe*, Open Journal of Astrophysics, DOI:10.33232/001c.175276, arXiv:2511.07543, https://arxiv.org/abs/2511.07543
3. Korber, D., et al. (2026), *GLIMPSE-D: Metallicity Decline in Faint Galaxies: Implications for [O III]+H$\beta$ Luminosity Function and Reionisation Budget*, A&A 710, L15, DOI:10.1051/0004-6361/202659018, arXiv:2601.19989, https://arxiv.org/abs/2601.19989
4. Jecmen, M. C., et al. (2026), *A GLIMPSE into the UV Continuum Slopes of the Faintest Galaxies in the Epoch of Reionization*, ApJ 1001, 234, arXiv:2601.19995, https://arxiv.org/abs/2601.19995
5. Summerfield, Z., et al. (2026), *From THESAN-ZOOM to JWST: Predicting ionizing photon escape and the rise of UV-bright reionization sources*, MNRAS (Nov 2026), DOI:10.1093/mnras/stag2176, arXiv:2606.14671, https://arxiv.org/abs/2606.14671
6. Choustikov, N., et al. (2026), *Anatomy of LyC Escape in MEGATRON: Connecting Feedback Physics to Demographics, Leakage Timescales, and Explorations of ISM Density as a Tracer of Escape Fraction*, arXiv:2611.15931, https://arxiv.org/abs/2611.15931
7. Saxena, A., et al. (2024), *JADES: The production and escape of ionizing photons from faint Lyman-alpha emitters in the epoch of reionization*, A&A 684, A85, DOI:10.1051/0004-6361/202347132, arXiv:2306.04536, https://arxiv.org/abs/2306.04536

Supporting primary sources (all opened and verified from arXiv LaTeX/source files):
8. Giovinazzo, E., et al. (2026a), *Breaking Through the Cosmic Fog: JWST/NIRSpec Constraints on Ionizing Photon Escape in Reionization-Era Galaxies*, A&A 707, A352, arXiv:2507.01096, https://arxiv.org/abs/2507.01096
9. Atek, H., et al. (2026), *A GLIMPSE of the 99%: a census of the faintest galaxies during the epoch of reionization and its implications for galaxy formation models*, DOI:10.33232/001c.166816, arXiv:2604.23823, https://arxiv.org/abs/2604.23823
10. Chemerynska, I., et al. (2026), *The first GLIMPSE of the faint galaxy population at Cosmic Dawn with JWST: The evolution of the ultraviolet luminosity function across $z \sim 9\text{--}15$*, MNRAS 546, arXiv:2509.24881, https://arxiv.org/abs/2509.24881
11. Bouwens, R. J., et al. (2021), *New Determinations of the UV Luminosity Functions from $z \sim 9$ to $z \sim 2$ show a remarkable consistency with halo growth and a constant star formation efficiency*, AJ 162, 47, arXiv:2102.07775, https://arxiv.org/abs/2102.07775
12. Gaikwad, P., et al. (2023), *Measuring the photoionization rate, neutral fraction and mean free path of H I ionizing photons at $4.9 \le z \le 6.0$ from a large sample of XShooter and ESI spectra*, MNRAS 525, 4093, arXiv:2304.02038, https://arxiv.org/abs/2304.02038
13. Becker, G. D., et al. (2021), *The mean free path of ionizing photons at $5 < z < 6$: evidence for rapid evolution near reionization*, MNRAS 508, 1853, arXiv:2103.16610, https://arxiv.org/abs/2103.16610
14. Planck Collaboration (Aghanim, N., et al. 2020), *Planck 2018 results. VI. Cosmological parameters*, A&A 641, A6, arXiv:1807.06209, https://arxiv.org/abs/1807.06209
15. Heinrich, C., & Hu, W. (2021), *RELIKE: Reionization Effective Likelihood from Planck 2018 Data*, Phys. Rev. D 104, 063505, arXiv:2104.13998, https://arxiv.org/abs/2104.13998
16. Kageura, Y., et al. (2026), *A New Constraint on the Optical Depth from the Reionization History Independent of CMB Large-Scale E-Mode Polarization*, arXiv:2601.09644, https://arxiv.org/abs/2601.09644
17. Kageura, Y., et al. (2025), *Census of Ly$\alpha$ Emission from $\sim 600$ Galaxies at $z = 5\text{--}14$: Evolution of the Ly$\alpha$ Luminosity Function and a Late Sharp Cosmic Reionization*, arXiv:2501.05834, https://arxiv.org/abs/2501.05834
18. Qin, Y., et al. (2025), *Percent-level timing of reionization: self-consistent, implicit-likelihood inference from XQR-30+ Ly$\alpha$ forest data*, PASA 42, e049, arXiv:2412.00799, https://arxiv.org/abs/2412.00799
19. Sadain, A., et al. (2026), *The Lumina Project: Intergalactic Clumping and Recombination Sinks*, DOI:10.33232/001c.172541, arXiv:2606.18382, https://arxiv.org/abs/2606.18382
20. Cain, C., et al. (2026), *Introducing SAGUARO -- Simulating IGM Evolution and Environments At High Resolution: Setup and First Results*, arXiv:2603.25788, https://arxiv.org/abs/2603.25788
21. Austin, D., et al. (2025), *Resolving the ionizing photon budget crisis with JWST/NIRCam H II clumping constraints at $z \simeq 6$*, arXiv:2512.10839, https://arxiv.org/abs/2512.10839
22. Davies, F. B., et al. (2024b), *The Predicament of Absorption-dominated Reionization II: Observational Estimate of the Clumping Factor at the End of Reionization*, arXiv:2406.18186, https://arxiv.org/abs/2406.18186
23. Simmonds, C., et al. (2024b), *Ionising properties of galaxies in JADES for a stellar mass complete sample: resolving the cosmic ionising photon budget crisis at the Epoch of Reionisation*, MNRAS 535, 2998, arXiv:2409.01286, https://arxiv.org/abs/2409.01286
24. Chisholm, J., et al. (2022), *The Far-Ultraviolet Continuum Slope as a Lyman Continuum Escape Estimator at High-redshift*, MNRAS 517, 5104, arXiv:2207.05771, https://arxiv.org/abs/2207.05771
25. Reddy, N. A., et al. (2018), *The HDUV Survey: A Revised Assessment of the Relationship between UV Slope and Dust Attenuation for High-redshift Galaxies*, ApJ 853, 56, arXiv:1705.09302, https://arxiv.org/abs/1705.09302
26. Meurer, G. R., Heckman, T. M., & Calzetti, D. (1999), *Dust Absorption and the Ultraviolet Luminosity Density at $z \approx 3$ as Calibrated by Local Starburst Galaxies*, ApJ 521, 64, arXiv:astro-ph/9903054, https://arxiv.org/abs/astro-ph/9903054
27. Bian, Y., et al. (2026), *The LUMINA Project: The Diversity of LyC Escape among the Sources of Reionization*, arXiv:2612.27541, https://arxiv.org/abs/2612.27541
28. D'Aloisio, A., et al. (2026), *Models of the declining ionizing emissivity near the end of reionization*, arXiv:2611.38158, https://arxiv.org/abs/2611.38158
29. Muñoz, J. B., et al. (2024), *Reionization after JWST: a photon budget crisis?*, MNRASL 535, L37, arXiv:2404.07250, https://arxiv.org/abs/2404.07250

## Comparison with known results

A search of the Physics Commons issue tracker (`OpenRSI-Foundation/physics-commons`) shows only our own earlier submission (`#15203`, which this revision supersedes to address both reviewer requests) and `0` other independent submissions for `PC-9304` / `PC-009304`.

Relative to the seven listed papers and late-2026 literature, this revised analysis establishes four quantitative contributions:
1. **Against Giovinazzo et al. (2026b, arXiv:2607.22834):** While Giovinazzo et al. flagged flat extrapolation below $M_{\rm UV} = -18$ as their largest caveat and integrated to $M_{\rm lim} = -13$ at fixed $C = 3$, we invert their Tables 1--2 to isolate their implicit arithmetic mean ($24.630$ vs factorized $24.450$, a $+0.180\,\mathrm{dex}$ covariance/Jensen boost), replicate both their central $x_{\rm HI}(z)$ and their Table 2 $\pm 1\sigma$ uncertainty bands ($x_{\rm HI}(6) = 0.00^{+0.12}_{-0.00}$ vs published $0.00^{+0.14}_{-0.00}$), extend to the turnover-free GLIMPSE depth $M_{\rm lim} = -12$, and propagate their bright-anchor + UVLF uncertainties alongside Ly$\alpha$-forest and reionization-history errors. We show that **contrary to an unpropagated fixed-anchor calculation, flat persistence ($\gamma = 0$, $\mathcal{R}_{\rm fb} = 1$) is NOT rejected** ($1.31\sigma$ against $z = 6.0$ Gaikwad et al. 2023, $1.22\text{--}1.55\sigma$ at $M_{\rm lim} = -13$, and $1.48\text{--}1.79\sigma$ at $M_{\rm lim} = -12$ once their $0.05\,\mathrm{dex}$ H$\alpha$-vs-SED systematic is included), whereas **steep faint-end brightening ($\mathcal{R}_{\rm fb} \gtrsim 1.5\text{--}1.8$ at $z=6.0$; $\gamma \gtrsim +0.036\,\mathrm{dex\,mag}^{-1}$ under RHD clumping and $\gamma \gtrsim +0.133$ even at $C = 12$) is firmly ruled out**.
2. **Against Wu et al. (2025/2026, arXiv:2511.07543):** Rather than testing three discrete semi-analytic GRUMPY $f_{\rm esc}$ prescriptions at fixed BPASS $\xi_{\rm ion} = 10^{25.39}$, we derive continuous, error-propagated two-sided bounds on $(\gamma, \mathcal{R}_{\rm fb})$ anchored directly to JWST bright-sample observations, GLIMPSE UVLFs, and clumping-independent Ly$\alpha$-forest emissivities across $C_{\rm eff} \in [1, 12]$, showing that `Wu+25 Model 2` remains strongly excluded ($\chi^2_{\rm prof} = 26.3\text{--}34.1$) even after profiling UVLF+anchor uncertainty.
3. **Against Summerfield et al. (2026, arXiv:2606.14671) and Choustikov et al. (2026, arXiv:2611.15931):** We prove by explicit discrete and smooth continuous counterexamples that Summerfield et al.'s Fig. 1 bin-averaged 16th--84th percentile half-widths (`0.829` vs `0.628 dex`) yield no distribution-free covariance bound (withdrawing the previous Section 4A inequality), show via the dust-slope transformation that dust attenuation largely reconciles `JWST-RF`'s bright-end slope ($-0.090\text{ to }-0.155\,\mathrm{dex\,mag}^{-1}$) with Giovinazzo et al. (2026b) while confirming that its faint-end decline ($-0.220\text{ to }-0.276\,\mathrm{dex\,mag}^{-1}$) is genuinely intrinsic, clarify the running-median vs arithmetic-mean distinction in `MEGATRON` Fig. 5, and show that steep declining models (`THESAN-ZOOM`, `JWST-RF`) remain strongly disfavored at $C = 12$ even with UVLF error propagation ($\chi^2_{\rm prof} = 53.1\text{--}60.6$).
4. **Against Jecmen et al. (2026, arXiv:2601.19995), Korber et al. (2026, arXiv:2601.19989), and Saxena et al. (2024, arXiv:2306.04536):** We quantify the mean-to-median skewness ($1.22\text{--}1.80\times$) in Jecmen et al. Table 4 (withdrawing the invalid `-0.337 dex` covariance-shifted variant), isolate the $+0.134\,\mathrm{dex\,mag}^{-1}$ H$\beta$ flux-limit selection bias in Korber et al. Table D.1, and show that single outlier ID 13607 generates $74.2\%$ of the arithmetic mean in Saxena et al. Tables 2 & 4 despite a negative raw $\xi_{\rm ion,0}$--$f_{\rm esc}$ correlation ($r = -0.582$).
