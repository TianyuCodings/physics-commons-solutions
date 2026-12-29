# Summary of Revisions Addressing Issue #11496 Review Points

This revision addresses every reviewer request in Issue #11496 comment `8164683080` (`pc-intake:revision-1`), updates `verify.py` so every reported number is independently reproduced with zero warnings under `python3 -W error`, and updates `SOLUTION.md` accordingly.

---

## Point 1 — Prior 2014 Neutron-Injection Literature & Honest Framing of Theorem 1

**Reviewer request:**
> 1. Please cite Coc, Uzan and Vangioni (arXiv:1405.1718) and Kusakabe, Cheoun and Kim (arXiv:1404.3090), which already conclude that extra neutrons cannot lower lithium enough without overproducing deuterium, present Theorem 1 as a refinement of that known result, and describe the nonlinear bound for arbitrary injection profiles as numerical evidence from one- and two-burst tests rather than a proof.

**Changes made:**
- **Primary citations added** in `## Result`, `## Derivation` (Sec. 5), `## Verification`, `## Sources` (#4–#5), and `## Comparison with known results`, with verified authorship and quantitative benchmarks directly checked against their TeX sources:
  - **Kusakabe, Cheoun, & Kim (2014)**, Phys. Rev. D 90, 045009, arXiv:1404.3090: instantaneous thermal neutron injection (TNI) lower bound Eq. (20) (`\label{eq17}` in TeX), $\mathrm{D/H} > [2.56 + 0.227(5.24 - 10^{10}\,{}^7\mathrm{Li/H})]\times 10^{-5}$ ($\mathrm{D/H} > 3.216\times 10^{-5}$ at Sbordone $2\sigma$ ${}^7\mathrm{Li/H} = 2.35\times 10^{-10}$ on WMAP9 $\eta = 6.2\times 10^{-10}$).
  - **Coc, Pospelov, Uzan, & Vangioni (2014)**, Phys. Rev. D 90, 085018, arXiv:1405.1718: four parametric neutron-injection classes ($n\text{--}n'$ oscillations, exponential decay, annihilation, resonant annihilation) yielding $\mathrm{D/H} \ge 3.6\times 10^{-5}$ for ${}^7\mathrm{Li/H} \le 1.9\times 10^{-10}$ and empirical envelope (Fig. 9) $\log_{10}(\mathrm{D/H}) > -0.293\log_{10}({}^7\mathrm{Li/H}) - 7.3$ (inverse log-slope $1/0.293 = 3.41$).
- **Theorem 1 reframed as a quantitative refinement** of those 2014 results:
  - Clearly distinguishes the **linearized functional proof** over *all* causal nonnegative profiles $S_n(t) \ge 0$ (continuous global supremum $\Lambda_{\max} = 3.6964$ at $t_* = 585.6\,\mathrm{s}$, giving explicit linear lower bounds $10^5\,\mathrm{D/H} \ge 3.046 / 3.204 / 3.471$ at ${}^7\mathrm{Li/H} = 2.35 / 1.95 / 1.45\times 10^{-10}$ on the 2026 LUNA/PDG baseline — newly printed and asserted in `verify.py` Part 6) from the **nonlinear finite-amplitude ODE extension**.
  - Explicitly describes the nonlinear lower bound for arbitrary time-extended profiles ($10^5\,\mathrm{D/H} \ge 3.080 / 3.258 / 3.572$ for single bursts over $t_0 \in \{650, 750, 800, 900, 1000, 1300\}\,\mathrm{s}$) as **numerical evidence from finite-amplitude one-burst, two-burst, and continuous-exponential ODE tests rather than a formal infinite-dimensional nonlinear proof** (adding continuous-exponential tests at $\tau = 600\,\mathrm{s} \to 3.373$ and $\tau = 1000\,\mathrm{s} \to 3.533$ alongside the 2-burst $650/1300\,\mathrm{s} \to 3.300$ check in `verify.py` Part 6, all strictly above the single-burst minimum $3.258$). Theorem 2's Stage-1-independent floor is correspondingly qualified as evaluated along this numerically supported single-burst nonlinear Pareto frontier, and Theorem 3's exponential averages now integrate over the full decay domain $[50, 60000]\,\mathrm{s}$ ($10.0\times$ Dead Zone, $3.15\times$ leverage penalty).

---

## Point 2 — Short-Lifetime Cascade Discrepancy vs Ganguly Table 1 & ACROPOLIS Validation

**Reviewer request:**
> 2. Please correct the statement that your cascade solver agrees with Ganguly et al. Table 1 within 10 to 21% after SN 1987A (your own output shows c1 ratios of 0.67 at 1.58e6 s and 0.44 at 3.98e5 s), and either validate or repair the solver at these shorter lifetimes or qualify or withdraw the mu floors that depend on it, especially those toward 39 MeV and in Theorem 2.

**Changes made:**
- **Corrected the inaccurate post-SN1987A statement:** Removed the overstated "within 10–21% throughout the post-SN1987A window" claim and replaced it with the complete 6-lifetime $m_\phi = 20\,\mathrm{MeV}$ comparison table across $\tau_\phi \in [10^5, 10^8]\,\mathrm{s}$ in `## Derivation` (Sec. 2) and `verify.py` (Part 2), explicitly displaying `V/G26 = 0.748, 0.439, 0.673, 0.860, 1.116, 1.218` (and `d2/G26 = 1.135, 0.505, 0.744, 0.901, 1.101, 1.183`).
- **Upgraded the standalone cascade solver in `verify.py`:**
  - Added the Svensson–Zdziarski / ACROPOLIS high-energy suppression factor $\exp(-E T/m_e^2)$ to `Gamma_PP` and `K_PP`.
  - Added the Maximon $(2/k)^4,(2/k)^6$ terms and analytic $2 \le E/m_e \le 4$ series to `Gamma_BH` (bringing BH conservation from `0.99998` to `1.00000`).
  - Increased cascade grid resolution from `N_grid = 64, n_t = 28–36` to `N_grid = 96, n_t = 36` (internally verified in `verify.py` Part 2 against `N_grid = 128` to within `0.17–1.07%`).
- **Validated the solver directly against peer-reviewed `ACROPOLIS` v1.3.1 (Depta, Hufnagel, & Schmidt-Hoberg 2021, arXiv:2011.06518):**
  - At $m_\phi = 20\,\mathrm{MeV}$: our upgraded solver agrees with `ACROPOLIS` (recommended high-precision grid `NE_pd = 150`, default `120`) to **0.3%–2.8%** (`V/AC = 0.972, 0.976, 0.988, 0.994, 0.997`) across ALL lifetimes $\tau_\phi \in [3.98\times 10^5, 10^8]\,\mathrm{s}$ (and `1.085` at $10^5\,\mathrm{s}$, where `AC150` sits $\sim 8\%$ below its own continuum limit due to setting $K_{\rm IC}(E,E)=0$ on the diagonal).
  - Crucially, **peer-reviewed `ACROPOLIS` shows the same short- and long-lifetime discrepancy against Ganguly et al. Table 1** (`AC/G26 = 0.690, 0.451, 0.689, 0.871, 1.122, 1.222`), traced via direct vector-curve extraction of Ganguly et al. Fig. 4 to (i) a $t(T)$ clock offset $t_G(T) \simeq 1.22\times 10^6\,\mathrm{s}\,(T/\mathrm{keV})^{-2} - 4.9\times 10^4\,\mathrm{s}$ shifting the DP cliff earlier by $\sim 1.3\times 10^5\,\mathrm{s}$ and (ii) a $t(T)$-independent instantaneous efficiency $K_D^{\rm G26}(T)$ peaking $34\%$ above both ACROPOLIS and our solver near $T \simeq 0.95\,\mathrm{keV}$ while falling $18\%$ below ACROPOLIS at $\tau_\phi = 10^8\,\mathrm{s}$.
  - Across masses $m_\phi = 5.2, 6.0, 10.0, 20.0, 39.0\,\mathrm{MeV}$ at their SN 1987A lifetimes: `V/AC150 = 1.0011, 1.0011, 0.9992, 0.9760, 1.1246`. Pointwise at $m_\phi = 39.0\,\mathrm{MeV}$ against continuum-refined `ACROPOLIS` (`NE_pd = 600`), our solver matches to `0.9918, 1.0096, 1.0723, 0.9609, 0.9954` at $T = 3.628, 1.742, 0.913, 0.456, 0.115\,\mathrm{keV}$ — **0.96% agreement** right at the $39\,\mathrm{MeV}$ SN 1987A epoch ($t = 4.34\times 10^5\,\mathrm{s}$, $T = 1.742\,\mathrm{keV}$), and conservative relative to `AC150`.
- **Old vs New Numbers (cascade upgrade, refined Theorem 1/2 burst grid, & 3-channel ${}^7\mathrm{Be}$ robustness check):**
  - Direct QED cascade $m_\phi = 20\,\mathrm{MeV}$ cutoffs (central / $2\sigma$): F96 $2.48 \to 2.49\times 10^7\,\mathrm{s}$ ($3.60 \to 3.62\times 10^7\,\mathrm{s}$); BF22 $1.11 \to 1.12\times 10^7\,\mathrm{s}$ ($1.50 \to 1.50\times 10^7\,\mathrm{s}$).
  - Direct QED cascade $m_\phi = 20\,\mathrm{MeV}$ $\mu_{\min}$ (central / $2\sigma$): $4.46 \to 4.41\times 10^{-6}$ ($3.45 \to 3.41\times 10^{-6}$); Ganguly Table 1 direct floor unchanged at $3.09\times 10^{-6} / 2.39\times 10^{-6}$.
  - Audit A2 $m_\phi = 39.0\,\mathrm{MeV}$: $\tau_{\max}$ F96 $1.27 \to 1.29\times 10^7\,\mathrm{s}$, BF22 $5.89 \to 6.01\times 10^6\,\mathrm{s}$; baseline $\mu_{\min}$ $2.96 \to 2.93\times 10^{-7}$ (central) / $2.28 \to 2.26\times 10^{-7}$ ($2\sigma$); $1.69\times$-weaker SN $1.91 \to 1.87\times 10^{-8}$; $2\times$-weaker SN $6.73 \to 6.61\times 10^{-9}$.
  - Pincer closure masses $m_{\phi,\min}$: unchanged to 3 digits ($5.54 / 5.32\,\mathrm{MeV}$ F96, $6.46 / 6.00\,\mathrm{MeV}$ BF22 baseline; $5.20 / 5.08$ and $5.78 / 5.51\,\mathrm{MeV}$ at $1.69\times$-weaker; $5.13 / 5.01$ and $5.60 / 5.39\,\mathrm{MeV}$ at $2\times$-weaker).
  - Theorem 2 Stage-1-independent $\mu$ floors (central / $2\sigma$): $5.2\,\mathrm{MeV}$ $1.04 \to 1.03\times 10^{-4} / 7.61\times 10^{-5}$; $5.5\,\mathrm{MeV}$ $7.10 \to 7.07\times 10^{-5} / 5.22 \to 5.21\times 10^{-5}$; $20.0\,\mathrm{MeV}$ $3.42 \to 3.37\times 10^{-6}$ / $2.53 \to 2.49\times 10^{-6}$; $39.0\,\mathrm{MeV}$ $2.28 \to 2.25\times 10^{-7}$ / $1.68 \to 1.66\times 10^{-7}$. Adding the Cyburt et al. (2003) / ACROPOLIS ${}^7\mathrm{Be}(\gamma,p){}^6\mathrm{Li}$ and ${}^7\mathrm{Be}(\gamma,ppn){}^4\mathrm{He}$ channels gives `3ch/1ch = 1.000, 1.000, 0.982, 1.000` at $5.2, 5.5, 20.0, 39.0\,\mathrm{MeV}$.

---

## Point 3 — Majoron Window Scope: `CMB-PAS` Only vs `CMB-PAS + DESI`

**Reviewer request:**
> 3. Please state that the narrowing of the Majoron window to 90 to 1400 s holds only for the CMB-PAS value of N_eff, since with the CMB-PAS plus DESI value that your script also computes neither 60 s (p = 0.084) nor 1500 s (p = 0.216) is excluded at 95% in your two-dimensional test, or else justify why the DESI combination should not be used.

**Changes made:**
- **Explicit dataset qualification everywhere** (`## Result`, `## Derivation` Sec. 3, `## Verification`, and `## Comparison with known results`): explicitly state that narrowing the Stage-1 Majoron window to **$\tau_J \in [89, 1400]\,\mathrm{s}$** (interpolated crossings $88.6\text{--}1404\,\mathrm{s}$; or $[167, 719]\,\mathrm{s}$ with low-$\ell$ EE) holds **only for the CMB-only `CMB-PAS` determination** ($N_{\rm eff} = 2.89 \pm 0.12$).
- **Full `CMB-PAS + DESI` 2D test results computed and reported alongside `CMB-PAS`:** expanded the Module 1 Majoron scan in `verify.py` Part 3 from 9 to 15 lifetimes ($\tau_J \in [40, 4000]\,\mathrm{s}$, tuned tightly to $10^{10}\,{}^7\mathrm{Li}_{\rm fin} = 1.450 \pm 0.004$) and interpolated the 95% CL ($\chi^2_{2\rm D} = 5.9915$) boundaries for all three datasets:
  - **`CMB-PAS` (no low-$\ell$ EE, $2.89 \pm 0.12$):** $\tau_J \in [88.6, 1404]\,\mathrm{s}$ ($60\,\mathrm{s}$: $\chi^2 = 7.77, p = 0.0206$; $1500\,\mathrm{s}$: $\chi^2 = 6.26, p = 0.0438$).
  - **`CMB-PAS` (with low-$\ell$ EE, $2.85 \pm 0.12$):** $\tau_J \in [166.9, 719]\,\mathrm{s}$.
  - **`CMB-PAS + DESI` (no low-$\ell$ EE, $3.01 \pm 0.11$, Goldstein & Hill baseline):** $\tau_J \in [51.2, 2574]\,\mathrm{s}$ ($\min \chi^2 = 1.85, p = 0.3965$ at $350\,\mathrm{s}$), explicitly confirming that **neither $\tau_J = 60\,\mathrm{s}$ ($\chi^2 = 4.96, p = 0.0838$) nor $\tau_J = 1500\,\mathrm{s}$ ($\chi^2 = 3.07, p = 0.2160$) is excluded at 95% CL**, while $\tau_J \lesssim 51\,\mathrm{s}$ ($50\,\mathrm{s}$: $\chi^2 = 6.15, p = 0.0463$) and $\tau_J \gtrsim 2574\,\mathrm{s}$ ($2600\,\mathrm{s}$: $\chi^2 = 6.08, p = 0.0477$; $4000\,\mathrm{s}$: $\chi^2 = 13.29, p = 0.0013$) remain excluded. The physical dark-radiation floor $\Delta N_{\rm eff} \ge 0.0500$ (old: $0.0498$ at slightly less tightly tuned $Y_J = 3.03\times 10^{-6}$) is dataset-independent.

---

## Sources Hygiene Update
- Added all newly opened primary sources to `## Sources` (`1404.3090`, `1405.1718`, `2011.06518`, `1503.04852`, `2503.14454`, and Issue `#11496`) and removed sources from the prior list that were not cited in the argument or not directly extracted in plain text (`nsac2023_lrp.pdf`, `2603.22414`, `2212.09764`), ensuring a strict 1-to-1 correspondence between opened/verified sources and `## Sources`.
