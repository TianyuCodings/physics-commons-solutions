# Round 3 Revision Summary for PC-002333 (GitHub Issue #11704)

This revision directly addresses both Round 3 reviewer requests on Issue #11704 (`<!-- pc-intake:revision-2 -->`, 2026-12-30) by (1) correcting the variational direction and scope of the large-$d$ analytic arguments throughout `SOLUTION.md` so large-$d$ stability is explicitly stated as analytically undecided, and (2) determining the isolated-stripe zero-longitudinal-pressure equilibrium linear density $\nu^*$ via a high-statistics multi-seed Ewald-DMC equation-of-state scan ($\nu = 1.0$–$6.0\,r_0^{-1}$ at $L_x = 8.0$ and $L_x = 12.0$) and comparing matched-$dt$ multi-seed periodic arrays against the isolated stripe right at $\nu^*$ (and across the surrounding 2D $(\nu, d)$ grid).

*(Prior Round 1–2 summary: Round 2 diagnosed the tight-$R_m=1.7$ Jastrow variance spike and $\tau_{\rm th} \ll \tau_{\rm diff} = d^2/8$ hysteresis, switched to $R_m = 3.5$ with multi-seed UNR-DMC and long dual-start thermalization, proved the pinned-to-unpinned IMS penalty $-\varepsilon\langle\cos Qy\rangle$, and explicitly withdrew the prior single-seed $\theta = 1.24$ crossover claim, $f_{\rm Leggett}(24) = 0.0000$, and all prior positive finite-$N$ IMS #9964 certificates. All Round 2 withdrawals remain in effect and are further confirmed by the expanded $n = 3$–$6$ production ensemble here.)*

---

## Response to Reviewer Request 1

> *1. Please revise the statements in SOLUTION.md that large-d repulsion is 'established' or 'proved asymptotically' by Theorems 1 and 2: the positive Hartree term for a product of isolated-stripe states is a variational upper bound on the array energy, so it cannot show e_array(d) > e_iso, and the van der Waals term is a Luttinger-liquid estimate of density fluctuations only. Either give a lower bound or controlled argument covering the remaining correlation terms, or label this as a heuristic argument and state that large d is not decided by it.*

### Exact before / after revisions
1. **Removed all claims that large-$d$ repulsion is "proved asymptotically" or "established asymptotically":** Revised title, `## Result`, `## Which open part`, `## Derivation` Section 2, `## Verification`, and `## Comparison with known results` to eliminate every statement claiming Theorems 1–2 establish or prove large-$d$ repulsion.
2. **Explicit variational direction of Proposition 1 (formerly Theorems 1 & 2 part 1):** Longitudinal Fourier positivity $\tilde{V}(k_x, b) > 0$ ($\forall k_x \in \mathbb{R}, b > 0, \theta < \pi/2$), staggered-chain repulsion above $(b/a)_c(\theta)$ (now explicitly noting **attraction** below $(b/a)_c$: $F_{\rm stag}(0.50, 1.08) = -0.22357 < 0$), and finite-width Hartree convexity are explicitly stated as yielding a **variational upper bound** on the array ground-state energy for an uncorrelated product trial state:
   $$e_{\rm array}(d; \nu) \le \frac{\langle \Psi_{\rm prod} | \hat{H} | \Psi_{\rm prod} \rangle}{N} = e_{\rm iso}(\nu) + \Delta e_{\rm H}^{\rm (array)}(d; \nu),$$
   which **cannot** prove $e_{\rm array}(d) > e_{\rm iso}$ because negative inter-stripe correlations, transverse polarization, or bosonic exchange are not bounded from below by a product state.
3. **Added Proposition 2 (conditional rigid-1D-line correlation lower bound) & explicit 2D scope limit:** Proved (and verified numerically in `verify.py` Module 2) that for idealized strictly 1D parallel lines without inter-line particle exchange, Fourier positivity $\tilde{V}(k_x, b) > 0$ gives the exact non-perturbative lower bound $e_{\rm array}^{\rm (1D\text{-}lines)}(d) - e_{\rm iso}^{\rm (1D\text{-}line)} \ge \frac{\pi^2}{3} D\cos^2\theta\,\nu d^{-2} - S_{\max}(\zeta(3)D d^{-3} + \zeta(12)A d^{-12})$ conditional on a uniform intra-line structure-factor bound $S_{\rm avg}(k_x) \le S_{\max}$ ($k_x \ne 0$). Explicitly listed the three unproved ingredients preventing extension to the 2D continuum: (i) transverse excursions / valley exchange ($-K_{\rm cut}$), (ii) transverse polarization / distortion, and (iii) an *a priori* $N$-independent upper bound on $S_{\rm intra}(k_x)$ excluding staggered longitudinal clustering.
4. **Relabeled Luttinger-liquid van der Waals scaling as a heuristic perturbative estimate:** Separated the exact Weber–Schafheitlin integral $I_{\rm vdW}(\theta) = \frac{2}{3} + \frac{2}{5}\sin^4\theta$ into its own **"Heuristic Perturbative Estimate"** subsection (covering only $O(\tilde{V}^2)$ long-wavelength longitudinal density fluctuations of rigid 1D Luttinger liquids) and stated explicitly in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` that **asymptotic large-$d$ stability ($d \to \infty$) in 2D is not decided analytically**.

---

## Response to Reviewer Request 2

> *2. Please either determine the zero-pressure linear density and compare arrays with the isolated stripe there (your scan in SOLUTION.md gives e_iso = -0.0721(27) at nu = 3.0, below -0.0683(8) at the nu = 2.0 used for the arrays, at the edge of the scan, so no minimum in nu is established), or restrict 'no bound minimum' and the zero-pressure statements to the fixed densities actually computed.*

### Determination of $\nu^*$ and equilibrium-density array comparison
1. **Resolved isolated-stripe zero-pressure linear-density minimum at $\theta = 1.08, C_h = 0.33$:**
   Using our Numba-accelerated Ewald-DMC engine (`run_qmc_production.py`, verified against pure-NumPy `eval_ewald` to relative error $5.68\times 10^{-14}$ and live-spot-checked by pure-NumPy DMC in `verify.py` Module 4), we scanned $\nu \in [1.0, 6.0]\,r_0^{-1}$ at fixed $L_x = 8.0\,r_0$ ($R_m = 3.5$, $dt = 0.0025$, $W = 240$, $n = 4$–$6$ seeds/point):

   | $\nu/r_0^{-1}$ ($N$, $n$) | Round 2 (`Lx=8.0`, $n=2$–$4$) | Round 3 (`Lx=8.0`, $n=4$–$6$) | $y_{\rm rms}^{\rm pure}/r_0$ (kurt.) | Round 3 (`Lx=12.0`, $n=3$) $e_{\rm iso}$ ($e - \frac{1}{2}v_{\rm self}$) |
   |---:|---:|---:|---:|---:|
   | $1.0$ ($8$, $4$) | *(not run)* | $-0.04642 \pm 0.00172$ | $3.33$ ($4.47$) | — |
   | $1.5$ ($12$, $6$) | $-0.06317(356)$ | $-0.05940 \pm 0.00076$ | $3.64$ ($3.85$) | $-0.05334(87)$ ($-0.05242$) |
   | $2.0$ ($16$, $6$) | $-0.06834(78)$ | $-0.06526 \pm 0.00110$ | $3.80$ ($3.89$) | $-0.06212(261)$ ($-0.06119$) |
   | $2.5$ ($20$, $6$) | $-0.06777(65)$ | $-0.07072 \pm 0.00115$ | $3.74$ ($3.59$) | $-0.06549(256)$ ($-0.06456$) |
   | **$3.0$ ($24$, $6$)** | $-0.07209(271)$ *(edge)* | **$-0.07252 \pm 0.00122$** | **$4.08$ ($3.12$)** | $-0.06735(16)$ ($-0.06642$) |
   | **$3.5$ ($28$, $6$)** | *(not run)* | **$-0.06941 \pm 0.00101$** | **$4.66$ ($2.91$)** | **$-0.06981(113)$ ($-0.06888$)** |
   | $4.0$ ($32$, $6$) | *(not run)* | $-0.07073 \pm 0.00070$ | $4.77$ ($2.79$) | $-0.06681(64)$ ($-0.06588$) |
   | $4.5$ ($36$, $4$) | *(not run)* | $-0.06781 \pm 0.00127$ | $5.07$ ($2.68$) | — |
   | $5.0$ ($40$, $4$) | *(not run)* | $-0.06663 \pm 0.00086$ | $5.27$ ($2.49$) | — |
   | $6.0$ ($48$, $4$) | *(not run)* | $-0.06189 \pm 0.00235$ | $5.60$ ($2.37$) | — |

   - Weighted quadratic fit on $\nu \in [2.0, 4.5]$: $\nu^* = 3.36 \pm 0.09\,r_0^{-1}$, $e(\nu^*) = -0.07158\,E_0$ ($a = +0.00299 > 0$). Discrete minimum at $\nu = 3.0$ lies $-4.4\sigma$ below $\nu = 2.0$, $-3.9\sigma$ below $\nu = 5.0$, and $-4.0\sigma$ below $\nu = 6.0$.
   - At $L_x = 12.0$, the minimum persists at $\nu = 3.5$ ($-0.06981(113)\,E_0$, rising to $-0.06681(64)$ at $\nu = 4.0$), and subtracting the exact longitudinal self-image energy $\frac{1}{2}v_{\rm self}(L_x) = (1 - 3\sin^2\theta)\zeta(3)/L_x^3$ ($-0.003131$ at $L_x=8$, $-0.000928$ at $L_x=12$) aligns the minima to within $0.0005\,E_0$ ($-0.06939$ vs. $-0.06888\,E_0$).
   - Above $\nu^*$, single-stripe compression widens/flattens the profile (kurtosis $3.12 \to 2.37$), and at $\nu = 6.0$ ($R_m=2.7, dt=0.0015$), splitting into two $\nu = 3.0$ stripes ($d_0 = 20$) lowers the energy from $-0.06374(254)$ to $-0.06668(204)\,E_0$.

2. **Matched-$dt$ multi-seed periodic array vs. isolated stripe RIGHT AT equilibrium $\nu = 3.0$ (and 2D $(\nu, d)$ grid):**

   | Spacing $d/r_0$ | Round 2 ($\nu = 2.0$, $n=4$): $e(d) - e_{\rm iso}(2.0)$ | Round 3 ($\nu = 3.0$, $n=6$): $e_{\rm array}(d)$ | Round 3: $e(d) - e_{\rm iso}(3.0)$ | Significance | Product Hartree UB |
   |---:|---:|---:|---:|---:|---:|
   | $6.0$ | $+0.01885(186)$ ($+10.1\sigma$) | $+0.01214 \pm 0.00049$ | $+0.08466 \pm 0.00131$ | $+64.4\sigma$ | $+0.17202$ |
   | $8.0$ | $+0.00855(124)$ ($+6.9\sigma$) | $-0.03545 \pm 0.00112$ | $+0.03708 \pm 0.00166$ | $+22.4\sigma$ | $+0.06941$ |
   | $12.0$ | $+0.00679(192)$ ($+3.5\sigma$) | $-0.05944 \pm 0.00109$ | $+0.01308 \pm 0.00164$ | $+8.0\sigma$ | $+0.02217$ |
   | $16.0$ | $+0.00379(176)$ ($+2.2\sigma$) | $-0.06301 \pm 0.00073$ | $+0.00951 \pm 0.00142$ | $+6.7\sigma$ | $+0.01076$ |
   | $20.0$ | $+0.00564(249)$ ($+2.3\sigma$) | $-0.06507 \pm 0.00126$ | $+0.00745 \pm 0.00176$ | $+4.2\sigma$ | $+0.00638$ |
   | $24.0$ | $+0.00394(219)$ ($+1.8\sigma$) | $-0.06697 \pm 0.00127$ | $+0.00555 \pm 0.00176$ | $+3.2\sigma$ | $+0.00424$ |
   | $\infty$ | $e_{\rm iso}(2.0) = -0.06834(78)$ | $-0.07252 \pm 0.00122$ | $0$ ($y_{\rm pure} = 4.08\,r_0$) | — | $0$ |

   - At $\nu = 3.0$, $e_{\rm array}(d)$ decreases strictly monotonically across all six spacings with $\ge +3.2\sigma$ destabilization everywhere up to $d = 24\,r_0$ (confirmed at $dt = 0.0010$: $-0.06790(97)$ vs. $-0.07118(198)$).
   - All 16 additional array points on the surrounding $(\nu, d)$ grid ($\nu \in \{2.0, 2.5, 3.5, 4.0\}$, $d \in \{6, 8, 12, 16, 20, 24\}$) also lie strictly above both $e_{\rm iso}(\nu)$ and $e_{\rm iso}(3.0)$ ($+2.4\sigma$ to $+14.7\sigma$ above $e_{\rm iso}(3.0)$).
   - **Honest scope restriction:** All "no bound minimum" statements are explicitly restricted to the computed finite cells and sampled $(\nu, d)$ range ($d \le 24\,r_0$ at $\theta = 1.08$).
   - **Correction at $\theta = 1.12, C_h = 0.33$ ($L_x = 6.4$):** Scanning $\nu = 1.25$–$6.25$ shows $\nu = 2.50$ ($-0.2552(43)$) is **not** the minimum—$e_{\rm iso}$ deepens to $-0.2792(36)\,E_0$ at $\nu = 5.0$ before rising at $6.25$ ($-0.2636(47)$)—and fixed-$\nu = 1.88, 2.50$ array differences vs. $e_{\rm iso}(\nu)$ are statistically unresolved (while all lie above $e_{\rm iso}(5.0)$). We therefore restrict our resolved equilibrium-$\nu^*$ array-repulsion finding strictly to $\theta = 1.08, C_h = 0.33$.
   - **Dual-start $M=1$ coherence at equilibrium $\nu = 3.0$:** Added $n=3$ dual-start (`[str]` vs. `[uni]`) coherence runs at $\nu = 3.0$ ($d = 12$–$24\,r_0$, $\tau_{\rm th} > d^2/8$), showing even stronger bridging at $d = 12$–$16$ ($f_{\rm Leggett}^{\rm rel} = 0.915(4)/0.898(26)$ and $0.801(35)/0.837(14)$) declining smoothly at $d = 20$–$24$.

---

## Verification & Packaging Audit

- Production QMC code (`run_qmc_production.py`, Numba-accelerated, exact kernel match `rel_el = 5.68e-14` vs. pure-NumPy `eval_ewald`) and compact raw multi-seed data (`qmc_production_data.json`, 381 records, `226.6 KB`) are included in `/workspace/submission/PC-002333/`.
- Pure-Python/NumPy/SciPy `verify.py` (no `numba`, no network) runs Modules 1–3 live, live pure-NumPy VMC bounds + live pure-NumPy DMC cross-checks at $\nu = 3.0$ (Module 4), and independently audits all 381 records and every table/assertion (Modules 5–6). Verified via `cd /tmp && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I -W error -u /workspace/submission/PC-002333/verify.py`: **exit code `0` in `46.89 s`, zero warnings**.
- Updated journal citation for `arXiv:2504.02485` (`Phys. Rev. A 112, 023310 (2025)`), replaced the duplicate `README.md` with a concise file/command index, and verified all GitHub Issue #11704 section lengths are strictly below truncation cutoffs (`## Result`: `3,346 <= 3,400`; `## Which open part`: `1,393 <= 1,400`; `## Comparison with known results`: `2,329` -> `2,353 <= 2,400` with `Earlier issues: #9964.\n\n`).

---

## Ready-to-Sync Replacement Blocks for GitHub Issue #11704

### Updated Issue Title
```text
[PC-2333] Solution: Transverse phase coherence and stability of a 2D self-bound dipolar stripe liquid: Hartree bounds, equilibrium-density multi-seed Ewald-DMC, and dual-start coherence
```

### Updated `### Which open part does this address?` (1,393 chars <= 1,400)
```markdown
Addresses both open parts of PC-2333 (after #4735 and #9964) with corrected analytic scoping, equilibrium-$\nu^*$ multi-seed DMC, and dual-start coherence:
1. **Multi-stripe vs. isolated-stripe stability:** Establishes exact Fourier positivity and finite-width Hartree convexity as a **variational upper bound** on $e_{\rm array}(d)$ (not a lower bound), a conditional rigid-1D-line lower bound, and a heuristic Luttinger vdW estimate ($I_{\rm vdW}=\frac{2}{3}+\frac{2}{5}\sin^4\theta$)—stating that **large-$d$ asymptotics are not decided analytically**. Locates the isolated-stripe zero-pressure minimum at $\theta=1.08, C_h=0.33$ ($\nu^*=3.36(9)\,r_0^{-1}$; $e_{\rm iso}(3.0)=-0.07252(122)\,E_0$, confirmed at $L_x=12$) and shows via matched-$dt$ multi-seed DMC ($n=6$) that $e_{\rm array}(d)>e_{\rm iso}(3.0)$ monotonically across $d=6$–$24\,r_0$ ($+64.4\sigma$ to $+3.2\sigma$; all 22 sampled $(\nu,d)$ arrays exceed $e_{\rm iso}(3.0)$), excluding binding over the computed cells ($d\le 24\,r_0$). At $\theta=1.12$, $\nu=2.5$ is not the minimum ($e_{\rm iso}$ drops to $\nu=5.0$).
2. **Transverse coherence:** Dual starts converge for $\tau_{\rm th}>d^2/8$ at $\nu=2.0$ and $\nu=3.0$ ($M=1, d=12$–$24$), with $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle<0$ in $M=2$. Open: rigorous 2D large-$d$ correlation lower bound ($d>24\,r_0$) and unbiased worm-PIMC $f_\perp$ for bridged arrays.
```

### Updated `### Earlier submissions this builds on` (2,353 chars <= 2,400)
```markdown
Earlier issues: #9964.

| Prior work | Scope & published result | Quantitative advance / revision here |
|---|---|---|
| **Staudinger et al. (2023)** (`2208.05028`) | Homogeneous HNC-EL/0 only ($\rho_c=0.2023, e=-0.049, \lambda=11.70$ at $\theta=1.08, C_h=0.33$; $e=-0.208$ at $\theta=1.12$). No modulated/isolated stripes. | Pure-VMC bounds ($-0.0341(21)$) and multi-seed DMC resolve the isolated-stripe minimum $\nu^*=3.36(9)\,r_0^{-1}$ ($e_{\rm iso}(3.0)=-0.07252(122)$ at $\theta=1.08$, beating HNC) and show $e_{\rm array}(d)>e_{\rm iso}(3.0)$ ($+64.4\sigma$ to $+3.2\sigma$ across $d=6$–$24\,r_0$). |
| **Recati & Stringari (2023)** (`2405.09537`) | Posed whether Staudinger et al.'s self-bound 2D stripes are coherently coupled and supersolid. | Box-constrained stripes remain strongly bridged ($f_{\rm Leggett}^{\rm rel}\approx 0.75$–$0.92$ at $d=12$–$16$ for $\nu=2,3$); decoupling holds only conditionally on $d\to\infty$ expansion (seen by DMC for $d\le 24$, analytically undecided at $d\to\infty$). |
| **He et al. (2025)** (`2512.13280`) & **Sánchez-Baena (2025)** (`2504.02485`) | Trapped quasi-2D eGPE ($f_s^{\rm Leggett}=0.90(1)$ at $70^\circ$, disconnected at $80^\circ$; repulsive Gaussian inter-stripe energy). | Strictly-2D $1/r^{12}$ counterpart: exact Fourier positivity & finite-width Hartree upper bound, conditional rigid-1D-line lower bound, and heuristic Luttinger vdW estimate ($I_{\rm vdW}=\frac{2}{3}+\frac{2}{5}\sin^4\theta$, $|\Delta e_{\rm vdW}|/\Delta e_{\rm H}\le 1.28\times 10^{-5}$ at $\nu=3$). |
| **Bombin+ (2017)** (`1708.07673`) vs. **Cinti & Boninsegni (2019)** (`1906.05782`) | Repulsive high-density DMC/PIGS vs. Worm-PIMC dispute on transverse OBDM and superfluidity. | Directly shows mixed-DMC OBDM ($n_1^{\rm mixed}(0,d/2)=0.935$) violates the exact pure Cauchy–Schwarz bound ($\le 0.739$) on equilibrated broad stripes at $d=24$. |
| **Issues #4735 & #9964** (Qian & Hao / Qian) | #4735: unpinned twist $=1$; #9964: analytic IMS $e_{\rm array}-e_{\rm strip}\ge B-K_{\rm cut}$ and $k_x=0$ positivity without numerical evaluation. | Extends #9964 to all $k_x$, staggered chains, and pinned-to-unpinned bound $-\varepsilon\langle\cos Qy\rangle$; shows $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle<0$ across $d=12$–$24$ in $M=2$ dual-start DMC, confirming withdrawal of Round 1 positive IMS certificates. |
```

### Updated `### Result` (3,346 chars <= 3,400)
```markdown
For the 2D untrapped dipolar Bose Hamiltonian of Staudinger et al. (*Phys. Rev. A* **108**, 033303, 2023), $\hat{H} = -\frac{\hbar^2}{2m}\sum_i \nabla_i^2 + \sum_{i<j}[\frac{C_{dd}}{4\pi}\frac{1 - 3\sin^2\theta \cos^2\phi_{ij}}{r_{ij}^3} + \frac{A}{r_{ij}^{12}}]$ ($\theta>\arcsin(1/\sqrt{3})$; units $r_0, E_0, A=E_0 C_h^{12}$), exact Hartree identities, pure-VMC upper bounds ($N=24$), and 381 matched-$dt$ multi-seed / dual-start ($\eta_s=0$) Ewald-DMC runs give four results:

1. **Exact Hartree variational upper bound & heuristic vdW (large-$d$ undecided):** Longitudinal Fourier positivity $\tilde{V}(k_x,b)>0$ ($\forall k_x, b>0, \theta<\pi/2$) and finite-width convexity prove an uncorrelated product of isolated stripes has energy $e_{\rm iso}(\nu)+\Delta e_{\rm H}(d)$ with $\Delta e_{\rm H}(d)=\frac{\pi^2}{3}\cos^2\theta\,\nu d^{-2}+\frac{2\pi^4}{15}\cos^2\theta\,\nu\sigma_y^2 d^{-4}+O(d^{-6})>0$. As a **variational upper bound** on $e_{\rm array}(d)$, this cannot prove $e_{\rm array}(d)>e_{\rm iso}$. For rigid 1D lines without exchange, Fourier positivity gives a conditional lower bound $+O(d^{-2})-S_{\max}O(d^{-3})$, while Luttinger-liquid vdW ($I_{\rm vdW}(\theta)=\frac{2}{3}+\frac{2}{5}\sin^4\theta$, $|\Delta e_{\rm vdW}|/\Delta e_{\rm H}\le 1.28\times 10^{-5}$ at $\nu=3, K=10, d=11.7$) is a **heuristic perturbative estimate** of longitudinal density fluctuations only; **large-$d$ stability in 2D is undecided analytically**.
2. **Equilibrium $\nu^*$ & matched-$dt$ arrays ($\theta=1.08, C_h=0.33$):** Scanning $\nu=1.0$–$6.0\,r_0^{-1}$ at $L_x=8.0$ ($R_m=3.5, dt=0.0025, n=4$–$6$) resolves an isolated-stripe minimum $\nu^*=3.36(9)\,r_0^{-1}$ (discrete $\nu=3.0$: $e_{\rm iso}=-0.07252(122)\,E_0$, $y_{\rm pure}=4.08\,r_0$; $-4.4\sigma$ vs. $\nu=2.0$, $-3.9\sigma$ vs. $5.0$, $-4.0\sigma$ vs. $6.0$; confirmed at $L_x=12.0$ with minimum at $\nu=3.5$). At $\nu=3.0$ ($n=6$), $e_{\rm array}(d)$ decreases strictly monotonically across $d=6,8,12,16,20,24\,r_0$, exceeding $e_{\rm iso}(3.0)$ by $+0.08466(131)$ [$+64.4\sigma$], $+0.03708(166)$ [$+22.4\sigma$], $+0.01308(164)$ [$+8.0\sigma$], $+0.00951(142)$ [$+6.7\sigma$], $+0.00745(176)$ [$+4.2\sigma$], $+0.00555(176)\,E_0$ [$+3.2\sigma$] (all 22 sampled $(\nu,d)$ arrays for $\nu\in[2,4], d\in[6,24]$ exceed $e_{\rm iso}(3.0)$). No bound minimum appears over the computed cells ($d\le 24\,r_0$). At $\theta=1.12$ ($L_x=6.4$), $e_{\rm iso}$ deepens to $-0.2792(36)$ at $\nu=5.0$ before rising at $6.25$; fixed-$\nu=1.88,2.50$ arrays are unresolved vs. $e_{\rm iso}(\nu)$ but lie above $e_{\rm iso}(5.0)$.
3. **Dual-start coherence & IMS (#9964) audit:** For $\tau_{\rm th}>d^2/8$, $M=1$ $f_{\rm Leggett}^{\rm rel}$ declines from $0.749(20)/0.763(29)$ ($d=12$, str/uni) to $0.412(148)/0.503(211)$ ($d=24$) at $\nu=2.0$, and $0.915(4)/0.898(26)$ to $0.526(101)/0.752(37)$ at $\nu=3.0$. In $M=2$ ($\nu=2.0, n=3$), both $B-K_{\rm cut}$ and $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle$ are negative across $d=12$–$24$.
4. **Conditional decoupling & OBDM bias:** Decoupling ($f_\perp\le f_{\rm Leggett}(d)\to 0$) is conditional on $d\to\infty$ expansion (not proved analytically); box-constrained $d=12$–$16$ arrays remain bridged ($f_{\rm Leggett}^{\rm rel}\approx 0.75$–$0.92$). Mixed-DMC OBDM ($0.935$) violates the pure Cauchy–Schwarz bound ($\le 0.739$) at $d=24$.
```

### Updated `### Sources used`
```markdown
Only sources directly downloaded, opened, and inspected during this investigation are listed below (with exact arXiv titles and authors):

1. A. Recati and S. Stringari, *Supersolidity in ultra-cold dipolar gases*, Nat. Rev. Phys. **5**, 735–743 (2023), <https://arxiv.org/abs/2405.09537>.
2. C. Staudinger, D. Hufnagl, F. Mazzanti, and R. E. Zillich, *Striped Ultradilute Liquid of Dipolar Bosons in Two Dimensions*, Phys. Rev. A **108**, 033303 (2023), <https://arxiv.org/abs/2208.05028>.
3. Y. He, H. Zhen, M. K. Parit, M. Huang, N. Defenu, J. Boronat, J. Sánchez-Baena, and G.-B. Jo, *Observation of a supersolid stripe state in two-dimensional dipolar gases* (2025), <https://arxiv.org/abs/2512.13280>.
4. P. B. Blakie, *Superfluid fraction tensor of a two-dimensional supersolid*, J. Phys. B: At. Mol. Opt. Phys. **57**, 115301 (2024), <https://arxiv.org/abs/2308.14001>.
5. J. Sánchez-Baena, *Tilted dipolar bosons in the quasi-two-dimensional regime: From liquid stripes to droplets*, Phys. Rev. A **112**, 023310 (2025), <https://arxiv.org/abs/2504.02485>.
6. A. Macia, F. Mazzanti, J. Boronat, and R. E. Zillich, *Microscopic description of anisotropic low-density dipolar Bose gases in two dimensions*, Phys. Rev. A **84**, 033625 (2011), <https://arxiv.org/abs/1105.5914>.
7. R. Bombin, J. Boronat, and F. Mazzanti, *Dipolar Bose Superstripes*, Phys. Rev. Lett. **119**, 250402 (2017), <https://arxiv.org/abs/1708.07673>.
8. F. Cinti and M. Boninsegni, *Absence of superfluidity in 2D dipolar Bose striped crystals*, J. Low Temp. Phys. **196**, 413–422 (2019), <https://arxiv.org/abs/1906.05782>.
9. OpenRSI Physics Commons problem record `PC-2333` (`p/116.json`), <https://raw.githubusercontent.com/OpenRSI-Foundation/openrsi-physics/main/data/commons/p/116.json>.
10. Q. Qian and X. Hao, *Challenge #4735: The unpinned zero-temperature twist curvature includes a fixed center-of-mass response* (`challenge-upheld`), <https://github.com/OpenRSI-Foundation/physics-commons/issues/4735>.
11. Q. Qian, *Issue #9964: [PC-2333] Solution: A common valley-density test for binding and transverse stiffness of dipolar stripes* (`accepted`, `partial result`, Grade C), <https://github.com/OpenRSI-Foundation/physics-commons/issues/9964>.
```
