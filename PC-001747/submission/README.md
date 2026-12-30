# PC-001747: Kinetic Heating and Acceleration of Minor Ions in Solar Coronal Holes

**Problem:** Physics Commons **PC-1747** (Plasma physics › Space & solar plasmas · status: `partially_resolved`)  
**Claim:** `partial result`  
**GitHub Issue:** OpenRSI-Foundation/physics-commons `#11668` (Revision Round 2)

## Overview

This submission evaluates a **parameterized family of coupled multi-ion 1D-$r \times$ 2V gyrotropic Fokker–Planck models + 3D axisymmetric LOS radiative transfer** across polar coronal-hole backgrounds (Model C: Cranmer et al. 1999 + Kopp–Holzer; Model R: Doyle et al. 1999 + Banaszkiewicz et al. 1998 DQCS), confronting oblique vs. parallel/hybrid ion-cyclotron turbulence (with active warm-plasma multi-ion depletion and Cranmer, van Ballegooijen & Edgar 2007 damped Alfvén wave-action transport), multi-regime stochastic heating (Chandran 2010; Johnston, Squire & Meyrand 2025), and isotropic thermal-pressure outflows (Raouafi & Solanki 2006) against **three SOHO/UVCS polar coronal-hole O VI + Mg X datasets** (H I Ly$\alpha$ excluded):

- **36-obs subset ($\text{dof}=35$, scatter floor $33.65$):** 14 simultaneous O VI $(V_{1/e}, \mathcal{R})$ pairs from Cranmer, Panasyuk & Kohl (2008) Table 1 ($2.07\text{--}3.63\,R_\odot$) + 8 Mg X widths ($1.35\text{--}2.00\,R_\odot$).
- **68-obs $r \ge 2.0\,R_\odot$ slice ($\text{dof}=67$, scatter floor $97.38$):** 29 O VI $V_{1/e}$ + 31 O VI $\mathcal{R}$ + 8 Mg X.
- **110-obs full compilation ($\text{dof}=109$, strict $\Delta z \le 0.015\,R_\odot$ scatter floor $288.95$, data-derived replicate floor $f_{\rm rep} = [8.1\%, 0.0\%, 6.7\%]$):** all 50 O VI $V_{1/e}$ + 52 O VI $\mathcal{R}$ from Cranmer et al. (2008) Fig. 1 (53-point compilation combining Kohl et al. 1998, Cranmer et al. 1999, Antonucci et al. 2000, and Table 1) + 8 Mg X.

Free wave amplitudes are optimized **separately inside `verify.py` for all 27 parameterized models across all 4 dataset objectives** (`36-obs`, `68-obs`, `110-obs` $f_{\rm rep}$, and `110-obs` published raw errors; 108 global fits total, plus 3 nominal parameter-free stochastic runs).

## Main Quantitative Findings (Strictly Limited to Parameterized Models Tested)

