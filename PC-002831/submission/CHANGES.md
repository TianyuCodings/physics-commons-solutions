# Revision Log — PC-002831 (Issue #12780)

This document summarizes every methodological, analytical, numerical, and textual change made in response to the two reviewer requests on `OpenRSI-Foundation/physics-commons#12780`. Every revised number below is reproduced verbatim by `/workspace/submission/PC-002831/verify.py` (standalone Python 3 / `numpy` / `scipy`, zero network calls, exit code `0`).

---

## Request 1: Recast Finding 4 (PSR J0337+1715) Against Published DEF Limits in One Unified Statistical Convention

### Summary of What Changed
1. **Explicit credit to published DEF bounds ($0 \le A_2 \le 5$, i.e. $0 \le \beta_0 \le 10$):**
   - Downloaded and directly inspected **Archibald et al. (2018, `arXiv:1807.02059`)** (Fig. 3, $\beta_0 \in [-6, +6]$) and **Voisin et al. (2020, `arXiv:2005.01388`)** (Sec. 5.2 and Figs. 11–12, $\beta_0 \in [-5, +10]$).
   - Recast Finding 4, Tables 1–2, `## Which open part`, and `## Comparison with known results` so that the PSR J0337+1715 Damour–Esposito-Farèse (DEF) bounds across $0 \le A_2 \le 5$ are **explicitly credited to Archibald et al. (2018) and Voisin et al. (2020)** rather than presented as a new pulsar window.
   - Directly benchmarked our relativistic TOV + dilaton ODE against the vector-extracted `WFF1` curve of Voisin et al. (2020) Fig. 11 (signed $2\sigma$ cut $-\Delta < 1.397 \times 10^{-6}$) across $\beta_0 \in [0, 10]$: agreement is **$\le 0.0004\,\text{dex}$ ($0.09\%$)** everywhere (e.g., $-2.7253$ vs. $-2.7256$ at $\beta_0=0$; $-2.8812$ vs. $-2.8808$ at $\beta_0=10$).
2. **Resolved the exact statistical-convention discrepancy ($\omega_{\rm BD} > 140\,000$ vs. previous `1.90e-3` / `1.52e-3`):**
   - In DEF / positive-$A_2$ dilaton gravity ($Q_{\rm NS} < Q_i$, $s_p > 0$), the triple-pulsar SEP signal is **strictly negative**: $\Delta_{\rm th} = -2\beta_{\rm loc}^2 Q_o (Q_i - Q_{\rm NS}) \le 0$.
   - Because Voisin et al. (2020) ($\Delta = (+0.48 \pm 0.945)\times 10^{-6}$) and Voisin et al. (2025) (`PL3`: $(+0.97 \pm 0.781)\times 10^{-6}$; `Planet`: $(+0.51 \pm 0.617)\times 10^{-6}$) all measured positive central values, the previous submission's use of **unsigned** $|\Delta|_{95}$ (`2.29e-6` PL3, `1.46e-6` Planet) tested the unphysical $\Delta > 0$ tail, producing artificially weak limits (`1.91e-3` PL3, `1.53e-3` Planet at $A_2 = 0.01$).
   - By contrast, Voisin et al. (2020) Eq. (32) ($\omega_{\rm BD} > 140\,000 \implies \beta_{\rm loc} < 1.34 \times 10^{-3}$ on `BSk22`, $s_p = 0.149$) used the one-sided 95% CL quantile ($-\Delta < -\mu + 1.645\sigma = 1.074 \times 10^{-6}$, which our script reproduces as $\beta_{\rm loc} < 1.343 \times 10^{-3}$, $\omega_{\rm BD} > 138\,682$).
   - We now evaluate **all** Solar System, Earth-orbit, white-dwarf, pulsar, and galaxy probes in **one unified 95% CL convention**—physical-boundary constrained profile likelihood (**PL95**, $\Delta\chi^2 = 3.8415$ for $\beta_{\rm loc}^2 \ge 0$)—and display a complete 5-convention statistical cross-walk table (`1-sided 95%`, `PL95`, `Bayesian flat-β²`, `Zero-centered 1.96σ`, and `Previous unsigned |Δ|_95`).
