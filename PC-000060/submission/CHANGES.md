# Summary of Revisions for PC-000060 (GitHub Issue #11470)

All three reviewer requests from issue `#11470` have been addressed in full in `/workspace/submission/PC-000060/SOLUTION.md` and `/workspace/submission/PC-000060/verify.py`, together with citation-metadata corrections.

---

## Request 1: Update energetic ceiling to arXiv:2601.18859 v2 (26 Aug 2026) and state explicit evaluation frequencies

> *Reviewer request:* Update the energetic ceiling to `arXiv:2601.18859` (v2, 26 August 2026), which gives a ceiling of $3.76\times 10^{-15}$ and a benchmark of $2.11\times 10^{-15}$ (replacing the January v1 $1.6\times 10^{-15}$); redo every number and conclusion that depends on it, noting that with $3.76\times 10^{-15}$ and $A_{\rm eff} = 2.4\times 10^{-15}$ all single-frequency circular and eccentric minimum cosmological fractions are zero; and state the evaluation frequency used for the $\gamma = 3.2$ rows, since NANOGrav's free-slope amplitude is $6.4\times 10^{-15}$ at $1\,\mathrm{yr}^{-1}$ and $A_{\rm eff} = 2.4\times 10^{-15}$ only near $5.6\,$nHz.

### Changes Made
1. **Downloaded and read `arXiv:2601.18859v2` LaTeX source (26 August 2026):** Adopted Mingarelli v2's exact SMBHB parameters (Eqs. 10–11, Tables II–IV, Appendix A):
   - LM24 physical ceiling ($q=1, z\to 0$, infinite SZQ24 mass-conserving hierarchy): $A_{\rm ceil}^{\rm LM24} = 3.76^{+0.76}_{-0.56}\times 10^{-15}$ (90% CI $[3.20, 4.52]\times 10^{-15}$), replacing v1's $1.6 \pm 0.3 \times 10^{-15}$.
   - LM24 one-generation benchmark ($f_{\rm merge}=1$): $A_{\rm bench}^{\rm LM24} = 2.11^{+0.43}_{-0.32}\times 10^{-15}$ (and 1-generation max $2.29\times 10^{-15}$).
   - Parallel SZQ24 velocity-dispersion-function (VDF) ceiling (Table IV of v2): $A_{\rm ceil}^{\rm SZQ24} = 2.05\times 10^{-15}$.
   - Also added NANOGrav 15-yr Customized Chromatic Noise Model (CNM) results (`arXiv:2606.28554`, Agarwal et al. 2026: fixed $\gamma=13/3$ $A = 2.1^{+0.6}_{-0.5}\times 10^{-15}$, varied-$\gamma$ $\gamma_{\rm HD} = 3.51^{+0.72}_{-0.62}$, $\log_{10} A_{\rm HD} = -14.33^{+0.24}_{-0.31} \Rightarrow A_{\rm yr} = 4.68\times 10^{-15}$), PPTA DR3 free-slope ($\gamma=3.87$, $A_{\rm yr} = 3.16\times 10^{-15}$), and prior-volume-mitigated NG15 (`arXiv:2610.28739`, Dai et al. 2026: $1.70\times 10^{-15}$ uniform-$A^2$).
2. **Explicit evaluation frequencies in every row:** Defined $A_{\rm eff}(f) \equiv h_c(f)(f/f_{\rm yr})^{2/3} = A_{\rm yr}(f/f_{\rm yr})^{\Delta\beta/2}$ explicitly and computed exact pivot frequencies:
   - NG15 DMX free-slope ($A_{\rm yr} = 6.40\times 10^{-15}$ at $f_{\rm yr} = 31.69\,$nHz, $\gamma = 3.20$): $A_{\rm eff} = 2.40\times 10^{-15}$ at $f_* = 5.613\,$nHz; $2.11\times 10^{-15}$ at 5-bin geometric mean $f_{\rm geom} = 4.47\,$nHz; $3.33\times 10^{-15}$ at $f_5 = 10.0\,$nHz; $2.82\times 10^{-15}$ at 14-bin $f_{\rm geom} = 7.48\,$nHz; $6.40\times 10^{-15}$ at $f_{\rm yr} = 31.69\,$nHz.
   - NG15 CNM free-slope ($A_{\rm yr} = 4.68\times 10^{-15}, \gamma = 3.51$): $A_{\rm eff} = 2.10\times 10^{-15}$ at $f_* = 4.530\,$nHz; $2.09\times 10^{-15}$ at $4.47\,$nHz; $2.91\times 10^{-15}$ at $10.0\,$nHz.
   - PPTA DR3 free-slope ($A_{\rm yr} = 3.16\times 10^{-15}, \gamma = 3.87$): $A_{\rm eff} = 2.04\times 10^{-15}$ at $f_* = 4.777\,$nHz.
