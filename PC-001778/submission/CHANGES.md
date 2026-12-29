# Revision Log for PC-001778 (Issue #11670)

This revision addresses every reviewer request raised on GitHub Issue #11670 (2026-12-28) and resolves additional verification and citation discrepancies uncovered during our audit of the previous submission (`files/PC-001778/previous/`).

---

## Response to Reviewer Request #1
> *"1. Please restate or re-prove the headline dark matter and astrophysical shares (including the decaying case): your linear program bounds only the fraction that one dark matter spectrum can reach at every energy at once, not its share of the excess. With your own kernel and budget, without exceeding the source flux anywhere from 1 to 1000 GeV, dark matter can supply about 55% (fiducial) and 92% (your most favourable corner) of the 20 to 1000 GeV source-component number flux (37% and 72% by energy flux), and at least 59% at every energy from 200 to 1000 GeV in that corner."*

### What was changed
1. **Withdrew the overstated excess-share claims:**
   - Removed the previous claim that smooth $s$-wave DM is capped strictly below $50\%$ of the AMS-02 positron excess across the entire astrophysical parameter space, and removed the claim that astrophysical sources must supply $\ge 80.77\%$ (fiducial) / $\ge 58.94\%$ (extreme corner) of the *excess*.
   - Renamed the original minimax LP value accurately as **uniform simultaneous all-energy coverage** $\alpha_{\rm unif}^{\max}([20, 1000]\text{ GeV})$, so $1 - \alpha_{\rm unif}^{\max}$ is stated strictly as the guaranteed minimum astrophysical share **at the most-constrained energy** (and $\alpha_{\rm unif}^{\max} < 1$ proves exclusion of a *pure* smooth $s$-wave DM explanation across the entire bracket).
2. **Extended `verify.py` (`solve_dm_lp_suite`) to compute and prove strong duality (gap $\le 6.6\times 10^{-12}$, grid convergence $\le 0.45\%$ between $N=200$ and $400$) for ALL FIVE distinct metrics under the non-overshoot constraint $\Phi_{\rm DM}(E) \le \Phi_{\rm source}(E)$ on $[1, 1000]\text{ GeV}$, for BOTH $s$-wave annihilating AND decaying DM:**
   - Uniform simultaneous coverage over $[20, 1000]\text{ GeV}$ ($\alpha_{\rm unif}^{\max}([20, 1000])$),
   - High-energy uniform simultaneous coverage over $[200, 1000]\text{ GeV}$ ($\alpha_{\rm unif}^{\max}([200, 1000])$),
   - Integrated $[20, 1000]\text{ GeV}$ source-component **number-flux share** ($f_N^{\max}$),
   - Integrated $[20, 1000]\text{ GeV}$ source-component **energy-flux share** ($f_E^{\max}$),
   - Integrated $[20, 1000]\text{ GeV}$ **3D radiative-power-weighted share** ($f_P^{\max}$), plus Theorem 1 homogeneous radiative-power fractions across strict, fiducial, and favorable corners.
3. **Explained the exact physical mechanism behind the metric hierarchy:** Because $b_{\rm tot}(E) \propto E^2$, concentrating DM injection at $44.8\text{ GeV}$ (fiducial NFW) or $21.9$–$86.9\text{ GeV}$ (extreme corner) maximizes integrated number flux ($54.69\%$ fiducial, $92.02\%$ corner) while supplying $0\%$ above $45$–$87\text{ GeV}$, whereas higher-energy weights ($E^1$, $b_{\rm tot}(E) \sim E^2$) and uniform all-energy coverage tighten the ceiling monotonically.
4. **Verified discrete-KN invariance across all five metrics:** In the homogeneous Boltzmann test ($N = 200$, energy-loss error $4.44\times 10^{-16}$), discrete KN shifts all five metrics by $\le 0.83\%$.

### Exact Old vs. New Numbers (Request #1)

