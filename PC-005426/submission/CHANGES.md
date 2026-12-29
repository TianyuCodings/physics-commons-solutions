# Revision Changes Addressing Reviewer Requests on Issue #11804 (PC-005426)

This document details how each reviewer request from Issue #11804 (`pc-intake:revision-1`, 2026-12-29) was addressed across `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: Support with an explicit Maxwell-consistent field or withdraw the diamagnetic detection window

> *"Please support or withdraw the diamagnetic detection window: the trap speed comes from $B_0\sqrt{\chi/(\mu_0 \rho)}$, which is not the depth of a trap that levitates the particle at about $10\text{ T}$, and for an axisymmetric field with the stated $196.6\text{ T/m}$ gradient the trap frequency is at most about $17\text{ rad/s}$, so $v_{\rm rms} = 0.353\text{ m/s}$ needs an amplitude of about $3\text{ cm}$ in a cavity of $1\text{ cm}$ radius; either give an explicit field with its equilibrium, stability, frequencies and reachable amplitude and recompute the $\mathrm{SNR} = 5$ time, or drop the claims of an experimentally reachable, hours-scale window."*

### How it was addressed
1. **Explicitly proved the reviewer's axisymmetric solenoid obstruction and withdrew the previous single-solenoid claim:**
   - In `SOLUTION.md` (Result item 4, Sec. 4.2, Verification) and `verify.py` (Module 4B), we derive the exact vacuum-Maxwell frequency sum rule $\omega_z^2 + 2\omega_r^2 = \frac{3}{2}\kappa_m(B'_0)^2$ for any axisymmetric field levitating diamond at $B_0|B'_0| = 1966.14\text{ T}^2/\text{m}$, confirming $\omega_z < 17.006\text{ rad/s}$, $\omega_r < 12.025\text{ rad/s}$, and $\omega_{\rm iso} = 9.819\text{ rad/s}$ at $|B'_0| = 196.61\text{ T/m}$ ($B_0 = 10\text{ T}$), and confirming that $v_{\rm rms} = 0.353\text{ m/s}$ requires $A \ge 2.94\text{ cm}$ inside a $1\text{ cm}$ cavity.
   - Evaluating an explicit thick vertical Biot–Savart solenoid ($R \in [3, 8]\text{ cm}$, $L = 16\text{ cm}$) verifies that $B_c = 10\text{ T}$ does not even levitate diamond ($\max B|B'| = 733.5 < 1966.1\text{ T}^2/\text{m}$), and even at its optimal 3D-stable point ($B_c = 17.5\text{ T}$, $B_{\rm eq} = 9.68\text{ T}$, $\omega_z = 15.03\text{ rad/s}$, $\omega_r = 6.42\text{ rad/s}$, true escape barrier $v_{\rm esc} = 0.1354\text{ m/s}$), a confined $A = 5\text{ mm}$ oscillation yields only $v_{\rm rms} = 0.0531\text{ m/s}$ and $\tau(\mathrm{SNR}=5) = 221.2\text{ hr} \approx 9.2\text{ days}$ ($518.5\text{ hr} \approx 21.6\text{ days}$ for an isotropic axisymmetric trap at $196.6\text{ T/m}$). The previous $10\text{ T}$ vertical-solenoid $5.01\text{ hr}$ claim is withdrawn.
2. **Constructed and verified an explicit Maxwell-consistent non-axisymmetric horizontal Ioffe–Pritchard magnetic bottle (`verify.py` Module 4C, `SOLUTION.md` Sec. 4.3):**
   - **Explicit vacuum field:** Horizontal 2D $\cos(2\theta)$ superconducting quadrupole $\mathbf{B}_{\rm quad} = G(x\hat{x} - z\hat{z})$ ($G = 400\text{ T/m}$, bore $R_q = 3.0\text{ cm}$; finite $50\text{ cm}$ length deviation verified $< 2.93\times 10^{-4}$ over $|y| \le 11\text{ cm}$) nested inside two opposing thick coaxial Biot–Savart end-mirror solenoids ($R \in [5.5, 10.5]\text{ cm}$, $y \in \pm[11, 17]\text{ cm}$, on-axis $B_{\rm end} = 7.0\text{ T}$, $J_{\rm eng} = 316.3\text{ A/mm}^2$, mirror winding peak $9.64\text{ T}$, combined quadrupole inner-bore peak $14.63\text{ T}$).
   - **Maxwell checks:** Verified $\max|\nabla\cdot\mathbf{B}| = 2.52\times 10^{-8}\text{ T/m}$ and $\max|\nabla\times\mathbf{B}| = 7.78\times 10^{-9}\text{ T/m}$ across a 3D grid inside the $R_{\rm cav} = 10.0\text{ mm}$ cylindrical cavity liner (centered at $z_{\rm mid} = -10.82\text{ mm}$, leaving a $9.18\text{ mm}$ radial radiation-shield gap to $R_q$).
   - **Equilibrium, 3D stability, frequencies, and escape barrier:** Exact 3D equilibrium $(0, 0, -11.420\text{ mm})$ ($|B_{\rm eq}| = 4.740\text{ T}$); strict 3D stability $(\omega_y, \omega_x, \omega_z) = (2.486, 27.180, 29.274)\text{ rad/s}$; transversely stable longitudinal valley $z_{\rm eq}(y) \in [-11.50, -10.15]\text{ mm}$ across $y \in [-14, +14]\text{ cm}$; gravity-free longitudinal mirror barrier $v_{\rm esc} = 0.4934\text{ m/s}$.
   - **Nonlinear 3D perturbed orbit integration & honest recomputed SNR = 5 times** (`DOP853`, $120\text{ s}$, $> 150$ half-bounces with initial transverse perturbations $\delta x = \delta z = 0.5\text{ mm}$, $\delta v_x = 3\text{ mm/s}$, $\delta v_z = -3\text{ mm/s}$; checked out to $300\text{ s}$):
     - Recomputed orbit-averaged eddy-current damping $\gamma_{\rm eddy}$ from $\langle|(\mathbf{v}\cdot\nabla)\mathbf{B}|^2\rangle$ and two-term metallic-wall magnetic Johnson–Nyquist noise at actual $d_{\rm min}$, plus explicit statement of remaining cryogenic/superconducting engineering requirements.

### Old vs. New Numbers (Diamond $a = 5.0\;\mu\text{m}$, $T = 1000\text{ K}$, $R_{\rm cav} = 10.0\text{ mm}$)

| Quantity | Previous Submission (Naive $10\text{ T}$ Solenoid) | Audited Vertical Solenoid (Explicit $B_c = 17.5\text{ T}$) | New Explicit Horizontal Ioffe–Pritchard ($65\%\,v_{\rm esc}$ / $80\%\,v_{\rm esc}$) |
|---|---|---|---|
| Explicit Maxwell field verified? | No (naive $B_0\sqrt{\kappa_m}$ estimate) | Yes (thick Biot–Savart; $B_c=10\text{ T}$ fails to levitate) | Yes ($\max|\nabla\cdot\mathbf{B}|=2.5\times 10^{-8}$, $\max|\nabla\times\mathbf{B}|=7.8\times 10^{-9}\text{ T/m}$) |
| Equilibrium & $|B_{\rm eq}|$ | Assumed $10.0\text{ T}$ | $z_{\rm eq}=8.16\text{ cm}$, $B_{\rm eq}=9.68\text{ T}$ | $(0, 0, -11.42\text{ mm})$, $|B_{\rm eq}|=4.74\text{ T}$ |
| 3D Trap frequencies [rad/s] | Unstated (bounded $< 17.01$) | $\omega_r=6.42$, $\omega_z=15.03$ ($\omega_{\rm iso}=9.82$ at $10\text{ T}$) | $(\omega_y, \omega_x, \omega_z) = (2.49, 27.18, 29.27)$ |
| Escape speed $v_{\rm esc}$ [m/s] | Claimed $0.706$ | $0.1354$ (radial saddle) | $0.4934$ (horizontal mirror barrier) |
| Reachable amplitude & wall clearance | Unphysical ($A \ge 2.94\text{ cm}$ in $1\text{ cm}$ cavity) | $A = 5.0\text{ mm}$ ($d_{\rm min} = 5.0\text{ mm}$) | $y_{\rm max}=8.98\text{ cm}$ ($d_{\rm min}=8.77\text{ mm}$) / $10.39\text{ cm}$ ($8.67\text{ mm}$) |
| Orbit-averaged $v_{\rm rms}$ [m/s] | $0.353$ | $0.0531$ ($0.0347$ isotropic) | **$0.2468$** / **$0.3018$** |
| Einstein–Hopf force $F_{\rm EH}$ [N] | $1.084\times 10^{-22}$ | $1.630\times 10^{-23}$ | **$7.575\times 10^{-23}$** / **$9.264\times 10^{-23}$** |
| $\tau(\mathrm{SNR}=1)$ | $12.0\text{ min}$ | $8.85\text{ hr}$ | **$24.6\text{ min}$** / **$16.5\text{ min}$** |
| **$\tau(\mathrm{SNR}=5)$** | **$5.01\text{ hr}$ (withdrawn)** | **$221.2\text{ hr}$ ($9.2\text{ d}$)** [$21.6\text{ d}$ iso] | **$10.26\text{ hr}$** / **$6.86\text{ hr}$** |
| Eddy damping $\gamma_{\rm eddy}/\gamma_{\rm EH}$ | $1.65\times 10^{-7}$ (at $196.6\text{ T/m}$) | — | **$1.15\times 10^{-8}$** / **$1.27\times 10^{-8}$** (orbit-averaged, $52.0\text{--}54.5\text{ T/m}$) |
| Metallic-wall JN noise $\sqrt{S_{\rm JN}/S_{\rm BBR}}$ | $9.27\times 10^{-4}$ (1-term) | — | **$7.43\times 10^{-4}$** / **$8.08\times 10^{-4}$** (exact 2-term at $d_{\rm min}$) |
| Residual $\mathrm{H}_2$ $p_{\rm crit}$ [Pa] | $2.689\times 10^{-9}$ | $2.689\times 10^{-9}$ | $2.689\times 10^{-9}$ (unchanged) |

---

## Reviewer Request 2: Credit Guo et al. (arXiv:2204.10886) Eq. (35) and restate novelty accurately

> *"Please credit Guo et al. (arXiv:2204.10886) Eq. (35), which already gives $\ln(y_+)/(\gamma v) = \operatorname{artanh}(\beta)/(\gamma\beta)$ as the lower bound of the isotropic temperature ratio for the resonance model, and restate the novelty accordingly (for example the extension to general absorption spectra and the $X$ and $Y,Z$ forms) instead of presenting the isotropic formula and its improvement over $1/\gamma$ as new."*

### How it was addressed
1. **Verified verbatim in `eqfII.tex` (`arXiv:2204.10886`, lines 424–428):** Confirmed that Guo et al. already derive $\tilde{r} \sim \frac{1}{\gamma v}\ln y_+ \equiv \frac{\operatorname{artanh}\beta_v}{\gamma\beta_v}$ in **Eq. (35)** [numbered Eq. (2.35) in the `eqsecnum` arXiv TeX source] as the $x_0 \to 0$ lower bound of the isotropic delta-resonance model, explicitly note that it lies well above their general $1/\gamma$ lower bound of Eq. (30) [arXiv Eq. (2.30)], and display the same curve for the $n=-4$ monomial limit in their Fig. 2.
2. **Updated attribution and restated novelty throughout `SOLUTION.md` and `verify.py`:**
   - Removed all claims presenting the isotropic formula $\operatorname{artanh}\beta_v/(\gamma\beta_v)$ or its improvement over $1/\gamma$ as new (`Result` item 3, `Claim`, `Derivation` Sec. 3.1, `Verification` Module 3, and `Comparison with known results`).
   - Explicitly credited Guo et al. (`arXiv:2204.10886`, Phys. Rev. D **106**, 016008, Eq. (35) [arXiv Eq. (2.35)]) everywhere the isotropic lower bound appears.
   - Restated our actual novelty precisely: (a) a short analytical proof via strict convexity of $h_u(s) = (e^{u/s}-1)^{-1}$ and Jensen's inequality extending Guo et al.'s Eq. (35) isotropic resonance limit to **all passive absorption spectra $\sigma_{\rm abs}(\omega) \ge 0$** (general broadband, dispersive, and multipolar absorbers), and (b) **new closed-form sharp lower bounds for anisotropic dipole polarizations $X$ and $Y,Z$** ($\tilde{r}^X > \frac{3(\gamma^2\beta_v - \operatorname{artanh}\beta_v)}{2\gamma^3\beta_v^3}$ and $\tilde{r}^{Y,Z} > \frac{1}{2}(3\mathbb{E}_{\rm ISO}[1/y] - \mathbb{E}_X[1/y])$), verified in `verify.py` Module 3A to be sharp in the Rayleigh–Jeans limit ($< 10^{-7}$ at $x_0 = 10^{-4}$) and strictly ordered $1/\gamma < \mathbb{E}_X[1/y] < \mathbb{E}_{\rm ISO}[1/y] < \mathbb{E}_{Y,Z}[1/y]$.
   - Also corrected minor equation-number citations to `arXiv:2204.10886` (fixing the erroneous `Eq. (2.45)` in the previous draft to `Eq. (40) [arXiv Eq. (2.40)]`, and giving both sequential PRD and `eqsecnum` arXiv numbers).
