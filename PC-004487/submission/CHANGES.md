# Summary of Changes Addressing Reviewers' Requests on Issue #14955 (PC-4487)

All three reviewer requests on issue `#14955` have been addressed in full in the revised `SOLUTION.md` and `verify.py`. Every updated number is reproduced from scratch by `python3 /workspace/submission/PC-004487/verify.py` (exit `0`, runtime `52.1 s`).

---

## Request 1: Blue-detuned Matsubara convergence & static bound (Sec. 2.2, Verification item 1)

> *"Please redo the blue-detuned analysis (Sec. 2.2 and Verification item 1) with converged Matsubara sums: in verify.py at T = 1e-3 T_F, Q_p/k_F = 1.95, zeta/k_F = 0.15, lambda_0 = 20, the B1 eigenvalue rises from 0.336 (N_mats = 24) to 0.446 (100) and 0.534 (300). The static value also reaches about 0.068 (e.g. Q_p/k_F = 1.9, zeta/k_F = 0.0037, lambda_0 = 4.4e4), so state these as scan results unless you can prove a bound."*

### What was diagnosed and fixed
1. **Two bugs found in the previous blue-detuned Matsubara calculation:**
   - *Severe Matsubara truncation:* At $T = 10^{-3} T_F$, $N_{\rm mats} = 24$ truncated $\omega_n$ at $0.148\,E_F \ll E_F \ll \Delta_C = 250\,E_F$, cutting off both the logarithmic low-frequency window and the high-frequency dynamically unscreened tail ($E_F \ll \Omega_m \ll \Delta_C$, where $\chi_0(q, i\Omega_m) \sim 2 q^2/\Omega_m^2 \to 0$ and $V_{\rm RPA} \to V_{\rm bare}$).
   - *Normal self-energy sign bug for repulsive interactions:* Previous `verify.py` used `|V_dm| - |V_sp|` in `Z_coh` instead of the exact Migdal–Eliashberg normal self-energy kernel `-V_dm + V_sp`. For red-detuned attractive interactions ($V < 0$) the two coincide identically, so all red-detuned numbers are unchanged to machine precision; for blue-detuned repulsive interactions ($V > 0$, where $V_{\rm RPA}$ increases with $\Omega_m$ due to RPA screening), the old formula produced unphysical $Z_0 < 1$ (and $Z < 0$ at $\lambda_0 = 500$), whereas `-V_dm + V_sp` restores physical $Z_n > 1$.
2. **Converged Matsubara solver implemented in `verify.py`:**
   - Added an exact FFT-convolved Toeplitz+Hankel Lanczos solver (`eliashberg_fft_channel`, matching the dense solver to $2.78\times 10^{-16}$ at $N_{\rm mats} = 24$) up to $N_{\rm mats} = 32{,}000$ ($\omega_{\max} = 201.1\,E_F$), cross-checked to $5.81\times 10^{-5}$ against a composite exact-low-$n$ + logarithmic Gauss–Legendre high-frequency tail solver (`eliashberg_composite_channel`) reaching $\omega_{\max} = 2000\,E_F$ (equivalent to $N_{\rm mats} = 3.18\times 10^5$ at $T = 10^{-3} T_F$).
   - Also verified Matsubara convergence of the red-detuned retarded scan in Sec. 6A at $|\Delta_C|/E_F = 0.005$ ($\rho_{A_1}(N_{\rm mats}=24) = 1.0026$ vs $N_{\rm mats}=64: 0.9982$).
