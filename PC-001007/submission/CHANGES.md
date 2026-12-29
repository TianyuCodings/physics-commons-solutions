# Revision Summary (`CHANGES.md`) for PC-1007 (Issue #11632)

This revision addresses all three reviewer requests from issue #11632 (`<!-- pc-intake:revision-1 -->`), verified against primary literature (specifically Mummery 2026, `arXiv:2601.11754`) and reproduced end-to-end by `verify.py` (`python3 -W error`, exit code `0`, runtime `7.26 s`).

---

## Request 1 — Accurate Credit to Mummery (2026, `arXiv:2601.11754`) & Exact Scope of New Results

**Reviewer request:** Credit Mummery (2026) accurately: §4 treats torquing winds, §6 Eq. (72) gives a general modified-Bessel Fourier–Green's function for the density variable across wind parameterisations, and only Eqs. (74)–(76) are specialised to torque-free winds (with Eq. 76 covering both $r < r_0$ and $r > r_0$). Present our $r_{\rm in}=0$ density solution as a specialisation of Eq. (72) and restate which results are new.

**Changes made:**
- **Read primary source directly:** Downloaded and checked both `main.tex` and the 16-page PDF of `arXiv:2601.11754`.
- **Removed inaccurate claims:** Removed the previous statements in `## Which open part` and `## Comparison with known results` claiming that Mummery (2026) §6 was restricted solely to torque-free outflows and "computed only $|\widetilde{G}_{\dot{M}}(r<r_0)|$".
- **Explicit credit & specialisation:**
  - In `## Result`, `## Which open part`, `## Derivation` (§1–2), and `## Comparison with known results`, explicitly credited Mummery (2026) §4 (Eqs. 44–51) and Appendix B.2 (Eqs. B14–B18) for torquing winds ($\Delta U_\phi = \Gamma U_\phi$, $t_w \propto t_{\rm visc}$, $W^r_\phi = w(r/r_0)^\mu$), and §6 Eq. (72) for the general $r_{\rm in}=0$ modified-Bessel Fourier–Green's function of the density variable $\xi_{\rm M} = r\Sigma W^r_\phi$ across all wind parameterisations.
  - Explicitly presented our $r_{\rm in}=0$ surface-density Fourier–Green's function (Eq. 8 with $\mathcal{R}_{\rm in}=0$) as a normalized specialisation of Mummery's Eq. (72) under the exact dictionary $\mu = n - 1/2$, $\Gamma = \lambda - 1$, $\tilde{t} = 2(\lambda-1)/\psi \implies (a, b, c) = (-\psi/4, \beta, l)$.
  - Explicitly noted that only §6 Eqs. (74)–(76) specialize to torque-free winds ($F_J = 0$) and that Eq. (76) explicitly covers **both** $r < r_0$ and $r > r_0$.
- **Exact numerical cross-check in `verify.py` (Block 1b):** Verified $(a, b, c) = (-\psi/4, \beta, l)$ to `< 1e-14` and our $r_{\rm in}=0$ Eq. (8) against normalized Mummery Eq. (72) across five $(\psi, \lambda, n)$ cases to max relative error `1.40e-15`. Verified Mummery Eq. (76) at $\varepsilon_w=0, n=0.5$ against our Eq. (9) on both $r < r_0$ and $r > r_0$ to `1.31e-15`, and verified that Eq. (76)'s outward DC flux vanishes ($6.75\times 10^{-10}$ at $\varepsilon_w=0.5, \omega=10^{-10}$), in contrast to our strictly negative DC outward wind-loss flux (Theorem 1, Eq. 10).
- **Clear restatement of genuinely new results:** (i) finite inner boundary $r_{\rm in} > 0$ with general linear Robin BCs ($\eta\in[0,\infty]$) and exact integral-free reflection coefficient $\mathcal{R}_{\rm in}$ (Eqs. 7–9); (ii) explicit normalized torquing-wind $\widetilde{G}_{\dot{M}}(r, r_0, \omega)$ for both $r < r_0$ and $r > r_0$ including the wind-torque advective flux omitted from Mummery Eqs. (74)–(76), the universal jump identity, and the nonzero DC outward flux (Theorem 1); (iii) fixed-total-torque ($\tilde{\alpha}$) comparison revealing the $l=1$ lag and propeller-trapping phase transition (Theorem 2), the uniform Debye formula and coherent Taylor-dispersion advective band preceding Eq. (80)'s ultra-high-$f$ diffusive asymptote (Theorem 3), the exact $(\psi+n-1)/4$ asymmetry law (Theorem 4), and inner-boundary shielding (Theorem 5); and (iv) full-disk two-band spectral-timing discriminators and sensitivity study (Theorem 6).

