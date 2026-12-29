# Revision Summary (`CHANGES.md`) for PC-000744 (Issue #11582)

This document lists every numbered reviewer request from issue #11582 verbatim and details every analytical, numerical, and textual change made in the revised `/workspace/submission/PC-000744/SOLUTION.md` and `/workspace/submission/PC-000744/verify.py`. All new and re-audited numbers below are reproduced by running `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 taskset -c 0 python3 -W error /workspace/submission/PC-000744/verify.py` (exit code `0`, zero warnings, **249.72 s** on a single CPU core).

---

## Reviewer Request 1

> **1.** Please either show a statistically stationary run with a direct enstrophy cascade consistent with $E \propto k^{-3}$, or withdraw the claim of onset dual-cascade coexistence: your `verify_output.txt` gives direct-range slopes of `-1.70` and `-1.90` (W1) and `-1.33` and `-1.49` (W2), and its budget tables imply `dZ(K)/dt` of about `-4e-8` to `-6e-8` for `K=10` to `16` in W1 (as large as $\Pi_Z$ itself) and `dE(K)/dt` at `K=6` and `8` in W2 about five to six times $\Pi_E$.

### How Addressed

- **Claim explicitly withdrawn:** We have **withdrawn** the claim of onset dual-cascade coexistence in `PRIMARY_768` across `## Result`, `## Which open part`, `## Verification`, and `## Comparison with known results`. Direct 2D GPE realization of a statistically stationary state simultaneously sustaining $E^i(k) \propto k^{-5/3}$ (constant $\Pi_E < 0$, $|dE/dt| \ll |\Pi_E|$) and $E^i(k) \propto k^{-3}$ (constant $\Pi_Z > 0$, $|dZ/dt| \ll \Pi_Z$) under localized forcing is now explicitly listed as an **open part** in `## Which open part`.
- **Full stationarity re-audit added to `verify.py` (Module 3A):** `PRIMARY_768` ($N=768^2, L=768\,\xi, n_f=9$, `seed=404`) is re-run with explicit `dE_bud` ($-\Pi_E + \sum R_E$), `dE_emp` ($(E_{\mathrm{last}} - E_{\mathrm{first}})/\Delta t$), `dZ_bud` ($-\Pi_Z + \sum R_Z$), and `dZ_emp` ($(Z_{\mathrm{last}} - Z_{\mathrm{first}})/\Delta t$) columns, directly reproducing and asserting the reviewer's diagnosis:
  - **Old claim (`previous/SOLUTION.md`):** Claimed `PRIMARY_768` verified "onset dual-cascade coexistence" with `W1_DUAL` DEC slope `-1.90` and `W2_LATE` settled IEC/DEC coexistence (`-1.49`), without printing `dE/dt` or `dZ/dt`.
  - **New audited values (`verify.py` Module 3A):**
    - Monotonic decay over $t = 300 \to 1800$: $M = 0.333 \to 0.252$, $N_v = 1742 \to 1278$.
    - `W1_DUAL` ($t \in [500, 1000]$): DEC slopes `-1.70` ($n = 10\dots 16$) and `-1.90` ($n = 10\dots 18$); $dZ_{\mathrm{bud}}/dt = -4.32\times 10^{-8}, -4.98\times 10^{-8}, -6.15\times 10^{-8}, -5.86\times 10^{-8}$ ($dZ_{\mathrm{emp}}/dt = -5.29\times 10^{-8}$ to $-9.56\times 10^{-8}$) on $n = 10, 12, 14, 16$, giving $\max |dZ_{\mathrm{bud}}/dt|/\Pi_Z = 1.35$ (empirical $1.70$).
    - `W2_LATE` ($t \in [1100, 1800]$): DEC slopes `-1.33` ($n = 10\dots 14$) and `-1.49` ($n = 10\dots 18$); $dE_{\mathrm{bud}}/dt = -4.53\times 10^{-6}$ ($n=6$) and $-4.46\times 10^{-6}$ ($n=8$) vs. $\Pi_E = -8.78\times 10^{-7}$ and $-7.27\times 10^{-7}$, giving $|dE_{\mathrm{bud}}/dt|/|\Pi_E| = 5.15$ and $6.14$ (empirical $8.34$ and $11.5$).
