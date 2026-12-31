# PC-006049: Physical vs. Systematic Origin of the Apparent Phantom-Crossing Dark Energy Signal in DESI BAO, CMB, and Type Ia Supernovae

**Claim:** `partial result`

This directory contains the revised submission for **PC-006049** (GitHub issue `#11823`). The complete mathematical derivations, proofs of Theorems 1–2, full quantitative tables, validation checks, and verified references are in **[`SOLUTION.md`](SOLUTION.md)**; the standalone offline verification script is **[`verify.py`](verify.py)**; and the revision summary plus updated issue fields are in **[`CHANGES.md`](CHANGES.md)**.

## Overview of Revised Results

1. **Analytical Variational Structure (Proved) & Discretized Distance Bounds (Numerical Optimization Results):**
   - **Proved analytically (Theorems 1–2 in `SOLUTION.md`):** Minimally coupled late-time dark energy on $[0, z_*]$ (with standard pre-recombination sound horizons $r_*, r_d$) forms convex cones in $u(z) \equiv \omega_{\rm DE}(z)$ for positive-potential canonical quintessence ($\mathcal{C}_{\rm quint^+}$: $-1 \le w \le +1$), Weak Energy Condition histories ($\mathcal{C}_{\rm WEC}$: $u \ge 0, u' \ge 0$), and Null Energy Condition histories ($\mathcal{C}_{\rm NEC}$: $u' \ge 0$, allowing $u(0) < 0$ AdS); $\inf \chi^2$ over $\mathcal{C}_{\rm WEC}/\mathcal{C}_{\rm NEC}$ reduces to finite staircases with at most one jump per data-free redshift interval; and stationary controls satisfy Pontryagin/KKT necessary conditions (bang-bang $w \in \{-1, +1\}$ for $\mathcal{C}_{\rm quint^+}$).
   - **Numerical optimization results (global convexity of the nonlinear $\chi^2$ functional is not proved analytically):** Corroborated via analytical gradients, KKT complementarity checks ($\ge 97.5\%$ bang-bang, $|\Psi_{\rm act}| \le 1.87\times 10^{-4}$), grid refinement ($M = 65$–$235$, $z_{\rm cut} = 1089$), and randomized multi-starts (10 NEC starts including $u_0 < 0$, 6 `quint+`, 6 CPL per dataset; $\max|\chi^2_{\rm NEC} - \chi^2_{\rm WEC}| = 4.55\times 10^{-13}$), the distance-only numerical gap $\mathrm{Gap}(\mathrm{WEC}\text{ vs. }\mathrm{CPL}) \equiv \chi^2_{\min}(\mathcal{C}_{\rm WEC}) - \chi^2_{\min}(\mathrm{CPL})$ is:
     - **Verbatim DESI DR2 Eq. (A.1) (`cmb_desi`):** **$+7.34$** (No SN) and **$+0.27$ to $+3.36$** with SNe (`+0.27` Pantheon+ [`+1.45` locking $z \le 0.0101$], `+2.17` DES-Dovekie, `+2.26` DES-SN5YR, `+3.36` Union3); every SN fit narrows the total distance gap via a low-$z$ step that worsens $\chi^2_{\rm CMB}$ ($+0.82$ to $+1.87$).
     - **True Lemos–Lewis (`2302.12911`) $\omega_{bc} = 0.141436$ ($\omega_m = 0.14208$):** **$+5.73$** (No SN) and **$-0.82$ to $+1.97$** with SNe (`-0.82` Pantheon+ [`+0.36` locked], `+1.03` DES-Dovekie, `+1.06` DES-SN5YR, `+1.97` Union3).
     - **Plik + ACT DR6 lensing compressed prior (`cmb_bh`):** **$+9.29$** (No SN) and **$+1.63$ to $+5.06$** with SNe.

2. **Supernova Low-$z$ Calibration Collapse:**
   Analytically marginalizing a single low-$z$/high-$z$ magnitude step $\Delta m_B$ yields $+0.0359 \pm 0.0121\;\mathrm{mag}$ ($3.0\sigma$) on DES-Dovekie, $+0.0438 \pm 0.0117\;\mathrm{mag}$ ($3.7\sigma$) on DES-SN5YR, $+0.0408 \pm 0.0156\;\mathrm{mag}$ ($2.6\sigma$) on Union3, and $+0.0169 \pm 0.0105\;\mathrm{mag}$ ($1.6\sigma$) on Pantheon+, collapsing DES-Dovekie numerical WEC to $-0.44$ and CPL to $-2.81$ ($1.2\sigma$; $-0.15 / -4.98$ [$1.8\sigma$] with 19-bin lensing), matching $z > 0.1$ excision.

