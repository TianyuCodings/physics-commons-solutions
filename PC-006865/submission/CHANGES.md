# Revision Notes for PC-006865 (Revision 1 of Issue #11979)

This revision addresses every point raised by the reviewer on issue `#11979` (`revision-1`), together with a full numerical convergence and bibliographic audit across all modules of `verify.py` and `SOLUTION.md`.

---

## Response to Reviewer Request 1: Low-Temperature Curvature Theorem

> *Reviewer request:* "Please withdraw or restrict the low-temperature curvature theorem: for a finite gap minimum the density of states has a step at the minimum rather than a square-root onset, and on your own gap the stiffness decreases with temperature at $h_0 = 0.25, 0.30$ and $0.34\,\mathrm{meV}$ (changes of about $-0.010, -0.023$ and $-0.038$ from $T/\bar{\Delta} = 0.005$ to $0.15$), inside the window where you claim it must increase."

### Changes Made
1. **Withdrawn as a general theorem**: Removed the previous claim that any clean uniform-$h_0$ parity-even BFS built on a parabolic 2D gap minimum has $N_{\mathrm{bare}}(E) \propto \sqrt{E - \Delta_{\min}}$ and an anomalous low-$T$ superfluid-stiffness upturn ($d\rho_s/dT > 0$) across its stability window, and removed the claim that low-$T$ curvature universally separates parity-even from parity-odd BFSs.
2. **Replaced with the exact 2D step discontinuity and curvature classification** (`SOLUTION.md` Result §1, Derivation §1; `verify.py` Module 1f):
   - Using the nonsingular elliptic-integral substitution $x = \cos 4\theta = -1 + \frac{\varepsilon}{r}\sin^2\phi$ for $\Delta(\theta) = \bar{\Delta}(1 + r\cos 4\theta)$ ($0 < r < 1$, $\Delta_{\min} = \bar{\Delta}(1-r) > 0$, $\bar{\Delta}=1$), we derived the closed-form expansion at $E = \Delta_{\min}^+$:
     - **Finite step discontinuity**: $N_{\mathrm{bare}}(\Delta_{\min}^+)/N_N = \frac{1}{2}\sqrt{(1-r)/r}$ ($= 0.243975$ on Nag *et al.*'s gap $r = 21/26$; a $\sqrt{E}$ onset occurs only at a touching node $\Delta_{\min} = 0, r = 1$).
     - **Slope and curvature at threshold**: $N_{\mathrm{bare}}'(\Delta_{\min}^+) = \frac{1 + 4r}{16\,r^{3/2}\sqrt{1-r}} > 0$ and $N_{\mathrm{bare}}''(\Delta_{\min}^+) = \frac{3(3 - 16r^2)}{256\,r^{5/2}(1-r)^{3/2}}$ ($= -1.762869$ on Nag's gap).
     - **Critical anisotropy threshold**: $N_{\mathrm{bare}}''(\Delta_{\min}^+) < 0 \iff r > r_* = \sqrt{3}/4 \approx 0.433013$; for $r \le r_*$, $N_{\mathrm{bare}}(E)$ is strictly convex over $(\Delta_{\min}, \Delta_{\max})$.
     - **Unique inflection point**: Even for $r > r_*$ (including $r = 1$), the van Hove divergence at $\Delta_{\max}$ forces $N_{\mathrm{bare}}''(E)$ to flip sign at $E_{\mathrm{infl}}(r)$. On Nag's gap, $h_{\mathrm{infl}} = 0.19513\,\mathrm{meV}$ ($E_{\mathrm{infl}}/\bar{\Delta} = 0.75051$), leaving $N_{\mathrm{bare}}''(h_0) > 0$ (normal $d\rho_s/dT < 0$ as $T\to 0$) over **$53.3\%$** of the stability window $(0.0500, 0.3610)\,\mathrm{meV}$. On a touching gap ($r=1$), $E_{\mathrm{infl}}/\bar{\Delta} = 0.80893$ (well below its stability limit $1.55031\,\bar{\Delta}$).
3. **Reproduced and asserted the reviewer's exact finite-$T$ values** (`verify.py` Module 1f, effective $N_\theta = 4096$, uniform $\omega_{\mathrm{cut}} = 200$):

