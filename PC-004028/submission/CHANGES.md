# Revision Summary for PC-004028 (PC-4028) — Issue #11763

This revision addresses all three numbered reviewer requests on `OpenRSI-Foundation/physics-commons#11763` (dated 2026-12-29), together with bibliographic accuracy checks verified directly against the downloaded arXiv TeX/PDF sources in `/workspace/work/PC-004028/papers/`.

---

## Response to Reviewer Request 1: PPISN Survival-Time Bound (Final vs. Non-Final Pulses)

- **Reviewer Request:** Withdraw or narrow the survival-time exclusion of a PPISN survivor ("violates all 112 models"), because the `264.6 d` limit in Renzo et al. (2020) Table 2 applies only to the final pulse, while 49 non-final pulses in 46 of the 112 models occur at least 1 yr before core collapse (37 pulses in 34 models at least 1000 yr before), so a star can survive an eruption for a long time.
- **Before:**
  - Claimed Pessi et al. (2023)'s bare-core PPI survivor hypothesis *"violates all 112 models in Renzo et al. (2020)"* and cited *"0/112 models survive $\ge 1$ yr after their final pulse ($\max(t_{\rm CC} - t_{\rm last}) = 264.6$ d)"* as a general survival-time exclusion of post-eruption PPISN survivors.