3. **Added NASA MESSENGER Sun–Jupiter SEP (Genova et al. 2018) to the unified local baseline:**
   - Added MESSENGER SEP ($\eta = (-6.6 \pm 7.2)\times 10^{-5}$, PL95 $\eta < 8.979 \times 10^{-5}$, $|\Delta_\odot| < 3.161 \times 10^{-10}$, with Jupiter self-screening $Q_{\rm Jup}$, solar binding-energy screening $Q_\odot^{\rm BE}$, and $5.2\,\text{AU}$ Yukawa cutoff) to the local baseline. MESSENGER overtakes Cassini at $A_2 = 1.06$ ($\beta_0 = 2.13$) and dominates local Solar System tests across $1.06 \le A_2 \le 10^{6.67}$ (previously omitted, causing Mercury to set an overly weak crossover at $A_2 = 3.4$).
4. **Scoped Finding 4 strictly to what is genuinely new:**
   - **(i)** Mapping the published $0 \le A_2 \le 5$ PSR J0337+1715 DEF bounds into dilaton $(V_0, \lambda, A_2)$ across small-$x$, large-$x$, and dark-energy slices with verified Milky Way unscreened matching;
   - **(ii)** First DEF/dilaton mapping of the extended **Voisin et al. (2025)** `PL3` and `Planet` posteriors in one unified PL95 convention (showing `PL3` and `Planet` agree to $2.5\%$ once $\Delta \le 0$ is respected and tighten Voisin 2020 by $\sim 23\%$ in $\beta_{\rm loc}$);
   - **(iii)** Extending the relativistic TOV + dilaton ODE beyond Voisin et al. (2020)'s $\beta_0 = 10$ ($A_2 = 5$) cutoff to $A_2 > 5$ (verifying $1.438\,M_\odot$ non-scalarization across `WFF1`, `SLy`, `AP4`, `MPA1`, `H4`; tracking $2.01\,M_\odot$ positive-$A_2$ scalarization at $A_2 \ge 30$ `WFF1`, $\ge 100$ `SLy`, $\ge 500$ `AP4`; and establishing the exact MESSENGER crossover at $A_2 = 13.4$ [Voisin 2020] and $A_2 = 24.2\text{--}25.6$ [Voisin 2025]).

### Exact Old vs. New Numbers (Request 1 & Unified PL95 Local Baseline)

