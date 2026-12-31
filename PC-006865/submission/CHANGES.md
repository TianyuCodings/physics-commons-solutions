# Revision Notes for PC-006865 (Revision 2 of Issue #11979)

This revision directly addresses the Round-2 reviewer request on issue `#11979` (`revision-2`) by reproducing the reviewer's $h_1 = 1.1$ benchmark, performing a systematic $(h, \eta, G)$ phase-diagram scan across five minimal 2D two-band $s_\pm$ SCBA model variants, restricting all conclusions strictly to the scanned model and parameter domain, and correcting a reduced-domain vertex-correction bug found in three secondary checks of the previous `verify.py`.

---

## Response to Round-2 Reviewer Request 1: Restricting / Scanning the Minimal 2D Two-Band SCBA $\Delta\lambda(T)$ Claim

> *Reviewer request (Round 2):* "Please withdraw or restrict the statement that minimal 2D two-band SCBA BFS-collapse models give a steep first-stage exponent ($n \approx 3.3$) and a generic pre-collapse $\Delta\lambda(T) < 0$ downturn in tension with `arXiv:2405.06320` (Result §1, 'Which open part' item (f), Derivation §3): with your `verify.py` routines and the same fit, changing only $h_1$ from $0.75$ to $1.1$ ($E_u\,[110]$, $\eta = 0.08$) gives $n \approx 1.5, 1.8, 1.9$ and $2.1$ at $G = 0.25, 0.4, 0.6$ and $0.9$, with $\Delta\lambda > 0$ at all fitted temperatures. That choice does not open a hard gap, so it does not reproduce all three stages either; please limit the conclusion (including 'does not reproduce') to the parameter points computed, or support the general statement with a scan over $h_1$, $\eta$ and $G$."

### Changes Made

1. **Withdrawn the blanket Stage-1 $n \approx 3.3$ and low-$G$ downturn claim; reproduced and explained the reviewer's $h_1 = 1.10$ benchmark** (`SOLUTION.md` Result §1, Which open part item (f), Derivation §3, Comparison with known results; `verify.py` Module 4d):
   - Using the exact `verify.py` routines (`N_TH = 256`, cross-checked at `N_TH = 512`, $T/T_c \in \{0.04, 0.07, 0.10, 0.14, 0.18\}$), we reproduced the reviewer's $E_u\,[110]$, fixed $h_1 = 1.10$, $\eta = 0.08$ trajectory and extended it across the full superconducting range up to $G_{c2}$:

