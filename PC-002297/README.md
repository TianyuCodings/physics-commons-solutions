# PC-2297: Companion-fed intermediate-mass black holes formed outside galactic nuclei

# Quantitative Multi-Criterion Audit and Refutation of Companion-Fed Non-Nuclear IMBH Candidates (PC-002297)

## Result

No off-nuclear X-ray source published through December 2026 simultaneously satisfies all four physical requirements of PC-002297—(C1) verified off-nuclear X-ray host association, (C2) black hole mass $M_\bullet \in [10^2, 10^5]\,M_\odot$ broken free of stellar-BH super-Eddington ULX degeneracy, (C3) accretion fueled by a bound stellar companion, and (C4) non-nuclear formation outside a galactic nucleus rather than tidal stripping of a satellite dwarf nucleus (**0 of 12** benchmark off-nuclear and gravitational-wave IMBH candidates pass all four criteria). This conclusion rests on three new quantitative results, all verified numerically in `verify.py`:

1. **Four-fold quantitative refutation of the main-sequence repeating partial tidal disruption event (rpTDE) interpretation of ESO 243-49 HLX-1 (Yu, Mummery & Guolo 2026, `arXiv:2609.38694`)**—the strongest published claim for a bound-companion-fed off-nuclear IMBH:
   - **Tidal-stripping threshold & donor mean-density ceiling (C3a):** Numerical 3D integration of the Hill-limit Roche potential yields $\beta_{\rm RLOF} \equiv R_t / r_{p,{\rm RLOF}} = 0.4933$ (circular synchronous, matching the Eggleton $0.49$ limit), $0.5464$ (eccentric non-rotating), and $0.4582$ (eccentric pseudo-synchronous at $e = 0.97$), bracketing the hydrodynamic partial-disruption threshold $\beta_{\min} = 1/2.1 = 0.4762$ (Ryu et al. 2020, `arXiv:2001.03502`, Eq. 17). At `2609.38694`'s median parameters ($M_\bullet = 10^{4.5}\,M_\odot = 3.162 \times 10^4\,M_\odot$, $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, $r_p = r_0/2 = 1.4 \times 10^{13}\,\mathrm{cm}$), their preferred $0.5\,M_\odot$ ($0.53\,R_\odot$) main-sequence (MS) donor has $R_t = 1.469 \times 10^{12}\,\mathrm{cm}$, $r_p / R_t = 9.53$, penetration factor **$\beta = 0.1049$** ($4.5\times$ below $\beta_{\min}$), tidal-to-self-gravity acceleration ratio $2\beta^3 = 2.311 \times 10^{-3}$, adiabatic parameter $\eta = 29.42$, and quadrupole tidal energy deposition $\log_{10}(\Delta E_{\rm tide}/E_{\rm bind}) = -35.53$ ($-19.36$ for a $1.0\,M_\odot$ MS star at $\beta = 0.1571$, $\eta = 16.05$). Enforcing $\beta \ge 0.4762$ at $r_p = r_0/(1+e)$ ($e = 0.9715$) imposes a donor mean-density ceiling **$\bar{\rho}_\star \le 0.0485\,\mathrm{g\,cm^{-3}} = 0.0344\,\bar{\rho}_\odot$**, equivalently **$R_\star \ge 3.07\,R_\odot (M_\star/M_\odot)^{1/3}$**, exceeded by factors of **$97.6\times$** ($0.5\,M_\odot$ MS) and **$29.1\times$** ($1.0\,M_\odot$ MS). Propagating `2609.38694`'s published marginal posterior $r_0/R_t(1\,M_\odot) = 12^{+8}_{-5}$ directly (no correlation assumption) excludes a $0.5\,M_\odot$ MS donor across $e \in [0.50, 0.99]$ at **$2.78\text{--}3.32\sigma$** ($P = 0.0027\text{--}0.0005$; $2.80\sigma$ at $e = 0.97$); from the full 2D Gaussian $(\log_{10} M_\bullet = 4.5 \pm 0.2, \log_{10}(r_0/r_g) = 3.8 \pm 0.3)$ at the inferred covariance $\rho = -0.70$, exclusion is **$2.99\text{--}3.53\sigma$** ($3.01\sigma$ at $e = 0.97$, and still $2.07\text{--}2.45\sigma$ even at uncorrelated $\rho = 0$). Furthermore, fully convective MS stars ($M_\star \lesssim 0.7\,M_\odot$) decrease in mean density upon stripping (`arXiv:2504.18614`), driving runaway mass loss opposite to HLX-1's declining fluence from E2 to E8.
   - **Coupled evolved-donor orbital-energy-kick and stream-precession paradox (C3b):** Replacing the MS donor with an evolved star ($R_\star \ge 3.1\,R_\odot$) lowers $GM_\star/R_\star$, causing HLX-1's observed peak-interval lengthening from E2–E8 ($386, 346, 386, 408, 474, 809\,\mathrm{d}$) to require specific orbital-energy jumps $\Delta\epsilon_{\rm E6\to E7} = +3.919 \times 10^{14}\,\mathrm{erg\,g^{-1}}$ and $\Delta\epsilon_{\rm E7\to E8} = +1.118 \times 10^{15}\,\mathrm{erg\,g^{-1}}$, corresponding to **$0.719$ and $2.051 \times GM_\star/R_\star$** for a $1\,M_\odot, 3.5\,R_\odot$ subgiant (**$2.055$ and $5.859 \times GM_\star/R_\star$** for a $1\,M_\odot, 10\,R_\odot$ red giant)—exceeding hydrodynamic shallow-stripping kick amplitudes (`arXiv:2001.03503`, `arXiv:2503.19018`) by more than an order of magnitude. Simultaneously, general-relativistic (GR) apsidal precession at $r_p = 1.4 \times 10^{13}\,\mathrm{cm}$ ($2998\,r_g$) is only $\Delta\phi_{\rm GR} = 3.189 \times 10^{-3}\,\mathrm{rad}$ ($0.183^\circ$), giving $\frac{1}{8}\Delta\phi_{\rm GR}^2 = 1.271 \times 10^{-6} \ll 1 - e = 0.0285$ and placing stream self-intersection at $R_{\rm SI} = 64.68\,\mathrm{AU}$ ($R_{\rm SI}/r_{\rm ap} = 0.99996$, at apocenter), precluding prompt circularization to $r_0 = 2r_p$. Peters (1964) gravitational-wave drift is $\dot{P}_{\rm GW} = -1.053 \times 10^{-10}$ ($\Delta P = -4.003 \times 10^{-8}\,\mathrm{d\,orbit^{-1}}$), opposite in sign and $10^{10}\times$ smaller.
   - **Internal thin-disk viscous-timescale inconsistency of `FitTeD` at $r_0 = 6000\,r_g$ (C3c):** Solving self-consistent vertical hydrostatic and radiative balance (Thomson + Kramers opacity, $P_{\rm gas} + P_{\rm rad}$) at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ shows that a steady Shakura–Sunyaev disk at $\dot{M}_{\rm Edd}$ is gas-pressure-dominated ($P_{\rm gas}/P_{\rm rad} = 1.44$ for $\alpha = 0.1$, $1.25$ for $\alpha = 0.3$) with $H/R = 0.0121\text{--}0.0132$ and viscous timescale **$t_{\rm visc} = 2828\text{--}7119\,\mathrm{d}$** ($7.7\text{--}19.5\,\mathrm{yr}$), $85\text{--}215\times$ longer than `2609.38694`'s fitted $t_{\rm visc} = 19.07\text{--}32.83\,\mathrm{d}$. At `FitTeD`'s actual outer disk surface densities $\Sigma(r_0) = 84.3\text{--}232.3\,\mathrm{g\,cm^{-2}}$ and $T_{\rm eff}(r_0) = 9500\text{--}10800\,\mathrm{K}$ (E2–E8), $H/R = 0.0062\text{--}0.0077$, requiring unphysical viscosity **$\alpha_{\rm req} = 70.7\text{--}167.1 \gg 1$** (spanning $\alpha_{\rm req} = 39.9\text{--}159.5$ across stress indices $\mu \in [-0.5, +0.5]$ for E3, and $81.4\text{--}102.1$ for physical Shakura–Sunyaev Zones B/C), or thick-disk geometry $H/R \ge 0.112\text{--}0.147$ at $\alpha = 0.3$. Full 2D posterior propagation ($N = 50{,}000$, $\rho = -0.70$, conservative $T_c = 10^5\,\mathrm{K}$) gives $\alpha_{\rm req} = 45.8^{+26.6}_{-18.6}$ with **$P(\alpha_{\rm req} > 1) = 99.92\%$** and **$P(\alpha_{\rm req} > 0.3) = 99.99\%$**.
   - **Direct multi-epoch test against Soria et al. (2026, `arXiv:2607.26137`) 2010–2022 HST + 2022 Chandra observations (C3d):** Integrating the exact `FitTeD` Green's function (`arXiv:2408.15048`, Eqs. 9–15; mass conservation verified to $1.000025$) $T^4$-stacked across E2–E8 reproduces 2010 HST photometry within $2\text{--}4\%$ ($\mathrm{obs/mod} = 1.04$ in F140LP, $0.98$ in F300X), but fails by 2022 ($+1853\,\mathrm{d}$ post-E8) in four ways: (i) predicted F140LP is **$2.51\times$ too faint** ($3.60 \times 10^{39}$ vs $9.02 \times 10^{39}\,\mathrm{erg\,s^{-1}}$; $2.18\times$ even adding 2004+2008 disks; $2.81\times$ under Soria+26 extinction); (ii) the model UV color **reddens** from 2010 to 2022 by $\Delta(m_{\rm F140LP}-m_{\rm F300X}) = +0.106\,\mathrm{mag}$ ($+0.145\,\mathrm{mag}$ including Soria+26's constant $4720\,\mathrm{K}$ old cluster), opposite to the observed **bluing** of $-0.330 \pm 0.117\,\mathrm{mag}$—an extinction- and distance-independent **$3.74\sigma$** ($4.08\sigma$ with cluster) discrepancy; (iii) $T(r_0)$ cools to $4550\,\mathrm{K}$, below hydrogen ionization ($\sim 6500\,\mathrm{K}$), invalidating a constant-$\alpha$ fully ionized disk; and (iv) predicted $0.3\text{--}10\,\mathrm{keV}$ thermal $L_X = 1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$ exceeds 2022 Chandra's best-fit luminosity ($4.9\text{--}8.6 \times 10^{39}\,\mathrm{erg\,s^{-1}}$).

