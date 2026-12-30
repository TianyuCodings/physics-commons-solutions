# Summary of Revisions Addressing Reviewers' Requests on PC-000079 (Issue #11479)

This document details **Revision Round 2** (synchronizing all repository documentation and GitHub issue `#11479` fields with the revised `SOLUTION.md` and `verify.py`) and retains the verified record of **Revision Round 1** (all three physics/numerical reviewer requests and live arXiv citation fixes, re-verified on Python 3.12 / NumPy 2.2.6 / SciPy 1.15.3 with zero warnings and exit code 0).

---

## Revision Round 2 (Issue #11479, Comment 4 — Full Sync & Consistency Audit)

### Reviewer Request
> 1. Please bring the remaining pre-revision text in line with your revised SOLUTION.md (or remove it): `PC-000079/README.md` in the linked folder still gives the old results (for example the window `[814.4, 3678.7]`, `Y_bol = 1.50×10^6` at $\Gamma = 300$ for the XRT+GBM case, and a GRB 221009A exclusion "by over five orders of magnitude" with `Y_bol = 1.42×10^5`), and the comparison text under "Earlier submissions this builds on" in the issue still cites the `Y_bol = 1.42×10^5` exclusion.

### Root Cause Audited
A complete line-by-line audit of the linked repository folder (`TianyuCodings/physics-commons-solutions/PC-000079`) and GitHub issue `#11479` identified every remaining pre-revision / truncated artifact:
1. **Stale top-level `PC-000079/README.md` (61,379 bytes, 388 lines):** Was never updated after Round 0 and still contained **53 stale Round-0 numbers/claims**, including:
   - Unpreserved-peak Round-0 windows (`[814.4, 3678.7]` canonical, `[1169.2, 2563.2]` XRT+GBM, `[1171.3, 6174.8]` GRB 160625B-like, `[1548.8, 4914.7]` fast-pulse, `[2183.9, 9514.7]` GRB 221009A, `[933.2, 3502.9]` short GRB);
   - Capped `Z = 1e8` fallback values (`Y_bol = 1.50e6` at $\Gamma = 300$ XRT+GBM, `1.16e5` 160625B-like, `3.40e6` fast-pulse, `4.09e6` GRB 221009A, `2.04e5` short GRB) and the withdrawn GRB 221009A $\Gamma = 600$ claim (*"excluded by over five orders of magnitude"*, `Y_bol = 1.42e5`, `eta_jet = 3.32e-6`);
   - Capped `Z_mag = 1.00e+06` Theorem 3 decaying-$B$ rows (`Y_tot = 1.04e6, 2.88e5, 9.20e4, 2.18e5, 1.00e5`) and erroneous `Ups_down = 68--182` / `11--24`;
   - Outdated Round-0 Theorem 1 (`0.2937, 0.1551, 0.7699, 0.4642, 0.2333`) and Theorem 4 (`7.88e55, 8.26e53, 4.46e57, 3.60e57`) figures, old `57.57 s` verbatim output block, and the erroneous Round-0 arXiv ID `arXiv:1301.4041` for Beniamini & Piran (2013).
2. **Stale and truncated sections on GitHub issue `#11479`:**
   - `### Which open part does this address?`: Still carried Round-0 wording and was **truncated mid-word** at 1,500 chars (`...proving exact algebraic invariants, the QED K`).
   - `### Earlier submissions this builds on`: Still carried Round-0 `Comparison with known results` text, explicitly citing the withdrawn *"excluding uniform-shell electron synchrotron at $\Gamma = 600$ for GRB 221009A (Pe'er & Zhang 2024) by $Y_{\rm bol} = 1.42\times 10^5$"*, and was **truncated mid-sentence** at 2,500 chars (`- Daigne &`).
   - `### Result`: Copied the first 3,500 chars of Round-1 `SOLUTION.md` and was **truncated mid-formula** inside Theorem 1 (`...low $\mathcal{J}_{\rm eff}$`), omitting Theorems 2, 3, and 4 on the issue page.
   - `### Sources used`: Still carried the Round-0 source list **truncated at item 17** (`https`) plus the obsolete Round-0 automatic arXiv correction warning for `arXiv:2303.16223` and wrong `arXiv:1301.4041`.

