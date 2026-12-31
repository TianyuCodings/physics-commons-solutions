# Revision Summary for PC-004310 (Issue #14950)

This revision addresses all three numbered reviewer requests on issue `#14950`, plus minor citation/DOI and offline-execution hygiene fixes found during full verification audit. Every number below is reproduced directly by `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls, exit code 0, runtime 8.4 s).

---

## Reviewer Request 1: Avoided-Crossing ($\Delta\phi_6 > \Delta\phi_5$) and $n=5$ Amplitude Dip Claims on `SXS:BBH:2423`

**Reviewer request:**
> *Please correct the avoided-crossing and n=5 claims (Result item 1; Derivation section 2, points 3 and 4): refitting SXS:BBH:2423, $\Delta\phi_6 > \Delta\phi_5$ is absent at $N=7$ ($t_0=7\text{--}11M$) and at $N=8$ with $t_0=7\text{--}9M$ (your Suite 2 ladder also prints $-2.504$ and $-2.595$ at $N=8, t_0=8M$), and $|R_5|$ varies widely with $N$ and $t_0$. Either show these features are stable or withdraw them as evidence.*

**Action taken — Withdrawn as evidence and replaced with an explicit $(N, t_0)$ stability audit:**
- Independent refitting across $N \in \{7, 8, 9\}$ and $t_0 \in [7, 11]\,M$ (`verify.py` Suite 2`[B2]`) confirms the reviewer's finding completely:
  - At $N=7$ ($t_0 = 7, 8, 9, 10, 11\,M$): $\Delta\phi_6 - \Delta\phi_5 = (-0.599, -0.491, -0.394, -0.309, -0.233)\text{ rad}$ (strictly negative everywhere; reversal absent) while $|R_5|$ grows monotonically from $0.133$ to $0.359$.
  - At $N=8$ ($t_0 = 7, 8, 9, 10, 11\,M$): $\Delta\phi_6 - \Delta\phi_5 = (-0.171, -0.092, -0.018, +0.090, +0.332)\text{ rad}$ (reversal absent at $t_0 = 7\text{--}9\,M$; turns positive only as $|R_5|$ climbs from $0.295$ to $0.832$ into noise overfitting).
  - At $N=9$ ($t_0 = 7, 8, 9, 10, 11\,M$): $|R_5|$ varies by $5.6\times$ ($0.467 \to 0.574 \to 0.811 \to 1.379 \to 2.590$) and $\Delta\phi_6 - \Delta\phi_5$ sweeps by $0.81\text{ rad}$ ($+0.076 \to +0.889\text{ rad}$) with no plateau.
- **File/section changes:**
  - `SOLUTION.md` (`## Result` item 1; `## Derivation` Sec. 2, old points 3 and 4; `## Comparison with known results`): **Withdrew** both the avoided-crossing phase reversal ($\Delta\phi_5 = -2.386 \to \Delta\phi_6 = -2.220\text{ rad}$) and the out-of-sample $n=5$ amplitude-dip prediction ($|R_5|_{\rm pred} = 0.465$ vs observed $0.362\text{--}0.574$) as evidence. Replaced old Derivation Sec. 2 points 3–4 with a concise **High-overtone stability boundary** (point 3) documenting why fixed-$N$ linear fits do not stabilize $n=5,6$.
  - `verify.py` (`run_suite_2`): Removed the old avoided-crossing reversal assertion (`ref_ph[6] > ref_ph[5]`) and out-of-sample $|R_5|$ assertion; added Suite 2`[B2]` explicitly auditing and asserting the instability of $n=5,6$ across $N \in \{7,8,9\}, t_0 \in [7,11]\,M$.
  - `verify.py` (`run_suite_2[D]` and `run_suite_3`) & `SOLUTION.md`: Restricted all holomorphic model fits (`M0`–`M3`) strictly to stably resolved modes ($n=0\dots 3$ uniformly across all 8 simulations, plus $n=0\dots 4$ in its narrower stable sub-window on `2420` and `2423`), completely excluding the unstable $n=5, 6$ modes.
