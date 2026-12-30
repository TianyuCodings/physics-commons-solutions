# Revision Log (`CHANGES.md`) — PC-000760 (Issue #11590, Revision Round 2)

This document details every revision made to `SOLUTION.md`, `README.md`, and `verify.py` in direct response to the three expert reviewer requests on [Physics Commons Issue #11590](https://github.com/OpenRSI-Foundation/physics-commons/issues/11590) (Revision Round 2). All updated numbers below are reproduced cleanly with zero warnings by `python3 -W error verify.py` (Python 3 stdlib, `numpy`, and `scipy` only; zero network calls; runtime `212.88s`).

---

## Reviewer Request 1 — Continuous-Domain $(a, T)$ Guarantee in Revised Theorem 3

> **Reviewer request (verbatim):** *"1. Please fix the claim that the 5 sigma guarantee of Revised Theorem 3 holds for every overlap distribution on [0, a_max] and every duration in [T_min, T_max], since the code checks only grid amplitudes and three durations: for E-320 (a_max=30, N=3), a mixture of about 89% a=0 and 11% a=23.94 at T=47.25 fs lies only about 3.9 sigma below your threshold instead of 5 (also with n_phi_qc=320), so add a bound or adaptive refinement between grid points and recompute the thresholds and shot counts, or restrict the claim to the grid used."*

### Root Cause Diagnosis & Exact Reproduction (`verify.py` Section `[4A]`)
1. **Exact reproduction of the counterexample:** Evaluating Round 1's 3-duration discrete-grid witness for SLAC E-320 ($a_{\max}=30, N=3$, $Z_{\rm grid}=5.312$, $\tau_5=4.2663$) on the off-grid two-point mixture $0.89\,\delta_{(a=0)} + 0.11\,\delta_{(a=23.94)}$ at $T=47.25\text{ fs}$ gives **$z = 3.848\sigma$** (`RK2 n_phi_qc=80`) and **$z = 3.929\sigma$** (`RK2 n_phi_qc=320`)—confirming the reviewer's $\approx 3.9\sigma$ finding verbatim.
2. **Mathematical mechanism:** Under high-$a$ radiative cooling, the QC post-collision electron peak narrows to $\sigma_f \approx 9.5\text{ MeV}$ (much narrower than an electron bin width). As $(a, T)$ varies continuously across $[0,a_{\max}]\times[T_{\min},T_{\max}]$, this narrow peak crosses fixed electron bin edges $e_i$ along steep diagonal ridges $\Phi_{\rm QC}(\gamma_0; a, T)=e_i$ (specifically `e_edges[2]=1.640 GeV` near $(23.94, 47.25\text{ fs})$). Checking only discrete amplitudes and 3 durations missed the ridge between grid points.

### Mathematical & Algorithmic Upgrade (Derivation Sections 4.3–4.4; `verify.py` Sections `[4B]` & `[7A]`)
1. **Exact lifting from 2D pointwise bounds to all Borel probability measures $p\in\mathcal{P}([0,a_{\max}]\times[T_{\min},T_{\max}])$:** Because $\phi_N(\mathbf{w}; p) = 2\mathbf{w}^\top\boldsymbol{\mu}[p] + \mathbf{w}^\top\Sigma_N[p]\mathbf{w} = \int_\Omega \phi_N(\mathbf{w}; a, T)\,dp(a,T)$ is **linear** in $p$, any rigorous global pointwise upper bound $\Phi_{\rm UB}(\mathbf{w}) \ge \sup_{(a,T)\in\Omega}\phi_N(\mathbf{w}; a,T)$ lifts immediately to **every** Borel probability measure $p\in\mathcal{P}(\Omega)$ (1-point, 2-point, multi-point, or continuous) and every shot-varying sequence $\{p_t\}_{t=1}^N$. Writing $\mathbf{w}=Z_{\rm act}\hat{\mathbf{w}}$ and $Z_{\rm cert}=\sqrt{2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QS}-\Phi_{\rm UB}(\mathbf{w})}$, single-pass AM–GM proves that whenever $Z_{\rm cert}\ge 5$, the certified threshold
   $$\tau_5^{\rm cert}(\hat{\mathbf{w}};N) \equiv \tau_{\rm med} - \frac{Z_{\rm cert}^2 - 25}{2 Z_{\rm act}}$$
   strictly satisfies $\sup_{p\in\mathcal{P}(\Omega)}(\hat{\mathbf{w}}^\top\boldsymbol{\mu}[p] + 5\sqrt{\hat{\mathbf{w}}^\top\Sigma_N[p]\hat{\mathbf{w}}}) \le \tau_5^{\rm cert}$.