- **Quantitative explanation via new Self-Energy Slope-Moderation Bound (Proposition 3, Section 4.2, Eq. (25) and Module 4):** Adding the collective DEC and single-vortex self-energy spectra ($E^i(k) \approx \frac{\pi}{\ell^2 k_*}[(k/k_*)^{-3} + (k/k_*)^{-1}]$) gives local logarithmic slope $s_{\mathrm{eff}}(k) = -1 - 2/[1 + (k/k_*)^2]$, which is already $-2.00$ at $k = k_*$ and $-2.24$ (W1) / $-2.19$ (W2) at the midpoint $n = 13$ of `PRIMARY_768` ($n_* = 16.6 / 15.8$). Achieving $s_{\mathrm{eff}} \le -2.70$ over even a minimal factor-of-2 band $[1.3 k_f, 2.6 k_f]$ requires $S_{\mathrm{DEC}} \ge 6.19$; paired with $S_{\mathrm{IEC}} = 3.0$ ($M_c = 0.30$), Eq. (24) requires **$L/\xi \ge 5575.2$, $\ell/\xi \ge 75.1$, $N_v \ge 5516$** (superseding the old flux-crossover-only onset estimate $L/\xi \ge 677.5$ as the criterion for visible $k^{-3}$ scaling).
- **Forcing-stationarity obstruction quantified (`BARO_SUB` vs. `BARO_SUPER` in Module 3B):** Even after eliminating broadband multiplicative enstrophy leakage via the density-preserving core-localized baroclinic potential Eq. (20), sub-threshold driving (`BARO_SUB`: $\gamma_f = 0.85, V_{\max} = 0.25$) still decays ($M: 0.374 \to 0.348$, $N_v: 340 \to 328$), while stronger driving aimed at stationarity (`BARO_SUPER`: $\gamma_f = 2.50, V_{\max} = 0.50$) triggers a core-tearing pair-nucleation avalanche ($N_v$ surges $30.9\times$ to $10197$, $E_c/E_i = 4.4612$, $\langle n\rangle = 0.1908$).
- **Updated assertions in `verify.py`:** Removed the previous `PRIMARY_768` assertions claiming dual-cascade coexistence; replaced them with assertions confirming non-stationarity, broadband forcing leakage, and shallow direct-range slopes in `PRIMARY_768`, alongside matched-seed (`seed=707`) single-core convergence (`dM = 0.059%`, `dNv = 0.158%`, `dPiZ = 2.48%`) and all five controlled breakdown boundaries (`BREAK_HIGH_M`, `BREAK_HIGH_G`, `BREAK_NO_IR`, `BREAK_POT_V`, `BREAK_SMALL_L`).

---

## Reviewer Request 2

> **2.** Please correct Eq. (11) and the sentence deriving it: the $\mathbf{w}(\mathbf{w}\cdot\nabla\ln n)$ term has coefficient $1/(4\sqrt{n})$, not $1/(2\sqrt{n})$, because $-(\mathbf{v}\cdot\nabla)\mathbf{w} - \frac{1}{2}\mathbf{w}(\nabla\cdot\mathbf{v})$ with $\mathbf{v} = \mathbf{w}/\sqrt{n}$ equals $n^{-1/2}T_{\mathrm{adv}}(\mathbf{w}) + \frac{1}{4}n^{-1/2}\mathbf{w}(\mathbf{w}\cdot\nabla\ln n)$.

### How Addressed