3. **Rigorous static analytical bound proved, confocal maximum restated as scan result:**
   - Proved analytically (4-line Cauchy–Schwarz proof in Sec. 2.2) that $0 \le \nu_0 V_{\rm RPA}(\mathbf{q}, 0) < \frac{1}{2}$ implies $\lambda_{\rm RPA}^{\rm rep} < \frac{1}{4} = 0.25$ for *any* symmetric kernel in $[0, 1/2]$ across all channels.
   - Identified the simultaneous scaling limit $\zeta \to 0^+, \lambda_0 \to \infty$ at fixed $A = \lambda_0 \zeta^2$ (where $\nu_0 V_{\rm RPA}$ does not flatten to $1/2$). Explicitly restated the confocal-kernel static maximum as a **parameter-scan/optimization result**: `0.067788` at $Q_p/k_F = 1.9068$, $A = \lambda_0 \zeta^2 = 0.6150$ (reproducing the reviewer's `0.067780` at $Q_p/k_F = 1.9, \zeta/k_F = 0.0037, \lambda_0 = 4.4\times 10^4$).
4. **Honest high-$\lambda_0$ scan & newly identified blue-detuned zero-sound optomechanical instability:**
   - Withdrawn the previous claim that $\rho_{\max} \le 0.3356$ universally across all $\lambda_0$. Reported transparently that dynamical un-screening pushes the lossless FS-projected eigenvalue above $1$ at extreme bare couplings ($\lambda_0 \ge 100$ at $T = 10^{-3} T_F$; $\lambda_0 = 500$ at $T = 0.03\,T_F$).
   - Proved and numerically verified that in any dissipative blue-detuned cavity ($\kappa > 0$), the repulsive RPA zero-sound mode ($\omega_{\rm zs} > q^2 + 2q$ for $\lambda_q > [\sqrt{1 + 2/q} - 1]^{-1} = 2.363$ at $q = 1.95 k_F$) lies strictly above the particle-hole continuum (zero Landau damping) and suffers **linear optomechanical anti-damping instability** ($\operatorname{Im}\omega_{\rm zs} > 0$), alongside $O(\lambda_0)$ recoil/spontaneous heating and breakdown of FS projection/Migdal's theorem at $\omega_{\rm zs} \gg E_F$.

### Old vs New Numbers (Request 1)

| Quantity | Previous (`#14955`) | Revised |
|---|---:|---:|
| Proved analytical static upper bound (any kernel in $[0, 1/2)$) | None proved | $\lambda_{\rm RPA}^{\rm rep} < 1/4 = 0.25$ |
| Confocal static $B_1$ scan max | $0.0650$ (stated as ceiling) | $0.06779$ at $\zeta \to 0^+, Q_p/k_F = 1.9068, \lambda_0\zeta^2 = 0.6150$ (scan result; $0.06778$ at reviewer's point) |
| $\rho_{B_1}(10^{-3} T_F, Q_p=1.95, \zeta=0.15, \lambda_0=20, \kappa=0)$ | $0.3356$ ($N_{\rm mats}=24$, buggy $Z < 1$) | $0.3292$ ($N=24$) $\to 0.4228$ ($100$) $\to 0.4881$ ($300$) $\to 0.5559$ ($1000$) $\to 0.6377$ ($4000$) $\to 0.6767$ ($16000$) $\to 0.6826$ ($32000$) $\to \mathbf{0.6853}$ ($\omega_{\max}=2000\,E_F$, $Z_0 = 1.104$) |
| Blue-detuned Anderson-violating noise drop ($\lambda_0=20, \kappa/\Delta_C=0.05$) | $-10.0\%$ ($N_{\rm mats}=24$, mixed $\Delta_C=250 \to 100$) | $-4.72\%$ ($0.6853 \to 0.6529$, converged $\omega_{\max}=2000\,E_F$, fixed $\Delta_C=250$) |
| Converged lossless $\rho_{B_1}$ scan ($\lambda_0 = 5, 20, 50, 100, 500$, $\omega_{\max}=2000\,E_F$) | Not computed | At $0.03\,T_F$: $0.220, 0.439, 0.650, 0.870, 1.779$; at $10^{-3} T_F$: $0.377, 0.685, 0.941, 1.206, 2.383$ |
| Zero-sound optomechanical instability $\operatorname{Im}\omega_{\rm zs}/(E_F/\hbar)$ ($q=1.95$) | Not computed | $+4.55\times 10^{-3}$ ($\lambda_q=20, \kappa_r=0.0075$), $+3.03\times 10^{-2}$ ($\lambda_q=20, \kappa_r=0.05$), $+0.1575$ ($\lambda_q=100, \kappa_r=0.05$) |

---

## Request 2: 3D susceptibility and $k_r > 2 k_F$ kinematics in Sec. 2.1

> *"Please correct the 3D argument in Sec. 2.1: for your k_F/k_r of 0.16 to 0.37 the momentum k_r exceeds 2k_F, so the 3D charge susceptibility at k_r is far below 2 nu_3D and k_z -> k_z +/- k_r cannot connect two Fermi-surface states."*

### What was diagnosed and fixed
1. **Corrected the 3D static charge susceptibility:** Replaced the erroneous $2\nu_{\rm 3D}$ substitution in Sec. 2.1 with the exact 3D spin-1/2 Lindhard function $-\Pi_0^{\rm 3D}(\mathbf{q}, 0) = 2\nu_{\rm 3D} F_{\rm 3D}(q/(2k_F))$ (verified against direct 3D quadrature to $1.55\times 10^{-15}$ in `verify.py` Sec. 2A), giving $\lambda_{\rm CDW}^{\rm 3D} = \frac{k_F L_z}{2\pi} F_{\rm 3D}(q/(2k_F)) \lambda_{\rm CDW}^{(1)}$.
2. **Separated the two kinematic 3D regimes ($k_r > 2 k_F$ vs $k_r < 2 k_F$) from the exact $N_z$-layer 2D stack:**
   - **Discrete $N_z$-layer 2D stack** ($a_z \ll \lambda/2$ breaks $k_z$-conservation): exact scaling $\lambda_{\rm CDW}^{(N_z)} = N_z \lambda_{\rm CDW}^{(1)}$, $\lambda_{\rm BCS}^{(N_z)} = \lambda_{\rm BCS}^{(1)}$ retained.
   - **Continuous 3D gas with $k_r > 2 k_F$ ($k_F/k_r \in [0.16, 0.37]$):** Explicitly showed that $k_r/(2k_F) \in [1.351, 3.125] > 1$, so $F_{\rm 3D} \ll 1$ AND $k_z \to k_z \pm k_r$ **cannot connect two Fermi-surface states** ($\lambda_{\rm BCS}^{\rm 3D,(1)} \equiv 0$, minimum off-shell gap $E_R(1 - 2k_F/k_r) > 0$). Computed the exact second-order off-shell Schur-complement pairing eigenvalue ($k_z \to k_z \pm k_r \to k_z$), both bare and static-RPA dressed, confirming $7.5\times$–$147\times$ suppression relative to a single 2D layer at $L_z = 50\,\mu\text{m}, \lambda_{\rm CDW}^{\rm 3D} = 0.90$.
   - **Continuous 3D gas with $k_r < 2 k_F$ ($k_F/k_r \in [0.60, 2.00]$):** Computed the exact on-shell multi-slice tridiagonal chain eigenvalue ($\lambda_{\rm BCS}^{\rm 3D,(1)}/\lambda_1 < \lambda_{\rm BCS}^{(1)}/\lambda_1$) and showed $\lambda_{\rm CDW}^{\rm 3D}$ still grows as $\frac{k_F L_z}{2\pi} F_{\rm 3D}$ ($20\times$–$126\times$ at $L_z = 50\,\mu\text{m}$).

### Old vs New Numbers (Request 2)

| Quantity ($Q_p/k_F = 1.2, \zeta/k_F = 1.0, L_z = 50\,\mu\text{m}$) | Previous (`#14955`) | Revised |
|---|---:|---:|
| 3D susceptibility factor $F_{\rm 3D}(k_r/(2k_F))$ for $k_F/k_r = 0.16, 0.25, 0.37$ | Implicitly assumed $= 1$ | $0.0349, \; 0.0880, \; 0.2095$ (at $q = \sqrt{k_r^2 + Q_p^2}$: $0.0336, 0.0804, 0.1702$) |
| 1st-order on-shell 3D Cooper pairing for $k_F/k_r \in [0.16, 0.37]$ | Erroneously claimed two on-shell slices | $\lambda_{\rm BCS}^{\rm 3D,(1)} \equiv 0$ (kinematically forbidden: $|k_z \pm k_r| > k_F$) |
| 2nd-order off-shell 3D static RPA pairing ($\lambda_{\rm CDW}^{\rm 3D}=0.90$, vs 2D $0.7818$) | Not computed | $0.1040$ ($0.16$), $0.0186$ ($0.25$), $0.00533$ ($0.37$) — $7.5\times, 42.0\times, 146.7\times$ below 2D |
| High-density 3D ($k_r < 2k_F$, $k_F/k_r = 0.60, 1.00, 2.00$) BCS/CDW ratio vs 2D | Assumed $\pi/(k_F L_z)$ | $0.0312, \; 0.0107, \; 0.0071$ of single 2D layer |

---

## Request 3: Sec. 3.2 loophole derivations, justified inputs, and narrowed claims

> *"Please either derive and justify the inputs behind the Sec. 3.2 loophole bounds (the chosen density and stiffness in the pure-fermion and extreme-crystal cases, the Higgs and longitudinal formulas, and the contact case, where g_BF rho_DW = 0.5 E_R is assumed without a stated scattering length), or present them as order-of-magnitude estimates and narrow the no-go and 'full solution' claims accordingly."*

### What was diagnosed and fixed
1. **Claim narrowed:** Changed `## Claim` from `full solution` to **`partial result`** and clearly distinguished proved theorems (Theorems 1–2, static RPA bound, $N_z$-layer scaling) from controlled dynamical-RPA Eliashberg calculations, parameter scans, and model-dependent crystal estimates.
2. **Guo et al. (`2104.13922`) exact BdG phase propagator & density cross-check:** Derived the exact factor of $2$ in the Goldstone propagator $D_{\theta_{\rm atom}}^R(\mathbf{q}_\perp, 0) = -[2\rho_{\rm DW}^{\rm 2D}\mathcal{N}_{\mathbf{q}_\perp}]^{-1}$ from Guo et al. SI Eq. (S31), used the exact SI DW fraction $f_{\rm DW} = [(\eta/\eta_{\rm th})^2-1]/[2(\eta/\eta_{\rm th})^2] = 0.10$ ($E_I^{\rm eff} = 0.90 E_I \implies v_s = 16.04\text{ cm/s}$ vs exp. $16\text{ cm/s}$), cross-checked the BEC density from geometric TF radii ($n_{\rm 3D,peak} = 60.75\,\mu\text{m}^{-3}$) against Guo et al. SI $U_{2D}\rho/\hbar = 2\pi\times 254\text{ Hz}$ ($65.42\,\mu\text{m}^{-3}$), and derived the $2\times 2$ Schur complement separating phonon-only exchange from residual bare-photon exchange.
3. **Bose–Fermi contact coupling derived from published scattering lengths & Viverit–Pethick–Smith stability bound:** Replaced the unmotivated `g_BF rho_DW = 0.5 E_R` assumption with $V_{\rm BF} = 2 g_{BF} n_{\rm 3D,peak}\sqrt{f_{\rm DW}(1-f_{\rm DW})}$, proved that Theorem 1's Ward identity still applies to $\partial_\theta V_{\rm BF}$, and evaluated both published background scattering lengths ($^{40}\text{K}$–$^{87}\text{Rb}$: $-185\,a_0$, Ferlaino et al. `cond-mat/0510630`; $^6\text{Li}$–$^{87}\text{Rb}$: $-19.8\,a_0$, Li et al. `0807.0417`) and the Viverit–Pethick–Smith (`cond-mat/9911080`) mechanical collapse ceiling $|a_{BF}| < a_{BF}^{\max}$ ($670\,a_0$ for $^{40}\text{K}$, $358\,a_0$ for $^6\text{Li}$). Verified that exact finite-$q_x$ Bloch matrix elements yield $> 20\times$ smaller coupling than the small-$q_x$ Taylor bound.
4. **Pure-fermion & extreme-crystal stiffness derived from exact 3D Bloch grand potential and labeled as model estimates:** Replaced hardcoded `rho_DW_2D = 1.0, EI = 1.0` and `0.10, 1.0` with cavity phase stiffness $K_\theta^{\rm cav} = V_{\rm DW}^2 L_z \chi_{\rm sec}^{\rm 3D}(V_{\rm DW})/\zeta^2$ computed directly from the 3D checkerboard Bloch grand potential $\omega_{\rm F}^{\rm 3D}(V_{\rm DW})$ (dropping $K_\theta^{\rm F} > 0$), while explicitly labeling these entries as parameter-dependent model estimates.
5. **2D longitudinal phonon & Higgs amplitude mode derived from exact canonical Bloch Helmholtz action:** Replaced the unexplained heuristic factors `(1.2/4.0)*...*0.5` and `(1.5/2.0)*c2_avg*...` in `audit_longitudinal_and_higgs()` with exact canonical (fixed-$n_{\rm 2D}$) Hubbard–Stratonovich propagators using the exact saddle point $\phi_0(\lambda_0)$, exact canonical Higgs stiffness $M_H = 4/\lambda_0 + \nu_0^{-1} F_{\rm F}''(\phi_0)$, and exact reconstructed 2D Bloch Fermi-surface diagonalization. Transparently reported that while the Goldstone longitudinal phonon stays $\le 1.28\times 10^{-2}$, the non-Goldstone Higgs amplitude mode reaches $\lambda_{\rm Higgs} = 0.0874\text{–}0.116$ at short range ($\zeta/k_F = 0.40$) as the above-threshold continuation of Mechanism 1's soft photon–CDW polariton.

### Old vs New Numbers (Request 3)

| Mechanism 2 Scenario | Previous (`#14955`) $\lambda_{\rm ph}$ | Revised $\lambda_{\rm ph}$ | Basis / Status |
|---|---:|---:|---|
| Guo et al. $^{87}\text{Rb}$ + $^{40}\text{K}$ ($\xi = 5\,\mu\text{m}$) | $1.99\times 10^{-7}$ | $1.40\times 10^{-7}$ (total $+{\rm bare\ cav}$: $1.58\times 10^{-6}$) | Derived from `2104.13922` SI ($f_{\rm DW}=0.10$, exact factor 2) |
| Guo et al. $^{87}\text{Rb}$ + $^6\text{Li}$ ($\xi = 5\,\mu\text{m}$) | $1.73\times 10^{-6}$ | $1.22\times 10^{-6}$ (total $+{\rm bare\ cav}$: $1.37\times 10^{-5}$) | Derived from `2104.13922` SI |
| Contact $^{87}\text{Rb}$–$^{40}\text{K}$ / $^6\text{Li}$ background | Not separated ($6.01\times 10^{-3}$ assumed $0.5\,E_R$) | $7.60\times 10^{-7}$ ($-185\,a_0$) / $8.70\times 10^{-11}$ ($-19.8\,a_0$) | Derived from `cond-mat/0510630`, `0807.0417` |
| Contact $^{87}\text{Rb}$–$^{40}\text{K}$ / $^6\text{Li}$ VPS stability bound | $6.01\times 10^{-3}$ (assumed $0.5\,E_R$) | $6.06\times 10^{-5}$ ($670\,a_0$; exact $q_x$: $8.88\times 10^{-7}$) / $8.50\times 10^{-6}$ ($358\,a_0$) | Derived from `cond-mat/9911080` + Ward identity |
| Pure 3D Fermi crystal ($\xi = 5\,\mu\text{m}, N_{\rm well}=20$) | $6.10\times 10^{-8}$ (hardcoded $\rho_{\rm DW}, E_I$) | $\le 1.61\times 10^{-6}$ ($V_{\rm DW}=0.5$) / $\le 1.98\times 10^{-7}$ ($V_{\rm DW}=1.0$) | Derived $K_\theta^{\rm cav}$ from 3D Bloch $\omega_{\rm F}^{\rm 3D}$ (model est.) |
| Extreme short-range crystal ($\xi = 0.2\,\mu\text{m}, N_{\rm well}=2$) | $1.94\times 10^{-3}$ (hardcoded) | $\le 1.08\times 10^{-2}$ (total $\le 1.56\times 10^{-2}$) | Derived $K_\theta^{\rm cav}$ from 3D Bloch $\omega_{\rm F}^{\rm 3D}$ (model est.) |
| 2D longitudinal stripe phonon ($\zeta/k_F = 0.05 \to 0.40$) | $2.35\times 10^{-5} \to 1.20\times 10^{-2}$ (heuristic) | $4.01\times 10^{-5} \to 1.28\times 10^{-2}$ ($\lambda_0=1.2$); $2.72\times 10^{-3}$ ($\lambda_0=1.5, 0.40$) | Exact canonical Bloch Helmholtz + 2D FS (model est.) |
| 2D Higgs amplitude mode ($\lambda_0 = 1.5, \zeta/k_F = 0.05 \to 0.40$) | $1.87\times 10^{-2}$ (heuristic) | $1.54\times 10^{-2}$ ($0.05$) $\to 8.74\times 10^{-2}$ ($0.40$); $0.116$ ($\lambda_0=1.2, 0.40$) | Exact canonical $M_H$ + 2D FS (above-threshold Mech. 1 mode) |
| `## Claim` | `full solution` | **`partial result`** | Narrowed to match scope of proofs vs scans/estimates |