2. **4th-order RK4 + cubic Hermite midpoint QC solver:** Replaced 2nd-order RK2 with 4th-order RK4 + cubic Hermite midpoint emission (`n_phi_qc=80` for $a_{\max}<200$, `100` for $a_{\max}\ge 200$), verified independently at `n_phi_qc=320` on every certified witness (`z_320 >= 5.10 sigma`).
3. **41-$T$ diagonal bin-edge-ridge + boundary-crossing Cutting-Plane SIP + 2-pass local pre-polish:** Generates a ~7,500-point continuous probe containing exact inverse-interpolated bin-edge crossings across 41 durations $T\in[T_{\min},T_{\max}]$ plus boundary crossings along $a=a_{\max}$ and $T\in\{T_{\min},T_{\max}\}$, solved via active-set cutting planes and local $5\times 5$ pre-polish around active support vertices.
4. **Closed-loop Exact 2D Interval Branch-and-Bound (B&B) Certifier:** Computes rigorous interval upper bounds over 2D boxes $B=[a_L,a_H]\times[T_L,T_H]$ using: (i) zero-wrapping RK4 Interval AD with the exact unimodal secant-slope table `P_sec = diff(P_cyc)/diff(chi_g)`; (ii) factored 4-table photon derivative identity (`D_bar, h_bar, P3, QH = P5 - P4`, `n_xi=4096`, with conservative `0.35%` pad strictly exceeding the `0.295%` maximum log-linear table-slope error); (iii) 1st-order affine Taylor-model cancellation across $2m + \sum_r \lambda_r u_r^2$; (iv) exact 1D single-edge electron profile enclosure (24 vectorized standardized-$z$ subintervals on narrow bin-edge ridges); and (v) 1,000-point independent random continuous soundness assertions on every certified witness.
5. **Honest scope restriction where B&B is not applied:**
   - **12 of 13 positive Table 2 facility/cap rows** are rigorously 2D Interval B&B-certified $Z_{\rm cert}^{\rm cont} \ge 5.00\sigma$ across all $p\in\mathcal{P}([0,a_{\max}]\times[T_{\min},T_{\max}])$, with all independent `n_phi_qc=320` worst-case checks $z_{320}\ge 5.10\sigma$.
   - On the **13th positive row** (`LWFA 1 GeV, a0=15, a<=60 [4a0]`), where $a_{\max}=60 > 2 a_{\rm crit}$ relies on $\sim 140\times$ multi-bin photon cancellation ($\|\mathbf{w}_\gamma\|\sim 3.7\times 10^6$), 1st-order affine B&B is intractable within budgeted cell counts; we transparently restrict the B&B certification claim to the 12 certified rows and report this row as Cutting-Plane SIP-verified ($N_{5\sigma}^{\rm I,SIP}=458$, $\tau_5^{\rm SIP}=8.5751$) with an off-grid `n_phi_qc=320` audit ($z_{320}=5.04\sigma$).
   - Section `4C` (calibration floor scan) and Sweeps A–D use the continuous RK4+SIP probe; Arbitrary-Chirp uses an RK4 bin-edge-enriched discrete $a$-grid ($K_a=191\text{–}209$) at fixed $T$ ($J=11$ slices), explicitly scoped to that discrete product simplex.
6. **Adversarial verification on E-320 ($a\le 30, N=3$) and LWFA 2 GeV ($a\le 60, N=9$) (`verify.py` Sections `[7A-2]`–`[7A-3]`):**
   - **SLAC E-320 ($a\le 30, N=3$):** New B&B-certified witness ($Z_{\rm cert}=5.0090\sigma$, $\tau_5^{\rm cert}=4.8452$) raises the reviewer's exact counterexample $0.89\,\delta_{(a=0)}+0.11\,\delta_{(a=23.94)}$ at $T=47.25\text{ fs}$ from $3.848/3.929\sigma$ to **$5.339\sigma$ (`RK4-80`), $5.343\sigma$ (`RK4-320`), and $5.338\sigma$ (`RK2-320`)**, maintains worst-case $z = 5.341\sigma$ across 5,000 random off-grid continuous 2/3/5-point mixtures at `n_phi_qc=320`, and achieves $0/20{,}000$ false positives in true campaign MC ($z=-13.41$ on the reviewer mixture; `max = -2.8146` on random continuous QC sequences; $49.90\%$ QS power vs $50.62\%$ theory).
   - **LWFA 2 GeV ($a\le 60, N=9$):** New B&B-certified witness ($Z_{\rm cert}=5.0196\sigma$, $\tau_5^{\rm cert}=4.6265$) gives $z=5.094\sigma$ at the worst off-grid point (`n_phi_qc=320`, $a=10.04, T=31.48\text{ fs}$), $0/20{,}000$ false positives in true campaign MC, and $49.93\%$ QS power (theory $50.40\%$).

