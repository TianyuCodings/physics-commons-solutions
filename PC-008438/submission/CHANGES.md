# Changes Addressing Reviewer Requests on Issue #13081 (PC-008438)

This revision thoroughly addresses all three reviewer points from GitHub issue `#13081`, plus primary-source citation and propagator-convergence hardenings discovered during adversarial audit. All revised numbers are reproduced from scratch by `verify.py` (which runs cleanly from `/tmp` with `python3 -W error` in under 3.5 minutes, stdlib + `numpy` + `scipy` only).

---

## Reviewer Request 1 — Armchair Ordinary-Boundary Comparison (`U_edge` Sweep)

> *1. Please redo the armchair ordinary-boundary comparison (Result item 2 of SOLUTION.md) with trivial ribbons whose boundary band lies well inside the bulk gap, or withdraw the claim: at U_edge = 1.40 eV the minimum direct gap is about 0.668 eV against a 0.678 eV bulk gap, while with U_edge = 2.0 eV (N_x = 12, E0 = 0.018 V/A, 14 k points) the trivial ribbon gives about 6 times more fifth-harmonic intensity than the topological one.*

### Actions Taken & Exact Before/After Results
1. **Withdrew the unsupported claim**: Removed the previous claim (Result item 2 and Comparison) that armchair topological edge HHG stands cleanly above ordinary boundary states by sub-gap intensity alone. We now state plainly that **sub-gap harmonic intensity alone cannot distinguish topological helical edges from ordinary deep-in-gap Tamm/Shockley boundary bands on either ZZ or AC terminations**.
2. **Verified band structure across $U_{\rm edge}$ (`verify.py` Section 1C)**:
   - Confirmed the reviewer's finding: at $N_x = 12$, $U_{\rm edge} = 1.40\text{ eV}$ yields $E_g^{\rm dir} = 0.668\text{ eV}$ ($E_g^{\rm ind} = 0.616\text{ eV}$), barely $10\text{ meV}$ below the $0.678\text{ eV}$ bulk gap.
   - Swept $U_{\rm edge} \in \{0.0, 1.40, 1.80, 2.00, 2.20, 2.40\}\text{ eV}$ on both $N_x = 12$ and $N_x = 16$: for $U_{\rm edge} = 1.80\text{–}2.40\text{ eV}$, a genuine ordinary boundary band ($53\text{–}59\%$ outermost-dimer weight) sits deep inside the $0.678\text{ eV}$ bulk gap:
     - $N_x = 12$: $E_g^{\rm dir} = 0.502, 0.414, 0.327, 0.247\text{ eV}$ ($E_g^{\rm ind} = 0.407, 0.300, 0.196, 0.098\text{ eV}$).
     - $N_x = 16$: $E_g^{\rm dir} = 0.396, 0.305, 0.222, 0.154\text{ eV}$ ($E_g^{\rm ind} = 0.281, 0.165, 0.055, -0.043\text{ eV}$).
