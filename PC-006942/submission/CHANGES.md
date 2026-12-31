# Response to Reviewers — PC-006942 (Revision of Issue #15040)

We thank the reviewers for two sharp, substantive checks that substantially strengthened both the rigor and physical clarity of this submission. Both points have been addressed in full in `SOLUTION.md` and `verify.py`.

---

## Point 1: Opposite spatial orientation of reconstructed $\Delta\beta_0(z)$ and delay degeneracy in Fig. 6

**Reviewer request:**
> *Please revise Result item 4 and Section 6 on the Fig. 6 deviation: with the opposite orientation of the same reconstructed profile (identical $|\Phi|^2$) the high-power RMSE is about 0.076 for Gerchberg-Saxton and 0.084 for Smooth-F4, and your uniform model with a +0.08 ps delay (0.039) fits as well as inhomogeneity alone. Either give independent evidence that fixes the profile and excludes the delay explanation, or withdraw the claim that inhomogeneity is identified as the primary mechanism and report both orientations.*

**Changes made:**
1. **Withdrew the primary-mechanism claim:** We verified directly from `arXiv:2608.09346v2` (`main.tex` Secs. 3.1, 3.2, and 3.4) that the paper contains no independent measurement fixing the longitudinal orientation/phase branch of $\Delta\beta_0(z)$ (only five wafer-level ellipsometry points $(603.9\pm 0.8)\,\mathrm{nm}$, intensity-only $|\Phi|^2$, and unidirectional propagation) and no low-power pump-signal delay scan ruling out a static $+0.08\,\mathrm{ps}$ ($+80\,\mathrm{fs} = 0.21\,\tau_0$) timing offset between the separate OPO (fiber-coupled Waveshaper) and Ti:Sapph (free-space 4f shaper) arms. We have therefore **withdrawn the claim** in `## Result` (item 4), `## Claim`, `## Derivation` (Section 6.3), and `## Comparison with known results` that spatial phase-matching inhomogeneity is identified as the primary mechanism of the $>15\,\mathrm{mW}$ Fig. 6 deviation. Instead, we frame the Fig. 6 mechanism as **degenerate / non-identifiable from Figs. 4(b) and 6 alone**, while noting what *is* excluded on a uniform zero-delay gate (pure pump chirp `+0.10 ps^2`: `RMSE_hi = 0.1776`; pure uniform Kerr 30%: `0.1484`).
2. **Reported BOTH orientations of EVERY reconstructed profile:** In `SOLUTION.md` (Result item 4, Section 6.3, Section 6.4) and `verify.py` (Check 5c–5d), we now report both spatial orientations — Orientation A ($\varphi(z)$) and Orientation B ($-\varphi(L-z)$, identical $|\Phi(\nu)|^2$ verified to $\le 5\times 10^{-16}$) — for all unweighted and pump-weighted reconstructions alongside `Uniform + Delay td = +0.08 ps`:
   - `Unw GS`: Orient A `RMSE_hi = 0.03676` ($\eta_0(45)=0.8207$) vs **Orient B `RMSE_hi = 0.07623`** ($\eta_0(45)=0.7418$), reproducing the reviewer's `0.076`.
   - `Unw Smooth-F4`: Orient A `RMSE_hi = 0.04286` ($\eta_0(45)=0.8158$) vs **Orient B `RMSE_hi = 0.08431`** ($\eta_0(45)=0.7362$), reproducing the reviewer's `0.084`.
   - `Uniform + td = +0.08 ps`: **`RMSE_hi = 0.03872`** (`RMSE_all = 0.03905`, $\eta_0(45)=0.8518$), matching Fig. 6 as well as favorable-orientation inhomogeneity alone.
   - Pump-weighted profiles show the same strong orientation/model dependence: `PW-F4 (Gauss 3.0)` `RMSE_hi = 0.05160` (A) vs `0.09721` (B) without Kerr (`0.14871` A vs `0.04422` B with $30\%$ Kerr); `PW-F4 (sech^2 3.0)` `0.08138` (A) vs `0.13554` (B); `PW-GS (Gauss 3.0)` `0.27304` (A) vs `0.13727` (B); `PW-F4 (Gauss 3.0, +0.5 THz)` `0.13210` (A) vs `0.18617` (B).
