# Revision Summary (`CHANGES.md`) for PC-001216 — Revision Round 2 (Issue #11651)

This Round-2 revision addresses both reviewer requests on Physics Commons issue `#11651` in full. Every numerical result below is verified with zero warnings by running `cd /tmp && python3 -W error submission/PC-001216/verify.py` (from repository root, or the path to `verify.py`; stdlib + `numpy` + `scipy` only, zero network calls; completed in `95.07 s`, exit code `0`).

---

## Request 1: Synchronize Issue #11651 (`Which open part`, `Earlier submissions`, `Result`, `README.md`) with restricted Theorem 1 scope, $U_{\rm SPM} < 0$ condition, and fixed-$N$ vs. grand-canonical Theorem 2 clarification

### Reviewer request
> Please bring the issue's 'Which open part' and 'Earlier submissions this builds on' text into line with the revised SOLUTION.md: they still state a Theorem 1 no-go that covers arbitrary non-quadratic passive dispersion, which your own three-section counterexample rules out, and 'Which open part' omits the U_SPM<0 condition. There, please also drop the claim that Theorem 2 rules out metastable Mott/FQH states in all driven-dissipative protocols: at fixed photon number H_SX is exactly a Bose-Hubbard model (repulsive for U_SPM<0) plus a constant, so those states remain eigenstates, and what follows is the grand-canonical (chemical-potential) instability.

### Changes made
1. **Theorem 1 scope strictly aligned everywhere (`SOLUTION.md`, `verify.py`, and Issue/README sync blocks below):**
   - Verified directly from Issue `#11651` and upstream `PC-001216/README.md` that Issue `#11651`'s `### Which open part does this address?`, `### Earlier submissions this builds on`, `### Sources used`, and upstream `PC-001216/README.md` were still stale Round-0 text (with `### Which open part` truncated at ~1,500 chars, `### Earlier submissions` truncated at ~2,500 chars while leaking an internal path, and `### Result` truncated at ~3,500 chars inside Theorem 1(d)).
   - Every section of `SOLUTION.md` and every verbatim replacement block below strictly restricts Theorem 1's causal FWM lower bounds to **(a) quadratic (constant-GVD) passive dispersion**, **(b) non-quadratic passive dispersion with single-sign local GVD**, and **(c) arbitrary passive dispersion with $\bar{n}_g < 2$ or $N_{\rm sec} = 2$**, explicitly highlighting the 3-section, $M=4, \bar{n}_g = 29.98$ counterexample ($|I_{02;11}| = |I_{13;22}| = |I_{03;12}| = 0.035017$, vanishing as $\bar{n}_g \to \infty$) that rules out an unrestricted non-quadratic no-go.
2. **Theorem 2 fixed-$N$ eigenstate equivalence vs. grand-canonical instability (`SOLUTION.md` `## Result`, `## Which open part`, `## Derivation` Sec. 2, `## Verification`, `## Comparison with known results`; `verify.py` check `[2.1c]`):**
   - **Removed completely** every claim that Theorem 2 rules out metastable Mott/FQH states in all driven-dissipative protocols (zero occurrences of `"metastable"` or `"all driven-dissipative"` remain in `SOLUTION.md` or Issue replacement blocks).
   - **Added explicit fixed-$N$ statement & numerical verification (`[2.1c]`):** Within any fixed photon-number sector $\hat{N} = N$, $H_{\rm SX} = H_{\rm BH}(U_{\rm eff}) + \frac{U_{\rm XPM}}{2} N(N-1)$ differs from the Bose–Hubbard model only by a $c$-number constant. For focusing Kerr ($U_{\rm SPM} < 0$, so $U_{\rm eff} = U_{\rm SPM}(1-\eta) > 0$), all repulsive Bose–Hubbard eigenstates—including Mott insulator and FQH states—remain exact eigenstates of $H_{\rm SX}$ at fixed $N$ (verified in `[2.1c]` on an $M=4$ synthetic-flux ring for $N = 2, 3, 4$: $\|H_{\rm SX}^{(N)} - (H_{\rm BH}^{(N)}(U) + U_{\rm SPM} N(N-1) I)\|_{\rm op} = 0.00$, ground-state overlap `0.999999999999999` [$1 - F < 10^{-14}$]).
   - **Stated the exact scope of Theorem 2 with the $U_{\rm SPM} < 0$ sign condition everywhere:** Theorem 2 proves **grand-canonical (chemical-potential) instability** ($\Delta_c^{\rm SX}(N) \le U_{\rm SPM} < 0$, strict concavity of $E_{\rm SX}(N)$ in $N$, $\inf_{N \ge 0}[E_{\rm SX}(N) - \mu N] = -\infty$ with no finite-$N$ discrete minimum in $N$) specifically for **focusing Kerr ($U_{\rm SPM} < 0$)**; for **defocusing Kerr ($U_{\rm SPM} > 0$)**, the $J=0$ charge gap is $+U_{\rm SPM} > 0$ ($+0.9816\,U_{\rm SPM}$ at $J=0.2\,U_{\rm SPM}$), while $U_{\rm eff} < 0$ gives attractive single-site bunching. Lindblad checks `[2.2a]`–`[2.2b]` are explicitly framed as illustrations of unconstrained-$N$ instability under weak coherent driving and a chemical-potential reservoir.
