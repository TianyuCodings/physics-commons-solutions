# Summary of Revisions for PC-000774 (Issue #11595)

This document lists each numbered reviewer request from `OpenRSI-Foundation/physics-commons` issue `#11595` and documents the theoretical, numerical, code, and attribution changes made in `SOLUTION.md` and `verify.py`, together with additional audit fixes identified during revision.

---

## Reviewer Request 1 — Credit Eq. (1.12) to Del Sarto et al. (2016) & Delineate Novelty of Theorem 1

> **Reviewer request:** *"1. Please credit the general-p collisionless law (Eq. 1.12) to Del Sarto et al. 2016 (arXiv:1511.00035, Sec. IV.2, Eqs. 18-19), where (epsilon_d*)^((2+p)/(6+12p)) (rho_tau*)^(1/3) with epsilon_d* = (d_e/L)^2 is the same expression, withdraw the statement that you generalize their result to arbitrary p, and restate which parts of Theorem 1 (for example the semi-collisional law 1.11) are new."*

### How Addressed
1. **Direct verification against `arXiv:1511.00035` (`ideal_tearing_arXiv.tex` & PDF):**
   - Inspected Del Sarto, Pucci, Tenerani & Velli (2016, *J. Geophys. Res. Space Physics* **121**, 1857–1873, `arXiv:1511.00035`), Sec. IV.2 (Sec. IV.B in the arXiv manuscript), Eqs. (18)–(19) and Sec. V.A directly.
   - Confirmed algebraically (and added `Check 1.4` in `verify.py`, passing to `<1e-15` for $p \in \{0.5, 1, 1.5, 2, 3\}$) that Del Sarto et al.'s Eq. (19),
     $$\frac{a}{L} \sim (\varepsilon_d^*)^{\frac{2+p}{6+12p}} (\rho_\tau^*)^{1/3}, \qquad \varepsilon_d^* = \left(\frac{d_e}{L}\right)^2, \quad \rho_\tau^* = \frac{\rho_\tau}{L},$$
     is **algebraically identical** to Eq. (1.12) $(\rho_\tau/L)^{1/3}(d_e/L)^{(p+2)/[3(2p+1)]}$, including the $p$-independent exponent $1/3$ on $\rho_\tau/L$ in the collisionless limit.
   - Confirmed that Del Sarto et al. (2016, Sec. V.A) also already noted that the collisionless-vs-resistive ideal-tearing crossover $\varepsilon_S^*/\varepsilon_d^* \ll 1$ gives $S_L \gg (L/d_e)^2$ independently of $p$.
2. **Withdrawn / corrected claims in `SOLUTION.md`:**
   - Removed the erroneous phrase `"(generalizing Del Sarto et al. 2016 to arbitrary p)"` from Eq. (1.12) and everywhere else.
   - Explicitly credited Eq. (1.12) to **Del Sarto et al. (2016, Sec. IV.2, Eqs. 18–19)**, the SC $\leftrightarrow$ CL crossover $S_L = (L/d_e)^2$ to **Del Sarto et al. (2016, Sec. V.A)**, $(a/L)_c^{\rm RMHD}(p)$ to **Pucci & Velli (2014) / Pucci et al. (2018)**, and the underlying 2nd-order Fourier layer ODE Eq. (1.5) and 8 asymptotic branches to **Pegoraro & Schep (1986) / Porcelli (1991) / Del Sarto et al. (2016) / Bhat & Loureiro (2018)**.