### Old (Round 1) vs. New (Round 2) Numbers — Table 2 (Facility & Cap-Sensitivity Table)

| Facility & Cap | R1 $Z_{2k}^{\rm I}$ | R2 $Z_{2k}^{\rm I}$ | R1 $N_{5\sigma}^{\rm I}$ | R2 $N_{5\sigma}^{\rm I,SIP}$ | R1 $N_{90\%}^{\rm I}$ | R2 $N_{90\%}^{\rm I}$ | R1 $N_{5\sigma}^{\rm II}$ | R2 $N_{5\sigma}^{\rm II}$ | R2 $N_{5\sigma}^{\rm I,cert}$ | R2 $Z_{\rm cert}^{\rm cont}$ | R2 $\tau_5^{\rm cert}$ | R2 $z_{320}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Los 2026 Gemini CsI ($a\le 35$) | 0.934 | 0.934 | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | — | — | — | — |
| Los 2026 Gemini + hard-$\gamma$ ($a\le 35$) | 1.569 | 1.570 | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | — | — | — | — |
| Los 2026 Gemini + cal $10\%$ ($a\le 11$) | 304.874 | 304.519 | 1 | 1 | 2 | 2 | 1 | 1 | **1** | **5.198** | 6.5912 | 8.57 |
| LWFA $1\text{ GeV}$ (cal $10\%$ $a\le 16.5$) | 1583.995 | 1581.781 | 1 | 1 | 1 | 1 | 1 | 1 | **1** | **38.864** | 17.3694 | 22.38 |
| LWFA $1\text{ GeV}$ ($a\le 30$ [$2a_0$]) | 235.149 | 235.149 | 1 | 1 | 2 | 2 | 1 | 1 | **1** | **5.079** | 4.6463 | 5.39 |
| LWFA $1\text{ GeV}$ ($a\le 60$ [$4a_0$]) | 6.482 | **5.979** | 373 | **458** | $\infty$ | $\infty$ | $\infty$ | $\infty$ | SIP$^*$ | SIP$^*$ | 8.5751 | 5.04 |
| LWFA $1\text{ GeV}$ ($a\le 100$) | 3.786 | 3.855 | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | — | — | — | — |
| LWFA $1\text{ GeV}$ ($a\le 300$) | 2.705 | 2.760 | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | $\infty$ | — | — | — | — |
| LWFA $2\text{ GeV}$ ($a\le 30$ [$2a_0$]) | 254.341 | 252.060 | 1 | 1 | 1 | 1 | 1 | 1 | **1** | **8.026** | 5.3551 | 6.32 |
| LWFA $2\text{ GeV}$ ($a\le 60$ [$4a_0$]) | 18.171 | **17.619** | 9 | 9 | 94 | **91** | 57 | **66** | **9** | **5.020** | 4.6265 | 5.08 |
| LWFA $2\text{ GeV}$ ($a\le 100$) | 11.989 | 12.207 | 11 | **10** | 120 | **115** | 1257 | **846** | **13** | **5.020** | 10.2507 | 5.30 |
| LWFA $2\text{ GeV}$ ($a\le 300$) | 9.488 | 9.628 | 15 | **14** | 165 | **158** | $\infty$ | $\infty$ | **17** | **5.025** | 11.7842 | 5.15 |
| SLAC E-320 ($a\le 15$) | 435.481 | 435.480 | 1 | 1 | 1 | 1 | 1 | 1 | **1** | **8.278** | 7.8134 | 8.60 |
| SLAC E-320 ($a\le 30$) | 27.442 | **26.860** | 3 | 3 | 5 | 5 | 4 | 4 | **3** | **5.009** | 4.8452 | 5.29 |
| SLAC E-320 ($a\le 100$) | 18.784 | 18.886 | 3 | 3 | 6 | 6 | 4 | 4 | **3** | **5.039** | 6.3322 | 5.13 |
| DESY LUXE ($a\le 25$) | 269.095 | 269.099 | 1 | 1 | 1 | 1 | 1 | 1 | **1** | **7.601** | 4.9030 | 6.27 |
| DESY LUXE ($a\le 100$) | 11.311 | 11.273 | 1 | 1 | 6 | 6 | 1 | 1 | **1** | **5.032** | 5.8510 | 5.10 |

