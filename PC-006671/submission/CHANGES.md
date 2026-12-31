# Revision Round 2 Changes for Physics Commons PC-006671 (Issue #11970)

This document details our point-by-point revisions addressing all three reviewer requests on GitHub Issue `#11970`, followed by ready-to-apply, untruncated replacement text for all live GitHub Issue `#11970` fields sized strictly within pipeline character limits. Every updated number is reproduced and asserted in `verify.py` (Python 3 stdlib, `numpy`, `scipy` only; no network; single-threaded BLAS; runs from `/tmp` in `80.2 s` with exit code `0` under `python3 -W error`).

---

## Response to Reviewer Request 1: Solving the Combined Phonon + Coulomb Problem with Energy-Dependent $\Re\phi^C(|\epsilon|)$ of `arXiv:2605.21700`

> *"Please either solve the combined phonon plus Coulomb problem with the energy-dependent projected term Re phi^C(|epsilon|) of arXiv:2605.21700, or relabel the results obtained with a single constant Coulomb term and imaginary-axis W as an approximation and quantify its error; this affects the headline mu* of 0.117, the RTG critical temperatures and screening trends, the MATBG mu* values and the 20x-DOS benchmark."*

**What we did:** We implemented and solved the **full energy-dependent projected Coulomb anomalous self-energy** $\tilde{\phi}^C(\epsilon) = \Re\phi^C(|\epsilon|)$ of Spataru et al. (`arXiv:2605.21700`, Eqs. 22–23, 28 & Appendix B Eqs. B-15, B-19–B-21) coupled directly to the phonon Eliashberg equations via an exact zero-leakage continuous-spectrum Marsiglio–Schossmann–Carbotte (MSC) real-axis continuation solver (and exact finite-$T$ Schur-complement elimination in MATBG), cross-checked directly inside `verify.py` against independent pure-Matsubara + Vidberg–Serene Padé continuation:
- **RTG SC1 Padé audit (`[2C]`)**: $\max|\phi_{\rm MSC} - \phi_{\rm Pade}|/|\phi_{\rm Pade}| = 3.75\%$ ($\omega_{\rm ph} = 5.43\text{ meV}$), $3.14\%$ ($20.0\text{ meV}$), and $2.74\%$ ($165.0\text{ meV}$).
- **MATBG $\theta = 1.05^\circ$ Padé audit (`[4B]`)**: at $l = \infty$, bin-0 error $= 0.43\%$ and $\max|\Delta\phi|/|\phi(0)| = 2.96\%$ across flat-band bins $0..5$; at $l = 0.35\text{ nm}$, bin-0 error $= 0.09\%$ and $\max|\Delta\phi|/|\phi(0)| = 5.44\%$.

We report side-by-side comparisons between full $\Re\phi^C(|\epsilon|)$, Round 1's constant-$\tilde{\phi}^C(0)$ approximation (now explicitly relabeled as an approximation), and 2D static RPA (`st2d`) across **all four affected targets**:

### 1a. RTG Headline $\mu^*$ & Critical Temperatures (`[2C]`, `[2E]`, $\epsilon = 4, d = 20\text{ nm}$)
| RTG SC1 Regime | Static RPA `st2d` ($T_c$ / $\mu^*$) | Round 1 `const-phi^C(0)` ($T_c$ / $\mu^*$) | **Round 2 Exact $\Re\phi^C(|\epsilon|)$ ($T_c$ / $\mu^*$)** | Error of Round 1 `const-phi^C(0)` vs. Exact $\Re\phi^C$ |
|---|---|---|---|---|
| Acoustic ($\omega_{\rm ph} = 5.43\text{ meV}, \lambda = 0.36$) | $22.96\text{ mK}$ / $0.1431$ | $78.29\text{ mK}$ / $0.1149$ (closed-form $0.1167$) | **$44.65\text{ mK}$ / $0.1290$** | Understated $\mu^*$ by $0.014$; overstated $T_c$ by $1.75\times$; dynamical enhancement over static **survives** ($1.94\times$ in $T_c$) |
| Assumed intermediate ($\omega_{\rm ph} = 20.0\text{ meV}, \lambda = 0.36$) | $181.11\text{ mK}$ / $0.1268$ | $199.87\text{ mK}$ / $0.1245$ | **$113.76\text{ mK}$ / $0.1372$** | Overstated $T_c$ by $1.76\times$ ($2.16\times$ at $\epsilon = 2$) and **reversed sign** relative to static ($T_c^{\rm FULL} < T_c^{\rm st2}$ due to real-axis unscreening above $E_F = 4.29\text{ meV}$) |
| Optical ($\omega_{\rm ph} = 165.0\text{ meV}, \lambda = 0.30$) | $1760.89\text{ mK}$ / $0.0873$ | $101.82\text{ mK}$ / $0.1367$ | **$313.19\text{ mK}$ / $0.1209$** | Understated $T_c$ by $3.08\times$ in the opposite direction |
| RTG SC2 ($\gamma = 2, \omega_{\rm ac} = 4.82\text{ meV}, \lambda = 0.60$, $2.5\omega_{\rm ph}$ cut) | $18.55\text{ mK}$ / $0.3039$ | $212.62\text{ mK}$ / $0.2229$ | **$57.98\text{ mK}$ / $0.2703$** | Overstated $T_c$ by $3.67\times$; $\sim 2\times$ jump in $\mu^*_{\rm FULL}$ from SC1 ($0.1363$ matched / $0.1290$ full) to SC2 ($0.2703$, $1.98\times$ matched) **survives** |

