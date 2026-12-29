# Revision Summary for PC-005784 (PC-5784) — Response to Review of Issue #11818

Every numbered reviewer request on issue **#11818** has been addressed in full in `submission/PC-005784/SOLUTION.md` and `submission/PC-005784/verify.py`. Below is the point-by-point audit of all changes with explicit old-versus-new numbers.

---

## Reviewer Request 1: Santhiya et al. (`arXiv:2512.02129`, Eq. 13) Horizon Coherence $\mathcal{C}_{\rm BH}$

> *"1. Please withdraw or redo the comparison with Santhiya et al. (arXiv:2512.02129): their C_BH (Eq. 13) is a signed-to-unsigned ratio of radial field over the horizon hemisphere at one time, whereas yours is an ensemble or time average of the total flux, so the 0.6 threshold, R_crit = 0.549 and the claimed reproduction of the sub-SANE jet shutdown do not follow unless you compute the horizon spatial quantity itself."*

### How Addressed
- **Direct verification of `2512.02129` Eq. 13:** Confirmed from the authors' LaTeX source (`draft-submit.tex`, Eq. 13 / `\label{ratio_BH}`) that $\mathcal{C}_{\rm BH}(t) = \int_{r=r_{\rm BH},\,\theta\in[0,\pi/2],\,\phi\in[0,2\pi]} \sqrt{-g}\,B^r\,d\theta\,d\phi \,/\, \int \sqrt{-g}\,|B^r|\,d\theta\,d\phi$ is an **instantaneous spatial** integral over the northern horizon hemisphere at a single time $t$, whose drop below $\approx 0.6$ in 3D sub-SANE runs reflects 3D non-axisymmetric field-line tangling across $(\theta, \phi)$.
- **Clean withdrawal of invalid claims:** Because a 1D height-integrated axisymmetric radial model tracks only the scalar net hemispheric flux $\Phi(r_{\rm in}, t) = 2\pi\psi(r_{\rm in}, t)$ and cannot resolve 3D $(\theta, \phi)$ horizon field tangling (and even 2D axisymmetric spherical models like **#10045** provide only a latitudinal upper bound $|\mathcal{C}_{\rm BH}^{\rm 3D}| \le |\mathcal{C}_{\rm in}^{\rm axi}|$), we **completely withdrew**:
  1. The identification of $|\langle\Phi\rangle|/\langle|\Phi|\rangle$ with Santhiya et al.'s spatial $\mathcal{C}_{\rm BH}(t)$;
  2. The inversion of the empirical $\mathcal{C}_{\rm BH} = 0.6$ threshold to $\mathcal{R}_{\rm crit} = 0.549156$;
  3. The claimed quantitative reproduction of the sub-SANE jet shutdown (`C_BH = 0.118 < 0.6` vs. SANE `1.000`), removing both sub-SANE/SANE shutdown benchmark rows;
  4. All use of `R_crit_06 = 0.549156` as a hysteresis threshold in the macroscopic state-switching diagnostic (`Check 6`).
- **Exact replacement:** Renamed the Gaussian ratio unambiguously to the **temporal/ensemble polarity-bias ratio** $\mathcal{B}_{\rm time}(\mathcal{R}) \equiv |\langle\Phi(r_{\rm in}, t)\rangle|/\langle|\Phi(r_{\rm in}, t)|\rangle$ (`B_time_exact` in `verify.py`), defined macroscopic switching via clean intrinsic dimensionless thresholds $\pm c\,\sigma_{\Phi,{\rm dyn}}$ ($c = 0.5, 1.0$ in linear MC; $c = 0.5 < \psi_{\rm MAD}$ in nonlinear MAD comparison), and restricted our comparison with `2512.02129` solely to testing 10-orbit butterfly dynamo wave forcing vs. broadband OU forcing inside the nonlocal induction PDE.

### Old vs. New (Request 1)
| Quantity / Claim | Issue #11818 (Old) | Revised Submission (New) |
|---|---|---|
| Quantity name & meaning | Called `C_BH(R)` and equated to Santhiya et al. Eq. 13 | Renamed `B_time(R) = |<Phi>|/<|Phi|>`, explicitly defined as temporal/ensemble polarity bias of net hemispheric flux, distinguished from spatial `C_BH(t)` |
| Threshold `C_BH = 0.6` -> `R_crit = 0.549156` | Claimed as jet-shutdown boundary and used as `count_macro_switches` threshold | **Withdrawn** completely; replaced in `Check 6` by intrinsic dimensionless thresholds `c = 0.5, 1.0 sigma_dyn` |
| Sub-SANE jet shutdown (`0.118 < 0.6` vs. `1.000`) | Claimed quantitative reproduction | **Withdrawn**; listed explicitly under *What remains open* (requires 3D non-axisymmetric horizon model) |
| 10-orbit butterfly wave vs. OU (`Check 4(d)`) | `sig_dyn`: `13.10` (OU) vs. `11.82` (Wave) at `N=80` | Converged open-FV (`N=110`): `sig_dyn = 14.03` (OU) vs. `12.76` (Wave, `-9.1%`), `t_corr = 6.88e4` vs. `4.29e4 r_g/c` |

---

## Reviewer Request 2: Input Dependence of Dominance Boundary ($\xi_v$, Collapsar vs. ADAF, Li & Cao $\beta_{\rm MAD}$) & Grid-Convergence Tests

> *"2. Please restate the dominance boundary with its dependence on the assumed inputs and a grid-convergence test for the quoted cases: xi_v differs between benchmarks, 442 comes from the collapsar case rather than an ADAF, and rerunning your solver on the LLAGN case gives boundaries of about 12 to 350 for xi_v from 1 to 2.5 (and beta_MAD from about 0.2 to 589, so 154 is not an independent reproduction of Li and Cao), with further drift from about 240 to 196 between N = 55 and 240."*

### How Addressed
1. **Diagnosed and fixed the PDE grid-drift bug:** In the previous `verify.py`, setting `D2[0, :] = 0` and `D2[N-1, :] = 0` while retaining one-sided `D1_c` and using a *downwind* outer stencil `D1_up[N-1] = [-1/du, +1/du]` violated annihilation of $\chi_{\rm ext}$ at the boundaries and caused a `22%` drift in LLAGN `b_eq` between `N=55` (`239.5`) and `N=480` (`187.0`; `195.7` at `N=240`). We replaced this with a **cell-centered conservative finite-volume open-exterior Biot-Savart discretization** (`build_operators`, `bc_out="open"`): exact face-flux conservative radial diffusion with $B_{z,{\rm disk}}(r_{\rm in}^-) = 0$, and exact vacuum Biot-Savart exterior ghost cells at $u_N = u_{\rm max} + \frac{1}{2}\Delta u$, $u_{N+1} = u_{\rm max} + \frac{3}{2}\Delta u$ for both radial diffusion and full 2nd-order upwind advection.
2. **Full grid-convergence tests across all 6 quoted regimes (`Check 4(e)`):** Verified at $N \in \{55, 110, 160, 240, 320, 480\}$ plus $O(1/N)$ Richardson extrapolation. All production sweeps and benchmarks now run at converged $N = 240$, with drift from $N = 240 \to 480$ strictly $< 1.0\%$ ($-0.47\%$ to $+0.98\%$) and from $N = 320 \to 480$ strictly $< 0.45\%$ ($-0.36\%$ to $+0.42\%$).
3. **Separated all astrophysical benchmarks and removed the collapsar/ADAF conflation:** Never blend Collapsar (`384.0` at $\xi_v=2.5$, $R_{\rm out}=200\,r_g$) into an ADAF range. Every benchmark table row now explicitly lists $(h, \beta_{p,{\rm gen}}, P_m, \xi_v, s, R_{\rm out})$.
4. **Full uniform $\xi_v \in [1.0, 2.5]$ sensitivity sweeps (`Check 7(a)`) and withdrawal of independent Li & Cao reproduction claim:** Reported converged ($N=240$) sweeps across $\xi_v \in \{1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5\}$ ($P_m = 3$) separately for LLAGN ADAF ($s=0$), LLAGN ADIOS ($s=0.5$), XRB Hard State, and Collapsar LGRB, plus outer-BC sensitivity (open vacuum exterior vs. fixed-flux Dirichlet outer reservoir, `Check 4(f)`) and well-conditioned slab-averaged finite-thickness Biot-Savart (`Check 4(g)`, $\mathrm{cond}(\mathbf{G}) \le 949.3$). Explicitly withdrew the claim that $\beta_{\rm MAD} = 154$ independently reproduces Li & Cao (`2411.18258`), showing instead that $\beta_{\rm MAD}$ spans $0.33\text{--}510.0$ across $\xi_v \in [1.0, 2.5]$ at $s=0$ (and $10.5\text{--}1.61\times 10^4$ at $s=0.5$), so matching their $\beta_{\rm out} \sim 100$ requires enhanced advection ($\xi_v \approx 1.8\text{--}2.0$) or wind loss ($s > 0$). Also mapped the AGN $10^8\,\mathrm{yr}$ coherence criterion explicitly across $\xi_v \in \{1.0, 1.5, 2.0, 2.5\}$ (`Check 7(c)`).

### Old vs. New (Request 2)
| Benchmark / Test | Issue #11818 (Old, $N=110$ buggy BC) | Revised Open-FV ($N=240$, converged) | Grid Drift ($N=240 \to 480$; Rich.) |
|---|---|---|---|
| Headline thick-disk dominance range | Conflated `213–442` (mixing LLAGN ADAF `213` and Collapsar `442`) | Reported separately per class with full $\xi_v \in [1.0, 2.5]$ range | All $< 1.0\%$ |
| LLAGN ADAF ($h=0.4, P_m=3, s=0, R_{\rm out}=2000$) vs. $\xi_v \in [1.0, 2.5]$ | Only quoted single point $\xi_v=2.0$: `b_eq=213`, `b_MAD=154` (drifted `239.5 -> 195.7` for $N=55\to 240$) | Full sweep: `b_eq` $\in [9.89, 293.1]$, `b_MAD` $\in [0.33, 510.0]$; at $\xi_v=2.0$: `b_eq=174.12`, `b_MAD=143.55`, `sig_dyn=45.40` | `174.12 -> 173.00` (`-0.65%`; Rich. `171.88`) |
| LLAGN ADIOS ($h=0.4, P_m=3, s=0.5, R_{\rm out}=2000$) vs. $\xi_v \in [1.0, 2.5]$ | Only quoted $\xi_v=1.5$: `b_eq=231`, `b_MAD=486` | Full sweep: `b_eq` $\in [56.66, 583.27]$, `b_MAD` $\in [10.48, 1.61\times 10^4]$; at $\xi_v=1.5$: `b_eq=200.54`, `b_MAD=531.03` | `200.54 -> 199.27` (`-0.64%`; Rich. `198.00`) |
| XRB Hard ($h=0.3, P_m=3, s=0, R_{\rm out}=2000$) vs. $\xi_v \in [1.0, 2.5]$ | Only quoted $\xi_v=2.5$: `b_eq=387`, `b_MAD=189` | Full sweep: `b_eq` $\in [3.85, 319.82]$, `b_MAD` $\in [0.04, 168.89]$; $\xi_v=2.0$: `176.65`, $\xi_v=2.5$: `319.82` | `319.82 -> 318.24` (`-0.50%`; Rich. `316.65`) |
| Collapsar ($h=0.35, P_m=3, s=0, R_{\rm out}=200$) vs. $\xi_v \in [1.0, 2.5]$ | Only quoted $\xi_v=2.5$: `b_eq=442`, `b_MAD=45.3`, `tau_macro=0.658 s` | Full sweep: `b_eq` $\in [18.08, 383.95]$, `b_MAD` $\in [0.23, 44.18]$; $\xi_v=2.0\text{--}2.5$: `tau_macro = 0.556–0.600 s` | `383.95 -> 382.15` (`-0.47%`; Rich. `380.35`) |
| XRB Soft/Thin ($h=0.1, P_m=3, \xi_v=1, R_{\rm out}=2000$) | `b_eq=1.38`, `sig_dyn=0.77` | `b_eq=1.650`, `sig_dyn=0.86` | `1.650 -> 1.666` (`+0.98%`; Rich. `1.683`) |
| Outer-BC sensitivity (LLAGN $\xi_v=2.0$) | Not tested | Open vacuum `b_eq=174.12` (`-0.65%`) vs. Dirichlet fixed outer flux `b_eq=86.47` (`-0.38%`, ratio `2.01x`) | Both $< 0.7\%$ |
| Finite-thickness Biot-Savart (`h=0.3, Pm=7`) | Point-shifted sheet `z_reg=0..1H` (`343 -> 147`, exponentially ill-conditioned at large $N$) | Uniform slab-averaged `z_slab=0..1H` (`278.8 -> 221.8`, `-20%`, well-conditioned $\mathrm{cond}(\mathbf{G}) \le 949.3$) | Well-conditioned at all $N$ |
| AGN $10^8\,\mathrm{yr}$ coherence criterion | Single $\xi_v=2.0$: `R >= 5.015`, `beta_ext <= 8.47` | Mapped over $\xi_v \in [1.0, 2.5]$: `R >= 5.036–5.287`, `beta_ext <= 0.35–11.56` ($s=0$; `6.85` at $\xi_v=2.0$) and `2.19–23.33` ($s=0.5$) | Converged at $N=240$ |

---

## Reviewer Request 3: Credit Earlier Accepted Submission `#10045` & Clarify Novelty

> *"3. Please correct the statement that there is no earlier submission for this problem: accepted entry #10045, which your issue form lists, already gives critical D = 1/(h Pm) values 1.5000 and 1.0503 as h -> 0 (the same as your mu_c,0 transition at xi_v = 1), a dynamo-advection crossover and the same Rice persistence formula, so cite it for these and say which results are new here."*

### How Addressed
- **Retrieved and read `#10045` in full** (GitHub issue #10045, comments, `solution.md`, and `result.json` from `Schuture/physics-commons-solutions`).
- **Corrected the erroneous statement:** Replaced *"no earlier submissions"* in `## Comparison with known results` (and cited `#10045` prominently in `## Result`, `## Which open part`, `## Derivation`, `## Verification`, and `## Sources`).
- **Explicitly credited `#10045` for every overlapping result:**
  1. Critical UV/IR transition $D_{\rm crit}(h_0, s)$ with exact $h \to 0$ limits $1.5000$ ($s=0.5$) and $1.0503$ ($s=0$), identical to $\mu_{c,0}(s) = (5-2s)/4$ at $\xi_v=1$, and radial variance exponent identity $\gamma_W = 2\gamma_G + \frac{3}{2} + s$ ($\equiv \Delta$);
  2. Supercritical $R_{\rm out}$-invariance vs. subcritical power-law decay of the dynamo-advection crossover $\beta_{\rm out,crit}$ and thin-disk $R_{\rm out}$-independent saturation;
  3. Exact Rice polarity-persistence formula $\tau_{\rm Rice,\pm}$, $\tau_{\rm corr}/\tau_{\rm Rice,0}$ two-timescale hierarchy, and 10-orbit butterfly persistence reduction;
  4. 2D axisymmetric launch-hemisphere spatial coherence $\mathcal{C}_{\rm in}(t)$;
  5. MAD radial-velocity quenching shortening polarity persistence.
- **Explicitly identified and verified the five results genuinely new beyond `#10045` and the published literature:**
  1. Exact log-radius Biot-Savart convolution diagonalization and Fourier symbol $\mathcal{M}(k)$ (Theorem 1), plus the closed-form finite-$h$ dispersion law $\mathcal{K}(\mu_*) + h\mu_* = \xi_{\rm tot} P_m h$ whose analytical formula $\mathcal{D}_{\rm crit}^{\rm 1D}(h, s) = \frac{3/2}{\mathcal{K}(\mu_{c,0}) + h\mu_{c,0}}$ is directly verified in `Check 1` to reproduce `#10045`'s 2D spherical numerical $D_{\rm crit}(h_0, s)$ within **$-3.08\%$ to $+2.63\%$** across all $h \in [0, 0.40]$ ($0.00\%$ at $h=0$).
  2. The second critical transport index $\mu_{c,\tau}(s) = (1-s)/2$ defining the intermediate Phase II (amplitude-capped red noise), the analytical inertial-range horizon-flux PSD slope $\beta_{\rm PSD}(\mu_*, s) = \max(0, (4\mu_* + 2s - 2)/3)$ derived from the nonlocal induction PDE, and the algebraic proof that $m_2$ is strictly UV-dominated ($2\mu_* - \frac{11}{2} + s < -\frac{1}{2} < 0$) for all $\mu_* < 2, s \le 1$.
  3. Zero-free-parameter calibration to Jacquemin-Ide et al.'s (`2610.37758`, Oct 2026) thin-to-thick GRMHD measurements ($\beta_{p,{\rm gen}}(h), \alpha_\nu(h)$) paired with exact matrix-exponential finite-time buildup $\sigma_{\phi,{\rm dyn}}(t)$ to $10^8\,r_g/c$ and $\infty$, establishing the thin-disk diffusive ceiling below $(P_m\xi_v)_{\rm crit} = 10.3542$ ($s=0$) / $7.3333$ ($s=0.5$).
  4. Grid-converged conservative open-exterior dominance maps across $\xi_v \in [1.0, 2.5]$ and outer boundary conditions, the exact temporal polarity-bias ratio $\mathcal{B}_{\rm time}(\mathcal{R})$, and calibrated $\xi_v$-mapped astrophysical persistence criteria (collapsars and $10^8\,\mathrm{yr}$ AGN coherence).
  5. Direct contrast between inner-zone-only MAD flux-eruption capping (`M1`, retaining $80.1\%$ of linear macroscopic persistence at $\mathcal{R}=1.5$) and global MAD velocity arrest (`M2`, dropping to $23.6\%$, confirming `#10045`), bracketing nonlinear MAD persistence by whether magnetic arrest throttles outer-disk inflow.
