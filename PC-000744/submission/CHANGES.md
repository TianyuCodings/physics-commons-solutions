# Revision Round 2 Summary (`CHANGES.md`) for PC-000744 (Issue #11582)

This document addresses both numbered reviewer requests from Revision Round 2 on issue #11582 verbatim, tabulates every changed number and claim, and provides exact drop-in updated public text for all GitHub issue fields and `README.md`. Every analytical and numerical value below is reproduced offline on a single CPU core by running `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 taskset -c 0 python3 -W error verify.py` (exit code `0`, zero warnings, **232.38 s** `< 300 s` limit). All three Round-1 fixes (withdrawal of onset coexistence in `PRIMARY_768`, corrected $\frac{1}{4\sqrt{n}}$ coefficient in Eq. (11), and exact Theorem 2B broadband enstrophy-leakage audit) are preserved and carried consistently across every deliverable.

---

## Reviewer Request 1

> **1.** Thank you for the revision; SOLUTION.md handles the three earlier points, but please carry those changes through everywhere else: PC-000744/README.md at the pinned commit is still the previous write-up (it claims verified onset dual-cascade coexistence, keeps 1/(2√n) in Eq. (11) and says the reservoir injects cleanly at k_f), and the issue's 'Which open part' and 'Earlier submissions this builds on' sections still claim onset coexistence and that the reservoir coupling opens the dual-cascade regime, contradicting your revised Result.

### How Addressed

- **`README.md` fully synchronized with `SOLUTION.md`:** Replaced the stale Round-0 `README.md` with an exact byte-for-byte copy of the revised `SOLUTION.md` (with H1 heading `# PC-744: Exact Resolved Budgets, Forcing Obstructions, and Scaling Conditions for Two-Dimensional Quantum Turbulence` and the exact 7 H2 sections). Verified via `diff -s SOLUTION.md README.md` (`identical`):
  - Claims of verified onset dual-cascade coexistence are withdrawn everywhere.
  - Eq. (11) and its derivation use the corrected $\frac{1}{4\sqrt{n}}$ coefficient (verified to `3.874e-13`, vs. `3.700e-04` for the erroneous $\frac{1}{2\sqrt{n}}$).
  - All claims that the Galilean reservoir injects "cleanly" or "strictly" at $k_f$, or that Galilean reservoir coupling "opens the intermediate-$k_f$ dual-cascade regime", are removed and replaced by Theorem 2B (exact multiplicative broadband leakage identity and full-spectrum audit).
  - All local container filesystem paths have been removed from `SOLUTION.md` and `README.md`.
- **All GitHub issue #11582 public fields updated:** The dedicated section `## Updated Public Text (GitHub Issue Fields & README.md)` below provides complete, non-truncated drop-in replacements for Issue Title, `Which open part does this address?` (1484 chars `< 1500`), `Earlier submissions this builds on` (`< 2450` chars), `Result` (`< 3450` chars), `Claim`, and `Sources used`, eliminating every stale Round-0 statement and every truncation artifact.

---

## Reviewer Request 2

> **2.** Please withdraw the 'zero free parameters' 5.1% prediction of the Müller–Krstulovic GP-dir-M03 Mach number, or derive S_DEC = 12 independently of the measured M: the value is typed into verify.py, while your definition k_* = χ* k_ℓ with χ* = 0.5, about 55.6 intervortex spacings per box side and the paper's initial band k = 1–2 (taken as k_f) gives S_DEC of about 14–28 and, by Eq. (23), M of about 0.35–0.71 rather than 0.29.

### How Addressed

- **Explicit withdrawal:** We have **explicitly withdrawn** the "zero-free-parameter" $5.1\%$ prediction of Müller & Krstulovic's `GP-dir-M03` Mach number across `SOLUTION.md` (`## Result`, `## Which open part`, `## Derivation` Section 4.1, `## Verification` Module 4, `## Comparison with known results`), `README.md`, and `verify.py`.
- **Direct transparent evaluation from published `GP-dir-M03` parameters (no hardcoded `S_DEC = 12`):** Reading Müller & Krstulovic (PRL 2024, arXiv:2306.17735) Table 1 and SM Section II directly ($N = 8192$, $L = 2\pi$, $\xi_{\mathrm{MK}} = 1.5\,\Delta x \implies L/\xi_{\mathrm{MK}} = 5461.33$, $L/\xi_{\mathrm{BA}} = 3861.75$; $L_0/\xi_{\mathrm{MK}} = 2731 \implies L_0 = L/2, k_0 = 2$; $\ell/L_0 = 0.036 \implies \ell/\xi_{\mathrm{BA}} = 69.52$; $L/\ell = 55.55$ intervortex spacings per box side, $N_v \approx 3086$; $L_I/L_0 = 1.7 \implies k_I = 1.18$; initial band $k_{\mathrm{IC}} \in [1, 2]$; published $M = 0.290$), `verify.py` Module 4 now evaluates $k_* = \chi_* k_\ell$ with $\chi_* = 0.50$ ($k_* = 27.77$ in box units) directly across $k_f \in [1, 2]$ and reports the exact inversion sensitivity:

