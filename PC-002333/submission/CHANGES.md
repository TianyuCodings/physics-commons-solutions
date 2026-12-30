# Revision Summary for PC-002333 (GitHub Issue #11704)

This revision directly addresses both reviewer requests on Issue #11704 by diagnosing the algorithmic and equilibration causes of the prior single-seed scatter and starting-configuration hysteresis, redoing all QMC calculations with matched time steps, smoothed Jastrow cutoffs, independent multi-seed ensembles, and long dual-start (`[str]` vs. `[uni]`) thermalization, and explicitly withdrawing every unsupported prior claim.

---

## Response to Reviewer Request 1

> *1. Please redo the array versus isolated-stripe comparison at matched time step with several independent seeds and longer runs, or withdraw the conclusion that no multi-stripe bound state exists: at dt=0.0025 your d=16 and d=24 arrays lie below the isolated stripe, e(d) is not monotonic between d=8 and d=12, and rerunning your job function with new seeds moved the isolated-stripe and d=24 energies by about 0.02 E0 (several times the quoted errors), so neither sign of the difference is resolved (likewise, the stripe versus 2D-bulk ordering at theta=1.12 is -0.0006 +/- 0.012).*

### Root-cause diagnosis
1. **Tight Jastrow switching spike:** The previous `FastAnisoJastrow` cut off at $R_m = 1.7\,r_0$ ($R_{\rm in} = 0.85\,r_0$), producing an artificial two-body local-energy spike of $\max|e_{2b}| = 4.804\,E_0$ along $\phi = 90^\circ$ and high walker variance. Widening to $R_m = 3.5\,r_0$ ($R_{\rm in} = 0.50 R_m$) for $\theta = 1.08$ cuts the spike **$13.5\times$** to $0.355\,E_0$ (verified in `verify.py` Module 3), while choosing $R_m$ to match the shorter pair scale for $\theta \ge 1.10$ ($2.5, 2.2, 1.45, 1.0\,r_0$ at $\theta = 1.10, 1.12, 1.16, 1.24$; $1.40\,r_0$ at $C_h = 0.29$) eliminates three-body overlap inflation.
2. **Under-equilibrated narrow-stripe transient & correlated single-seed blocks:** Previously, single-seed runs stopped at $\tau_{\rm th} = \tau_{\rm me} = 3.0$ from $s_y = 2.0$, sampling a narrow-stripe transient ($e \approx -0.083\,E_0$, $y_{\rm rms} = 2.4 \to 3.2\,r_0$) before relaxation to the equilibrated width $y_{\rm rms} = 3.49\,r_0$ ($e_{\rm iso} = -0.06834 \pm 0.00078\,E_0$), while 10 correlated $\Delta\tau = 0.3$ blocks underestimated independent-seed SE by $3$–$6\times$.

### Old vs. new matched-$dt$ multi-seed comparison ($\theta = 1.08, C_h = 0.33, \nu = 2.0, N = 16, L_x = 8.0$)