- **Old vs. new numbers (Suite 2`[D]` holomorphic fits on `2420` and `2423`):**
  - `SXS:BBH:2420`: old single-point $n=0\dots 6$ gave `M0 -> M2b` $1.418 \to 0.236\text{ rad}$ ($\alpha = +2.502\,M_f^2$); new $(N=8,9, t_0)$ plateau bands give:
    - $n=0\dots 3$ ($t_0 \in [3,7]\,M$): `M0` $0.6024 \pm 0.0510 \to$ `M2b` $0.1616 \pm 0.0137\text{ rad}$ ($3.73\times [3.67\times, 3.79\times]$, $\alpha = +3.263 \pm 0.283\,M_f^2$);
    - $n=0\dots 4$ ($t_0 \in [3,5]\,M$): `M0` $0.9143 \pm 0.0201 \to$ `M2b` $0.1388 \pm 0.0025\text{ rad}$ ($6.59\times [6.52\times, 6.65\times]$, $\alpha = +3.186 \pm 0.073\,M_f^2$).
  - `SXS:BBH:2423`: old single-point $n=0\dots 4,6$ gave `M0 -> M2b` $1.122 \to 0.107\text{ rad}$ ($\alpha = +4.335\,M_f^2$); new $(N=8,9, t_0)$ plateau bands give:
    - $n=0\dots 3$ ($t_0 \in [7,11]\,M$): `M0` $0.3965 \pm 0.0383 \to$ `M2b` $0.1023 \pm 0.0161\text{ rad}$ ($3.92\times [3.66\times, 4.60\times]$, $\alpha = +3.646 \pm 0.332\,M_f^2$);
    - $n=0\dots 4$ ($t_0 \in [7,9]\,M$): `M0` $0.7739 \pm 0.0715 \to$ `M2b` $0.1248 \pm 0.0183\text{ rad}$ ($6.26\times [5.94\times, 7.18\times]$, $\alpha = +4.472 \pm 0.409\,M_f^2$).

---

## Reviewer Request 2: $(N, t_0)$ Uncertainties for Intrinsic/Truncation Splits (Suite 2`[C]`) and the 8-Simulation Ladder (Suite 3)

**Reviewer request:**
> *Please give uncertainties over $N$ and $t_0$ for the intrinsic/truncation percentages and the eight-simulation ladder (Suites 2[C] and 3), or restate them: $\Delta\phi_2$ of the $N=2$ fit ranges from about $-0.5$ to $-1.2$ (2420, $t_0=8\text{--}22M$) and $-0.4$ to $-1.35$ (2423, $t_0=14\text{--}30M$), so the split follows the chosen start time, and for SXS:BBH:0156, moving $t_0$ by only $\pm 1M$ at your $N=5$ takes $\Delta\phi_3$ from $-0.94$ to $+0.11\text{ rad}$.*

**Action taken — Full $t_0$-trajectories with propagated uncertainties in Suite 2`[C]`, and explicit $(N, t_0)$ uncertainty grids plus noise-floor cliff diagnostic in Suite 3:**

### A. Intrinsic vs. Truncation Split (Suite 2`[C]`)
- **Old claim:** Quoted fixed single-$t_0$ percentages (`2420`: 46% int / 54% trunc at $N=2, t_0=14M$ and 68% int / 32% trunc at $N=3, t_0=11M$; `2423`: 24% int / 76% trunc at $N=2, t_0=18M$ and 45% int / 55% trunc at $N=3, t_0=15M$).
- **New restated claim & verification (`verify.py` Suite 2`[C]`, `SOLUTION.md` `## Result` item 2, `## Derivation` Sec. 3, `## Verification`):**
  - Explicitly restated that because Blaschke-Cauchy truncation bias decays exponentially as $e^{-(\gamma_{N+1}-\gamma_N)t_0}$ (and depends on the auxiliary mode basis), the truncation share is a decreasing function of $t_0$ above a $t_0$-independent intrinsic floor.
  - Tabulated full $t_0$-trajectories with propagated $N=8,9$ intrinsic plateau uncertainties AND verified that the exact full-basis Blaschke-Cauchy projection formula reproduces the entire observed NR $t_0$-curves to $\le 0.0089\text{ rad}$:
    - `SXS:BBH:2420` $N=2$ ($t_0 \in [8, 22]\,M$): $\Delta\phi_2 \in [-1.185, -0.512]\text{ rad}$, truncation share decays from $69.0\% \pm 1.5\%$ ($t_0=8M$) to $28.4\% \pm 3.5\%$ ($t_0=22M$) (intrinsic $31.0\%$–$71.6\%$); exact full-basis BC matches NR to $\le 0.0062\text{ rad}$ ($t_0 \le 18M$). Also reported the minimal `(2,2,0..2)+(3,2,0)` basis: $\Delta\phi_2 \in [-0.606, -0.377]\text{ rad}$.
    - `SXS:BBH:2420` $N=3$ ($t_0 \in [6, 16]\,M$): $\Delta\phi_3 \in [-1.988, -1.409]\text{ rad}$, truncation share $16.1\%$–$40.6\%$ (intrinsic $59.4\%$–$83.9\%$); max $|\text{obs}-\text{BC}| = 0.0089\text{ rad}$ ($t_0 \le 14M$).
    - `SXS:BBH:2423` $N=2$ ($t_0 \in [14, 30]\,M$): $\Delta\phi_2 \in [-1.346, -0.418]\text{ rad}$, truncation share decays from $82.0\% \pm 0.6\%$ ($t_0=14M$) to $42.0\% \pm 2.1\%$ ($t_0=30M$) (intrinsic $18.0\%$–$58.0\%$); max $|\text{obs}-\text{BC}| = 0.0052\text{ rad}$ ($t_0 \le 26M$). Minimal `(2,2,0..2)+(3,2,0)` basis gives $\Delta\phi_2 \in [-0.859, -0.415]\text{ rad}$.
    - `SXS:BBH:2423` $N=3$ ($t_0 \in [10, 24]\,M$): $\Delta\phi_3 \in [-2.269, -1.048]\text{ rad}$, truncation share $28.0\%$–$66.7\%$ (intrinsic $33.3\%$–$72.0\%$); max $|\text{obs}-\text{BC}| = 0.0033\text{ rad}$ ($t_0 \le 20M$).