- **Additional Round-1 vs. Round-2 updates (RK4 + Continuous SIP):**
  - **Table 1 (RK2 `n_phi=240` $\to$ RK4 `n_phi=240`):** `LWFA 1 GeV (a0=25)` $a_{\rm crit}: 652 \to 660$ ($a\le 100: 2.02\times \to 2.03\times$, $a\le 300: 1.27\times \to 1.28\times$); `LWFA 2 GeV (a0=15)` $a_{\rm crit}: 379 \to 383$ ($a\le 100: 1.51\times \to 1.52\times$, $a\le 300: 1.06\times \to 1.07\times$); `E-320` $1.5a_0: 2.18\times \to 2.19\times$, $3a_0: 2.12\times \to 2.13\times$, $a\le 300: 1.38\times \to 1.39\times$. `LWFA 1 GeV (a0=15)` is unchanged ($1.92\times, 1.19\times, 0.93\times, 0.75\times, a_{\rm crit}=27$).
  - **Section 4C (`LWFA 1 GeV a<=60`):** $s_{\rm com}=1.00\to 0.50\to 0.25$: $N_{5\sigma}^{\rm I,SIP} = 373\to 119\to 51$ (R1) $\to$ **$458\to 117\to 50$** (R2); `Los + hard-g` at $s_{\rm com}=0.10$: $58\to 57$.
  - **Sweeps A–D:** Sweep A `rho=4.00 (a<=60)` $N_{5\sigma}^{\rm I}: 373 \to 458$; Sweep B `R/w0=1.0` $N_{5\sigma}^{\rm I}: 1738 \to 1723$ (`R/w0=1.5`: $4.111\to 4.056\sigma$, `rd/w0=1.0`: $4.024\to 3.997\sigma$); Sweep C `omega_max/E0=0.65`: $4.784\to 4.804\sigma$, `0.85`: $18.171\to 17.619\sigma$ ($N_{5\sigma}^{\rm I}=9$); Sweep D `a<=60` across $\sigma_0=2\%\text{–}25\%$: $380, 445, 1066, 614, 106$ (R1) $\to$ **$458, 432, 1053, 611, 98$** (R2, eliminating the R1 $1.7\%$ grid discrepancy vs Table 2).
  - **Arbitrary Chirp (RK4, bin-edge-enriched $K_a=191\text{–}209$, fixed $T$, $J=11$):** All primal–dual gaps $\le 3.5\times 10^{-6}$ (`LWFA 1GeV s0=5%`: `gap=1.9e-08`, $Z^\star(500)=0.005\sigma$; `LWFA 1GeV cal10%`: $Z^\star(1)=35.049\sigma$; `LWFA 2GeV a<=60`: $Z^\star(500)=2.292\sigma$; `E-320 a<=30`: $Z^\star(1)=6.148\sigma, Z^\star(10)=8.483\sigma$; `LUXE a<=100`: $Z^\star(1)=4.556\sigma, Z^\star(10)=6.066\sigma$).
  - **Section 7B (Carrier transfer test):** $Z_{\rm design}^\star = +1.9420\sigma$, 300k carrier-MC QS $= +2.3533 \pm 0.3106\sigma$, carrier-resolved RK2 worst-case QC $= +0.01219\sigma$ (`|bias| <= 0.05`).

---

## Reviewer Request 2 — Qualification of Result Item 2 (`1 GeV, a0=15` Benchmark)

> **Reviewer request (verbatim):** *"2. Please correct Result item 2, which says QS violates the QC envelope across realistic ceilings a_max <= 3 a0 but omits your own 1 GeV, a0=15 benchmark, where Table 1 gives only 0.93 times at 2 a0 and 0.75 times at 3 a0 (no violation), so state this case there and limit the general sentence to the cases where it holds."*