1. **None of the tested parameterized models achieves an acceptable formal fit under published errors:** Best separately fitted chi-squares are $\chi^2_{36} = 152.5$ (`C07-R50-O4`, $\chi^2/\text{dof}=4.36$, Birge $s=2.09$, $f_{\rm misfit}=15.14\%$); $\chi^2_{68} = 278.3$ (`C07-R50-O`, $\chi^2/\text{dof}=4.15$, $s=2.04$, $f_{\rm misfit}=11.99\%$); $\chi^2_{110,\rm raw} = 863.5$ (`C07-C20-O`, $\chi^2/\text{dof}=7.92$); and $\chi^2_{110,\rm rep} = 206.4$ (`C07-C20-P`, $\chi^2/\text{dof}=1.89$, $s=1.38$, $f_{\rm misfit}=11.22\%$).
2. **Oblique vs. parallel ion-cyclotron spectra remain statistically unresolved:** On 68-obs with refitted amplitudes, `C07-R50-O` ($\eta_O=3.2$) drops to $278.3$ ($0.862\times$) and `C07-R50-O4` to $280.2$ ($0.854\times$), beating `C07-R50-P` ($283.3$, $0.877\times$); oblique also gives lower total $\chi^2_{68}$ in `C07-C25` ($345.6$ vs. $348.5$) and `C07-C37` ($368.7$ vs. $375.5$), while parallel is lower in `C07-C20` ($323.8$ vs. $324.3$) and `LawC` ($405.8$ vs. $408.3$). On O VI alone (28-pt and 60-pt), parallel lowers $\chi^2$ in every damped/`LawC` pair while oblique reduces Mg X $2.00\,R_\odot$ overshoots. Under Birge rescaling, paired differences are small across all three datasets ($|\Delta\chi^2_{\rm Birge}| \le 2.69$ on 36-obs, $\le 1.62$ on 68-obs, $\le 2.97$ on 110-obs; $\Delta\chi^2_{\rm sys} = -0.25$ on `C07-C20` 110-obs), and multi-ion + $\mathrm{He}^{2+}$ power stays $<100\%$ of $\epsilon_{\rm turb}(30\text{ Mm})$ for both ($43.9\text{--}57.2\%$ oblique, $67.7\text{--}88.6\%$ parallel).
3. **Refitted 110-obs radial-profile tradeoff & universal $1.35\,R_\odot$ Mg X deficit:** Refitting amplitudes to 110-obs lowers $\chi^2_{110,\rm rep}$ of `C07-R50` from $556.9\text{--}587.3$ to $264.7\text{--}270.3$ ($0.637\text{--}0.655\times$, beating undamped Model C's $279.2\text{--}292.2$), `C07-C37` to $286.1\text{--}290.7$ ($0.615\text{--}0.628\times$), and `LawC` to $286.6\text{--}289.7$ ($0.605\text{--}0.623\times$), showing $83\%\text{--}87\%$ of the earlier gap to `C07-C20` ($206.4\text{--}209.4$) came from reusing 36-obs amplitudes. The genuine residual penalty ($\Delta\chi^2_{\rm sys} = +27\text{ to }+55$) is a moderate inner-vs-outer O VI slope tradeoff, while all 27 refitted 1D models still miss $1.35\,R_\odot$ Mg X ($43.1\text{--}71.9$ vs. observed $90.0\text{--}100.5\text{ km s}^{-1}$).
4. **Robust conclusions surviving separate amplitude fits and misfit-aware error models:** Exact continuity-balanced acceleration thresholds ($66.22 / 46.95\text{ MK}$ at $R_T=5,1$; $55.73 / 39.51\text{ MK}$ with WKB $a_{\rm pond}=+9.84\text{ m s}^{-2}$); strong disfavoring of purely isotropic heating (`M5-C`/`M5-R`: $\Delta\chi^2_{\rm sys} = +37.4\text{ to }+127.1$ across all 3 datasets, failing $\mathcal{R}$) and stochastic heating (`M4`: nominal fails $u_{\mathrm{O}^{5+}}>u_p$; fitted `M4b`/`M4c` lag by $\Delta\chi^2_{\rm sys} = +21.0\text{ to }+100.0$); and direct non-Maxwellian 2D VDF shifts of $-25.76\% / -17.06\%$ in $\mathcal{R}$ at $2.56 / 3.08\,R_\odot$.

## Files

- [`SOLUTION.md`](SOLUTION.md) — Full derivation, separately refitted verification tables across 36/68/110 observables, misfit-aware error models, sources, and literature comparison (all GitHub-displayed sections verified below truncation limits).
- [`verify.py`](verify.py) — Standalone verification and global amplitude-optimization suite (`python3 -W error verify.py`, stdlib + `numpy` + `scipy` only, zero network, multiprocessing capped $\le 16$ workers, exit code `0`, runtime `87.3 s`).
- [`CHANGES.md`](CHANGES.md) — Point-by-point Revision Round 2 summary with exact old vs. new tables and updated public issue metadata.

## How to Reproduce

```bash
python3 -W error verify.py
```

Requires only Python 3, `numpy`, and `scipy` (no network access or external data files).