2. **Numerical-relativity gravitational-wave (GW) recoil, dynamical-scouring, and very-massive-star (VMS) wind bounds on non-nuclear IMBH assembly (C4):**
   - Multi-generation Monte Carlo merger chains using the Gerosa & Kesden (2016, `arXiv:1605.01067`, Eqs. 36–47) numerical-relativity formulas ($m_2 = 25\,M_\odot$, $\chi_2 = 0.1$, isotropic spins) show that unseeded 1G hierarchical growth ($30 \to 300\text{--}1000\,M_\odot$) suffers median $\max v_k = 967\text{--}975\,\mathrm{km\,s^{-1}}$ and survival probability **$P_{\rm surv} < 10^{-4}$** for all non-nuclear star-cluster escape speeds ($v_{\rm esc} \le 150\,\mathrm{km\,s^{-1}}$), reaching $2.1\text{--}2.4\%$ only at nuclear-star-cluster (NSC) escape speeds ($v_{\rm esc} = 400\,\mathrm{km\,s^{-1}}$; $v_{\rm esc} = 300\,\mathrm{km\,s^{-1}}$ already requires $M_{\rm cl} = 1.05\text{--}3.14 \times 10^7\,M_\odot$ for $r_h = 1\text{--}3\,\mathrm{pc}$). Retaining subsequent BH mergers in a classical globular or young massive cluster ($v_{\rm esc} = 50\,\mathrm{km\,s^{-1}}$) requires a prior runaway-collision seed **$M_{\rm seed} \gtrsim 500\,M_\odot$** ($P_{\rm surv}$ jumps from $0.0000$ at $150\,M_\odot$ and $2.8\%$ at $300\,M_\odot$ to **$99.2\%$ at $500\,M_\odot$**).
   - Coupling the Vink (2018) optically thick VMS wind scaling (Rantala, Naab & Lahén 2026, `arXiv:2601.07917`, Eq. 5) at $t_{\rm wind} = 3\,\mathrm{Myr}$ yields a metallicity-dependent collisional ceiling of **$5717\,M_\odot$** ($Z = 0.01\,Z_\odot$, matching Rantala+26's $\sim 6000\,M_\odot$ direct $N$-body ceiling), $1215\,M_\odot$ ($0.10\,Z_\odot$), $656\,M_\odot$ ($0.25\,Z_\odot$), and **$258\,M_\odot$** ($1.0\,Z_\odot$). This explains why solar-metallicity MGG-11 near M82 X-1 ($M_{\rm cl} = 3.5 \times 10^5\,M_\odot$, $r_h = 1.2\,\mathrm{pc}$, $\Sigma_h = 3.87 \times 10^4\,M_\odot\,\mathrm{pc}^{-2}$, $v_{\rm esc} = 50.1\,\mathrm{km\,s^{-1}}$) cannot grow a $>140\,M_\odot$ runaway IMBH (`arXiv:2602.17762`, `arXiv:2510.12465`), while all five dynamically or radiatively constrained $\ge 10^4\,M_\odot$ off-nuclear IMBHs—ESO 243-49 HLX-1 ($3.16 \times 10^4\,M_\odot$, $M_\bullet/M_{\rm cl} = 0.90\%$), 3XMM J2150-05 ($5.0 \times 10^4\,M_\odot$, $0.25\%$), EP240222a ($7.7 \times 10^4\,M_\odot$, $0.95\%$), $\omega$ Centauri ($M_{\bullet,\min} = 1.66 \times 10^4\,M_\odot$, $\ge 0.47\%$), and M31 B023-G078 ($9.1 \times 10^4\,M_\odot$, $1.46\%$)—exceed the low-$Z$ non-nuclear runaway ceiling by **$2.8\text{--}15.2\times$** and match tidally stripped dwarf-galaxy nuclei.

3. **Quantitative definition of the PC-002297 Discovery Window:** Intersecting the non-nuclear formation window (**$M_\bullet \in [500, 6000]\,M_\odot$** in low-metallicity $Z \lesssim 0.25\,Z_\odot$, high-density $\Sigma_h \gtrsim 10^5\,M_\odot\,\mathrm{pc}^{-2}$ clusters with $M_{\rm cl} \sim 10^5\text{--}3 \times 10^6\,M_\odot$) with physically self-consistent companion feeding isolates two viable regimes: (i) thermal-timescale Roche-lobe overflow from a $\sim 10\,M_\odot$ Hertzsprung-gap donor in a $<20\,\mathrm{Myr}$ metal-poor super star cluster ($\dot{M}_{\rm th} = 9.55 \times 10^{-5} > \dot{M}_{\rm Edd}(3000\,M_\odot) = 7.79 \times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}$), or (ii) a Bandopadhyay et al. (`arXiv:2504.18614`)-stabilized radiative MS donor ($M_\star \ge 0.7\,M_\odot$) rpTDE at $\beta \in [0.48, 1.0]$, producing $L_{\rm Edd} \in [7.35 \times 10^{40}, 8.82 \times 10^{41}]\,\mathrm{erg\,s^{-1}}$, $kT_{\rm in} \in [0.23, 0.43]\,\mathrm{keV}$, $r_0 \in [1.17 \times 10^{12}, 4.21 \times 10^{12}]\,\mathrm{cm}$, genuinely thin disks ($H/R = 0.0147\text{--}0.0283 \ll 1$), and physically consistent sub-year viscous decay times $t_{\rm visc} = 69.3\text{--}257.5\,\mathrm{d}$ ($\alpha = 0.3$) or $208.0\text{--}772.5\,\mathrm{d}$ ($\alpha = 0.1$).

## Claim

partial result

## Which open part

PC-002297 asks four coupled questions: (1) whether any off-nuclear X-ray source contains a $10^2\text{--}10^5\,M_\odot$ black hole that formed outside a galactic nucleus and accretes from a bound stellar companion, (2) how to constrain its mass, (3) how to identify the transferred material and distinguish non-nuclear formation from a displaced stripped satellite nucleus, and (4) which assembly channel accounts for its mass and stellar environment.

This result resolves the observational status through December 2026 and establishes the quantitative physical exclusion and feasibility boundaries across all four criteria:
- **Refuted / settled here:** (a) The leading companion-fed candidate model—`arXiv:2609.38694`'s main-sequence rpTDE model for ESO 243-49 HLX-1—is internally inconsistent across tidal-stripping physics, evolved-donor kick/precession dynamics, thin-disk viscous timescales, and 2010–2022 multi-epoch HST+Chandra color/flux evolution. (b) No currently published off-nuclear X-ray source (0/12 audited) satisfies C1–C4 simultaneously: every $\ge 10^4\,M_\odot$ off-nuclear IMBH with constrained mass lies above the non-nuclear runaway-collision wind ceiling ($\le 6000\,M_\odot$) and lacks a confirmed bound companion, while every plausible non-nuclear cluster X-ray source (e.g., M82 X-1, NGC 2276-3c) lacks an unambiguous IMBH mass above the super-Eddington ULX degeneracy. (c) Unseeded hierarchical BH mergers cannot assemble IMBHs in non-nuclear clusters ($v_{\rm esc} \le 150\,\mathrm{km\,s^{-1}}$) without a prior runaway-collision seed $M_{\rm seed} \gtrsim 500\,M_\odot$, and optically thick VMS winds restrict non-nuclear collisional seeding to low-metallicity dense clusters ($Z \lesssim 0.25\,Z_\odot$, $M_\bullet \le 6000\,M_\odot$).
- **What remains open:** Whether an as-yet-unconfirmed off-nuclear X-ray source in the $[500, 6000]\,M_\odot$ discovery window (e.g., among deep eROSITA/Chandra/XMM-Newton/Einstein Probe HLXs in metal-poor dwarf/starburst galaxies) will be confirmed with spectroscopic host association, sub-Eddington thermal $L_X \propto T_{\rm in}^4$ or dynamical mass bounds, and a stable periodic companion signature; and, for ESO 243-49 HLX-1 specifically, whether its 2004–2022 light curve reflects a single TDE with radiation-pressure limit-cycle instabilities (`arXiv:2607.26137`) or a non-thin/magnetically arrested disk around a stripped-nucleus IMBH.

## Derivation

### 1. Four-Criterion Physical Framework (C1–C4)