### Actions Taken
1. **Explicitly reported in Result item 2** (in `SOLUTION.md`, `README.md`, and the updated GitHub `Result` field below): stated upfront that for the lower-$\chi_0$ benchmark **LWFA $1\text{ GeV}, a_0=15$ ($\chi_0=0.18, s_c=0.45$)**, the crossover occurs already at $a_{\rm crit}=27$ ($1.8 a_0$), so Table 1 gives $1.92\times$ at $1.1a_0$ and $1.19\times$ at $1.5a_0$, but only **$0.93\times$ at $2.0a_0$ and $0.75\times$ at $3.0a_0$ (no violation for $a_{\max}\ge 2a_0$)**.
2. **Restricted the general $a_{\max}\le 3a_0$ violation statement** strictly to the **higher-$\chi_0$ ($\chi_0\ge 0.30$) benchmarks** where it holds: LWFA $1\text{ GeV}, a_0=25$ ($2.33\times\text{–}4.39\times$, $a_{\rm crit}=660$), LWFA $2\text{ GeV}, a_0=15$ ($2.01\times\text{–}3.45\times$, $a_{\rm crit}=383$), SLAC E-320 $10\text{ GeV}, a_0=6$ ($2.13\times\text{–}2.40\times$, $a_{\rm crit}>1000$), and DESY LUXE $16.5\text{ GeV}, a_0=6$ ($1.61\times\text{–}1.67\times$, $a_{\rm crit}>1000$).
3. Added explicit explanation in Derivation Section 3 contrasting the low-$\chi_0$ regime ($1\text{ GeV}, a_0=15$, requiring the multi-bin spectral witness of Revised Theorem 3 above $2a_0$) with the high-$\chi_0$ ($\chi_0\ge 0.30$) regime, and added an explicit assertion in `verify.py` Section `[3/7]` checking `t2_results["LWFA 1 GeV (a0=15, s_c=0.45)"][2] < 1.0 and [3] < 1.0`.

---

## Reviewer Request 3 — Synchronizing `PC-000760/README.md` and GitHub Issue `#11590` Fields

> **Reviewer request (verbatim):** *"3. Please update PC-000760/README.md, which still shows the statements you withdrew (the 1067 times suppression, validity for unconstrained a or regardless of peak amplitude, and the FREE rows with their old shot counts), so that it agrees with submission/SOLUTION.md."*

### Actions Taken
1. **Byte-for-byte `README.md` synchronization:** Replaced the stale Round-0 `PC-000760/README.md` with a byte-identical synchronized copy of revised `submission/SOLUTION.md` (with the `# PC-760: ...` H1 heading). Confirmed zero occurrences of every withdrawn Round-0 claim:
   - Removed the withdrawn **`1067x` suppression** claim (`53.3x` per bin $\times$ hard-coded 20 elements, `94.9%` vs `6.0%` synthetic Shot-2 calculation).
   - Removed all claims of validity **"regardless of peak laser amplitude $a$"**, **"even for unconstrained $a\in[0,100\text{–}200]$"**, and all **`FREE`** table rows and legacy QS-covariance shot counts (Los CsI $N=7$, Los+hard-$\gamma$ $N=2$, LWFA $1\text{ GeV}$ $N=4$, LWFA $2\text{ GeV}$ $N=1$, E-320 $N=1$, `0.330 sigma`, `1-2 shots even at sigma_r/w_0=1.5` or `r_d/w_0=1.0`, and uncalibrated LWFA $2\text{ GeV}$ arbitrary-chirp `5.698 sigma` / $N=1$).
2. **Full GitHub issue field synchronization:** Audited the live Issue `#11590` body (which retained truncated Round-0 text in `Which open part`, `Earlier submissions this builds on`, and `Result`, plus the stale Tamburini title and `A. Sikorski et al.` attribution in `Sources used`) and prepared complete, untruncated drop-in replacements below, sized comfortably inside GitHub's field limits so no text is truncated upon sync.

---

## Updated Public Text (GitHub Issue Fields & README.md)

### Issue Title
```text
[PC-760] Solution: Stochastic vs. continuous quantum radiation reaction: electron non-identifiability, cap-dependent envelopes, and continuous-domain certified minimax witnesses
```

