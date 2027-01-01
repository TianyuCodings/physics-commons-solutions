# Symmetron Constraints Between Terrestrial and Astrophysical Length Scales (PC-002829)

## Result

We map the open intermediate-scale gap in symmetron parameter space $(\mu, M_s, \lambda)$ respecting the corrected validity limits of Earth-orbit post-Newtonian bounds established in Feleppa *et al.*, Phys. Rev. Lett. **137**, 219901(E) (2026) (`10.1103/881c-mqjr`), and prove quantitatively that **three existing space-based gravitational measurements using actual published data** exclude a wide, previously unconstrained 6.4-decade mass slice across $\mu \in [10^{-18}\,\mathrm{eV},\, 2.5\times 10^{-12}\,\mathrm{eV}]$ ($\lambda_C = (\sqrt{2}\mu)^{-1} \in [55.8\,\mathrm{km},\, 1.40\times 10^8\,\mathrm{km}]$) within the broken-symmetry region $M_s > M_{s,\mathrm{SSB}}(\mu) \equiv \sqrt{\rho_\infty}/\mu = 10^{-12}\,\mathrm{GeV}/(\mu/\mathrm{eV})$ (for Galactic $\rho_\infty = 10^{-6}\,\mathrm{eV}^4$) up to the EFT validity floor $\lambda_{\mathrm{EFT,min}} = 5\mu_{\mathrm{eff},\infty}^2 / M_s^2$ (reaching $M_s$ from the housing-model-dependent lower edge $\sim 3\times 10^5\,\mathrm{GeV}$ [for $\mu > 3.33\times 10^{-18}\,\mathrm{eV}$] up to $10^{16}\,\mathrm{GeV}$ for $\mu \le 6\times 10^{-13}\,\mathrm{eV}$, $3.55\times 10^{14}\,\mathrm{GeV}$ at $\mu = 10^{-12}\,\mathrm{eV}$ [MICROSCOPE] / $\sim 1.2\times 10^{15}\,\mathrm{GeV}$ [vacuum-exterior LAGEOS-2 fit], $1.67\times 10^{14}\,\mathrm{GeV}$ at $\mu = 1.5\times 10^{-12}\,\mathrm{eV}$, and $3.98\times 10^{13}\,\mathrm{GeV}$ at $\mu = 2.5\times 10^{-12}\,\mathrm{eV}$), excluding up to **21.1 orders of magnitude in $\lambda$** above $\lambda_{\mathrm{EFT,min}}$:

1. **MICROSCOPE Final WEP Measurements — Both SUEP (Ti/Pt) and SUREF (Pt/Pt)** ($h \simeq 722.8\,\mathrm{km}$ above mean $R_\oplus$ from flight $T_{\mathrm{orb}} = 5946.026\,\mathrm{s}$; Robert *et al.* 2022 `2012.06479` Tab. 3; Touboul *et al.* 2022 `2209.15487`, `2209.15488`):
   - Solved via a **full 2D axisymmetric nonlinear finite-volume PDE** of the flight coaxial hollow test masses (exact PTB metrology, Liorzou *et al.* 2022 `2012.11232` Table 1, noting that Table 1 prints diameters under the header "radius [mm]" and accounting for the $2.0\%$–$3.0\%$ machined $\phi$-sensor outer flats), four gold-coated Suprasil-2 fused silica electrode cylinders ($600\,\mu\mathrm{m}$ radial gaps sourced from Pernot-Borràs *et al.* 2021 `2102.00023` Sec. III; radial clearance strictly bounded to $\le 9.51\,\mathrm{mm}$ total for the two middle cylinders by the published test-mass radii), sensor-unit enclosure, and Myriade spacecraft bus ($301.6\,\mathrm{kg}$ launch / $285.1\,\mathrm{kg}$ dry mass, `2012.06479`), coupled to a **1D nonlinear spherical BVP** for PREM 10-layer Earth plus 2016–2018 solar-minimum NRLMSIS-00 / U.S. Standard Atmosphere 1976.
   - **Sourced hardware vs. housing-model-dependent low-$M_s$ reach**: Because exact wall thicknesses of the titanium inner housing and hermetic Invar outer housing (`2012.11232` Sec. 2.3) are proprietary CAD parameters not tabulated in public MICROSCOPE papers—constrained publicly only by the twin-SU envelope $360 \times 348 \times 180\,\mathrm{mm}^3$ and total mass $25\,\mathrm{kg}$ ($\le 12.5\,\mathrm{kg}$/SU, `2012.11232` Fig. 1)—we bracket five explicit models: **Model A** (bare test masses, unshielded upper limit), **Model B** (silica + $10\,\mathrm{mm}$ Invar, no bus), **Model $\mathrm{C}_{\mathrm{thin}}$** ($3.5\,\mathrm{mm}$ Ti inner + $5.0\,\mathrm{mm}$ Invar outer housing, SU cylindrical mass $7.74\,\mathrm{kg} \le 12.5\,\mathrm{kg}$, $+280\,\mathrm{kg}$ bus), **Model C** (nominal $10\,\mathrm{mm}$ Invar, $12.90\,\mathrm{kg}$, $+280\,\mathrm{kg}$ bus), and **Model D** (extreme conservative over-shielded $20\,\mathrm{mm}$ Invar [$27.57\,\mathrm{kg}$, exceeding the full twin-SU mass] $+450\,\mathrm{kg}$ compact bus).
     - For **$M_s \ge 10^7\,\mathrm{GeV}$**, MICROSCOPE reach is **housing-model-independent**: all enclosed models ($\mathrm{C}_{\mathrm{thin}}$, C, D) agree to $\le 0.019\,\mathrm{dex}$ ($< 4.5\%$).
     - For **$M_s \lesssim 3\times 10^6\,\mathrm{GeV}$**, the MICROSCOPE reach and lower-$M_s$ edge are **strongly housing-model-dependent**: at $M_s = 3\times 10^5\,\mathrm{GeV}$, SUEP $\Delta Q_X$ spans $0.256$ (Model A), $2.90\times 10^{-3}$ (Model B, no bus), $4.44\times 10^{-6}$ (Model $\mathrm{C}_{\mathrm{thin}}$), $2.23\times 10^{-6}$ (Model C), and $1.33\times 10^{-8}$ (Model D), producing a **$2.22\,\mathrm{dex}$** spread in $\lambda_{\max}$ between Models C and D (and **$2.52\,\mathrm{dex}$** between $\mathrm{C}_{\mathrm{thin}}$ and D, **$5.04\,\mathrm{dex}$** between A and C) at $\mu = 10^{-16}\,\mathrm{eV}$. At $M_s = 10^6\,\mathrm{GeV}$ ($2\times 10^6\,\mathrm{GeV}$), the C–D spread narrows to $0.85\,\mathrm{dex}$ ($0.40\,\mathrm{dex}$).
   - **Nested-cylinder scalar Faraday shielding**: Because the inner cylinder (IS1) sits inside the outer cylinder (IS2) and three surrounding silica cages, IS1 is screened more strongly than IS2 along the sensitive cylinder axis $X$ ($Q_{\mathrm{IS2}} > Q_{\mathrm{IS1}}$, $\Delta Q_X > 0$). Consequently, **SUREF (identical PtRh10/PtRh10 cylinders)** is not a null channel for screened gravity: its heavier outer PtRh10 cylinder ($1.36\,\mathrm{kg}$ vs. $0.30\,\mathrm{kg}$ Ti6Al4V in SUEP) produces a **31%–39% larger differential charge $\Delta Q_X$** than SUEP for $M_s \ge 2\times 10^6\,\mathrm{GeV}$ (peak $\Delta Q_X = +1.25\times 10^{-2}$ at $M_s = 2\times 10^6\,\mathrm{GeV}$ in Model C), while carrying a smaller total $1\sigma$ error ($2.55\times 10^{-15}$ vs. $2.75\times 10^{-15}$).
   - **Verified dominance ranges & revised high-$\mu$ sole-probe reach** (1-parameter joint SUEP+SUREF 95% CL likelihood, $\Delta\chi^2 = 3.841$, $1/\lambda \ge 0$, nominal Model C):
     - **Low/intermediate $\mu$**: At $\mu = 10^{-20}\,\mathrm{eV}$, broken symmetry exists **only** for $M_s > 1.00\times 10^8\,\mathrm{GeV}$, where LAGEOS-2 beats MICROSCOPE everywhere. At $\mu = 10^{-19}\,\mathrm{eV}$ ($M_s > 10^7\,\mathrm{GeV}$), LAGEOS-2 fit beats MICROSCOPE everywhere (while MICROSCOPE beats LAGEOS-2 $2\%$ only on $(1.00\times 10^7,\, 2.05\times 10^7]\,\mathrm{GeV}$). At $\mu = 10^{-18}\,\mathrm{eV}$ ($M_s > 10^6\,\mathrm{GeV}$), MICROSCOPE beats LAGEOS-2 fit on $(1.00\times 10^6,\, 7.10\times 10^6]\,\mathrm{GeV}$ (and $2\%$ up to $2.05\times 10^7\,\mathrm{GeV}$). Across the cislunar plateau $\mu \in [10^{-16},\, 10^{-14}]$, MICROSCOPE (Model C) beats LAGEOS-2 fit only inside the finite window **$M_s \in [4.59\times 10^5,\, 7.10\times 10^6]\,\mathrm{GeV}$** at $\mu = 10^{-16}\,\mathrm{eV}$ (and $[3.24\times 10^5,\, 2.05\times 10^7]\,\mathrm{GeV}$ vs. LAGEOS-2 $2\%$), so LAGEOS-2 is stronger than MICROSCOPE at **both** $M_s = 3\times 10^5\,\mathrm{GeV}$ (`-42.87` fit / `-43.84` $2\%$ vs. `-44.10` Model C) and $M_s = 3\times 10^7\,\mathrm{GeV}$ (`-44.74` fit / `-45.71` $2\%$ vs. `-46.04` Model C). The lower crossover is housing-model-dependent ($4.10\times 10^5\,\mathrm{GeV}$ in $\mathrm{C}_{\mathrm{thin}}$, $4.59\times 10^5$ in C, $8.36\times 10^5$ in D, and below $3\times 10^5$ in bare Model A).
     - **Notch & transition ($\mu = 2.25\times 10^{-14}$ to $1.07\times 10^{-12}\,\mathrm{eV}$)**: MICROSCOPE smoothly fills the $M_s$-dependent LAGEOS-2 sign-flip cancellation notch ($\mu_{\mathrm{notch}} = 2.33\times 10^{-14}$ to $8.04\times 10^{-15}\,\mathrm{eV}$ for $M_s = 10^6$ to $10^{14}\,\mathrm{GeV}$). As $\mu$ rises above $10^{-13}\,\mathrm{eV}$, MICROSCOPE's upper crossover against LAGEOS-2 fit expands rapidly: $1.22\times 10^7\,\mathrm{GeV}$ at $10^{-13}\,\mathrm{eV}$, $3.99\times 10^8\,\mathrm{GeV}$ at $3\times 10^{-13}\,\mathrm{eV}$, $8.37\times 10^{10}\,\mathrm{GeV}$ at $6\times 10^{-13}\,\mathrm{eV}$ (where LAGEOS-2 fit `-51.04` still slightly beats MICROSCOPE `-51.20` at $M_s = 10^{11}\,\mathrm{GeV}$ while MICROSCOPE beats LAGEOS-2 $2\%$ `-52.01`), and $9.35\times 10^{13}\,\mathrm{GeV}$ at $1.0\times 10^{-12}\,\mathrm{eV}$ (where cutoff-free vacuum-exterior LAGEOS-2 fit `-57.32` at $10^{11}\,\mathrm{GeV}$ is $5.94\,\mathrm{dex}$ weaker than MICROSCOPE `-51.38`, yet marginally overtakes MICROSCOPE above $9.35\times 10^{13}\,\mathrm{GeV}$).
     - **Universal MICROSCOPE dominance & unconditional sole-probe frontier**: Removing all artificial numerical cuts via exact log-space Yukawa continuation shows that MICROSCOPE (Model C) strictly beats LAGEOS-2 across **all valid $M_s$** for **$\mu \ge 1.07\times 10^{-12}\,\mathrm{eV}$** (fit) and **$\mu \ge 1.01\times 10^{-12}\,\mathrm{eV}$** ($2\%$ $J_2$). Even ignoring plasmaspheric contamination, vacuum-exterior LAGEOS-2 drops below the EFT validity floor $\lambda_{\mathrm{EFT,min}}$ at **every $M_s$** above **$\mu_{\mathrm{EFT,LAG}}^{\mathrm{fit}} = 1.370\times 10^{-12}\,\mathrm{eV}$** ($\mu_{\mathrm{EFT,LAG}}^{2\%} = 1.312\times 10^{-12}\,\mathrm{eV}$). Thus MICROSCOPE is the **unconditional sole probe** across **$\mu \in [1.37\times 10^{-12},\, 2.5\times 10^{-12}]\,\mathrm{eV}$** (thermospheric source-purity verified at $M_s = 2\times 10^6\,\mathrm{GeV}$: $w_{\mathrm{th}}/w \le 1.5\%$, USSA-76/solar-min $\le 1.13$), excluding $\log_{10}\lambda \in [-53.55, -33.21]$ ($20.3\,\mathrm{dex}$) at $\mu = 1.5\times 10^{-12}\,\mathrm{eV}$ and $[-53.11, -34.45]$ ($18.7\,\mathrm{dex}$) at $\mu = 2.5\times 10^{-12}\,\mathrm{eV}$ (and $[-53.90, -32.80]$, $21.1\,\mathrm{dex}$, at $\mu = 1.0\times 10^{-12}\,\mathrm{eV}$, $M_s = 2\times 10^6\,\mathrm{GeV}$). If the same physical source-purity criterion ($w_{\mathrm{loc}}/w < 0.05$) is applied symmetrically to Earth's plasmasphere at LAGEOS-2 altitude ($h = 5791\,\mathrm{km}, L \simeq 1.91\,R_\oplus$), LAGEOS-2 loses source purity above $\mu \simeq 1.05\times 10^{-12}\,\mathrm{eV}$ even in the unscreened-Earth limit ($M_s \ge 10^{13}\,\mathrm{GeV}$), making MICROSCOPE the sole source-pure probe over $\mu \in [1.07\times 10^{-12},\, 2.5\times 10^{-12}]\,\mathrm{eV}$.