| $h_0\,(\mathrm{meV})$ | Previous `#11979` claim | Revised `N_bare''(h0)` | Revised $\Delta\rho_s(0\to 0.02\bar{\Delta})$ | Revised $\Delta\rho_s(0.005\to 0.15\bar{\Delta})$ |
|---|---|---|---|---|
| $0.10$ | Not tabulated | $-0.5473$ | $+0.000380$ | $+0.03137$ |
| $0.15$ | $+0.01353$ (claimed universal) | $-0.1853$ | $+0.000123$ | $+0.01379$ |
| $0.20$ | Not tabulated | $+0.0177$ | $-0.000012$ | $+0.00093$ (step smearing) |
| $0.25$ | Claimed $> 0$ | $+0.2072$ | $-0.000137$ | **$-0.00978$** (matches reviewer $\approx -0.010$) |
| $0.30$ | Claimed $> 0$ | $+0.4861$ | $-0.000322$ | **$-0.02326$** (matches reviewer $\approx -0.023$) |
| $0.34$ | Claimed $> 0$ | $+0.9221$ | $-0.000614$ | **$-0.03800$** (matches reviewer $\approx -0.038$) |

---

## Response to Reviewer Request 2: Converged Angular/Frequency Grids & Complete Irradiation Sequence

> *Reviewer request:* "Please redo the irradiation sequence with a converged angular grid and report every computed point: in `verify.py`, raising `N_TH` from 64 to 256 or 512 changes the first-stage exponent from $n = 1.81$ to about $3.3$, and the omitted point at $1 - T_c/T_{c0} = 0.14$ has a penetration depth that falls with temperature at low temperatures, so the claimed reproduction of the three stages of `arXiv:2405.06320` does not hold (other results using this grid, including $\eta_{\max}$, should also be checked for convergence)."