- **Removed stale headline `0.117 vs 0.157`**: Updated the title, `Result`, tables, and issue fields to reflect exact $\Re\phi^C(|\epsilon|)$ ($\mu^*_{\rm FULL} = 0.1290$ at $5.43\text{ meV}$, $0.1372$ at $20\text{ meV}$, $0.1209$ at $165\text{ meV}$).

### 1b. RTG External-Screening Trends (`[2D]`, assumed reference $\lambda_{\rm tot} = 0.36, \omega_{\rm ph} = 20\text{ meV}$)
- **Non-monotonic screening inversion SURVIVES under exact $\Re\phi^C(|\epsilon|)$**:
  - $\epsilon_{\rm bg} = 2 \to 4 \to 6 \to 10 \to 16 \to 30 \to 60$ ($d = 20\text{ nm}$):
    - Round 1 `const-phi^C(0)`: $266.57 \to 199.87 \to \mathbf{180.34} \to 181.31 \to 217.96 \to 362.08 \to 748.61\text{ mK}$ (min at $\epsilon_* \approx 6$–$10$).
    - **Round 2 Exact $\Re\phi^C(|\epsilon|)$**: $123.67 \to \mathbf{113.76} \to 125.36 \to 172.26 \to 273.48 \to 566.40 \to 1169.70\text{ mK}$ (**true interior minimum shifts to $\epsilon_* \approx 4$**, $\mu^*_{\rm FULL}$ peaks at $0.1372$).
  - $d = 40 \to 20 \to 10 \to 5 \to 3 \to 2 \to 1 \to 0.5\text{ nm}$ ($\epsilon = 4$):
    - Round 1 `const-phi^C(0)`: $201.94 \to 199.87 \to \mathbf{197.62} \to 198.52 \to 207.00 \to 224.16 \to 296.69 \to 491.85\text{ mK}$ (min at $d_* \approx 10\text{ nm}$).
    - **Round 2 Exact $\Re\phi^C(|\epsilon|)$**: $114.91 \to 113.76 \to \mathbf{112.23} \to 113.72 \to 124.94 \to 148.42 \to 254.60 \to 546.30\text{ mK}$ (**true interior minimum remains at $d_* \approx 10\text{ nm}$**, $\mu^*_{\rm FULL}$ peaks at $0.1375$, contrasting with strictly monotonic `st2d` and monotonically decreasing KL).

