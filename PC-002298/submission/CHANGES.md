# Changes Made in Revision of PC-002298 (Issue #11702)

This document lists each numbered reviewer request on Issue #11702 and explains concretely how it was addressed in `SOLUTION.md` and `verify.py`, together with exact old vs. new numerical values.

---

## Request 1: Withdraw or correct the two "exact" cancellations ($B_{\rm surf}$ and $\zeta$) and report numerical $\zeta$-sensitivity with its range of validity

### What was changed
1. **Withdrew all claims of exact cancellations:** Removed every claim of an "exact" or "identical" cancellation of $B_{\rm surf}$ in temperature or of $\zeta$ in $L_{\max}$, as well as every claim of a temperature-independent $B_{\rm surf}^{1/2}$ law or analytic $\zeta$-invariance (`2^0 = 1.000`), throughout `SOLUTION.md` (`## Result` item 1, `## Derivation` Sec. 2, `## Verification`, and `## Comparison with known results`) and `verify.py`.
2. **Derived and numerically verified the coupled implicit 1-zone asymptotic system:** In `SOLUTION.md` (`## Derivation` Sec. 2) and `verify.py` (Section 2A, `solve_coupled_asymptotic_system`), we now explicitly distinguish fixed-$L$ hydrostatic balance—where $B_{\rm surf}$ cancels in $\Phi_P(t) = C_1 L/\Phi_{\rm mag}$—from the coupled system along $L_{\max}(B_{\rm surf}, \zeta)$ where $t = k_B T/(m_e c^2)$ varies with both $\zeta$ and $B_{\rm surf}$. Logarithmic differentiation yields:
   $$\left.\frac{\partial\ln L}{\partial\ln B_{\rm surf}}\right|_\zeta = \frac{\eta_P(t)}{2\eta_P(t)-\gamma_g(t)}, \qquad \left.\frac{\partial\ln L}{\partial\ln\zeta}\right|_{B_{\rm surf}} = -\frac{\gamma_g(t)}{2\eta_P(t)-\gamma_g(t)}, \qquad \left.\frac{\partial\ln t}{\partial\ln\zeta}\right|_{B_{\rm surf}} = -\frac{2}{2\eta_P(t)-\gamma_g(t)},$$
   simplifying for $\Phi_P(t) = t^{3/2} e^{-1/t}$ and $g(t) = t^3$ ($\eta_P = \frac{3}{2} + \frac{1}{t}$) to $\partial\ln L/\partial\ln B_{\rm surf} = \frac{1}{2} + \frac{3}{4}t$ and $\partial\ln L/\partial\ln\zeta = -\frac{3}{2}t$. Solving the coupled equations for $t \in [0.20, 0.30]$ reproduces the reviewer's checks:
   - **$L(\zeta=0.1)/L(\zeta=0.2)$:** **$1.2509\text{--}1.4186$** ($\Phi_P = t^{3/2}e^{-1/t}, g=t^3$) and **$1.2494\text{--}1.4220$** (exact $n=0$ Landau Fermi–Dirac $\Phi_P, \Phi_n$), with $t$ rising from $0.200 \to 0.232$ and $0.300 \to 0.378$ (replaces the erroneous `2^0 = 1.000`).
   - **$d\ln L/d\ln B_{\rm surf}$:** local **$0.650\text{--}0.725$** (exact FD: $0.649\text{--}0.726$), $2\times$-step **$0.656\text{--}0.738$** (exact FD: $0.655\text{--}0.739$), and $20/3\times$-step **$0.666\text{--}0.765$** (exact FD: $0.666\text{--}0.767$) (replaces the erroneous temperature-independent `1/2`).
