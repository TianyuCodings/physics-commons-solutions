# Summary of Changes for PC-001166 (Revision 1, addressing Issue #11644)

This revision directly addresses all three reviewer requests from Issue #11644 (`revision-1`) and fixes two secondary literature metadata inaccuracies caught during full-text primary-source verification.

---

## Request 1: Direct test of the 2026 timescale-separation hook mechanism on calibrated plateau-and-knee motors (or withdrawal of exclusion and `< 1%` bound)

- **What changed:**
  1. **Withdrew blanket exclusion and unqualified `< 1%` bound:** Explicitly narrowed Theorems 1A–1C (Section 1) to **memoryless / fixed-intrinsic-curve** passive-hook mechanisms, acknowledging that they do *not* exclude state-dependent timescale-separation hook switching (as described in the published abstract of Das, Xing, Sharma, & Ge, 2026, *Biophys. J.* 125:5243–5253, whose full text is embargoed until 2027-09-15, and implemented in its 2021 arXiv precursor `arXiv:2109.01813`). Withdrew the unqualified `< 1%` torsional-compliance bound derived from the miscalibrated previous motor (which reached zero torque near $\sim 140\text{ Hz}$ with no CCW plateau).
  2. **Built and tested calibrated plateau-and-knee motors across loads and hook stiffnesses (Section 2):**
     - Derived the exact closed-form finite-stiffness periodic-orbit law $\tau/\tau_0 = (1 - \omega/\omega_0)/(1 - \Delta x/\Delta\theta)$ for a two-phase timescale-separation motor (power stroke + rotor-holding waiting well) calibrated to Yuan et al. (2010)'s CCW curve ($f_0 = 285\text{ Hz}$, $y(190\text{ Hz}) = 0.90\text{–}0.91$, high-load plateau $0.99$ at $k_\phi = 400\text{ pN}\cdot\text{nm/rad}$), proving that the soft-to-stiff crossover is governed by the universal dimensionless parameter $\Lambda = \kappa\,\Delta\theta/\tau_0$.
     - Tested across full load sweeps and six stiffnesses ($\kappa \in \{400, 898.2, 3036.4, 6818.2, 272{,}082, \infty\}\text{ pN}\cdot\text{nm/rad}$) using three independent methods: exact deterministic root-finding, exact event-driven stochastic Markov waiting ($t_w \sim \text{Exp}$), and exact OU-integrated full Brownian Langevin simulations ($k_B T = 4.11\text{ pN}\cdot\text{nm}$, stationarity verified $< 4\%$).
     - Verified that the timescale-separation mechanism *does* mathematically convert the CCW plateau into a linear CW curve at Das & Ge (2021)'s extreme CW stiffness ($\kappa_{\text{sp,CW}} = 272{,}082\text{ pN}\cdot\text{nm/rad}$, a $662\times$ jump from their $411\text{ pN}\cdot\text{nm/rad}$, evaluated in `verify.py` from our $400.0\text{ pN}\cdot\text{nm/rad}$ CCW reference: $y(190\text{ Hz}) = 0.899 \to 0.353$ Brownian, $2.55\times$; $0.9112 \to 0.3404$ deterministic, $2.68\times$), **but fails quantitatively at directly measured *E. coli* stiffnesses**:
       - Old (miscalibrated motor at one load): $-0.70\%$ ($N_s=10$) / $-0.72\%$ ($N_s=1$) for $400 \to 900\text{ pN}\cdot\text{nm/rad}$ -> **withdrawn**.
       - New (calibrated timescale-separation Motor Class A across full load sweeps): $400 \to 898.2\text{ pN}\cdot\text{nm/rad}$ ($2.246\times$ torsional stiffening) shifts $y(190\text{ Hz})$ by **$-0.73\%$** (deterministic, $1.007\times$), **$-2.5\%$ to $-3.2\%$** (stochastic waiting, $1.026\text{–}1.033\times$), and **$-2.9\%$** (Brownian Langevin, $0.899 \to 0.873$, $1.030\times$); directly applying Zhang et al. (2023)'s bending stiffness ($3036.4 \to 6818.2\text{ pN}\cdot\text{nm/rad}$) shifts $y(190\text{ Hz})$ from $0.771 \to 0.659$ (Brownian, **$-14.5\%$**, $1.170\times$; stochastic waiting $1.183\text{–}1.223\times$), degrading CCW below $0.90$ while leaving CW strongly concave.
       - Identified the $148\times$ empirical discrepancy behind Das & Ge (2021)'s $20\times$ torsion/bending factor (measured $EI_{\text{CCW}}/GJ = 3036.4/400 = 7.59$ vs. Flynn & Ma 2004's theoretical $0.0512$), the single-stator ($N_s = 1$) vs. full-motor ($N_s = 10$) $\Lambda \propto 1/N_s$ contradiction against Lo et al. (2013), and Nord et al. (2022)'s $10\text{–}20\times$ CCW dynamic strain-stiffening.
     - Also tested a calibrated **intrinsic contact-gated motor** (Motor Class B, Erlang-2, torque-free waiting) across all loads and stiffnesses $400 \to \infty\text{ pN}\cdot\text{nm/rad}$, confirming plateau preservation ($y(190\text{ Hz}) = 0.872 \to 0.849 \to 0.843 \to 0.845 \to 0.837$, $-4.1\%$ total to $\infty$).

