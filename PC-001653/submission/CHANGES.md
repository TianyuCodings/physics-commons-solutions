# Revision Log for PC-1653 (Issue #14849)

This revision directly addresses all three reviewer points raised on Issue #14849, adds reproducible $N=512$ production scripts and non-intermittent Gaussian sweeping surrogate controls directly inside `/workspace/submission/PC-001653/`, and updates `SOLUTION.md` and `verify.py` accordingly.

---

## Point 1: Co-moving $\omega^{-5/3}$ claim in polar TTSH

> **Reviewer request 1:** *"Please restrict or justify the co-moving omega^-5/3 claim (result point 3 and the section 3 footnote): your verify_output.txt gives E_C slopes from -0.63 to -2.51 across cases, so it appears to hold only near alpha=-6 at the reference Gamma_2."*

### Changes made
1. **Removed all universal $\omega^{-5/3}$ claims** from `## Result` (Point 3), `## Derivation` (Section 2B), `## Verification` (Section 3 & footnote), and `## Comparison with known results`.
2. **Expanded the TTSH parameter sweep** at both $N=256$ (adding $\alpha = -5$ and $\alpha = -8$ in `dns_256.npz` / `verify.py --full-dns`) and $N=512$ (pure grid refinement $L=8.0, \alpha=-6$ plus large-box $L=16.0$ sweep across $\alpha \in \{-1, -4, -6, -8\}$ and $\Gamma_2 = 2\Gamma_0^3$ in `run_ttsh_512.py` $\to$ `ttsh_512.npz`).
3. **Restricted the $\omega^{-5/3}$ comparison strictly to the local parameter neighborhood near $\alpha \approx -6$ at reference $\Gamma_2 = \Gamma_0^3$** and explained physically why $\beta_C$ is non-universal:
   - Below $|\tilde{\alpha}_c| \approx 0.225$ ($\alpha > \alpha_c$), $E(k)$ has a positive/shallow non-universal slope rather than $k^{-3/2}$, so the dimensional bridge $\zeta_2 = 1/2 \to \xi_2 = 2/3 \to \omega^{-5/3}$ does not apply ($\beta_C = 0.63$ at $\alpha=-1$, $1.03$ at $\Gamma_2=0.6\Gamma_0^3$, $1.27$ at $\alpha=-4$).
   - Above $|\tilde{\alpha}_c|$, $\beta_C$ continues to steepen monotonically with $|\tilde{\alpha}_{\mathrm{eff}}|$ even on the large box $L=16, N=512$ (tracking spatial steepening/condensation of $E(k)$ and non-conservative cubic damping $-\beta|\mathbf{u}|^2\mathbf{u}$), and $E_C(\omega)$ exhibits frequency-band curvature before the $\omega\tau_\Gamma \gtrsim 5$ hyperviscous cutoff (direct structure-function fits give $1 + \xi_2^C = 1.45\text{--}1.46$ on $[1.5, 10]\tau_\Gamma$).
   - What remains robust across all TTSH cases is that switching from passive ($\dot{\mathbf{x}}=\mathbf{u}$) to co-moving ($\dot{\mathbf{x}}=\lambda\mathbf{u}$) tracers removes residual sweeping and systematically lowers the spectral exponent ($\beta_C < \beta_E, \beta_L$ in every case).