- **Equation (11) corrected in `SOLUTION.md` (Section 2):** Changed $+\frac{1}{2\sqrt{n}}\mathbf{w}(\mathbf{w}\cdot\nabla\ln n)$ to $+\frac{1}{4\sqrt{n}}\mathbf{w}(\mathbf{w}\cdot\nabla\ln n)$.
- **Derivation sentence corrected in `SOLUTION.md` (Proof of Theorem 1):** Explicitly expanded $\nabla\cdot\mathbf{v} = \nabla\cdot(n^{-1/2}\mathbf{w}) = n^{-1/2}\nabla\cdot\mathbf{w} - \frac{1}{2}n^{-1/2}(\mathbf{w}\cdot\nabla\ln n)$, giving
  $$-(\mathbf{v}\cdot\nabla)\mathbf{w} - \frac{1}{2}\mathbf{w}(\nabla\cdot\mathbf{v}) = n^{-1/2}T_{\mathrm{adv}}(\mathbf{w}) + \frac{1}{4\sqrt{n}}\mathbf{w}(\mathbf{w}\cdot\nabla\ln n).$$
- **Direct machine-precision verification added to `verify.py` (Module 1A-Eq11):** Evaluated both sides of Eq. (11) pointwise on a smooth nonzero density/phase field ($128^2, L = 32\,\xi$):
  - **Corrected coefficient $\frac{1}{4\sqrt{n}}$:** max pointwise error **`3.874e-13`** (asserted `< 1e-11`).
  - **Previous erroneous coefficient $\frac{1}{2\sqrt{n}}$:** max pointwise error **`3.700e-04`** (asserted `> 1e-4`).
- **Downstream impact audit:** Checked all budget calculations in `verify.py` and `SOLUTION.md`. Because `compute_padded_budget` and Module 1A evaluate $\mathbf{R}_u^{\mathrm{UV+core}} = P_\Lambda P_{\mathrm{sol}}(\partial_t\mathbf{w}|_{\mathrm{cons}} - T_{\mathrm{adv}}(\mathbf{w}_\Lambda))$ directly from the singularity-free Eq. (5) without invoking Eq. (11), no numerical budget values or RK4 closure checks were affected by the typo in Eq. (11).

---

## Reviewer Request 3

> **3.** Please correct the statement that the reservoir injects energy and enstrophy strictly (or cleanly) at $k_f$, and revise the inertial-range interpretation accordingly: in your W1 table the cumulative forcing enstrophy input is `6.8e-8` up to $n=10$ but `5.3e-7` up to $n=80$ (W2 is similar), and the quoted ratio `0.99` uses only the shells next to $n_f$, where it holds automatically whatever share of the total input lies there, so it does not test localisation.

### How Addressed

- **False localization statements removed and replaced with exact PDE proof (Theorem 2B, Eqs. (18)–(19)):**
  - Removed all claims that $\mathcal{F}_{\mathrm{res}}$ injects energy and enstrophy "strictly at $k_f$" or "cleanly at $k_f$".
  - Proved the exact pointwise identity $\partial_t\mathbf{w}|_{\mathrm{res}} = \sigma(\mathbf{x})\mathbf{w} - \sqrt{n}\nabla\Phi(\mathbf{x})$ with $\sigma(\mathbf{x}) = \gamma(\mathbf{v}_n\cdot\mathbf{v}) - \frac{\gamma}{2}(|\mathbf{v}_n|^2 - \langle|\mathbf{v}_n|^2\rangle)$ and $\Phi(\mathbf{x}) = \frac{\gamma}{2}\mathbf{v}_n\cdot\nabla\ln n$ (verified to **`3.979e-17`** in Module 2A).
  - Showed that any positive net forcing ($\langle\mathbf{v}_f\cdot\mathbf{v}\rangle > 0$) generates a positive multiplicative rate $\bar\sigma = c_N > 0$ that amplifies $\mathbf{w}$ at every wavenumber $k \in (0, \Lambda]$, injecting $2\bar\sigma Z(K) \propto K^2$ across the $k^{-1}$ self-energy tail up to $K = \Lambda$, and that even after subtracting $-c_N\psi$ (exact global particle-number conservation), spatially varying $(\sigma - c_N)\mathbf{w}$ still leaks $> 60\%$ of $R_Z^{\mathrm{frc}}$ outside the forcing band.
