# Quantitative Test of the Repeating Partial-TDE Model for ESO 243-49 HLX-1 and Non-Nuclear IMBH Assembly Bounds (PC-002297)

## Result

While no off-nuclear X-ray source is yet confirmed to simultaneously satisfy all four physical requirements of PC-002297—(C1) verified off-nuclear X-ray host association, (C2) black hole mass $M_\bullet \in [10^2, 10^5]\,M_\odot$ separated from super-Eddington stellar-mass ULX degeneracy, (C3) accretion fed by a bound stellar companion, and (C4) non-nuclear formation outside a galactic nucleus rather than a tidally stripped satellite nucleus—our primary contribution is a **quantitative physical test of the leading companion-fed candidate model**, Yu, Mummery & Guolo (2026, `arXiv:2609.38694`)'s repeating partial tidal disruption event (rpTDE) interpretation of ESO 243-49 HLX-1, coupled with **numerical-relativity and stellar-wind bounds on non-nuclear IMBH assembly** and a **quantitative definition of the PC-002297 Discovery Window** (all verified numerically in `verify.py`):

1. **Quantitative test of the main-sequence rpTDE model for ESO 243-49 HLX-1 (Yu, Mummery & Guolo 2026, `arXiv:2609.38694`):**
   - **Soft-state tidal-stripping cutoff & donor mean-density ceiling (unconditional within `2609.38694`'s own fitted domain):** Numerical 3D integration of the Hill-limit Roche potential yields $\beta_{\rm RLOF} \equiv R_t / r_{p,{\rm RLOF}} = 0.4933$ (circular synchronous, matching Eggleton 1983's $0.49$ limit), $0.5464$ (eccentric non-rotating), and $0.4582$ (eccentric pseudo-synchronous at $e = 0.97$), bracketing the hydrodynamic partial-disruption cutoff $\beta_{\min} = 1/2.1 = 0.4762$ (Ryu et al. 2020, `arXiv:2001.03502`, Eq. 17). At `2609.38694`'s median parameters ($M_\bullet = 10^{4.5}\,M_\odot = 3.162 \times 10^4\,M_\odot$, $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, $r_p = r_0/2 = 1.4 \times 10^{13}\,\mathrm{cm}$), their best-fitting $0.5\,M_\odot$ ($0.53\,R_\odot$) main-sequence (MS) donor—inferred by applying $M_{\rm strip} \approx \frac{1}{2}\beta^3 M_\star$ far below $\beta_{\min}$—has $R_t = 1.469 \times 10^{12}\,\mathrm{cm}$, $r_p / R_t = 9.53$, **$\beta = 0.1049$** ($4.5\times$ below $\beta_{\min}$), surface tidal-to-self-gravity ratio $2\beta^3 = 2.311 \times 10^{-3}$, adiabatic parameter $\eta = 29.42$, and Press–Teukolsky quadrupole tidal energy $\log_{10}(\Delta E_{\rm tide}/E_{\rm bind}) = -35.53$ ($-19.36$ for a $1.0\,M_\odot$ MS star at $\beta = 0.1571$, $\eta = 16.05$). Enforcing $\beta \ge 0.4762$ at $r_p = r_0/(1+e)$ ($e = 0.9715$) imposes a donor mean-density ceiling **$\bar{\rho}_\star \le 0.0485\,\mathrm{g\,cm^{-3}} = 0.0344\,\bar{\rho}_\odot$**, equivalently **$R_\star \ge 3.07\,R_\odot (M_\star/M_\odot)^{1/3}$**, exceeded by factors of **$97.6\times$** ($0.5\,M_\odot$ MS) and **$29.1\times$** ($1.0\,M_\odot$ MS). Propagating `2609.38694`'s published marginal posterior $r_0/R_t(1\,M_\odot) = 12^{+8}_{-5}$ directly (no covariance assumption) excludes a $0.5\,M_\odot$ MS donor across $e \in [0.50, 0.99]$ at **$2.78\text{--}3.32\sigma$** ($P = 0.0027\text{--}0.0005$; $2.80\sigma$ at $e = 0.97$); from the 2D Gaussian $(\log_{10} M_\bullet = 4.5 \pm 0.2, \log_{10}(r_0/r_g) = 3.8 \pm 0.3)$ at the inferred covariance $\rho = -0.70$, exclusion is **$2.99\text{--}3.53\sigma$** ($3.01\sigma$ at $e = 0.97$, and still $2.07\text{--}2.45\sigma$ at uncorrelated $\rho = 0$). Furthermore, convective MS stars ($M_\star \lesssim 0.7\,M_\odot$) decrease in mean density upon mass loss (`arXiv:2504.18614`), driving runaway stripping opposite to HLX-1's declining outburst fluence from E2 to E8.
   - **Soft-state thin-disk viscous-timescale inconsistency of `FitTeD` at $r_0 = 6000\,r_g$ (unconditional within the soft state):** Solving self-consistent vertical hydrostatic and radiative balance (Thomson + Kramers opacity, $P_{\rm gas} + P_{\rm rad}$) at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ shows that a steady Shakura–Sunyaev disk at $\dot{M}_{\rm Edd}$ is gas-pressure-dominated ($P_{\rm gas}/P_{\rm rad} = 1.44$ for $\alpha = 0.1$, $1.25$ for $\alpha = 0.3$) with $H/R = 0.0121\text{--}0.0132$ and viscous timescale **$t_{\rm visc} = 2828\text{--}7119\,\mathrm{d}$** ($7.7\text{--}19.5\,\mathrm{yr}$), $85\text{--}215\times$ longer than `2609.38694`'s fitted soft-state $t_{\rm visc} = 19.07\text{--}32.83\,\mathrm{d}$. At `FitTeD`'s outer-disk surface densities $\Sigma(r_0) = 84.3\text{--}232.3\,\mathrm{g\,cm^{-2}}$ and $T_{\rm eff}(r_0) = 9500\text{--}10800\,\mathrm{K}$ (E2–E8), $H/R = 0.0062\text{--}0.0077$, requiring unphysical viscosity **$\alpha_{\rm req} = 70.7\text{--}167.1 \gg 1$** ($39.9\text{--}159.5$ across stress indices $\mu \in [-0.5, +0.5]$ for E3, and $81.4\text{--}102.1$ for Shakura–Sunyaev Zones B/C), or thick-disk geometry $H/R \ge 0.112\text{--}0.147$ at $\alpha = 0.3$. Full 2D posterior propagation ($N = 50{,}000$, $\rho = -0.70$, conservative $T_c = 10^5\,\mathrm{K}$) yields $\alpha_{\rm req} = 45.8^{+26.6}_{-18.6}$ with **$P(\alpha_{\rm req} > 1) = 99.92\%$** and **$P(\alpha_{\rm req} > 0.3) = 99.99\%$**.
   - **Evolved-donor orbital-energy normalization, GR precession, and constraints on `2609.38694` Sec. 4.3's timing hypotheses (conditional on flare-interval-to-period mapping):** Yu et al. (`2609.38694`, Sec. 4.3, Eqs. 23–25 & Fig. 9) already computed the orbit-to-orbit energy changes $\Delta\epsilon_{\rm orb}$ for their $0.5\,M_\odot$ MS donor, noted that the final E7$\to$E8 jump is difficult to reconcile with shallow partial stripping or tidal heating, and suggested that a varying disk-formation delay $\tau_{\rm form}$ or a failed-disk return could decouple flare intervals from orbital periods. Building on Sec. 4.3, we show three new quantitative results: (i) switching to an evolved donor ($R_\star \ge 3.07\,R_\odot$) to satisfy the Roche cutoff lowers $GM_\star/R_\star$ by $3.30\text{--}9.43\times$, inflating the E6$\to$E7 and E7$\to$E8 peak-interval energy jumps ($\Delta\epsilon = +3.919, +11.178 \times 10^{14}\,\mathrm{erg\,g^{-1}}$) to **$0.719$ and $2.051 \times GM_\star/R_\star$** for a $1\,M_\odot, 3.5\,R_\odot$ subgiant (**$2.055$ and $5.859 \times GM_\star/R_\star$** for a $1\,M_\odot, 10\,R_\odot$ RGB star), conditional on flare intervals tracking orbital periods; (ii) general-relativistic apsidal precession at $r_p = 1.4 \times 10^{13}\,\mathrm{cm}$ ($2998\,r_g$) is only $\Delta\phi_{\rm GR} = 3.189 \times 10^{-3}\,\mathrm{rad}$ ($0.183^\circ$), giving $\frac{1}{8}\Delta\phi_{\rm GR}^2 = 1.271 \times 10^{-6} \ll 1 - e = 0.0285$ and stream self-intersection at $R_{\rm SI} = 64.68\,\mathrm{AU} = 0.99996\,r_{\rm ap}$ (while Peters 1964 GW drift is $\Delta P_{\rm GW} = -4.003 \times 10^{-8}\,\mathrm{d\,orbit^{-1}}$); and (iii) testing `2609.38694` Sec. 4.3's escape hatches quantitatively shows that a missed/failed-disk return between E7 and E8 splits $809\,\mathrm{d}$ into mean period $404.5\,\mathrm{d} < 474\,\mathrm{d}$ ($2 \times 474 = 948\,\mathrm{d} > 809\,\mathrm{d}$, a $139\,\mathrm{d}$ deficit that precludes monotonic expansion at constant $\tau_{\rm form}$ and requires either a negative jump $\Delta\epsilon = -4.157 \times 10^{14}\,\mathrm{erg\,g^{-1}}$ [$-0.763\,GM_\star/R_\star$ for a $3.5\,R_\odot$ subgiant] or a $\ge 139\,\mathrm{d}$ sudden drop in $\tau_{\rm form}$), while attributing the E4$\to$E8 lengthening solely to $\tau_{\rm form}$ drift at constant $P_{\rm orb} = 380\,\mathrm{d}$ requires cumulative $\Delta\tau_{\rm form} = +557\,\mathrm{d} = 1.47\,P_{\rm orb}$. Because $\tau_{\rm form}$ is not directly observed, the orbital-energy constraint remains **conditional** on flare intervals tracking orbital periods without large non-monotonic $\tau_{\rm form}$ variations.
   - **Multi-epoch comparison against Soria et al. (2026, `arXiv:2607.26137`) 2010–2022 HST + 2022 Chandra data (corrected X-ray check + conditional low-state UV extrapolation):** Integrating the exact `FitTeD` Green's function (`arXiv:2408.15048`, Eqs. 9–15; mass conservation verified to $1.000025$) $T^4$-stacked across E2–E8 reproduces 2010 soft-state HST photometry within $2\text{--}4\%$ ($\mathrm{obs/mod} = 1.04$ in F140LP at MJD 55462.6, or $0.97$ at Table 1's exact F140LP MJD 55452.28; $0.98$ in F300X). For the 2022 Chandra low state, the extrapolated thin-disk $0.3\text{--}10\,\mathrm{keV}$ luminosity **$L_X = 1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$ lies inside** the published 90% confidence intervals of both Soria+26's `diskbb` fit ($6.9^{+6.1}_{-3.5} \times 10^{39} \to [3.4, 13.0] \times 10^{39}\,\mathrm{erg\,s^{-1}}$) and baseline power-law fit ($8.6^{+8.4}_{-3.9} \times 10^{39} \to [4.7, 17.0] \times 10^{39}\,\mathrm{erg\,s^{-1}}$), and is only $6\%$ above the single-temperature blackbody upper bound ($4.9^{+5.1}_{-2.3} \times 10^{39} \to 1.00 \times 10^{40}\,\mathrm{erg\,s^{-1}}$); **there is no demonstrated 2022 X-ray luminosity over-prediction** (though the thin-disk extrapolation predicts an ultrasoft $kT_{\rm col,max} = 0.068\,\mathrm{keV}$ with only $0.03\%$ of flux in $1\text{--}10\,\mathrm{keV}$, consistent with Yu et al. Sec. 4.2's restriction of the thin-disk X-ray model to the soft state $L_{\rm bol}/L_{\rm Edd} \gtrsim 0.2$). **Conditional on extrapolating Yu et al.'s viscously cooling outer disk into the 2022 low state** (as anticipated in `2609.38694` Sec. 4.5), the stacked disk under-predicts 2022 F140LP by **$2.51\times$** ($3.60 \times 10^{39}$ vs $9.02 \times 10^{39}\,\mathrm{erg\,s^{-1}}$; $2.81\times$ under Soria+26 extinction; $2.18\times$ adding 2004+2008), **reddens** from 2010 to 2022 by $\Delta(m_{\rm F140LP}-m_{\rm F300X}) = +0.106\,\mathrm{mag}$ ($+0.185\,\mathrm{mag}$ at exact Table 1 split 2010 MJDs; $+0.145$ / $+0.224\,\mathrm{mag}$ adding Soria+26's constant $4720\,\mathrm{K}$ old cluster) opposite to the observed **bluing** of $-0.330 \pm 0.117\,\mathrm{mag}$ (**$3.74\text{--}4.42\sigma$** disk-only; **$4.08\text{--}4.75\sigma$** with cluster), and cools at $r_0$ to $4550\,\mathrm{K}$ below hydrogen ionization ($\sim 6500\,\mathrm{K}$). Crucially, canonical low/hard-state **inner-disk truncation** ($r_{\rm trunc} = 50\text{--}2000\,r_g$) **monotonically worsens** both the 2022 F140LP deficit ($2.53\text{--}422\times$) and reddening ($3.82\text{--}30.8\sigma$), proving that explaining 2022 HST photometry requires an additional hot ($T \sim 3 \times 10^4\,\mathrm{K}$) non-thin-disk UV component not present in `2609.38694`.