### Old vs. New Summary (Point 1)
| Quantity / Claim | Previous Submission | Revised Submission |
|---|---|---|
| Result Point 3 & Sec. 3 footnote | Claimed co-moving tracers "expose the intrinsic Lagrangian scaling $E_C(\omega) \sim \omega^{-5/3}$" matching $1+\xi_2=5/3$ | Explicitly states $\beta_C$ is **non-universal and parameter-dependent**, spanning $0.63\text{--}2.51$ ($N=256$) and $0.61\text{--}2.13$ ($N=512, L=16$), passing near $5/3 \approx 1.67$ **only locally** around $\alpha \approx -6, \Gamma_2=\Gamma_0^3$ ($\beta_C = 1.70$ at $N=256, L=8$; $1.54$ at $N=512, L=8$; $1.79$ at $N=512, L=16$). |
| $N=256$ TTSH $\beta_C$ sweep | $0.63$ ($\alpha=-1$), $1.03$ ($\Gamma_2=0.6$), $1.27$ ($\alpha=-4$), $1.70$ ($\alpha=-6$), $2.51$ ($\Gamma_2=2.0$) | Added $\alpha=-5$ ($\beta_C=1.43$) and $\alpha=-8$ ($\beta_C=2.26$); asserted strict monotonic variation with $|\tilde{\alpha}_{\mathrm{eff}}|$ in `verify.py`. |
| $N=512, L=16$ TTSH $\beta_C$ sweep | Only $\alpha=-1$ ($0.68$) and $\alpha=-6$ ($1.65$) | Full $L=16$ sweep in `ttsh_512.npz`: $0.61$ ($\alpha=-1$) $\to$ $1.22$ ($\alpha=-4$) $\to$ $1.79$ ($\alpha=-6$) $\to$ $2.13$ ($\alpha=-8$), plus $2.01$ ($\Gamma_2=2\Gamma_0^3$) and $1.54$ ($L=8, \alpha=-6$). |

---

## Point 2: Non-intermittent Gaussian control for temporal statistics

> **Reviewer request 2:** *"Please add a non-intermittent control for the temporal statistics (for example a Gaussian surrogate with the same spectrum and sweeping), or withdraw the intermittency reading: your alpha=-1 case, Gaussian in space, already has temporal kurtosis 7.99 and zeta6/zeta2 = 1.85, so these measures alone do not separate intermittency from sweeping."*

### Changes made
1. **Analytical derivation (new `## Derivation` Section 2C, verified to $10^{-12}$ via Gauss–Hermite quadrature in `verify.py` Part 1D):**
   - Proved that a **strictly spatially Gaussian** 2D incompressible velocity field ($K(u)\equiv K_1^E(r)\equiv 3$, $\zeta_p^E/\zeta_2^E \equiv p/2$) swept by an independent 2D Gaussian sweeping velocity $\mathbf{V} \sim \mathcal{N}(0, \sigma_V^2 I_2)$ plus smooth Gaussian intrinsic relaxation $C_0(\tau) = e^{-\Gamma_0^2\tau^2}$ already has exact small-$\tau$ Eulerian temporal kurtosis
     $$K_1^{E,t}(\tau\to 0)\Big|_{\mathrm{Gauss+sw}} = 3 + \frac{15}{4}\left(\frac{\sigma_V^2\langle k^2\rangle}{\sigma_V^2\langle k^2\rangle + 2\Gamma_0^2}\right)^2 \in \left[3,\,\frac{27}{4}\right] = [3,\, 6.75]$$
     and pure-sweeping hyperflatness $F_6 = 495/4 = 123.75$ (which drops toward Gaussian $15$ across the correlation crossover, pushing $\frac{d\ln S_6}{d\ln S_2} = 3 + \frac{d\ln F_6}{d\ln S_2}$ well below $3$ even with zero spatial intermittency).
   - Proved that the cubic Toner–Tu nonlinearity $-\beta|\mathbf{u}|^2\mathbf{u}$ evaluated on a 2D Gaussian velocity has exact kurtosis $K(|\mathbf{u}|^2 u_x) = 30$.
2. **Full numerical surrogate suite (`run_gaussian_surrogate.py` $\to$ `gaussian_surrogate.npz`, audited in `verify.py` Part 3 and `## Verification` Section 4):**
   - Constructed matched-spectrum strictly spatially Gaussian 2D incompressible controls for **all 16 $N=256$ DNS cases**:
     - `DYN`: exact DNS $E(k)$, exact Gaussian-kernel $C_0(\tau)=e^{-\Gamma_0^2\tau^2}$, and smooth Gaussian sweeping $\mathbf{V}(t)$ (matching wet-Stokes $E_E(\omega)$ to $0.078\text{--}0.121$ dex and matching the analytical kurtosis formula to $1\text{--}3\%$),
     - `UNSW`: unswept strictly Gaussian baseline ($K_0 = 2.94\text{--}3.08$, $\zeta_6^0/\zeta_2^0 = 2.982\text{--}3.005$ across 15 cases; $3.182$ at $\Gamma_2=2\Gamma_0^3$),
     - `FRZ`: pure frozen-field Gaussian sweeping upper bound ($\Gamma_0 = 0$, $K_1^{E,t} \approx 6.2\text{--}7.1$),
     - `GRHS`: instantaneous TTSH PDE time derivatives on strictly Gaussian random-phase spatial fields matching $E(k)$.
   - Evaluated TTSH ESS on the matched fractional decorrelation range $S_2(\tau)/u_{\mathrm{rms}}^2 \in [0.15, 0.75]$ to eliminate saturation-plateau distortion between DNS and surrogate.