3. **Explicit novelty delineation in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`:**
   - **Recovered from published work:** $(a/L)_c^{\rm RMHD}(p)$ (Pucci et al. 2018), general-$p$ collisionless FLR/KAW ideal tearing $(a/L)_c^{\rm CL}(p)$ Eq. (1.12) (Del Sarto et al. 2016, Eqs. 18–19), and $S_L^{\rm SC\leftrightarrow CL} = (L/d_e)^2$ (Del Sarto et al. 2016, Sec. V.A).
   - **Genuinely new in Theorem 1:**
     - **General-$p$ semi-collisional KAW ideal-tearing onset law Eq. (1.11):** $(a/L)_c^{\rm SC}(p) = C_{\rm SC}(p)(\rho_\tau/L)^{1/3} S_L^{-(p+2)/[6(2p+1)]}$ (not derived in Del Sarto et al. 2016, who set $S^{-1}=0$, nor in Loureiro & Uzdensky 2016 / Bhat & Loureiro 2018, who studied static Sweet–Parker sheets $a/L=S_L^{-1/2}$ only, nor in Pucci et al. 2017, who studied antiparallel $B_g=0$ Hall tearing), proving that the $p$-independent $1/3$ exponent on $\rho_\tau/L$ persists across finite-$S_L$ semi-collisional tearing, with exact Harris ($p=1$) prefactor $C_{\rm SC}(1) = (2/\pi)^{1/3} = 0.860254$ (plateau $\gamma_{\max}\tau_L = (2/\pi)^{2/3} = 0.74004$ verified by full 4th-order spectral PDE to $<2.2\%$ over $S_L \in [10^9, 10^{13}]$) and $p=2$ scaling $(\rho_\tau/L)^{1/3} S_L^{-2/15}$ (verified over $S_L \in [10^{12}, 10^{16}]$).
     - **Profile-invariance of the RMHD $\leftrightarrow$ SC ideal-tearing boundary** $S_L^{\rm RMHD\leftrightarrow SC} = (L/\rho_\tau)^2$ and the general-$p$ direct-kinetic-collapse thresholds $a_c \le \rho_\tau$ ($L/\rho_\tau \le S_L^{(p+2)/[4(2p+1)]}$ in SC; $L/\rho_\tau \le (\rho_\tau/d_e)^{(p+2)/(3p)}$ in CL).
     - **Pole-removed, scale-free Riccati formulation Eq. (1.7)** unifying all 4 regimes and the hybrid SC+$d_e$ transition (`0.003%–0.226%` vs. 4th-order Chebyshev PDE in `Check 1.2`) and fixing the exact Harris ($p=1$) prefactor $C_{\rm CL}(1) = (2/\pi)^{1/3}$ ($\gamma_{\max}\tau_L \to 2/\pi = 0.63662$, verified in `Check 1.4` to `0.63450, 0.63594, 0.63638` for $d_e/L = 10^{-7}, 10^{-8}, 10^{-9}$) for Del Sarto et al.'s Eq. (1.12).

---

## Reviewer Request 2 — Theorem 4A: Non-Onset Term-Balance Diagnostic vs. Genuine Dynamical Broadening Suppression

> **Reviewer request:** *"2. Theorem 4A does not yet show a breakdown or onset threshold: verify.py Check 4.1 only finds where two terms are equal at the midplane, and with the same matrices (S_a = 1e4, Pr_m = 0.01) the growth rate is 0.006005 at xi = 0 and 0.006025 at your xi_crit, rising at larger xi. Please either demonstrate a change in growth or stability at the stated scalings, including the two-fluid ones, or restate 4A as a term-balance estimate that is not an onset criterion."*

### How Addressed
1. **Honest restatement of Part 4A-i as a non-onset local midplane term-balance diagnostic (with mathematical & numerical proof):**
   - Withdrew all claims that the frozen-Harris scale $\xi_{\rm crit}$ (renamed $\xi_{\rm bal}$) is an instability onset or stability-breakdown threshold.
   - Proved mathematically as a **direct corollary of the Fourier gauge equivalence Eq. (4.2)** *why* $\gamma(k, \xi)$ does not break down across $\xi_{\rm bal}$: the unitary chirp phase $e^{i\frac{\xi}{2k}q^2}$ eliminates $\xi$ identically from all inner-layer differential equations (inviscid, viscous, SC, and CL) while preserving the $q \to \infty$ decay boundary condition, and perturbs the outer matching zone ($q \sim O(1)$) only at $O(\xi/k) \ll 1$ when $\xi \sim \xi_{\rm bal} \ll k$.
   - Added **`Check 4.1a`** in `verify.py` directly reproducing the reviewer's eigenvalue computation on the frozen-Harris matrices:
     - $S_a = 10^4, \mathcal{A} = 1, \mathrm{Pr}_m = 0.01, k = 0.130$: $\gamma(\xi=0) = 0.006005$ (ratio `0.0000`) $\to$ $\gamma(\xi_{\rm bal} = 1.0810\times 10^{-3}) = 0.006025$ (`+0.32%`, ratio `1.0000`) $\to$ $\gamma(2\times 10^{-3}) = 0.006076$ (`+1.17%`) $\to$ $\gamma(5\times 10^{-3}) = 0.006270$ (`+4.40%`) — smooth monotonic increase driven by the non-equilibrium commutator of the unbalanced frozen Harris background, with zero stabilization.
     - $S_a = 10^6, \mathcal{A} = 1, \mathrm{Pr}_m = 0, k = 0.04111$ ($N=200$ half-domain): $\gamma(0) = 6.213271\times 10^{-4}$ vs. $\gamma(S_a^{-3/4} = 3.162\times 10^{-5}) = 6.214913\times 10^{-4}$ (`+0.026%`, ratio `0.91`) and $\gamma(2 S_a^{-3/4}) = 6.219820\times 10^{-4}$ (`+0.105%`, ratio `1.71`).
   - This directly reconciles with Kowal & Falceta-Gonçalves (2026, `arXiv:2610.00641`), who likewise showed that crossing midplane resistive dominance ($\Phi_\eta = 0$) does not stabilize the frozen-sheet temporal spectrum.
2. **Correction of two analytical/code errors uncovered in the midplane term-balance formulas (`Check 4.1b`):**
   - **Inviscid anisotropy exponent bug fixed ($\mathcal{A}^{-3/8}$, not $\mathcal{A}^{-1/4}$):** Exact rescaling of Eq. (4.1) ($\gamma = \mathcal{A}^{1/2}\tilde{\gamma}, \phi = \mathcal{A}^{1/2}\tilde{\phi} \implies \tilde{S}_a = \mathcal{A}^{1/2} S_a, \tilde{\mathrm{Pr}}_m = \mathrm{Pr}_m, \tilde{\xi} = \xi$) proves that the true inviscid fastest wavenumber is $k_{\max}^{\rm inv} \sim \mathcal{A}^{-1/8} S_a^{-1/4}$ (not $\mathcal{A}^{+1/4} S_a^{-1/4}$, which had been hardcoded in previous `verify.py` line 626 and produced a spurious $\mathcal{A}^{-1/4}$ scaling!). Optimizing $k_{\max}$ directly for each $\mathcal{A} \in \{0.25, 0.5, 1.0, 2.0\}$ at $S_a = 10^5, \mathrm{Pr}_m = 0$ verifies $k_{\max}\mathcal{A}^{1/8}S_a^{1/4} = 1.3207\text{--}1.3357$ and $\xi_{\rm bal}^{\rm inv}\mathcal{A}^{3/8}S_a^{3/4} = 1.1005, 1.1061, 1.1112, 1.1158$ (std $<1\%$). Likewise, asymptotic high-$\mathrm{Pr}_m$ checks at $S_a = 10^6, \mathrm{Pr}_m \in \{100, 1000, 10000\}$ update the viscous prefactor from `1.31` (at modest $\mathrm{Pr}_m = 20$) to `1.01` (`1.0497, 1.0272, 1.0067`).
   - **Two-fluid KAW midplane balance derived perturbatively & verified (`Check 4.1b`):** Replaced the previous unverified heuristic phase-scale estimates ($\xi_{\rm phase,in}^{\rm SC} \sim (\rho_\tau/a)^{1/3} S_a^{-2/3}$, $\xi_{\rm phase,\eta}^{\rm SC} \sim (\rho_\tau/a)^{-5/9} S_a^{-8/9}$, $\xi_{\rm phase}^{\rm CL} \sim (d_e/a)^2(\rho_\tau/a)$) with the **exact leading-order ($\xi \to 0$) Fourier integration-by-parts identity** derived from Eq. (1.5):
     $$\xi_{\rm bal}^{\rm KAW} = \frac{\gamma^2 d_{\rm eff}^2}{k\rho_\tau^2} = k\,\ell_{\rm sub}^2 \quad (\text{exact perturbative unit prefactor } 1.0000),$$
     yielding at $k_{\max}$: $\xi_{\rm bal}^{\rm SC} \sim (\rho_\tau/a)^{-13/9} S_a^{-10/9}$ and $\xi_{\rm bal}^{\rm CL} \sim (d_e/a)^{10/3}(\rho_\tau/a)^{-1/3}$. Directly verified against numerical Fourier integrals of Eq. (1.5) across 5 SC cases and 4 CL cases in `Check 4.1b` with ratio `0.998736–1.000017`.
3. **Genuine growth-rate suppression demonstrated in the self-consistently broadening normal-field sheet (Part 4A-ii, `Check 4.1c`):**
   - Extended the self-consistent Alfvénic broadening solution of Kowal & Falceta-Gonçalves (2026) to pressure anisotropy $\mathcal{A}$ and viscosity $\mathrm{Pr}_m$: $F(y,w) = \frac{1}{2}[\tanh(y+w)+\tanh(y-w)]$, $G(y,w) = \frac{\sqrt{\mathcal{A}}}{2}[\tanh(y+w)-\tanh(y-w)]$, $w(t) = \sqrt{\mathcal{A}}\,\xi V_A t$ ($\tau_{\rm broad} \ll \min(\tau_\eta, \tau_\nu)$).
   - Proved from exact $\mathcal{A}$-rescaling that linear amplification arrest ($N_{\max}(\infty) \lesssim N_{\rm crit}$) occurs at
     $$\xi_{\rm dyn}^{\rm inv} \sim N_{\rm crit}^{-1}\,\mathcal{A}^{-1/4} S_a^{-1/2}, \qquad \xi_{\rm dyn}^{\rm visc} \sim N_{\rm crit}^{-1}\,\mathcal{A}^{-1/4}\mathrm{Pr}_m^{-1/4} S_a^{-1/2},$$
     revealing that viscosity has the **opposite** scaling sign on genuine dynamical suppression ($\mathrm{Pr}_m^{-1/4}$) compared to the local midplane diagnostic ($\mathrm{Pr}_m^{+3/8}$).
   - Verified directly via full complex spectral PDE integration across $w/a \in [0, 2]$ at $S_a = 10^5, \xi = 5\times 10^{-5}$ (`Check 4.1c`): $\gamma_{\max}(w)$ drops by `19.0x–22.8x` from $w=0$ to $w=2$; $\mathcal{A}^{1/4} N_{\max}(2) = 36.40, 36.33, 36.34$ across $\mathcal{A} \in \{0.25, 1.0, 2.0\}$ (spread `<0.2%`); and $\mathrm{Pr}_m = 2.0$ reduces $N_{\max}(2)$ from `36.33` to `25.91` (`0.713x`).

### Old vs. New Numbers & Formulas Summary

| Quantity / Claim | Previous Submission (#11595) | Revised Submission |
| :--- | :--- | :--- |
| Eq. (1.12) $(a/L)_c^{\rm CL}(p)$ credit | Claimed *"generalizing Del Sarto et al. 2016 to arbitrary $p$"* | Credited to **Del Sarto et al. (2016, Sec. IV.2, Eqs. 18–19)**; verified identical to $<10^{-15}$ (`Check 1.4`) |
| SC $\leftrightarrow$ CL boundary $S_L = (L/d_e)^2$ | Claimed new | Credited to **Del Sarto et al. (2016, Sec. V.A)**; RMHD $\leftrightarrow$ SC $p$-invariance $S_L = (L/\rho_\tau)^2$ and SC Eq. (1.11) clearly identified as new |
| Theorem 4A frozen-Harris $\xi_{\rm bal}$ interpretation | Claimed as *"inner-balance breakdown scale"* / *"breakdown criteria"* | Explicitly restated as **midplane term-balance diagnostic (NOT an onset/breakdown criterion)**; eigenvalue invariance proven & verified (`0.006005` vs `0.006025`, `Check 4.1a`) |
| Inviscid MHD midplane balance | $\xi_{\rm crit}^{\rm inv} \approx 1.08\,\mathcal{A}^{-1/4} S_a^{-3/4}$ (wrong $k \propto \mathcal{A}^{+1/4}$) | $\xi_{\rm bal}^{\rm inv} \approx 1.11\,\mathcal{A}^{-3/8} S_a^{-3/4}$ at true $k_{\max} \propto \mathcal{A}^{-1/8} S_a^{-1/4}$ (`Check 4.1b`, std `<1%`) |
| Viscous MHD midplane balance | $\xi_{\rm crit}^{\rm visc} \approx 1.31\,\mathcal{A}^{-3/8}\mathrm{Pr}_m^{3/8} S_a^{-3/4}$ ($\mathrm{Pr}_m=20$) | $\xi_{\rm bal}^{\rm visc} \approx 1.01\,\mathcal{A}^{-3/8}\mathrm{Pr}_m^{3/8} S_a^{-3/4}$ ($\mathrm{Pr}_m = 10^2\text{--}10^4$, `Check 4.1b`, std `<2.5%`) |
| Two-fluid KAW midplane balance | Unverified heuristics $(\rho_\tau/a)^{1/3}S_a^{-2/3}$, $(\rho_\tau/a)^{-5/9}S_a^{-8/9}$, $(d_e/a)^2(\rho_\tau/a)$ | Exact Fourier identity $\xi_{\rm bal}^{\rm KAW} = \gamma^2 d_{\rm eff}^2/(k\rho_\tau^2)$ (prefactor `1.0000`), giving $(\rho_\tau/a)^{-13/9}S_a^{-10/9}$ (SC) and $(d_e/a)^{10/3}(\rho_\tau/a)^{-1/3}$ (CL), verified to `0.9987–1.0000` (`Check 4.1b`) |
| Normal-field genuine growth suppression | Not included | Added **Part 4A-ii (`Check 4.1c`)**: self-consistent broadening suppression $\xi_{\rm dyn}^{\rm inv} \sim N_{\rm crit}^{-1}\mathcal{A}^{-1/4}S_a^{-1/2}$, $\xi_{\rm dyn}^{\rm visc} \sim N_{\rm crit}^{-1}\mathcal{A}^{-1/4}\mathrm{Pr}_m^{-1/4}S_a^{-1/2}$ (`19.0x–22.8x` drop, `<0.2%` spread in $\mathcal{A}^{1/4}N_{\max}(2)$) |

---

## Additional Audit Fixes Beyond Requests 1–2

1. **Theorem 2 amplitude definition typo fixed:** Corrected $f(\hat{k},\hat{t}) \equiv |\hat{\psi}|$ to the normal magnetic-field Fourier amplitude $f(\hat{k},\hat{t}) \equiv |\hat{B}_y(\hat{k},\hat{t})| = \hat{k}|\hat{\psi}|$ (matching Huang et al. 2019 Eq. 2 and $w = 2\sqrt{\hat{a}_d f_d/\hat{k}_d}$), and explicitly stated that Eq. (2.2) uses the system-noise floor scenario of Huang et al. (2019).
2. **Theorem 3 finite guide-field 5-variable PDE verification added (`Check 3.3`):** Added $b_g = 1.0, \beta_0 = 10, \Delta\beta_0 = 0$ ($\kappa = 0.938, \theta_* = 20.65^\circ$), confirming PDE enhancement `1.0171` vs. theory `1.0286` (`1.11%` relative difference) in addition to all 6 $b_g = 0$ cases (`0.00%–1.90%`).
3. **Bibliographic and `## Sources` cleanup:**
   - Fixed Bhat & Loureiro (2018, `arXiv:1804.05145`) venue from erroneous *ApJ* **868**, 11 to ***J. Plasma Phys.* 84(6), 905840607** (`DOI: 10.1017/S002237781800106X`).
   - Corrected Shi et al. (2026) exact title (*"Laboratory Observation of Transition from Collisional Slow to Collisionless Fast Reconnection"*), added missing 6th author J. Yoo to Ji et al. (2022) and 5th author M. E. Innocenti to Shi et al. (2020), and restricted `## Sources` strictly to the 20 directly downloaded and opened sources (removing 6 unopened sources from the previous submission).
   - Updated the GitHub prior-submissions entry in `## Comparison with known results` to reference issue `#11595` (the prior version revised here).
4. **Lossless solver speedup in `verify.py`:** Converted block-diagonal generalized eigenvalue problems (`eig(A, B)`) in `solve_gyro_5var_pde`, `solve_bn_frozen`, and `solve_broadened_bn` to algebraically equivalent standard eigenvalue problems (`np.linalg.eig(B^{-1} A)`) with single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, etc. set before importing `numpy`), preserving bit-for-bit identical numerical outputs across all checks while executing cleanly under `python3 -W error` in `57.3 s` under load (`30.9 s` idle), exit code `0`.