| $G$ | $1 - T_c/T_{c0}$ ($h=0$) | $D_1$ | $D_2$ | $N_1(0)$ | $N_2(0)$ | Fitted $n$ | $\Delta\lambda(T)/\lambda(0)$ at $T/T_c = 0.04, 0.07, 0.10, 0.14, 0.18$ |
|---|---|---|---|---|---|---|---|
| $0.25$ | $0.072$ | $0.8778$ | $0.9799$ | $0.4559$ | $0.0425$ | **$1.49$** (`512`: $1.487$) | $+0.011186, +0.034760, +0.057397, +0.083378, +0.106137$ |
| $0.40$ | $0.114$ | $0.8375$ | $0.9339$ | $0.4854$ | $0.0594$ | **$1.78$** | $+0.005802, +0.021706, +0.040275, +0.063586, +0.084736$ |
| $0.60$ | $0.169$ | $0.7885$ | $0.8775$ | $0.5033$ | $0.0839$ | **$1.90$** | $+0.003681, +0.014144, +0.027804, +0.046326, +0.063960$ |
| $0.90$ | $0.249$ | $0.7195$ | $0.7982$ | $0.4785$ | $0.1210$ | **$2.07$** (`512`: $2.067$) | $+0.001843, +0.007792, +0.016209, +0.028600, +0.041259$ |
| $1.10$ | $0.302$ | $0.6734$ | $0.7455$ | $0.4387$ | $0.1463$ | $2.52$ | $+0.000656, +0.004786, +0.010878, +0.020216, +0.030150$ |
| $1.30$ | $0.354$ | $0.6242$ | $0.6895$ | $0.4181$ | $0.1863$ | **neg ($\Delta\lambda<0$)** | $-0.000398, +0.002127, +0.006113, +0.012588, +0.019883$ |
| $1.60$ | $0.431$ | $0.5348$ | $0.5889$ | $0.5325$ | $0.3622$ | **neg ($\Delta\lambda<0$)** | $-0.002566, -0.003695, -0.003651, -0.002147, +0.000675$ |
| $2.00$ | $0.536$ | $0.3266$ | $0.3582$ | $0.8586$ | $0.7976$ | **neg ($\Delta\lambda<0$)** | $-0.001226, -0.003254, -0.005594, -0.008531, -0.010800$ |

   - **Microscopic origin of the drop from $n = 3.30$ ($h_1 = 0.75$) to $n = 1.49$ ($h_1 = 1.10$)**: Band-by-band decomposition at $G = 0.25, \eta = 0.08$ (`verify.py` Module 4d) shows that Band 1 alone retains $n_{\mathrm{band\,1}} \ge 2.06$ across $h_1 \in [0.75, 1.20]$ ($2.81 \to 2.42 \to 2.27 \to 2.18 \to 2.09 \to 2.06$). The sharp drop in $n_{\mathrm{tot}}$ ($2.66 \to 2.16 \to 1.49 \to 0.78$ over $h_1 = 1.00 \to 1.15$) is driven by **Band-2 BFS inception** in the equal-field ($h_2 = h_1$) model once $h_1/D_2$ crosses unity ($h_1/D_2 = 1.123$ at $h_1 = 1.10$, giving $\Delta\rho_{s,2}(0.04\,T_c) = +0.01883$ vs. $\Delta\rho_{s,1}(0.04\,T_c) = +0.00188$, a $10\times$ larger Band-2 low-$T$ depletion). In the hole-pocket-only model ($h_2 = 0$), $n(G=0.25)$ stays $\ge 2.22$ across all scanned hard-gapped trajectories ($2.33$ at $h_1 = 1.10, \eta = 0.08$).