3. **Sized `## Which open part` (`1,451` chars `< 1,500`) and `## Comparison with known results` (`2,397` chars; `"None.\n\n" + ...` = `2,404` chars `< 2,500`) strictly below GitHub issue caps** and supplied verbatim replacement blocks for Issue `#11651` plus `PC-001216/README.md` regeneration instructions below.

---

## Request 2: Honest Physical Hopping Implementation in Theorem 4 (Simultaneous Stark-Calibrated Continuous Hopping WITH Loss AND Explicitly Gated Hopping WITH Duration & Loss)

### Reviewer request
> Please state how hopping is applied in the Theorem 4 simulations: verify.py applies it as two lossless half-step gates outside the emitter sweep, adding no protocol time. In an independent lossless two-photon test with hopping on during the sweep (drive at the Stark-shifted spacing) at nominal J, conditional fidelities fell from 0.93-0.98 to 0.72-0.84 in open-system case (2) and from 0.94-0.98 to 0.85-0.92 in case (3); raising the drive to about J/0.79 and J/0.86 recovered most of this (0.89-0.96 and 0.91-0.97). Either simulate simultaneous hopping with such a calibration, including loss, or specify gated hopping steps with the emitter coupling off and count their duration and loss.

### Changes made
We **replaced** the idealized zero-time lossless Strang half-step proxy everywhere in `verify.py` and `SOLUTION.md` (explicitly documenting what Round 1 did in `SOLUTION.md` Sec. 4.3), derived the analytical Stark-dephasing hopping renormalization $\eta_J$, reproduced the reviewer's exact lossless diagnostic, and simulated **BOTH** physically complete, loss-inclusive protocols (**Protocol A: Simultaneous continuous hopping during the sweep** AND **Protocol B: Explicitly gated hopping with emitter decoupled via gmon tunable coupler $g = 0$ or far-detuned flux parking, counting gate time and cavity + emitter loss**) with full cavity loss $\kappa_0 = 1/T_1^c$, emitter decay $\gamma_q = 1/T_1^q$ ($2\gamma_q$ on $|f\rangle\to|e\rangle$), and exact Ramsey-convention emitter pure dephasing $2\gamma_\phi\mathcal{D}[b_q^\dagger b_q]$ ($\gamma_\phi = 1/T_\phi^q$, so $1/T_2^q = 1/(2T_1^q) + 1/T_\phi^q$):

