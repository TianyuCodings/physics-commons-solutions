# Revision Round 2 Changes Addressing Reviewers' Requests on Issue #11645 (PC-001170)

This Round-2 revision addresses both numbered reviewer requests on Physics Commons issue `#11645` (`PC-1170`), removes all overclaimed interpretations from `SOLUTION.md` and `verify.py`, verifies every quantitative result offline, and provides complete synchronization blocks to eliminate stale Round-0/Round-1 text and mid-sentence truncations on Issue `#11645` and `PC-001170/README.md`.

---

## Request 1: Reframing the Gap to Buffett's $N/\Omega \in [0.74, 0.84]$ as Unexplained & Parameter Sensitivity Study

### Reviewer Request
> Our first earlier request is still open: the new explanation of the gap to Buffett's $N/\Omega$ of $0.74$ to $0.84$ rests on choosing the $\ell = 4$ mode, a $0.62\text{ mT}$ field and particular $N(r)$ profiles without showing these are Buffett's, and your 2D $\ell = 4$ values ($0.73$ and $0.92$) fall outside that range. With your own `solve_mac_2d`, the $\ell = 2$ mode with uniform $N$ and an insulating mantle reaches $60\text{ yr}$ near $N/\Omega = 0.885$ at $0.62\text{ mT}$ and about $0.84$ at $0.65\text{ mT}$, so switching to $\ell = 4$ is not needed. Please either reproduce Buffett's documented setup (field geometry and strength, $N(r)$, boundary conditions, mode) or state that the cause is unexplained, present the ablation as a sensitivity study, and remove the claims that it identifies the true drivers and reproduces the $0.74$ to $0.84$ range.

### What Was Changed
1. **Explicitly stated everywhere that the gap to Buffett et al. (2016)'s $N/\Omega \approx 0.74\text{–}0.84$ is unexplained:**
   - Verified access status of primary papers without bypassing paywalls or WAFs: Buffett (2014, *Nature* 507, 484–487) is paywalled (`is_oa: false`, only the public PubMed XML abstract is open), and Buffett, Knezek & Holme (2016, *GJI* 204, 1789–1800) is paywalled/WAF-gated (HTTP 403 challenge on `academic.oup.com` and `escholarship.org`). Consequently, Buffett's exact documented numerical setup (background field geometry and amplitude, radial $N(r)$ profile, top/bottom electromagnetic and mechanical boundary conditions, and mode selection) cannot be audited line-by-line from primary text.
   - Following the reviewer's second branch cleanly and without qualification, we now state plainly across `## Result`, `## Which open part`, `## Derivation` (Sec. 4B), `## Verification`, and `## Comparison with known results` that **the exact cause of the discrepancy between our baseline locus ($N_0/\Omega = 2.364$ insulating / $2.457$ conducting) and Buffett et al. (2016)'s $N/\Omega \approx 0.74\text{–}0.84$ remains unexplained**.
2. **Removed all claims of identifying Buffett's "true drivers" or reproducing $0.74\text{–}0.84$ via $\ell = 4$:**
   - Deleted every phrase claiming that raising $B_{r,\text{rms}}$ and switching to $\ell = 4$ "identify the true drivers", "close/bridge the gap", or "reproduce Buffett's $0.74\text{–}0.84$ range".
   - Reframed both the 1D thin-layer sweep (Eqs. 20a–b, Part 3C of `verify.py`) and the 2D `solve_mac_2d` table (Sec. 4B, Part 3D of `verify.py`) strictly as a **parameter sensitivity study** of our own solver.