---

## Request 2 — Correction of Theorem 4 and All Matching Text

**Reviewer request:** Correct Theorem 4 and matching text: `(r_out/r_in)^(-(psi+n-1)/4)` gives exact 1:1 symmetry of $\widetilde{G}_{\dot{M}}$ for every $\psi = 1 - n$ (e.g. $\psi=0.25, n=0.75$), not only at $(\psi=0, n=1)$, and for $\psi=0$ with $n \neq 1$ symmetry is already broken without a wind.

**Changes made:**
- **Corrected Theorem 4 in `## Result`, `## Derivation` (§3), `## Verification` (§2), and `## Comparison with known results`:**
  - Removed the false claim "Exact $1:1$ symmetry of $\widetilde{G}_{\dot{M}}$ occurs only at $(\psi=0, n=1)$".
  - Stated and proved that exact $1:1$ ultra-high-frequency amplitude symmetry of $|\widetilde{G}_{\dot{M}}|$ holds along the **entire one-parameter line $\psi + n = 1$** ($n \le 1$, $\psi = 1 - n \ge 0$), and additionally proved that for massless winds ($\lambda \to \infty$) on $\psi + n = 1$, $l = \frac{1+\psi}{4\beta} \equiv 1/2$ and $\xi \equiv 0$, eliminating all $O(\omega^{-1/2})$ Hankel corrections identically.
  - Stated explicitly that for **purely viscous disks ($\psi = 0$) with $n \neq 1$, $1:1$ symmetry is already broken without any wind**: outward propagation exceeds inward propagation for $n < 1$ and is suppressed for $n > 1$; adding $\psi = 1 - n$ cancels the radial-diffusivity-gradient asymmetry for $n < 1$.
  - Documented the physical $(\psi, n)$ degeneracy of the ultra-high-frequency exponent $-(\psi+n-1)/4$ and how it is broken by combining with $l(\psi,\lambda,n)$ or Theorems 3 & 6.
- **Added explicit numerical verification in `verify.py` (Blocks 5a–5b):**
  - Along $\psi + n = 1$ at $(n, \psi) \in \{(1.00, 0.00), (0.75, 0.25), (0.50, 0.50), (0.25, 0.75)\}$ ($\omega_{\rm hi} = 2000(1+\psi)$): $|\widetilde{G}_{\dot{M}}(r_{\rm out})|/|\widetilde{G}_{\dot{M}}(r_{\rm in})| = 1.000000$ to $\le 8.33\times 10^{-15}$ for $\lambda=\infty$ (all with $l=0.500$), and within `{8.33e-15, 1.55e-4, 3.00e-4, 4.39e-4}` of `1.000000` for $\lambda=3$.
  - At $\psi = 0$ across $n \in \{0.50, 0.75, 1.00, 1.25, 1.50\}$ ($\omega_{\rm hi} = 2000$): ratio $= \{1.1630, 1.0802, 1.0000, 0.9220, 0.8459\}$ vs predicted $\{1.1541, 1.0762, 1.0000, 0.9253, 0.8517\}$ — directly confirming broken symmetry without any wind for every $n \neq 1$.

---

## Request 3 — Sensitivity Study & Qualification/Removal of MV Lyr, SS Cyg, and XRB Conclusions

**Reviewer request:** Remove or clearly qualify conclusions about MV Lyr, SS Cyg, and X-ray binaries (or support with a sensitivity study): raising the driving break frequency tenfold shifts $\psi_{\rm quench}$ from ~2.9 to ~0.6 (XRB) and ~2.3 to ~0.24 (AWD); MV Lyr's quoted break is ~8× the model value; and the SS Cyg sonic-wind case implies total $\tilde{\alpha} \approx 33$ rather than fixed total torque.

