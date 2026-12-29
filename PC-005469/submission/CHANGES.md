# Summary of Revisions for PC-005469 (Issue #11949)

Both numbered reviewer requests on [Issue #11949](https://github.com/OpenRSI-Foundation/physics-commons/issues/11949) have been addressed completely across `SOLUTION.md` and `verify.py`. All numbers below are reproduced verbatim by running `python3 -W error -u verify.py` from `/tmp` (exit code `0`, wall time `168.1 s`).

---

## Reviewer Request 1
> *Please withdraw the claim that shallow $\gamma$ proximity is essential for $s_\pm$ to beat $d$-wave, and restate the critical depth for about 80 K using Matsubara-cutoff-converged runs: in your `sub_Re` scheme $s_\pm$ stays well above $d$-wave at depth (116 K table: 0.61 vs 0.14 at $-1115$ meV), the $d$-wave takeover shown is in the different `full_dyn` scheme, the $-167$ meV value is where $\lambda = 1$ at 116 K, and at 81.2 K doubling $N_\omega$ from 256 to 512 ($24\times 24$) lowers $\lambda_s$ from 1.31 to 1.18 for the HSE06 model and from 1.10 to 0.75 at $t_\perp^z = -1.60$ eV.*

### How Addressed
1. **Withdrew the "$s_\pm$ vs. $d$-wave" proximity claim AND the spurious low-$T$ `full_dyn` $d_{x^2-y^2}$ takeover:**
   - Removed all claims (in `Result`, `Claim`, `Derivation`, `Verification`, and `Comparison`) that shallow $\gamma$ proximity is required for $s_\pm$ to beat $d_{x^2-y^2}$.
   - Demonstrated via explicit Matsubara-cutoff ladders (`Nw = 256 -> 512 -> 1024 -> 2048`) at $T = 81.2\ \mathrm{K}$ ($0.007\ \mathrm{eV}$) that the previously reported $81.2\ \mathrm{K}$ `Wang_HSE full_dyn` $d_{x^2-y^2}$ takeover ($\lambda_{d_1} = 0.7743 > \lambda_{s_\pm} = 0.6301$ at $N_\omega = 256$) was entirely a finite-$N_\omega$ $\tau$-grid quadrature artifact ($\Delta\tau = \beta/N_\omega = 0.558\ \mathrm{eV}^{-1}$ inflating the high-energy $\gamma\leftrightarrow\delta$ bubble by $x/\tanh x \approx 1 + \frac{1}{3}(\Delta E\,\Delta\tau/2)^2$). Once $N_\omega \ge 512$, $d_{x^2-y^2}$ collapses and **$s_\pm$ remains strictly leading over $d_{x^2-y^2}$ across all tested depths in BOTH `sub_Re` and `full_dyn`**:
     - `Wang_HSE full_dyn` ($81.2\ \mathrm{K}, 24\times 24$): old $N_\omega=256$ gave $(\lambda_{s_\pm}, \lambda_{d_1}) = (0.6301, 0.7743)$ $\longrightarrow$ converged $N_\omega=2048$ gives **$(0.5608, 0.1873)$** ($32\times 32, N_\omega=2048$: **$(0.5610, 0.1764)$**, $s_\pm$ exceeds $d_{x^2-y^2}$ by $3.18\times$).
     - `Wang_HSE sub_Re` at deep submersion $t_\perp^z = -2.20\ \mathrm{eV}$ ($81.2\ \mathrm{K}, 24\times 24, N_\omega=2048$, $E_\gamma^{\mathrm{qp}} = -1311.9\ \mathrm{meV}$): **$(\lambda_{s_\pm}, \lambda_{d_1}) = (0.3388, 0.1191)$** ($s_\pm$ exceeds $d_{x^2-y^2}$ by $2.84\times$; at $116.0\ \mathrm{K}, N_\omega=1024$: $(0.3407, 0.1022)$ vs. old $N_\omega=256$ $(0.6093, 0.1446)$).
   - Restated the physical role of shallow $\gamma$ proximity precisely: in `sub_Re` FLEX it is needed to keep **$\lambda_{s_\pm}(81.2\ \mathrm{K}) \ge 1$**, not to make $s_\pm$ beat $d_{x^2-y^2}$.

2. **Reproduced the reviewer's $N_\omega = 256 \to 512$ sensitivity and converged all $81.2\ \mathrm{K}$ runs to $N_\omega = 2048$ (audited to $N_\omega = 4096$ and $32\times 32$):**
   - Implemented an exact $D_{4h}$-IBZ + bilayer-mirror + `rfft2`/`irfft2` FLEX/Eliashberg engine in `verify.py` (verified against the full-BZ reference to $6.11\times 10^{-16}$ in Section 1), enabling full $N_\omega = 2048$ (and $N_\omega = 4096$) production runs well within the 5-minute budget.
   - Exact old vs. new $81.2\ \mathrm{K}$ ($24\times 24$) numbers across the Matsubara ladder:
     - `Wang_HSE sub_Re` ($t_\perp^z = -0.999\ \mathrm{eV}$): $\lambda_{s_\pm} = 1.3139\ (N_\omega=256) \to 1.1783\ (512) \to 1.1365\ (1024) \to \mathbf{1.1245}\ (2048) \to \mathbf{1.1203}\ (4096)$ (Richardson $1/N_\omega^2$ extrapolation $1.1189$, $N_\omega=2048$ converged to $0.50\%$; on $32\times 32, N_\omega=2048$: **$\lambda_{s_\pm} = 1.1104$**, $E_\gamma^{\mathrm{qp}} = -57.9\ \mathrm{meV}$, $Z_\gamma = 0.213$).
     - `Wang_HSE` ($t_\perp^z = -1.60\ \mathrm{eV}$) `sub_Re`: $\lambda_{s_\pm} = 1.1023\ (256) \to 0.7477\ (512) \to 0.6535\ (1024) \to \mathbf{0.6277}\ (2048)$.
     - `Luo_GGA sub_Re` ($81.2\ \mathrm{K}, N_\omega=2048$): $\lambda_{s_\pm} = \mathbf{0.7429}$ ($24\times 24$) / $\mathbf{0.7408}$ ($32\times 32$); `Luo_GGA full_dyn`: $\mathbf{0.6372}$ ($24\times 24$) / $\mathbf{0.6504}$ ($32\times 32$).

3. **Restated the critical submersion depth directly at $T = 81.2\ \mathrm{K}$ (and updated $116.0\ \mathrm{K}$ for comparison):**
   - **Old (underconverged $116.0\ \mathrm{K}, 24\times 24, N_\omega=256$):** $E_\gamma^{\mathrm{qp,crit}} = -167.0\ \mathrm{meV}$ ($E_\gamma^{\mathrm{bare,crit}} = -639.0\ \mathrm{meV}$).
   - **New ($81.2\ \mathrm{K}, 24\times 24$, `Wang_HSE sub_Re`):** converges monotonically across $N_\omega$: $-145.4\ \mathrm{meV}$ ($N_\omega=512$) $\to -118.6\ \mathrm{meV}$ ($1024$) $\to$ **$E_\gamma^{\mathrm{qp,crit}}(81.2\ \mathrm{K}) = -112.8\ \mathrm{meV}$** ($E_\gamma^{\mathrm{bare,crit}} = -428.4\ \mathrm{meV}$, $t_\perp^{z,\mathrm{crit}} = -1.1218\ \mathrm{eV}$) at $N_\omega = 2048$.
   - **New ($81.2\ \mathrm{K}, 32\times 32, N_\omega=2048$):** **$E_\gamma^{\mathrm{qp,crit}}(81.2\ \mathrm{K}) = -101.9\ \mathrm{meV}$** ($E_\gamma^{\mathrm{bare,crit}} = -408.0\ \mathrm{meV}$, $t_\perp^{z,\mathrm{crit}} = -1.0980\ \mathrm{eV}$), bracketed tightly by $t_\perp^z = -1.05\ \mathrm{eV}$ ($\lambda_{s_\pm}=1.0511$) and $-1.10\ \mathrm{eV}$ ($\lambda_{s_\pm}=0.9979$).
   - **New ($116.0\ \mathrm{K}, 24\times 24, N_\omega=1024$):** $E_\gamma^{\mathrm{qp,crit}}(116\ \mathrm{K}) = -99.6\ \mathrm{meV}$ ($E_\gamma^{\mathrm{bare,crit}} = -374.5\ \mathrm{meV}$).
   - Updated all remaining $116.0\ \mathrm{K}$ and $174.1\ \mathrm{K}$ tables (Groups A, B, C, D, E) to Matsubara-converged $N_\omega = 1024$ and the 4-probe discriminant matrix (Group F) to $32\times 32, N_\omega = 2048$ at $T = 81.2\ \mathrm{K}$ (updated `T_c^FLEX(s_+-)`: `HSE_sub` $181.8 \to 168.5\ \mathrm{K}$, `Luo_sub` $34.7 \to 25.6\ \mathrm{K}$, `Luo_ful` $57.5 \to 4.6\ \mathrm{K}$, `HSE_ful` $1.7 \to 0.0\ \mathrm{K}$ and $T_c^{\mathrm{FLEX}}(d_1)$ $56.1 \to 0.04\ \mathrm{K}$; updated `R_NMR` at $32\times 32, 2048, 81.2\ \mathrm{K}$: `Luo_sub` $3.54$, `HSE_sub` $0.83$, `HSE_ful` $0.06$).

---

## Reviewer Request 2
> *Please remove the Hall-sign "theorem" and the statement that it overturns Ryee et al., or limit them to the exact parameter points tested, because your `compute_boltzmann_probes` gives a positive $R_H = +0.010\ \mathrm{mm}^3/\mathrm{C}$ with no $\gamma$ pocket at $n = 3$ for Luo GGA with $\epsilon_z$ lowered by 0.8 eV, $\Gamma_z/\Gamma_x = 0.5$ and $Z_z/Z_x = 1$, which lies inside the stated range (`verify.py` runs the scattering-ratio and doping sweeps only on the HSE06 model).*

### How Addressed
1. **Removed the "Stoichiometric Bulk Hall-Sign Theorem" and all claims of overturning/refuting Ryee et al. ([arXiv:2310.17465](https://arxiv.org/abs/2310.17465)):**
   - Replaced the theorem framing across `Result`, `Claim`, `Derivation`, `Verification`, and `Comparison` with a **Parameter-Resolved Semiclassical Boltzmann and FLEX Quasiparticle Hall-Sign Analysis**.
   - Explicitly noted that reconciling a $\gamma$-free state with positive experimental $R_H(P) > 0$ does not refute Ryee et al.'s CDMFT Lifshitz scenario, because positive $R_H$ can arise from $\Gamma_z/\Gamma_x < 1$ on crystal-field-shifted dispersions, electron doping, momentum-dependent self-energy reshaping of $\beta$, or non-Fermi-liquid/vertex-corrected transport beyond relaxation-time Boltzmann theory.

2. **Expanded `verify.py` Section 2 to sweep scattering ratios AND doping across ALL three Lifshitz trajectories (not only Wang HSE06) and explicitly reproduced the positive-$R_H$ $\gamma$-free regimes:**
   - Reproduced the reviewer's exact counterexample: `Luo GGA` with $\Delta\epsilon_z = -0.80\ \mathrm{eV}$, $\Gamma_z/\Gamma_x = 0.5$, $Z_z/Z_x = 1.0$, $n = 3.0$ gives $E_\gamma = -250.6\ \mathrm{meV}$, $p_\gamma = 0.0000$, and **$R_H = +0.0103\ \mathrm{mm}^3/\mathrm{C}$** (with band-resolved $\sigma_{xy}(\alpha,\beta) = (-0.1044, +0.1088)$ and $w_z(\alpha,\beta) = (0.031, 0.469)$), and $\Delta\epsilon_z = -1.00\ \mathrm{eV}$ gives **$R_H = +0.0155\ \mathrm{mm}^3/\mathrm{C}$**.
   - Identified additional positive-$R_H$ $\gamma$-free regimes under electron doping: `Wang_HSE` at $n = 3.1, 3.2$ with $(\Gamma_z/\Gamma_x, Z_z/Z_x) = (0.5, 1.0)$ gives **$+0.005, +0.025\ \mathrm{mm}^3/\mathrm{C}$**, and `Luo_dez-0.80` at $n = 3.2$ gives **$+0.013\ \mathrm{mm}^3/\mathrm{C}$** even at uniform scattering $(1.0, 1.0)$.
   - Delimited the exact negative-$R_H$ regime quantitatively: at $n = 3.000$ with $\Gamma_z/\Gamma_x \ge 1$ and $Z_z/Z_x \le 1$, every tested $\gamma$-free point across Path 1 ($\Delta\epsilon_z$), Path 2 ($t_\perp^z$), and Path 3 (GGA$\to$HSE06) gives $R_H < 0$ ($-0.0007$ to $-0.6410\ \mathrm{mm}^3/\mathrm{C}$), and every $\gamma$-free self-consistent FLEX calculation dynamically generates $\langle-\mathrm{Im}\,\Sigma_z\rangle/\langle-\mathrm{Im}\,\Sigma_x\rangle > 1$ (specifically `3.57` on `Luo_dez-0.80 sub_Re` at $116\ \mathrm{K}, N_\omega=1024$, giving $R_H^{\mathrm{FLEX}} = -0.1672\ \mathrm{mm}^3/\mathrm{C}$; $-0.2155$ and $-0.2626\ \mathrm{mm}^3/\mathrm{C}$ on `Wang_HSE sub_Re` and `full_dyn` at $32\times 32, N_\omega=2048, 81.2\ \mathrm{K}$).

---

## Additional Quality & Hygiene Fixes
- Removed four unopened references from `## Sources` so every cited source in `SOLUTION.md` is a directly downloaded and verified arXiv HTML paper (18 papers) plus GitHub Issue `#11949`.
- Included the complete verbatim output of `verify.py` in `SOLUTION.md` (`## Verification`).