2. **Mapped the hard-gap phase boundary $\eta_{\max}(h_1)$ and the full $(h, \eta, G)$ phase diagram across five model variants** (`SOLUTION.md` Result §1, Derivation §3; `verify.py` Module 4d):
   - **Monotonic suppression of $\eta_{\max}(h_1)$** for $E_u\,[110]$ fixed $h_1$ (tightly bracketed to $\pm 0.0006$):
     $h_1 = 0.50 \to [0.2678, 0.2690]$ ($G^* \approx 0.60$);
     $0.75 \to [0.1483, 0.1494]$ ($G^* \approx 0.94$);
     $0.90 \to [0.1062, 0.1074]$ ($G^* \approx 1.19$);
     $1.00 \to [0.0850, 0.0862]$ ($G^* \approx 1.38$);
     $1.05 \to [0.0761, 0.0773]$ ($G^* \approx 1.47$);
     $1.10 \to [0.0680, 0.0692]$ ($G^* \approx 1.60$);
     $1.20 \to [0.0543, 0.0555]$ ($G^* \approx 1.83$);
     $1.30 \to [0.0432, 0.0444]$ ($G^* \approx 2.20$).
     At $\eta = 0.08$, raising $h_1$ above $\approx 1.03$ crosses $\eta_{\max}(h_1) = 0.08$, which quantitatively explains why $h_1 = 1.10, \eta = 0.08$ never opens a hard gap ($\min N_1(0) = 0.4181$ at $G = 1.30$).
   - **Live-asserted $(h, \eta, G)$ scan in `verify.py` (55 trajectories)** — an $8\times 5 = 40$-pair Cartesian grid over $h_1 \in \{0.50, 0.75, 0.90, 1.00, 1.05, 1.10, 1.15, 1.20\} \times \eta \in \{0.02, 0.04, 0.06, 0.08, 0.10\}$ for $E_u\,[110]$ fixed $h_1$, plus 15 cross-model trajectories across $E_u\,[110]$ gap-scaled $h_1 = c D_1$ ($c = 0.75, 1.10, 1.25$), $E_u\,[100]$ fixed $h_1$ ($1.00, 1.10$), $E_u\,[110]$ hole-only $h_2 = 0$ ($h_1 = 0.75, 1.10, 1.30$), and parity-even fixed $h_0$ ($0.45, 0.58, 0.75$):
     - **Hard-gap vs. pre-collapse downturn obstruction**: `30/40` pairs in the $E_u\,[110]$ Cartesian grid and `14/15` cross-model pairs (`44/55` total) open a hard gap ($N_{\mathrm{tot}}(0) < 10^{-3}$). **Zero (`0/44`)** open a hard gap without developing a pre-collapse $\Delta\lambda(T) < 0$ downturn at fixed $T=0$ gaps over $T/T_c \in [0.04, 0.18]$ (with $\min\Delta\lambda_{\mathrm{pre}} \le -0.0008$ across all 30 hard-gapped $E_u\,[110]$ Cartesian pairs and $\le -0.00031$ across all 14 cross-model pairs).
     - **Self-consistent finite-$T$ gap checks at the shallowest downturns down to $T/T_c = 0.02$** (converged to gap residual $< 10^{-8}$; $0.02\,T_c$ is the experimental floor of `arXiv:2405.06320` Fig. S7):
       - $E_u\,[110]$ fixed $h_1 = 1.10, \eta = 0.06, G = 1.15$: $\Delta\lambda_{\mathrm{SC}}(0.02, 0.04, 0.07) = [-0.000964, -0.000622, +0.004224]$.
       - $E_u\,[110]$ fixed $h_1 = 1.15, \eta = 0.06, G = 1.30$: $\Delta\lambda_{\mathrm{SC}}(0.02, 0.04, 0.07) = [-0.000593, +0.001232, +0.009892]$ (and fine-$G$ $\max n_{\mathrm{gap}} = 1.49 < 2$).
       - $E_u\,[100]$ fixed $h_1 = 1.10, \eta = 0.06, G = 0.65$: $\Delta\lambda_{\mathrm{SC}}(0.02, 0.04, 0.07) = [-0.000378, +0.000419, +0.008402]$ (and fine-$G$ $\max n_{\mathrm{gap}} = 1.47 < 2$).
       - $E_u\,[110]$ scaled $h_1 = 1.25 D_1, \eta = 0.06, G = 0.85$: $\Delta\lambda_{\mathrm{SC}}(0.02, 0.04, 0.07) = [-0.000877, -0.002037, -0.002174]$.
     - **Hard-gap exponent trade-off**: Where lowering $\eta < \eta_{\max}(h_1)$ reopens a hard gap at $h_1 = 1.10\text{--}1.15$ (so $n(G=0.25) \in [0.95, 1.92]$ with $\Delta\lambda > 0$ at low $G$), $\eta$ near $\eta_{\max}$ leaves the reopened gap too small to reach $n > 2$—live-verified on a fine $G$-grid across the full gapped window at $\eta = 0.06$ giving $\max n_{\mathrm{gap}} = 1.95$ ($E_u\,[110]$ $h_1 = 1.10$), $1.49$ ($E_u\,[110]$ $h_1 = 1.15$), and $1.47$ ($E_u\,[100]$ $h_1 = 1.10$)—while lowering $\eta$ further or scaling $h_1 \propto D_1$ (e.g., $h_1 = 1.10, \eta = 0.04$ with $n_{\mathrm{gap}} = 2.38$, or $1.25 D_1, \eta = 0.06$ with $n_{\mathrm{gap}} = 2.92$) yields $n_{\mathrm{gap}} > 2.3$ only after a stronger pre-collapse downturn ($\Delta\lambda \le -0.0015$) and a post-collapse dip inside the gapped window ($n = 1.25$ at $G = 1.30$ and $n = 1.19$ at $G = 1.10$, live-verified in Module 4d).