3. **Verified and added the reviewer's exact `solve_mac_2d` check (`Case B2` & `Case B3`) proving switching to $\ell = 4$ is not needed:**
   - Added insulating (`sr = 0`) $\ell = 2$ uniform-$N$ runs at $B_{r,\text{rms}} = 0.62\text{ mT}$ (`Case B2`) and $B_{r,\text{rms}} = 0.65\text{ mT}$ (`Case B3`, with two-resolution convergence check `(20,14)` vs `(26,18)`) directly to `verify.py` (Parts 3C, 3D, and 3E) and `SOLUTION.md` (Secs. 1, 4B, 4C):
     - **Case B2 ($\ell = 2$, const $N$, `sr = 0`, $B_{r,\text{rms}} = 0.62\text{ mT}$):** $N_{60}/\Omega = \mathbf{0.885}$ ($P = 59.98\text{ yr}, Q = 2.12, \text{dom\_l} = 2, \text{g10f} = 0.370$; Eq. (5) $1 - Q_{\text{CMB}}/Q_a = 2.3\%\text{–}2.5\%, Q_{\text{CMB}} = 14.39\text{–}16.39\text{ TW}$).
     - **Case B3 ($\ell = 2$, const $N$, `sr = 0`, $B_{r,\text{rms}} = 0.65\text{ mT}$):** $N_{60}/\Omega = \mathbf{0.838}$ (`(20,14)`: $P = 59.95\text{ yr}, Q = 2.09$; `(26,18)`: $P = 59.42\text{ yr}, Q = 2.13$, $\Delta P = 0.90\%$, $\text{dom\_l} = 2, \text{g10f} = 0.371$; Eq. (5) $1 - Q_{\text{CMB}}/Q_a = 2.1\%\text{–}2.2\%, Q_{\text{CMB}} = 14.43\text{–}16.43\text{ TW}$).
   - Explicitly noted in Sec. 4B that (a) keeping the dipole-coupled $\ell = 2$ mode (`g10f = 0.37`, `KE <= 2.5%`) with uniform $N$ and an insulating mantle already reaches $0.885$ at $0.62\text{ mT}$ and $0.838$ at $0.65\text{ mT}$—confirming **switching to $\ell = 4$ is not needed**—and (b) both 2D $\ell = 4$ Dirichlet cases (`Case C1`: $0.733$, `(26,18)` $\Delta P = 0.08\%$; `Case C2`: $0.923$) fall outside $0.74\text{–}0.84$, while multiple distinct pure-MAC (`KE < 18%`) combinations of $(B_{r,\text{rms}}, N(r), \text{base } b_\phi\text{ BC}, n, \ell)$ span $N_{60}/\Omega \in [0.733, 2.888]$.
   - Replaced the naive Neumann lower BC ($\partial_r b_\phi(r_b) = 0$ with free-slip $u_\phi \neq 0$, which left an unbalanced boundary Poynting flux and excited kinetic-energy-dominated non-MAC modes `KE = 86–92%` in earlier Cases B4/C3) with the physically consistent zero-electric-field conducting lower boundary $E_\theta(r_b) = 0 \iff \partial_r(r b_\phi) + (r_b B_{0r}/\eta) u_\phi = 0$ (`Case B4`: $N_{60}/\Omega = 1.307, Q = 2.68\text{–}3.15, \text{KE} = 0.5\%, \Delta P = 0.30\%$ at `(26,18)`; `Case C3`: $N_{60}/\Omega = 0.875, Q = 3.85, \text{KE} = 5.1\%$).
4. **Retained the verified insulating-mantle control (`sr = 0` vs `sr = 5e-5`), explicit radial-branch disclosure, and conditional high-$k$ fine-tuning map:**
   - Insulating control at $H = 140\text{ km}, B_{r,\text{rms}} = 0.35\text{ mT}, \ell = 2, \text{lin } N^2$: on the continuous `max g10f` $n = 2$ pure-MAC branch (`KE = 1.1–1.7%`), `sr = 0` gives $N_{60}/\Omega = 2.364$ (`P = 57.62 / 57.44 yr` at $N/\Omega = 2.46$, `eq_frac = 0.24–0.25`) vs `sr = 5e-5` $N_{60}/\Omega = 2.457$ (`P = 59.94 / 59.79 yr`, `eq_frac = 0.95`), isolating the $+3.93\%$ period-locus shift and equatorial CMB zonal-flow trapping from mantle conductance. In addition, we explicitly report and two-resolution verify the gravest conducting $n = 1$ MAC branch (`Case A0b`: $N_{60}/\Omega = 1.908$, `P = 60.02 / 59.85 yr`, $\Delta P = 0.27\%, Q = 1.70\text{–}1.71, \text{g10f} = 0.342, \text{eq\_frac} = 0.88, \text{KE} = 4.3\%, \Delta\mathrm{LOD}(100\text{ nT}) = 1.64\text{ ms}$), formed when mantle braking damps the insulating barotropic hybrid component.
   - Conditional fine-tuning across $B_{r,\text{rms}} \in [0.30, 0.65]\text{ mT}$ (15 single-resolution rows + conducting $0.63\text{ mT}$ multi-resolution bracket in Part 3E): avoided at $0.35\text{ mT}$ ($16.4\%\text{–}19.0\%$), reinstated ($\sim 5\%$) at $0.63\text{ mT}$ (`sr = 0`: $N_{60}/\Omega = 1.267, 4.71\%\text{–}5.05\%, Q_{\text{CMB}} = 14.01\text{–}15.98\text{ TW}$; `sr = 5e-5`: $1.32\text{–}1.38, 5.1\%\text{–}6.0\%$), and tightened to $2.1\%\text{–}2.5\%$ for uniform $N$ at $0.62\text{–}0.65\text{ mT}$.

