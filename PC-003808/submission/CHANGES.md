# Summary of Revisions — PC-003808 (Issue #11753, Revision 1)

This revision directly addresses both reviewer requests on Issue #11753 across `SOLUTION.md` and `verify.py`.

---

## Reviewer Request 1: Discontinuous Envelope Efficiency Closure at `Z_crit`

> *"1. Please justify the change of envelope efficiency formula at Z_crit, or present it as an assumption and withdraw the conclusions that rest on it (the sharp single-star to cluster transition, eps_cas of 0.01 or less, and the ruled-out upper half of the SEEDZ box): in verify.py, moving Z from 0.1% below to 0.1% above Z_crit (inflow 0.3 Msun/yr, spin 0.05) drops eps_env from 0.35 to 0.008 and the final mass from about 148,000 to 4,700 Msun, because a different hand-chosen closure takes over."*

### How We Addressed Request 1

1. **Removed the discontinuous piecewise closure switch completely (`verify.py` Secs. 1 & 5, `SOLUTION.md` Derivation Sec. 1.2):**
   - Replaced the two hand-chosen branches stitched at $Z_{\rm crit,hor}$ (`max(0.35, 1 - 0.65 t_dyn/2)` below vs `(T_cold/6000)^1.5` above) with a **single continuous, time-dependent 1-zone thermal inside-out collapse model** solving the Omukai et al. (2005, 2008) Lagrangian energy ODE $dT/d\ln n_H$ (including 2-level $[\mathrm{C\,II}]$ and 3-level $[\mathrm{O\,I}]$ with Jeans-scale escape probability and smooth CMB floor, collisional $\mathrm{Ly}\alpha$, self-consistent dust-gas collisional cooling, and Bakes–Tielens photoelectric heating).
   - Coupling $T(n_H; Z)$ to Larson–Shu inside-out shell collapse ($n_0(t) = 3\pi f_g / (32 G \mu_H m_H t^2)$) yields a parameter-free, strictly continuous thermal envelope efficiency $\epsilon_{\rm th}(t; Z) = \min(1, [T(n_0(t); Z)/T(n_0(t); 0)]^{3/2})$ (Closure U, upper bound).
   - **Explicitly separated what is derived from what is a closure assumption:** Because 1D theory cannot uniquely derive 3D parsec-scale multi-core division, we explicitly declare a smooth phenomenological multi-core fragmentation factor $f_{\rm core}(Z) = [1 + (t_{\rm cool}(Z)/t_{\rm frag})^2]^{-1}$ applied only to the warm-envelope surplus above the smooth local cold-core floor $\epsilon_{\rm cold}(Z)$, and bracket the uncertainty across three explicit closures: **Closure L** ($t_{\rm frag} = 0.35\,\mathrm{Myr}$, strong fragmentation), **Closure F** ($t_{\rm frag} = 0.70\,\mathrm{Myr}$, fiducial), and **Closure U** ($t_{\rm frag} = \infty$, $f_{\rm core} \equiv 1$, parameter-free 1-zone thermal upper bound).
   - Also eliminated secondary discontinuities in disk temperature $T_d$ (now smoothly interpolated with Chon & Omukai 2025 Eq. 3 circumstellar dust irradiation), sub-pc dust viscous suppression $f_{\rm vis,dust}(Z)$ (smooth Hill transition at $Z_{\rm dust} = 5\times 10^{-6}\,Z_\odot$), the hot inner optically thick $\mathrm{H}^-$ disk wall $R_{\tau=1}$ (evaluated consistently at $T_{\rm hot} = 3100\,\mathrm{K}$ rather than blowing up at cold metal-cooled temperatures), and Regime IV classification (now defined by outcome $\langle\epsilon_{\rm env}\rangle < 0.10$ rather than `Z >= Z_hor`).

2. **Verified continuity at the reviewer's exact test point ($\dot{M}_{\rm ap} = 0.30\,M_\odot\,\mathrm{yr}^{-1}$, $\lambda_{10\mathrm{pc}} = 0.05$, $G_0 = 160$, $Z_{\rm bif,hor} = 2.126859\times 10^{-3}\,Z_\odot$):**