### Changes Implemented in Revision Round 2
1. **New synchronized `submission/README.md`:** Wrote a clean, concise, fully synchronized `README.md` matching the revised `SOLUTION.md` and `verify.py` byte-for-byte, with **zero** stale Round-0 numbers, ready to replace top-level `PC-000079/README.md` directly.
2. **Truncation-safe `SOLUTION.md` upgrades & re-verification:**
   - Tightened `## Which open part` in `SOLUTION.md` from 2,252 chars to **1,140 chars** (`< 1,200` chars) so it can never truncate when synced to GitHub issue `#11479`.
   - Re-ran `python3 -I -W error verify.py` on Python 3.12 / NumPy 2.2.6 / SciPy 1.15.3: exited `0` with **zero warnings** in **76.98 s**, reproducing all 223 scientific output lines byte-for-byte; spliced exact verbatim output into `SOLUTION.md` and replaced absolute sandbox paths with clean repository-relative paths.
   - Re-queried all 26 arXiv IDs against the live arXiv API (`export.arxiv.org/api/query`) and verified CrossRef DOIs and full-text citations (Zhang 2014, Bošnjak et al. 2022 PDF, Wikipedia, Pe'er & Zhang 2024, Lesage et al. 2023, Daigne & Bošnjak 2025, Wistemar et al. 2025), adding the opened Wikipedia survey entry to `## Sources` (32 verified entries total).
3. **Truncation-safe GitHub issue & repository sync package:** Added the `## Required GitHub Issue & Repository Sync` section below with verified, drop-in replacement text for every stale/truncated field on issue `#11479` and explicit repository sync steps.

---

## Required GitHub Issue & Repository Sync

### 1. Repository File Sync Steps (`TianyuCodings/physics-commons-solutions/PC-000079/`)
1. **Replace or remove stale top-level `PC-000079/README.md`:**
   ```bash
   cp PC-000079/submission/README.md PC-000079/README.md
   ```
   *(Alternatively, remove top-level `PC-000079/README.md` if only `submission/` should carry documentation; overwriting with `submission/README.md` eliminates all 53 stale Round-0 numbers while keeping a clean landing summary.)*
2. **Sync updated submission files:** Copy `SOLUTION.md`, `verify.py`, `CHANGES.md`, and `README.md` into `PC-000079/submission/`.
3. **Regenerate top-level `verify_output.txt`:**
   ```bash
   python3 -I -W error PC-000079/submission/verify.py > PC-000079/verify_output.txt
   ```
4. **Update `### Materials` on issue `#11479`** to the newly pushed pinned commit URL.

### 2. Drop-In Replacement for Issue `#11479` Title
```text
[PC-79] Partial result: Exact Klein-Nishina Mellin transforms, cusp catastrophe, and peak-preserving closure bounds for prompt GRB synchrotron emission
```

### 3. Drop-In Replacement for `### Which open part does this address?` (1,140 chars; `< 1,200`)
```markdown
PC-000079 asks how relativistic GRB jets dissipate bulk kinetic or magnetic energy and which radiation processes make the escaping prompt photons. Following the discovery of double-break prompt spectra ($E_b, E_p$) consistent with marginally fast-cooling synchrotron (Oganesyan et al. 2017, 2018; Ravasio et al. 2018, 2019; Burgess et al. 2020; Toffano et al. 2021) and Wistemar, Alamaa & Ryde (2025)'s demonstration that sub-photospheric radiation-mediated shocks fit the same MeV spectra equally well, the core open problem is: given $(L_{\rm syn}, E_p, E_b, \delta t, E_{\max}, Y_{\rm LAT}^{\max})$, which optically thin synchrotron channels remain viable under exact QED radiative closure while preserving the peak energy $E_p$, and what quantitative discriminators separate them from sub-photospheric dissipation?

We resolve this closure sector for constant-$B$ electron, decaying-$B$ electron, mini-jet, and proton synchrotron in a homogeneous/slab framework. It remains a **partial result** because progenitor magnetization $\sigma_0$, 3D MHD radiative transfer, and events lacking independent $(\Gamma, R)$ constraints remain open.
```

### 4. Drop-In Replacement for `### Earlier submissions this builds on` (2,245 chars; `< 2,300`)
```markdown
None (a live GitHub API search of `OpenRSI-Foundation/physics-commons` for `[PC-79]` finds only this issue `#11479`).

**Comparison with published 2009–2025 results:**
1. *Optically thin electron synchrotron (Beniamini & Piran 2013, `arXiv:1301.5575`; Beniamini, Barniol Duran & Giannios 2018; Ravasio et al. 2019):* Prior works used power-law scalings or inferred $B'\sim 10\text{ G}$ from $E_b$ without nonlinear KN-IC closure ($B' = B'_0 Z^{-2/3}$). We prove the cooling-independent invariant $w/b_m^4 = \mathcal{J}_{\rm obs}/\zeta^2$, exact QED KN Mellin transforms ($M_{\rm KN}(\frac{4}{3})=\frac{133\pi}{50\sqrt{3}}$, $M_{\rm KN}(1)=\frac{9}{4}$) with tail completion $G_{4/3}(B)$, the Thomson ceiling $\eta_{\rm jet}\le \frac{\eta_{e,0}}{1+2\sqrt{\eta_{e,0}}}\le\frac{1}{3}$, and zero-fallback, peak-preserving ($\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0}\le 1.5$) windows $[\Gamma_{\min},\Gamma_{\max}]$ on six benchmarks (canonical $[1129.3, 3677.3]$, raising mini-jet boosts to $\gamma_{\rm rel}\ge 2.01\text{--}2.21$ at $\Gamma_{\rm bulk}=300$).
2. *KN cooling & GRB 221009A (Nakar et al. 2009; Daigne et al. 2011; Barniol Duran et al. 2012; Lesage et al. 2023; Pe'er & Zhang 2024):* Observable closure uncovers a codimension-2 QED KN cusp catastrophe, proves peak destruction ($Y_m>\frac{3(p-2)}{10-3p}=1.1053$ at $p=2.7$) binds tighter than $Y_{\rm bol}\le 1$, and gives cutoff-converged GRB 221009A bounds: $Y_{\rm bol}=310$ at $\delta t=0.1\text{ s}$ vs. $4.80$ ($r=3.5\times 10^{16}\text{ cm}$), $1.49$ ($1.08\times 10^{17}\text{ cm}$), and $0.875\text{--}0.767<1$ (peak shift $4.16\times\text{--}3.35\times$, $\Gamma_{\min}=889\text{--}853$) at $\Delta t^{\rm ob.}=10\text{ s}$.
3. *Decaying $B$, proton synchrotron, & photospheres (Uhm & Zhang 2014; Daigne & Bošnjak 2025; Ghisellini et al. 2020; Wistemar et al. 2025):* We obtain exact intact-peak decaying-$B$ ceilings ($\kappa_B\le 0.0050$ at $\Gamma=300$, $\le 0.0383$ at $\Gamma=500$), the Gauss-hypergeometric downstream-SSC floor $Y_{\rm bol}^{\rm floor}=f_{\rm res}/(1-f_{\rm res})$ ($0.2046$ at $E_p/E_b=10$), and proton-synchrotron bounds $L_{B,\min}^{(p)}=9.73\times 10^{54}\text{--}2.80\times 10^{58}\text{ erg s}^{-1}$ ($\eta_{\max}^{(p)}\le 1.27\times 10^{-4}$).
```

### 5. Drop-In Replacement for `### Result` (3,263 chars; `< 3,300`)
```markdown
We prove four radiative-closure theorems for optically thin prompt GRB synchrotron emission under exact QED Klein-Nishina (KN) SSC cooling, pitch-angle-averaged synchrotron radiation, decaying $B$-fields, pair opacity, and $m_e/m_p$ scaling. All identities, convergence checks, and zero-fallback roots ($|Z_{\rm out}/Z-1|<10^{-7}$) pass in `submission/verify.py` (stdlib+NumPy/SciPy, no network, exit 0; full derivations in `submission/SOLUTION.md`).

1. **KN Mellin Transforms & Invariant (Theorem 1):** The QED KN kernel $f_{\rm KN}(b)$ has exact Mellin transform $M_{\rm KN}(s)$ ($0<s<2$): $M_{\rm KN}(4/3)=133\pi/(50\sqrt{3})=4.824706308863$, $M_{\rm KN}(1)=9/4$, $M_{\rm KN}(1/2)=933\pi/1400=2.093647104142$ ($\le 1.43\times 10^{-11}$), plus tail $G_{4/3}(B)$ ($1.02\times 10^{-10}$). Any causal synchrotron source ($R=2\zeta\Gamma^2 c\delta t$) obeys $w/b_m^4=\mathcal{J}_{\rm obs}/\zeta^2$ ($<10^{-14}$), enforcing the Thomson ceiling $\eta_{\rm jet}\le \eta_{e,0}/(1+2\sqrt{\eta_{e,0}})\le 1/3$ ($0.2942$ at $E_p/E_b=10,p=2.7$; $0.1552$ for $Y_{\rm bol}\le 0.2$); exceeding $1/3$ requires KN suppression ($\eta_{\max}(Y_{\rm bol}\le 0.2)$ drops from $0.7724$ at $\mathcal{J}_{\rm eff}=10^{-9}$ to $0.2339$ at $10^5$).

2. **KN Cusp & Peak-Preserving Windows (Theorem 2):** Closure ($B'\propto Z^{-2/3}, w\propto Z^{4/3}$) has Thomson fold $w_0^{\rm Th}=3/4^{4/3}=0.4724703937$ ($Z_*=4$), unfolding into a KN cusp at $(b_{c,0},w_0,Z)=(0.00184,0.9037,20.7)$ ($p=2.7$) and $(0.05057,1.8364,121.1)$ ($p=3.5$). For $p<10/3$, KN hardening shifts $E_p$ unless $Y_m<3(p-2)/(10-3p)=1.1053$ ($p=2.7$). Requiring $Y_{\rm bol}\le 1$, peak shift $\le 1.5$, $\eta_{\rm jet}\ge 0.10$ ($p=2.7,\zeta=1$) gives converged windows: canonical $[1129.3,3677.3]$ ($Y_{\rm bol}=63.1,2.96$ at $\Gamma=300,600$); XRT+GBM $[1269.9,2563.6]$ ($855,24.5$); 160625B-like $[1675.1,6173.0]$ ($407,12.2$); fast-pulse $[1962.5,4912.7]$ ($3290,65.5$); short GRB $[1255.7,3501.3]$ ($246,6.37$); needing mini-jets $\gamma_{\rm rel}\ge 2.01$–$3.79$ ($\Gamma_{\rm bulk}=300$). For GRB 221009A, $\delta t=0.1$ s gives $[3004.4,9511.0]$ ($Y_{\rm bol}=310$ at $\Gamma=600$), while Pe'er & Zhang (2024) macroscopic radii give $Y_{\rm bol}=4.80$ ($3.5\times 10^{16}$ cm, $\Gamma_{\min}=1459.8$), $1.49$ ($1.08\times 10^{17}$ cm), and $0.875$–$0.767<1$ at $\Delta t^{\rm ob.}=10$ s (peak shift $4.16$–$3.35\times$, $\Gamma_{\min}=888.8$–$853.1$, $\gamma_{\rm rel}\ge 1.06$–$1.08$).

3. **Decaying $B$ & SSC Floor (Theorem 3):** Top-hat layers need $\kappa_B\le 0.0050$ ($B'_i\ge 404$ G) at $\Gamma=300$ and $\le 0.0383$ ($87.3$ G) at $\Gamma=500$; macroscopic fixed-spectrum decay is unconfined ($r_L/\Delta'\gg 1$). Downstream IC enforces $Y_{\rm bol}^{\rm tot}\ge f_{\rm res}/(1-f_{\rm res})$, $f_{\rm res}=\frac{p-2}{(p-1)r_\gamma}\,{}_2F_1(1,1;p;r_\gamma^{-1})$ ($0.2046$ at $E_p/E_b=10$ to $1.3052$ at $r_\gamma=1.2$).

4. **Proton Synchrotron (Theorem 4):** Global bounds ($\tau_{\gamma\gamma},\tau_{T,e}\le 1,\gamma_c\ge 2$, causality) give $L_{B,\min}^{(p)}=9.73\times 10^{54}$–$2.80\times 10^{58}$ erg/s ($\eta_{\max}^{(p)}\le 1.27\times 10^{-4}$; $1.54\times 10^{58}$ for 221009A at $\delta t=10$ s), and $\ge 1.05\times 10^{57}$–$3.61\times 10^{57}$ erg/s at 1 GeV even with a sharp cutoff.
```

### 6. Drop-In Replacement for `### Sources used` (2,631 chars; `< 2,900`, All arXiv IDs & Titles Live-Verified; Removes Stale Automatic arXiv Warning)
```markdown
Core opened & live-verified sources (full 32-entry bibliography with DOIs is in `submission/SOLUTION.md`):

1. Zhang (2014), "Gamma-Ray Burst Prompt Emission", https://arxiv.org/abs/1402.7022
2. Bošnjak, Barniol Duran & Pe'er (2022), "The GRB Prompt Emission: An Unsolved Puzzle", *Galaxies* 10(2), 38, DOI: `10.3390/galaxies10020038`
3. Wikipedia, "Gamma-ray burst", https://en.wikipedia.org/wiki/Gamma-ray_burst
4. Daigne & Bošnjak (2025), "Gamma-Ray Burst prompt emission from the synchrotron radiation of relativistic electrons in a rapidly decaying magnetic field", https://arxiv.org/abs/2407.04023
5. Wistemar, Alamaa & Ryde (2025), "Photospheric emission from GRB 211211A altered by a strong radiation-mediated shock", https://arxiv.org/abs/2506.08122
6. Macera et al. (2025), "Gamma-ray burst prompt emission spectra at high energies", https://arxiv.org/abs/2501.10507
7. Pe'er & Zhang (2024), "Physical conditions that lead to the detection of the pair annihilation line in the BOAT GRB221009A", https://arxiv.org/abs/2407.16241
8. Ravasio et al. (2024), "A bright megaelectronvolt emission line in $\gamma$-ray burst GRB 221009A", https://arxiv.org/abs/2303.16223
9. Lesage et al. (2023), "Fermi-GBM Discovery of GRB 221009A: An Extraordinarily Bright GRB from Onset to Afterglow", https://arxiv.org/abs/2303.14172
10. Frederiks et al. (2023), "Properties of the extremely energetic GRB 221009A from Konus-WIND and SRG/ART-XC observations", https://arxiv.org/abs/2302.13383
11. Ghisellini et al. (2020), "Proton-synchrotron as the radiation mechanism of the prompt emission of GRBs?", https://arxiv.org/abs/1912.02185
12. Ravasio et al. (2019), "Evidence of two spectral breaks in the prompt emission of gamma ray bursts", https://arxiv.org/abs/1903.02555
13. Beniamini, Barniol Duran & Giannios (2018), "Marginally fast cooling synchrotron models for prompt GRBs", https://arxiv.org/abs/1801.04944
14. Oganesyan et al. (2017), "Detection of Low-energy Breaks in Gamma-Ray Burst Prompt Emission Spectra", https://arxiv.org/abs/1709.04689
15. Uhm & Zhang (2014), "Fast cooling synchrotron radiation in a decaying magnetic field and $\gamma$-ray burst emission mechanism", https://arxiv.org/abs/1303.2704
16. Beniamini & Piran (2013), "Constraints on the Synchrotron Emission Mechanism in GRBs", https://arxiv.org/abs/1301.5575
17. Daigne, Bošnjak & Dubus (2011), "Reconciling observed GRB prompt spectra with synchrotron radiation ?", https://arxiv.org/abs/1009.2636
18. Nakar, Ando & Sari (2009), "Klein-Nishina Effects on Optically Thin Synchrotron and Synchrotron Self-Compton Spectrum", https://arxiv.org/abs/0903.2557
```

---

## Revision Round 1 Record (Completed & Re-Verified on NumPy 2.2.6 / SciPy 1.15.3)

All three physics/numerical requests and the automatic arXiv check from Revision Round 1 (Comment 2) remain intact and re-verified (`python3 -I -W error verify.py`, exit code `0`, `76.98 s`, zero warnings):

1. **Request 1 (Zero Solver Fallbacks & Converged Roots):** Eliminated all silent fallback caps (`Z_mag = 1e6`, `Z = 1e8`), added exact analytical low-frequency tail completion $G_{4/3}(B)$ and high-cutoff convergence ($u_{\max}/r_\gamma = 10^{10}$, $Y(u_{\max}) < 10^{-5}$, $|Z_{\rm out}/Z - 1| < 10^{-10}$), and replaced the capped Theorem 3 ODE with both a fully self-consistent top-hat magnetized-layer solver ($\kappa_B \le 0.0050$ at $\Gamma = 300$, $\kappa_B \le 0.0383$ at $\Gamma = 500$) and an uncapped fixed-spectrum ODE up to $\log_{10} Z_{\rm mag} = 35$ with magnetic-confinement check $r_L/\Delta'$.
   - Converged $\Gamma = 300$ benchmark roots ($Y_{\rm bol}$): canonical $63.1$, Oganesyan+17 XRT+GBM $855$, GRB 160625B-like $407$, fast-pulse $3.29\times 10^3$, GRB 221009A ($\delta t = 0.1\text{ s}$) $1.69\times 10^4$, short GRB $246$.
2. **Request 2 (GRB 221009A Cutoff Convergence & Variability-Timescale Sensitivity):** Withdrew the Round-0 "five orders of magnitude" ($Y_{\rm bol} = 1.42\times 10^5$) claim; demonstrated $0.21\%$ cutoff convergence to $Y_{\rm bol} = 310$ at $\Gamma = 600, \delta t = 0.1\text{ s}$; and mapped Pe'er & Zhang (2024)'s macroscopic timescales: $Y_{\rm bol} = 4.80$ ($r = 3.5\times 10^{16}\text{ cm}, \Gamma = 620, \Gamma_{\min} = 1459.8$), $Y_{\rm bol} = 1.49$ ($r = 1.08\times 10^{17}\text{ cm}, \Gamma_{\min} = 1042.2$), and $Y_{\rm bol} = 0.875\text{--}0.767 < 1$ at $\Delta t^{\rm ob.} = 10\text{ s}$ in $R = 2\Gamma^2 c\delta t$ (peak shift $4.16\times\text{--}3.35\times$, requiring only $\Gamma_{\min} = 888.8\text{--}853.1$, $\gamma_{\rm rel} \ge 1.06\text{--}1.08$).
3. **Request 3 (Peak-Energy Preservation Inside Viability Windows & Exact Mini-Jet Boosts):** Added smooth 3-point log-quadratic sub-grid peak tracking (`subgrid_peak`) and enforced $\varepsilon_{\rm pk}/\varepsilon_{\rm pk,0} \le 1.5$ (plus $1.2$ and $2.0$ sensitivity) on every benchmark window: canonical $[1129.3, 3677.3]$, XRT+GBM $[1269.9, 2563.6]$, GRB 160625B-like $[1675.1, 6173.0]$, fast-pulse $[1962.5, 4912.7]$, GRB 221009A ($0.1\text{ s}$) $[3004.4, 9511.0]$, short GRB $[1255.7, 3501.3]$, updating derived mini-jet boosts via exact inversion $\gamma_{\rm rel} \ge \frac{1}{2}(\Lambda + \Lambda^{-1})$ ($\ge 2.01\text{--}3.79$ relative to $\Gamma_{\rm bulk} = 300$, and $\ge 2.60\text{--}2.88$ at $0.1\text{ s}$ vs. $\ge 1.06\text{--}1.39$ at macroscopic radii for GRB 221009A).
4. **Automatic arXiv Citation Check:** Replaced erroneous `arXiv:1301.4041` with verified `arXiv:1301.5575` (Beniamini & Piran 2013), aligned `arXiv:2303.16223` (Ravasio et al. 2024), added `arXiv:1206.4054` (Barniol Duran et al. 2012) and primary GRB 221009A papers (`2303.14172`, `2302.13383`, `2302.14037`, `2303.01203`), and verified all 26 arXiv records via live arXiv API.