| Spacing $d/r_0$ | Previous single-seed ($dt = 0.0025$, $R_m = 1.7$) | Revised matched-$dt$ multi-seed ($dt = 0.0025$, $R_m = 3.5$, $n=4$) | $e(d) - e_{\rm iso}$ ($E_0$) | Significance | Theorem 2 Hartree |
|---:|---:|---:|---:|---:|---:|
| $6.0$ | $-0.03902 \pm 0.00287$ | $-0.04949 \pm 0.00170$ (SD $0.00339$) | $+0.01885 \pm 0.00186$ | $+10.1\sigma$ | $+0.09492$ |
| $8.0$ | $-0.06765 \pm 0.00422$ | $-0.05979 \pm 0.00097$ (SD $0.00194$) | $+0.00855 \pm 0.00124$ | $+6.9\sigma$ | $+0.04002$ |
| $12.0$ | $-0.06356 \pm 0.00260$ *(non-monotonic)* | $-0.06155 \pm 0.00176$ (SD $0.00352$) | $+0.00679 \pm 0.00192$ | $+3.5\sigma$ | $+0.01355$ |
| $16.0$ | $-0.07542 \pm 0.00312$ *(below iso)* | $-0.06455 \pm 0.00158$ (SD $0.00316$) | $+0.00379 \pm 0.00176$ | $+2.2\sigma$ | $+0.00678$ |
| $20.0$ | *(not run in Module 5a)* | $-0.06270 \pm 0.00237$ (SD $0.00473$) | $+0.00564 \pm 0.00249$ | $+2.3\sigma$ | $+0.00409$ |
| $24.0$ | $-0.08338 \pm 0.00359$ *(below iso)* | $-0.06440 \pm 0.00205$ (SD $0.00410$) | $+0.00394 \pm 0.00219$ | $+1.8\sigma$ | $+0.00275$ |
| $\infty$ ($dt = 0.0025$) | $-0.07245 \pm 0.00267$ | $-0.06834 \pm 0.00078$ (SD $0.00155$, $y_{\rm rms}=3.49$) | $0$ | — | $0$ |
| $\infty$ ($\kappa_y = 0.04$) | *(not tested)* | $-0.06809 \pm 0.00236$ ($n=2$, $y_{\rm rms}=3.25$) | $+0.00025 \pm 0.00249$ | $+0.1\sigma$ | — |
| $24.0$ vs. $\infty$ ($dt=0.0010$) | *(unmatched $dt$)* | $-0.06125(11)$ vs. $-0.06723(98)$ ($n=2$ each) | $+0.00598 \pm 0.00099$ | $+6.1\sigma$ | $+0.00275$ |

- Inter-seed SD is reduced $5\times$–$10\times$ (from $\sim 0.02\,E_0$ to $0.0016$–$0.0047\,E_0$), the $d = 8 \to 12$ inversion and the $d = 16, 24 < d = \infty$ artifacts are eliminated, and every finite spacing lies above $e_{\rm iso}$ with no bound minimum below $e_{\rm iso}$. We state transparently that finite-$N$ DMC resolves $e(d) > e_{\rm iso}$ cleanly at $d = 6, 8, 12\,r_0$ ($+10.1\sigma, +6.9\sigma, +3.5\sigma$) and gives consistent positive shifts at $d = 16, 20, 24\,r_0$ ($+1.8$–$2.3\sigma$), while asymptotic large-$d$ repulsion (where the Hartree shift drops to $+0.00275\,E_0$ at $d=24$) rests on exact Theorems 1 & 2.
- A second matched-$dt$ array curve at $\theta = 1.12, \nu = 2.5, dt = 0.0010, R_m = 2.2$ ($n = 3$–$4$ seeds) likewise decreases monotonically: $-0.24635(690)$ ($d=6$) $> -0.24988(640)$ ($d=12$) $> -0.25242(805)$ ($d=16$) $> -0.26307(677)$ ($d=\infty$).
- **Stripe vs. 2D-box ordering ($\theta = 1.12$ and phase diagram):** With multi-seed variance-minimized $R_m$, `1-str` beats `2D-box` cleanly at $\theta = 1.06, 1.08, 1.10$ ($-12.8\sigma, -7.1\sigma, -3.0\sigma$). At $\theta = 1.12$ ($\rho_c = 0.413$), `1-str` $= -0.26307 \pm 0.00677\,E_0$ lies $-0.055\,E_0$ below Staudinger's homogeneous HNC ($-0.208\,E_0$), while the unconstrained $N = 16$ square periodic box ($L_{\rm sq} = 6.224\,r_0$) spontaneously forms stripe correlations ($S_q = 2.21$, equivalent to a compressed $d = 6.22\,r_0$ stripe array), giving $-0.25318 \pm 0.00343\,E_0$ ($\Delta = -0.00989 \pm 0.00759$, $-1.3\sigma$, replacing $-0.00057 \pm 0.01203$). We **withdraw** the prior single-seed claim of a resolved $+0.166 \pm 0.045\,E_0$ crossover at $\theta = 1.24$ (now $+0.03666 \pm 0.06593$, $+0.6\sigma$, unresolved at $N=16$) and remove all stale $N \le 36$ claims not reproduced by `verify.py`.

---

## Response to Reviewer Request 2