1. **Analytical derivation of Stark-dephasing renormalization $\eta_J$ & lossless diagnostic (`SOLUTION.md` Sec. 4.3 Eqs. (4.14)–(4.16), `verify.py` check `[4.5c]`):**
   - With continuous hopping $H_{\rm hop}^{\rm lab}(t) = -J_{\rm drv}(e^{-i\Omega_{\rm mod} t}\sum_m a_{m+1}^\dagger a_m + \mathrm{h.c.})$ driven at the Stark-shifted average spacing $\Omega_{\rm mod} = \Omega + \alpha_{\rm tilt}$ during the emitter sweep, the instantaneous dispersive AC-Stark shifts $\delta\omega_m^{(s)}(t) \approx g(t)^2/\Delta_m^{(s)}$ (peaking at slot $s = m$ right between modes $m$ and $m+1$, where $\delta\omega_{m+1}^{(m)} - \delta\omega_m^{(m)} = +g(t)^2/[r(1-r)\Omega]$) induce a periodic differential phase excursion $\Delta\phi_{m,m+1}(t) = \int_0^t[\delta\omega_{m+1}(t') - \delta\omega_m(t') - \alpha_{\rm tilt}]\,dt'$ ($\Delta\phi_{\rm pp} = 3.817\text{ rad}$ in Case 2, $3.170\text{ rad}$ in Case 3) plus emitter-photon hybridization overlap $c_{m,m+1}(t)$. Time-averaging yields $J_{{\rm eff},m} = \eta_{J,m} J_{\rm drv}$ with
     $$\eta_{J,m} = \frac{1}{T_{\rm sweep}}\int_0^{T_{\rm sweep}} c_{m,m+1}(t)\,e^{i\Delta\phi_{m,m+1}(t)}\,dt,$$
     giving $|\eta_J| = 0.7448$ (Case 1, bond spread `0.67%`), $0.8004$ (Case 2, `0.52%`), and $0.8680$ (Case 3, `0.34%`; $\mathrm{Re}(\eta_J)$ spread $\le 1.27\%$).
   - **Lossless diagnostic (`[4.5c]`):** Directly reproduces the reviewer's observation:
     - *Case (2) lossless:* uncalibrated nominal $J \implies F = (0.8439, 0.7232, 0.7721)$ (`0.72–0.84`); one-way calibrated $J/|\eta_J| \implies F = (0.9692, 0.9426, 0.8922)$ (`0.89–0.97`, `max|arg(J_2p)| = 0.1431 rad`); time-symmetric ping-pong calibrated $J/\mathrm{Re}(\eta_J) \implies F = (0.9749, 0.9616, 0.9268)$ (`0.93–0.97`, `max|arg(J_2p)| = 0.0002 rad`).
     - *Case (3) lossless:* uncalibrated nominal $J \implies F = (0.9257, 0.8580, 0.8663)$ (`0.86–0.93`); one-way calibrated $J/|\eta_J| \implies F = (0.9716, 0.9542, 0.9094)$ (`0.91–0.97`, `max|arg(J_2p)| = 0.1087 rad`); time-symmetric ping-pong calibrated $J/\mathrm{Re}(\eta_J) \implies F = (0.9813, 0.9713, 0.9442)$ (`0.94–0.98`, `max|arg(J_2p)| = 0.0002 rad`).
   - **Ping-pong bond-phase cancellation (Eq. 4.16):** Alternating up-sweeps ($-P \to M-1+P$) and down-sweeps ($M-1+P \to -P$) reverses $\Delta\phi_{\rm down}(u) = -\Delta\phi_{\rm up}(T_{\rm sweep}-u)$ (up to $O(1/P^3)$ Stark curvature), cancelling one-way bond-phase disorder $\arg(\eta_{J,m}) \in [0.014, 0.124]\text{ rad}$ down to $\le 2\times 10^{-4}\text{ rad}$ across all two-photon hopping elements (while eliminating abrupt emitter flyback).
2. **Solver, Ramsey $T_2$, non-RWA lab-frame cosine drive, & Protocol B decoupling validations (`verify.py` check `[4.5a]` & `[4.5c]`):**
   - Exact $\{0,1,2\}$-excitation Lindblad equivalence with $2\gamma_\phi\mathcal{D}[b_q^\dagger b_q]$ ($20\times 20$ TLA: `4.55e-15`; $21\times 21$ 3-level: `9.04e-14`; direct single-qubit Ramsey $T_2$ check: `1.11e-16`).
   - Strang-split pure dephasing WITH simultaneous lab-frame hopping vs. exact time-dependent Liouvillian (`n_sub = 12`): max error `2.60e-07`.
   - Full non-RWA cosine drive $-2 J_{\rm drv}\cos(\Omega_{\rm mod} t)$ vs. RWA on Case (2) ping-pong: `max |dF| = 7.42e-06`.
   - Full non-RWA cosine drive $-2 J_{\rm gate}(t)\cos(\Omega t)$ on a 12-FSR-cycle raised-cosine gated hopping pulse ($J_{\rm avg}/\Omega = 5\times 10^{-4}$) vs. RWA: nearest-neighbor `2.80e-05`, full all-to-all localized EOM $\sum_{m,n} a_m^\dagger a_n$: `1.48e-04`.
   - Protocol B physical decoupling robustness (Case 2 half-gate): 1% (40 dB) tunable-coupler leakage at closest slot `1.90e-04`; far-detuned flux parking at $-1.5\text{ GHz}$ with full $g = g_{\max}$ ON: `9.07e-05`.
