# Changes Made in Revision of PC-006706 (Issue #11973)

This revision addresses all three reviewer requests from Physics Commons issue `#11973` (`pc-intake:revision-1`), together with minor citation/equation-number cleanups verified directly against downloaded arXiv LaTeX sources (`/workspace/work/PC-006706/literature.md`).

---

## Request 1: Suite D2 Ablation Attribution & Baseline Propagator Transparency

**Reviewer request:**
> Please report which change produces the Suite D2 improvement: using your own verify.py, keeping the box kernel and only removing the 1/(2π) from the rate of Liu et al. (their Eq. (6), τ = 2π/√(AB)) gives RelL1(n)/RelL1(F) = 0.057/0.067, against 0.089/0.118 with the published rate and 0.051/0.064 for DS-3fBGK, while your continuous kernel with the published rate gives 0.085/0.115; please restate the −42.6%/−46.2% claim as coming mainly from the shorter relaxation time rather than from the new kernel or propagator, and note that the baseline is run through your own capped-step propagator.

**Changes made:**
1. **Added a full 2×3 kernel × rate ablation matrix and a propagator-control table to `verify.py` (Part 6) and `SOLUTION.md` (`## Result`, `## Verification`, `## Comparison with known results`):**
   - Verified every reviewer number exactly (all 3-flavor entries run via `ds3f_propagator`):
     | Variant | `RelL1(n)` | `RelL1(F)` | `L1(f_ang)` | Change vs `box + sqrt(AB)/(2pi)` |
     |---|---|---|---|---|
     | `box + sqrt(AB)/(2pi)` (Liu+25 Eq. 6 rate, capped prop) | `0.08871` (`0.089`) | `0.11804` (`0.118`) | `0.02515` | baseline |
     | `power0.5 + sqrt(AB)/(2pi)` (continuous kernel only) | `0.08472` (`0.085`) | `0.11495` (`0.115`) | `0.02460` | `-4.5% / -2.6%` |
     | `box + sqrt(AB)` (remove `1/(2pi)` only) | `0.05731` (`0.057`) | `0.06719` (`0.067`) | `0.01644` | **`-35.4% / -43.1%`** (**83.1% / 93.3%** of total gain) |
     | `box + sigma_lobe` | `0.05398` (`0.054`) | `0.06610` (`0.066`) | `0.01568` | `-39.2% / -44.0%` |
     | `power0.5 + sqrt(AB)` | `0.05263` (`0.053`) | `0.06366` (`0.064`) | `0.01559` | `-40.7% / -46.1%` |
     | `power0.5 + sigma_lobe` (`DS-3fBGK`) | `0.05093` (`0.051`) | `0.06355` (`0.064`) | `0.01512` | **`-42.6% / -46.2%`** (kernel adds `-5.6% / -3.9%` at `sigma_lobe`) |
2. **Restated the Suite D2 claim throughout `SOLUTION.md`:** Explicitly stated in `## Result`, `## Derivation`, `## Verification`, and `## Comparison with known results` that the $-42.6\% / -46.2\%$ Suite D2 improvement comes predominantly from the **shorter relaxation time** (removing the $1/(2\pi)$ factor in Liu et al. Eq. (6), accounting for $83.1\%$ of $\mathrm{Rel}L_1(n)$ and $93.3\%$ of $\mathrm{Rel}L_1(F)$ gain), with smaller incremental contributions from the lobe-angle factor and the continuous kernel.
3. **Explicitly stated baseline propagator & added propagator-control tests:** Noted in every Suite D2 and Suite D1 comparison that `3f_box` is evaluated through our own capped-step propagator `ds3f_propagator`, and added Part 6(b) comparing `ds3f_capped`, `expl_euler` (`0.08846/0.11763` for `box+nm_2pi`, `0.05149/0.06447` for `DS-3fBGK`), `liu25_sec4_semi` (`0.08879/0.11818`), and `naive_impl_1st` (showing $<1.5\%$ accuracy variation across propagators because Suite D2 is non-stiff with $\max\Delta t\cdot r \le 0.141$, while naive implicit already leaks $\max|\Delta L| = 4.0\times 10^{-5}$).
4. **Added complementary ablations on Suites A, B (`Coll-3f`), and C:** Documented honestly that on the asymptotic-state benchmarks (Suites A, C, `MuonAsym-3f`, `MultiCross-3f`) the continuous kernel drives $\sim 100\%$ of the error reduction (since $2\pi$ cancels as $t\to\infty$), whereas on finite-time collisional `Coll-3f` both removing $1/(2\pi)$ (`0.04612 -> 0.03831`) and the continuous kernel (`0.04612 -> 0.03998`) contribute roughly equally to `Final L1(f) = 0.03429`.