**Changes made (with old vs new numbers):**
1. **Driving break-frequency sensitivity study ($\kappa_{\rm br} \equiv f_{\rm br}(r')/f_{\rm adv}(r') \in [0.1, 100]$, `verify.py` Blocks 7b–7d, Tables 2–3 in `SOLUTION.md`):**
   - *Exact reproduction of reviewer's check (baseline frequency windows):* Raising $\kappa_{\rm br}$ from $1.0$ to $10.0$ shifts $\psi_{\rm quench}$ from:
     - XRB $\delta\dot{M}$: **`2.923` $\to$ `0.587`** (and `0.000` at $\kappa_{\rm br} = 30$)
     - XRB $\delta Q^+_{\rm visc}$: **`3.157` $\to$ `0.635`** (and `0.000` at $\kappa_{\rm br} = 30$)
     - AWD $\delta Q^+_{\rm visc}$: **`2.304` $\to$ `0.235`** (and `0.000` at $\kappa_{\rm br} = 30$)
   - *Extended frequency windows ($f \le 10^{2.5}$, removing $f_{\max}$ clipping):* $\psi_{\rm quench}$ still drops monotonically with $\kappa_{\rm br}$: XRB $\delta\dot{M}$ drops `3.235` ($\kappa=0.1$) $\to$ `2.924` ($\kappa=1$) $\to$ `1.763` ($\kappa=10$) $\to$ `0.984` ($\kappa=30$) $\to$ `0.242` ($\kappa=100$); AWD $\delta Q^+_{\rm visc}$ drops `3.259` ($\kappa=0.1$) $\to$ `2.364` ($\kappa=1$) $\to$ `0.248` ($\kappa=10$) $\to$ `0.000` ($\kappa=30, 100$).
   - *Updated conclusion:* Withdrew any claim of a universal quenching threshold; clarified that absence of negative lags is degenerate between wind dominance and high-frequency driving ($\kappa_{\rm br} \gg 1$), and that only the $\kappa_{\rm br}\to 0$ envelope ($\psi_{\rm quench}^{\max} \approx 3.23\text{–}3.27$ at $n=3/4,\lambda=3$) acts as a model-conditional upper bound when genuinely intrinsic viscous negative lags are isolated.
   - *Robust observables identified:* Demonstrated that **$\mathcal{I}_{\rm CL}$** (AWD $\delta Q^+_{\rm visc}$: `0.0494 -> 0.0488` at $\psi=0$ vs `0.1842 -> 0.2017` at $\psi=5$ and `0.3026 -> 0.3436` at $\psi=25$ across $\kappa_{\rm br}\in[1, 100]$, and `0.2254–0.2351` across $n\in[0.5, 1.25]$ at $\psi=10$, while noting explicit dependence on band separation $r_s/r_h$) and **$\mathrm{Coh}_{\min}$** (XRB $\delta\dot{M}$: `0.233–0.335` at $\psi=0$ vs `0.704–0.749` at $\psi=5$ across $\kappa_{\rm br}\in[0.1, 100]$) saturate to finite $\kappa_{\rm br}\to\infty$ white-noise limits and remain well separated.
2. **MV Lyrae (`verify.py` Block 8 & `SOLUTION.md` Verification §4):**
   - *Old claim:* Used $\psi_{\rm quench} \approx 2.3$ alongside disk energetics to argue MV Lyr's red optical lag disfavors wind-dominated transport.
   - *New qualified audit:* Withdrew the timing-threshold constraint on MV Lyr. Explicitly showed that MV Lyr's observed PSD break ($f_b \approx 10^{-3}\,$Hz) is **$7.73\times$ above** thin-disk $f_{\rm adv}(R_{\rm WD}) = 1.294\times 10^{-4}\,$Hz (and $43.7\times$ above $f_{\rm adv}(4 R_{\rm WD}) = 2.287\times 10^{-5}\,$Hz), requiring either a geometrically thick inner flow ($\tilde{\alpha}(H/R)^2 = 1.39\times 10^{-3}$ at $R_{\rm WD}$ or $7.87\times 10^{-3}$ at $4 R_{\rm WD}$; cf. Scaringi et al. 2026) or $\kappa_{\rm br} \sim 8\text{–}44$ (where viscous negative lags vanish), and noted that Scaringi et al. (2013) already attribute the $-3\,$s red lag to thermal reprocessing. Credited the energetic argument against wind-dominated high-state NLs strictly to Scaringi et al. (2026 §2).