---

## Request 2: Withdrawal of Theorem 5's Equatorial-Survival / Polar-Erosion Conclusion

### Reviewer Request
> Please withdraw the Theorem 5 conclusion that weaker equatorial fingering favours survival of stratification at the equator and erosion at the poles, or support it with a nonlinear or transport calculation: your own linear growth times at the equator for $3\text{ mT}$ (about $14\text{ days}$ at $R_0 = 100$ and $130\text{ years}$ at $R_0 = 1000$) are negligible on geological time scales, so slower growth alone does not show that stratification survives there.

### What Was Changed
1. **Cleanly withdrew the equatorial-survival / polar-erosion conclusion everywhere in `SOLUTION.md` and `verify.py`:**
   - Removed every claim (in `## Result`, `## Which open part`, `## Derivation` Sec. 5, `## Verification`, `## Comparison with known results`, and `verify.py`) that weaker linear equatorial fingering favours survival of stratification at the equator or preferential erosion at the poles.
   - Restricted Theorem 5 strictly to its rigorously proved **linear** content:
     1. Exact 6th-order local magneto-rotating double-diffusive dispersion relation (Eq. 21, verified to $< 10^{-13}$ against the 6×6 solenoidal PDE matrix);
     2. Exact invariance of linear marginal-stability thresholds ($R_0 < L = 1078.1$ for O, $2716\text{–}3070$ for Si; semi-convection $R_0^{-1} < 21.6557$) under arbitrary steady magnetic fields $\mathbf{B}_0$ and rotation $\boldsymbol{\Omega}$ via the oblique $\hat{\mathbf{k}}_\perp \parallel \boldsymbol{\Omega}\times\mathbf{B}_0$ escape mode ($\omega_\Omega = \omega_A = 0$);
     3. Exact rigorous latitudinal lower bound $\sigma_{\max}(\theta) \ge \sqrt{f_h(\theta)}\,\sigma_0$ (verified via full-hemisphere continuous 3D optimization to track the true 3D maximum within $0.28\%\text{–}5.34\%$ for $|\text{lat}| \ge 15^\circ$), equatorial linear growth suppression + optimal-wavelength broadening, and an exact analytic $B_\phi \to \infty$ equatorial magnetostrophic floor ($\Lambda_{\text{loc}} \approx 1$, minimum drag $D_{\text{opt}} + 4\Omega^2/D_{\text{opt}}$ with $D_{\text{opt}} = \max(2\Omega, \lambda + \nu k^2)$).
2. **Quantified all three reasons why linear growth suppression does NOT imply equatorial survival** (new `Strict Scope Limit` subsection in `SOLUTION.md` Sec. 5 and verified assertions in `verify.py` Part 4):
   - **Geologically negligible equatorial linear growth times (even as $B_\phi \to \infty$):** Upgraded `max_3d_ddc` from a coarse half-hemisphere sweep to a full-hemisphere vectorized sweep plus continuous 3D Nelder–Mead refinement in $(\phi, \text{el}, \log_{10} k)$, tabulating exact polar and equatorial $e$-folding times, optimal wavelengths, and the exact $B_\phi \to \infty$ floor across $R_0 \in \{2, 10, 100, 500, 1000\}$ ($N_T/\Omega = 3.0$, dipole $0.35\text{ mT}$ + Malkus $B_\phi = 3\text{ mT}$ and $8\text{ mT}$):