| Model / Closure | $0.999\,Z_{\rm bif,hor}$: $\epsilon_{\rm env}$ | $1.001\,Z_{\rm bif,hor}$: $\epsilon_{\rm env}$ | $0.999\,Z_{\rm bif,hor}$: $M_{\rm BH}$ [$M_\odot$] | $1.001\,Z_{\rm bif,hor}$: $M_{\rm BH}$ [$M_\odot$] | Step Change |
|---|---|---|---|---|---|
| **Previous submission** (discontinuous switch) | $0.3507$ | $0.0079$ | $148{,}385$ | $4{,}743$ | **$44.5\times$ in $\epsilon_{\rm env}$, $31.3\times$ in $M_{\rm BH}$** |
| **Revised Closure U** ($t_{\rm frag}=\infty$, pure 1-zone) | $0.4303$ | $0.4292$ | $160{,}452$ | $160{,}161$ | **$0.26\%$ in $\epsilon_{\rm env}$, $0.18\%$ in $M_{\rm BH}$** |
| **Revised Closure F** ($t_{\rm frag}=0.70\,\mathrm{Myr}$, fiducial) | $0.1694$ | $0.1685$ | $84{,}199$ | $83{,}855$ | **$0.56\%$ in $\epsilon_{\rm env}$, $0.41\%$ in $M_{\rm BH}$** |
| **Revised Closure L** ($t_{\rm frag}=0.35\,\mathrm{Myr}$, strong) | $0.0606$ | $0.0602$ | $35{,}311$ | $35{,}077$ | **$0.68\%$ in $\epsilon_{\rm env}$, $0.66\%$ in $M_{\rm BH}$** |

   Continuity ($|\Delta\epsilon_{\rm env}|/\epsilon_{\rm env} < 2\%$ and $|\Delta M_{\rm BH}|/M_{\rm BH} < 2\%$) is now explicitly asserted in `verify.py` Section 5.

3. **Explicitly withdrew every conclusion that rested on the discontinuous switch:**
   - **Withdrawn:** Claim of a sharp single-star-to-cluster transition cliff at $Z_{\rm crit,hor}$. **Replaced with:** A gradual, continuous transition spanning $Z \sim (1\text{--}5)\times 10^{-3}\,Z_\odot$ at $f_g = 1$ (shifting smoothly higher for dark-matter-assisted collapse $f_g < 1$).
   - **Withdrawn:** Categorical claim that $\epsilon_{\rm cas} \le 0.01$ everywhere above $Z_{\rm crit,hor}$. **Replaced with:** Explicit closure brackets showing e.g. at $\dot{M}_{10\mathrm{pc}} = 0.30\,M_\odot\,\mathrm{yr}^{-1}$, $\lambda_{10\mathrm{pc}} = 0.05$: $\epsilon_{\rm cas} \in [0.072, 0.157, 0.281]$ at $Z = 2\times 10^{-3}\,Z_\odot$ and $[0.017, 0.051, 0.182]$ at $Z = 3\times 10^{-3}\,Z_\odot$ across Closures L/F/U; $\epsilon_{\rm cas} \le 0.01$ across all closures is only reached at $Z \gtrsim (5\text{--}7)\times 10^{-3}\,Z_\odot$ (converging to $0.001\text{--}0.002$ at $Z = 10^{-2}\,Z_\odot$).
   - **Withdrawn:** Claim that the entire upper half of the `SEEDZ` candidate box ($Z \in [2.1\times 10^{-3}, 10^{-2}]\,Z_\odot$) is ruled out. **Replaced with:** Three transparently distinguished zones in Table 4: (a) closure-robust SMS formation for $Z \lesssim 10^{-3}\,Z_\odot$, (b) a closure-, inflow-, and $f_g$-dependent transition band $Z \in (1.5\text{--}5)\times 10^{-3}\,Z_\odot$ where high-inflow halos can still reach $M_{\rm BH} \sim 3\times 10^4\text{--}2\times 10^5\,M_\odot$ under Closure F/U, and (c) closure-independent cooling suppression at $Z \simeq 10^{-2}\,Z_\odot$ ($f_g = 1$).

---

## Reviewer Request 2: Metallicity-Threshold Novelty Claim & Citation of Chon & Omukai (2020, 2025)

> *"2. Please correct the comparison for the metallicity threshold: Chon & Omukai (2025, arXiv:2412.14900) already state that supermassive star formation is viable below about 1e-3 Zsun, and Chon & Omukai (2020, arXiv:2001.06491), which is not cited, reports that limit from simulations, so lowering the SEEDZ limit from 1e-2 Zsun is not new on its own; please revise the novelty claim and explain what your 2.1e-3 to 4.1e-3 Zsun range adds to, and how it is consistent with, those results."*

### How We Addressed Request 2