2. **Numerical-relativity gravitational-wave (GW) recoil, dynamical-scouring, and very-massive-star (VMS) wind bounds on non-nuclear IMBH assembly (C4):**
   - Multi-generation Monte Carlo merger chains using Gerosa & Kesden (2016, `arXiv:1605.01067`, Eqs. 36–47; $m_2 = 25\,M_\odot$, $\chi_2 = 0.1$, isotropic spins) show that unseeded 1G hierarchical growth ($30 \to 300\text{--}1000\,M_\odot$) suffers median $\max v_k = 967\text{--}975\,\mathrm{km\,s^{-1}}$ and survival probability **$P_{\rm surv} < 10^{-4}$** for all non-nuclear star-cluster escape speeds ($v_{\rm esc} \le 150\,\mathrm{km\,s^{-1}}$), reaching $2.1\text{--}2.4\%$ only at nuclear-star-cluster (NSC) escape speeds ($v_{\rm esc} = 400\,\mathrm{km\,s^{-1}}$; $v_{\rm esc} = 300\,\mathrm{km\,s^{-1}}$ already requires $M_{\rm cl} = 1.05\text{--}3.14 \times 10^7\,M_\odot$ for $r_h = 1\text{--}3\,\mathrm{pc}$). Retaining subsequent BH mergers in a classical globular or young massive cluster ($v_{\rm esc} = 50\,\mathrm{km\,s^{-1}}$) requires a prior runaway-collision seed **$M_{\rm seed} \gtrsim 500\,M_\odot$** ($P_{\rm surv}$ jumps from $0.0000$ at $150\,M_\odot$ and $2.8\%$ at $300\,M_\odot$ to **$99.2\%$ at $500\,M_\odot$**).
   - Coupling the Vink (2018) optically thick VMS wind scaling (Rantala, Naab & Lahén 2026, `arXiv:2601.07917`, Eq. 5) at $t_{\rm wind} = 3\,\mathrm{Myr}$ yields a metallicity-dependent collisional ceiling of **$5717\,M_\odot$** ($Z = 0.01\,Z_\odot$, matching Rantala+26's $\sim 6000\,M_\odot$ direct $N$-body ceiling), $1215\,M_\odot$ ($0.10\,Z_\odot$), $656\,M_\odot$ ($0.25\,Z_\odot$), and **$258\,M_\odot$** ($1.0\,Z_\odot$). This explains why solar-metallicity MGG-11 near M82 X-1 ($M_{\rm cl} = 3.5 \times 10^5\,M_\odot$, $r_h = 1.2\,\mathrm{pc}$, $\Sigma_h = 3.87 \times 10^4\,M_\odot\,\mathrm{pc}^{-2}$, $v_{\rm esc} = 50.1\,\mathrm{km\,s^{-1}}$) cannot grow a $>140\,M_\odot$ runaway IMBH (`arXiv:2602.17762`, `arXiv:2510.12465`), while all five well-constrained $\ge 10^4\,M_\odot$ off-nuclear IMBHs with host-cluster mass measurements—three X-ray transients (ESO 243-49 HLX-1, 3XMM J2150-05, EP240222a) and two non-X-ray dynamical clusters ($\omega$ Centauri, M31 B023-G078)—exceed Rantala+26's $6000\,M_\odot$ low-$Z$ runaway ceiling by **$2.8\text{--}15.2\times$** ($2.9\text{--}15.9\times$ above $5717\,M_\odot$) with $M_\bullet/M_{\rm cl} = 0.25\text{--}1.46\%$, favoring tidally stripped dwarf-galaxy nuclei (though HLX-1's host origin remains spectroscopically undetermined).

3. **Quantitative definition of the PC-002297 Discovery Window and non-exhaustive literature summary:** Intersecting the non-nuclear formation window (**$M_\bullet \in [500, 6000]\,M_\odot$** in low-metallicity $Z \lesssim 0.25\,Z_\odot$, dense $\Sigma_h \gtrsim 10^5\,M_\odot\,\mathrm{pc}^{-2}$ clusters with $M_{\rm cl} \sim 10^5\text{--}3 \times 10^6\,M_\odot$) with physically self-consistent companion feeding isolates two viable regimes: (i) thermal-timescale Roche-lobe overflow from a $\sim 10\,M_\odot$ Hertzsprung-gap donor in a $<20\,\mathrm{Myr}$ metal-poor super star cluster ($\dot{M}_{\rm th} = 9.55 \times 10^{-5} > \dot{M}_{\rm Edd}(3000\,M_\odot) = 7.79 \times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}$), or (ii) a Bandopadhyay et al. (`arXiv:2504.18614`)-stabilized radiative MS donor ($M_\star \ge 0.7\,M_\odot$) rpTDE at $\beta \in [0.48, 1.0]$, producing $L_{\rm Edd} \in [7.35 \times 10^{40}, 8.82 \times 10^{41}]\,\mathrm{erg\,s^{-1}}$, $kT_{\rm in} \in [0.23, 0.43]\,\mathrm{keV}$, $r_0 \in [1.17 \times 10^{12}, 4.21 \times 10^{12}]\,\mathrm{cm}$, genuinely thin disks ($H/R = 0.0147\text{--}0.0283 \ll 1$), and physically consistent sub-year viscous decay times $t_{\rm visc} = 69.3\text{--}257.5\,\mathrm{d}$ ($\alpha = 0.3$) or $208.0\text{--}772.5\,\mathrm{d}$ ($\alpha = 0.1$). A non-exhaustive literature summary (Sec. 4) separates representative off-nuclear X-ray candidates from non-X-ray dynamical and GW benchmarks and marks genuinely undetermined criteria explicitly.

## Claim

partial result

## Which open part

PC-002297 asks four coupled questions: (1) whether any off-nuclear X-ray source contains a $10^2\text{--}10^5\,M_\odot$ black hole that formed outside a galactic nucleus and accretes from a bound stellar companion, (2) how to constrain its mass, (3) how to identify the transferred material and distinguish non-nuclear formation from a displaced stripped satellite nucleus, and (4) which assembly channel accounts for its mass and stellar environment.

This result quantitatively tests the leading companion-fed candidate model and establishes physical exclusion and feasibility boundaries across the four criteria:
- **Established here:** (a) Within its own soft-state thin-disk fitting domain, Yu, Mummery & Guolo (2026, `arXiv:2609.38694`)'s main-sequence rpTDE model for ESO 243-49 HLX-1 is internally inconsistent on two independent grounds: tidal-stripping physics ($\beta = 0.1049$ vs $\beta_{\min} = 0.4762$, excluding a $0.5\,M_\odot$ MS donor at $2.78\text{--}3.53\sigma$ and imposing $R_\star \ge 3.07\,R_\odot (M_\star/M_\odot)^{1/3}$) and thin-disk viscous timescales at $r_0 = 6000\,r_g$ ($\alpha_{\rm req} = 70.7\text{--}167.1$, $P(\alpha_{\rm req} > 1) = 99.92\%$). Conditionally on (i) flare intervals tracking orbital periods and (ii) extrapolating the viscously cooling outer disk into the 2022 low state, we further quantify the evolved-donor orbital-energy inflation ($0.72\text{--}5.86\,GM_\star/R_\star$), weak GR apsidal precession ($R_{\rm SI}/r_{\rm ap} = 0.99996$), constraints on `2609.38694` Sec. 4.3's missed-return and $\tau_{\rm form}$ hypotheses, and the 2022 HST far-UV deficit ($2.51\times$) and UV color reversal ($3.74\text{--}4.75\sigma$, worsened monotonically by inner-disk truncation), while showing that the 2022 Chandra X-ray luminosity is *not* over-predicted. (b) Unseeded hierarchical BH mergers cannot assemble IMBHs in non-nuclear clusters ($v_{\rm esc} \le 150\,\mathrm{km\,s^{-1}}$) without a prior runaway-collision seed $M_{\rm seed} \gtrsim 500\,M_\odot$, and Vink (2018) optically thick VMS winds restrict non-nuclear collisional seeding to low-metallicity dense clusters ($Z \lesssim 0.25\,Z_\odot$, $M_\bullet \lesssim 6000\,M_\odot$), delineating a quantitative $[500, 6000]\,M_\odot$ PC-002297 Discovery Window.
- **What remains open:** Whether an off-nuclear X-ray source in the $[500, 6000]\,M_\odot$ discovery window (e.g., among eROSITA/Chandra/XMM-Newton/Einstein Probe HLXs in metal-poor dwarf/starburst galaxies) will be confirmed with spectroscopic host association, sub-Eddington thermal $L_X \propto T_{\rm in}^4$ or dynamical mass bounds, and a verified bound stellar companion; and, for ESO 243-49 HLX-1 specifically, both the definitive origin of its host star cluster (requiring low-state JWST/10-m absorption spectroscopy and deep H I mapping; `arXiv:2607.26137`) and the physical driver of its 2004–2022 light curve (e.g., a single TDE with radiation-pressure limit-cycle instabilities as favored by `arXiv:2607.26137`, versus a non-thin/magnetically arrested disk or alternative companion channel).

## Derivation

### 1. Four-Criterion Physical Framework (C1–C4)

An affirmative identification for PC-002297 requires simultaneous satisfaction of four necessary conditions:
- **C1 (Off-nuclear X-ray host association):** Confirmed X-ray source offset from the host galactic nucleus with spectroscopic redshift (or unambiguous multi-wavelength host association) ruling out background AGN or foreground stars (Kaaret, Feng & Roberts 2017, `arXiv:1703.10728`, Sec. 6).
- **C2 (IMBH mass above single-star collapse / ULX degeneracy):** Mass constrained to $M_\bullet \in [10^2, 10^5]\,M_\odot$ via sub-Eddington relativistic disk-continuum evolution ($L_X \propto T_{\rm in}^4$ with $kT_{\rm in} \approx 0.15\text{--}0.45\,\mathrm{keV}$), relativistic time-dependent disk/TDE fitting, or stellar/gas dynamics—breaking degeneracy with super-Eddington stellar-mass BH/neutron-star ULXs ($L_X \lesssim 10^{41}\,\mathrm{erg\,s^{-1}}$, $L \propto T^{-\gamma}$ outflow scaling; `arXiv:1703.10728`; Brightman et al. 2020, `arXiv:2001.07285`).
- **C3 (Bound stellar-companion feeding):** Direct dynamical or radiative evidence of ongoing mass transfer from a bound stellar companion (Roche-lobe overflow, wind capture, or self-consistent repeating partial TDE), distinguished from a single unbound TDE (Guolo 2026, `arXiv:2602.12970`) or diffuse ISM/AGN accretion (`arXiv:1807.03792`).
- **C4 (Non-nuclear origin):** Formation via in-situ cluster assembly (runaway stellar collisions and/or hierarchical BH mergers in a globular cluster [GC] or young massive cluster [YMC]) distinguished from the tidally stripped nuclear star cluster (NSC) of an accreted dwarf galaxy (Greene, Strader & Ho 2020, `arXiv:1911.09678`, Sec. 5 & 11; `arXiv:2111.08720`; `arXiv:2602.12970`).

---

### 2. Quantitative Test of the Repeating Partial-TDE Model for ESO 243-49 HLX-1 (`arXiv:2609.38694`)

ESO 243-49 HLX-1 ($d_L = 98\,\mathrm{Mpc}$, $z = 0.0224$, projected offset $\approx 8'' \approx 3.6\text{--}3.7\,\mathrm{kpc}$) exhibited quasi-periodic X-ray outbursts from 2004–2017 followed by a post-2017 low state (`arXiv:1508.03155`, `arXiv:1704.04434`, `arXiv:1704.05468`, `arXiv:2607.26137`). Yu, Mummery & Guolo (2026, `arXiv:2609.38694`) fitted the soft-state portions of the 2009–2017 outbursts (E2–E8) jointly with the September 2010 HST SED using `FitTeD` (`arXiv:2408.15048`), obtaining shared parameters $\log_{10}(M_\bullet/M_\odot) = 4.5 \pm 0.2$ ($M_\bullet = 3.162 \times 10^4\,M_\odot$), $\log_{10}(r_0/r_g) = 3.8 \pm 0.3$ (quoted median $r_0 \sim 2.8 \times 10^{13}\,\mathrm{cm}$, propagated $r_0/R_t(1\,M_\odot) = 12^{+8}_{-5}$), spin $a_\bullet = -0.2^{+0.6}_{-0.6}$, inclination $\iota = 54^{+19}_{-23}\deg$, per-outburst disk masses $\log_{10}(M_d/M_\odot) \in [-3.68, -3.24]$, and viscous timescales $t_{\rm visc} \in [19.07, 32.83]\,\mathrm{d}$, and inferred a best-fitting $0.5\,M_\odot$ ($0.53\,R_\odot$) MS donor via $M_{\rm strip} \approx \frac{1}{2}\beta^3 M_\star$ (their Eq. 19, Fig. 6–7).

Below we separate **unconditional internal inconsistencies within `2609.38694`'s soft-state fitting domain** (Sections 2.1, 2.2, and 2.4) from **conditional extensions** to the orbital timing (Section 2.3) and post-2017 low-state HST+Chandra data (Section 2.5).

#### 2.1 Unconditional Test I: Hill-Limit Roche Cutoff, Press–Teukolsky Tidal Energy, and Donor Density Ceiling

In the Hill limit ($q \equiv M_\star / M_\bullet \ll 1$; for HLX-1, $q \simeq 1.6 \times 10^{-5}$), the dimensionless effective potential around a star of mass $M_\star$ and spin rate $\Omega_{\rm rot}^2 = \alpha_{\rm rot} G M_\bullet / r_p^3$ at pericenter $r_p$, measured in units of $q^{1/3} r_p$, is
$$
\Phi(X,Y,Z) = -\frac{1}{R} - \frac{1}{2}(2 + \alpha_{\rm rot}) X^2 - \frac{1}{2}(\alpha_{\rm rot} - 1) Y^2 + \frac{1}{2} Z^2, \qquad R = \sqrt{X^2 + Y^2 + Z^2}.
$$
The $L_1$ Lagrange point lies at $x_{L1} = (2 + \alpha_{\rm rot})^{-1/3}$ with $\Phi_{L1} = -\frac{3}{2}(2 + \alpha_{\rm rot})^{1/3}$. Integrating the exact 3D volume enclosed by $\Phi \le \Phi_{L1}$ defines the volume-equivalent Roche radius $R_L = f_L(\alpha_{\rm rot}) q^{1/3} r_p$, so Roche-lobe overflow (tidal stripping) requires penetration factor $\beta \equiv R_t / r_p \ge \beta_{\rm RLOF} \equiv f_L(\alpha_{\rm rot})$, where $R_t \equiv R_\star (M_\bullet / M_\star)^{1/3}$:

| Rotational / Orbital Limit | $\alpha_{\rm rot}$ | $x_{L1}$ | $\beta_{\rm RLOF} = f_L$ | Max $r_p / R_t = 1/\beta_{\rm RLOF}$ |
| :--- | :---: | :---: | :---: | :---: |
| Circular synchronous ($e = 0$, Eggleton 1983 limit) | $1.00$ | $0.6934$ | $0.4933$ | $2.027$ |
| Eccentric non-rotating ($e \to 1$) | $0.00$ | $0.7937$ | $0.5464$ | $1.830$ |
| Eccentric pseudo-synchronous ($e = 0.97$) | $1.97$ | $0.6315$ | $0.4582$ | $2.182$ |
| Parabolic synchronous at pericenter ($e = 1$) | $2.00$ | $0.6300$ | $0.4573$ | $2.187$ |

This brackets the general-relativistic hydrodynamic partial-disruption cutoff of Ryu et al. (2020, `arXiv:2001.03502`, Eq. 17), $\widehat{R}_t \simeq 2.1\,r_t \iff \beta_{\min} = 0.4762$ (which Ryu et al. explicitly identify as the limiting pericenter for partial disruptions, independent of $M_\star$), and Guillochon & Ramirez-Ruiz (2013, `arXiv:1206.2350`), $\beta_{\min} = 0.50\text{--}0.60$.

Yu et al. (`2609.38694`, Sec. 3.3, Eq. 19 & Fig. 7) plot $\beta \simeq 0.08\text{--}0.11$ for their best-fitting $0.5\,M_\odot$ ($0.53\,R_\odot$) MS star and substitute it into $M_{\rm strip} \approx \frac{1}{2}\beta^3 M_\star$ as if partial tidal stripping extended smoothly to $\beta \ll \beta_{\min}$. In fact, at `2609.38694`'s median $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ ($r_p = r_0/2 = 1.4 \times 10^{13}\,\mathrm{cm}$) and $M_\bullet = 3.162 \times 10^4\,M_\odot$:
- For the $0.5\,M_\odot$ ($0.53\,R_\odot$) MS donor: $R_t = 1.469 \times 10^{12}\,\mathrm{cm}$, $r_p / R_t = 9.53$, **$\beta = 0.1049$** ($4.5\times$ below $\beta_{\min} = 0.4762$), surface tidal-to-self-gravity ratio $a_{\rm tidal}/g_\star = 2\beta^3 = 2.311 \times 10^{-3}$, and adiabatic parameter $\eta \equiv (r_p / R_t)^{3/2} = 29.42$.
- For a $1.0\,M_\odot$ ($1.0\,R_\odot$) MS donor: $R_t = 2.200 \times 10^{12}\,\mathrm{cm}$, $r_p/R_t = 6.36$, $\beta = 0.1571$, $2\beta^3 = 7.761 \times 10^{-3}$, and $\eta = 16.05$.

Evaluating the exact parabolic quadrupole Press–Teukolsky (1977) orbital integral $K_{2,-2}(y)$ via analytic contour deformation $u = s + i(1-\varepsilon)$ below the order-4 pole at $u = +i$ (factoring out $\exp(-2\sqrt{2}y/3)$ to eliminate underflow; verified contour-independent to $<10^{-6}$) for an $n = 3/2$ fully convective polytrope ($\omega_f = 1.455$, $Q_f = 0.491$) yields
$$
\log_{10}\!\left(\frac{\Delta E_{\rm tide}}{G M_\star^2 / R_\star}\right) = -35.53 \quad (0.5\,M_\odot\ \mathrm{MS}), \qquad -19.36 \quad (1.0\,M_\odot\ \mathrm{MS}).
$$
The encounter lies deep in the exponentially suppressed adiabatic regime where neither direct Roche overflow nor tidal heating can strip mass.

Inverting $\beta = R_t / r_p \ge \beta_{\min} = 0.4762$ at $r_p = r_0/(1+e)$ ($e = 0.9715$) gives a donor mean-density ceiling independent of the stellar mass–radius relation:
$$
\bar{\rho}_\star \equiv \frac{3 M_\star}{4\pi R_\star^3} \le \frac{3 M_\bullet}{4\pi (\beta_{\min} r_p)^3} = 0.0485\,\mathrm{g\,cm^{-3}} = 0.0344\,\bar{\rho}_\odot, \qquad R_\star \ge 3.07\,R_\odot\!\left(\frac{M_\star}{M_\odot}\right)^{1/3}.
$$
A $0.5\,M_\odot$ MS star ($\bar{\rho}_\star = 4.74\,\mathrm{g\,cm^{-3}}$) exceeds this ceiling by **$97.6\times$**; a $1.0\,M_\odot$ MS star exceeds it by **$29.1\times$**.

#### 2.2 Full Joint Posterior and Eccentricity Propagation

To ensure this exclusion is not an artifact of evaluating medians, we propagate uncertainties in two complementary ways: (i) directly from `2609.38694`'s published marginal posterior $r_0 / R_t(1\,M_\odot) = 12^{+8}_{-5}$ (requiring zero covariance assumption, with $\sigma[\log_{10}(r_0/R_t)] = 0.2280$), and (ii) from the 2D Gaussian $(\log_{10} M_\bullet = 4.5 \pm 0.2, \log_{10}(r_0/r_g) = 3.8 \pm 0.3)$ using the exact variance identity $\sigma^2[\log_{10}(r_0/R_t)] = \sigma_r^2 + \frac{4}{9}\sigma_M^2 + \frac{4}{3}\rho\,\sigma_M\sigma_r$, which implies $\rho(\log_{10} M_\bullet, \log_{10}(r_0/r_g)) = -0.698$ directly from `2609.38694`'s published 68% interval (matching the strong anti-correlation in their Fig. 3 corner plot). Exact linear-Gaussian tail probabilities $P(\beta \ge 0.4762)$ cross-checked against $N = 10^5$ Monte Carlo draws across $e \in [0.50, 0.99]$ yield:

| Posterior Specification | $e$ | $P(\beta \ge 0.4762)$ [$0.5\,M_\odot$ MS] | Exclusion [$0.5\,M_\odot$] | $P(\beta \ge 0.4762)$ [$1.0\,M_\odot$ MS] | Exclusion [$1.0\,M_\odot$] |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Direct published marginal ($12^{+8}_{-5}$) | $0.99$ | $0.0027$ | $2.78\sigma$ | $0.0222$ | $2.01\sigma$ |
| Direct published marginal ($12^{+8}_{-5}$) | $0.97$ | $0.0026$ | $2.80\sigma$ | $0.0212$ | $2.03\sigma$ |
| Direct published marginal ($12^{+8}_{-5}$) | $0.50$ | $0.0005$ | $3.32\sigma$ | $0.0054$ | $2.55\sigma$ |
| 2D Gaussian, inferred $\rho = -0.70$ | $0.99$ | $0.0014$ | $2.99\sigma$ | $0.0131$ | $2.22\sigma$ |
| 2D Gaussian, inferred $\rho = -0.70$ | $0.97$ | $0.0013$ | $3.01\sigma$ | $0.0125$ | $2.24\sigma$ |
| 2D Gaussian, inferred $\rho = -0.70$ | $0.50$ | $0.0002$ | $3.53\sigma$ | $0.0029$ | $2.76\sigma$ |
| 2D Gaussian, intermediate $\rho = -0.50$ | $0.97$ | $0.0042$ | $2.63\sigma$ | $0.0250$ | $1.96\sigma$ |
| 2D Gaussian, conservative $\rho = 0.00$ | $0.99$ | $0.0190$ | $2.07\sigma$ | $0.0617$ | $1.54\sigma$ |
| 2D Gaussian, conservative $\rho = 0.00$ | $0.50$ | $0.0072$ | $2.45\sigma$ | $0.0278$ | $1.91\sigma$ |

Lowering $e$ increases $r_p = r_0/(1+e)$ and **tightens** the exclusion. Moreover, Bandopadhyay, Coughlin & Nixon (2025, `arXiv:2504.18614`) showed that convective low-mass stars ($M_\star \lesssim 0.7\,M_\odot$) *decrease* in average density upon tidal mass loss, driving unstable runaway stripping—directly contradicting HLX-1's observed $2.8\times$ fluence decline from E2 ($\log_{10} M_d = -3.24$) to E8 ($\log_{10} M_d = -3.68$).

#### 2.3 Conditional Extension I: Evolved-Donor Orbital-Energy Normalization, GR Precession, and Tests of `2609.38694` Sec. 4.3's Timing Hypotheses

**Credit to Yu et al. (`arXiv:2609.38694`, Sec. 4.3):** Yu et al. already recognized and quantified the orbital-energy puzzle for their $0.5\,M_\odot$ MS donor in their Sec. 4.3 (Eqs. 23–25 and Fig. 9), showing that under direct identification of flare intervals with orbital periods, $\Delta\epsilon_{\rm orb}/(GM_\star/R_\star)$ grows to $\sim 0.68$ at E8—which they explicitly describe as *"difficult to reconcile with either shallow partial stripping or tidal heating"*—and proposing two possible ways to decouple observed flare intervals from orbital periods: (A) a missed/failed-disk pericenter return between E7 and E8 yielding an apparent doubling of the flare interval, or (B) a varying disk-formation delay $\tau_{\rm form}$ in $\Delta t_{{\rm flare},n} = P_{{\rm orb},n} + (\tau_{{\rm form},n+1} - \tau_{{\rm form},n})$ (their Eq. 24).

**What our analysis adds beyond `2609.38694` Sec. 4.3:**

1. **Evolved-donor binding-energy normalization (coupled to Sec. 2.1):** Using the observed X-ray outburst peak MJDs from Yan et al. (2015, `arXiv:1508.03155`, Table 3: E2–E7 at $55060, 55446, 55792, 56178, 56586, 57060$) and E8 from Soria et al. (2026, `arXiv:2607.26137`, Table 1: MJD $57869$), the peak-to-peak intervals are $P_k = [386, 346, 386, 408, 474, 809]\,\mathrm{d}$, giving $a_k = [32.81, 30.50, 32.81, 34.04, 37.62, 53.73]\,\mathrm{AU}$, $e_k = [0.9715, 0.9693, 0.9715, 0.9725, 0.9751, 0.9826]$, and $\Delta\epsilon_k = -GM_\bullet/(2a_{k+1}) + GM_\bullet/(2a_k)$. Replacing the excluded MS donor with an evolved star ($R_\star \ge 3.07\,R_\odot$) lowers $GM_\star/R_\star$ by **$3.30\times$** ($1\,M_\odot, 3.5\,R_\odot$ subgiant) or **$9.43\times$** ($1\,M_\odot, 10\,R_\odot$ RGB star) relative to `2609.38694`'s $0.5\,M_\odot, 0.53\,R_\odot$ MS normalization:

| Transition | Interval Change (d) | $\Delta\epsilon_{\rm orb}$ ($10^{14}\,\mathrm{erg\,g^{-1}}$) | $\Delta\epsilon / (GM_\star/R_\star)$ [$0.5\,M_\odot$ MS; cf. `2609.38694` Fig. 9] | $\Delta\epsilon / (GM_\star/R_\star)$ [$1\,M_\odot, 3.5\,R_\odot$ SG] | $\Delta\epsilon / (GM_\star/R_\star)$ [$1\,M_\odot, 10\,R_\odot$ RGB] |
| :--- | :---: | :---: | :---: | :---: | :---: |
| E2$\to$E3 to E3$\to$E4 | $386 \to 346$ | $-3.235$ | $-0.180$ | $-0.593$ | $-1.696$ |
| E3$\to$E4 to E4$\to$E5 | $346 \to 386$ | $+3.235$ | $+0.180$ | $+0.593$ | $+1.696$ |
| E4$\to$E5 to E5$\to$E6 | $386 \to 408$ | $+1.551$ | $+0.086$ | $+0.285$ | $+0.813$ |
| E5$\to$E6 to E6$\to$E7 | $408 \to 474$ | $+3.919$ | $+0.218$ | **$+0.719$** | **$+2.055$** |
| E6$\to$E7 to E7$\to$E8 | $474 \to 809$ | $+11.178$ | $+0.621$ | **$+2.051$** | **$+5.859$** |

In general-relativistic partial-disruption simulations (Ryu et al. 2020, `arXiv:2001.03503`, Table 1), all shallow-stripping cases ($M_{\rm rem}/M_\star \ge 0.81$) leave *more bound* (negative-$\Delta\epsilon$) remnants with $|\Delta\epsilon| \sim 10^{-3}\Delta\epsilon_{\rm debris}$, while positive kicks in Coughlin & Nixon (2025, `arXiv:2503.19018`) reach $\Delta\epsilon_{\rm kick} = \frac{1}{2}v_{\rm kick}^2 \sim 0.32\text{--}0.49\,GM_\star/R_\star$ only for deep core disruptions ($M_c/M_\star \lesssim 0.5$) and weaken sharply for shallow stripping. Thus, for an evolved donor, not only the E7$\to$E8 step ($2.05\text{--}5.86\,GM_\star/R_\star$) but even the **earlier E5$\to$E6$\to$E7 step ($0.72\text{--}2.06\,GM_\star/R_\star$)**—where no flare was missed—already exceeds non-destructive stripping kicks.

2. **Quantitative GR apsidal precession and Peters (1964) GW drift:** While `2609.38694` Sec. 4.3 mentions weak relativistic precession qualitatively, evaluating it explicitly at $r_p = 1.4 \times 10^{13}\,\mathrm{cm}$ ($2998\,r_g$) gives
$$
\Delta\phi_{\rm GR} = \frac{6\pi G M_\bullet}{c^2 r_p (1 + e)} = 3.189 \times 10^{-3}\,\mathrm{rad} = 0.183^\circ.
$$
Because $\frac{1}{8}\Delta\phi_{\rm GR}^2 = 1.271 \times 10^{-6} \ll 1 - e = 0.0285$, the bound debris stream self-intersects at
$$
R_{\rm SI} = \frac{(1+e)r_p}{1 - e\cos(\Delta\phi_{\rm GR}/2)} = 64.68\,\mathrm{AU} = 0.99996\,r_{\rm ap},
$$
virtually at apocenter, where orbital velocities are minimal and GR-driven shocks cannot circularize debris promptly to $r_0 = 2r_p = 1.87\,\mathrm{AU}$ (compare Jin et al. 2025, `arXiv:2501.09580`, who find $>4\,\mathrm{yr}$ circularization times for a $\sim 10^5\,M_\odot$ IMBH even at $\beta \sim 1$). Peters (1964) GW orbital decay for a $1\,M_\odot$ star at $P = 380\,\mathrm{d}$, $e = 0.9712$ is $\dot{P}_{\rm GW} = -1.053 \times 10^{-10}$ ($\Delta P = -4.003 \times 10^{-8}\,\mathrm{d\,orbit^{-1}}$), opposite in sign and negligible.

3. **Quantitative constraints on `2609.38694` Sec. 4.3's two escape hatches:**
   - **Escape hatch A (missed / failed-disk return between E7 and E8):** Splitting the $809\,\mathrm{d}$ E7$\to$E8 gap into two orbits gives mean period $404.5\,\mathrm{d}$, which is **shorter** than the preceding $474\,\mathrm{d}$ E6$\to$E7 interval ($2 \times 474 = 948\,\mathrm{d} > 809\,\mathrm{d}$, a **$139\,\mathrm{d}$ deficit**). Thus, a missed return **cannot** reconcile monotonic orbital expansion with constant $\tau_{\rm form}$: an equal $404.5\,\mathrm{d}$ split requires a *negative* energy jump $\Delta\epsilon(474 \to 404.5\,\mathrm{d}) = -4.157 \times 10^{14}\,\mathrm{erg\,g^{-1}}$ ($-0.231\,GM_\star/R_\star$ for $0.5\,M_\odot$ MS, **$-0.763\,GM_\star/R_\star$** for $3.5\,R_\odot$ SG, **$-2.179\,GM_\star/R_\star$** for $10\,R_\odot$ RGB), or else a sudden $\ge 139\,\mathrm{d}$ *drop* in $\tau_{\rm form}$ for E8 immediately following a passage that failed to circularize. Nor does it alleviate the preceding E5$\to$E6$\to$E7 jump ($0.72\text{--}2.06\,GM_\star/R_\star$ for an evolved donor).
   - **Escape hatch B (varying disk-formation delay $\tau_{\rm form}$, Eq. 24 of `2609.38694`):** Holding the true orbital period fixed at $P_{\rm orb} = 380\,\mathrm{d}$ ($386\,\mathrm{d}$) across E2–E8 requires step-wise delay changes $\Delta\tau_{\rm form} = [+6, -34, +6, +28, +94, +429]\,\mathrm{d}$ ($[0, -40, 0, +22, +88, +423]\,\mathrm{d}$) and a cumulative E4$\to$E8 delay growth of **$+557\,\mathrm{d}$ ($1.47\,P_{\rm orb}$)** (or $+533\,\mathrm{d} = 1.38\,P_{\rm orb}$)—meaning E8's disk would have had to circularize $>1.4$ orbital periods after pericenter while preserving the same $r_0$ and fast $t_{\rm visc} = 19.07\,\mathrm{d}$.
   - **Scope:** Because $\tau_{\rm form}$ is not directly observed, our orbital-energy contradiction is **explicitly conditional** on flare intervals tracking orbital periods without large non-monotonic $\tau_{\rm form}$ variations of order $\gtrsim P_{\rm orb}$ (whereas Sections 2.1–2.2 and 2.4 hold unconditionally regardless of $\tau_{\rm form}$).

#### 2.4 Unconditional Test II: `FitTeD` Soft-State Thin-Disk Viscous-Timescale Inconsistency at $r_0 = 6000\,r_g$

In `FitTeD` (Mummery et al. 2025, `arXiv:2408.15048`, Eqs. 1, 8, 14–15), matching the Newtonian limit of Eq. (1) to Lynden-Bell & Pringle (1974) gives $W^r{}_\phi = \frac{3}{2}\nu\Omega_K = \frac{3}{2}\alpha(H/R)^2 \Omega_K^2 r^2$ (note that the alternative convention $W^r{}_\phi = \alpha c_s^2$ would raise $\alpha_{\rm req}$ by a further factor $3/2$), relating `FitTeD`'s viscous timescale parameter $t_{\rm visc}$ algebraically to Shakura–Sunyaev disk parameters at $r_0$ by
$$
t_{\rm visc} = \frac{4}{3(3 - 2\mu)^2}\left[\alpha\left(\frac{H}{R}\right)^2 \Omega_K(r_0)\right]^{-1},
$$
with prefactor $4/27 = 0.1481$ for `FitTeD`'s default stress index $\mu = 0$ ($\Omega_K(r_0) = \sqrt{GM_\bullet/r_0^3}$). Solving self-consistent vertical hydrostatic and radiative balance (`arXiv:2408.15048`, Eq. 18) at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ ($6000\,r_g$),
$$
\Omega_K^2 H^2 = \frac{k_B T_c}{\mu_{\rm mol} m_p} + \frac{2 a_{\rm rad} T_c^4}{3\Sigma} H, \qquad T_c^4 = \frac{3}{8}\kappa(\rho, T_c)\,\Sigma\,T_{\rm eff}^4, \qquad \kappa = \kappa_{\rm es} + 5 \times 10^{24}\,\rho\,T_c^{-3.5},
$$
with $\kappa_{\rm es} = 0.34\,\mathrm{cm^2\,g^{-1}}$ and $\mu_{\rm mol} = 0.61$, yields:

| Configuration at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ | $\Sigma$ ($\mathrm{g\,cm^{-2}}$) | $T_c$ ($\mathrm{K}$) | $H/R$ | $P_{\rm gas}/P_{\rm rad}$ | $t_{\rm visc}$ or $\alpha_{\rm req}$ | $H/R_{\rm req}(\alpha=0.3)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Steady SS disk ($\dot{M}_{\rm Edd}$, $\alpha = 0.1$) | $29073$ | $113718$ | $0.0132$ | $1.44$ | **$t_{\rm visc} = 7119\,\mathrm{d}$ ($19.5\,\mathrm{yr}$)** | — |
| Steady SS disk ($\dot{M}_{\rm Edd}$, $\alpha = 0.3$) | $11549$ | $90053$ | $0.0121$ | $1.25$ | **$t_{\rm visc} = 2828\,\mathrm{d}$ ($7.7\,\mathrm{yr}$)** | — |
| `FitTeD` E2 ($t_{\rm visc} = 26.54\,\mathrm{d}$, $T_{\rm eff} = 10800\,\mathrm{K}$) | $232.3$ | $31475$ | $0.0077$ | $0.93$ | **$\alpha_{\rm req} = 79.2$** | $0.125$ |
| `FitTeD` E3 ($t_{\rm visc} = 32.83\,\mathrm{d}$, $T_{\rm eff} = 10501\,\mathrm{K}$) | $180.3$ | $29054$ | $0.0073$ | $0.96$ | **$\alpha_{\rm req} = 70.7$** | $0.112$ |
| `FitTeD` E4 ($t_{\rm visc} = 20.27\,\mathrm{d}$, $T_{\rm eff} = 10000\,\mathrm{K}$) | $113.8$ | $25161$ | $0.0067$ | $1.02$ | **$\alpha_{\rm req} = 136.0$** | $0.143$ |
| `FitTeD` E8 ($t_{\rm visc} = 19.07\,\mathrm{d}$, $T_{\rm eff} = 9500\,\mathrm{K}$) | $84.3$ | $22680$ | $0.0062$ | $1.11$ | **$\alpha_{\rm req} = 167.1$** | $0.147$ |

Varying the stress index across $\mu \in [-0.5, +0.5]$ for E3 ($H/R = 0.0073$) gives $\alpha_{\rm req} = 39.9$ ($\mu = -0.5$), $70.9$ ($\mu = 0$), $81.4$ (Zone B, $\mu = +0.10$), $102.1$ (Zone C, $\mu = +0.25$), and $159.5$ ($\mu = +0.50$). Propagating the full 2D posterior ($N = 50{,}000$, $\rho = -0.70$, $t_{\rm visc} = 27 \pm 6\,\mathrm{d}$) even under a deliberately inflated isothermal midplane temperature $T_c = 10^5\,\mathrm{K}$ ($3.4\times$ hotter than $29{,}054\,\mathrm{K}$) plus Eddington radiation pressure yields $\alpha_{\rm req} = 45.8^{+26.6}_{-18.6}$ with **$P(\alpha_{\rm req} > 1) = 99.92\%$**, **$P(\alpha_{\rm req} > 0.3) = 99.99\%$**, and $H/R_{\rm req}(\alpha = 0.3) = 0.130^{+0.066}_{-0.043}$ ($P(H/R_{\rm req} > 0.1) = 73.84\%$). Because this discrepancy holds strictly inside the high/soft state where `FitTeD` is fitted, `2609.38694`'s $(r_0, t_{\rm visc})$ solution violates the thin-disk physical domain ($\alpha \lesssim 0.3$, $H/R \ll 1$) on which `FitTeD` itself is formulated.

#### 2.5 Conditional Extension II: Stacked `FitTeD` Comparison Against Soria et al. (2026) 2010–2022 HST + Chandra Data

Yu et al. (`2609.38694`) fitted only 2009–2017 soft-state X-rays and September 2010 HST photometry, explicitly restricting their thin-disk X-ray light-curve fit to the soft state ($L_{\rm bol}/L_{\rm Edd} \gtrsim 0.2$; Sec. 2.2.2 & Sec. 4.2) because below that threshold the inner disk transitions to a geometrically thick, radiatively inefficient hard-state flow. At the same time, in Sec. 4.5 (Caveats, point 4), Yu et al. note that at the non-soft-state HST epochs, *"the outer disk can remain luminous after the hotter inner disk has faded because it cools more slowly"*, deferring multi-epoch UV/optical modeling to Paper II.

To test this outer-disk extrapolation quantitatively against all five HST epochs (2010, 2012, 2013, 2018, 2022) and the 2022 Chandra observation in Soria et al. (2026, `arXiv:2607.26137`, Tables 1 & 3, Sec. 3.2), we implement the analytical `FitTeD` Green's function (`arXiv:2408.15048`, Eqs. 9–15, $\mu = 0$, $a_\bullet = -0.2$, $\iota = 54^\circ$, Done et al. color correction $f_{\rm col}(T)$; verified mass conservation $\int 2\pi r\Sigma\,\mathrm{d}r / M_d = 1.000025$ at $t = 1\,\mathrm{d}$) $T^4$-stacked across E2–E8 using `2609.38694`'s Table 1 parameters, under both Yu+26's extinction ($E(B-V)_{\rm Gal} = 0.02$ CCM89 + $0.09$ Calzetti) and Soria+26's extinction ($0.011 + 0.136$ CCM89):

| HST Epoch (MJD) | $L_{\rm bol}/L_{\rm Edd}$ | $kT_{\rm col,max}$ ($\mathrm{keV}$) | $L_X^{\rm mod}$ ($\mathrm{erg\,s^{-1}}$) | $\nu L_\nu({\rm F140})^{\rm mod}$ | $\nu L_\nu({\rm F140})^{\rm obs}_{\rm Yu}$ | Obs/Mod (Yu / Soria) | F140/F300 (Mod / Obs) | $T(r_0)$ ($\mathrm{K}$) | $R(T > 10^4\,\mathrm{K})$ ($\mathrm{cm}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2010 (55462.60) | $0.615$ | $0.152$ | $1.69 \times 10^{42}$ | $3.99 \times 10^{40}$ | $4.16 \times 10^{40}$ | $1.04$ / $1.17$ | $1.73$ / $1.84$ | $10501$ | $3.09 \times 10^{13}$ |
| 2012 (56250.76) | $0.236$ | $0.123$ | $5.12 \times 10^{41}$ | $2.16 \times 10^{40}$ | $2.85 \times 10^{40}$ | $1.32$ / $1.48$ | $1.64$ / $2.23$ | $8527$ | $2.41 \times 10^{13}$ |
| 2013 (56478.80) | $0.079$ | $0.096$ | $1.19 \times 10^{41}$ | $1.06 \times 10^{40}$ | $1.09 \times 10^{40}$ | $1.04$ / $1.16$ | $1.59$ / $1.94$ | $6709$ | $1.74 \times 10^{13}$ |
| 2018 (58422.00) | $0.038$ | $0.082$ | $4.09 \times 10^{40}$ | $6.44 \times 10^{39}$ | $9.62 \times 10^{39}$ | $1.49$ / $1.67$ | $1.58$ / $2.19$ | $5627$ | $1.37 \times 10^{13}$ |
| 2022 (59721.64) | $0.016$ | $0.068$ | $1.06 \times 10^{40}$ | $3.60 \times 10^{39}$ | $9.02 \times 10^{39}$ | **$2.51$ / $2.81$** | **$1.57$ / $2.49$** | **$4550$** | $1.03 \times 10^{13}$ |

Evaluating 2010 F140LP at its exact Soria+26 Table 1 observation date (MJD $55452.28$, $10.3\,\mathrm{d}$ before F300X at MJD $55462.60$) improves the 2010 soft-state match even further to $\nu L_\nu({\rm F140})^{\rm mod} = 4.29 \times 10^{40}\,\mathrm{erg\,s^{-1}}$ ($\mathrm{obs/mod} = 0.97$) and $\mathrm{F140/F300} = 1.86$ vs observed $1.84$. The multi-epoch comparison yields two sharply distinct conclusions:

1. **2022 Chandra X-ray luminosity is NOT over-predicted (and confirms exit from the thin-disk soft state):** Soria et al. (`2607.26137`, Sec. 3.2) fit the ~18 net-count 2022 Chandra spectrum (with fixed $N_{H,{\rm int}} = 5 \times 10^{20}\,\mathrm{cm^{-2}}$, 90% confidence intervals) with three acceptable models:
   - `diskbb`: $L_X = 6.9^{+6.1}_{-3.5} \times 10^{39}\,\mathrm{erg\,s^{-1}}$ ($[3.40 \times 10^{39},\, 1.30 \times 10^{40}]\,\mathrm{erg\,s^{-1}}$),
   - power-law (Soria+26's adopted baseline, $\Gamma = 0.8^{+0.9}_{-1.0}$): $L_X = 8.6^{+8.4}_{-3.9} \times 10^{39}\,\mathrm{erg\,s^{-1}}$ ($[4.70 \times 10^{39},\, 1.70 \times 10^{40}]\,\mathrm{erg\,s^{-1}}$),
   - redshifted blackbody (`zbb`, $T_{\rm bb} = 1.1^{+0.9}_{-0.4}\,\mathrm{keV}$): $L_X = 4.9^{+5.1}_{-2.3} \times 10^{39}\,\mathrm{erg\,s^{-1}}$ ($[2.60 \times 10^{39},\, 1.00 \times 10^{40}]\,\mathrm{erg\,s^{-1}}$).
   The stacked thin-disk value $L_X = 1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$ lies **within** the 90% confidence ranges of both the `diskbb` and power-law fits and only $6\%$ above the `zbb` upper bound; it is **not** a demonstrated X-ray luminosity over-prediction. Spectrally, however, the extrapolated thin disk has $L_{\rm bol}/L_{\rm Edd} = 0.016$ (far below `2609.38694`'s $\sim 0.2$ soft-to-hard transition) and peaks at $kT_{\rm col,max} = 0.068\,\mathrm{keV}$ with only $0.03\%$ of its $0.3\text{--}10\,\mathrm{keV}$ flux above $1\,\mathrm{keV}$, whereas Chandra detects hard photons ($\Gamma = 0.8^{+0.9}_{-1.0}$)—confirming that the inner disk had indeed left the thin-disk soft state as stated in `2609.38694` Sec. 4.2.

2. **2022 HST UV deficit, color reversal, and inner-disk truncation test (explicitly conditional on extrapolating the cooling outer disk into the 2022 low state):** Assuming the 2022 UV continuum originates from the viscously cooling outer disk of E2–E8 (as contemplated in `2609.38694` Sec. 4.5), three discrepancies emerge:
   - **Far-UV deficit:** Predicted F140LP is **$2.51\times$ too faint** ($2.81\times$ under Soria+26 extinction; still $2.18\times$ too faint, $4.14 \times 10^{39}\,\mathrm{erg\,s^{-1}}$, even adding unmodeled 2004+2008 outbursts with E2 parameters).
   - **Extinction- and distance-independent UV color reversal ($3.74\text{--}4.75\sigma$):** In $\Delta(m_{\rm F140LP} - m_{\rm F300X})_{2010\to 2022}$, all constant extinction and distance factors cancel. Observed photometry **blued** by $-0.330 \pm 0.117\,\mathrm{mag}$ ($+0.33 \to 0.00\,\mathrm{mag}$), whereas the cooling `FitTeD` disk **reddens** by $+0.106\,\mathrm{mag}$ (**$3.74\sigma$**) using simultaneous 2010 MJD 55462.6, or by $+0.185\,\mathrm{mag}$ (**$4.42\sigma$**) using Table 1's exact split 2010 MJDs (55452.28 / 55462.60). Adding Soria+26's constant $4720\,\mathrm{K}$ old cluster ($R_{\rm bb,c} = 8.49 \times 10^{13}\,\mathrm{cm}$, contributing $9.51 \times 10^{-6}$ in F140LP and $2.57\%$ in F300X in 2022) increases the model reddening to $+0.145\,\mathrm{mag}$ (**$4.08\sigma$**, same MJD) or $+0.224\,\mathrm{mag}$ (**$4.75\sigma$**, split MJD).
   - **Outer-disk cooling and inner-disk truncation sensitivity:** By 2022, $T(r_0) = 4550\,\mathrm{K}$ falls below hydrogen ionization ($\sim 6500\,\mathrm{K}$), violating constant-$\alpha$ fully ionized diffusion. Crucially, modifying the 2022 thin disk for a canonical low/hard-state transition—truncating the inner thin disk inside $r_{\rm trunc}$ into an optically thin ADAF/corona (Narayan & Yi 1995; Yu et al. Sec. 4.2)—**cannot relieve** the UV mismatch, because removing hotter inner annuli removes F140LP faster than F300X:

| 2022 Inner Truncation $r_{\rm trunc}$ | $\nu L_\nu({\rm F140})^{\rm mod}$ ($\mathrm{erg\,s^{-1}}$) | F140LP Obs(Yu)/Mod | $\Delta(m_{\rm F140}-m_{\rm F300})$ (same 2010 MJD) | Color Discrepancy |
| :---: | :---: | :---: | :---: | :---: |
| $r_{\rm ISCO} = 6.6\,r_g$ (untruncated) | $3.60 \times 10^{39}$ | $2.51\times$ | $+0.106\,\mathrm{mag}$ | $3.74\sigma$ |
| $50\,r_g$ | $3.56 \times 10^{39}$ | $2.53\times$ | $+0.115\,\mathrm{mag}$ | $3.82\sigma$ |
| $200\,r_g$ | $3.28 \times 10^{39}$ | $2.75\times$ | $+0.179\,\mathrm{mag}$ | $4.36\sigma$ |
| $500\,r_g$ | $1.71 \times 10^{39}$ | $5.27\times$ | $+0.633\,\mathrm{mag}$ | $8.26\sigma$ |
| $1000\,r_g$ | $3.79 \times 10^{38}$ | $23.76\times$ | $+1.562\,\mathrm{mag}$ | $16.22\sigma$ |
| $2000\,r_g$ | $2.14 \times 10^{37}$ | $421.90\times$ | $+3.264\,\mathrm{mag}$ | $30.82\sigma$ |

Thus, *conditional on extrapolating `2609.38694`'s outer thin disk into the 2022 low state* (with or without inner ADAF truncation and with or without an old cluster), the cooling disk fails both the 2022 far-UV flux and UV color evolution; matching 2022 HST requires a distinct hot ($T \sim 3 \times 10^4\,\mathrm{K}$) UV component outside `2609.38694`'s model (e.g., Soria+26's shrinking outflow photosphere or an unmodeled post-2017 mass-supply/reheating source).

---

### 3. Non-Nuclear Assembly Bounds: NR GW-Recoil Survival, Scouring, and VMS Winds (C4)

#### 3.1 Numerical-Relativity Recoil Benchmarks and Multi-Generation Retention Chains

Using the Gerosa & Kesden (2016, `arXiv:1605.01067`, Eqs. 36–47) numerical-relativity remnant mass, final spin, and gravitational-wave recoil formulas—verified against all four standard NR benchmarks ($[q=1, \chi=0] \to v_k = 0.00\,\mathrm{km\,s^{-1}}, \chi_f = 0.6865, M_f/M = 0.9517$; $[q=0.36, \chi=0] \to v_k = 175.21\,\mathrm{km\,s^{-1}}$; equal-mass superkick $\to 3677.76\,\mathrm{km\,s^{-1}}$; $50^\circ$ hangup-kick $\to 4912.9\,\mathrm{km\,s^{-1}}$)—we simulate isotropic repeated mergers with $m_2 = 25\,M_\odot$, $\chi_2 = 0.1$ ($N = 10^4$ trials per seed, $5 \times 10^3$ for $1000 \to 3 \times 10^4\,M_\odot$):

| Growth Chain ($m_2 = 25\,M_\odot, \chi_2 = 0.1$) | Median $\max v_k$ ($\mathrm{km\,s^{-1}}$) | Median $\chi_{\rm end}$ | $P_{\rm surv}(50)$ | $P_{\rm surv}(100)$ | $P_{\rm surv}(150)$ | $P_{\rm surv}(250)$ | $P_{\rm surv}(400)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Unseeded 1G BH ($30 \to 300\,M_\odot$) | $974.9$ | $0.40$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.0001$ | $0.0209$ |
| Unseeded 1G BH ($30 \to 1000\,M_\odot$) | $967.1$ | $0.24$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.0000$ | $0.0242$ |
| Small seed ($150 \to 1000\,M_\odot$) | $223.3$ | $0.24$ | $0.0000$ | $0.0000$ | $0.1309$ | $0.6246$ | $0.9435$ |
| Medium seed ($300 \to 1000\,M_\odot$) | $68.4$ | $0.24$ | $0.0281$ | $0.8918$ | $0.9926$ | $1.0000$ | $1.0000$ |
| Runaway seed ($500 \to 3000\,M_\odot$) | $26.3$ | $0.14$ | **$0.9920$** | $1.0000$ | $1.0000$ | $1.0000$ | $1.0000$ |
| Heavy seed ($1000 \to 3 \times 10^4\,M_\odot$) | $7.0$ | $0.05$ | $1.0000$ | $1.0000$ | $1.0000$ | $1.0000$ | $1.0000$ |

Three structural constraints follow:
1. **Unseeded hierarchical growth is suppressed in non-nuclear clusters:** Achieving NSC-scale retention ($v_{\rm esc} \ge 300\,\mathrm{km\,s^{-1}}$) requires $M_{\rm cl} = v_{\rm esc}^2 r_h / (2G) = 1.05 \times 10^7\,M_\odot$ ($r_h = 1\,\mathrm{pc}$) to $3.14 \times 10^7\,M_\odot$ ($r_h = 3\,\mathrm{pc}$)—nuclear-star-cluster / ultra-compact-dwarf masses, in agreement with Mapelli et al. (2021, `arXiv:2103.05016`) and Chattopadhyay et al. (2026, `arXiv:2604.09773`).
2. **Runaway seed threshold ($M_{\rm seed} \gtrsim 500\,M_\odot$):** In a GC or YMC with $v_{\rm esc} \simeq 50\,\mathrm{km\,s^{-1}}$, retention transitions sharply between $300\,M_\odot$ ($2.81\%$) and $500\,M_\odot$ ($99.20\%$).
3. **Dynamical scouring budget:** Integrating a Kroupa (2001) IMF ($0.08\text{--}150\,M_\odot$) gives a stellar-BH mass fraction $f_{\rm BH} = 6.57\%$ at low $Z$ and $3.13\%$ at solar $Z$. Per Martinez, González Prieto & Rasio (2026, `arXiv:2602.23431`, Eq. 20), binary-single hardening gives $\langle\Delta_a\rangle = -0.14(1 - e^{-5q}) \simeq -0.70\,q$ for $q \ll 1$, ejecting **$1.43\,M_\bullet$ of BH mass per $e$-folding** of orbital hardening before GW merger, sharply limiting post-seed hierarchical growth in clusters with $M_{\rm cl} \lesssim 10^6\,M_\odot$.

#### 3.2 Metallicity-Dependent VMS Wind Ceiling and Application to MGG-11 and $\ge 10^4\,M_\odot$ Off-Nuclear Systems

Evaluating the Vink (2018) optically thick VMS mass-loss rate used in Rantala, Naab & Lahén (2026, `arXiv:2601.07917`, Eq. 5), $\log_{10}(\dot{M}/M_\odot\,\mathrm{yr}^{-1}) = -9.13 + 2.1\log_{10}(M/M_\odot) + 0.74\log_{10}(Z/Z_\odot)$, the mass where the wind evaporation timescale $t_{\rm wind} \equiv M/\dot{M}$ equals the $3\,\mathrm{Myr}$ massive-star core-collapse timescale is:
- $Z = 0.01\,Z_\odot$: **$5717\,M_\odot$** (matching Rantala+26's $\sim 6000\,M_\odot$ direct $N$-body runaway ceiling),
- $Z = 0.10\,Z_\odot$: **$1215\,M_\odot$**,
- $Z = 0.25\,Z_\odot$: **$656\,M_\odot$**,
- $Z = 0.50\,Z_\odot$: **$411\,M_\odot$**,
- $Z = 1.00\,Z_\odot$: **$258\,M_\odot$**.

Applying this directly to MGG-11 near M82 X-1 (Portegies Zwart et al. 2004, `arXiv:astro-ph/0402622`: $M_{\rm cl} = (3.5 \pm 0.7)\times 10^5\,M_\odot$, $r_h \simeq 1.2\,\mathrm{pc}$, $\Sigma_h = M_{\rm cl}/(2\pi r_h^2) = 3.87 \times 10^4\,M_\odot\,\mathrm{pc}^{-2}$, $v_{\rm esc} = 50.1\,\mathrm{km\,s^{-1}}$, solar metallicity): optically thick VMS winds cap collisional growth at $M_{\rm VMS} \lesssim 258\,M_\odot$ (collapsing to $M_\bullet \lesssim 140\,M_\odot$, consistent with Torniamenti, Mapelli & Boco 2025, `arXiv:2510.12465` and Mestichelli, Rastello & Mapelli 2026, `arXiv:2602.17762`), and $v_{\rm esc} = 50.1\,\mathrm{km\,s^{-1}}$ prevents unseeded hierarchical growth from $140\,M_\odot$ ($P_{\rm surv} = 0.0000$). Conversely, all five well-constrained $\ge 10^4\,M_\odot$ off-nuclear IMBHs with host-cluster mass measurements exceed Rantala+26's $6000\,M_\odot$ low-$Z$ runaway ceiling by **$2.8\text{--}15.2\times$** ($2.9\text{--}15.9\times$ relative to $5717\,M_\odot$) with $M_\bullet/M_{\rm cl} = 0.25\text{--}1.46\%$:
- **X-ray transients:** ESO 243-49 HLX-1 ($3.16 \times 10^4\,M_\odot$, $M_{\rm cl} \sim 3.5 \times 10^6\,M_\odot$, $0.90\%$, $5.3\times$ ceiling), 3XMM J2150-05 ($5.0 \times 10^4\,M_\odot$, $2.0 \times 10^7\,M_\odot$, $0.25\%$, $8.3\times$), EP240222a ($7.7 \times 10^4\,M_\odot$, $8.1 \times 10^6\,M_\odot$, $0.95\%$, $12.8\times$).
- **Non-X-ray dynamical clusters:** $\omega$ Centauri ($M_{\bullet,\min} = 1.66 \times 10^4\,M_\odot$, $\sim 3.5 \times 10^6\,M_\odot$, $\ge 0.47\%$, $2.8\times$), M31 B023-G078 ($9.1 \times 10^4\,M_\odot$, $6.22 \times 10^6\,M_\odot$, $1.46\%$, $15.2\times$).

---

### 4. Non-Exhaustive Literature Summary of Representative IMBH Candidates

To place our quantitative results in observational context—without claiming an exhaustive catalog count—Tables 4A and 4B summarize representative **off-nuclear X-ray candidates** separately from **non-X-ray dynamical and gravitational-wave IMBH benchmarks**. Each criterion is sourced to the opened literature, and genuinely open or disputed properties are marked `Undetermined` or `Disputed` rather than forced to binary fail values.

#### Table 4A. Non-Exhaustive Summary of Representative Off-Nuclear X-Ray Candidates

| Off-Nuclear X-Ray Source | $M_\bullet$ ($M_\odot$) | C1 (Off-nuc X-ray Host) | C2 (IMBH Mass $10^2\text{--}10^5\,M_\odot$) | C3 (Bound Companion) | C4 (Non-Nuclear Origin) | Evidence & Sources |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **ESO 243-49 HLX-1** | $3.16 \times 10^4$ | **Supported** (single-line $z$) | **Supported** (disk models) | **Undetermined** (MS rpTDE excluded) | **Undetermined** (stripped NSC favored) | H$\alpha$ at $z=0.0239$ (`1703.10728`, `1704.04434`; disappeared by 2014, `2607.26137`); `2609.38694` MS rpTDE fails Sec. 2.1–2.5; `2607.26137` favors single TDE + disk instabilities; old $\sim 2\text{--}5\times 10^6\,M_\odot$ cluster & $5.3\times$ wind ceiling favor stripped NSC (`1911.09678`, `2607.26137`), pending low-state spectroscopy |
| **3XMM J2150-05** | $5\times 10^4\text{--}10^5$ | **Supported** ($12.6\,\mathrm{kpc}$) | **Supported** (thermal TDE) | **Not met** (single TDE) | **Disfavored** (stripped NSC) | Monotonically decaying 10-yr X-ray TDE in $10^{7.3\pm 0.3}\,M_\odot$ cluster (`1806.05692`, `2602.12970`); $8.3\times$ above low-$Z$ runaway cap |
| **EP240222a** | $(7.7 \pm 4.0)\times 10^4$ | **Supported** ($z=0.03251$, $34.4\,\mathrm{kpc}$) | **Supported** (slim disk) | **Not met** (single TDE) | **Disfavored** (dwarf satellite) | Prompt spectroscopic TDE with $>4\,\mathrm{yr}$ rise in $g-r\approx 0.55$, $\log M_*=6.91$ ($8.1\times 10^6\,M_\odot$) dwarf satellite (`2501.09580`, `2602.12970`) |
| **NGC 6099 HLX-1** | $\sim 10^4$ (if assoc.) | **Undetermined** (no spec-$z$) | **Undetermined** ($z$-dependent) | **Undetermined** (TDE vs pTDE) | **Undetermined** | Soft $kT\approx 0.2\,\mathrm{keV}$ transient near NGC 6099 ($139\,\mathrm{Mpc}$), blue counterpart consistent with cluster or disk; background AGN not completely ruled out (`2503.00904`) |
| **AT2024tvd** | $10^{6\pm 1}$ | **Supported** ($z=0.045$, $0.81\,\mathrm{kpc}$) | **Disfavored** ($\sim 10^6\,M_\odot$) | **Not met** (single TDE) | **Disfavored** (wandering SMBH) | Offset optical/X-ray TDE from wandering/recoiling MBH in minor merger; host limit $<10^{7.6}\,M_\odot$ (`2502.17661`, `2602.12970`) |
| **NGC 5252 ULX-1** | $10^{3.5}\text{--}2\times 10^6$ | **Supported** ($10\,\mathrm{kpc}$) | **Undetermined** (spans SMBH) | **Disfavored** (ISM/AGN jet) | **Disfavored** (stripped dwarf AGN) | Kinematically associated VLBA double radio jet, $L/L_{\rm Edd}\sim 10^{-3}$; stripped dwarf low-mass AGN (`1807.03792`, `1911.09678`) |
| **M82 X-1** | $\sim 20\text{--}573$ | **Supported** (M82) | **Disputed** (ULX outflow) | **Undetermined** (60-d is X-2) | **Disfavored** (MGG-11 $Z\approx Z_\odot$) | Twin QPOs suggest $428\pm 105\,M_\odot$ (`1501.03180`), but NuSTAR/Chandra show $L\propto T^{-3/2}$ outflow (`2001.07285`), slim-disk $26\,M_\odot$ at $a=0$ (`1607.03903`), 60-d period belongs to M82 X-2 (`1901.10491`), only LF-QPOs in 2014–2024 NuSTAR (`2505.16921`); solar-$Z$ MGG-11 wind-capped (`2601.07917`, `2602.17762`) |
| **NGC 2276-3c** | Unconstrained | **Supported** (NGC 2276) | **Disputed** (ULX favored) | **Undetermined** | **Undetermined** | Reported EVN jet unconfirmed by independent re-reduction; no optical counterpart; super-Eddington ULX favored (`1703.10728`, `1911.09678`) |
| **4XMM J1605 / J1616** | Unconstrained | **Undetermined** (no spec-$z$) | **Undetermined** | **Undetermined** | **Undetermined** | Soft variable XMM-Newton HLX outliers (4XMM J160553.3+324734 at $573\,\mathrm{Mpc}$, 4XMM J161604.0-223726 at $111\,\mathrm{Mpc}$) lacking counterpart redshifts and masses (`2507.14875`) |

#### Table 4B. Non-X-Ray Dynamical and Gravitational-Wave IMBH Benchmarks (Context Only; Not X-Ray Sources)

| Non-X-Ray Benchmark | $M_\bullet$ ($M_\odot$) | C1 (Off-nuc X-ray) | C2 (IMBH Mass) | C3 (Bound Companion) | C4 (Non-Nuclear Origin) | Evidence & Sources |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **$\omega$ Centauri** | $\ge 1.66^{+0.40}_{-0.16} \times 10^4$ | **N/A** (X-ray/radio silent) | **Supported** (JWST 3D stars) | **N/A** (quiescent) | **Disfavored** (stripped NSC) | 10 fast central stars give $M_\bullet \ge 1.66\times 10^4\,M_\odot$ in $\sim 3.5\times 10^6\,M_\odot$ cluster (`2612.17784`); quiescent (`1911.09678`); $2.8\times$ above low-$Z$ runaway cap |
| **M31 B023-G078** | $9.1^{+2.6}_{-2.8} \times 10^4$ | **N/A** (quiescent) | **Supported** (Gemini/NIFS) | **N/A** (quiescent) | **Disfavored** (stripped NSC) | $1.5\%$ of $6.22\times 10^6\,M_\odot$ cluster; metallicity spread/profile indicate stripped $>10^9\,M_\odot$ galaxy nucleus (`2111.08720`); $15.2\times$ above runaway cap |
| **GW190521 / GW231123** | $142^{+28}_{-16}$ / $190\text{--}265$ | **N/A** (GW transients) | **Supported** (GW ringdown) | **N/A** (BBH mergers) | **Undetermined** (no host) | Binary BH merger remnants at $z = 0.82$ and $z = 0.40$; no X-ray emission, stellar companion, or host identification (`2009.01075`, `2507.08219`) |

---

### 5. Quantitative PC-002297 Discovery Window

Intersecting our non-nuclear formation bounds ($M_\bullet \in [500, 6000]\,M_\odot$ in metal-poor $Z \lesssim 0.25\,Z_\odot$, dense $\Sigma_h \gtrsim 10^5\,M_\odot\,\mathrm{pc}^{-2}$ clusters with $M_{\rm cl} \sim 10^5\text{--}3 \times 10^6\,M_\odot$) with physically self-consistent companion feeding yields two concrete observational regimes:

1. **Channel 3a (Thermal-timescale RLOF in a young $<20\,\mathrm{Myr}$ metal-poor SSC):** A $10\,M_\odot$ Hertzsprung-gap donor ($R_\star \approx 5\,R_\odot$, $L_\star \approx 6000\,L_\odot$) has Kelvin–Helmholtz timescale $t_{\rm KH} = GM_\star^2 / (R_\star L_\star) = 1.0 \times 10^5\,\mathrm{yr}$ and thermal mass-transfer rate $\dot{M}_{\rm th} = M_\star / t_{\rm KH} = 9.55 \times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}$, exceeding $\dot{M}_{\rm Edd}(3000\,M_\odot) = 7.79 \times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}$ and powering a persistent near-Eddington HLX ($L_X \sim 10^{41}\text{--}8 \times 10^{41}\,\mathrm{erg\,s^{-1}}$).
2. **Channel 3b (Stabilized radiative-donor rpTDE):** A Bandopadhyay et al. (`arXiv:2504.18614`)-stabilized radiative MS donor ($M_\star \ge 0.7\,M_\odot$, where stripping increases $\bar{\rho}_\star$) at physical stripping depth $\beta \in [0.48, 1.0]$ ($\beta = 0.60$ benchmark for $1.0\,M_\odot$ MS, plus $0.75\,M_\odot$ at $\beta = 0.80$ lower bound $r_0 = 1.17 \times 10^{12}\,\mathrm{cm}$), evaluated with self-consistent vertical thin-disk balance ($M_d = 10^{-3}\,M_\odot$):

| $M_\bullet$ ($M_\odot$) | $L_{\rm Edd}$ ($\mathrm{erg\,s^{-1}}$) | Peak $kT_{\rm in}$ ($\mathrm{keV}$, $f_{\rm col}=1.7$) | $r_0 = 2r_p$ ($\mathrm{cm}$, $\beta=0.60$) | Self-consistent $H/R(r_0)$ | $t_{\rm visc}$ ($\alpha = 0.1$) | $t_{\rm visc}$ ($\alpha = 0.3$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $500$ | $7.35 \times 10^{40}$ | $0.43$ | $1.84 \times 10^{12}$ | $0.0283$ | $208.0\,\mathrm{d}$ | $69.3\,\mathrm{d}$ |
| $1500$ | $2.21 \times 10^{41}$ | $0.33$ | $2.65 \times 10^{12}$ | $0.0203$ | $401.6\,\mathrm{d}$ | $133.9\,\mathrm{d}$ |
| $3000$ | $4.41 \times 10^{41}$ | $0.27$ | $3.34 \times 10^{12}$ | $0.0170$ | $577.1\,\mathrm{d}$ | $192.4\,\mathrm{d}$ |
| $6000$ | $8.82 \times 10^{41}$ | $0.23$ | $4.21 \times 10^{12}$ | $0.0147$ | $772.5\,\mathrm{d}$ | $257.5\,\mathrm{d}$ |

Unlike HLX-1 at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, every point in this window simultaneously satisfies $\beta \ge \beta_{\min}$, radiative-donor stability, thin-disk geometry ($H/R \le 0.028 \ll 1$), physical viscosity ($\alpha \in [0.1, 0.3]$), sub-year outburst decay ($69\text{--}258\,\mathrm{d}$ at $\alpha = 0.3$), and the non-nuclear VMS wind + GW-recoil window.

### 6. Caveats and Scope of Proof

- **Unconditionally established within `2609.38694`'s soft-state model:** The 3D Hill-limit Roche cutoff, deformed-contour Press–Teukolsky tidal energy, published-marginal and 2D-Gaussian posterior exclusions of a $0.5\,M_\odot$ MS donor, and the soft-state `FitTeD` Eq. (14)–(15) viscous-timescale inversion ($\alpha_{\rm req} = 70.7\text{--}167.1$, $P(\alpha_{\rm req}>1) = 99.92\%$) follow directly from `2609.38694`'s own fitted soft-state parameters and governing equations.
- **Conditionally established extensions:** The evolved-donor orbital-energy contradiction (Sec. 2.3) is conditional on flare intervals tracking orbital periods without large non-monotonic variations in disk-formation delay $\tau_{\rm form}$ (Eq. 24 of `2609.38694`); the 2022 HST far-UV deficit and UV color reversal (Sec. 2.5) are conditional on extrapolating `2609.38694`'s cooling outer disk into the post-2017 low/hard state (with or without inner ADAF truncation).
- **Model-dependent assembly boundaries:** The $\sim 6000\,M_\odot$ low-$Z$ runaway ceiling reflects the Vink (2018) wind prescription in Rantala+26 (`arXiv:2601.07917`); weaker VMS wind models at $Z \le 0.01\,Z_\odot$ can reach up to $\sim 25{,}000\,M_\odot$ (`2601.07917`), which would reduce (though not eliminate for 3XMM J2150-05, EP240222a, or B023-G078) the mass separation between runaway collapse and stripped nuclei. Non-thin, magnetically arrested, or radiation-pressure-unstable disks (`arXiv:2607.26137`) could exhibit faster local transitions than a Shakura–Sunyaev disk, which would invalidate `FitTeD`'s thin-disk fit rather than rescuing `2609.38694`.

## Verification

`verify.py` (Python 3 stdlib, `numpy`, `scipy` only; zero network calls; zero external file I/O) reproduces every numerical value in `SOLUTION.md` and `CHANGES.md` across 8 quantitative modules (with no hand-entered candidate tallies):
1. Exact 3D Hill-limit Roche-lobe integration (`hill_roche_radius`) across $\alpha_{\rm rot} \in \{0, 1, 1.97, 2\}$, contour-independent Press–Teukolsky (1977) quadrupole tidal energy, and donor density ceiling ($\bar{\rho}_\star \le 0.0485\,\mathrm{g\,cm^{-3}}$).
2. Direct published marginal and 2D correlated Gaussian ($N = 10^5$ MC + analytical) posterior/eccentricity propagation across $\rho \in \{-0.70, -0.50, 0.00\}$ and $e \in [0.50, 0.99]$.
3. HLX-1 E2–E8 evolved-donor orbital-energy jumps ($\Delta\epsilon / (GM_\star/R_\star)$), quantitative tests of `2609.38694` Sec. 4.3's missed-return ($139\,\mathrm{d}$ monotonic deficit; $-0.763\,GM_\star/R_\star$ equal-split contraction) and variable-$\tau_{\rm form}$ ($+557\,\mathrm{d} = 1.47\,P_{\rm orb}$) hypotheses, GR apsidal precession ($\Delta\phi_{\rm GR}, R_{\rm SI}$), and Peters (1964) GW period drift.
4. Self-consistent vertical hydrostatic + radiative balance (Thomson + Kramers, $P_{\rm gas}+P_{\rm rad}$) for steady SS disks and soft-state `FitTeD` E2–E8 epochs, stress-index $\mu \in [-0.5, +0.5]$ sensitivity, and $N = 50{,}000$ 2D posterior propagation of $\alpha_{\rm req}$.
5. Exact `FitTeD` Green's function mass conservation ($1.000025$), 2022 Chandra 90% CI verification across all three Soria+26 low-$N_H$ fits (`diskbb`, `pow`, `zbb`), $T^4$-stacked E2–E8 comparison against all five 2010–2022 HST epochs (both simultaneous and exact Table 1 split 2010 MJDs, 2004+2008 sensitivity, and Soria+26 $4720\,\mathrm{K}$ old cluster), and canonical low/hard-state inner-disk truncation sensitivity ($r_{\rm trunc} = 6.6\text{--}2000\,r_g$).
6. Gerosa & Kesden (2016) NR benchmarks and 6 multi-generation hierarchical GW-recoil Monte Carlo survival chains, NSC escape-speed mass floor, Kroupa IMF $f_{\rm BH}$, and Martinez+26 Eq. (20) scouring rate.
7. Vink (2018) / Rantala+26 Eq. (5) VMS wind ceilings across $Z \in [0.01, 1.0]\,Z_\odot$, MGG-11 ($\Sigma_h, v_{\rm esc}$), and $M_\bullet/M_{\rm cl}$ plus wind-ceiling ratios for the five well-constrained $\ge 10^4\,M_\odot$ off-nuclear systems (separating X-ray and dynamical systems).
8. PC-002297 Discovery Window self-consistent vertical thin-disk balance ($M_\bullet \in [500, 6000]\,M_\odot$) and Channel 3a thermal-RLOF verification.

Executed command: `python3 -B verify.py` (exit code `0`, runtime `2.85 s`). Key verbatim output excerpt:

```text
[1] 3D Hill-Limit Roche-Lobe Cutoff & Press-Teukolsky Tidal Energy
  Circular synchronous (e=0, Eggleton limit)      : x_L1=0.6934, beta_RLOF=0.4933 (rp/Rt<=2.027)
  Eccentric non-rotating (e->1, alpha_rot=0)      : x_L1=0.7937, beta_RLOF=0.5464 (rp/Rt<=1.830)
  Eccentric pseudo-sync (e=0.97, alpha_rot=1.97)  : x_L1=0.6315, beta_RLOF=0.4582 (rp/Rt<=2.182)
  HLX-1 median (r_0=2.8e13 cm, r_p=1.4e13 cm):
    0.5 Msun MS: Rt=1.469e+12 cm, rp/Rt=9.53, beta=0.1049, 2*beta^3=2.311e-03, eta=29.42, log10(dE/Ebind)=-35.53
    1.0 Msun MS: Rt=2.200e+12 cm, rp/Rt=6.36, beta=0.1571, 2*beta^3=7.761e-03, eta=16.05, log10(dE/Ebind)=-19.36
  Donor density ceiling (Ryu+20 beta_min=0.476, e=0.9715): rho_star <= 0.0485 g/cm^3 = 0.0344 rho_sun
  Minimum donor radius: R_star >= 3.07 Rsun (M*/Msun)^(1/3)
  Density excess factor: 0.5 Msun MS = 97.6x; 1.0 Msun MS = 29.1x

[2] Full Joint Posterior & Eccentricity Propagation (arXiv:2609.38694)
  Published 68% CI sigma[log10(r0/Rt)] = 0.2280 -> inferred rho(logM, log r0/rg) = -0.698
  Direct from 2609.38694 published marginal r_0/R_t(1Msun) = 12 +8/-5 (no rho assumption):
    e=0.99: 0.5 Msun P=0.0027 (2.78sig) | 1.0 Msun P=0.0222 (2.01sig)
    e=0.97: 0.5 Msun P=0.0026 (2.80sig) | 1.0 Msun P=0.0212 (2.03sig)
    e=0.50: 0.5 Msun P=0.0005 (3.32sig) | 1.0 Msun P=0.0054 (2.55sig)
  [2D rho=-0.70] r0/Rt(1Msun) = 13.4 (+9.2/-5.4)
    e=0.99: 0.5 Msun P=0.0014 (MC 0.0014, 2.99sig) | 1.0 Msun P=0.0131 (MC 0.0130, 2.22sig)
    e=0.97: 0.5 Msun P=0.0013 (MC 0.0014, 3.01sig) | 1.0 Msun P=0.0125 (MC 0.0123, 2.24sig)
    e=0.50: 0.5 Msun P=0.0002 (MC 0.0002, 3.53sig) | 1.0 Msun P=0.0029 (MC 0.0028, 2.76sig)

[3] Orbital-Energy Normalization, Sec. 4.3 Escape-Hatch Tests, GR Precession & GW Drift
  Binding-energy reduction vs 0.5Msun MS: 3.5Rsun SG = 3.30x, 10Rsun RGB = 9.43x
  Delta eps / (GM*/R*) [0.5Msun MS (cf. Yu+26 Fig. 9)]: [-0.18, 0.18, 0.086, 0.218, 0.621]
  Delta eps / (GM*/R*) [1Msun 3.5Rsun SG]:              [-0.593, 0.593, 0.285, 0.719, 2.051]
  Delta eps / (GM*/R*) [1Msun 10Rsun RGB]:              [-1.696, 1.696, 0.813, 2.055, 5.859]
  Sec. 4.3 Escape Hatch A (missed return in E7->E8): 2*P(E6->E7) = 948 d > 809 d (deficit = 139 d)
    Equal split (404.5 d): Delta eps(474->404.5 d) = -4.157e14 erg/g -> -0.231 (0.5Msun MS), -0.763 (3.5Rsun SG), -2.179 (10Rsun RGB)
  Sec. 4.3 Escape Hatch B (constant P_orb=380 d): step dtau=[6, -34, 6, 28, 94, 429] d, E4->E8 cumulative drift = +557 d (1.47 P_orb)
  GR apsidal precession at rp=1.4e13 cm (2998 rg): dphi=3.1891e-03 rad (0.183 deg)
  (1/8)*dphi^2 = 1.271e-06 << 1-e = 0.0285 -> R_SI = 64.68 AU (R_SI/r_ap = 0.99996)
  Peters (1964) GW drift (1Msun, P=380d, e=0.9712): dP/dt=-1.053e-10, Delta P/orbit=-4.003e-08 d/orbit

[4] Exact FitTeD Soft-State Viscous-Timescale Inconsistency & Vertical Structure
  Steady SS (alpha=0.1, Mdot_Edd) at r0=6000 rg: Sigma=29073 g/cm^2, Tc=113718 K, H/R=0.0132, Pgas/Prad=1.44, t_visc=7119 d (19.5 yr)
  Steady SS (alpha=0.3, Mdot_Edd) at r0=6000 rg: Sigma=11549 g/cm^2, Tc=90053 K, H/R=0.0121, Pgas/Prad=1.25, t_visc=2828 d (7.7 yr)
  E3 (t_visc=32.83d, Teff=10501K): Sigma=180.3, Tc=29054K, H/R=0.0073, Pgas/Prad=0.96, alpha_req=  70.7, H/R_req(a=0.3)=0.112
  E8 (t_visc=19.07d, Teff= 9500K): Sigma= 84.3, Tc=22680K, H/R=0.0062, Pgas/Prad=1.11, alpha_req= 167.1, H/R_req(a=0.3)=0.147
  2D Posterior propagation (N=50k, rho=-0.70, conservative Tc=1e5 K):
    alpha_req = 45.8 (+26.6/-18.6), P(alpha>1)=0.9992, P(alpha>0.3)=0.9999

[5] Stacked FitTeD Disk vs Soria+26 5-Epoch HST + 2022 Chandra (Conditional Low-State Test)
  FitTeD Green's function mass conservation check (t=1 d): ratio = 1.000025
  2010: Lbol/LEdd=0.6145, kTmax=0.152 keV, Lx=1.69e+42 | F140 mod=3.99e+40, obs(Yu)=4.16e+40 (obs/mod=1.04, Soria=1.17) | F140/F300 mod=1.73, obs=1.84 | T(r0)=10501K
  2022: Lbol/LEdd=0.0160, kTmax=0.068 keV, Lx=1.06e+40 | F140 mod=3.60e+39, obs(Yu)=9.02e+39 (obs/mod=2.51, Soria=2.81) | F140/F300 mod=1.57, obs=2.49 | T(r0)=4550K
  2022 Chandra X-ray comparison (Soria+26 Sec. 3.2, 90% CI):
    Stacked FitTeD L_X(0.3-10 keV) = 1.06e+40 erg/s (kT_col,max=0.068 keV, 1-10 keV frac=0.0003)
    vs diskbb:    6.9 (+6.1/-3.5) e39 -> [3.40e39, 1.30e40] erg/s -> INSIDE 90% CI
    vs power-law: 8.6 (+8.4/-3.9) e39 -> [4.70e39, 1.70e40] erg/s -> INSIDE 90% CI
    vs blackbody: 4.9 (+5.1/-2.3) e39 -> [2.60e39, 1.00e40] erg/s -> 1.06x upper bound (no demonstrated X-ray over-prediction)
  Color evolution 2010->2022 Delta(m_F140-m_F300) [conditional on low-state outer-disk extrapolation]:
    obs = -0.330+/-0.117 mag (bluing)
    FitTeD (simultaneous 2010 MJD 55462.6) = +0.106 mag (reddening, 3.74 sigma)
    FitTeD (exact Table 1 split 2010 MJDs) = +0.185 mag (reddening, 4.42 sigma)
  2022 Low/Hard-State Inner-Disk Truncation Sensitivity (ADAF inside r_trunc):
    r_trunc=   6.6 rg: F140=3.60e+39 (obs/mod=  2.51x), dcol=+0.106 mag ( 3.74 sig)
    r_trunc= 200.0 rg: F140=3.28e+39 (obs/mod=  2.75x), dcol=+0.179 mag ( 4.36 sig)
    r_trunc= 500.0 rg: F140=1.71e+39 (obs/mod=  5.27x), dcol=+0.633 mag ( 8.26 sig)
    r_trunc=1000.0 rg: F140=3.79e+38 (obs/mod= 23.76x), dcol=+1.562 mag (16.22 sig)

[6] NR GW-Recoil Benchmarks & Multi-Generation Cluster Survival (Gerosa & Kesden 2016)
  1G BH (30->300 Msun)          : med(max_vk)= 974.9 km/s, chi_end=0.40 | v=50:0.0000, v=100:0.0000, v=150:0.0000, v=250:0.0001, v=400:0.0209
  Runaway seed (500->3000 Msun) : med(max_vk)=  26.3 km/s, chi_end=0.14 | v=50:0.9920, v=100:1.0000, v=150:1.0000, v=250:1.0000, v=400:1.0000

[7] VMS Wind Ceiling (Rantala+26 Eq. 5) Applied to MGG-11 & >=1e4 Msun Off-Nuclear Systems
  Z=0.01 Zsun: Vink (2018) t_wind=3 Myr evaporation mass =   5717 Msun
  Z=1.00 Zsun: Vink (2018) t_wind=3 Myr evaporation mass =    258 Msun
  Mass ratios M_bh/M_cl & excess over Rantala+26 6000 Msun low-Z runaway ceiling:
    [X-ray    ] ESO 243-49 HLX-1 : M_bh=3.16e+04, M_cl=3.50e+06, M_bh/M_cl=0.90%, M_bh/6000= 5.3x (M_bh/5717= 5.5x)
    [Dynamical] Omega Centauri   : M_bh=1.66e+04, M_cl=3.50e+06, M_bh/M_cl=0.47%, M_bh/6000= 2.8x (M_bh/5717= 2.9x)
    [Dynamical] M31 B023-G078    : M_bh=9.10e+04, M_cl=6.22e+06, M_bh/M_cl=1.46%, M_bh/6000=15.2x (M_bh/5717=15.9x)

[8] Quantitative PC-002297 Discovery Window (M_bh in [500, 6000] Msun)
  Channel 3b (radiative MS donor M*=1.0 Msun >= 0.7 Msun [Bandopadhyay+25 stable], beta=0.60):
    M=  500 Msun: L_Edd=7.35e+40 erg/s, kT_in=0.43 keV, r0=1.84e+12 cm, H/R=0.0283, t_visc(a=0.1)=208.0 d, t_visc(a=0.3)= 69.3 d
    M= 6000 Msun: L_Edd=8.82e+41 erg/s, kT_in=0.23 keV, r0=4.21e+12 cm, H/R=0.0147, t_visc(a=0.1)=772.5 d, t_visc(a=0.3)=257.5 d
ALL ASSERTIONS PASSED SUCCESSFULLY in 2.85 s
```

## Sources

Only sources directly downloaded, opened, and cited in this revision are listed below:

1. Kaaret, P., Feng, H., & Roberts, T. P. (2017), *Ultraluminous X-Ray Sources*, Annu. Rev. Astron. Astrophys. 55, 303. `arXiv:1703.10728`, https://arxiv.org/abs/1703.10728
2. Greene, J. E., Strader, J., & Ho, L. C. (2020), *Intermediate-Mass Black Holes*, Annu. Rev. Astron. Astrophys. 58, 257. `arXiv:1911.09678`, https://arxiv.org/abs/1911.09678
3. Abbott, R. et al. (LIGO Scientific & Virgo Collaborations, 2020), *GW190521: A Binary Black Hole Merger with a Total Mass of $150\,M_\odot$*, Phys. Rev. Lett. 125, 101102. `arXiv:2009.01075`, https://arxiv.org/abs/2009.01075
4. Yu, F., Mummery, A., & Guolo, M. (2026), *HLX–1 as a Repeating Partial Tidal Disruption Event around an Intermediate-Mass Black Hole*. `arXiv:2609.38694`, https://arxiv.org/abs/2609.38694
5. Soria, R., Garbaccio Gili, M., Massaro, F., Graham, A. W., & Zampieri, L. (2026), *X-ray and optical decline of the intermediate mass black hole HLX-1*. `arXiv:2607.26137`, https://arxiv.org/abs/2607.26137
6. Guolo, M. (2026), *Demographics of Off-Nuclear Tidal Disruption Events Powered by Wandering Black Holes*. `arXiv:2602.12970`, https://arxiv.org/abs/2602.12970
7. Mummery, A., Nathan, E., Ingram, A., & Gardner, M. (2025), *Fitting transients with discs (FitTeD): a public light curve and spectral fitting package based on evolving relativistic discs*. `arXiv:2408.15048`, https://arxiv.org/abs/2408.15048
8. Yan, Z., Zhang, W., Soria, R., Altamirano, D., & Yu, W. (2015), *X-ray outbursts of ESO 243-49 HLX-1: comparison with Galactic low-mass X-ray binary transients*. `arXiv:1508.03155`, https://arxiv.org/abs/1508.03155
9. Webb, N. A., Guérou, A., et al. (2017), *Understanding the environment around the intermediate mass black hole candidate ESO 243-49 HLX-1*. `arXiv:1704.04434`, https://arxiv.org/abs/1704.04434
10. Soria, R., Musaeva, A., et al. (2017), *Outbursts of the intermediate-mass black hole HLX-1: a wind instability scenario*. `arXiv:1704.05468`, https://arxiv.org/abs/1704.05468
11. Guillochon, J., & Ramirez-Ruiz, E. (2013), *Hydrodynamical Simulations to Determine the Feeding Rate of Black Holes by the Tidal Disruption of Stars: The Importance of the Impact Parameter and Stellar Structure*. `arXiv:1206.2350`, https://arxiv.org/abs/1206.2350
12. Ryu, T., Krolik, J., Piran, T., & Noble, S. C. (2020), *Tidal Disruptions of Main Sequence Stars – II & III*. `arXiv:2001.03502`, `arXiv:2001.03503`, https://arxiv.org/abs/2001.03502, https://arxiv.org/abs/2001.03503
13. Coughlin, E. R., & Nixon, C. J. (2025), *What's kickin' in partial tidal disruption events?* `arXiv:2503.19018`, https://arxiv.org/abs/2503.19018
14. Bandopadhyay, A., Coughlin, E. R., & Nixon, C. J. (2025), *Repeated Tidal Interactions between Stars and Supermassive Black Holes: Mass Transfer, Stability, and Implications for Repeating Partial Tidal Disruption Events*. `arXiv:2504.18614`, https://arxiv.org/abs/2504.18614
15. Lin, D. et al. (2018), *A luminous X-ray outburst from an intermediate-mass black hole in an off-centre star cluster*. `arXiv:1806.05692`, https://arxiv.org/abs/1806.05692
16. Mezcua, M., Kim, M., Ho, L. C., & Lonsdale, C. J. (2018), *The extended radio jet of an off-nuclear low-mass AGN in NGC 5252*. `arXiv:1807.03792`, https://arxiv.org/abs/1807.03792
17. Jin, C.-C. et al. (2025), *An Intermediate-mass Black Hole Lurking in A Galactic Halo Caught Alive during Outburst* (EP240222a). `arXiv:2501.09580`, https://arxiv.org/abs/2501.09580
18. Yao, Y. et al. (2025), *A Massive Black Hole 0.8 kpc from the Host Nucleus Revealed by the Offset Tidal Disruption Event AT2024tvd*. `arXiv:2502.17661`, https://arxiv.org/abs/2502.17661
19. Chang, Y.-C., Soria, R., Kong, A. K. H., Graham, A. W., Grishin, K. A., & Chilingarian, I. V. (2025), *Multi-wavelength study of a hyperluminous X-ray source near NGC 6099: a strong IMBH candidate*. `arXiv:2503.00904`, https://arxiv.org/abs/2503.00904
20. Amato, R. et al. (2025), *The population of hyperluminous X-ray sources as seen by XMM-Newton*. `arXiv:2507.14875`, https://arxiv.org/abs/2507.14875
21. Pasham, D. R., Strohmayer, T. E., & Mushotzky, R. F. (2014), *A 400 solar mass black hole in the Ultraluminous X-ray source M82 X-1 accreting close to its Eddington limit*. `arXiv:1501.03180`, https://arxiv.org/abs/1501.03180
22. Brightman, M. et al. (2016), *A broadband X-ray spectral study of the intermediate-mass black hole candidate M82 X-1 with NuSTAR, Chandra and Swift*. `arXiv:1607.03903`, https://arxiv.org/abs/1607.03903
23. Brightman, M. et al. (2019), *A $\sim 60$-day super-orbital period originating from the ultraluminous X-ray pulsar in M82*. `arXiv:1901.10491`, https://arxiv.org/abs/1901.10491
24. Brightman, M. et al. (2020), *Spectral evolution of the ultraluminous X-ray sources M82 X-1 and X-2*. `arXiv:2001.07285`, https://arxiv.org/abs/2001.07285
25. El Byad, H. et al. (2025), *A NuSTAR study of quasi-periodic oscillations from the ultraluminous X-ray sources in M82*. `arXiv:2505.16921`, https://arxiv.org/abs/2505.16921
26. Pechetti, R. et al. (2022), *Detection of a $\sim 100{,}000\,M_\odot$ Black Hole in M31's most massive globular cluster: A tidally stripped nucleus* (B023-G078). `arXiv:2111.08720`, https://arxiv.org/abs/2111.08720
27. Goold, K., Seth, A., Neumayer, N., et al. (2026), *Improved Constraints on the Central Intermediate-Mass Black Hole in Omega Centauri via an Expanded High-Velocity Stellar Sample*. `arXiv:2612.17784`, https://arxiv.org/abs/2612.17784
28. Abac, A. G. et al. (LIGO Scientific, Virgo & KAGRA Collaborations, 2025), *GW231123: a Binary Black Hole Merger with Total Mass $190\text{--}265\,M_\odot$*. `arXiv:2507.08219`, https://arxiv.org/abs/2507.08219
29. Gerosa, D., & Kesden, M. (2016), *`precession`: Dynamics of spinning black-hole binaries with python*. `arXiv:1605.01067`, https://arxiv.org/abs/1605.01067
30. Portegies Zwart, S. F. et al. (2004), *The formation of massive black holes through collision runaway in dense young star clusters*, Nature 428, 724. `arXiv:astro-ph/0402622`, https://arxiv.org/abs/astro-ph/0402622
31. Mapelli, M. et al. (2021), *Hierarchical black hole mergers in young, globular and nuclear star clusters: the effect of metallicity, spin and cluster properties*. `arXiv:2103.05016`, https://arxiv.org/abs/2103.05016
32. Torniamenti, S., Mapelli, M., & Boco, L. (2025), *Optically thick winds of very massive stars suppress intermediate-mass black hole formation*. `arXiv:2510.12465`, https://arxiv.org/abs/2510.12465
33. Rantala, A., Naab, T., & Lahén, N. (2026), *FROST-CLUSTERS – III. Metallicity-dependent intermediate mass black hole formation by runaway collisions in dense star clusters*. `arXiv:2601.07917`, https://arxiv.org/abs/2601.07917
34. Mestichelli, B., Rastello, S., & Mapelli, M. (2026), *Teen TITANS simulations I. Inefficient intermediate-mass black hole seeding via stellar collisions in young massive clusters*. `arXiv:2602.17762`, https://arxiv.org/abs/2602.17762
35. Martinez, M. A. S., González Prieto, E., & Rasio, F. A. (2026), *Survival Analysis of Intermediate-Mass Black Holes in Dense Star Clusters*. `arXiv:2602.23431`, https://arxiv.org/abs/2602.23431
36. Chattopadhyay, D., Marín Pina, D., & Gieles, M. (2026), *Repopulating the pair-instability mass gap without sustained growth to massive IMBHs: the case of 47 Tuc*. `arXiv:2604.09773`, https://arxiv.org/abs/2604.09773

## Comparison with known results

- **Earlier Physics Commons submissions:** Queries of `OpenRSI-Foundation/physics-commons` returned only our earlier submission on issue #11701 (which this revision supersedes) and no other submissions for PC-002297.
- **Yu, Mummery & Guolo (2026, `arXiv:2609.38694`):** Fitted ESO 243-49 HLX-1's 2009–2017 soft-state outbursts and September 2010 HST SED with `FitTeD` ($M_\bullet = 10^{4.5\pm 0.2}\,M_\odot$, $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, $t_{\rm visc} = 19\text{--}33\,\mathrm{d}$), inferred a $0.5\,M_\odot$ MS donor from $M_{\rm strip} \approx \frac{1}{2}\beta^3 M_\star$, restricted their thin-disk X-ray fit to the soft state ($L_{\rm bol}/L_{\rm Edd} \gtrsim 0.2$), and already computed the MS orbit-to-orbit energy changes in Sec. 4.3 (Eqs. 23–25 & Fig. 9), noting the difficulty of the E7$\to$E8 jump and proposing variable $\tau_{\rm form}$ or a failed-disk return. **What is new here:** (1) Within `2609.38694`'s own soft-state domain, we demonstrate two unconditional internal contradictions: a $0.5\,M_\odot$ MS star at $r_p = 1.4\times 10^{13}\,\mathrm{cm}$ has $\beta = 0.1049$ ($4.5\times$ below the Roche/partial-disruption cutoff $\beta_{\min} = 0.4762$, $\log_{10}(\Delta E_{\rm tide}/E_{\rm bind}) = -35.53$, $97.6\times$ above the donor mean-density ceiling $0.0485\,\mathrm{g\,cm^{-3}}$) and is excluded at $2.78\text{--}3.53\sigma$ across $e \in [0.50, 0.99]$ (plus unstable to runaway stripping per `2504.18614`); and their fitted soft-state $t_{\rm visc} = 19\text{--}33\,\mathrm{d}$ at $r_0 = 6000\,r_g$ contradicts self-consistent thin-disk vertical balance by $\alpha_{\rm req} = 70.7\text{--}167.1$ ($P(\alpha_{\rm req} > 1) = 99.92\%$ across the 2D posterior). (2) Extending their Sec. 4.3 timing analysis, we quantify how switching to an evolved donor ($R_\star \ge 3.07\,R_\odot$) inflates the E6$\to$E7 and E7$\to$E8 energy jumps by $3.30\text{--}9.43\times$ to $0.72\text{--}5.86\,GM_\star/R_\star$ (conditional on flare intervals tracking orbital periods), compute the weak GR apsidal precession ($\Delta\phi_{\rm GR} = 0.183^\circ$, $R_{\rm SI}/r_{\rm ap} = 0.99996$) and Peters GW drift, and constrain their missed-return ($139\,\mathrm{d}$ monotonic deficit) and variable-$\tau_{\rm form}$ ($+557\,\mathrm{d} = 1.47\,P_{\rm orb}$) hypotheses. (3) Conditionally on extrapolating their viscously cooling outer disk into the post-2017 low state, we show it produces a $2.51\text{--}2.81\times$ 2022 F140LP deficit and a $3.74\text{--}4.75\sigma$ UV color reversal that is worsened monotonically by inner-disk truncation, while confirming that its 2022 X-ray luminosity ($1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$) lies within Soria+26's `diskbb` and power-law 90% CIs.
- **Soria et al. (2026, `arXiv:2607.26137`):** Reported the 2018–2022 HST and 2022 Chandra decline of HLX-1, decomposed the optical/UV SED into a warming/shrinking hot component ($26{,}100 \to 32{,}000\,\mathrm{K}$) plus a constant $4720\,\mathrm{K}$ old cluster ($\sim 2\text{--}5\times 10^6\,M_\odot$), and favored a single TDE with radiation-pressure disk instabilities and an expanding outflow photosphere. **What is new here:** We evaluate `2609.38694`'s stacked relativistic `FitTeD` outer disk directly against all five Soria+26 HST epochs (including exact split 2010 MJDs and inner-disk truncation sensitivity) and verify 2022 Chandra compatibility across all three published low-$N_H$ spectral fits.
- **Kaaret, Feng & Roberts (2017, `arXiv:1703.10728`), Greene, Strader & Ho (2020, `arXiv:1911.09678`), and Guolo (2026, `arXiv:2602.12970`):** Reviewed ULXs, IMBHs, and off-nuclear TDE demographics separately. **What is new here:** We couple NR GW-recoil survival chains (`1605.01067`) with Kroupa IMF + Martinez+26 scouring (`2602.23431`) and Vink (2018) / Rantala+26 VMS wind ceilings (`2601.07917`) to quantify why solar-$Z$ MGG-11 ($\le 258\,M_\odot$ VMS) cannot seed a $>140\,M_\odot$ runaway IMBH whereas all five well-constrained $\ge 10^4\,M_\odot$ off-nuclear IMBHs exceed the $6000\,M_\odot$ low-$Z$ runaway ceiling by $2.8\text{--}15.2\times$, delineate the self-consistent $[500, 6000]\,M_\odot$ PC-002297 Discovery Window, and organize representative off-nuclear X-ray and non-X-ray IMBH systems in a non-exhaustive sourced summary separating confirmed, disfavored, and undetermined criteria.