| Quantity (Müller & Krstulovic `GP-dir-M03`, published $M = 0.290$) | Round-1 Submission (Withdrawn) | Round-2 Revision (`verify.py` Module 4) |
|---|---|---|
| Published scale ratios used | $\ell/\xi_{\mathrm{BA}} = 69.5$ only | $L/\xi_{\mathrm{MK}} = 5461.33$, $\ell/\xi_{\mathrm{BA}} = 69.52$, $L/\ell = 55.55$ ($N_v \approx 3086$) |
| $S_{\mathrm{DEC}}$ input | Hardcoded `S_dec = 12.0` | Derived from $k_* = 0.50\,k_\ell = 27.77$ and $k_f \in [1, 2]$: **$13.89\text{--}27.77$** |
| Eq. (23) Mach number ($k_f = 2.0 = k_0$) | `0.305` ($5.1\%$ diff, "zero free parameters") | **`0.353`** ($1.22\times$ published $0.290$) |
| Eq. (23) Mach number ($k_f = 1.5$, band midpoint) | *(not shown)* | **`0.471`** ($1.63\times$ published $0.290$) |
| Eq. (23) Mach number ($k_f = 1.18 = k_I$) | *(not shown)* | **`0.601`** ($2.07\times$ published $0.290$) |
| Eq. (23) Mach number ($k_f = 1.0$, lower edge) | *(not shown)* | **`0.708`** ($2.44\times$ published $0.290$) |
| Inversion at $M = 0.290$ | *(not shown)* | $S_{\mathrm{DEC}} = 11.42 \iff \chi_* = 0.411$ ($k_f = 2$) or $\chi_* = 0.206$ ($k_f = 1$) |
| Interpretation | Claimed "zero-free-parameter 5.1% prediction" | **$O(1)$ scaling consistency check** sensitive to $(\chi_*, k_f)$; $\chi_* = 0.50$ gives conservative lower bounds in Eq. (24) (at $\chi_* = 0.411$, clean $-2.7$ DEC threshold rises from $L/\xi \ge 5575.2, N_v \ge 5516$ to $L/\xi \ge 6780.7, N_v \ge 8159$) |
| `verify.py` Module 4 assertion | `assert abs(M_mk_pred - 0.29)/0.29 < 0.08` | Asserts exact `L/ell`, `S_DEC` range `13.89–27.77`, `M` range `0.353–0.708`, inverted `S_DEC = 11.42` / `chi_* = 0.411`, and $\chi_* = 0.50$ conservativeness |

---

## Updated Public Text (GitHub Issue Fields & README.md)

The blocks below are clean, complete, non-truncated drop-in replacements for GitHub issue #11582. `README.md` in the materials is byte-for-byte identical to `SOLUTION.md`.

### Updated Issue Title

```text
[PC-744] Partial Result: Exact resolved enstrophy and energy budgets, PDE forcing obstructions, and scaling conditions for 2D Gross-Pitaevskii quantum turbulence
```

### Updated `### Which open part does this address?`

```markdown
PC-000744 asks for: (1) an exact periodic 2D GPE resolved vorticity balance $\partial_t\zeta = A + R$ for $\mathbf{u} = P_\Lambda P_{\mathrm{sol}}(\sqrt{n/n_0}\mathbf{v})$ separating conservative advective flux $\Pi_Z(K)$ (per Challenge #4548) from compressible, UV/core, forcing, and damping terms; and (2) physical, forcing, and dissipation conditions for simultaneous IEC ($E^i \propto k^{-5/3}$, $\Pi_E < 0$) and DEC ($E^i \propto k^{-3}$, $\Pi_Z > 0$) with $2\pi/L \ll k_f \ll 2\pi/\ell \ll 1/\xi$.

This submission **fully resolves** part (1) via proved PDE identities (Theorem 1, corrected Eq. (11), Challenge #4548 allocation), proves two exact PDE forcing obstructions (Theorem 2A for scalar potentials; Theorem 2B for Galilean-reservoir broadband enstrophy leakage), derives scaling and slope-moderation bounds for part (2) (Proposition 3), and confirms five breakdown boundaries plus the core-baroclinic localization/nucleation bifurcation in 2D GPE runs. **We withdraw our prior claims of onset dual-cascade coexistence in `PRIMARY_768` and of a zero-free-parameter $5.1\%$ prediction for `GP-dir-M03`.** What **remains open** (`partial result`): (i) direct 2D GPE realization of a statistically stationary dual cascade ($E^i \propto k^{-5/3}$ and $k^{-3}$) under localized, subsonic, UV-stable forcing without leakage or core tearing (requiring $L/\xi \gtrsim 5.6\times 10^3$, $N_v \gtrsim 5.5\times 10^3$); and (ii) experimental realization in atomic BECs or polaritons.
```

