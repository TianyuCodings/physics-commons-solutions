# Revision Summary for PC-004038 (Issue `#11765`)

This revision addresses both numbered reviewer requests on Physics Commons issue `#11765`, adds fine-grained verification grids and assertions to `verify.py`, and corrects bibliographic and secondary-threshold inaccuracies identified during direct primary-source auditing.

---

## Response to Reviewer Request 1

> *1. Please correct the statement that a `2` to `5 Myr` progenitor HII delay removes all black holes above `1000` solar masses: your own `R6a` run for `L15` (`2 Myr`, `p=0`) still has `4` such black holes, `8` doubled ones and a maximum mass of `17,553.9` solar masses, so as tested this holds for `L15_BHFB` at `2 Myr` but for `L15` only at `5 Myr` or more.*

### Exact Before / After Changes
- **Before (`#11765` `SOLUTION.md` lines 19 & 209):**
  - Line 19: *"Independently, a $2\text{--}5\,$Myr progenitor Pop III HII evacuation delay eliminates all $>10^3\,M_\odot$ BHs even at unthrottled $p=0$."*
  - Line 209: *"...omitted progenitor HII delay (2–5 Myr) drive the $10^4\,M_\odot$ tail."*
  - Table 1 omitted $M_{\max}$ columns, obscuring that `L15` `R6a` retained $M_{\max} = 17{,}553.9\,M_\odot$.
- **After (corrected in `## Result`, `## Derivation`, `## Verification`, Table 1, `## Comparison with known results`, and `verify.py` Part 1C-ii):**
  - Removed every instance of the blanket `2–5 Myr` claim and reported the exact asymmetric extinction thresholds across `L15_BHFB` vs. `L15` (at $p=0$, no BH photoionization):
    - **`L15_BHFB` (`N = 812`):** All BHs $\ge 10^3\,M_\odot$ are removed by **$t_{\rm delay} \ge 1.2\,{\rm Myr}$** (`1.1 Myr`: `1` BH at $1{,}535.0\,M_\odot$; `1.2 Myr`: `0` BHs $\ge 10^3\,M_\odot$, $M_{\max}=293.5\,M_\odot$). At **`R6a` (`2.0 Myr`)**: `0` BHs $\ge 10^3\,M_\odot$, `2` doubled, $M_{\max}=291.6\,M_\odot$, $\Delta M_{\rm tot}=445.3\,M_\odot$ (zero doubled by `3.5 Myr`; at `R6b` `5.0 Myr`: `0` doubled, `0` $\ge 10^3\,M_\odot$, $\Delta M_{\rm tot}=242.7\,M_\odot$).
    - **`L15` (`N = 1,453`):** At **`R6a` (`2.0 Myr, p=0`)**, **`4` BHs $\ge 10^3\,M_\odot$** still survive (`3` above $10^4\,M_\odot$: `BH 582687875` [$43.3 \to 17{,}553.9\,M_\odot$], `BH 617157526` [$81.2 \to 13{,}343.2\,M_\odot$], `BH 559567244` [$54.4 \to 10{,}370.3\,M_\odot$], plus `BH 281388095` [$108.0 \to 6{,}350.5\,M_\odot$]), together with **`8` doubled BHs** and **$M_{\max} = 17{,}553.9\,M_\odot$** ($\Delta M_{\rm tot} = 48{,}677.3\,M_\odot$), because those four BHs undergo late-onset runaways ($t_{2\times} = 2.78\text{--}6.06\,{\rm Myr}$). Eliminating all BHs $\ge 10^3\,M_\odot$ in `L15` requires **$t_{\rm delay} \ge 4.3\,{\rm Myr}$** on a fine grid (`4.0 Myr`: `2` BHs $\ge 10^3\,M_\odot$, $M_{\max}=13{,}382.5\,M_\odot$; `4.2 Myr`: `1` BH at $1{,}037.1\,M_\odot$; `4.3 Myr`: `0` BHs $\ge 10^3\,M_\odot$, `3` doubled, $M_{\max}=977.4\,M_\odot$) and **$t_{\rm delay} \ge 5\,{\rm Myr}$** on the tested `R6` ladder (`R6b` `5.0 Myr`: `0` BHs $\ge 10^3\,M_\odot$, `2` doubled, $M_{\max}=877.2\,M_\odot$, $\Delta M_{\rm tot}=1{,}162.3\,M_\odot$; zero doubled requires `7.0 Myr`, zero SE BHs requires `8.0 Myr`).
  - Added `M_max` to Table 1 and added Part 1C-ii to `verify.py` asserting all fine-grid counts (`L15_BHFB` at `1.1, 1.2, 2.0, 3.5 Myr`; `L15` at `2.0, 4.2, 4.3, 5.0, 7.0, 8.0 Myr`).