- **Explicit critique and withdrawal of the narrow-band `0.99` test:** Explained in Section 3.2 and verified in Modules 2B and 3A that $\Delta R_Z^{\mathrm{frc}}/(k_f^2\Delta R_E^{\mathrm{frc}}) \approx 0.99$ across shells adjacent to $n_f$ holds automatically by the mean-value theorem for any spectral density (since enstrophy shell density is $k^2$ times energy shell density) and does not test spectral localization.
- **Full-spectrum cumulative $R_Z^{\mathrm{frc}}$ audit across ALL shells $n = 1 \dots n_{\max}$ (Modules 2B and 3A):**
  - **`PRIMARY_768` W1 ($n_{\max} = 123$):** narrow ratio `0.986` (tautological), whereas $R_Z^{\mathrm{frc}}(8) = 2.26\times 10^{-8}$ (already in the IEC band!), $R_Z^{\mathrm{frc}}(10) = 6.77\times 10^{-8}$, $R_Z^{\mathrm{frc}}(80) = 5.27\times 10^{-7}$, and $R_Z^{\mathrm{frc}}(123) = 1.00\times 10^{-6}$ — only **`10.1%`** of $R_Z^{\mathrm{frc}}(80)$ and **`5.3%`** of $R_Z^{\mathrm{frc}}(123)$ enters in $n \in [8, 10]$, while in-band leakage across $n \in [10, 16]$ is $\Delta R_Z^{\mathrm{frc}}[10..16]/\langle\Pi_Z\rangle = 0.45$.
  - **`PRIMARY_768` W2 ($n_{\max} = 123$):** narrow ratio `0.993` (tautological), whereas $R_Z^{\mathrm{frc}}(10) = 3.45\times 10^{-8}$, $R_Z^{\mathrm{frc}}(80) = 3.75\times 10^{-7}$, and $R_Z^{\mathrm{frc}}(123) = 7.21\times 10^{-7}$ — only **`7.1%`** of $R_Z^{\mathrm{frc}}(80)$ and **`3.7%`** of $R_Z^{\mathrm{frc}}(123)$ enters in $n \in [8, 10]$, with in-band leakage $\Delta R_Z^{\mathrm{frc}}[10..14]/\langle\Pi_Z\rangle = 0.63$.
  - **256² operator comparison (Module 2B, $n_f = 6, n_{\max} = 40$):** Original Galilean $\mathcal{F}_{\mathrm{res}}$ gives global share `0.186` ($R_Z(40)/R_Z(7) = +4.97$) despite narrow ratio `0.995`; global-$N$-balanced $\mathcal{F}_{\mathrm{res}} - c_N\psi$ improves global share only to `0.368` ($R_Z(40)/R_Z(7) = +2.69$); density-preserving core-baroclinic $V_{\mathrm{baro}}$ removes positive UV amplification ($R_Z(40)/R_Z(7) = -1.72$, global share `0.600`, and $4.2\%$ flatness across $n = 6\dots 12$ in `BARO_SUB`).
- **Inertial-range interpretation revised:** Explicitly stated in Section 3.2 and `## Verification` that neither $k < k_f$ nor $k > k_f$ in `PRIMARY_768` is a forcing-free inertial range, because broadband forcing enstrophy enters both below $n_f$ ($n \le 8$) and throughout the putative direct band ($n \ge 10$).

---

## Additional Quality & Reproducibility Improvements

- **Single-core `< 5 min` reproducibility:** Converted `verify.py` from 8-process `ProcessPoolExecutor` + 4-thread FFT execution to strictly serial single-core execution (`workers=1`, `rfft2`-accelerated padded budgets) and verified it pinned to CPU 0 (`taskset -c 0`, `OMP_NUM_THREADS=1`, `-W error`) in **249.72 s** (< 300 s limit) with zero warnings and exit code `0`.
- **Controlled matched-seed breakdown comparisons:** Updated all five breakdown simulations in Module 3B to share the identical `seed=707` initial state/forcing seed with `OPT_256_BASE` for strict ceteris-paribus comparison.
- **Expanded literature audit:** Directly verified and cited Boffetta & Musacchio (PRE 2010, arXiv:1006.4110), Numasato et al. (PRA 2010, arXiv:1002.3667), and the opened arXiv LaTeX source of Zhao, Tao & Spielman (PRL 2025, arXiv:2408.04715).
