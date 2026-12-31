# Summary of Revisions for PC-002915 (Issue #14921)

This document lists each numbered reviewer request on issue #14921 and details every mathematical, textual, and verification change made in `SOLUTION.md` and `verify.py`.

---

## Request 1: Theorem 5 (Shunt Amplification Ratio & Uniqueness of Strict Minimum)

> *"1. Please correct Theorem 5: with kappa_s = Gamma_a the ratio sqrt(3+2 kappa_a/kappa_s) is about 2.24 and your anchored F_e2/F_NM = 0.8398 implies a DD2-13/DD2-11 ratio of about 2.5, not the 1.741 cited as a match. Please also prove the 'unique strict minimum' or state it as a numerical observation at the chosen parameters."*

### Changes Made
1. **Derived exact finite-$c_b$ Marshak amplification and withdrew the erroneous match to `1.741`:**
   - Derived the closed-form $\tau_a \to 0^+$ ratio for arbitrary finite $c_b > 0$ and $r := \kappa_a/\kappa_s$:
     $$\frac{F_{\rm tot}(0^+)}{F_{\rm NM}} = \sqrt{1 + n_{\rm heavy}(1+r)}\,\frac{1 + \frac{1}{c_b}\sqrt{\frac{r}{3(1+r)}}}{1 + \frac{1}{(1+n_{\rm heavy})c_b}\sqrt{\frac{r(1+n_{\rm heavy}(1+r))}{3(1+r)}}}.$$
   - Clarified that the deep-diffusion limit $\sqrt{1 + n_{\rm heavy}(1+r)}$ holds only when $\sqrt{D_{\rm eff}\Gamma_a} \ll c_b$ (for $c_b = 1/2$, the scattering-dominated limit $r \ll 1$, floor $\sqrt{3} \approx 1.732$ for $n_{\rm heavy}=2$).
   - Reported all values transparently at $\kappa_s = \Gamma_a$ ($r=1, c_b=1/2, n_{\rm heavy}=2$):
     - **Old claim:** Compared the $r\to 0$ floor $\sqrt{3} \approx 1.732$ as "matching" published 3D `DD2-13`/`DD2-11` ratios ($L_{\nu_e}=1.741, L_{\nu_x}=1.755$) while anchoring the model at $\kappa_s = \Gamma_a$ ($F_{e,2}/F_{\rm NM} = 0.8398$).
     - **New corrected result:** At $\kappa_s = \Gamma_a$ ($r=1$), the deep-diffusion formula is $\sqrt{5} = \mathbf{2.2361}$, the exact Marshak $\tau_a\to 0^+$ limit is $\mathbf{2.5251}$, and at $\tau_a = 0.5\,\mathrm{ns}$ the model yields $F_{e,2}/F_{\rm NM} = 0.8398$, implying a 1D-slab `DD2-13`/`DD2-11` ratio $3\times 0.8398 = \mathbf{2.5195}$ (overpredicting the 3D `2510.15028` Fig. 2 ratios $L_{\nu_e}=1.741, L_{\bar\nu_e}=1.563, L_{\nu_x}=1.755, L_{\rm tot}=1.711$). Explicitly withdrew the claim of a numerical match and identified the four physical reasons for the 1D-slab overprediction (finite Layer-1 thickness, preexisting classical $\nu_x$ flux in `DD2-11`, non-equipartition `MB` mixing, and energy-dependent opacities/inner-disk cooling).