### Changes Made
1. **Withdrawn the three-stage $\Delta\lambda(T)$ reproduction claim**: Explicitly withdrew the claim that our two-band SCBA model at $\eta = 0.08$ reproduces all three experimental penetration-depth stages of Nagashima *et al.* (`arXiv:2405.06320`). Replaced it with a complete, converged audit reporting **every computed point** and highlighting the quantitative tension between minimal 2D two-band SCBA BFS collapse and `arXiv:2405.06320`.
2. **Upgraded solvers & grids across all of Module 4** (`verify.py` Module 4):
   - Raised angular grid from `N_TH = 64` to **`N_TH = 256`** (with explicit `N_TH = 512` convergence cross-checks in `verify.py`), raised Matsubara quadrature from `N_Q = 48` to **`N_Q = 64`** (`n_quad_T0 = 96/128`), replaced unguarded complex Anderson acceleration with branch-safe active-frequency-masked SCBA (`Im(Sigma_0) <= 0`), replaced the stalling `max_iter = 30` 1D-Anderson gap loop with a log-space Powell-hybrid solver (`scipy.optimize.root(..., method='hybr')`, converged gap residual $< 10^{-6}$), and replaced `dos0_2b` with retarded Matsubara-continuation (`Im(w): 1e-2 -> 1e-8`).
   - **Additional numerical catch at $G = 2.80$**: Solving the $T=0$ self-consistent gap equations to $< 10^{-6}$ revealed that at $h_1 = 0.75$ fixed and $\eta = 0.08$, the true critical disorder is $G_{c2}(h_1=0.75) \approx 2.78$, so $G = 2.80$ is actually normal-state ($D_1 = D_2 = 0$; the previous submission's $D_1 = 0.34, n = 2.25$ at $G = 2.80$ was an unconverged `max_iter = 30` transient). The genuine converged re-entrant $s_\pm$ Andreev bound-state regime spans $G \in [2.30, 2.77]$ (evaluated at $G = 2.40$ and $G = 2.60$).
3. **Complete before/after table for the $\eta = 0.08$, $E_u\,[110]$ ($h_1 = 0.75$ fixed) irradiation sequence**:

| $G$ | $1 - T_c/T_{c0}$ | Previous `#11979` (`N_TH=64`) | Revised converged (`N_TH=256`, exact `hybr` gaps) |
|---|---|---|---|
| $0.25$ | $0.072$ | $N_1=0.316$, $n=1.81$ (aliasing artifact) | $D_1=0.9367$, $N_1=0.3256$, **$n=3.30$** (`N_TH=512`: **$3.29$**) |
| $0.50$ | $0.142$ | **Omitted** from `SOLUTION.md` (`n=nan`) | $D_1=0.8889$, $N_1=0.2898$, **anomalous $\Delta\lambda(T) < 0$** ($-0.00208$ to $-0.00428$ at fixed $T=0$ gaps; persists at $-0.00148, -0.00244, -0.00138$ under self-consistent $D_1(T), D_2(T)$, driven by DOS dip $N_1(0)=0.2898 > N_1(0.10)=0.2861 < N_1(0.30)=0.3726$; also live-asserted for $E_u\,[100]$ at $G=0.45$ [`dl_tot(0.04)=-0.000098`, `dl_hole_avg=-0.00336, -0.00782`] and parity-even BFS at $G=1.40, \eta=0.005$ [`dl_tot=-0.04290, -0.05472, -0.05595`]) |
| $0.75$ | $0.209$ | $N_1=0$, $n=0.99$, rebound $+12.7\%$ | $D_1=0.8435$, $N_1=0$, $n=0.98$, hole-pocket $\rho_{s,1}^{\parallel\mathbf{T}}$ rebound **$+13.1\%$** |
| $1.30$ | $0.354$ | $N_1=0$, $n=2.51$ | $D_1=0.7415$, $N_1=0$, $n=2.50$ |
| $1.70$ | $0.457$ | $N_1=0$, $n=2.53$ | $D_1=0.6605$, $N_1=0$, $n=2.52$ |
| $2.40$ | $0.646$ | Not evaluated | $D_1=0.4566$, $N_1=0.4066, N_2=0.3380$, $n=3.56$ |
| $2.60$ | $0.705$ | Not evaluated | $D_1=0.3301$, $N_1=0.7954, N_2=0.7182$, $n=2.18$ |
| $2.80$ | $0.770$ | $D_1=0.34, N_1=0.764, n=2.25$ (unconverged) | **$D_1 = D_2 = 0.0000$ (normal state, $G > G_{c2} \approx 2.78$)** |

4. **Full convergence check of all 7 $\eta_{\max}$ boundaries** (`N_TH=64, N_Q=48` $\to$ converged effective `N_TH=256, N_Q=64` with Powell-hybrid gap solver and continuous Brent $G$-minimization, confirmed identical to 4–5 decimals at `N_TH=512, N_Q=96`):

| Model | Previous `#11979` (`N_TH=64`) | Revised converged (`N_TH=256, N_Q=64`) |
|---|---|---|
| Even BFS ($h_0 = 0.58$ fixed) | $0.0079$ | **$0.00808$** (`[0.00800, 0.00815]`, $G^* \approx 2.89$) |
| Even BFS ($h_0 = 0.58 D_1$) | $0.0185$ | **$0.01912$** (`[0.01900, 0.01925]`, $G^* \approx 2.40$) |
| Even BFS ($h_0 = 0.58 D_1^2$) | $0.0381$ | **$0.03881$** (`[0.03862, 0.03900]`, $G^* \approx 1.87$) |
| Odd $E_u\,[100]$ ($h_1 = 1.00$ fixed) | $0.0988$ | **$0.10047$** (`[0.10025, 0.10069]`, $G^* \approx 1.03$) |
| Odd $E_u\,[110]$ ($h_1 = 0.75$ fixed) | $0.1453$ | **$0.14897$** (`[0.14875, 0.14919]`, $G^* \approx 0.94$) |
| Odd $E_u\,[100]$ ($h_1 = 1.00 D_1$) | $0.2144$ | **$0.21675$** (`[0.21650, 0.21700]`, $G^* \approx 0.75$) |
| Odd $E_u\,[110]$ ($h_1 = 0.75 D_1$) | $0.2694$ | **$0.26997$** (`[0.26969, 0.27025]`, $G^* \approx 0.69$) |
| Fixed-field separation ($[100]$ / $[110]$) | $12.5\times$ / $18.4\times$ | **$12.44\times$ / $18.45\times$** |

5. **Additional grid-convergence fixes in Modules 2b, 3, and 6c**:
   - **Module 2b**: Raised `N_TH = 64 -> 512`, `n_quad = 80 -> 96` (strict monotonicity preserved; small shifts at $r=2.0, G=0.25, 0.50$: `0.8605 -> 0.8497`, `0.7132 -> 0.6961`).
   - **Module 3**: Raised `N_TH = 128 -> 256`, `n_quad = 100 -> 120` and refined `g_grid` with `G = 0.65, 1.40` (rebounds: Even BFS `+45.1% -> +45.6%`, $E_u\,[100]$ `+51.1%` / `+24.2%` avg unchanged, $E_u\,[110]$ `+32.1% -> +32.0%`; Ward error $\le 1.6\times 10^{-10}$; $\Gamma_{c1} = 1.3869$, $\beta = 0.499$ unchanged).
   - **Module 6c**: Raised 3D Gaussian-defect quadrature from `(nr=24, nu=48)` to **`(nr=48, nu=128)`** (error $\le 10^{-4}$, removing up to a `0.046` error at $\kappa = 20$): for $\gamma = 3, \kappa = 20$, $\ell_{ab}/\lambda_{ab} = 0.2$ shifts from `1.112` to **`1.159`** (and `1.215 -> 1.217` at $\kappa=10$); $\ell_{ab}/\lambda_{ab} = 1.0$ shifts from `0.982` to **`0.994`**; for $\gamma = 1, \kappa = 20, \ell_{ab}/\lambda_{ab} = 0.2$, `0.981` shifts to **`1.018`**.

---

## Response to Reviewer Request 3: $\mathrm{FeSe}_{0.36}\mathrm{Te}_{0.64}$ Gap Input & Bounds

> *Reviewer request:* "Please correct the gap input of the $\mathrm{FeSe}_{0.36}\mathrm{Te}_{0.64}$ bound: `arXiv:2606.21507` studies $\mathrm{FeTe}_{0.55}\mathrm{Se}_{0.45}$ devices, quotes a gap of about $4\,\mathrm{meV}$, uses $2.25\,\mathrm{meV}$ only as a simulation parameter and does not appear to give $1.50\,\mathrm{meV}$, so cite a bulk gap measured at the stated composition and recompute the bounds, or remove the numerical bound."

### Changes Made
1. **Removed the misattributed gap input and removed any numerical bound claimed at exact $x = 0.64$**:
   - Confirmed directly from the LaTeX source of `arXiv:2606.21507` (W. Liu *et al.*) that it studies exfoliated $\mathrm{FeTe}_{0.55}\mathrm{Se}_{0.45}$ / $\mathrm{FeTe}_{0.40}\mathrm{Se}_{0.60}$ / $\mathrm{Fe}_{1.02}\mathrm{Te}_{0.55}\mathrm{Se}_{0.45}$ devices, quotes $\Delta_{\mathrm{SC}} \approx 4\,\mathrm{meV}$, uses $\Delta_0 = 2.25\,\mathrm{meV}$ only as a BTK simulation parameter, and does not report $1.50\,\mathrm{meV}$.
   - Confirmed from `arXiv:2501.02818` (Roppongi *et al.*) that no numerical gap fit in meV is reported at $x = 0.64(2)$, and no direct bulk gap spectroscopy at exact $x = 0.64$ was found in the literature.
   - Accordingly, **at exact $x = 0.64$** we removed the previous numerical bound ($|m_z^{\mathrm{bulk}}| < 1.061\text{--}1.591\,\mathrm{meV}$) and retained strictly the composition-verified dipole Zeeman energies ($\mu_B B_{\mathrm{int}} = 4.399\times 10^{-6}\,\mathrm{meV}$ NSR, $8.856\times 10^{-6}\,\mathrm{meV}$ SR) and the symbolic Pfaffian no-BFS condition $|m_z^{\mathrm{bulk}}| < \Delta_{\min}^{\mathrm{bulk}}$.
2. **Added composition-labeled optimal-$T_c$ bulk-gap benchmarks at $x = 0.594\text{--}0.60$ ($T_c = 14.5\text{--}14.6\,\mathrm{K}$)** (`SOLUTION.md` Result §2, Derivation §4; `verify.py` Module 5b):
   - **Okazaki *et al.*** (`arXiv:1207.6571`, *PRL* **109**, 237011 (2012), bulk-sensitive $7\,\mathrm{eV}$ laser ARPES on $\mathrm{FeSe}_{0.4}\mathrm{Te}_{0.6}$, $x = 0.60, T_c = 14.5\,\mathrm{K}$): $\Delta(\varphi) = 1.63[1+0.25\cos 4\varphi]\,\mathrm{meV}$ ($\Delta_{\min} = 1.2225\,\mathrm{meV}$ [quoted $1.22 \pm 0.2\,\mathrm{meV}$]) $\implies$ Pfaffian no-BFS bound $|m_z^{\mathrm{bulk}}| < 1.2225\,\mathrm{meV}$ (single-band Clogston reference $0.8644\,\mathrm{meV}$).
   - **Bendele *et al.*** (`arXiv:1004.0812`, *PRB* **81**, 224520 (2010), bulk TF-$\mu$SR on $\mathrm{Fe}_{1.045}\mathrm{Se}_{0.406}\mathrm{Te}_{0.594}$, $x = 0.594(16), T_c \simeq 14.6\,\mathrm{K}$): $\Delta_S(0) = 0.51(3)\,\mathrm{meV}, \Delta_L(0) = 2.61(9)\,\mathrm{meV}$ $\implies$ Pfaffian no-BFS bound $|m_z^{\mathrm{bulk}}| < 0.510\,\mathrm{meV}$ (single-band Clogston reference $0.361\,\mathrm{meV}$).
   - **Corrected surface Dirac-mass attribution**: Attributed $2m_z^{\mathrm{surf}} \approx 8\,\mathrm{meV}$ ($m_z^{\mathrm{surf}} \approx 4.0\,\mathrm{meV}$ total; $\Delta m_z^{\mathrm{surf}} \approx 2.5\,\mathrm{meV}$ SC-induced) to its primary laser-ARPES measurement in **Zaki *et al.*** (`arXiv:1907.11602`, *PNAS* **118**, e2007241118 (2021)) rather than Farhang *et al.* (`arXiv:2208.06905`, which cites Zaki *et al.*). Recomputed suppression ratios at $x = 0.594\text{--}0.60$: $|m_z^{\mathrm{bulk}}/m_z^{\mathrm{surf}}| < 0.306$ (Okazaki) or $< 0.128$ (Bendele) vs $4.0\,\mathrm{meV}$ ($< 0.489$ or $< 0.204$ vs $2.5\,\mathrm{meV}$), with explicit strong-coupling/SOC/multiband caveats citing Mukasa *et al.* (`arXiv:2202.11657`).

---

## Additional Citation, Author, and Symmetry Audit Fixes
- Fixed misattributed authors verified directly from downloaded LaTeX sources: `arXiv:2403.00615` 4th author **J. K. Byland** (was `J. K. Bekaert`); `arXiv:2606.21507` 1st author **W. Liu** (was `Y. Liu`); `arXiv:2607.11355` 3rd author **J. Zhao** (was `J. Zhang`); `arXiv:2501.11936` 2nd author **N. Stegani** (was `F. Stegani`).
- Corrected scope wording for `arXiv:2501.11936` (Bärtl *et al.*): $^{75}\mathrm{As}$ NMR only (removed erroneous "STM/NMR").
- Updated published journal/DOI metadata for `arXiv:2405.06320` (*Phys. Rev. Lett.* **133**, 156506 (2024)) and `arXiv:2404.03020` (*npj Quantum Mater.* (2025), DOI `10.1038/s41535-025-00819-7`).
- Added explicit symmetry note in the 3-mirror-corner SQUID table (`SOLUTION.md` Derivation §5 and `verify.py` Module 6d) that $E_g$ ($d_{xz} + id_{yz}$) is odd under $M_z$, so first-order coupling to an $s$-wave lead requires a $c$-axis-tilted facet normal ($n_z \neq 0$, preserving vertical mirrors $M_{[110]}$ and $M_{[100]}$).