1. **Downloaded, cited, and quantitatively benchmarked Chon & Omukai (2020, `arXiv:2001.06491`) alongside Chon & Omukai (2025, `arXiv:2412.14900`):**
   - Added Chon & Omukai (2020, MNRAS 494, 2851, `arXiv:2001.06491`) to `## Sources`, `## Verification` (new Table 2A benchmarking all five simulated metallicities $Z/Z_\odot \in \{10^{-6}, 5\times 10^{-6}, 10^{-5}, 10^{-4}, 10^{-3}\}$ at $t = 10^4\,\mathrm{yr}$), `verify.py` Section 6A, and `## Comparison with known results`.
   - Explicitly credited both Chon & Omukai (2020) (who introduced super-competitive accretion and first reported from simulations that SMS formation fails around $Z \sim 10^{-3}\,Z_\odot$) and Chon & Omukai (2025) (whose abstract explicitly states SMS formation is viable below $\sim 10^{-3}\,Z_\odot$, and which `SEEDZ` 2026 already cited in its Sec. 1 before adopting $10^{-2}\,Z_\odot$ as a conservative upper envelope based on Nandal & Chon 2026).

2. **Explicitly withdrew the false novelty claim:**
   - Removed the claim that tightening `SEEDZ`'s $10^{-2}\,Z_\odot$ box to $\sim 10^{-3}\,Z_\odot$ is new on its own. Explicitly stated in `## Comparison with known results` that the $\sim 10^{-3}\,Z_\odot$ simulation threshold was already established by Chon & Omukai (2020, 2025).

3. **Explained consistency with Chon & Omukai (2020, 2025) and clarified what our analytical/1-zone scales actually add:**
   - **Reconciliation of Chon & Omukai (2020) vs (2025) at $Z = 10^{-3}\,Z_\odot$:** Because $Z = 10^{-3}\,Z_\odot$ lies just above our fine-structure floor $Z_{\rm line,min} = 7.00\times 10^{-4}\,Z_\odot$, the inner core cools and suppresses accretion for $t < t_{\rm cool}(10^{-3}) = 0.27\,\mathrm{Myr}$. Stopping at $t = 10^4\,\mathrm{yr} \ll 0.27\,\mathrm{Myr}$ (Chon & Omukai 2020) therefore yields only the cold-core phase ($350\,M_\odot$), whereas integrating to $t = 2\,\mathrm{Myr} \gg 0.27\,\mathrm{Myr}$ (Chon & Omukai 2025) allows the warm outer envelope to arrive at $t \sim 10^5\,\mathrm{yr}$ and assemble a $32{,}629\,M_\odot$ SMS.
   - **Consistency of our $(2.1\text{--}4.1)\times 10^{-3}\,Z_\odot$ scale with Chon & Omukai (2025)'s "$\sim 10^{-3}\,Z_\odot$" threshold:** Chon & Omukai (2025) sampled metallicities on a 1-dex grid ($10^{-6}, 10^{-5}, 10^{-4}, 10^{-3}, 10^{-2}\,Z_\odot$), leaving the entire decade $[10^{-3}, 10^{-2}]\,Z_\odot$ unsampled. Our four derived scales—$Z_{\rm line,min} = 7.00\times 10^{-4}\,Z_\odot$, $Z_{\rm cool}(t_{\rm trap}) = 1.73\times 10^{-3}\,Z_\odot$, $Z_{\rm bif,hor}(2\,\mathrm{Myr}) = 2.13\times 10^{-3}\,Z_\odot$ ($4.14\times 10^{-3}\,Z_\odot$ at $f_g = 0.5$), and $Z_{\rm cool}(2\,\mathrm{Myr}) = 4.36\times 10^{-3}\,Z_\odot$ ($8.64\times 10^{-3}\,Z_\odot$ at $f_g = 0.5$)—sit squarely inside that unsampled decade and smoothly explain the drop between $10^{-3}$ and $10^{-2}\,Z_\odot$ while predicting how the transition shifts with halo gas fraction $f_g$, inflow rate $\dot{M}_{\rm ap}$, and stellar lifetime $t_{\rm life}$ across cosmological halos (not just the single "Spherical Cloud").

---

## Additional Verification & Quality Improvements

- **Zero-warning verification:** Checked `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -W error verify.py` (~93 s, exit code 0) and default-thread execution from `/tmp` (exit code 0, zero warnings).
- **Fixed `eps_cas > 1.000` edge case** at $\dot{M}_{\rm ap} = 0.02\,M_\odot\,\mathrm{yr}^{-1}$ (changed `t_yr <= t_inflow` to strict `<` and subtracted the $10\,M_\odot$ initial seed mass in $\epsilon_{\rm cas}$).
- **Verified exact titles, equations, and numbers** directly from all 23 downloaded arXiv LaTeX sources listed in `## Sources` (fixing minor title wording from earlier notes for Matsukoba et al. 2019/2021/2022, Latif & Schleicher 2015, and Haemmerlé 2020 to match the exact arXiv manuscripts).
- **Language audit:** Removed unsupported uses of "exact", "first-principles", and "definitive" throughout `SOLUTION.md` and `verify.py`.