### B. Eight-Simulation SXS Ladder (Suite 3) & `SXS:BBH:0156` Sensitivity
- **Old claim:** Reported a single $(N, t_0)$ point per simulation with no uncertainty bars, mixed $n$-ranges ($n=0\dots 6$ on `2420`, $n=0\dots 4,6$ on `2423`, $n=0\dots 3$ on the other 6), claimed monotonic growth of $\alpha(\chi_f)$ along $q=1$ ($1.47 \to 4.34\,M_f^2$), and placed `SXS:BBH:0156` at $N=5, t_0=5M$ right on its noise-floor cliff (and `SXS:BBH:0064` at $N=4, t_0=7M$ where $|R_3|=4.80$ was already overfitting).
- **New restated claim & verification (`verify.py` Suite 3, `SOLUTION.md` `## Result` item 1 & `## Verification`):**
  - Evaluated every simulation uniformly on $n=0\dots 3$ across an explicit pre-overfitting $(N, t_0)$ grid ($N \in \{3,4\}$ for fast-damping standard-accuracy waveforms $\chi_f \le 0.47$, $N \in \{4,5\}$ for standard-accuracy $\chi_f \in [0.68, 0.86]$, $N \in \{8,9\}$ for ultra-high-accuracy CCE superrest `2420` & `2423`), reporting mean $\pm$ std and min–max ranges for every column:
    - `SXS:BBH:0064` ($N=3,4, [4\text{--}6M]$): $\Delta\phi_2 = -0.75 \pm 0.14$ $[-1.01, -0.60]$, $\Delta\phi_3 = -1.44 \pm 0.39$ $[-2.31, -1.12]$, $\alpha = +2.63 \pm 0.72\,M_f^2$ (old single point was $\Delta\phi_3 = -3.100, \alpha = +5.566$).
    - `SXS:BBH:0156` ($N=3,4, [3\text{--}6M]$): $\Delta\phi_2 = -0.52 \pm 0.06$ $[-0.60, -0.42]$, $\Delta\phi_3 = -1.07 \pm 0.05$ $[-1.14, -0.96]$, $\alpha = +2.54 \pm 0.32\,M_f^2$ (old single point at $N=5, t_0=5M$ was $\Delta\phi_3 = -0.752, \alpha = +1.469$). Explicitly added a **Noise-floor overfitting diagnostic** printing `SXS:BBH:0156` at $N=5$: $t_0 = 4, 5, 6\,M \implies \Delta\phi_3 = -0.945, -0.752, +0.112\text{ rad}$ (`rms ~ 1.1e-5`), explaining why standard-accuracy waveforms cannot be pushed to $N \ge 5$ past $t_0 \sim 5M$ and why their $N=3\text{--}5$ fits retain residual truncation bias alongside intrinsic drift.
    - `ExtCCE:0010` ($N=3,4, [5\text{--}9M]$): $\Delta\phi_2 = -0.66 \pm 0.06$, $\Delta\phi_3 = -1.40 \pm 0.20$, $\alpha = +3.29 \pm 0.39\,M_f^2$.
    - `ExtCCE:0007` ($N=4,5, [4\text{--}7M]$): $\Delta\phi_2 = -0.35 \pm 0.08$, $\Delta\phi_3 = -0.78 \pm 0.13$, $\alpha = +2.27 \pm 0.51\,M_f^2$.
    - `ExtCCE:0001` ($N=4,5, [4\text{--}7M]$): $\Delta\phi_2 = -0.35 \pm 0.07$, $\Delta\phi_3 = -0.83 \pm 0.09$, $\alpha = +2.33 \pm 0.39\,M_f^2$.
    - `SXS:BBH:2420` ($N=8,9, [3\text{--}7M]$): $\Delta\phi_2 = -0.37 \pm 0.02$, $\Delta\phi_3 = -1.18 \pm 0.10$, $\alpha = +3.26 \pm 0.28\,M_f^2$.
    - `ExtCCE:0004` ($N=4,5, [7\text{--}11M]$): $\Delta\phi_2 = -0.25 \pm 0.05$, $\Delta\phi_3 = -0.94 \pm 0.11$, $\alpha = +3.23 \pm 0.40\,M_f^2$.
    - `SXS:BBH:2423` ($N=8,9, [7\text{--}11M]$): $\Delta\phi_2 = -0.24 \pm 0.01$, $\Delta\phi_3 = -0.75 \pm 0.09$, $\alpha = +3.65 \pm 0.33\,M_f^2$.
  - **Narrowed claim:** Withdrew the overclaim that $\alpha(\chi_f)$ grows monotonically along the $q=1$ sequence across the lower-accuracy catalog waveforms (once measured uniformly with $(N, t_0)$ uncertainties, $\alpha > 0$ universally across all 8 simulations in $[+2.27, +3.65]\,M_f^2$, with mild growth between the two converged superrest simulations `2420` and `2423`, while the $\pm 0.3\text{--}0.7\,M_f^2$ systematic spread and residual truncation bias in the 6 standard-accuracy waveforms preclude claiming strict monotonicity).