2. **Proved variational monotonicity and existence of a strict interior global minimum; stated uniqueness explicitly as a numerical observation:**
   - **Added rigorous self-adjoint variational proof:** Rescaling $\tilde v = v/n_{\rm heavy}$ yields $2\mathcal{E}_k^* = n_{\rm th} F_{\rm tot}(k)$, proving $\frac{dF_{\rm tot}}{d\tau_a} = -\frac{\gamma_{\rm mix}}{n_{\rm th}\tau_a^2}\int_0^\infty (u-\tilde v)^2\,dz < 0$ everywhere on $(0,\infty)$, together with $\Gamma_a\int_0^\infty (n_{\rm th}-n_e(z))\,dz \equiv F_{\rm tot}(\tau_a)$ (strictly decreasing depth-integrated inner-disk $\nu_e$ deficit). Corrected the overclaim that single-point $n_e(0)/n_{\rm th}$ is globally monotonic (noting its shallow boundary-layer dip to $0.3615$ at $\tau_a \ll \tau_{\rm abs}$ before rising to $0.4495$, including $0.3699 \to 0.3744$ between $0.5$ and $50\,\mathrm{ns}$). Also fixed the Marshak boundary-condition sign typo in prose ($F_a = +D_a n_a'(0) = -D_a u_a'(0) = c_b n_a(0)$ for interior $z \ge 0$).
   - **Added rigorous existence proof for a strict interior global minimum:** Proved via exact small-$\tau_a$ ($F_{\rm tot}(0^+)-F_{\rm tot}(\tau_a) = C_{\rm small}\sqrt{\tau_a} + O(\tau_a) > 0$ vs. $e^{-\tau_{\rm adv,2}/\tau_a} = o(\tau_a^m)$) and large-$\tau_a$ ($F_{\rm NM} - F_{e,2}(\tau_a) = C_{\rm large}/\tau_a + O(\tau_a^{-3/2}) > 0$) asymptotics that $F_{e,2}(\tau_a)$ attains a strict interior global minimum on $(0,\infty)$ strictly below both endpoints for all positive parameters.
   - **Uniqueness relabeled as numerical observation:** Explicitly stated that **uniqueness** (a single interior critical point) is *not* analytically proved, and instead reported it as a numerical observation verified at the chosen parameters ($\tau_{\rm abs}=150\,\mathrm{ns}, \kappa_s=\Gamma_a, \tau_{\rm adv,2}=30\,\mu\mathrm{s}$, single minimum $F_{e,2}/F_{\rm NM} = 0.4634$ at $\tau_a^* = 8.06\,\mu\mathrm{s}$ [$8064.0\,\mathrm{ns}$]) and across a 70-point $(\kappa_a/\kappa_s, \tau_{\rm adv,2}/\tau_{\rm abs}, n_{\rm heavy})$ parameter grid using a column-scaled, numerically stabilized solver in `verify.py`.

---

## Request 2: Audit 1 (Include All LR Rows of arXiv:2510.15028 Table I and Restrict/Withdraw Conclusion)

> *"2. Please revise Audit 1 to include the LR rows of Table I of arXiv:2510.15028, which give changes in M(Ye<0.25) of about -37% for DD2-FFI and +55% for SFHo-11, and restrict or withdraw the conclusion accordingly."*

### Changes Made
- **Embedded and tabulated ALL 17 rows (both LR and SR)** of Table I of `arXiv:2510.15028` (including `t_coll - t_merg`) in both `SOLUTION.md` and `verify.py` (previously only the 8 SR rows were included in Audit 1, and only 12 rows were stored in `verify.py`, omitting all 4 `SFHo-*` LR rows and `DD2-FFI` LR).
- **Old vs. New Audit 1 numbers ($\Delta M_{Y_e<0.25}$ relative to resolution-matched `-NM`):**
  - `DD2-FFI`: **Old (SR only):** $-0.8\%$ $\rightarrow$ **New (LR & SR):** **$-37.3\%$ (LR)**, **$-0.8\%$ (SR)**.
  - `SFHo-11`: **Old (SR only):** $+4.8\%$ $\rightarrow$ **New (LR & SR):** **$+54.8\%$ (LR)**, **$+4.8\%$ (SR)**.
  - `SFHo-FFI`: **Old (SR only):** $+64.6\%$ $\rightarrow$ **New (LR & SR):** **$-23.5\%$ (LR)**, **$+64.6\%$ (SR)**.
  - `SFHo-13`: **Old (SR only):** $+43.0\%$ $\rightarrow$ **New (LR & SR):** **$+15.4\%$ (LR)**, **$+43.0\%$ (SR)**.
  - `DD2-11`: $+143.6\%$ (LR), $+154.1\%$ (SR).
  - `DD2-13`: $+7.4\%$ (LR), $+20.8\%$ (SR).
  - `DD2-13-slow` (LR): $+95.7\%$ vs `DD2-NM` LR ($+82.3\%$ vs `DD2-13` LR).