3. **Added Theorem 4 (High-Gain Orientation-Reversal Reciprocity) and degeneracy-breaking tests:** In Section 4 (verified in `verify.py` Check 2), we prove that under $\varphi(z)\mapsto -\varphi(L-z)$ with symmetric real $A_p$ (zero Kerr, negligible pump GVD), $G_{rs,\mathrm{rev}} = \mathcal{T}^{-1} G_{sr}^\dagger \mathcal{T}$, so **all singular values $|\rho_n(\tilde\gamma)|$, $\Sigma_i^{(\infty)}(\tilde\gamma)$, and $S_i^{\mathrm{opt}}(\tilde\gamma)$ are strictly invariant** under reversal at every pump power ($|\Delta\Sigma_0^{(\infty)}|/\Sigma_0^{(\infty)} = 3.1\times 10^{-7}$, $|\Delta|\rho_1|^2| = 1.1\times 10^{-15}$ at $\tilde\gamma=4.5$), whereas unadapted $\eta_0(P)$ breaks reversal symmetry because the reversed input Schmidt mode is $\mathcal{T}\Phi_1$ rather than $\phi_1$. We also specify three concrete experimental tests that break the orientation/delay degeneracy: (i) reversing the chip end-for-end ($z\to L-z$), (ii) recording a 2D $(t_d, P_p)$ delay-power map, and (iii) measuring unfiltered high-power selectivity ($40.9\%$ for `Uniform + 0.08 ps` vs $6.7\%$–$15.8\%$ for inhomogeneous waveguides at $45\,\mathrm{mW}$).

---

## Point 2: Pump-spectrum weighting of Fig. 4(b) (Sec. 3.2 of `arXiv:2608.09346v2`)

**Reviewer request:**
> *Please address the pump-spectrum weighting of Fig. 4(b): Sec. 3.2 of arXiv:2608.09346 says each recorded spectrum is $|\Phi|^2$ weighted by the pump spectrum, while your reconstructions fit $|\Phi|^2$ to the cut directly. Show that the weighting was already removed or is negligible, or correct for it and update the inhomogeneous-device numbers.*

**Changes made:**
1. **Established quantitatively that pump-spectrum weighting was NOT removed and is NOT negligible (Section 6.1, `verify.py` Check 5a):**
   - Sec. 3.2 of `arXiv:2608.09346v2` (`main.tex` lines 234–237) states explicitly that the Ti:Sapph pump has bandwidth $\approx 3\,\mathrm{THz}$ ($\approx 7.6\,\mathrm{nm}$ at $\sim 870\,\mathrm{nm}$) and records $I_{\mathrm{out}}(\nu_{\mathrm{out}}) \propto |\Phi(\nu_{\mathrm{in}},\nu_{\mathrm{out}})|^2\,|E_p(\nu_{\mathrm{out}}-\nu_{\mathrm{in}})|^2$, with no deconvolution described and the Fig. 4(b) axis labeled `SFG Power (arb.u.)`.
   - The raw Fig. 4(b) trace sits on a uniform noise baseline $\approx 0.120 \pm 0.015$ across $8.7\,\mathrm{THz}$ ($|\Delta\nu|$ up to $4\,\mathrm{THz}$); dividing out a $3.0\,\mathrm{THz}$ intensity-FWHM pump would have amplified edge noise by **$138.2\times$** (Gaussian) or **$28.0\times$** ($\mathrm{sech}^2$), proving weighting was not removed.
   - Direct pixel extraction of the 2D Fig. 4(a) map (`picture4.pdf`, stream 1) independently confirms strong $\nu_{\mathrm{in}}$-dependent variation of the side-lobe-to-main-peak ratios (`R1/M` rising from $\sim 0.16$ near $190.2\,\mathrm{THz}$ to $\sim 0.85$–$1.10$ near $192.5$–$193.4\,\mathrm{THz}$ while `L1/M` fades toward $196\,\mathrm{THz}$), directly reflecting the pump envelope shifting across the PM side lobes during stitching.
   - Across the $5.4\,\mathrm{THz}$ span of visible Fig. 4(b) side lobes ($1.8\times$ the $3.0\,\mathrm{THz}$ pump FWHM), a pump-centered $3.0\,\mathrm{THz}$ Gaussian attenuates the lobes to $0.734$ (`R1`, $+1.00\,\mathrm{THz}$), $0.438$ (`L1`, $-1.64\,\mathrm{THz}$), $0.347$ (`R2`, $+1.85\,\mathrm{THz}$), $0.138$ (`L2`, $-2.54\,\mathrm{THz}$), and $0.080$ (`R3`, $+2.86\,\mathrm{THz}$) ($0.720, 0.445, 0.366, 0.184, 0.129$ for $\mathrm{sech}^2$).