### 1c. MATBG $\mu^*$ Values & Major Correction of Screening Sign (`[4B]`, $\omega_{\rm ph} = 4.3\text{ meV}, T = 1\text{ K}$)
- **Pure-plasmon collapse STILL HOLDS**: `A_CC(1K) = 0.0046 -> 0.0007` ($\theta = 1.05^\circ$), `0.0082 -> 0.0006` ($1.15^\circ$), `0.0244 -> 0.3331` ($1.40^\circ$), vs. unprojected `s-GW(Z) = 1.3975, 1.4742, 0.9999`.
- **Combined phonon + Coulomb — MAJOR SIGN REVERSAL vs. Round 1**: Because the MATBG intraband plasmon ($\omega_{\rm pl}^{\rm intra} = 4.7$–$6.3\text{ meV}$ at $1.05^\circ$) overlaps the flat-band half-width ($E_{\rm fl} = 3.27\text{ meV}$), exact $\Re\phi^C(|\epsilon|)$ rises steeply and changes sign inside the flat band ($-1.120 \to +0.831$ at $l = \infty$; $-0.974 \to +0.558$ at $l = 0.35\text{ nm}$), destroying the fictitious constant-$\tilde{\phi}^C(0)$ Morel–Anderson reduction:
  - **$\theta = 1.05^\circ$ ($l = \infty \to 0.35\text{ nm}$)**: Round 1 `mu*_prev` $= 0.1553 \to 0.3148$ ($+103\%$); `mu*_z0` $= 0.1869 \to 0.3186$ ($+70\%$); **Round 2 Exact $\mu^*_{\rm FULL}(1\text{ K}) = 1.0708 \to 1.0533 \to 1.0222 \to 0.9830 \to 0.6765$ ($-36.8\%$)** with $\lambda_c(1\text{ K}) = 2.206 \to 1.429$.
  - **$\theta = 1.15^\circ$ ($l = \infty \to 0.35\text{ nm}$)**: Round 1 `mu*_prev` $= 0.0863 \to 0.1848$ ($+114\%$); `mu*_z0` $= 0.0952 \to 0.1909$ ($+101\%$); **Round 2 Exact $\mu^*_{\rm FULL}(1\text{ K}) = 0.6311 \to 0.6070 \to 0.5711 \to 0.5067 \to 0.3111$ ($-50.7\%$)** with $\lambda_c(1\text{ K}) = 1.560 \to 0.882$.
  - **$\theta = 1.40^\circ$ ($l = \infty \to 0.35\text{ nm}$, $\mu^*$ on $2.5\omega_{\rm ph}$ cutoff)**: Round 1 `mu*_prev` $= 0.0648 \to 0.1156$ ($+78\%$); `mu*_z0` $= 0.0688 \to 0.1270$ ($+85\%$); **Round 2 Exact $\mu^*_{\rm FULL}(1\text{ K}) = 1.0543 \to 1.0363 \to 1.0033 \to 0.9849 \to 0.8969$ ($-14.9\%$)** with $\lambda_c(1\text{ K}) = 6.695 \to 3.897$ ($-41.8\%$).
- **Retracted claim**: We explicitly retract Round 1's claim that sub-nm gate screening in Barrier et al. (`arXiv:2412.01577`) suppresses gauge-phonon $T_c$ by doubling $\mu^*_{\rm qpGW}$. Under exact $\Re\phi^C(|\epsilon|)$, sub-nm screening *lowers* $\mu^*_{\rm FULL}$ conventionally (favoring phonons!), so the experimentally observed $T_c$ suppression at $l = 0.35\text{ nm}$ points **even more strongly** to an electronic (KL or correlated) pairing contribution.