3. **Revised intermittency conclusions honestly based on the controls:**
   - **Withdrew any intermittency reading for TTSH $\alpha = -1$ (and $\alpha=-6, \mu=5$; $\lambda=1$):** DNS $K_1^{E,t} = 7.99, K_1^L = 6.88$, and matched-$S_2$ ESS ($1.977\pm0.111$ Eulerian, $2.345\pm0.152$ Lagrangian) are accounted for by non-intermittent Gaussian sweeping (`DYN`: $K_1^{E,t} = 6.59$, $K_1^L = 6.66$; matched-$S_2$ ESS $2.281\pm0.084$ Eulerian, $2.218\pm0.070$ Lagrangian — agreeing within $1\sigma$ on Lagrangian ESS!) plus the cubic RHS (`GRHS`: $K_E = 5.52, K_C = 6.44$).
   - **Confirmed genuine supercritical temporal intermittency in TTSH for $\alpha \lesssim \alpha_c$:** at $\alpha = -6$ ($\alpha = -8$), DNS temporal kurtoses reach $14.13\text{--}16.73$ ($23.12\text{--}26.71$)—$2.1\times\text{--}4.1\times$ above both `DYN` ($\approx 6.5$) and `GRHS` ($6.4\text{--}8.5$)—and matched-$S_2$ ESS plunges $-0.75$ to $-1.15$ below `DYN` ($1.633$ vs $2.546$ Eulerian; $1.368$ vs $2.515$ Lagrangian at $\alpha=-6$, $>11\sigma$).
   - **Revised the wet-Stokes ($\mu = 0$) active-nematic reading:** At $\mu = 0$, the matched `DYN` Gaussian sweeping control already gives $K_1^{E,t} = 3.54\text{--}3.57$ and $\zeta_6^{E,t}/\zeta_2^{E,t} = 2.888\text{--}2.889$, accounting for **$\sim 70\%$** of the DNS Eulerian-temporal drop ($2.838\text{--}2.850$). Thus the wet-Stokes Eulerian-temporal vs. Lagrangian discrepancy is predominantly a kinematic sweeping bias at fixed probes.
   - **Strengthened the friction-induced ($\mu > 0$) active-nematic intermittency proof:** Turning on friction quenches sweeping so `DYN` moves **back toward monofractality** ($\zeta_6^{E,t,\mathrm{sur}}/\zeta_2^{E,t,\mathrm{sur}} \to 2.964\text{--}2.967$, $K_1^{E,t,\mathrm{sur}} = 3.35\text{--}3.66$), while true DNS moves sharply opposite ($K_1^{E,t} \to 21.80$ [$55.62$ at $N=512$], $\zeta_6^{E,t}/\zeta_2^{E,t} \to 2.509$ [$2.153$], sweeping-free $K_1^L \to 12.30$ [$23.74$], $\xi_6/\xi_2 \to 2.673$ [$2.548$] vs `UNSW` $2.999$).