---

## Request 2: Correct Lorentz Transformation Claim for $\sigma_{\rm Lor}$ & Published Rate Factor $1/(2\pi)$ in LSA

**Reviewer request:**
> Please remove or correct the statement that σ_Lor is Lorentz invariant (or covariant): J₊·J₋ is a scalar, but A and B are time components of J₋ and J₊, so J₊·J₋/√(AB) changes under a boost; also note in the linear-stability comparison that the published rate is √(AB)/(2π), not √(AB), so its mean ratio to the linear growth rate is about 0.23 rather than 1.43 (the quoted spread is unaffected).

**Changes made:**
1. **Removed all Lorentz-invariance / covariance claims for $(-g_{\mu\nu}J_+^\mu J_-^\nu)/\sqrt{AB}$ and renamed $\sigma_{\rm Lor}^{ij} \to \sigma_{\rm lobe}^{ij}$** (and `rate_model="lorentz"` $\to$ `rate_model="lobe"` in `verify.py`).
2. **Added exact derivation & numerical Lorentz-boost verification (`verify.py` Part 1 Check 8, `SOLUTION.md` Sec. 3):**
   - Explicitly showed algebraically and verified numerically under a relativistic boost $\mathbf{V} = (0.2, -0.1, 0.5)c$ ($|\mathbf{V}| = 0.548c$) that:
     - $J_+^\mu, J_-^\mu$ transform as exact 4-vectors (error $5.55\times 10^{-17}$) and $-g_{\mu\nu}J_+^\mu J_-^\nu$ is a genuine Lorentz scalar (rel err $5.02\times 10^{-16}$);
     - The frame-component ratio $(-g_{\mu\nu}J_+^\mu J_-^\nu)/\sqrt{J_+^0 J_-^0}$ is **NOT Lorentz invariant**, changing by **$+16.76\%$** in exact agreement with the analytic boost factor $[\gamma\sqrt{(1-\mathbf{V}\cdot\bar{\mathbf{v}}_+)(1-\mathbf{V}\cdot\bar{\mathbf{v}}_-)}]^{-1}$ (mismatch $6.66\times 10^{-16}$);
     - From the exact two-beam FFI dispersion relation $(J_+\cdot\tilde K)(J_-\cdot\tilde K) + (J_+\cdot J_-)^2 = 0$ (verified to $2.22\times 10^{-16}$), $\sigma_{\rm lobe}^{ij}$ is the rest-frame maximum temporal growth rate $\operatorname{Im}\omega$—which is inherently frame-dependent—whose coordinate-invariant **comoving fluid-frame** scalar expression is $\sigma_{\rm lobe}^{ij}(u) = (-g_{\mu\nu}J_+^\mu J_-^\nu)/\sqrt{(-u_\alpha J_+^\alpha)(-u_\beta J_-^\beta)}$ (verified invariant under joint boost of $(J_\pm^\mu, u^\mu)$ to $1.64\times 10^{-16}$);
     - For completeness, also tested the pure-neutrino-field Lorentz scalar $\sqrt{-g_{\mu\nu}J_+^\mu J_-^\nu}$ (boost-invariant to $1.67\times 10^{-16}$).