3. **Reproduced reviewer's exact `U_edge = 2.0 eV` result and ran full identical-grid $U_{\rm edge}$ HHG sweeps (`verify.py` Sections 4B, 4C, 4E)**:
   - **Before** (previous submission, $N_x = 12$, $E_0 = 0.018\text{ V/\AA}$, $U_{\rm edge} = 1.40\text{ eV}$, mismatched grids `nk=14` TI vs. `nk=12` Triv): `AC_TI / Triv(U=1.4) = 377.1x (HO3), 17.7x (HO5)`.
   - **After — $N_x = 12$, $E_0 = 0.018\text{ V/\AA}$ (identical $N_k = 14$ and $N_k = 56$ grids)**:
     - $U = 1.40\text{ eV}$: `TI/Tr = 230x (HO3), 41x (HO5)` at $N_k = 14$; `130x (HO3), 13x (HO5)` at $N_k = 56$.
     - $U = 1.80\text{ eV}$: `TI/Tr = 21x (HO3), 0.29x (HO5)` at $N_k = 14$; `24x (HO3), 0.21x (HO5)` at $N_k = 56$ (trivial $4.8\times$ stronger at HO5).
     - $U = 2.00\text{ eV}$: `TI/Tr = 3.5x (HO3), 0.16x (HO5)` at $N_k = 14$ (**trivial gives $6.13\times$ more HO5**, reproducing the reviewer's $\sim 6\times$ figure); `11x (HO3), 0.45x (HO5)` at $N_k = 56$ (trivial $2.2\times$ stronger at HO5).
     - $U = 2.20\text{ eV}$: `TI/Tr = 0.81x (HO3), 0.69x (HO5), 0.49x (sub)` at $N_k = 56$ (trivial stronger on both HO3 and HO5).
     - $U = 2.40\text{ eV}$: `TI/Tr = 0.99x (HO3), 0.0077x (HO5), 0.071x (sub)` at $N_k = 56$ (trivial $130\times$ stronger on HO5).
   - **After — Isolated-edge $N_x = 16$ (identical $N_k = 56$ and $N_k = 112$ grids)**:
     - At $E_0 = 0.018\text{ V/\AA}$ ($N_k = 56$): $U = 1.40\text{ eV}$ already gives `TI/Tr(HO5) = 0.84x`; $U = 2.00\text{ eV}$ gives `TI/Tr = 1.5x (HO3), 0.16x (HO5)` (`1.48x / 0.20x` at $N_k = 112$, trivial $5.0\times$ stronger on HO5); $U = 2.20\text{ eV}$ gives `TI/Tr = 0.67x (HO3), 0.039x (HO5)` (trivial $25.5\times$ stronger on HO5).
     - At $E_0 = 0.012\text{ V/\AA}$ ($N_k = 56$): $U = 2.00\text{ eV}$ gives `TI/Tr = 0.49x (HO3), 0.01x (HO5)` (trivial $2.0\times$ stronger on HO3 and $\sim 100\times$ stronger on HO5).
     - Under strong dephasing ($T_2 = 15\text{ fs}$, $E_0 = 0.015\text{ V/\AA}$, $N_k = 56$, exact every-step instantaneous-eigenbasis TDDM): $U = 2.00\text{ eV}$ gives `TI/Tr = 1.10x (HO3), 0.21x (HO5)` (trivial $4.8\times$ stronger on HO5).
4. **Extended audit to closed AC $m = 3$ flakes and identified disorder discrimination (`verify.py` Section 5)**:
   - Replaced the shallow $U_{\rm edge} = 1.40\text{ eV}$ ($\Delta E_{\rm HL} = 0.602\text{ eV}$) closed-flake control with deep-in-gap controls $U_{\rm edge} = 1.80\text{ eV}$ ($\Delta E_{\rm HL} = 0.361\text{ eV}$) and $2.00\text{ eV}$ ($\Delta E_{\rm HL} = 0.235\text{ eV}$). Clean trivial sub-gap yields exceed `AC_TI` by $2.2\times$ (`TI/Triv = 0.45x`) and $6.6\times$ (`0.15x`), and still exhibit large clean spin-channel Stokes parameters ($S_3^\uparrow = +0.963, +0.517$).
   - Running identical mild Anderson disorder ensembles ($W = 0.20, 0.50\text{ eV}$, upgraded to uniform $N_{\rm ens} = 10$ across all five closed-flake configurations: `AC_TI`, `AC_Triv1.8`, `AC_Triv2.0`, `ZZ_TI`, `ZZ_Triv1.4`) reveals a statistically robust physical discriminator across both terminations: `AC_TI` ($B_s = +1$) keeps $\Delta E_{\rm HL}$ locked within $-1.3\%$ ($\pm 0.0015\text{ eV}$), peak at $3.03 \pm 0.09\omega_0$, and depolarization $I_x/I_y = 0.0064\text{–}0.0423$ (`max 0.0163 / 0.1102`), whereas `AC_Triv(U=2.0)` ($B_s = 0$) suffers a $-37\%$ gap collapse ($\pm 0.0316\text{ eV}$, $21.2\times$ larger scatter), erratic peak drift ($4.80 \pm 1.18\omega_0$), and **$58.1\times$ ($W = 0.20$) / $14.1\times$ ($W = 0.50$) larger depolarization** ($I_x/I_y = 0.3726, 0.5965$; `min 0.0854 / 0.1512`, zero overlap across $10\text{ vs. }10$ realizations, exact Mann–Whitney $U = 0, p = 9.13\times 10^{-5}$ at both disorder strengths); `AC_Triv(U=1.8)` ($N_{\rm ens}=10$) similarly gives $20.6\times$ ($U = 0, p = 9.13\times 10^{-5}$) / $12.0\times$ ($U = 3, p = 2.20\times 10^{-4}$), and `ZZ_Triv(U=1.4)` ($N_{\rm ens}=10$) gives $15.7\times$ ($U = 2, p = 1.65\times 10^{-4}$) / $4.2\times$ ($U = 7, p = 6.57\times 10^{-4}$) larger depolarization than `ZZ_TI`.

---

## Reviewer Request 2 — $k$-Point Convergence and Identical Grids for Edge & Control Runs

> *2. Please show k-point convergence for the ribbon yields and crossover widths W_c, using the same grid for edge and control runs: going from 14 to 28 k points changes the topological armchair third and fifth harmonics at E0 = 0.018 V/A by roughly 35 to 40 percent.*

### Actions Taken & Exact Before/After Results
1. **Eliminated all mismatched $k$-grids**: In the previous `verify.py`, TI ribbons used `nk=14`, clean trivial controls used `nk=8`, `AC Triv(U=1.4)` used `nk=12`, width scaling used `nk=14, 12, 8` against a `dt=0.45 fs` bulk run, and dephasing used `nk=12` against `24x24` bulk. Every edge-vs.-control and width/dephasing comparison in the revised `verify.py` now uses the **exact same uniform $k$-grid** and identical time step (`dt = 0.50 fs`) for all compared runs, implemented with nested subgrid evaluation so every run reports exact convergence from coarse to fine grids.
2. **Reproduced and diagnosed the $N_x = 12$ ($14 \to 28$) sensitivity (`verify.py` Section 4B)**:
   - Explicit nested $k$-convergence at $N_x = 12$, $E_0 = 0.018\text{ V/\AA}$ across $N_k = 14, 28, 42, 56, 84, 112, 168, 336$:
     - $N_k = 14 \to 28$: HO3 changes by **$-35.3\%$** ($4.163\times 10^{-5} \to 2.695\times 10^{-5}$) and HO5 by **$-37.3\%$** ($1.141\times 10^{-5} \to 7.161\times 10^{-6}$), exactly reproducing the reviewer's $35\text{–}40\%$ figure.
     - Physical diagnosis: at $N_x = 12$ ($W = 3.21\text{ nm}$), the inter-edge hybridization gap $\Delta_{\rm hyb}(0) = 93.9\text{ meV}$ (minimum direct gap $87.8\text{ meV}$) hits a direct **one-photon resonance** with $\hbar\omega_0 = 100\text{ meV}$ over $|k_y| \approx 0.004\text{–}0.014\ \text{\AA}^{-1}$, requiring $\Delta k \ll 0.01\ \text{\AA}^{-1}$ to resolve at $T_2 = \infty$; going from $N_k = 168 \to 336$ converges HO3 to $5.0\%$ ($3.020 \to 3.177\times 10^{-5}$) and HO5 to $5.9\%$ ($4.659 \to 4.950\times 10^{-6}$).
3. **Moved headline field/dephasing comparisons to isolated-edge $N_x = 16$ ($W = 4.28\text{ nm}$, $\Delta_{\rm hyb} = 35.6\text{ meV}$) with full $k$-convergence tables (`verify.py` Sections 4A, 4C–4E)**:
   - **2D bulk** upgraded from $36\times 36$ (and $24\times 24$ for $T_2$) to exact mirror-folded $72\times 72$ (nested $24, 36, 72$) for field sweeps and $48\times 48$ (nested $24, 48$) for $T_2$ sweeps.
   - **Ribbons ($E_0 = 0.018\text{ V/\AA}$, identical $N_k = 14, 28, 56, 112$ grids)**:
     - $W_c^{\rm AC}(\text{HO3})$: $52.0 \to 48.3 \to 46.5 \to 46.0\text{ nm}$ (**$1.1\%$** change $56 \to 112$; $2.0\%$ on $I_A$).
     - $W_c^{\rm ZZ}(\text{HO3})$: $5.1 \to 4.2 \to 4.1 \to 4.0\text{ nm}$ (**$1.7\%$** change $56 \to 112$; $3.4\%$ on $I_A$).
     - $I_L(\text{AC16})/I_L(\text{ZZ8})$: $116.5\times \to 145.9\times \to 143.1\times \to 145.2\times$ (**$1.5\%$** change $56 \to 112$).
   - **Before vs. After headline $W_c$ values**:
     - $W_c^{\rm AC}(\text{HO3})$ at $E_0 = 0.012 / 0.018 / 0.025\text{ V/\AA}$: was `61.9 / 47.9 / 14.4 nm` ($N_x=12$, `nk=14`, $36\times 36$ bulk) $\to$ now **`53.2 / 46.0 / 23.3 nm`** ($N_x=16$, `nk=56/112/56`, $72\times 72$ bulk), matching $N_x = 24$ ($50.6\text{ nm}$ at $E_0 = 0.012$, `nk=56`).
     - $W_c^{\rm ZZ}(\text{HO3})$ at $E_0 = 0.012 / 0.018 / 0.025\text{ V/\AA}$: was `4.0 / 4.4 / 3.3 nm` $\to$ now **`3.6 / 4.0 / 2.4 nm`**.
     - Dephasing $T_2 = \infty / 60\text{ fs} / 15\text{ fs}$ ($E_0 = 0.015\text{ V/\AA}$, every-step instantaneous-eigenbasis TDDM for both 2D bulk and 1D ribbons): $W_c^{\rm AC}(\text{HO3})$ was `43.5 / 27.0 / 17.3 nm` ($N_x=12$, `nk=12`, $24\times 24$ bulk) $\to$ now **`72.4 / 46.7 / 17.1 nm`** ($N_x=16$, `nk=56`, $48\times 48$ bulk; `nk=28 -> 56` change at $T_2=15\text{ fs}$ is $2.3\%$), and $W_c^{\rm AC}(\text{HO5})$ was `62.7 / 38.3 / 17.7 nm` (inflated by the $N_x=12$ hybridization resonance) $\to$ now **`7.6 / 9.8 / 8.6 nm`** in the isolated-edge regime.

---

## Reviewer Request 3 — Haldane Trivial Control Minimum-Gap Matching

> *3. Please correct the Haldane trivial control (Section 1, M = 0.1459 a.u., t2 = 0): its gap is about 0.29 a.u. while the topological model's minimum gap is 0.2010 a.u., so either match the minimum gaps and rerun the contrast figures or stop calling it gap-matched.*

### Actions Taken & Exact Before/After Results
1. **Exact 2D BZ minimum gap audit (`verify.py` Section 1A & Section 2)**:
   - For the Haldane TI parameters ($t_1 = -0.1$, $t_2 = 0.03$, $M = 0.01$), the $K$-point gap is $0.291769\text{ a.u.}$, the $M$-point gap is $2\sqrt{t_1^2 + M^2} = 0.200998\text{ a.u.}$, and direct 2D BZ minimization shows the exact global minimum gap is $E_g^{\rm min} = 0.199467\text{ a.u.}$ (slightly displaced from $M$ where $d_z = M + t_2 g_2(\mathbf{k}) = 0$).
   - Replaced the erroneous previous trivial control $M = 0.1459\text{ a.u.}$ ($t_2 = 0$, minimum gap $2M = 0.2918\text{ a.u.}$, matching $K$ rather than the minimum gap) with the **exact global-minimum-gap-matched trivial control** $M_{\rm triv} = E_g^{\rm min}/2 = 0.099733\text{ a.u.}$ ($2M_{\rm triv} = 0.199467\text{ a.u.}$, $B = 0$, verified directly on an exact-$K/M$ $12\times 12$ torus and on closed flakes: $\Delta E_{\rm HL} = 0.19999\text{ a.u.}$ on ZZ $N = 7$ and $0.20389\text{ a.u.}$ on AC $m = 4$). Also computed the $M$-point-matched control $M_{\rm triv}^{(M)} = 0.100499\text{ a.u.}$ ($2M = 0.200998\text{ a.u.}$) for completeness (all contrasts agree within $4\%$).
2. **Recomputed Haldane contrast figures (`verify.py` Section 3)**:

| Haldane Flake Contrast | Before ($M = 0.1459$, $E_g = 0.2918$) | After — Global min-gap ($M = 0.099733$, $E_g = 0.1995$) | After — $M$-point gap ($M = 0.100499$, $E_g = 0.2010$) |
|---|---:|---:|---:|
| ZZ $N=7$ clean sub-gap $[1.5, 15.5]\omega_0$ | $4.56 \times 10^5\times$ | **$4.49 \times 10^4\times$** | $4.66 \times 10^4\times$ |
| ZZ $N=7$ clean mid-gap $[5.5, 14.0]\omega_0$ | $1.12 \times 10^8\times$ | **$1.80 \times 10^7\times$** | $1.85 \times 10^7\times$ |
| AC $m=4$ clean sub-gap $[1.5, 15.5]\omega_0$ | $3.20 \times 10^6\times$ | **$3.40 \times 10^5\times$** | $3.52 \times 10^5\times$ |
| ZZ $N=7$ disorder $W=0.10$ ensemble / Triv | $6.56 \times 10^5\times$ | **$6.46 \times 10^4\times$** | $6.70 \times 10^4\times$ |
| ZZ $N=7$ disorder $W=0.30$ ensemble / Triv | $5.46 \times 10^7\times$ | **$5.37 \times 10^6\times$** | $5.57 \times 10^6\times$ |

---

## Additional Quality & Citation Corrections
- **Added explicit `# Title`** to `SOLUTION.md` accurately reflecting the revised scope (including ordinary-boundary confounders and disorder stability).
- **Fixed citation author names** verified directly against Crossref/arXiv primary records:
  - Riaz et al. (J. Phys.: Condens. Matter **38**, 373002, 2026): corrected initials from `S. Riaz, Y. Deng, W. Xiang, R. Zu, and Z. Li` to `M. S. Riaz, H. Deng, X. Xiang, X. Zu, and S. Li`.
  - Jürß & Bauer (PRA 2020, EPJ D 2021, EPJ ST 2021, PRB 2022): corrected first author initial from `C. Jürß` to `H. Jürß` (Hannah Jürß), and added verified DOIs across all 13 references.
- **Propagator & time-step hardening (second-pass adversarial audit)**:
  - Replaced 2nd-order Crank–Nicolson + `deph_stride = 10` in the finite-$T_2$ 1D ribbon TDDM with identical every-step instantaneous-eigenbasis unitary evolution + off-diagonal dephasing (matching the 2D bulk TDDM propagator identically), eliminating a $-40.3\%$ ($T_2 = 60\text{ fs}$) / $-21.3\%$ ($T_2 = 15\text{ fs}$) Crank–Nicolson band-phase-warping error on HO5 while running faster (`114.6 s` vs. `130.4 s` for Section 4).
  - Tightened Haldane flake time step from $\Delta t = 5.0$ to $2.0\text{ a.u.}$, removing a $\sim 20\%$ $O(\Delta t^2)$ Strang-splitting + central-difference error on the weak trivial sub-gap tail (converged within $3.9\%$ of $\Delta t = 0.625\text{ a.u.}$).
  - Independently verified Bi/SiC $H(\mathbf{k})$ verbatim against Domínguez et al. (2018) Eqs. (184)–(223) (`2.22e-15`), closed-flake $C_6$ symmetry (`< 2e-14`), 2D bulk $72\times 72 \to 144\times 144$ and $\Delta t = 0.50 \to 0.25\text{ fs}$ stability, and Bi/SiC flake $\Delta t = 0.40 \to 0.15\text{ fs}$ stability (`2.4%`).
