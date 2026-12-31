# PC-006051: Origin and possible connection of the radio synchrotron brightness and anisotropy excesses

**Claim:** `partial result`  
**GitHub Issue:** OpenRSI-Foundation/physics-commons#11825 (Revision Round 2)

## Summary of Results

Five quantitative results decouple unsubtracted ARCADE 2 / LWA1 emission from the LOFAR anisotropy excess, construct an empirically anchored plausibility budget for LOFAR, and narrow the monopole residual:

1. **Decoupling restricted to unsubtracted GHz emission:** Parseval scaling to Vernstrom et al. (2015; 1.75 GHz, $\sigma_{\rm ext}=3.4\pm 1.0$ mK) applies strictly to unsubtracted GHz emission ($S_{\rm peak}(10'',1.75\,\text{GHz})<150\,\mu\text{Jy/beam}$). Known LoTSS sources reproducing Offringa et al. (2022) drop from $6.96/5.41$ to $2.20$–$3.37$ mK once ATLAS subtraction is modeled and match Vernstrom+15 ($6.29$–$6.93$ vs $6.9\pm 0.22$ mK). Attributing Cowie et al. (2023)'s NCP excess to an unsubtracted ARCADE 2 population ($\beta=-2.66$ to $-2.58$) violates Vernstrom+15 by $5.4$–$10.3\times$ ($f_{\rm new}\le 6.3$–$8.6\%$ band-limited; correcting Cowie+23's $1$ mJy vs $1\,\mu\text{Jy}$ limit). For **Offringa+22 Field A**, however, strictly band-limited ($\ell\in[1122.3,4000]$) 1.75 GHz data still allow **$70.7$–$95.8\%$ ($\sim 71$–$96\%$)** of the excess to be an unsubtracted common population; much stronger limits ($f_{\rm new}\le 42.5$–$57.5\%$ at 1.75 GHz, $\le 5.7$–$8.7\%$ at 4.86 GHz) rely on extrapolation above $\ell=4000$ and source sizes $\theta_s\le 60''$.
2. **Internal LOFAR diagnostics:** Cowie+23 jumps $25.14\times$ over Offringa+22 ($11.37$–$11.58\times$ non-frequency) and $17.93\times$ in Field A ($6\to 170$ mJy); Field B sits $3.18\times$ above quiet fields (measuring $1.17$ Jy $=2.92\%$ on 3C 61.1), while $2.2^\circ$–$10^\circ$ cutouts stay invariant, tying Cowie+23 to $>5$ mJy sources/residuals.
3. **Empirically anchored plausibility budget (not a resolution of part (ii)):** Mandal+21 counts + resolution bias span $50.7$–$494.4\%$ of Offringa+22 for $q\in[0.62,1.00]$ ($86.4$–$102.9\%$ at $q=0.80$; V15 disfavors $q=0.62$) and $9.1$–$53.9\%$ ($76.5$ of $418.7\,\text{K}^2$ at $q=0.80$) of Cowie+23's PB mosaic ($\ell=2000$). Closing the gap needs combined WSClean+DI residuals $\epsilon_{\rm eff}=6.72\%$ ($4.66\%$ to 40 Jy; $\epsilon_{\rm DI}=2.17$–$6.10\%$ after error-free WSClean amplification), benchmarked by Field B ($2.92\%$), Cowie Figs. 2–3, Gan+23, and Mertens+20; direct separation requires visibility-level DD re-reduction.
4. **Todarello+24 & 2-halo check:** Known sub-5 mJy 140 MHz sources rise $12\to 36.2$ K ($24.1\%$ of $T_{\rm bts}=150$ K, exceeding the $\ge 20\%$ floor); 100%-RSB $(1.0,0.5)$ models violate Holder (2014) by $1.56$–$7.2\times$ ($b\in[0.5,1+0.84z]$).
5. **Decoupled monopole & 2025–2026 bounds:** Joint fits confirm the excess ($T_R(1\,\text{GHz})=1.291\pm 0.111$ K, $\beta=-2.592\pm 0.035$); Galactic marginalization spans $f_{\rm Gal}=0$–$91\%$ (SC13 $\Delta\chi^2=+10.10$, 8/8 spirals flatter). GINAN lifts 150 MHz $+17\%$ ($201\pm 24$ K), while HERA/EDGES/Dhandha+25 squeeze high-$z$ origins (Dhandha+26 SPH caveat), leaving the monopole origin open.

## Scope & Open Parts Addressed

- **Part (i) (monopole–anisotropy connection):** Decoupled strictly for statistically isotropic extragalactic synchrotron emission remaining unsubtracted in GHz confusion/anisotropy maps ($S_{\rm peak}(10'', 1.75\,\text{GHz}) < 150\,\mu\text{Jy/beam}$ in Vernstrom et al. 2015). Known LoTSS sources reproducing Offringa et al. (2022) are consistent with Vernstrom et al. (2015) once ATLAS subtraction is modeled; Cowie et al. (2023)'s common-origin hypothesis is conditionally refuted both cross-frequency ($5.4$–$10.3\times$, $f_{\rm new}\le 6.3$–$8.6\%$ band-limited) and internally by LOFAR threshold scaling; for Offringa et al. (2022) Field A, strictly band-limited ($\ell\in[1122.3,4000]$) 1.75 GHz data still allow $70.7$–$95.8\%$ as an unsubtracted common population, while stronger limits ($f_{\rm new}\le 42.5$–$57.5\%$ at 1.75 GHz, $\le 5.7$–$8.7\%$ at 4.86 GHz) rely on $\ell>4000$ extrapolation and $\theta_s\le 60''$.
- **Part (ii) (LOFAR anisotropy excess):** Constrained—not fully resolved—via internal LOFAR threshold/field diagnostics and an empirically anchored plausibility budget (Mandal+21 counts, $q\in[0.62,1.00]$ resolution bias, 7-pointing PB mosaic weighting, and few-percent WSClean/DI bright-source residuals benchmarked against Field B, Cowie+23 Figs. 2–3, Gan+23, and Mertens+20), leaving direct visibility-level separation of resolved-source vs DI-calibration residuals open to DD-calibrated re-reduction. Known sub-5 mJy SFGs/AGN ($36.2\,\text{K}$) also exceed Todarello et al. (2024)'s $\ge 20\%$ SDSS cross-correlation floor.
- **Part (iii) (ARCADE 2 / LWA1 monopole residual):** Narrowed via multi-frequency Hessian-covariance fits, Galactic spherical-halo marginalization ($f_{\rm Gal}=0$–$91\%$), and 2025–2026 GINAN radiometry / 21-cm bounds, leaving the ultimate monopole origin open.

## Files

- `SOLUTION.md` — Full write-up with derivations, tables, systematic uncertainties, verification summary, all 38 arXiv references, and comparison with known results.
- `verify.py` — Offline Python 3 verification script reproducing every number and testing every claim.
- `CHANGES.md` — Point-by-point revision log for issue #11825 (including exact replacement text for all GitHub issue fields).
- `README.md` — This overview (kept strictly synchronized with `SOLUTION.md`).

## Reproduce

```bash
python3 -I -W error verify.py
```

Requires Python 3 standard library, `numpy`, and `scipy` only (zero network access, zero external file I/O). Runs in ~7 s (verified in 6.99 s under Python 3.12.16 / NumPy 2.2.6 / SciPy 1.15.3 with exit code 0 and zero warnings).