3. **Corrected Part 2 (14-regime LSA comparison) to include Liu et al.'s actual published rate $\sqrt{AB}/(2\pi)$:**
   - **Old:** Reported only unscaled $\sqrt{AB}/\sigma_{\rm LSA} = 1.43 \pm 0.61$ (CV $42.7\%$, span $3.99\times$) as the "published" scaling.
   - **New:** Explicitly reports **all four** rates in the Part 2 table and summary:
     - Published Liu et al. (2025, Eq. (6)) $\sqrt{AB}/(2\pi) / \sigma_{\rm LSA}$: **$0.228 \pm 0.097$** ($\approx 0.23 \pm 0.10$, CV $42.7\%$, span $3.99\times$)
     - Unscaled $\sqrt{AB} / \sigma_{\rm LSA}$: **$1.434 \pm 0.612$** ($\approx 1.43 \pm 0.61$, CV $42.7\%$, span $3.99\times$)
     - Pure Lorentz scalar $\sqrt{-J_+\cdot J_-} / \sigma_{\rm LSA}$: **$1.295 \pm 0.259$** ($\approx 1.30 \pm 0.26$, CV $20.0\%$, span $2.05\times$)
     - Comoving two-beam lobe-angle rate $\sigma_{\rm lobe} / \sigma_{\rm LSA}$: **$1.211 \pm 0.070$** ($\approx 1.21 \pm 0.07$, CV $5.8\%$, span $1.22\times$).

---

## Request 3: Honest Reframing of Suite D1 Heating Tests & Title Consistency

**Reviewer request:**
> Please present the supernova heating numbers as illustrative tests on hand-written analytic profiles (1.1 ms, fixed background, no reference solution), or show how those profiles were calibrated to specific published snapshots or progenitors; as it stands, “calibrated”, “realistic” and “reproduces the physical accretion-rate heating bifurcation” are not supported, and the title (“no CCSN runs”) should agree with the text.

**Changes made:**
1. **Removed all unsupported CCSN/calibration claims from `SOLUTION.md` and `verify.py`:**
   - Removed every instance of `"calibrated"`, `"realistic"`, `"reproduces the physical accretion-rate heating bifurcation"`, and uncalibrated stellar progenitor mass labels (`9–11.2 M_sun-like`, `20–25 M_sun-like`).
   - Renamed the hand-written profiles in `verify.py` (`build_ccsn_profile` $\to$ `build_analytic_spherical_profile`, `low_accretion` / `high_accretion` $\to$ `profile_A_cool_mantle` / `profile_B_hot_mantle`, `solve_spherical_ccsn` $\to$ `solve_spherical_analytic_transport`).
2. **Reframed Suite D1 transparently as an illustrative sensitivity and numerical stability/conservation test:**
   - Stated explicitly in `## Result`, `## Claim`, `## Which open part`, `## Derivation` Sec. 4, `## Verification` Part 7, and `## Comparison with known results` that Suite D1 evolves two **hand-written analytic thermodynamic profiles for $1.1\,\mathrm{ms}$ on frozen backgrounds with simplified weak opacities, no hydrodynamics, and no resolved QKE or coupled RHD reference solution**.
   - Added explicit verification of pointwise $f \in [0, 1]$ and lepton-number conservation ($\max\text{ rel }|\Delta L_i| = 7.82\times 10^{-16}$) across all Suite D1 runs, plus a mini kernel-vs-rate sensitivity check on Profile B confirming that the $2.36$ percentage-point difference between `3f_box` (`-23.02%`) and `ds3f` (`-25.38%`) arises from kernel shape in this stiff regime—while explicitly framing it as **closure sensitivity** rather than validated error.
3. **Aligned text 100% with the title (`no CCSN runs`):**
   - `## Result`, `## Claim`, `## Which open part`, and `## Comparison with known results` now state explicitly that **no coupled CCSN radiation-hydrodynamics runs are performed here** and that Part II of PC-006706 (matched CCSN simulations for specified progenitors) remains open. (If the issue title on `#11973` is refreshed upon resubmission, a matching title is: `DS-3fBGK: stable, conserving three-flavor subgrid closure for fast flavor conversion, validated on QKE box/slab benchmarks (no CCSN runs)`.)

---

## Additional Verification & Citation Cleanups

- Removed an unverified development-anecdote convergence paragraph previously at the end of `## Verification` so that 100% of reported numbers in `SOLUTION.md` come directly from running `/workspace/submission/PC-006706/verify.py`.
- Verified and corrected minor citation/equation-number details directly against the downloaded arXiv LaTeX sources: `arXiv:2503.18145` box survival is Eqs. (8)–(9) (not 10–11); `arXiv:2506.07017` implicit Euler is Sec. III.A.3 Eq. (42) (not Eq. (46)); `arXiv:2409.04405` `Box3D` is Eq. (22) and error metrics are Eqs. (23)–(25); author initials fixed for `E. Urquilla` (`arXiv:2510.23917`) and `S. Takahashi` (`arXiv:2605.10435`).