3. **Full open-system Lindblad comparison across Cases (1)–(3) WITH mode loss, emitter $T_1^q$, and true-$T_\phi^q$ emitter pure dephasing $2\gamma_\phi\mathcal{D}[b_q^\dagger b_q]$ (`verify.py` check `[4.5d]`):**

| Case & Protocol (`verify.py [4.5d]`) | Cycles / $t_{\rm proto}$ ($t_{\rm proto}/T_1^c$) | Hopping Spec ($\eta_J$ or $T_{\rm hop}, J_{\rm peak}/2\pi$) | $U/\kappa_{\rm tot}$ ($U/\kappa_g$) | $P_{N=2}$ ($|1,2\rangle$) | $F_{\rm uncond}$ ($|0,1\rangle / |1,2\rangle / |1,1\rangle$) | $F_{\rm cond}$ ($|0,1\rangle / |1,2\rangle / |1,1\rangle$) | Blockade ($|1,2\rangle$, cond.) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Case 1 — A0** (Sim., uncal. $J$) | `17` / `0.0472 ms` (`1.623 T1`) | $J_{\rm drv}=J$, $\|\eta_J\|=0.7448$ | `2.92` (`2.90`) | `0.0379` | `0.0293 / 0.0228 / 0.0260` | `0.7538 / 0.6003 / 0.6768` | `4.0x` |
| **Case 1 — A1** (Sim., 1-way cal.) | `17` / `0.0472 ms` (`1.623 T1`) | $J/\|\eta_J\|$, $\|\eta_J\|=0.7448$ | `2.92` (`2.90`) | `0.0370` | `0.0381 / 0.0350 / 0.0348` | `0.9792 / 0.9473 / 0.9123` | `7.1x` |
| **Case 1 — A2** (Sim., ping-pong) | `18` / `0.0500 ms` (`1.718 T1`) | $J/\mathrm{Re}(\eta_J)$, $\mathrm{Re}=0.7431$ | `2.92` (`2.90`) | `0.0324` | `0.0319 / 0.0313 / 0.0299` | `0.9791 / 0.9658 / 0.9397` | `7.8x` |
| **Case 1 — B** (Gated, $g=0$) | `17` / `0.0498 ms` (`1.713 T1`) | $T_{\rm hop}=24\text{ FSR}$ (`5.56%`), `192.5 kHz` | `2.77` (`2.76`) | `0.0320` | `0.0306 / 0.0307 / 0.0309` | `0.9764 / 0.9616 / 0.9443` | `5.6x` |
| **Case 2 — A0** (Sim., uncal. $J$) | `27` / `0.8640 ms` (`0.432 T1`) | $J_{\rm drv}=J$, $\|\eta_J\|=0.8004$ | `10.53` (`9.51`) | `0.3547` | `0.2969 / 0.2547 / 0.2740` | `0.8388 / 0.7181 / 0.7670` | `3.7x` |
| **Case 2 — A1** (Sim., 1-way cal.) | `27` / `0.8640 ms` (`0.432 T1`) | $J/\|\eta_J\|$, $\|\eta_J\|=0.8004$ | `10.53` (`9.51`) | `0.3548` | `0.3411 / 0.3321 / 0.3164` | `0.9628 / 0.9359 / 0.8867` | `6.9x` |
| **Case 2 — A2** (Sim., ping-pong) | `28` / `0.8960 ms` (`0.448 T1`) | $J/\mathrm{Re}(\eta_J)$, $\mathrm{Re}=0.7979$ | **`10.54`** (**`9.51`**) | `0.3415` | **`0.3300 / 0.3259 / 0.3162`** | **`0.9682 / 0.9543 / 0.9207`** | **`7.8x`** |
| **Case 2 — B** (Gated, $g=0$) | `27` / `0.9072 ms` (`0.454 T1`) | $T_{\rm hop}=24\text{ FSR}$ (`5.00%`), `11.58 kHz` | **`10.07`** (**`9.14`**) | `0.3398` | **`0.3293 / 0.3248 / 0.3166`** | **`0.9708 / 0.9560 / 0.9263`** | `6.6x` |
| **Case 2 — B2** (Slow gate `20%`) | `27` / `1.0368 ms` (`0.518 T1`) | $T_{\rm hop}=96\text{ FSR}$ (`20.0%`), `2.90 kHz` | `8.88` (`8.16`) | `0.2984` | `0.2853` (`\|1,2>`) | `0.9563` (`\|1,2>`) | `6.6x` |
| **Case 3 — A0** (Sim., uncal. $J$) | `40` / `0.1120 ms` (`0.056 T1`) | $J_{\rm drv}=J$, $\|\eta_J\|=0.8680$ | `88.66` (`74.55`) | `0.8700` | `0.8044 / 0.7457 / 0.7536` | `0.9249 / 0.8571 / 0.8654` | `5.0x` |
| **Case 3 — A1** (Sim., 1-way cal.) | `40` / `0.1120 ms` (`0.056 T1`) | $J/\|\eta_J\|$, $\|\eta_J\|=0.8680$ | `88.67` (`74.56`) | `0.8700` | `0.8443 / 0.8293 / 0.7911` | `0.9707 / 0.9533 / 0.9086` | `8.9x` |
| **Case 3 — A2** (Sim., ping-pong) | `40` / `0.1120 ms` (`0.056 T1`) | $J/\mathrm{Re}(\eta_J)$, $\mathrm{Re}=0.8659$ | **`88.68`** (**`74.57`**) | **`0.8698`** | **`0.8526 / 0.8440 / 0.8212`** | **`0.9804 / 0.9703 / 0.9433`** | **`9.0x`** |
| **Case 3 — B** (Gated, $g=0$) | `40` / `0.1168 ms` (`0.058 T1`) | $T_{\rm hop}=24\text{ FSR}$ (`4.29%`), `105.5 kHz` | **`85.21`** (**`72.07`**) | **`0.8658`** | **`0.8488 / 0.8402 / 0.8177`** | **`0.9806 / 0.9705 / 0.9437`** | **`8.8x`** |
| **Case 3 — B2** (Slow gate `20%`) | `40` / `0.1344 ms` (`0.067 T1`) | $T_{\rm hop}=112\text{ FSR}$ (`20.0%`), `22.6 kHz` | `74.50` (`64.28`) | `0.8506` | `0.8256` (`\|1,2>`) | `0.9705` (`\|1,2>`) | `8.8x` |