- **Restricted and withdrew overbroad conclusions:**
  - **Withdrew** the previous SR-only characterization of `SFHo-11` as showing only a small ($+4.8\%$) absolute $M_{<0.25}$ shift: in `SFHo`, LR and SR disagree by $28\text{--}88$ percentage points, tightly tracking stochastic shifts in BH collapse time $t_{\rm coll}-t_{\rm merg}$, so Table I does not establish a resolution-converged absolute $\Delta M_{<0.25}$ for `SFHo`.
  - **Restricted** resolution-robust conclusions to what holds across all 17 rows: (a) universal high-$Y_e$ ($Y_e \ge 0.25$) mass depletion across **all 13 mixing runs** ($-20.9\%$ to $-71.2\%$), and (b) consistent DD2 ordering in which `DD2-FFI` produces no absolute $M_{<0.25}$ increase at either resolution ($-37.3\%$ LR, $-0.8\%$ SR) despite rising $f_{<0.25}$ fractions.

---

## Request 3: Theorem 3 Corollary 1, Theorem 4 (Pair Annihilation), and Part IV Relabeling

> *"3. Please prove or drop the premise that QKE-noDC relaxes to exact equipartition (Theorem 3, first corollary), remove pair annihilation from the processes that can sustain a nonzero Ye rate (Theorem 4), and relabel the Part IV 'envelope bounds' as model estimates at chosen parameters."*

### Changes Made
1. **Theorem 3, First Corollary (Dropped unproved `QKE-noDC` exact-equipartition premise):**
   - **Old claim:** Asserted that `QKE-noDC` relaxes to exact equipartition $|\delta f_e^{\rm noDC}| = \frac{2}{3}|f_e^{\rm cl}-f_x^{\rm cl}|$, proving $|\delta f_e^{\rm noDC}|/|\delta f_e^{\rm fullC}| \ge (\Gamma_e+2\Gamma_x)/(3\Gamma_x)$.
   - **New revised statement:** Dropped the false premise that `QKE-noDC` relaxes to exact equipartition. Explicitly noted that under off-diagonal damping alone ($\Gamma_{ab}=(\Gamma_a+\Gamma_b)/2$), $\frac{d}{dt}\overline{\operatorname{Tr}(\varrho^2)} = -4\sum_{a<b}\Gamma_{ab}\overline{|S_{ab}|^2} = -2\sum_{a<b}(\Gamma_a+\Gamma_b)\overline{|S_{ab}|^2} \le 0$ allows *any* linearly CFI-stable diagonal state as a fixed point—matching both arXiv:2610.36486 Fig. 8 (where `QKE-noDC` halts short of $1/3$ in several panels) and our own `verify.py` Test 2 (where exact 3-flavor equipartition gives $\delta f_e^{\rm eq} = -0.1400$ [$9.85\times |\langle\delta f_e^{\rm fullC}\rangle|$] while `QKE-noDC` overshoots to $\delta f_e^{\rm noDC} = -0.1653$ [$11.63\times$]). Restated Corollary 1 strictly as a **conditional comparison against exact 3-flavor equipartition** $|\delta f_e^{\rm eq}| = \frac{2}{3}|f_e^{\rm cl}-f_x^{\rm cl}|$ (e.g., operator-split equipartition BGK closures, or any closure achieving fraction $\eta_{\rm mix}$ of equipartition), where $|\delta f_e^{\rm eq}|/|\langle\delta f_e^{\rm fullC}\rangle| \ge (\Gamma_e+2\Gamma_x)/(3\Gamma_x)$ is strictly proved.