3. **Eliminated horizontal Picard truncation error in the 2D column solver:** While auditing the 2D column profiles for Request 1, we found that the previous `for _ in range(8):` Picard loop in `solve_column_Lmax_given_RM` stopped with a $\sim 20\%$ horizontal residual in the stiff high-$B$ pair regime, artificially depressing $L_{\max}$ by $10\text{--}16\%$ at $B_{\rm surf} = (1\text{--}2)\times 10^{15}\text{ G}$, depressing $d\ln L/d\ln B_{\rm surf}$ ($0.557 \to 0.624$), and artificially shrinking $L(0.1)/L(0.2)$ ($1.025 \to 1.085$). We replaced the truncated Picard loop with the **exact separated horizontal diffusion ODE** ($J(P_1) = \int_{P_1}^{P_{\rm rad,c}} dP/\kappa_\perp = \frac{3}{8}\rho d_h P_1$, $F_{\rm esc} = \frac{3}{2}c P_1$), verified in `verify.py` (`verify_exact_ode_vs_picard`) against 235-iteration heavily damped Picard (residual $9.74\times 10^{-7}$) to $0.15\%$ (`ratio = 0.99845`), with `<0.17%` shift from $(64,40)$ to $(128,80)$.
4. **Reported numerical $\zeta$-sensitivity and local $B_{\rm surf}$ slope with explicit range of validity:** Added a dedicated 2D sweep table in `SOLUTION.md` (`## Verification`) and `verify.py` (Section 2B) spanning $B_{\rm surf} \in [2\times 10^{13}, 2\times 10^{15}]\text{ G}$ and $\zeta \in \{0.05, 0.1, 0.2, 0.4\}$ plus lower-field regimes (Swift J0243, NGC 7793 P13), showing:
   - $T_{\max}$ always rises by $+20\text{--}30\%$ when halving $\zeta: 0.2 \to 0.1$.
   - Weak $\zeta$-sensitivity in $L_{\max}$ ($\le 10\%$ for $\zeta: 0.2\to 0.1$, $\le 32\%$ for $\zeta: 0.40\to 0.05$) holds **only numerically in the high-field pair-loaded regime $B_{\rm surf} \gtrsim 3\times 10^{14}\text{ G}$** ($L(0.1)/L(0.2) = 1.098, 1.085, 1.082$ at $3\times 10^{14}, 10^{15}, 2\times 10^{15}\text{ G}$), driven by vertical stratification into a radiation-pressure-supported, pair-opacity-loaded transition zone ($h/R_*\sim 0.3\text{--}0.7$), finite-$\zeta$ flux-tube geometry ($[(l/d)S_D](0.1)/[(l/d)S_D](0.2) = 0.9407$), and $\gamma\gamma/1\gamma$ opacities.
   - At $B_{\rm surf} \lesssim 10^{14}\text{ G}$, weak $\zeta$-sensitivity breaks down: $L(0.1)/L(0.2) = 1.138$ ($10^{14}\text{ G}$), $1.197$ ($5\times 10^{13}\text{ G}$), $1.324$ ($2\times 10^{13}\text{ G}$), $1.491$ (NGC 7793 P13), and $1.809\text{--}2.507$ (Swift J0243.6+6124).