3. **SS Cygni in quiescence (`verify.py` Block 8 & `SOLUTION.md` Verification §4):**
   - *Old claim:* Contrasted viscous thin disk ($\tilde{\alpha}=0.02$, $f_{\rm adv}(R_{\rm WD}) = 6.87\times 10^{-6}\,$Hz) with a sonic-wind case ($v_{\rm DW}=c_s$ at $H/R=0.02$, $f_{\rm adv}(4 R_{\rm WD}) = 2.02\times 10^{-3}\,$Hz) and asserted a strict zero-negative-lag test.
   - *New qualified audit:* Explicitly audited and removed the inconsistent sonic-wind comparison from the fixed-total-torque framework, showing it implied **$\tilde{\alpha} = \frac{2}{3(H/R)} = 33.33$** ($1667\times$ higher than $0.02$, $\psi = 1666$ at fixed $\alpha_{\rm SS}=0.02$), violating both fixed-total-torque comparison and the subsonic thin-disk ordering ($v_r \ll c_s$) of Eq. (1). Presented the consistent fixed-total-torque comparison ($\tilde{\alpha}=0.02, H/R=0.02$: $f_{\rm adv}(R_{\rm WD}) = 6.865\times 10^{-6}\,$Hz for all $\psi$, $437\times$ below $f_b \approx 3\times 10^{-3}\,$Hz; keeping $\tilde{\alpha}\le 1$ requires $H/R \ge 0.141$), noted Aranzana et al. (2018)'s reprocessing/recombination interpretation, and restricted future spectroscopic-timing tests to verified subsonic thin-disk regimes using $\mathcal{I}_{\rm CL}$ rather than negative-lag absence.
4. **Black Hole X-ray Binary benchmark (`verify.py` Block 8 & `SOLUTION.md` Verification §4):**
   - *Old claim:* Asserted that detecting intrinsic viscous soft lags requires $\psi < 2.92$ and that $\mathrm{Coh}_{\min} > 0.74$ with positive lags indicates $\psi \gtrsim 5$.
   - *New qualified audit:* Explicitly showed $f_{\rm th}(r_{\rm in}) = \tilde{\alpha} f_K = 21.99\,$Hz $= 10.61\times f_{\rm adv}(r_{\rm in})$ (directly motivating $\kappa_{\rm br}\sim 10$, where $\psi_{\rm quench}$ shifts to `0.587` on the baseline band and `1.763` on the extended band), replaced fixed-$\psi_{\rm quench}$ claims with the $\kappa_{\rm br}$-dependent Table 2 bounds, and clearly framed the $10\,M_\odot$ calculation as an idealized Newtonian linear model benchmark requiring relativistic Kerr (Mummery 2023), reverberation, and nonlinear extensions before direct application to real BH XRBs.

---

## Additional Verification & Citation Improvements

- **Algorithmic verification speedup:** Implemented an exact shift-stabilized $O(N_f N_r)$ semiseparable sweep for the transfer integrals (19) (verified against the direct $O(N_f N_r^2)$ Green-matrix multiplication to `1.57e-15`), reducing total `verify.py` runtime from `204.96 s` to **`7.26 s`** (even with the expanded sensitivity suite) with zero warnings under `python3 -W error`.
- **Citation accuracy fixes:** Corrected Mummery (2023, `arXiv:2305.18314`) journal reference from `MNRAS, 527, 623` to **`MNRAS, 523, 3629`** (`DOI: 10.1093/mnras/stad1510`), corrected Ballabio & Owen (2026, `arXiv:2602.16801`) exact title to *Using EUV driven external photoevaporation to test viscous evolution of protoplanetary discs*, and verified DOIs/URLs directly from downloaded arXiv sources.