2. **Theorem 4 (Removed pair annihilation and audited all Standard Model weak reactions):**
   - **Old claim:** Listed "non-CC collision channels (pair annihilation / LFE / ILD, as in `2604.06404` Fig. 12)" as processes capable of sustaining a nonzero steady-state $\dot Y_e$ in a vacuum-free periodic box.
   - **New revised statement:** Removed pair annihilation (and LFE/LFC/ILD) from the list of processes that can sustain nonzero $\langle\dot Y_e\rangle$ in a periodic vacuum-free QKE! Explicitly audited all 21 Standard Model weak reactions across all interaction categories in `arXiv:2610.36486` Table I (in both `SOLUTION.md` and `verify.py`):
     - Pair production/annihilation ($e^- + e^+ \leftrightarrow \nu_a + \bar\nu_a$) strictly conserves $n_{e^-} - n_{e^+} = n_b Y_e$ and $n_{\nu_e} - n_{\bar\nu_e}$ separately, contributing **identically zero** to $\dot Y_e$.
     - Every Standard Model weak reaction (electronic CC, PP, ES/IS, muonic CC, LFE, LFC, ILD) strictly satisfies $\Delta L_e = \Delta(n_{e^-}-n_{e^+}) + \Delta(n_{\nu_e}-n_{\bar\nu_e}) = 0$, so Theorem 4 actually holds for **all** Standard Model collision channels.
     - Sustaining nonzero $\langle\dot Y_e\rangle$ strictly requires open-boundary advection $\nabla\cdot(\mathbf{F}_{\nu_e}-\mathbf{F}_{\bar\nu_e})\neq 0$, $H_{\rm vac}\neq 0$, or lepton-flavor-violating (non-SM / non-$L_e$-conserving approximate) collisions.
3. **Part IV Relabeling ("Envelope Bounds" $\rightarrow$ "Model Estimates at Chosen Parameters"):**
   - Replaced every occurrence of "envelope bounds" in `SOLUTION.md` (`Result`, `Derivation`, `Verification`, `Comparison with known results`) and `verify.py` with **model estimates at chosen parameters**, explicitly listing all fixed spectral, cross-section, fluence, opacity-ratio, and survival-probability inputs and caveats.

---

## Additional Source-Verification Fixes Caught During Revision
- **`MB` acronym correction:** Fixed the expansion of `MB` from "Maxwell–Boltzmann" to **"many-body"** (matching arXiv:2510.15028 Sec. II.B: "`MB` (short for many-body)").
- **Exact figure-number corrections verified directly from arXiv LaTeX sources:**
  - `arXiv:2503.11758`: `4hist.pdf` corrected from Fig. 5 to **Fig. 7** (Supplemental Material).
  - `arXiv:2610.36486`: `Q1.pdf` (`QKE-fullC` / `QKE-noDC` / `Classical` populations) corrected from Fig. 9 to **Fig. 8** (with Fig. 9 cited specifically for surviving coherences `Q2.pdf`).
  - `arXiv:2604.06404`: `ye_dot_attenuated.pdf` corrected from Fig. 12 to **Fig. 14**.
- **Pre-`/recheck` adversarial audit fixes:** Corrected two sign typos in Theorem 6B ($+P(\rho_x)$ and $P(\alpha) = (\alpha-1)(\xi_--1)$), corrected the missing factor of $2$ in the Theorem 3 `QKE-noDC` purity-decay rate ($-4\sum_{a<b}\Gamma_{ab}\overline{|S_{ab}|^2}$), refined $\tau_a^*$ via `minimize_scalar` to $8.06\,\mu\mathrm{s}$ ($8064.0\,\mathrm{ns}$) and the $n_e(0)/n_{\rm th}$ boundary-layer dip to $0.3783 \to 0.3615$ at $0.053\,\tau_{\rm abs}$, corrected the `DD2-13-slow` LR vs. `DD2-13` LR rounding to $+82.3\%$, expanded the `verify.py` SM reaction audit to all 21 reactions in `2610.36486` Table I, fixed `arXiv:1901.01410` section numbering (`Sec. VI.B.1–VI.B.3`) and `arXiv:2604.06404` equation references (`Eqs. 7 and 10`), and ensured all 16 bibliography entries are genuinely cited in the body text.
- **Verification runtime:** Standalone `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network/external files) passes all assertions cleanly under `python3 -W error` from `/tmp` in **$10.36\,\mathrm{s}$** (exit code `0`).