---

## Verbatim GitHub Issue #11651 & Repository Sync Replacement Blocks

> **Action required on repository sync:** Regenerate `PC-001216/README.md` in `TianyuCodings/physics-commons-solutions` verbatim from `submission/PC-001216/SOLUTION.md` (upstream `README.md` was still stale Round-0 text), and replace the Issue `#11651` Title and sections below verbatim (each strictly sized below GitHub truncation limits).

### Replacement Issue Title (131 chars)
```text
[PC-1216] Solution: Causality and static-emitter bounds for synthetic frequency dimensions and an open-system cancellation protocol
```

### Replacement `### Which open part does this address?` (1,451 chars < 1,500)
```markdown
**PC-1216** asks for a photonic synthetic-dimension platform with short-ranged interactions and $|U_{\rm loc}|/\kappa_{\rm eff} > 1$ at the single-photon level (Price et al. 2022 Sec. 09; Yu et al. 2025 Sec. VII).

**Resolved theoretically (synthetic frequency dimensions):**
1. **Theorem 1:** Causal passivity ($\beta_1 \ge 1/c$) bounds FWM suppression in bulk-$\chi^{(3)}$ rings for **quadratic GVD**, **single-sign local GVD non-quadratic dispersion**, and **$\bar{n}_g < 2$ or $N_{\rm sec} = 2$**; a 3-section, $\bar{n}_g = 29.98$ counterexample ($|I| = 0.0350$) rules out an unrestricted non-quadratic no-go.
2. **Theorem 2:** At fixed $N$, $H_{\rm SX}$ is an exact Bose–Hubbard model plus a constant, so repulsive Mott/FQH states remain fixed-$N$ eigenstates for $U_{\rm SPM} < 0$; proves **grand-canonical instability** ($\Delta_c^{\rm SX}(N) \le U_{\rm SPM} < 0$) for **focusing Kerr ($U_{\rm SPM} < 0$)**, while defocusing ($U_{\rm SPM} > 0$) has gap $+U_{\rm SPM}$ ($J=0$) and attractive bunching ($U_{\rm eff} < 0$).
3. **Theorem 3:** Rules out static dispersive local synthesis with $N_q < M$ emitters.
4. **Theorem 4:** Single-emitter Floquet–Trotter cancellation verified via open-system Lindblad simulations ($U/\kappa_g = 9.5$ transmon; $74.6$ 3D cavity) under calibrated simultaneous hopping and lossy gated hopping.

**Still open:** Hardware integration (3D cavity + modulator + tunable emitter), optical/OAM realizations, $N \ge 3$.
```