An affirmative identification for PC-002297 requires simultaneous satisfaction of four necessary conditions:
- **C1 (Off-nuclear X-ray host association):** Confirmed X-ray source offset from the host galactic nucleus with spectroscopic redshift (or multi-wavelength host association) ruling out background AGN or foreground stars.
- **C2 (IMBH mass above single-star collapse / ULX degeneracy):** Mass constrained to $M_\bullet \in [10^2, 10^5]\,M_\odot$ via sub-Eddington relativistic disk-continuum evolution ($L_X \propto T_{\rm in}^4$ with $kT_{\rm in} \approx 0.15\text{--}0.45\,\mathrm{keV}$), relativistic time-dependent disk/TDE fitting, or stellar/gas dynamics—breaking the degeneracy with super-Eddington stellar-mass BH/neutron-star ULXs ($L_X \lesssim 10^{41}\,\mathrm{erg\,s^{-1}}$, $L \propto T^{-\gamma}$ wind/outflow scaling; Kaaret, Feng & Roberts 2017, `arXiv:1703.10728`; Brightman et al. 2020, `arXiv:2001.07285`).
- **C3 (Bound stellar-companion feeding):** Direct dynamical or radiative evidence of ongoing mass transfer from a bound stellar companion (Roche-lobe overflow, wind capture, or self-consistent repeating partial TDE), distinguished from a single unbound TDE (`arXiv:2602.12970`) or diffuse ISM/AGN accretion (`arXiv:1807.03792`).
- **C4 (Non-nuclear origin):** Formation via in-situ cluster assembly (runaway stellar collisions and/or hierarchical BH mergers in a globular cluster [GC] or young massive cluster [YMC]) quantitatively distinguished from the tidally stripped nuclear star cluster (NSC) of an accreted dwarf galaxy (`arXiv:1911.09678`, `arXiv:2111.08720`, `arXiv:2602.12970`).

---

### 2. Quantitative Refutation of the Main-Sequence rpTDE Model for ESO 243-49 HLX-1 (`arXiv:2609.38694`)

ESO 243-49 HLX-1 ($d_L = 98\,\mathrm{Mpc}$, $z = 0.0224$, projected offset $3.7\,\mathrm{kpc}$) exhibited quasi-periodic X-ray outbursts from 2004–2017 followed by a 2018–2022 low state (`arXiv:1508.03155`, `arXiv:2607.26137`). Yu, Mummery & Guolo (2026, `arXiv:2609.38694`) fit the 2009–2017 outbursts (E2–E8) using `FitTeD` (`arXiv:2408.15048`), obtaining $\log_{10}(M_\bullet/M_\odot) = 4.5 \pm 0.2$ ($M_\bullet = 3.162 \times 10^4\,M_\odot$), initial disk radius $\log_{10}(r_0/r_g) = 3.8 \pm 0.3$ (quoted median $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, marginal $r_0/R_t(1\,M_\odot) = 12^{+8}_{-5}$), spin $a = -0.2^{+0.4}_{-0.3}$, inclination $i = 54^\circ \pm 16^\circ$, per-outburst disk masses $\log_{10}(M_d/M_\odot) \in [-3.68, -3.24]$ (total $\Sigma M_d \approx 2.9 \times 10^{-3}\,M_\odot$), and viscous timescales $t_{\rm visc} \in [19.07, 32.83]\,\mathrm{d}$, concluding that HLX-1 is an rpTDE of a $0.5\,M_\odot$ MS star. Below we prove four independent physical failures of this model.

#### 2.1 Hill-Limit Roche Cutoff, Press–Teukolsky Tidal Energy, and Donor Density Ceiling

In the Hill limit ($q \equiv M_\star / M_\bullet \ll 1$; for HLX-1, $q \simeq 1.6 \times 10^{-5}$), the dimensionless effective potential around a star of mass $M_\star$ and spin rate $\Omega_{\rm rot}^2 = \alpha_{\rm rot} G M_\bullet / r_p^3$ at pericenter $r_p$, measured in units of $q^{1/3} r_p$, is the exact expression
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

This brackets the general-relativistic hydrodynamic partial-disruption threshold of Ryu et al. (2020, `arXiv:2001.03502`, Eq. 17), $\widehat{R}_t \simeq 2.1\,R_t \iff \beta_{\min} = 0.4762$, and Guillochon & Ramirez-Ruiz (2013, `arXiv:1206.2350`), $\beta_{\min} = 0.50\text{--}0.60$.

For an eccentric orbit circularizing by angular-momentum conservation at $r_0 = (1+e)r_p$ ($r_0 = 2r_p$ for $e \to 1$), `2609.38694`'s median $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ ($r_p = 1.4 \times 10^{13}\,\mathrm{cm}$) and $M_\bullet = 3.162 \times 10^4\,M_\odot$ give for a $0.5\,M_\odot$ ($0.53\,R_\odot$) MS donor:
- $R_t = 1.469 \times 10^{12}\,\mathrm{cm}$, $r_p / R_t = 9.53$, **$\beta = 0.1049$** ($4.5\times$ below $\beta_{\min} = 0.4762$),
- Surface tidal-to-self-gravity ratio $a_{\rm tidal}/g_\star = 2\beta^3 = 2.311 \times 10^{-3}$,
- Adiabatic parameter $\eta \equiv (r_p / R_t)^{3/2} = 29.42$ (for $1.0\,M_\odot$ MS: $R_t = 2.200 \times 10^{12}\,\mathrm{cm}$, $r_p/R_t = 6.36$, $\beta = 0.1571$, $2\beta^3 = 7.761 \times 10^{-3}$, $\eta = 16.05$).

Evaluating the exact parabolic quadrupole Press–Teukolsky (1977) orbital integral $K_{2,-2}(y)$ via analytic contour deformation $u = s + i(1-\varepsilon)$ below the order-4 pole at $u = +i$ (factoring out $\exp(-2\sqrt{2}y/3)$ to eliminate underflow) for an $n = 3/2$ fully convective polytrope ($\omega_f = 1.455$, $Q_f = 0.491$) gives
$$
\log_{10}\!\left(\frac{\Delta E_{\rm tide}}{G M_\star^2 / R_\star}\right) = -35.53 \quad (0.5\,M_\odot\ \mathrm{MS}), \qquad -19.36 \quad (1.0\,M_\odot\ \mathrm{MS}).
$$
The tidal encounter is deep in the exponentially suppressed adiabatic regime: neither direct Roche stripping nor cumulative tidal heating can remove mass at $r_p = 1.4 \times 10^{13}\,\mathrm{cm}$.

Inverting $\beta = R_t / r_p \ge \beta_{\min} = 0.4762$ at $r_p = r_0/(1+e)$ ($e = 0.9715$, Section 2.3) yields a donor mean-density ceiling independent of the donor mass–radius relation:
$$
\bar{\rho}_\star \equiv \frac{3 M_\star}{4\pi R_\star^3} \le \frac{3 M_\bullet}{4\pi (\beta_{\min} r_p)^3} = 0.0485\,\mathrm{g\,cm^{-3}} = 0.0344\,\bar{\rho}_\odot, \qquad R_\star \ge 3.07\,R_\odot\!\left(\frac{M_\star}{M_\odot}\right)^{1/3}.
$$
A $0.5\,M_\odot$ MS star ($\bar{\rho}_\star = 4.74\,\mathrm{g\,cm^{-3}}$) violates this ceiling by **$97.6\times$**; a $1.0\,M_\odot$ MS star violates it by **$29.1\times$**.

#### 2.2 Full Joint Posterior and Eccentricity Propagation

To verify that this exclusion is not an artifact of evaluating medians, we propagate uncertainties in two complementary ways: (i) directly from `2609.38694`'s published marginal posterior $r_0 / R_t(1\,M_\odot) = 12^{+8}_{-5}$ (which requires zero assumption about parameter covariance, with $\sigma[\log_{10}(r_0/R_t)] = 0.2280$), and (ii) from the 2D Gaussian $(\log_{10} M_\bullet = 4.5 \pm 0.2, \log_{10}(r_0/r_g) = 3.8 \pm 0.3)$ using the exact variance identity $\sigma^2[\log_{10}(r_0/R_t)] = \sigma_r^2 + \frac{4}{9}\sigma_M^2 + \frac{4}{3}\rho\,\sigma_M\sigma_r$, which implies $\rho(\log_{10} M_\bullet, \log_{10}(r_0/r_g)) = -0.698$ directly from `2609.38694`'s published $68\%$ interval (consistent with the strong anti-correlation visible in their posterior corner plot). Exact linear-Gaussian tail probabilities $P(\beta \ge 0.4762)$ cross-checked against $N = 10^5$ Monte Carlo draws across $e \in [0.50, 0.99]$ yield:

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

Lowering $e$ increases $r_p = r_0/(1+e)$ and **tightens** the exclusion. Moreover, Bandopadhyay, Coughlin & Nixon (2025, `arXiv:2504.18614`) demonstrated that stars with convective envelopes ($M_\star \lesssim 0.7\,M_\odot$) expand and *decrease* in mean density upon tidal mass loss ($\mathrm{d}\ln\bar{\rho}_\star/\mathrm{d}\ln M_\star > 0$), driving unstable runaway stripping on successive passages—directly contradicting HLX-1's observed $2.8\times$ fluence decline from E2 ($\log M_d = -3.24$) to E8 ($\log M_d = -3.68$).

#### 2.3 Coupled Evolved-Donor Orbital-Energy-Kick and GR Precession Paradox

Attempting to rescue `2609.38694` by replacing the MS star with an evolved subgiant ($1\,M_\odot, 3.5\,R_\odot$) or red giant ($1\,M_\odot, 10\,R_\odot$) to satisfy $R_\star \ge 3.07\,R_\odot$ triggers a severe orbital-kick contradiction. Using the observed X-ray outburst peak MJDs from Yan et al. (2015, `arXiv:1508.03155`, Table 3) for E2–E7 ($55060, 55446, 55792, 56178, 56586, 57060$) and E8 from Soria et al. (2026, `arXiv:2607.26137`, Table 1: MJD $57869$), the inter-outburst intervals are $P_k = [386, 346, 386, 408, 474, 809]\,\mathrm{d}$. At $M_\bullet = 3.162 \times 10^4\,M_\odot$ and $r_p = 1.4 \times 10^{13}\,\mathrm{cm}$, Kepler's third law gives semi-major axes $a_k = [32.81, 30.50, 32.81, 34.04, 37.62, 53.73]\,\mathrm{AU}$, eccentricities $e_k = [0.9715, 0.9693, 0.9715, 0.9725, 0.9751, 0.9826]$, and specific orbital-energy jumps $\Delta\epsilon_k = \epsilon_{k+1} - \epsilon_k = -GM_\bullet/(2a_{k+1}) + GM_\bullet/(2a_k)$:

| Transition | Interval Change (d) | $\Delta\epsilon_{\rm orb}$ ($10^{14}\,\mathrm{erg\,g^{-1}}$) | $\Delta\epsilon / (GM_\star/R_\star)$ [$0.5\,M_\odot$ MS] | $\Delta\epsilon / (GM_\star/R_\star)$ [$1\,M_\odot, 3.5\,R_\odot$ SG] | $\Delta\epsilon / (GM_\star/R_\star)$ [$1\,M_\odot, 10\,R_\odot$ RGB] |
| :--- | :---: | :---: | :---: | :---: | :---: |
| E2$\to$E3 to E3$\to$E4 | $386 \to 346$ | $-3.235$ | $-0.180$ | $-0.593$ | $-1.696$ |
| E3$\to$E4 to E4$\to$E5 | $346 \to 386$ | $+3.235$ | $+0.180$ | $+0.593$ | $+1.696$ |
| E4$\to$E5 to E5$\to$E6 | $386 \to 408$ | $+1.551$ | $+0.086$ | $+0.285$ | $+0.813$ |
| E5$\to$E6 to E6$\to$E7 | $408 \to 474$ | $+3.919$ | $+0.218$ | **$+0.719$** | **$+2.055$** |
| E6$\to$E7 to E7$\to$E8 | $474 \to 809$ | $+11.178$ | $+0.621$ | **$+2.051$** | **$+5.859$** |

Hydrodynamic partial-disruption simulations (Ryu et al. 2020, `arXiv:2001.03503`; Coughlin & Nixon 2025, `arXiv:2503.19018`) show that asymmetric mass-loss kicks scale with the stellar escape velocity squared ($v_{\rm esc,\star}^2 \propto GM_\star/R_\star$) and reach at most $\sim 0.01\text{--}0.05\,GM_\star/R_\star$ for shallow partial stripping ($\Delta M/M_\star \sim 10^{-3}$)—falling short of the E7$\to$E8 jump by **$40\text{--}200\times$** for a $3.5\,R_\odot$ subgiant and **$115\text{--}580\times$** for a $10\,R_\odot$ red giant. Moreover, the **initial contraction** ($386 \to 346\,\mathrm{d}$, $\Delta\epsilon = -3.235 \times 10^{14}\,\mathrm{erg\,g^{-1}}$) requires a *negative* kick followed by monotonic *positive* kicks, inconsistent with a constant-sign tidal kick.

At the same time, Peters (1964) GW orbital decay for a $1\,M_\odot$ star at $P = 380\,\mathrm{d}$, $e = 0.9712$ is $\dot{P}_{\rm GW} = -1.053 \times 10^{-10}$ ($\Delta P = -4.003 \times 10^{-8}\,\mathrm{d\,orbit^{-1}}$), opposite in sign and negligible. Finally, GR apsidal precession at $r_p = 1.4 \times 10^{13}\,\mathrm{cm}$ ($2998\,r_g$) is
$$
\Delta\phi_{\rm GR} = \frac{6\pi G M_\bullet}{c^2 r_p (1 + e)} = 3.189 \times 10^{-3}\,\mathrm{rad} = 0.183^\circ.
$$
Because $\frac{1}{8}\Delta\phi_{\rm GR}^2 = 1.271 \times 10^{-6} \ll 1 - e = 0.0285$, the bound debris stream self-intersects at
$$
R_{\rm SI} = \frac{(1+e)r_p}{1 - e\cos(\Delta\phi_{\rm GR}/2)} = 64.68\,\mathrm{AU} = 0.99996\,r_{\rm ap},
$$
virtually at apocenter, where orbital velocities are minimal and shock dissipation cannot promptly circularize debris down to $r_0 = 2r_p = 1.87\,\mathrm{AU}$.

#### 2.4 `FitTeD` Thin-Disk Viscous-Timescale Inconsistency at $r_0 = 6000\,r_g$

In `FitTeD` (Mummery et al. 2025, `arXiv:2408.15048`, Eqs. 14–15), the viscous evolution timescale parameter $t_{\rm visc}$ is related algebraically to the Shakura–Sunyaev disk parameters at the initial radius $r_0$ by
$$
t_{\rm visc} = \frac{4}{3(3 - 2\mu)^2}\left[\alpha\left(\frac{H}{R}\right)^2 \Omega_K(r_0)\right]^{-1},
$$
giving prefactor $4/27 = 0.1481$ for `FitTeD`'s default stress index $\mu = 0$ ($\Omega_K(r_0) = \sqrt{GM_\bullet/r_0^3}$). Solving self-consistent vertical hydrostatic and radiative energy balance at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$ ($6000\,r_g$),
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

Varying the `FitTeD` stress index across $\mu \in [-0.5, +0.5]$ for E3 ($H/R = 0.0073$) gives $\alpha_{\rm req} = 39.9$ ($\mu = -0.5$), $70.9$ ($\mu = 0$), $81.4$ (Zone B, $\mu = +0.10$), $102.1$ (Zone C, $\mu = +0.25$), and $159.5$ ($\mu = +0.50$). Propagating the full 2D posterior ($N = 50{,}000$, $\rho = -0.70$, $t_{\rm visc} = 27 \pm 6\,\mathrm{d}$) even under an intentionally inflated isothermal midplane temperature $T_c = 10^5\,\mathrm{K}$ ($3.4\times$ hotter than the self-consistent $29{,}054\,\mathrm{K}$) plus Eddington radiation pressure yields $\alpha_{\rm req} = 45.8^{+26.6}_{-18.6}$ with **$P(\alpha_{\rm req} > 1) = 99.92\%$**, **$P(\alpha_{\rm req} > 0.3) = 99.99\%$**, and $H/R_{\rm req}(\alpha = 0.3) = 0.130^{+0.066}_{-0.043}$ ($P(H/R_{\rm req} > 0.1) = 73.84\%$). Thus `2609.38694`'s fitted $(r_0, t_{\rm visc})$ violates the thin-disk physical domain ($\alpha \lesssim 0.3$, $H/R \ll 1$) on which `FitTeD` itself is formulated.

#### 2.5 First Direct Test of Stacked `FitTeD` Against Soria et al. (2026) 2010–2022 HST + Chandra Data

`2609.38694` fitted only 2009–2017 X-rays and 2010–2013 HST photometry, omitting Soria et al. (2026, `arXiv:2607.26137`)'s 2018 and 2022 HST + 2022 Chandra observations. We implement the analytical `FitTeD` relativistic Green's function (`arXiv:2408.15048`, Eqs. 9–15, $\mu = 0$, $a = -0.2$, $i = 54^\circ$, Done et al. color correction $f_{\rm col}(T)$; verified mass conservation $\int 2\pi r\Sigma\,\mathrm{d}r / M_d = 1.000025$ at $t = 1\,\mathrm{d}$) stacked in $T^4(r, t) = \sum_{k} T_{4,k}(r, t - t_{0,k})$ across all seven E2–E8 outbursts using `2609.38694`'s published Table 1 parameters, and compare directly against all five HST epochs (2010, 2012, 2013, 2018, 2022) under both Yu+26's CCM89+Calzetti extinction ($E(B-V)_{\rm Gal} = 0.02$, $E(B-V)_{\rm host} = 0.09$) and Soria+26's extinction ($0.011 + 0.136$ CCM89):

