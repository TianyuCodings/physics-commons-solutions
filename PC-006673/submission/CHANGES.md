# Changes Addressing Reviewer Requests on Issue #15013 (PC-6673 / PC-006673)

This revision directly addresses all three reviewer requests from GitHub Issue `#15013` (`<!-- pc-intake:revision-1 -->`) across `SOLUTION.md` and `verify.py`.

---

## Request 1: Regime Classification Inconsistency at High-Density Single-Pocket Fillings (`n_e = -2.80, -3.50` at `(4, 20 nm)`)

**Reviewer point:**
> 1. Please correct the regime classification in Result item 2: your verify_output.txt (Test 4, n_e = -2.80 and -3.50 at (4, 20 nm)) has delta_W and Z^C(0) inside your Regime II ranges but negative mu* for s-GW+Z^C, against the statement that mu* remains positive there.

**Root cause & fix:**
- In the previous version, the regime thresholds were expressed in terms of $(\delta_W(\omega_c),\, Z^C(0))$. Because $Z^C(0)$ and bare static repulsion $\mu_0 = N_1(E_F) W^C_{\mathrm{FS}}(0)$ both scale linearly with the Fermi-level DOS $N_1(E_F)$ (which drops by $>12\times$ from $2.52\,\mathrm{eV}^{-1}\mathrm{nm}^{-2}$ at the VHS to $0.20\,\mathrm{eV}^{-1}\mathrm{nm}^{-2}$ at $n_e = -3.50\times 10^{12}\,\mathrm{cm}^{-2}$), unnormalized $Z^C(0)$ conflates DOS magnitude with dynamical-vs-static screening strength. At $n_e = -2.80$ and $-3.50$ under hBN $(4, 20\,\mathrm{nm})$, unnormalized $Z^C(0) = 0.329, 0.279$ appeared inside the old Regime II range $(0.12, 0.35]$ even though the **relative dynamical-to-static ratio** $R_Z \equiv Z^C(0)/\mu_0 = 3.22, 3.20$ was even larger than at SC1 hBN ($2.27$), driving $\mu^*_{\mathrm{sGW}+Z_C} = -0.033, -0.032 < 0$.
- We replaced unnormalized $Z^C(0)$ in the regime definitions throughout `SOLUTION.md` (Result item 2, Tables 1–2) and `verify.py` (`classify_regime`) with the **DOS-normalized dimensionless pair** $(\delta_W(\omega_c),\, R_Z \equiv Z^C(0)/\mu_0)$:
  - **Regime I:** $\delta_W(\omega_c) \le 1.1$ **and** $R_Z \le 0.75$ (controlled static $\mu^*$ reduction).
  - **Regime II:** not Regime I, **and** $\delta_W(\omega_c) \le 3.0$ **and** $R_Z \le 1.85$ (intermediate dynamical renormalization; $\mu^* > 0$ in all schemes).
  - **Regime III:** $\delta_W(\omega_c) > 3.0$ **or** $R_Z > 1.85$ (breakdown of static $\mu^*$ reduction; explicitly separating high-$R_Z$ sign reversal from strong-DOS/VHS operator breakdown).
- Added an automated audit loop in `verify.py` (`[TEST 5]`) over **all 46 tested parameter points** (6 Regime I, 14 Regime II, 26 Regime III) asserting that:
  - Every Regime I and Regime II point has strictly positive $\mu^* > 0$ across all schemes (`statRPA`, `s-qpGW`, `s-qpGW+$Z^C$`, `s-GW+$Z^C$`, and $\mu^*_{\mathrm{anom}}$).
  - Every non-positive $\mu^*_{\mathrm{sGW}+Z_C} \le 0$ or $\mu^*_{\mathrm{anom}} \le 0$ point lies strictly in Regime III.
  - Specifically, $n_e = -2.80$ and $-3.50$ at hBN $(4, 20\,\mathrm{nm})$ ($R_Z = 3.22, 3.20$) are now cleanly classified in **Regime III**, while at $(16, 20\,\mathrm{nm})$ and $(4, 2\,\mathrm{nm})$ ($R_Z = 1.33\text{–}1.74$) they are in **Regime II** ($\mu^*_{\mathrm{sGW}+Z_C} = +0.006\text{ to }+0.012 > 0$) and at $(16, 2\,\mathrm{nm})$ ($R_Z = 0.46\text{–}0.54$) they enter **Regime I**.
  - Also corrected the layer-comparison description in Result item 3 to accurately note that BBG-VHS at $(16, 2\,\mathrm{nm})$ ($\delta_W = 1.85, R_Z = 0.65$) lies in Regime II, whereas RTG-SC1 and 4G-SC1 at $(16, 2\,\mathrm{nm})$ enter Regime I.