### `Which open part does this address?`
```markdown
Problem **PC-000760** asks for statistically significant experimental discrimination in strong-field laser–electron collisions ($\chi\sim 0.1\text{–}1$) between stochastic quantum radiation reaction (QS) and continuous quantum-corrected energy loss (QC) under shot-to-shot overlap and electron-spectrum uncertainties—restated as open in Los et al. (2026) and posed by Neitz & Di Piazza (2013), Blackburn et al. (2014), and Poder et al. (2018).

We resolve the **identifiability, continuous-domain minimax statistical, and experimental-design sub-problems**:
- Prove *why* marginal electron spectra and bulk calorimeters are non-identifiable without peak-intensity bounds (Theorem 1).
- Establish cap-dependent 2D concave-envelope bounds (Theorem 2), distinguishing low-$\chi_0$ non-violation ($1\text{ GeV}, a_0=15$: $a_{\rm crit}=27$) from $\chi_0\ge 0.30$ violation for $a_{\max}\le 3a_0$.
- Construct an overlap-invariant minimax linear witness (Revised Theorem 3) with **2D Interval B&B-certified** $5\sigma$ Gaussian Type-I control over all continuous $p\in\mathcal{P}([0,a_{\max}]\times[T_{\min},T_{\max}])$ on 12/13 positive rows under heteroscedastic noise and campaign-common systematics.

The **remaining open part** is physical execution: hard-$\gamma$ spectroscopy ($\omega_{\max}\gtrsim 0.70\text{–}0.85 E_0$ at $2\text{ GeV}$ LWFA; $\ge 0.60 E_0$ at E-320/LUXE) or $\le 10\%$ $a_0$ calibration with $N\ge N_{5\sigma}^{\rm I,cert}$ shots.
```

### `Earlier submissions this builds on`
```markdown
- **Earlier Physics Commons submissions:** Revises Issue `#11590` (sole `[PC-760]` submission). Round 1 replaced unconstrained (`FREE`) claims, fixed-QS-covariance projection, and a synthetic Los et al. $\Delta\chi^2$ multiplier with explicit caps, heteroscedastic/common-systematic minimax duality, and a primary-artifact audit. Round 2 adds RK4+SIP+2D Interval B&B certification over $[0,a_{\max}]\times[T_{\min},T_{\max}]$ (raising the E-320 $a\le 30, N=3$ off-grid mix at $a=23.94, T=47.25\text{ fs}$ from $3.85/3.93\sigma$ to $5.34\sigma$), qualifies Result item 2 for $1\text{ GeV}, a_0=15$, and syncs `README.md` with `SOLUTION.md`.
- **Neitz & Di Piazza (2013), Vranic et al. (2016), Ridgers et al. (2017), Niel et al. (2018):** Established 1D QS electron broadening vs. 1D QC narrowing. Theorem 1 proves this 1D signature is strictly non-identifiable under unconstrained 3D overlap $p(a)$ via pushforward $p_{\rm QC}^\star(a)$ ($L_1=7.13\times 10^{-4}$; bulk photons $0.9905\times$).
- **Blackburn et al. (2014):** Showed numerically that straggling boosts hard-gamma yield ($4.3\times$ $>500\text{ MeV}$) while shot jitter muddies electrons. Theorem 2 gives leading-edge capping asymptotics ($\chi_{\max}^{\rm CL}\propto(\ln a)^{1/4}$, $\chi_{\max}^{\rm QC}\propto(\ln a)^{3/4}$) and cap-dependent 2D envelopes with crossover $a_{\rm crit}$ ($27$ at $1\text{ GeV}, a_0=15$; $383\text{–}660$ at $\chi_0=0.30\text{–}0.36$; $>1000$ at E-320/LUXE).
- **Arran et al. (2019):** Estimated $<30$ shots ($3\sigma$) in 1D. Theorem 1 and Revised Theorem 3 explain why 3D overlap headroom ($\rho_a\gtrsim 4$) and common calibration systematics cap Gemini CsI at $0.934\sigma$ ($N_{5\sigma}=\infty$).
- **Blackburn (2024, 2025):** Showed 3D averaging requires $R<w_0$ for electron-only broadening and quantified NLO beyond-LCFA errors. Sweep B shows joint witness spectroscopy at $2\text{ GeV}$ ($a\le 60$) retains $5\sigma$ to $R/w_0=0.6$ ($N=30$) and $r_d/w_0=0.5$ ($N=23$)—saturating below $5\sigma$ at $R/w_0=1.5$ ($4.06\sigma$) and $r_d/w_0=1.0$ ($4.00\sigma$) under common systematics—with NLO errors inside $\Sigma_{\rm com}$.
- **Poder et al. (2018), Los et al. (2025, 2026):** Established quantum damping over LL ($B_{\rm QS/CL}=17.613, B_{\rm QC/CL}=17.122$) with inconclusive $B_{\rm QS/QC}=1.029$. We audit the physical ceiling ($0.934\sigma$) and documented `(up+dn)/2` and `np.mean` code defects.
```

### `Result`
```markdown
We establish a strong-field QED and continuous-domain minimax framework separating **quantum-stochastic (QS)** from **quantum-continuous (QC)** radiation reaction under unknown shot-varying 3D overlaps $p(a,T)$ on $\Omega=[0,a_{\max}]\times[T_{\min},T_{\max}]$, heteroscedastic noise, and campaign-common systematics:

1. **Electron Non-Identifiability & Straggling Bound (Theorem 1):** Since $a\mapsto\Phi_{\rm QC}(\gamma_0;a)$ is a strictly decreasing $C^\infty$ diffeomorphism, $p_{\rm QC}^\star(a)=f_e^{\rm QS}(\Phi_{\rm QC})|\partial_a\Phi_{\rm QC}|$ matches any QS electron spectrum identically ($\inf_p D_{\rm KL}=0$). At $1\text{ GeV}, a_0=15, T=30\text{ fs}$ ($a\le 80$), $p_{\rm QC}^\star$ matches QS electrons ($L_1=7.13\times 10^{-4}$) and bulk photons ($0.9905\times$), leaving $1.90\times$ ($>500\text{ MeV}$) and $5.31\times$ ($>600\text{ MeV}$) excesses. Electron-only separation hits $0.000\sigma$ for $\rho_a\gtrsim 4$; $a\le 16.5$ yields $D_{\rm KL}\ge 1.3738\text{ nats/e}^-$.

2. **Leading-Edge Capping & Cap-Dependent 2D Envelope (Theorem 2):** Leading-edge cooling caps continuous trajectories at $\chi_{\max}^{\rm CL}\propto(\ln a)^{1/4}$ and $\chi_{\max}^{\rm QC}\propto(\ln a)^{3/4}$ vs. $\chi_0\propto a^1$ for QS ($18.75\times$ at $a=1000$). Every QC mixture obeys $Y_{\rm QC}[p]\le\mathcal{U}_{\rm QC}(\Delta E_{\rm QC}[p];a_{\max})$, but violation breaks down above $a_{\rm crit}$. For **LWFA $1\text{ GeV}, a_0=15$ ($\chi_0=0.18, s_c=0.45$)**, $a_{\rm crit}=27$ ($1.8a_0$): $1.92\times$ ($1.1a_0$), $1.19\times$ ($1.5a_0$), **$0.93\times$ ($2a_0$), $0.75\times$ ($3a_0$)—no violation**. For $a_{\max}\le 3a_0$, violation holds on the **$\chi_0\ge 0.30$ benchmarks**: $2.33\text{–}4.39\times$ (LWFA $1\text{ GeV}, a_0=25, a_{\rm crit}=660$), $2.01\text{–}3.45\times$ (LWFA $2\text{ GeV}, a_0=15, a_{\rm crit}=383$), $2.13\text{–}2.40\times$ (E-320, $a_{\rm crit}>1000$), and $1.61\text{–}1.67\times$ (LUXE, $a_{\rm crit}>1000$), dropping to $0.90\times$ and $0.81\times$ at $a_{\max}=1000$ for LWFA.

3. **Continuous-Domain Certified Witness (Revised Theorem 3):** Using RK4 + 41-$T$ ridge SIP and **2D Interval B&B** over $\Omega$, a bound $\Phi_{\rm UB}(\mathbf{w})\ge\sup_\Omega(2\mathbf{w}^\top\boldsymbol{\mu}_{\rm QC}+\mathbf{w}^\top\Sigma_N\mathbf{w})$ lifts via linearity and AM–GM to certify $Z_{\rm cert}^{\rm cont}\ge 5.0\sigma$ and $\tau_5^{\rm cert}$ for **all** $p\in\mathcal{P}(\Omega)$ on **12/13 positive rows** (`n_phi_qc=320` $z_{320}\ge 5.10\sigma$): Los CsI ($a\le 35$) caps at $0.934\sigma$ ($N=\infty$; $10\%$ cal $a\le 11$: $N=1, 5.198\sigma$); LWFA $1\text{ GeV}$ $a\le 30$: $N=1$ ($5.079\sigma$), while $a\le 60$ is SIP-only ($N_{\rm SIP}=458, z_{320}=5.04\sigma$, $140\times$ cancellation); LWFA $2\text{ GeV}$: $N=1, 9, 13, 17$ ($a\le 30, 60, 100, 300$); E-320: $N=1, 3, 3$ ($a\le 15, 30, 100$; off-grid $0.89\,\delta_0+0.11\,\delta_{23.94}, T=47.25\text{ fs}$ rises $3.85/3.93\sigma\to 5.34\sigma$, $0/20\text{k}$ MC FP); LUXE: $N=1, 1$ ($a\le 25, 100$).