### Updated `### Earlier submissions this builds on`

```markdown
None (earlier Physics Commons issues: aside from our own prior revision of issue #11582, only upheld Challenge #4548 by Qian & Hao, which Theorem 1, Eq. (15), and Module 1C resolve directly).

Literature context:
- **Müller & Krstulovic (PRL 2024, arXiv:2306.17735):** On $8192^2$ grids ($L/\xi_{\mathrm{MK}} = 5461.33$), observed $k^{-5/3}$ IEC (`GP-inv`) and $k^{-3}$ DEC (`GP-dir-M03`, $k_{\mathrm{IC}} \in [1, 2]$, $M = 0.29$, $\ell/\xi_{\mathrm{BA}} = 69.52$, $L/\ell = 55.55$, $N_v \approx 3086$) only in **separate decaying runs** (no external forcing) using cumulative spectral time derivatives (SM Eqs. (10)–(11)), which conflate advective transfer with compressible, core, and UV terms. **New here:** proved $L^1$-regular resolved GPE budgets (Theorem 1, corrected Eq. (11)); proved scalar-potential and Galilean-reservoir PDE forcing obstructions (Theorems 2A–2B); and scaling/slope-moderation bounds (Proposition 3, checked at $O(1)$ on `GP-dir-M03`, giving $M = 0.353\text{--}0.708$ vs. $0.290$ for $k_f \in [1, 2]$, $\chi_* = 0.50$, and showing a clean $-2.7$ DEC band alongside an IEC requires $L/\xi \ge 5575$, $N_v \ge 5516$, or $L/\xi \ge 8.2\times 10^4$, $N_v \ge 1.6\times 10^5$ for full-decade crossover).
- **Boffetta & Musacchio (PRE 2010, arXiv:1006.4110):** Classical incompressible 2D NS dual cascades already require $N \gg 2048^2$ ($\delta = 1.8$ at $2048^2$, $\delta \simeq 0.35$ at $32768^2$). **New here:** quantifies the additional quantum barriers ($k^{-1}$ self-energy floor, $M_c \approx 0.30$ ceiling, and forcing delocalization/core-tearing obstructions).
- **Bradley & Anderson (PRX 2012), Reeves et al. (PRL 2013, 2017), Numasato et al. (PRA 2010):** Reeves (2013) forced dGPE at $k_f = 1.11/\xi$ (IEC only); Reeves (2017) obtained decaying $k^{-3}$ in incompressible point-vortex interaction energy ($N \le 32768$, $C' \approx 1.6$); Numasato (2010) showed strong annihilation yields direct $k^{-5/3}$. **New here:** proves why neither scalar potentials nor Galilean reservoirs cleanly force intermediate $k_f \ll 1/\xi$, demonstrates the core-baroclinic localization/nucleation bifurcation, and converts the $k^{-1}$ floor into explicit $L/\xi, N_v$ thresholds for total $E^i(k)$.
- **Koniakhin et al. (2019), Panico et al. (Nat. Phot. 2023), Zhao et al. (PRL 2025), Krasionov et al. (2026):** None reached flux-supported dual cascades; Eqs. (24)–(25) explain quantitatively why $N_v \ge 5516$ and $L/\xi \ge 5575$ are needed.
```

### Updated `### Result`