3. **Strictly scoped all conclusions in `SOLUTION.md`** (Result §1, Which open part item (f), Derivation §3, Comparison with known results):
   - Replaced all general claims that minimal 2D SCBA models "generically give $n \approx 3.3$" or "do not reproduce `arXiv:2405.06320`" with scoped statements restricted explicitly to the computed minimal 2D two-band $s_\pm$ SCBA model on Nag *et al.*'s BQPI gap ($r = 21/26$) over the scanned $(h, \eta, G)$ parameter domain and $T/T_c \in [0.04, 0.18]$ fit, explicitly highlighting the $h_1 = 1.10, \eta = 0.08$ Stage-1 counterexample and noting open extensions outside this minimal model.

---

## Additional Code Audit Fix Found During Round 2

- **Fixed reduced-domain vertex-correction bug in three secondary checks of `previous/verify.py` Module 4c**:
  - In `previous/verify.py`, the main irradiation sequence (lines 849–855) used the full $[0, 2\pi)$ grid `TH` and was completely exact, whereas three secondary checks passed the half-interval `th_od` on $(0,\pi)$ or quarter-interval `th_ev` on $[0,\pi/2)$ directly into `rhos_split_2b`. Because $\sin\theta > 0$ on $(0,\pi)$ (and $\cos\theta, \sin\theta > 0$ on $[0,\pi/2)$), the Bethe–Salpeter RHS evaluated spurious nonzero vertex corrections along symmetry-forbidden directions ($\lambda_y \equiv 0$ for odd $E_u$; $\lambda_x = \lambda_y \equiv 0$ for parity-even $h_0$).
  - Replaced this with exact symmetry-folded trapezoid grids (`TH_QUART` on $[0,\pi/2]$ for odd $E_u$, `TH_OCT` on $[0,\pi/4]$ for parity-even $h_0$) together with analytic $4\times 4$ Newton–Raphson SCBA and midpoint Euler–Maclaurin Matsubara summation to $\omega \to \infty$ (eliminating high-frequency dirty-tail cutoff bias and cutting full `verify.py` runtime to **`38.35 s`** for all 55 live-verified trajectories), live-verified against the full $[0, 2\pi)$ `N_TH = 256` grid to `8.3e-17` ($E_u$), `1.1e-16` ($E_u, h_2 = 0$), `5.6e-17` (even BFS), `2.2e-08` against direct $\omega_{\mathrm{cut}} = 200$ Matsubara summation, and $\le 2.0\times 10^{-10}$ against the direct two-band thermodynamic Ward identity $\partial J_{a,x}/\partial h_{\mathrm{probe}} = \rho_{s,a}^{xx,\mathrm{full}}$ at $T=0$, $T=0.05$, and $h_2=0$.
  - Corrected the three affected secondary numbers in `SOLUTION.md` and `verify.py` (alongside minor $\sim 10^{-6}$ dirty-tail refinements from exact $\omega \to \infty$ Euler–Maclaurin summation, shifting the dirty-limit $G = 2.40, 2.60$ exponents from $3.56, 2.18$ to $3.43, 2.14$):
    - Self-consistent finite-$T$ gap check at $G = 0.50$ ($E_u\,[110]$, $h_1 = 0.75, \eta = 0.08$): `dl_SC(0.04, 0.07, 0.10)` changed from `[-0.001480, -0.002435, -0.001382]` to **`[-0.001999, -0.003668, -0.003700]`** (matching the fixed-gap values `[-0.002081, -0.003927, -0.004278]`).
    - $E_u\,[100]$ downturn check ($h_1 = 1.00, \eta = 0.08, G = 0.45$): `dl_tot(0.04)` changed from `-0.000098` to **`-0.000944`** and `dl_hole_avg(0.04, 0.07)` from `[-0.00336, -0.00782]` to **`[-0.00533, -0.01257]`**.
    - Parity-even BFS downturn check ($h_0 = 0.58, \eta = 0.005$): the previous `-0.04290` at $G = 1.40$ was an artifact of the quarter-grid vertex bug (exact `dl_tot(0.04)` at $G = 1.40$ is `+0.002423`); its true pre-collapse downturn occurs across $G \in [0.25, 1.00]$ (e.g., at $G = 1.00$: **`dl_tot(0.04, 0.07, 0.10) = [-0.01002, -0.01649, -0.01813]`**, and at $G = 0.80$: `min_dl = -0.02388`).