3. **Recomputed all dependent numbers and revised conclusions (Before $\to$ After):**
   - **Circular strain ceilings at $\gamma = 3.20$** (gas $\kappa=7/3$, stellar $\kappa=10/3$):
     - Before ($A_{\rm ceil}=1.60\times 10^{-15}$): 1-freq $1.15 / 1.30$, 5-bin $0.95 / 1.00$, 14-bin $0.74 / 0.76$ ($\times 10^{-15}$).
     - After ($A_{\rm ceil}^{\rm LM24}=3.76\times 10^{-15}$): 1-freq $2.70 / 3.05$, 5-bin $2.23 / 2.35$, 14-bin $1.74 / 1.78$ ($\times 10^{-15}$). Against $A_{\rm bench}^{\rm LM24} = 2.11\times 10^{-15}$: 1-freq $1.51 / 1.71$, 5-bin $1.25 / 1.32$, 14-bin $0.98 / 1.00$ ($\times 10^{-15}$).
   - **Single-frequency $f_{\rm cosmo}^{\min}$ at $A_{\rm eff} = 2.40\times 10^{-15}$ (NG15 DMX fixed $\gamma=13/3$ at all $f$, and free-slope $\gamma=3.20$ at $f_* = 5.61\,$nHz):**
     - Before ($A_{\rm ceil}=1.60\times 10^{-15}$): $\gamma=13/3$: $55.6\%$ (circular), $27.4\%$ (eccentric hull); $\gamma=3.20$: $55.6\%$ (circular), $31.8\%$ (eccentric hull).
     - After ($A_{\rm ceil}^{\rm LM24}=3.76\times 10^{-15}$): **ALL single-frequency circular, dynamical-eccentric, and arbitrary-$e$ values are $0.000$ ($0\%$)** — explicitly stated in Result, Derivation, and Verification, and asserted in `verify.py`.
   - **Where nontrivial bounds survive under v2:**
     - High-frequency continuation of unbroken $\gamma=3.20$ power law: at $f_5 = 10.0\,$nHz ($A_{\rm eff}=3.33\times 10^{-15}$), circular $f_{\rm cosmo}^{\min} = 19.0\%$ (gas) / $10.5\%$ (stellar); across 14 bins ($[2,28]\,$nHz, $A_{\rm geom}=2.82\times 10^{-15}$), $r_{\rm ceil} = 0.564 > \bar{\eta}_{\max} = 0.215\text{--}0.224$ (violating circular 14-bin ceiling); at $f_{\rm yr} = 31.7\,$nHz ($A_{\rm eff}=6.40\times 10^{-15}$), $f_{\rm cosmo}^{\min} = 65.5\%$ (circ), $44.0\%$ (DynHull), $23.5\%$ (Arb-$e$).
     - Slope-dependent inflation of Mingarelli v2's merger factor $f_{\rm merge}^{\min}$ relative to $A_{\rm bench}^{\rm LM24}=2.11\times 10^{-15}$: across 5 bins $[2,10]\,$nHz, circular hardening raises $f_{\rm merge}^{\min}$ to $2.55\text{--}2.84$ (NG15 DMX, $\gamma=3.20$) and $1.93\text{--}2.04$ (NG15 CNM, $\gamma=3.51$), vs $1.00\text{--}1.11$ for circular vacuum.
     - Against LM24 $f_{\rm merge}=1$ benchmark ($2.11\times 10^{-15}$) or SZQ24 VDF ceiling ($2.05\times 10^{-15}$): NG15 DMX requires $f_{\rm cosmo}^{\min} = 22.7\text{--}38.7\%$ (circular) and $0\text{--}4.0\%$ (DynHull), $0\%$ (Arb-$e$).
   - **Theorem 3 (Anisotropy / Poisson fluctuations) interpretation updated to v2:** Explicitly states that under $A_{\rm ceil}^{\rm LM24}=3.76\times 10^{-15}$, $R < 1$ at core frequencies so no upward fluctuation is needed against the LM24 ceiling; added $R = 1.294$ (vs LM24 benchmark) and $R = 1.371$ (vs SZQ24 VDF ceiling) to the Theorem 3 tables and Monte Carlo verification alongside $R = 1.50\text{--}4.00$ (environmentally suppressed / high-frequency regimes).