| Quantity | Previous Submission | Revised Submission (Unified PL95) |
|---|---|---|
| Local baseline statistical convention | Mixed unsigned / symmetric $2\sigma$ | Unified constrained profile likelihood ($\Delta\chi^2 = 3.8415$ for $\beta^2 \ge 0$) |
| Local Solar System tests included | Cassini, Mercury, LLR-WEP, LAGEOS-2, GP-B | Added **MESSENGER Sun–Jupiter SEP** (Genova et al. 2018) |
| Cassini 95% CL local limit ($A_2 \to 0$) | $\beta_{\rm loc} < 3.39 \times 10^{-3}$ ($|\gamma-1| < 4.6 \times 10^{-5}$) | $\beta_{\rm loc} < 2.68 \times 10^{-3}$ ($-(\gamma-1) < 2.873 \times 10^{-5}$) |
| Local test crossover sequence | Cassini $\xrightarrow{3.4}$ Mercury $\xrightarrow{10^{3.7}}$ LLR $\xrightarrow{10^{7.7}}$ LAGEOS-2 | Cassini $\xrightarrow{1.06}$ **MESSENGER** $\xrightarrow{10^{6.67}}$ LLR $\xrightarrow{10^{7.54}}$ LAGEOS-2 |
| PSR J0337+1715 at $A_2 = 0.01$ (`MPA1`) | `1.91e-3` (PL3), `1.53e-3` (Planet) [unsigned $|\Delta|_{95}$] | **`1.15e-3`** (PL3), **`1.13e-3`** (Planet), **`1.51e-3`** (V20) [PL95]; reproduces V20 Eq. 32 `1.343e-3` ($\omega_{\rm BD}>138\,682$) in 1-sided 95% on `BSk22` |
| PSR J0337+1715 at $A_2 = 5.0$ ($\beta_0 = 10$, `MPA1`) | Not singled out (credited range unflagged) | **`9.65e-4`** (V20), **`7.40e-4`** (V25 PL3), **`7.22e-4`** (V25 Pln) vs. MESSENGER `1.43e-3` (explicitly credited to Archibald 2018 / Voisin 2020 for $0 \le A_2 \le 5$) |
| Pulsar-vs-local crossover $A_2$ (`MPA1`) | $A_2 \le 33.0$ (PL3), $52.5$ (Planet) [vs. Mercury] | **$A_2 \le 13.4$** (V20), **$24.2$** (V25 PL3), **$25.6$** (V25 Pln) [vs. MESSENGER; zero-centered $1.96\sigma$: $12.4$ / $16.2$] |
| Peak pulsar gain over local bounds | $2.67\times$ ($+0.43\,\text{dex}$, PL3) / $3.34\times$ ($+0.52\,\text{dex}$, Pln) at $A_2 = 3.4$ | **$2.98\times$ ($+0.47\,\text{dex}$, PL3)** / **$3.05\times$ (Pln)** / **$2.28\times$ (V20)** at $A_2 = 1.06$ (Cassini–MESSENGER crossover) |
| White-dwarf deficit vs. local ($1 \le A_2 \le 10^{10}$) | $+1.40$ to $+9.02\,\text{dex}$ | **$+1.50$ to $+9.04\,\text{dex}$** (tightened by unified PL95 + MESSENGER) |
| Dark-energy slice $\lambda_{\max}$ at $\log_{10} A_2 = 0.00$ | Local `1.56e-3`, PL3 `6.89e-4` ($+0.36\,\text{dex}$) | Local **`1.234e-3`**, PL3 **`4.180e-4`** ($+0.47\,\text{dex}$) |
| Fixed-$V_0$ ($1\,\text{MeV}^4$) $\log_{10}\lambda_{\max}$ at $\log_{10} A_2 = 1.00$ | Local `-37.635`, PL3 `-37.874` | Local **`-37.922`**, PL3 **`-38.091`** (new $A_2 > 5$ extension) |
| Canonical $\lambda = 1$ DE local MW lower bound | $A_2 \ge 1.52 \times 10^7$ (mid) / $1.73 \times 10^7$ (sph) | $A_2 \ge 1.526 \times 10^7$ (mid) / $1.734 \times 10^7$ (sph) |

---

## Request 2: Justify or Marginalize Over Ambient Overdensity Around the 47 Dwarf Galaxies Before Claiming the BTFR Window

### Summary of What Changed
1. **Reproduced the reviewer's exact overdensity check and computed $\delta_{\rm crit}(A_2)$:**
   - Reproduced McGaugh-47 BTFR at $A_2 = 10^{7.50}$ for $\delta_{\rm env} \in \{0.3, 1, 2, 3, 5, 10\}$ and computed the exact critical ambient overdensity $\delta_{\rm crit}(A_2)$ across $\log_{10} A_2 \in [7.00, 8.75]$.
   - Confirmed explicitly that $\delta_{\rm crit}$ peaks at $A_2 = 10^{7.50}$ at **$\delta_{\rm crit}({\rm sph}) = 5.47$** and **$\delta_{\rm crit}({\rm mid}) = 9.72$**, and that **no unconditional BTFR window exists** once $\delta_{\rm env} \ge 5.5\text{--}9.7$ is allowed.