2. **Implemented forward-model pump-spectrum-corrected reconstructions and updated ALL inhomogeneous-device numbers (Result item 2, Sections 6.2 & 6.4, `verify.py` Checks 2 & 5):**
   - We fit the forward-weighted model $I_{\mathrm{mod}}(\nu) = c\,W_p(\nu - \nu_c)\,|\Phi(\nu)|^2$ directly to the baseline-subtracted Fig. 4(b) trace (enforcing Parseval's identity automatically, verified to $<0.91\%$ in SSFM) using both gradient-regularized 4-harmonic Fourier (`PW-Smooth-F4`) and weighted Gerchberg–Saxton (`PW-GS`) reconstructions across Gaussian $3.0\,\mathrm{THz}$ ($\nu_c = 536.06\,\mathrm{THz}$), $\mathrm{sech}^2$ $3.0\,\mathrm{THz}$ ($\nu_c = 536.06\,\mathrm{THz}$), and shifted pump center $\nu_c = 536.55\,\mathrm{THz}$ ($+0.5\,\mathrm{THz}$ toward `R1`, capturing the unstated specific pump center of the $193.4\,\mathrm{THz}$ cut).
   - Accounting for pump weighting *improves* the Fig. 4(b) fit (`RMSE` $0.0549$–$0.0577$ vs $0.0680$–$0.0902$ unweighted) and reveals larger true side-lobe weight, reducing the main-peak fraction $|\Phi(\nu_{\mathrm{main}})|^2$ and consequently lowering the predicted unfiltered inhomogeneous selectivity across all powers (while the previous unweighted fit remains reported transparently as an upper bound on inhomogeneous selectivity / lower bound on side-lobe weight):

| Quantity (Inhomogeneous $3\,\mathrm{mm}$ TFLN, $\mathrm{HG}_0$) | Old (Unweighted Fig. 4(b), #15040) | New (Pump-Weighted $3.0\,\mathrm{THz}$, $\nu_c = 536.06\,\mathrm{THz}$) | Sensitivity ($\nu_c = 536.55\,\mathrm{THz}$, $+0.5\,\mathrm{THz}$) |
|---|---:|---:|---:|
| Fig. 4(b) fit RMSE | $0.0680$–$0.0902$ | **$0.0549$–$0.0577$** | $0.0721$ |
| Main-peak weight $|\Phi(\nu_{\mathrm{main}})|^2$ | $0.300$–$0.324$ | **$0.157$–$0.215$** | $0.275$ |
| Calibrated gain factor $\alpha$ ($\mathrm{mW}^{-1}$) | $0.508$–$0.549$ | **$0.757$–$1.156$** | $0.610$–$0.614$ |
| Low-gain unfiltered $S_0^{(\infty)}$ | $32.8\%$–$34.9\%$ | **$17.4\%$–$23.2\%$** | $29.3\%$ |
| $P_p = 3.5\,\mathrm{mW}$ unfiltered $S_0^{(\infty)}$ | $30.1\%$–$31.8\%$ | **$16.0\%$–$22.8\%$** | $27.1\%$ |
| $P_p = 3.5\,\mathrm{mW}$ $0.1\,\mathrm{THz}$ Box $S_0^{(\infty)}$ | $99.1\%$–$99.4\%$ | **$98.8\%$–$99.3\%$** | $99.3\%$ |
| $P_p = 15.0\,\mathrm{mW}$ unfiltered $S_0^{(\infty)}$ ($S_{\mathrm{opt}}$) | $22.4\%$–$23.3\%$ ($25.5\%$–$26.1\%$) | **$11.7\%$–$19.6\%$ ($15.9\%$–$22.8\%$)** | $20.4\%$ ($23.8\%$) |
| $P_p = 45.0\,\mathrm{mW}$ unfiltered $S_0^{(\infty)}$ (both orient., $0$–$30\%$ Kerr) | $14.1\%$–$15.8\%$ | **$6.7\%$–$12.3\%$** | $12.6\%$ |
| $P_p = 45.0\,\mathrm{mW}$ Schmidt ceiling $S_{\mathrm{opt}}^{(\infty)}$ | $19.2\%$–$19.6\%$ | **$11.9\%$–$15.1\%$** | $18.6\%$ |
| $P_p = 45.0\,\mathrm{mW}$ Fig. 6 `RMSE_hi` (Orient A / Orient B, no Kerr) | $0.0368$–$0.0429$ (A only) / **$0.0762$–$0.0843$ (B)** | **$0.0516$–$0.2730$ (A) / $0.0972$–$0.1373$ (B)** | $0.1321$ (A) / $0.1862$ (B) |