---

## Response to Reviewer Request 2

> *2. Please restate the near-zero super-Eddington fraction and the reconciliation with the Renaissance results as dependent on model choices: your own 30% shadowing runs give `9.11%` (`L15_BHFB`) and about `6%` (`L15`), and the ensemble gives `0.025%` at `f_warm=0.35` and zero at `0.01` or `0`, so the bound below `0.004%` reflects sampling error within one set of assumptions only (the absence of mass doubling in your Part 1 photoionisation runs can be reported separately).*

### Exact Before / After Changes
- **Before (`#11765` `SOLUTION.md` lines 19, 32, 211, 224):**
  - Line 19 grouped `30%` equatorial shadowing inside the "zero doubled BHs" sensitivity list without highlighting that `S5a`/`S5b` preserve percent-level $f_{\rm SE}$ (`9.11%` and `5.99–6.19%`).
  - Line 32 presented `C4`/`C5` (`f_SE = 0.000%`, `< 0.004%` at 95% C.L.) as a general reconciliation of Mehta+2026 with Kiyuna (2025/2026).
  - Line 211 claimed *"Our photoionization-corrected Mehta+2026 audit (`0.00%` in `L15_BHFB`, `0.00–0.07%` in `L15`) and calibrated 100k-seed ensemble (`C4`/`C5`: `<0.004%` at 95% C.L.) fully reconcile Mehta+2026's cold supersonic halos with Renaissance's near-zero light-seed growth!"*
- **After (reframed throughout `## Result`, `## Derivation`, `## Verification`, Tables 1, 3 & new Table 4, `## Comparison with known results`, and `verify.py` Parts 1C-iii, 3B & 3C):**
  - **Explicitly stated $f_{\rm SE}$ as strongly dependent on model choices**, displaying all branches side-by-side:
    - *Part 1 isotropic unshadowed moving-BH photoionization* (`R2a`/`R2b`/`R3`/`R5`): `0.00%` (`0/812`, `L15_BHFB`) and `0.00–0.07%` (`0–1/1,453`, `L15`).
    - *Part 1 softer/static/boosted isotropic variants* (`S1`, `S4`, `R2d`, `R2c1` Inayoshi+16 $n_{\rm H}M\ge 10^9$): `0.25–0.49%` (`L15_BHFB`) and `0.21–0.28%` (`L15`).
    - *Part 1 anisotropic 30% equatorial shadowing* (`S5a`/`S5b`): **`9.11%`** (`74/812`, `L15_BHFB`, both $p=0$ and $p=0.5$) and **`6.19%`** (`90/1,453`, $p=0$) / **`5.99%`** (`87/1,453`, $p=0.5$) (`L15`), supplemented by a full scan over $f_{\rm sh} \in [0.00, 1.00]$ (`verify.py` Part 1C-iii: $f_{\rm SE}$ rises smoothly from `3.20–4.13%` at $f_{\rm sh}=0.05$ to `7.50–10.10%` at $f_{\rm sh}=1.00$).
    - *Part 3 CRN 100,000-seed spherical-photoionization ensemble ($z=10$):* Added intermediate warm atomic-core fractions (`C3a` $f_{\rm warm}=0.20$: `0.011%`; `C3b` $f_{\rm warm}=0.10$: `0.006%`; `C3c` $f_{\rm warm}=0.05$: `0.001%`) bridging **`C3` (`f_warm=0.35`: `0.025%` `[0.017, 0.037]%`)** down to **`C4`–`C7` (`f_warm <= 0.01`: `0/100,000`, `0.000%` `[0.000, 0.004]%`)**, and explicitly stated that the **`< 0.004%` (`0.0038%`) 95% Wilson upper bound reflects finite-sample binomial error within that single assumption set only** (spherical unshadowed 3-condition photoionization with $f_{\rm warm} \le 0.01$), not an unconditional bound.
  - **Reported the absence of mass doubling in Part 1 photoionization runs separately:** Explicitly separated $f_{\times 2} = 0.00\%$ (`0/812` and `0/1,453`, verified by assertion across every Part 1 photoionization run `R2a`–`R5`, `S1`–`S5b` under fixed simulated gas histories, including `30%` shadowing at both $p=0$ and $p=0.5$; reappearing at $p=0$ only for $f_{\rm sh} \ge 0.50$ in `L15` or $f_{\rm sh} \ge 0.70$ in `L15_BHFB`, and remaining `0` for all $f_{\rm sh} \le 1$ when $p=0.5$).
  - **Restated the comparison with Smith et al. (2018) Renaissance as a model-choice-dependent mapping (Table 4 & `verify.py` Part 3C):** Directly verified from `arXiv:1804.06477` Table 1 & Sec. 3.2/4.2 that Renaissance contains **$15{,}230$** Pop III BHs (with **`1/15,230 = 0.0066%`**, 95% Wilson CI `[0.001%, 0.037%]`, exceeding Eddington, and `0%` mass doubling, max `+13%`) in simulations with live Pop III ionizing + SNe feedback, $\sim 1.2\,$pc ($z=15$) resolution, $\sim 4\,$Myr cadence, and *no* BH accretion feedback. Showed side-by-side which feedback/ISM choices map Mehta+2026 onto Renaissance-like low $f_{\rm SE}$ (`R2a`–`R5`, `C3`–`C5`, long HII delays) versus which yield $\sim 10^3\times$ higher $f_{\rm SE}$ (`S5a`/`S5b` 30% shadowing, `R0`/`R1`) while still matching Renaissance's absence of mass doubling.