3. **DESI BAO Localization & CMB $\omega_m(\tau)$ Phase Transition:**
   Dropping LRG2 ($z = 0.706$) cuts the BAO+CMB numerical gap from $+7.34 \to +3.77$ (`+DES-Dovekie`: $+2.17 \to +0.59$). Shifting CMB $\omega_m(\tau)$ along the optical-depth degeneracy (`2611.37391`) moves distance-only numerical gaps from $+11.77$ / $+3.99$–$+7.50$ (SPA, $\tau = 0.051$) through $+4.78$ / $-1.47$–$+1.13$ (SPA-no-$\tau$, $\tau = 0.076$) to $+1.06$ / $-3.79$–$-2.21$ (High-$\tau$ P-ACT, $\tau = 0.11$, reversing sign across all four SN compilations).

4. **Full ACT DR6 + Planck PR4 CMB Lensing Bandpowers & RSD Degeneracy Breaking:**
   Evaluating and jointly re-optimizing against the **official ACT DR6 v1.2 and Planck PR4 CMB-marginalized bandpower likelihoods** (including the ~18% ACT$\times$Planck cross-covariance, Hartlap debiasing, and coherent $\Delta\tau$ profiling via a CAMB-FFP10-anchored nonlinear Limber + EH99 + Takahashi-2012 Halofit pipeline cross-validated to $0.15\%$ on $L \le 700$ against an independent ACT CAMB fiducial spectrum) widens the verbatim `cmb_desi` numerical WEC–CPL gaps across every dataset:
   - **19-bin `actplanck_baseline` ($8 \le L \le 763$, $\sigma_\tau = 0.006$):** **$+10.06$** (No SN) and **$+3.16$ to $+6.29$** with SNe (`+3.16` Pantheon+ [`+5.00` locking $z \le 0.0101$], `+4.72` DES-Dovekie, `+4.90` DES-SN5YR, `+6.29` Union3).
   - **19-bin `actplanck_baseline` (widened $\sigma_\tau = 0.010$):** **$+9.30$** (No SN) and **$+2.35$ to $+5.48$** with SNe.
   - **True Lemos–Lewis $\omega_{bc} = 0.141436$ + 19-bin `actplanck_baseline`:** **$+8.84$** (No SN) and **$+2.21$ to $+5.20$** with SNe at $\sigma_\tau = 0.006$; **$+7.98$** (No SN) and **$+1.37$ to $+4.31$** at $\sigma_\tau = 0.010$.
   - **Standalone, extended, and separate RSD cross-checks ($\sigma_\tau = 0.006$, verbatim `cmb_desi`):** Planck PR4 alone (9 bins) $+8.86$ / $+2.03$–$+5.10$; ACT DR6 alone (10 bins) $+10.39$ / $+3.20$–$+6.47$; 22-bin extended $+10.76$ / $+3.71$–$+6.92$; `+DESI DR1` ShapeFit $f\sigma_{s8}$ $+10.48$ / $+3.70$–$+6.78$; `+SDSS DR16` $f\sigma_8$ $+9.16$ / $+5.06$–$+7.41$.

## Reproduce

```bash
env -i PATH="$PATH" python3 -W error verify.py
```

- **Dependencies:** Python 3 standard library, `numpy`, and `scipy` only (zero network access; all official covariances and bandpower likelihoods embedded offline).
- **Verified environment & runtime:** Tested from `/tmp` on Python `3.12.16`, NumPy `2.2.6`, and SciPy `1.15.3`; exits `0` with zero warnings in `113.9s`.

## Files

- [`SOLUTION.md`](SOLUTION.md) — Complete write-up (7 required sections, Theorems 1–2 proofs, full tables, modeling sensitivities, verification summary, and 26 verified references).
- [`verify.py`](verify.py) — Self-contained offline verification script reproducing every number and assertion in `SOLUTION.md`.
- [`CHANGES.md`](CHANGES.md) — Revision round-2 log and ready-to-paste replacement text for GitHub issue `#11823` and repository fields.