| $R_0$ | Polar $\tau_{\text{pole}}$ | Polar $\lambda_{\text{pole}}$ | Eq. $\sigma_0/\sigma_{\text{eq}}$ ($3\text{ mT}$) | Eq. $\tau_{\text{eq}}$ ($3\text{ mT}$) | Eq. $\lambda_{\text{eq}}$ ($3\text{ mT}$) | Naive $(\sigma/k^2)_p/(\sigma/k^2)_{\text{eq}}$ | Eq. $\sigma_0/\sigma_{\text{eq}}$ ($8\text{ mT}$) | Eq. $\tau_{\text{eq}}$ ($8\text{ mT}$) | Analytic $B_\phi\to\infty$ floor |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | 0.1 d | 0.80 m | 1.56× | 0.2 d | 0.58 m | 3.01× | 1.57× | 0.2 d | 1.57× ($0.2\text{ d}$) |
| 10 | 0.3 d | 0.77 m | 2.53× | 0.8 d | 0.65 m | 3.56× | 2.66× | 0.9 d | 2.69× ($0.9\text{ d}$) |
| 100 | 2.9 d | 0.81 m | 4.53× | **13.2 d** ($0.04\text{ yr}$) | 1.17 m | 2.18× | 4.94× | **14.4 d** ($0.04\text{ yr}$) | 5.01× ($14.6\text{ d}$) |
| 500 | 34.4 d | 1.04 m | 8.99× | 309.6 d ($0.85\text{ yr}$) | 2.55 m | 1.51× | 9.90× | 340.9 d ($0.93\text{ yr}$) | 10.05× ($0.95\text{ yr}$) |
| 1000 | 1516.2 d ($4.15\text{ yr}$) | 1.87 m | 30.44× | **126.4 yr** | 8.89 m | **1.35×** | 33.60× | **139.5 yr** | 34.14× (**141.7 yr**) |

   - Every linear equatorial growth time ($0.2\text{ d}$ to $126.37\text{ yr}$ at $3\text{ mT}$; $139.48\text{ yr}$ at $8\text{ mT}$; bounded above by the exact analytic $B_\phi \to \infty$ floor $141.72\text{ yr}$; all explicitly asserted `< 150 yr` in `verify.py`) is negligible compared to geological timescales ($10^8\text{–}10^9\text{ yr}$).
   - **Wavelength broadening offsets growth-rate suppression even in naive mixing-length scaling:** Because $\lambda_{\text{eq}}$ broadens from $1.17 \to 8.89\text{ m}$ (vs polar $0.81 \to 1.87\text{ m}$) from $R_0 = 100 \to 1000$, $k_{\text{eq}}^{-2}/k_{\text{pole}}^{-2} = (\lambda_{\text{eq}}/\lambda_{\text{pole}})^2$ rises from $2.1$ to $22.6$, collapsing even a naive parasitic-saturation / mixing-length diffusivity contrast ($\propto \sigma/k^2$; Brown, Garaud & Stellmach 2013) from $30.4\times$ in $\sigma$ down to **$1.35\times$** in $\sigma/k^2$ at $R_0 = 1000$.
   - **Nonlinear core-regime 3D MHD physics decouples transport from linear rates:** Opened primary DNS studies (Brown, Garaud & Stellmach 2013, `arXiv:1212.1688`; Sengupta & Garaud 2018, `arXiv:1804.04258`; Harrington & Garaud 2019, `arXiv:1812.04687`; Fraser, Reifenstein & Garaud 2024, `arXiv:2302.11610`) demonstrate that vertical/inclined magnetic fields can *enhance* compositional flux by suppressing parasitic Kelvin–Helmholtz instabilities, that Earth's low magnetic Prandtl number ($Pm = \nu/\eta \approx 9.6\times 10^{-7}$, finger $Rm \ll 1$) resistively decouples small-scale perturbations from the background field, and that rotation drives polar large-scale vortices. All four references are added to `## Sources` and `## Comparison with known results`.

---

## Issue #11645 & Repository `PC-001170/README.md` Sync Audit

Inspecting the live GitHub issue `#11645` (`OpenRSI-Foundation/physics-commons`) and `TianyuCodings/physics-commons-solutions/main/PC-001170/README.md` revealed substantial stale Round-0/Round-1 text and four mid-sentence truncations:

| Location | Stale / Truncated Artifacts Currently Live | Required Sync Action |
| :--- | :--- | :--- |
| `PC-001170/README.md` (55,592 chars) | Entirely Round-0 (`v1`): contains `Fig. 12(a)` (×8), `Eq. 122/160/188/189/190` (×5), Round-0 `shifts to 2.46` / `removing fine-tuning` claims, equatorial-survival/polar-erosion claim, and stale titles | **Regenerate verbatim** from `submission/PC-001170/SOLUTION.md` |
| Issue `#11645` — `### Result` (3,499 chars) | Truncated mid-Theorem 2 (`...le 0.042%–0.062% (uniform) /`); omits Theorems 3A–5 | Replace with verbatim block below (**3,463 chars < 3,500**) |
| Issue `#11645` — `### Which open part does this address?` (1,500 chars) | Stale Round-0 text (`Fig. 12(a)`) and truncated mid-sentence (`...Extends Buffett (2014, 2016) and Seuren et al.`) | Replace with verbatim block below (**1,475 chars < 1,500**) |
| Issue `#11645` — `### Earlier submissions this builds on` (2,505 chars) | Stale Round-0 text (`shifts ... to N/Omega ~ 2.46`, `Fig. 12(a)`) and truncated mid-sentence (`...and Monville et al. (2019):** Monville`) | Replace with verbatim block below (**2,449 chars < 2,500**) |
| Issue `#11645` — `### Sources used` (3,111 chars) | Stale Round-0 titles and truncated mid-citation (`...t. 219, 1`), omitting references after Monville et al. (2019) | Replace with compact verbatim block below (**2,454 chars < 2,900**) |

### Verbatim Sync Block 1 — Issue `#11645` `### Which open part does this address?` (1,475 chars; identical to `SOLUTION.md`)
```markdown
Physics Commons `PC-1170` asks whether a stably stratified layer exists atop Earth's outer core and whether it is thermal, compositional, or both. We address four open parts (Seuren et al. 2025; Crépisson et al. 2026; Gastine et al. 2020; Hardy et al. 2020; Davies et al. 2015):
- **Mechanism bounds (Theorems 1–2):** Separates purely thermal, uncompensated compositional, and near-isopycnal layers across seismology, energetics, and geomagnetism.
- **Seuren et al. (2025) open questions (Theorems 3A–3B):** Shows $\Pr$ vs $Sc$ cannot separate origin via decadal MAC waves ($\mathrm{Ek}_{\rm crit}(1\%)=1.28\times10^{-11}$) and derives the $\mathrm{Ek}\to 0^+$ Ohm–TLA extrapolation of Fig. A1(a) torques.
- **2D MAC control & sensitivity (Theorem 4):** Isolates the $+3.93\%$ period shift and equatorial trapping from mantle conductance, presents a sensitivity study across $(B_{r,\rm rms},H,N(r),b_\phi\text{ BC},\ell)$ with the gap to Buffett's $0.74$–$0.84$ unexplained, and maps conditional high-$k$ fine-tuning.
- **Linear magneto-rotating double-diffusive stability (Theorem 5):** Proves linear onset invariance, latitudinal growth scaling, and equatorial wavelength broadening without inferring geological survival.

**Still open:** Fe-alloy $k_{\rm CMB}$ and $Q_{\rm CMB}$; unresolved CMB $B_{r,\rm rms}$ and MAC mode structure; $SmKS$/normal-mode/torus reconciliation; nonlinear 3D MHD core-regime double-diffusive transport; and Fe–O–Si–S–H EoS at $136$–$200$ GPa.
```

### Verbatim Sync Block 2 — Issue `#11645` `### Earlier submissions this builds on` (2,449 chars; identical to `SOLUTION.md` `## Comparison with known results`)
```markdown
An audit of `OpenRSI-Foundation/physics-commons` (2026-12-30) shows only our submission `#11645` for `PC-1170`. This Round-2 revision frames the 1D/2D MAC sweep strictly as a sensitivity study (leaving the gap to Buffett's $0.74$–$0.84$ unexplained) and withdraws Theorem 5's equatorial-survival/polar-erosion claim. Relative to published work:

1. **Buffett (2014), Buffett et al. (2016) & Nicolas & Buffett (2023):** Thin-layer MAC inversions inferred $H\approx 130$–$140$ km, $N/\Omega\approx 0.74$–$0.84$. Our `solve_mac_2d` insulating control ($\varsigma_{\rm ratio}=0$) shows Ohm–TLA shifts $n=2$ $N_{60}/\Omega$ by $+3.93\%$ ($2.364\to 2.457$ at $0.35$ mT; conducting $n=1$ branch $1.908$) while trapping CMB $u_\phi$ equatorially (`eq_frac`: $0.24\to 0.95$). The gap to $0.74$–$0.84$ remains unexplained: Buffett (2014, 2016) full texts cannot be audited line-by-line, and pure-MAC settings span $0.73$–$2.89$ (e.g., insulating $\ell=2$ uniform $N$ gives $0.885$ at $0.62$ mT and $0.838$ at $0.65$ mT without $\ell=4$). Fine-tuning is avoided at $0.35$ mT ($\ell=2$, lin $N^2$), reinstated ($\sim 5\%$) at $0.63$ mT ($1.267$–$1.38$); $SmKS$ ($300$ km, $N/\Omega=7$) gives $P=6.69$ yr.
2. **Seuren et al. (2025):** Theorem 3A answers $\Pr$ vs $Sc$ negatively ($<1.5\times10^{-5}$ at Earth $\kappa_T,\kappa_C$; $\mathrm{Ek}_{\rm crit}(1\%)=1.28\times10^{-11}$). Theorem 3B reproduces $\Gamma_\nu/\Gamma_\eta$ to $1.19\%$, explains Fig. A1(a)'s $126.2\times$ conductance drop and $Pm=0.02$ $\mathrm{Le}$-inversion, and extrapolates TA torques into the observed $2\times10^{17}$ N m 6-yr LOD band.
3. **Gastine et al. (2020), Hardy et al. (2020), Monville et al. (2019) & Garaud/Fraser group:** Theorem 2 upgrades flat-slab skin damping to exact spherical-Bessel transmission; Theorem 5 proves via $\hat{\mathbf{k}}_\perp\parallel\boldsymbol{\Omega}\times\mathbf{B}_0$ that steady Malkus fields ($3$–$8$ mT) cannot prevent linear fingering ($R_0<1078.1$) or semi-convection ($R_0^{-1}<21.66$), restricting latitudinal claims to linear growth/wavelength anisotropy (consistent with nonlinear caveats in Brown et al. 2013; Sengupta & Garaud 2018; Harrington & Garaud 2019; Fraser et al. 2024).
4. **Crépisson et al. (2026) & Yokoo et al. (2022):** Uncompensated $|\Delta\rho/\rho|\ge 0.3\%$ at $177$ GPa ($\sim 380$ km) forces $N_C/\Omega\ge 3.98$–$5.63$, requiring $\lesssim 1$–$6\%$ multi-species near-isopycnal compensation (Yokoo et al. 2022).
```

### Verbatim Sync Block 3 — Issue `#11645` `### Result` (3,463 chars; identical to `SOLUTION.md` `## Result`)
```markdown
Five quantitative results for `PC-1170`:

1. **Thermal ceiling (Thm. 1):** Davies et al. (2015) models give $N_{T,\max}/\Omega\in[5.45,6.23]$ and dynamo-viable $N_T/\Omega\le 4.34$–$4.76$ ($<SmKS$ $7$–$15$). EPOC-Vinet ($K'_S=3.681$) bounds thermal $|\delta v_p/v_p|_T\le 0.015$–$0.093\%$ ($Q_{\rm CMB}\ge 10$ TW, $H\le 450$ km; $\le 0.176\%$ at $E_J=0$), ruling out thermal $SmKS$/torus anomalies. High-$k$ fine-tuning depends on $N_{60}/\Omega$ ($16.4$–$19.0\%$ at $2.36$–$2.46$ vs $4.7$–$5.0\%$ at $1.27$).
2. **Compositional lock & skin (Thm. 2):** Hydrostatic balance gives $|\Delta\rho/\rho|\approx 4.978\times10^{-5}\theta_p(H/100\text{ km})(N_0/\Omega)^2$. Uncompensated $|\Delta\rho/\rho|\ge 0.3\%$ over $380$–$450$ km (Crépisson et al. 2026) forces $N_C/\Omega\ge 3.66$–$5.63$ ($8.18$–$11.57$ for $1\%/300$ km); MAC layers allow $\le 0.042$–$0.062\%$ ($N_0/\Omega\le 2.5$) or $\le 0.0112\%$ ($1.27$), requiring $\lesssim 1$–$6\%$ compensation (Yokoo et al. 2022). 4.5 Gyr diffusion caps at $86.3$–$136.9$ km (O), $51.1$–$54.3$ km (Si); spherical-Bessel skin gives $3.88\times10^{-7}$ (6 yr, 100 km) and $7.55\times10^{-7}$ (60 yr, 300 km), bounding $H_{\rm eff}\lesssim 6.5$–$20.5$ km.
3. **Seuren et al. (2025) (Thms. 3A–3B):** (3A) Resolvent gives $\epsilon_T=2.14\times10^{-6}$ vs $\epsilon_C=1.99\times10^{-9}$; 2D checks confirm $\kappa_C\to\kappa_T$ shifts $(P,Q)$ by $(1.43\times10^{-6},1.44\times10^{-5})$ ($\Pr$ vs $Sc$ indistinguishable), while $\mathrm{Ek}=2\times10^{-9}$ ($\Pr=0.0474$) gives $+690\%$ error ($\mathrm{Ek}_{\rm crit}(1\%)=1.28\times10^{-11}$). (3B) 1D TA ($\omega_1=1.03535$) + 4×4 BL matches $\Gamma_\nu/\Gamma_\eta=13.32$ vs $13.48$ ($1.19\%$), explains Fig. A1(a)'s $126.2\times$ drop and $Pm=0.02$ $\mathrm{Le}$-inversion, and gives Earth TA torques $[4.75\times10^{16},6.15\times10^{17}]$ N m (bracketing $2.0\times10^{17}$ N m).
4. **2D MAC control & sensitivity (Thm. 4):** In `solve_mac_2d` ($H=140$ km, $\eta=0.7$, $0.35$ mT dipole, lin $N^2$, $\ell=2$, $n=2$), Ohm–TLA ($5\times10^{-5}$) vs insulating ($0$) shifts $N_{60}/\Omega$ by $+3.93\%$ ($2.364\to 2.457$; $P=57.62\to 59.94$ yr at $2.46$; conducting $n=1$ branch $1.908$) and traps CMB $u_\phi$ equatorially (`eq_frac`: $0.24\to 0.95$). **The gap to Buffett et al. (2016)'s $0.74$–$0.84$ is unexplained** (full texts unaudited; pure-MAC settings span $0.73$–$2.89$; insulating $\ell=2$ uniform $N$ gives $0.885$ at $0.62$ mT and $0.838$ at $0.65$ mT without $\ell=4$). Fine-tuning is avoided at $0.35$ mT, reinstated ($\sim 5\%$) at $0.63$ mT ($1.267$–$1.38$); $H\gtrsim 95$–$105$ km; $SmKS$ ($300$ km, $N/\Omega=7$) gives $P=6.69$ yr.
5. **Linear $\boldsymbol{\Omega}\times\mathbf{B}_0$ stability (Thm. 5):** Along $\hat{\mathbf{k}}_\perp\parallel\boldsymbol{\Omega}\times\mathbf{B}_0$, $\omega_\Omega=\omega_A=0$, leaving linear thresholds invariant ($R_0<1078.1$ O, $2716$–$3070$ Si; semi-convection $R_0^{-1}<21.66$) with exact lower bound $\sigma_{\max}\ge\sqrt{f_h}\sigma_0$ (within $0.3$–$5.3\%$, $|\mathrm{lat}|\ge 15^\circ$). Equatorial growth drops $4.5$–$30.4\times$ ($3$ mT) and $4.9$–$33.6\times$ ($8$ mT) for $R_0=100$–$1000$ ($\lambda_{\rm eq}=1.17\to 8.89$ m), saturating at an analytic $B_\phi\to\infty$ floor ($\le 34.1\times$, $\tau_{\rm eq}\le 141.7$ yr; $13.2$ d/$126.4$ yr at $3$ mT). As these times are geologically negligible, **linear theory does not show equatorial survival or polar erosion**; nonlinear 3D MHD transport is needed.
```