---

## Request 2: Restrict eccentric convex-hull bound to sampled dynamical families and redo arbitrary $e(f_{\rm orb})$

> *Reviewer request:* Restrict the eccentric convex-hull bound and its minimum cosmological fraction to the trajectory families actually sampled, or redo them for arbitrary $e(f_{\rm orb})$: choosing $e(f_*/n)$ to maximize $g(n,e)/F(e)$ for each harmonic $n$, with continuous interpolation in between, gives $\mathcal{R}(f_*) \ge 2.16$ with zero local tilt, well above $1.633$, reducing the v1 eccentric minimum at $\gamma = 13/3$ to at most $\sim 4\%$ rather than $27.4\%$.

### Changes Made
1. **Proved and constructively verified the arbitrary-$e(f_{\rm orb})$ and circularizing-$e(f_{\rm orb})$ theorems (Theorem 1 & Sec. 2.3):**
   - Verified that $e_n^* \equiv \arg\max_e [g(n,e)/F(e)]$ is strictly increasing for all $n \ge 2$ ($e_2^* = 0 < e_3^* = 0.2951 < e_4^* = 0.4063 < \dots \to 1$) and satisfies $p_n'(e_n^*) = 0$ for every $n \ge 1$.
   - Built explicit $C^1$ PCHIP interpolants in `verify.py` ($N = 200$ harmonics), confirming $\mathcal{R}(f_*) = 2.167122$ (arbitrary $e$) and $\mathcal{R}(f_*) = 2.155215$ (**monotonically circularizing** $de/df_{\rm orb} \le 0$) with $|\Delta\beta(f_*)| < 5\times 10^{-9}$, converging as $N\to\infty$ to $\mathcal{R}_{\rm abs} = 2.215421$ and $\mathcal{R}_{\rm dec}^{\sup} = \mathcal{R}_{\rm abs} - 2^{2/3}M_1 = 2.203514$, respectively.
   - Proved and numerically demonstrated (via single-harmonic perturbation at $n=3$) that arbitrary smooth — and even smooth circularizing ($de/df_{\rm orb} \le 0$) — trajectories realize the entire closure $[0, \mathcal{R}_{\rm abs}] \times \mathbb{R}$ (resp. $[0, \mathcal{R}_{\rm dec}^{\sup}] \times \mathbb{R}$) of single-frequency $(\mathcal{R}(f_*), \Delta\beta(f_*))$, e.g. $\mathcal{R}(f_*) = 2.1526$ at $\gamma = 3.20$ and $2.1525$ at $\gamma = 5.33$ with $de/df_{\rm orb} \le 0$.
   - Consequently, for arbitrary $e(f_{\rm orb})$, the single-frequency bound reduces to $f_{\rm cosmo,arb\text{-}e}^{\min} = \max(0, 1 - \mathcal{R}_{\rm abs}/r_{\rm tot})$. On the historical v1 inputs ($A_{\rm ceil}=1.60, A_{\rm eff}=2.40, \gamma=13/3$), `verify.py` confirms: Before `27.4%` (Peters/ODE hull) $\to$ After `3.7%` (explicit $N=200$ smooth curve $\mathcal{R}=2.167$) and `1.5%` ($\mathcal{R}_{\rm abs}=2.2154$).