| Quantity | Old Submission (Issue #11670) | Revised Submission (`verify.py`) |
| :--- | :--- | :--- |
| **$s$-wave fiducial NFW: uniform $[20,1000]\text{ GeV}$** | $19.23\%$ (mislabeled as excess share) | **$19.36\%$** ($\alpha_{\rm unif}^{\max}$; astrophysical $\ge 80.64\%$ at worst-case energy) |
| **$s$-wave extreme corner (Einasto): uniform $[20,1000]\text{ GeV}$** | $41.06\%$ (mislabeled as excess share) | **$41.32\%$** ($\alpha_{\rm unif}^{\max}$; astrophysical $\ge 58.68\%$ at worst-case energy) |
| **$s$-wave uniform $[200,1000]\text{ GeV}$** | *Not computed* | **$28.29\%$** (fiducial NFW), **$59.23\%$** (extreme corner, confirming $\ge 59\%$) |
| **$s$-wave integrated number-flux share $f_N^{\max}([20,1000])$** | *Not computed* | **$54.69\%$** (fiducial NFW, astro $\ge 45.31\%$), **$92.02\%$** (extreme corner, astro $\ge 7.98\%$) |
| **$s$-wave integrated energy-flux share $f_E^{\max}([20,1000])$** | *Not computed* | **$37.27\%$** (fiducial NFW, astro $\ge 62.73\%$), **$71.98\%$** (extreme corner, astro $\ge 28.02\%$) |
| **$s$-wave 3D radiative-power share $f_P^{\max}([20,1000])$** | *Not computed* | **$21.49\%$** (fiducial NFW, astro $\ge 78.51\%$), **$44.99\%$** (extreme corner, astro $\ge 55.01\%$) |
| **Theorem 1 homogeneous discrete-KN power share** | $17.05\%$ (fiducial only) | **$6.87\%$** (strict), **$17.05\%$** (fiducial), **$35.69\%$** (extreme corner) |
| **Decaying DM ($\tau = 2\times 10^{27}\text{ s}$), fiducial NFW** | $25.01\%$ (uniform only, mislabeled) | $\alpha_{\rm unif}^{\max}[20,1000] = \mathbf{25.20\%}$, $\alpha_{\rm unif}^{\max}[200,1000] = \mathbf{41.59\%}$, **$f_N^{\max} = 71.32\%$**, **$f_E^{\max} = 48.11\%$**, $f_P^{\max} = 29.78\%$ |
| **Decaying DM ($\tau = 2\times 10^{27}\text{ s}$), extreme corner** | *Not reported* | $\alpha_{\rm unif}^{\max}[20,1000] = \mathbf{41.49\%}$, $\alpha_{\rm unif}^{\max}[200,1000] = \mathbf{69.80\%}$, **$f_N^{\max} = 89.95\%$**, **$f_E^{\max} = 69.52\%$**, $f_P^{\max} = 48.30\%$ |
| **Decaying DM ($\tau = 1\times 10^{28}\text{ s}$), fiducial / corner** | $5.00\%$ (fiducial uniform only) | Fiducial: $\alpha_{\rm unif} = 5.04\%$, $u_{200} = 8.32\%$, **$f_N = 14.83\%$**, **$f_E = 9.71\%$**, $f_P = 5.97\%$; Corner: $8.30\%$, $13.96\%$, **$22.04\%$**, **$14.97\%$**, $9.75\%$ |
| **Decaying DM critical lifetimes (fiducial / corner)** | $\tau_{100\%}^{\rm unif} \le 5.00 / 8.24 \times 10^{26}\text{ s}$ | $\tau_{100\%}^{\rm unif}[20,1000] \le \mathbf{5.04 / 8.30 \times 10^{26}\text{ s}}$; $\tau_{50\%}^{f_N} \le \mathbf{2.98 / 4.43 \times 10^{27}\text{ s}}$; $\tau_{50\%}^{f_E} \le \mathbf{1.93 / 2.99 \times 10^{27}\text{ s}}$ |

*(Note: minor $\sim 0.4\%$ shifts in $\alpha_{\rm unif}^{\max}$ such as $0.1923 \to 0.1936$ and $0.4106 \to 0.4132$ reflect aligning the injection grid $E'$ with the refined observation grid on $[20, 1000]\text{ GeV}$ and verifying grid convergence to $0.45\%$.)*

---

## Response to Reviewer Request #2
> *"2. Please derive the reduced 20-year detection probability from your computed suppression ratios or remove it: the factors 0.35 to 0.60 are set by hand in verify.py, while your computed ratios run from 0.28 to 0.64, which in your own chi-square formula gives roughly 4.5% to 36% rather than 7.6% to 31.3%."*

### What was changed
1. **Removed all hardcoded suppression factors (`0.35`, `0.50`, `0.60`) from `verify.py`:** The non-central $\chi^2_k(R\lambda_{\rm cont})$ detection probability calculation now directly consumes the computed solver output lists (`pure_kn_ratios`, `fk_kn_ratios`, `all_b4_kn_ratios`, `all_b345_kn_ratios`, and `cumul_2z_ratios`).
2. **Eliminated Monte Carlo noise in the two-zone continuous baseline:** In `previous/verify.py`, the continuous two-zone reference spectrum in Section C was estimated by 200k MC particles, introducing seed-dependent variance in the spin-down channel. We replaced the continuous two-zone baseline with deterministic quadrature (`det_cont_2z_binned`) and upgraded the Feynman–Kac discrete-KN MC to $N = 4\times 10^5$ stratified variance-reduced trajectories (verified stable to $\le 5.2\%$ across independent random seeds), while also adding $B = 3\ \mu\text{G}$ and $B = 5\ \mu\text{G}$ sensitivity checks in the deterministic comoving solver.
3. **Stated explicitly the modeling assumption behind the non-central $\chi^2$ mapping** and separated pure discrete-KN suppression, combined $B = 4\ \mu\text{G}$ KN/C suppression, $B \in [3, 5]\ \mu\text{G}$ envelope, and cumulative two-zone + discrete-KN suppression.

### Exact Old vs. New Numbers (Request #2)

| Quantity | Old Submission (Issue #11670) | Revised Submission (`verify.py`) |
| :--- | :--- | :--- |
| **Suppression ratios passed into $\chi^2$ formula** | Hand-set `R in {0.35, 0.50, 0.60}` | **Directly computed:** pure-KN $B=4\ \mu\text{G}$: **`[0.2828, 0.4949]`** (med `0.4153`); 2-zone KN/C: **`[0.4104, 0.6340]`**; all $B=4\ \mu\text{G}$ KN/C: **`[0.2828, 0.6340]`** (med `0.4539`); $B \in [3,5]\ \mu\text{G}$ + 2z: **`[0.2828, 0.6866]`**; cumulative 2z+KN vs 1z-C: **`[0.0687, 0.1025]`** |
| **20-yr AMS-02 $3\sigma$ detection rate (from 71% baseline, $k = 12$–$38$)** | $7.6\%$–$31.3\%$ (from hand-set $0.35$–$0.60$) | Pure-KN ($B=4\ \mu\text{G}$): **$4.6\%$–$21.0\%$**; All $B=4\ \mu\text{G}$ KN/C: **$4.6\%$–$34.8\%$** (med $14.3\%$–$17.4\%$); $B=5\ \mu\text{G}$ upper edge: **$37.4\%$–$40.4\%$**; Cumulative 2z+KN vs 1z-C: **$0.4\%$–$0.9\%$** |
| **Two-zone Feynman–Kac B1055-52 / 700 kyr $\Delta\mathcal{I}^2_{\rm 20yr}$** | Burst $1.09 \to 0.44$ ($0.41\times$), Spindown $0.60 \to 0.27$ ($0.45\times$); 700 kyr Burst $0.84 \to 0.54$ ($0.64\times$), Spindown $0.58 \to 0.34$ ($0.59\times$) (noisy MC cont. baseline) | Exact det. continuous baseline + stratified $N=400\text{k}$ MC: B1055-52 Burst $1.083 \to 0.444$ ($0.4104\times$), Spindown $0.509 \to 0.246$ ($0.4824\times$); 700 kyr Burst $0.839 \to 0.531$ ($0.6331\times$), Spindown $0.478 \to 0.303$ ($0.6340\times$) |

---

## Additional Audit Fixes
- **ISRF attribution & sensitivity:** The previous submission misattributed the 4-component local ISRF (`2.725 K 0.26`, `30 K 0.50`, `5000 K 0.50`, `20000 K 0.10 eV/cm^3`, $u_{\rm rad} = 1.36\text{ eV cm}^{-3}$) to Fang et al. (2021, `arXiv:2007.15601`), which actually used Delahaye et al. (2010)'s 6-component ISRF ($u_{\rm rad} = 1.285\text{ eV cm}^{-3}$). We retained the 4-component local ISRF benchmark for exact continuity with Issue #11670, corrected its description, and added explicit sensitivity calculations in `verify.py` for the 6-component Fang et al. (2021) ISRF in both Part I and Part II.
- **H.E.S.S. 2024 multi-TeV spectrum:** Replaced the asymptotic power-law approximation (`150 * (E/1 TeV)^(-1.49)`) in `verify.py` with the exact published smooth broken power law from Eq. (1) of Aharonian et al. (2024, `arXiv:2411.08189`: $F_0 = 126.1\text{ GeV}^2\text{ m}^{-2}\text{ sr}^{-1}\text{ s}^{-1}$, $\Gamma_1 = 3.25$, $\Gamma_2 = 4.49$, $E_b = 1.17\text{ TeV}$, $\alpha = 0.21$), updating the joint fit's $2$–$10\text{ TeV}$ H.E.S.S. ceiling ratio from `0.253` to `0.248` (`0.445 -> 0.091`, still $4.89\times$ suppression for Geminga at $r_h = 50\text{ pc}$).
- **Sources hygiene:** Restricted `## Sources` strictly to opened and verified references (removing unused/unopened entries and citing GitHub Issue #11670 explicitly).