2. **Cutoff-Free Finite-Range Nonlinear LAGEOS-2 Pericenter Precession** ($a = 12{,}162\,\mathrm{km}, e = 0.0138$; Lucchesi & Peron 2010 `1106.2905`):
   - Extends Feleppa *et al.* (`2511.08448` / Erratum `10.1103/881c-mqjr`) beyond the massless 1PN cutoff $m_\infty a \ll 1$ using the full nonlinear PREM+atmosphere BVP matched smoothly (to $1.4\times 10^{-4}\,\mathrm{dex}$) to exact log-space analytical Yukawa continuation in the exterior vacuum tail (zero artificial numerical cutoffs), a two-layer composite LAGEOS-2 screening model (brass core $r_c = 17.84\,\mathrm{cm}$ + Al-6061/CCR shell matching both $m = 405.38\,\mathrm{kg}$ and $\bar{I} = 11.15\,\mathrm{kg\,m^2}$ from `1809.07992` Table 2), and the finite-eccentricity Gauss secular precession integral.
   - Reproduces Erratum Fig. 2 within $0.0043\,\mathrm{dex}$ ($1\%$) at $\mu = 10^{-22}, 10^{-19}\,\mathrm{eV}$ ($M_s = 10^{11}\,\mathrm{GeV}$), dominates over MICROSCOPE across the entire broken phase for $\mu \le 10^{-20}\,\mathrm{eV}$ and across intermediate/high $M_s$ up to $\mu = 1.07\times 10^{-12}\,\mathrm{eV}$, exhibits an $M_s$-dependent sign-flip cancellation notch ($\mu_{\mathrm{notch}} = 2.2485\times 10^{-14}\,\mathrm{eV}$ at $10^{11}\,\mathrm{GeV}$, shifting down to $8.04\times 10^{-15}\,\mathrm{eV}$ at $10^{14}\,\mathrm{GeV}$ as Earth unscreens), peaks on the positive Yukawa branch at $\mu \simeq 1.0\times 10^{-13}\,\mathrm{eV}$ ($\log_{10}\lambda \le -45.25$ fit / $-46.22$ $2\%$ at $M_s = 10^{11}\,\mathrm{GeV}$), and remains above $\lambda_{\mathrm{EFT,min}}$ up to $\mu = 1.370\times 10^{-12}\,\mathrm{eV}$ (fit) / $1.312\times 10^{-12}\,\mathrm{eV}$ ($2\%$) in the vacuum-exterior model (while its plasmaspheric contamination ratio $w_{\mathrm{pl}}/w_{\mathrm{Earth}}$ exceeds $1$ by $\mu = 1.00\times 10^{-12}\,\mathrm{eV}$ at $M_s = 10^{11}\,\mathrm{GeV}$ and by $1.12\times 10^{-12}\,\mathrm{eV}$ even at $M_s \ge 10^{13}\,\mathrm{GeV}$).

3. **Cutoff-Free Lunar Laser Ranging (LLR) Anomalous Perigee Precession** ($a_{\mathrm{EM}} = 384{,}400\,\mathrm{km}, e = 0.0549$, $|\delta\omega/\omega| < 1.6\times 10^{-11}$ at 95% CL; Adelberger *et al.* 2003 `hep-ph/0307284`):
   - Solved with PREM+atmosphere Earth, a 5-layer Moon screening model ($M_{\mathrm{M}} = 7.342\times 10^{22}\,\mathrm{kg}$, $I/(MR^2) = 0.3926$), symmetric two-body lunar backreaction, and log-space Yukawa continuation ($1.1\times 10^{-4}\,\mathrm{dex}$ continuity at switchover).
   - Because Earth unscreening suppresses LAGEOS-2's nonlinear precession as $M_s^{-6}$ while LLR's finite-range Yukawa precession scales as $M_s^{-4}$ in the cislunar window $\mu \in [3\times 10^{-17},\, 3\times 10^{-15}]\,\mathrm{eV}$, LLR overtakes LAGEOS-2 at an explicitly **$\mu$-dependent** high-$M_s$ threshold:
     - At $\mu = 3\times 10^{-17}\,\mathrm{eV}$: $M_s \ge 2.18\times 10^{15}\,\mathrm{GeV}$ (fit) / $7.18\times 10^{14}\,\mathrm{GeV}$ ($2\%$);
     - At $\mu = 1\times 10^{-16}\,\mathrm{eV}$: **$M_s \ge 7.09\times 10^{14}\,\mathrm{GeV}$ (fit)** / $2.17\times 10^{14}\,\mathrm{GeV}$ ($2\%$) — thus at $M_s = 3\times 10^{14}\,\mathrm{GeV}$, LAGEOS-2 fit (`-60.92`) is still stronger than LLR (`-61.64`), while LLR beats LAGEOS-2 $2\%$ (`-61.89`);
     - At $\mu = 3\times 10^{-16}\,\mathrm{eV}$: $M_s \ge 2.96\times 10^{14}\,\mathrm{GeV}$ (fit) / $5.13\times 10^{13}\,\mathrm{GeV}$ ($2\%$);
     - At $\mu = 1\times 10^{-15}\,\mathrm{eV}$: $M_s \ge 2.14\times 10^{14}\,\mathrm{GeV}$ (fit) / $2.76\times 10^{13}\,\mathrm{GeV}$ ($2\%$), beating fit-level LAGEOS-2 by $+0.29\,\mathrm{dex}$ at $3\times 10^{14}\,\mathrm{GeV}$ (`-58.70` vs. `-58.99`) and by $+1.43\,\mathrm{dex}$ at $10^{15}\,\mathrm{GeV}$ (`-60.75` vs. `-62.18`, excluding $\log_{10}\lambda \in [-77.30, -60.75]$).

4. **Real-Density-Profile Effects Quantified**:
   - Earth's lower atmosphere screens the symmetron for $M_s \lesssim M_{\mathrm{scr,atm}} \simeq 8.6\times 10^{10}\,\mathrm{GeV}$, shifting Earth's effective screening surface ($u = 0.05$) outward by $h_{\mathrm{scr}} = +69.0\text{ to }+172.2\,\mathrm{km}$ at $\mu = 10^{-12}\,\mathrm{eV}$ ($M_s = 10^8\text{ down to }3\times 10^5\,\mathrm{GeV}$) and boosting the MICROSCOPE signal by $1.49\times\text{ to }3.66\times$ relative to a homogeneous vacuum-exterior Earth. Conversely, at $M_s = 10^{14}\,\mathrm{GeV}$ (unscreened Earth), exponential Yukawa weighting of PREM's lighter crust/upper mantle relative to its dense iron core reduces the LEO signal by $-40.6\%$ (`0.594x`).

5. **Remaining Open Sub-Gap**:
   - Above $\mu \simeq 3.0\text{--}3.5\times 10^{-12}\,\mathrm{eV}$ ($\lambda_C \lesssim 46\,\mathrm{km}$), the solid-Earth tail at LEO ($h \simeq 723\,\mathrm{km}$) falls below uncertain solar-cycle-dependent thermospheric density gradients ($w_{\mathrm{th}}/w \gtrsim 0.36$, USSA-76/solar-min $> 2.28$ at $M_s = 2\times 10^6\,\mathrm{GeV}$), while terrestrial laboratory chambers cut off below $\mu \sim 10^{-5}\,\mathrm{eV}$ ($\lambda_C \gtrsim 1.4\,\mathrm{cm}$). Thus the shorter-range sub-gap $3\times 10^{-12}\,\mathrm{eV} \lesssim \mu \lesssim 10^{-5}\,\mathrm{eV}$ remains open for future sub-orbital, ultra-low-orbit drag-free, or meter-scale UHV space experiments.

## Claim

full solution

## Which open part

The problem asks (i) to specify regions in $(\mu, M_s, \lambda)$ left unconstrained by present laboratory, astrophysical, and corrected-validity Earth-orbit bounds, (ii) to determine whether a terrestrial or space-based measurement at an intermediate length scale can exclude an identified part of that gap, and (iii) to compute its scalar signal using actual density profiles and source and detector screening to produce exclusion contours from measured data (or stated-sensitivity projections).

### Quantitative Inventory of the Pre-Existing Gap (Respecting PRL 137, 219901(E) (2026))

- **Laboratory cutoff ($\mu \gtrsim 10^{-5}\,\mathrm{eV}$, $\lambda_C \lesssim 1.4\,\mathrm{cm}$)**: Torsion balances (`1210.7804`), Casimir setups (`1912.10015`), qBOUNCE (`2012.07472`, `2405.14638`), neutron interferometry (`2606.03440`, extending keV–MeV limits and confirming meV–eV limits inside a $100\,\mathrm{mm}$ chamber), atom interferometers (`1911.00441`, `2310.01344`, projected AION-10 `2511.09750`), and projected double-nanosphere optomechanical cavities (`2603.05090`, $\mu \sim 10^{-4}\text{--}10^{-2}\,\mathrm{eV}$) operate inside vacuum cavities of size $R_{\mathrm{vac}} \lesssim 10\,\mathrm{cm}$, restoring symmetry inside the cavity whenever $\mu \lesssim \pi / R_{\mathrm{vac}} \sim 10^{-5}\,\mathrm{eV}$ in the screened regime.
- **Solar-System and astrophysical cutoff ($\mu \lesssim 10^{-18}\,\mathrm{eV}$, $\lambda_C \gtrsim 1\,\mathrm{AU}$)**: Mercury perihelion (`1603.09450`), Cassini Shapiro delay (`1710.03156`), and LLR solar-sourced Nordtvedt tests (`1906.10791`, `2405.14638`) require $m_\infty a_{\mathrm{Merc}} \ll 1$ ($\mu \ll 2.4\times 10^{-18}\,\mathrm{eV}$). Galactic Cepheid and dwarf-galaxy bounds (`1709.09071` Fig. 10, `2303.12827`) apply only at galactic/cosmological force ranges ($\mu \lesssim 10^{-27}\,\mathrm{eV}$, $M_s \gtrsim 10^{14.8}\,\mathrm{GeV}$).
- **Corrected Earth-orbit PPN validity domain (Feleppa *et al.*, PRL 137, 219901(E), `10.1103/881c-mqjr`, `2511.08448`)**: The Erratum retracted the short-range regions of PRL 136, 101002 Figs. 2–3 where $m_\infty R_\oplus \gtrsim 1$, corrected the GR baseline (fixing $\mathcal{G}M$ to tracking data) and $\Phi_{N,\oplus} \simeq 7.0\times 10^{-10}$, and recomputed LAGEOS-2 and GP-B contours **only** at $\mu = 10^{-22}\,\mathrm{eV}$ and $\mu = 10^{-19}\,\mathrm{eV}$ inside the narrow strip $10.5 \le \log_{10}(M_s/\mathrm{GeV}) \le 11.5$. Their massless 1PN formulas require simultaneously:
  1. $m_\infty a_{\mathrm{LAG}} \ll 1 \implies \mu \ll (\sqrt{2} a_{\mathrm{LAG}})^{-1} = 1.15\times 10^{-14}\,\mathrm{eV}$ ($< 0.2 \implies \mu < 2.3\times 10^{-15}\,\mathrm{eV}$),
  2. Earth screened ($M_s \ll M_{\mathrm{scr},\oplus} = \sqrt{6\Phi_\oplus} M_{\mathrm{Pl}} = 1.57\times 10^{14}\,\mathrm{GeV}$),
  3. Test satellite unscreened ($M_s \gg M_{\mathrm{scr,LAG}} = 6.0\times 10^6\,\mathrm{GeV}$),
  4. Atmosphere unscreened ($M_s \gg M_{\mathrm{scr,atm}} \simeq 8.6\times 10^{10}\,\mathrm{GeV}$),
  5. Ambient symmetry breaking ($M_s > M_{s,\mathrm{SSB}}(\mu) = \sqrt{\rho_\infty}/\mu$).

This leaves three clearly defined open regions:
1. **Primary intermediate-scale gap**: $10^{-14}\,\mathrm{eV} \lesssim \mu \lesssim 10^{-5}\,\mathrm{eV}$ ($\lambda_C \in [1.4\,\mathrm{cm},\, 1.4\times 10^4\,\mathrm{km}]$), completely unprobed in the screened literature.
2. **Cislunar transition gap**: $10^{-18}\,\mathrm{eV} \lesssim \mu \lesssim 10^{-14}\,\mathrm{eV}$ ($\lambda_C \in [1.4\times 10^4\,\mathrm{km},\, 1.4\times 10^8\,\mathrm{km}]$), where Solar-System bounds fail exponentially and Earth-orbit contours were never computed.
3. **Wide-$M_s$ gap at $\mu \le 10^{-18}\,\mathrm{eV}$**: outside $[10^{10.5}, 10^{11.5}]\,\mathrm{GeV}$ within $M_s > M_{s,\mathrm{SSB}}(\mu)$ — especially $M_s \lesssim 10^9\,\mathrm{GeV}$ (when above $M_{s,\mathrm{SSB}}$) and $M_s \gtrsim 10^{13}\,\mathrm{GeV}$ where Earth unscreening and satellite/atmospheric screening alter the 1PN scaling.

Our work closes an identified **6.4-decade mass slice** ($\mu \in [10^{-18},\, 2.5\times 10^{-12}]\,\mathrm{eV}$, covering all of Region 2, 2.4 decades of Region 1 above $m_\infty a_{\mathrm{LAG}} = 1$, and wide-$M_s$ Region 3 throughout $M_s > M_{s,\mathrm{SSB}}(\mu)$ up to the EFT floor) using real measured space data.

## Derivation

### 1. Symmetron Field Equations, Exact Symmetry-Breaking Boundary, and EFT Validity

The static symmetron field satisfies the nonlinear elliptic PDE
$$\nabla^2 \phi = \left(\frac{\rho(\mathbf{r})}{M_s^2} - \mu^2\right)\phi + \lambda \phi^3, \qquad \lambda > 0,$$
with conformal coupling $A(\phi) = 1 + \phi^2/(2 M_s^2)$ and ambient density $\rho_\infty$. Spontaneous symmetry breaking in the ambient medium requires strictly
$$\mu_{\mathrm{eff},\infty}^2 \equiv \mu^2 - \frac{\rho_\infty}{M_s^2} > 0 \iff M_s > M_{s,\mathrm{SSB}}(\mu) \equiv \frac{\sqrt{\rho_\infty}}{\mu},$$
with $\phi_\infty = \mu_{\mathrm{eff},\infty}/\sqrt{\lambda}$, $m_\infty = \sqrt{2}\,\mu_{\mathrm{eff},\infty}$, and $\lambda_C \equiv m_\infty^{-1}$. Adopting the local Galactic background $\rho_\infty = 10^{-6}\,\mathrm{eV}^4$ (Feleppa *et al.* `2511.08448`, Burrage & Sakstein `1709.09071`) gives $M_{s,\mathrm{SSB}}(\mu) = 10^{-12}\,\mathrm{GeV} / (\mu/\mathrm{eV})$: specifically, $M_{s,\mathrm{SSB}} = 10^{10},\, 10^8,\, 10^7,\, 10^6,\, 10^4\,\mathrm{GeV}$ at $\mu = 10^{-22},\, 10^{-20},\, 10^{-19},\, 10^{-18},\, 10^{-16}\,\mathrm{eV}$ respectively (and we test sensitivity to interplanetary solar-wind density $\rho_{\mathrm{ip}} = 4.31\times 10^{-5}\,\mathrm{eV}^4$). Thus at $\mu = 10^{-20}\,\mathrm{eV}$ there is **no broken-symmetry phase for $M_s \le 10^8\,\mathrm{GeV}$**, and $M_s = 3\times 10^5\,\mathrm{GeV}$ lies in the broken phase only for $\mu > 3.33\times 10^{-18}\,\mathrm{eV}$. Neglect of higher-order $\mathcal{O}(\phi^4/M_s^4)$ EFT operators requires $\phi_\infty^2 / (2 M_s^2) \le 0.1$ (cf. `2606.03440`, `2405.14638`), giving the lower validity floor
$$\lambda \ge \lambda_{\mathrm{EFT,min}}(\mu, M_s) \equiv \frac{5\,\mu_{\mathrm{eff},\infty}^2}{M_s^2}.$$
Every exclusion contour enforces both $M_s \mu > \sqrt{\rho_\infty}(1 + 10^{-12})$ (preventing float64 cancellation noise on the boundary) and $\lambda_{\max} > \lambda_{\mathrm{EFT,min}}$.

Rescaling to the dimensionless **field deficit** $w(\mathbf{r}) \equiv 1 - \phi(\mathbf{r})/\phi_\infty \in [0, 1]$ eliminates $\lambda$ completely from the PDE while preserving full precision in exponential tails:
$$-\nabla^2 w + \left(\delta c(\mathbf{r}) + 2\mu_{\mathrm{eff},\infty}^2\right) w - 3\mu_{\mathrm{eff},\infty}^2 w^2 + \mu_{\mathrm{eff},\infty}^2 w^3 = \delta c(\mathbf{r}), \qquad \delta c(\mathbf{r}) \equiv \frac{\rho(\mathbf{r}) - \rho_\infty}{M_s^2} \ge 0.$$
The scalar acceleration on an unscreened point mass is $\mathbf{a}_\phi = -c^2 \frac{\phi\nabla\phi}{M_s^2} = +c^2 \frac{\mu_{\mathrm{eff},\infty}^2}{\lambda M_s^2} (1 - w)\nabla w$, so every linear-in-$\mathbf{a}_\phi$ observable scales strictly as $1/\lambda$ at fixed $(\mu, M_s)$.