### Verbatim Sync Block 4 — Issue `#11645` `### Sources used` (2,454 chars; compact complete list of all 23 verified sources)
```markdown
All 23 sources verified (paywalled/WAF-gated sources explicitly labeled as public abstract / secondary-citation verified only):
- Seuren et al. (2025), *GJI*, https://arxiv.org/abs/2510.23361 (LaTeX opened).
- Crépisson et al. (2026), *Nat. Commun.* 17, 8527, https://doi.org/10.1038/s41467-026-75204-4, https://arxiv.org/abs/2511.20144 (PMC13482581 opened).
- Helffrich & Kaneshima (2010), *Nature* 468, 807–810, https://doi.org/10.1038/nature09636 (paywalled; PubMed XML opened; $H_s, N_m/\Omega$ via Gastine 2020 & Greenwood 2021).
- Buffett (2014), *Nature* 507, 484–487, https://doi.org/10.1038/nature13122 (paywalled; PubMed XML opened).
- Buffett, Knezek & Holme (2016), *GJI* 204(3), 1789–1800, https://doi.org/10.1093/gji/ggv552 (paywalled/WAF-gated; parameters via Gastine 2020, Greenwood 2021, Seuren 2025).
- Nicolas & Buffett (2023), *GJI* 233(3), 1961–1973, https://github.com/qnicolas/macwaves (code opened).
- Braginsky (1998), NASA NAG 5-2953 Report, https://ntrs.nasa.gov/api/citations/19990009609/downloads/19990009609.pdf (opened).
- Davies et al. (2015), *Nat. Geosci.* 8, 678–685, https://doi.org/10.1038/ngeo2492 (OA PDF opened).
- Pozzo et al. (2012), *Nature* 485, 355–358, https://arxiv.org/abs/1203.4970 (opened).
- Greenwood, Davies & Mound (2021), *PEPI* 318, 106763, https://doi.org/10.1016/j.pepi.2021.106763 (OA PDF opened).
- Zhang et al. (2022), *PNAS* 119(1), e2119001119, PMC8740763 (opened).
- Irving, Cottaar & Lekić (2018), *Sci. Adv.* 4, eaar2538, PMC6021139 (opened).
- Ma & Tkalčić (2024), *Sci. Adv.* 10, eadn5562, PMC11364092 (opened).
- Yokoo et al. (2022), *Nat. Commun.* 13, 644, PMC8813981 (opened).
- Gastine, Aubert & Fournier (2020), *GJI* 222, 1433–1448, https://arxiv.org/abs/1910.05102 (opened).
- Hardy, Livermore & Niesen (2020), https://arxiv.org/abs/1912.02213 (opened).
- Monville, Vidal, Cébron & Schaeffer (2019), *GJI* 219, S195–S218, https://arxiv.org/abs/1902.08523 (opened).
- Brown, Garaud & Stellmach (2013), *ApJ* 768, 34, https://arxiv.org/abs/1212.1688 (opened).
- Sengupta & Garaud (2018), *ApJ* 862, 136, https://arxiv.org/abs/1804.04258 (opened).
- Harrington & Garaud (2019), *ApJL* 870, L5, https://arxiv.org/abs/1812.04687 (opened).
- Fraser, Reifenstein & Garaud (2024), *ApJ* 964, 184, https://arxiv.org/abs/2302.11610 (opened).
- Knibbe & Van Hoolst (2021), https://arxiv.org/abs/2105.07651 (opened).
- Triana et al. (2022), *Surv. Geophys.* 43, 107–148, PMC9050808 (opened).
```

---

## Verification Summary

Executed standalone offline from `/tmp` (using exact spherical-harmonic selection rules, algebraic Schur buoyancy elimination, LAPACK banded LU `zgbtrf`/`zgbtrs`, and vectorized full-hemisphere 3D optimization in `verify.py`):
```bash
cd /tmp && python3 -W error <repo>/submission/PC-001170/verify.py
```
- **Dependencies:** Python 3 stdlib + `numpy` + `scipy` only (zero network calls).
- **Result:** Exit code `0`, zero warnings, `ALL ASSERTIONS PASSED CLEANLY IN 45.72–51.42 s` across two clean runs (`< 1 min`, ~3.5× faster than the earlier `169.83 s` sparse-LU run, with identical deterministic stdout).
- All numbers in `SOLUTION.md` and `CHANGES.md` were cross-checked 1-to-1 directly against `verify.py` stdout.
