# Changes in Revision of PC-001077 (Issue #14839)

This revision addresses all three reviewer requests raised on Issue `#14839` (`OpenRSI-Foundation/physics-commons`), fixing the underlying solver bugs, correcting the $N_{\text{ref}}$ calculus and masking-window explanation, and supplying complete reproducible production code, saved data, and live verification for every table row and $T^*$ metric.

---

## Response to Reviewer Request 1

> **Reviewer Request 1:** *"Please reconcile the statement in 'Quantitative Benchmarks' that Tc and mu agree with Pini et al. within 0.2-3% with your v=+1 value Tc/TF=0.2232, against 0.2062 (arXiv:1903.01960, Table III) and 0.205 (arXiv:2311.03953). Refining your grid to (128, 20, 2001, 250) gives 0.2264, so please identify the source of the difference and correct either the solver and BEC-side numbers or the agreement claim."*

### Root-Cause Diagnosis (Three Interlocking Bugs in the Previous Solver)

1. **Unpinned fixed-$(\mu, a^{-1})$ iteration at $T_c$ + 3D Bose $\sqrt{\delta}$ density deficit (dominant $+8.5\%$ error at $v = +1$):**
   - In $(GG)G$ at fixed $(\mu, a^{-1})$, the iterative map $\Sigma^{(i)} = \mathcal{F}[\Sigma^{(i-1)}]$ exhibits an infrared-divergent Jacobian $\propto \int d^3 q\,[G_p(q,0)]^2 \sim \delta^{-1/2} \to \infty$ as the pair gap $\delta = \omega_p(0) \to 0^+$ (Pini, Pieri, and Strinati, `arXiv:1903.01960`, Appendix B.1, Eq. B12).
   - Because of this instability, the previous solver halted strictly in the normal phase at $(\mu, a^{-1}) = (-3.6793, 2.12)$ with a finite Thouless residual $\Re[G_p^R(0,0)]^{-1} = -4.97\times 10^{-5}$. Because $\partial_\omega\Re[G_p^R]^{-1} \approx 4.68\times 10^{-3}$ at $v = +1$, this left a finite pair gap $\delta = \omega_p(0) \approx 0.0106\,T$. By the 3D Bose square-root singularity $n_B(\delta) = n_B(0) - 2\sqrt{\pi\delta}/\lambda_B^3$, $\delta \approx 0.0106\,T$ depressed the total density by $\sim 14\%$ and raised $T/T_F \propto n^{-2/3}$ by $+8.5\%$ from $0.206$ to $0.2232$ (unphysically above the ideal BEC limit $T_c^{\text{BEC}} = 0.2180$, violating Pini Table II's exact $(GG)G$ subleading coefficient $\alpha = -1 < 0$).
   - **Why grid refinement to `(128, 20, 2001, 250)` moved $T/T_F$ further *up* to `0.2264`:** Refining the grid at *fixed* unpinned $(\mu, a^{-1}) = (-3.6793, 2.12)$ resolved slightly more of the positive high-$\omega$ tail of $\Im\Sigma_p - \Im\Sigma_{p0}$, shifting $\Re[G_p^R(0,0)]^{-1}$ further negative ($-4.44\times 10^{-5} \to -5.72\times 10^{-5}$ with the clean integrator, i.e., increasing $\delta$ from $0.0095\,T$ to $0.0122\,T$) and enlarging the $\sqrt{\delta}$ density deficit, raising $T/T_F$ from $0.2241$ to $0.2271$ (`Diag_old_params_Std` / `Diag_old_params_Fine` in `crossover_data.json` and live-checked in `verify.py`).
2. **Spurious $\ln(1/\delta)$ factorization divergence in `cell_integrate_pair_2d`:**
   - The previous solver factored $\int_0^{\Delta q} dq\,q^2 b(\omega) A_p \approx q_{\text{eff}}\,\bar{b}\,W_{2d}$, replacing the finite 3D Bose integral $\int_0^{\Delta q}\frac{q^2 dq}{\delta + c q^2} \to \Delta q/c$ with a logarithmically divergent $\int_0^{\Delta q}\frac{q\,dq}{\delta + c q^2} \sim \frac{1}{2c}\ln(1 + c\Delta q^2/\delta)$ as $\delta \to 0^+$.
3. **Corner-clamping branch-cut errors in `cell_integrate_pair_2d`:**
   - Independently clamping the four planar corners of $[G_p^R]^{-1}$ on smooth non-pole cells along $\Re z < 0, \Im z \to 0^\pm$ broke exact planarity $p_{11} - p_{10} - p_{01} + p_{00} = 0$, introducing uncancelled $\pm i\pi$ branch-cut spikes that had inflated unitary $C_c/k_F^4$ by $+14.5\%$ ($0.105$ vs. Pini's $0.09170$) and artificially damped exact-$T_c$ DOS dips.

### Fixes Implemented (in `lw_realfreq.py`)

1. Implemented **Pini et al. (`1903.01960`, Appendix B.3)** exact-at-$T_c$ Thouless-pinned iteration: pin $[G_p^R(q,\omega)]^{-1} = -[\Sigma_p^R(q,\omega) - \Re\Sigma_p^R(0,0)] - \epsilon_{\text{th}}$ ($\epsilon_{\text{th}} = 10^{-9}$) at every iteration and read off $a^{-1} = 8\pi\Re\Sigma_p^R(0,0)$ at convergence, eliminating the IR instability completely.
2. Replaced `cell_integrate_pair_2d` with a branch-cut-safe, singularity-free integrator: $3\times 3$ Gauss-Legendre on bilinear $z(x,y)$ for smooth non-pole cells, un-clamped planar formula + 12-pt GL directly in $q$ for $q^2 b(\omega_p(q))$ on truly sharp-pole cells, and $16\times 16$ quadratically clustered 2D GL on near-$(0,0)$ non-sharp cells (`verify.py` Check 1b verifies exact finite 3D Bose convergence down to $\delta = 10^{-9}$ to $3.9\times 10^{-5}$).

### Old vs. New Benchmarks & Physics Revisions

| Coupling / Metric | Previous Submission (`#14839`) | Revised Submission (Std / Fine `(128,20,2001,250)`) | Published Benchmark |
|:---|---:|---:|---:|
| $(GG)G$ $v = -1.00$ $T_c/T_F$, $\mu_c/E_F$, $C_c/k_F^4$ | *(not computed)* | $0.0664$, $+0.749$, $0.0188$ | Pini: $0.06776, +0.7375, 0.01874$; Johansen: $0.068, +0.743$ |
| $(GG)G$ $v = -0.50$ $T_c/T_F$, $\mu_c/E_F$, $C_c/k_F^4$ | $0.1108$, $+0.630$, $0.042$ | $0.1064$, $+0.630$, $0.0392$ | Pini: $0.1077, +0.6226, 0.03892$ |
| $(GG)G$ $v = 0.00$ $T_c/T_F$, $\mu_c/E_F$, $C_c/k_F^4$ | $0.1508$, $+0.403$, $0.105$ | $0.1492$ / $0.1491$, $+0.404$, $0.0921$ / $0.0916$ | Pini: $0.1505, +0.4000, 0.09170$; Johansen: $0.156, +0.407$ |
| $(GG)G$ $v = +0.50$ $T_c/T_F$, $\mu_c/E_F$, $C_c/k_F^4$ | $0.1878$, $-0.036$, $0.236$ ($v=0.511$) | $0.1867$, $-0.022$, $0.2181$ | Pini: $0.1870, -0.02339, 0.2182$ |
| **$(GG)G$ $v = +1.00$ $T_c/T_F$, $\mu_c/E_F$, $C_c/k_F^4$** | **$0.2232$ (Fine: $0.2264$), $-0.821$, $0.436$** | **$0.2054$ / $0.2061$, $-0.815$ / $-0.818$, $0.4307$ / $0.4335$** | **Pini: $0.2062, -0.8092, 0.4342$; Johansen: $0.205, -0.803$** |
| Unitary $(GG)G$ exact-$T_c$ dip depth & $T^*_{\min}/T_F$ | $8.8\%$, $0.1664$ ($1.10\,T_c$) | **$23.1\%$**, **$0.1825$** ($1.22\,T_c$) | Pini Fig. 9b/11: $\sim 24\%, \sim 0.185$; Johansen Fig. 8: $\sim 21\%, \sim 0.19$ ($1.22\,T_c$) |
| $(GG)G$ Regime II disconnected window | $[+0.43, +0.64]$ | **$[+0.53, +0.63]$** | Pini Fig. 11: $v \simeq 0.55\text{--}0.60$ |
| $(G_0G_0)G$ unitary dip & disconnected window | no dip at $v=0$; $[0.00, +0.45]$ | **$8.2\%$ dip** ($T^*_{\min}=0.2214$); **$v \in (+0.25, +0.36)$** | Pini Fig. 9b/11: $\sim 9.5\%$ dip; $v \simeq 0.25\text{--}0.30$ |
| $(GG)G$ $v = +1.00$ $T^*_{\min}/T_F$ ($\Delta T_{\min}/T_F$) | $0.6128$ ($+0.3895$) | **$0.6061$** ($+0.4007$, $2.95\,T_c$) | $0.303\,E_b \ll T_{\text{Saha}}(50\%) = 2.018\,T_F$ |

- Across all five Pini Table III couplings ($v = -1.0$ to $+1.0$), agreement in $T_c/T_F$ is now genuinely verified at **$0.04\text{--}2.0\%$** (and grid refinement Std $\to$ Fine `(128, 20, 2001, 250)` shifts $v = +1$ by only $+0.36\%$ from $0.2054$ *toward* $0.2061$ vs. Pini's $0.2062$).
- We also **retracted** the previous submission's incorrect claim that Pini et al.'s Padé continuation had over-sharpened shallow dips: once our solver works at exact $T_c$ without the finite-Thouless-gap damping or branch-cut error, direct real-frequency $(GG)G$ and $(G_0G_0)G$ closely validate Pini et al.'s Padé-continued DOS topology and Johansen et al.'s unitary Keldysh DOS.

---

## Response to Reviewer Request 2

> **Reviewer Request 2:** *"Please correct Derivation section 3, item 2: since N_ref''>0 for mu_eff<Gamma/sqrt(3), at fixed Gamma the slope N_ref'(0) decreases rather than surges as mu_eff falls below that value. Either give a corrected explanation of the masking window, with the pairing-induced slope compared against N_ref'(0), or withdraw the claim of a proven mechanism."*

### Corrections Made (in `SOLUTION.md`, Derivation Section 3 & Result, and `verify.py` Checks 1a & 2)

1. **Corrected exact calculus (Derivation Section 3a):** Because $\partial_{\mu_{\text{eff}}} N_{\text{ref}}'(0) = N_{\text{ref}}''(0) > 0$ for $\mu_{\text{eff}} < +\Gamma/\sqrt{3}$ and $< 0$ for $\mu_{\text{eff}} > +\Gamma/\sqrt{3}$, at fixed $\Gamma$ the background slope $N_{\text{ref}}'(0)$ attains its unique global maximum $\frac{3^{3/4}}{4\sqrt{2}}\Gamma^{-1/2} \approx 0.4029\,\Gamma^{-1/2}$ at $\mu_{\text{eff}} = +\Gamma/\sqrt{3}$ and **strictly decreases** as $\mu_{\text{eff}}$ falls below $+\Gamma/\sqrt{3}$ (decaying as $\frac{\Gamma}{4|\mu_{\text{eff}}|^{3/2}} \to 0$ as $\mu_{\text{eff}} \to -\infty$). The erroneous claim that $N_{\text{ref}}'(0)$ "surges" below $\Gamma/\sqrt{3}$ has been corrected, and the claim of an analytical proof of the masking window has been explicitly withdrawn (`SOLUTION.md`, Claim & Result).
2. **Direct numerical slope-competition table (Derivation Section 3b):** We decomposed the full $(GG)G$ DOS slope at exact $T_c$ as $N'(\omega) = N_{\text{ref}}'(\omega) + \delta N'(\omega)$ across all 17 couplings and verified both $N_{\text{ref}}'(0)$ and the slope competition at $\omega_* = \arg\min_{[-0.8,+0.4]} N'(\omega)$ directly in `verify.py`:
   - $N_{\text{ref}}'(0)$ peaks at $v = +0.150$ ($\mu_{\text{eff}}/\Gamma_{\text{bg}} = +0.78$, $N_{\text{ref}}'(0) = 0.654$) and decreases monotonically across the entire BEC side down to $0.053$ at $v = +1.000$; $N_{\text{ref}}'(\omega_*)$ likewise decreases monotonically from $0.696$ ($v = 0$) to $0.211$ ($+0.550$), $0.163$ ($+0.599$), and $0.023$ ($+1.000$).
   - **Actual numerical mechanism:** Between $v = 0$ and $v = +0.55$, the pairing-induced negative slope $-\delta N'(\omega_*)$ decays much faster than $N_{\text{ref}}'(\omega_*)$ ($1.284 \to 0.204$, a $6.3\times$ drop vs. $3.3\times$ for $N_{\text{ref}}'(\omega_*)$) as the Cooper-pair depression broadens energetically while $\Delta N_{\max}$ softens only gently ($0.232 \to 0.163$). Across $v \in [+0.53, +0.63]$, $-\delta N'(\omega_*)$ falls marginally below $N_{\text{ref}}'(\omega_*)$ ($0.204 < 0.211$ at $+0.550$, $N'(\omega_*) = +0.007 > 0$; $0.153 < 0.163$ at $+0.599$, $N'(\omega_*) = +0.010 > 0$). Beyond $v \gtrsim +0.63$, deep in the negative-$\mu_{\text{eff}}$ tail, $N_{\text{ref}}'(\omega_*) \propto \Gamma/|\mu_{\text{eff}}|^{3/2}$ drops sharply ($0.163 \to 0.114 \to 0.082 \to 0.023$) while the nascent two-body molecular gap stabilizes $-\delta N'(\omega_*)$ near $0.09\text{--}0.14$, restoring $-\delta N' > N_{\text{ref}}'$ and reopening the local minimum.

---

## Response to Reviewer Request 3

> **Reviewer Request 3:** *"Please supply the code and output that produce the T*_{dN=0.10}, T*_{dN=0.05} and T*_{dN(0)=0.05} values (verify.py computes none of them) and the table rows it does not solve, such as v=-0.30 and +0.15. Please also explain why T*_{dN=0.05} goes from 0.234 at v=0 to above 0.395 at v=0.15 and 0.387 at v=0.30."*

### Reproducible Code, Saved Raw Dataset, & Live Verification Added

1. **Complete production solver & sweep pipeline added to `/workspace/submission/PC-001077/`:**
   - `lw_realfreq.py`: Full solver, exact-at-$T_c$ root finder, constant-$v$ trajectory solver, DOS/slope analyzer, and linear-interpolation crossing extractor `extract_crossing`.
   - `run_crossover_sweep.py`: Production script (pure Python 3 stdlib + `numpy` + `scipy`) that solves **all 17 $(GG)G$ Master Table couplings** (explicitly including `v = -0.30` and `v = +0.15`) along dense $T \ge T_c$ trajectories, bisects every $T^*_{\min}$ bracket, and computes **all five $T^*$ scales** ($T^*_{\min}$, $T^*_{\Delta N(0)=0.10}$, $T^*_{\Delta N(0)=0.05}$, $T^*_{\Delta N=0.10}$, $T^*_{\Delta N=0.05}$), plus all `(G0G0)G` / `(G0G0)G0` comparisons, Pini Table III benchmarks, Fine-grid checks, and Regime II boundary probes.
   - `crossover_data.json` (~648 KB): Complete saved trajectories and extracted tables generated verbatim by `run_crossover_sweep.py`.
2. **Upgraded `verify.py` (41.8s total runtime, zero warnings under `python3 -W error`):**
   - Loads `crossover_data.json`, asserts zero unconverged points across all 17 couplings, and independently recomputes EVERY row and ALL FIVE $T^*$ metrics (`T*_{min}`, `T*_{dN(0)=0.10}`, `T*_{dN(0)=0.05}`, `T*_{dN=0.10}`, `T*_{dN=0.05}`) directly from the saved trajectories via `extract_crossing`.
   - Executes **60 fresh live real-frequency solves** in parallel, verifying ALL 17 exact-$T_c$ rows (including `v = -0.30` and `+0.15`), Fine `(128, 20, 2001, 250)` grids at $v = 0$ and $v = +1$, live $T^*_{\min}$ brackets at `v = -0.50, -0.30, 0.00, +0.15, +0.30, +0.72, +1.00`, and live crossing brackets for `T*_{dN(0)=0.05}`, `T*_{dN=0.10}`, and `T*_{dN=0.05}` at `v = 0.00, +0.15, +0.30, +0.55` (agreeing with `crossover_data.json` to `max dT = 9.4e-6, max dN = 7.3e-5`).

### Quantitative Explanation of the Previous $T^*_{\Delta N=0.05}$ Jump (`0.234 -> >0.395 -> 0.387`)

1. **Window-edge baseline-drift contamination in $\Delta N_{\max} = \max_{\omega/E_F \in [-0.6, +0.5]}(N_{\text{ref}} - N)/N_0$:**
   - Fitting a frequency-independent $(\mu_{\text{eff}}, \Gamma_{\text{bg}})$ reference $N_{\text{ref}}(\omega)$ to the high-energy tail $\omega/E_F \in [1.5, 4.0]$ saturates the lower bound $\Gamma_{\text{bg}} = \frac{1}{2}|\Im\Sigma(k_F, 1.5 E_F)|$ for all $v \ge 0$. At elevated temperatures ($T \gtrsim 0.25\,T_F$), the energy dependence of the true $\Sigma(\omega)$ introduces a small ($\sim 0.04\text{--}0.07\,N_0$) non-pairing baseline mismatch away from $\omega = 0$ that pins $\arg\max_{[-0.6, +0.5]}(N_{\text{ref}} - N)$ to the **right window edge** ($\omega_{\Delta N}/E_F \approx +0.41\text{--}+0.49$) for $v \in [+0.15, +0.66]$ even *after* $\Delta N(0)$ has already turned negative (e.g., at $v = +0.15, T = 0.335\,T_F$: $\Delta N(0) = -0.025$ while $\Delta N_{\max} = +0.052$ sits at $\omega = +0.42\,E_F$; at $v = +0.30, T = 0.355\,T_F$: $\Delta N(0) = -0.027$ while $\Delta N_{\max} = +0.062$ sits at $\omega = +0.44\,E_F$). On the weak-BCS side ($v \le -0.50$), the analogous mismatch pins $\arg\max$ to the **left edge** ($\omega/E_F \approx -0.56\text{--}-0.60$), explaining why $T^*_{\Delta N=0.05}$ remained $> T_{\max}$ there as well.
2. **Resolution after fixing the solver and comparing $\Delta N(0)$ vs. $\Delta N_{\max}$:**
   - In the previous unverified submission (where the unpinned solver introduced additional noise and truncated the $v = +0.15$ scan at $0.395$), that flat $\sim 0.05$ right-edge baseline residual happened to drop below $0.05$ early at $v = 0$ ($0.234$) while staying marginally above $0.05$ past $0.395$ at $v = +0.15$ and crossing at $0.387$ at $v = +0.30$.
   - With our corrected solver, even $T^*_{\Delta N=0.05}$ becomes **strictly monotonic** across $v = 0 \to +0.15 \to +0.30 \to +0.40 \to +0.46$ ($0.265 \to 0.343 \to 0.378 \to 0.389 \to 0.395$), though still elevated by the $+0.42\text{--}+0.49\,E_F$ edge offset (explicitly flagged in the Master Table and verified in `verify.py`).
   - Evaluating the broadening-subtracted depression **directly at the chemical potential**, $\Delta N(0)/N_0 = [N_{\text{ref}}(0) - N(0)]/N_0$, completely removes window-edge contamination on both sides of resonance and yields clean, smooth crossover curves across all of Regimes I & II:

| $v$ | Old $T^*_{\Delta N=0.10}$ | New $T^*_{\Delta N=0.10}$ | Old $T^*_{\Delta N=0.05}$ | New $T^*_{\Delta N=0.05}$ (with $\omega_{\Delta N}$) | New $T^*_{\Delta N(0)=0.10}$ | New $T^*_{\Delta N(0)=0.05}$ |
|---:|---:|---:|---:|:---|---:|---:|
| $-0.30$ | $0.144$ | $0.159$ | $0.167$ | $0.212$ ($\omega \approx +0.10$) | $0.158$ | $0.204$ |
| $0.00$ | $0.172$ | $0.192$ | $0.234$ | $0.265$ ($\omega \in [+0.31, +0.42]$) | $0.181$ | $0.213$ |
| $+0.15$ | $0.199$ | $0.224$ | $>0.395$ | $0.343$ ($\omega \in [+0.42, +0.48]$) | $0.200$ | $0.235$ |
| $+0.30$ | $0.251$ | $0.276$ | $0.387$ | $0.378$ ($\omega \in [+0.44, +0.41]$) | $0.213$ | $0.258$ |
| $+0.40$ | $0.269$ | $0.300$ | $0.390$ | $0.389$ ($\omega \in [+0.46, +0.42]$) | $0.217$ | $0.265$ |
| $+0.55$ | $0.264$ | $0.284$ | $0.366$ | $0.391$ ($\omega \in [+0.43, +0.49]$) | $0.222$ | $0.275$ |