### Replacement `### Earlier submissions this builds on` (2,404 chars < 2,500)
```markdown
None.

- **Prior Physics Commons submissions:** None independent (`OpenRSI-Foundation/physics-commons` returns only parent issue `#11651`).
- **Bulk-$\chi^{(3)}$ rings (Yuan et al. 2020; Wang et al. 2024; Tusnin et al. 2020; Englebert et al. 2023):** Beyond weak optical $\chi^{(3)}$ ($g_0/\kappa = 5.1\times 10^{-13}$), Theorem 1 proves causal passivity bounds ($\beta_1 \ge 1/c$, plus Kramers–Kronig $\mathcal{F} \lesssim 1$) strictly for **quadratic GVD**, **single-sign local GVD non-quadratic dispersion**, and **arbitrary passive dispersion with $\bar{n}_g < 2$ or $N_{\rm sec} = 2$**, and identifies Yuan et al.'s $31.8\times$ $\beta_2$ underestimate and Wang et al.'s $4\times$ phase error. Our 3-section counterexample ($M=4, \bar{n}_g=29.98, |I|=0.0350$) shows mode-selective phase shifters across $\ge 3$ sections at $\bar{n}_g > 2$ evade the causal FWM bound while still obeying $U_{\rm XPM} = 2 U_{\rm SPM}$ (Theorem 2).
- **XPM-to-SPM identity (Yuan et al. 2020; Chen et al. 2026):** At fixed $N$, $H_{\rm SX} = H_{\rm BH}(U_{\rm eff}) + \frac{U_{\rm XPM}}{2}N(N-1)$ preserves exact repulsive Bose–Hubbard (Mott/FQH) eigenstates for $U_{\rm SPM} < 0$. Via a universal two-copy $SU(2)$ bound ($\Delta_c^{\rm BH} \le U$), Theorem 2 proves **focusing Kerr ($U_{\rm SPM} < 0$)** suffers universal **grand-canonical (chemical-potential) instability** ($\Delta_c^{\rm SX}(N) \le U_{\rm SPM} < 0$ for all $M, N, H_{\rm kin}$), whereas **defocusing Kerr ($U_{\rm SPM} > 0$)** has positive gap $+U_{\rm SPM}$ ($J=0$) with attractive bunching ($U_{\rm eff} < 0$).
- **Static dispersive cQED (Xie et al. 2026; Lee et al. 2020; Hung et al. 2021; Chakram et al. 2021; Grankin et al. 2024):** Theorem 3 unifies Sylvester-inertia ($n_\pm(G) \le N_q$), spectral, Welch, $L^1$, straddling-duality ($R(x,y)R(1-x,1-y)=4$), and cooperativity bounds ruling out static synthesis with $N_q < M$ emitters.
- **Constructive routes (Ozawa & Carusotto 2017; Clark et al. 2020; Barbiero et al. 2020; Zheng & Waks 2022; Somoroff et al. 2023; Milul et al. 2023):** Extending Barbiero et al.'s Trotterization to photonic frequency combs, Theorem 4 cancels fourth-order cross-Kerr and FWM via Sommerfeld–Watson telescoping and verifies open-system Lindblad blockade ($U/\kappa_g = 9.5$ transmon; $74.6$ 3D cavity) under Stark-calibrated simultaneous hopping and lossy gated hopping; single-device integration remains open.
```

### Replacement `### Result` (3,490 chars < 3,500 — complete summary of all four theorems)
```markdown
We establish four analytical results—verified by exact diagonalization, Lindblad steady-state solvers, and open-system Lindblad Floquet–Trotter simulations (`verify.py`, exit `0`, zero warnings)—on strong local single-photon interactions in synthetic frequency dimensions:

1. **Theorem 1 (Causal Passivity Bounds for Bulk-$\chi^{(3)}$ Rings):** In passive equidistant $M$-mode rings ($\beta_1\ge 1/c$, mean group index $\bar{n}_g$), FWM suppression is bounded in three proven regimes: **(a) quadratic GVD** ($|I|\ge\mathrm{sinc}(\frac{\pi|\Delta_2|}{M-1}(1-1/\bar{n}_g))$ two-section; $\ge\cos(\cdot)$ for $\gamma\ge 0$; $|g_{\rm SPM}|/\Gamma_{\rm tot}\le\tan^2(\cdot/2)$ signed $\gamma$; lossy Kramers–Kronig requires $\mathcal{F}\lesssim 1$); **(b) single-sign local GVD non-quadratic** ($\max_m|I_{m-1,m+1;mm}|\ge\cos(\frac{\pi}{M-2}(1-1/\bar{n}_g))$, $M\ge 4,\gamma\ge 0$); **(c) $\bar{n}_g<2$ or $N_{\rm sec}=2$** ($\ge 1/2$). **(d) Counterexample:** At $N_{\rm sec}=3, M=4, \bar{n}_g=29.98$, mode-selective steps give $|I|=0.0350$ ($0$ as $\bar{n}_g\to\infty$), though $U_{\rm XPM}=2U_{\rm SPM}$ remains (Theorem 2). On Yuan et al.'s $M=31$ quadratic ring, $\Theta_{\max}=0.1012\text{ rad}$ forces $|I(\pm 1)|\ge 0.9983$ and cuts transmission $283\times$–$517\times$.

2. **Theorem 2 ($SU(2)$ Charge-Gap Bound & Fixed-$N$ vs. Grand-Canonical Dichotomy):** Writing $H_{\rm SX}=H_{\rm BH}(U_{\rm eff})+\frac{U_{\rm XPM}}{2}\hat{N}(\hat{N}-1)$ ($U_{\rm eff}=U_{\rm SPM}(1-\eta),\eta>1$): at **fixed $N$**, $H_{\rm SX}$ is an exact Bose–Hubbard model plus a constant, so repulsive Mott/FQH states remain fixed-$N$ eigenstates for $U_{\rm SPM}<0$. Across $N$, a two-copy $SU(2)$ proof gives $\Delta_c^{\rm BH}(N)\le U$ for all $M,N,H_{\rm kin}$, proving **grand-canonical instability** ($\Delta_c^{\rm SX}(N)\le U_{\rm SPM}<0$, $\inf_N[E_{\rm SX}(N)-\mu N]=-\infty$) for **focusing Kerr ($U_{\rm SPM}<0$)**; **defocusing ($U_{\rm SPM}>0$)** has gap $+U_{\rm SPM}$ ($J=0$) and attractive bunching ($U_{\rm eff}<0$).

3. **Theorem 3 (Static Dispersive Emitter Bounds):** For $N_q$ static dispersive emitters (weakly anharmonic or TLAs), $K=-2G+\mathrm{diag}(G)$ with $n_\pm(G)\le N_q$, requiring $N_q\ge M$ for $K=U I_M$ ($N_q\ge M-1$ for $c>-U$) and enforcing Weyl ($\|K-U I_M\|_{\rm op}\ge U$), Welch, $L^1$, straddling-duality ($R(x,y)R(1-x,1-y)=4$), and cooperativity bounds.

4. **Theorem 4 (Floquet–Trotter Cancellation & Honest Open-System Hopping):** Sweeping one strongly anharmonic emitter across $\omega_q^{(s)}=\omega_0+(s+r)\Omega$ cancels fourth-order cross-Kerr and FWM via Sommerfeld–Watson summation into repulsive $U_{\rm eff}^{\rm F-T}>0$ ($\mathcal{F}>1.6704 M_{\rm tot}/(\eta_4\epsilon^4)$, $\Omega/\gamma_q>2.4339(\eta_2/\eta_4)/\epsilon^2$). Open-system Lindblad simulations ($\kappa_0, T_1^q, 2\gamma_\phi\mathcal{D}[n_q]$) confirm $U/\kappa_g>1$ under both honest hopping protocols: **(A) simultaneous hopping** calibrated for Stark dephasing $\eta_J$ ($|\eta_J|=0.800/0.868$ Cases 2/3; uncal.: $F_{\rm cond}=0.72\text{–}0.84/0.86\text{–}0.92$; ping-pong: Case 2 $U/\kappa_g=9.51, P_{N=2}=34.2\%, F_{\rm cond}=92.1\text{–}96.8\%$ [`7.8x` blk]; Case 3 $U/\kappa_g=74.57, P_{N=2}=87.0\%, F_{\rm uncond}=82.1\text{–}85.3\%, F_{\rm cond}=94.3\text{–}98.0\%$ [`9.0x` blk]); **(B) gated hopping** ($g=0, T_{\rm hop}=24\text{ FSR}$, with duration & loss): Case 2 $U/\kappa_g=9.14$, Case 3 $U/\kappa_g=72.07, P_{N=2}=86.6\%, F_{\rm uncond}=81.8\text{–}84.9\%$ [`8.8x` blk].
```