2. **Performed full Bayesian marginalization over $\delta_{\rm env}$ (both correlated/shared and independent per-galaxy) and finite top-hat ($R_{\rm env} = \lambda_C$) vs. infinite-medium geometry:**
   - Derived and verified against coupled two-region radial BVPs (to $0.7\text{--}6.6\%$ across $\delta \in [0.3, 20]$) the exact finite spherical top-hat ambient suppression factor $u_{\rm TH}(\delta; x)$, bracketing realistic geometry between conservative Infinite-medium ($d_{\rm eff} = \delta$) and finite Top-Hat ($R_{\rm env} = \lambda_C$, $d_{\rm eff} = 2.30$ at $\delta=5$, $4.64$ at $\delta=10$).
   - Tested 5 priors on $\log_{10}\delta_{\rm env}$ (void/field, Desmond SPARC dwarfs, Desmond SPARC all-147, uniform $[0.3, 10]$, uniform $[1, 20]$): under worst-case correlated/shared SPARC priors, the BTFR advantage over sphericalized MW **disappears completely** (`PL95 = 4.05` / `Bayes95 = 12.25` for SPARC dwarfs; `9.05 / 31.50` for all-147 SPARC vs. sph MW `3.89`).
3. **Anchored directly to published Desmond et al. (2018) / Naik et al. (2019) per-galaxy SPARC environmental screening maps:**
   - Downloaded and embedded verbatim from `github.com/aneeshnaik/spam` (`1705.02420`, `1905.13330`) the 3D Bayesian external gravitational potential posteriors $\Phi_{{\rm ext}, i}(\lambda_C)$ for all **45 gas-dominated SPARC galaxies (`SPARC-45`)** and all **21 McGaugh $\cap$ SPARC galaxies (`Mc21`)** across `H10..H0` ($\log_{10} A_2 \in [7.01, 8.12]$), mapped via the exact top-hat identity $\delta_{\rm env} = 4 A_2 |\Phi_{\rm ext}(\lambda_C)|/c^2$.
   - Demonstrated that 5 of the 21 matched McGaugh galaxies sit in dense $\delta_{\rm env} \approx 6.6\text{--}74$ environments and that `Mc21` alone (Inf $+1\sigma$: $3.59, 4.34, 5.61$ at `H7, H6, H5`) **does not beat** sphericalized MW ($3.18, 3.74, 3.95$).
   - Replaced the previous idealized $\delta_{\rm void} = 1$ McGaugh-47 claim in Finding 5 and Tables 1–2 with the strictly narrower, observationally calibrated **`SPARC-45` Desmond $+1\sigma$ (Infinite-medium)** bound, explicitly stating its dependence on the Milky Way ambient model (`lowMW` $2.06$ / `Feleppa` $1.19$ eliminate it) and **retracting** the unconditional $\delta = 1$ dark-energy $\lambda = 1$ bound ($A_2 \ge 1.21 \times 10^8$).

### Exact Old vs. New Numbers (Request 2 — Dwarf-Galaxy BTFR Window)

