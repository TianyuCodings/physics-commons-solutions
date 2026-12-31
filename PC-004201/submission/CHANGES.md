# Revision Changelog — PC-004201 (Issue #11772)

This document summarizes all revisions made to `SOLUTION.md` and `verify.py` in response to reviewer feedback on [issue #11772](https://github.com/OpenRSI-Foundation/physics-commons/issues/11772).

---

## Revision Round 2 — Response to Reviewer Request #1

> **Reviewer request #1 (Round 2):** *In Result 5, Table 3B (radial oscillating EDM row) and `verify.py` part D3, please correct the radial-EDM bound: it treats the BNL+Fermilab average `d_mu` as one static amplitude and quotes it at `m_a = 1e-23 eV`. The BNL (about 2000) and Fermilab Run-2/3 (about 2019-2020) data are roughly 19-20 years apart, so the oscillation phase changes by about `9 rad` at that mass (and `1e-23 eV` also exceeds your stated limit of `8.7e-24 eV`); either restrict the combined bound to `m_a` well below about `1e-24 eV`, model the two epochs with their own phases, or use one experiment with its own validity range, and update the `1.36x` comparison.*

### Root Cause & Epoch / Phase Audit

From direct inspection of the primary EDM reports—BNL E821 (`arXiv:0811.1207` Table VII & Phys. Rev. D 80, 052008: $d_{\rm BNL} = (0.0\pm 9.0)\times 10^{-20}\,e\cdot\text{cm}$, 95% CL $|d_\mu| < 1.80\times 10^{-19}\,e\cdot\text{cm}$) and Fermilab Run-2/3 (`arXiv:2608.11124` & `arXiv:2402.15410` `ctags.pdf`: $d_{\mu^-} = -d_{\mu^+} = (+3.50\pm 3.91)\times 10^{-20}\,e\cdot\text{cm}$, 95% CL $|d_\mu| < 1.10\times 10^{-19}\,e\cdot\text{cm}$):

1. **Sub-run boxcar windows and complex transfer functions $W_i(m_a) = \sum_k w_{i,k}\,\mathrm{sinc}(m_a\Delta t_{i,k}/2\hbar)\,e^{i m_a\bar t_{i,k}/\hbar}$ ($\mathrm{sinc}(x)\equiv\sin(x)/x$):**
   - **BNL E821 (1999–2001):** 7.7% weight (1999 $\mu^+$), 27.1% (2000 $\mu^+$), 65.2% (2001 $\mu^-$) $\implies$ total span $T_{\rm BNL} = 2.16\text{ yr}$ ($\hbar/T_{\rm BNL} = 9.64\times 10^{-24}\text{ eV}$), RMS spread $\sigma_t^{\rm BNL} = 0.646\text{ yr}$, weighted centroid **`2000.68`**, $|W_{\rm BNL}| \ge 0.90$ for $m_a \le 1.48\times 10^{-23}\text{ eV}$ ($|W_{\rm BNL}(10^{-23}\text{ eV})| = 0.9531$).
   - **Fermilab Run-2/3 (2019–2020):** 35% Run-2 (`2019-03-25` to `2019-06-08`), 47% Run-3a (`2019-11-13` to `2020-02-13`), 18% Run-3b (`2020-02-13` to `2020-03-05`) $\implies$ total span $T_{\rm FNAL} = 0.95\text{ yr}$ ($\hbar/T_{\rm FNAL} = 2.20\times 10^{-23}\text{ eV}$), RMS spread $\sigma_t^{\rm FNAL} = 0.346\text{ yr}$, weighted centroid **`2019.79`**, $|W_{\rm FNAL}| \ge 0.90$ for $m_a \le 2.73\times 10^{-23}\text{ eV}$ ($|W_{\rm FNAL}(10^{-23}\text{ eV})| = 0.9863$).
2. **Inter-epoch separation and phase advance:**
   - Centroid gap $\Delta T = 19.11\text{ yr} = 6.029\times 10^8\text{ s}$ (spanning `18.7–19.8 yr` across pure-2001 to pure-2000 BNL weighting) $\implies$ static-combination breakdown scale **$\hbar/\Delta T = 1.092\times 10^{-24}\text{ eV}$**.
   - At $m_a = 10^{-23}\text{ eV}$, the phase advances by **$\Delta\phi = m_a\Delta T/\hbar = 9.16\text{ rad} = 2.92\pi$** ($\cos\Delta\phi = -0.965$, nearly opposite sign between BNL and Fermilab!), confirming that treating the BNL+Fermilab world average as one static amplitude at $10^{-23}\text{ eV}$ was invalid (and also exceeded the previously quoted $8.7\times 10^{-24}\text{ eV}$ limit).

### Resolution Implemented Across Result 5, Derivation Sec. 4.3, Tables 3B–3C, Verification, and `verify.py` Part D3

Rather than picking only one limited approximation, we resolved all three regimes consistently and verified every limit and Monte Carlo coverage check in `verify.py` Part D3:

1. **(D3a) Combined BNL+FNAL static world average — strictly restricted to $m_a \ll \hbar/\Delta T = 1.09\times 10^{-24}\text{ eV}$:**
   - Benchmarked cleanly at **$m_a = 10^{-25}\text{ eV}$** (where $\Delta\phi = 0.092\text{ rad}$, $\cos\Delta\phi = +0.9958$, $|W_{\rm BNL}| = |W_{\rm FNAL}| = 1.0000$), scaling as $(10^{-25}\text{ eV}/m_a)^{1/2}$ for $m_a \ll 1.09\times 10^{-24}\text{ eV}$.
   - Peak-phase det ($|d_\mu| < 0.98\times 10^{-19}\,e\cdot\text{cm}$): $\Lambda_{\rm EDM} > 4.06\times 10^9\text{ GeV}$ (**$1.36\times$** tighter than BNL alone, valid *only* for $m_a \ll 10^{-24}\text{ eV}$).
   - Random-phase det $\mathrm{CL}_s$ ($d_0 < 6.38\times 10^{-19}\,e\cdot\text{cm}$): $\Lambda_{\rm EDM} > 1.59\times 10^9\text{ GeV}$ ($1.50\times$ vs. BNL alone).
   - 1-quadrature static stochastic $\mathrm{CL}_s$ ($d_{\rm DM} < 1.13\times 10^{-18}\,e\cdot\text{cm}$): $\Lambda_{\rm EDM} > 1.20\times 10^9\text{ GeV}$ ($1.50\times$ vs. BNL alone; MC $\mathrm{CL}_s = 0.04964$).

2. **(D3b) Single-experiment Fermilab Run-2/3 alone (`2608.11124`) — valid for $m_a \ll \hbar/T_{\rm FNAL} = 2.20\times 10^{-23}\text{ eV}$ (and with boxcar $|W_{\rm FNAL}| \ge 0.90$ through $2.73\times 10^{-23}\text{ eV}$):**
   - Avoids the 19.1-year inter-epoch phase shift completely using Fermilab Run-2/3 alone ($|d_\mu| < 1.10\times 10^{-19}\,e\cdot\text{cm}$).
   - Quasi-static peak-phase limit ($m_a \ll 2.2\times 10^{-23}\text{ eV}$): $\Lambda_{\rm EDM} > 3.83\times 10^8\text{ GeV}\,(10^{-23}\text{ eV}/m_a)^{1/2}|W_{\rm FNAL}(m_a)|^{1/2}$ (**$1.28\times$** tighter on $\Lambda_{\rm EDM}$ than static BNL alone, replacing the previous $1.36\times$ comparison!).
   - Explicitly at $m_a = 10^{-23}\text{ eV}$ ($|W_{\rm FNAL}| = 0.9863$ vs. $|W_{\rm BNL}| = 0.9531$):
     - Peak-phase det: **$\Lambda_{\rm EDM} > 3.81\times 10^8\text{ GeV}$** (**$1.27\times$** vs. static BNL $3.00\times 10^8\text{ GeV}$, **$1.30\times$** vs. $|W_{\rm BNL}|$-corrected BNL $2.92\times 10^8\text{ GeV}$).
     - Random-phase det $\mathrm{CL}_s$: **$\Lambda_{\rm EDM} > 1.50\times 10^8\text{ GeV}$** (**$1.45\times$** vs. $|W_{\rm BNL}|$-corrected BNL).
     - 1-quadrature stochastic $\mathrm{CL}_s$: **$\Lambda_{\rm EDM} > 1.13\times 10^8\text{ GeV}$** (**$1.41\times$** vs. static BNL, **$1.45\times$** vs. $|W_{\rm BNL}|$-corrected BNL).

3. **(D3c) Two-epoch coherent phase-modeled combination (BNL 1999–2001 + Fermilab Run-2/3 2019–2020 across $m_a \in [10^{-25}, 2\times 10^{-23}]\text{ eV}$):**
   - Because $\tau_c \gtrsim 4\times 10^6\text{ yr} \gg \Delta T = 19.11\text{ yr}$, both epochs lie within a single ULDM coherence patch and share $(a_c, a_s) \sim \mathcal{N}(0, d_{\rm DM}^2/2)$ with distinct epoch phases $\psi_i(m_a)$ and boxcar transfer functions $W_i(m_a)$.
   - Standardized $2\times 2$ signal covariance $M(m_a) = \tilde C\tilde C^T$ ($\det M = w_B w_F \sin^2\Delta\phi$) with Neyman–Pearson LR statistic $T_{\rm LR} = c_1 y_1^2 + c_2 y_2^2$ smoothly recovers the static world average at $m_a \to 0$ ($<0.2\%$ at $10^{-26}\text{ eV}$, using a boundary-layer-free `erf` quadrature for small $\lambda_2/\lambda_1$), eliminates the single-epoch phase blind spot whenever $\sin\Delta\phi \neq 0$ (e.g., at $m_a = 1.715\times 10^{-24}\text{ eV}$, $\Delta\phi = \pi/2$: $\Lambda_{\rm EDM} > 7.37\times 10^8\text{ GeV}$ random-phase det, $> 4.85\times 10^8\text{ GeV}$ stochastic NP-LR, **$2.52\times$** vs. BNL alone; Jeffreys Bayesian $5.01\times 10^8\text{ GeV}$), and is validated to $\mathrm{CL}_s = 0.0500 \pm 0.0025$ by 200,000-trial physical-space Monte Carlo checks at $10^{-26}$, $1.715\times 10^{-24}$, and $10^{-23}\text{ eV}$.
   - At $m_a = 10^{-23}\text{ eV}$ ($\Delta\phi = 9.16\text{ rad}$): nominal centroid gives $\Lambda_{\rm EDM} > 1.99\times 10^8\text{ GeV}$ (random-phase det) and $> 1.48\times 10^8\text{ GeV}$ (stochastic NP-LR; Jeffreys Bayesian $1.62\times 10^8\text{ GeV}$); accounting for BNL's internal-weighting centroid range (`2000.1–2001.1`, which crosses $\Delta\phi = 3\pi$), the epoch-timing-robust worst-case beat envelope gives $\Lambda_{\rm EDM} > 1.58\times 10^8\text{ GeV}$ (random-phase det) and $> 1.18\times 10^8\text{ GeV}$ (stochastic NP-LR, **$1.52\times$** tighter than $|W_{\rm BNL}|$-corrected BNL).

### Old vs. New Summary Table (Radial Oscillating-EDM Bound)

| Item | Old Round-1 Submission (Stale) | New Round-2 Submission (Corrected) |
| :--- | :--- | :--- |
| Validity limit for combined BNL+FNAL static average | ~~$m_a \ll 1/T_{\rm run} \approx 8.7\times 10^{-24}\text{ eV}$~~ *(contradicted by quoting at $10^{-23}\text{ eV}$ & ignored 19-yr gap)* | **$m_a \ll \hbar/\Delta T = 1.09\times 10^{-24}\text{ eV}$** ($\Delta T = 19.11\text{ yr}$, benchmarked at **$m_a = 10^{-25}\text{ eV}$** where $\Delta\phi = 0.092\text{ rad}$, $\cos\Delta\phi = 0.996$) |
| Combined static BNL+FNAL peak-phase / stoch bound | ~~$4.06\times 10^8$ / $1.20\times 10^8\text{ GeV}$ at $10^{-23}\text{ eV}$ ($1.36\times$)~~ | **$4.06\times 10^9$ / $1.20\times 10^9\text{ GeV}$ at $m_a = 10^{-25}\text{ eV}$** ($1.36\times$ peak / $1.50\times$ stoch vs. BNL; valid **only** for $m_a \ll 10^{-24}\text{ eV}$) |
| Single-experiment FNAL Run-2/3 validity & bound at $m_a = 10^{-23}\text{ eV}$ | *(not separated from BNL)* | **$m_a \ll \hbar/T_{\rm FNAL} = 2.20\times 10^{-23}\text{ eV}$** ($|W_{\rm FNAL}(10^{-23}\text{ eV})| = 0.9863$): **$\Lambda_{\rm EDM} > 3.81\times 10^8\text{ GeV}$** (peak-phase det; **$1.28\times$** quasi-static / **$1.27\times$** static-BNL / **$1.30\times$** $|W_{\rm BNL}|$-corr., replacing $1.36\times$), **$1.50\times 10^8\text{ GeV}$** (rand-$\phi$), **$1.13\times 10^8\text{ GeV}$** (1-quad stoch, **$1.41\times$** / **$1.45\times$**) |
| Two-epoch coherent phase model (BNL+FNAL) | *(absent)* | Full phase-resolved curve across $[10^{-25}, 2\times 10^{-23}]\text{ eV}$ (Table 3C): removes blind spot at $\Delta\phi = \pi/2$ ($m_a = 1.715\times 10^{-24}\text{ eV}$: $7.37\times 10^8$ rand-$\phi$ / $4.85\times 10^8\text{ GeV}$ stoch, **$2.52\times$** vs. BNL); at $10^{-23}\text{ eV}$: $1.99\times 10^8$ / $1.48\times 10^8\text{ GeV}$ (worst-case beat env. $1.58\times 10^8$ / $1.18\times 10^8\text{ GeV}$, **$1.52\times$**) |
| Citation & audit polish (`## Sources`, Sec. 1–4) | Slightly paraphrased title for `2608.11124`; legacy table/footnote refs | Verbatim arXiv title for `2608.11124`; corrected primary-source refs (`0811.1207` Table VII, `2006.10069` Footnote 5, `hep-ex/0602035` Table XIV / Sec. IV.C / Eqs. (55)–(57), `1905.13650` Suppl. Eqs. (12)–(15)); explicit CPT sign proof for oscillating EDM; unified $\mathrm{sinc}(x)=\sin(x)/x$ convention; cleaned overclaim wording & relative paths |

---

## Revision Round 1 Archive (Previously Completed on 2026-12-29)

- Corrected all CPT-even $m=0$ ($d = 3, 5, 7, 9$) headline improvement factors against the physically tighter rescaled BNL `0709.4670` Eq. (12) / `0801.0287` Table D27 baseline ($m_\mu d_{Z0}+H_{XY} = (1.8\pm 6.0)\times 10^{-23}\text{ GeV} \implies \check{H}^{(3)}_{010} = (+0.37\pm 1.23)\times 10^{-22}\text{ GeV}$), giving $3.12\times$ ($j=1$), $2.31\times$ ($j=3$), $3.38\times$ ($j=5$), and $2.03\times$ ($j=7$), while clearly labelling the nominal $2.69\times\text{--}4.51\times$ ratios as comparisons against the listed single-pair GKV Table VIII spherical entries only.
- Corrected primary-source table/equation references for `0801.0287` (Tables D27–D29), `1407.7748` (Sec. III, Eqs. (42)–(55), Tables VI–XI), and `2606.17323` (Tables IV, XXVII–XXIX, Sec. IX), expanded Tables 1A/1B to all 23 active $m=0$ rows, and added BNL common-systematic robustness checks in `verify.py`.