| HST Epoch (MJD) | $L_X^{\rm mod}$ ($\mathrm{erg\,s^{-1}}$) | $\nu L_\nu({\rm F140LP})^{\rm mod}$ | $\nu L_\nu({\rm F140LP})^{\rm obs}_{\rm Yu}$ | Obs/Mod (Yu / Soria) | F140/F300 (Mod / Obs) | $T(r_0)$ ($\mathrm{K}$) | $R(T > 10^4\,\mathrm{K})$ ($\mathrm{cm}$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2010 (55462.6) | $1.69 \times 10^{42}$ | $3.99 \times 10^{40}$ | $4.16 \times 10^{40}$ | $1.04$ / $1.17$ | $1.73$ / $1.84$ | $10501$ | $3.09 \times 10^{13}$ |
| 2012 (56250.8) | $5.12 \times 10^{41}$ | $2.16 \times 10^{40}$ | $2.85 \times 10^{40}$ | $1.32$ / $1.48$ | $1.64$ / $2.23$ | $8526$ | $2.41 \times 10^{13}$ |
| 2013 (56478.9) | $1.18 \times 10^{41}$ | $1.06 \times 10^{40}$ | $1.09 \times 10^{40}$ | $1.04$ / $1.16$ | $1.59$ / $1.94$ | $6708$ | $1.74 \times 10^{13}$ |
| 2018 (58422.0) | $4.09 \times 10^{40}$ | $6.44 \times 10^{39}$ | $9.62 \times 10^{39}$ | $1.49$ / $1.67$ | $1.58$ / $2.19$ | $5627$ | $1.37 \times 10^{13}$ |
| 2022 (59721.7) | **$1.06 \times 10^{40}$** | **$3.60 \times 10^{39}$** | **$9.02 \times 10^{39}$** | **$2.51$ / $2.81$** | **$1.57$ / $2.49$** | **$4550$** | $1.03 \times 10^{13}$ |

While the stacked `FitTeD` disk matches 2010 within $2\text{--}4\%$ (and refines Soria+26's qualitative remark by showing that a spreading, cooling disk *does* shrink its UV-emitting $T > 10^4\,\mathrm{K}$ photosphere from $3.09 \times 10^{13}$ to $1.03 \times 10^{13}\,\mathrm{cm}$), it fails all four 2022 tests simultaneously:
1. **Far-UV deficit:** Predicted F140LP is $2.51\times$ too faint ($2.81\times$ under Soria+26 extinction; still $2.18\times$ too faint, $4.14 \times 10^{39}\,\mathrm{erg\,s^{-1}}$, even if unmodeled 2004 and 2008 outbursts with E2 parameters are added).
2. **Extinction- and distance-independent UV color reversal ($3.74\sigma\text{--}4.08\sigma$):** Because all differential extinction and distance factors cancel in $\Delta(m_{\rm F140LP} - m_{\rm F300X})_{2010\to 2022}$, the observed photometry **blued** by $-0.330 \pm 0.117\,\mathrm{mag}$ ($m_{\rm F140}-m_{\rm F300}: +0.33 \to 0.00\,\mathrm{mag}$), whereas the cooling `FitTeD` disk **reddens** by $+0.106\,\mathrm{mag}$ (**$3.74\sigma$ discrepancy**). Adding Soria+26's constant $4720\,\mathrm{K}$ old cluster ($R_{\rm bb,c} = 8.49 \times 10^{13}\,\mathrm{cm}$, $L_{\rm bb,c} = 2.55 \times 10^{39}\,\mathrm{erg\,s^{-1}}$) contributes only $9.51 \times 10^{-6}$ in F140LP and $2.57\%$ in F300X in 2022, increasing the model reddening to $+0.145\,\mathrm{mag}$ (**$4.08\sigma$ discrepancy**).
3. **Thermal ionization breakdown:** By 2022, $T(r_0) = 4550\,\mathrm{K}$ drops well below the hydrogen-ionization transition ($\sim 6500\,\mathrm{K}$), where disk viscosity drops into the cold neutral branch and constant-$\alpha$ diffusion ceases to apply.
4. **2022 Chandra X-ray over-prediction:** The stacked disk predicts $L_X(0.3\text{--}10\,\mathrm{keV}) = 1.06 \times 10^{40}\,\mathrm{erg\,s^{-1}}$, exceeding Soria+26's 2022 Chandra unabsorbed best-fit luminosities across all spectral models ($4.9^{+5.1}_{-2.3} \times 10^{39}$ blackbody, $6.9^{+6.1}_{-3.5} \times 10^{39}$ `diskbb`, and $8.6^{+8.4}_{-3.9} \times 10^{39}\,\mathrm{erg\,s^{-1}}$ power-law baseline).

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
1. **Unseeded hierarchical growth is excluded in non-nuclear clusters:** Achieving NSC-scale retention ($v_{\rm esc} \ge 300\,\mathrm{km\,s^{-1}}$) requires $M_{\rm cl} = v_{\rm esc}^2 r_h / (2G) = 1.05 \times 10^7\,M_\odot$ ($r_h = 1\,\mathrm{pc}$) to $3.14 \times 10^7\,M_\odot$ ($r_h = 3\,\mathrm{pc}$)—strictly nuclear-star-cluster / ultra-compact-dwarf masses, in agreement with Mapelli et al. (2021, `arXiv:2103.05016`) and Chattopadhyay et al. (2026, `arXiv:2604.09773`).
2. **Runaway seed threshold ($M_{\rm seed} \gtrsim 500\,M_\odot$):** In a GC or YMC with $v_{\rm esc} \simeq 50\,\mathrm{km\,s^{-1}}$, retention transitions sharply between $300\,M_\odot$ ($2.81\%$) and $500\,M_\odot$ ($99.20\%$).
3. **Dynamical scouring budget:** Integrating a Kroupa (2001) IMF ($0.08\text{--}150\,M_\odot$) gives a stellar-BH mass fraction $f_{\rm BH} = 6.57\%$ at low $Z$ and $3.13\%$ at solar $Z$. Per Martinez, González Prieto & Rasio (2026, `arXiv:2602.23431`, Eq. 20), binary-single hardening gives $\langle\Delta a / a\rangle = -0.14(1 - e^{-5q}) \simeq -0.70\,q$ for $q \ll 1$, ejecting **$1.43\,M_\bullet$ of BH mass per $e$-folding** of orbital hardening before GW merger, severely capping post-seed hierarchical growth in clusters with $M_{\rm cl} \lesssim 10^6\,M_\odot$.

#### 3.2 Metallicity-Dependent VMS Wind Ceiling and Application to MGG-11 and Class A HLXs

Evaluating the Vink (2018) optically thick VMS mass-loss rate used in Rantala, Naab & Lahén (2026, `arXiv:2601.07917`, Eq. 5), $\log_{10}(\dot{M}/M_\odot\,\mathrm{yr}^{-1}) = -9.13 + 2.1\log_{10}(M/M_\odot) + 0.74\log_{10}(Z/Z_\odot)$, the mass where the wind evaporation timescale $t_{\rm wind} \equiv M/\dot{M}$ equals the $3\,\mathrm{Myr}$ massive-star core-collapse timescale is:
- $Z = 0.01\,Z_\odot$: **$5717\,M_\odot$** (closely reproducing Rantala+26's $\sim 6000\,M_\odot$ direct $N$-body runaway ceiling),
- $Z = 0.10\,Z_\odot$: **$1215\,M_\odot$**,
- $Z = 0.25\,Z_\odot$: **$656\,M_\odot$**,
- $Z = 0.50\,Z_\odot$: **$411\,M_\odot$**,
- $Z = 1.00\,Z_\odot$: **$258\,M_\odot$**.

Applying this directly to MGG-11 near M82 X-1 (Portegies Zwart et al. 2004, `astro-ph/0402622`: $M_{\rm cl} = (3.5 \pm 0.7)\times 10^5\,M_\odot$, $r_h \simeq 1.2\,\mathrm{pc}$, $\Sigma_h = M_{\rm cl}/(2\pi r_h^2) = 3.87 \times 10^4\,M_\odot\,\mathrm{pc}^{-2}$, $v_{\rm esc} = 50.1\,\mathrm{km\,s^{-1}}$, solar metallicity): modern VMS winds cap collisional growth at $M_{\rm VMS} \lesssim 258\,M_\odot$ (collapsing to $M_\bullet \lesssim 140\,M_\odot$, consistent with Torniamenti, Mapelli & Boco 2025, `arXiv:2510.12465` and Mestichelli, Rastello & Mapelli 2026, `arXiv:2602.17762`), and $v_{\rm esc} = 50.1\,\mathrm{km\,s^{-1}}$ precludes unseeded hierarchical growth from $140\,M_\odot$ ($P_{\rm surv} = 0.0000$). Conversely, every confirmed $\ge 10^4\,M_\odot$ off-nuclear IMBH exceeds the low-$Z$ runaway ceiling ($\le 6000\,M_\odot$) by **$2.8\text{--}15.2\times$** with $M_\bullet / M_{\rm cl} = 0.25\text{--}1.46\%$, matching stripped dwarf-galaxy nuclei (`arXiv:2602.12970`, `arXiv:2111.08720`, `arXiv:2612.17784`).

---

### 4. Complete 12-Candidate C1–C4 Audit Matrix (Through December 2026)

| Candidate | $M_\bullet$ ($M_\odot$) | $M_{\rm cl}$ ($M_\odot$) | $M_\bullet / M_{\rm cl}$ | C1 (Off-nuc X-ray) | C2 (IMBH Mass) | C3 (Bound Comp.) | C4 (Non-nuc) | Primary Failure Modes & Sources |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **ESO 243-49 HLX-1** | $3.16 \times 10^4$ | $\sim 3.5 \times 10^6$ | $0.90\%$ | **Pass** | **Pass** | **Fail** | **Fail** | MS rpTDE refuted (Sec. 2); $5.3\times$ above runaway cap; old stripped NSC (`2609.38694`, `2607.26137`) |
| **3XMM J2150-05** | $5 \times 10^4\text{--}10^5$ | $2.0 \times 10^7$ | $0.25\%$ | **Pass** | **Pass** | **Fail** | **Fail** | Single decaying TDE; $8.3\times$ above runaway cap; massive stripped NSC (`1806.05692`, `2602.12970`) |
| **EP240222a** | $(7.7 \pm 4.0) \times 10^4$ | $8.1 \times 10^6$ | $0.95\%$ | **Pass** | **Pass** | **Fail** | **Fail** | Single TDE at $34.4\,\mathrm{kpc}$; $12.8\times$ above runaway cap; dwarf satellite (`2501.09580`, `2602.12970`) |
| **NGC 6099 HLX-1** | $\sim 10^4$ (if assoc.) | Disk/cl. degen. | — | **Fail** | **Fail** | **Fail** | **Fail** | No counterpart spec-$z$ yet; TDE vs pTDE unresolved; E-galaxy halo (`2503.00904`) |
| **AT2024tvd** | $10^{6 \pm 1}$ | $<10^{7.6}$ | — | **Pass** | **Fail** | **Fail** | **Fail** | Wandering SMBH above IMBH range; single optical/X-ray TDE (`2502.17661`, `2602.12970`) |
| **NGC 5252 ULX-1** | $10^{3.5}\text{--}2 \times 10^6$ | — | — | **Pass** | **Fail** | **Fail** | **Fail** | Stripped dwarf low-mass AGN ($10\,\mathrm{kpc}$); ISM-fed radio jet (`1807.03792`) |
| **M82 X-1** | $\sim 20\text{--}573$ (degen.) | $3.5 \times 10^5$ | — | **Pass** | **Fail** | **Fail** | **Fail** | $L \propto T^{-3/2}$ outflow (`2001.07285`); 60-d period is X-2 (`1901.10491`); NuSTAR LF-QPOs only (`2505.16921`); MGG-11 $Z \approx Z_\odot$ wind-capped |
| **NGC 2276-3c** | Unconstrained | None | — | **Pass** | **Fail** | **Fail** | **Fail** | EVN jet unconfirmed; no optical counterpart; super-Edd ULX open (`1703.10728`, `1911.09678`) |
| **4XMM J1605 / J1616** | Unconstrained | None | — | **Fail** | **Fail** | **Fail** | **Fail** | Soft/variable XMM HLXs ($570 / 110\,\mathrm{Mpc}$) lacking counterpart spec-$z$/mass (`2507.14875`) |
| **$\omega$ Centauri** | $\ge 1.66 \times 10^4$ | $\sim 3.5 \times 10^6$ | $\ge 0.47\%$ | **Fail** | **Pass** | **Fail** | **Fail** | X-ray/radio silent; $2.8\times$ above runaway cap; stripped dwarf nucleus (`2612.17784`) |
| **M31 B023-G078** | $9.1 \times 10^4$ | $6.22 \times 10^6$ | $1.46\%$ | **Fail** | **Pass** | **Fail** | **Fail** | Quiescent; $15.2\times$ above runaway cap; stripped dwarf nucleus (`2111.08720`) |
| **GW190521 / GW231123** | $142 / 190\text{--}265$ | — | — | **Fail** | **Pass** | **Fail** | **Fail** | GW mergers only; no X-ray counterpart, stellar companion, or host (`2009.01075`, `2507.08219`) |

**Result:** **0/12** candidates satisfy C1–C4 simultaneously.

---

### 5. Quantitative PC-002297 Discovery Window

Intersecting our non-nuclear formation bounds ($M_\bullet \in [500, 6000]\,M_\odot$ in metal-poor $Z \lesssim 0.25\,Z_\odot$, dense $\Sigma_h \gtrsim 10^5\,M_\odot\,\mathrm{pc}^{-2}$ clusters with $M_{\rm cl} \sim 10^5\text{--}3 \times 10^6\,M_\odot$) with physically self-consistent companion feeding yields two concrete observational regimes:

1. **Channel 3a (Thermal-timescale RLOF in a young $<20\,\mathrm{Myr}$ metal-poor SSC):** A $10\,M_\odot$ Hertzsprung-gap donor ($R_\star \approx 5\,R_\odot$, $L_\star \approx 6000\,L_\odot$) has Kelvin–Helmholtz timescale $t_{\rm KH} = GM_\star^2 / (R_\star L_\star) = 1.0 \times 10^5\,\mathrm{yr}$ and thermal mass-transfer rate $\dot{M}_{\rm th} = M_\star / t_{\rm KH} = 9.55 \times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}$, exceeding $\dot{M}_{\rm Edd}(3000\,M_\odot) = 7.79 \times 10^{-5}\,M_\odot\,\mathrm{yr}^{-1}$ and powering a persistent sub-Eddington/near-Eddington HLX ($L_X \sim 10^{41}\text{--}8 \times 10^{41}\,\mathrm{erg\,s^{-1}}$).
2. **Channel 3b (Stabilized radiative-donor rpTDE):** A Bandopadhyay et al. (`arXiv:2504.18614`)-stabilized radiative MS donor ($M_\star \ge 0.7\,M_\odot$, where stripping increases $\bar{\rho}_\star$) at physical stripping depth $\beta \in [0.48, 1.0]$ ($\beta = 0.60$ benchmark for $1.0\,M_\odot$ MS, plus $0.75\,M_\odot$ at $\beta = 0.80$ lower bound $r_0 = 1.17 \times 10^{12}\,\mathrm{cm}$), evaluated with self-consistent vertical thin-disk balance ($M_d = 10^{-3}\,M_\odot$):

| $M_\bullet$ ($M_\odot$) | $L_{\rm Edd}$ ($\mathrm{erg\,s^{-1}}$) | Peak $kT_{\rm in}$ ($\mathrm{keV}$, $f_{\rm col}=1.7$) | $r_0 = 2r_p$ ($\mathrm{cm}$, $\beta=0.60$) | Self-consistent $H/R(r_0)$ | $t_{\rm visc}$ ($\alpha = 0.1$) | $t_{\rm visc}$ ($\alpha = 0.3$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $500$ | $7.35 \times 10^{40}$ | $0.43$ | $1.84 \times 10^{12}$ | $0.0283$ | $208.0\,\mathrm{d}$ | $69.3\,\mathrm{d}$ |
| $1500$ | $2.21 \times 10^{41}$ | $0.33$ | $2.65 \times 10^{12}$ | $0.0203$ | $401.6\,\mathrm{d}$ | $133.9\,\mathrm{d}$ |
| $3000$ | $4.41 \times 10^{41}$ | $0.27$ | $3.34 \times 10^{12}$ | $0.0170$ | $577.1\,\mathrm{d}$ | $192.4\,\mathrm{d}$ |
| $6000$ | $8.82 \times 10^{41}$ | $0.23$ | $4.21 \times 10^{12}$ | $0.0147$ | $772.5\,\mathrm{d}$ | $257.5\,\mathrm{d}$ |

Unlike HLX-1 at $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, every point in this window simultaneously satisfies $\beta \ge \beta_{\min}$, radiative-donor stability, thin-disk geometry ($H/R \le 0.028 \ll 1$), physical viscosity ($\alpha \in [0.1, 0.3]$), sub-year outburst decay ($69\text{--}258\,\mathrm{d}$ at $\alpha = 0.3$), and the non-nuclear VMS wind + GW-recoil window.

### 6. Caveats and Scope of Proof

- **Proved / internally established:** The 3D Hill-limit Roche cutoff, deformed-contour Press–Teukolsky tidal energy, linear-Gaussian posterior probabilities, orbital-energy jump ratios, GR apsidal precession, `FitTeD` Eq. (14)–(15) viscous-timescale inversion, stacked `FitTeD` UV color reddening vs observed bluing, Gerosa & Kesden NR recoil benchmarks, and Vink (2018) wind scaling are rigorously derived from published equations and datasets with zero free toy parameters.
- **Model-dependent boundaries:** The $6000\,M_\odot$ low-$Z$ runaway ceiling depends on VMS mass-loss prescriptions (Vink 2018 / Rantala+26 `2601.07917`; alternative weaker wind laws at $Z \le 0.01\,Z_\odot$ could shift it by a factor of $\sim 2$, still below the $\ge 1.66\text{--}9.1 \times 10^4\,M_\odot$ stripped-nucleus IMBHs). The HLX-1 viscous contradiction assumes a standard Shakura–Sunyaev thin disk as used in `FitTeD`; magnetically elevated or radiation-pressure-unstable disks (`arXiv:2607.26137`) could exhibit faster local state transitions, which would invalidate `FitTeD`'s constant-$\alpha$ thin-disk fit itself rather than rescuing `2609.38694`.

## Verification

`/workspace/submission/PC-002297/verify.py` (Python 3 stdlib, `numpy`, `scipy` only; zero network calls; zero external file I/O) reproduces every numerical value in `SOLUTION.md` and enforces assertions across all 8 modules:
1. Exact 3D Hill-limit Roche-lobe integration (`hill_roche_radius`) across $\alpha_{\rm rot} \in \{0, 1, 1.97, 2\}$, deformed-contour Press–Teukolsky (1977) quadrupole tidal energy, and donor density ceiling ($\bar{\rho}_\star \le 0.0485\,\mathrm{g\,cm^{-3}}$).
2. Direct published marginal and 2D correlated Gaussian ($N = 10^5$ MC + analytical) posterior/eccentricity propagation across $\rho \in \{-0.70, -0.50, 0.00\}$ and $e \in [0.50, 0.99]$.
3. HLX-1 E2–E8 orbital-energy jumps ($\Delta\epsilon / (GM_\star/R_\star)$), GR apsidal precession ($\Delta\phi_{\rm GR}, R_{\rm SI}$), and Peters (1964) GW period drift.
4. Self-consistent vertical hydrostatic + radiative balance (Thomson + Kramers, $P_{\rm gas}+P_{\rm rad}$) for steady SS disks and `FitTeD` E2–E8 epochs, stress-index $\mu \in [-0.5, +0.5]$ sensitivity, and $N = 50{,}000$ 2D posterior propagation of $\alpha_{\rm req}$.
5. Exact `FitTeD` Green's function mass conservation ($1.000025$) and $T^4$-stacked E2–E8 (plus 2004+2008 sensitivity and Soria+26 $4720\,\mathrm{K}$ old cluster) comparison against all five 2010–2022 HST epochs and 2022 Chandra.
6. Gerosa & Kesden (2016) NR benchmarks and 6 multi-generation hierarchical GW-recoil Monte Carlo survival chains, NSC escape-speed mass floor, Kroupa IMF $f_{\rm BH}$, and Martinez+26 Eq. (20) scouring rate.
7. Vink (2018) / Rantala+26 Eq. (5) VMS wind ceilings across $Z \in [0.01, 1.0]\,Z_\odot$ and MGG-11 ($\Sigma_h, v_{\rm esc}$).
8. Full 12-candidate C1–C4 audit matrix (`0/12` passing), $M_\bullet / M_{\rm cl}$ ratios, and PC-002297 Discovery Window self-consistent vertical thin-disk + thermal-RLOF verification.

Executed command: `python3 -B /workspace/submission/PC-002297/verify.py` (exit code `0`, runtime `47.40 s`). Key verbatim output excerpt:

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

[3] HLX-1 Orbital Energy Jumps, GR Apsidal Precession & GW Drift
  Delta eps / (GM*/R*) [1Msun 3.5Rsun SG]: [-0.593, 0.593, 0.285, 0.719, 2.051]
  Delta eps / (GM*/R*) [1Msun 10Rsun RGB]: [-1.696, 1.696, 0.813, 2.055, 5.859]
  GR apsidal precession at rp=1.4e13 cm (2998 rg): dphi=3.1891e-03 rad (0.183 deg)
  (1/8)*dphi^2 = 1.271e-06 << 1-e = 0.0285 -> R_SI = 64.68 AU (R_SI/r_ap = 0.99996)
  Peters (1964) GW drift (1Msun, P=380d, e=0.9712): dP/dt=-1.053e-10, Delta P/orbit=-4.003e-08 d/orbit

[4] Exact FitTeD Viscous-Timescale Inconsistency & Vertical Structure at r_0
  Steady SS (alpha=0.1, Mdot_Edd) at r0=6000 rg: Sigma=29073 g/cm^2, Tc=113718 K, H/R=0.0132, Pgas/Prad=1.44, t_visc=7119 d (19.5 yr)
  Steady SS (alpha=0.3, Mdot_Edd) at r0=6000 rg: Sigma=11549 g/cm^2, Tc=90053 K, H/R=0.0121, Pgas/Prad=1.25, t_visc=2828 d (7.7 yr)
  E3 (t_visc=32.83d, Teff=10501K): Sigma=180.3, Tc=29054K, H/R=0.0073, Pgas/Prad=0.96, alpha_req=  70.7, H/R_req(a=0.3)=0.112
  E8 (t_visc=19.07d, Teff= 9500K): Sigma= 84.3, Tc=22680K, H/R=0.0062, Pgas/Prad=1.11, alpha_req= 167.1, H/R_req(a=0.3)=0.147
  2D Posterior propagation (N=50k, rho=-0.70, conservative Tc=1e5 K):
    alpha_req = 45.8 (+26.6/-18.6), P(alpha>1)=0.9992, P(alpha>0.3)=0.9999

[5] Stacked FitTeD Relativistic Disk vs Soria+26 5-Epoch HST + 2022 Chandra
  FitTeD Green's function mass conservation check (t=1 d): ratio = 1.000025
  2010: Lx_mod=1.69e+42 | F140 mod=3.99e+40, obs(Yu)=4.16e+40 (obs/mod=1.04, Soria=1.17) | F140/F300 mod=1.73, obs=1.84 | T(r0)=10501K | R(T>1e4)=3.09e+13
  2022: Lx_mod=1.06e+40 | F140 mod=3.60e+39, obs(Yu)=9.02e+39 (obs/mod=2.51, Soria=2.81) | F140/F300 mod=1.57, obs=2.49 | T(r0)=4550K | R(T>1e4)=1.03e+13
  2022 F140LP including 2004+2008 disks: mod=4.14e+39, obs(Yu)/mod=2.18
  Color evolution 2010->2022 Delta(m_F140-m_F300): obs=-0.330+/-0.117 mag (bluing) vs FitTeD=+0.106 mag (reddening) -> 3.74 sigma discrepancy
  Old 4720 K cluster contribution in 2022: F140LP=9.51e-06, F300X=2.57% -> disk+cluster color shift=+0.145 mag (4.08 sigma)

[6] NR GW-Recoil Benchmarks & Multi-Generation Cluster Survival (Gerosa & Kesden 2016)
  1G BH (30->300 Msun)          : med(max_vk)= 974.9 km/s, chi_end=0.40 | v=50:0.0000, v=100:0.0000, v=150:0.0000, v=250:0.0001, v=400:0.0209
  Small seed (150->1000 Msun)   : med(max_vk)= 223.3 km/s, chi_end=0.24 | v=50:0.0000, v=100:0.0000, v=150:0.1309, v=250:0.6246, v=400:0.9435
  Runaway seed (500->3000 Msun) : med(max_vk)=  26.3 km/s, chi_end=0.14 | v=50:0.9920, v=100:1.0000, v=150:1.0000, v=250:1.0000, v=400:1.0000

[7] VMS Wind Ceiling (Rantala+26 Eq. 5) Applied to MGG-11 & Class A HLXs
  MGG-11: M_cl=3.5e+05 Msun, r_h=1.2 pc -> Sigma_h=3.87e+04 Msun/pc^2, v_esc=50.1 km/s
  Z=0.01 Zsun: Vink (2018) t_wind=3 Myr evaporation mass =   5717 Msun
  Z=1.00 Zsun: Vink (2018) t_wind=3 Myr evaporation mass =    258 Msun

[8] 12-Candidate C1-C4 Audit Matrix & PC-002297 Discovery Window
  Candidates audited: 12 | Simultaneously satisfying C1-C4: 0
  PC-002297 Discovery Window (M_bh in [500, 6000] Msun, radiative donor M*=1.0 Msun, beta=0.60):
    M=  500 Msun: L_Edd=7.35e+40 erg/s, kT_in=0.43 keV, r0=1.84e+12 cm, H/R=0.0283, t_visc(a=0.1)=208.0 d, t_visc(a=0.3)= 69.3 d
    M= 6000 Msun: L_Edd=8.82e+41 erg/s, kT_in=0.23 keV, r0=4.21e+12 cm, H/R=0.0147, t_visc(a=0.1)=772.5 d, t_visc(a=0.3)=257.5 d
ALL ASSERTIONS PASSED SUCCESSFULLY in 47.40 s
```

## Sources

Only sources directly downloaded and opened during this investigation are listed below:

1. Kaaret, P., Feng, H., & Roberts, T. P. (2017), *Ultraluminous X-Ray Sources*, Annu. Rev. Astron. Astrophys. 55, 303. `arXiv:1703.10728`, https://arxiv.org/abs/1703.10728
2. Greene, J. E., Strader, J., & Ho, L. C. (2020), *Intermediate-Mass Black Holes*, Annu. Rev. Astron. Astrophys. 58, 257. `arXiv:1911.09678`, https://arxiv.org/abs/1911.09678
3. Abbott, R. et al. (LIGO Scientific & Virgo Collaborations, 2020), *GW190521: A Binary Black Hole Merger with a Total Mass of $150\,M_\odot$*, Phys. Rev. Lett. 125, 101102. `arXiv:2009.01075`, https://arxiv.org/abs/2009.01075
4. Yu, F., Mummery, A., & Guolo, M. (2026), *HLX–1 as a Repeating Partial Tidal Disruption Event around an Intermediate-Mass Black Hole*. `arXiv:2609.38694`, https://arxiv.org/abs/2609.38694
5. Soria, R. et al. (2026), *X-ray and optical decline of the intermediate mass black hole HLX-1*. `arXiv:2607.26137`, https://arxiv.org/abs/2607.26137
6. Guolo, M. (2026), *Demographics of Off-Nuclear Tidal Disruption Events Powered by Wandering Black Holes*. `arXiv:2602.12970`, https://arxiv.org/abs/2602.12970
7. Mummery, A. et al. (2025), *Fitting transients with discs (FitTeD): a public light curve and spectral fitting package based on evolving relativistic discs*. `arXiv:2408.15048`, https://arxiv.org/abs/2408.15048
8. Guolo, M., & Mummery, A. (2025), *The size of accretion disks from self-consistent X-ray spectra and UV/optical/NIR photometry fitting: applications to ASASSN-14li and HLX-1*. `arXiv:2408.17296`, https://arxiv.org/abs/2408.17296
9. Lasota, J.-P. et al. (2011), *The origin of variability of the intermediate-mass black-hole ULX system HLX-1 in ESO 243-49*. `arXiv:1102.4336`, https://arxiv.org/abs/1102.4336
10. Godet, O. et al. (2014), *Implications of the delayed 2013 outburst of the ESO 243-49 HLX-1*. `arXiv:1408.1819`, https://arxiv.org/abs/1408.1819
11. Yan, Z., Zhang, W., Soria, R., Altamirano, D., & Yu, W. (2015), *X-ray outbursts of ESO 243-49 HLX-1: comparison with Galactic low-mass X-ray binary transients*. `arXiv:1508.03155`, https://arxiv.org/abs/1508.03155
12. Webb, N. A., Guérou, A., et al. (2017), *Understanding the environment around the intermediate mass black hole candidate ESO 243-49 HLX-1*. `arXiv:1704.04434`, https://arxiv.org/abs/1704.04434
13. Soria, R., Musaeva, A., et al. (2017), *Outbursts of the intermediate-mass black hole HLX-1: a wind instability scenario*. `arXiv:1704.05468`, https://arxiv.org/abs/1704.05468
14. Guillochon, J., & Ramirez-Ruiz, E. (2013), *Hydrodynamical Simulations to Determine the Feeding Rate of Black Holes by the Tidal Disruption of Stars: The Importance of the Impact Parameter and Stellar Structure*. `arXiv:1206.2350`, https://arxiv.org/abs/1206.2350
15. Ryu, T., Krolik, J., Piran, T., & Noble, S. C. (2020), *Tidal Disruptions of Main Sequence Stars – I, II, III*. `arXiv:2001.03501`, `arXiv:2001.03502`, `arXiv:2001.03503`, https://arxiv.org/abs/2001.03501, https://arxiv.org/abs/2001.03502, https://arxiv.org/abs/2001.03503
16. Law-Smith, J. A. P. et al. (2020), *Stellar Tidal Disruption Events with Abundances and Realistic Structures (STARS): Library of Fallback Rates*. `arXiv:2007.10996`, https://arxiv.org/abs/2007.10996
17. Coughlin, E. R., & Nixon, C. J. (2025), *What's kickin' in partial tidal disruption events?* `arXiv:2503.19018`, https://arxiv.org/abs/2503.19018
18. Bandopadhyay, A., Coughlin, E. R., & Nixon, C. J. (2025), *Repeated Tidal Interactions between Stars and Supermassive Black Holes: Mass Transfer, Stability, and Implications for Repeating Partial Tidal Disruption Events*. `arXiv:2504.18614`, https://arxiv.org/abs/2504.18614
19. Lin, D. et al. (2018), *A luminous X-ray outburst from an intermediate-mass black hole in an off-centre star cluster*. `arXiv:1806.05692`, https://arxiv.org/abs/1806.05692
20. Mezcua, M., & Kim, M. (2018), *The extended radio jet of an off-nuclear low-mass AGN in NGC 5252*. `arXiv:1807.03792`, https://arxiv.org/abs/1807.03792
21. Jin, C.-C. et al. (2025), *An Intermediate-mass Black Hole Lurking in A Galactic Halo Caught Alive during Outburst* (EP240222a). `arXiv:2501.09580`, https://arxiv.org/abs/2501.09580
22. Yao, Y. et al. (2025), *A Massive Black Hole 0.8 kpc from the Host Nucleus Revealed by the Offset Tidal Disruption Event AT2024tvd*. `arXiv:2502.17661`, https://arxiv.org/abs/2502.17661
23. Chang, Y.-C., Soria, R., & Kong, A. K. H. (2025), *Multi-wavelength study of a hyperluminous X-ray source near NGC 6099: a strong IMBH candidate*. `arXiv:2503.00904`, https://arxiv.org/abs/2503.00904
24. Amato, R. et al. (2025), *The population of hyperluminous X-ray sources as seen by XMM-Newton*. `arXiv:2507.14875`, https://arxiv.org/abs/2507.14875
25. Pasham, D. R., Strohmayer, T. E., & Mushotzky, R. F. (2014), *A 400 solar mass black hole in the Ultraluminous X-ray source M82 X-1 accreting close to its Eddington limit*. `arXiv:1501.03180`, https://arxiv.org/abs/1501.03180
26. Brightman, M. et al. (2016), *A broadband X-ray spectral study of the intermediate-mass black hole candidate M82 X-1 with NuSTAR, Chandra and Swift*. `arXiv:1607.03903`, https://arxiv.org/abs/1607.03903
27. Brightman, M. et al. (2019), *A $\sim 60$-day super-orbital period originating from the ultraluminous X-ray pulsar in M82*. `arXiv:1901.10491`, https://arxiv.org/abs/1901.10491
28. Brightman, M. et al. (2020), *Spectral evolution of the ultraluminous X-ray sources M82 X-1 and X-2*. `arXiv:2001.07285`, https://arxiv.org/abs/2001.07285
29. El Byad, H. et al. (2025), *A NuSTAR study of quasi-periodic oscillations from the ultraluminous X-ray sources in M82*. `arXiv:2505.16921`, https://arxiv.org/abs/2505.16921
30. Pechetti, R. et al. (2022), *Detection of a $\sim 100{,}000\,M_\odot$ Black Hole in M31's most massive globular cluster: A tidally stripped nucleus* (B023-G078). `arXiv:2111.08720`, https://arxiv.org/abs/2111.08720
31. Goold, K., Seth, A., Neumayer, N., et al. (2026), *Improved Constraints on the Central Intermediate-Mass Black Hole in Omega Centauri via an Expanded High-Velocity Stellar Sample*. `arXiv:2612.17784`, https://arxiv.org/abs/2612.17784
32. LIGO Scientific, Virgo & KAGRA Collaborations (2025), *GW231123: a Binary Black Hole Merger with Total Mass $190\text{--}265\,M_\odot$*. `arXiv:2507.08219`, https://arxiv.org/abs/2507.08219
33. Gerosa, D., & Kesden, M. (2016), *`precession`: Dynamics of spinning black-hole binaries with python*. `arXiv:1605.01067`, https://arxiv.org/abs/1605.01067
34. Portegies Zwart, S. F. et al. (2004), *The formation of massive black holes through collision runaway in dense young star clusters*, Nature 428, 724. `arXiv:astro-ph/0402622`, https://arxiv.org/abs/astro-ph/0402622
35. Mapelli, M. et al. (2021), *Hierarchical black hole mergers in young, globular and nuclear star clusters: the effect of metallicity, spin and cluster properties*. `arXiv:2103.05016`, https://arxiv.org/abs/2103.05016
36. Fujii, M. S. et al. (2024), *Simulations predict intermediate-mass black hole formation in globular clusters*. `arXiv:2406.06772`, https://arxiv.org/abs/2406.06772
37. Torniamenti, S., Mapelli, M., & Boco, L. (2025), *Optically thick winds of very massive stars suppress intermediate-mass black hole formation*. `arXiv:2510.12465`, https://arxiv.org/abs/2510.12465
38. Rantala, A., Naab, T., & Lahén, N. (2026), *FROST-CLUSTERS – III. Metallicity-dependent intermediate mass black hole formation by runaway collisions in dense star clusters*. `arXiv:2601.07917`, https://arxiv.org/abs/2601.07917
39. Mestichelli, B., Rastello, S., & Mapelli, M. (2026), *Teen TITANS simulations I. Inefficient intermediate-mass black hole seeding via stellar collisions in young massive clusters*. `arXiv:2602.17762`, https://arxiv.org/abs/2602.17762
40. Martinez, M. A. S., González Prieto, E., & Rasio, F. A. (2026), *Survival Analysis of Intermediate-Mass Black Holes in Dense Star Clusters*. `arXiv:2602.23431`, https://arxiv.org/abs/2602.23431
41. Chattopadhyay, D., Marín Pina, D., & Gieles, M. (2026), *Repopulating the pair-instability mass gap without sustained growth to massive IMBHs: the case of 47 Tuc*. `arXiv:2604.09773`, https://arxiv.org/abs/2604.09773

## Comparison with known results

- **Earlier Physics Commons submissions:** A search of `OpenRSI-Foundation/physics-commons` for `[PC-2297]`, `[PC-002297]`, `HLX-1`, and `intermediate-mass black hole` returned **zero earlier submissions** for PC-002297.
- **Yu, Mummery & Guolo (2026, `arXiv:2609.38694`):** Presented the strongest published claim for a bound-companion-fed off-nuclear IMBH, fitting ESO 243-49 HLX-1's 2009–2017 outbursts with `FitTeD` ($M_\bullet = 10^{4.5\pm 0.2}\,M_\odot$, $r_0 = 2.8 \times 10^{13}\,\mathrm{cm}$, $t_{\rm visc} = 19\text{--}33\,\mathrm{d}$) and concluding from a total accreted fuel budget ($\sim 3 \times 10^{-3}\,M_\odot$) that HLX-1 is an rpTDE of a $0.5\,M_\odot$ MS star. **What is new here:** We demonstrate four independent internal and observational contradictions missed in `2609.38694`: (1) at their own $(M_\bullet, r_0)$ posterior, a $0.5\,M_\odot$ MS star has $\beta = 0.1049$, $\log_{10}(\Delta E_{\rm tide}/E_{\rm bind}) = -35.53$, exceeds the donor mean-density ceiling ($0.0485\,\mathrm{g\,cm^{-3}}$) by $97.6\times$, and is excluded at $2.78\text{--}3.53\sigma$ across $e \in [0.50, 0.99]$ (and is unstable to runaway stripping per `2504.18614`); (2) an evolved donor ($R_\star \ge 3.07\,R_\odot$) requires E6$\to$E8 orbital-energy jumps of $0.72\text{--}5.86\,GM_\star/R_\star$ while GR apsidal precession places $R_{\rm SI}/r_{\rm ap} = 0.99996$; (3) their fitted $t_{\rm visc} = 19\text{--}33\,\mathrm{d}$ at $r_0 = 6000\,r_g$ contradicts self-consistent thin-disk vertical balance by $\alpha_{\rm req} = 70.7\text{--}167.1$ ($P(\alpha_{\rm req} > 1) = 99.92\%$ across the 2D posterior); and (4) evaluating their stacked `FitTeD` disk directly against Soria+26's 2018–2022 HST + Chandra data yields a $2.51\text{--}2.81\times$ F140LP deficit, an extinction-independent $3.74\sigma$ ($4.08\sigma$ with cluster) UV color reversal, outer-disk cooling to $4550\,\mathrm{K}$, and excess thermal X-rays.
- **Soria et al. (2026, `arXiv:2607.26137`):** Reported the 2018–2022 HST and Chandra decline of HLX-1 and qualitatively argued against an expanding viscous disk while favoring a single TDE with disk instabilities. **What is new here:** We perform the first direct quantitative evaluation of `2609.38694`'s stacked relativistic `FitTeD` disk against Soria+26's five HST epochs and 2022 Chandra data, clarifying that a cooling spreading disk *does* shrink its $T > 10^4\,\mathrm{K}$ photosphere ($3.09 \to 1.03 \times 10^{13}\,\mathrm{cm}$) while establishing the sharp $2.51\times$ F140LP deficit and extinction-independent $3.74\sigma\text{--}4.08\sigma$ UV bluing contradiction.
- **Kaaret, Feng & Roberts (2017, `arXiv:1703.10728`), Greene, Strader & Ho (2020, `arXiv:1911.09678`), and Guolo (2026, `arXiv:2602.12970`):** Reviewed ULXs, IMBHs, and off-nuclear TDE demographics separately, leaving open whether HLX-1, M82 X-1, or recent 2024–2026 candidates satisfy PC-002297's joint companion-feeding and non-nuclear formation requirements. **What is new here:** We unify all 12 off-nuclear X-ray, dynamical, and GW IMBH candidates through December 2026 into a single quantitative C1–C4 audit (establishing `0/12`), couple NR GW-recoil survival chains (`1605.01067`) with Kroupa IMF + Martinez+26 scouring (`2602.23431`) and Vink (2018) / Rantala+26 VMS wind ceilings (`2601.07917`) to prove why both solar-$Z$ MGG-11 ($\le 258\,M_\odot$ VMS) and all $\ge 10^4\,M_\odot$ stripped-nucleus IMBHs ($2.8\text{--}15.2\times$ above the $6000\,M_\odot$ low-$Z$ ceiling) fail C4, and delineate the self-consistent $[500, 6000]\,M_\odot$ PC-002297 discovery window.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-047 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