---

## Additional Primary-Source Verification & Rigor Fixes

1. **Primary-source bibliographic corrections (all papers directly downloaded and verified from arXiv/Crossref/Figshare):**
   - **Mushano et al. (2024) (`2410.04378`):** Corrected wrong authors (`Mushano, Inayoshi & Haiman` $\to$ **Mushano, T., Ogawa, T., Ohsuga, K., Yajima, H., & Omukai, K.**, *PASJ* 76, 1260, DOI `10.1093/pasj/psae086`) and wrong title (*Impact of Ly$\alpha$ radiation force on super-Eddington accretion onto a massive black hole*).
   - **Mehta, Regan & Prole (2026) (`2601.14395`):** Corrected title (*The growth of light seed black holes in the early Universe*, *Nature Astronomy* 10, 583–592, DOI `10.1038/s41550-025-02767-5`).
   - **Kiyuna (2025/2026) (`2506.15781`):** Corrected title (*Super-Eddington growth ceiling: analytic constraints on the rapid growth of light-seed black holes in massive clumps*, *MNRAS* 545, staf1935, DOI `10.1093/mnras/staf1935`).
   - **Inayoshi, Haiman & Ostriker (2016) (`1511.02116`):** Corrected misattribution of $n_{\rm H}M_{\rm BH} \ge 5\times 10^9$ to Inayoshi+16 (whose actual $T_\infty=10^4\,$K criterion is $n_\infty M_{\rm BH} \gtrsim 10^9\,M_\odot\,{\rm cm}^{-3}$); now tested and reported **both** `R2c1` ($10^9$: `0.25%` / `0.21%`, `dbl=0`) and `R2c2` ($5\times 10^9$: `0.00%` / `0.07%`, `dbl=0`).
   - Corrected titles/venues for Toyouchi+2019 (`1811.01368`), Toyouchi+2021 (*ApJ* 907, 74, `2009.14673`), Hu+2022 (`2203.14994`), Shi+2024a (`2405.12164`), Sugimura & Ricotti (2020) (`2003.05625`), and added all previously unlisted inline classic references (Park & Ricotti 2011/2012/2013, Alvarez+2009, Cen 1992, Hollenbach & McKee 1979, Galli & Palla 1998, Bromm & Loeb 2003, Glover & Jappsen 2007, Tanaka & Haiman 2009, Wise+2012) to `## Sources`.
2. **Self-contained data audit corrections:**
   - Removed the unverified external HDF5 map temperature claim (`289–290 K`) and replaced it with directly verified embedded 10-kyr causal-hold medians for `BH 393972273` ($T_{\rm med}=181.6\,$K, $V_{\rm med}=7.99\,{\rm km\,s}^{-1}$) and `BH 376381866` ($T_{\rm med}=206.3\,$K, $V_{\rm med}=7.94\,{\rm km\,s}^{-1}$).
   - Corrected the `L15` `BH 361734982` note to accurately describe its inter-step downward mass resets across steps 80–89, and explicitly verified and asserted the max `R0` error across all 25 `L15` doubling BHs (`9.02e-9`).
   - Replaced overstated wording (`proves`, `fully reconcile`, loose `exact`) with precise, calibrated language throughout.