---

## Request 2: Explicitly defined attribution measure and derived percentages

- **What changed:**
  1. **Removed all un-derived attribution percentages** from the previous submission (old: "hook $\le 10\%$, catch bond $\sim 15\text{–}30\%$, intrinsic cycle $\ge 70\text{–}90\%$").
  2. **Defined two explicit mathematical attribution measures** for the multiplicative knee torque-ratio factorization $R_{\text{obs}} = R_{\text{int}} \cdot R_{\text{cb}} \cdot R_{\text{geom}} = 3.1800$ (Section 3, Eqs. 6–8):
     - **Primary measure — Exact additive log-ratio share:** $w_i^{(\ln)} \equiv \ln R_i / \ln R_{\text{obs}}$ ($\sum_i w_i^{(\ln)} = 1$, $\ln R_{\text{obs}} = 1.1569$).
     - **Secondary measure — Linear excess-over-1 decomposition:** $R_{\text{obs}} - 1 = (R_{\text{int}} - 1) + (R_{\text{cb}} - 1) + (R_{\text{int}} - 1)(R_{\text{cb}} - 1)$ (explicitly separating intrinsic solo, remodeling solo, and multiplicative cross-terms).
  3. **Derived every percentage directly in `verify.py` (old vs. new):**
     - **Hook orbit-drag bound ($R_{\text{geom}} \le 1.10$ for $0.356\,\mu\text{m}$ beads; $1.00$ for gold beads/filaments):** Old $\le 10\%$ (raw drag ratio) $\to$ New **$0\text{–}8.2\%$** of $\ln R_{\text{obs}}$ in Fig. 1 (and $0\text{–}19.8\%$ of $\ln S_{\text{obs}}$ in Fig. 2A switching).
     - **Hook torsional compliance ($400 \to 898.2\text{ pN}\cdot\text{nm/rad}$, Motor Class A):** Old $< 1\%$ $\to$ New **$0.6\text{–}2.6\%$** of $\ln R_{\text{obs}}$ (direct bending $3036.4 \to 6818.2$: $13.5\%$, while failing to preserve CCW plateau).
     - **Catch-bond stator remodeling ($N_{\text{ss}}(0) \in [1.0, 2.0]$, $N_{\text{ss}}(1) \in [9.5, 10.5]$):** Old $0\%$ (frozen-$N$) to $\sim 15\text{–}30\%$ (steady state) $\to$ New **$0\%$** (frozen-$N$ Fig. 2A switching) up to **$35.8\text{–}47.4\%$** of $\ln R_{\text{obs}}$ under full steady-state Fig. 1 equilibration with $R_{\text{geom}} = 1.00$ (**$32.2\text{–}43.1\%$** with $R_{\text{geom}} = 1.10$), or **$49.4\text{–}61.6\%$** marginal reduction of $(R_{\text{obs}} - 1)$ ($23.5\text{–}33.5\%$ solo + $25.9\text{–}28.1\%$ cross-term).
     - **Intrinsic rotor–stator cycle:** Old $\ge 70\text{–}90\%$ $\to$ New **$52.6\text{–}64.2\%$** of $\ln R_{\text{obs}}$ under full steady-state equilibration with $R_{\text{geom}} = 1.00$ (**$48.7\text{–}59.5\%$** with $R_{\text{geom}} = 1.10$; **$38.4\text{–}50.6\%$** solo share of $R_{\text{obs}} - 1$), and **$80.2\text{–}100\%$** of $\ln S_{\text{obs}}$ in frozen-$N$ rapid switching (Fig. 2A).

---

## Request 3: One consistent experimental dataset (Yuan et al., 2010 Fig. 1 RP437) and recomputation of all knee-dependent numbers

