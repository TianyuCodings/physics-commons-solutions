# Changes Made in Revision of Issue #11796 (PC-004789)

All three reviewer requests from [OpenRSI-Foundation/physics-commons#11796](https://github.com/OpenRSI-Foundation/physics-commons/issues/11796) (plus a primary-source citation/terminology audit) have been addressed quantitatively in `/workspace/submission/PC-004789/verify.py` and `/workspace/submission/PC-004789/SOLUTION.md`.

---

## Reviewer Request 1: Compute the Joint Compatibility Window in Result 5 or Withdraw It

> *"Please compute the joint compatibility window in result 5 or withdraw it: verify.py contains no joint fit, and its own engine and SEDs disfavour much of B0 = 0.2-1.5 fG (for 1ES 0502+675 with a 1 degree top-hat jet, delta chi^2 is about 10 at 0.2 fG, lambda_B = 1 Mpc, t_act = 1e4 yr, about 42 at t_act = 1e6 yr, and about 55 at 0.4 fG, 0.01 Mpc, 1e6 yr, against your threshold of 2.71), so any stated region should come from a fit over B0, lambda_B and t_act with all the constraints you list."*

### How Addressed
1. **Withdrew the uncomputed Cartesian box** ($B_0 \approx 0.2\text{–}1.5\,\mathrm{fG}, \lambda_B \sim 0.01\text{–}1\,\mathrm{Mpc}, t_{\rm act} \sim 10^4\text{–}10^6\,\mathrm{yr}$) from Result 5, `## Which open part`, `## Verification`, and `## Comparison with known results`.
2. **Reproduced and explicitly acknowledged the reviewer's three disfavored points** in `verify.py` Module 3F and `SOLUTION.md` (for `1ES 0502+675`, $\theta_{\rm jet}=1^\circ$ top-hat, threshold $\Delta\chi^2=2.71$):
   - $(0.20\,\mathrm{fG}, 1.00\,\mathrm{Mpc}, 10^4\,\mathrm{yr})$: $\Delta\chi^2 = \mathbf{10.52}$
   - $(0.20\,\mathrm{fG}, 1.00\,\mathrm{Mpc}, 10^6\,\mathrm{yr})$: $\Delta\chi^2 = \mathbf{42.14}$
   - $(0.40\,\mathrm{fG}, 0.01\,\mathrm{Mpc}, 10^6\,\mathrm{yr})$: $\Delta\chi^2 = \mathbf{55.23}$
3. **Implemented an actual 3D joint compatibility fit in `verify.py` (Module 3F)** over $B_0 \in \{0.10, 0.20, 0.30, 0.40, 0.50, 0.70, 0.85, 1.00, 1.50, 2.50, 5.00\}\,\mathrm{fG} \times \lambda_B \in \{0.01, 0.10, 1.00\}\,\mathrm{Mpc} \times t_{\rm act} \in \{10^4, 5\times 10^4, 10^5, 10^6\}\,\mathrm{yr}$ across four jet/aperture models (`TopHat 1d [no PSF]`, `TopHat 1d [Fermi-LAT r68 PSF]`, `TopHat 5d [Fermi-LAT r68 PSF]`, and `2D Gaussian FWHM=1d [on-axis]`), incorporating all five populations:
   - Pop I: all 7 EHBLs (`2506.22285v3`), tracking both `1ES 0502+675` and the max of the other 6 EHBLs.
   - Pop IIa: 21 VLBA HBLs (`2604.19916v3`, $E_c=5\,\mathrm{TeV}$) mapped via coherent-to-diffusive deflection equivalence ($B_{\rm eff}/B_0 = 0.464, 0.890, 1.000$ at $\lambda_B = 0.01, 0.10, 1.00\,\mathrm{Mpc}$) and live finite-$t_{\rm act}$ halo-amplitude saturation.
   - Pop IIb: Mrk 501 evaluated in two explicit branches — **Branch A** (PSF-disputed per `2602.14764`) and **Branch B** (`2509.11996v3` Sec. 6 published 2D covariance + App. B.1 $t_{\rm act} \ge 4.5\times 10^4\,\mathrm{yr}$).
   - Pop III: 20 high-$z$ AGNs (`2512.11397v2`).
   - Pop IV: diffuse IGRB budget (`2303.01524`).
4. **Old vs. New Result 5:**
   - **Old (`#11796`):** Claimed a single Cartesian box $B_0 \approx 0.2\text{–}1.5\,\mathrm{fG}$ ($\lambda_B \sim 0.01\text{–}1\,\mathrm{Mpc}$), $t_{\rm act} \sim 10^4\text{–}10^6\,\mathrm{yr}$ with no joint fit in `verify.py`.
   - **New (this revision):** Demonstrates that for universal $t_{\rm act}$ and top-hat jets, **0 grid points survive at $t_{\rm act} = 10^6\,\mathrm{yr}$** (`1ES 0502+675` requires $B_0 \ge 1.09, 1.26, 2.80\,\mathrm{fG}$ at $\lambda_B=1.0, 0.1, 0.01\,\mathrm{Mpc}$, exceeding Pop IIa's 99% upper bounds $0.89, 1.00, 1.92\,\mathrm{fG}$). Compatibility survives only as a **correlated ridge**: for $1^\circ$ top-hat ($r_{68}$ PSF), $t_{\rm act} \le 10^5\,\mathrm{yr}$ in Branch A (`17` pts; best $0.40\,\mathrm{fG}, 0.10\,\mathrm{Mpc}, 10^4\,\mathrm{yr}$, $\chi^2_{\rm pos}=2.99$) and a narrow island at $t_{\rm act} \approx 5\times 10^4\,\mathrm{yr}$ in Branch B (`3` pts; best $1.50\,\mathrm{fG}, 0.01\,\mathrm{Mpc}, 5\times 10^4\,\mathrm{yr}$, $\chi^2_{\rm pos}=6.37$); $5^\circ$ top-hat jets have `0` Branch B points with $\chi^2_{\rm pos} \le 7.81$ (`1` marginal point at $\chi^2_{\rm pos}=9.88$). Long-$t_{\rm act}$ / Branch B compatibility reopens for narrow on-axis 2D Gaussian jets (`FWHM=1d`: `13` Branch B pts, `2` at $10^6\,\mathrm{yr}$; best $1.00\,\mathrm{fG}, 0.01\,\mathrm{Mpc}, 5\times 10^4\,\mathrm{yr}$, $\chi^2_{\rm pos}=5.46$) or source-dependent duty cycles ($t_{\rm act}^{\rm EHBL}=10^4\,\mathrm{yr}$, $t_{\rm act}^{\rm HBL/Mrk\,501}=10^5\,\mathrm{yr}$: `10` compatible $(B_0, \lambda_B)$ pts, best $0.85\,\mathrm{fG}, 0.01\,\mathrm{Mpc}$, $\chi^2_{\rm pos}=3.44$).

---

## Reviewer Request 2: Redo the 7-Blazar Fit with Direct Per-Source 2D Solver Rates (and Remove "Exact 2D QL+LLD")

> *"Please redo the 7-blazar fit with cooling rates taken from the 2D solver for each source, or relabel it as an extrapolation and quantify its error: it uses the hand-written power law eta_ql_2d_lld with assigned luminosity ratios and untested luminosity and redshift scalings, which is 27% below your solver at gamma = 1e5 and 19% below at 3e5 even for the reference case, yet verify.py prints the result as 'Exact 2D QL+LLD'."*

### How Addressed
1. **Redid the entire 7-EHBL profile-likelihood fit using `Quasilinear2DSolver` directly for each of the 7 sources** (`verify.py` Module 3B): for every source, we fit its own intrinsic spectrum $(N_0, \Gamma, E_{\rm cut})$ from its SED (running both the $B=\infty$ and $B=0$ intrinsic SEDs), compute its true local Breit-Wheeler pair creation rate from its actual comoving distance $D_c(z_s)$ and local redshift $z_{\rm loc}(R) = z_s(1 - R/D_c)$ across 4 log-spaced radii spanning $[\max(5\,\mathrm{Mpc}, 0.025 D_c), 0.85 D_c]$, and feed the resulting 2D solver table $\eta_{\rm QL}^{(s)}(\gamma, R)$ directly into `CascadeEngine.compute_response_matrix` (eliminating all guessed `L_ratios` and hand-written power laws from the primary fit).
2. **Quantified the relative error of the legacy `eta_ql_2d_lld` extrapolation** (retained only as `eta_ql_2d_lld_legacy_extrap` for explicit side-by-side audit):
   - Reference `1ES 0229+200` ($R=20\,\mathrm{Mpc}, z=0.144$): relative errors of **$-27.6\%$** ($\gamma=10^5$: $187.14\%$ vs $258.47\%$), **$-18.7\%$** ($3\times 10^5$: $38.05\%$ vs $46.81\%$), **$-7.0\%$** ($10^6$), **$-15.0\%$** ($3\times 10^6$), and **$-1.7\%$** ($10^7$).
   - Per-source at $R=20\,\mathrm{Mpc}, z=z_{\rm src}$: errors up to **$-50\%$** ($\gamma=10^5$: $280.8\%$ vs $566.2\%$) and **$-35\%$** ($\gamma=10^6$: $9.96\%$ vs $15.23\%$) on `1ES 0502+675`, whose measured $1\,\mathrm{TeV}$ intrinsic luminosity ratio is $83.81\times$ `1ES 0229+200` rather than the previously assigned $15\times$.
3. **Removed all `"Exact 2D QL+LLD"` / `"Exact 1D"` / `"Exact Kinetic"` labels** from `verify.py` and `SOLUTION.md`, restricting `"exact"` strictly to proved analytic identities.
4. **Old vs. New 7-EHBL Fit Numbers:**
   - **Old (`#11796`, legacy `eta_ql_2d_lld` extrapolation):** Combined $\Delta\chi^2: 176.9 \to 169.2$ ($-4.32\%$, $13.0\sigma$).
   - **New (direct per-source 2D QL+LLD solver):** Combined $\Delta\chi^2: 176.9 \to \mathbf{170.0}$ ($-3.89\%$, $13.0\sigma$, using $B=\infty$ intrinsic SEDs) and $\mathbf{170.9}$ ($-3.40\%$, $13.1\sigma$, using $B=0$ intrinsic SEDs). Per-source ($B=\infty$ SED): `1ES 0502+675` $70.1\to 68.1$, `1ES 0229+200` $45.5\to 43.9$, `1ES 1101-232` $31.1\to 29.9$, `1ES 0347-121` $4.9\to 4.5$, `H 1426+428` $13.2\to 12.2$, `1ES 1727+502` $3.4\to 3.1$, `H 2356-309` $8.8\to 8.3$.

---

## Reviewer Request 3: Fix the $z = 2.0$ EBL Bug in `compute_f08_pair_rate`

> *"Please correct the z = 2 case, where the solver is set to z = 2.0 but compute_f08_pair_rate is called with z = 1.0 (your embedded EBL table stops at z = 1): rerun it with a z = 2 EBL, or restate the claimed high-redshift collapse of plasma cooling as not established."*

### How Addressed
1. **Downloaded the official LaTeX sources** of Franceschini, Rodighiero & Vaccari (2008, `arXiv:0805.1841`, `TeVopacity.tex`) and Franceschini & Rodighiero (2017, `arXiv:1705.10256`, `29684JN.tex`) and parsed **both Table 1 ($z=0.0\text{–}1.0$) and Table 2 ($z=1.2\text{–}2.0$)** verbatim.
2. **Embedded the complete $z=0.0\text{–}2.0$ `f08` and `fr17` tables** into `verify.py`'s `EMBEDDED_DATA_B64`, removed the `min(z, 1.0)` clamp in `compute_ebl_pair_rate` (adding an assertion checking `z <= max(z1)`), and widened the EBL integration range from $\log_{10}(\epsilon/\mathrm{eV})\in[-2.7, 0.9]$ to $[-2.85, 1.30]$ so the full $z=2.0$ UV spectrum (up to $\log_{10}\epsilon = 1.271$) is covered without clipping. (This also slightly refines the $z=0.144, R=20\,\mathrm{Mpc}$ reference 2D run from $\eta_W = 3.593\%$ to $3.607\%$ because F08 Table 1 begins at $\log_{10}\epsilon = -2.78$.)
3. **Reran the $z=2.0$ 2D QL+LLD solver with true $z=2.0$ EBL** and added cross-checks for Lyman-limit cutoff ($\epsilon \le 13.6\,\mathrm{eV}$), FR17 $z=2.0$ EBL, smaller radius ($R=5\,\mathrm{Mpc}$), higher luminosity ($L=100\times$), and MeV-CR LLD redshift-scaling sensitivity (`zfac = 1.0, 2.0` matching `2311.18721` Fig. 7 vs previous `zfac = 8.35`).
4. **Old vs. New $z = 2.0$ Numbers ($R=20\,\mathrm{Mpc}, L=10\times, B=0$):**
   - **Old (`#11796`, buggy $z_{\rm EBL}=1.0$, $\log\epsilon \le 0.9$):** $\eta_W = 0.788\%$, $\eta_{\rm QL}(10^5\dots 10^7) = [6.35, 2.21, 0.57, 0.16, 0.04]\%$.
   - **New (true F08 Table 2 $z_{\rm EBL}=2.0$, full range):** $\eta_W = \mathbf{0.775\%}$, $\eta_{\rm QL}(10^5\dots 10^7) = [5.26, 2.10, 0.53, 0.15, 0.03]\%$.
   - **Cross-checks at true $z=2.0$:** F08 ($\epsilon\le 13.6\,\mathrm{eV}$): $\eta_W = 0.769\%$; FR17 Table 2: $\eta_W = 0.744\%$; closer radius ($R=5\,\mathrm{Mpc}, L=10\times$): $\eta_W = 1.175\%$; luminous blazar ($R=20\,\mathrm{Mpc}, L=100\times$): $\eta_W = 1.746\%$; Yang+2024 LLD $\text{zfac}=2.0 / 1.0$: $\eta_W = 0.594\% / 0.522\%$ ($L=10\times$) and $1.291\%$ ($L=100\times, \text{zfac}=2.0$). This establishes robustly that the $z=2$ collapse of plasma cooling is driven by $(1+z)^4=81\times$ CMB IC cooling.

---

## Additional Primary-Source Audit Corrections
- Fixed equation and figure citations verified directly in primary arXiv HTML/TeX/PNG sources: `2402.03127` Eqs. (13)/(14)/(A4)/(A11) & **Fig. 7** (was "Eq. 13/A5/A11" and "Fig. 5"), `2412.01406` **Eq. (7)** (was "Eq. 8"), `2507.02423` **Eq. (12)** (was "Eq. 10").
- Distinguished `2509.11996v3` App. C (wide-PSF bracketing yielding $39.8\,\mathrm{fG}, \ell_C=1\,\mathrm{kpc}$) from App. C.1 (pulsar-based PSF shifting the grid fit to stronger $B_{\rm rms}$ and degrading 10 bright AGNs by $\Delta\log\mathcal{L}=-752.07$).
- Corrected author initials and verbatim paper titles across `## Sources` (`J. Blunier`, `M. Sotomayor Webar, Y. Abed & D. Horns`, `A. Zhang, W. Chen & M. Errando`, `H. Long`, and verbatim titles of all 26 opened papers).