2. **Explicitly restricted the numerical convex-hull frontier $\mathcal{H}_{\rm dyn}$ to the sampled dynamical family:**
   - Expanded the coupled $(\dot{a}, \dot{e})$ ODE sweep to include negative eccentricity damping $K_* \in \{-2.0, -0.5\}$ alongside pumping $K_* \in \{0.0, 0.2, 0.4, 1.0\}$ (confirming $\mathcal{R} \le 1.63294$ across all sampled ODEs).
   - Explicitly labeled the numerical hull column `DynHull` (restricted to pure Peters + circular environmental + coupled $(\dot{a},\dot{e})$ ODEs) alongside a separate `Arb-e` column ($\mathcal{R}_{\rm abs} = 2.21542$) in every table of Theorem 2.
3. **Tightened the trajectory-free broadband bound (Theorem 1):**
   - Replaced the continuous envelope $3/2^{1/3} = 2.381102$ with the exact step-envelope constant $C_{\rm band} = \sum_{k=2}^\infty (2/k)^{2/3}\ln\frac{k}{k-1} = 2.097907$, proving that even arbitrary discontinuous $e(f_{\rm orb})$ drops strictly below $\mathcal{R}_{\rm abs}$ once $f_2/f_1 > 5.619$ (e.g., $\bar{\mathcal{R}}_{14\text{-bin}} \le 1.79495$ vs previous $1.90225$).

---

## Request 3: Narrow or extend Theorem 4 spectral non-identifiability proof

> *Reviewer request:* Narrow the Theorem 4 non-identifiability claim or extend its proof: the previous $\gamma = 3.2$ construction had $\bar{\eta} = 0.080$ ($\sqrt{\bar{\eta}} = 0.283$ of the ceiling amplitude, well below measured amplitudes with either ceiling), while Theorem 2 allows $\bar{\eta}$ up to $0.66$, so it did not show that spectra cannot separate sources throughout the feasible region.

### Changes Made
We **both narrowed the claim where spectral separation actually holds AND substantially extended the constructive mimicry proof** into a sharp two-sided Theorem 4:
1. **Proved spectral separability in the upper feasible region (Theorem 4a — NEW exact analytical theorem):**
   - Proved in four lines via Cauchy–Schwarz for *arbitrary variable-$\kappa$* mixtures ($\kappa(\theta) \in [0, \kappa_{\max}]$) the sharp local curvature ceiling:
     $$\frac{d^2\ln\Omega_{\rm gw}^{\rm SMBHB}}{d(\ln f)^2}\bigg|_{f_*} \;\le\; \kappa_{\max}\,\Delta\beta\,\frac{1 - s - (1+s)\bar{\eta}}{1 - \bar{\eta}} \qquad (s \equiv \Delta\beta/\kappa_{\max}),$$
     saturated for every $\bar{\eta} \in (0, 1-s]$ by an explicit two-atom population.
   - Immediate corollary: zero spectral curvature is **strictly impossible** above $\bar{\eta}_{\max}^{\rm zc} = \frac{1-s}{1+s}$. At $\gamma = 3.20, \kappa_{\max} = 10/3$, this narrows the power-law-compatible ceiling from Theorem 2's $0.6600$ to **$0.4925$** ($\sqrt{\bar{\eta}} = 0.7018 \Rightarrow 2.64\times 10^{-15}$ at $A_{\rm ceil}=3.76\times 10^{-15}$; for gas disks $\kappa_{\max}=7/3$, from $0.5143$ down to **$0.3462$**). Every circular environmentally hardened population in the upper feasible band $\bar{\eta} \in (\bar{\eta}_{\max}^{\rm zc}, 1-s]$ is guaranteed to exhibit strictly negative curvature and IS spectrally separable from a pure power law.
