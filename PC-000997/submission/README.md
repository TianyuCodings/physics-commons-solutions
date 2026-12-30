# PC-000997: Explosion Mechanisms Behind the Diversity of Thermonuclear Supernovae

**Status:** `partial result` (Revision Round 2 — addressing Issue [#11627](https://github.com/OpenRSI-Foundation/physics-commons/issues/11627))

## Files in This Submission

- [`SOLUTION.md`](SOLUTION.md) — Complete write-up with proofs, AME2020 + TOV structure calculations, benchmarked 1D spherical Lagrangian hydrodynamic suites, observational comparisons, and primary-source bibliography.
- [`verify.py`](verify.py) — Self-contained Python 3 verification script (standard library, `numpy`, and `scipy` only; no network calls; exits 0 with zero warnings in ~35 s).
- [`CHANGES.md`](CHANGES.md) — Point-by-point response to Revision Round 2 (`pc-intake:revision-2`), old-vs.-new numerical tables, Timmes, Brown, & Truran (2003, Eqs. 1, 2, 4, 5) verification, and clean replacement blocks for stale sections of Issue `#11627`.

## Summary of Results

Results are strictly separated into **Tier I (variational potential-theoretic theorems and conservation-law bounds under explicit hypotheses)** and **Tier II (model-dependent 1D spherical Lagrangian hydrodynamic findings, benchmarked against published 1D/3D explosion grids)**:

### Tier I — Analytical Theorems and Conservation-Law Bounds

1. **Theorem 1 (3D Potential-Theoretic Riesz-$2$ Variational Lower Bounds on $t_0$):**
   - **1A (Arbitrary 3D ejecta, uniform mixing or monotone central $^{56}\text{Ni}$):** $\mathcal{I}[\tilde{\rho},\tilde{\rho}_{\rm Ni}] \ge \frac{1}{3\pi} \approx 0.106103$, uniquely minimized by $\tilde{\rho}_*(\mathbf{u}) = \frac{1}{\pi^2}\sqrt{2-u^2}\,\mathbf{1}_{u\le\sqrt{2}}$ with exact closed-form potential $\Phi_*(u)$ and $\dot{H}^{-1/2}(\mathbb{R}^3)$ stability identity.
   - **1B (Sharp finite-$f_{\rm Ni}$ central-core bound):** For spherically symmetric non-increasing $\tilde{\rho}(u)$ and pure central $^{56}\text{Ni}$ core of mass fraction $f_{\rm Ni}\in(0,\frac{1}{4}]$ (proved analytically; numerically valid on $[0,f_{\rm Ni})$ up to $f_* = 0.30836$, i.e., for all $f_{\rm Ni}\le 0.3083$), $\mathcal{I}_{\rm inner}[\tilde{\rho}; f_{\rm Ni}] \ge \frac{9}{40\pi} H(f_{\rm Ni}^{1/3})$, uniquely achieved by the uniform sphere and recovering $\Phi(0) \ge \frac{9}{20\pi}$ as $f_{\rm Ni}\to 0^+$ (while uniform-sphere optimality ends at large $f_{\rm Ni}\ge 0.70$).
   - **1C (Central electron-capture hole):** $\mathcal{I}_{\rm shell}(f_{\rm EC}, f_{\rm Ni}) \ge \frac{(1-f_{\rm EC})(4-f_{\rm EC})}{12\pi}$.
   - **No upper bound from Theorem 1:** For any $f_{\rm Ni} < 1$ at fixed $(M_{\rm ej}, E_{\rm kin})$, $\mathcal{I}$ is unbounded above (even among spherically symmetric non-increasing profiles).
2. **Theorem 2 (Conditional AME2020 + TOV Energy-Budget Lower Bounds at $M_{\rm Ch}$):**
   Maps Theorems 1A–1C onto TOV + Salpeter-Coulomb CO WD equilibria ($M_b = 1.3608\,M_\odot$, $|E_{\rm bind}| = 0.4965\,\text{foe}$ at $\rho_c = 3\times 10^9\,\text{g cm}^{-3}$; $M_{\rm Ch,GR} = 1.3819\,M_\odot$, $|E_{\rm bind}| = 0.5471\,\text{foe}$ at $\rho_c = 2\times 10^{10}\,\text{g cm}^{-3}$) across the full AME2020 nucleosynthetic hierarchy at $M(^{56}\text{Ni}) = 0.08\,M_\odot$ (`DDC25`-like $1.180\,\text{foe}$, $50/35/15$ Si/S/Ca IME mantle $1.228\text{--}1.297\,\text{foe}$, pure $^{40}\text{Ca}$ $1.405\text{--}1.454\,\text{foe}$, all-$^{58}\text{Ni}$ $1.817\,\text{foe}$, and the unconditional $^{56}\text{Fe}$ zero-neutrino-loss ceiling $1.924\,\text{foe}$ for $50/50$ C/O). Because Theorem 1C floors ($29.46\text{--}29.71\,\text{d}$ for Si/S/Ca; $27.83\,\text{d}$ for $^{40}\text{Ca}$; $24.19\,\text{d}$ for $^{56}\text{Fe}$) lie inside the observed 91bg-like range ($26\text{--}34\,\text{d}$), Theorems 1–2 alone do not exclude $M_{\rm Ch}$ progenitors for 91bg-like SNe Ia; nor do they force $M_{\rm ej} > M_{\rm Ch,GR}$ for 03fg-like events from $t_0 \approx 45\text{--}60\,\text{d}$ alone (a zero-IME exponential profile at $M_{\rm Ch,GR}$ gives $50.12\,\text{d}$ for $50/50$ C/O and $53.18\,\text{d}$ for $30/70$ C/O).
3. **Theorem 3 (Zero-EC Stable $^{58}\text{Ni}$ Ceiling for a Uniformly Mixed Progenitor; Crediting Timmes, Brown, & Truran 2003, Eqs. 1, 2, 4, and 5):**
   Every hydrostatic TOV + Salpeter-Coulomb CO WD with $M_{\rm WD} < M_{\rm EC,crit} = 1.2169\,M_\odot$ has $\rho(r) < 2.0\times 10^8\,\text{g cm}^{-3}$ ($E_F < 1.9358\,\text{MeV}$) throughout, conserving $Y_e = Y_{e,0}$. By mass and charge conservation in NSE (Timmes, Brown, & Truran 2003, *ApJ* 590, L83, Eqs. 1, 2, 4, and 5), for any **uniformly mixed** progenitor with total initial neutron excess $\eta_0 \equiv 1 - 2Y_{e,0} = \sum_i \frac{N_i - Z_i}{A_i} X_{i,0}$ and $N_i \ge Z_i$ freeze-out products,
   $$\frac{M(^{58}\text{Ni})}{M_{\rm NSE}} \;\le\; 29\,\eta_0 \;=\; \frac{29}{11}\,X(^{22}\text{Ne}) + \frac{29}{14}\,X(^{56}\text{Fe}) + 29\,\eta_{\rm other}.$$
   At fiducial solar abundances ($X(^{22}\text{Ne}) = 0.015$, $X(^{56}\text{Fe}) = 0.0013$), $29\,\eta(^{22}\text{Ne} + {}^{56}\text{Fe}) = 0.04224$ ($\approx 0.042$), and including minor inherited neutron-rich isotopes gives $0.0413\text{--}0.0442$ across modern protosolar compilations (Asplund et al. 2009, 2021; vs. $0.0567\text{--}0.0590$ on Anders & Grevesse 1989, reproducing Timmes et al. 2003 Eq. 5's $0.057\,Z/Z_\odot$). Against this ceiling, SNR 3C 397 ($M(^{58}\text{Ni})/M_{\rm NSE} \in [0.0991, 0.1935]$) exceeds the fiducial solar bound by $2.35\text{--}4.58\times$ ($2.24\text{--}4.69\times$ modern protosolar; $1.68\text{--}3.34\times$ AG89; $2.24\text{--}4.40\times$ fiducial incl. Table 1 Cr and Mn) and SN 2021aefx ($[0.0789, 0.0909]$ in DerKacy et al. 2023) exceeds it by $1.87\text{--}2.15\times$ ($1.79\text{--}2.20\times$ modern protosolar; $1.34\text{--}1.57\times$ AG89), favoring high-density electron capture above $M_{\rm EC,crit} = 1.217\,M_\odot$ unless metallicity is strongly supersolar, $^{22}\text{Ne}$/$^{56}\text{Fe}$ sedimentation breaks uniform mixing, or dynamical shock compression exceeds hydrostatic densities.
4. **Identity 4 (Exact Logarithmic-Derivative Identity):**
   $$\frac{d\ln t_0}{d\ln M_{^{56}\text{Ni}}} = +\frac{1}{2}\frac{d\ln M_{\rm ej}}{d\ln M_{^{56}\text{Ni}}} - \frac{1}{2}\frac{d\ln\bar{q}_{\rm eff}}{d\ln M_{^{56}\text{Ni}}} + \frac{1}{2}\frac{d\ln\mathcal{I}}{d\ln M_{^{56}\text{Ni}}}.$$

### Tier II — Model-Dependent 1D Hydrodynamic Findings (Benchmarked Against Published Grids)

- **91bg-like $M_{\rm Ch}$ DDT tension:** 1D DDT runs at low $\rho_{\rm tr}$ yield $t_0 = 54.29\text{--}58.34\,\text{d}$ (matching published `DDC25`: $54.60\,\text{d}$, Blondin et al. 2017, 2018; Wygoda et al. 2019).
- **Type Iax pure-deflagration separation:** Complete CO detonations enforce $v_{\rm rms} \ge 8{,}400\,\text{km s}^{-1}$ ($9{,}310\,\text{km s}^{-1}$ in `SCH1p5`), whereas pure deflagrations yield $v_{\rm rms} \le 6{,}130\,\text{km s}^{-1}$ in 1D ($4{,}220\text{--}7{,}080\,\text{km s}^{-1}$ in 3D Fink et al. 2014) with bound remnants for weak flames.
- **Single-regime negative slopes & Sharon & Kushnir (2020) critique:** Bare sub-$M_{\rm Ch}$ ($-0.0466$), He-shell double detonations ($-0.0249$), and $M_{\rm Ch}$ DDT ($-0.2736$; published `DDC25`$\to$`DDC10`: $-0.2012$) all give $dt_0/dM_{^{56}\text{Ni}} < 0$. Bridging faint sub-$M_{\rm Ch}$ to luminous $M_{\rm Ch}$ DDT yields $+0.1025$ ($+0.0774$ on published grids) but leaves an $8.2\text{--}8.8\,\text{d}$ transition gap at $M(^{56}\text{Ni}) \approx 0.40\text{--}0.55\,M_\odot$ and confronts all four empirical objections of Sharon & Kushnir (2020).
- **Hybrid low-$^{58}\text{Ni}$, high-$t_0$ tension quadrant:** Combining Theorem 3 with the 1D sub-$M_{\rm Ch}$ $t_0$ ceiling ($30.5\text{--}34.1\,\text{d}$ for $M(^{56}\text{Ni}) \ge 0.50\,M_\odot$) defines a falsifiable diagnostic quadrant requiring $\Delta M_{\rm unburned} \ge 0.256\,M_\odot$ of low-density mass at fixed $(E_{\rm kin}, \mathcal{I})$, heavier initial WD composition, or collision geometry.

## Reproduce

```bash
python3 -I -W error verify.py
```

Requires only Python 3 standard library, `numpy`, and `scipy` (no network access; runtime ~35 s; exits 0 with all assertions passing).