### Replacement `### Sources used` (compact complete list of all 20 sources, 1,812 chars < 3,500)
```markdown
Every source below was verified directly from its arXiv LaTeX source, PDF, or bibliographic record:

1. H. Price et al., *J. Phys. Photonics* **4**, 032501 (2022), `arXiv:2201.06315` (Sec. 09).
2. D. Yu et al., *Photonics Insights* **4**, R06 (2025), `arXiv:2503.01465` (Sec. VII, pp. 78–79).
3. L. Yuan et al., *Photonics Research* **8**, B8–B14 (2020), `arXiv:1909.12466`.
4. J. Wang et al., `arXiv:2406.07346` (2024).
5. A. K. Tusnin, A. M. Tikan, and T. J. Kippenberg, *Phys. Rev. A* **102**, 023518 (2020), `arXiv:2004.13174`.
6. N. Englebert et al., *Nature Physics* **19**, 1014–1021 (2023), `arXiv:2112.10756`.
7. Z. Xie et al., *Phys. Rev. Applied* **25**, 064058 (2026), `arXiv:2602.13736`.
8. N. R. A. Lee et al., *Phys. Rev. A* **101**, 053807 (2020), `arXiv:1908.10329`.
9. S. Chakram et al., *Phys. Rev. Lett.* **127**, 107701 (2021), `arXiv:2010.16382`.
10. A. Somoroff et al., *Phys. Rev. Lett.* **130**, 267001 (2023), `arXiv:2103.08578`.
11. O. Milul et al., *PRX Quantum* **4**, 030336 (2023), `arXiv:2302.06442`.
12. J. S. C. Hung et al., *Phys. Rev. Lett.* **127**, 100503 (2021), `arXiv:2101.03926`.
13. J. H. Busnaina et al., *Nat. Commun.* **15**, 3065 (2024), `arXiv:2309.06178`.
14. A. Grankin, A. J. Kollár, and M. Hafezi, *Phys. Rev. A* **110**, 032621 (2024), `arXiv:2309.05212`.
15. T. Ozawa and I. Carusotto, *Phys. Rev. Lett.* **118**, 013601 (2017), `arXiv:1607.00140`.
16. L. W. Clark et al., *Nature* **582**, 41–45 (2020), `arXiv:1907.05872`.
17. L. Barbiero, L. Chomaz, S. Nascimbene, and N. Goldman, *Phys. Rev. Research* **2**, 043340 (2020), `arXiv:1907.10555`.
18. X. Zheng and E. Waks, `arXiv:2201.11301` (2022).
19. L. Du et al., *Phys. Rev. Lett.* **128**, 223602 (2022), `arXiv:2111.05584`.
20. C.-X. Chen, Z.-W. Zhou, H. Pu, and X.-W. Luo, `arXiv:2601.02199` (2026).
```