### Old vs. New Summary (Point 2)
| Case / Interpretation | Previous Submission | Revised Submission (with `DYN` / `UNSW` / `GRHS` Controls) |
|---|---|---|
| TTSH $\alpha = -1$ ($K_1^{E,t}=7.99, \zeta_6^{E,t}/\zeta_2^{E,t}=1.854$) | Uncontrolled; left ambiguous alongside intermittent claims | Explicitly identified as **non-intermittent**: `DYN` gives $K_1^{E,t}=6.59, K_1^L=6.66$, matched-$S_2$ Lag ESS $2.218\pm0.070$ vs DNS $2.345\pm0.152$; `GRHS` gives $K_E=5.52, K_C=6.44$. |
| TTSH $\alpha = -6$ temporal intermittency | Raw $K_1^{E,t}=14.13, \zeta_6^{E,t}/\zeta_2^{E,t}=1.660, \xi_6/\xi_2=1.330$ | **Verified genuine excess over control**: $K$ is $2.1\text{--}2.3\times$ `DYN`/`GRHS`; matched-$S_2$ ESS $1.633$ vs $2.546$ (Eul) and $1.368$ vs $2.515$ (Lag, $>11\sigma$). |
| Wet Stokes active nematics ($\mu = 0$) Eulerian temporal $\zeta_6^{E,t}/\zeta_2^{E,t}=2.838\text{--}2.850$ | Claimed "already anomalous, tracking spatial $\zeta_6^E/\zeta_2^E$ via sweeping" | **Corrected:** `DYN` Gaussian sweeping (matching $E_E(\omega)$ to $0.078\text{--}0.121$ dex) already yields $K_1^{E,t}=3.54\text{--}3.57$ and $\zeta_6^{E,t}/\zeta_2^{E,t}=2.888\text{--}2.889$, accounting for $\sim 70\%$ of the drop. |
| Friction-screened active nematics ($\mu > 0$) | Uncontrolled temporal kurtosis/ESS | **Unambiguously verified beyond control:** `DYN` returns toward $3.000$ ($2.964\text{--}2.967$), while DNS drops to $2.509$ ($2.153$ at $N=512$) and sweeping-free Lag drops to $2.673$ ($2.548$ at $N=512$) vs `UNSW` $2.999$. |

---

## Point 3: Inclusion of $N=512$ scripts/outputs and explicit convergence audit

> **Reviewer request 3:** *"Please include the N=512 scripts and outputs (run_nematic_extra.py, nematic_extra.pkl, ttsh_512.pkl or equivalents) and state which quantities are not converged, for example beta_L (5.99 to 7.69 at alpha=0.30, mu=0) and beta_E (8.34 to 6.33 at mu=2)."*

### Changes made
1. **Included all $N=512$ production scripts and compact pickle-free `.npz` archives directly in `/workspace/submission/PC-001653/`** (all loaded and audited live by `verify.py` Part 4):
   - `run_nematic_512.py` $\to$ `nematic_512.npz` ($113.8\text{ KB}$; reproducible equivalent of `run_nematic_extra.py` / `nematic_extra.pkl`, expanded from 2 to **5** $N=512$ grid-refinement runs covering both dilute $\alpha=0.05, \mu\in\{0, 0.25, 1.0\}$ and dense $\alpha=0.30, \mu\in\{0, 2.0\}$ at identical box sizes $L$ and identical physical sampling intervals $\Delta t_s$).
   - `run_ttsh_512.py` $\to$ `ttsh_512.npz` ($165.9\text{ KB}$; reproducible equivalent of `ttsh_512.pkl`, expanded from 2 to **6** $N=512$ runs: pure grid refinement at $L=8.0, \alpha=-6$ plus large-box $L=16.0$ sweep across $\alpha\in\{-1,-4,-6,-8\}$ and $\Gamma_2=2\Gamma_0^3$).
   - `run_gaussian_surrogate.py` $\to$ `dns_256.npz` ($336.2\text{ KB}$, all 16 $N=256$ reference DNS runs) & `gaussian_surrogate.npz` ($172.3\text{ KB}$, all 16 matched Gaussian surrogate controls).
2. **Added an explicit $N=256 \to N=512$ Convergence Audit (`## Verification` Section 5)** marking every observable as **CONVERGED** vs **NOT CONVERGED**, explaining the physical causes, and annotating unconverged entries with `*` in the main tables:

### Old vs. New Summary (Point 3)
| Quantity ($N=256 \to N=512$) | Previous Submission | Revised Submission (Explicit Convergence Audit) |
|---|---|---|
| $N=512$ scripts & outputs | Referenced missing scratch paths `/workspace/work/.../run_nematic_extra.py`, `nematic_extra.pkl`, `ttsh_512.pkl` | Included directly in `/workspace/submission/PC-001653/`: `run_nematic_512.py`, `nematic_512.npz` (5 cases), `run_ttsh_512.py`, `ttsh_512.npz` (6 cases), `run_gaussian_surrogate.py`, `dns_256.npz` (16 cases), `gaussian_surrogate.npz` (16 controls), all audited by `verify.py` (with `--full-dns` option to recompute all 16 $N=256$ runs live). |
| Dense wet $\beta_L$ ($\alpha=0.30, \mu=0$) | Reported $5.99 \to 7.69$ without flagging non-convergence | **Explicitly flagged NOT CONVERGED** ($5.99 \to 7.60$; $\langle E_L/E_E\rangle: 0.222 \to 0.133$): $E_L$ drops $\sim 5$ decades and flattens on $[3,5]\tau_a^{-1}$ at $N=256$ due to spatial-cutoff floor (unaffected by bilinear vs cubic tracer advection: $-5.99$ vs $-5.98$); inner $[1.5,3]\tau_a^{-1}$ slope is steep at both ($6.91 \to 7.34$). |
| Strong-friction $\beta_E, \beta_L$ ($\alpha=0.30, \mu=2.0$ and $\alpha=0.05, \mu=1.0$) | Reported $8.34 \to 6.33$ ($\mu=2$) without flagging non-convergence; no dilute $N=512$ | **Explicitly flagged NOT CONVERGED** ($\mu=2.0$: $\beta_E = 8.34 \to 6.16$, $\beta_L = 7.89 \to 6.64$; $\mu=1.0$: $\beta_E = 7.63 \to 4.95$, $\beta_L = 7.20 \to 6.44$): $N=256$ dealiasing cutoff $2\Delta x \ge \ell_N = 0.129$ smears $+1/2$ defect cores into steep exponential tails ($R^2_{\mathrm{exp}}=1.000$); $N=512$ resolves cores and shallows high-$\omega$ tails. |
| Nematic $K_2^E$ and dilute high-$\mu$ temporal kurtoses | Listed $K_2^E: 7.78 \to 29.54$, $9.87 \to 32.89$ without flagging non-convergence | **Explicitly flagged NOT CONVERGED** even at fixed physical $r_{\mathrm{fix}}=\Delta x_{256}$ ($K_2^E: 7.78\text{--}20.84 \to 27.06\text{--}107.25$; dilute $\mu=1$ $K_1^{E,t}: 21.80 \to 55.62$, $K_1^L: 12.30 \to 23.74$): resolving $\ell_N = 0.129$ at $N=512$ makes friction-induced intermittency even stronger ($N=256$ is a conservative lower bound). |
| Wet-Stokes $u_{\mathrm{rms}}$ ($\mu=0$) | $0.7202 \to 0.6075$ unflagged | **Explicitly flagged NOT CONVERGED** ($0.3182 \to 0.2457$ dilute, $0.7202 \to 0.5970$ dense, $\sim 17\text{--}23\%$) due to large low-$k$ ($k^{-1}$) variance over finite run duration ($\pm 0.031, \pm 0.075$ snapshot SD); screened $\mu>0$ $u_{\mathrm{rms}}$ is converged ($4\text{--}8\%$). |
| TTSH $\alpha=-6$ co-moving $\xi_6^C/\xi_2^C$ & $\Gamma_2=2\Gamma_0^3$ | $\xi_6^C/\xi_2^C = 1.623 \to 1.367$ unflagged; no $L=16$ check for $\Gamma_2=2\Gamma_0^3$ | **Explicitly flagged NOT CONVERGED at $N=256, L=8$**: $\xi_6^C/\xi_2^C = 1.623 \to 1.374$ ($L=8$) / $1.443$ ($L=16$); at $\Gamma_2=2\Gamma_0^3$, doubling $L=8\to 16$ shifts $\beta_C: 2.51 \to 2.01$ and $K_1^{E,t}: 24.81 \to 19.88$. |
| Converged quantities | Not separated from unconverged | Explicitly separated: wet-Stokes $\beta_E$ ($4.36\to 4.33$, $4.46\to 4.54$), $c_{\mathrm{sw}} \approx 0.5$, dense active-nematic ESS ($\zeta_6^E/\zeta_2^E, \xi_6/\xi_2, \xi_6^\Sigma/\xi_2^\Sigma$ within $<1.3\%$), TTSH $\alpha=-6$ $u_{\mathrm{rms}}, \beta_E, \beta_L, \zeta_6^\parallel/\zeta_2^\parallel, \zeta_6^\perp/\zeta_2^\perp, \xi_6/\xi_2$ ($<6\%$). |