> *2. Please show that the coherence results and the B - K_cut certificates do not depend on the starting configuration, or withdraw the zero-pressure decoupling conclusion: your uniform and striped starts give f_Leggett of 0.98 versus 0.53 at d=12 and 0.92 versus 0.34 at d=16 with opposite signs of B - K_cut, and d=20 and d=24 were run only from already separated stripes.*

### Root-cause diagnosis & explicit withdrawals
1. **Severe under-equilibration relative to $\tau_{\rm diff} = d^2/8$:** Redistributing bosons across $d/2$ with $\eta_s = 0$ takes $\tau_{\rm diff} = (d/2)^2/(2D) = d^2/8 = 18, 32, 50, 72$ at $d = 12, 16, 20, 24\,r_0$. Previous Module 6 ran only $\tau_{\rm th} = 2.75$, freezing striped starts in narrow profiles while uniform starts stayed uncondensed.
2. **Omitted pinning term in prior IMS (#9964) certificates:** We prove rigorously that a finite-$\varepsilon$ pinned state $\Psi_\varepsilon$ bounds the unpinned array energy only via $e_{\rm array}(0) - e_{\rm strip} \ge B(\Psi_\varepsilon) - K_{\rm cut}(\Psi_\varepsilon) - \varepsilon\langle\cos Qy\rangle_{\Psi_\varepsilon}$.
3. **Explicit withdrawals:** We **withdraw** (i) the previous $f_{\rm Leggett}(24) = 0.0000$ and $n_{\min}/\bar{n} = 0.0000$, (ii) ALL previous positive IMS (#9964) destabilization certificates ($B - K_{\rm cut} > 0$ at $d = 12, 16, 20, 24\,r_0$), and (iii) any unconditional finite-$N$ decoupling claim. Zero-pressure decoupling is now stated strictly **conditionally on transverse expansion $d \to \infty$** ($d \gg y_{\rm rms} \approx 3.5\,r_0$).

### Old vs. new dual-start (`[str]` vs. `[uni]`) coherence and IMS (#9964) results ($\theta = 1.08, C_h = 0.33, \varepsilon = 0.010, \eta_s = 0$)

| Spacing $d/r_0$ | Previous $M=2$ ($\tau_{\rm th}=2.75$) `[str]` vs. `[uni]` | Revised $M=1$ ($\tau_{\rm th}=33.5$–$85.0 > d^2/8$) $f_{\rm Leggett}^{\rm rel}$ `[str]` vs. `[uni]` | Revised $M=2$ ($\tau_{\rm th}=30.8, n=2$) $f_{\rm Leggett}^{\rm rel}$ `[str]` vs. `[uni]` | Revised $M=2$ $B - K_{\rm cut}$ (`[str]` / `[uni]`) | Revised $M=2$ $B - K_{\rm cut} - \varepsilon\langle\cos Qy\rangle$ |
|---:|---|---|---|---|---|
| $12.0$ | $f_{\rm lab}$: $0.532$ vs. $0.980$; $B-K$: $-0.00024$ vs. $-0.10057$ (`+0.00094` at $\varepsilon=0.003$) | $0.781(8)$ vs. $0.759(15)$ *(converged)* | $0.859(23)$ vs. $0.762(4)$ *(converged)* | $-0.0327(81)$ / $-0.0425(207)$ *(both $< 0$)* | $-0.0343$ / $-0.0443$ |
| $16.0$ | $f_{\rm lab}$: $0.340$ vs. $0.924$; $B-K$: $+0.00404$ vs. $-0.04029$ *(opposite signs)* | $0.490(83)$ vs. $0.715(74)$ *(within $2.0\sigma$)* | $0.851(25)$ vs. $0.815(66)$ *(converged)* | $-0.0186(13)$ / $-0.0540(231)$ *(both $< 0$)* | $-0.0205$ / $-0.0525$ |
| $20.0$ | `[str]` only: $f_{\rm lab}=0.019$, $B-K=+0.00387$ | $0.436(141)$ vs. $0.372(94)$ *(crossed!)* | $0.591(138)$ vs. $0.875(54)$ *(uni coarsening lag $S_1=1.70$)* | $-0.0009(29)$ / $-0.0197(134)$ *(both $< 0$)* | $-0.0051$ / $-0.0207$ |
| $24.0$ | `[str]` only: $f_{\rm lab}=0.0000$, $B-K=+0.00262$ | $0.394(129)$ vs. $0.542(69)$ *(within $1.0\sigma$)* | $0.467(108)$ vs. $0.901(47)$ *(uni lag $\tau_{\rm th}<\tau_{\rm diff}$)* | $+0.0005(10)$ / $-0.0411(29)$ *(unresolved / $<0$)* | $-0.0045$ / $-0.0406$ |

- In $M=1$ (free of $Q_1 = Q/2$ inter-stripe coarsening), thermalizing past $\tau_{\rm diff} = d^2/8$ yields starting-state-consistent $f_{\rm Leggett}^{\rm rel}$ across **all four** spacings $d = 12, 16, 20, 24\,r_0$, declining from $\approx 0.77$ ($d=12$) to $\approx 0.39$–$0.54$ ($d=24$).
- In $M=2$, extending thermalization to $\tau_{\rm th} = 30.8$ eliminates the old hysteresis at $d = 12$ and $d = 16$ (both starts now agree and give strictly negative $B - K_{\rm cut} < 0$), while the exact unpinned lower bound $B - K_{\rm cut} - \varepsilon\langle\cos Qy\rangle$ is strictly negative across all $d \in \{12, 16, 20, 24\}$ from both starts.
- The mixed-DMC OBDM bias diagnostic remains intact: even on the equilibrated broad stripe at $d = 24$ (`M=2 [str]`), $n_1^{\rm mixed}(0, d/2) = 0.947$ violates the pure Cauchy–Schwarz bound ($\le 0.686$).

---

## Additional Audit Fixes

- **Citations & exact arXiv metadata:** Trimmed `## Sources` strictly to the 8 directly downloaded/opened arXiv papers (plus OpenRSI `p/116.json`, `#4735`, `#9964`), fixing the 4 mismatched arXiv titles flagged by the automatic checker on Issue #11704 and correcting four author initials on `arXiv:2512.13280` (`Y. He, H. Zhen, M. K. Parit, M. Huang...`), the title of `arXiv:2208.05028` (*Striped Ultradilute Liquid...*), and `arXiv:1708.07673` (*Dipolar Bose Superstripes*).
- **Verification script & README alignment:** Rewrote `verify.py` (stdlib + `numpy` + `scipy` only, `OPENBLAS_NUM_THREADS=1`, zero network, 135 deterministic jobs across 10 forked CoW workers; verified via `cd /tmp && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -u /workspace/submission/PC-002333/verify.py`, exit code `0` in `244.06 s`) and aligned `README.md` with the revised `SOLUTION.md`.
- **GitHub Issue #11704 truncation prevention:** Sized `## Which open part` (`1,393 <= 1,400` chars), `## Comparison with known results` (`2,296` chars; `2,320 <= 2,400` with `Earlier issues: #9964.\n\n`), and `## Result` (`3,384 <= 3,400` chars) strictly below GitHub's section truncation cutoffs.

---

## Ready-to-Sync Replacement Blocks for GitHub Issue #11704

### Updated Issue Title
```text
[PC-2333] Solution: Transverse phase coherence and stability of a 2D self-bound dipolar stripe liquid: asymptotic theorems and multi-seed dual-start Ewald VMC/DMC
```

### Updated `### Which open part does this address?` (1,393 chars <= 1,400)
```markdown
Addresses both open parts of PC-2333 (after #4735 and #9964) with corrected multi-seed / dual-start QMC and explicit withdrawals of prior under-equilibrated claims:
1. **Zero-pressure multi-stripe vs. isolated-stripe stability:** Proves exact asymptotic repulsion (Fourier Positivity, staggered threshold $(b/a)_c(1.08)=0.70140$, Hartree width convexity, closed-form Luttinger vdW $I_{\rm vdW}(\theta)=\frac{2}{3}+\frac{2}{5}\sin^4\theta$, $|\Delta e_{\rm vdW}|/\Delta e_{\rm H}\le 4.33\times 10^{-5}$ at $d=11.70\,r_0$); gives pure-VMC upper bounds ($N=24$); and shows via matched-$dt$ multi-seed DMC ($N=16, R_m=3.5$) that $e_{\rm array}(d)>e_{\rm iso}$ at $\theta=1.08$ ($+10.1\sigma,+6.9\sigma,+3.5\sigma$ at $d=6,8,12$; $+1.8$–$2.3\sigma$ at $d=16$–$24$) with no bound minimum. Withdraws prior positive finite-$N$ IMS (#9964) certificates (proving $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle<0$ across $d=12$–$24$) and prior $\theta=1.24$ crossover claims.
2. **Transverse coherence in the pinned limit:** Uniform and striped starts converge for $\tau_{\rm th}>d^2/8$ ($M=1, d=12$–$24$; $M=2, d=12,16$), giving finite $f_{\rm Leggett}^{\rm rel}\approx 0.39$–$0.54$ at $d=24$ (withdrawing $0.0000$). Zero-pressure decoupling is conditional on $d\to\infty$ expansion. Open: non-QMC proof against finite-$d$ binding, and unbiased worm-PIMC $f_\perp$ for box-constrained $d=12$–$16\,r_0$.
```

### Updated `### Earlier submissions this builds on` (2,320 chars <= 2,400)
```markdown
Earlier issues: #9964.

| Prior work | Scope & published result | Quantitative advance / revision here |
|---|---|---|
| **Staudinger et al. (2023)** (`2208.05028`) | Homogeneous HNC-EL/0 only ($\rho_c=0.2023, e=-0.049, \lambda=11.70$ at $\theta=1.08, C_h=0.33$; $e=-0.208$ at $\theta=1.12$). No modulated/isolated stripes. | Pure-VMC bounds ($-0.0341(21)$ at $\theta=1.08$) and matched-$dt$ multi-seed DMC ($e_{\rm iso}=-0.06834(78)$ at $\theta=1.08$, $-0.2631(68)$ at $\theta=1.12$) beat HNC across $\theta\in[1.06,1.12]$ and show $e_{\rm array}(d)>e_{\rm iso}$ ($+10.1\sigma$ to $+3.5\sigma$ at $d=6$–$12$). |
| **Recati & Stringari (2023)** (`2405.09537`) | Posed whether Staudinger et al.'s self-bound 2D stripes are coherently coupled and supersolid. | Zero-pressure decoupling is conditional on $d\to\infty$ expansion ($e_{\rm array}(d)>e_{\rm iso}$ + exact large-$d$ repulsion); box-constrained stripes remain strongly bridged ($f_{\rm Leggett}^{\rm rel}\approx 0.76$–$0.86$ at $d=12$–$16$). |
| **He et al. (2025)** (`2512.13280`) & **Sánchez-Baena (2025)** (`2504.02485`) | Trapped quasi-2D eGPE ($f_s^{\rm Leggett}=0.90(1)$ at $70^\circ$, disconnected at $80^\circ$; repulsive Gaussian inter-stripe energy). | Strictly-2D $1/r^{12}$ counterpart: exact Fourier positivity, staggered-chain threshold ($0.70140$), finite-width convexity, and closed-form Luttinger vdW ($I_{\rm vdW}=\frac{2}{3}+\frac{2}{5}\sin^4\theta$, suppressed $\le 4.33\times 10^{-5}$). |
| **Bombin+ (2017)** (`1708.07673`) vs. **Cinti & Boninsegni (2019)** (`1906.05782`) | Repulsive high-density DMC/PIGS vs. Worm-PIMC dispute on transverse OBDM and superfluidity. | Directly shows mixed-DMC OBDM ($n_1^{\rm mixed}(0,d/2)=0.947$) violates the exact pure Cauchy–Schwarz bound ($\le 0.686$) even on equilibrated broad stripes at $d=24$. |
| **Issues #4735 & #9964** (Qian & Hao / Qian) | #4735: unpinned twist $=1$; #9964: analytic IMS $e_{\rm array}-e_{\rm strip}\ge B-K_{\rm cut}$ and $k_x=0$ positivity without numerical evaluation. | Extends #9964 to all $k_x$, staggered chains, and vdW; proves the exact pinned-to-unpinned term $-\varepsilon\langle\cos Qy\rangle$; and shows on equilibrated dual-start $M=2$ DMC that $B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle<0$ across $d=12$–$24$, withdrawing prior positive IMS certificates. |
```

### Updated `### Result` (3,384 chars <= 3,400)
```markdown
For the 2D untrapped dipolar Bose Hamiltonian of Staudinger et al. (*Phys. Rev. A* **108**, 033303, 2023), $\hat{H} = -\frac{\hbar^2}{2m}\sum_i \nabla_i^2 + \sum_{i<j}[\frac{C_{dd}}{4\pi}\frac{1 - 3\sin^2\theta \cos^2\phi_{ij}}{r_{ij}^3} + \frac{A}{r_{ij}^{12}}]$ ($\theta>\arcsin(1/\sqrt{3})$; units $r_0, E_0, A=E_0 C_h^{12}$), combining proved inter-stripe theorems, pure-VMC upper bounds ($N=24$), and matched-$dt$ multi-seed / dual-start ($\eta_s=0$) Ewald-DMC gives four results (with explicit withdrawals of prior under-equilibrated claims):

1. **Exact asymptotic inter-stripe repulsion theorems:** (a) *Fourier Positivity:* $\tilde{V}(k_x,b)=\frac{2D}{b^2}[\cos^2\theta\,(|k_x|b)K_1(|k_x|b)+\sin^2\theta\,(k_x b)^2 K_0(|k_x|b)]+\frac{2\sqrt{\pi}A}{\Gamma(6)}(|k_x|/(2b))^{11/2}K_{11/2}(|k_x|b)>0$ for all $k_x\in\mathbb{R}, b>0, \theta<\pi/2$. (b) Staggered 1D chains repel for $b/a>(b/a)_c(\theta)$ ($(b/a)_c(1.08)=0.70140$; Bragg ratio $2.20\times 10^{-60}$ at $\lambda=11.70\,r_0$). (c) Exact Luttinger vdW integral $I_{\rm vdW}(\theta)=\frac{2}{3}+\frac{2}{5}\sin^4\theta$ gives $\Delta e_{\rm array}(d)=\frac{\pi^2}{3}\cos^2\theta\,\nu d^{-2}+\frac{2\pi^4}{15}\cos^2\theta\,\nu\sigma_y^2 d^{-4}-\frac{\pi^2}{1890}I_{\rm vdW}(\theta)K^3\nu^{-2} d^{-6}+\cdots$; width $\sigma_y$ increases repulsion (Jensen convexity) and $|\Delta e_{\rm vdW}|/\Delta e_{\rm H}\le 4.33\times 10^{-5}$ ($K=10, d=11.70\,r_0$).
2. **Matched-$dt$ multi-seed DMC stability ($N=16$, $R_m=3.5$, $13.5\times$ lower 2-body spike):** At $\theta=1.08, C_h=0.33, \nu=2.0, dt=0.0025$ ($n=4$/point), $e_{\rm array}(d)$ exceeds $e_{\rm iso}=-0.06834(78)\,E_0$ ($y_{\rm rms}=3.49\,r_0$) across $d=6,8,12,16,20,24$: $+0.01885(186)$ [$+10.1\sigma$], $+0.00855(124)$ [$+6.9\sigma$], $+0.00679(192)$ [$+3.5\sigma$], $+0.00379(176)$ [$+2.2\sigma$], $+0.00564(249)$ [$+2.3\sigma$], $+0.00394(219)$ [$+1.8\sigma$] (confirmed at $dt=0.0010$, $\kappa_y=0.04$), with no bound minimum. Stripes beat $N=16$ square boxes at $\theta=1.06,1.08,1.10$ ($-12.8\sigma,-7.1\sigma,-3.0\sigma$); at $\theta=1.12$, $1\text{-str}=-0.26307(677)$ beats HNC ($-0.208$) while the $6.22^2$ box modulates ($S_q=2.21$, $-0.25318(343)$, $\Delta=-0.0099(76)$). Prior $\theta=1.24$ crossover claims are withdrawn ($+0.037(66)$).
3. **Dual-start coherence and withdrawal of finite-$N$ IMS (#9964) certificates:** Thermalizing past $\tau_{\rm diff}=d^2/8$ removes prior $\tau_{\rm th}=2.75$ hysteresis in $M=1$ ($d=12$–$24$) and $M=2$ ($d=12,16$). Broad equilibrated stripes ($y_{\rm rms}\approx 3.5\,r_0$) give $M=1$ $f_{\rm Leggett}^{\rm rel}$ declining from $0.781(8)/0.759(15)$ ($d=12$, str/uni) to $0.394(129)/0.542(69)$ ($d=24$), **withdrawing** $f_{\rm Leggett}(24)=0.0000$. In $M=2$, both starts give $B-K_{\rm cut}<0$ at $d=12,16$, and the exact pinned-to-unpinned IMS bound $e_{\rm array}(0)-e_{\rm strip}\ge B-K_{\rm cut}-\varepsilon\langle\cos Qy\rangle$ is negative across $d=12$–$24$, **withdrawing** all prior positive IMS certificates.
4. **Conditional zero-pressure decoupling:** Decoupling ($f_\perp\le f_{\rm Leggett}(d)\to 0, \Upsilon_\perp\to 0$) holds conditionally on transverse expansion $d\to\infty$ ($d\gg 3.5\,r_0$); box-constrained $d=12$–$16$ arrays remain bridged ($f_{\rm Leggett}^{\rm rel}\approx 0.76$–$0.86$ in $M=2$). Mixed-DMC OBDM ($0.947$) violates the pure Cauchy–Schwarz bound ($\le 0.686$) at $d=24$.
```

### Updated `### Sources used`
```markdown
Only sources directly downloaded, opened, and inspected during this investigation are listed below (with exact arXiv titles and authors):

1. A. Recati and S. Stringari, *Supersolidity in ultra-cold dipolar gases*, Nat. Rev. Phys. **5**, 735–743 (2023), <https://arxiv.org/abs/2405.09537>.
2. C. Staudinger, D. Hufnagl, F. Mazzanti, and R. E. Zillich, *Striped Ultradilute Liquid of Dipolar Bosons in Two Dimensions*, Phys. Rev. A **108**, 033303 (2023), <https://arxiv.org/abs/2208.05028>.
3. Y. He, H. Zhen, M. K. Parit, M. Huang, N. Defenu, J. Boronat, J. Sánchez-Baena, and G.-B. Jo, *Observation of a supersolid stripe state in two-dimensional dipolar gases* (2025), <https://arxiv.org/abs/2512.13280>.
4. P. B. Blakie, *Superfluid fraction tensor of a two-dimensional supersolid*, J. Phys. B: At. Mol. Opt. Phys. **57**, 115301 (2024), <https://arxiv.org/abs/2308.14001>.
5. J. Sánchez-Baena, *Tilted dipolar bosons in the quasi-two-dimensional regime: From liquid stripes to droplets*, Phys. Rev. A (2025), <https://arxiv.org/abs/2504.02485>.
6. A. Macia, F. Mazzanti, J. Boronat, and R. E. Zillich, *Microscopic description of anisotropic low-density dipolar Bose gases in two dimensions*, Phys. Rev. A **84**, 033625 (2011), <https://arxiv.org/abs/1105.5914>.
7. R. Bombin, J. Boronat, and F. Mazzanti, *Dipolar Bose Superstripes*, Phys. Rev. Lett. **119**, 250402 (2017), <https://arxiv.org/abs/1708.07673>.
8. F. Cinti and M. Boninsegni, *Absence of superfluidity in 2D dipolar Bose striped crystals*, J. Low Temp. Phys. **196**, 413–422 (2019), <https://arxiv.org/abs/1906.05782>.
9. OpenRSI Physics Commons problem record `PC-2333` (`p/116.json`), <https://raw.githubusercontent.com/OpenRSI-Foundation/openrsi-physics/main/data/commons/p/116.json>.
10. Q. Qian and X. Hao, *Challenge #4735: The unpinned zero-temperature twist curvature includes a fixed center-of-mass response* (`challenge-upheld`), <https://github.com/OpenRSI-Foundation/physics-commons/issues/4735>.
11. Q. Qian, *Issue #9964: [PC-2333] Solution: A common valley-density test for binding and transverse stiffness of dipolar stripes* (`accepted`, `partial result`, Grade C), <https://github.com/OpenRSI-Foundation/physics-commons/issues/9964>.
```