2. **Proved Stieltjes analyticity obstruction at $\varepsilon = 0$, variable-$\kappa$ subordination, and sharp finite-band primal–dual LP mimicry frontier (Theorem 4b — NEW):**
   - Proved via Stieltjes probability representation (verified to $< 10^{-12}$) that every variable-$\kappa(\theta) \in (0, \kappa_{\max}]$ kernel lies in the convex hull of $\kappa_{\max}$ kernels, and via Stieltjes/Pick analytic continuation that exact ($\varepsilon = 0$) power-law mimicry on any interval $[f_1, f_2]$ is impossible.
   - Replaced the weak Euler-reflection truncation ($\bar{\eta} = 0.0801$, $\sqrt{\bar{\eta}} = 0.283$ at $\varepsilon = 0.885\%$) with primal–dual Linear Programming (verified with 20,000-point continuum dual upper-bound certificates with gap $< 2\times 10^{-4}$):
     - **Before ($\gamma=3.20, \kappa=10/3$, 5-bin):** Euler-reflection $\bar{\eta} = 0.0801$ ($\sqrt{\bar{\eta}} = 0.283$, only $1.06\times 10^{-15}$ at $A_{\rm ceil}=3.76\times 10^{-15}$).
     - **After (LP-optimal discrete mixture, 5-bin, exact endpoint slope):**
       - $\varepsilon = 1\%$ in $h_c^2$ ($\pm 0.5\%$ in $h_c$): $\bar{\eta}_{\rm geom}^{\rm PL} = \mathbf{0.2736}$ (dual UB $0.2737$; $3.42\times$ higher in power; $\sqrt{\bar{\eta}} = 0.523 \Rightarrow 1.97\times 10^{-15}$ at $3.76\times 10^{-15}$).
       - $\varepsilon = 5\%$ in $h_c^2$ ($\pm 2.5\%$ in $h_c$): $\bar{\eta}_{\rm geom}^{\rm PL} = \mathbf{0.3285}$ (dual UB $0.3286$; $\sqrt{\bar{\eta}} = 0.573 \Rightarrow \mathbf{2.16\times 10^{-15}}$ at $3.76\times 10^{-15}$, **reaching and exceeding NG15's 5-bin geometric-mean $2.11\times 10^{-15}$, $r_{\rm geom} = 0.3149$**).
       - $\varepsilon = 10\%$ in $h_c^2$: $\bar{\eta}_{\rm geom}^{\rm PL} = \mathbf{0.3552}$ ($2.24\times 10^{-15}$).
     - **Peters (1964) eccentric LP frontier (5-bin, $\gamma=3.20$):** $\mathcal{R}_{\rm geom}^{\rm PL} = \mathbf{0.4953}$ ($2.65\times 10^{-15}$) at $\varepsilon = 1\%$ and $\mathbf{0.5885}$ ($2.88\times 10^{-15}$) at $\varepsilon = 5\%$.
     - **Conversely**, across 14 bins ($\gamma=3.20$: circular $\bar{\eta}_{\rm geom}^{\rm PL} \le 0.1836 \Rightarrow 1.61\times 10^{-15}$ at $\varepsilon=5\%$) or for causal FOPTs ($\beta=3$: 5-bin circular $\le 0.0758 \Rightarrow 1.03\times 10^{-15}$, Peters $\le 0.1389 \Rightarrow 1.40\times 10^{-15}$), the dual certificates strictly establish spectral separability above these thresholds.

---

## Citation Audit Corrections
All arXiv IDs in `## Sources` were queried against `http://export.arxiv.org/api/query` and opened locally:
- Fixed first author of `arXiv:2306.16219v1` from `Agazie et al.` to `A. Afzal et al.`.
- Fixed title of `arXiv:2312.06756v1` from *"Where are the supermassive black holes measured by PTAs?"* (PRD published title) to its exact arXiv title *"Where are NANOGrav's big black holes?"*.
- Updated `arXiv:2601.18859` to `v2 (26 Aug 2026)`, added `arXiv:2606.28554v1` (Agarwal et al. 2026, NG15 CNM) and `arXiv:2412.01153v1` (Miles et al. 2025, MPTA), added the Liepold & Ma (2026) Erratum (`10.3847/2041-8213/ae5f96`), and removed references not directly opened locally (`2306.16222`, `2306.16227`, `2309.00693`, Enoki & Nagashima 2007).