### Old vs. New Key Numbers (Request 1 & Exact Horizontal ODE)
| Quantity | Previous (#11702) | Revised |
|---|---|---|
| Coupled asymptotic $L(0.1)/L(0.2)$ ($t\in[0.2,0.3]$) | Claimed $2^0 = 1.000$ | **$1.251\text{--}1.419$** (exact FD: **$1.249\text{--}1.422$**) |
| Coupled asymptotic $d\ln L/d\ln B_{\rm surf}$ ($t\in[0.2,0.3]$) | Claimed $1/2$ | **$0.650\text{--}0.725$** local ($0.656\text{--}0.738$ $2\times$, $0.666\text{--}0.765$ $6.67\times$) |
| 2D solver mean $d\ln L/d\ln B_{\rm surf}$ $[3\times 10^{14}, 2\times 10^{15}]\text{ G}$ | $0.557$ (8-iter Picard) | **$0.624$** (exact ODE; local $0.682 \to 0.573$) |
| 2D solver $L(0.1)/L(0.2)$ at $10^{15}\text{ G}$ ($B_{\rm dip}=2\times 10^{13}\text{ G}$) | $1.025$ (8-iter Picard) | **$1.085$** (exact ODE; $T_{\max}: 151.0 \to 182.9\text{ keV}$) |
| 2D solver $L_{\max}(10^{15}\text{ G})$ across 6 pair variants ($2\times 10^{13}\text{ G}, 100\,R_*$) | $(3.54\text{--}5.38)\times 10^{40}$ (fid. $4.284\times 10^{40}$) | **$(3.88\text{--}6.06)\times 10^{40}$** (fid. **$4.725\times 10^{40}$**) |
| 2D solver $L_{\max}(2\times 10^{15}\text{ G})$ across 6 pair variants | $(5.07\text{--}7.63)\times 10^{40}$ (fid. $6.116\times 10^{40}$) | **$(5.83\text{--}9.01)\times 10^{40}$** (fid. **$7.109\times 10^{40}$**) |

---

## Request 2: Correct the account of earlier work on NGC 5907 ULX-1 and narrow the novelty claim

### What was changed
1. **Corrected literature attribution everywhere (`## Result` item 3, `## Which open part` item 3, `## Comparison with known results`):**
   - Explicitly credited **Israel et al. (2017, Science 355, 817, `arXiv:1609.07375`)** for already requiring **both** a multipolar surface field ($B_{\rm multi} > (0.7\text{--}3)\times 10^{14}\text{ G}$, $B_{\rm dip} \sim (0.2\text{--}3)\times 10^{13}\text{ G}$) and moderate beaming ($b \sim 1/25\text{--}1/7$, i.e. $a \sim 7\text{--}25$).
   - Explicitly credited **Brice et al. (2021, MNRAS 504, 701, `arXiv:2104.06138`, Sec. 3.6.1)** for already naming a multipolar field with moderate beaming ($b \lesssim 0.15$, $B_{\rm dip}\approx 2.8\text{--}3.2\times 10^{13}\text{ G}$, $B_{\rm oct}\gtrsim (8.4\text{--}9.6)\times 10^{13}\text{ G}$) as the most favourable configuration for NGC 5907 ULX-1 and explicitly noting that their unbeamed ($b=1$) multipolar example ($B_{\rm dip}\approx 5.5\times 10^{13}\text{ G}, B_{\rm oct}\gtrsim 5.5\times 10^{14}\text{ G}$) falls in the thick-disk regime.
   - Removed all claims that the combined multipole + moderate beaming requirement is new or that our work "turns a one-sided multipole claim into a two-sided pinch".
2. **Narrowed the novelty claim strictly to what our pair-loaded, supercritical-disk, and Fredholm calculation adds:**
   - **Column-intrinsic beaming floor persists in the thick-disk regime:** Whereas Israel+17 and Brice+21 required moderate beaming solely from the thin-disk condition $H_m < R_m$ (with Brice+21 leaving open whether thick disks remove the need for beaming), pair loading independently enforces $a_{\rm beam} \ge 2.63\text{--}5.50$ ($b \le 0.18\text{--}0.38$) at $B_{\rm surf}\le 10^{15}\text{ G}$ (fiducial $a_{\rm beam}\ge 4.57$, $b\le 0.22$; and $a_{\rm beam}\ge 3.02$, $b\le 0.33$ even at $B_{\rm surf}\le 2\times 10^{15}\text{ G}$, vs $1.91$ and $1.00$ pair-free) across all 10/10 pair-loaded scenarios including Chashkina+19 and SS73 supercritical disks.
   - **Tighter upper beaming limit from converged Fredholm PF radiative transfer:** Caps $a_{\rm int} \le 10.0$ ($b \ge 0.10$, pencil $n=2$) or $\le 7.1$ ($b \ge 0.14$, GR fan) at $\mathrm{PF}_{\min}=0.15$, trimming the high-beaming end ($b\in[1/25, 1/10]$) of Israel+17 and Brice+21's torque ceiling ($a\lesssim 50$).
   - **Higher revised minimum surface fields:** Added direct apples-to-apples comparisons in `verify.py` (Section 2B) at Brice+21 Sec. 3.6.1's exact point ($B_{\rm dip}=2.8\times 10^{13}\text{ G}, b=0.1475$), showing pair loading raises required $B_{\rm surf}$ by $1.49\text{--}1.51\times$ in thin-disk $0.5R_A$ geometry ($3.39\text{--}3.59\times 10^{14}\text{ G}$) and $1.79\text{--}1.83\times$ in Chashkina+19 geometry ($5.09\text{--}5.45\times 10^{14}\text{ G}$), and raises the global `FREE_FUNNEL` minimum across $a\le 10.0$ from $1.79\times 10^{14}\text{ G}$ (pair-free) to **$2.65\times 10^{14}\text{ G}$** (pencil $n=2$) or **$4.72\times 10^{14}\text{ G}$** (GR fan).

### Old vs. New Key Numbers (NGC 5907 ULX-1, Exact Horizontal ODE)
| Quantity | Previous (#11702) | Revised |
|---|---|---|
| Fiducial `FULL` / `FREE_FUNNEL` $\mathcal{D}_{\rm dip,pk}$ | $11.58 / 3.50$ (direct $11.627 / 3.511$) | **$11.29 / 3.41$** (direct **$11.283 / 3.407$**, $0.06\%$ diff) |
| 11-scenario `FULL` / `FREE_FUNNEL` $\mathcal{D}_{\rm dip,pk}$ range | $2.64\text{--}13.13$ / $1.75\text{--}5.06$ | **$2.59\text{--}12.91$ / $1.71\text{--}4.93$** (still 11/11 $>1$) |
| 10 pair-loaded scenarios $a_{\min,\rm pk}(10^{15}\text{ G})$ (`FF`) | $2.88$ (SS73), $3.63\text{--}6.03$ (Chashkina; fid. $5.01$) | **$2.63$** (SS73), **$3.31\text{--}5.50$** (Chashkina; fid. **$4.57$**) |
| Fiducial `FF` $a_{\min,\rm pk}(2\times 10^{15}\text{ G})$ | $3.63$ (pair-free $1.00$) | **$3.02$** (pair-free $1.00$) |
| Fiducial `FF` $B_{\rm surf,min}$ at peak (pair vs free) | $2.80\times 10^{14}$ vs $1.84\times 10^{14}\text{ G}$ | **$2.65\times 10^{14}$** vs **$1.79\times 10^{14}\text{ G}$** (GR fan: **$4.72\times 10^{14}\text{ G}$**) |
| Chashkina `FULL` $B_{\rm surf}\le 10^{15}\text{ G}$ exclusion | 9/9 variants | **8/9 variants** (`pair_pencil4` barely admits $a\in[4.57, 4.8]$) |

---

## Request 3: Remove "passed blind validation" for Swift J0243.6+6124 and present the full lower-bound range as a consistency check

### What was changed
1. **Removed all "blind validation" / "blind prediction" / "2.5% test" descriptions** from `SOLUTION.md` (`## Result`, `## Verification`, `## Comparison with known results`) and `verify.py`.
2. **Presented Swift J0243.6+6124 (Gaia DR3) explicitly as a lower-bound consistency check with its full 11-scenario sensitivity range:**
   - Emphasized that peak-luminosity column capacity yields only a **lower bound** $B_{\rm surf,min}$, which is strongly parameter-sensitive at $B \sim 10^{13}\text{ G}$ where pair loading is weak/absent.
   - Reported the full 11-scenario range prominently in `## Result`, `## Verification`, `## Comparison with known results`, and `verify.py` output: **$0.06\times 10^{13}\text{ G}$ (`pair_z01`) to $1.57\times 10^{13}\text{ G}$ (`pair_free_baseline`)** (and $0.06\text{--}1.37\times 10^{13}\text{ G}$ across the 10 pair-loaded table scenarios, with $1.48\times 10^{13}\text{ G}$ for the fiducial direct $80\times 48$ solve; old values were $0.06\text{--}1.62\times 10^{13}\text{ G}$ and $1.56\times 10^{13}\text{ G}$ direct).
   - Stated honestly that every scenario's lower bound lies at or below Kong et al. (2022)'s independent 146 keV CRSF lower limit ($B_{\rm surf} \gtrsim 1.60\times 10^{13}\text{ G}$), providing a broad consistency check rather than a sharp model test.

---

## Additional Verification & Citation Audit Fixes
- Verified all 40 cited arXiv papers directly against arXiv metadata and downloaded `.tex` sources, correcting six author/journal misattributions carried over from the previous `SOLUTION.md` (`arXiv:1811.06251` Koliopanos et al. 2019; `arXiv:2211.08021` Hou et al. 2022; `arXiv:2102.07996` Haberl; `arXiv:2209.11496` Vasilopoulos et al.; `arXiv:2302.03425` Israel; `arXiv:2405.08107` Doroshenko, A&A 691, A123).