- **Additional Referee-Audit Hardening (`SOLUTION.md`, `verify.py`)**:
  - Corrected Setty *et al.* equation-number citations verified directly from arXiv sources (`arXiv:1903.00481` Eqs. (4)–(8) with factor-of-4 omission in Eq. (8), restored in `arXiv:2004.00621` Eq. (18) at $h_\parallel = 0$; verified unequal-gap AM–GM generalization in Module 1b), corrected the description of Miki, Ikeda, & Hoshino (`arXiv:2304.04533`, which studied zero-energy DOS peaks in Born and SCBA without computing penetration depth $\Delta\lambda(T)$), upgraded Module 6c from endpoint-singular Gauss–Laguerre (`err = 1.44e-4`) to tangent-mapped Gauss–Legendre (`err <= 3.6e-5 < 1e-4`), added explicit finite-$T$ gap residual assertions (`< 1e-8`) in `check_sc_finiteT`, tightened `2202.11657` ($\mu_0 H_{c2} \approx 46\text{--}48\,\mathrm{T}$) and `1308.4339` ($\Delta_0 = 1.42, \Delta_1 = 0.60\,\mathrm{meV}$) citations, clarified gauge-invariant $\mathbf{Q}(\mathbf{q})$ in the anisotropic London equation and the Lifshitz helical phase caveat for $E_u$ in the corner-SQUID table, removed un-submitted offline-survey counts in favor of live-verified checks, and removed local filesystem paths.

---

## Summary of Round-1 Revisions (Retained Intact)

All Round-1 revisions on issue `#11979` remain verified and unchanged in Modules 1, 2, 3, 4a–4b, 5, and 6:
1. Replaced the withdrawn low-$T$ curvature theorem with the exact 2D DOS step discontinuity ($N_{\mathrm{bare}}(\Delta_{\min}^+)/N_N = \frac{1}{2}\sqrt{(1-r)/r}$), critical threshold $r_* = \sqrt{3}/4$, inflection point $h_{\mathrm{infl}} = 0.19513\,\mathrm{meV}$, and finite-$T$ $\Delta\rho_s(0.005\to 0.15\bar{\Delta}) = -0.00978, -0.02326, -0.03800$ at $h_0 = 0.25, 0.30, 0.34\,\mathrm{meV}$.
2. Upgraded angular/Matsubara grids (`N_TH = 256` with `N_TH = 512` cross-checks, `N_Q = 64`, Powell-hybrid gaps $< 10^{-6}$), reported all computed irradiation points (identifying $G = 2.80$ as normal state above $G_{c2} \approx 2.78$), and converged all 7 $\eta_{\max}$ boundaries ($12.44\times$ $[100]$ and $18.45\times$ $[110]$ separation).
3. Removed the misattributed `arXiv:2606.21507` gap input and exact-$x = 0.64$ numerical bound in $\mathrm{FeSe}_{1-x}\mathrm{Te}_x$, retaining exact $x = 0.64$ dipole Zeeman scales and symbolic $|m_z^{\mathrm{bulk}}| < \Delta_{\min}^{\mathrm{bulk}}$ alongside composition-labeled bulk-gap benchmarks at $x = 0.594\text{--}0.60$ (`1207.6571`, `1004.0812`) against Zaki *et al.* (`1907.11602`).