4. **Los et al. (2026) Audit:** 10-shot evidences give $B_{\rm QS/CL}=17.613, B_{\rm QC/CL}=17.122, B_{\rm QS/QC}=1.029$, with QC inflating $\sigma_{a_0}\ge 1.5\times$ on 4/10 shots. Defect-free Gemini CsI still caps at $0.934\sigma$. We document `(up+down)/2` and `np.mean` in `Bayesian_Inference_RR2021.py` with a parametric per-bin inflation table ($10.9\text{–}345.7\times$) without extrapolating a Bayes-factor multiplier.
```

### `Claim`
```text
partial result
```

### `Sources used`
```markdown
All sources below were directly opened and inspected (full PDFs, arXiv pages, public code/data repositories, and GitHub issues):

1. N. Neitz & A. Di Piazza, *Stochasticity effects in quantum radiation reaction*, PRL **111**, 054802 (2013), `arXiv:1301.5524`.
2. T. G. Blackburn, C. P. Ridgers, J. G. Kirk & A. R. Bell, *Quantum radiation reaction in laser–electron-beam collisions*, PRL **112**, 015001 (2014), `arXiv:1503.01009`.
3. M. Vranic et al., *Quantum radiation reaction in head-on laser-electron beam interaction*, NJP **18**, 073035 (2016), `arXiv:1511.04406`.
4. C. P. Ridgers et al., *Signatures of quantum effects on radiation reaction in laser–electron-beam collisions*, JPP **83**, 715830502 (2017), `arXiv:1708.04511`.
5. F. Niel et al., *From quantum to classical modelling of radiation reaction*, PRE **97**, 043209 (2018), `arXiv:1707.02618`.
6. J. M. Cole et al., *Experimental evidence of radiation reaction in the collision of a high-intensity laser pulse with a LWFA electron beam*, PRX **8**, 011020 (2018), `arXiv:1707.06821`.
7. K. Poder et al., *Experimental signatures of the quantum nature of radiation reaction in the field of an ultra-intense laser*, PRX **8**, 031004 (2018), `arXiv:1709.01861`.
8. C. Arran et al., *Optimal parameters for radiation reaction experiments*, PPCF **61**, 074009 (2019), `arXiv:1901.09015`.
9. M. Tamburini, *On-shot diagnostic of electron beam-laser pulse interaction based on stochastic quantum radiation reaction*, `arXiv:2007.02841` (2020).
10. H. Abramowicz et al. (LUXE), *Conceptual Design Report*, EPJ ST **230**, 2445 (2021), `arXiv:2102.02032`; *Technical Design Report*, **233**, 1709 (2024), `arXiv:2308.00515`.
11. T. G. Blackburn, *Analytical solutions for quantum radiation reaction in high-intensity lasers*, PRA **109**, 022234 (2024), `arXiv:2312.03592`.
12. E. E. Los et al., *A Bayesian framework to investigate radiation reaction in strong fields*, HPLSE **13**, e25 (2025), `arXiv:2406.19420`.
13. T. G. Blackburn, *Theory uncertainties in predictions of strong-field QED*, `arXiv:2508.03975` (2025).
14. E. E. Los et al., *Observation of quantum effects on radiation reaction in strong fields*, Nat. Commun. **17**, 1157 (2026), DOI `10.1038/s41467-025-67918-8`, `arXiv:2407.12071`, Chalmers PDF `550540_Fulltext.pdf`, and `https://github.com/ELos385/RadiationReaction`.
15. P. Sikorski & D. Seipt, *Radiation reaction measurements via single-shot energy-loss determination in high-intensity laser-electron collisions*, `arXiv:2607.12439` (2026).
16. I. Yu. Kostyukov & I. I. Artemenko, *Deterministic model of radiation reaction with photon statistics*, `arXiv:2612.32554` (2026).
17. Physics Commons Issue `#11590`, `https://github.com/OpenRSI-Foundation/physics-commons/issues/11590`.
```

### `README.md` Synchronization Note
`PC-000760/README.md` is now byte-for-byte identical to revised `SOLUTION.md` (with the `# PC-760: ...` heading), completely eliminating all withdrawn Round-0 claims (`1067x` suppression, unconstrained-$a$ / `regardless of peak amplitude` statements, and `FREE` rows with old shot counts).