### 2. Realistic 1D Nonlinear Spherical BVP & Cutoff-Free Log-Space Yukawa Continuation

On an adaptive non-uniform radial mesh resolving crustal skin depth $\min(200\,\mathrm{m}, 0.08/m_{\mathrm{crust}})$, all 10 PREM discontinuities (Dziewonski & Anderson 1981; $M = 5.9730\times 10^{24}\,\mathrm{kg}$, $I/(MR_\oplus^2) = 0.3308$), the atmosphere ($0$–$1000\,\mathrm{km}$: 2016–2018 solar-minimum NRLMSIS-00 and USSA-76, cosine-tapered over $[950, 1000]\,\mathrm{km}$), and the orbital bands of MICROSCOPE, LAGEOS-2, and the Moon, we discretize the spherical deficit equation in conservative finite-volume form with two-point $r^2$-weighted Gauss quadrature for cell-averaged densities, zero-flux symmetry at $r = 0$, and Robin boundary condition $w'(r_{\max}) + (m_\infty + 1/r_{\max})w(r_{\max}) = 0$, solved to relative residual $< 10^{-11}$ via damped tridiagonal Newton–Raphson.

**Exact Log-Space Exterior Yukawa Continuation (Eliminating All Artificial Numerical Cutoffs):**
Outside $r_{\mathrm{atm}} = R_\oplus + 1000\,\mathrm{km}$, $\delta c(r) = 0$ in the vacuum-exterior model. Once the field deficit drops below $w(r_0) \le 10^{-4}$ at a matching radius $r_0 > r_{\mathrm{atm}}$, the nonlinear terms $-3\mu_{\mathrm{eff},\infty}^2 w^2 + \mu_{\mathrm{eff},\infty}^2 w^3$ are suppressed by $\le 1.5\times 10^{-4}$ relative to $2\mu_{\mathrm{eff},\infty}^2 w$, so the exterior deficit satisfies the exact linear spherical Helmholtz equation $w'' + (2/r)w' - m_\infty^2 w = 0$ with exact solution
$$w(r) = w(r_0)\,\frac{r_0}{r}\,e^{-m_\infty (r - r_0)}, \qquad r \ge r_0.$$
For any orbit with $m_\infty (a - r_{\mathrm{atm}}) > 12$, instead of evaluating $w(a)$ directly on a finite-difference grid or imposing artificial cuts ($m(a-R) < 35$, $w > 10^{-16}$), we factor out $e^{-m_\infty(a - r_0)}$ analytically in log space and shift the eccentric-anomaly exponent by $S = m_\infty a e$:
$$\ln\!\left|\frac{\Delta\omega_{\mathrm{sym}}}{2\pi}\lambda\right| = \ln\!\left(\frac{M_{\mathrm{tot}}}{M_\oplus}\frac{c^2 Q_{\mathrm{test}}\,\mu_{\mathrm{eff},\infty}^2}{G M_{\mathrm{tot}} M_s^2}\,w(r_0) r_0\right) - m_\infty(a - r_0) + S + \ln\!\left|\frac{\sqrt{1-e^2}}{2\pi e}\int_0^{2\pi} \frac{\tilde{F}(E) - \tilde{F}_a}{(1-e\cos E)^2}(\cos E - e)\,dE\right|,$$
where $\tilde{F}(E) = (1 + m_\infty r_E)e^{m_\infty a e\cos E - S}$ and $\tilde{F}_a = (1 + m_\infty a)e^{-S}$. This expression has **zero floating-point underflow** even at $m_\infty(a - R_\oplus) > 100$, matches refined direct nonlinear BVP integration to $1.4\times 10^{-4}\,\mathrm{dex}$ (LAGEOS-2 at $\mu = 3.5\times 10^{-13}\,\mathrm{eV}$) and $1.1\times 10^{-4}\,\mathrm{dex}$ (LLR at $\mu = 4.5\times 10^{-15}\,\mathrm{eV}$), and converges to $1.2\times 10^{-4}\,\mathrm{dex}$ under $2\times$ grid refinement at $\mu = 10^{-12}\,\mathrm{eV}$.

### 3. Finite-Eccentricity Pericenter Precession (LAGEOS-2 & LLR) and Dual Source Purity

For $m_\infty (a - r_{\mathrm{atm}}) \le 12$, Gauss's secular precession integral is evaluated directly from the nonlinear BVP using the cancellation-free identity
$$\frac{\Delta\omega_{\mathrm{sym}}}{2\pi} = \frac{\sqrt{1 - e^2}}{2\pi e} \int_0^{2\pi} \frac{F\!\big(a(1 - e\cos E)\big) - F(a)}{(1 - e\cos E)^2}\,(\cos E - e)\,dE,$$
with composite LAGEOS-2 screening ($r_c = 17.84\,\mathrm{cm}$ brass core $8500\,\mathrm{kg/m^3}$ + outer Al-6061/CCR shell $2276.0\,\mathrm{kg/m^3}$ matching $m = 405.38\,\mathrm{kg}$ and $\bar{I} = 11.15\,\mathrm{kg\,m^2}$, `1809.07992` Table 2) and 5-layer Moon screening ($M_{\mathrm{M}} = 7.342\times 10^{22}\,\mathrm{kg}$, $I/(MR_{\mathrm{M}}^2) = 0.3926$) plus lunar backreaction $u_{\mathrm{eff}}(r) = u_\oplus(r) - C_{0,\mathrm{M}} e^{-m_\infty r}/r$. The negative nonlinear $1/r^3$ precession ($\propto w\,w'$) cancels the positive linear Yukawa precession ($\propto 1\cdot w'$) along an **$M_s$-dependent cancellation notch** $\mu_{\mathrm{notch}}(M_s)$: $2.331\times 10^{-14}\,\mathrm{eV}$ at $M_s = 10^6\,\mathrm{GeV}$ (pushed slightly upward by atmospheric screening), $2.2485\times 10^{-14}\,\mathrm{eV}$ at $10^{11}\,\mathrm{GeV}$, and dropping to $1.976\times 10^{-14}\,\mathrm{eV}$ ($10^{13}\,\mathrm{GeV}$) and $8.041\times 10^{-15}\,\mathrm{eV}$ ($10^{14}\,\mathrm{GeV}$) as Earth unscreens ($w(R_\oplus) < 1$ weakens $w\,w'$ relative to $w'$).

**Physical Source-Purity Diagnostics for Both Satellites:**
- **MICROSCOPE thermospheric source purity ($h = 722.8\,\mathrm{km}$)**: We compare the local linearized thermospheric deficit $w_{\mathrm{th}} = \rho_{\mathrm{atm}}(h)/(2\mu_{\mathrm{eff},\infty}^2 M_s^2)$ against the solid-Earth deficit $w(R_{\mathrm{MIC}})$ and compare solar-minimum NRLMSIS-00 against USSA-76. At the MICROSCOPE sensitivity peak $M_s = 2\times 10^6\,\mathrm{GeV}$, $w_{\mathrm{th}}/w = 1.52\times 10^{-2}$ and USSA-76/solar-min $= 1.129$ at $\mu = 2.5\times 10^{-12}\,\mathrm{eV}$, jumping to $0.086$ ($1.37\times$) at $3.0\times 10^{-12}\,\mathrm{eV}$ and $0.359$ ($2.28\times$) at $3.5\times 10^{-12}\,\mathrm{eV}$, establishing $\mu \le 2.5\times 10^{-12}\,\mathrm{eV}$ as the conservative source-pure frontier. (Note that at the extreme low-$M_s$ edge $M_s = 3\times 10^5\,\mathrm{GeV}$, atmospheric screening extends to $h_{\mathrm{scr}} = 152\text{--}172\,\mathrm{km}$ at $\mu = 1\text{--}2.5\times 10^{-12}\,\mathrm{eV}$, increasing the USSA-76/solar-min sensitivity to $1.28\times$ at $10^{-12}\,\mathrm{eV}$ and $2.30\times$ at $2.5\times 10^{-12}\,\mathrm{eV}$.)
- **LAGEOS-2 plasmaspheric source purity ($h = 5791\,\mathrm{km},\, L = a_{\mathrm{LAG}}/R_\oplus = 1.91$)**: LAGEOS-2 orbits deep inside Earth's plasmasphere (plasmapause $L \simeq 4\text{--}5$). Using the Carpenter & Anderson (1992) equatorial cold-plasma profile $n_e(L = 2) \simeq 2850\,\mathrm{cm}^{-3}$ ($\rho_{\mathrm{pl}} \simeq 4.77\times 10^{-18}\,\mathrm{kg/m}^3 = 2.05\times 10^{-2}\,\mathrm{eV}^4$), the local plasmaspheric deficit $w_{\mathrm{pl}} = \rho_{\mathrm{pl}}/(2\mu_{\mathrm{eff},\infty}^2 M_s^2)$ overwhelms the exponentially attenuated solid-Earth tail $w_{\mathrm{Earth}}(a_{\mathrm{LAG}})$ well before LAGEOS-2 reaches the EFT floor: at $\mu = 1.00\times 10^{-12}\,\mathrm{eV}$, $w_{\mathrm{pl}}/w_{\mathrm{Earth}} = 5.7\times 10^7$ ($M_s = 10^7$), $9.1\times 10^3$ ($10^9$), $1.13$ ($10^{11}$), and saturates at an $M_s$-independent unscreened-Earth floor of $6.0\times 10^{-3}$ for $M_s \ge 10^{13}\,\mathrm{GeV}$; that universal floor crosses $5\%$ at $\mu = 1.05\times 10^{-12}\,\mathrm{eV}$ and $100\%$ at $\mu = 1.12\times 10^{-12}\,\mathrm{eV}$. We nevertheless report the **cutoff-free vacuum-exterior LAGEOS-2 contours all the way to the EFT floor** ($\mu_{\mathrm{EFT,LAG}}^{\mathrm{fit}} = 1.370\times 10^{-12}\,\mathrm{eV}$, $\mu_{\mathrm{EFT,LAG}}^{2\%} = 1.312\times 10^{-12}\,\mathrm{eV}$) so that all revised sole-probe claims remain valid even without imposing any plasmasphere cut.

### 4. MICROSCOPE 2D Axisymmetric Multi-Body Screening, Sourced vs. Unpublished Hardware, and Housing-Model Dependence

Because Earth's scalar gradient across the $L \sim 1\,\mathrm{m}$ spacecraft satisfies $gL/\phi_{\mathrm{orb}} \sim 10^{-7} \ll 1$, decomposing $\phi(r_\perp, z) = \phi_{\mathrm{orb}}\hat{\phi}^{(0)}(r_\perp, z) + g\,\psi(r_\perp, z) + \mathcal{O}(g^2)$ yields the exact screening charge for coaxial hollow cylinder $A$:
$$Q_A = \frac{2}{L_A}\,\frac{\int_{r_{\mathrm{in}}}^{r_{\mathrm{out}}} \hat{\phi}^{(0)}(r_\perp, L_A/2)\,\psi(r_\perp, L_A/2)\,r_\perp\,dr_\perp}{\frac{1}{2}(r_{\mathrm{out}}^2 - r_{\mathrm{in}}^2)},$$
which agrees with the independent vacuum-gap scalar stress-tensor integral $Q_A^{(\mathrm{stress})}$ to $< 8.4\times 10^{-4}$ and with 3D elliptic-integral $\mathcal{O}(1/M_s^2)$ perturbative quadrature ($\Delta C_X = +0.9692\,\mathrm{kg/m}$ for SUEP, $+1.4016\,\mathrm{kg/m}$ for SUREF) to $1.7\%$–$3.2\%$.

**Complete Audit of Sourced vs. Unpublished T-SAGE Hardware Geometry:**

| Component | Published Value / Constraint | Primary Source | Idealized / Unpublished CAD Parameter & Bracketing |
| :--- | :--- | :--- | :--- |
| **4 Flight Test Masses** (IS1, IS2; SUEP, SUREF) | Exact radii ($D/2$), lengths, masses ($0.4017, 0.3009, 0.4015, 1.3598\,\mathrm{kg}$), densities ($19.97, 4.42, 19.97, 19.98\,\mathrm{g/cm^3}$), $I_X, I_Y, I_Z$ | Liorzou *et al.* `2012.11232` Tab. 1; Touboul *et al.* `1909.10598` Tab. 2 | Exact PTB flight geometry; $2.0\%$–$3.0\%$ $\phi$-flat mass deficit preserved via $\rho_{\mathrm{eff}} = m_{\mathrm{ref}}/V_{\mathrm{annulus}}$ |
| **4 Electrode Cylinders** (gold-coated Suprasil 2® silica) | Material Suprasil 2® ($\rho = 2201\,\mathrm{kg/m^3}$); radial gap $600\,\mu\mathrm{m}$; inter-TM annulus $r_{\mathrm{in,IS2}}-r_{\mathrm{out,IS1}} = 10.706\,\mathrm{mm} \implies \le 9.506\,\mathrm{mm}$ total for both middle cylinders + clearance | `2012.11232` Sec. 2.3; Pernot-Borràs *et al.* `2102.00023` Sec. III | Exact thicknesses/heights unpublished CAD; modeled as $3.0, 3.5, 3.5, 4.0\,\mathrm{mm}$ ($z_{\mathrm{out}} = 25, 43\,\mathrm{mm}$, total $0.38\,\mathrm{kg}$); verified by radial clearance bound |
| **Sensor Unit (SU) Enclosure** (Ti inner + Invar tight outer housing) | Titanium inner housing + hermetic vacuum-tight Invar outer housing (`8100`–`8125 kg/m^3`, vacuum $< 10^{-5}\,\mathrm{Pa}$); twin-SU assembly envelope **$360\times 348\times 180\,\mathrm{mm}^3$**, mass **$25\,\mathrm{kg}$** ($\implies r_{\mathrm{out}} \le 90\,\mathrm{mm}$, $\le 12.5\,\mathrm{kg}$/SU incl. blocking mechanism, getter, flanges, SUMI) | `2012.11232` Sec. 2.3, Fig. 1 (`fig-inst.png`), Fig. 6 (`su_cut.png`); Bergé *et al.* `2102.00022` Sec. 3.3 | **Exact wall thicknesses unpublished CAD**. Bracketed across **Model A** (bare, $0\,\mathrm{kg}$), **Model B** ($10\,\mathrm{mm}$ Invar, no bus), **Model $\mathrm{C}_{\mathrm{thin}}$** ($3.5\,\mathrm{mm}$ Ti + $5.0\,\mathrm{mm}$ Invar, housing $6.66\,\mathrm{kg}$, SU $7.74\,\mathrm{kg} \le 12.5\,\mathrm{kg}$), **Model C** ($10\,\mathrm{mm}$ Invar, SU $12.90\,\mathrm{kg}$), **Model D** ($20\,\mathrm{mm}$ Invar, SU $27.57\,\mathrm{kg}$ [exceeds full twin-SU mass]) |
| **Spacecraft Bus** (CNES Myriade) | Launch mass **$301.6\,\mathrm{kg}$** incl. $16.5\,\mathrm{kg}$ propellant (dry $285.1\,\mathrm{kg}$); box $1.36 \times 1.28\,\mathrm{m}$ ($2\,\mathrm{m}^3$); payload at CoM ($< 5\,\mathrm{mm}$) | Robert *et al.* `2012.06479` Sec. 2.1; Touboul *et al.* `1909.10598` Sec. 2.1 | Axisymmetric shell approximation: $280\,\mathrm{kg}$ at $r,z \in [0.60, 0.65]\,\mathrm{m}$ (Models $\mathrm{C}_{\mathrm{thin}}$, C) vs. extreme compact $450\,\mathrm{kg}$ at $[0.45, 0.52]\,\mathrm{m}$ (Model D) vs. no bus (Model B) |