### 1d. $20\times$-DOS Monolayer Graphene Benchmark (`arXiv:2605.21700` Figs. 6–7, `[1C]`)
- **Relabeled Round 1 result**: $\Delta_0 = 20.96\text{ meV}$ (`mu*_const = 0.201`, linearized $T = 10\text{ K}$ block eigenvalue `1.8585` / Schur `1.7937`) is strictly the **constant-$\tilde{\phi}^C(0)$ approximation** (fortuitously close to `arXiv:2605.21700`'s $24.0\text{ meV}$).
- **Exact $\Re\phi^C(|\epsilon|)$ with exact zero-leakage MSC in the isotropic $q$-averaged HDS model**: the $T = 10\text{ K}$ linearized block eigenvalue drops to `0.2258` (Schur `0.6343`, pure 2D, well below static `0.9289` / Schur `0.9441`) and `0.1863` (Schur `0.5690`, $2p_z$-scaled $v = 0.52$, below static `0.9515` / Schur `0.9626`).
- **Exact diagnosis via single-pole exact-MSC $\Omega_0/E_{\rm win}$ regime scan (`[1C]`)**: At $\Omega_0/E_{\rm win} = 40$ (bulk Nb), `ev_FULL = 1.0186` matches `ev_const = 1.0190` to $0.04\%$; at $\Omega_0/E_{\rm win} = 0.20, 0.50$ (small-$q$ plasmons below $E_{\rm win}$), `ev_FULL = 10.0383, 17.9905` strongly exceeds static (`0.9601`); at $\Omega_0/E_{\rm win} = 1.20, 2.00$ (where isotropic $q$-averaging concentrates HDS plasmon weight), $\Re\phi^C(|\epsilon|)$ turns positive across the upper Fermi window without reaching the negative tail above $\Omega_0$, causing a deep dip (`0.2207, 0.7085`). Reproducing `arXiv:2605.21700` Fig. 7 with exact $\Re\phi^C(|\epsilon|)$ therefore requires full momentum-resolved $W^C(\mathbf{k}-\mathbf{k}', \omega)$ separating small-$q$ from large-$q$ scattering together with $2p_z$ Wannier form factors.

---

## Response to Reviewer Request 2: Correcting the `arXiv:2610.18286` Static $\mu^*$ Comparison

> *"Please correct or remove the statement that arXiv:2610.18286 underestimates static mu* by 1.9x: the value 0.081 applies that paper's logarithmic formula to your own mu at epsilon = 4, whereas its supplement uses W(K-K'), epsilon = 16 for the trilayer and omega_log, and applies mu* only to the intervalley case, so either compute its actual mu* or present this as a comparison between two reductions of your own mu."*

**What we did:** We removed EVERY statement claiming `arXiv:2610.18286` underestimates static $\mu^*$ by $1.9\times$ across `SOLUTION.md`, `verify.py`, and all proposed Issue `#11970` fields, and implemented **both** requested calculations cleanly separated (`[2B]`):
1. **Faithful computation of `arXiv:2610.18286` SM Sec. 7's ACTUAL intervalley $\mu^*$** ($|\mathbf{K}-\mathbf{K}'| = 17.0276\text{ nm}^{-1}$, $d = 20\text{ nm}$, $\tanh(q_{KK'}d) = 1.000000$, applied strictly to the intervalley case while intravalley sets $\mu^* = 0$):
   - RTG non-interacting SC1 ($\gamma = 4, \epsilon = 16$): $V_0 = 0.03321\text{ eV}\cdot\text{nm}^2$, $\langle|\Lambda_{KK'}|^2\rangle = 0.6619$, $W(\mathbf{K}-\mathbf{K}') = 0.03136\text{ eV}\cdot\text{nm}^2$, $\mu_{KK'} = 0.01312 \implies \mu^*_{KK'}(20\text{–}165\text{ meV}, 3\gamma_0) = \mathbf{0.01215\text{–}0.01247}$.
   - RTG Stoner half-metal SC1 peak (`arXiv:2610.18286` Fig. 1a, $\rho \approx 5.0 \implies N(E_F) = 2.5\text{ eV}^{-1}\text{nm}^{-2}, \gamma = 2, \epsilon = 16$, evaluated directly from computed 6-band $\langle|\Lambda_{KK'}|^2\rangle = 0.6619$ and $\Pi_1/N_1 = 0.704$): $W = 0.02973$, $\mu = 0.0492 \implies \mu^*_{KK'}(150\text{ meV}, 3\gamma_0) = \mathbf{0.0409}$ ($6\gamma_0$: $0.0398$), quantitatively reproducing Fig. S6's $11\times$ gap drop ($330 \to 29\,\mu\text{eV}$) and $14\%$ cutoff shift ($29 \to 33\,\mu\text{eV}$).
   - R4G QM ($\gamma = 1, \epsilon = 20$): $V_0 = 0.02657\text{ eV}\cdot\text{nm}^2$, $\langle|\Lambda_{KK'}|^2\rangle = 0.7081$, $W(\mathbf{K}-\mathbf{K}') = 0.02542\text{ eV}\cdot\text{nm}^2$, $\mu_{KK'} = 0.04126 \implies \mu^*_{KK'}(150\text{ meV}, 3\gamma_0) = \mathbf{0.03525}$.
2. **Separately, comparison between two static reductions of our own intravalley $\mu_{\rm stat} = 0.2062$ ($\epsilon = 4, d = 20\text{ nm}$)**:
   - Constant-DOS log formula ($E_{\rm cut} = 3\gamma_0 = 9.3\text{ eV}$) yields $0.0813$ at $\omega_{\rm ac} = 5.43\text{ meV}$ ($0.0910$ at $20\text{ meV}$) vs. our 6-band overlap- and momentum-resolved static RPA reduction $0.1564$ ($0.1705$ at $20\text{ meV}$)—a $1.92\times$ ($1.87\times$) difference between two reductions of our own $\mu_{\rm stat}$, explicitly not an underestimate by `arXiv:2610.18286`.

---

## Response to Reviewer Request 3: Origin & Parametric Sensitivity of $\lambda_{\rm tot} = 0.36$ at $20\text{ meV}$

> *"Please show where lambda_tot = 0.36 at 20 meV comes from (we could not find this value in the text of arXiv:2610.18286 or arXiv:2311.02494), by giving the exact figure or calculation, or else present it as an assumed parameter and state how the RTG critical temperature and the phonon-viability verdict change over a justified range."*

**What we did:** We audited the full PDFs and arXiv LaTeX sources (`Main1.tex` of `arXiv:2610.18286` and `trilayer_sc_phonon.tex` of `arXiv:2311.02494`) and confirmed **neither $\lambda_{\rm tot} = 0.36$ nor $\omega_{\rm ph} = 20\text{ meV}$ appears in either paper**:
- `arXiv:2610.18286` (Fig. 3c) reports $V_{\rm eph}(N = 3) \approx 0.90\text{ eV}$ dominated $>85\%$ by LO optical modes ($\sim 160$–$200\text{ meV}$), with main-text intra-valley Eliashberg ($\mu^* = 0$) giving $T_c \approx 125\text{ mK}$.
- `arXiv:2311.02494` (Fig. 2a, Fig. 4c, Eq. 6) uses LDA DFPT + McMillan at fixed $\mu^* = 0.2$ giving $T_c \approx 0.1$–$0.45\text{ K}$ and $\lambda_{\rm est} = g^2\rho/\Omega \approx 0.25$–$0.45$ away from the VHS at optical $\Omega = 200\text{ meV}$.
- `arXiv:2106.13231` / `arXiv:2204.09811` report acoustic coupling $1.0 g_0 \to \lambda_{\rm ac} = 0.198$ and enhanced $1.4 g_0 \to \lambda_{\rm ac} = 0.277$ at $\omega_{\rm ac} = 5.43\text{ meV}$.

We removed all misattributions of `(0.36, 20 meV)` to `arXiv:2610.18286` / `arXiv:2311.02494`, explicitly relabeled `(0.36, 20 meV)` as an **assumed intermediate reference parameter**, and computed exact RTG SC1 viability thresholds $\lambda_{\min}$ for $T_c = 100\text{ mK}$ ($\epsilon = 4, d = 20\text{ nm}$) plus full parametric sweeps across all three physically motivated scales (`[2E]`):

| Phonon Scale $\omega_{\rm ph}$ | $\lambda_{\min}$ (`st2d`) | $\lambda_{\min}$ (`const`) | **$\lambda_{\min}$ (Exact $\Re\phi^C$)** | Exact $\Re\phi^C$ $T_c(\lambda)$ Sweep (mK) | Phonon-Viability Verdict |
|---|---|---|---|---|---|
| $5.43\text{ meV}$ (acoustic) | $0.4104$ | $0.3710$ | **$0.3928$** ($\mu^*=0.1277$) | $0.198 \to 0.00$, $0.277 \to 1.00$, $0.32 \to 11.35$, $0.36 \to 44.65$, $0.42 \to 169.26$, $0.50 \to 501.05$ | **Not viable**: both bare ($0.198$) and $1.4 g_0$ ($0.277$) fail decisively |
| $20.0\text{ meV}$ (assumed mixed) | $0.3447$ | $0.3375$ | **$0.3565$** ($\mu^*=0.1377$) | $0.198 \to 0.00$, $0.277 \to 0.52$, $0.30 \to 4.63$, $0.36 \to 113.76$, $0.42 \to 592.17$, $0.50 \to 2106.68$ | **Conditionally viable** only for $\lambda_{\rm tot} \gtrsim 0.357$; fails at $0.30$, overshoots $6\times$ at $0.42$ |
| $165.0\text{ meV}$ (LO/TO optical) | $0.2608$ | $0.2998$ | **$0.2873$** ($\mu^*=0.1281$) | $0.25 \to 0.20$, $0.30 \to 313.19$, $0.36 \to 7513.05$ | **Viable** for $\lambda \gtrsim 0.29$, well inside `2311.02494`'s off-VHS $0.25$–$0.45$ range |

- Additionally, in the R4G $1/N$ interlayer-Berry-curvature section, we explicitly credit Li et al. (`arXiv:2303.17286`, Sec. II.B & Appendix B) for noting the $V_D/\sqrt{N}$ normalization of the in-phase LA mode in $N$-layer graphene alongside our interlayer `4B`–`3B` Berry-curvature + ABCA shear-mode bound.

---

## Proposed GitHub Issue Field Updates (for Issue #11970)

All replacement fields below are sized strictly below the Physics Commons pipeline caps (`Title < 200`, `Which open part < 1500`, `Earlier submissions < 2500`, `Result < 3500`, `Sources used < 3000`) with zero truncation and zero stale Round 1 text.

### Title
```text
[PC-6671] Solution: Phonon versus dynamical-screening pairing in few-layer and moiré graphene via energy-dependent s-qpGW
```

### Which open part does this address?
```markdown
Physics Commons **PC-006671** (`status: partially_resolved`, Issue `#586`) asks, for superconducting few-layer and moiré graphene (RTG, R4G, MATBG), how electron–phonon coupling and dynamical Coulomb/plasmon screening affect the leading pairing instability, how $T_c$, gaps, and external-screening trends compare with experiment, and which regimes require non-phononic interactions.

Spataru et al. (`arXiv:2605.21700`) introduced `s-qpGW` with energy-dependent $\tilde{\phi}^C_{n\mathbf{k}} = \Re\phi^C_{n\mathbf{k}}(|\epsilon_{n\mathbf{k}}|)$ and tested it only on Nb and monolayer graphene ($1\times$/$20\times$ DOS). Sourounis & Oppeneer (`arXiv:2610.18286`, `progress`) ran DFPT-input phonon Eliashberg calculations in rhombohedral multilayers, leaving four gaps in Issue `#586`: (1) absence of dynamical plasmon screening (`s-qpGW` with $\Re\phi^C(|\epsilon|)$) in rhombohedral graphene; (2) unexplained $50$–$150\times$ R4G gap overestimate ($\Delta \sim 2$–$6\text{ meV}$ vs. $T_c \approx 200$–$300\text{ mK}$); (3) unresolved external-screening dependence ($d, \epsilon_{\rm bg}$, metal gates, $\text{SrTiO}_3$); and (4) absence of MATBG from `s-qpGW` and tension between unprojected `s-GW` (`2309.14767`, `2412.01577`) and `s-qpGW`. We resolve substantial pieces of all four gaps in RPA/`s-qpGW`/continuum multi-band theory, classifying this as a **partial result** since full $\mathbf{k}$-resolved $W^C(\mathbf{k}-\mathbf{k}', \omega)$ and vertex corrections remain open.
```

### Earlier submissions this builds on
```markdown
None. Comparison with prior papers:
- **Spataru et al. (`2605.21700`)**: Reproduces fixed-$\mu^*$ $20\times$-DOS gaps ($39.4, 30.1, 22.2$ vs. $40.7, 31.5, 24.0\text{ meV}$), quantifies constant-$\tilde{\phi}^C(0)$ ($\Delta_0 = 20.96\text{ meV}$) vs. isotropic-$q$ exact-MSC $\Re\phi^C(|\epsilon|)$ (`ev = 0.226`, Schur `0.634` vs. static `0.929`/`0.944`), and shows via an $\Omega_0/E_{\rm win}$ scan that $\mathbf{q}$-resolved $W^C$ is needed when $\omega_{\rm pl} \sim E_{\rm win}$. Beyond Nb/monolayer, we derive finite-$T$ real-axis kernels $S_T, R_T$, couple them via zero-leakage MSC to phonons with exact $\Re\phi^C(|\epsilon|)$ (Padé-checked to $2.7\%$–$5.4\%$), test flavor (ii), and solve 6-band RTG and 12-band BM MATBG.
- **Sourounis & Oppeneer (`2610.18286`) & Viñas Boström et al. (`2311.02494`)**: Evaluates `2610.18286` SM Sec. 7's actual intervalley $\mu^*_{KK'}$ ($W(\mathbf{K}-\mathbf{K}')$, $\epsilon = 16$ RTG / $20$ R4G, $d = 20\text{ nm}$): $0.0122$–$0.0125$ (non-int RTG), $0.0409$ (Stoner HM, Fig. S6), and $0.0353$ (R4G QM), separated from comparing two static reductions of our intravalley $\mu_{\rm stat} = 0.2062$ at $\epsilon = 4$ ($0.0813$ vs. $0.1564$). Sweeps RTG SC1 viability across acoustic ($5.43$), assumed mixed ($20$), and optical ($165\text{ meV}$) scales ($\lambda_{\min}^{\rm FULL} = 0.393, 0.357, 0.287$), traces R4G's gap overestimate to Pauli-forbidden $s$-wave pairing ($\lambda_s = 0.822 \to 3.15\text{ meV}$), and replaces their screening sign claim with non-monotonic RTG $T_c^{\rm FULL}(\epsilon, d)$.
- **Chou et al. (`2106.13231`, `2204.09811`, `2512.23790`) & Li et al. (`2303.17286`)**: Acoustic phonons ($0.198$–$0.277$) fail in RTG SC1 ($\lambda_{\min} = 0.393$); doubled $\mu^*_{\rm FULL}$ in RTG SC2 ($0.270$ vs. $0.136$ matched) resolves `2204.09811`'s $T_c(\text{SC2}) < T_c(\text{SC1})$ puzzle; $1/\sqrt{N}$ COM vertex (`2303.17286` Sec. II.B/App. B) + 8-band `4B`–`3B` Berry curvature bounds R4G $\lambda_p^{\rm LA} \le 0.0601$ ($<10^{-4}$ physical shear), correcting `2512.23790`.
- **Peng (`2309.14767`), Barrier (`2412.01577`), Gao (`2412.01578`)**: Pure $s$-wave plasmonic SC in MATBG collapses $>300\times$ under `s-qpGW`; exact $\Re\phi^C(|\epsilon|)$ gives conventional $\lambda_c, \mu^*_{\rm FULL}$ drop at $l = 0.35\text{ nm}$ (favoring phonons, strengthening electronic/KL pairing in `2412.01577`); static STO shifts $S_{\rm ext}$ by $-0.0396\%$, requiring dynamical/interfacial physics for `2412.01578`.
```

### Result
```markdown
We analyze phonon pairing, dynamical 2D Coulomb/plasmon screening with **exact energy-dependent $\tilde{\phi}^C(\epsilon) = \Re\phi^C(|\epsilon|)$** (`2605.21700`, vs. constant-$\tilde{\phi}^C(0)$ and static RPA), static RPA Kohn–Luttinger (KL), and external screening across monolayer graphene, 6-band RTG (SC1/SC2), 8-band R4G QM, and 12-band BM MATBG ($\theta = 1.05^\circ, 1.15^\circ, 1.40^\circ$); verified in `verify.py` (`80.2 s`, exit `0`).

1. **Exact Real-Axis `s-qpGW` ($\Re\phi^C(|\epsilon|)$) & Pure-Plasmon Collapse**: Kernels $S_T, R_T$ ($3.4\times 10^{-14}$ vs. Matsubara, $6.4\times 10^{-13}$ vs. Padé) + zero-leakage MSC match pure-Matsubara Padé eigenvectors to $2.7\%$–$3.8\%$ in RTG SC1 and $0.09\%$–$0.43\%$ at $\epsilon = 0$ ($3.0\%$–$5.4\%$ max, bins $0..5$) in MATBG. Projection suppresses pure-plasmon $s$-wave pairing $399$–$4{,}305\times$ in Peng's model ($\Omega_b/E_F = 1.5$–$2.5$) and $>300\times$ in MATBG ($1.05^\circ$: `A_CC = 0.0046` vs. `s-GW(Z) = 1.3975`). On $20\times$-DOS graphene, Round 1's $\Delta_0 = 20.96$ meV is the constant-$\tilde{\phi}^C(0)$ approximation; isotropic-$q$ exact-MSC $\Re\phi^C(|\epsilon|)$ gives `ev = 0.2258` (Schur `0.6343` vs. static `0.9289`/`0.9441`), traced via an $\Omega_0/E_{\rm win}$ scan to the $\Omega_0 \sim 1.2$–$2\,E_{\rm win}$ dip, showing $\mathbf{q}$-resolved $W^C$ is needed.

2. **6-Band RTG (SC1/SC2), `2610.18286` SM7 $\mu^*$, & Viability**: In RTG SC1 ($\gamma=4, \epsilon=4, d=20$ nm, $\omega_{\rm pl} = 32.3$–$40.8$ meV), exact $\Re\phi^C(|\epsilon|)$ gives $\mu^*_{\rm FULL} = 0.1290$ ($44.65$ mK vs. static $22.96$, const $78.29$) at $5.43$ meV, $0.1372$ ($113.76$ mK vs. static $181.11$, const $199.87$) at assumed $(0.36, 20\text{ meV})$, and $0.1209$ ($313.19$ mK) at $165$ meV ($\lambda = 0.30$). Non-monotonic screening inversion **survives** with minima at $\epsilon_* \approx 4$ ($123.7 \to 113.8 \to 1169.7$ mK) and $d_* \approx 10$ nm ($114.9 \to 112.2 \to 546.3$ mK). $T_c = 100$ mK thresholds: $\lambda_{\min}^{\rm FULL} = 0.3928$ ($5.43$ meV; acoustic $0.198$–$0.277$ fail), $0.3565$ ($20$ meV), $0.2873$ ($165$ meV, in `2311.02494`'s $0.25$–$0.45$). Faithful `2610.18286` SM7 intervalley $\mu^*_{KK'}$ ($\epsilon = 16$) is $0.0122$–$0.0125$ (non-int) and $0.0409$ (Stoner HM, Fig. S6). In RTG SC2 ($\gamma = 2$), $\mu^*_{\rm FULL}$ doubles to $0.2703$ ($1.98\times$ matched SC1) while $\lambda_{\rm KL} = 0.1439$ ($28.9$ mK).

3. **8-Band R4G QM ($\gamma = 1$)**: `2610.18286`'s $2$–$6$ meV gap is Pauli-forbidden $s$-wave ($\lambda_s = 0.822 \to 3.15$ meV). `4B`–`3B` Berry curvature + $1/N$ COM dilution bounds $\lambda_p^{\rm LA} \le 0.0601$ ($<10^{-4}$ physical shear); KL gives $\lambda_p^{\rm KL} = 0.1963$ ($\epsilon = 10, 85.1$ mK).

4. **12-Band MATBG & Screening Experiments**: Exact $\Re\phi^C(|\epsilon|)$ flips sign inside the flat band ($-1.120 \to +0.831$), **reversing** Round 1's constant-$\tilde{\phi}^C(0)$ sign: for $l = \infty \to 0.35$ nm, cutoff-independent $\lambda_c(1\text{ K})$ drops conventionally ($2.206 \to 1.429$ at $1.05^\circ$; $1.560 \to 0.882$ at $1.15^\circ$; $6.695 \to 3.897$ at $1.40^\circ$), favoring phonons and strengthening electronic/KL pairing in `2412.01577` ($S_{\rm ext} = 0.0997$). Static STO ($8\text{k} \to 19\text{k}$) shifts $S_{\rm ext}$ by $-0.0396\%$ ($q_{\rm STO} = 1.67\times 10^{-4}\text{ nm}^{-1}$), requiring soft-mode ($\omega_{\rm TO1} = 2.14 \to 1.39$ meV) or interfacial physics for `2412.01578`.
```

### Claim
```text
partial result
```

### Sources used
```markdown
Only sources directly downloaded and opened during this investigation are listed:
1. C. D. Spataru, C. Renskers, E. R. Margine, PRB **114**, 094501 (2026) — `arXiv:2605.21700`
2. K. Sourounis, P. M. Oppeneer (2026) — `arXiv:2610.18286`
3. H. Zhou et al., Nature **598**, 434 (2021) — `arXiv:2106.07640`
4. Y.-Z. Chou, F. Wu, J. D. Sau, S. Das Sarma, PRL **127**, 187001 (2021) — `arXiv:2106.13231`
5. Y.-Z. Chou, F. Wu, J. D. Sau, S. Das Sarma, PRB **106**, 024507 (2022) — `arXiv:2204.09811`
6. A. Ghazaryan, T. Holder, M. Serbyn, E. Berg, PRL **127**, 247001 (2021) — `arXiv:2109.00011`
7. T. Cea, P. A. Pantaleón, V. T. Phong, F. Guinea, PRB **105**, 075432 (2022) — `arXiv:2109.04345`
8. A. Jimeno-Pozo et al., PRB **107**, L161106 (2023) — `arXiv:2210.02915`
9. Z. Li et al., PRB **108**, 045404 (2023) — `arXiv:2303.17286`
10. E. Viñas Boström et al. (2023) — `arXiv:2311.02494`
11. G. Parra-Martínez et al., PRL **135**, 136503 (2025) — `arXiv:2502.19474`
12. Y.-Z. Chou, J. Zhu, J. D. Sau, S. Das Sarma, PRL **137**, 026001 (2026) — `arXiv:2512.23790`
13. P. Stepanov et al., Nature **583**, 375 (2020) — `arXiv:1911.09198`
14. Y. Saito et al., Nat. Phys. **16**, 926 (2020) — `arXiv:1911.13302`
15. X. Liu et al., Science **371**, 1261 (2021) — `arXiv:2003.11072`
16. J. Barrier et al., PRX **16**, 031040 (2026) — `arXiv:2412.01577`
17. X. Gao et al., Nat. Phys. **22**, 692–697 (2026) — `arXiv:2412.01578`
18. C. Lewandowski, D. Chowdhury, J. Ruhman, PRB **103**, 235401 (2021) — `arXiv:2007.15002`
19. T. Cea, F. Guinea, PNAS **118**, e2107874118 (2021) — `arXiv:2103.01815`
20. L. Peng, I. Yudhistira, G. Vignale, S. Adam, PRB **109**, 045404 (2024) — `arXiv:2309.14767`
21. M. Long et al., PNAS **121**, e2405259121 (2024) — `arXiv:2403.00903`
22. Y. in 't Veld, M. I. Katsnelson, A. J. Millis, M. Rösner, 2D Mater. **10**, 045031 (2023) — `arXiv:2303.06220`
23. S. Das Sarma, J. D. Sau, Y.-T. Tu, S. Wang, PRB **114**, 055202 (2026) — `arXiv:2511.00625`
24. X. Cai et al. (2025) — `arXiv:2512.19382`
```