---

## Reviewer Request 3: Contradictions Between `SOLUTION.md` and `verify.py` Output

**Reviewer request:**
> *Please fix statements that your own verify_output.txt contradicts:*
> - *Derivation section 2, point 2 says the radial plunge confirms a positive phase drift, but Suite 5[c] gives $\Delta\phi_2 = -0.418\text{ rad}$;*
> - *$(t_{\rm pert} - t_{\rm peak}^{\rm news})/M_f$ is not monotonic in spin ($-8.91$ at $\chi_f=0.858$, $-8.63$ at $0.919$);*
> - *the largest RMS reduction in the table is $12.5\times$, not $13.3\times$.*

**Action taken — All three contradictions resolved and verified verbatim against `verify.py`:**

1. **Radial head-on plunge PDE (`Suite 5[c]`) and Derivation Sec. 2, point 2:**
   - **Root cause identified:** The previous `verify.py` Suite 5`[c]` fitted pure QNMs without the physical Price power-law tail, leaving a massive $1.13\times 10^{-4}$ tail residual that corrupted the overtones into spurious modulus blow-up ($|R_2|=8.15, |R_3|=43.05$) and a corrupted negative $\Delta\phi_2 = -0.418\text{ rad}$.
   - **Fix (`verify.py` Suite 5`[c]`–`[e]`; `SOLUTION.md` `## Result` item 1, `## Derivation` Sec. 2 point 2, `## Verification`):** Added the physical power-law tail basis $\{(u+15M)^{-p}\}$ to both Suite 5`[c]` and Suite 5`[d]` (while also printing the old unmodeled-tail radial fit to document the diagnosis transparently). Including the tail drops the radial-plunge RMS by $\sim 7\times 10^4\times$ to $1.56\times 10^{-9}$, removes the spurious modulus blow-up ($|R_2|=0.890, |R_3|=0.774$), and yields **strictly positive, converged phase drift across all three overtones**:
     - Old (tail-corrupted, $N=4 @ 8M$): `rms=1.13e-4`, $|R|=[8.15, 43.05]$, $\Delta\phi = [+0.071, -0.418, +0.200]\text{ rad}$.
     - New (with power-law tail, $N=4 @ 10M$): `rms=1.56e-9`, $|R|=[0.890, 0.774]$, $\Delta\phi = [+0.631, +1.100, +1.671]\text{ rad}$ (stable over $u_0 \in [8, 12]M$ and converged to $\le 0.002\text{ rad}$ at $\Delta r_* = 0.025M, \sigma_p = 0.08M$).
     - Similarly, the ISCO plunge (`5d`) with tail (`N=5 @ 12M`) drops to `rms=9.45e-10` with converged all-negative drift $\Delta\phi = [-0.338, -1.186, -2.039]\text{ rad}$ ($10.0\times$ phase-RMS reduction under `M2b`, $\alpha = +3.474\,M^2$).
     - Added Suite 5`[e]` verifying the excitation-factor-independent chirp phase shift $\Delta\phi^{\rm ISCO} - \Delta\phi^{\rm radial} = (-0.968, -2.285, -3.710)\text{ rad}$ (invariant between Teukolsky and Zerilli conventions to $4.44\times 10^{-16}$).
     - Corrected Derivation Sec. 2 point 2 to keep the analytical Gaussian-burst toy model cleanly distinguished from the geodesic radial plunge (removing the claim that the radial plunge exhibits exponential modulus blow-up).