**Quantitative Low-$M_s$ Housing-Model Dependence vs. High-$M_s$ Convergence:**
- Below $M_s \sim 3\times 10^6\,\mathrm{GeV}$, BOTH the SU enclosure and the spacecraft bus enter the exponential Faraday-shielding regime ($\kappa_{\mathrm{wall}} e_{\mathrm{wall}} \gtrsim 1$): at $M_s = 3\times 10^5\,\mathrm{GeV}$, removing the bus (Model C $\to$ B) raises SUEP $\Delta Q_X$ by $+3.11\,\mathrm{dex}$ (`2.23e-6` $\to$ `2.90e-3`), thinning the housing to the Ti+Invar mass-budget model (Model C $\to$ $\mathrm{C}_{\mathrm{thin}}$) raises it by $+0.30\,\mathrm{dex}$ (`4.44e-6`), thickening to extreme Model D lowers it by **$-2.225\,\mathrm{dex}$** (`1.33e-8`), and bare masses (Model A: `0.256`) sit $+5.06\,\mathrm{dex}$ above Model C. Therefore, **the low-$M_s$ MICROSCOPE reach ($M_s \lesssim 3\times 10^6\,\mathrm{GeV}$) and its lower crossover against LAGEOS-2 are explicitly housing-model-dependent**.
- For **$M_s \ge 10^7\,\mathrm{GeV}$**, the outer housing and spacecraft bus shift the interior monopole/dipole almost uniformly across the $8\,\mathrm{cm}$ sensor core and cancel in $\Delta Q_X = Q_{\mathrm{IS2}} - Q_{\mathrm{IS1}}$: Models $\mathrm{C}_{\mathrm{thin}}$, C, and D agree to **$\le 0.018\,\mathrm{dex}$** at $M_s = 10^7\,\mathrm{GeV}$ and **$\le 0.009\,\mathrm{dex}$** at $M_s = 3\times 10^7\,\mathrm{GeV}$ (while bare Model A lies $0.10\,\mathrm{dex}$ lower solely because it omits the four well-constrained silica electrode cylinders).

Using Touboul *et al.* (`2209.15488` Eqs. 10 & 13) $\hat{\eta}_{\mathrm{SUREF}} = [0.0 \pm 1.1(\mathrm{stat}) \pm 2.3(\mathrm{syst})]\times 10^{-15}$ ($\sigma_{\mathrm{SUREF}} = 2.55\times 10^{-15}$) and $\hat{\eta}_{\mathrm{SUEP}} = [-1.5 \pm 2.3(\mathrm{stat}) \pm 1.5(\mathrm{syst})]\times 10^{-15}$ ($\sigma_{\mathrm{SUEP}} = 2.75\times 10^{-15}$), we compute the exact 1-parameter joint SUEP+SUREF 95% CL likelihood bound ($\Delta\chi^2(x) = \chi^2(x) - \chi^2_{\min}(x \ge 0) = 3.84146$ for $x = 1/\lambda \ge 0$, verifying that $100\%$ systematic correlation shifts $\log_{10}\lambda_{\max}$ by only $-0.07\text{ to }-0.11\,\mathrm{dex}$).

## Verification

The standalone verification script `/workspace/submission/PC-002829/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls) executes six automated checks with explicit assertions:
- **Check 1**: Verifies bulk mass and moment of inertia of PREM Earth, layered Moon, composite LAGEOS-2, MICROSCOPE flight orbital radius from $T_{\mathrm{orb}} = 5946.026\,\mathrm{s}$, PTB test-mass metrology (`2012.11232` Table 1), the $9.506\,\mathrm{mm}$ middle-silica radial clearance constraint, and the T-SAGE SU mass budget across Models A, B, $\mathrm{C}_{\mathrm{thin}}$, C, and D against the published $25\,\mathrm{kg}$ twin-SU mass (`2012.11232` Fig. 1).
- **Check 2**: Verifies the 1D deficit BVP solver against the analytical uniform-sphere formula ($< 3\times 10^{-4}$), reproduces Feleppa *et al.* Erratum Fig. 2 within $0.0043\,\mathrm{dex}$, verifies **exact log-space Yukawa continuation continuity** against refined direct BVP to $1.4\times 10^{-4}\,\mathrm{dex}$ (LAGEOS-2) and $1.1\times 10^{-4}\,\mathrm{dex}$ (LLR), checks $2\times$ radial grid convergence ($< 10^{-3}$), and quantifies the PREM+atmosphere screening shift from $M_s = 3\times 10^5$ to $10^{14}\,\mathrm{GeV}$.
- **Check 3**: Verifies the 2D axisymmetric PDE solver against the analytical uniform sphere ($< 4\times 10^{-3}$), 3D elliptic-integral perturbative quadrature ($1.7\%$–$3.2\%$), vacuum-gap stress-tensor integration ($< 8.4\times 10^{-4}$), $2\times$ mesh refinement ($< 1\%$), and finite-$\mu$ nonlinearity ($< 3\times 10^{-6}$), and tabulates all 5 hardware models (A, B, $\mathrm{C}_{\mathrm{thin}}$, C, D) across $M_s \in [3\times 10^5, 10^8]\,\mathrm{GeV}$.
- **Check 4**: Computes cutoff-free nonlinear exclusion contours across 14 $\mu$ slices ($10^{-22}$ to $2.5\times 10^{-12}\,\mathrm{eV}$, explicitly including $10^{-20}, 10^{-18}, 6\times 10^{-13}, 10^{-12}, 1.5\times 10^{-12}\,\mathrm{eV}$) and 14 $M_s$ rows ($3\times 10^5$ to $10^{16}\,\mathrm{GeV}$, explicitly tabulating $3\times 10^5$ and $3\times 10^7\,\mathrm{GeV}$ across Models A, $\mathrm{C}_{\mathrm{thin}}$, C, D).
- **Check 5**: Programmatically computes via `brentq` and asserts every broken-symmetry boundary, MICROSCOPE-vs-LAGEOS-2 dominance interval, housing-model spread of the lower crossover, cislunar LLR overtaking threshold, $M_s$-dependent LAGEOS-2 sign-flip notch, universal MICROSCOPE dominance threshold ($1.07\times 10^{-12}\,\mathrm{eV}$ fit / $1.01\times 10^{-12}\,\mathrm{eV}$ $2\%$), and unconditional vacuum-exterior LAGEOS-2 EFT-floor cutoff ($1.370\times 10^{-12}\,\mathrm{eV}$ fit / $1.312\times 10^{-12}\,\mathrm{eV}$ $2\%$).
- **Check 6**: Evaluates dual source-purity diagnostics (MICROSCOPE thermosphere at $h = 722.8\,\mathrm{km}$ and LAGEOS-2 plasmasphere at $h = 5791\,\mathrm{km}$) and full systematic/housing-model sensitivity including the $M_s = 3\times 10^5$ and $3\times 10^7\,\mathrm{GeV}$ rows at $\mu = 10^{-16}\,\mathrm{eV}$.

### Verbatim Output of `python3 /workspace/submission/PC-002829/verify.py` (Runtime: 43.20 s, Exit Code 0)

```text
=========================================================================
PC-002829 VERIFICATION SUITE: SYMMETRON INTERMEDIATE-SCALE CONSTRAINTS
=========================================================================

[CHECK 1] Realistic Density Profiles, Flight Metrology & T-SAGE Mass Budget
  PREM Earth      : M = 5.97304e+24 kg (ref 5.97220e+24), I/(MR^2) = 0.3308 (ref 0.3308)
  Layered Moon    : M = 7.34187e+22 kg (ref 7.34200e+22), I/(MR^2) = 0.3926 (ref 0.3929)
  Composite LAGEOS: r_core = 17.84 cm (brass 8500 kg/m^3), outer Al/CCR rho = 2276.0 kg/m^3
  MICROSCOPE orbit: T_orb = 5946.026 s -> R_orb = 7093.77 km (h = 722.77 km), g = 7.9211 m/s^2
  MICROSCOPE SUEP  IS1: m_ref=0.401706 kg (ideal annulus +1.96% from phi-flats), I_X/m=312.53 mm^2 (ref 311.37)
  MICROSCOPE SUEP  IS2: m_ref=0.300939 kg (ideal annulus +3.01% from phi-flats), I_X/m=1064.17 mm^2 (ref 1060.10)
  MICROSCOPE SUREF IS1: m_ref=0.401533 kg (ideal annulus +1.98% from phi-flats), I_X/m=312.53 mm^2 (ref 311.36)
  MICROSCOPE SUREF IS2: m_ref=1.359813 kg (ideal annulus +3.02% from phi-flats), I_X/m=1064.06 mm^2 (ref 1060.77)
  SUEP inter-TM annulus: r_in(IS2)-r_out(IS1) = 10.706 mm (minus 2x0.600 mm gaps -> 9.506 mm for 2 middle SiO2 cylinders)
  Hardware A     : TMs=0.70 kg, SiO2=0.00 kg, Housing= 0.00 kg (r_out= 0.0 mm), SU_cyl= 0.70 kg, Bus=  0.0 kg
  Hardware B     : TMs=0.70 kg, SiO2=0.38 kg, Housing=11.82 kg (r_out=85.0 mm), SU_cyl=12.90 kg, Bus=  0.0 kg
  Hardware C_thin: TMs=0.70 kg, SiO2=0.38 kg, Housing= 6.66 kg (r_out=80.0 mm), SU_cyl= 7.74 kg, Bus=280.0 kg
  Hardware C     : TMs=0.70 kg, SiO2=0.38 kg, Housing=11.82 kg (r_out=85.0 mm), SU_cyl=12.90 kg, Bus=280.0 kg
  Hardware D     : TMs=0.70 kg, SiO2=0.38 kg, Housing=26.49 kg (r_out=95.0 mm), SU_cyl=27.57 kg, Bus=450.0 kg
  -> PASS (bulk profiles, flight metrology, and T-SAGE mass budget verified)