```markdown
We establish an exact, core-regular resolved enstrophy and incompressible energy budget from the periodic 2D forced–damped Gross–Pitaevskii equation (2D GPE), resolve Challenge #4548, prove two exact PDE forcing obstructions, derive quantitative scaling and slope-moderation bounds for dual-cascade coexistence, and verify all identities and failure boundaries in 2D GPE runs (`verify.py`, exit code `0` under `-W error`, `232.38 s` on 1 CPU core). **We explicitly withdraw two earlier overclaims:** (a) onset dual-cascade coexistence in `PRIMARY_768` (decaying: $|dZ/dt| \sim \Pi_Z$ in W1, $|dE/dt| \approx 5\text{--}6\,|\Pi_E|$ in W2, $>85\%$ forcing leak above $n=10$, direct slopes $-1.70/-1.90$ and $-1.33/-1.49$); and (b) the "zero-free-parameter" $5.1\%$ prediction for `GP-dir-M03`'s Mach number (hardcoded `S_DEC = 12` replaced by direct evaluation from published parameters).

1. **$L^1$-Regular Resolved Budgets (Theorem 1):** For $\mathbf{w} = \operatorname{Im}(\psi^*\nabla\psi)/|\psi|$, $\mathbf{u} = P_\Lambda P_{\mathrm{sol}}(\mathbf{w})$, $\zeta = (\nabla\times\mathbf{u})_z$, we prove $\mathbf{w}\in L^\infty$, $\partial_t\mathbf{w}, (\nabla\times\mathbf{w})_z \in L^1$ with zero boundary $\delta$-terms across simple zeros and transverse pair annihilations, exact barotropic cancellation $P_{\mathrm{sol}}(-\frac{2}{3}\nabla n^{3/2}) \equiv \mathbf{0}$, and $\Pi_E(\Lambda) = \Pi_Z(\Lambda) = 0$. Corrected Eq. (11) has $\frac{1}{4\sqrt{n}}$ on $\mathbf{w}(\mathbf{w}\cdot\nabla\ln n)$ (`3.874e-13`, vs. `3.700e-04` for old $\frac{1}{2\sqrt{n}}$); 6-vortex closure (`3.23e-17`), conservation (`7.89e-19`/`3.26e-18`), RK4 closure (`1.19e-07`/`3.72e-08`), and padding drops (`31.0x` at `pad=2`, `775.2x` at `pad=4`) pass.
2. **Challenge #4548:** Sharp-filter dipole enstrophy $Z_{\mathrm{PV}}(K; d) = \frac{\kappa^2 K^2}{4\pi}[1 - 2J_1(Kd)/(Kd)]$ varies $63.0\times$ in the GPE at fixed $N=2$ ($d=2\to 24\,\xi$); under strain at fixed $N=4$, $85.0\%$ of $dZ(K)/dt$ enters $-\Pi_Z(K)$ rather than $R$.
3. **Two PDE Forcing Obstructions (Theorem 2):** Scalar potentials act baroclinically ($R^{\mathrm{pot}} = -P_\Lambda[(\nabla\sqrt{n}\times\nabla V)_z]$; `BREAK_POT_V`: $E_c/E_i = 1.1836$, $25.9\times$ baseline). Galilean reservoir coupling obeys $\partial_t\mathbf{w}|_{\mathrm{res}} = \sigma\mathbf{w} - \sqrt{n}\nabla\Phi$ (`3.979e-17`), leaking broadband $K^2$ enstrophy across all $k \le \Lambda$ (only $5.3\%$ of $R_Z^{\mathrm{frc}}(123)$ enters $n \in [8, 10]$ in W1; $>60\%$ leaks even after global-$N$ balancing). Core-baroclinic $V_{\mathrm{baro}}$ flattens $R_Z^{\mathrm{frc}}$ within $4.2\%$ (`BARO_SUB`, decaying) but triggers a $30.9\times$ core-tearing nucleation avalanche at stronger drive (`BARO_SUPER`).
4. **Scaling & Slope-Moderation Bounds (Proposition 3):** Direct evaluation on Müller & Krstulovic's `GP-dir-M03` ($L/\ell = 55.55$, $\ell/\xi_{\mathrm{BA}} = 69.52$, $k_f \in [1, 2]$, $\chi_* = 0.50$) yields $S_{\mathrm{DEC}} = 13.89\text{--}27.77$ and $M = 0.353\text{--}0.708$ vs. published $0.290$ ($O(1)$ consistency; matching $0.290$ gives $\chi_* = 0.411$ at $k_f = 2$). Local slope $s_{\mathrm{eff}}(k) = -1 - 2/[1 + (k/k_*)^2]$ requires $L/\xi \ge 5575$, $N_v \ge 5516$ at $\chi_* = 0.50$ ($6781, 8159$ at $\chi_* = 0.411$) for a factor-of-2 band with $s_{\mathrm{eff}} \le -2.70$ alongside an IEC. Full derivations and tables are in `SOLUTION.md` / `README.md`.
```

### Updated `### Claim`

```text
partial result
```

### Updated `### Sources used`

All 11 sources listed in `SOLUTION.md` `## Sources` (identical in `README.md`), adding Numasato et al. (PRA 2010, arXiv:1002.3667) and Boffetta & Musacchio (PRE 2010, arXiv:1006.4110) alongside the 9 earlier verified entries and including both the NIST PDF and `arXiv:2408.04715` for Zhao, Tao & Spielman (PRL 2025).
