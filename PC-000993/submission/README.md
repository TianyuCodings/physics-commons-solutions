# PC-000993: Energy Budget for Heating and Accelerating the Solar Wind

## Summary

This submission establishes a **closed 3-species ($p + \alpha + e$) gyrotropic-CGL + second-order MHD wave + conductive/turbulent electron energy and momentum budget** for the inner-heliospheric solar wind ($10\text{--}215\,R_\odot$), verified to machine precision ($<10^{-12}$) and tested across Dakeyo et al. (2022) Wind Families A–E, five published tracked Parker Solar Probe (PSP)–Solar Orbiter (SolO)–Wind streams (Rivera et al. 2024, 2025, 2026; Badman et al. 2026), 1 au Wind electron heat-flux benchmarks (Salem et al. 2023), turbulent heating/anisotropy studies (Bourouaine et al. 2024; Bandyopadhyay et al. 2020; Berriot et al. 2026), and a transparent what-if sensitivity study on Dakeyo et al. (2026b)'s $+56\% \pm 9\%$ statistical energy imbalance.

### Closed Energy-Budget Headline (Zero Double-Counting)

Combining the summed 3-species first law ($\Delta h_{\text{tot}} = H_{\text{tot}} - W_{P,\text{tot}}$) with steady 1D radial momentum balance ($\Delta E_{\text{mech}} = W_{P,\text{tot}} + W_{w,\text{req}}$) gives **one exact closed net mechanical-gain budget** per proton-equivalent mass $m_p$:
$$(-\Delta h_{\text{tot}}) + H_e^{\text{cond}} + H_{\text{ext}} + W_{w,\text{req}} = \Delta E_k^{(3\text{sp})} + \Delta E_g = \Delta E_{\text{mech}},$$
where $H_{\text{tot}} = H_p + H_\alpha + H_e^{\text{req}} = H_e^{\text{cond}} + H_{\text{ext}}$ is total 3-species non-adiabatic heating. Source shares ($s_{\Delta h} + s_{H,\text{cond}} + s_{H,\text{ext}} + s_W \equiv 100\%$) and sink shares ($d_k + d_g \equiv 100\%$) close identically to $100\%$:

- **Dakeyo et al. (2022) Wind Families A–E ($14 \to 215\,R_\odot$, $\Delta E_{\text{mech}} = 395.6 \to 1050.2\,\text{eV}$):**
  - **Sinks ($100.0\%$):** Bulk kinetic gain $d_k = 66.4\% \to 87.3\%$; gravitational lift $d_g = 33.6\% \to 12.7\%$.
  - **Sources ($100.0\%$):** Initial thermal enthalpy release $s_{\Delta h} = 68.9\%$ (A; peak $70.4\%$ in C) $\to 35.7\%$ (E); **total 3-species non-adiabatic heating $s_{H,\text{tot}} = 21.5\text{--}29.6\%$ nominal** (proton-only $s_{H,p} = 3.2\text{--}12.3\%$; conductive $s_{H,\text{cond}} = 26.4\% \to 0.3\%$; external/turbulent $s_{H,\text{ext}} = 3.3\% \to 21.3\text{--}22.8\%$); signed non-thermal momentum-budget closure residual $s_W = +1.4\% \to +42.8\%$.
  - **Propagated uncertainties ($N=5000$ Monte Carlo draws/family):** Combined cross-family $s_{H,\text{tot}}$ envelope is **$15.5\text{--}37.4\%$ at $1\sigma$ ($16\text{--}84\%$)** and **$12.2\text{--}45.0\%$ at $5\text{--}95\%$** (single-index $\pm 0.04$ polytropic shift: $17.1\text{--}35.1\%$ Mode A / $18.7\text{--}35.1\%$ Mode B; alpha variations $\le 1.74\,\text{pp}$; cross-dataset $\gamma_p=\gamma_e=1.28$: $25.7\text{--}50.8\%$; equivalent gross total-energy cross-check $H_{\text{tot}}/(\Delta E_{\text{mech}}+h_2)$: $20.2\text{--}27.1\%$ nominal, $14.8\text{--}33.4\%$ at $1\sigma$).
- **Tracked streams (Rivera et al. 2024, 2025):** Closed source shares give $s_{\Delta h} = 32.6\text{--}47.3\%$, $s_{H,\text{tot}} = 24.8\text{--}32.5\%$ ($s_{H,\text{ext}} = 17.0\text{--}26.0\%$, $s_{H,p} = 9.5\text{--}14.2\%$), and $s_W = +27.9\text{--}+41.3\%$.
- **Momentum-budget non-closure:** Reconciling $W_{w,\text{req}}$ against WKB and empirically damped wave-pressure work reveals a $-117$ to $-132\,\text{eV}$ WKB shortfall ($-236$ to $-257\,\text{eV}$ damped) in Family E versus a $+94$ to $+101\,\text{eV}$ WKB excess ($+39\text{--}46\,\text{eV}$ damped) in Family C.
- **Wave-flux, electron, & Dakeyo+2026b diagnostics:** Resolves the $2\times$ *in situ* wave-flux omission across Rivera+2024/2025/2026 and Badman+2026 with non-ideal $(r_A,\sigma_c)$ sensitivity; proves the electron conductive–turbulent double-counting theorem (Theorem 4) and 3-species constant-$|B|$ switchback cancellation (Theorem 3); and presents a transparent what-if sensitivity diagnostic on Dakeyo+2026b's $+56\% \pm 9\%$ imbalance (respecting App. A.1 SPAN-I calibration by default, leaving a $+23\text{--}31\%$ residual explicitly unresolved).

## Files

- `SOLUTION.md` — Full derivation, closed-budget tables, uncertainty propagation, tracked-stream audit, what-if diagnostic study, verified sources, and literature comparison.
- `verify.py` — Standalone verification script (Python 3 stdlib + `numpy` + `scipy` only, zero network) reproducing every theorem and table in `< 2 s`.
- `CHANGES.md` — Point-by-point Revision Round 2 response with complete old-vs-new tables and verbatim replacement text for GitHub Issue #11626.

## Reproduce

```bash
python3 -W error verify.py
```

Exits `0` in `~1.8 s` with zero warnings and zero external/network dependencies.
