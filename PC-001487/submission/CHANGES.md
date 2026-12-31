# Revision Summary for PC-001487 (`PC-1487`, Issue `#12708`)

Every point from the `revision-1` review on issue `#12708` has been addressed in `SOLUTION.md` and `verify.py`. All numerical results below have been independently recomputed and verified by `python3 -B -W error /workspace/submission/PC-001487/verify.py` (exit code `0`, zero warnings, `35.6` s single-threaded runtime from `/tmp`, byte-identical replay).

---

## Request 1: Include $\eta_8$ exchange at $m_\pi = 420\,\mathrm{MeV}$ ($\mathrm{SU}(3)_f$-symmetric B450 and N202 ensembles) and redo all dependent fits, poles, bootstraps, and chiral extrapolations

### What changed
- **Exact $\mathrm{SU}(3)_f$ derivation and code verification**: Added an explicit 9-dimensional Gell-Mann flavor-algebra verification in `verify.py` (`verify_hqss_ope_and_su3_algebra`, max error `4.44e-16`) confirming that on the $\mathrm{SU}(3)$-flavour-symmetric CLS ensembles B450 and N202 ($\kappa_u = \kappa_d = \kappa_s$, $m_{\eta_8} = m_K = m_\pi = 420\,\mathrm{MeV}$, $f_{\eta_8} = f_\pi = 105.5\,\mathrm{MeV}$, zero $\eta_8$–$\eta_0$ mixing), the $I = 0$ flavor-antisymmetric $BB^*$ and $B^*B^*$ channels ($\mathbf{3}_A \subset \bar{\mathbf{3}} \otimes \bar{\mathbf{3}}$) receive $\pi$ ($-3$), $K$ ($0$, forbidden by strangeness conservation), and $\eta_8$ ($+\frac{1}{3}$) exchange, yielding total light-flavour factor $-\frac{8}{3}$ and rescaling all pseudoscalar-exchange blocks and $N/D$ LHC discontinuities at $m_\pi = 420\,\mathrm{MeV}$ by $\frac{-8/3}{-3} = \frac{8}{9}$.
- **Redid all dependent fits, poles, 3D plane-wave FV checks, chiral extrapolations, unitary crossings, $D_2$ counterterm scans, and correlated MC bootstraps** (expanding the bootstrap to run **both** coupled $^3S_1$–$^3D_1$ and pure $^3S_1$, and removing an artificial `-6.5 MeV` real-part cutoff in the bootstrap resonance classifier that previously misclassified valid Sheet-II resonances between `-6.5` and `-8.1 MeV`).
- **Physical-point chiral extrapolation**: Reported the primary $\mathrm{SU}(2)$ $\pi$-only extrapolation ($D_2 = 0$, directly matching the reviewer's spot check where pure $^3S_1$ at $\Lambda = 0.9\,\mathrm{GeV}$ drops from $-1.106$ to $-0.534\,\mathrm{MeV}$) alongside an explicit physical-$\eta$ sensitivity check ($m_\eta = 547.86\,\mathrm{MeV}$, $f_\eta = 1.3 f_\pi$) and unitary-crossing calculations along both $\pi$-only and $\pi + \text{GMO-}\eta_8$ trajectories.

### Old vs. New Quantitative Comparison

| Quantity | Previous ($C = -3$, $\pi$ only) | Revised ($C = -\frac{8}{3}$, $\pi + \eta_8$, factor $\frac{8}{9}$) |
| :--- | :---: | :---: |
| $\xi_{\rm PS}(BB^*, 420\,\mathrm{MeV}, g_b = 0.568)$ | $2.0499$ ($5.43\times$ $DD^*(280)$) | **$1.8222$** ($4.83\times$ $DD^*(280)$) |
| $\xi_{\rm PS}(BB^*, 420\,\mathrm{MeV}, g_b = 0.500)$ | $1.5885$ ($4.21\times$ $DD^*(280)$) | **$1.4120$** ($3.74\times$ $DD^*(280)$) |
| $N/D$ $[0,1]$ ($\rho=0.00$): $\chi^2/6$, $E_{\rm zero}$, $E_{\rm res}$ | $2.750$, $-6.29$, $-2.32 \mp 3.96i\,\mathrm{MeV}$ | **$2.829$, $-6.55$, $-2.56 \mp 3.94i\,\mathrm{MeV}$** |
| $N/D$ $[0,1]$ ($\rho=0.50$): $\chi^2/6$, $E_{\rm zero}$, $E_{\rm res}$ | $3.721$, $-6.56$, $-2.55 \mp 3.04i\,\mathrm{MeV}$ | **$3.839$, $-6.81$, $-2.78 \mp 2.92i\,\mathrm{MeV}$** |
| ChEFT $^3S_1$ ($\Lambda=0.7$–$1.3$, $\rho=0$): $\chi^2/6$, $E_{\rm res}$ | $2.583$–$2.631$, $(-1.88\text{ to }-2.05) \mp (3.97\text{ to }4.10)i$ | **$2.663$–$2.718$, $(-2.13\text{ to }-2.31) \mp (3.97\text{ to }4.13)i$** |
| ChEFT $^3S_1$ ($\Lambda=0.9$, $\rho=0.5$): $\chi^2/6$, $E_{\rm res}$ | $3.476$, $-2.26 \mp 3.19i\,\mathrm{MeV}$ | **$3.611$, $-2.51 \mp 3.08i\,\mathrm{MeV}$** |
| ChEFT $^3S_1$–$^3D_1$ ($\Lambda=0.9$, $\rho=0$): $\chi^2/6$, $E_{\rm res}$ | $2.699$, $-1.98 \mp 4.19i\,\mathrm{MeV}$ | **$2.774$, $-2.24 \mp 4.21i\,\mathrm{MeV}$** |
| ChEFT $^3S_1$–$^3D_1$ ($\Lambda=0.9$, $\rho=0.5$): $\chi^2/6$, $E_{\rm res}$ | $3.605$, $-2.42 \mp 3.39i\,\mathrm{MeV}$ | **$3.721$, $-2.71 \mp 3.30i\,\mathrm{MeV}$** |
| ChEFT $^3S_1$–$^3D_1$ ($\Lambda=0.9$, $g_b=0.500$): $\chi^2/6$, $E_{\rm res}$ | $2.858$, $-2.56 \mp 4.22i\,\mathrm{MeV}$ | **$2.926$, $-2.85 \mp 4.20i\,\mathrm{MeV}$** |
| 4-channel $BB^*$–$B^*B^*$ ($\rho=0 / 0.5$): $\chi^2/5$, $E_{\rm res}$ | $2.838 / 3.821$, $-2.38 \mp 4.12i / -2.93 \mp 3.15i$ | **$2.888 / 3.896$, $-2.59 \mp 4.14i / -3.16 \mp 3.05i$** |
| 3D plane-wave FV vs. Lüscher (B450 / N202) | $-3.7\,\mathrm{keV}$ / $+3.3\,\mathrm{keV}$ | **$-22.1\,\mathrm{keV}$ / $+4.4\,\mathrm{keV}$** ($82\times / 221\times < \sigma_{\rm stat}$) |
| Pure $^3S_1 \to m_\pi=135$ ($\pi$-only, $\Lambda=0.7, 0.9, 1.1, 1.3$) | $-0.341, -1.106, -1.815, -2.202\,\mathrm{MeV}$ | **$-0.070, \mathbf{-0.534}, -1.055, -1.403\,\mathrm{MeV}$** |
| Pure $^3S_1 \to m_\pi=135$ ($\pi+\text{phys }\eta$, $\Lambda=0.7$–$1.3$) | *not computed* | **$-0.315, -1.100, -1.879, -2.388\,\mathrm{MeV}$** |
| Coupled $^3S_1$–$^3D_1 \to m_\pi=135$ ($\pi$-only, $\Lambda=0.7, 0.9, 1.1$) | $-2.586, -6.505, -12.107\,\mathrm{MeV}$ | **$-2.403, -6.738, -13.431\,\mathrm{MeV}$** ($\pi+\eta$: $-2.594, -6.700, -12.681$) |
| Unitary crossing $m_\pi^*$ ($^3S_1$ / $^3S_1$–$^3D_1$, $\Lambda=0.9$) | quoted $\sim 230$–$310\,\mathrm{MeV}$ | **$197.6$–$240.4\,\mathrm{MeV}$ ($^3S_1$) / $327.2$–$328.7\,\mathrm{MeV}$ ($^3S_1$–$^3D_1$)** |
| Conditional MC $^3S_1$–$^3D_1$ ($420\,\mathrm{MeV}$, $\rho=0 / 0.5$) | $P(\text{Res}) = 90.0\% / 90.0\%$ | **$P(\text{Res}) = 96.7\% / 95.0\%$** ($E_{\rm res}$ med $-2.40 \mp 4.42i / -2.81 \mp 3.97i$) |
| Conditional MC $^3S_1$ ($420\,\mathrm{MeV}$, $\rho=0 / 0.5$) | *not computed* | **$P(\text{Res}) = 86.7\% / 81.7\%$** ($135\,\mathrm{MeV}$ $\pi$-only: $93.3\% / 95.0\%$, $-0.58 / -0.66\,\mathrm{MeV}$) |

---

## Request 2: Limit headline conclusions to what the data support; accurately represent Sec. 6.5.5 of Stump (`2611.37496`); credit Du et al. (`2303.09441`) for the LHC virtual-pole bound

### What changed
- **Statistical framing & conditional conclusions**:
  - Updated the title, `## Result`, `## Claim`, `## Which open part`, and `## Comparison with known results` to remove all "overturning", "refutation", and "resolution" claims.
  - Explicitly reported linear ERE goodness-of-fit $p$-values ($\chi^2/\mathrm{dof} = 3.748/6$, $p = 0.71$ at $\rho_{\rm stat}=0.00$; $5.157/6$, $p = 0.52$ at $\rho_{\rm stat}=0.50$) alongside the modest $\Delta\chi^2 = -0.82$ to $-1.55$ from imposing $\pi + \eta_8$ exchange.
  - Explicitly stated that the 8 $m_\pi = 420\,\mathrm{MeV}$ lattice levels alone do **not** statistically reject linear ERE or overturn Stump's virtual-state reading, and qualified the Sheet-II subthreshold resonance assignment, negative $r_0$, amplitude zero, and all bootstrap fractions (`81.7%–96.7%`) as **conditional on imposing the chiral $\pi+\eta_8$ LHC model**.
- **Accurate representation of Sec. 6.5.5 of Stump (`arXiv:2611.37496`)**:
  - Verified Sec. 6.5.5 directly from Stump's LaTeX source (`chapters/06_Results.tex`, line 521) and replaced the earlier mischaracterization ("weak-LHC hypothesis") with what Sec. 6.5.5 actually states: that the $BB^*$ ERE virtual-bound-state pole ($-2\,\mathrm{MeV}$) lies **farther from the left-hand cut** ($-8.08\,\mathrm{MeV}$) than in $DD^*$, so Stump expects a smaller influence on the pole position (while noting in Ch. 7 that the LHC likely still affects the shallow $BB^*$ state). We present $\xi_{\rm OPE+\eta} = 1.8222$ as a complementary observation showing that the *discontinuity strength* of the cut remains large despite the greater pole-to-cut distance.
- **Explicit credit to Du et al. (`arXiv:2303.09441`)**:
  - Explicitly credited Du et al. (`Phys. Rev. Lett. 131, 131903 (2023)`, `arXiv:2303.09441`) throughout `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results` for establishing that the $u$-channel LHC branch point sets the upper bound on real virtual-state pole binding energies, presenting our $N/D$ step strictly as a verification and quantitative evaluation for $BB^*$ ($-8.084\,\mathrm{MeV}$ at $420\,\mathrm{MeV}$, $-0.763\,\mathrm{MeV}$ at physical $m_{\pi^0}$).
- **Citation hygiene fix**: Corrected the author list and title of source #14 (`arXiv:2308.05466`) directly from its LaTeX source: Q. Meng, E. Hiyama, M. Oka, A. Hosaka, and C. Xu, *Doubly heavy tetraquarks including one-pion exchange potential*, Phys. Lett. B **846**, 138221 (2023).

---

## Request 3: Present two-pole coexistence as an illustrative model rather than a demonstration

### What changed
- Reframed the Feshbach-type two-pole calculation across `## Result`, `## Which open part`, `## Derivation`, `## Verification`, `## Comparison with known results`, and `verify.py` (renamed class `TwoPoleIllustrative`) strictly as an **illustrative two-pole coupled-channel model** testing *compatibility*, explicitly **not** a demonstration or proof of two-pole coexistence.
- Enumerated all four model assumptions explicitly in `## Result` and `## Derivation`: (i) bare compact level $|T_{bb}^0\rangle$ inserted by hand, (ii) hand-chosen coupling $g_T$, (iii) deep state held at $-55\,\mathrm{MeV}$ at $m_\pi = 420\,\mathrm{MeV}$ by a harmonic fit penalty, and (iv) deep level moved toward $-98\,\mathrm{MeV}$ at $m_\pi = 135\,\mathrm{MeV}$ via an assumed bare-energy shift $\Delta E_0 = -45\,\mathrm{MeV}$.
- Recomputed the illustrative model with the $\mathrm{SU}(3)_f$-symmetric $\pi + \eta_8$ factor $\frac{8}{9}$ and added a full $3 \times 3$ sensitivity table over $g_T \in \{0.15, 0.25, 0.35\}\,\mathrm{GeV}^{-1/2}$ and $\Delta E_0 \in \{0, -30, -45\}\,\mathrm{MeV}$ (for both $\pi$-only and $\pi + \eta$ at $135\,\mathrm{MeV}$):
  - Benchmark ($g_T = 0.25\,\mathrm{GeV}^{-1/2}$, $\Delta E_0 = -45\,\mathrm{MeV}$): $420\,\mathrm{MeV}$ $\chi^2_8 = 2.648/6$ (was $2.567/6$), $E_{\rm res} = -2.09 \mp 4.08i\,\mathrm{MeV}$ (was $-1.85 \mp 4.06i\,\mathrm{MeV}$); $135\,\mathrm{MeV}$ deep $-98.25\,\mathrm{MeV}$ ($P_{\rm comp} = 0.967$), shallow **$-1.209\,\mathrm{MeV}$** ($\pi$-only, $P_{\rm mol} = 0.986$, down from $-1.856\,\mathrm{MeV}$) or $-1.865\,\mathrm{MeV}$ ($\pi+\eta$, $P_{\rm mol} = 0.983$).
  - Across the full $(g_T, \Delta E_0)$ scan, the shallow pole varies from $-0.064$ to $-2.113\,\mathrm{MeV}$ ($\pi$-only) and $-0.308$ to $-2.811\,\mathrm{MeV}$ ($\pi+\eta$), highlighting its explicit dependence on the unfixed model inputs.