---

## Request 2: Pure-Electronic `s-qpGW` Rank Theorem vs. Spectral Sign

**Reviewer point:**
> 2. In Derivation section 2 (pure-electronic s-qpGW rank theorem), positive entries of W^C do not imply that all nonzero eigenvalues are negative (for C = [[1,2],[2,1]], -C has eigenvalue +1). Please prove the required spectral property or present the sign as a numerical observation at the tested parameters.

**Fix:**
- Revised Result item 1 and Derivation Sec. 2 in `SOLUTION.md` and expanded `[TEST 1]` and `[TEST 5]` in `verify.py` to separate rigorously what is proved algebraically from what is observed numerically:
  1. **Proved algebraically (Rank & frequency-independence theorem):** Because $(A_{\mathrm{qp}}\phi)_{an} = -\sum_{b,m} W^C_{ab}(i\omega_m) P_{bm}\phi_{bm}$ is independent of the external Matsubara index $n$, $\operatorname{rank}(A_{\mathrm{qp}}) \le N_\xi$, all $N_\xi(N_\omega - 1)$ extra eigenvalues vanish identically (`null_max = 1.21e-16` in `verify.py` Test 1), and every eigenvector with $\lambda \ne 0$ is strictly frequency-independent (`freq_var = 2.76e-13`), obeying $\lambda\bar{\phi}_a = -\sum_b C_{ab}\bar{\phi}_b$ (`red_err = 3.55e-15`). This **rigorously excludes purely dynamical (frequency-sign-changing) plasmonic pairing** ($\lambda = 0$) in `s-qpGW`.
  2. **Proved algebraically (Single-shell $N_\xi = 1$ corollary):** In the isotropic Fermi-surface-only limit ($N_\xi = 1$), $C$ is a positive scalar $C_{00} = \sum_m W^C_{\mathrm{FS}}(i\omega_m) P_{\mathrm{FS},m} > 0$, proving $\lambda_1 = -C_{00} < 0$ (`-1.0278` at RTG SC1 hBN).
  3. **Explicitly presented as a numerical observation for $N_\xi > 1$ (with direct realization of the reviewer's counterexample!):** We explicitly note that positive entries $W^C_{ab}(i\omega_m) > 0$ do not prove negative eigenvalues for $N_\xi > 1$, and verify directly in `verify.py` that even static $W^C_{ab}(0)$ is non-PSD ($\lambda_{\min}(W^C(0)) = -0.295\,\mathrm{eV\cdot nm}^2$ at SC1 hBN) and $-C$ is non-Hermitian with complex eigenvalues ($\max|\Im\lambda(-C)| = 0.048$). Numerically, across all 40 tested RTG points $\max\Re\lambda(-C) < 0$ ($\max\Re\lambda(-C) = -0.01045 < 0$ at SC1 hBN vs full `s-GW+$Z^C$` $\lambda_{\mathrm{el}} = +1.0434 > 1$), whereas at BBG-VHS $(16, 2\,\mathrm{nm})$ (where strong VHS $q$-screening lowers diagonal FS repulsion below off-FS repulsion) $-C$ physically realizes the reviewer's counterexample with a small static-in-frequency radial sign-changing positive eigenvalue $+0.03638$ (tracking static RPA $+0.03934$, and $+3\times 10^{-5}$ at 4G-SC1 $(16,2\,\mathrm{nm})$).

---

## Request 3: Mesh Sensitivity (`(241, 97)` vs `(201, 89)`) and Missing Convergence / Continuation Tests in `verify.py`

**Reviewer point:**
> 3. Please add to verify.py the momentum-mesh (including nk_rpa and the interband mesh), UV-cutoff and 10-pole continuation tests, or remove those statements; at SC1 hBN the s-GW+Z^C value changes from -0.037 on (nk_fine, nk_rpa) = (241, 97) to about -0.045 on (201, 89), more than the sub-percent convergence described suggests.

**Root cause discovered & fixed:**
- Profiling `(nk_fine, nk_rpa, nk_ib, kmax_ib, n_rep, omega_UV)` isolated the exact cause of the `-0.037` vs `-0.045` jump: in the previous `verify.py`, `nk_rpa` (`89 -> 201`) and `nk_ib` (`39 -> 81`) were already stable to `~0.0002`, but the shell radial propagator $I_a(E) = \int_{\mathbf{k}\in a} \frac{d^2k}{(2\pi)^2} (E^2 + \xi_{\mathbf{k}}^2)^{-1}$ was evaluated via a raw Cartesian point histogram (`np.histogram`) whose energy spacing $v_F \Delta k \approx 250\text{–}400\,\mu\mathrm{eV}$ greatly exceeded $\omega_0 = \pi T = 27.1\,\mu\mathrm{eV}$ at $T = 0.10\,\mathrm{K}$. This caused $\lambda_{\mathrm{ph}}$ to oscillate by $\pm 5.8\%$ (`1.1851` on `nk_fine=201` vs `1.2541` on `nk_fine=241`), producing the `0.0081` jump in $\mu^*_{\mathrm{sGW}+Z_C}$.
- **Numerical fix:** Replaced the raw Cartesian histogram with **exact 2D piecewise-linear triangle DOS integration** (analytic $\arctan(\xi/E)/E$ integration on log-refined sub-bins down to $2\,\mu\mathrm{eV}$ around $\xi = 0$, exact triangle CDF/DOS for $\mu$ and $N_1(E_F)$, and centered chunk representatives), applied consistently across all systems and upgraded the baseline interband mesh to `(nk_ib=49, kmax_ib=1.6)` (while accelerating exact RPA evaluation via `UPLO='U'`, exact active-pair masking, and stdlib `ProcessPoolExecutor` so the entire suite—including all new convergence tests—runs in `~26–30 s`).
- **Added `[TEST 7]` directly to `verify.py`** with automated `assert` checks covering every convergence axis:
  - *Coarse vs Baseline momentum/RPA/interband mesh:* `(201, 89, ib39, k1.6, r48)` vs `(241, 97, ib49, k1.6, r48)` at RTG SC1 hBN now gives $\mu^*_{\mathrm{sGW}+Z_C} = -0.0385$ vs $-0.0383$ (difference `0.0002`, a **$40\times$ reduction** from the previous `0.0081`!).
  - *Isolated refinements at RTG SC1 hBN (and Close-gate `(16,2)`):*
    - `nk_fine = 281`: `0.1784 / 0.1190 / -0.0374` (`|d| <= 0.0009`)
    - `nk_rpa = 129`: `0.1798 / 0.1193 / -0.0380` (`|d| <= 0.0008`)
    - Interband mesh `(nk_ib = 65, kmax_ib = 2.0)`: `0.1793 / 0.1190 / -0.0375` (`|d| <= 0.0008`)
    - Shell representatives `n_rep = 72`: `0.1787 / 0.1189 / -0.0379` (`|d| <= 0.0004`)
    - Matsubara grid `(16, 28, 3)` vs `(12, 20, 2)`: `d_qp = 0.150%`, `|d_GWz| = 0.0004`
  - *UV-cutoff sweep ($\omega_{\mathrm{UV}} \in \{0.5, 1.0, 2.0\}\,\mathrm{eV}$):* Added directly to `verify.py` at both Regime I `(16, 2)` and Regime III `(4, 20)`. Honest reporting in `SOLUTION.md`: from $1.0$ to $2.0\,\mathrm{eV}$, `statRPA` ($0.8\%$), `s-qpGW` ($1.3\%$), and Regime-I `s-GW+$Z^C$` ($0.4\%$) converge tightly, while Regime-III hBN `s-GW+$Z^C$` exhibits slower high-energy Matsubara tail convergence (`-0.0247 -> -0.0383 -> -0.0470`, $\lambda_{\mathrm{sGW}+Z_C}: 1.3414 \to 1.4129 \to 1.4594$, `+3.3%` on $\lambda$), matching the slow `s-GW` cutoff convergence discussed in Spataru et al. (`arXiv:2605.21700` Sec. III.A & Appendix C).
  - *Replacement of unverified 10-pole statement with exact complex-frequency microscopic RPA test:* Removed the unverified 10-pole fit claim (discrete unbroadened real-axis pole fits suffer resonance artifacts whenever a pole lies near an off-FS shell energy $|\xi_a|$) and replaced it in both `SOLUTION.md` and `verify.py` `[TEST 7]` with a **pole-fit-free microscopic evaluation** of the analytic upper-half-plane RPA polarization $\Pi(\mathbf{q}, |\xi_a| + i\omega_m)$ and $\Re W^C_{ab}(|\xi_a| + i\omega_m)$, directly verifying small off-FS shifts: `+0.59%` ($\Delta\mu^* = -0.0010$) at hBN `(4, 20)`, `-0.12%` ($\Delta\mu^* = +0.0002$) at High-$\kappa$ `(16, 20)`, and `+1.61%` ($\Delta\mu^* = -0.0026$) at Close-gate `(16, 2)`.

---

## Summary of Old vs. New Key Numbers (Exact 2D Triangle-DOS + Upgraded Interband Baseline)

| Quantity | Previous (`#15013`) | Revised (`verify.py` output) |
|:---|---:|---:|
| RTG SC1 $E_F^*$, $N_1(E_F)$ | $4.089\,\mathrm{meV}$, $0.6467\,\mathrm{eV}^{-1}\mathrm{nm}^{-2}$ | $4.090\,\mathrm{meV}$, $0.6440\,\mathrm{eV}^{-1}\mathrm{nm}^{-2}$ |
| SC1 hBN $(4,20)$: $\mu^*_{\mathrm{stat}}$ / $\mu^*_{\mathrm{qpGW}}$ / $\mu^*_{\mathrm{sGW}+Z_C}$ | `0.180` / `0.120` / `-0.037` | `0.179` / `0.119` / `-0.038` ($\pm 0.001$ mesh) |
| SC1 hBN `(201, 89)` vs `(241, 97)` drift on $\mu^*_{\mathrm{sGW}+Z_C}$ | `-0.0454` vs `-0.0373` (`0.0081`) | `-0.0385` vs `-0.0383` (**`0.0002`**) |
| SC1 High-$\kappa$ $(16,20)$: $\mu^*_{\mathrm{stat}}$ / $\mu^*_{\mathrm{qpGW}}$ / $\mu^*_{\mathrm{sGW}+Z_C}$ | `0.164` / `0.131` / `+0.070` | `0.162` / `0.129` / `+0.068` |
| SC1 Close-gate $(16,2)$: $\mu^*_{\mathrm{stat}}$ / $\mu^*_{\mathrm{qpGW}}$ / $\mu^*_{\mathrm{sGW}+Z_C}$ | `0.138` / `0.128` / `+0.117` | `0.137` / `0.127` / `+0.115` |
| SC1 hBN $T_c$ (`stat` / `qpGW` / `sGW+ZC`, $2.2 g_0$) | `61.5` / `162.2` / `1867.1 mK` | `49.8` / `143.1` / `1759.1 mK` |
| SC1 Close-gate $T_c$ (`stat` / `qpGW` / `sGW+ZC`, $2.2 g_0$) | `183.5` / `190.2` / `178.8 mK` | `165.8` / `172.6` / `162.1 mK` |
| Pure-el SC1 hBN: `s-qpGW` $\max\Re\lambda(-C)$ vs `s-GW+ZC` $\lambda_{\mathrm{el}}$ | `-0.00925` vs `+1.0763` | `-0.01045` vs `+1.0434` |
| RTG $n_e = -2.80, -3.50$ at $(4, 20)$: $R_Z$, $\mu^*_{\mathrm{sGW}+Z_C}$, Regime | Regime II (contradiction), `-0.031, -0.035` | `R_Z = 3.22, 3.20`, `-0.033, -0.032`, **Regime III** |
| VHS $n_e = -0.45$ hBN: $\mu^*_{\mathrm{stat}}$, static-TF ratio | `0.590`, `3.69x` | `0.615`, `3.82x` |
| Universal scaling collapse `corr(eps_op_qp, ln(1+delta_W))` | `0.9860` (44 pts) | `0.9813` (46 pts) |
| Off-FS finite-$|\xi_a|$ `s-qpGW` shift `(4,20)` / `(16,20)` / `(16,2)` | `3.5%` / `0.07%` / — (unverified 10-pole) | `+0.59%` / `-0.12%` / `+1.61%` (verified complex-$z$ RPA) |
| 2D annular FS SC1 hBN: KL($A_1$, $E_x$), $\mu^*_{\mathrm{st}}$ aniso vs iso | `(0.0141, 0.0262)`, `0.1672` vs `0.1843` | `(0.0142, 0.0250)`, `0.1726` vs `0.1909` |