- **What changed:** Eliminated the inconsistent mix of earlier CCW literature values ($f_K = 170\text{ Hz}, f_0 = 300\text{ Hz}$, quoted in Yuan et al.'s Intro) with Yuan et al. (2010)'s own RP437 Fig. 1 data ($f_{0,\text{CCW}} = 285\text{ Hz}, f_{0,\text{CW}} = 265\text{ Hz}$). Standardized the entire paper and `verify.py` on Yuan et al. (2010) Fig. 1 RP437 ($f_K = 190\text{ Hz}$, $\tau_K/\tau_0 = 0.90$, $f_{0,\text{CCW}} = 285\text{ Hz}$, $f_{0,\text{CW}} = 265\text{ Hz}$, $u_K = 190/285 = 2/3$):

| Quantity | Previous submission ($u_K = 170/300 = 0.5667$) | Revised submission ($u_K = 190/285 = 2/3$) |
|---|---|---|
| Headline CCW/CW torque ratio at knee | $2.08\text{–}2.43$ | **$3.180$** ($2.88\text{–}3.41$ sensitivity; $2.700$ equal-$f_0$) |
| Same-bead CCW/CW switching speed ratio at knee | $1.47\text{–}1.56$ ($1.509$ at $\tau_K=0.90$) | **$1.617$** ($1.567$ equal-$f_0$) |
| Hook fluid drag at $f_{0,\text{CCW}}$ | $0.1303 / 0.7706\text{ pN}\cdot\text{nm}$ ($300\text{ Hz}$) | **$0.1238 / 0.7321\text{ pN}\cdot\text{nm}$** ($285\text{ Hz}$) |
| Theorem 1A knee power $P_{\text{CCW}}(u_K)/P_{\max}^{\text{lin}}$ | $2.040\text{–}2.153\times$ | **$2.400\times$** ($2.267\text{–}2.453\times$ for $\tau_K \in [0.85, 0.92]$) |
| Theorem 1C friction speed caps $u_{0,\text{visc}} / u_{0,\text{mono}}$ | $\le 0.716 / 0.775$ ($215 / 233\text{ Hz}$); drop $3.50\text{–}3.64\times$ | **$\le 0.761 / 0.790$** ($216.8 / 225.2\text{ Hz}$); drop **$3.26\times$** |
| Inverted steady-state intrinsic ratio $R_{\text{int}}$ (Fig. 1) | $1.58\text{–}1.65$ (frozen-$N$ speed $1.338\text{–}1.355$) | **$1.837\text{–}2.102$** (frozen-$N$ speed **$1.410\text{–}1.477$**, $-8.7\%$ to $-12.8\%$) |
| Section 4 $m=1$ Pareto ceiling $y_{\text{CCW}}(u_K)$ | $\le 0.8557$ ($\text{Pe}_f \to \infty$), $0.8209\text{–}0.8324$ (phys. $\text{Pe}_f$) | **$\le 0.7751$** ($\text{Pe}_f \to \infty$), **$0.7354\text{–}0.7485$** (phys. $\text{Pe}_f$) |
| Section 4 $+8.6\%$ fine-tuning collapse $y_{\text{CCW}}(u_K)$ | $0.6696$ | **$0.5441$** |
| Section 4 Erlang-2 / force-modulated ($c=1.0$) $y_{\text{CCW}}(u_K)$ | $0.8909$ / $0.9083$ | **$0.8478$** / **$0.8638$** |
| Section 5 $\text{D}_2\text{O}$ CW knee-bead slowdown | $1.347\text{–}1.351\times$ ($1.293\text{–}1.403\times$ $\pm 1\sigma$) | **$1.359\text{–}1.365\times$** ($1.363\times$ at $\phi_m = 0.150$; **$1.301\text{–}1.425\times$** $\pm 1\sigma$) |

---

## Additional Primary-Source Metadata Corrections
- **Hosu, Vrabioiu, & Samuel (2025) (`PMC12704724`):** Replaced the unverified "across-motor SD 3.4" and "SEM 0.5" with the paper's directly reported `6.22 ± 0.54` (mean $\pm$ SD from CI fit to $n = 36$ motors; oscillation $14.44 \pm 1.07$, divided by 2 minus 1), updating the C34 zero-slip offset from `+0.18 SD (+1.20 SEM)` to **`+1.07 SD`** (`+1.20 SD` vs. Zhu et al.'s rounded `6.2 ± 0.5`) and the $+2\,\text{SD}$ barrier shift from `+0.65 kBT` to **`+0.44 kBT`**.
- **Nord et al. (2022):** Fixed erroneous PMCID `PMC9151528` to the true PMCID **`PMC9133114`** and incorporated their direct measurement of $10\text{–}20\times$ dynamic CCW bending stiffening ($10^{-25} \to 10^{-24}\text{ N}\cdot\text{m}^2$).
