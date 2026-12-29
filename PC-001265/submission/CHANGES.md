# Revision Summary for Physics Commons PC-001265 (Issue #11411)

This revision directly addresses all three reviewer points raised on [Issue #11411](https://github.com/OpenRSI-Foundation/physics-commons/issues/11411) in full, updating both `SOLUTION.md` and the self-contained verification script `verify.py`.

---

## Point 1: Single-Crystal Offset Confounding & Non-SC `QPI >= 3` $\to$ `QPI >= 5` Rise

**Reviewer Request:**
> 1. Please correct or withdraw the statement that the 1.90 to 2.61 times single-crystal offset is also seen within the reversing Cenozoic, and the conclusions that rely on it. In your PINT data the QPI_noSTAT>=4 filter (the source of 2.61) has no Cenozoic single-crystal site, and the other two filters have only 5 to 6 sites from one study (REF 510), about 1.1 to 1.2 times the 5-66 Ma whole-rock cluster mean; Borok-Munich also has a single Cenozoic study. The pooled coefficient therefore cannot separate a material effect from a superchron effect, and the rise from QPI>=3 to QPI>=5 is not due solely to single crystals (without them the CNS site mean still rises from about 59.5 to 65.2 ZAm2).

**Changes Made:**
1. **Withdrew the unsupported Cenozoic single-crystal offset claim and every conclusion relying on it:**
   - **Old (`SOLUTION.md`, Result §2.2, Derivation §3.1, Verification, Comparison vs. Tarduno et al.):** Claimed a "Universal Single-Crystal Offset" of $1.90$–$2.61\times$ above whole-rock lavas across 0–121 Ma that *"exists inside the reversing Cenozoic itself"* (`REF 510`), and relied on that claim to interpret Tarduno et al. (2001, 2002) and the pooled LMM M1 adjustment as cleanly removing a verified material bias.
   - **New (`SOLUTION.md`, Result §2.2, Derivation §3.1, Comparison vs. Tarduno et al.; `verify.py` Section B1 & B3):**
     - Added an explicit single-crystal coverage and within-epoch SC/WR audit table across all PINT and Borok–Munich filters, showing **zero** single-crystal sites in `0–5 Ma`, `Post-CNS`, and `Pre-CNS` in both databases:
       - **PINT $Q_{\text{PI},\text{noSTAT}} \ge 4$** (source of pooled $2.61\times$): **$N = 0, C = 0$** Cenozoic SC sites (all 17 SC sites are in the CNS across $C = 3$ clusters).
       - **PINT $Q_{\text{PI}} \ge 3$**: **$N = 6, C = 1$** (`REF 510`, Tarduno & Cottrell 2005, 55.6 Ma), cluster mean $68.2\,\text{ZAm}^2$ vs. 5–66 Ma WR cluster mean $56.1\,\text{ZAm}^2$ ($307/34\text{c}$) $\to \mathbf{1.22\times}$.
       - **PINT `Prio`**: **$N = 5, C = 1$** (`REF 510`), cluster mean $65.8\,\text{ZAm}^2$ vs. 5–66 Ma WR cluster mean $58.4\,\text{ZAm}^2$ ($124/23\text{c}$) $\to \mathbf{1.13\times}$.
       - **PINT $Q_{\text{PI}} \ge 4$**: $N = 1, C = 1$ (`REF 510`, passing only via `QSTAT=1`, $86.9$ vs. $58.2\,\text{ZAm}^2 \to 1.49\times$); **$Q_{\text{PI}} \ge 5$**: $N = 0, C = 0$.
       - **Borok–Munich `T+`**: also a **single Cenozoic study** (`REF 245`, $C = 1$: $N = 11$ in `T+ all`/`N>=3` [$1.59$–$1.67\times$], $N = 3$ in `N>=5` [$1.64\times$], $N = 1$ in `N>=5, RSE<=10%` [$1.46\times$], and **$N = 0, C = 0$** in `N>=5, RSE<=5%`).
     - Added explicit **Split-SC LMM** and **No-SC LMM** regressions (`verify.py` Section B3), proving directly that the pooled M1 coefficient cannot separate a material effect from a superchron effect:
       - Under `PINT QPI_noSTAT >= 4`, `SC_nonCNS` is **unidentifiable** ($0$ Cenozoic SC sites); the pooled `2.61x [1.87, 3.65]` coefficient comes 100% from CNS SC sites, and M1's CNS/Ceno(5–66) ratio (`1.06x [0.83, 1.36]`) is mathematically identical to the epoch-only M0 ratio on the `no-SC` subset (`1.06x [0.83, 1.36]`).
       - Under `PINT Prio` (`SC_nonCNS = 1.31x [0.70, 2.45]` vs. `SC_CNS = 2.34x [1.47, 3.73]`), `PINT QPI >= 3` (`1.49x [0.73, 3.02]` vs. `2.43x [1.71, 3.46]`), and `BM T+` (`1.75–2.00x`, all 95% CIs spanning $1.0$, vs. `2.27–2.70x`), the single Cenozoic study yields wide CIs spanning $1.0$.
     - Caveated the M1 "material-adjusted" CNS/Cenozoic ratio explicitly as model-conditional (reflecting essentially the non-SC contrast), removed it from the headline summary table, and rewrote the Tarduno et al. comparison accordingly.
2. **Corrected the `QPI >= 3` $\to$ `QPI >= 5` CNS progression analysis:**
   - **Old:** Stated that moving from $Q_{\text{PI}} \ge 3 \to 5$ inflates pooled CNS means ($64.8 \to 79.9\,\text{ZAm}^2$) *"solely because single silicate crystals ... jump from 8.0% to 24.6% of CNS sites"*.
   - **New (`SOLUTION.md`, Result §2.2, Derivation §3.2, Comparison vs. Kulakov et al.; `verify.py` Section B2):** Added a complete material-by-material and `no-SC` decomposition for both $Q_{\text{PI}} \ge 3, 4, 5$ and $Q_{\text{PI},\text{noSTAT}} \ge 3, 4, 5$:
     - **Excluding single crystals (`no-SC`), the CNS site mean still rises by $+5.7\,\text{ZAm}^2$**: from **$59.5\,\text{ZAm}^2$** ($N=195, C=18$; cluster $55.5$) at $Q_{\text{PI}} \ge 3$ $\to$ **$60.8\,\text{ZAm}^2$** ($N=152, C=15$; cluster $55.0$) at $Q_{\text{PI}} \ge 4$ $\to$ **$65.2\,\text{ZAm}^2$** ($N=52, C=11$; cluster $55.8$) at $Q_{\text{PI}} \ge 5$.
     - Quantified both drivers of the $+15.1\,\text{ZAm}^2$ all-material rise ($64.8 \to 79.9\,\text{ZAm}^2$): single-crystal enrichment accounts for $+9.4\,\text{ZAm}^2$, while the remaining $+5.7\,\text{ZAm}^2$ arises from `QSTAT` upward inflation of Troodos volcanic glass ($75.5 \to 98.0\,\text{ZAm}^2$, $43/2\text{c} \to 9/1\text{c}$) plus attrition of lower-VDM whole-rock sites ($N = 108 \to 23$, $52.2 \to 47.2\,\text{ZAm}^2$) relative to higher-VDM baked sediments ($60.4 \to 76.9\,\text{ZAm}^2$, $20/2\text{c} \to 9/2\text{c}$) and intrusives ($63.2 \to 66.5\,\text{ZAm}^2$, $24/7\text{c} \to 11/4\text{c}$).

---

## Point 2: Site & Cluster Counts Beside Within-Material Ratios, Tentative WR vs. Non-WR Contrast, and Headline `no-SC` Rerun

**Reviewer Request:**
> 2. Please show the site and cluster counts beside every within-material CNS/Cenozoic ratio and restate the whole-rock versus non-whole-rock contrast as tentative, since the glass, single-crystal and baked-sediment ratios rest on 1 to 3 CNS clusters and often 0 to 4 Cenozoic clusters (and baked sediment under Prio gives 0.88 against 5-66 Ma). Please also state in the headline result that the all-material excess depends strongly on the single-crystal sites: in our rerun without them the CNS/0-66 Ma ratios fall to about 0.92 to 1.04 on cluster means and 1.13 to 1.19 on 5-Myr bins.

**Changes Made:**
1. **Added explicit `no-SC` rerun results prominently in the headline `## Result` (Summary Table & Core Quantitative Conclusion #1):**
   - **Old:** Reported only all-material CNS averages ($61.5$–$81.4\,\text{ZAm}^2$) and all-material CNS/Cenozoic ratios ($1.22$–$1.43\times$ on 5-Myr bins, $1.04$–$1.34\times$ on 5–66 Ma cluster means) in the headline result without showing the dependence on single crystals.
   - **New (`SOLUTION.md`, Result §1–§2; `verify.py` Section C2):**
     - Explicitly states in the headline result that the all-material CNS excess depends strongly on the 16–17 CNS single-crystal sites ($C = 3$ clusters), and adds dedicated `no-SC` rows to the Summary Table:
       - **CNS (`no-SC`, Nominal / CR-Sens):** cluster mean **$53.5$–$61.2\,\text{ZAm}^2$** (`QPI_noSTAT>=4` $53.5$ [39.1, 71.8], $N=136/13\text{c}$; `QPI>=3` $55.5$ [42.3, 70.5], $N=195/18\text{c}$; `Prio` $61.2$ [39.8, 87.8], $N=85/8\text{c}$) / CR-Sens $50.4$–$57.8\,\text{ZAm}^2$; 5-Myr bin **$60.6$–$66.7\,\text{ZAm}^2$** / CR-Sens $56.3$–$61.8\,\text{ZAm}^2$.
       - **`CNS(no-SC) / Cenozoic (0–66 Ma)` (Nominal):** falls to **$0.92$–$1.04\times$** on cluster means (`QPI_noSTAT>=4` $0.92\times$ [0.66, 1.26]; `QPI>=3` $0.97\times$ [0.73, 1.26]; `Prio` $1.04\times$ [0.67, 1.51]) and **$1.13$–$1.19\times$** on 5-Myr bins (`QPI_noSTAT>=4` $1.13\times$ [0.70, 1.37]; `Prio` $1.17\times$ [0.68, 1.60]; `QPI>=3` $1.19\times$ [0.79, 1.45]).
       - **`CNS(no-SC) / Cenozoic (0–66 Ma)` (CR-Sens):** **$0.87$–$0.99\times$** on cluster means and **$1.06$–$1.12\times$** on 5-Myr bins.
       - **`CNS(no-SC) / Cenozoic (5–66 Ma)` (Nominal / CR-Sens):** $0.95$–$1.08\times$ / $0.90$–$1.03\times$ on cluster means and $1.14$–$1.22\times$ / $1.07$–$1.15\times$ on 5-Myr bins.
       - **Borok–Munich `T+` (`RSE`-free / `RSE <= 10%`):** all-material declustered CNS/0–66 Ma is $0.86$–$0.96\times$ (cluster) / $0.84$–$1.04\times$ (5-Myr bin), falling without single crystals to **$0.76$–$0.87\times$** (cluster) and **$0.75$–$0.97\times$** (5-Myr bin).
       - **`CNS(no-SC) / Post-CNS`:** drops from $1.54$–$1.90\times$ ($P>1 = 0.973$–$0.999$) to $1.38$–$1.56\times$ on 5-Myr bins ($P>1 = 0.868$–$0.933$, all 95% CIs including $1.0$).
2. **Displayed exact site ($N$) and cluster ($C$) counts beside EVERY within-material CNS/Cenozoic ratio and restated the WR vs. non-WR contrast as tentative:**
   - **Old (`SOLUTION.md`, Result §2.2, Derivation §3.3):** Called the WR vs. non-WR split an *"Irreducible Rock-Magnetic Material Bifurcation"* and quoted within-material ratios (`1.37–2.11x` glass, `1.68–1.75x` SC, `1.11–1.60x` baked sediments vs. 0–66) in prose without site/cluster counts and omitting `baked_sediment` `Prio` vs. 5–66 Ma (`0.88x`) and `intrusive` ratios.
   - **New (`SOLUTION.md`, Result §2.2, Derivation §3.3, Comparison vs. Tarduno et al.; `verify.py` Section B4):**
     - Added a full 20-row Within-Material table (covering all 5 material classes across PINT `QPI>=3`, `QPI_noSTAT>=4`, `Prio` and Borok–Munich `T+ all`, `T+ N>=5, RSE<=10%`) placing exact $(N_{\text{CNS}}/C_{\text{CNS}} \text{ vs. } N_{\text{Ceno}}/C_{\text{Ceno}})$ counts beside every single ratio (and in every prose mention).
     - Explicitly highlighted that glass ($C = 1$–$2$ CNS), single-crystal ($C = 2$–$3$ CNS), and baked-sediment ($C = 2$ CNS) ratios rest on tiny province counts and often $C = 0$–$4$ Cenozoic clusters (undefined for PINT glass 5–66 Ma under `QPI_noSTAT>=4`/`Prio` and SC under `QPI_noSTAT>=4`), that **baked sediments under `Prio` yield $0.88\times$ against 5–66 Ma** ($7/2\text{c}$ vs. $1/1\text{c}$) and **$0.94\times$** in BM `T+ N>=5` ($5/2\text{c}$ vs. $1/1\text{c}$), and that intrusives yield $0.87$–$0.89\times$ in PINT `QPI>=3` ($24/7\text{c}$ vs. $21/8\text{c}$ / $4/4\text{c}$) and $0.38$–$0.50\times$ in bias-free BM `T+` ($8$–$24/5$–$7\text{c}$ vs. $2$–$3/2$–$3\text{c}$).
     - Restated the whole-rock vs. non-whole-rock contrast explicitly as **tentative and cluster-limited** (also noting its non-replication in bias-free Borok–Munich `T+` LMM, $p = 0.191$–$0.574$).

---

## Point 3: Complete GAD $B = g\,a(I)$ Dipole-Test Audit & Withdrawal of the "All Zero-Intercept ($p \ge 0.116$)" Conclusion

**Reviewer Request:**
> 3. Please correct the dipole-test (B = g a(I)) conclusion that every material population has a zero intercept (all p >= 0.116). Your own verify_output.txt shows that the PINT CNS set without single crystals (N = 85) has an intercept of +16.7 +/- 8.0 uT (p = 0.040) and no significant correlation (R = 0.165, p = 0.13), and this case is left out of the write-up; the PINT pair you report (whole rock and single crystals) also omits the other non-whole-rock sites.

**Changes Made:**
- **Old (`SOLUTION.md`, Result §2.2, Derivation §4.2, Verification, Comparison vs. Lhuillier et al. 2023):** Claimed that *"Stratifying by material eliminates the non-zero intercept in every population"* and *"Both CNS populations independently satisfy the zero-intercept GAD dipole law (all intercept $p \ge 0.116$)"*, reporting only PINT `WR` ($N=66$) and `SC` ($N=17$) while omitting `PINT_QnoS4_CNS_nonSC` ($N=85$) and the 19 other non-WR sites (`IN + BS`), as well as the 51 missing-inclination CNS sites.
- **New (`SOLUTION.md`, Result §2.2, Derivation §4.2, Verification, Comparison vs. Lhuillier et al. 2023; `verify.py` Section D2 & E):**
  - **Withdrew** the "all zero-intercept ($p \ge 0.116$)" and "dual-population GAD resolution" claims completely.
  - Added a complete, unedited GAD $B = g\,a(I)$ audit table covering **every** subset across PINT (`QPI_noSTAT>=4`, `Prio`, `QPI>=3`) and Borok–Munich (`N>=5, RSE<=10%`, with and without Chi2025), explicitly documenting:
    1. **Coverage gap:** 51 of 153 PINT `QPI_noSTAT>=4` CNS sites lack paired $(B, I)$ and are excluded—including **all 39 volcanic-glass sites** (`REF 635`), 10 intrusives (`REF 621`), and 2 baked sediments (`REF 5`).
    2. **PINT `QPI_noSTAT>=4` CNS without single crystals (`WR + IN + BS`, $N = 85, C = 13$):** Intercept **$+16.7 \pm 8.0\,\mu\text{T}$ ($p = 0.0396$)**, **no significant correlation ($R = +0.165, p = 0.130$)**, slope $+17.0\,\mu\text{T}$ (cooling-rate-adjusted $B_{\text{cr}}$: $+15.1 \pm 7.6\,\mu\text{T}, p = 0.0513$, $R = +0.190, p = 0.0815$; cluster-averaged OLS on $C = 13$: $R = -0.610, p = 0.0269$, intercept $+69.8\,\mu\text{T}, p = 1.56\times 10^{-3}$).
    3. **The 19 previously omitted PINT `QPI_noSTAT>=4` non-WR, non-SC sites (`IN + BS`, $C = 7$):** **$R = +0.024$ ($p = 0.923$)**, intercept **$+33.4 \pm 14.9\,\mu\text{T}$ ($p = 0.0387$)** (individually: `IN` $N=12, C=5$: $R=+0.026, p=0.936$, intercept $+28.8 \pm 15.6, p=0.0954$; `BS` $N=7, C=2$: $R=+0.550, p=0.201$, intercept $-63.6 \pm 72.5, p=0.421$, narrow $a(I) \in [0.57, 0.69]$).
    4. **Consistent failures in other filters/databases:** `PINT Prio CNS_nonSC` ($N=36, C=8$: $R=-0.081, p=0.638$, intercept $+36.8 \pm 14.0\,\mu\text{T}, p=0.0129$), `PINT QPI>=3 CNS_nonSC` ($N=134, C=16$: intercept $+16.2 \pm 6.4\,\mu\text{T}, p=0.0125$), `PINT Prio CNS_WR` ($N=20, C=4$: narrow $a(I) \in [0.68, 0.83]$, $R=-0.177, p=0.456$), and `BM N>=5, RSE<=10% CNS_WR` ($N=27, C=7$: intercept **$-34.9 \pm 14.8\,\mu\text{T}, p=0.0269$**).
  - Replaced the old GAD assertion in `verify.py` with explicit assertions verifying both the pooled negative-intercept confounding **and** the non-SC ($N=85, p=0.040, R=0.165$) and `nonWR_nonSC` ($N=19, p=0.039, R=0.024$) failures, as well as the `BM WR` negative intercept ($p=0.027$) and the 51 missing-inclination sites.

---

## Verification Status

`python3 verify.py` (stdlib + `numpy` + `scipy` only, zero network calls) reproduces every number and table in `SOLUTION.md` and `CHANGES.md` and passes all formal assertions in **25.16 s** (exit code `0`).
