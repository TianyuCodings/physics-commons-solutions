# Revision Summary for PC-005921 (Issue #11959)

This document summarizes all revisions made to `/workspace/submission/PC-005921/SOLUTION.md` and `/workspace/submission/PC-005921/verify.py` in response to the three review requests on Physics Commons Issue `#11959`, together with additional mathematical and citation hygiene fixes identified during re-audit.

---

## Reviewer Request 1: Attribution of Theorem 3 (Eqs. D13–D14) to Drake & Lee (1977) and `arXiv:1712.09599` Eq. 38

**Reviewer request:**
> Please attribute Theorem 3 (Eqs. D13 and D14) to Drake and Lee (1977). Substituting `J_III` into your matching condition gives `gamma = k_y (B_y0/B0) v_the d_e^2 Delta' / (2 sqrt(pi) lambda)`, with all `beta_i` and `tau` dependence cancelling, which is the classic collisionless tearing rate (restated as Eq. 38 of `arXiv:1712.09599`, small ion correction neglected). Present it as a recovery of that result, limit any new claim to what goes beyond it (for example your argument and gyrokinetic check that it still holds when the inner layer is thinner than `rho_e`), and update the summary, comparison table and `d_e`-to-`rho_e` wording to match.

**Exact changes made:**
1. **Explicit attribution & exact algebraic identity (`## Result`, `## Derivation` Sec. 4, `## Comparison with known results`):**
   - Added Eq. `(D13b)` explicitly showing that substituting $J_{\rm III}(\beta_i,\tau) = \sqrt{\pi(1+\tau)/[2+\beta_i(1+1/\tau)]}$ into the matching condition $\Delta'\lambda/2 = (\Lambda/\hat d_e) J_{\rm III}$ cancels all $\beta_i$ and $\tau$ dependence identically and yields the classic **Drake & Lee (1977)** collisionless tearing growth rate:
     $$\gamma = \frac{k_y (B_{y0}/B_0)\, v_{the}\, d_e^2\, \Delta'}{2\sqrt{\pi}\,\lambda},$$
     restated as Eq. (38) of Baalrud, Bhattacharjee & Daughton (2018, `arXiv:1712.09599`), neglecting the small ion correction $\alpha = \sqrt{T_e m_e/(T_i m_i)}$ (which is further gyroaveraged out by $\Gamma_{0i} \to 0$ in the sub-ion-Larmor ordering $k_\perp\rho_i \gg 1$).
   - Renamed Derivation Sec. 4 from *"Theorem 3 — Regime III: High-$\beta_e$ Exact Collisionless Gyrokinetic Electron-FLR Tearing"* to *"Regime III (Sub-$\rho_e$ Gyrokinetic Recovery of Drake & Lee 1977): High-$\beta_e$ Electron-FLR Tearing"*, keeping equation tags `(D13)`–`(D14)` for continuity and presenting `(D13)`–`(D14)` explicitly as a **recovery** of Drake & Lee (1977).
2. **Scope of novel claim strictly narrowed:**
   - Limited the new claim in Regime III strictly to what goes beyond Drake & Lee (1977) and `arXiv:1712.09599`:
     - Analytical gyrokinetic demonstration from the $3\times 3$ operator (Eq. D2) and zero-closure linear gyrokinetic eigenvalue check showing that Drake & Lee's (1977) rate **still holds when the thermal inner layer is thinner than $\rho_e$** ($\delta_{th} \simeq \Lambda\hat\rho_e/\beta_e \ll \hat\rho_e$, e.g. $\delta_{th}/\hat\rho_e = 8.80\times 10^{-5}$ at $\beta_e=64, \hat\rho_e=0.0025$, converging to `+1.53%`), because full electron gyroaveraging ($J_0, J_1$) smears the coupled $(\delta\phi, \delta B_\parallel)$ Schur-complement response over $x \sim \rho_e \gg \delta_{th}$ while leaving smooth constant-$A_\parallel(0)$ unattenuated ($J_0(k_x=0)=1$).
     - Demonstration that in sub-ion-Larmor turbulence this electron-FLR decoupling **reverses** the Regime II ($\delta B_\parallel$ perpendicular-electron-inertia) suppression, and — when matched to the sub-ion outer-region KAW equation retaining $-\Lambda^2\psi/f^2$ (Eqs. D3–D5) — yields the KAW-normalized fastest-growing mode formulas Eq. `(D14)`.
     - Exact Hamiltonian 2-field arbitrary-$(\beta_i,\tau)$ full-FLR gyrofluid closure (`FullGF`) bridging Regimes I–III without ad hoc $d_{\rm eff}$.
3. **Corrected `d_e`-to-`rho_e` wording everywhere:**
   - **Old wording:** *"completely replacing $d_e$ by $\rho_e$ with effective scale $d_{\rm eff}^{\rm GK} = (\sqrt{\pi}/2)\rho_e$"*, *"now controlled by $\rho_e$ rather than $d_e$"*, *"replaces $d_e$ by $d_{\rm eff}^{\rm GK}$"*.
   - **New wording:** Clarified throughout (`## Result`, `## Derivation`, `## Comparison with known results`, and `#10552` resolution) that in **physical units** the recovered rate is still Drake & Lee's $v_{the} d_e^2$ formula (with all explicit $\beta_i, \tau$ dependence cancelling); the appearance of $\hat\rho_e = \sqrt{\beta_e}\hat d_e$ in Eq. `(D14)` arises strictly from normalizing $\gamma_{\rm DL}$ to the local sub-ion KAW rate $\omega_{\rm KAW}(\lambda) = v_{A\lambda}\rho_{\rm eff}/\lambda^2$, because $\rho_{\rm eff} \to d_i$ saturates at $\beta_e \gg 1$ while $v_{the} d_e^2 / (v_A d_i) = \rho_e$. Relative to isothermal ERMHD's KAW-normalized matching condition ($\psi'(0^+)/\psi(0) = (\pi/2)\Lambda/\hat d_e$), the recovered Drake–Lee rate corresponds to an effective KAW-normalized matching scale $d_{\rm eff}^{\rm KAW} \equiv (\pi/2)d_e/J_{\rm III} \to (\sqrt{\pi}/2)\rho_e = 0.886227\,\rho_e$ (and `FullGF` yields $d_{\rm eff}^{\rm GF} \to \rho_e/\sqrt{2}$, differing by the isothermal-vs-kinetic factor $\sqrt{2/\pi} = 0.7979$).
4. **Comparison table & `## Sources` updated:**
   - Added a dedicated row for **Drake & Lee (1977) / Baalrud, Bhattacharjee & Daughton (2018, `arXiv:1712.09599` Eq. 38)** in `## Comparison with known results` and updated the **This Work** row to match.
   - Added `arXiv:1712.09599` (opened directly) to `## Sources`.
5. **Verification (`verify.py` Block 3):**
   - Added an explicit machine-precision assertion (`max_rel_err = 2.81e-16 < 1e-14`) verifying Eq. `(D13)` $\equiv$ Drake & Lee (1977) / `arXiv:1712.09599` Eq. (38) across six $(\beta_i, \tau)$ points.
   - Added explicit $\delta_{th}/\hat\rho_e$ diagnostics (`6.30e-04` down to `8.80e-05`) in the high-$\beta_e$ zero-closure GK convergence table.

---

## Reviewer Request 2: Correction of 3D Raw Inverse-Transfer Boost Statements (`>2x` / "doubles" $\to$ `1.81x` peak, `1.52x` average)

**Reviewer request:**
> Please correct the statements that 3D raw inverse transfer is boosted by more than `2x`, or doubles, under Regime III electron FLR. Against the ERMHD sheet run with the same initial condition, your Block 7 output gives `8.423/4.651 = 1.81x` at peak and `4.223/2.776 = 1.52x` on average. A factor above `2` appears only against the isotropic-KAW ERMHD run, which differs in both initial condition and model.

**Exact changes made:**
1. **Old numbers / statements removed:**
   - `## Result` (bullet 3): removed *"boosted $>2\times$ in Regime III (`FullGF` $\beta_e=10$)"*.
   - `## Comparison with known results` (`#10552` resolution item 2): removed *"doubles under Regime III electron FLR (`FullGF` $\beta_e=10$)"*.
2. **New exact numbers / statements (all from Block 7 of `verify.py`):**
   - Against the **same-initial-condition** `ERMHD` sheet run, Regime III electron FLR (`FullGF`, $\beta_e=10$) increases 3D raw inverse transfer by **`1.81x` at peak** (`8.423e-03 / 4.651e-03`) and **`1.52x` on average** (`4.223e-03 / 2.776e-03`).
   - Against the **same-initial-condition** Regime II `EMHD` sheet run ($\alpha_\beta=1.0$), Regime III `FullGF` is `2.15x` at peak (`8.423e-03 / 3.917e-03`) and `1.67x` on average (`4.223e-03 / 2.526e-03`), while Regime II `EMHD` suppresses raw inverse transfer to `0.84x` at peak / `0.91x` on average relative to `ERMHD` sheet.
   - Against the **same-model** (`ERMHD`) isotropic-KAW run, the aligned 3D sheet increases raw inverse transfer by `1.17x` at peak (`4.651e-03 / 3.977e-03`) and `1.36x` on average (`2.776e-03 / 2.034e-03`).
   - Explicitly noted that a factor above `2x` in both peak and average (`2.12x` peak, `2.08x` average) occurs **only** when comparing `FullGF` Sheet against `Iso-KAW ERMHD`, which differs in both initial condition and model.
3. **Verification (`verify.py` Block 7):**
   - Added explicit printed ratio lines and assertions for the same-initial-condition comparisons (`1.81x` peak, `1.52x` average for `FullGF/ERMHD Sheet`), separately from the same-model IC comparison (`1.17x` peak, `1.36x` average) and the explicitly labeled cross-IC/cross-model ratio.

---

## Reviewer Request 3: Removal of Claim to Resolve an "Unexplained" Large-$\Delta'$ Discrepancy in Granier et al. (`arXiv:2311.01539`)

**Reviewer request:**
> Please remove or reword the claim that you resolve an unexplained large-`Delta'` discrepancy with Attico et al. reported by Granier et al. (`arXiv:2311.01539`). Their paper already attributes the mismatch to their case being outside the regime of validity of that theory, and your benchmark reproduces their numerical growth-rate ratio (`1.834` against `1.828`) without by itself showing why the theory gives `3.175`.

**Exact changes made:**
1. **Old statements removed:**
   - `## Result` (bullet 1, Regime II): removed *"Correcting Boldyrev & Loureiro 2019 PRL and Attico et al. 2000"* (kept only Boldyrev & Loureiro 2019 PRL, whose Eqs. 10–17 we directly opened and analyzed) and removed *"and the unexplained large-$\Delta'$ discrepancy with Attico et al. (2000) reported by Granier et al. (2024, PoP) for $\tau=100$"*.
   - `## Which open part`: removed *"Attico et al. 2000"* from the list of works whose outer-region term we directly correct (since we did not open the paywalled Attico et al. 2000 paper directly).
   - `## Comparison with known results`: removed *"large-$\Delta'$ discrepancy with Attico 2000 unexplained ($1.83$ vs. $3.175$)"* in the Granier et al. (2024) row and *"resolves ... Granier+24"* in the **This Work** row.
2. **New accurate wording (`## Result`, `## Verification`, `## Comparison with known results`, `verify.py` Block 2):**
   - Accurately reports that Granier et al. (`arXiv:2311.01539`, Sec. III.C) already explicitly attribute the mismatch between their numerical ratio (`6.60/3.61 = 1.828`) and Attico et al.'s (2000) pure-EMHD scaling (`3.175`) to their simulation parameters lying outside the regime of validity of Attico et al.'s asymptotic theory.
   - Presents our Porcelli-equilibrium IKAW calculation honestly as an **independent solver validation benchmark** reproducing Granier et al.'s numerical growth-rate ratio to `0.3%` (`1.8338` vs. `1.8283`, with `g1 = 3.5094` vs. `3.61` and `g2 = 6.4356` vs. `6.60`), noting factually that their two $\tau=100$ cases have finite $\beta_i = 2.0 \to 0.5$ ($\alpha_\beta = 0.5 \to 0.2$, IKAW rather than pure EMHD $\alpha_\beta=1$) and $O(1)$ skin depths $d_e = 0.22 \to 0.44$.

---

## Additional Audit Fixes (Mathematical Typos, Citation Hygiene, Runtime Optimization)

1. **Eq. `(D7)` two algebraic typos fixed (verified in `verify.py` Block 1):**
   - Sinusoidal prefactor: corrected $\sqrt{3/2}\,\pi^{-2/3} J_{\rm I}(\tau)^{-2/3}\hat d_e^{2/3}$ (which was missing $2^{1/3}$) to the exact matched-asymptotic expression $\frac{\sqrt{6}}{(2\pi)^{2/3}} J_{\rm I}(\tau)^{-2/3}\hat d_e^{2/3} = 0.719376\,J_{\rm I}(\tau)^{-2/3}\hat d_e^{2/3}$ (yielding $\sqrt{6}/\pi^{4/3} = 0.532365$ at $J_{\rm I}=\pi/2$, matching `#10552`, and $\frac{\sqrt{6}}{2^{2/3}\pi}\hat\rho_e^{2/3} = 0.491178\,\hat\rho_e^{2/3}$ at $J_{\rm III}=\sqrt{\pi/\beta_e}$).
   - Harris subleading correction: corrected $\frac{3}{2^{5/3}} J_{\rm I}(\tau)^{-2/3}\hat d_e^{2/3}$ to the exact value $\frac{3}{2} J_{\rm I}(\tau)^{-2/3}\hat d_e^{2/3}$ (at $\tilde k_{\max} = (\hat d_e/J_{\rm I})^{1/3}$), verified via high-precision shooting in Block 1.
2. **Eqs. `(D8)` and `(D10)` derivation steps tightened:**
   - Made the cancellation of the $(1-M_0)X_1 \simeq X_1/(2z_e^2)$ term between Rows 1 and 2 of Eq. `(D2)` explicit in Eq. `(D8)`, and corrected the rescaling typo $\hat\phi = \tilde\phi/\Lambda$ to the exact $\hat\phi = \hat d_e\tilde\phi$ in Eq. `(D10)`.
3. **Citation & opened-sources hygiene (`## Sources`):**
   - Opened and added `arXiv:1712.09599` (Baalrud, Bhattacharjee & Daughton 2018), `arXiv:1406.6456` (Numata & Loureiro 2015), and `arXiv:2009.02828` (Meyrand et al. 2021) directly to `## Sources`; corrected Granier et al. (2024) IKAW equation reference from `Eqs. 22–23` to `Sec. II.C, Eqs. 19–20`; removed unused/paywalled-only entry (Betar & Del Sarto 2025) from `## Sources`.
4. **Runtime optimization in `verify.py` (bit-identical transforms, default-env safe):**
   - Set `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, and `NUMEXPR_NUM_THREADS` to `"1"` (via `os.environ.setdefault`) prior to `import numpy`, preventing BLAS over-threading on high-core hosts.
   - Replaced scalar `np.fft` loops in `FastKAW2D.rhs_nl` and `FastKAW3D.rhs_nl` with single-threaded batched `scipy.fft.irfft2`/`irfftn` plus `dt`-cached RK4 linear operators, and parallelized the independent PDE runs in Blocks 5–7 across `ProcessPoolExecutor(max_workers=min(5, os.cpu_count() or 1))` (`<= 5` total threads). Total default-environment runtime from `/tmp` under `python3 -W error -u` dropped from `255.9 s` (`234.6 s` without thread caps) to **`54.3 s`** with identical physics, grids, timesteps, and outputs.