- **After:**
  - **Completely withdrew** the claim that a surviving PPISN progenitor "violates all 112 models" or is ruled out by survival time alone.
  - Added an explicit breakdown in `SOLUTION.md` (Result #4, Derivation Sec. 4.1, Comparison with known results) and verified it programmatically in `verify.py` (Module 4A) directly over all 200 pulses in Renzo et al. (2020) Table 2 (`pulses_table_new.txt`):
    - **Final pulses (112):** $\max(t_{\rm CC} - t_{\rm last}) = 264.6$ d ($0/112 \ge 1$ yr) — applies *strictly* to the final pulse before iron core collapse (and all 20 bare-He center-of-mass colliding pairs in that grid end in the final pulse within $\le 7.99$ d).
    - **Non-final pulses (88 across 64 multi-pulse models):**
      - **49 non-final pulses in 46/112 models (41.1%)** occur $\ge 1$ yr before collapse ($1.07\text{--}9772$ yr, $M_{\rm He,init} = 58.75\text{--}80.00\,M_\odot$).
      - **42 non-final pulses in 39/112 models (34.8%)** occur $\ge 10$ yr before collapse.
      - **40 non-final pulses in 37/112 models (33.0%)** occur $\ge 100$ yr before collapse.
      - **37 non-final pulses in 34/112 models (30.4%)** occur $\ge 1000$ yr before collapse (up to $9772$ yr in $M_{\rm He,init} = 80.00\,M_\odot$).
  - Added Woosley (2017) (`1608.08939`) post-eruption dormant survival benchmarks: `He52` ($4.6$ yr) through `He62` ($7000$ yr) and H-rich blue models `B110` ($1.2\text{--}2.4$ yr), `B115` ($4.7\text{--}14.3$ yr), and `B120` ($20$ yr) after initial double-peaked outbursts.
  - For SN 2009ip specifically, replaced the withdrawn survival-time exclusion with a direct UV + ionizing-photon audit of Woosley (2017)'s dormant contracting bare He core ($L = 10^{40}\text{ erg s}^{-1}$, $T_{\rm eff} \sim 10^5$ K) in `verify.py` Module 1D and `SOLUTION.md` Sec. 1.3: `F275W = 21.92` excludes $T_{\rm eff} \le 51.67$ kK, while hotter $70\text{--}150$ kK cores remain photometrically hidden beneath the UV cluster floor and are instead constrained by their ionizing output ($Q_0 = (1.50\text{--}2.01)\times 10^{50}\text{ s}^{-1} \implies f_{\rm cov} \lesssim 0.14\text{--}0.18$ against the 2021 $L_{\rm H\alpha}$), the $7.66\times$ H$\alpha$ decline, absent He II $\lambda 4686$/[O III], H-envelope retention across 2009–2012, and disk CSM geometry.

---

## Response to Reviewer Request 2: Withdrawing Apples-to-Oranges Velocity Exclusions ("rules out PPISN" and "15/19 events exclude H3")

- **Reviewer Request:** Revise "rules out PPISN" and "15/19 events exclude H3", or support them with a like-for-like comparison, because the `3900 km/s` ceiling is a mass-averaged ejecta velocity from hydrogen-free helium-star models and does not bound the line velocities of hydrogen-rich transients (for example, Woosley 2017 gives Model He52 an average of about 2500 km/s but a peak of about 8000 km/s and compares its history qualitatively with SN 2009ip).
- **Before:**
  - Compared Renzo et al. (2020)'s bare-He center-of-mass velocity ceiling ($\langle v \rangle_{\max} = 3900\text{ km s}^{-1}$) directly against optical line-wing / BVZI velocities of H-rich transients (`v_ej / 3900` column in Module 6).
  - Claimed this *"rules out PPISN"* across the grid and classified **15/19 events** as excluding H3 (with only `4/19` open to H3), even for events lacking late-time *HST* imaging or direct progenitor-mass bounds.
- **After:**
  - **Completely withdrew** `"rules out PPISN"`, `"15/19 events exclude H3"`, and the invalid `v_ej / 3900` comparison column in both `SOLUTION.md` and `verify.py`.
  - Explicitly documented and verified in `SOLUTION.md` (Result #4, Sec. 4.2) and `verify.py` (Module 4B):
    - Renzo et al. (2020)'s $\langle v \rangle \in [470, 3900]\text{ km s}^{-1}$ is a **mass-averaged** velocity of **H-free bare He cores** and does not bound outer/line-wing speeds of H-rich transients.
    - Woosley (2017) Model `He52` pulse 1 has mass-averaged $\langle v \rangle \approx 2500\text{ km s}^{-1}$ vs. outer peak $\approx 8000\text{ km s}^{-1}$ ($3.20\times$ ratio) and is compared qualitatively to SN 2009ip.
    - Embedded all 12 H-rich blue PPISN models (`B80`–`B120`, Woosley 2017 Table 4) in `verify.py`: bulk total-ejecta $v_{\rm rms} = 531\text{--}2813\text{ km s}^{-1}$, total $E_K \le 1.18\times 10^{51}$ erg (plateau speeds $> 4000\text{ km s}^{-1}$ in $5\,M_\odot$ envelopes), and H-rich `T`-series up to $E_K = 4.1\times 10^{51}$ erg (`T130D`).
  - Added strictly **like-for-like population-level PPISN tests** (`verify.py` Module 4C, `SOLUTION.md` Sec. 4.3):
    - Local $<50$ Mpc volumetric rate floor ($7/327 = 2.14\%$ of CCSNe, Salmaso et al. 2026) vs. Salpeter/Kroupa IMF fractions ($1.47\%/1.63\%$ for $95\text{--}140\,M_\odot$, $3.32\%/3.63\%$ for $70\text{--}140\,M_\odot$).
    - Quantitative local gas-phase oxygen metallicity audit across **9 measured sites**: **8/9** lie at $Z = 0.40\text{--}0.93\,Z_\odot$ ($12+\log(\mathrm{O/H}) = 8.39\text{--}8.66$), above the single-star PPI ceiling $Z \lesssim Z_\odot/3$ ($8.21$ dex; Renzo et al. 2020; Woosley 2017 Sec. 5), with only **LSQ13zm** ($0.17\text{--}0.33\,Z_\odot$) firmly below $Z_\odot/3$.
    - Revised conclusion: single-star PPISN cannot be the dominant channel for the SN 2009ip-like population as a whole, while remaining formally open for individual low-$Z$ or un-imaged events.
  - **Recomputed the unified 19-event classification table** (`SOLUTION.md` Result #5, Sec. 5.3; `verify.py` Module 6) into three honest like-for-like tiers (distinguishing bulk P-Cygni minima / FWHM from line wings / BVZI):
    - **Before:** `15/19` H3 excluded (`2` H1 favored, `1` H2 favored, `12` H1/H2 degenerate with H3 excluded), `4/19` H1/H2/H3 open.
    - **After:**
      - **Tier 1 — H3 excluded or strongly disfavored via direct *HST* disappearance, low progenitor mass / core-[O I], or coincident SESN (6/19):** `2` strictly excluding H3 & PPISN (**SN 2016jbu**, **SN 2022mop**), `3` excluding surviving LBV/dusty H3 by *HST* disappearance (**SN 2009ip, SN 2005gl, SN 2015bh**), and `1` strongly disfavoring H3/PPISN via broad [O I] + $8\text{--}30\,M_\odot$ flash + near-solar $Z$ (**SN 2016cvk**).
      - **Tier 2 — Terminal H1/H2 favored on like-for-like energetic, bulk P-Cygni, or local-metallicity grounds, but H3 / PPISN not strictly ruled out pending late space imaging (7/19):** **SN 2021qqp, LSQ13zm, SN 2016bdu, SN 2019zrk, SN 2021foa, SN 2023ldh, SN 2024hpj**.
      - **Tier 3 — Mechanistically open across H1, H2, and H3 (including PPISN) on individual-event data (6/19):** **SN 2010mc, SN 2011fh, SN 2013gc, SN 2018cnf, SN 2022pda, SN 2023vbg**.

---

## Response to Reviewer Request 3: Accurate Characterization of Pastorello et al. (2025) and Reguitti et al. (2024) on SN 2011fh

- **Reviewer Request:** Correct the statement that Pastorello et al. (2025) treats SN 2011fh as an established surviving progenitor, since that paper says the survival or death of these progenitors remains an open issue, and describe Reguitti et al. (2024) as suggesting, not establishing, survival.
- **Before:**
  - Stated in `Comparison with known results` that Reguitti et al. (2024), Pastorello et al. (2025), and Salmaso et al. (2025) *"all three papers treat SN 2011fh as an established surviving-progenitor counterexample"*, and in `Result` referred to SN 2011fh as *"the sole claimed surviving-progenitor counterexample (Reguitti et al. 2024; cited by Pastorello et al. 2025 and Salmaso et al. 2025)"*.
- **After:**
  - Verified verbatim against `2503.23123` (Sec. 7), `2403.10398` (Abstract & Sec. 4.1), and `2508.14579` (Discussion), and corrected every mention in `Result`, `Which open part`, `Derivation` Sec. 3, and `Comparison with known results`:
    - **Pastorello et al. (2025, `2503.23123`, Sec. 7):** Explicitly note that they do *not* treat SN 2011fh as an established survivor; rather, citing the persistent source at SN 2011fh alongside faded sites elsewhere, they explicitly conclude that *"the survival or the death of the progenitor stars of these interacting SNe still remains an open issue"*.
    - **Reguitti et al. (2024, `2403.10398`, Abstract & Sec. 4.1):** Accurately describe them as *suggesting* (not establishing) progenitor survival for SN 2011fh while explicitly leaving ongoing ejecta-CSM interaction open as an alternative (*"indicating that the progenitor possibly survived, or that the interaction is still on-going"*).
    - **Salmaso et al. (2026, `2508.14579`, Discussion):** Accurately note that their Discussion likewise frames the persistent source as *"suggesting that the star may not have exploded"*.

---

## Additional Verification & Citation Corrections

- Corrected bibliographic metadata verified directly against downloaded arXiv records (`abs.html` and TeX sources):
  - Fixed swapped titles between `1606.09024` (Elias-Rosa et al. 2016, *Dead or Alive? Long-term evolution of SN 2015bh (SNhunt275)*) and `1606.09025` (Thöne et al. 2017, *SN 2015bh: NGC 2770's 4th supernova or a luminous blue variable on its way to a Wolf-Rayet star?*).
  - Corrected exact titles/authors for `2106.12427` (Szalai et al. 2021), `2110.09546` (Pessi et al. 2022), `2206.02816` (Jencson et al. 2022), `2209.05204` (Chugai 2022), `2403.10398` (Reguitti, Pastorello & Pignata 2024), `2504.15988` (Goto, S. et al. 2025), and `2508.14579` (Salmaso et al. 2026, A&A 707, A80).
  - Updated SN 2011fh P Cygni blue-wing velocity from `6450` to the verbatim `6430 km/s` in Pessi et al. (2022) Sec. 4.1.
  - Verified `cd /tmp && python3 /workspace/submission/PC-004028/verify.py` exits `0` offline in $< 1$ s using only Python 3 stdlib + `numpy` + `scipy`.