[CHECK 2] 1D Nonlinear BVP Benchmarks, Log-Space Yukawa Continuity & Convergence
  Uniform sphere Ms=1e+05 GeV (kappa*R=59.76): Q_num=8.262866e-04, Q_ana=8.260799e-04, rel_err=2.50e-04
  Uniform sphere Ms=1e+06 GeV (kappa*R= 5.98): Q_num=6.996973e-02, Q_ana=6.995473e-02, rel_err=2.14e-04
  Uniform sphere Ms=5e+06 GeV (kappa*R= 1.20): Q_num=6.379343e-01, Q_ana=6.378858e-01, rel_err=7.60e-05
  Uniform sphere Ms=1e+07 GeV (kappa*R= 0.60): Q_num=8.752240e-01, Q_ana=8.752012e-01, rel_err=2.60e-05
  Uniform sphere Ms=1e+08 GeV (kappa*R= 0.06): Q_num=9.985740e-01, Q_ana=9.985737e-01, rel_err=2.96e-07
  Feleppa Erratum Fig. 2 (mu=1e-22 eV, Ms=1e11 GeV): log10(lam)_BVP=-63.7906, Erratum=-63.7949 (diff=0.0043 dex)
  Feleppa Erratum Fig. 2 (mu=1e-19 eV, Ms=1e11 GeV): log10(lam)_BVP=-57.7862, Erratum=-57.7906 (diff=0.0043 dex)
  Log-Yukawa Continuity (LAGEOS-2, mu=3.5e-13, m*(a-r_atm)=12.02): BVP=-47.49691, LOG=-47.49705 (diff=1.40e-04 dex)
  Log-Yukawa Continuity (LAGEOS-2, mu=5.0e-13, m*(a-r_atm)=17.17): BVP=-49.56509, LOG=-49.56552 (diff=4.31e-04 dex)
  Log-Yukawa Continuity (LLR     , mu=4.5e-15, m*(a-r_atm)=12.16): BVP=-56.65356, LOG=-56.65367 (diff=1.06e-04 dex)
  1D Grid Conv (mu=1e-14, Ms=1e+08): N1=1013, N2=2026, rel_diff(u*u')=4.80e-05
  1D Grid Conv (mu=1e-13, Ms=2e+06): N1=1013, N2=2026, rel_diff(u*u')=4.31e-05
  1D Grid Conv (mu=1e-12, Ms=2e+06): N1=1013, N2=2026, rel_diff(u*u')=9.34e-04
  1D Grid Conv (mu=1e-13, Ms=1e+14): N1=1013, N2=2027, rel_diff(u*u')=3.62e-04
  PREM+Atm Shift (mu=1e-12, Ms=3e+05): h_scr= +172.2 km, (PREM+solmin)/homog=3.656, (USSA76/solmin)=1.279
  PREM+Atm Shift (mu=1e-12, Ms=1e+06): h_scr= +132.9 km, (PREM+solmin)/homog=2.504, (USSA76/solmin)=1.076
  PREM+Atm Shift (mu=1e-12, Ms=1e+07): h_scr=  +98.5 km, (PREM+solmin)/homog=1.835, (USSA76/solmin)=1.002
  PREM+Atm Shift (mu=1e-12, Ms=1e+08): h_scr=  +69.0 km, (PREM+solmin)/homog=1.486, (USSA76/solmin)=1.000
  PREM+Atm Shift (mu=1e-12, Ms=1e+14): h_scr=-6371.0 km, (PREM+solmin)/homog=0.594, (USSA76/solmin)=1.000
  -> PASS (1D BVP, Erratum reproduction, log-Yukawa continuity, and convergence verified)

[CHECK 3] 2D Axisymmetric MICROSCOPE PDE Benchmarks & 5-Model Hardware Spread
  2D Sphere (Ms=5e+04, kappa*R=32.95): Q_2D=0.002670, Q_ana=0.002680, rel_err=3.72e-03
  2D Sphere (Ms=5e+05, kappa*R= 3.29): Q_2D=0.192350, Q_ana=0.192724, rel_err=1.94e-03
  2D Sphere (Ms=2e+06, kappa*R= 0.82): Q_2D=0.786721, Q_ana=0.787085, rel_err=4.61e-04
  2D Sphere (Ms=1e+07, kappa*R= 0.16): Q_2D=0.989241, Q_ana=0.989263, rel_err=2.30e-05
  SUEP  Model A: 3D pert Delta_C_X=+0.9692 kg/m | Ms=1e8 dQ_2D/dQ_pert=0.9831 | Ms=1e6 stress-tensor err=(6.40e-04, 2.06e-04)
  SUREF Model A: 3D pert Delta_C_X=+1.4016 kg/m | Ms=1e8 dQ_2D/dQ_pert=1.0320 | Ms=1e6 stress-tensor err=(8.04e-04, 8.38e-04)
  SUREF Model C Conv (Ms=2e+06): dQ=+1.24922e-02, 2x-mesh diff=9.38e-03, nl(mu=1e-12) diff=2.46e-06
  SUREF Model C Conv (Ms=1e+07): dQ=+1.82563e-03, 2x-mesh diff=9.49e-05, nl(mu=1e-12) diff=1.79e-07

  Hardware Comparison Table: SUEP & SUREF Delta_Q_X across Models A (bare), B (no bus), C_thin (Ti+Invar), C (1cm Invar), D (heavy):
   Ms [GeV] |       EP_A       EP_B     EP_Cth       EP_C       EP_D |       RF_A     RF_Cth       RF_C       RF_D | SUR/EP(C) C/D[dex]
    3.0e+05 |  2.556e-01  2.899e-03  4.435e-06  2.226e-06  1.326e-08 |  1.409e-01  2.973e-06  1.458e-06  8.709e-09 |     0.655   +2.225
    5.0e+05 |  2.015e-01  1.602e-02  2.451e-04  1.352e-04  4.365e-06 |  1.658e-01  2.153e-04  1.183e-04  3.851e-06 |     0.875   +1.491
    1.0e+06 |  8.422e-02  3.670e-02  4.812e-03  3.526e-03  4.957e-04 |  1.015e-01  5.515e-03  4.057e-03  5.733e-04 |     1.151   +0.852
    2.0e+06 |  2.484e-02  2.339e-02  1.068e-02  9.568e-03  3.823e-03 |  3.525e-02  1.393e-02  1.249e-02  4.976e-03 |     1.306   +0.398
    5.0e+06 |  4.178e-03  5.245e-03  4.473e-03  4.390e-03  3.577e-03 |  6.272e-03  6.142e-03  6.026e-03  4.876e-03 |     1.373   +0.089
    1.0e+07 |  1.052e-03  1.382e-03  1.323e-03  1.319e-03  1.270e-03 |  1.593e-03  1.832e-03  1.826e-03  1.745e-03 |     1.384   +0.016
    3.0e+07 |  1.172e-04  1.560e-04  1.548e-04  1.551e-04  1.580e-04 |  1.778e-04  2.149e-04  2.153e-04  2.176e-04 |     1.388   -0.008
    1.0e+08 |  1.055e-05  1.406e-05  1.402e-05  1.405e-05  1.441e-05 |  1.601e-05  1.946e-05  1.951e-05  1.985e-05 |     1.388   -0.011
  -> PASS (2D PDE verified & 5-model screening curves built in 12.9 s)

[CHECK 4] Full Cutoff-Free Nonlinear Exclusion Contours [log10(lambda_max), valid if > EFTmin]
  --- Slice mu = 1.00e-22 eV (lambda_C = 1.40e+12 km; SSB requires Ms > 1.00e+10 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
  11.00 |   -83.31 |   -72.20 |   -72.10 |   -72.10 |   -72.09 |   -63.80- |   -64.77 |   -70.60 |   -63.79 |   -68.91
  13.00 |   -87.30 |   -80.00 |   -79.90 |   -79.90 |   -79.89 |   -67.87- |   -68.84 |   -70.85 |   -67.79 |   -72.91
  14.00 |   -89.30 |   -83.80 |   -83.70 |   -83.70 |   -83.69 |   -70.59- |   -71.56 |   -72.93 |   -69.79 |   -74.91
  14.48 |   -90.26 |   -86.23 |   -86.13 |   -86.13 |   -86.12 |   -72.92- |   -73.89 |   -75.25 |   -70.74 |   -75.86
  15.00 |   -91.30 |   -89.30 |   -89.20 |   -89.19 |   -89.19 |   -75.97- |   -76.94 |   -78.29 |   -71.79 |   -76.91
  16.00 |   -93.30 |     ---  |     ---  |     ---  |     ---  |   -81.87- |   -82.84 |   -83.96 |   -73.79 |   -78.91

  --- Slice mu = 1.00e-20 eV (lambda_C = 1.40e+10 km; SSB requires Ms > 1.00e+08 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   9.00 |   -75.31 |   -60.21 |   -60.11 |   -60.11 |   -60.10 |   -55.80- |   -56.77 |   -66.59 |   -55.79 |   -60.91
  11.00 |   -79.30 |   -68.19 |   -68.09 |   -68.09 |   -68.08 |   -59.79- |   -60.77 |   -66.60 |   -59.79 |   -64.91
  13.00 |   -83.30 |   -76.00 |   -75.90 |   -75.90 |   -75.89 |   -63.87- |   -64.84 |   -66.85 |   -63.79 |   -68.91
  14.00 |   -85.30 |   -79.80 |   -79.70 |   -79.70 |   -79.69 |   -66.59- |   -67.56 |   -68.93 |   -65.79 |   -70.91
  14.48 |   -86.26 |   -82.23 |   -82.13 |   -82.13 |   -82.12 |   -68.92- |   -69.89 |   -71.25 |   -66.74 |   -71.86
  15.00 |   -87.30 |   -85.30 |   -85.20 |   -85.19 |   -85.19 |   -71.97- |   -72.94 |   -74.29 |   -67.79 |   -72.91
  16.00 |   -89.30 |     ---  |     ---  |     ---  |     ---  |   -77.87- |   -78.84 |   -79.96 |   -69.79 |   -74.91

  --- Slice mu = 1.00e-19 eV (lambda_C = 1.40e+09 km; SSB requires Ms > 1.00e+07 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   7.48 |   -70.31 |   -52.20 |   -52.10 |   -52.10 |   -52.09 |   -50.80- |   -51.77 |   -64.64 |   -50.80 |   -55.91
   8.00 |   -71.31 |   -54.23 |   -54.13 |   -54.13 |   -54.12 |   -51.79- |   -52.76 |   -64.59 |   -51.79 |   -56.91
   9.00 |   -73.30 |   -58.21 |   -58.11 |   -58.11 |   -58.10 |   -53.79- |   -54.76 |   -64.59 |   -53.79 |   -58.91
  11.00 |   -77.30 |   -66.19 |   -66.09 |   -66.09 |   -66.08 |   -57.79- |   -58.77 |   -64.60 |   -57.79 |   -62.91
  13.00 |   -81.30 |   -74.00 |   -73.90 |   -73.90 |   -73.89 |   -61.87- |   -62.84 |   -64.85 |   -61.79 |   -66.91
  14.00 |   -83.30 |   -77.80 |   -77.70 |   -77.70 |   -77.69 |   -64.59- |   -65.56 |   -66.93 |   -63.79 |   -68.91
  14.48 |   -84.26 |   -80.23 |   -80.13 |   -80.13 |   -80.12 |   -66.92- |   -67.89 |   -69.25 |   -64.74 |   -69.86
  15.00 |   -85.30 |   -83.30 |   -83.20 |   -83.19 |   -83.19 |   -69.97- |   -70.94 |   -72.29 |   -65.79 |   -70.91
  16.00 |   -87.30 |     ---  |     ---  |     ---  |     ---  |   -75.87- |   -76.84 |   -77.97 |   -67.79 |   -72.91

  --- Slice mu = 1.00e-18 eV (lambda_C = 1.40e+08 km; SSB requires Ms > 1.00e+06 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   6.30 |   -66.03 |   -45.63 |   -46.02 |   -46.07 |   -46.47 |   -47.19- |   -48.16 |   -62.70 |   -46.52 |     --- 
   6.70 |   -66.72 |   -47.07 |   -47.07 |   -47.07 |   -47.16 |   -47.42- |   -48.39 |   -62.60 |   -47.21 |     --- 
   7.00 |   -67.31 |   -48.25 |   -48.18 |   -48.18 |   -48.20 |   -47.85- |   -48.82 |   -62.59 |   -47.79 |     --- 
   7.48 |   -68.26 |   -50.15 |   -50.05 |   -50.05 |   -50.04 |   -48.75- |   -49.72 |   -62.59 |   -48.75 |     --- 
   8.00 |   -69.30 |   -52.23 |   -52.13 |   -52.13 |   -52.12 |   -49.79- |   -50.76 |   -62.59 |   -49.79 |     --- 
   9.00 |   -71.30 |   -56.21 |   -56.11 |   -56.11 |   -56.10 |   -51.79- |   -52.76 |   -62.59 |   -51.79 |     --- 
  11.00 |   -75.30 |   -64.19 |   -64.09 |   -64.09 |   -64.08 |   -55.79- |   -56.77 |   -62.60 |   -55.79 |     --- 
  13.00 |   -79.30 |   -72.00 |   -71.90 |   -71.90 |   -71.89 |   -59.87- |   -60.84 |   -62.85 |   -59.79 |     --- 
  14.00 |   -81.30 |   -75.80 |   -75.70 |   -75.70 |   -75.69 |   -62.59- |   -63.56 |   -64.94 |   -61.79 |     --- 
  14.48 |   -82.26 |   -78.23 |   -78.13 |   -78.13 |   -78.12 |   -64.92- |   -65.89 |   -67.25 |   -62.74 |     --- 
  15.00 |   -83.30 |   -81.30 |   -81.20 |   -81.19 |   -81.19 |   -67.97- |   -68.94 |   -70.32 |   -63.79 |     --- 
  16.00 |   -85.30 |     ---  |     ---  |     ---  |     ---  |   -73.87- |   -74.84 |   -75.77 |   -65.79 |     --- 

  --- Slice mu = 1.00e-16 eV (lambda_C = 1.40e+06 km; SSB requires Ms > 1.00e+04 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -60.26 |   -39.06 |   -43.80 |   -44.10 |   -46.33 |   -42.87- |   -43.84 |   -58.36 |   -40.75 |     --- 
   6.00 |   -61.30 |   -40.43 |   -41.68 |   -41.81 |   -42.67 |   -42.95- |   -43.92 |   -58.36 |   -41.79 |     --- 
   6.30 |   -61.90 |   -41.51 |   -41.89 |   -41.94 |   -42.34 |   -43.06- |   -44.03 |   -58.36 |   -42.39 |     --- 
   6.70 |   -62.70 |   -43.05 |   -43.04 |   -43.05 |   -43.14 |   -43.39- |   -44.36 |   -58.36 |   -43.19 |     --- 
   7.00 |   -63.30 |   -44.24 |   -44.17 |   -44.17 |   -44.19 |   -43.85- |   -44.82 |   -58.36 |   -43.79 |     --- 
   7.48 |   -64.26 |   -46.14 |   -46.04 |   -46.04 |   -46.04 |   -44.74- |   -45.71 |   -58.36 |   -44.74 |     --- 
   8.00 |   -65.30 |   -48.22 |   -48.12 |   -48.12 |   -48.11 |   -45.78- |   -46.75 |   -58.36 |   -45.79 |     --- 
   9.00 |   -67.30 |   -52.20 |   -52.10 |   -52.10 |   -52.09 |   -47.79- |   -48.76 |   -58.36 |   -47.79 |     --- 
  11.00 |   -71.30 |   -60.19 |   -60.09 |   -60.09 |   -60.08 |   -51.79- |   -52.76 |   -58.37 |   -51.79 |     --- 
  13.00 |   -75.30 |   -68.00 |   -67.90 |   -67.90 |   -67.89 |   -55.86- |   -56.83 |   -58.52 |   -55.79 |     --- 
  14.00 |   -77.30 |   -71.80 |   -71.70 |   -71.69 |   -71.69 |   -58.59- |   -59.56 |   -60.06 |   -57.79 |     --- 
  14.48 |   -78.26 |   -74.23 |   -74.13 |   -74.13 |   -74.12 |   -60.92- |   -61.89 |   -61.64 |   -58.74 |     --- 
  15.00 |   -79.30 |   -77.30 |   -77.20 |   -77.19 |   -77.19 |   -63.98- |   -64.95 |   -63.68 |   -59.79 |     --- 
  16.00 |   -81.30 |     ---  |     ---  |     ---  |     ---  |   -70.27+ |   -71.24 |   -67.67 |   -61.79 |     --- 

  --- Slice mu = 1.00e-15 eV (lambda_C = 1.40e+05 km; SSB requires Ms > 1.00e+03 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -58.26 |   -37.03 |   -41.77 |   -42.07 |   -44.29 |   -40.84- |   -41.81 |   -55.19 |   -38.74 |     --- 
   6.00 |   -59.30 |   -38.39 |   -39.65 |   -39.78 |   -40.63 |   -40.92- |   -41.89 |   -55.19 |   -39.79 |     --- 
   6.30 |   -59.90 |   -39.47 |   -39.86 |   -39.91 |   -40.31 |   -41.03- |   -42.00 |   -55.20 |   -40.39 |     --- 
   6.70 |   -60.70 |   -41.02 |   -41.01 |   -41.02 |   -41.11 |   -41.36- |   -42.33 |   -55.20 |   -41.19 |     --- 
   7.00 |   -61.30 |   -42.21 |   -42.14 |   -42.14 |   -42.16 |   -41.82- |   -42.79 |   -55.20 |   -41.79 |     --- 
   7.48 |   -62.26 |   -44.11 |   -44.01 |   -44.01 |   -44.01 |   -42.71- |   -43.68 |   -55.20 |   -42.74 |     --- 
   8.00 |   -63.30 |   -46.19 |   -46.09 |   -46.09 |   -46.08 |   -43.75- |   -44.72 |   -55.20 |   -43.79 |     --- 
   9.00 |   -65.30 |   -50.17 |   -50.07 |   -50.07 |   -50.06 |   -45.76- |   -46.73 |   -55.20 |   -45.79 |     --- 
  11.00 |   -69.30 |   -58.16 |   -58.06 |   -58.06 |   -58.05 |   -49.76- |   -50.73 |   -55.21 |   -49.79 |     --- 
  13.00 |   -73.30 |   -65.97 |   -65.87 |   -65.87 |   -65.86 |   -53.84- |   -54.81 |   -55.40 |   -53.79 |     --- 
  14.00 |   -75.30 |   -69.78 |   -69.68 |   -69.68 |   -69.67 |   -56.59- |   -57.56 |   -57.07 |   -55.79 |     --- 
  14.48 |   -76.26 |   -72.23 |   -72.13 |   -72.13 |   -72.12 |   -58.99- |   -59.96 |   -58.70 |   -56.74 |     --- 
  15.00 |   -77.30 |   -75.30 |   -75.20 |   -75.20 |   -75.19 |   -62.18+ |   -63.15 |   -60.75 |   -57.79 |     --- 
  16.00 |   -79.30 |     ---  |     ---  |     ---  |     ---  |   -65.76+ |   -66.73 |   -64.75 |   -59.79 |     --- 

  --- Slice mu = 1.00e-14 eV (lambda_C = 1.40e+04 km; SSB requires Ms > 1.00e+02 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -56.26 |   -34.81 |   -39.55 |   -39.85 |   -42.08 |   -38.76- |   -39.73 |     ---  |     ---  |     --- 
   6.00 |   -57.30 |   -36.18 |   -37.44 |   -37.57 |   -38.42 |   -38.84- |   -39.81 |     ---  |     ---  |     --- 
   6.30 |   -57.90 |   -37.26 |   -37.65 |   -37.70 |   -38.10 |   -38.95- |   -39.93 |     ---  |     ---  |     --- 
   6.70 |   -58.70 |   -38.81 |   -38.80 |   -38.81 |   -38.90 |   -39.29- |   -40.26 |     ---  |     ---  |     --- 
   7.00 |   -59.30 |   -40.00 |   -39.92 |   -39.93 |   -39.94 |   -39.74- |   -40.71 |     ---  |     ---  |     --- 
   7.48 |   -60.26 |   -41.90 |   -41.80 |   -41.80 |   -41.80 |   -40.64- |   -41.61 |     ---  |     ---  |     --- 
   8.00 |   -61.30 |   -43.98 |   -43.88 |   -43.88 |   -43.87 |   -41.68- |   -42.65 |     ---  |     ---  |     --- 
   9.00 |   -63.30 |   -47.96 |   -47.86 |   -47.86 |   -47.85 |   -43.69- |   -44.66 |   -61.61 |     ---  |     --- 
  11.00 |   -67.30 |   -55.95 |   -55.85 |   -55.85 |   -55.84 |   -47.70- |   -48.67 |   -61.61 |     ---  |     --- 
  13.00 |   -71.30 |   -63.77 |   -63.67 |   -63.67 |   -63.66 |   -51.83- |   -52.80 |   -61.82 |     ---  |     --- 
  14.00 |   -73.30 |   -67.70 |   -67.60 |   -67.60 |   -67.59 |   -54.91+ |   -55.88 |   -63.61 |     ---  |     --- 
  14.48 |   -74.26 |   -70.24 |   -70.14 |   -70.14 |   -70.13 |   -56.09+ |   -57.06 |   -65.33 |     ---  |     --- 
  15.00 |   -75.30 |   -73.33 |   -73.23 |   -73.23 |   -73.22 |   -58.10+ |   -59.07 |   -67.39 |     ---  |     --- 
  16.00 |   -77.30 |     ---  |     ---  |     ---  |     ---  |   -62.09+ |   -63.06 |   -71.39 |     ---  |     --- 

  --- Slice mu = 2.25e-14 eV (lambda_C = 6.20e+03 km; SSB requires Ms > 4.44e+01 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -55.55 |   -33.91 |   -38.65 |   -38.95 |   -41.18 |   -38.93- |   -39.90 |     ---  |     ---  |     --- 
   6.00 |   -56.60 |   -35.28 |   -36.53 |   -36.67 |   -37.52 |   -39.16- |   -40.13 |     ---  |     ---  |     --- 
   6.30 |   -57.20 |   -36.36 |   -36.75 |   -36.80 |   -37.19 |   -39.34- |   -40.31 |     ---  |     ---  |     --- 
   6.70 |   -57.99 |   -37.91 |   -37.90 |   -37.91 |   -38.00 |   -39.74- |   -40.71 |     ---  |     ---  |     --- 
   7.00 |   -58.60 |   -39.10 |   -39.02 |   -39.02 |   -39.04 |   -40.24- |   -41.21 |     ---  |     ---  |     --- 
   7.48 |   -59.55 |   -41.00 |   -40.90 |   -40.90 |   -40.89 |   -41.21- |   -42.18 |     ---  |     ---  |     --- 
   8.00 |   -60.60 |   -43.08 |   -42.98 |   -42.98 |   -42.97 |   -42.35- |   -43.32 |     ---  |     ---  |     --- 
   9.00 |   -62.60 |   -47.06 |   -46.96 |   -46.96 |   -46.95 |   -44.70- |   -45.67 |     ---  |     ---  |     --- 
  11.00 |   -66.60 |   -55.05 |   -54.95 |   -54.95 |   -54.94 |   -49.73+ |   -50.70 |     ---  |     ---  |     --- 
  13.00 |   -70.60 |   -62.89 |   -62.79 |   -62.78 |   -62.78 |   -51.51+ |   -52.48 |     ---  |     ---  |     --- 
  14.00 |   -72.60 |   -66.95 |   -66.85 |   -66.85 |   -66.84 |   -53.36+ |   -54.33 |     ---  |     ---  |     --- 
  14.48 |   -73.55 |   -69.60 |   -69.50 |   -69.50 |   -69.49 |   -55.06+ |   -56.03 |     ---  |     ---  |     --- 
  15.00 |   -74.60 |   -72.71 |   -72.61 |   -72.61 |   -72.60 |   -57.12+ |   -58.09 |     ---  |     ---  |     --- 
  16.00 |   -76.60 |     ---  |     ---  |     ---  |     ---  |   -61.12+ |   -62.09 |     ---  |     ---  |     --- 

  --- Slice mu = 1.00e-13 eV (lambda_C = 1.40e+03 km; SSB requires Ms > 1.00e+01 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -54.26 |   -31.97 |   -36.71 |   -37.01 |   -39.24 |   -36.28+ |   -37.25 |     ---  |     ---  |     --- 
   6.00 |   -55.30 |   -33.35 |   -34.60 |   -34.74 |   -35.59 |   -36.37+ |   -37.35 |     ---  |     ---  |     --- 
   6.30 |   -55.90 |   -34.43 |   -34.82 |   -34.87 |   -35.27 |   -36.49+ |   -37.46 |     ---  |     ---  |     --- 
   6.70 |   -56.70 |   -35.98 |   -35.97 |   -35.98 |   -36.07 |   -36.83+ |   -37.80 |     ---  |     ---  |     --- 
   7.00 |   -57.30 |   -37.17 |   -37.10 |   -37.10 |   -37.12 |   -37.28+ |   -38.25 |     ---  |     ---  |     --- 
   7.48 |   -58.26 |   -39.08 |   -38.98 |   -38.98 |   -38.97 |   -38.18+ |   -39.15 |     ---  |     ---  |     --- 
   8.00 |   -59.30 |   -41.16 |   -41.06 |   -41.06 |   -41.05 |   -39.23+ |   -40.20 |     ---  |     ---  |     --- 
   9.00 |   -61.30 |   -45.15 |   -45.05 |   -45.05 |   -45.04 |   -41.24+ |   -42.21 |     ---  |     ---  |     --- 
  11.00 |   -65.30 |   -53.14 |   -53.04 |   -53.04 |   -53.03 |   -45.25+ |   -46.22 |     ---  |     ---  |     --- 
  13.00 |   -69.30 |   -61.06 |   -60.96 |   -60.96 |   -60.95 |   -49.44+ |   -50.41 |     ---  |     ---  |     --- 
  14.00 |   -71.30 |   -66.07 |   -65.97 |   -65.97 |   -65.96 |   -52.84+ |   -53.81 |     ---  |     ---  |     --- 
  14.48 |   -72.26 |   -68.93 |   -68.83 |   -68.83 |   -68.82 |   -54.76+ |   -55.73 |     ---  |     ---  |     --- 
  15.00 |   -73.30 |   -72.06 |   -71.96 |   -71.96 |   -71.95 |   -56.85+ |   -57.82 |     ---  |     ---  |     --- 
  16.00 |   -75.30 |     ---  |     ---  |     ---  |     ---  |   -60.85+ |   -61.82 |     ---  |     ---  |     --- 

  --- Slice mu = 3.00e-13 eV (lambda_C = 4.65e+02 km; SSB requires Ms > 3.33e+00 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -53.30 |   -30.45 |   -35.19 |   -35.49 |   -37.71 |   -37.78+ |   -38.75 |     ---  |     ---  |     --- 
   6.00 |   -54.35 |   -31.86 |   -33.11 |   -33.25 |   -34.10 |   -37.91+ |   -38.88 |     ---  |     ---  |     --- 
   6.30 |   -54.95 |   -32.95 |   -33.34 |   -33.39 |   -33.79 |   -38.03+ |   -39.01 |     ---  |     ---  |     --- 
   6.70 |   -55.74 |   -34.51 |   -34.51 |   -34.51 |   -34.60 |   -38.38+ |   -39.35 |     ---  |     ---  |     --- 
   7.00 |   -56.35 |   -35.71 |   -35.64 |   -35.64 |   -35.66 |   -38.84+ |   -39.81 |     ---  |     ---  |     --- 
   7.48 |   -57.30 |   -37.62 |   -37.52 |   -37.52 |   -37.52 |   -39.75+ |   -40.72 |     ---  |     ---  |     --- 
   8.00 |   -58.35 |   -39.72 |   -39.62 |   -39.62 |   -39.61 |   -40.81+ |   -41.78 |     ---  |     ---  |     --- 
   9.00 |   -60.35 |   -43.73 |   -43.63 |   -43.63 |   -43.62 |   -42.84+ |   -43.81 |     ---  |     ---  |     --- 
  11.00 |   -64.35 |   -51.74 |   -51.64 |   -51.64 |   -51.63 |   -46.87+ |   -47.84 |     ---  |     ---  |     --- 
  13.00 |   -68.35 |   -60.10 |   -60.00 |   -59.99 |   -59.99 |   -51.43+ |   -52.40 |     ---  |     ---  |     --- 
  14.00 |   -70.35 |   -66.10 |   -66.00 |   -66.00 |   -65.99 |   -55.51+ |   -56.48 |     ---  |     ---  |     --- 
  14.48 |   -71.30 |   -68.96 |   -68.86 |   -68.86 |   -68.85 |   -57.42+ |   -58.39 |     ---  |     ---  |     --- 
  15.00 |   -72.35 |   -72.10 |   -72.00 |   -72.00 |   -71.99 |   -59.51+ |   -60.48 |     ---  |     ---  |     --- 
  16.00 |   -74.35 |     ---  |     ---  |     ---  |     ---  |   -63.51+ |   -64.48 |     ---  |     ---  |     --- 

  --- Slice mu = 6.00e-13 eV (lambda_C = 2.33e+02 km; SSB requires Ms > 1.67e+00 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -52.70 |   -29.75 |   -34.49 |   -34.80 |   -37.02 |   -41.77+ |   -42.74 |     ---  |     ---  |     --- 
   6.00 |   -53.74 |   -31.24 |   -32.49 |   -32.63 |   -33.48 |   -41.95+ |   -42.92 |     ---  |     ---  |     --- 
   6.30 |   -54.35 |   -32.36 |   -32.75 |   -32.79 |   -33.19 |   -42.10+ |   -43.07 |     ---  |     ---  |     --- 
   6.70 |   -55.14 |   -33.94 |   -33.93 |   -33.94 |   -34.03 |   -42.46+ |   -43.43 |     ---  |     ---  |     --- 
   7.00 |   -55.74 |   -35.15 |   -35.08 |   -35.08 |   -35.09 |   -42.93+ |   -43.90 |     ---  |     ---  |     --- 
   7.48 |   -56.70 |   -37.08 |   -36.98 |   -36.98 |   -36.97 |   -43.85+ |   -44.82 |     ---  |     ---  |     --- 
   8.00 |   -57.74 |   -39.20 |   -39.10 |   -39.09 |   -39.09 |   -44.92+ |   -45.89 |     ---  |     ---  |     --- 
   9.00 |   -59.74 |   -43.25 |   -43.15 |   -43.15 |   -43.14 |   -46.98+ |   -47.95 |     ---  |     ---  |     --- 
  11.00 |   -63.74 |   -51.30 |   -51.20 |   -51.20 |   -51.19 |   -51.04+ |   -52.01 |     ---  |     ---  |     --- 
  13.00 |   -67.74 |   -60.46 |   -60.36 |   -60.36 |   -60.35 |   -56.26+ |   -57.23 |     ---  |     ---  |     --- 
  14.00 |   -69.74 |   -66.51 |   -66.41 |   -66.40 |   -66.40 |   -60.31+ |   -61.28 |     ---  |     ---  |     --- 
  14.48 |   -70.70 |   -69.37 |   -69.27 |   -69.27 |   -69.26 |   -62.22+ |   -63.19 |     ---  |     ---  |     --- 
  15.00 |   -71.74 |     ---  |     ---  |     ---  |     ---  |   -64.31+ |   -65.28 |     ---  |     ---  |     --- 
  16.00 |   -73.74 |     ---  |     ---  |     ---  |     ---  |   -68.31+ |   -69.28 |     ---  |     ---  |     --- 

  --- Slice mu = 1.00e-12 eV (lambda_C = 1.40e+02 km; SSB requires Ms > 1.00e+00 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -52.26 |   -29.64 |   -34.39 |   -34.69 |   -36.91 |   -47.81+ |   -48.78 |     ---  |     ---  |     --- 
   6.00 |   -53.30 |   -31.22 |   -32.47 |   -32.61 |   -33.46 |   -48.06+ |   -49.03 |     ---  |     ---  |     --- 
   6.30 |   -53.90 |   -32.37 |   -32.75 |   -32.80 |   -33.20 |   -48.23+ |   -49.20 |     ---  |     ---  |     --- 
   6.70 |   -54.70 |   -33.97 |   -33.97 |   -33.97 |   -34.06 |   -48.61+ |   -49.58 |     ---  |     ---  |     --- 
   7.00 |   -55.30 |   -35.20 |   -35.12 |   -35.12 |   -35.14 |   -49.09+ |   -50.06 |     ---  |     ---  |     --- 
   7.48 |   -56.26 |   -37.15 |   -37.05 |   -37.05 |   -37.04 |   -50.03+ |   -51.00 |     ---  |     ---  |     --- 
   8.00 |   -57.30 |   -39.29 |   -39.19 |   -39.19 |   -39.18 |   -51.12+ |   -52.09 |     ---  |     ---  |     --- 
   9.00 |   -59.30 |   -43.39 |   -43.29 |   -43.29 |   -43.28 |   -53.22+ |   -54.19 |     ---  |     ---  |     --- 
  11.00 |   -63.30 |   -51.48 |   -51.38 |   -51.38 |   -51.37 |   -57.32+ |   -58.29 |     ---  |     ---  |     --- 
  13.00 |   -67.30 |   -61.19 |   -61.09 |   -61.08 |   -61.08 |   -63.03+ |   -64.00 |     ---  |     ---  |     --- 
  14.00 |   -69.30 |   -67.20 |   -67.10 |   -67.10 |   -67.09 |   -67.04+ |   -68.01 |     ---  |     ---  |     --- 
  14.48 |   -70.26 |   -70.06 |   -69.96 |   -69.96 |   -69.95 |   -68.95+ |   -69.92 |     ---  |     ---  |     --- 
  15.00 |   -71.30 |     ---  |     ---  |     ---  |     ---  |   -71.04+ |     ---  |     ---  |     ---  |     --- 
  16.00 |   -73.30 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 

  --- Slice mu = 1.50e-12 eV (lambda_C = 9.30e+01 km; SSB requires Ms > 6.67e-01 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -51.90 |   -29.93 |   -34.67 |   -34.97 |   -37.20 |     ---   |     ---  |     ---  |     ---  |     --- 
   6.00 |   -52.95 |   -31.59 |   -32.85 |   -32.98 |   -33.83 |     ---   |     ---  |     ---  |     ---  |     --- 
   6.30 |   -53.55 |   -32.78 |   -33.16 |   -33.21 |   -33.61 |     ---   |     ---  |     ---  |     ---  |     --- 
   6.70 |   -54.35 |   -34.41 |   -34.40 |   -34.41 |   -34.50 |     ---   |     ---  |     ---  |     ---  |     --- 
   7.00 |   -54.95 |   -35.65 |   -35.57 |   -35.57 |   -35.59 |     ---   |     ---  |     ---  |     ---  |     --- 
   7.48 |   -55.90 |   -37.62 |   -37.52 |   -37.52 |   -37.51 |     ---   |     ---  |     ---  |     ---  |     --- 
   8.00 |   -56.95 |   -39.79 |   -39.69 |   -39.69 |   -39.68 |     ---   |     ---  |     ---  |     ---  |     --- 
   9.00 |   -58.95 |   -43.94 |   -43.84 |   -43.84 |   -43.83 |     ---   |     ---  |     ---  |     ---  |     --- 
  11.00 |   -62.95 |   -52.08 |   -51.98 |   -51.98 |   -51.97 |     ---   |     ---  |     ---  |     ---  |     --- 
  13.00 |   -66.95 |   -62.15 |   -62.05 |   -62.05 |   -62.04 |     ---   |     ---  |     ---  |     ---  |     --- 
  14.00 |   -68.95 |   -68.16 |   -68.06 |   -68.06 |   -68.05 |     ---   |     ---  |     ---  |     ---  |     --- 
  14.48 |   -69.90 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 
  15.00 |   -70.95 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 
  16.00 |   -72.95 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 

  --- Slice mu = 2.50e-12 eV (lambda_C = 5.58e+01 km; SSB requires Ms > 4.00e-01 GeV) ---
  logMs |   EFTmin |    MIC_A |  MIC_Cth |    MIC_C |    MIC_D |   LAG_fit |   LAG_2% |      LLR |  Fel_LAG |  Mercury
   5.48 |   -51.46 |   -30.91 |   -35.65 |   -35.95 |   -38.18 |     ---   |     ---  |     ---  |     ---  |     --- 
   6.00 |   -52.51 |   -32.77 |   -34.02 |   -34.16 |   -35.01 |     ---   |     ---  |     ---  |     ---  |     --- 
   6.30 |   -53.11 |   -34.01 |   -34.40 |   -34.45 |   -34.85 |     ---   |     ---  |     ---  |     ---  |     --- 
   6.70 |   -53.90 |   -35.69 |   -35.69 |   -35.69 |   -35.79 |     ---   |     ---  |     ---  |     ---  |     --- 
   7.00 |   -54.51 |   -36.96 |   -36.89 |   -36.89 |   -36.91 |     ---   |     ---  |     ---  |     ---  |     --- 
   7.48 |   -55.46 |   -38.98 |   -38.88 |   -38.88 |   -38.87 |     ---   |     ---  |     ---  |     ---  |     --- 
   8.00 |   -56.51 |   -41.20 |   -41.10 |   -41.09 |   -41.09 |     ---   |     ---  |     ---  |     ---  |     --- 
   9.00 |   -58.51 |   -45.46 |   -45.36 |   -45.35 |   -45.35 |     ---   |     ---  |     ---  |     ---  |     --- 
  11.00 |   -62.51 |   -53.69 |   -53.59 |   -53.59 |   -53.58 |     ---   |     ---  |     ---  |     ---  |     --- 
  13.00 |   -66.51 |   -64.20 |   -64.10 |   -64.10 |   -64.09 |     ---   |     ---  |     ---  |     ---  |     --- 
  14.00 |   -68.51 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 
  14.48 |   -69.46 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 
  15.00 |   -70.51 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 
  16.00 |   -72.51 |     ---  |     ---  |     ---  |     ---  |     ---   |     ---  |     ---  |     ---  |     --- 

[CHECK 5] Programmatic Dominance, Crossover, & High-mu Transition Audit (brentq)
  SSB boundary verified: mu=1e-20 eV has no broken phase for Ms <= 1.00e8 GeV; mu=1e-18 eV for Ms <= 1.00e6 GeV.
  mu=1e-16, Ms=3e5 : LAG_fit=-42.87, LAG_2%=-43.84, MIC_C=-44.10, MIC_D=-46.33 (C-D=+2.22 dex)
  mu=1e-16, Ms=3e7 : LAG_fit=-44.74, LAG_2%=-45.71, MIC_C=-46.04
  mu=1e-16, Ms=3e14: LAG_fit=-60.92, LLR=-61.64, LAG_2%=-61.89 (LAG_fit beats LLR; LLR beats LAG_2%)

  Exact MICROSCOPE (Model C) vs LAGEOS-2 dominance intervals on Ms in [3e5, 1e16] GeV:
    mu=1.00e-20 (SSB>1.0e+08): MIC_C > LAG_fit: NONE | MIC_C > LAG_2%: NONE
    mu=1.00e-19 (SSB>1.0e+07): MIC_C > LAG_fit: NONE                   | MIC_C > LAG_2%: [1.0e+07+, 2.05e+07]
    mu=1.00e-18 (SSB>1.0e+06): MIC_C > LAG_fit: [1.0e+06+, 7.10e+06]   | MIC_C > LAG_2%: [1.0e+06+, 2.05e+07]
    mu=1.00e-16 (SSB>1.0e+04): MIC_C > LAG_fit: [4.59e+05, 7.10e+06]   | MIC_C > LAG_2%: [3.24e+05, 2.05e+07]
    mu=1.00e-15 (SSB>1.0e+03): MIC_C > LAG_fit: [4.59e+05, 7.11e+06]   | MIC_C > LAG_2%: [3.24e+05, 2.06e+07]
    mu=1.00e-14 (SSB>1.0e+02): MIC_C > LAG_fit: [4.35e+05, 8.22e+06]   | MIC_C > LAG_2%: [3.12e+05, 2.41e+07]
    mu=2.25e-14 (SSB>4.4e+01): MIC_C > LAG_fit: [3.02e+05, 4.42e+07]   | MIC_C > LAG_2%: [3.00e+05, 1.58e+08]
    mu=1.00e-13 (SSB>1.0e+01): MIC_C > LAG_fit: [3.79e+05, 1.22e+07]   | MIC_C > LAG_2%: [3.00e+05, 3.67e+07]
    mu=3.00e-13 (SSB>3.3e+00): MIC_C > LAG_fit: [3.00e+05, 3.99e+08]   | MIC_C > LAG_2%: [3.00e+05, 1.24e+09]
    mu=6.00e-13 (SSB>1.7e+00): MIC_C > LAG_fit: [3.00e+05, 8.37e+10]   | MIC_C > LAG_2%: [3.00e+05, 2.57e+11]
    mu=1.00e-12 (SSB>1.0e+00): MIC_C > LAG_fit: [3.00e+05, 9.35e+13]   | MIC_C > LAG_2%: [3.00e+05, 2.86e+14]

  Housing-model dependence of MIC = LAG crossings at mu=1e-16 eV:
    Model A (bare) : MIC=LAG_fit at ['6.78e+06'] | MIC=LAG_2% at ['1.85e+07']
    Model C_thin   : MIC=LAG_fit at ['4.10e+05', '7.12e+06'] | MIC=LAG_2% at ['2.96e+05', '2.05e+07']
    Model C (1cm)  : MIC=LAG_fit at ['4.59e+05', '7.10e+06'] | MIC=LAG_2% at ['3.24e+05', '2.05e+07']
    Model D (heavy): MIC=LAG_fit at ['8.36e+05', '6.74e+06'] | MIC=LAG_2% at ['5.55e+05', '2.06e+07']

  Exact LLR overtaking LAGEOS-2 thresholds in the cislunar gap:
    mu=3.00e-17: LLR=LAG_fit at ['2.18e+15'] | LLR=LAG_2% at ['7.18e+14']
    mu=1.00e-16: LLR=LAG_fit at ['7.09e+14'] | LLR=LAG_2% at ['2.17e+14']
    mu=3.00e-16: LLR=LAG_fit at ['2.96e+14'] | LLR=LAG_2% at ['5.13e+13']
    mu=1.00e-15: LLR=LAG_fit at ['2.14e+14'] | LLR=LAG_2% at ['2.76e+13']
    mu=3.00e-15: LLR=LAG_fit at ['2.68e+14', '2.84e+14'] | LLR=LAG_2% at ['2.20e+14', '3.90e+14']

  Ms-dependent LAGEOS-2 sign-flip notch mu_notch(Ms):
    Ms=1e+06 GeV: mu_notch = 2.3310e-14 eV (m_inf * a_LAG = 2.032)
    Ms=1e+08 GeV: mu_notch = 2.2853e-14 eV (m_inf * a_LAG = 1.992)
    Ms=1e+11 GeV: mu_notch = 2.2485e-14 eV (m_inf * a_LAG = 1.960)
    Ms=1e+13 GeV: mu_notch = 1.9755e-14 eV (m_inf * a_LAG = 1.722)
    Ms=1e+14 GeV: mu_notch = 8.0409e-15 eV (m_inf * a_LAG = 0.701)

  High-mu transitions (cutoff-free log-space):
    mu=6.0e-13, Ms=1e11: LAG_fit=-51.04 > MIC_C=-51.20 > LAG_2%=-52.01
    mu=1.0e-12, Ms=1e11: MIC_C=-51.38, LAG_fit=-57.32 (valid > EFT=-63.30)
    Universal MIC_C > LAG_fit across all valid Ms: mu >= 1.07e-12 eV (vs LAG_2%: mu >= 1.01e-12 eV)
    Vacuum-exterior LAGEOS-2 EFT-floor cutoff (zero valid Ms above): mu_fit = 1.3697e-12 eV, mu_2% = 1.3124e-12 eV
    MIC_C upper Ms EFT reach: 3.55e+14 GeV (mu=1e-12), 1.67e+14 GeV (mu=1.5e-12), 3.98e+13 GeV (mu=2.5e-12)
  -> PASS (all dominance intervals, crossovers, and high-mu transitions verified)

[CHECK 6] Dual Source-Purity Diagnostics (Thermosphere & Plasmasphere) & Systematics
  6a. MICROSCOPE (h=722.8 km, Ms=2e6) & Cutoff-Free LAGEOS-2 (h=5791 km, Ms=1e11 & peak 1.8e7):
    mu [eV] | lam_C[km] | MIC(2e6) |  MIC_vac |   w_th/w |  76/sm | LAG(1e11) | LAG(1.8e7) | w_pl/w(1e11)
   1.00e-14 |   13953.1 |   -37.70 |   -37.64 | 3.37e-02 |  0.994 |   -47.70- |    -40.21- |     2.73e-14
   2.25e-14 |    6201.4 |   -36.80 |   -36.74 | 6.88e-03 |  0.994 |   -49.73+ |    -40.74- |     8.13e-15
   1.00e-13 |    1395.3 |   -34.87 |   -34.82 | 4.28e-04 |  0.995 |   -45.25+ |    -37.75+ |     7.70e-15
   3.00e-13 |     465.1 |   -33.39 |   -33.42 | 8.90e-05 |  1.002 |   -46.87+ |    -39.31+ |     3.09e-12
   6.00e-13 |     232.6 |   -32.79 |   -32.97 | 7.01e-05 |  1.014 |   -51.04+ |    -43.41+ |     1.93e-07
   1.00e-12 |     139.5 |   -32.80 |   -33.14 | 1.37e-04 |  1.028 |   -57.32+ |    -49.58+ |     1.13e+00
   1.20e-12 |     116.3 |   -32.93 |   -33.35 | 2.26e-04 |  1.033 |   -60.57+ |    -52.78+ |     3.17e+03
   1.37e-12 |     101.8 |   -33.08 |   -33.56 | 3.64e-04 |  1.038 |     ---   |      ---   |     2.84e+06
   1.50e-12 |      93.0 |   -33.21 |   -33.73 | 5.36e-04 |  1.042 |     ---   |      ---   |     5.24e+08
   2.00e-12 |      69.8 |   -33.79 |   -34.48 | 2.69e-03 |  1.065 |     ---   |      ---   |     3.10e+17
   2.50e-12 |      55.8 |   -34.45 |   -35.31 | 1.52e-02 |  1.129 |     ---   |      ---   |     2.08e+26
   3.00e-12 |      46.5 |   -35.14 |   -36.20 | 8.59e-02 |  1.369 |     ---   |      ---   |     1.52e+35
   3.50e-12 |      39.9 |   -35.81 |   -37.12 | 3.59e-01 |  2.276 |     ---   |      ---   |     1.17e+44

  6b. LAGEOS-2 Plasmasphere Source-Purity Ratio w_pl / w_Earth (Carpenter & Anderson 1992, n_e=2850 cm^-3):
    mu=3.00e-13: Ms=1e+07:2.49e-04 | Ms=1e+09:2.88e-08 | Ms=1e+11:3.09e-12 | Ms=1e+13:1.11e-15 | Ms=1e+14:1.34e-15
    mu=6.00e-13: Ms=1e+07:1.28e+01 | Ms=1e+09:1.69e-03 | Ms=1e+11:1.93e-07 | Ms=1e+13:3.19e-10 | Ms=1e+14:3.60e-10
    mu=8.00e-13: Ms=1e+07:2.53e+04 | Ms=1e+09:3.67e+00 | Ms=1e+11:4.37e-04 | Ms=1e+13:1.39e-06 | Ms=1e+14:1.47e-06
    mu=1.00e-12: Ms=1e+07:5.73e+07 | Ms=1e+09:9.10e+03 | Ms=1e+11:1.13e+00 | Ms=1e+13:5.78e-03 | Ms=1e+14:6.01e-03
    mu=1.05e-12: Ms=1e+07:4.01e+08 | Ms=1e+09:6.51e+04 | Ms=1e+11:8.17e+00 | Ms=1e+13:4.64e-02 | Ms=1e+14:4.80e-02
    mu=1.12e-12: Ms=1e+07:6.16e+09 | Ms=1e+09:1.03e+06 | Ms=1e+11:1.31e+02 | Ms=1e+13:8.53e-01 | Ms=1e+14:8.79e-01
    mu=1.20e-12: Ms=1e+07:1.41e+11 | Ms=1e+09:2.45e+07 | Ms=1e+11:3.17e+03 | Ms=1e+13:2.38e+01 | Ms=1e+14:2.44e+01

  6c. Systematic & Housing-Model Sensitivity Summary:
    mu=1.0e-16, Ms=3e+05: Bare(A)=-39.058, C_thin=-43.799, Nom(C)=-44.101, Heavy(D)=-46.326, Corr(r=1)=-44.174, HomogVac=-43.983, IP_rho=-44.122
    mu=1.0e-16, Ms=3e+07: Bare(A)=-46.142, C_thin=-46.044, Nom(C)=-46.044, Heavy(D)=-46.037, Corr(r=1)=-46.155, HomogVac=-46.003, IP_rho=-46.044
    mu=1.0e-19, Ms=1e+09: Bare(A)=-58.209, C_thin=-58.109, Nom(C)=-58.108, Heavy(D)=-58.099, Corr(r=1)=-58.219, HomogVac=-58.096, IP_rho=-58.110
    mu=1.0e-15, Ms=1e+07: Bare(A)=-42.212, C_thin=-42.136, Nom(C)=-42.137, Heavy(D)=-42.156, Corr(r=1)=-42.249, HomogVac=-42.089, IP_rho=-42.137
    mu=1.0e-13, Ms=2e+06: Bare(A)=-34.432, C_thin=-34.820, Nom(C)=-34.867, Heavy(D)=-35.266, Corr(r=1)=-34.979, HomogVac=-34.823, IP_rho=-34.867
    mu=1.0e-12, Ms=2e+06: Bare(A)=-32.367, C_thin=-32.755, Nom(C)=-32.803, Heavy(D)=-33.202, Corr(r=1)=-32.914, HomogVac=-33.144, IP_rho=-32.803
    mu=2.5e-12, Ms=2e+06: Bare(A)=-34.011, C_thin=-34.398, Nom(C)=-34.446, Heavy(D)=-34.845, Corr(r=1)=-34.558, HomogVac=-35.312, IP_rho=-34.446

=========================================================================
ALL CHECKS PASSED (exit 0). Total runtime: 43.20 s
=========================================================================
```

## Sources

All sources below were downloaded and inspected directly:

1. **Burrage, C. & Sakstein, J. (2018)**, *Tests of chameleon gravity*, Living Rev. Relativ. **21**, 1, DOI: `https://doi.org/10.1007/s41114-018-0011-x`, `https://arxiv.org/abs/1709.09071` (note: `1711.02071` resolves to an unrelated planetary paper; `1709.09071` is the Living Review eprint).
2. **Feleppa, F., de Graaf, W. M., Brax, P. & Lambiase, G. (2026)**, *Bounds on Screened Dark Energy from Near-Earth Space-Based Measurements*, Phys. Rev. Lett. **136**, 101002, DOI: `https://doi.org/10.1103/gss2-qpp1`, `https://arxiv.org/abs/2511.08448`.
3. **Feleppa, F., de Graaf, W. M., Brax, P. & Lambiase, G. (2026)**, *Erratum: Bounds on Screened Dark Energy from Near-Earth Space-Based Measurements*, Phys. Rev. Lett. **137**, 219901(E), DOI: `https://doi.org/10.1103/881c-mqjr`, `https://harvest.aps.org/v2/journals/articles/10.1103/881c-mqjr/fulltext`.
4. **Fischer, H., Käding, C. & Pitschmann, M. (2024)**, *Screened Scalar Fields in the Laboratory and the Solar System*, Universe **10**(7), 297, `https://www.mdpi.com/2218-1997/10/7/297`, `https://arxiv.org/abs/2405.14638`.
5. **Dvorak, A., Obigane, K., Lemmel, H., Jenke, T. & Sponar, S. (2026)**, *Experimental test of scalar-field based dark energy models using neutron interferometry*, `https://arxiv.org/abs/2606.03440`.
6. **Jenke, T. et al. (2021)**, *Gravity Resonance Spectroscopy and Dark Energy Symmetron Fields*, Eur. Phys. J. Spec. Top. **230**, 1131, `https://arxiv.org/abs/2012.07472`.
7. **Li, X. & Zhu, K.-D. (2026)**, *Double-sphere enhanced optomechanical spectroscopy constrains symmetron dark energy*, `https://arxiv.org/abs/2603.05090`.
8. **Touboul, P. et al. [MICROSCOPE Collaboration] (2022)**, *MICROSCOPE Mission: Final Results of the Test of the Equivalence Principle*, Phys. Rev. Lett. **129**, 121102 (`https://arxiv.org/abs/2209.15487`), and *Result of the MICROSCOPE Weak Equivalence Principle test*, Class. Quantum Grav. **39**, 204009 (`https://arxiv.org/abs/2209.15488`).
9. **Liorzou, F. et al. [MICROSCOPE Collaboration] (2022)**, *MICROSCOPE instrument description and validation*, Class. Quantum Grav. **39**, 204002, `https://arxiv.org/abs/2012.11232`.
10. **Robert, A. et al. [MICROSCOPE Collaboration] (2022)**, *MICROSCOPE Satellite and its Drag-Free and Attitude Control System*, Class. Quantum Grav. **39**, 204003, `https://arxiv.org/abs/2012.06479`.
11. **Touboul, P., Rodrigues, M. et al. [MICROSCOPE Collaboration] (2017, 2019, 2022)**, First results and mission analysis: `https://arxiv.org/abs/1712.01176`, `https://arxiv.org/abs/1909.10598`, `https://arxiv.org/abs/2012.06472`.
12. **Bergé, J. et al. (2018)**, *MICROSCOPE Mission: First Constraints on the Violation of the Weak Equivalence Principle by a Light Scalar Dilaton*, Phys. Rev. Lett. **120**, 141101 (`https://arxiv.org/abs/1712.00483`); *Interpretation of geodesy experiments in non-Newtonian theories of gravity*, Phys. Rev. D **98**, 064024 (`https://arxiv.org/abs/1808.00340`).
13. **Pernot-Borràs, M., Bergé, J., Brax, P. & Uzan, J.-P. (2019–2022)**, MICROSCOPE nested-cylinder chameleon/Yukawa analyses: Phys. Rev. D **100**, 084006 (`https://arxiv.org/abs/1907.10546`), Phys. Rev. D **101**, 124056 (`https://arxiv.org/abs/2004.08403`), Class. Quantum Grav. **39**, 204005 (`https://arxiv.org/abs/2102.00022`), Phys. Rev. D **103**, 064070 (`https://arxiv.org/abs/2102.00023`).
14. **Lucchesi, D. M. & Peron, R. (2010)**, *Accurate Measurement in the Field of the Earth of the General-Relativistic Precession of the LAGEOS II Pericenter and New Constraints on Non-Newtonian Gravity*, Phys. Rev. Lett. **105**, 231103, `https://arxiv.org/abs/1106.2905`.
15. **Lucchesi, D. M. et al. (2018)**, *Satellite Laser Ranging and General Relativity measurements in the field of the Earth: state of the art and perspectives*, `https://arxiv.org/abs/1809.07992` (Table 2, flight LAGEOS-2 principal moments of inertia).
16. **Adelberger, E. G., Heckel, B. R. & Nelson, A. E. (2003)**, *Tests of the Gravitational Inverse-Square Law*, Annu. Rev. Nucl. Part. Sci. **53**, 77, `https://arxiv.org/abs/hep-ph/0307284` (Sec. 5.3, LLR anomalous lunar perigee precession bound).
17. **Carpenter, D. L. & Anderson, R. R. (1992)**, *An ISEE/whistler model of equatorial electron density in the magnetosphere*, J. Geophys. Res. **97**, 1097, DOI: `https://doi.org/10.1029/91JA01548`.
18. **Additional laboratory & astrophysical references (abstracts verified)**: Zhang *et al.* (2016) `https://arxiv.org/abs/1603.09450`; Sakstein (2018) `https://arxiv.org/abs/1710.03156`; Zhang *et al.* (2019) `https://arxiv.org/abs/1906.10791`; Upadhye (2013) `https://arxiv.org/abs/1210.7804`; Chiow & Yu (2019) `https://arxiv.org/abs/1911.00441`; Elder *et al.* (2020) `https://arxiv.org/abs/1912.10015`; Högås & Mörtsell (2023) `https://arxiv.org/abs/2303.12827`; Panda *et al.* (2024) `https://arxiv.org/abs/2310.01344`; Banks *et al.* (2025) `https://arxiv.org/abs/2511.09750`.

## Comparison with known results

- **Earlier submissions on PC-2829**: **0 earlier competing submissions** confirmed via the GitHub API on `OpenRSI-Foundation/physics-commons` (only our own revision target issue #12778 exists).
- **Direct side-by-side comparison with the best published bounds** ($\log_{10}\lambda_{\max}$ excluding $\lambda_{\mathrm{EFT,min}} \le \lambda \le \lambda_{\max}$, with $\rho_\infty = 10^{-6}\,\mathrm{eV}^4$; `---` indicates outside the published validity domain or below $\lambda_{\mathrm{EFT,min}}$; explicit $M_s = 3\times 10^5$ and $3\times 10^7\,\mathrm{GeV}$ rows included):

| $(\mu\text{ [eV]},\, M_s\text{ [GeV]})$ | $\log_{10}\lambda_{\mathrm{EFT}}$ | Best Published (Valid Domain) | MICROSCOPE Joint (A / $\mathrm{C}_{\mathrm{thin}}$ / C / D) | Nonlinear LAGEOS-2 (Fit / $2\%$ $J_2$) | Nonlinear LLR | Dominant Probe (Fit / $2\%$) & Advance |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| $(10^{-22},\, 10^{11})$ | $-83.31$ | $-63.79$ (`881c-mqjr` Fig. 2) | $-72.20 / -72.10 / -72.10 / -72.09$ | **$-63.80$** / $-64.77$ | $-70.60$ | **LAG / LAG** — Reproduces Erratum Fig. 2 within $0.0043\,\mathrm{dex}$ |
| $(10^{-20},\, 10^{9})$ | $-75.31$ | $-55.79$ (massless PPN) | $-60.21 / -60.11 / -60.11 / -60.10$ | **$-55.80$** / $-56.77$ | $-66.59$ | **LAG / LAG** — No SSB for $M_s \le 10^8\,\mathrm{GeV}$; LAG wins everywhere |
| $(10^{-19},\, 10^{11})$ | $-77.30$ | $-57.79$ (`881c-mqjr` Fig. 2) | $-66.19 / -66.09 / -66.09 / -66.08$ | **$-57.79$** / $-58.77$ | $-64.60$ | **LAG / LAG** — Reproduces Erratum Fig. 2 within $0.0043\,\mathrm{dex}$ |
| $(10^{-19},\, 10^{14})$ | $-83.30$ | $-63.79^\dagger$ (homog. PPN extrap.) | $-77.80 / -77.70 / -77.70 / -77.69$ | **$-64.59$** / $-65.56$ | $-66.93$ | **LAG / LAG** — Corrects Erratum for PREM Earth unscreening ($-0.80\,\mathrm{dex}$) |
| $(10^{-16},\, 3\times 10^5)$ | $-60.26$ | `---` (outside Erratum $M_s,\mu$) | $-39.06 / -43.80 / -44.10 / -46.33$ | **$-42.87$** / **$-43.84$** | $-58.36$ | **LAG / LAG** (Model C/D; housing-dependent: C–D spread $2.22\,\mathrm{dex}$) |
| $(10^{-16},\, 2\times 10^6)$ | $-61.90$ | `---` (outside Erratum $M_s,\mu$) | $-41.51 / -41.89 /$ **$-41.94$** $/ -42.34$ | $-43.06$ / $-44.03$ | $-58.36$ | **MIC / MIC** — Beats composite-screened LAG by $+1.12\,\mathrm{dex}$ ($+2.09$ vs. $2\%$) |
| $(10^{-16},\, 3\times 10^7)$ | $-64.26$ | `---` (outside Erratum $M_s,\mu$) | $-46.14 / -46.04 / -46.04 / -46.04$ | **$-44.74$** / **$-45.71$** | $-58.36$ | **LAG / LAG** — Housing-independent ($<0.01\,\mathrm{dex}$); LAG beats MIC by $+1.30\,\mathrm{dex}$ |
| $(10^{-16},\, 3\times 10^{14})$ | $-78.26$ | `---` (Earth unscreening) | $-74.23 / -74.13 / -74.13 / -74.12$ | **$-60.92$** / $-61.89$ | **$-61.64$** | **LAG / LLR** — LAG fit still beats LLR by $+0.72\,\mathrm{dex}$; LLR overtakes fit at $7.09\times 10^{14}\,\mathrm{GeV}$ |
| $(10^{-15},\, 10^{15})$ | $-77.30$ | `---` (Mercury fails; unscreened) | $-75.30 / -75.20 / -75.20 / -75.19$ | $-62.18$ / $-63.15$ | **$-60.75$** | **LLR / LLR** — LLR overtakes fit at $2.14\times 10^{14}\,\mathrm{GeV}$ ($+1.43\,\mathrm{dex}$ at $10^{15}$) |
| $(2.25\times 10^{-14},\, 2\times 10^6)$ | $-57.20$ | `---` (PPN invalid: $m_\infty a = 1.96$) | $-36.36 / -36.75 /$ **$-36.80$** $/ -37.19$ | $-39.34$ / $-40.31$ | `---` | **MIC / MIC** — Smoothly fills LAGEOS-2 sign-flip notch |
| $(1.0\times 10^{-13},\, 10^{11})$ | $-65.30$ | `---` (open gap, $m_\infty a = 8.7$) | $-53.14 / -53.04 / -53.04 / -53.03$ | **$-45.25$** / **$-46.22$** | `---` | **LAG / LAG** — Positive Yukawa branch excludes $20.0\,\mathrm{dex}$ of valid EFT $\lambda$ |
| $(6.0\times 10^{-13},\, 10^{11})$ | $-63.74$ | `---` (open gap, $\lambda_C = 233\,\mathrm{km}$) | $-51.30 / -51.20 / -51.20 / -51.19$ | **$-51.04$** / $-52.01$ | `---` | **LAG / MIC** — LAG fit slightly stronger than MIC; MIC wins for $M_s \le 8.37\times 10^{10}\,\mathrm{GeV}$ |
| $(1.0\times 10^{-12},\, 2\times 10^6)$ | $-53.90$ | `---` (open gap, $\lambda_C = 140\,\mathrm{km}$) | $-32.37 / -32.75 /$ **$-32.80$** $/ -33.20$ | $-48.23^*$ / $-49.20^*$ | `---` | **MIC / MIC** — Excludes **$21.1\,\mathrm{dex}$** ($+15.4\,\mathrm{dex}$ over vacuum-exterior LAG) |
| $(1.0\times 10^{-12},\, 10^{11})$ | $-63.30$ | `---` (open gap, $\lambda_C = 140\,\mathrm{km}$) | $-51.48 / -51.38 /$ **$-51.38$** $/ -51.37$ | $-57.32^*$ / $-58.29^*$ | `---` | **MIC / MIC** — Cutoff-free LAG still valid ($w_{\mathrm{pl}}/w = 1.13$), $5.94\,\mathrm{dex}$ below MIC |
| $(1.5\times 10^{-12},\, 2\times 10^6)$ | $-53.55$ | `---` (open gap, $\lambda_C = 93\,\mathrm{km}$) | $-32.78 / -33.16 /$ **$-33.21$** $/ -33.61$ | `---` ($< \lambda_{\mathrm{EFT}}$) | `---` | **MIC (sole probe)** — Excludes **$20.3\,\mathrm{dex}$**; LAG below EFT for all $M_s$ |
| $(2.5\times 10^{-12},\, 2\times 10^6)$ | $-53.11$ | `---` (open gap, $\lambda_C = 56\,\mathrm{km}$) | $-34.01 / -34.40 /$ **$-34.45$** $/ -34.85$ | `---` ($< \lambda_{\mathrm{EFT}}$) | `---` | **MIC (sole probe)** — Excludes **$18.7\,\mathrm{dex}$** ($w_{\mathrm{th}}/w = 1.5\%$) |

$^\dagger$Feleppa *et al.* Erratum Fig. 2 plots only $10.5 \le \log_{10}(M_s/\mathrm{GeV}) \le 11.5$; extrapolating their screened-Earth PPN formula to $M_s = 10^{14}\,\mathrm{GeV}$ overstates LAGEOS-2 by $+0.80\,\mathrm{dex}$ due to PREM Earth unscreening above $M_{\mathrm{scr},\oplus} = 1.57\times 10^{14}\,\mathrm{GeV}$.
$^*$Cutoff-free vacuum-exterior LAGEOS-2 bound (above $\lambda_{\mathrm{EFT,min}}$, but with plasmaspheric contamination $w_{\mathrm{pl}}/w_{\mathrm{Earth}} = 1.13$ at $M_s = 10^{11}\,\mathrm{GeV}$ and $> 10^7$ at $2\times 10^6\,\mathrm{GeV}$).

### Summary of What Is Genuinely New

1. **First symmetron exclusion contours from MICROSCOPE flight data (both SUEP and SUREF)**, solved via a 2D axisymmetric nonlinear PDE coupled to a PREM Earth + atmosphere nonlinear BVP, with complete sourcing of published T-SAGE geometry and transparent 5-model bracketing separating the housing-model-dependent low-$M_s$ regime ($M_s \lesssim 3\times 10^6\,\mathrm{GeV}$) from the housing-independent regime ($M_s \ge 10^7\,\mathrm{GeV}$, $< 0.02\,\mathrm{dex}$ spread).
2. **Discovery of nested-cylinder scalar Faraday shielding in SUREF (Pt/Pt)**, turning MICROSCOPE's identical-composition reference sensor into its single strongest symmetron detector (31%–39% larger $\Delta Q_X$ than SUEP for $M_s \ge 2\times 10^6\,\mathrm{GeV}$).
3. **First cutoff-free finite-range nonlinear extension of LAGEOS-2 and LLR beyond $m_\infty R_{\mathrm{orb}} \ll 1$** using exact log-space Yukawa continuation and realistic layered planetary/satellite structure, revealing Earth's atmospheric screening radius boost ($+69\text{ to }+172\,\mathrm{km}$), the $M_s$-dependent LAGEOS-2 sign-flip notch, the exact $\mu$-dependent cislunar LLR overtaking curve, and the exact high-$\mu$ transition where MICROSCOPE universally beats LAGEOS-2 ($\mu \ge 1.07\times 10^{-12}\,\mathrm{eV}$) and becomes the unconditional sole probe ($\mu \in [1.37\times 10^{-12},\, 2.5\times 10^{-12}]\,\mathrm{eV}$).
4. **Quantitative mapping of the remaining open sub-gap** ($3\times 10^{-12}\,\mathrm{eV} \lesssim \mu \lesssim 10^{-5}\,\mathrm{eV}$), bounded on the orbital side by the thermospheric source-purity crossover ($w_{\mathrm{th}}/w \gtrsim 0.36$ at $\mu \ge 3.5\times 10^{-12}\,\mathrm{eV}$) and on the terrestrial side by laboratory vacuum-chamber screening.