2. **Non-monotonicity of $(t_{\rm pert} - t_{\rm peak}^{\rm news})/M_f$:**
   - **Old text (`Result`, `Verification` Suite 3, `Comparison`):** Described $(t_{\rm pert} - t_{\rm peak}^{\rm news})/M_f$ as a "smooth monotonic spin curve ($-5.99\,M_f$ to $-8.91\,M_f$)" despite `ExtCCE:0004` ($-8.907\,M_f$ at $\chi_f=0.858$) lying below `SXS:BBH:2423` ($-8.625\,M_f$ at $\chi_f=0.919$).
   - **New text (`SOLUTION.md` `## Result` item 1, `## Verification`, `## Comparison with known results`; `verify.py` Suite 3):** Removed every claim of monotonicity; explicitly stated and asserted in `verify.py` that $(t_{\rm pert} - t_{\rm peak}^{\rm news})/M_f$ occupies a compact band $[-8.86, -7.03]\,M_f$ across the 8-simulation $(N, t_0)$ grid means, decreasing across $\chi_f \in [-0.053, +0.858]$ and turning slightly upward from $-8.86 \pm 0.06\,M_f$ (`ExtCCE:0004`, $\chi_f=0.858$) to $-8.62 \pm 0.01\,M_f$ (`SXS:BBH:2423`, $\chi_f=0.919$).

3. **Phase-RMS reduction factors:**
   - **Old contradiction:** Previous `SOLUTION.md` Result item 1 claimed "3.5× to 13.3×" even though the previous Suite 3 table's largest entry was `12.5×` (`SXS:BBH:0064`: $1.564 \to 0.125\text{ rad}$).
   - **Fix (`verify.py` Suite 3, `SOLUTION.md` `## Result` item 1 & `## Verification`):** Printed `M0_ph` and `M2b_ph` to three decimals alongside their ratio `mean(M0_ph)/mean(M2b_ph)` AND the full `[min-max]` range across each $(N, t_0)$ grid, and embedded the **verbatim output** of `verify.py` directly inside `## Verification`. In the revised uniform $n=0\dots 3$ Suite 3 table, the ratio of grid-mean phase RMS (`mean M0 / mean M2b`) spans **$3.5\times$** (`ExtCCE:0004`: $0.477 \to 0.136$) to **$12.2\times$** (`SXS:BBH:0064`: $0.730 \to 0.060$ and `SXS:BBH:0156`: $0.603 \to 0.050$), and every single number in `SOLUTION.md` and `CHANGES.md` matches the verbatim `verify.py` output.

---

## Additional Audit & Hygiene Improvements

- **Verbatim `verify.py` output included in `SOLUTION.md` (`## Verification`):** Ensures full transparency and makes discrepancies between prose and script output impossible.
- **Verified DOIs, citations, and opened-only sources (`## Sources`):** Fixed two inaccurate journal references/DOIs from the previous submission: Mitman *et al.* (2025, PRD **112**, 064016) DOI updated to verified `10.1103/qq1g-jlnw` (and equation/footnote references updated to `Eqs. (17)–(19)` and `Footnote 20` of arXiv:2503.09678); Oshita & Cardoso (2025) updated to verified PRD **111**, 104043, DOI `10.1103/PhysRevD.111.104043`; Kubota & Motohashi updated to published PRD **113**, 043053 (2026), DOI `10.1103/pwyd-nv6v`; removed un-opened secondary references so `## Sources` lists exclusively sources opened and verified during this revision.
- **Single-threaded BLAS hygiene in `verify.py`:** Set `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1` before importing `numpy` to prevent OpenBLAS thread-pool contention on high-core-count machines.