| Quantity | Previous Submission ($\delta_{\rm void} = 1.0$, McGaugh-47) | Revised Submission (Ambient-Density Audit & Desmond SPARC-45) |
|---|---|---|
| Claimed BTFR window status | Unconditional window across $10^{7.12}\text{--}10^{8.15}$ (sph) / $10^{7.10}\text{--}10^{8.53}$ (mid) | **No unconditional window** ($\delta_{\rm crit} = 5.47$ sph / $9.72$ mid at peak $10^{7.50}$); narrowed to environment-calibrated **SPARC-45 Desmond $+1\sigma$**: **$10^{7.27}\text{--}10^{7.64}$** (sph) / **$10^{7.21}\text{--}10^{7.88}$** (mid) [Inf]; **$10^{7.19}\text{--}10^{7.80}$** (sph) / **$10^{7.13}\text{--}10^{8.04}$** (mid) [Top-Hat $\lambda_C$] |
| McGaugh-47 $\beta_{\rm cosmo,95}$ at $A_2 = 10^{7.50}$ | `0.215` ($\delta=0.3$), `0.715` ($\delta=1$) only | Reproduced reviewer check: `0.215` ($\delta=0.3$), `0.715` ($\delta=1$), `1.427` ($\delta=2$), `2.138` ($\delta=3$), **`3.556` ($\delta=5$)**, **`7.084` ($\delta=10$)** vs. local PL95 `3.89` (sph) / `6.89` (mid) |
| Correlated Bayesian marginalization at $A_2 = 10^{7.50}$ (McGaugh-47) | Not computed | SPARC-dwarf prior: `4.05` (PL95) / `12.25` (Bayes95) [Inf], `1.90` / `11.00` [TH]; SPARC all-147 prior: `9.05` / `31.50` [Inf] (window **vanishes** vs. sph MW `3.89`) |
| Independent per-galaxy marginalization at $A_2 = 10^{7.50}$ (McGaugh-47) | Not computed | SPARC-dwarf prior: `1.48` [Inf] / `1.09` [TH]; SPARC all-147 prior: `1.32` [Inf] / `1.15` [TH] |
| Peak BTFR bound & gain vs. local MW | $\beta_{\rm cosmo} < 0.715$ at $10^{7.50}$ ($+0.74\,\text{dex}$ sph / $+0.99\,\text{dex}$ mid) | **SPARC-45 Desmond $+1\sigma$ (Inf):** $\beta_{\rm cosmo} < 2.04$ (`H7`), $2.39$ (`H6`), $3.03$ (`H5`), $5.26$ (`H3`) — peak **$+0.19\,\text{dex}$ ($1.56\times$)** vs. sph MW and **$+0.43\,\text{dex}$ ($2.69\times$)** vs. mid MW (Top-Hat $+1\sigma$: $1.19, 1.43, 1.80, 3.14$, peak $+0.43 / +0.65\,\text{dex}$) |
| 21 McGaugh $\cap$ SPARC subset (`Mc21`) | Not separated | Inf $+1\sigma$: `3.59` (`H7`), `4.34` (`H6`), `5.61` (`H5`) — **does not beat sph MW** (`3.18, 3.74, 3.95`) |
| Hybrid McGaugh-47 (21 Desmond + 26 17-dwarf CDF) | Not computed | Inf: `1.38` (`H7`), `1.51` (`H6`), `1.74` (`H5`), `2.41` (`H3`); TH: `0.88, 0.98, 1.13, 1.59` |
| Canonical $\lambda = 1$ DE lower bound ($\beta_{\rm cosmo}=2.1716$) | $A_2 \ge 1.21 \times 10^8$ ($\delta=1$, $7.9\times$ mid) / $2.96 \times 10^8$ ($\delta=0.3$) | **Idealized $\delta=1$ bound retracted as unconditional.** Replaced by **SPARC-45 Desmond $+1\sigma$:** **$A_2 \ge 2.41 \times 10^7$** (Inf, $1.58\times$ mid / $1.39\times$ sph) and **$4.21 \times 10^7$** (Top-Hat, $2.76\times$ mid / $2.43\times$ sph); Hybrid McGaugh-47: $5.07 \times 10^7$ (Inf) / $7.84 \times 10^7$ (TH) |
| Tables 1 & 2 galaxy rows | McGaugh-47 ($\delta_{\rm void} = 1$) at $\log_{10} A_2 = 7.00\text{--}8.50$ | Replaced by **SPARC-45 Desmond $+1\sigma$ (Inf)** at exact Desmond scales `H10, H7, H6, H5, H3, H0` ($\log_{10} A_2 = 7.01, 7.34, 7.45, 7.56, 7.78, 8.12$) |
